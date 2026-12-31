"""Stereo FFT noise specified by power density and slow per-band motion.

A one-second FFT gives 1 Hz spacing at even sample rates. Adjacent independent
frames overlap by half a second using complementary *power* windows. The
signal keeps its specified level relative to other layers, including on
partial frames and on either side of a movement cycle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.fft import irfft, rfft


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
    """Synthesize a stereo bed with fixed-size scratch space and no looped audio."""
    if n_samples < 1 or sample_rate < 2:
        raise ValueError("spectral noise needs positive length and sample_rate >= 2")
    if spec.density_db[-1][0] > sample_rate / 2:
        raise ValueError("spectrum.density_db extends above Nyquist")
    hop = sample_rate // 2
    size = 2 * hop
    window = np.sin(np.pi * (np.arange(size) + 0.5) / size)[:, None]
    freqs = np.fft.rfftfreq(size, 1.0 / sample_rate)
    knots = np.asarray(spec.density_db)
    # Unit-variance white noise has a one-sided density of 2 / sample_rate.
    # Use the same calibration for both channels, without peak normalization.
    density = np.column_stack([
        np.interp(freqs, knots[:, 0], values, left=-np.inf, right=-np.inf)
        for values in knots[:, 1:].T
    ])
    scale = np.sqrt(sample_rate / 2.0) * 10.0 ** (density / 20.0)
    scale[[0, -1]] = 0.0
    shared = slice(np.searchsorted(freqs, spec.correlation_above_hz), None)
    rho = spec.correlation
    private = math.sqrt(1.0 - rho**2)
    bands = [slice(*np.searchsorted(freqs, row[:2])) for row in spec.motion]
    if bands:
        rows = np.asarray(spec.motion)
        rates = 2 * np.pi * (rows[:, 2:3] / spec.period_s)
        phases = np.deg2rad(rows[:, 5:7])
        depths = rows[:, 3:5]

    out = np.zeros((n_samples, 2))
    # Center the first window at sample zero. Include the next frame even
    # when only one of its samples falls inside the requested duration.
    for start in range(-hop, n_samples, hop):
        z = rfft(rng.standard_normal((size, 2)), axis=0)
        if rho:
            z[shared, 1] = private * z[shared, 1] + rho * z[shared, 0]
        z *= scale
        if bands:
            center_s = (start + hop) / sample_rate
            gains = 10.0 ** (depths * np.sin(rates * center_s + phases) / 20.0)
            for band, gain in zip(bands, gains):
                z[band] *= gain
        frame = irfft(z, n=size, axis=0) * window
        lo, hi = max(0, start), min(n_samples, start + size)
        out[lo:hi] += frame[lo - start : hi - start]
    return out
