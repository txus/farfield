"""Time raw offline renders and native stream reads. See docs/engine-benchmarks.md."""

import argparse
import json
import platform
from dataclasses import replace
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

from farfield import native
from tests.reference import render as reference
from farfield.session import load_session
from farfield.timeline import resolve

PRESETS = Path(__file__).resolve().parents[1] / "presets"
SEED = 42


def workloads(seconds):
    # Preserve the segment's frequency endpoints, compressing glides to fit.
    for name, index in (("focus-10", 2), ("focus-11-gamma-theta-pink", 0), ("focus-21-gaia", 0)):
        session = load_session(PRESETS / f"{name}.yaml")
        segment = replace(session.segments[index], duration_s=seconds, overlap_s=0)
        timeline = resolve(replace(session, segments=(segment,), emerge=None))
        if name == "focus-10":
            yield "focus-10-tones", replace(timeline, pink_layers=(), texture_layers=())
            yield "focus-10-bed", replace(timeline, layers=())
        yield name, timeline


def offline(renderer, timeline):
    start = perf_counter_ns()
    audio = renderer(timeline, seed=SEED)
    elapsed = perf_counter_ns() - start
    if (audio.shape != (timeline.total_samples, 2)
            or not np.isfinite(audio).all() or not audio.any()):
        raise RuntimeError("Invalid render")
    return elapsed


def stream_trial(stream_type, timeline, block):
    buf = np.empty((block, 2), dtype=np.float64)
    reads = []
    remaining = timeline.total_samples
    start = perf_counter_ns()
    with stream_type(timeline, seed=SEED) as stream:
        opened = perf_counter_ns()
        while remaining:
            before = perf_counter_ns()
            frames = stream.read_into(buf)
            reads.append(perf_counter_ns() - before)
            if frames != min(block, remaining):
                raise RuntimeError(f"Unexpected read length {frames} with {remaining} remaining")
            remaining -= frames
    return perf_counter_ns() - start, opened - start, reads


def report(**values):
    print(json.dumps({k: round(v, 5) if isinstance(v, float) else v
                      for k, v in values.items()}), flush=True)


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=positive, default=10)
    parser.add_argument("--repeats", type=positive, default=3)
    parser.add_argument("--blocks", type=positive, nargs="+", default=[256, 4096])
    args = parser.parse_args()
    engines = {"python": reference.render_timeline, "zig": native.render_timeline}

    report(platform=platform.platform(), python=platform.python_version(), numpy=np.__version__,
           seed=SEED, seconds=args.seconds, repeats=args.repeats)
    for name, timeline in workloads(args.seconds):
        meta = dict(case=name, sample_rate=timeline.sample_rate, frames=timeline.total_samples)
        times = {key: [] for key in engines}
        for renderer in engines.values():
            offline(renderer, timeline)
        for i in range(args.repeats):
            for key in (reversed(engines) if i % 2 else engines):
                times[key].append(offline(engines[key], timeline))
        for key, samples in times.items():
            elapsed = median(samples)
            report(**meta, engine=key, median_ms=elapsed / 1e6,
                   realtime_x=args.seconds * 1e9 / elapsed,
                   speedup_vs_python=median(times["python"]) / elapsed)
        for block in args.blocks:
            stream_trial(native.Stream, timeline, block)
            trials = [stream_trial(native.Stream, timeline, block) for _ in range(args.repeats)]
            elapsed, opened, reads = zip(*trials)
            durations = [ns for trial in reads for ns in trial]
            report(**meta, engine="zig-stream", block=block,
                   block_ms=block * 1000 / timeline.sample_rate,
                   realtime_x=args.seconds * 1e9 / median(elapsed),
                   median_open_ms=median(opened) / 1e6,
                   median_read_ms=median(durations) / 1e6,
                   max_read_ms=max(durations) / 1e6)


if __name__ == "__main__":
    main()
