#!/usr/bin/env python3
"""Focused load/render checks for two source-specific Focus 18 proposals.

These checks establish reproducible synthesis behavior, NOT acoustic
equivalence to the original privately held excerpts.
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


def test_hl_pairs_keep_fixed_ear_assignments() -> None:
    session = load_session(PRESETS / "focus-18-hl-intro.yaml", total_duration_s=2.0)
    assert len(session.segments[0].groups) == 4
    assert all(g.rotation is None and g.pairs_spec is not None
               for g in session.segments[0].groups)
