#!/usr/bin/env python3
"""Compare Focus 18 holds to local recordings at two energy time scales.

From the repository root, run python -m scripts.focus18_band_audit --help.
Only aggregate measurements are written. All audio stays in memory.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import signal

from farfield.render import render_session
from farfield.session import load_session
from scripts.focus18_compare import checksum, read_window

ROOT = Path(__file__).resolve().parents[1]
BANDS = ((20, 80), (80, 120), (4000, 10000), (4500, 6000))
SEEDS = (90210, 90211, 90212)


def _measure(audio: np.ndarray, rate: int) -> dict:
    """Use continuous filters within a minute, then split into shorter bins."""
    if audio.shape != (60 * rate, 2) or not np.isfinite(audio).all():
        raise ValueError("expected one finite minute of stereo audio")
    full = np.mean(audio.reshape(60, rate, 2) ** 2, axis=(1, 2))
    if np.any(full <= 0):
        raise ValueError("cannot normalize silent seconds")

    measurements = {}
    for low, high in BANDS:
        sos = signal.butter(4, (low, high), btype="bandpass", fs=rate, output="sos")
        filtered = signal.sosfilt(sos, audio, axis=0)
        seconds = filtered.reshape(60, rate, 2)
        power = np.mean(seconds**2, axis=(1, 2))
        if np.any(power <= 0):
            raise ValueError(f"silent {low}-{high} Hz band")
        measurements[f"{low}-{high}"] = {
            "seconds_db": 10 * np.log10(power / full),
            "minute_db": float(10 * np.log10(power.sum() / full.sum())),
        }

    # The last band is the 4.5–6 kHz texture diagnostic. Its signed L/R
    # similarity is a normalized dot product in each one-second bin.
    left, right = seconds[:, :, 0], seconds[:, :, 1]
    norm = np.sqrt(np.sum(left**2, axis=1) * np.sum(right**2, axis=1))
    if np.any(norm <= 0):
        raise ValueError("silent texture channel")
    measurements["lr"] = np.sum(left * right, axis=1) / norm

    # Equal-weight quarter-second ILD samples, with an intercept and both
    # quadratures at 7.5 s. The phase can differ between minutes.
    quarters = filtered.reshape(240, rate // 4, 2)
    levels = np.mean(quarters**2, axis=1)
    if np.any(levels <= 0):
        raise ValueError("silent texture interval")
    ild = 10 * np.log10(levels[:, 0] / levels[:, 1])
    angle = 2 * np.pi * (np.arange(240) + 0.5) * 0.25 / 7.5
    design = np.column_stack((np.ones_like(angle), np.cos(angle), np.sin(angle)))
    fit = np.linalg.lstsq(design, ild, rcond=None)[0]
    measurements["ild_db"] = float(np.linalg.norm(fit[1:]))
    return measurements


def _summarize(source: list[dict], renders: list[dict]) -> dict:
    """Contrast typical seconds with whole-minute, linked-RMS comparisons."""
    bands = {}
    for low, high in BANDS:
        key = f"{low}-{high}"
        source_db, render_db = [
            float(np.median(np.concatenate([item[key]["seconds_db"] for item in items])))
            for items in (source, renders)
        ]
        differences = [
            r[key]["minute_db"] - s[key]["minute_db"]
            for s in source for r in renders
        ]
        bands[key] = {
            "source_median_second_db": source_db,
            "render_median_second_db": render_db,
            "difference_of_second_medians_db": render_db - source_db,
            "median_minute_difference_db": float(np.median(differences)),
            "minute_difference_range_db": [min(differences), max(differences)],
        }
    return {
        "bands_hz": bands,
        "texture_4500_6000_hz": {
            label: {
                "median_one_second_lr": float(np.median([s["lr"] for s in items])),
                "median_7_5_second_ild_amplitude_db": float(
                    np.median([s["ild_db"] for s in items])
                ),
            }
            for label, items in (("source", source), ("render", renders))
        },
    }


def audit(preset: str, recording: Path, minutes: list[int]) -> dict:
    session = load_session(ROOT / "presets" / f"{preset}.yaml", total_duration_s=120.0)
    rate = session.sample_rate
    source = []
    for minute in minutes:
        audio, source_rate = read_window(recording, minute * 60, 60)
        if source_rate != rate:
            raise ValueError(f"{preset} expects a {rate} Hz stereo recording")
        source.append(_measure(audio, rate))
        del audio
    renders = []
    for seed in SEEDS:
        audio = render_session(session, seed=seed)
        renders.append(_measure(audio[30 * rate:90 * rate], rate))
        del audio
    return {
        "source_sha256": checksum(recording),
        "sample_rate_hz": rate,
        "source_start_minutes": minutes,
        "render_seeds": SEEDS,
        "render_window_seconds": [30, 90],
        **_summarize(source, renders),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heart-space", type=Path, required=True, help="full stereo FLAC")
    parser.add_argument("--hl-intro", type=Path, required=True, help="full stereo MP3")
    parser.add_argument("--output", type=Path, required=True, help="new JSON report")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a new report path")
    report = {
        "focus-18-heart-space": audit(
            "focus-18-heart-space", args.heart_space, [9, 12, 16, 19, 22]
        ),
        "focus-18-hl-intro": audit(
            "focus-18-hl-intro", args.hl_intro, [20, 22, 24, 28, 30]
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
