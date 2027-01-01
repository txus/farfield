#!/usr/bin/env python3
"""Isolate the weak right-hand Lifeline tone while holding the mix gain fixed."""
from dataclasses import replace
from pathlib import Path

import numpy as np

from farfield.native import _library, _path
from farfield.render import db_to_gain, render_timeline, write_wav
from farfield.session import PairSpec, load_session
from farfield.timeline import resolve


def variants(session, seed=90210):
    """Yield synchronized versions with only the second pair's right tone varied."""
    timeline = resolve(session)
    target, = (layer for layer in timeline.layers
               if layer.group.name.startswith("persistent_199hz_left_"))
    # Use one synthetic right tone at the left member's unity gain. Never
    # copy the noise or swells into the difference signal.
    intro = session.name == "focus-23-ll-intro"
    pair, = target.group.pairs_spec
    probe = replace(
        target.group,
        pairs_spec=(PairSpec(kind="mono", mono=pair.right if intro else 200.7277, ear="right"),),
        ear_levels_db=(0.0, 0.0),
    )
    solo = replace(timeline, layers=(replace(target, group=probe),),
                   pink_layers=(), texture_layers=(), swell_layers=())
    right = render_timeline(solo, seed=seed)[:, 1].copy()
    mix = render_timeline(timeline, seed=seed)
    scale = db_to_gain(session.peak_dbfs) / np.max(np.abs(mix))
    baseline = db_to_gain(target.group.ear_levels_db[1]) if intro else 0.0
    settings = {"baseline": baseline}
    if intro:
        settings.update({"right-muted": 0.0, "right-minus24": db_to_gain(-24.0)})
    else:
        settings["right-minus18"] = db_to_gain(-18.0)
    fade = max(0, round(session.sample_rate * session.edge_fade_s))
    master = _library(_path()).ff_master
    # Master only the difference at the same gain. Leave the other ear bit-identical.
    delta = np.zeros_like(mix)
    delta[:, 1] = right
    if not master(mix.ctypes.data, len(mix), db_to_gain(session.peak_dbfs), fade):
        raise ValueError("Invalid baseline")
    if not master(delta.ctypes.data, len(delta), float(np.max(np.abs(right))) * scale, fade):
        raise ValueError("Invalid right-ear probe")
    for name, factor in settings.items():
        audio = mix + (factor - baseline) * delta
        if not np.isfinite(audio).all() or np.max(np.abs(audio)) >= 1:
            raise ValueError(f"{name} exceeds the common output range")
        yield name, audio


def main():
    root = Path(__file__).resolve().parents[1]
    out = root / ".farfield-work" / "focus23-right"
    out.mkdir(parents=True, exist_ok=True)
    for label in ("intro", "free-flow"):
        path = root / "presets" / f"focus-23-ll-{label}.yaml"
        session = replace(load_session(path, total_duration_s=60), edge_fade_s=2.0)
        for name, audio in variants(session):
            write_wav(out / f"{label}-{name}.wav", audio, session.sample_rate)


if __name__ == "__main__":
    main()
