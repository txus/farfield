#!/usr/bin/env python3
"""Synthetic regression tests; requires no source recordings."""
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf

from scripts.audit_gaia_variants import classify_49_hz, fit_period, read_window, window_spectrum


def test_mss_49_hz_pair_not_misclassified_as_shared_tone() -> None:
    rate = 48000
    t = np.arange(rate * 20) / rate
    stereo = np.column_stack((np.sin(2 * np.pi * 48.85 * t),
                              np.sin(2 * np.pi * 49.15 * t))).astype("float32")
    freqs, spectrum = window_spectrum(stereo, rate)
    assert classify_49_hz(freqs, spectrum)["classification"] == "pair-dominant"


def test_true_mono_49_hz_is_distinguished() -> None:
    rate = 48000
    t = np.arange(rate * 20) / rate
    signal = np.sin(2 * np.pi * 49.0 * t).astype("float32")
    freqs, spectrum = window_spectrum(np.column_stack((signal, signal)), rate)
    assert classify_49_hz(freqs, spectrum)["classification"] == "mono-dominant"


@pytest.mark.parametrize("period", [7.5, 30.0])
def test_fit_period_recovers_known_amplitude_and_cycle(period: float) -> None:
    t = np.arange(0, 240, 1.5)
    expected = 5.25 if period == 7.5 else 14.5
    observed = 0.7 + expected * np.sin(2 * np.pi * t / period + 0.8)
    result = fit_period(t, observed, period)
    assert result["amplitude_db"] == pytest.approx(expected, abs=0.002)
    assert result["r_squared"] == pytest.approx(1.0, abs=1e-5)


def test_read_window_preserves_stereo_and_source(tmp_path: Path) -> None:
    rate = 16000
    signal = np.column_stack((np.sin(np.arange(rate) / 7), np.cos(np.arange(rate) / 5))).astype("float32")
    path = tmp_path / "synthetic.wav"
    sf.write(path, signal, rate, subtype="FLOAT")
    actual, sample_rate = read_window(path, start_s=0.2, duration_s=0.4)
    assert actual.shape == (rate * 4 // 10, 2)
    assert sample_rate == rate
    np.testing.assert_allclose(actual, signal[rate // 5:rate * 3 // 5], atol=1e-7)
