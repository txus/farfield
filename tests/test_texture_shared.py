#!/usr/bin/env python3
"""Optional partially shared stereo texture regression tests.

The original MSS texture stays independent by default. These tests use
synthetic noise only and do not require any copyrighted recordings.
"""
from dataclasses import replace

import numpy as np
import pytest

from farfield.noise import render_texture
from farfield.session import TextureSpec, load_session_dict


def texture(shared: float = 0.0) -> TextureSpec:
    return TextureSpec(
        band_hz=(1400.0, 7000.0),
        level_db=-18.0,
        pan_period_s=7.5,
        pan_ild_amplitude_db=5.0,
        pan_phase_deg=0.0,
        shared_fraction=shared,
    )


def test_default_mss_stereo_remains_bit_identical() -> None:
    initial = texture()
    explicit = replace(initial, shared_fraction=0.0)
    a = render_texture(48000 * 4, 48000, initial, np.random.default_rng(903))
    b = render_texture(48000 * 4, 48000, explicit, np.random.default_rng(903))
    np.testing.assert_array_equal(a, b)
    correlation = float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])
    assert abs(correlation) < 0.08


@pytest.mark.parametrize("shared", [0.42, 0.72])
def test_shared_stream_recovers_requested_stereo_correlation(shared: float) -> None:
    audio = render_texture(48000 * 5, 48000, texture(shared), np.random.default_rng(42))
    assert audio.shape == (48000 * 5, 2)
    assert np.isfinite(audio).all()
    correlation = float(np.corrcoef(audio[:, 0], audio[:, 1])[0, 1])
    assert correlation == pytest.approx(shared, abs=0.065)


@pytest.mark.parametrize("invalid", [-0.1, 1.001, float("nan"), float("inf")])
def test_invalid_shared_fraction_is_rejected(invalid: float) -> None:
    data = {
        "name": "invalid-texture-sharing",
        "segments": [{
            "duration": "0:02",
            "groups": [{"name": "carrier", "pairs": [{"left": 194.0, "right": 198.0}]}],
            "bed": {"level_db": -10.0},
            "texture": {
                "band_hz": [1400.0, 7000.0],
                "level_db": -20.0,
                "shared_fraction": invalid,
                "pan": {"period_s": 7.5, "ild_amplitude_db": 5.0, "phase_deg": 0.0},
            },
        }],
    }
    with pytest.raises(ValueError, match="texture shared_fraction"):
        load_session_dict(data)
