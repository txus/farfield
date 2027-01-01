"""Stereo FFT noise specified by power density and slow per-band motion.

The Zig engine uses overlapping FFT frames with complementary power windows. The
signal keeps its specified level relative to other layers, including on
partial frames and on either side of a movement cycle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np



@dataclass(frozen=True)
class Spectrum:
    """Rows are (Hz, left, right) in dB per Hz before the final mix gain.

    Motion rows are (low Hz, high Hz, cycles per period, left depth dB,
    right depth dB, left phase degrees, right phase degrees). Overlapping
    rows add in dB. Each depth is a single-sided sine amplitude.
    """

    density_db: tuple[tuple[float, ...], ...]
    correlation_above_hz: float = 0.0
    correlation: float = 0.0
    period_s: float = 1.0
    motion: tuple[tuple[float, ...], ...] = ()


def _number(value, key: str) -> float:
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"spectrum.{key} needs finite numbers")
    return float(value)


def _rows(raw, key: str, width: int) -> tuple[tuple[float, ...], ...]:
    rows = raw.get(key, [])
    if not isinstance(rows, list) or any(
        not isinstance(row, list) or len(row) != width for row in rows
    ):
        raise ValueError(f"spectrum.{key} needs rows of {width} numbers")
    return tuple(tuple(_number(v, key) for v in row) for row in rows)


def parse_spectrum(raw, sample_rate: int | None = None) -> Spectrum | None:
    """Load an optional spectral bed, rejecting unsupported controls."""
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("spectrum must be a mapping")
    unknown = set(raw) - set(Spectrum.__dataclass_fields__)
    if unknown:
        raise ValueError(f"unknown spectrum fields: {unknown}")
    density = _rows(raw, "density_db", 3)
    if len(density) < 2:
        raise ValueError("spectrum.density_db requires at least two points")
    previous = -1.0
    for hz, left, right in density:
        if hz < 0 or hz <= previous:
            raise ValueError("spectrum.density_db frequencies must be nonnegative and ascending")
        if not (-300 <= left <= 0 and -300 <= right <= 0):
            raise ValueError("spectrum.density_db levels must be in [-300, 0] dB/Hz")
        previous = hz

    rho = _number(raw.get("correlation", 0), "correlation")
    above = _number(raw.get("correlation_above_hz", 0), "correlation_above_hz")
    if not -1 <= rho <= 1:
        raise ValueError("spectrum.correlation must be in [-1, 1]")
    if not 0 <= above < previous:
        raise ValueError("spectrum.correlation_above_hz must be below the last frequency")
    if "correlation_above_hz" in raw and "correlation" not in raw:
        raise ValueError("spectrum.correlation_above_hz requires correlation")
    period = _number(raw.get("period_s", 1), "period_s")
    motion = _rows(raw, "motion", 7)
    if period <= 0 or (motion and "period_s" not in raw):
        raise ValueError("spectrum motion requires a positive period_s")
    for low, high, cycles, left, right, _, _ in motion:
        if not density[0][0] <= low < high <= previous:
            raise ValueError("spectrum.motion band must be inside density_db frequencies")
        # Frame centers are sampled twice per second.
        if not cycles.is_integer() or not 0 < cycles < period:
            raise ValueError("spectrum.motion needs positive integer cycles below 1 Hz")
        if not (0 <= left <= 30 and 0 <= right <= 30):
            raise ValueError("spectrum.motion depths must be in [0, 30] dB")
    if sample_rate is not None and previous > sample_rate / 2:
        raise ValueError("spectrum.density_db extends above Nyquist")
    return Spectrum(density, above, rho, period, motion)


def render_spectrum(
    n_samples: int, sample_rate: int, spec: Spectrum, rng: np.random.Generator
) -> np.ndarray:
    """Render a standalone spectral layer through the same native engine."""
    from .native import render_timeline
    from .session import PinkSpec
    from .timeline import PinkLayer, Timeline

    if n_samples < 1 or sample_rate < 2:
        raise ValueError("spectral noise needs positive length and sample_rate >= 2")
    bed = PinkSpec(0, 0, 0, "fft", color="spectrum", spectrum=spec, comb_enabled=False)
    layer = PinkLayer(bed, 0, n_samples, 0, 0)
    return render_timeline(Timeline(sample_rate, n_samples, (), (layer,)),
                           seed=int(rng.bit_generator.random_raw()))
