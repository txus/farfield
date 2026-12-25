# Focus 23 — two Lifeline excerpts: source-level acoustic screening

> **Update, 25 December 2026.** This initial screen predates the [native render check](focus23-independent-filter-crosscheck.md).
> The [edition comparison](focus23-editions.md) clarifies that the early
> 198/202 Hz pair fades while higher 4 Hz pairs persist in Lifeline Intro.

> **Narration-anchored correction (December 23, 2026):** The listener reports
> explicit Focus 23 entry at **18:55** in LL Intro and **16:40** in LL Free Flow.
> The 45-second/15-second-hop source-only screening in
> [`focus23-narration-aligned-report.md`](focus23-narration-aligned-report.md)
> and [`focus23-narration-aligned-evidence.json`](focus23-narration-aligned-evidence.json)
> takes these as provenance anchors. Earlier ~4 Hz theta pairs disappear
> from the sampled deep core; the ~199.2 Hz LEFT line persists but its
> proposed ~200.7 Hz RIGHT partner is **not a stable binocular/binaural pair**,
> particularly in Free Flow. The ~0.75 Hz ground pair is already present
> in Farfield Focus 21 and cannot be called a unique Focus 23 discovery.
> The recurring 110/220 Hz structure is time-dependent and could be common
> music or modulation rather than a set of independently intended oscillators.
> Existing 10-minute YAMLs remain **provisional listening arrangements**;
> their unchanged synthesis parameters are **not confirmed** as source-faithful.


**Status:** source-backed tonal and stereo measurements, **best-effort** candidate synthesis. **No claim of source-to-Farfield-render fidelity, exact production method, physiological state, or upstream approval.**

This contribution analyzes two private 256 kbps MP3 recordings independently. The measurements are public-safe numerical summaries; no source audio, excerpts, decoded PCM, isolated stems, or derived listening files are included. The original titles identify the intended Focus 23 sections, but identifying a recording's Focus designation is not the same as proving a unique audio stimulus.

## Source identity and method

| Source | Duration after native FFmpeg decode | Format | Original SHA-256 |
| --- | --- | --- | --- |
| `LL-Intro-F23.mp3` | 45:27.314 | 44,100 Hz, stereo; 256 kbps MP3 | `01450308235e72c263d0da9727ef6900ccb9f6657dcc493d2b34f2e4e68428a6` |
| `LL-Free-Flow-F23.mp3` | 44:28.173 | 44,100 Hz, stereo; 256 kbps MP3 | `59a89fb198671789487f35ff2011d6b629e01731006303685db972512bf4ee78` |

- Read-only FFmpeg decode to native-rate floating-point stereo PCM, with all intervals counted from decoded sample zero.
- Near-complete screening using 60-second, nonoverlapping stereo windows (45 Intro and 44 Free Flow). The final partial tails of 27.314 and 28.173 seconds were not included in the long-window census. A short exploratory 20-second/40-second census additionally guided candidate selection but is not treated as a fitted reference.
- Each source has a **120-second source fitting interval and a distinct 120-second comparison interval**. Estimates are quadratic-interpolated long-window Hann Fourier peaks followed by a complex coherent projection; the uncertainty is dominated by source drift, masking, and the degree to which the candidate persists rather than only FFT-bin spacing.
- Noise-band quantities are **Welch PSD-density integrals** (frequency-bin width accounted for), and stereo statistics are median magnitude-squared coherence and integrated band interaural-level differences. They are measurements of the **mixed recording** and not a guaranteed isolated noise bed.
- Reported sinusoid dBFS is **peak amplitude** (20·log10(A)); its sinusoid RMS dBFS would be lower by 3.0103 dB. Lower-quality right-ear projections should not be interpreted as accurate pair members simply because a peak-fitting algorithm returned a number.

The full per-window numerical results, source hashes, fit conventions, and frequency census are in [`focus23-source-measurements.json`](focus23-source-measurements.json). The standalone script [`scripts/measure_f23_source.py`](../../scripts/measure_f23_source.py) uses source paths supplied by the reviewer locally.

## Recorded progression, not an imposed Focus-state timeline

Both recordings begin with prominent 49.75/50.5, 99.25/100.75 and approximately 198/202, 248/252, 298/302 Hz carrier families in early sections. Their levels change markedly after roughly the first 10–15 minutes. These opening elements overlap the carrier families of existing Focus 21-era arrangements, but **no narration-backed independent Focus boundary** was established by this analysis, and the signal alone cannot determine what subjective Focus state a listener has reached.

In the later, source-specific intervals, the 4 Hz upper pairs weaken, while a low ~0.75 Hz pair or left-dominant anchor, an additional ~1.5 Hz pair candidate, and interleaved 110/220 Hz tones become more important. The last family changes strongly between fitting and comparison windows; it might contain musical content, so a stationary synthesis of those tones is explicitly an **arrangement**.

## Intro candidate — 22:00–24:00

Fit: `[1320,1440)` seconds. Comparison: `[1800,1920)` seconds.

