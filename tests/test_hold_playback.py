"""The registered holds must work on both native entry points."""
import numpy as np
import pytest

from farfield.native import BedStream, Stream
from tests.support import BEST_EFFORT, load_preset


@pytest.mark.parametrize("name", BEST_EFFORT)
@pytest.mark.parametrize("reader", [Stream, BedStream])
def test_hold_survives_native_fft_hops_and_host_buffer_sizes(name, reader):
    session = load_preset(name)
    with reader(session, seed=51) as reference:
        whole = reference.read(33031)
    with reader(session, seed=51) as player:
        parts = [player.read(n) for n in (257, 16127, 1, 16383, 263)]
    np.testing.assert_array_equal(np.concatenate(parts), whole)
    assert whole.shape == (33031, 2)
    assert np.isfinite(whole).all()
    assert np.any(whole[:, 0]) and np.any(whole[:, 1])

