"""Listening regressions for the two full Focus 23 comparison minutes."""

from pathlib import Path

import numpy as np
import pytest
from scipy.signal import welch

from farfield.render import render_session
from farfield.session import load_session
from farfield.tonal_swells import render_tonal_swells


PRESETS = Path(__file__).resolve().parents[1] / "presets"


def _spectrum(audio, rate, start_s):
    """Average five independent four-second windows, resolving 0.25 Hz."""
    samples = audio[start_s * rate : (start_s + 20) * rate]
    return welch(samples, rate, nperseg=4 * rate, noverlap=0, axis=0)


def _treble_motion_db(audio, rate):
    """Amplitude of the 10 s cycle in the 6–8 kHz left/right level difference."""
    size = rate // 2
    window = np.hanning(size)
    freq = np.fft.rfftfreq(size, 1 / rate)
    treble = (freq >= 6000) & (freq < 8000)
    differences = []
    for frame in audio.reshape(-1, size, 2):
        bins = np.fft.rfft(frame * window[:, None], axis=0)
        left, right = np.sum(np.abs(bins[treble]) ** 2, axis=0)
        differences.append(10 * np.log10(left / right))
    # Six complete cycles in a minute. Ignore the constant stereo offset.
    return 2 * abs(np.fft.rfft(differences)[6]) / len(differences)


@pytest.mark.parametrize(
    "name, active_s, quiet_s, bands, carrier",
    [
        ("intro", 30, 2, [(291, 297), (730, 741), (1160, 1195)], 1599.772),
        ("free-flow", 10, 30, [(275, 280), (435, 445)], 1599.974),
    ],
)
def test_focus23_comparison_minute(name, active_s, quiet_s, bands, carrier):
    path = PRESETS / f"focus-23-ll-{name}.yaml"
    session = load_session(path, total_duration_s=60)
    rate = session.sample_rate
    audio = render_session(session, seed=90210)
    assert audio.shape == (60 * rate, 2)
    freq, active = _spectrum(audio, rate, active_s)
    _, quiet = _spectrum(audio, rate, quiet_s)

    # The changing notes should rise above the bed in their own passages.
    for low, high in bands:
        band = (freq >= low) & (freq <= high)
        contrast_db = 10 * np.log10(active[band].sum() / quiet[band].sum())
        assert contrast_db > 6, (low, high, contrast_db)

    # Median spectral density excludes narrow lines. Excess midrange noise
    # masked the tones in the earlier comparison, even at matched loudness.
    mid = np.median(active[(freq >= 620) & (freq <= 960)])
    bass = np.median(active[(freq >= 80) & (freq <= 160)])
    assert -39 < 10 * np.log10(mid / bass) < -28

    # Both versions carry the modulated tone on the left. Integrate the
    # neighboring bins to allow for an off-bin carrier and Hann leakage.
    def left_power(hz):
        return active[np.abs(freq - hz) < 0.65, 0].sum()

    for offset in (-16, 16):
        sideband_db = 10 * np.log10(left_power(carrier + offset) / left_power(carrier))
        assert -10 < sideband_db < -5

    assert 4.5 < _treble_motion_db(audio, rate) < 8.5


@pytest.mark.parametrize("name", ["intro", "free-flow"])
def test_actual_swell_repeat_preserves_the_notes_across_the_join(name):
    session = load_session(PRESETS / f"focus-23-ll-{name}.yaml")
    rate = session.sample_rate
    boundary = 60 * rate
    audio = render_tonal_swells(
        session.segments[0].tonal_swells, boundary + rate, rate, seed=92210
    )
    np.testing.assert_array_equal(audio[boundary:], audio[:rate])
    # Compare the step across the seam to nearby samples in each channel.
    steps = np.diff(audio[boundary - rate // 20:boundary + rate // 20], axis=0)
    jump = np.abs(audio[boundary] - audio[boundary - 1])
    assert np.all(jump <= 5 * np.sqrt(np.mean(steps**2, axis=0)))
