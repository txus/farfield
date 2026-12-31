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

For a moving texture, set `shared_fraction` inside the segment's
`texture` mapping to choose a left/right correlation before panning.
The default `0` keeps the streams independent. At `1` they share the
same noise and retain separate pan gains. For example, `shared_fraction: 0.46`
mixes 0.46 times the left stream with √(1 − 0.46²) times the independent
right stream. The final mix can have a different correlation. The JSON
sidecar includes the setting when it is nonzero.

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
| 21 | `focus-21-gaia`, `focus-21-gv`, `focus-21-x27` | Gaia exchanges tones between ears. GV and X27 use different upper pairs. |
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
