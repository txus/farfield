#!/usr/bin/env python3
"""Synthetic-only checks for the linked Focus 23 comparison."""

import numpy as np
import pytest
import soundfile as sf

from scripts.check_focus23_calibration import SAMPLE_RATE, gains, linked_shelves, write_preview


def test_linked_shelves_preserve_ground_and_stereo_balance():
    t = np.arange(SAMPLE_RATE) / SAMPLE_RATE
    line = sum(np.sin(2 * np.pi * hz * t) for hz in (30, 50, 6000, 12000))
    stereo = np.column_stack((line, -0.5 * line))
    trial = linked_shelves(stereo, -12.5, -1.5)
    np.testing.assert_allclose(trial[:, 1], -0.5 * trial[:, 0], atol=1e-12)
    peaks = np.abs(np.fft.rfft(trial[:, 0])[[30, 50, 6000, 12000]])
    levels = 20 * np.log10(2 * peaks / SAMPLE_RATE)
    np.testing.assert_allclose(levels, [-12.5, 0, 0, -1.5], atol=1e-8)


def test_fit_pools_both_ears_and_both_editions():
    def bands(low, high):
        return {"butter": {"20-40": low, "8000-16000": high}}

    reference = bands([-60, -60], [-60, -60])
    first = bands([-48, -50], [-59, -59])
    second = bands([-47, -45], [-58, -58])
    assert gains([(reference, first), (reference, second)]) == (-12.5, -1.5)


def test_preview_preserves_gain_and_rejects_overwrites_and_clipping(tmp_path):
    trial = np.tile([0.125, -0.25], (100, 1))
    write_preview(tmp_path, "intro", "before", trial)
    path, = tmp_path.glob("*.wav")
    audio, rate = sf.read(path)
    assert rate == SAMPLE_RATE and sf.info(path).subtype == "PCM_24"
    np.testing.assert_array_equal(audio, trial)
    with pytest.raises(FileExistsError):
        write_preview(tmp_path, "intro", "before", trial)
    with pytest.raises(ValueError, match="clipping"):
        write_preview(tmp_path, "intro", "after", 5 * trial)
