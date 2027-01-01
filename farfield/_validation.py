"""Shared timeline preflight for native plan compilation and analysis."""
from __future__ import annotations

import math

from .beats import CARRIER_CEILING_HZ
from .session import SAM_CARRIER_CEILING_HZ, Gate, Glide, Group, Tremolo, TremoloSplit
from .timeline import Timeline
from .voices import expand_voices


def db_to_gain(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def _am_margin(group: Group) -> float:
    """Upper sideband from tremolo and the first harmonic of any gate."""
    def fastest(mod: Tremolo | Gate | None) -> float:
        if mod is None or mod.depth == 0:
            return 0.0
        rate = mod.rate_hz
        return max(rate.start, rate.end) if isinstance(rate, Glide) else rate

    tremolo = group.tremolo
    if isinstance(tremolo, TremoloSplit):
        rate = max(fastest(tremolo.left), fastest(tremolo.right))
    else:
        rate = fastest(tremolo)
    return rate + fastest(group.gate)


def validate_timeline(timeline: Timeline) -> None:
    """Preflight signal bandwidth before allocating a full-length mix."""
    nyquist = timeline.sample_rate / 2
    if not math.isfinite(nyquist) or nyquist <= 0:
        raise ValueError("sample_rate must be positive and finite")
    for layer in timeline.texture_layers:
        if layer.spec.band_hz[1] >= nyquist:
            raise ValueError(f"texture band_hz must stay below Nyquist ({nyquist:g} Hz)")
    for layer in timeline.pink_layers:
        if layer.spec.shape and layer.spec.shape.peak_hz >= nyquist:
            raise ValueError(f"bed peak_hz must stay below Nyquist ({nyquist:g} Hz)")
    for layer in timeline.layers:
        sam = layer.group.sam
        if sam is not None and sam.carrier_hz > SAM_CARRIER_CEILING_HZ:
            # Belt and braces: _parse_sam already rejects this, but a Group
            # can be built directly in Python and the ceiling is a physical
            # limit on the technique, not a YAML nicety.
            raise ValueError(
                f"sam carrier {sam.carrier_hz:.1f} Hz exceeds the "
                f"{SAM_CARRIER_CEILING_HZ:.0f} Hz interaural-phase "
                "localisation ceiling"
            )
        margin = _am_margin(layer.group)
        if sam is not None and sam.carrier_hz + sam.rate_hz + margin >= nyquist:
            raise ValueError("SAM carrier and first sideband must stay below Nyquist")
        fm = layer.group.fm
        deviation = fm.deviation_hz if fm else 0.0
        # Carson's rule estimates the occupied FM half-bandwidth as
        # deviation + rate. This guard does not remove every higher sideband.
        if fm:
            margin += fm.rate_hz
        for voice in expand_voices(layer.group):
            if not (math.isfinite(voice.freq_start) and math.isfinite(voice.freq_end)):
                raise ValueError("carrier frequency must be finite")
            highest = max(voice.freq_start, voice.freq_end) + deviation
            lowest = min(voice.freq_start, voice.freq_end) - deviation
            pairs = layer.group.pairs_spec
            mono = pairs is not None and pairs[voice.key[0]].kind == "mono"
            if not mono and voice.ear != "both" and highest > CARRIER_CEILING_HZ:
                raise ValueError(
                    f"highest carrier {highest:.1f} Hz exceeds the binaural "
                    f"fusion ceiling of {CARRIER_CEILING_HZ:.0f} Hz"
                )
            if highest + margin >= min(nyquist, 20000.0):
                raise ValueError(
                    f"carrier and modulation band reach {highest + margin:g} Hz, "
                    "at or above the Nyquist or 20 kHz output limit"
                )
            if lowest < 0.0:
                raise ValueError(
                    f"negative frequency {lowest:.1f} Hz is not renderable"
                )
