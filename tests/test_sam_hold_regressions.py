"""Duration limits and exact phase boundaries in the blocked renderer."""

import numpy as np
import pytest

from farfield.render import render_timeline
from farfield.session import load_session_dict
from farfield.timeline import resolve
from tests.support import load_preset


@pytest.mark.parametrize("name,minimum", [("focus-3", 418), ("attention", 358)])
def test_adjustable_presets_respect_minimum_duration(name, minimum):
    for seconds in (minimum - 18, minimum - 1):
        with pytest.raises(ValueError, match=rf"too short.*minimum duration is {minimum}s"):
            load_preset(name, total_duration_s=seconds)
    for seconds in (minimum, minimum + 1):
        timeline = resolve(load_preset(name, total_duration_s=seconds))
        assert timeline.total_samples == seconds * timeline.sample_rate


def _schedule(*durations, target, emerge=False):
    return resolve(load_session_dict({
        "sample_rate": 8000,
        "segments": [
            {"duration": duration, "overlap": overlap,
             "groups": [{"name": "tone", "beat": 4.0}]}
            for duration, overlap in durations
        ],
        "emerge": emerge,
    }, total_duration_s=target))


def test_fixed_neighbours_and_short_emerge_limit_requested_overlaps():
    timeline = _schedule((2, 10), (4, 20), ("hold", 0),
                         target=8, emerge={"duration": 1})
    assert timeline.total_samples == 8 * 8000
    assert [layer.fade_out_samples for layer in timeline.layers] == [16000, 32000, 8000, 0]


def test_short_holds_recompute_clamped_overlap_before_dividing_remainder():
    # 10 fixed seconds plus three holds, the first fully overlapped.
    # Split the extra sample between the two remaining holds.
    timeline = _schedule((10, 8), ("hold", 0), ("hold", 0), ("hold", 0),
                         target=14 + 1 / 8000)
    assert timeline.total_samples == 14 * 8000 + 1
    assert sorted(layer.n_samples for layer in timeline.layers[1:]) == [16000, 16000, 16001]


def _sam(steps, **extra):
    return {
        "name": "sweep",
        "sam": {"carrier_hz": 300, "rate_hz": 40, "arc_deg": 120,
                "path": "discontinuous", "steps": steps},
        **extra,
    }


@pytest.mark.parametrize("steps", [6, 8])
def test_discontinuous_sam_holds_keep_exact_boundaries_through_overlap(steps):
    def render(segments, block):
        session = load_session_dict({"sample_rate": 48000, "segments": segments})
        return render_timeline(resolve(session), block_samples=block)

    group = _sam(steps)
    single = [{"duration": 2, "groups": [group]}]
    # The second segment starts 1.003 s in, partway through a held step.
    joined = [{"duration": 1.253, "overlap": 0.25, "groups": [group]},
              {"duration": 0.997, "groups": [group]}]
    reference = render(single, 96000)
    for block in (1024, 7997):
        np.testing.assert_allclose(render(single, block), reference, atol=1e-12, rtol=0)
        np.testing.assert_allclose(render(joined, block), reference, atol=1e-12, rtol=0)


def test_two_step_sampling_cannot_silently_cancel_spatial_motion():
    with pytest.raises(ValueError, match="steps"):
        load_session_dict({"segments": [{"duration": 1, "groups": [_sam(2)]}]})


def test_sam_rejects_gate_instead_of_silently_discarding_it():
    group = _sam(6, gate={"rate_hz": 4, "depth": 1, "duty": 0.5})
    with pytest.raises(ValueError, match="gate.*sam"):
        load_session_dict({"segments": [{"duration": 1, "groups": [group]}]})
