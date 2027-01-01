"""Parity of the native oscillators with the independent NumPy renderer."""

from dataclasses import replace

import numpy as np
import pytest

from farfield import native
from tests.reference.render import render_timeline as reference
from farfield.session import load_session_dict
from farfield.timeline import resolve
from tests.support import load_preset, preset_names


def _compare(timeline):
    expected = reference(timeline, block_samples=1024)
    output = native.render_timeline(timeline, block_samples=4096)
    # Native phases integrate linear ramps analytically, avoiding the rounding
    # drift of cumsum. Changing native block boundaries must be bit-exact.
    np.testing.assert_allclose(output, expected, rtol=0, atol=1e-9)
    np.testing.assert_array_equal(output, native.render_timeline(timeline, block_samples=229))


@pytest.mark.parametrize("name", preset_names())
def test_every_preset_tonal_layer(name):
    """Compress each segment to a 3000-frame glide with 1000-frame seams."""
    timeline = resolve(load_preset(name))
    starts = sorted({layer.start_sample for layer in timeline.layers})
    layers = tuple(
        replace(layer, start_sample=2000 * starts.index(layer.start_sample),
                n_samples=3000, fade_in_samples=1000, fade_out_samples=1000)
        for layer in timeline.layers
    )
    _compare(replace(timeline, layers=layers, total_samples=2000 * len(starts) + 1000,
                     pink_layers=(), texture_layers=(), swell_layers=()))


def test_modulated_voices_continue_across_overlap():
    group = {
        "name": "motion",
        "high_ear": "left",
        "pairs": [{"center": 220, "beat": {"from": 4.5, "to": 6.5}}],
        "fm": {"rate_hz": 7.3, "deviation_hz": 12, "phase_deg": -42},
        "placement": {"crossfeed_db": -6, "crossfeed_phase_deg": 37,
                      "high_ear_crossfeed_phase_deg": 9},
        "tremolo": {
            "left": {"rate_hz": {"from": 0.7, "to": 1.4}, "depth": 0.5},
            "right": {"rate_hz": 3.2, "depth": 0.7},
        },
        "gate": {"rate_hz": {"from": 3.2, "to": 9.5}, "depth": 0.9,
                 "duty": 0.45, "edge_ms": 8},
    }
    _compare(resolve(load_session_dict({
        "sample_rate": 8000,
        "segments": [
            {"duration": 1.253, "overlap": 0.25, "groups": [group]},
            {"duration": 0.997, "groups": [group]},
        ],
    })))


@pytest.mark.parametrize("steps", [6, 8])
def test_sam_exact_step_handoff(steps):
    group = {
        "name": "sweep",
        "sam": {"carrier_hz": 300, "rate_hz": 40, "arc_deg": 120,
                "path": "discontinuous", "steps": steps},
    }
    joined = resolve(load_session_dict({
        "sample_rate": 48000,
        "segments": [
            {"duration": 1.253, "overlap": 0.25, "groups": [group]},
            {"duration": 0.997, "groups": [group]},
        ],
    }))
    single = resolve(load_session_dict({
        "sample_rate": 48000, "segments": [{"duration": 2, "groups": [group]}],
    }))
    np.testing.assert_allclose(native.render_timeline(joined, block_samples=257),
                               reference(single), rtol=0, atol=1e-12)


def test_one_frame_glide_and_colliding_fades():
    timeline = resolve(load_session_dict({
        "sample_rate": 8000,
        "segments": [{"duration": 1, "groups": [{
            "name": "tone", "beat": {"from": 2, "to": 5},
        }]}],
    }))
    layer, = timeline.layers
    _compare(replace(timeline, total_samples=1001, layers=(
        replace(layer, n_samples=1),
        replace(layer, start_sample=1, n_samples=1000,
                fade_in_samples=901, fade_out_samples=780),
    )))
