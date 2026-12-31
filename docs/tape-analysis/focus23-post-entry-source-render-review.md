# Focus 23 — narration-aligned correction and bounded source/render evaluation

> **Update, 25 December 2026.** The numbers below describe an independent prototype. The subsequent
> [native render check](focus23-independent-filter-crosscheck.md) found
> residual band errors. The [edition comparison](focus23-editions.md)
> separates the additional LL Intro trials from that earlier work.

**Research status:** Source-measured post-entry carrier families, provisional source-specific Farfield profiles. **Fidelity:** `best-effort`, unverified. Both original audio recordings and all listening exports are PRIVATE and **not included** in this repository.

## Confirmed intended-level entry

| Recording | Listener-confirmed spoken F23 entry | Post-entry source fitting window | Independent post-entry comparison window |
|---|---|---|---|
| LL Intro F23 | **18:55 (1,135 s)** | 22:00–24:00 | 30:00–32:00 |
| LL Free Flow F23 | **16:40 (1,000 s)** | 25:00–27:00 | 33:00–35:00 |

The user-supplied timestamps are narration provenance; they are not measurements of a brain state. The acoustics can begin changing ahead of the narrator's cue. The existing window-scanning report shows earlier ~4 Hz pairs largely disappear before the deeper hold. Longer source evidence is preserved in `focus23-source-measurements.json` and `focus23-narration-aligned-evidence.json`.

## Comparison to existing earlier Focus levels

The ≈49.75/50.50 Hz 0.75 Hz pair is present in Farfield's earlier **measured Focus 21 tape** profile. It persists in LL Intro and intermittently in LL Free Flow after the confirmed F23 entry, so it is modeled as **inherited acoustic material**, not a uniquely F23-specific discovery.

The persistent ~199.2 Hz LEFT tone appears in the later source section of both recordings. Its putative ~200.7 Hz RIGHT partner is not established as continuous: only 13/62 overlapping core windows detect the right candidate in Intro and none of the 71 in Free Flow (the overlaps make these counts correlated). Consequently, the updated configurations model the right component **very weakly and conditionally**, not as an established balanced binaural pair. They do not assert a verified continuous 1.5 Hz Focus 23 beat.

The recurring approximately 110/220 Hz families arrive and fade on approximately aligned schedules across both recordings (time-shifted by 120–135 seconds, close to the 135-second difference in narration entries). Those peaks and other higher lines may be musical or modulation/harmonic byproducts; they are removed from the *stationary focus-core* arrangements rather than being made continuous oscillators. An approximately 120 Hz line is also omitted because hum/recording-chain origin remains plausible.

## Why the earlier YAMLs were revised

The earlier six-group configurations put timed 110/220 Hz material into a permanent hold and used a provisional noise-bed fall of −23.5 dB/decade. An independent source-window comparison found the render had around **8–18 dB too much high-band power in some bands**, even when linked RMS matched. They are retained as historical experiments, not the current recommended test settings.

The updated profiles reduce to two groups per source: a source-specific inherited low pair/left anchor and a weaker post-entry ~199 Hz line with an uncertain right-ear counterpart. The shaped background is still provisional but has a more source-consistent high-side rolloff: **−35 dB/decade** for Intro and **−38 dB/decade** for Free Flow. Peak targets were also set more conservatively based on a separate, documented prototype normalization comparison.

## Explicitly independent preview measurement (not native Farfield output)

The table below was produced by `f23_independent_preview.py`, a separate mathematical implementation of the ordinary sine-pair, stereo level and two-stream shaped-bed equations. It is a quick reasonableness check, **not a completed validation of Farfield's own rendered WAV**. The source samples were read from full private 44.1-kHz stereo decodes, without speech removal. Each preview is 60 s; `seed=90210`. The generated samples use original `output.peak_dbfs` settings. The linked gain is a *diagnostic scalar* to put render RMS near source RMS, not a hidden gain applied to the distributed prototype WAV.

| Track | Compared source minute | Diagnostic linked gain | 80–120 Hz error L/R | 200–500 Hz error L/R | 1–4 kHz error L/R | 8–16 kHz error L/R |
|---|---:|---:|---:|---:|---:|---:|
| Intro, fitting window | 22:00–23:00 | −0.05 dB | +0.4/−1.5 dB | +0.0/−1.3 dB | −0.0/−0.8 dB | −15.6/−17.5 dB |
| Intro, separate comparison | 30:00–31:00 | −0.05 dB | +0.5/−0.9 dB | −0.3/−1.2 dB | −1.5/−3.2 dB | −15.6/−17.6 dB |
| Free Flow, fitting window | 25:00–26:00 | −0.22 dB | −0.0/−1.3 dB | −0.7/−1.6 dB | −2.1/−0.7 dB | −20.5/−22.4 dB |
| Free Flow, separate comparison | 33:00–34:00 | −0.30 dB | +0.8/−0.6 dB | −1.0/−2.5 dB | −1.6/−0.9 dB | −20.6/−22.5 dB |

These comparisons support improved *broadband low/midband* similarity under the independent prototype, not an exact source match: 20–80 Hz retains excess power of roughly 1.5–3.7 dB and the high-frequency deficit is substantial, particularly above 8 kHz, where MP3 artifact/noise may contribute. The source also contains music/narration in non-isolated windows. Absolute level and stereo-ILD agreement require verification from a true Farfield render and user listening.

## Limitations and remaining acceptance gate

- The above windows were selected from the intended target section, not from source material before the narration confirmed F23 entry.
- The unique Focus 23 production mechanism is **not conclusively identified**. Persistent changes can be described acoustically without claiming one beat frequency determines a Focus state.
- The source contains continuously changing music/texture absent from these *steady hold* presets. No source copying, de-noising, or time-aligned full-waveform reconstruction was attempted.
- The weak right-ear partner assignments remain optional synthesis approximations, not measured stable binaural pairs.
- A Farfield-rendered 60-second source-versus-output report and independent listening are **required before changing the draft PR to Ready for review**. Retain full measurement JSON, static seed, code SHA, and prescribed output gain; evaluate rather than conceal remaining discrepancies.
- The private source and listening files are never committed. The public contribution contains only numerical measurements, procedural YAML, independent code, and reproducibility instructions.

## Test commands (run from the eventual Focus 23 PR checkout)

```sh
python -m pytest -q tests/test_focus23_profiles.py tests/test_presets_best_effort.py tests/test_presets_library.py
bash scripts/render_focus23_examples.sh
python scripts/compare_f23_render.py \
  --source-pcm /path/to/privately-decoded-LL-Intro-F23.wav \
  --source-start 1320 \
  --render .farfield-work/focus23-preview/focus-23-ll-intro-60s.wav \
  --duration 60 \
  --output .farfield-work/focus23-preview/intro-comparison.json
```

Do not imply that compiling the scripts or passing synthetic tests is an independent source-to-render verification. Keep PR in Draft.
