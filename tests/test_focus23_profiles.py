#!/usr/bin/env python3
"""Regression checks for both native Lifeline holds and their audition controls.

These establish parseability, opt-in ear gain and deterministic rendering;
they cannot establish source-to-render fidelity without private source audio.
"""
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from farfield.cli import main
from farfield.render import render_session, render_timeline
from farfield.session import load_session, load_session_dict
from farfield.timeline import resolve


PRESETS = Path(__file__).resolve().parents[1] / "presets"
NAMES = ("focus-23-ll-intro", "focus-23-ll-free-flow")


@pytest.mark.parametrize("name", NAMES)
def test_focus23_presets_are_best_effort_holds(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2)
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert resolve(session).total_samples == 2 * session.sample_rate
    segment, = session.segments
    assert len(segment.groups) == 8
    assert segment.pink.spectrum.period_s == 120
    assert segment.tonal_swells.enabled and segment.tonal_swells.period_s == 60
    assert segment.tonal_swells.level_db == 0
    assert all(g.pairs_spec is not None for g in session.segments[0].groups)
    assert "110/220" in session.notes


@pytest.mark.parametrize("name", NAMES)
def test_focus23_short_synthesis_is_stereo_and_reproducible(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=1)
    first = render_session(session, seed=90210)
    second = render_session(session, seed=90210)
    assert first.shape == (session.sample_rate, 2)
    assert np.isfinite(first).all()
    assert 0 < float(np.max(np.abs(first))) <= 1
    np.testing.assert_array_equal(first, second)


def test_intro_low_pair_right_high_frequency() -> None:
    session = load_session(PRESETS / "focus-23-ll-intro.yaml", total_duration_s=1)
    group = session.segments[0].groups[0]
    assert group.pairs_spec is not None
    pair = group.pairs_spec[0]
    assert pair.kind == "explicit"
    assert pair.left == pytest.approx(49.7431)
    assert pair.right == pytest.approx(50.4928)
    assert group.ear_levels_db == pytest.approx((0, -2.5))
    groups = session.segments[0].groups
    assert groups[1].ear_levels_db == pytest.approx((0, -3.5))
    assert groups[1].pairs_spec[0].right == pytest.approx(200.7220)
    for group in groups[3:7]:
        pair, = group.pairs_spec
        assert pair.right - pair.left == pytest.approx(4)



def test_free_flow_steady_tones_only_reach_left_but_full_mix_is_stereo():
    session = load_session(PRESETS / f"{NAMES[1]}.yaml", total_duration_s=2)
    timeline = resolve(session)
    assert timeline.layers[1].group.pairs_spec[0].mono == pytest.approx(199.2465)
    tones = render_timeline(replace(timeline, pink_layers=(), swell_layers=()), seed=7)
    assert np.any(tones[:, 0]) and not np.any(tones[:, 1])
    assert np.any(render_timeline(timeline, seed=7)[:, 1])


@pytest.mark.parametrize("name", NAMES)
def test_right_trial_keeps_native_gain_and_the_other_channel(name):
    from scripts.audition_focus23_right import variants

    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2)
    trials = dict(variants(session))
    original = render_session(session, seed=90210)
    np.testing.assert_array_equal(trials["baseline"], original)
    for trial in trials.values():
        np.testing.assert_array_equal(trial[:, 0], original[:, 0])
    if name.endswith("intro"):
        muted = trials["right-muted"][:, 1]
        isolated = original[:, 1] - muted
        quiet = trials["right-minus24"][:, 1] - muted
        np.testing.assert_allclose(quiet, isolated * 10 ** (-20.5 / 20), atol=1e-12)
    else:
        isolated = trials["right-minus18"][:, 1] - original[:, 1]
    assert np.max(np.abs(isolated)) > 0
    freq = np.fft.rfftfreq(len(isolated), 1 / session.sample_rate)
    assert freq[np.abs(np.fft.rfft(isolated)).argmax()] == pytest.approx(200.72, abs=0.26)


@pytest.mark.parametrize("name", NAMES)
def test_controls_reach_native_render_and_metadata(name, tmp_path, capsys):
    src = str(PRESETS / f"{name}.yaml")
    out = tmp_path / "check.wav"
    args = ["render", src, "--duration", "0:02", "--fade", "0", "--seed", "7",
            "--json", "-o", str(out)]

    def export(*switches):
        assert main([*args, *switches]) == 0
        meta = json.loads(out.with_suffix(".json").read_text())
        assert meta["pink"][0]["color"] == "spectrum"
        assert meta["pink"][0]["spectrum"]["motion"]
        return out.read_bytes(), meta["tonal_swells"][0], meta["pink"][0]["level_db"]

    default, swells, bed = export()
    assert swells["enabled"] and swells["level_db"] == bed == 0
    assert export("--swells")[0] == default
    off, muted, _ = export("--no-swells")
    soft, reduced, _ = export("--swells-db", "-6")
    clear, unmodified, gain = export("--bed-trim-db", "-6")
    assert not muted["enabled"]
    assert reduced["enabled"] and reduced["level_db"] == -6
    assert unmodified == swells and gain == -6
    assert len({default, off, soft, clear}) == 4
    assert main(["describe", src, "--no-swells"]) == 0
    assert "tonal swells off" in capsys.readouterr().out


