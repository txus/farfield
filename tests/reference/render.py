"""Sum resolved layers into stereo audio.

Levels within a session are relative, exactly as the patents state them
("Group B, 15 dB below Group A"); absolute output level is decided once, at
normalisation.
"""

from __future__ import annotations

import math
import warnings

import numpy as np

from farfield.session import (
    SAM_HEAD_SEPARATION_M,
    SAM_SPEED_OF_SOUND_MS,
)
from farfield.render import validate_timeline
from .noise import render_bed, render_texture
from .oscillators import TWO_PI, gate_envelope, phase_track
from farfield.session import Gate, Glide, Group, SamSpec, Session, Tremolo, TremoloSplit
from farfield.timeline import Layer, PinkLayer, TextureLayer, Timeline, resolve
from farfield.voices import expand_voices


def db_to_gain(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def fade_window(
    n_samples: int,
    fade_in: int,
    fade_out: int,
    coherent_in: bool = False,
    coherent_out: bool = False,
) -> np.ndarray:
    """Fade in/out ramps for a layer's crossfades at segment boundaries.

    Independent signals (or beds, which never pass coherent_in/out) use the
    equal-power sin/cos law so overlapping crossfades hold perceived level
    steady. A phase-aligned continuation of the *same* tone (see R1 handoff)
    is correlated with its neighbour, so equal-power over-sums it by up to
    +3 dB; those ends use a linear law instead, where an out+in pair of
    ramps sums to exactly 1 at every overlap sample — *except* when the
    collision branch below rescales a too-short window, which breaks that
    exact-sum property for both laws (pre-existing shape, not new here).
    Coherence is decided in timeline._voices_phase_locked by bounding the
    relative-phase drift between the two copies across the whole overlap,
    not just by matching their frequency at the boundary — a same-value
    join can still diverge across a long overlap (see SEAM_DRIFT_BOUND_CYCLES).
    The emerge block's fade-in drifts 0.10-0.98 cycle from the outgoing tone
    across its 2 s overlap depending on the preset; on most bundled presets
    that fails SEAM_DRIFT_BOUND_CYCLES and the seam is NOT coherent, keeping
    the equal-power law like any other decorrelating pair, but attention and
    concentration sit at the low end (0.10 cycles, inside the bound) and are
    coherent.
    """
    window = np.ones(n_samples, dtype=np.float64)
    fade_in = min(fade_in, n_samples)
    fade_out = min(fade_out, n_samples)
    if fade_in + fade_out > n_samples:
        # The two ramps would overlap and the fade-out write would clobber
        # the fade-in's tail. Scale both down proportionally so they
        # exactly partition the window with no overwrite and no step.
        ratio = n_samples / (fade_in + fade_out)
        fade_in = int(fade_in * ratio)
        fade_out = n_samples - fade_in
    if fade_in > 0:
        if coherent_in:
            window[:fade_in] = np.linspace(0.0, 1.0, fade_in, endpoint=False)
        else:
            ramp = np.linspace(0.0, np.pi / 2.0, fade_in, endpoint=False)
            window[:fade_in] = np.sin(ramp)
    if fade_out > 0:
        if coherent_out:
            window[n_samples - fade_out :] = np.linspace(
                1.0, 0.0, fade_out, endpoint=False
            )
        else:
            ramp = np.linspace(0.0, np.pi / 2.0, fade_out, endpoint=False)
            window[n_samples - fade_out :] = np.cos(ramp)
    return window


_EAR_COLUMN = {"left": 0, "right": 1}


def sam_modulator(phase: np.ndarray, spec: SamSpec) -> np.ndarray:
    """The unit-amplitude modulator m(Phi) for a SAM path type.

    Every path is a pure function of the modulator's ACCUMULATED PHASE and
    is 2*pi periodic in it. That is what makes the seam handoff work: the
    handoff wraps the phase mod 2*pi, and none of these needs an unwrapped
    phase or an absolute time. In particular the discontinuous path's
    sample-and-hold grid is anchored to phase (a step that divides 2*pi),
    never to sample index, so it survives the wrap unchanged.
    """
    if spec.path == "closed":
        # The patents' literal equation: a source traversing a closed orbit,
        # its interaural-delay projection sinusoidal.
        return np.sin(phase)
    if spec.path == "open":
        # "Oscillate between two points": the AZIMUTH is sinusoidal and the
        # delay follows sin(theta), so the source decelerates at the turns.
        # Normalised by sin(theta_max) so the peak deviation is still phi_p,
        # i.e. open and closed reach the same ITD extremes and differ only
        # in the trajectory between them. Degenerates to closed as the arc
        # narrows.
        theta = math.asin(
            min(
                1.0,
                spec.depth_rad
                / (math.pi * spec.carrier_hz)
                / (SAM_HEAD_SEPARATION_M / SAM_SPEED_OF_SOUND_MS),
            )
        )
        if theta <= 1e-12:
            return np.sin(phase)
        return np.sin(theta * np.sin(phase)) / math.sin(theta)
    # Assign exact boundaries to the new step even when wrapping the
    # incoming phase has put a tie a few floating-point ulps below it.
    step = TWO_PI / spec.steps
    return np.sin(np.floor(np.round(phase / step, decimals=9)) * step)


RENDER_BLOCK_SECONDS = 60.0
"""Length of one tonal render block.

Tonal layers render block-by-block so every per-voice temporary (frequency
ramp slice, phase track, tone buffer, envelope slice) is block-length
rather than layer-length: a long layer's working set is bounded at a few
hundred MB regardless of layer duration, while the mix buffer itself stays
full-length. Oscillator phase carries across block edges exactly — each
block starts at the wrapped phase the previous block ended on — so a
blocked render is phase-identical to a whole-layer render up to float
rounding, and block size is an implementation detail, not a parameter of
the sound (see tests/test_render_blocks.py's block-size invariance)."""


def _ramp_slice(
    start: float, end: float, n_samples: int, b0: int, b1: int
) -> np.ndarray:
    """The [b0, b1) slice of ``frequency_ramp(start, end, n_samples)``.

    Evaluated pointwise from the same linear trajectory (both endpoints
    inclusive over the FULL layer), so a block sees exactly the frequencies
    the whole-layer ramp would give it at those absolute sample indices.
    """
    if n_samples == 1:
        return np.full(b1 - b0, float(start), dtype=np.float64)
    idx = np.arange(b0, b1, dtype=np.float64)
    return float(start) + (float(end) - float(start)) * (idx / (n_samples - 1))


def _fade_window_slice(
    n_samples: int,
    fade_in: int,
    fade_out: int,
    coherent_in: bool,
    coherent_out: bool,
    b0: int,
    b1: int,
) -> np.ndarray:
    """The [b0, b1) slice of ``fade_window(...)``, evaluated pointwise.

    Same clamping and collision rules as fade_window; the ramps are
    functions of the absolute sample index within the layer, so a block
    boundary falling inside a fade region sees the identical gain values
    the whole-layer window carries there.
    """
    fade_in = min(fade_in, n_samples)
    fade_out = min(fade_out, n_samples)
    if fade_in + fade_out > n_samples:
        ratio = n_samples / (fade_in + fade_out)
        fade_in = int(fade_in * ratio)
        fade_out = n_samples - fade_in
    window = np.ones(b1 - b0, dtype=np.float64)
    idx = np.arange(b0, b1, dtype=np.float64)
    if fade_in > 0:
        rising = idx < fade_in
        if rising.any():
            frac = idx[rising] / fade_in
            window[rising] = frac if coherent_in else np.sin(np.pi / 2.0 * frac)
    if fade_out > 0:
        falling = idx >= n_samples - fade_out
        if falling.any():
            frac = (idx[falling] - (n_samples - fade_out)) / fade_out
            window[falling] = (
                1.0 - frac if coherent_out else np.cos(np.pi / 2.0 * frac)
            )
    return window


def _render_layer(
    out: np.ndarray,
    layer: Layer,
    sample_rate: int,
    phases: dict,
    block_samples: int,
) -> None:
    """Render one tonal layer into ``out`` (the full mix buffer), blocked.

    Phase continuity across block edges is the load-bearing property: every
    variable-rate oscillator (voice tones, tremolo LFOs, the gate's
    cycle counter) is an accumulator whose block starts at the
    wrapped phase the previous block ended on, and every other per-sample
    quantity (frequency ramps, fade windows, rotation and SAM) is a pure
    function of the absolute sample index — so sample k has the same value
    whether it falls mid-block or first-of-block, and no state is ever
    re-initialized at a boundary. Wrapping mod 2*pi at block edges is safe
    for the same reason the seam handoff's wrap is: every consumer of a
    phase is 2*pi-periodic in it (sin, and sam_modulator by construction).

    The cross-layer handoff contract is unchanged: on return, phases[key]
    holds each oscillator's phase AT sample ``n - fade_out_samples``, which
    is what a continuing layer starting at that absolute sample needs.
    """
    group = layer.group
    n = layer.n_samples
    h = n - layer.fade_out_samples
    gain = db_to_gain(group.level_db)
    rotation = group.rotation
    placement = group.placement
    sam = group.sam
    voices = expand_voices(group)

    # Running per-oscillator phase (seeded from the cross-layer store) and
    # the layer handoffs to publish once the whole layer has rendered.
    running: dict = {}
    handoffs: dict = {}

    def _sam_phase(key, frequency, indices):
        # SAM rates are constant within a layer. Compute phase directly
        # from layer-relative sample indices and a single incoming phase.
        # Accumulation per block can shift a held step by a whole sample.
        initial = phases.get(key, 0.0)
        if key not in handoffs:
            cycles = (frequency * h % sample_rate) / sample_rate
            handoffs[key] = (initial + TWO_PI * cycles) % TWO_PI
        return initial + (TWO_PI / sample_rate) * (indices * frequency % sample_rate)

    def _phase_block(key, freq, blen, b0):
        """One oscillator's phase track for this block, state carried."""
        initial = running.get(key)
        if initial is None:
            initial = phases.get(key, 0.0)
        track, end = phase_track(
            freq, blen, sample_rate, initial_phase=initial
        )
        if b0 <= h < b0 + blen:
            # track[i] is the phase AT sample b0+i, so this is exactly the
            # handoff phase_track would report for the whole layer.
            handoffs[key] = float(track[h - b0] % TWO_PI)
        elif h == n and b0 + blen == n:
            handoffs[key] = end
        running[key] = end
        return track

    for b0 in range(0, n, block_samples):
        b1 = min(n, b0 + block_samples)
        blen = b1 - b0
        buf = np.zeros((blen, 2), dtype=np.float64)

        if rotation is not None:
            idx = np.arange(
                layer.start_sample + b0,
                layer.start_sample + b1,
                dtype=np.float64,
            )
            s = np.sin(
                2.0 * np.pi * idx / (sample_rate * rotation.period_s)
                + np.radians(rotation.phase_deg)
            )
            rot_a = np.sqrt((1.0 + rotation.depth * s) / 2.0)
            rot_b = np.sqrt((1.0 - rotation.depth * s) / 2.0)

        def _place(samples, ear):
            if rotation is None:
                if ear == "both":
                    buf[:, 0] += samples
                    buf[:, 1] += samples
                else:
                    buf[:, _EAR_COLUMN[ear]] += samples
                return
            # A single shared LFO phase for every voice in the group: a
            # pair's left/right members already sit on opposite output
            # channels (see `near` below), so the shared phase alone makes
            # them counter-rotate 180 degrees apart in ILD. Adding a +pi
            # offset for right-ear voices (as an earlier version of this
            # law specified) cancels that channel swap instead of
            # reinforcing it, collapsing the pair to co-rotation (measured
            # 0.0 deg apart, not the ~180 deg the tape shows) — so no
            # ear-based offset is applied here.
            near = 1 if ear == "right" else 0
            buf[:, near] += samples * rot_a
            buf[:, 1 - near] += samples * rot_b

        if sam is not None:
            # S_L/S_R per US 2013/0010967 A1:
            #     S_L = A*sin(Phi_c + phi_p*m(Phi_m) + phi_L)
            #     S_R = A*sin(Phi_c - phi_p*m(Phi_m) + phi_R)
            # A SAM group emits no Voices and takes no rotation or
            # placement (rejected at parse time), so it bypasses the voice
            # loop; tremolo and the crossfade envelope below still apply.
            indices = np.arange(b0, b1, dtype=np.float64)
            carrier_phase = _sam_phase(
                (group.name, "sam", "carrier"), sam.carrier_hz, indices
            )
            modulator_phase = _sam_phase(
                (group.name, "sam", "modulator"), sam.rate_hz, indices
            )
            deviation = sam.depth_rad * sam_modulator(modulator_phase, sam)
            buf[:, 0] = np.sin(
                carrier_phase + deviation + math.radians(sam.offset_left_deg)
            )
            buf[:, 1] = np.sin(
                carrier_phase - deviation + math.radians(sam.offset_right_deg)
            )

        fm_deviation = None
        if group.fm is not None:
            # The absolute-sample LFO phase is independent of DSP block
            # length. Integrating its frequency trajectory in phase_track
            # keeps a continuous FM carrier across adjacent render blocks.
            absolute_idx = np.arange(
                layer.start_sample + b0, layer.start_sample + b1,
                dtype=np.float64,
            )
            fm_deviation = group.fm.deviation_hz * np.sin(
                2.0 * np.pi * group.fm.rate_hz * absolute_idx / sample_rate
                + np.radians(group.fm.phase_deg)
            )

        for voice in voices:
            freq = (
                voice.freq_start
                if voice.freq_start == voice.freq_end
                else _ramp_slice(voice.freq_start, voice.freq_end, n, b0, b1)
            )
            if fm_deviation is not None:
                freq = freq + fm_deviation
            key = (group.name,) + voice.key
            track = _phase_block(key, freq, blen, b0)
            _place(voice.amplitude * np.sin(track), voice.ear)

            if placement is not None and voice.ear != "both":
                # The crossfeed copy is the same oscillator at a constant
                # phase offset, so it needs no accumulator of its own:
                # sin(track + offset) IS its whole trajectory.
                low_ear = "right" if group.high_ear == "left" else "left"
                offset = placement.crossfeed_phase_deg
                if voice.ear != low_ear:
                    high_phase = placement.high_ear_crossfeed_phase_deg
                    offset = -offset if high_phase is None else high_phase
                cross = (
                    voice.amplitude * db_to_gain(placement.crossfeed_db)
                ) * np.sin(
                    track + np.radians(offset)
                )
                _place(cross, "left" if voice.ear == "right" else "right")

        if isinstance(group.tremolo, TremoloSplit):
            for ch, (ear, spec) in enumerate((("left", group.tremolo.left),
                                              ("right", group.tremolo.right))):
                rate_traj = (
                    _ramp_slice(spec.rate_hz.start, spec.rate_hz.end, n, b0, b1)
                    if isinstance(spec.rate_hz, Glide)
                    else float(spec.rate_hz)
                )
                track = _phase_block((group.name, "tremolo", ear),
                                     rate_traj, blen, b0)
                buf[:, ch] *= 1.0 - spec.depth * (0.5 + 0.5 * np.sin(track))
        elif group.tremolo is not None:
            tremolo = group.tremolo
            rate_traj = (
                _ramp_slice(tremolo.rate_hz.start, tremolo.rate_hz.end,
                            n, b0, b1)
                if isinstance(tremolo.rate_hz, Glide)
                else float(tremolo.rate_hz)
            )
            track = _phase_block((group.name, "tremolo"), rate_traj, blen, b0)
            buf *= (1.0 - tremolo.depth * (0.5 + 0.5 * np.sin(track)))[:, None]

        # Isochronic gating. Opt-in: with group.gate None this block does
        # not execute at all. The gate's phase is in CYCLES (see
        # gate_envelope), carried across blocks exactly like the sine
        # accumulators; the layer handoff at a mid-block h costs one extra
        # gate_envelope call in the single block that contains h.
        if group.gate is not None:
            gate = group.gate
            gate_rate = (
                _ramp_slice(gate.rate_hz.start, gate.rate_hz.end, n, b0, b1)
                if isinstance(gate.rate_hz, Glide)
                else float(gate.rate_hz)
            )
            gate_key = (group.name, "gate")
            initial = running.get(gate_key)
            if initial is None:
                initial = phases.get(gate_key, 0.0)
            shape, gate_end = gate_envelope(
                gate_rate,
                blen,
                sample_rate,
                duty=gate.duty,
                edge_s=gate.edge_ms / 1000.0,
                initial_phase=initial,
            )
            if b0 <= h < b1:
                _, handoffs[gate_key] = gate_envelope(
                    gate_rate,
                    blen,
                    sample_rate,
                    duty=gate.duty,
                    edge_s=gate.edge_ms / 1000.0,
                    initial_phase=initial,
                    handoff_index=h - b0,
                )
            elif h == n and b1 == n:
                handoffs[gate_key] = gate_end
            running[gate_key] = gate_end
            buf *= (1.0 - gate.depth * (1.0 - shape))[:, None]

        window = _fade_window_slice(
            n,
            layer.fade_in_samples,
            layer.fade_out_samples,
            layer.coherent_fade_in,
            layer.coherent_fade_out,
            b0,
            b1,
        )
        buf *= (gain * window)[:, None]
        # Opt-in fixed ear-level offsets. Keeping the legacy zero-gain path
        # unchanged preserves existing preset render samples and defaults.
        if group.ear_levels_db != (0.0, 0.0):
            buf *= np.array([db_to_gain(v) for v in group.ear_levels_db])[None, :]
        start = layer.start_sample + b0
        out[start : start + blen] += buf

    phases.update(handoffs)


def _render_pink_layer(
    layer: PinkLayer, sample_rate: int, seed: int
) -> np.ndarray:
    if layer.spec.level_db > -10.0 and layer.spec.color == "pink":
        warnings.warn(
            f"pink sound at {layer.spec.level_db:+.1f} dB is less than 10 dB "
            "below the beat signals; US5213562A recommends at least 10 dB",
            UserWarning,
            stacklevel=2,
        )
    rng = np.random.default_rng(seed)
    stereo = render_bed(layer.n_samples, sample_rate, layer.spec, rng)
    envelope = fade_window(
        layer.n_samples, layer.fade_in_samples, layer.fade_out_samples
    )
    return stereo * db_to_gain(layer.spec.level_db) * envelope[:, None]


def _render_texture_layer(
    layer: TextureLayer, sample_rate: int, seed: int
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    stereo = render_texture(layer.n_samples, sample_rate, layer.spec, rng)
    envelope = fade_window(
        layer.n_samples, layer.fade_in_samples, layer.fade_out_samples
    )
    return stereo * db_to_gain(layer.spec.level_db) * envelope[:, None]


def render_timeline(
    timeline: Timeline, seed: int = 0, block_samples: int | None = None
) -> np.ndarray:
    """Render a resolved timeline to a full-length (n, 2) float64 mix.

    Tonal layers render block-wise (see RENDER_BLOCK_SECONDS) so their
    working set is bounded; the mix buffer and the noise layers stay
    full-length. ``block_samples`` overrides the block length — the audio
    is invariant to it up to float rounding (tests/test_render_blocks.py),
    so it exists for those tests, not for tuning.
    """
    validate_timeline(timeline)
    if block_samples is None:
        block_samples = max(
            1, int(round(RENDER_BLOCK_SECONDS * timeline.sample_rate))
        )
    out = np.zeros((timeline.total_samples, 2), dtype=np.float64)
    phases: dict = {}
    for layer in timeline.layers:
        _render_layer(out, layer, timeline.sample_rate, phases, block_samples)
    for index, pink in enumerate(timeline.pink_layers):
        block = _render_pink_layer(pink, timeline.sample_rate, seed + index)
        start = pink.start_sample
        out[start : start + pink.n_samples] += block
    for index, texture in enumerate(timeline.texture_layers):
        block = _render_texture_layer(
            texture, timeline.sample_rate, seed + 1000 + index
        )
        start = texture.start_sample
        out[start : start + texture.n_samples] += block
    return out


def normalize(audio: np.ndarray, peak_dbfs: float) -> np.ndarray:
    if not math.isfinite(peak_dbfs) or peak_dbfs > 0:
        raise ValueError("peak_dbfs must be finite and at most 0 dBFS")
    peak = float(np.max(np.abs(audio)))
    if not math.isfinite(peak):
        raise ValueError("cannot normalize nonfinite audio")
    if peak == 0.0:
        return audio
    return audio * (db_to_gain(peak_dbfs) / peak)


def _edge_fade(audio: np.ndarray, sample_rate: int, edge_fade_s: float) -> np.ndarray:
    """Raised-cosine ramp on the head and tail of the final mix.

    Removes the session's hard-cut first/last sample (and the static-delay
    lead-in DC hold it exposes) without touching any resolved timing: this
    runs on the mix only, after the timeline has been fully rendered.
    """
    if edge_fade_s <= 0.0:
        return audio
    n = min(int(round(edge_fade_s * sample_rate)), len(audio) // 2)
    if n <= 0:
        return audio
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, n, endpoint=False)))
    window = np.ones(len(audio), dtype=np.float64)
    window[:n] = ramp
    window[len(audio) - n :] = ramp[::-1]
    return audio * window[:, None]


def render_session(session: Session, seed: int = 0) -> np.ndarray:
    timeline = resolve(session)
    audio = normalize(render_timeline(timeline, seed=seed), session.peak_dbfs)
    return _edge_fade(audio, session.sample_rate, session.edge_fade_s)
