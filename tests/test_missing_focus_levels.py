#!/usr/bin/env python3
"""One-source-group-per-level Farfield candidate and opt-in DSP tests.

All test signals are synthesized. Private original recordings are never
needed by the parser/renderer test suite, and tests do not claim source
fidelity or independent physiological effects.
"""
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from farfield.render import render_session
from farfield.session import load_session, load_session_dict
from farfield.timeline import resolve

PRESET_DIR = Path(__file__).resolve().parents[1] / "presets"
SUSTAINED = (
    "focus-25", "focus-27", "focus-34-35", "focus-34-45", "focus-49"
)
ALL = (*SUSTAINED, "focus-42")


def load(name: str, duration_s: float = 2.0):
    return load_session(PRESET_DIR / f"{name}.yaml", total_duration_s=duration_s)


@pytest.mark.parametrize("name", ALL)
def test_new_profiles_are_explicitly_unverified(name: str) -> None:
    session = load(name)
    assert session.name == name
    assert session.fidelity == "best-effort"
    assert "unverified" in session.title.lower()
    assert "best-effort" in session.notes.lower()
    assert session.emerge is None
    assert session.sample_rate == 44100


@pytest.mark.parametrize("name", SUSTAINED)
def test_source_group_sustained_profile_renders_deterministically(name: str) -> None:
    session = load(name)
    assert resolve(session).total_samples == 2 * session.sample_rate
    a = render_session(session, seed=90210)
    b = render_session(session, seed=90210)
    assert a.shape == (2 * session.sample_rate, 2)
    assert np.isfinite(a).all()
    assert 0.0 < float(np.max(np.abs(a))) < 1.0
    np.testing.assert_array_equal(a, b)


def test_focus25_additional_pair_is_not_mislabeled_a_new_beat() -> None:
    session = load("focus-25")
    groups = {group.name: group for group in session.segments[0].groups}
    added = groups["focus25_associated_502_506"].pairs_spec[0]
    assert added.kind == "explicit"
    assert added.left == pytest.approx(501.94)
    assert added.right == pytest.approx(505.94)
    assert len(groups["inherited_upper_theta_triad"].pairs_spec) == 3


def test_focus27_additional_pair_is_distinct_from_inherited_focus25() -> None:
    session = load("focus-27")
    groups = {group.name: group for group in session.segments[0].groups}
    added = groups["focus27_associated_398_402"].pairs_spec[0]
    assert added.left == pytest.approx(397.94)
    assert added.right == pytest.approx(401.94)
    assert len(groups["inherited_upper_theta_triad"].pairs_spec) == 3


def test_focus34_35_odd_harmonics_are_mono_and_right_weighted() -> None:
    session = load("focus-34-35")
    group_list = session.segments[0].groups
    assert len(group_list) == 7
    assert all(group.pairs_spec[0].kind == "mono" for group in group_list)
    assert all(group.ear_levels_db[0] < group.ear_levels_db[1] for group in group_list)


def test_focus34_45_is_genuinely_noise_only() -> None:
    session = load("focus-34-45")
    assert session.segments[0].groups == ()
    assert session.segments[0].pink is not None
    assert session.segments[0].pink.stereo_mode == "independent"


def test_opt_in_ambient_only_preserves_legacy_group_validation() -> None:
    bed = {"level_db": -10.0, "stereo": {"mode": "static", "interaural_delay_us": 0}}
    minimal = {"name": "ambient", "segments": [{"duration": "0:02", "groups": [], "bed": bed}]}
    with pytest.raises(ValueError, match="at least one group"):
        load_session_dict(minimal)
    minimal["segments"][0]["ambient_only"] = True
    parsed = load_session_dict(minimal)
    assert parsed.segments[0].groups == ()
    assert parsed.segments[0].pink is not None

    # A waveform-free segment cannot silently contain tones or omit its bed.
    minimal["segments"][0]["groups"] = [{"name": "tone", "pairs": [{"mono": 100.0}]}]
    with pytest.raises(ValueError, match="ambient_only"):
        load_session_dict(minimal)
    minimal["segments"][0]["groups"] = []
    del minimal["segments"][0]["bed"]
    with pytest.raises(ValueError, match="bed"):
        load_session_dict(minimal)


def test_focus42_segment_schedule_preserves_polarity_changes() -> None:
    session = load("focus-42")
    assert len(session.segments) == 3
    assert resolve(session).total_samples == 1160 * session.sample_rate
    for index, sign in enumerate((1, -1, 1)):
        segment = session.segments[index]
        bands = segment.pink.correlated_bands
        high = [x for x in bands if x[0] == 8000.0 and x[1] == 16000.0][0]
        assert high[3] == sign

        # Render the exact stored segment's DSP in a short duration to test
        # polarity without allocating the entire 19-minute source timeline.
        short = replace(session, segments=(replace(segment, duration_s=2.0,
                                                 overlap_s=0.0),))
        audio = render_session(short, seed=3400 + index)
        assert audio.shape == (2 * session.sample_rate, 2)
        f = np.fft.rfftfreq(audio.shape[0], 1 / session.sample_rate)
        spectrum = np.fft.rfft(audio, axis=0)
        mask = (f >= 500) & (f <= 1500)
        left, right = spectrum[mask, 0], spectrum[mask, 1]
        corr = np.real(np.vdot(left, right)) / (
            np.linalg.norm(left) * np.linalg.norm(right) + 1e-30
        )
        assert sign * corr > 0.6


def test_focus49_has_no_claimed_binaural_difference() -> None:
    session = load("focus-49")
    assert all(pair.kind == "mono" for group in session.segments[0].groups
               for pair in group.pairs_spec)
    shared = session.segments[0].pink.correlated_bands
    assert any(lo == 20.0 and hi == 2000.0 and fraction >= 0.99
               for lo, hi, fraction, polarity in shared)
