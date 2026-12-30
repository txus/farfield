"""Fixed channel offsets apply to a whole non-SAM group before normalization."""

import numpy as np
import pytest

from farfield.cli import describe_lines
from farfield.render import render_timeline, sidecar
from farfield.session import load_session_dict
from farfield.timeline import resolve


def _session(**group):
    return load_session_dict({
        "name": "levels",
        "segments": [{"duration": 1, "groups": [{"name": "A", **group}]}],
    })


@pytest.mark.parametrize("levels", [{}, {"left": 0}, {"right": -2}])
def test_sam_cannot_silently_ignore_ear_levels(levels):
    sam = {"carrier_hz": 300, "rate_hz": 40, "arc_deg": 180}
    with pytest.raises(ValueError, match="ear_levels_db.*sam"):
        _session(sam=sam, ear_levels_db=levels)


@pytest.mark.parametrize("bad", [
    None, [2, -2], {"centre": 1}, {"right": True}, {"left": None},
    {"left": -24.1}, {"right": 24.1}, {"left": float("nan")}, {"right": float("inf")},
])
def test_invalid_offsets(bad):
    with pytest.raises(ValueError, match="ear_levels_db"):
        _session(beat=4, ear_levels_db=bad)


@pytest.mark.parametrize("tone", [
    {"beat": 4, "pairs": 1},
    {"pairs": [{"mono": 200}]},
])
def test_zero_offsets_preserve_samples_description_and_sidecar(tone):
    original = _session(**tone)
    explicit = _session(**tone, ear_levels_db={"left": 0, "right": 0})
    a, b = resolve(original), resolve(explicit)
    np.testing.assert_array_equal(render_timeline(a), render_timeline(b))
    assert describe_lines(original, a) == describe_lines(explicit, b)
    assert sidecar(original, a) == sidecar(explicit, b)


@pytest.mark.parametrize("tone", [
    {"beat": 4, "pairs": 1},
    {"pairs": [{"mono": 200}, {"mono": 250}]},
])
def test_channel_offsets_in_audio_and_description(tone):
    reference = render_timeline(resolve(_session(**tone)))
    session = _session(**tone, ear_levels_db={"left": 6, "right": -3})
    timeline = resolve(session)
    expected = reference * 10 ** (np.array([6.0, -3.0]) / 20)
    np.testing.assert_allclose(render_timeline(timeline), expected, atol=1e-12)
    description = "\n".join(describe_lines(session, timeline))
    rows = 1 if isinstance(tone["pairs"], int) else len(tone["pairs"])
    assert description.count("ear offsets L +6.00 dB / R -3.00 dB") == rows


def test_unspecified_ear_defaults_to_unity():
    group = _session(beat=4, ear_levels_db={"right": -24}).segments[0].groups[0]
    assert group.ear_levels_db == (0, -24)
