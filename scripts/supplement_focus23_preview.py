#!/usr/bin/env python3
"""Add independently synthesized candidate Focus 23 elements to a Farfield WAV.

This is a *research-only post-render comparator*, not a replacement for the
Farfield renderer or a validated reproduction of the original recordings.
Nothing is sampled, copied, or phase-matched from the original source files.

The optional elements are justified by persistent lines and band statistics
measured in independent post-F23-entry windows in both LL source recordings.
Never commit source recordings or private listening outputs to this project.

Examples::

    python scripts/supplement_focus23_preview.py \
        --profile intro --variant all --input native-intro.wav \
        --output local-intro-experimental.wav

    python scripts/supplement_focus23_preview.py \
        --profile free-flow --variant tones --input native-free-flow.wav \
        --output local-free-flow-tones.wav
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt


AudioVariant = Literal["tones", "all"]
SAMPLE_RATE = 44100
DEFAULT_SEED = 90210


@dataclass(frozen=True)
class Tone:
    """One measured source spectral component, peak dBFS per active ear."""

    left_hz: float | None = None
    right_hz: float | None = None
    left_peak_dbfs: float | None = None
    right_peak_dbfs: float | None = None


@dataclass(frozen=True)
class Band:
    """A procedurally generated background band with measured band RMS."""

    low_hz: float
    high_hz: float
    left_rms_dbfs: float
    right_rms_dbfs: float
    correlation: float


@dataclass(frozen=True)
class SourceFit:
    """Estimated signal strengths for one program's representative minute."""

    name: str
    seed_offset: int
    tones: tuple[Tone, ...]
    bands: tuple[Band, ...]


FITS: dict[str, SourceFit] = {
    "intro": SourceFit(
        name="LL Intro Focus 23",
        seed_offset=0,
        tones=(
            Tone(left_hz=597.91667, left_peak_dbfs=-61.90),
            Tone(right_hz=601.91667, right_peak_dbfs=-62.31),
            Tone(left_hz=752.89167, left_peak_dbfs=-60.29),
            Tone(right_hz=756.89167, right_peak_dbfs=-60.49),
            Tone(left_hz=897.875, left_peak_dbfs=-59.76),
            Tone(right_hz=901.875, right_peak_dbfs=-60.70),
            Tone(
                left_hz=1599.775,
                right_hz=1599.775,
                left_peak_dbfs=-62.40,
                right_peak_dbfs=-62.71,
            ),
        ),
        bands=(
            Band(4000, 8000, -62.0, -63.1, 0.05),
            Band(8000, 16000, -61.1, -58.9, 0.84),
        ),
    ),
    "free-flow": SourceFit(
        name="LL Free Flow Focus 23",
        seed_offset=1,
        tones=(
            Tone(left_hz=597.99167, left_peak_dbfs=-65.17),
            # The right members of these groups are variable/intermittent.
            # These are fitting-window hypotheses, NOT constant source facts.
            Tone(right_hz=601.99167, right_peak_dbfs=-75.78),
            Tone(left_hz=752.98333, left_peak_dbfs=-64.86),
            Tone(right_hz=756.99167, right_peak_dbfs=-74.93),
            Tone(left_hz=897.98333, left_peak_dbfs=-62.63),
            Tone(right_hz=901.98333, right_peak_dbfs=-72.70),
            Tone(left_hz=1599.975, left_peak_dbfs=-64.53),
        ),
        bands=(
            Band(4000, 8000, -66.5, -67.5, 0.05),
            Band(8000, 16000, -65.1, -62.8, 0.85),
        ),
    ),
}


def db_to_amplitude(level_db: float) -> float:
    """Convert linear-amplitude decibels to an amplitude multiplier."""
    return 10.0 ** (level_db / 20.0)


