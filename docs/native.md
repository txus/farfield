# Native synthesis

The CLI, visualizer and Python API all use the same Zig library for offline
and streaming synthesis. The old NumPy/SciPy renderer lives in
[`tests/reference`](../tests/reference) solely for parity checks and benchmarks.
It is excluded from wheels.

## Build and run

Use Zig 0.17.1 and Python 3.11 or newer from the checkout.

```sh
uv sync
zig build test
uv run pytest -q tests/test_native.py tests/test_zig*.py
uv run farfield render presets/focus-21-gaia.yaml --duration 60 -o gaia.wav
uv run farfield compile presets/focus-21-gaia.yaml --duration 60 -o gaia.ffpl
```

Installing the project from source builds the engine automatically. For
editable installs the library lives in `zig-out`. Rebuild after changing Zig
sources with `zig build -Doptimize=ReleaseFast`. Platform wheels contain the
library alongside the Python bindings and require no compiler at runtime.
Set `FARFIELD_LIBRARY` to an absolute file path to test a custom build.
Rendering fails explicitly if the library cannot load. Compiling a plan needs
only Python once the package is installed.

## Listen to the stream

```sh
uv run farfield play presets/focus-10.yaml --duration 30 --volume 0.2
```

The [desktop player](../farfield/playback.py) pulls stereo float32 blocks
on the main thread and queues up to 200 ms for the PortAudio callback.
It fades the edges and applies fixed gain with a linked ceiling of 0.5.
This preview will differ in level from a peak-normalized WAV. Ctrl-C fades
the next 50 ms block and discards the rest of the queue. Playback uses the
default device at the session rate. Linux requires a system PortAudio library.

## Python API

```python
from pathlib import Path
import numpy as np
from farfield import native
from farfield.session import load_session

session = load_session(Path("presets/focus-21-gaia.yaml"), total_duration_s=60)
plan = native.compile_plan(session)
audio = native.render_session(session, seed=42)  # mastered float64, (frames, 2)

# A stream accepts a Session, resolved Timeline or trusted compiled bytes.
buffer = np.empty((1024, 2), dtype=np.float32)
with native.Stream(plan, seed=42) as stream:
    while count := stream.read_into(buffer):
        block = buffer[:count]  # consume before the next read
```

`read(n)` allocates up to n stereo frames of float64 output. `read_into`
reuses a writable C-contiguous float32 or float64 array. It returns the number
of valid frames, clears any unused tail, and returns zero at EOF. The clock
counts generated frames at the authored sample rate. Separate handles own
independent state. Close a handle after the last read.

**Raw streams have no output ceiling.** Apply gain and peak control in the host
before playback. Use a worker to fill a queue ahead of the device callback.
The FFT has bursty compute costs. Hosts own resampling, interruptions, audible
position and stop fades. Live editing, indefinite holds, seeking and device
bindings are outside this first version. Choose the duration of a variable
hold when compiling. Fixed schedules preserve their authored duration.

## Native hosts

The [C header](../native/farfield.h) and [standalone C test](../tests/native_host.c)
show the complete interface. A host needs the library and a plan. Python resolves
duration, voice expansion, transitions and overlap phase handoffs before export.
Zig schedules and mixes the active layers for each requested frame range.
New presets using existing primitives require only a new plan.

```sh
zig build -Dstatic=true -Doptimize=ReleaseFast
cc -std=c11 -Inative tests/native_host.c zig-out/lib/libfarfield.a -lm -o .zig-cache/test-host
.zig-cache/test-host < gaia.ffpl

# Example cross-build, using a separate output directory
zig build -Dstatic=true -Doptimize=ReleaseFast -Dtarget=aarch64-ios --prefix zig-out/ios
```

The smoke test accepts a plan under 64 KiB on stdin. The library copies the
input on open, validates dimensions, versions and record ranges, and allocates
all streaming scratch space up front. Use trusted compiler output. Treat v1 as
an internal interchange format and retain the YAML for future recompilation.

FFPL v1 uses a 32-byte little-endian header (`<4sIIIIIQ` in Python) with magic
`FFPL`, version 1, sample rate, tone count, noise count, reserved zero and total
frame count. Tone records (41 doubles) precede noise records (24 doubles).
Field order follows [Tone](../native/tone.zig) and [Noise](../native/noise.zig).
The limit is 65,536 oscillators, 128 noise layers and 384 kHz. The host supplies
the seed, gain and final fades separately. Plans contain no audio.

## Parity

- For the same plan, seed and build, host block boundaries do not change samples.
  The tone engine evaluates phase from absolute sample positions. It integrates
  glides and sinusoidal FM analytically. Expect small floating-point differences
  from NumPy accumulation.
- Each FFT layer uses about 1.4 MiB for a 32,768-frame transform with 50% overlap.
  Two independent real streams share a complex transform. A seeded generator
  supplies phases. Stereo correlation, delay, sweep and pan state persist across
  reads. The reference uses whole-duration FFTs and different random draws.
  Compare spectra, stereo behaviour and levels. Independent ear levels can differ
  by over 1 dB for individual draws. Long LFSR beds estimate gain from one period.
- `native.render_timeline` returns the unmastered mix. `native.render_session`
  allocates the full mix and applies linked peak normalization and authored
  edge fades in place. The CLI applies its additional `--fade` as usual.
  Use streaming for memory independent of playback duration.

See [benchmarks](engine-benchmarks.md) for workload definitions and measurements.
