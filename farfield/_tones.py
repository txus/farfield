"""Compile resolved groups into native/tone.zig's flat Tone records.

Each record is independently seekable. A ramp (initial phase, Hz, Hz/sample)
integrates at sample i as i * (Hz + (i - 1) * slope / 2) / sample_rate
cycles. Crossfading voices hand off at the *start* of the overlap.
"""

import math

import numpy as np

from farfield._validation import db_to_gain
from farfield.session import (
    SAM_HEAD_SEPARATION_M,
    SAM_SPEED_OF_SOUND_MS,
    Glide,
    TremoloSplit,
)
from farfield.timeline import Layer, Timeline
from farfield.voices import expand_voices

TONE_FIELDS = 41
TAU = math.tau


def _layer(layer: Layer, rate: int, phases: dict):
    group = layer.group
    n = layer.n_samples
    h = n - layer.fade_out_samples
    attack, release = min(layer.fade_in_samples, n), min(layer.fade_out_samples, n)
    if attack + release > n:
        attack = int(attack * (n / (attack + release)))
        release = n - attack
    window = (
        layer.start_sample, n, attack, release,
        layer.coherent_fade_in, layer.coherent_fade_out,
    )
    left, right = (db_to_gain(group.level_db) * db_to_gain(level)
                   for level in group.ear_levels_db)
    handoffs = {}

    def ramp(key, hz, *, cycles=False, extra=0.0):
        """Seed this layer and publish its phase at the next layer's start."""
        key = (group.name, *key)
        initial = phases.get(key, 0.0)
        first, last = (hz.start, hz.end) if isinstance(hz, Glide) else (hz, hz)
        slope = (last - first) / (n - 1) if n > 1 else 0.0
        turns = h * (first + (h - 1) * slope * 0.5) / rate
        period = 1.0 if cycles else TAU
        handoffs[key] = (initial + period * turns + extra) % period
        return initial, first, slope

    def tremolo(spec, *suffix):
        if spec is None:
            return (0.0,) * 4
        return (*ramp(("tremolo", *suffix), spec.rate_hz), spec.depth)

    trem = group.tremolo
    if isinstance(trem, TremoloSplit):
        envelopes = tremolo(trem.left, "left") + tremolo(trem.right, "right")
    else:
        envelopes = tremolo(trem) * 2
    gate = group.gate
    if gate:
        envelopes += (*ramp(("gate",), gate.rate_hz, cycles=True),
                      gate.depth, gate.duty, gate.edge_ms / 1000)
    else:
        envelopes += (0.0,) * 6

    sam = group.sam
    if sam:
        def seed(which, hz):
            key = (group.name, "sam", which)
            initial = phases.get(key, 0.0)
            handoffs[key] = (initial + TAU * ((hz * h % rate) / rate)) % TAU
            return initial

        theta = 0.0
        if sam.path == "open":
            theta = math.asin(min(1.0, sam.depth_rad / (math.pi * sam.carrier_hz)
                                  / (SAM_HEAD_SEPARATION_M / SAM_SPEED_OF_SOUND_MS)))
        yield (
            *window, left, right, seed("carrier", sam.carrier_hz),
            sam.carrier_hz, 0.0, 0.0, *((0.0,) * 8),
            seed("modulator", sam.rate_hz), sam.rate_hz, sam.depth_rad, theta,
            TAU / sam.steps if sam.path == "discontinuous" else 0.0,
            math.radians(sam.offset_left_deg), math.radians(sam.offset_right_deg),
            *envelopes,
        )

    rotation = group.rotation
    pan = ((TAU / (rotation.period_s * rate), rotation.depth,
            math.radians(rotation.phase_deg)) if rotation else (0.0,) * 3)
    fm = group.fm
    modulation = (0.0,) * 3
    advance = 0.0
    if fm:
        # Exact discrete sum of a sinusoidal frequency deviation over h samples.
        half = math.pi * fm.rate_hz / rate
        phase = math.radians(fm.phase_deg) + 2 * half * layer.start_sample
        scale = (TAU * fm.deviation_hz / rate) / math.sin(half)
        modulation = half, phase, scale
        advance = scale * math.sin(h * half) * math.sin(phase + (h - 1) * half)

    for voice in expand_voices(group):
        cross = offset = 0.0
        if group.placement and voice.ear != "both":
            p = group.placement
            cross = db_to_gain(p.crossfeed_db)
            offset = p.crossfeed_phase_deg
            if voice.ear == group.high_ear:
                high = p.high_ear_crossfeed_phase_deg
                offset = -offset if high is None else high
        freq = Glide(voice.freq_start, voice.freq_end)
        yield (
            *window, left * voice.amplitude, right * voice.amplitude,
            *ramp(voice.key, freq, extra=advance),
            {"left": -1, "both": 0, "right": 1}[voice.ear],
            cross, math.radians(offset), *pan, *modulation,
            *((0.0,) * 7), *envelopes,
        )
    phases.update(handoffs)


def tones(timeline: Timeline) -> np.ndarray:
    phases = {}
    rows = [row for layer in timeline.layers
            for row in _layer(layer, timeline.sample_rate, phases)]
    return np.asarray(rows, dtype=np.float64).reshape(len(rows), TONE_FIELDS)
