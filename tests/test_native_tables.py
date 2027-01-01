"""Cross-layer native plan and pull-boundary regressions, using synthetic data."""
import struct

import numpy as np
import pytest

from farfield.native import BedStream, Stream, compile_bed, compile_plan
from farfield.session import load_session_dict


def _session():
    independent = {
        "algorithm": "fft", "color": "pink", "level_db": -18,
        "stereo": {"mode": "independent", "interaural_level_db": 0,
                   "correlated_bands": [{"band_hz": [100, 500], "shared_fraction": 0.75}]},
    }
    spectrum = {
        "spectrum": {
            "density_db": [[100, -55, -55], [1500, -55, -55]],
            "period_s": 5, "motion": [[100, 600, 1, 1, 2, 0, 180]],
        }
    }
    swells = {
        "period_s": 1,
        "events": [{
            "window_s": [0.5, 0.75, 1.25, 1.5],
            "tones": [{"hz": 237, "peaks_db": [-12, -18], "right_phase_deg": 90}],
        }],
    }
    section = {"duration": "0:02", "groups": [{"name": "tone", "pairs": [{"mono": 100}]}]}
    return load_session_dict({
        "name": "synthetic", "sample_rate": 8000, "segments": [
            {**section, "overlap": 0.25, "bed": independent},
            {**section, "bed": spectrum, "tonal_swells": swells},
        ]
    })


@pytest.mark.parametrize("bed", [False, True])
def test_mixed_layers_are_invariant_to_pull_boundaries(bed):
    session = _session()
    plan = compile_bed(session, segment=1) if bed else compile_plan(session)
    reader = BedStream if bed else Stream
    with reader(plan, seed=17) as whole, reader(plan, seed=17) as blocks:
        expected = whole.read(40000)
        actual = np.concatenate([blocks.read(n) for n in (1, 511, 4000, 9501, 123, 25864)])
        assert len(expected) == (40000 if bed else 30000)
        assert np.isfinite(expected).all() and np.any(expected[:, 1])
        np.testing.assert_array_equal(actual, expected)


@pytest.mark.parametrize("bed", [False, True])
def test_reject_invalid_table_records(bed):
    session = _session()
    plan = compile_bed(session, segment=1) if bed else compile_plan(session)
    reader = BedStream if bed else Stream
    _, _, rate, tones, layers, _, _ = struct.unpack_from("<4sIIIIIQ", plan)
    assert layers == (2 if bed else 3)
    spectrum = 32 + 8 * (41 * tones + 24 * (layers - 2))
    broken = [plan[:-1], plan + b"\0"]
    for offset, value in ((spectrum + 21 * 8, 2.5), (-4 * 8, rate / 2), (-8, np.nan)):
        altered = bytearray(plan)
        struct.pack_into("<d", altered, offset, value)
        broken.append(bytes(altered))
    for payload in broken:
        with pytest.raises(ValueError, match="rejected plan"):
            reader(payload)
