#!/usr/bin/env python3
"""Focused load/render checks for two source-specific Focus 18 proposals.

The targets come from the full-track checks. The tests need no private
recordings and make no judgment about the fidelity of the backgrounds.
"""
from pathlib import Path

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session
from farfield.timeline import resolve


PRESETS = Path(__file__).resolve().parents[1] / "presets"
CANDIDATES = ("focus-18-hl-intro", "focus-18-heart-space")


@pytest.mark.parametrize("name", CANDIDATES)
def test_focus18_best_effort_steady_hold(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2.0)
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert resolve(session).total_samples == 2 * session.sample_rate


@pytest.mark.parametrize("name", CANDIDATES)
def test_focus18_deterministic_stereo_render(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2.0)
    first = render_session(session, seed=90210)
    again = render_session(session, seed=90210)
    assert first.shape == (2 * session.sample_rate, 2)
    assert np.isfinite(first).all()
    assert 0.0 < np.max(np.abs(first)) <= 1.0
    np.testing.assert_array_equal(first, again)


def test_heart_space_keeps_rotating_carrier_groups() -> None:
    session = load_session(PRESETS / "focus-18-heart-space.yaml", total_duration_s=2.0)
    assert len(session.segments[0].groups) == 4
    assert all(g.rotation is not None and g.rotation.period_s == 30.0
               for g in session.segments[0].groups)
    texture = session.segments[0].texture
    assert texture is not None and texture.pan_period_s == 7.5


def test_hl_pairs_keep_fixed_ear_assignments() -> None:
    session = load_session(PRESETS / "focus-18-hl-intro.yaml", total_duration_s=2.0)
    assert len(session.segments[0].groups) == 4
    assert all(g.rotation is None and g.pairs_spec is not None
               for g in session.segments[0].groups)


@pytest.mark.parametrize(
    "name, expected_hz",
    [
        ("focus-18-heart-space", [(193.998, 197.999), (244.940, 248.942),
                                  (291.665, 295.665), (365.246, 374.747)]),
        ("focus-18-hl-intro", [(193.998, 197.999), (244.998, 248.998),
                               (291.998, 295.998), (367.247, 376.747)]),
    ],
)
def test_focus18_hold_preserves_full_track_tuning(name, expected_hz):
    """Keep the two tunings distinct even when both have a 9.5 Hz gap."""
    session = load_session(PRESETS / f"{name}.yaml")
    assert len(session.segments) == 1
    groups = session.segments[0].groups
    for group, target in zip(groups, expected_hz, strict=True):
        assert group.pairs_spec is not None and len(group.pairs_spec) == 1
        pair = group.pairs_spec[0]
        # Compare against interpolated one-minute medians within one FFT bin.
        assert (pair.left, pair.right) == pytest.approx(target, abs=1 / 60)