def render_new_tones(
    frames: int, sample_rate: int, tones: tuple[Tone, ...], rng: np.random.Generator
) -> np.ndarray:
    """Synthesize free-running carriers without borrowing source phase."""
    samples = np.arange(frames, dtype=np.float64) / sample_rate
    audio = np.zeros((frames, 2), dtype=np.float64)
    for tone in tones:
        for channel, frequency, peak_dbfs in (
            (0, tone.left_hz, tone.left_peak_dbfs),
            (1, tone.right_hz, tone.right_peak_dbfs),
        ):
            if frequency is None or peak_dbfs is None:
                continue
            phase = rng.uniform(0.0, 2.0 * np.pi)
            audio[:, channel] += db_to_amplitude(peak_dbfs) * np.sin(
                2.0 * np.pi * frequency * samples + phase
            )
    return audio


def render_background_band(
    frames: int, sample_rate: int, band: Band, rng: np.random.Generator
) -> np.ndarray:
    """Generate new stereo noise with specified band RMS and expected rho.

    The two ears have a common random stream and independent private random
    streams, so the expected unfiltered correlation is ``band.correlation``.
    A common identical bandpass filter is applied to all three streams.
    """
    if not 0.0 <= band.correlation <= 1.0:
        raise ValueError("band correlation must lie in [0, 1]")
    if not 20.0 < band.low_hz < band.high_hz < sample_rate / 2.0:
        raise ValueError("band edges must lie inside the audio Nyquist range")

    shared = rng.standard_normal(frames)
    left_private = rng.standard_normal(frames)
    right_private = rng.standard_normal(frames)
    common_factor = np.sqrt(band.correlation)
    independent_factor = np.sqrt(1.0 - band.correlation)
    stereo = np.column_stack((
        common_factor * shared + independent_factor * left_private,
        common_factor * shared + independent_factor * right_private,
    ))
    sos = butter(
        4, [band.low_hz, band.high_hz], btype="bandpass",
        fs=sample_rate, output="sos",
    )
    stereo = sosfilt(sos, stereo, axis=0)
    for channel, rms_db in enumerate((band.left_rms_dbfs, band.right_rms_dbfs)):
        rms = float(np.sqrt(np.mean(stereo[:, channel] ** 2)))
        if rms > 0.0:
            stereo[:, channel] *= db_to_amplitude(rms_db) / rms
    return stereo


def supplement(
    audio: np.ndarray,
    sample_rate: int,
    source_fit: SourceFit,
    variant: AudioVariant,
    seed: int = DEFAULT_SEED,
) -> np.ndarray:
    """Return a new preview; never mutate the caller's native Farfield WAV."""
    if sample_rate != SAMPLE_RATE:
        raise ValueError(f"expected {SAMPLE_RATE} Hz stereo input, got {sample_rate}")
    if audio.ndim != 2 or audio.shape[1] != 2:
        raise ValueError("expected two-channel stereo input")
    if variant not in ("tones", "all"):
        raise ValueError(f"unsupported variant: {variant}")
    if not np.isfinite(audio).all():
        raise ValueError("non-finite samples in input")
    frames = len(audio)
    if frames < 1:
        raise ValueError("input audio must not be empty")
    rng = np.random.default_rng(seed + source_fit.seed_offset)
    extra = render_new_tones(frames, sample_rate, source_fit.tones, rng)
    if variant == "all":
        for band in source_fit.bands:
            extra += render_background_band(frames, sample_rate, band, rng)

    # A short, click-free 200-ms edge ramp on the *new* components only.
    fade_frames = min(round(0.2 * sample_rate), frames // 2)
    if fade_frames:
        ramp_x = np.linspace(0.0, 1.0, fade_frames)
        ramp = ramp_x * ramp_x * (3.0 - 2.0 * ramp_x)
        extra[:fade_frames] *= ramp[:, None]
        extra[-fade_frames:] *= ramp[::-1, None]

    output = audio.astype(np.float64, copy=True) + extra
    peak = float(np.max(np.abs(output)))
    if peak > 0.98:
        output *= 0.98 / peak
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=sorted(FITS), required=True)
    parser.add_argument("--variant", choices=("tones", "all"), required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must differ: the native render is immutable")
    input_audio, sample_rate = sf.read(
        args.input, dtype="float64", always_2d=True
    )
    output_audio = supplement(
        input_audio, sample_rate, FITS[args.profile], args.variant, args.seed
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sf.write(args.output, output_audio, sample_rate, subtype="PCM_24")
    print(f"wrote synthetic-only experimental preview: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
