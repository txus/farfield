"""Regression cases for sub-Hz carrier spacing and short visualizer inputs."""

import base64

import numpy as np
import pytest

from farfield.analysis import goertzel_track
from farfield.render import render_session
from farfield.session import load_session_dict
from farfield.timeline import resolve
from farfield.viz import build_payload, render_html


def _payload(pairs, seconds, rate=48000, **settings):
    group = {"name": "pair", "pairs": pairs, "harmonics": [1.0], **settings}
    session = load_session_dict({
        "name": "meter", "sample_rate": rate, "output": {"edge_fade_s": 0},
        "segments": [{"duration": seconds, "groups": [group]}],
    })
    return build_payload(session, resolve(session), render_session(session))


@pytest.mark.parametrize("rate", [44100, 48000])
def test_voyager_meters_distinguish_ears_and_keep_display_cadence(rate):
    payload = _payload([{"left": 49.18, "right": 48.81}], 4, rate)
    meters = payload["meters"]
    assert meters["hop_s"] == pytest.approx(0.25)
    assert len(meters["carriers"]) == 4
    for meter in meters["carriers"]:
        assert meter["resolved"]
        assert meter["window_s"] == pytest.approx(1 / 0.37, abs=0.001)
        data = base64.b64decode(meter["track"])
        assert len(data) == 16
        expected = 49.18 if meter["channel"] == "left" else 48.81
        if meter["freq"] == expected:
            assert min(data) > 250
        else:
            assert max(data) < 3
    html = render_html(payload, np.empty(0), rate)
    assert "freq.toFixed(0)" not in html


def test_short_signal_gets_one_real_measurement_and_unresolved_pair():
    tone = np.sin(2 * np.pi * 200 * np.arange(4800) / 48000)
    track = goertzel_track(tone, 48000, 200, 12000, 12000)
    np.testing.assert_allclose(track, [0.5])
    payload = _payload([{"left": 49.18, "right": 48.81}, {"mono": 200}], 0.1)
    for meter in payload["meters"]["carriers"]:
        assert meter["resolved"] == (meter["freq"] == 200)
        data = base64.b64decode(meter["track"])
        assert len(data) == 1
        if meter["resolved"]:
            assert data[0] > 230


def test_close_tones_beyond_window_cap_are_flagged():
    payload = _payload([{"left": 99.965, "right": 99.9715}], 5)
    for meter in payload["meters"]["carriers"]:
        assert not meter["resolved"]
        assert meter["window_s"] == 4.0


def test_fm_spectrogram_covers_the_first_sidebands():
    payload = _payload([{"mono": 500}], 2, fm={"rate_hz": 40, "deviation_hz": 10})
    spec = payload["spectrogram"]
    assert spec["freq_min"] < 460
    assert spec["freq_max"] > 540
