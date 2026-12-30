#!/usr/bin/env python3
"""Check the Heart Space noise bed across correlated-band FFT joins."""

import numpy as np
import pytest

from farfield.noise import render_bed
from farfield.session import load_session_dict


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
    bed = render_bed(65 * rate, rate, spec, np.random.default_rng(72))

    # This seed used to have a 5.9x outlier on the right at exactly 60 s.
    # Include both edges of the overlap so moving the click also fails.
    steps = np.abs(np.diff(bed, axis=0))
    reference = steps[:59 * rate - 1].max(axis=0)
    join = steps[59 * rate - 1:60 * rate]
    assert np.all(join.max(axis=0) < 1.5 * reference)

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
    bed = render_bed(count, rate, spec, np.random.default_rng(15))
    assert bed.shape == (count, 2)
    assert np.isfinite(bed).all()
    steps = np.abs(np.diff(bed, axis=0))
    assert np.all(steps[-rate:].max(axis=0) < 1.5 * steps[:-rate].max(axis=0))
    again = render_bed(count, rate, spec, np.random.default_rng(15))
    np.testing.assert_array_equal(bed, again)
