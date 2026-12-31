"""Numerical checks on independent stereo events and their session integration."""

from dataclasses import replace

import numpy as np
import pytest

from farfield.render import render_timeline, sidecar
from farfield.session import load_session_dict
from farfield.timeline import resolve
from farfield.tonal_swells import parse_tonal_swells, render_tonal_swells


def _raw():
    return {
        "period_s": 1,
        "events": [{
            "window_s": [0.5, 0.75, 1.25, 1.5],
            "tones": [{"hz": 123.25, "peaks_db": [-12, -18], "right_phase_deg": 90}],
        }],
    }


def test_stereo_levels_and_phase_across_cycle_boundary():
    rate = 4000
    spec = parse_tonal_swells(_raw(), rate)
    audio = render_tonal_swells(spec, 2 * rate + 1, rate)
    # Quadrature ears become a unit complex phasor after removing their gains.
    phasor = audio[:, 1] * 10 ** (18 / 20) + 1j * audio[:, 0] * 10 ** (12 / 20)
    held = phasor[3 * rate // 4:5 * rate // 4 + 1]
    np.testing.assert_allclose(np.abs(held), 1, atol=1e-12)
    np.testing.assert_allclose(held[1:] / held[:-1], np.exp(2j * np.pi * 123.25 / rate))
    assert abs(phasor[rate // 2]) == 0
    assert abs(phasor[5 * rate // 8]) == pytest.approx(0.5)
    assert abs(phasor[11 * rate // 8]) == pytest.approx(0.5)
    np.testing.assert_array_equal(audio[rate:], audio[:-rate])


def test_prefixes_seed_and_short_final_cycle():
    rate = 44100
    raw = _raw()
    raw["period_s"] = 4
    raw["events"][0]["window_s"] = [0, 0.4, 3.5, 4]
    spec = parse_tonal_swells(raw, rate)
    full = render_tonal_swells(spec, 4 * rate + 2, rate, seed=13)
    for n in (0, 1, 2, rate, 3 * rate, 4 * rate + 1):
        prefix = render_tonal_swells(spec, n, rate, seed=13)
        np.testing.assert_array_equal(prefix, full[:n])
    assert not np.array_equal(full[:rate], render_tonal_swells(spec, rate, rate, seed=14))
    off = replace(spec, enabled=False)
    assert not np.any(render_tonal_swells(off, rate, rate, seed=13))


def test_render_rechecks_nyquist_after_a_sample_rate_change():
    spec = parse_tonal_swells(_raw(), 48000)
    with pytest.raises(ValueError, match="Nyquist"):
        render_tonal_swells(spec, 200, 200)


def test_gain_and_disable_in_a_session_leave_other_layers_alone():
    def session(swell):
        return load_session_dict({
            "name": "swell-check",
            "emerge": False,
            "segments": [{
                "duration": 1,
                "groups": [{"name": "test", "pairs": [{"left": 199, "right": 201}]}],
                "bed": {"level_db": -16},
                **swell,
            }],
        })

    def mix(**options):
        return render_timeline(resolve(session(options)), seed=7)

    raw = _raw()
    reference = mix()
    np.testing.assert_array_equal(mix(tonal_swells=dict(raw, enabled=False)), reference)
    whole = mix(tonal_swells=raw) - reference
    half = mix(tonal_swells=dict(raw, level_db=-6)) - reference
    assert np.max(np.abs(whole)) == pytest.approx(10 ** (-12 / 20), rel=1e-5)
    np.testing.assert_allclose(half, whole * 10 ** (-6 / 20), atol=1e-14)
    off = session({"tonal_swells": dict(raw, enabled=False)})
    assert sidecar(off, resolve(off))["tonal_swells"][0]["enabled"] is False
    original = session({})
    assert "tonal_swells" not in sidecar(original, resolve(original))


@pytest.mark.parametrize("field, value", [
    ("period_s", 0), ("period_s", 1e-8), ("period_s", np.inf),
    ("level_db", np.nan), ("level_db", 25), ("level_db", -121),
    ("enabled", "false"), ("enabled", 1), ("unknown", True),
    ("events", []), ("events", [None]), ("events", ["no"]),
    ("window_s", [0, 0.25]), ("window_s", [-1, 0, 1, 2]),
    ("window_s", [0, 0.25, 0.125, 1]), ("window_s", [0, 0.5, 1, 1]),
    ("window_s", [0, 0.2, 0.3, 1.1]), ("window_s", [0, 0.5, 0.6, np.inf]),
    ("tones", []), ("tones", [None]), ("peaks_db", [-10]),
    ("peaks_db", [-10, np.nan]), ("peaks_db", [-10, 2]),
    ("right_phase_deg", np.inf), ("hz", False), ("hz", 0), ("hz", 2000),
])
def test_invalid_layer_rejected_even_when_disabled(field, value):
    raw = _raw()
    raw["enabled"] = False
    event = raw["events"][0]
    tone = event["tones"][0]
    target = tone if field in tone else event if field in event else raw
    target[field] = value
    with pytest.raises(ValueError, match="tonal_swells"):
        parse_tonal_swells(raw, 4000)
