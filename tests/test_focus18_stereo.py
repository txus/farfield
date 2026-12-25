#!/usr/bin/env python3
"""Small numerical controls for opt-in Focus 18 stereo extensions."""
import numpy as np
import pytest
from scipy.signal import butter, sosfilt

from farfield.noise import render_bed
from farfield.render import render_session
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


def test_independent_noise_stereo_tilt() -> None:
    bed = render_bed(48000 * 3, 48000, _fixture_spec(ild_db=-2.3),
                     np.random.default_rng(72))
    rms = np.sqrt(np.mean(bed * bed, axis=0))
    ild = 20 * np.log10(rms[0] / rms[1])
    assert ild == pytest.approx(-2.3, abs=0.03)


def test_negative_band_sharing_does_not_invert_other_bands() -> None:
    spec = _fixture_spec(ild_db=0, bands=((55.0, 80.0, 0.9, -1),))
    bed = render_bed(48000 * 5, 48000, spec, np.random.default_rng(123))
    def correlation(lo: float, hi: float) -> float:
        sos = butter(4, [lo, hi], "bandpass", fs=48000, output="sos")
        filtered = sosfilt(sos, bed, axis=0)
        return float(np.corrcoef(filtered[48000:, 0], filtered[48000:, 1])[0, 1])
    assert correlation(55, 80) < -0.55
    assert abs(correlation(200, 400)) < 0.35


def test_ear_group_levels_apply_signed_left_right_gain() -> None:
    session = load_session_dict({
        "name": "gain-test",
        "fidelity": "original",
        "segments": [{
            "duration": "0:02",
            "groups": [{
                "name": "mono",
                "pairs": [{"mono": 100.0}],
                "ear_levels_db": {"left": -2.0, "right": 2.0},
            }],
        }],
    })
    audio = render_session(session, seed=1)
    rms = np.sqrt(np.mean(audio * audio, axis=0))
    assert 20 * np.log10(rms[0] / rms[1]) == pytest.approx(-4.0, abs=0.001)


def test_reject_overlapping_frequency_sharing_bands() -> None:
    with pytest.raises(ValueError, match="cannot overlap"):
        load_session_dict({
            "name": "overlap",
            "segments": [{
                "duration": "0:02",
                "groups": [{"name": "tone", "pairs": [{"mono": 100.0}]}],
                "bed": {
                    "level_db": -10.0,
                    "stereo": {
                        "mode": "independent",
                        "interaural_level_db": 0.0,
                        "correlated_bands": [
                            {"band_hz": [40.0, 80.0], "shared_fraction": 0.5},
                            {"band_hz": [60.0, 100.0], "shared_fraction": 0.5},
                        ],
                    },
                },
            }],
        })
