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
