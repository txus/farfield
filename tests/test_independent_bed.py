#!/usr/bin/env python3
"""Small numerical controls for independent stereo noise beds."""
from dataclasses import replace
import struct

import numpy as np
import pytest
from scipy.signal import butter, sosfilt

from farfield.native import Stream, compile_plan, render_timeline
from farfield.render import sidecar
from farfield.timeline import PinkLayer, Timeline, resolve
from farfield.session import PinkSpec, load_session_dict


def _fixture_spec(*, ild_db: float, bands=()) -> PinkSpec:
    return PinkSpec(
        level_db=-12.0,
        comb_sweep_hz=0.125,
        pan_rate_hz=0.05,
        algorithm="fft",
        color="pink",
        comb_enabled=False,
        stereo_mode="independent",
        interaural_level_db=ild_db,
        correlated_bands=bands,
    )


def _render(spec, seconds, seed):
    n = 48000 * seconds
    layer = PinkLayer(spec, 0, n, 0, 0)
    return render_timeline(Timeline(48000, n, (), (layer,)), seed=seed)


@pytest.mark.parametrize("target", [-2.3, 3.5, 24.0, -24.0])
def test_independent_noise_stereo_tilt(target) -> None:
    bed = _render(_fixture_spec(ild_db=target), 3, 72)
    control = _render(_fixture_spec(ild_db=0), 3, 72)
    # Streaming FFTs normalize expected power. Compare the same seed at
    # zero tilt to remove random short-window channel imbalance.
    rms = np.sqrt(np.mean(bed * bed, axis=0))
    relative = rms / np.sqrt(np.mean(control * control, axis=0))
    assert 20 * np.log10(relative[0] / relative[1]) == pytest.approx(target, abs=0.03)
    assert 10 * np.log10(np.sum(rms**2)) == pytest.approx(-12.0, abs=0.25)
    assert abs(np.corrcoef(bed.T)[0, 1]) < 0.15


def test_negative_band_sharing_does_not_invert_other_bands() -> None:
    spec = _fixture_spec(ild_db=0, bands=((55.0, 80.0, 0.9, -1),))
    bed = _render(spec, 5, 123)

    def correlation(lo: float, hi: float) -> float:
        sos = butter(4, [lo, hi], "bandpass", fs=48000, output="sos")
        filtered = sosfilt(sos, bed, axis=0)
        return float(np.corrcoef(filtered[48000:, 0], filtered[48000:, 1])[0, 1])

    assert correlation(55, 80) < -0.55
    assert abs(correlation(200, 400)) < 0.35


def _load_bed(algorithm, stereo) -> PinkSpec:
    session = load_session_dict({
        "name": "bed",
        "sample_rate": 48000,
        "segments": [{
            "duration": "0:02",
            "groups": [{"name": "tone", "pairs": [{"mono": 100.0}]}],
            "bed": {
                "algorithm": algorithm, "color": "pink", "level_db": -10.0,
                "stereo": stereo,
            },
        }],
    })
    spec = session.segments[0].pink
    assert spec is not None
    return spec


@pytest.mark.parametrize("with_band", [False, True])
def test_independent_lfsr_rejected_at_load(with_band):
    stereo = {"mode": "independent", "interaural_level_db": 0}
    if with_band:
        stereo["correlated_bands"] = [
            {"band_hz": [100, 500], "shared_fraction": 0.75, "shared_polarity": -1}
        ]
    with pytest.raises(ValueError, match="lfsr.*independent.*fft"):
        _load_bed("lfsr", stereo)


def test_independent_lfsr_rejected_for_programmatic_spec():
    spec = replace(_fixture_spec(ild_db=0), algorithm="lfsr")
    with pytest.raises(ValueError, match="lfsr.*independent.*fft"):
        _render(spec, 2, 42)


def test_lfsr_still_accepts_single_stream_modes():
    assert _load_bed("lfsr", "pan").stereo_mode == "pan"
    static = {"mode": "static", "interaural_delay_us": 100}
    assert _load_bed("lfsr", static).stereo_mode == "static"


