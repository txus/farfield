#!/usr/bin/env python3
"""Focused numerical checks of the original-synthesis private audition method."""
import numpy as np
import pytest

from scripts.supplement_focus23_preview import (
    FITS, Band, render_background_band, supplement,
)


def test_band_power_and_stereo_correlation() -> None:
    samples = 44100 * 2
    band = Band(8000.0, 16000.0, -60.0, -58.0, 0.85)
    audio = render_background_band(samples, 44100, band, np.random.default_rng(11))
    rms = np.sqrt(np.mean(audio**2, axis=0))
    actual_db = 20.0 * np.log10(rms)
    np.testing.assert_allclose(actual_db, [-60.0, -58.0], atol=0.05)
    assert np.corrcoef(audio.T)[0, 1] == pytest.approx(0.85, abs=0.05)


@pytest.mark.parametrize("profile", sorted(FITS))
@pytest.mark.parametrize("variant", ["tones", "all"])
def test_determinism_input_unchanged(profile: str, variant: str) -> None:
    original = np.zeros((44100, 2), dtype=np.float64)
    first = supplement(original, 44100, FITS[profile], variant, 90210)
    second = supplement(original, 44100, FITS[profile], variant, 90210)
    np.testing.assert_array_equal(first, second)
    assert np.all(original == 0.0)
    assert np.isfinite(first).all()
    assert np.max(np.abs(first)) > 0.0


def test_reject_nonstereo_or_nonstandard_sample_rate() -> None:
    with pytest.raises(ValueError, match="44100"):
        supplement(np.zeros((100, 2)), 48000, FITS["intro"], "tones")
    with pytest.raises(ValueError, match="stereo"):
        supplement(np.zeros((100, 1)), 44100, FITS["intro"], "tones")


def _line_amplitudes(samples: np.ndarray, frequencies: list[float]) -> np.ndarray:
    """Fit complex amplitudes and fail on any unexplained change to the control."""
    t = np.arange(len(samples)) / 44100
    angle = 2 * np.pi * t[:, None] * np.asarray(frequencies)
    basis = np.column_stack((np.cos(angle), np.sin(angle)))
    coefficients = np.linalg.lstsq(basis, samples, rcond=None)[0]
    np.testing.assert_allclose(basis @ coefficients, samples, atol=1e-12)
    real, imag = np.split(coefficients, 2)
    return real - 1j * imag


def test_intro_504_adds_only_the_measured_pair_with_correct_ear_order() -> None:
    original = np.zeros((44100 * 2, 2))
    control = supplement(original, 44100, FITS["intro"], "tones")
    trial = supplement(original, 44100, FITS["intro"], "tones-504")
    # Skip the 200 ms ramps, which apply only to the added signal.
    residual = (trial - control)[11025:-11025]
    for ear, frequency, level in ((0, 501.925, -64.15), (1, 505.925, -65.12)):
        peak, = _line_amplitudes(residual[:, ear], [frequency])
        assert 20 * np.log10(abs(peak)) == pytest.approx(level, abs=0.001)


def test_intro_sidebands_preserve_carrier_and_close_phase() -> None:
    original = np.zeros((44100 * 2, 2))
    control = supplement(original, 44100, FITS["intro"], "tones")
    trial = supplement(original, 44100, FITS["intro"], "tones-sidebands")
    hold = slice(11025, -11025)
    residual = (trial - control)[hold]
    for ear in range(2):
        frequencies = [
            tone.left_hz if ear == 0 else tone.right_hz for tone in FITS["intro"].tones
        ]
        active = [f for f in frequencies if f is not None]
        carrier = _line_amplitudes(control[hold, ear], active)[active.index(1599.775)]
        edges = _line_amplitudes(residual[:, ear], [1583.775, 1615.775])
        np.testing.assert_allclose(
            20 * np.log10(abs(edges / carrier)), [-6.4, -9.1], atol=0.001
        )
        assert abs(np.angle(edges.prod() / carrier**2)) < 1e-6


@pytest.mark.parametrize("variant", ["tones-504", "tones-sidebands"])
def test_intro_experiments_are_excluded_from_free_flow(variant: str) -> None:
    with pytest.raises(ValueError, match="LL Intro"):
        supplement(np.zeros((44100, 2)), 44100, FITS["free-flow"], variant)
