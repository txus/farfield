#!/usr/bin/env python3
"""Focused Farfield smoke checks for the revised two-layer F23 core holds.

These establish parseability, opt-in ear gain and deterministic rendering;
they cannot establish source-to-render fidelity without private source audio.
"""
from pathlib import Path

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session
from farfield.timeline import resolve


PRESETS = Path(__file__).resolve().parents[1] / "presets"
NAMES = ("focus-23-ll-intro", "focus-23-ll-free-flow")


@pytest.mark.parametrize("name", NAMES)
def test_focus23_presets_are_best_effort_two_layer_holds(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2)
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert resolve(session).total_samples == 2 * session.sample_rate
    assert len(session.segments[0].groups) == 2
    assert all(g.pairs_spec is not None for g in session.segments[0].groups)
    assert "110/220" in session.notes


@pytest.mark.parametrize("name", NAMES)
def test_focus23_short_synthesis_is_stereo_and_reproducible(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=1)
    first = render_session(session, seed=90210)
    second = render_session(session, seed=90210)
    assert first.shape == (session.sample_rate, 2)
    assert np.isfinite(first).all()
    assert 0 < float(np.max(np.abs(first))) <= 1
    np.testing.assert_array_equal(first, second)


def test_intro_low_pair_right_high_frequency() -> None:
    session = load_session(PRESETS / "focus-23-ll-intro.yaml", total_duration_s=1)
    group = session.segments[0].groups[0]
    assert group.pairs_spec is not None
    pair = group.pairs_spec[0]
    assert pair.kind == "explicit"
    assert pair.left == pytest.approx(49.7431)
    assert pair.right == pytest.approx(50.4928)
    assert group.ear_levels_db == pytest.approx((1.30, -1.30))


def test_free_flow_unverified_right_199hz_member_is_attenuated() -> None:
    session = load_session(PRESETS / "focus-23-ll-free-flow.yaml", total_duration_s=1)
    second = session.segments[0].groups[1]
    assert second.pairs_spec is not None
    assert second.pairs_spec[0].left == pytest.approx(199.2465)
    assert second.ear_levels_db[0] - second.ear_levels_db[1] == pytest.approx(18.0)
    assert "NOT detected persistently" in session.notes


@pytest.mark.parametrize("name", NAMES)
def test_right_trial_keeps_native_gain_and_the_other_channel(name):
    from scripts.audition_focus23_right import variants

    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2)
    trials = dict(variants(session))
    original = render_session(session, seed=90210)
    np.testing.assert_array_equal(trials["baseline"], original)
    for trial in trials.values():
        np.testing.assert_array_equal(trial[:, 0], original[:, 0])
    isolated = original[:, 1] - trials["right-muted"][:, 1]
    assert np.max(np.abs(isolated)) > 0
    freq = np.fft.rfftfreq(len(isolated), 1 / session.sample_rate)
    assert freq[np.abs(np.fft.rfft(isolated)).argmax()] == pytest.approx(200.72, abs=0.26)
    if name.endswith("intro"):
        boosted = trials["right-minus3"][:, 1] - trials["right-muted"][:, 1]
        np.testing.assert_allclose(boosted, isolated * 10 ** (21 / 20), atol=1e-12)
    else:
        assert "right-minus3" not in trials
