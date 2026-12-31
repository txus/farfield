"""Independent frequency landmarks from Mik's Focus Level Signal Index, ed. 3."""

import numpy as np
import pytest

from farfield.render import render_session, validate_timeline
from farfield.timeline import resolve
from tests.support import load_preset

# Expected left/right peaks in Hz. A repeated pitch is shared by the ears.
LANDMARKS = {
    "focus-21-gaia": [(48.599, 49.399), (193.998, 197.999)],
    "focus-21-gv": [(198.093, 202.014), (607.883, 591.375)],
    "focus-21-x27": [(197.974, 201.973), (591.926, 607.924)],
    "focus-23-voyager": [(100.75, 99.25), (202, 198), (261, 257), (302, 298),
                         (403.75, 396.25), (1599.93, 1599.93)],
    "focus-25-voyager": [(501.978, 505.943), (598.010, 601.976),
                         (752.966, 756.932), (898.006, 901.972)],
    "focus-27-lifeline": [(49.75, 50.5), (502, 506), (2355, 2355),
                          (2397, 2397), (2439, 2439)],
    "focus-27-voyager": [(597.916, 601.915), (752.894, 756.893),
                         (897.874, 901.873), (2396.663, 2396.663)],
    "focus-34-35-sliiv": [(2364.85, 2364.85), (2407.05, 2407.05), (2449.2, 2449.2)],
    "focus-42-sliv": [(42, 42), (200, 204), (254, 250), (300, 304)],
    "focus-49-sli": [(18.433, 18.433), (49, 49), (154.1, 154.1)],
    "focus-49-sliv": [(18.433, 18.433), (49, 49)],
}


@pytest.mark.parametrize("name", LANDMARKS)
def test_adjustable_focus_hold(name):
    timeline = resolve(load_preset(name))
    validate_timeline(timeline)
    assert timeline.total_samples == 600 * timeline.sample_rate
    session = load_preset(name, total_duration_s=10)
    audio = render_session(session, seed=72)
    assert audio.shape == (10 * session.sample_rate, 2)
    assert np.isfinite(audio).all()
    assert np.abs(audio).max() < 1

    # 0.1 Hz bins. Check a local peak against nearby noise in each ear.
    window = np.hanning(len(audio))
    center_peaks = []
    for ear in range(2):
        spectrum = np.abs(np.fft.rfft(audio[:, ear] * window))
        for pair in LANDMARKS[name]:
            i = round(pair[ear] * 10)
            peak = spectrum[i-1:i+2].max()
            floor = np.median(spectrum[i-30:i+31])
            assert peak > 4 * floor, (pair, ear, peak, floor)
        if name == "focus-27-lifeline":
            center_peaks.append(spectrum[2397*10])
            for side in (2355, 2439):
                db = 20 * np.log10(spectrum[side*10] / spectrum[2397*10])
                assert db == pytest.approx(-9.72, abs=1.0)

    if name == "focus-27-lifeline":
        left, right = center_peaks
        # LF27, 20:00–34:00. The median peaks were -61.837 and -57.929 dBFS.
        assert 20 * np.log10(right / left) == pytest.approx(3.908, abs=0.5)
