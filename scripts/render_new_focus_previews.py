#!/usr/bin/env python3
"""Render native Farfield previews for six best-effort Focus candidates.

No original copyrighted recordings are read. The Focus 42 sample compresses
its three observed stereo-polarity stages into 20 seconds apiece solely for
an initial listening comparison; the YAML retains the measured-time order.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from farfield.render import render_session
from farfield.session import load_session

NAMES = (
    "focus-25", "focus-27", "focus-34-35",
    "focus-34-45", "focus-42", "focus-49",
)


def source_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audition_session(path: Path, duration_s: float):
    session = load_session(path, total_duration_s=duration_s)
    if session.name == "focus-42":
        # This is only the preview schedule, never the source YAML's timing.
        if len(session.segments) != 3:
            raise ValueError("Focus 42 must provide three polarity segments")
        session = replace(
            session,
            segments=tuple(
                replace(segment, duration_s=duration_s / 3.0, overlap_s=0.0)
                for segment in session.segments
            ),
        )
    return session


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset-dir", type=Path, default=Path("presets"))
    parser.add_argument("--out", type=Path, default=Path(".farfield-work/new-focus-previews"))
    parser.add_argument("--duration", type=float, default=60.0)
    parser.add_argument("--seed", type=int, default=90210)
    args = parser.parse_args()
    if not 10.0 <= args.duration <= 180.0:
        parser.error("duration must be between 10 and 180 seconds")
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = {"generator": "native farfield.render.render_session",
                "seed": args.seed, "duration_s": args.duration,
                "source_audio_included": False, "profiles": []}
    for i, name in enumerate(NAMES):
        path = args.preset_dir / f"{name}.yaml"
        session = audition_session(path, args.duration)
        samples = render_session(session, seed=args.seed + i)
        expected_frames = round(session.sample_rate * args.duration)
        if samples.shape != (expected_frames, 2) or not np.isfinite(samples).all():
            raise RuntimeError(f"invalid render output for {name}")
        output_path = args.out / f"{name}-60s.wav"
        sf.write(output_path, samples, session.sample_rate, subtype="PCM_24")
        manifest["profiles"].append({
            "name": name, "yaml_sha256": source_digest(path),
            "preview_wav": output_path.name,
            "preview_schedule": "three 20s stages, time-compressed" if name == "focus-42"
                                else "first 60s of steady hold",
            "peak_dbfs": round(20 * np.log10(max(float(np.max(np.abs(samples))), 1e-30)), 3),
            "frames": int(samples.shape[0]),
            "sample_rate_hz": session.sample_rate,
        })
        print(f"Rendered {output_path} ({samples.shape[0]} frames)", flush=True)
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
