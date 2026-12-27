# 🌌 farfield

[![tests](https://github.com/txus/farfield/actions/workflows/test.yml/badge.svg)](https://github.com/txus/farfield/actions/workflows/test.yml)

Mind awake, body asleep — binaural-beat synthesis and analysis engine.

An open-source engine for the territory Robert Monroe mapped — from his
expired patents and our own spectral analysis of the classic gateway-era
programs.

Farfield renders layered binaural-beat sessions from plain YAML
descriptions, and ships the measurement pipeline its presets were built
with. It exists for personal experimentation and research: render your
own custom meditation sessions and have fun with it.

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
  Optional independent per-ear noise, band-specific signed sharing and
  per-ear tone gain offsets express source-derived stereo structure.
- **High-frequency shared mono tones**: above the 1,500 Hz
  binaural-fusion ceiling, monaural tones are permitted below Nyquist
  and 20 kHz. Independent ear-specific binaural carriers still obey
  the original fusion limit.
- **Carrier frequency modulation**: opt-in per-group `fm` with a
  sinusoidal frequency LFO (`rate_hz`, `deviation_hz`, `phase_deg`).
  Unlike envelope tremolo or SAM's phase-only spatial sweep, this
  changes instantaneous carrier frequency and keeps phase continuous
  across rendering blocks; FM modulation limits are validated.
- **An analysis pipeline** (`farfield.analysis`): coherent FFTs, envelope
  demodulation, and mid/side complex projection that separates true phase
  modulation from amplitude panning. It measures carriers, beat rates,
  modulation depths and layer timelines from any stereo recording — it's
  how the measured presets were made, and how the test suite verifies
  every render against its numbers.
- **30 bundled presets** (in [`presets/`](presets/)) in five provenance
  groups, strongest first:
  measured from the original tapes, measured from the MSS remasters, from
  the patents, best-effort reconstructions, and original designs. The
  measurement data behind the first two groups is published in
  [`docs/tape-analysis/`](docs/tape-analysis/). Best-effort presets are
  community-contributed reconstructions not independently verified by Farfield;
  their notes distinguish source measurements from synthesis assumptions.

For Focus 11, [Original Human Plus](presets/focus-11-original-human-plus.yaml)
uses three ear-specific pairs and a moving background. The
[three-recording comparison](docs/tape-analysis/focus11-original-human-plus.md)
explains the reversed channels in Attention and the return to Ten.

Compare [SyncCreation 1.0](presets/focus-11-synccreation-1-0.yaml)
and [SyncCreation 2.0](presets/focus-11-synccreation-2-0.yaml). Both are
adjustable four-minute holds. Only 2.0 includes three groups of 40 Hz
sidebands. The [edition comparison](docs/tape-analysis/focus11-synccreation.md)
separates shared pitches from ear-specific tones and describes the controls.
The three earlier Focus 11 examples remain available under their original names.

For Focus 18, start with [Heart Space](presets/focus-18-heart-space.yaml)
for rotating tones or [HL Intro](presets/focus-18-hl-intro.yaml) for
fixed-ear tones. Both render the interval when four pairs overlap.
The [full-track checks](docs/tape-analysis/focus18-excerpt-analysis.md#full-track-checks)
show when the pairs occur and where the synthesized backgrounds differ.

See the [cross-recording evidence and confidence ratings](docs/tape-analysis/focus-evidence-summary.md)
for the Focus 25–49 choices, the Step 8 tuning correction and unresolved
differences across editions.

The measured presets were reverse engineered by spectral analysis of
personal copies of the classic gateway-era recordings and their modern
remasters; the rest implement techniques from the now-public-domain
patents (US 3,884,218; US 5,213,562; US 5,356,368) and their abandoned
SAM successors. No audio from any recording is included or reproduced —
presets are measured numbers, re-synthesized from scratch.

## Quick start

Requires Python ≥ 3.11.

```sh
git clone https://github.com/txus/farfield && cd farfield

# run straight from the repo with uv, no install:
uv run farfield render presets/focus-10.yaml

# or install the CLI on your PATH:
uv tool install .    # with uv
pip install .        # with plain pip
farfield render presets/focus-10.yaml
```

## Usage

```sh
farfield list                          # list the presets in ./presets
farfield list path/to/dir              # or in any directory
farfield render presets/focus-10.yaml  # render a session to WAV
farfield describe presets/focus-10-mss.yaml   # print a session timeline
farfield plot presets/focus-10-mss.yaml       # self-contained HTML visualizer
```

The CLI takes plain paths — sessions are YAML files, and the bundled
presets in [`presets/`](presets/) are ordinary examples of them, not a
registry. Renders get an 8 s fade-in/out (`--fade 0` disables), `--seed`
makes them reproducible, and `--json` writes a sidecar describing every
layer.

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
- [ ] **Carrier FM** — per-group LFO on carrier frequency
- [ ] **Arbitrary SAM spatial paths** — any periodic azimuth trajectory
  θ(t) via ITD(θ) = (d/c)·sin θ
- [ ] **Real-time streaming output** — render to an audio device instead
  of a file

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