| Fitting interval line | Refined frequency | Left peak level | Right peak level | Comment |
| --- | ---: | ---: | ---: | --- |
| Low left anchor | 49.7431 Hz | −43.1 dBFS | −72.6 dBFS | Left-dominant |
| Low right anchor | 50.4928 Hz | −69.9 dBFS | −45.7 dBFS | Right-dominant; **0.7497 Hz** difference |
| Quieter left line | 199.2222 Hz | −54.3 dBFS | −77.1 dBFS | Left-dominant |
| Quieter right line | 200.7220 Hz | −78.0 dBFS | −56.5 dBFS | Right-dominant; **1.4998 Hz** difference |
| Shared-frequency candidate | 109.8356 Hz | −46.9 dBFS | −45.5 dBFS | Both ears; production origin unresolved |
| Shared-frequency candidate | 110.5663 Hz | −46.8 dBFS | −44.8 dBFS | Both ears; potential ~0.73 Hz *same-ear* beating |
| Higher tonal candidates | 219.6675 / 221.1298 Hz | −50.9 / −52.0 dBFS | −49.5 / −50.2 dBFS | Close to second harmonics of the 110 Hz lines, not proof of synthesis mechanism |

The 0.75 Hz low-pair and 1.5 Hz higher-pair assignments persist into the comparison interval, although selected lines drift and one right-ear line weakens. The 109.8/110.6 family is substantially weaker in the comparison interval: interpreting it as a permanent defining Focus 23 component would overstate the recording.

The mixed-band source power for 20–80 Hz is approximately −39.3/−38.1 dBFS² (L/R); 1–4 kHz is −54.0/−53.5 dBFS². The stereo continuum has very low median magnitude-squared coherence in the main bands (approximately 0.004–0.04). The candidate preset approximates this with two independent shaped noise streams and a negligible artificial pan depth. Its exact spectral knee and normalized playback level are **not** established by these source-only measurements.

## Free Flow candidate — 25:00–27:00

Fit: `[1500,1620)` seconds. Comparison: `[1980,2100)` seconds.

| Fitting interval line | Refined frequency | Left peak level | Right peak level | Comment |
| --- | ---: | ---: | ---: | --- |
| Low left anchor | 49.7491 Hz | −46.9 dBFS | −81.6 dBFS | Reliably left-dominant |
| Low right candidate | 50.4979 Hz | −76.5 dBFS | −59.9 dBFS | Much weaker; near-floor in comparison interval |
| Higher left candidate | 199.2465 Hz | −56.8 dBFS | −76.5 dBFS | Left-dominant |
| Higher right candidate | ~200.63 Hz | −70.9 dBFS | −68.4 dBFS | Weak/variable; ~200.73 Hz in comparison |
| 110 Hz candidates | 109.8886 / 110.5839 Hz | −60.3 / −58.0 dBFS | −59.4 / −71.8 dBFS | Ear balance changes across time |
| 220 Hz candidates | 219.7023 / 221.0635 Hz | −61.3 / −55.8 dBFS | −73.9 / −63.4 dBFS | Variable; potential music/harmonics |

Do **not** infer a stable 0.75 Hz binaural pair in Free Flow with the same confidence as the Intro source: the low right member is weak and not persistent in the held-out interval. A source-window arrangement includes the weak right line with its measured attenuation for listening comparison, not as an established invariant.

The mixed-band source power in 20–80 Hz is approximately −43.0/−42.3 dBFS²; in 1–4 kHz it is −58.3/−59.1 dBFS² (L/R). Broad stereo coherence remains low. Both proposed bed and tone amplitudes are initial estimates, not a verified original mastering reconstruction.

## Source and mechanism limitations

1. The **exact, persistent ~120 Hz component** is strong in both files and many windows. Its recording-chain or production origin is ambiguous, so the presets omit it instead of calling it an intentional Focus 23 beat.
2. Audible program music/narration can contribute the 110/220 Hz family. No original production stem was recovered, and source-level coherence/tonal harmonicity alone cannot identify a unique generator.
3. No source evidence currently verifies SAM, 40 Hz gamma layering, or a universal Focus 23 carrier formula. This is a limitation of the analysis, not a finding that these mechanisms are absent everywhere.
4. Tone phases, small frequency drift, noise envelopes, and actual transitions are not fully modeled in the 10-minute steady holds.
5. The presets use an **opt-in** per-ear gain field to preserve the large measured ear-level differences. This code overlaps the per-ear control proposed in the separate Draft Focus 18 PR; reconcile before upstream merging to avoid duplicate implementation.
6. No current source-versus-actual-Farfield-render comparison has been completed. The proposed shaped noise bed, texture-free synthesis, and output peak are **provisional**. Render/load smoke checks are included for execution on GitHub Actions and the user's own checkout.

## How to validate after loading the draft branch

```sh
# Produce private example WAVs (none should be committed to this repository).
bash scripts/render_focus23_examples.sh

# Decode one privately held MP3 using FFmpeg with a documented time origin.
ffmpeg -nostdin -i path/to/source.mp3 -c:a pcm_f32le private-source.wav

# Evaluate a 60-second source interval against the generated preview.
python scripts/compare_f23_render.py \
  --source-pcm private-source.wav --source-start 1320 \
  --render .farfield-work/focus23-preview/focus-23-ll-intro-60s.wav \
  --duration 60 --output private-comparison.json
```

The comparison script reports actual output levels **and** a separately declared linked-RMS-match diagnostic. Do not infer equivalent subjective sound from one power table; listen to the original and generated examples at comparable playback level. No copyrighted audio belongs in this public repository.
