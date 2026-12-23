#!/usr/bin/env python3
"""Focused parser and synthesis checks for provisional Focus 23 presets.

These are not acceptance tests against the private original recordings.
"""
from pathlib import Path

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session, load_session_dict
from farfield.timeline import resolve


PRESETS = Path(__file__).resolve().parents[1] / "presets"
NAMES = ("focus-23-ll-intro", "focus-23-ll-free-flow")


@pytest.mark.parametrize("name", NAMES)
def test_focus23_presets_are_best_effort_steady_holds(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=2)
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert resolve(session).total_samples == 2 * session.sample_rate
    assert len(session.segments[0].groups) == 6


@pytest.mark.parametrize("name", NAMES)
def test_focus23_short_synthesis_is_stereo_and_reproducible(name: str) -> None:
    session = load_session(PRESETS / f"{name}.yaml", total_duration_s=1)
    first = render_session(session, seed=90210)
    second = render_session(session, seed=90210)
    assert first.shape == (session.sample_rate, 2)
    assert np.isfinite(first).all()
    assert 0 < float(np.max(np.abs(first))) <= 1
    np.testing.assert_array_equal(first, second)


def test_focus23_intro_low_pair_has_right_high_frequency() -> None:
    session = load_session(PRESETS / "focus-23-ll-intro.yaml", total_duration_s=1)
    group = session.segments[0].groups[0]
    assert group.pairs_spec is not None
    pair = group.pairs_spec[0]
    assert pair.kind == "explicit"
    assert pair.left == pytest.approx(49.7431)
    assert pair.right == pytest.approx(50.4928)
    assert group.ear_levels_db == pytest.approx((1.30, -1.30))


def test_focus23_free_flow_low_pair_right_member_is_attenuated() -> None:
    session = load_session(PRESETS / "focus-23-ll-free-flow.yaml", total_duration_s=1)
    group = session.segments[0].groups[0]
    assert group.ear_levels_db == pytest.approx((6.50, -6.50))


def test_ear_level_offsets_change_left_right_gain_without_rewriting_frequency() -> None:
    def params(ear_levels: dict[str, float]) -> dict:
        return {
            "name": "ear-gain-test",
            "sample_rate": 44100,
            "segments": [{
                "duration": "0:01",
                "groups": [{
                    "name": "tone", "pairs": [{"mono": 100.0}],
                    "ear_levels_db": ear_levels,
                }],
            }],
        }
    session = load_session_dict(params({"left": -3.0, "right": 3.0}))
    audio = render_session(session, seed=1)
    rms = np.sqrt(np.mean(audio * audio, axis=0))
    assert float(20 * np.log10(rms[0] / rms[1])) == pytest.approx(-6.0, abs=.001)
    assert session.segments[0].groups[0].ear_levels_db == (-3.0, 3.0)


def test_ear_gain_defaults_preserve_original_output() -> None:
    base = {
        "name": "unchanged-with-zero-ear-gains",
        "sample_rate": 44100,
        "segments": [{"duration": "0:01", "groups": [{"name": "tone", "pairs": [{"mono": 100.0}]}]}],
    }
    explicit = {
        **base,
        "segments": [{"duration": "0:01", "groups": [{
            "name": "tone", "pairs": [{"mono": 100.0}],
            "ear_levels_db": {"left": 0.0, "right": 0.0},
        }]}],
    }
    np.testing.assert_array_equal(
        render_session(load_session_dict(base), seed=1),
        render_session(load_session_dict(explicit), seed=1),
    )


@pytest.mark.parametrize("offset", [{"left": 25.0}, {"right": float("nan")}, "invalid"])
def test_invalid_ear_offsets_rejected(offset: object) -> None:
    raw = {
        "name": "invalid",
        "segments": [{"duration": "0:01", "groups": [{
            "name": "tone", "pairs": [{"mono": 100.0}],
            "ear_levels_db": offset,
        }]}],
    }
    with pytest.raises(ValueError, match="ear_levels_db"):
        load_session_dict(raw)
