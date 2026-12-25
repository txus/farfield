# Gaia-priority Focus 27/34–35/42/49 — independent native render cross-check

> **Historical comparison, updated 25 December 2026.** The results below describe an earlier render. The Step 8 tuning, low pair and placement have since changed. See the [current measurements and confidence ratings](focus-evidence-summary.md).

**Status:** Source-derived numerical checks of native 60-second Farfield WAV outputs at commit `7a4861eb385026fa9bb5d80dbd9cf6004bdf8bb9`; these are **best-effort** comparisons, not original stems or verified waveform identity.

## Method and source-window selection

- Reference audio: four private user-provided 48-kHz / 24-bit stereo FLAC tracks, identified by filename in JSON. No audio files are in the repository.
- Compute native 20-second stereo Hann-FFT band power and signed cross-spectrum correlation for source windows and the 10–30 s section of each procedural 60-second Farfield render.
- To reduce narration/music bias, select source windows whose **mean 4–8 kHz RMS differs by less than 1.5 dB from the quietest sampled window in the same file**. This is a simple robust gate, not a voice separator.
- For F49, that excludes the markedly louder near-mono minutes **10, 13, 14, and 18**; for F42 it excludes minute **17**. The earlier naive all-window median inflated F49 stereo-sharing estimates.
- The 4–8 kHz moving texture is modeled as an explicit partial-shared stream before the source-derived **7.5-second** per-ear ILD. The original MSS default `shared_fraction: 0.0` remains unaltered.

## Cross-check against quiet source sections

| Focus | Quiet source minutes | 4–8 kHz correlation (source → native) | 8–16 kHz correlation (source → native) | 8–16 kHz level residual L/R (dB) |
|---|---|---|---|---|
| F27 | 10, 12, 14, 16, 17, 20, 21, 23 | 0.458 → 0.420 | 0.276 → 0.387 | +1.7 / +1.6 |
| F34–35 | 10, 12, 14, 16, 17, 18, 19, 20 | 0.456 → 0.416 | 0.278 → 0.385 | +3.4 / +3.4 |
| F42 | 10, 11, 13, 14, 19, 20, 22 | 0.454 → 0.424 | 0.276 → 0.405 | +3.2 / +3.3 |
| F49 | 11, 15, 17, 19 | 0.465 → 0.425 | 0.262 → 0.412 | +4.0 / +4.0 |

**Interpretation:** All four 4–8 kHz correlation values are now within approximately **0.04** of the quiet source windows; the original fully independent texture often measured 0.06–0.10. There is **remaining upper-frequency excess** in the 8–16 kHz band, and correlation is still too high there. Other frequency bands and source-time stereo trajectories also remain imperfect. Do not promote the presets to measured MSS fidelity from these checks alone.

## Scope and follow-up

F25 and F34–45 retain older LL/X27 source lineages because no directly matching Gaia FLAC was supplied. The four Gaia source arrangements all reuse substantial known MSS carrier patterns, so these data support source-specific **synthesis choices**, not a unique physiological frequency for each Focus state. Step 9 spans F42 and F49 and its internal acoustic boundary remains uncertain.

The user will audition the full-length native renders before merge. Further work may refine the upper noise continuum and verify carrier motion phase against independently chosen source windows. All files remain marked **best-effort, unverified** in Draft PR #6.

## Reproducibility and copyright

Aggregate numerical measurements are in [`gaia-native-quiet-window-comparison.json`](gaia-native-quiet-window-comparison.json), including the window acceptance list, old and new renderer coherence and residual band powers. No source WAV/FLAC/PCM, audio excerpts, stems or speech transcripts are present in the pull request.
