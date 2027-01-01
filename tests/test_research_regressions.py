"""Research CLI regression checks using disposable recordings only."""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pytest
import soundfile as sf

from scripts import audit_f23_narration_aligned as audit
from scripts import compare_f23_render as compare
from scripts import map_focus_audio as survey
from scripts import measure_f23_source as measure
from scripts._research_output import write_report


def measure_args(source, output):
    return ["--source-pcm", source, "--source-id", "fixture", "--original-sha256",
            "0" * 64, "--windows", "0:5", "--out", output]


@pytest.mark.parametrize("link", ["same", "hard", "symbolic"])
@pytest.mark.parametrize("command,index", [
    (survey, 0), (measure, 0), (compare, 0), (compare, 1),
    (audit, 0), (audit, 1), (audit, 2),
])
def test_reports_never_overwrite_an_input(command, index, link, tmp_path, monkeypatch, capsys):
    first, second = tmp_path / "source.wav", tmp_path / "other.wav"
    for path in (first, second):
        sf.write(path, np.zeros((1600, 2)), 16000)
    reference = tmp_path / "focus-21.yaml"
    reference.write_text("name: test\n")
    protected = (first, second, reference)[index]
    original = hashlib.sha256(protected.read_bytes()).digest()
    out = tmp_path / "alias.json"
    if link == "hard":
        out.hardlink_to(protected)
    elif link == "symbolic":
        out.symlink_to(protected)
    else:
        out = protected
    args = {
        survey: [first, "--out", out],
        measure: measure_args(first, out),
        compare: ["--source-pcm", first, "--render", second, "--source-start", "0",
                  "--output", out],
        audit: ["--intro", first, "--free-flow", second, "--reference-dir", tmp_path,
                "--output", out],
    }
    monkeypatch.setattr(sys, "argv", [command.__name__, *map(str, args[command])])
    with pytest.raises(SystemExit) as exc:
        command.main()
    assert exc.value.code == 2
    assert "output must differ" in capsys.readouterr().err
    assert out.samefile(protected)
    assert hashlib.sha256(protected.read_bytes()).digest() == original


def test_failed_report_leaves_previous_result_in_place(tmp_path):
    out = tmp_path / "report.json"
    write_report(out, {"value": 1})
    with pytest.raises(ValueError):
        write_report(out, {"value": float("nan")})
    assert json.loads(out.read_text()) == {"value": 1}
    assert list(tmp_path.iterdir()) == [out]


def test_known_pair_below_reporting_cutoff_still_detected(tmp_path):
    rate = 16000
    t = np.arange(16 * rate) / rate
    audio = np.random.default_rng(42).normal(0, .001, len(t))
    audio += .0002 * np.sin(2 * np.pi * 42 * t)
    for hz in range(100, 1300, 20):
        audio += .01 * np.sin(2 * np.pi * hz * t)
    source = tmp_path / "crowded.wav"
    sf.write(source, np.column_stack((audio, audio)), rate, subtype="FLOAT")
    row = survey.analyze_audio(source)["windows"][0]
    for peaks in row["ear_line_peaks"].values():
        assert len(peaks) == 55
        assert all(abs(p["hz"] - 42) > .33 for p in peaks)
    assert row["ear_assigned_prior_carriers"]["f42_shared_42hz"][0]["both_ears_above_12db"]


@pytest.mark.parametrize("rate,reduction", [(44100, 35), (48000, 1)])
def test_fit_method_matches_execution(rate, reduction, tmp_path, monkeypatch):
    source, output = tmp_path / "input.wav", tmp_path / "report.json"
    sf.write(source, np.random.default_rng(4).normal(0, .01, (5 * rate, 2)), rate)
    monkeypatch.setattr(sys, "argv", ["measure", *map(str, measure_args(source, output))])
    factors = []
    resample_poly = measure.signal.resample_poly

    def observe(x, up, down, **kwargs):
        factors.append(down)
        return resample_poly(x, up, down, **kwargs)

    monkeypatch.setattr(measure.signal, "resample_poly", observe)
    assert measure.main() == 0
    method = json.loads(output.read_text())["analysis"]
    assert factors == [reduction]
    assert f"/{reduction}" in method["decimation"].split(" and ")[1]
    assert method["candidate_search_hz"] == "nominal±0.12"


def test_search_radius_matches_reported_method():
    rate = 1000
    time = np.arange(100 * rate) / rate
    tone = np.sin(2 * np.pi * 100.11 * time)
    window = np.hanning(len(time))
    x = np.column_stack((tone, tone)) * window[:, None]
    result = measure.candidate_fit(np.fft.rfft(x, axis=0), np.fft.rfftfreq(len(x), 1 / rate),
                                   x, rate, 2 / window.sum(), 100)
    assert result["refined_hz"] == pytest.approx(100.11, abs=.001)
    path = Path(__file__).resolve().parents[1] / "docs/tape-analysis/focus23-source-measurements.json"
    for source in json.loads(path.read_text())["sources"].values():
        assert source["analysis"]["candidate_search_hz"] == f"nominal±{measure.CANDIDATE_RADIUS_HZ}"
