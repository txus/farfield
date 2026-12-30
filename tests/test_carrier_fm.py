#!/usr/bin/env python3
"""Synthetic signal and metadata checks for per-group carrier FM."""

import json

import numpy as np
import pytest

from farfield.render import render_session, render_timeline, sidecar
from farfield.session import load_session_dict
from farfield.timeline import resolve


def _session(fm, pair=None):
    return load_session_dict({
        "name": "mono-frequency-modulation", "sample_rate": 8000,
        "segments": [{"duration": 2, "groups": [{
            "name": "fm-control", "harmonics": [1.0],
            "pairs": [pair or {"mono": 500.0}], "fm": fm,
        }]}],
    })


def test_opt_in_carrier_fm_has_antiphase_sidebands():
    session = _session({"rate_hz": 40.0, "deviation_hz": 25.0})
    audio = render_session(session)
    assert audio.shape == (2 * session.sample_rate, 2)
    np.testing.assert_array_equal(audio[:, 0], audio[:, 1])
    spectrum = np.fft.rfft(audio[:, 0] * np.hanning(len(audio)))
    freqs = np.fft.rfftfreq(len(audio), 1.0 / session.sample_rate)
    center, lo, hi = [spectrum[np.argmin(abs(freqs - hz))] for hz in (500, 460, 540)]
    for sideband in (lo, hi):
        assert -15.0 < 20.0 * np.log10(abs(sideband / center)) < -6.0
    # FM first-order sidebands carry opposite algebraic signs (unlike AM).
    phase_closure = np.angle(lo * hi / (center * center), deg=True)
    assert abs(phase_closure) > 120.0


def test_fm_preserves_phase_across_blocks_and_reports_resolved_parameters():
    fm = {"rate_hz": 42.0, "deviation_hz": 10.0, "phase_deg": 36.0}
    session = _session(fm)
    timeline = resolve(session)
    audio = render_timeline(timeline, block_samples=997)
    np.testing.assert_allclose(audio, render_timeline(timeline), atol=1e-9, rtol=0)
    payload = json.loads(json.dumps(sidecar(session, timeline)))
    assert payload["layers"][0]["fm"] == fm
    plain = _session(None)
    assert "fm" not in sidecar(plain, resolve(plain))["layers"][0]


@pytest.mark.parametrize("offset, coherent", [(0, True), (90, False)])
def test_overlapping_fm_layers_require_matching_modulation(offset, coherent):
    group = {"name": "tone", "pairs": [{"mono": 300.0}]}
    fm = {"rate_hz": 40.0, "deviation_hz": 25.0}
    session = load_session_dict({
        "name": "seam",
        "segments": [
            {"duration": 2, "overlap": 1, "groups": [{**group, "fm": fm}]},
            {"duration": 2, "groups": [{**group, "fm": {**fm, "phase_deg": offset}}]},
        ],
    })
    outgoing, incoming = resolve(session).layers
    assert outgoing.coherent_fade_out is coherent
    assert incoming.coherent_fade_in is coherent


@pytest.mark.parametrize("bad", [
    {"rate_hz": 0}, {"deviation_hz": 201}, {"phase_deg": float("nan")},
    {"unknown": 1},
])
def test_invalid_fm_is_rejected(bad):
    with pytest.raises(ValueError, match="fm"):
        _session({"rate_hz": 40.0, "deviation_hz": 25.0, **bad})


@pytest.mark.parametrize("frequency, reason", [
    (24.0, "negative frequency"), (1480.0, "fusion ceiling"),
])
def test_fm_excursion_is_included_in_carrier_validation(frequency, reason):
    with pytest.raises(ValueError, match=reason):
        pair = {"left": frequency, "right": frequency + 4.0}
        render_session(_session({"rate_hz": 40.0, "deviation_hz": 25.0}, pair))


def test_sam_group_rejects_fm():
    with pytest.raises(ValueError, match="sam group cannot also use carrier fm"):
        load_session_dict({
            "name": "invalid",
            "segments": [{"duration": 1, "groups": [{
                "name": "sam",
                "sam": {"carrier_hz": 300.0, "rate_hz": 40.0, "arc_deg": 180.0},
                "fm": {"rate_hz": 40.0, "deviation_hz": 25.0},
            }]}],
        })
