# 🌌 farfield

[![tests](https://github.com/kybos-science/farfield/actions/workflows/test.yml/badge.svg)](https://github.com/kybos-science/farfield/actions/workflows/test.yml)

Mind awake, body asleep.

Farfield is an open-source engine for binaural beats. Play a session in
real time, render it to an audio file or analyze its spectrum. You can
also try [experimental EEG neurofeedback](#experimental-eeg-neurofeedback)
with a simulated signal or a Muse S Athena headset.

The presets draw on Robert Monroe’s expired patents and our spectral
analysis of classic Gateway-era recordings. Each session is a plain YAML
file you can edit and measure with the same tools we used to build it.

## What it does

- **Layered sessions**: multiple simultaneous carrier pairs with
  scheduled beat frequencies, phase-coherent segment crossfades, and
  glide-free seams.
- **Spatial angle modulation (SAM)**: antiphase sinusoidal phase
  modulation of a shared carrier —
  `S_L/R(t) = A·sin[2πf_s·t ± φ_p·sin(2πf_m·t)]` — which produces a
  40 Hz beat percept where a conventional binaural pair won't fuse. See
  [`docs/monroe-sound-science.md`](docs/monroe-sound-science.md) for the
  math and the detector that verifies it.
- **Noise beds**: pink/brown noise with slow amplitude modulation
  ("surf"), stereo decorrelation, and band-limited moving textures.
- **An analysis pipeline** (`farfield.analysis`): coherent FFTs, envelope
  demodulation, and mid/side complex projection that separates true phase
  modulation from amplitude panning. It measures carriers, beat rates,
  modulation depths and layer timelines from any stereo recording — it's
  how the measured presets were made, and how the test suite verifies
  every render against its numbers.
- **Bundled presets** (in [`presets/`](presets/)) in five provenance
  groups, strongest first:
  measured from the original tapes, measured from the MSS remasters, from
  the patents, best-effort reconstructions, and original designs. The
  measurement data behind the first two groups is published in
  [`docs/tape-analysis/`](docs/tape-analysis/). Best-effort presets are
  community-contributed guesses at a recording that farfield has not
  verified with its own pipeline; their notes say what is claimed and
  what was chosen by ear.

The measured presets were reverse engineered by spectral analysis of
personal copies of the classic gateway-era recordings and their modern
remasters; the rest implement techniques from the now-public-domain
patents (US 3,884,218; US 5,213,562; US 5,356,368) and their abandoned
SAM successors. No audio from any recording is included or reproduced —
presets are measured numbers, re-synthesized from scratch.

## Quick start

Requires Python ≥ 3.11. Building from source also requires Zig 0.17.1
on your PATH. Both uv and pip build the library during installation.
Platform wheels include the compiled engine.

```sh
git clone https://github.com/txus/farfield && cd farfield

# run straight from the repo with uv, no install:
uv run farfield render presets/focus-10.yaml

# or install the CLI on your PATH:
uv tool install .    # with uv
pip install .        # with plain pip
farfield render presets/focus-10.yaml
```

## Synthesis engine

Farfield uses Zig for both streaming and offline synthesis. Python loads
YAML, resolves the timeline and compiles the plan. Native hosts can play
that same plan without Python.

```sh
uv run farfield compile presets/focus-10.yaml -o focus-10.ffpl
```

See the [native guide](docs/native.md) for the Python API, cross-compilation
and [benchmarks](docs/engine-benchmarks.md).

## Lab Streaming Layer

Use `--lsl` with `farfield play` to stream optional playback and feedback
markers to LabRecorder alongside other lab streams. With `--bed`, use
`--lsl-input SESSION` to follow an existing libeeg publisher without
opening a second headset connection. See the [LSL setup
and timing guide](docs/lsl.md) for recording and event fields.

## Experimental EEG neurofeedback

A live sound bed can respond to one EEG measurement at a time. For
example, choose alpha power and Farfield will gently lower the volume in
both ears as it rises above your baseline. The pitches and beat frequency
stay the same. If the signal drops out or fails quality checks, the
volume returns to its original level.

Try the [simulated demo or live setup](docs/neurofeedback.md) with
[libeeg](https://github.com/kybos-science/libeeg) (driver ABI 2, analysis
API 1). Live input uses a Muse S Athena. Neither mode records EEG.
A change in alpha power alone cannot tell you whether you have reached a
particular mental state. Ordinary playback and rendering work without
libeeg.

## Usage

```sh
farfield list                          # list the presets in ./presets
farfield list path/to/dir              # or in any directory
farfield play presets/focus-10.yaml --duration 30  # listen to the first 30 seconds
farfield play presets/focus-10.yaml --bed       # sustain the Focus 10 section
farfield play presets/focus-10.yaml --bed --duration 5:00
farfield render presets/focus-10.yaml  # render a session to WAV
farfield describe presets/focus-10-mss.yaml   # print a session timeline
farfield plot presets/focus-10-mss.yaml       # self-contained HTML visualizer
```

`play` streams to the default stereo output. Start with low device volume.
Press Ctrl-C to fade out and stop. Use `--volume` for linear gain (0 to 1,
default 0.2) and `--seed` for reproducibility. For a fixed schedule,
`--duration` limits playback to a preview. For adjustable sessions it sizes
the hold as in `render`. Linux playback needs PortAudio (e.g. `libportaudio2`).

**Bed playback** starts directly in the sustained section, skipping the
introduction and return. With no timer it continues until stopped. During
playback type a remaining duration like `2:30`, `forever` to remove the timer,
or `stop` to fade out, then press Enter. Glides run once over 20 minutes
and stay at their final rates. Changing the timer leaves the sound running.
Use `--segment INDEX` with `--bed` to choose another section (counting from
zero). Sleep 90 and SAM Gamma require an explicit section.

The CLI takes plain paths — sessions are YAML files, and the bundled
presets in [`presets/`](presets/) are ordinary examples of them, not a
registry. Renders get an 8 s fade-in/out (`--fade 0` disables), `--seed`
makes them reproducible, and `--json` writes a sidecar describing every
layer.

For a moving texture, set `shared_fraction` inside the segment's
`texture` mapping to choose a left/right correlation before panning.
The default `0` keeps the streams independent. At `1` they share the
same noise and retain separate pan gains. For example, `shared_fraction: 0.46`
mixes 0.46 times the left stream with √(1 − 0.46²) times the independent
right stream. The final mix can have a different correlation. The JSON
sidecar includes the setting when it is nonzero.

## Checking a session

Use `farfield describe` to check a session before rendering. If a requested
duration cannot fit the fixed passages and crossfades, the error gives the
minimum length. Adjustable holds share the available time to within one sample.

- Set `output.peak_dbfs` to a finite value at or below 0. WAV export rejects
  nonfinite samples and levels outside the PCM range.
- Keep tones, harmonics and texture bands below half the sample rate.
  For FM, leave room above the carrier for the deviation plus the modulation
  rate. This bandwidth estimate does not cover every higher sideband.
- Use `algorithm: fft` for two-stream crossfades or custom spectral shaping.
  The fixed LFSR generator supports pink noise with pan or static stereo.
- Discontinuous SAM requires at least three steps. SAM supports tremolo
  but rejects isochronic gates.

The visualizer uses longer windows for closely spaced tones. Hover over a
meter for its measurement duration. A dash means the available audio or
the four-second window limit prevents a separate estimate for that tone.

## Adjustable Focus holds

The edition-specific holds use Mik’s *Focus Level Signal Index* and
the accompanying recording analyses. Each best-effort preset models a
steady passage without guided entry or return. Check `default_total`
in the YAML or change the length with `--duration`.

```sh
uv run farfield render presets/focus-25-voyager.yaml --duration 20:00 --json
uv run farfield describe presets/focus-42-sliv.yaml
```

| Focus | Preset names | What differs |
| --- | --- | --- |
| 18 | `focus-18-heart-space`, `focus-18-hl-intro` | Rotating and fixed-ear holds. Compare the [four pairs](docs/tape-analysis/focus18-excerpt-analysis.md) and [background levels](docs/tape-analysis/focus18-band-audit.md). |
| 21 | `focus-21-gaia`, `focus-21-gv`, `focus-21-x27` | Gaia exchanges tones between ears. GV and X27 use different upper pairs. |
| 23 | `focus-23-ll-intro`, `focus-23-ll-free-flow` | [Lifeline holds](docs/tape-analysis/focus23-testing-guide.md) with distinct carriers, moving stereo noise and optional tonal swells. Use `--no-swells` for the steady layers alone. |
| 23 | `focus-23-voyager` | Five left-high pairs and a shared cluster near 1600 Hz. |
| 25 | `focus-25` | The LL/LLV model retains the shared 2015.8 Hz carrier and 36 Hz modulation. |
| 25 | `focus-25-voyager` | Four upper pairs spaced about 3.966 Hz apart within each pair. |
| 27 | `focus-27` | Gaia Step 7 uses four moving pairs and a shared upper tone near 2349.31 Hz. |
| 27 | `focus-27-voyager`, `focus-27-lifeline` | Different low pairs and different models of the flanks near 2397 Hz. |
| 34/35 | `focus-34-35` | Gaia Step 8 uses seven fitted pairs with stereo movement. |
| 34/35 | `focus-34-35-sliiv` | One combined passage with a shared cluster near 2407 Hz. |
| 34–45 | `focus-34-45` | X27 has shared upper harmonics and 42 Hz sidebands. |
| 42 | `focus-42` | Gaia Step 9 is provisional pending the spoken 42/49 boundary. |
| 42 | `focus-42-sliv` | A shared 42 Hz tone plus alternating ear assignments. |
| 49 | `focus-49` | Gaia Step 10 resolves the low pair around 49 Hz. |
| 49 | `focus-49-sli`, `focus-49-sliv` | Shared 18.433 and 49 Hz tones at different relative levels. |

See the [cross-edition measurements](docs/tape-analysis/focus-evidence-summary.md)
for the six LL, Gaia and X27 additions. The SLIIV 34/35 and SLI and SLIV
49 holds use identical channels. Keep playback at a
comfortable level even if the lowest tones are inaudible. A shared tone
has zero frequency difference between ears. Shared mono carriers must
stay below both 20 kHz and half the sample rate. The 1500 Hz ceiling
still applies to ear-specific carriers.

Each YAML names its source entries and documents estimated mix settings
and omissions. Tests check the generated signals against selected frequency
landmarks. The recordings were unavailable for independent listening or
full mix comparisons. The numbers identify passages in particular editions
and make no prediction about a listener’s state.

## Focus 11 editions

Three four-minute best-effort holds supplement the earlier examples.
[Original Human Plus](docs/tape-analysis/focus11-original-human-plus.md)
uses three ear-specific pairs and a moving background. Compare
[SyncCreation 1.0](presets/focus-11-synccreation-1-0.yaml) with
[SyncCreation 2.0](presets/focus-11-synccreation-2-0.yaml) for two
different sets of shared pitches. Only the 2.0 hold includes three
groups with 40 Hz flanks. The [edition comparison](docs/tape-analysis/focus11-synccreation.md)
explains the evidence and the limits of the models.

## Roadmap

- [x] **Layered sessions** — stacked carrier pairs, mono anchors,
  per-ear polarity, beat and carrier glides
- [x] **Spatial angle modulation (SAM)** — with `closed`, `open` and
  `discontinuous` paths
- [x] **Same-ear tremolo** — independent rate and depth per ear
- [x] **Shaped noise beds** — two-slope spectra, two-stream crossfade
  panning, fixed interaural delay
- [x] **Moving band-limited textures** — the MSS-era "3D" shimmer
- [x] **Quadrature surf** — common-mode swell locked to the texture pan
- [x] **Phase-coherent crossfades** — click-free seams, verified per render
- [x] **Measurement pipeline** — carriers, beats, modulation depths and
  layer timelines from any stereo recording
- [ ] **Isochronic tones** — first-class pulsed (gated) tones; the
  technique most requested in the wider community, including in Tom
  Campbell's freely published audio experiments
- [ ] **Monaural beats** — both members summed pre-pan into both ears
- [x] **Carrier FM** — per-group sinusoidal LFO on carrier frequency.
  For example, add `fm: {rate_hz: 40, deviation_hz: 10, phase_deg: 90}`
  to a non-SAM group. Check the full excursion against the carrier limits.
  The rendered JSON records the resolved rate, deviation and phase.
- [ ] **Arbitrary SAM spatial paths** — any periodic azimuth trajectory
  θ(t) via ITD(θ) = (d/c)·sin θ
- [x] **Real-time streaming output** with `farfield play`

## License

- Code and presets: [Apache License 2.0](LICENSE).
- Measurement data (`docs/tape-analysis/*.json`):
  [CC0 1.0](docs/tape-analysis/LICENSE).
- Prose docs: [CC BY 4.0](docs/LICENSE).

Provenance and trademark details live in [NOTICE](NOTICE).

---

farfield is an independent project, not affiliated with, endorsed by, or
sponsored by The Monroe Institute, Interstate Industries, Inc.
(Hemi-Sync®), or any related entity.
