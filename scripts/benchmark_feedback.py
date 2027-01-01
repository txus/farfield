"""Measure the synthetic input-to-bed path without opening an audio device."""
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

from farfield.feedback import Config, Feedback, Replay
from farfield.native import BedStream
from farfield.session import load_session


def trial(session, feature, seconds=12):
    config = Config(feature=feature, baseline_windows=4 if feature != "rms" else 0)
    with BedStream(session, seed=42) as bed:
        feedback = Feedback(bed, config)
        replay = Replay(feedback)
        block = np.empty((bed.sample_rate // 20, 2), dtype=np.float32)
        updates = []
        start = perf_counter_ns()
        try:
            for _ in range(seconds * 20):
                before = perf_counter_ns()
                replay.update()
                updates.append(perf_counter_ns() - before)
                if bed.read_into(block) != len(block):
                    raise RuntimeError("Unexpected end of bed")
            replay.update()
            elapsed = perf_counter_ns() - start
            if (feedback.window_count != seconds or feedback.sample_count != 256 * seconds
                    or not any(d.gain < 1 for d in feedback.decisions)
                    or not np.isfinite(block).all()):
                raise RuntimeError("Unexpected replay output")
            return elapsed / 1e6, float(np.percentile(updates, 95)) / 1e3
        finally:
            feedback.close()


def main():
    session = load_session(Path(__file__).resolve().parents[1] / "presets/focus-10.yaml")
    for feature in ("rms", "alpha"):
        trial(session, feature)
        times, updates = zip(*(trial(session, feature) for _ in range(3)))
        print(json.dumps(dict(feature=feature, seconds=12, median_ms=median(times),
                              realtime_x=12000 / median(times), update_p95_us=median(updates))))


if __name__ == "__main__":
    main()
