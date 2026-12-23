#!/usr/bin/env python3
"""Focused smoke checks for F21 source-specific, unverified steady holds.

These assert parseability, declared carrier configuration and deterministic
short synthesis only. They do NOT establish a match to private source audio.
"""
from pathlib import Path

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session
from farfield.timeline import resolve


PRESET_DIR = Path(__file__).resolve().parents[1] / "presets"
NAMES = (
    "focus-21-gv-intro",
    "focus-21-gv-free-flow",
    "focus-21-x27-free-flow",
)
EXPECTED_THETA = {
    "focus-21-gv-intro": (
        (202.19289, 198.27040),
        (254.67401, 250.22056),
        (301.85196, 298.07606),
    ),
    "focus-21-gv-free-flow": (
        (198.09323, 202.01417),
        (250.00792, 254.45744),
        (297.81068, 301.58313),
    ),
    "focus-21-x27-free-flow": (
        (197.97382, 201.97303),
        (247.96993, 251.96844),
        (297.96208, 301.96137),
    ),
}


@pytest.mark.parametrize("name", NAMES)
def test_focus21_profiles_are_registered_steady_holds(name: str) -> None:
    session = load_session(PRESET_DIR / f"{name}.yaml", total_duration_s=2)
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert resolve(session).total_samples == 2 * session.sample_rate


@pytest.mark.parametrize("name", NAMES)
def test_focus21_source_specific_theta_pair_polarity(name: str) -> None:
    session = load_session(PRESET_DIR / f"{name}.yaml", total_duration_s=2)
    by_name = {group.name: group for group in session.segments[0].groups}
    for family, expected in zip(
        ("theta200", "theta250", "theta300"), EXPECTED_THETA[name]
    ):
        group = by_name[family]
        assert group.pairs_spec is not None
        pair = group.pairs_spec[0]
        assert pair.kind == "explicit"
        assert pair.left == pytest.approx(expected[0], abs=1e-5)
        assert pair.right == pytest.approx(expected[1], abs=1e-5)


@pytest.mark.parametrize("name", NAMES)
def test_focus21_short_render_is_finite_and_seeded(name: str) -> None:
    session = load_session(PRESET_DIR / f"{name}.yaml", total_duration_s=2)
    one = render_session(session, seed=90210)
    two = render_session(session, seed=90210)
    assert one.shape == (2 * session.sample_rate, 2)
    assert np.isfinite(one).all()
    assert np.max(np.abs(one)) > 0.0
    np.testing.assert_array_equal(one, two)
