#!/usr/bin/env python3
"""Check the two Access Channel holds using only synthetic audio."""

from dataclasses import replace

import numpy as np
import pytest

from farfield.render import render_session
from farfield.timeline import resolve
from tests.support import load_preset

SC1 = "focus-11-synccreation-1-0"
SC2 = "focus-11-synccreation-2-0"


@pytest.mark.parametrize(
    "name, pitches",
    [
        (SC1, [
            49.7496, 49.9997, 50.4996, 99.2492, 100.7491,
            197.9985, 201.9985, 256.9981, 260.9981, 297.9978, 301.9978,
            396.2472, 403.7471,
        ]),
        (SC2, [
            49.6633, 49.7975, 49.9316, 50.0659, 50.2002, 50.3344, 50.4686,
            50.6027, 50.7370, 99.1923, 99.3265, 100.6688, 100.8029,
            197.9817, 202.0087, 257.0409, 260.9334, 261.0676, 297.9795,
            302.0062, 396.2321, 403.7487,
        ]),
    ],
)
def test_edition_specific_shared_lines(name, pitches):
    session = load_preset(name)
    assert session.name == name
    assert resolve(session).total_samples == 240 * session.sample_rate
    segment, = session.segments
    fixed = [g for g in segment.groups if g.sam is None and g.fm is None]
    assert len(segment.groups) == len(pitches) + (0 if name == SC1 else 3)
    assert all(g.harmonics == (1.0,) and g.tremolo is None for g in fixed)
    assert all(len(g.pairs_spec) == 1 for g in fixed)
    # Each pitch goes to both ears, including the 396/404 Hz pair.
    assert sorted(g.pairs_spec[0].mono for g in fixed) == pitches


@pytest.mark.parametrize("name", [SC1, SC2])
def test_adjustable_stereo_hold(name):
    session = load_preset(name, total_duration_s=1.0)
    audio = render_session(session, seed=90210)
    assert audio.shape == (44100, 2)
    assert np.isfinite(audio).all()
    assert 0.0 < np.abs(audio).max() < 1.0
    assert not np.array_equal(audio[:, 0], audio[:, 1])
    np.testing.assert_array_equal(audio, render_session(session, seed=90210))


@pytest.mark.parametrize(
    "group_name, carrier, polarity, flank_db",
    [
        ("shared_fm_257", 256.87, 1, -12.42),
        ("opposing_sam_324", 323.63, -1, -10.40),
        ("opposing_sam_385", 384.87, -1, -8.53),
    ],
)
def test_sc2_modulation_in_rendered_audio(group_name, carrier, polarity, flank_db):
    # Isolate one group so neither noise nor nearby shared lines can mask it.
    session = load_preset(SC2, total_duration_s=1.0)
    segment, = session.segments
    group = next(g for g in segment.groups if g.name == group_name)
    isolated = replace(segment, groups=(group,), pink=None, texture=None)
    audio = render_session(replace(session, segments=(isolated,), edge_fade_s=0.0))

    time = np.arange(len(audio)) / session.sample_rate
    window = np.hanning(len(audio))

    def project(hz):
        return (window * np.exp(-2j * np.pi * hz * time)) @ audio

    center = project(carrier)
    assert abs(center[0]) > 0 and center[1] / center[0] == pytest.approx(1.0)
    lower, upper = project(carrier - 40), project(carrier + 40)
    # Both phase-like models have opposite-signed first-order coefficients.
    closure = lower[0] * upper[0] / center[0] ** 2
    assert closure / abs(closure) == pytest.approx(-1.0, abs=1e-5)
    for flank in (lower, upper):
        ratio_db = 20 * np.log10(abs(flank[0] / center[0]))
        assert ratio_db == pytest.approx(flank_db, abs=0.03)
        assert flank[1] / flank[0] == pytest.approx(polarity, abs=1e-5)
