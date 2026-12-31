"""Optional, repeating stereo tone events with raised-cosine envelopes.

Each event has a common window and one or more frequencies shared by both
ears. Per-tone peak gains and a right-minus-left phase offset describe the
stereo image. The oscillators start at independent seeded phases.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SwellTone:
    hz: float
    peaks_db: tuple[float, float]
    right_phase_deg: float = 0.0


@dataclass(frozen=True)
class SwellEvent:
    window_s: tuple[float, float, float, float]
    tones: tuple[SwellTone, ...]


@dataclass(frozen=True)
class TonalSwells:
    period_s: float
    events: tuple[SwellEvent, ...]
    enabled: bool = True
    level_db: float = 0.0


def _finite(value: object, name: str) -> float:
    if (isinstance(value, bool) or not isinstance(value, (float, int))
            or not math.isfinite(value)):
        raise ValueError(f"tonal_swells {name} must be a finite number")
    return float(value)


def validate_swell_level(level_db: float) -> float:
    """Validate a layer gain from the session or a render override."""
    level = _finite(level_db, "level_db")
    if not -120 <= level <= 24:
        raise ValueError("tonal_swells level_db must be in [-120, 24]")
    return level


def _validate_frequency(hz: float, sample_rate: int) -> None:
    if not 0 < hz < min(sample_rate / 2, 20000):
        raise ValueError("tonal_swells hz must be positive and below Nyquist and 20 kHz")


def _tone(raw: dict, sample_rate: int) -> SwellTone:
    if not isinstance(raw, dict) or raw.keys() - {"hz", "peaks_db", "right_phase_deg"}:
        raise ValueError("tonal_swells tone needs hz, peaks_db and optional right_phase_deg")
    hz = _finite(raw.get("hz"), "hz")
    _validate_frequency(hz, sample_rate)
    peaks = raw.get("peaks_db")
    if not isinstance(peaks, list) or len(peaks) != 2:
        raise ValueError("tonal_swells peaks_db needs [left, right]")
    left, right = (_finite(v, "peaks_db") for v in peaks)
    if max(left, right) > 0:
        raise ValueError("tonal_swells peaks_db cannot exceed 0 dB per tone")
    phase = _finite(raw.get("right_phase_deg", 0), "right_phase_deg")
    return SwellTone(hz, (left, right), phase)


def _event(raw: dict, period_s: float, sample_rate: int) -> SwellEvent:
    if not isinstance(raw, dict) or raw.keys() != {"window_s", "tones"}:
        raise ValueError("tonal_swells event needs window_s and tones")
    times = raw["window_s"]
    if not isinstance(times, list) or len(times) != 4:
        raise ValueError("tonal_swells window_s needs [start, full, release, end]")
    window = tuple(_finite(v, "window_s") for v in times)
    start, full, release, end = window
    if not (0 <= start < period_s and start < full <= release < end <= start + period_s):
        raise ValueError("tonal_swells window_s needs ordered ramps within one period")
    if not isinstance(raw["tones"], list) or not raw["tones"]:
        raise ValueError("tonal_swells tones must be a non-empty list")
    return SwellEvent(window, tuple(_tone(t, sample_rate) for t in raw["tones"]))


def parse_tonal_swells(raw: dict | None, sample_rate: int) -> TonalSwells | None:
    """Parse a layer, validating its parameters even when disabled."""
    if raw is None:
        return None
    keys = {"period_s", "events", "enabled", "level_db"}
    if not isinstance(raw, dict) or raw.keys() - keys:
        raise ValueError("tonal_swells expects period_s, events, enabled and level_db")
    period = _finite(raw.get("period_s"), "period_s")
    if period * sample_rate < 1 or not math.isfinite(period * sample_rate):
        raise ValueError("tonal_swells period_s must span at least one sample")
    enabled = raw.get("enabled", True)
    if not isinstance(enabled, bool):
        raise ValueError("tonal_swells enabled must be a boolean")
    level = validate_swell_level(raw.get("level_db", 0))
    if not isinstance(raw.get("events"), list) or not raw["events"]:
        raise ValueError("tonal_swells events must be a non-empty list")
    events = tuple(_event(e, period, sample_rate) for e in raw["events"])
    return TonalSwells(period, events, enabled, level)


def render_tonal_swells(
    spec: TonalSwells, n_samples: int, sample_rate: int, seed: int = 0,
) -> np.ndarray:
    """Render one cycle (or a short prefix) and repeat it before mix normalization."""
    out = np.zeros((n_samples, 2), dtype=np.float64)
    if not spec.enabled or not n_samples:
        return out
    level = validate_swell_level(spec.level_db)
    period = round(spec.period_s * sample_rate)
    if period < 1:
        raise ValueError("tonal_swells period_s must span at least one sample")
    count = min(n_samples, period)
    rng = np.random.default_rng(seed)
    block = 131072
    for event in spec.events:
        for tone in event.tones:
            _validate_frequency(tone.hz, sample_rate)
        start, full, release, end = event.window_s
        phases = rng.uniform(0.0, math.tau, len(event.tones))
        # Use unwrapped event time on both sides of a period boundary. A
        # sustained partial need not complete an integer number of cycles.
        for offset in (0, period):
            lo = max(0, math.ceil(start * sample_rate) - offset)
            hi = min(count, math.ceil(end * sample_rate) - offset)
            for first in range(lo, hi, block):
                last = min(first + block, hi)
                t = (np.arange(first, last) + offset) / sample_rate
                ramp = np.minimum((t - start) / (full - start),
                                  (end - t) / (end - release))
                envelope = 0.5 - 0.5 * np.cos(math.pi * np.clip(ramp, 0, 1))
                for tone, phase in zip(event.tones, phases):
                    angle = math.tau * tone.hz * (t - start) + phase
                    left, right = (10 ** ((v + level) / 20) for v in tone.peaks_db)
                    out[first:last, 0] += left * envelope * np.sin(angle)
                    angle += math.radians(tone.right_phase_deg)
                    out[first:last, 1] += right * envelope * np.sin(angle)
    # Double the filled prefix to avoid a Python loop per short period.
    while count < n_samples:
        length = min(count, n_samples - count)
        out[count:count + length] = out[:length]
        count += length
    return out
