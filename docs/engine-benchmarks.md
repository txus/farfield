# Benchmarking Zig against the Python reference

Run from the repository root with a release build and a quiet machine. Record the
CPU, Zig version and build options alongside the JSON Lines output.

```sh
zig version
zig build -Doptimize=ReleaseFast
uv run python -m scripts.benchmark_engine
```

The defaults render 10 seconds per case with one discarded warm-up and three
measured trials. For longer runs use `--seconds 60 --repeats 5 --blocks 128 512 4096`.
The benchmark imports the former Python renderer from `tests/reference`. It
allocates full-length buffers, so choose durations that fit comfortably in RAM.

## Workloads

Both renderers get the same resolved timeline at 48 kHz and seed 42. Each case
uses one standalone preset segment. Shortening a glide preserves its frequency
endpoints, so this measures a compressed session rather than a recording excerpt.

| Case | What it exercises |
| --- | --- |
| focus-10-tones | Third segment with the bed removed, three pairs with glides and tremolo |
| focus-10-bed | The same segment's brown noise with static interaural delay, tones removed |
| focus-10 | The two components together |
| focus-11-gamma-theta-pink | Three SAM groups, a theta pair and pink noise |
| focus-21-gaia | Rotating pairs, a moving shaped bed and panned texture |

## Interpreting the numbers

- **Offline** measures wall time inside each renderer's `render_timeline` with its
  default block size, including setup and output allocation. Python and Zig
  alternate running first. The comparison excludes YAML loading, shared timeline
  resolution, normalization, edge fades, file output and sanity checks.
  `speedup_vs_python` divides the reference median by the engine's median.
  Noise strategies differ, so timings compare the same synthesis tasks without
  assuming identical noise samples. Run parity tests separately.
- **Streaming** drains a new Zig stream into a reusable stereo float64 array as
  fast as possible. `realtime_x` divides audio duration by median elapsed time,
  including opening, Python calls, per-read instrumentation and closing.
  `median_open_ms` isolates setup. Read latency statistics include the first
  read and any partial final block, pooled across measured trials.
- **Playback** requires measuring the target device under load. Compare
  `max_read_ms` with `block_ms` to identify stalls that buffering must cover.
  Even fast averages can hide occasional slow reads. This benchmark uses no
  audio device and measures neither underruns nor power consumption.

## Apple M3 sample run

Zig 0.17.1 ReleaseFast, Python 3.14.6 and NumPy 2.5.1 on arm64 macOS.
These are medians with `--seconds 60 --repeats 3` after the test suite finished.

| Workload | Python ms | Zig ms | Zig speedup | Zig × realtime | Worst 256-frame read ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Focus 10 tones | 194.70 | 172.57 | 1.13× | 348 | 0.05 |
| Focus 10 bed | 100.56 | 72.61 | 1.38× | 826 | 0.36 |
| Focus 10 combined | 244.17 | 245.87 | 0.99× | 244 | 0.41 |
| Focus 11 gamma/theta/pink | 513.58 | 367.08 | 1.40× | 163 | 0.58 |
| Focus 21 Gaia | 821.23 | 637.90 | 1.29× | 94 | 0.83 |

At 48 kHz, 256 frames span 5.33 ms. The raw stream benchmark includes
Python calls. A read may trigger FFT generation, so keep synthesis off the
audio callback even when all observed reads fit their deadlines.

For the three mixed cases above, removing the noise layers and comparing
60 seconds of tonal output at a Zig block size of 997 gave relative RMS
errors of −120.7, −129.7 and −118.0 dB respectively. The comparison uses
20 log10 of the error norm divided by the Python reference norm.

For a separate memory check, three fresh Python processes imported both
backends and rendered the 120-second Focus 10 combined workload with seed
42. macOS `/usr/bin/time -l` reported peak RSS of 765 MiB for Python offline,
188 MiB for Zig offline and 100 MiB for Zig streaming into a reusable 4,096-frame
float64 buffer. These include the interpreter and imported modules. The raw
offline output alone occupies about 88 MiB.

The standalone C smoke test drained the full 30-minute Focus 10 plan
(6,896 bytes, 86,400,000 frames) through 257-frame float32 reads in 8.08 s
with 8.5 MiB peak RSS. This measures a raw, headless stream including a
sum-of-squares check. For a repeat run, build the test as shown in the
[native guide](native.md), then run

```sh
uv run farfield compile presets/focus-10.yaml -o .zig-cache/focus-10.ffpl
/usr/bin/time -l .zig-cache/test-host < .zig-cache/focus-10.ffpl
```
