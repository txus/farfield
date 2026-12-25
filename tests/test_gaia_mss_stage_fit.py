#!/usr/bin/env python3
"""Synthetic-only checks for the read-only Gaia stage estimation helper.

The private Gaia recordings are NOT test fixtures and are never read in CI.
"""
import numpy as np
import pytest

from scripts.fit_gaia_mss_stages import LEVELS, channel_amplitude, fit_sine


def test_stage_models_cover_four_distinct_gaia_references() -> None:
    assert set(LEVELS) == {"focus27", "focus34-35", "focus42", "focus49"}
    assert len(LEVELS["focus27"]["pairs"]) == 5
    assert len(LEVELS["focus34-35"]["pairs"]) == 7
    assert len(LEVELS["focus42"]["pairs"]) == 7
    assert len(LEVELS["focus49"]["pairs"]) == 8


@pytest.mark.parametrize("period,amplitude,phase", [(30.0, 16.5, 48.0), (7.5, 4.5, -32.0)])
def test_periodic_ild_estimator_recovers_amplitude_and_phase(
    period: float, amplitude: float, phase: float
) -> None:
    time_s = np.arange(0.25, 240, 1.5)
    observed = 0.25 + amplitude * np.sin(2 * np.pi * time_s / period + np.deg2rad(phase))
    fit = fit_sine(time_s, observed, period)
    assert fit["amplitude_db"] == pytest.approx(amplitude, abs=1e-6)
    assert fit["phase_deg"] == pytest.approx(phase, abs=1e-6)
    assert fit["mean_db"] == pytest.approx(0.25, abs=1e-6)
    assert fit["r2"] > 0.999999


def test_channel_frequency_amplitude_does_not_confuse_ear_assignments() -> None:
    sample_rate = 48000
    samples = sample_rate * 2
    time_s = np.arange(samples) / sample_rate
    left = 0.37 * np.sin(2 * np.pi * 194.0 * time_s)
    right = 0.53 * np.sin(2 * np.pi * 198.0 * time_s)
    audio = np.column_stack((left, right))
    window = np.hanning(samples)
    spectrum = np.fft.rfft(audio * window[:, None], axis=0)
    freqs = np.fft.rfftfreq(samples, 1 / sample_rate)
    scale = 2.0 / np.sum(window)
    assert channel_amplitude(freqs, spectrum, 194.0, 0) * scale == pytest.approx(0.37, abs=1e-3)
    assert channel_amplitude(freqs, spectrum, 198.0, 1) * scale == pytest.approx(0.53, abs=1e-3)
    assert channel_amplitude(freqs, spectrum, 194.0, 1) * scale < 1e-4
    assert channel_amplitude(freqs, spectrum, 198.0, 0) * scale < 1e-4


def test_narrow_home_search_excludes_louder_preparation_line() -> None:
    frequencies = np.arange(244.0, 246.0, 0.05)
    spectrum = np.zeros((len(frequencies), 2), dtype=complex)
    spectrum[16, 0] = 2.0
    spectrum[18, 0] = 5.0
    spectrum[19, 0] = 9.0
    target = LEVELS["focus34-35"]["pairs"]["theta_247"][0]
    assert channel_amplitude(frequencies, spectrum, target, 0, 0.075) == 2.0
    assert channel_amplitude(frequencies, spectrum, target, 0) == 9.0
