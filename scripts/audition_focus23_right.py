#!/usr/bin/env python3
"""Isolate the weak right-hand Lifeline tone while holding the mix gain fixed."""
from dataclasses import replace
from pathlib import Path

import numpy as np

from farfield.render import _edge_fade, db_to_gain, render_timeline, write_wav
from farfield.session import load_session
from farfield.timeline import resolve


def variants(session, seed=90210):
    """Yield synchronized versions with only the second pair's right tone varied."""
    timeline = resolve(session)
    target, = (layer for layer in timeline.layers
               if layer.group.name.startswith("persistent_199hz_left_"))
    solo = replace(timeline, layers=(target,), pink_layers=(), texture_layers=())
    right = render_timeline(solo, seed=seed)[:, 1].copy()
    mix = render_timeline(timeline, seed=seed)
    scale = db_to_gain(session.peak_dbfs) / np.max(np.abs(mix))
    settings = {"baseline": 1.0, "right-muted": 0.0}
    if session.name == "focus-23-ll-intro":
        left_db, right_db = target.group.ear_levels_db
        settings["right-minus3"] = db_to_gain(left_db - right_db - 3.0)
    for name, factor in settings.items():
        trial = mix.copy()
        trial[:, 1] += (factor - 1.0) * right
        audio = _edge_fade(trial * scale, session.sample_rate, session.edge_fade_s)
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
