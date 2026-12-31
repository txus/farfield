"""Synthetic controls for the two-minute and phase checks."""
import numpy as np
import pytest

from scripts.check_focus23_right import check_windows, fit_frequency, phase_consistency


def test_persistent_tone_across_time_origins():
    rate = 512
    time = np.arange(240 * rate) / rate
    pitch = 200.72165
    tone = np.sin(2 * np.pi * pitch * time)
    estimate = fit_frequency(tone[:120 * rate], 200.72, rate)
    assert estimate == pytest.approx(pitch, abs=0.0002)
    assert phase_consistency(tone[120 * rate:], estimate, rate) > 0.998
    audio = np.column_stack((np.zeros_like(tone), tone))
    windows = check_windows(audio, 0, 240, 120, 200.72, 1, rate)
    assert [row["start_s"] for row in windows if row["present"]] == [0, 120]
    assert not any(row["present"] for row in check_windows(audio, 0, 240, 120, 200.72, 0, rate))


def test_phase_resets_are_not_a_continuous_reference():
    rate = 512
    time = np.arange(120 * rate) / rate
    signal = np.cos(2 * np.pi * 200.72 * time)
    signal.reshape(6, -1)[::2] *= -1
    assert phase_consistency(signal, 200.72, rate) < 1e-6
