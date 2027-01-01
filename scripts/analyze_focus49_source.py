#!/usr/bin/env python3
"""Run a reproducible, source-safe Focus 49 stereo/tone survey.

Accepts any private stereo audio file accessible to SoundFile. Reports
aggregate frequency, per-channel power, and signed stereo correlation;
never exports, embeds, or returns source samples or a transcript.

Example:
    python scripts/analyze_focus49_source.py /path/to/private.mp3 \
        --start 1200 --duration 30 --output f49-private-metrics.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import find_peaks

BANDS_HZ = ((20, 40), (40, 80), (80, 200), (200, 500),
            (500, 1000), (1000, 2000), (2000, 4000),
            (4000, 8000), (8000, 16000))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def inspect_window(path: Path, start_s: float, duration_s: float) -> dict:
    if start_s < 0 or not (0 < duration_s <= 120):
        raise ValueError("start must be nonnegative, duration must be within (0, 120]")
    with sf.SoundFile(path) as source:
        sr = source.samplerate
        if source.channels != 2:
            raise ValueError("source must have exactly two channels")
        count = round(duration_s * sr)
        start = round(start_s * sr)
        if start + count > source.frames:
            raise ValueError("requested window is beyond the audio duration")
        source.seek(start)
        samples = source.read(count, always_2d=True, dtype="float32")
    if samples.shape != (count, 2) or not np.isfinite(samples).all():
        raise ValueError("invalid decoded audio window")
    window = np.hanning(count).astype("float32")
    spectrum = np.fft.rfft(samples * window[:, None], axis=0)
    frequency = np.fft.rfftfreq(count, 1.0 / sr)
    amplitude = 2.0 * np.abs(spectrum) / window.sum()
    magnitude_db = 20.0 * np.log10(np.maximum(amplitude, 1e-15))
    rms = np.sqrt(np.mean(samples ** 2, axis=0))

    narrow_lines = {}
    for index, channel in enumerate(("left", "right")):
        mask = (frequency >= 15) & (frequency <= 1500)
        local_frequency = frequency[mask]
        local_db = magnitude_db[mask, index]
        peaks, _ = find_peaks(local_db, distance=5, prominence=7.5)
        peaks = sorted(peaks, key=lambda i: local_db[i], reverse=True)[:25]
        narrow_lines[channel] = [
            {"hz": round(float(local_frequency[i]), 4),
             "dbfs": round(float(local_db[i]), 2)} for i in peaks
        ]

    bands = {}
    for low, high in BANDS_HZ:
        mask = (frequency >= low) & (frequency < min(high, sr / 2))
        left, right = spectrum[mask, 0], spectrum[mask, 1]
        left_norm, right_norm = np.linalg.norm(left), np.linalg.norm(right)
        correlation = float(
            np.real(np.vdot(left, right)) / (left_norm * right_norm + 1e-30)
        )
        bands[f"{low}-{high}"] = {
            "signed_lr_correlation": round(correlation, 4),
            "left_minus_right_db": round(
                float(20 * np.log10((left_norm + 1e-30) / (right_norm + 1e-30))), 3
            ),
        }
    return {
        "start_s": start_s,
        "duration_s": duration_s,
        "sample_rate_hz": sr,
        "rms_dbfs_lr": [round(float(20 * np.log10(x + 1e-30)), 3) for x in rms],
        "peaks": narrow_lines,
        "bands": bands,
        "method": "Hann-windowed native-rate stereo FFT; peak prominence 7.5 dB",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--start", type=float, required=True)
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = inspect_window(args.source, args.start, args.duration)
    result["source_file"] = {"basename": args.source.name,
                             "sha256": sha256(args.source)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Saved source-safe measurements to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
