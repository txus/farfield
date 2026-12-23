#!/usr/bin/env python3
"""Compare one original excerpt against one Farfield render without copying audio.

Uses per-channel band powers and correlation and an optional *linked*
whole-mix RMS diagnostic gain. Accepts stereo WAV files at the same rate.
This does not establish perceptual equivalence or a universal Focus mapping.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

BANDS_HZ = (
    (20, 80), (80, 120), (120, 200), (200, 500),
    (500, 1000), (1000, 4000), (4000, 10000), (10000, 20000),
)


def checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_window(path: Path, start: float, duration: float) -> tuple[np.ndarray, int]:
    if start < 0 or duration <= 0:
        raise ValueError("start must be nonnegative and duration positive")
    with sf.SoundFile(path) as f:
        if f.channels != 2:
            raise ValueError("expected stereo input")
        sr = f.samplerate
        offset = round(start * sr)
        count = round(duration * sr)
        if offset + count > f.frames:
            raise ValueError(f"requested window extends beyond {path.name}")
        f.seek(offset)
        audio = f.read(count, dtype="float64", always_2d=True)
    if len(audio) != count or not np.isfinite(audio).all():
        raise ValueError("invalid or incomplete stereo audio")
    return audio, sr


def channel_correlation(audio: np.ndarray) -> float | None:
    if min(np.std(audio[:, 0]), np.std(audio[:, 1])) <= 1e-15:
        return None
    return float(np.corrcoef(audio[:, 0], audio[:, 1])[0, 1])


def bands(audio: np.ndarray, sr: int) -> dict:
    result = {}
    for lo, hi in BANDS_HZ:
        if hi >= sr / 2:
            continue
        sos = signal.butter(4, [lo, hi], btype="bandpass", fs=sr, output="sos")
        filtered = signal.sosfilt(sos, audio, axis=0)
        power = np.mean(filtered**2, axis=0)
        result[f"{lo}-{hi}"] = {
            "power_fs_squared": [float(x) for x in power],
            "correlation": channel_correlation(filtered),
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--render", type=Path, required=True)
    parser.add_argument("--source-start", type=float, default=0.0)
    parser.add_argument("--render-start", type=float, default=0.0)
    parser.add_argument("--duration", type=float, default=60.0)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--match-rms", action="store_true")
    args = parser.parse_args()

    original, source_sr = read_window(args.source, args.source_start, args.duration)
    generated, render_sr = read_window(args.render, args.render_start, args.duration)
    if source_sr != render_sr:
        raise ValueError("different sample rates: explicitly resample before comparison")
    original_power = float(np.mean(original**2))
    generated_power = float(np.mean(generated**2))
    if original_power <= 0 or generated_power <= 0:
        raise ValueError("cannot align silence")
    proposed_gain = float(np.sqrt(original_power / generated_power))
    gain = proposed_gain if args.match_rms else 1.0
    generated = generated * gain
    measured_source = bands(original, source_sr)
    measured_render = bands(generated, source_sr)
    differences = {}
    for key in measured_source:
        source_band = measured_source[key]
        render_band = measured_render[key]
        a = np.maximum(source_band["power_fs_squared"], 1e-30)
        b = np.maximum(render_band["power_fs_squared"], 1e-30)
        differences[key] = {
            "render_minus_source_power_db": [
                float(v) for v in 10 * np.log10(b / a)
            ],
            "source_lr_correlation": source_band["correlation"],
            "render_lr_correlation": render_band["correlation"],
        }
    output = {
        "source": {"filename": args.source.name, "sha256": checksum(args.source)},
        "render": {"filename": args.render.name, "sha256": checksum(args.render)},
        "source_start_s": args.source_start,
        "render_start_s": args.render_start,
        "duration_s": args.duration,
        "sample_rate_hz": source_sr,
        "linked_gain_applied_db": float(20 * np.log10(gain)),
        "linked_rms_suggested_db": float(20 * np.log10(proposed_gain)),
        "gain_applied": bool(args.match_rms),
        "source_lr_correlation": channel_correlation(original),
        "render_lr_correlation": channel_correlation(generated),
        "bands": differences,
        "limitations": "No narration removal, no waveform identity, no perceptual test. "
                       "RMS matching hides absolute output-level differences.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")
    print(f"Linked comparison gain: {output['linked_gain_applied_db']:+.2f} dB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
