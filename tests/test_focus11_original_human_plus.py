#!/usr/bin/env python3
"""Check the Original Human Plus hold using synthetic audio only."""

import numpy as np

from farfield.render import render_session
from farfield.timeline import resolve
from tests.support import load_preset


NAME = "focus-11-original-human-plus"
PAIRS = [(108.33, 106.76), (167.36, 171.36), (412.39, 405.00)]


def test_three_fixed_ear_pairs_and_moving_background():
    session = load_preset(NAME)
    assert session.name == NAME
    assert resolve(session).total_samples == 240 * session.sample_rate
    segment, = session.segments
    assert len(segment.groups) == len(PAIRS)
    for group, expected in zip(segment.groups, PAIRS):
        pair, = group.pairs_spec
        assert (pair.left, pair.right) == expected
        assert group.harmonics == (1.0,)
        assert group.rotation is None and group.sam is None and group.fm is None
    assert segment.texture.band_hz == (180.0, 395.0)
    assert segment.texture.pan_period_s == 12.07


def test_short_hold_is_reproducible():
    session = load_preset(NAME, total_duration_s=1.0)
    audio = render_session(session, seed=90210)
    assert audio.shape == (44100, 2)
    assert np.isfinite(audio).all()
    assert 0.0 < np.abs(audio).max() < 1.0
    np.testing.assert_array_equal(audio, render_session(session, seed=90210))


def test_ear_dominance_and_background_in_the_complete_mix():
    session = load_preset(NAME, total_duration_s=28.0)
    rate = session.sample_rate
    audio = render_session(session, seed=90210)[2 * rate:-2 * rate]
    spectrum = np.abs(np.fft.rfft(audio * np.hanning(len(audio))[:, None], axis=0))
    for pair in PAIRS:
        for ear, frequency in enumerate(pair):
            k = round(frequency * len(audio) / rate)
            assert spectrum[k, ear] > 4 * spectrum[k, 1 - ear]
            assert spectrum[k, ear] == spectrum[k - 2:k + 3, ear].max()

    # The moving layer should change band balance through both cycles.
    frames = audio.reshape(-1, rate // 2, 2)
    windowed = frames * np.hanning(rate // 2)[None, :, None]
    band = np.fft.rfft(windowed, axis=1)[:, 90:198, :]
    power = np.sum(np.abs(band) ** 2, axis=1)
    balance = 10 * np.log10(power[:, 0] / power[:, 1])
    time = 2.25 + np.arange(len(frames)) / 2
    expected = np.sin(2 * np.pi * time / 12.07)
    assert np.corrcoef(balance, expected)[0, 1] > 0.8
    assert balance.min() < 0 < balance.max()
