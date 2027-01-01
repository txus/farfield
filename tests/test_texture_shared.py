#!/usr/bin/env python3
"""Optional texture correlation, including its JSON representation."""

import json

import numpy as np
import pytest

from farfield.render import sidecar
from farfield.session import Session, load_session_dict
from farfield.timeline import resolve


def _texture(n, rate, spec, seed):
    from farfield.render import render_timeline
    from farfield.timeline import TextureLayer, Timeline

    layer = TextureLayer(spec, 0, n, 0, 0)
    return render_timeline(Timeline(rate, n, (), (), (layer,)), seed=seed)


def _session(shared: float | None = None) -> Session:
    texture = {
        "band_hz": [1400.0, 7000.0],
        "level_db": -20.0,
        "pan": {"period_s": 7.5, "ild_amplitude_db": 5.0, "phase_deg": 0.0},
    }
    if shared is not None:
        texture["shared_fraction"] = shared
    return load_session_dict({
        "name": "texture-sharing",
        "segments": [{
            "duration": "0:05",
            "groups": [{"name": "carrier", "pairs": [{"left": 194.0, "right": 198.0}]}],
            "bed": {"level_db": -10.0},
            "texture": texture,
        }],
    })


def test_default_mss_stereo_remains_bit_identical() -> None:
    initial = _session().segments[0].texture
    explicit = _session(0.0).segments[0].texture
    a = _texture(48000 * 4, 48000, initial, 903)
    b = _texture(48000 * 4, 48000, explicit, 903)
    np.testing.assert_array_equal(a, b)
    assert abs(np.corrcoef(a.T)[0, 1]) < 0.08


@pytest.mark.parametrize("shared", [0.42, 0.46, 0.72, 1.0])
def test_shared_stream_recovers_requested_stereo_correlation(shared: float) -> None:
    spec = _session(shared).segments[0].texture
    assert spec is not None
    rate = 48000
    audio = _texture(rate * 5, rate, spec, 42)
    assert audio.shape == (rate * 5, 2)
    assert np.isfinite(audio).all()

    # Undo the configured equal-power pan before checking the input streams.
    t = np.arange(len(audio)) / rate
    ild = spec.pan_ild_amplitude_db * np.sin(2 * np.pi * t / spec.pan_period_s)
    ratio = 10 ** (ild / 20)
    right_gain = 1 / np.sqrt(1 + ratio**2)
    left = audio[:, 0] / (ratio * right_gain)
    right = audio[:, 1] / right_gain
    assert np.corrcoef(left, right)[0, 1] == pytest.approx(shared, abs=0.015)
    if shared == 1.0:
        np.testing.assert_allclose(left, right, atol=1e-12)


@pytest.mark.parametrize("invalid", [-0.1, 1.001, float("nan"), float("inf")])
def test_invalid_shared_fraction_is_rejected(invalid: float) -> None:
    with pytest.raises(ValueError, match="texture shared_fraction"):
        _session(invalid)


@pytest.mark.parametrize("shared", [None, 0.0, 0.46, 1.0])
def test_sidecar_records_active_texture_sharing(shared: float | None) -> None:
    session = _session(shared)
    metadata = json.loads(json.dumps(sidecar(session, resolve(session))))
    entry = metadata["texture"][0]
    if shared:
        assert entry["shared_fraction"] == shared
    else:
        assert "shared_fraction" not in entry