def test_independent_fft_honors_negative_band_target():
    spec = _load_bed("fft", {
        "mode": "independent",
        "interaural_level_db": 0,
        "correlated_bands": [
            {"band_hz": [100, 500], "shared_fraction": 0.75, "shared_polarity": -1}
        ],
    })
    bed = _render(spec, 2, 42)
    hz = np.fft.rfftfreq(len(bed), 1 / 48000)
    left, right = np.fft.rfft(bed, axis=0)[(hz >= 100) & (hz < 500)].T
    correlation = np.vdot(left, right).real / (np.linalg.norm(left) * np.linalg.norm(right))
    assert correlation == pytest.approx(-0.75, abs=0.05)


def test_reject_missing_shared_fraction():
    with pytest.raises(ValueError, match=r"correlated_bands\[1\].*shared_fraction"):
        _load_bed("fft", {
            "mode": "independent",
            "interaural_level_db": 0,
            "correlated_bands": [
                {"band_hz": [20, 100], "shared_fraction": 0.0},
                {"band_hz": [100, 500]},
            ],
        })


def test_reject_overlapping_frequency_sharing_bands() -> None:
    with pytest.raises(ValueError, match="cannot overlap"):
        _load_bed("fft", {
            "mode": "independent",
            "interaural_level_db": 0.0,
            "correlated_bands": [
                {"band_hz": [40.0, 80.0], "shared_fraction": 0.5},
                {"band_hz": [60.0, 100.0], "shared_fraction": 0.5},
            ],
        })


def test_sidecar_includes_bed_level_difference_and_resolved_sharing():
    bands = [
        {"band_hz": [20, 100], "shared_fraction": 0.85},
        {"band_hz": [100, 300], "shared_fraction": 0.72, "shared_polarity": -1},
    ]
    stereo = {
        "mode": "independent",
        "interaural_level_db": 0.0,
        "correlated_bands": bands,
    }
    session = load_session_dict({
        "name": "metadata",
        "segments": [{"duration": 1, "groups": [{"name": "g", "pairs": [{"mono": 200}]}],
                      "bed": {"level_db": -10, "stereo": stereo}}],
    })
    bed = sidecar(session, resolve(session))["pink"][0]
    assert bed["interaural_level_db"] == 0.0
    assert bed["correlated_bands"] == [{**bands[0], "shared_polarity": 1}, bands[1]]


def test_native_rejects_malformed_independent_plan():
    spec = _fixture_spec(ild_db=0, bands=((40, 100, 1, -1), (100, 500, 0.6, 1)))
    layer = PinkLayer(spec, 0, 4096, 0, 0)
    plan = compile_plan(Timeline(4096, 4096, (), (layer,)))
    with Stream(plan) as s:
        assert np.isfinite(s.read(1)).all()

    # 32-byte header, one record of 24 doubles, then (lo, hi, signed
    # correlation) triples. Reject both partial and unclaimed payloads.
    for bad in (plan[:-1], plan[:-24], plan + bytes(24)):
        with pytest.raises(ValueError):
            Stream(bad)
    for column, value in (
        (6, 1),                           # LFSR
        (18, 24.5),                       # excessive level difference
        (22, -1), (22, 1.5), (22, 3),    # invalid band count
        (24, np.nan), (25, 30),          # invalid interval
        (26, -1.01), (26, np.nan),       # invalid correlation
        (27, 99), (28, 2049),            # overlap, above Nyquist
    ):
        bad = bytearray(plan)
        struct.pack_into("<d", bad, 32 + column * 8, value)
        with pytest.raises(ValueError):
            Stream(bytes(bad))


def test_each_layer_reads_its_own_signed_band_table():
    n = 48000
    layers = []
    for i, sign in enumerate((1, -1)):
        spec = _fixture_spec(ild_db=0, bands=((100, 1000, 1.0, sign),))
        layers.append(PinkLayer(spec, i * n, n, 0, 0))
    plan = Timeline(n, 2 * n, (), tuple(layers))
    audio = render_timeline(plan, seed=2, block_samples=509)
    for section, sign in zip(np.split(audio, 2), (1, -1), strict=True):
        # Exclude spectral leakage at the band edges and clip boundaries.
        windowed = section * np.hanning(n)[:, None]
        left, right = np.fft.rfft(windowed, axis=0)[120:980].T
        assert np.linalg.norm(left) > 0
        assert np.linalg.norm(left - sign * right) < 0.01 * np.linalg.norm(left)
