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
    """Render an isolated layer using the native playback path."""
    from .native import render_timeline
    from .timeline import SwellLayer, Timeline

    if not n_samples:
        return np.zeros((0, 2))
    layer = SwellLayer(spec, 0, n_samples, 0, 0)
    return render_timeline(Timeline(sample_rate, n_samples, (), (), swell_layers=(layer,)), seed=seed)
