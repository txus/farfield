"""Source-safe synthetic fixtures for the Focus transition survey CLI."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "map_focus_audio.py"
SPEC = importlib.util.spec_from_file_location("map_focus_audio", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def test_detects_source_assigned_502_506_pair(tmp_path: Path) -> None:
    sample_rate = 16000
    t = np.arange(18 * sample_rate, dtype="float64") / sample_rate
    stereo = 0.1 * np.stack((np.sin(2 * np.pi * 501.94 * t),
                             np.sin(2 * np.pi * 505.94 * t)), axis=1)
    path = tmp_path / "test_only.wav"
    sf.write(path, stereo, sample_rate)
    report = module.analyze_audio(path, window_seconds=16.0, hop_seconds=16.0)
    assert len(report["windows"]) == 1
    family = report["windows"][0]["ear_assigned_prior_carriers"]["f25_extra_4hz"][0]
    assert family["both_ears_above_12db"]
    assert family["pair_supported_snr_db"] > 20
    assert report["recording"]["filename"] == "test_only.wav"
    assert str(tmp_path) not in json.dumps(report)


def test_preserves_stereo_phase_sign() -> None:
    sample_rate = 16000
    t = np.arange(16 * sample_rate) / sample_rate
    left = np.sin(2 * np.pi * 500 * t)
    right = -left
    spectrum = np.fft.rfft(np.stack((left, right), axis=1), axis=0)
    freq = np.fft.rfftfreq(len(t), 1 / sample_rate)
    correlation = module.signed_correlation_by_band(spectrum, freq)
    assert correlation["500-2000"]["signed_left_right_correlation"] == pytest.approx(-1.0)


def test_rejects_non_stereo_input(tmp_path: Path) -> None:
    path = tmp_path / "mono.wav"
    sf.write(path, np.zeros(16000 * 8), 16000)
    with pytest.raises(ValueError, match="two stereo channels"):
        module.analyze_audio(path)
