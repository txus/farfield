"""Pack a resolved session's beds into the native Noise ABI."""

from math import radians
import warnings

import numpy as np

from .session import TextureSpec, validate_lfsr_bed
from .timeline import Timeline


def noises(timeline: Timeline) -> np.ndarray:
    rows = []
    for layer in (*timeline.pink_layers, *timeline.texture_layers):
        spec = layer.spec
        if not isinstance(spec, TextureSpec) and spec.spectrum is not None:
            continue
        n = layer.n_samples
        a, b = min(n, layer.fade_in_samples), min(n, layer.fade_out_samples)
        if a + b > n:
            a = int(a * (n / (a + b)))
            b = n - a
        rows.append([
            layer.start_sample, n, a, b, 10 ** (spec.level_db / 20),
            *_source(spec),
            spec.surf_rate_hz or 0, spec.surf_depth, radians(spec.surf_phase_deg),
            *_stereo(spec),
        ])
    return np.asarray(rows, dtype=np.float64).reshape(-1, 24)


def _source(spec):
    if isinstance(spec, TextureSpec):
        return (3, 0, 0, 0, 0, 0, 0, 0, 0)
    if spec.level_db > -10.0 and spec.color == "pink":
        warnings.warn(
            f"pink sound at {spec.level_db:+.1f} dB is less than 10 dB "
            "below the beat signals; US5213562A recommends at least 10 dB",
            UserWarning, stacklevel=3,
        )
    if spec.algorithm == "lfsr":
        validate_lfsr_bed(spec)
    elif spec.algorithm != "fft":
        raise ValueError(f"Unknown noise algorithm {spec.algorithm!r}")
    shape = spec.shape
    return (
        ("pan", "static", "crossfade").index(spec.stereo_mode),
        spec.algorithm == "lfsr", spec.resolved_slope(),
        shape.peak_hz if shape else 0,
        shape.rise_db_per_decade if shape else 0,
        shape.fall_db_per_decade if shape else 0,
        spec.comb_enabled, spec.comb_sweep_hz, spec.pan_rate_hz,
    )


def _stereo(spec):
    if isinstance(spec, TextureSpec):
        return (
            spec.pan_period_s, spec.pan_ild_amplitude_db, radians(spec.pan_phase_deg),
            0, *spec.band_hz, spec.shared_fraction,
        )
    return (
        spec.lfo_period_s or 1, (spec.stereo_depth_db or 0) / 2, 0,
        spec.interaural_delay_us or 0, 0, 0, 0,
    )
