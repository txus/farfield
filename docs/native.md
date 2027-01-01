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
position and any immediate fade of already queued samples. A program
(`FFPL`) includes its full schedule and sizes variable holds at compilation.

## Standalone beds and adjustable holds

```sh
uv run farfield play presets/focus-10.yaml --bed
uv run farfield play presets/focus-10.yaml --bed --duration 10:00
uv run farfield play presets/sleep-90.yaml --bed --segment 2
uv run farfield compile presets/focus-10.yaml --bed -o focus-10.ffbd
```

A bed includes the selected section's voices, noise and texture. It starts
with fresh oscillator phases, bypassing adjacent sections and the return.
The 17 Quick Play choices use their designated sections. Other single-section
presets work automatically. Specify a zero-based `--segment` for custom
multi-section sessions, Sleep 90 or SAM Gamma. The compiler resolves the
selection once. A single FFBD file supports every hold duration.

In an interactive terminal type a new remaining duration in seconds or M:SS,
`forever` or `stop`, then press Enter. An edit takes effect after already
buffered audio. Ctrl-C fades the next audible block. Carrier, gate and
tremolo glides reach their final rates after 20 minutes. Short timers leave
their slopes intact. Longer holds continue from the same phase, with no
restart of the modulation, noise generator or delay lines.

```python
with native.BedStream(session, duration=60, seed=42) as bed:
    first = bed.read(4096)
    bed.set_hold(None)   # keep playing indefinitely
    second = bed.read(4096)
    bed.set_hold(120)    # 120 seconds from the next generated frame
    bed.stop()           # request a short release instead
    tail = bed.read(4096)
```

For a native host, open trusted `FFBD` bytes with `ff_open_bed`. The bed
starts indefinitely. Call `ff_set_hold(stream, frames)` to replace the
remaining time. Zero clears the timer. `ff_frames` returns the absolute end
frame or zero for indefinite playback (Python exposes `None`). The 30 ms
attack and release shorten for brief beds. `ff_stop` requests a release at
the next generated frame. Continue reading until EOF. Stopped or ended beds
reject further changes. To restart, open a fresh handle.

Send control requests to the same worker that calls `ff_read_f32`. Serialize
requests between reads. Track the device playback clock separately from
`ff_position` so UI or sensor events can be aligned with audible output.
Only the timer and stop are mutable. The library does not change gain to
match external player targets or implement live pitch changes, seeking or
device integration.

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
.zig-cache/test-host < focus-10.ffbd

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
Independent stereo uses noise mode 4. In this mode the pan amplitude holds
the fixed left-minus-right level in dB and the high cutoff slot holds a band
count. After all fixed records, append each independent layer’s band records
in order. Each record contains three little-endian doubles (low Hz, exclusive
high Hz, signed correlation). Bands must be sorted and disjoint. Earlier
plans have no extra records and keep the same layout. Older hosts must update
their native library before playing plans that use independent stereo.

The compiler puts table-driven noise rows after all ordinary beds. Each
table follows the independent band payload in the same order as its row.
Modes 5 and 6 use the pan period slot for the repeating cycle in seconds.

- Mode 5 uses the low and high cutoff slots for the density and motion row
  counts. Each density row contains Hz and two power densities in dB/Hz.
  Each motion row contains low and high Hz, cycles per period, two depths
  in dB and two phases in degrees. The pan amplitude slot gives the frequency
  above which the signed correlation in the shared slot applies. A streaming
  FFT interpolates the density curve and overlaps adjacent frames by 50%.
- Mode 6 stores the number of tonal components in the high cutoff slot.
  Each component supplies four envelope boundaries in seconds, frequency
  in Hz, two linear peak gains and a right-ear phase offset in radians.
  Envelopes that wrap across a cycle keep their phase across that boundary.

Both modes support finite FFPL sections and sustained FFBD playback.
They require a host built with [table support](../native/tables.zig). Keep
playback gain conservative since a live stream has no offline peak pass.

Field order follows [Tone](../native/tone.zig) and [Noise](../native/noise.zig).
The limit is 65,536 oscillators, 128 noise layers and 384 kHz. The host supplies
the seed and playback gain. FFBD v1 uses the same layout with magic `FFBD`.
Its frame count describes the glide span. Every layer starts at frame zero
and covers that span without segment fades. The engine applies the live
envelope to their combined output. Plans contain no audio.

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

## Cross-compilation in CI

Each PR and push to main builds baseline CPU static archives on Linux for
ARM64 iOS devices, ARM64 iOS Simulator, Apple Silicon macOS, ARM64 Android,
ARM64 Linux and x86-64 Windows GNU. Download the corresponding
`farfield-<target>` workflow artifact within seven days for the archive,
C header and license files. Device and simulator archives are separate.
These jobs check archive contents and the header. The Linux native job also
links and runs a C host. Cross-build success alone does not test playback
on a target device.
