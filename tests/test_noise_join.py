#!/usr/bin/env python3
"""Check the Heart Space noise bed across correlated-band FFT joins."""

from dataclasses import replace

import numpy as np
import pytest

from farfield.native import BedStream, Stream, render_timeline
from farfield.session import load_session_dict
from farfield.timeline import PinkLayer, Timeline


BED = {'algorithm': 'fft',
 'color': 'brown',
 'level_db': 10.4,
 'shape': {'peak_hz': 65.9, 'rise_db_per_decade': 23.6, 'fall_db_per_decade': -29.0},
 'surf': {'rate_hz': 0.1333333333, 'depth': 0.16, 'phase_deg': 61.3},
 'stereo': {'mode': 'independent',
            'interaural_level_db': 0.0,
            'correlated_bands': [{'band_hz': [20.0, 60.0], 'shared_fraction': 0.95},
                                 {'band_hz': [60.0, 120.0], 'shared_fraction': 0.88},
                                 {'band_hz': [120.0, 180.0], 'shared_fraction': 0.74},
                                 {'band_hz': [180.0, 230.0], 'shared_fraction': 0.59},
                                 {'band_hz': [230.0, 320.0], 'shared_fraction': 0.5},
                                 {'band_hz': [320.0, 420.0], 'shared_fraction': 0.31},
                                 {'band_hz': [420.0, 800.0],
                                  'shared_fraction': 0.3,
                                  'shared_polarity': -1},
                                 {'band_hz': [800.0, 1400.0],
                                  'shared_fraction': 0.26,
                                  'shared_polarity': -1}]}}


def _heart_space():
    """The actual 48 kHz bed settings without a dependency on a preset."""
    return load_session_dict({
        "name": "join",
        "sample_rate": 48000,
        "segments": [{"duration": 65, "groups": [{"name": "g", "pairs": [{"mono": 200}]}],
                      "bed": BED}],
    })


def test_heart_space_join_and_signed_band_correlations() -> None:
    session = _heart_space()
    spec = session.segments[0].pink
    assert spec is not None and spec.correlated_bands
    rate = session.sample_rate
    n = 65 * rate
    layer = PinkLayer(spec, 0, n, 0, 0)
    bed = render_timeline(Timeline(rate, n, (), (layer,)), seed=72)

    # Cover the original 60 s seam plus every native overlap boundary.
    # A discontinuous restart has a much larger step than shaped noise.
    steps = np.abs(np.diff(bed, axis=0))
    reference = steps[:59 * rate - 1].max(axis=0)
    join = steps[59 * rate - 1:60 * rate]
    assert np.all(join.max(axis=0) < 1.5 * reference)

    hop_steps = steps[16384 - 1::16384]
    assert np.all(hop_steps.max(axis=0) < 1.5 * reference)

    # Normalized real cross-power preserves the sign of each band.
    around_join = bed[57 * rate:63 * rate]
    frequencies = np.fft.rfftfreq(len(around_join), 1.0 / rate)
    spectrum = np.fft.rfft(around_join, axis=0)
    for low, high, fraction, polarity in spec.correlated_bands:
        left, right = spectrum[(frequencies >= low) & (frequencies < high)].T
        norm = np.linalg.norm(left) * np.linalg.norm(right)
        correlation = np.vdot(left, right).real / norm
        assert correlation == pytest.approx(polarity * fraction, abs=0.1)


@pytest.mark.parametrize("seconds", [60, 119])
def test_correlated_bands_one_sample_past_join(seconds: int) -> None:
    # A lower rate keeps these repeated renders cheap and covers every band.
    rate = 4096
    count = seconds * rate + 1
    spec = _heart_space().segments[0].pink
    assert spec is not None
    layer = PinkLayer(spec, 0, count, 0, 0)
    plan = Timeline(rate, count, (), (layer,))
    bed = render_timeline(plan, seed=15)
    assert bed.shape == (count, 2)
    assert np.isfinite(bed).all()
    steps = np.abs(np.diff(bed, axis=0))
    assert np.all(steps[-rate:].max(axis=0) < 1.5 * steps[:-rate].max(axis=0))
    again = render_timeline(plan, seed=15, block_samples=257)
    np.testing.assert_array_equal(bed, again)


def test_signed_quick_play_matches_finite_after_attack() -> None:
    session = _heart_space()
    # Quick Play authors a 20-minute section. Match the finite layer length
    # because the surf normalization depends on the authored duration.
    section = replace(session.segments[0], duration_s=1200)
    session = replace(session, segments=(section,), emerge=None)
    hop = 16384
    with Stream(session, seed=123) as finite, BedStream(session, seed=123) as live:
        expected = finite.read(6 * hop + 1)
        first = live.read(hop - 1)
        live.set_hold(5)
        boundary = live.read(2)
        live.set_hold(None)
        actual = np.vstack((first, boundary, live.read(len(expected) - live.position)))

    assert np.any(expected) and np.isfinite(actual).all()
    assert not actual[0].any()
    # The standalone bed has a 30 ms attack. Later PCM must match even
    # with hold changes and different buffer boundaries.
    np.testing.assert_array_equal(actual[2048:], expected[2048:])
