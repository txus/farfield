"""Public Zig rendering API, audio utilities and session metadata."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf

from ._validation import db_to_gain, validate_timeline
from .native import render_session, render_timeline
from .session import Glide, Session
from .timeline import PinkLayer, TextureLayer, Timeline
from .voices import fundamental_voices


def normalize(audio: np.ndarray, peak_dbfs: float) -> np.ndarray:
    if not math.isfinite(peak_dbfs) or peak_dbfs > 0:
        raise ValueError("peak_dbfs must be finite and at most 0 dBFS")
    peak = float(np.max(np.abs(audio)))
    if not math.isfinite(peak):
        raise ValueError("cannot normalize nonfinite audio")
    if peak == 0.0:
        return audio
    return audio * (db_to_gain(peak_dbfs) / peak)


def write_wav(path: Path, audio: np.ndarray, sample_rate: int) -> None:
    # Check before opening the destination. Avoid a full-size temporary
    # array for long sessions. Allow rounding error at exactly 0 dBFS.
    limit = 1.0 + 1e-12
    if not (np.min(audio) >= -limit and np.max(audio) <= limit):
        raise ValueError("WAV samples must be finite and within [-1, 1]")
    sf.write(str(path), audio, sample_rate, subtype="PCM_24")


def sidecar(session: Session, timeline: Timeline) -> dict:
    rate = timeline.sample_rate

    def carriers(group, *, end: bool) -> dict:
        # Fundamentals only, deduped: the sidecar's carrier lists drive the
        # visualizer's meters, so harmonic partials would double-count them.
        voices = fundamental_voices(group)
        attr = "freq_end" if end else "freq_start"

        def ears(*wanted: str) -> list[float]:
            return sorted({
                round(getattr(v, attr), 6) for v in voices if v.ear in wanted
            })

        return {"left": ears("left", "both"), "right": ears("right", "both")}

    layers = []
    for layer in timeline.layers:
        start_beat, end_beat = layer.group.beat_bounds()
        layers.append(
            {
                "group": layer.group.name,
                "level_db": layer.group.level_db,
                **(
                    {"ear_levels_db": {
                        "left": layer.group.ear_levels_db[0],
                        "right": layer.group.ear_levels_db[1],
                    }}
                    if layer.group.ear_levels_db != (0.0, 0.0)
                    else {}
                ),
                "start_s": layer.start_sample / rate,
                "end_s": (layer.start_sample + layer.n_samples) / rate,
                "beat_start": start_beat,
                "beat_end": end_beat,
                "pairs": (
                    len(layer.group.pairs_spec)
                    if layer.group.pairs_spec is not None
                    else layer.group.pairs
                ),
                "carriers_start": carriers(layer.group, end=False),
                "carriers_end": carriers(layer.group, end=True),
                # Only present when in use: a null on every layer of every
                # existing session would be noise in a file people read.
                **(
                    {
                        "gate": {
                            "rate_hz": (
                                {
                                    "from": layer.group.gate.rate_hz.start,
                                    "to": layer.group.gate.rate_hz.end,
                                }
                                if isinstance(layer.group.gate.rate_hz, Glide)
                                else layer.group.gate.rate_hz
                            ),
                            "depth": layer.group.gate.depth,
                            "duty": layer.group.gate.duty,
                            "edge_ms": layer.group.gate.edge_ms,
                        }
                    }
                    if layer.group.gate is not None
                    else {}
                ),
                **(
                    {"placement": {
                        "high_ear": layer.group.high_ear,
                        "crossfeed_db": layer.group.placement.crossfeed_db,
                        "crossfeed_phase_deg": layer.group.placement.crossfeed_phase_deg,
                        "high_ear_crossfeed_phase_deg": (
                            layer.group.placement.high_ear_crossfeed_phase_deg
                        ),
                    }}
                    if layer.group.placement is not None
                    and layer.group.placement.high_ear_crossfeed_phase_deg is not None
                    else {}
                ),
                **(
                    {"fm": {
                        "rate_hz": layer.group.fm.rate_hz,
                        "deviation_hz": layer.group.fm.deviation_hz,
                        "phase_deg": layer.group.fm.phase_deg,
                    }}
                    if layer.group.fm is not None
                    else {}
                ),
                "rotation": (
                    {
                        "period_s": layer.group.rotation.period_s,
                        "depth": layer.group.rotation.depth,
                        "phase_deg": layer.group.rotation.phase_deg,
                    }
                    if layer.group.rotation is not None
                    else None
                ),
                "sam": (
                    {
                        "carrier_hz": layer.group.sam.carrier_hz,
                        "rate_hz": layer.group.sam.rate_hz,
                        "depth_rad": layer.group.sam.depth_rad,
                        "arc_deg": layer.group.sam.arc_deg,
                        "path": layer.group.sam.path,
                        "steps": (
                            layer.group.sam.steps
                            if layer.group.sam.path == "discontinuous"
                            else None
                        ),
                        "offset_left_deg": layer.group.sam.offset_left_deg,
                        "offset_right_deg": layer.group.sam.offset_right_deg,
                        "peak_itd_us": layer.group.sam.peak_itd_s() * 1e6,
                    }
                    if layer.group.sam is not None
                    else None
                ),
            }
        )

    # The key stays "pink" — the visualizer reads payload.session.pink — but
    # the entries describe whatever colour the bed actually is.
    def _bed_entry(p: PinkLayer) -> dict:
        entry = {
            "level_db": p.spec.level_db,
            "algorithm": p.spec.algorithm,
            "color": p.spec.color,
            "slope_db_per_decade": p.spec.resolved_slope(),
            "surf_rate_hz": p.spec.surf_rate_hz,
            "surf_depth": p.spec.surf_depth,
            "surf_phase_deg": p.spec.surf_phase_deg,
            "stereo_mode": p.spec.stereo_mode,
            "start_s": p.start_sample / rate,
            "end_s": (p.start_sample + p.n_samples) / rate,
        }
        # Mode-specific stereo parameters are only meaningful (and only set)
        # for the mode that uses them, so they appear only when in use rather
        # than as a row of nulls on every bed.
        if p.spec.spectrum is not None:
            entry["spectrum"] = {
                "density_db": [list(row) for row in p.spec.spectrum.density_db],
                "period_s": p.spec.spectrum.period_s,
                "motion": [list(row) for row in p.spec.spectrum.motion],
                "correlation": p.spec.spectrum.correlation,
                "correlation_above_hz": p.spec.spectrum.correlation_above_hz,
            }
        if p.spec.lfo_period_s is not None:
            entry["lfo_period_s"] = p.spec.lfo_period_s
        if p.spec.stereo_depth_db is not None:
            entry["stereo_depth_db"] = p.spec.stereo_depth_db
        if p.spec.interaural_delay_us is not None:
            entry["interaural_delay_us"] = p.spec.interaural_delay_us
        if p.spec.interaural_level_db is not None:
            entry["interaural_level_db"] = p.spec.interaural_level_db
        if p.spec.correlated_bands:
            entry["correlated_bands"] = [
                {
                    "band_hz": [lo, hi],
                    "shared_fraction": fraction,
                    "shared_polarity": polarity,
                }
                for lo, hi, fraction, polarity in p.spec.correlated_bands
            ]
        return entry

    pink = [_bed_entry(p) for p in timeline.pink_layers]

    def _texture_entry(t: TextureLayer) -> dict:
        return {
            "band_hz": list(t.spec.band_hz),
            "level_db": t.spec.level_db,
            **({"shared_fraction": t.spec.shared_fraction} if t.spec.shared_fraction else {}),
            "pan": {
                "period_s": t.spec.pan_period_s,
                "ild_amplitude_db": t.spec.pan_ild_amplitude_db,
                "phase_deg": t.spec.pan_phase_deg,
            },
            "surf_rate_hz": t.spec.surf_rate_hz,
            "surf_depth": t.spec.surf_depth,
            "surf_phase_deg": t.spec.surf_phase_deg,
            "start_s": t.start_sample / rate,
            "duration_s": t.n_samples / rate,
        }

    texture = [_texture_entry(t) for t in timeline.texture_layers]

    return {
        "name": session.name,
        "title": session.title,
        "fidelity": session.fidelity,
        "notes": session.notes,
        "sample_rate": rate,
        "duration_s": timeline.total_samples / rate,
        "layers": layers,
        "pink": pink,
        "texture": texture,
        **({"tonal_swells": [
            {
                "start_s": layer.start_sample / rate,
                "duration_s": layer.n_samples / rate,
                "enabled": layer.spec.enabled,
                "level_db": layer.spec.level_db,
                "period_s": layer.spec.period_s,
                "events": len(layer.spec.events),
            } for layer in timeline.swell_layers
        ]} if timeline.swell_layers else {}),
    }


def fade_edges(audio: np.ndarray, sample_rate: int, fade_s: float) -> np.ndarray:
    """Raised-cosine fade-in and fade-out on a rendered (n, 2) mix.

    Each fade is clamped to a quarter of the render so short sessions are
    never faded into silence."""
    if fade_s <= 0:
        return audio
    n = min(int(round(fade_s * sample_rate)), len(audio) // 4)
    if n < 1:
        return audio
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(n) / n)
    audio = audio.copy()
    audio[:n] *= ramp[:, None]
    audio[-n:] *= ramp[::-1, None]
    return audio