@pytest.mark.parametrize("args", [
    ["--swells-db", "-3", "--no-swells"], ["--swells-db", "nan"],
    ["--bed-trim-db", "inf"], ["--bed-trim-db", "25"],
])
def test_invalid_controls_fail_without_writing(args, tmp_path):
    out = tmp_path / "invalid.wav"
    assert main(["render", str(PRESETS / f"{NAMES[0]}.yaml"), *args, "-o", str(out)]) == 2
    assert not out.exists()


def test_existing_presets_do_not_silently_acquire_swells(capsys):
    assert main(["describe", str(PRESETS / "focus-10.yaml"), "--swells"]) == 2
    assert "no tonal swells" in capsys.readouterr().err


def _session_for_pairs(*pairs, **extra):
    return load_session_dict({
        "name": "routing", "emerge": False,
        "segments": [{"duration": 1, "groups": [
            {"name": "test", "pairs": list(pairs), **extra},
        ]}],
    })


@pytest.mark.parametrize("ear, silent", [("left", 1), ("right", 0)])
def test_mono_ear_and_pair_limit(ear, silent):
    pair = {"mono": 1600, "ear": ear}
    audio = render_session(_session_for_pairs(pair))
    assert not audio[:, silent].any() and audio[:, 1 - silent].any()
    with pytest.raises(ValueError, match="fusion ceiling"):
        render_session(_session_for_pairs(pair, {"left": 1598, "right": 1602}))


@pytest.mark.parametrize("pair", [
    {"mono": 400, "ear": "middle"}, {"left": 100, "right": 101, "ear": "left"},
    {"center": 100, "beat": 3, "ear": "right"},
])
def test_invalid_mono_routing(pair):
    with pytest.raises(ValueError, match="ear"):
        _session_for_pairs(pair)


@pytest.mark.parametrize("hz, rate, message", [
    (float("nan"), 44100, "finite"), (1499, 2000, "Nyquist"),
    (1600, 3200, "Nyquist"), (20000, 48000, "20 kHz"),
])
def test_mono_carriers_must_be_renderable(hz, rate, message):
    session = _session_for_pairs({"mono": hz, "ear": "left"})
    with pytest.raises(ValueError, match=message):
        render_session(replace(session, sample_rate=rate))


def test_fixed_ear_cannot_rotate():
    with pytest.raises(ValueError, match="fixed-ear"):
        _session_for_pairs({"mono": 400, "ear": "right"},
                           rotation={"period_s": 10, "depth": 0.5, "phase_deg": 0})


def test_preview_respects_disabled_yaml_and_explicit_override(tmp_path, capsys):
    original = (PRESETS / f"{NAMES[1]}.yaml").read_text()
    src = tmp_path / "quiet.yaml"
    src.write_text(original.replace("enabled: true", "enabled: false"))
    assert main(["describe", str(src)]) == 0
    assert "tonal swells off" in capsys.readouterr().out
    out = tmp_path / "short.html"
    assert main(["plot", str(src), "--duration", "0.1", "--fade", "0", "--swells-db", "-4",
                 "-o", str(out)]) == 0
    payload, _ = json.JSONDecoder().raw_decode(out.read_text().split("const PAYLOAD = ")[1])
    layer, = payload["session"]["tonal_swells"]
    assert layer["enabled"] and layer["level_db"] == -4
    assert payload["meters"]["hop_s"] == pytest.approx(0.1)
    assert payload["session"]["layers"][0]["carriers_start"]["right"] == []
    assert not load_session(src).segments[0].tonal_swells.enabled


@pytest.mark.parametrize("key, extra", [
    ("pink", {}), ("bed", {"color": "pink"}), ("bed", {"level_db": True}),
])
def test_spectral_bed_rejects_ambiguous_legacy_controls(key, extra):
    raw = {"spectrum": {"density_db": [[10, -70, -70], [900, -80, -80]]}, **extra}
    with pytest.raises(ValueError, match="spectrum|spectral"):
        load_session_dict({
            "name": "invalid", "emerge": False,
            "segments": [{"duration": 1, key: raw, "groups": [
                {"name": "test", "pairs": [{"mono": 300}]},
            ]}],
        })
