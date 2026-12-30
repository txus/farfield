"""Describe a session in SSTIM, a shared vocabulary for sensory stimulation.

The JSON sidecar records a render in farfield's own terms. This states the
same tones, beats and pulses in published ones (https://w3id.org/sstim), as
Turtle, so a render can be compared with stimuli that other tools made.

What this cannot state faithfully is refused, not approximated. A SAM group
is one carrier under interaural phase modulation, a mechanism SSTIM does not
name yet: exporting it as a binaural beat would assert exactly what the
renderer takes care not to claim.
"""

from __future__ import annotations

from farfield.session import Glide, Group, Session, Tremolo, TremoloSplit
from farfield.timeline import Timeline
from farfield.voices import Voice, fundamental_voices

COVERAGE = (
    "Covers carriers, beats, pulses and noise bands. Does not cover levels, "
    "harmonic partials, the monaural beats between stacked carriers, "
    "crossfades, edge fades, or the filtering and movement of the noise."
)

_HEARD = {"modality": "auditory", "medium": "air-conducted-sound"}
_PLACEMENT = {"left": "ear-left", "right": "ear-right", "both": "ears"}


def _ends(value: float | Glide) -> tuple[float, float]:
    if isinstance(value, Glide):
        return value.start, value.end
    return float(value), float(value)


def _text(ends: tuple[float, float]) -> str:
    start, end = (round(v, 6) for v in ends)
    return f"{start:g} Hz" if start == end else f"{start:g} to {end:g} Hz"


def _beat_ends(group: Group, voice: Voice) -> tuple[float, float]:
    """The beat a fundamental voice takes part in, (0, 0) for a plain tone."""
    if group.pairs_spec is None:
        return _ends(group.beat)
    pair = group.pairs_spec[voice.key[0]]
    if pair.kind == "center":
        return _ends(pair.beat)
    if pair.kind == "explicit":
        return _ends(pair.right - pair.left)
    return 0.0, 0.0


def _modulations(group: Group, ear: str):
    """(ear, rate, signal shape, name) of each amplitude modulation."""
    if group.gate is not None:
        gate = group.gate
        yield ear, gate.rate_hz, "square", (
            f"pulses, duty {gate.duty:g}, depth {gate.depth:g}, "
            f"{gate.edge_ms:g} ms edges"
        )
    tremolo = group.tremolo
    if isinstance(tremolo, TremoloSplit):
        sides = ("left", "right") if ear == "both" else (ear,)
        parts = [(side, getattr(tremolo, side)) for side in sides]
    else:
        parts = [(ear, tremolo)] if isinstance(tremolo, Tremolo) else []
    for side, part in parts:
        if part.depth > 0.0:
            yield side, part.rate_hz, "sine", f"tremolo, depth {part.depth:g}"


def _check_describable(session: Session, timeline: Timeline) -> None:
    found = [
        name
        for name in ("sam", "rotation", "placement")
        if any(getattr(layer.group, name) is not None for layer in timeline.layers)
    ]
    if found:
        raise ValueError(
            f"the SSTIM export does not cover {' or '.join(found)}, which "
            f"{session.name!r} uses; leaving it out would describe a "
            "different sound"
        )


def sstim_turtle(session: Session, timeline: Timeline, base: str) -> str:
    """The session as SSTIM Turtle, its records named under the URL ``base``."""
    _check_describable(session, timeline)
    try:
        import sstim
    except ImportError as exc:
        raise ValueError(
            "--sstim needs the optional sstim package: pip install '.[sstim]'"
        ) from exc
    try:
        return _describe(sstim, session, timeline, base).to_turtle()
    except sstim.SstimError as exc:
        raise ValueError(str(exc)) from exc


def _describe(sstim, session: Session, timeline: Timeline, base: str):
    beds = timeline.pink_layers + timeline.texture_layers
    stimulus = sstim.Stimulus(
        base,
        label=session.title,
        regime="stochastic" if beds else "determinate",
        description=(
            f"farfield session {session.name!r}, fidelity {session.fidelity}. "
            f"{COVERAGE}"
        ),
    )
    signals: dict = {}

    def signal(ends: tuple[float, float], shape: str):
        """One signal per distinct rate, so layers that share a beat say so."""
        low, high = sorted(round(abs(v), 6) for v in ends)
        if ends[0] * ends[1] < 0.0:
            low = 0.0  # the glide passes through zero on its way
        key = (low, high, shape)
        if key not in signals:
            signals[key] = stimulus.signal(hz_min=low, hz_max=high, shape=shape)
        return signals[key]

    def span(layer) -> tuple[str, float]:
        start = layer.start_sample / timeline.sample_rate
        seconds = layer.n_samples / timeline.sample_rate
        return f"{start:g} to {start + seconds:g} s", seconds

    for layer in timeline.layers:
        group = layer.group
        when, seconds = span(layer)
        for voice in fundamental_voices(group):
            tone = (voice.freq_start, voice.freq_end)
            steady = voice.freq_start == voice.freq_end
            carrier = {"carrier_hz": round(tone[0], 6)} if steady else {}
            where = "both ears" if voice.ear == "both" else f"the {voice.ear} ear"
            what = f"{group.name}, {when}, {_text(tone)} tone in {where}"
            beat = _beat_ends(group, voice)
            modulations = list(_modulations(group, voice.ear))
            if any(beat):
                stimulus.channel(
                    f"{what}: {_text(beat)} binaural beat",
                    signal=signal(beat, "sine"),
                    seconds=seconds,
                    placement=_PLACEMENT[voice.ear],
                    parameter="frequency",
                    mechanism="binaural-beat",
                    **carrier,
                    **_HEARD,
                )
            elif not modulations:  # a pulsed tone is not also a steady one
                stimulus.channel(
                    what,
                    signal=signal(tone, "sine"),
                    seconds=seconds,
                    placement=_PLACEMENT[voice.ear],
                    parameter="amplitude",
                    mechanism="direct-presentation",
                    **_HEARD,
                )
            for ear, rate, shape, name in modulations:
                stimulus.channel(
                    f"{what}: {_text(_ends(rate))} {name}",
                    signal=signal(_ends(rate), shape),
                    seconds=seconds,
                    placement=_PLACEMENT[ear],
                    parameter="amplitude",
                    mechanism="amplitude-modulation",
                    **carrier,
                    **_HEARD,
                )

    for bed in beds:
        when, seconds = span(bed)
        if hasattr(bed.spec, "band_hz"):
            name, band = "Noise texture", bed.spec.band_hz
        else:
            # The FFT bed is silent below 10 Hz (see noise.shaped_fft); the
            # shift-register one is not high-passed.
            floor = 0.0 if bed.spec.algorithm == "lfsr" else 10.0
            name = f"{bed.spec.color.capitalize()} noise bed"
            band = (floor, timeline.sample_rate / 2)
        stimulus.channel(
            f"{name}, {when}",
            signal=signal(band, "noise"),
            seconds=seconds,
            placement="ears",
            parameter="amplitude",
            mechanism="direct-presentation",
            **_HEARD,
        )
    return stimulus
