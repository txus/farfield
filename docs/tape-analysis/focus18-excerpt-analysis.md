# Focus 18 — two source-specific Farfield candidate profiles

**Best-effort steady holds.** Start with [Heart Space](../../presets/focus-18-heart-space.yaml) for the rotating Gaia version. [HL Intro](../../presets/focus-18-hl-intro.yaml) preserves a different tuning and predominantly fixed ears. Both model the interval when four pairs overlap. The full recordings confirm the pitches and expose changes outside those intervals.

**Confidence is high for the recorded patterns and moderate for identifying Focus 18.** The fourth pair distinguishes Heart Space within this ten-practice Gaia set. Two Focus 18 productions provide limited evidence for generalizing across editions. The measurements describe sound only.

## Full-track checks

| Full recording | Format | Duration | SHA-256 |
|---|---|---:|---|
| Heart Space, Gaia Step 4 | 48 kHz stereo FLAC, 24 bit | 30:26.63 | `a109fcaa81c8bdec93a0bee737ddde1f1a96adc59a1b7cd0d696412ad36039c4` |
| HL Intro to F18 | 44.1 kHz stereo MP3, 256 kb/s | 40:25.63 | `afeb99f0ba5cf31e875165537808eee3c9ef802be44f19b72bed304a02398f57` |

The original Heart Space excerpt matches both decoded channels of the FLAC from frame 25,231,361 (zero-based), about 08:45.65–10:32.04. It adds no separate observation. The following comparison uses the four excerpt targets below and complete, non-overlapping 20-second windows. Counts in each cell give the number of windows passing at **12 dB / 18 dB** above the local background.

| Recording | Windows | Lower three together | Fourth pair | All four together |
|---|---:|---:|---:|---:|
| Heart Space | 91 | 56 / 38 | 52 / 40 | 46 / 34 |
| HL Intro | 121 | 56 / 55 | 57 / 56 | 56 / 55 |

For each target, use a periodic Hann window at the native sample rate, then select the strongest FFT bin within two bins (±0.10 Hz) of the nearest target bin. Require a local maximum and measure 20 log₁₀ of peak magnitude over median magnitude 1–5 Hz away on both sides in that channel. Require both tones in the same window. Select the stronger channel per pitch for rotating Heart Space. For HL use the designated left and right channels. Speech and music can mask tones.

The **365.25 / 374.75 Hz** pair had zero hits in the other nine [Gaia practices](https://www.gaia.com/course/the-monroe-institute-experience) combined (819 windows) at either threshold, using the same stronger-channel rule. Narrowing to ±0.05 Hz retained 52 Heart Space hits at 12 dB. Shifting both fourth-pair targets together by +2.35 or −2.35 Hz gave zero hits in each respective Focus 18 recording. These are descriptive comparisons within the tested material.

### SyncCreation controls

In the two Access Channel recordings, **neither fourth pair passed** in any
complete window. The 1.0 FLAC track 04 contributes 102 windows and the 2.0
MP3 track 03 contributes 96. Each pair therefore gives 0/198 at both 12
and 18 dB using the same two-bin searches and channel rules as above.
The two files were identified by their Eleven cues at 11:26 and 15:45.
The title of the 1.0 file says Focus 12. Track 03 in that set guides
Free Flow Focus 10 and is excluded from this denominator.

As a positive control, tones near 198, 202, 298, 302, 396.25 and 403.75 Hz
passed together in both ears in all twelve windows of each four-minute
sample (1.0 at 14:00–18:00 and 2.0 at 21:00–25:00) at 18 dB. The three
±40 Hz groups in 2.0 did not pass in 1.0. The [three Focus 11 variants](https://github.com/txus/farfield/pull/13)
also include Original Human Plus. In HP001 Attention the upper pair is
404.98 L / 412.37 R Hz near Eleven, with the opposite ear order to Sleep
and Regenerate. This differs from the shared SyncCreation pitches above.
The 198-window control covers only SyncCreation. Focus 18 gains and the
specificity rating are unchanged.

### What the holds leave out

- **Heart Space.** The lower trio approaches steady levels near 05:30. The fourth pair follows near 07:50 and remains strong at 25:00–27:00 as the trio fades. At 11:00–24:00, outside the fitted excerpt, all four pass in 12 of 13 one-minute checks. The 30-second cycle explains about 90–99% of the variation in each tone's stereo balance.
- **HL Intro.** All four rise near 18:35 and fade near 37:00. All pass together from 19:00 to 36:00 in 51 of 51 short windows at 12 dB and 17 of 17 one-minute checks. No comparable sustained 30-second rotation was established.

The approximate acoustic boundaries use a nine-second median of six-second tone projections at one-second hops and a point 6 dB below median steady pair power. The one-minute checks use a Blackman–Harris window and quadratic interpolation of peaks in combined channel power. Times refer to signal changes, independent of narration.

## Stereo movement by layer

“Fixed” describes the predominant ear of a tone. It does not describe every part of the recording.

| Passage | Carrier behavior | Background behavior |
| --- | --- | --- |
| Heart Space, 12:00–22:00 | At 194/198 Hz the two balance curves are 179.8° apart on a 30 s cycle. The 365.25/374.75 Hz group also changes sides. | A separate 7.50 s cycle predicts the next five minutes across 40 bands (r = 0.857). In 3,084–6,168 Hz the measured 5th to 95th percentiles are −5.95 to +5.57 dB. |
| HL Intro, 19:00–36:00 | No corresponding sustained 30 s exchange at the main pairs. | The background repeats locally near 9.7–9.8 s. At 9.75 s lag r = 0.93. The fixed-phase prediction across halves fails (r = −0.159). |

The distinction is well supported within both passages. For HL, confidence in a single exact cycle across the full exercise is low. The earlier render comparison checks tone placement and level. It does not establish that the changing spectrum of either background was recreated. A uniform pan of the complete mix would also move the ear-specific HL tones.

For the background check, sum power per ear in 40 eighth-octave bands from 500 Hz to 16 kHz, using 0.5 s Hann frames every 0.25 s. Fit a period and six harmonics to the first half of the left-minus-right dB series. Test the prediction against the second half without changing phase. Lag r instead compares the observed pattern with its delayed self. Upper-band lag checks use 2,828–8,000 Hz. Both are centered correlations within a recording.

## Render comparison

The original [draft renderer](https://github.com/meramsey/farfield/tree/0362619e89bd1511be4aa1bd73d1dca323566075) produced three 120-second in-memory renders per preset with seeds 90210–90212. Compare the middle 60 seconds with one-minute source sections starting at minutes 9, 12, 16, 19 and 22 for Heart Space and 20, 22, 24, 28 and 30 for HL. The measurements below are median pair powers in dB relative to pair 1. Absolute output levels and listening quality remain unverified.

| Source | Pair 1 | Pair 2 | Pair 3 | Pair 4 |
|---|---:|---:|---:|---:|
| Heart Space recording | 0.00 | −2.16 | −4.78 | −9.25 |
| Heart Space render | 0.00 | −2.17 | −5.04 | −9.36 |
| HL recording | 0.00 | −1.98 | −3.55 | −5.54 |
| HL render | 0.00 | −1.99 | −3.69 | −5.68 |

Keep the tone gains. The largest discrepancy is 0.26 dB. Background calibration remains open.

- In Heart Space, the fitted 7.5-second left/right level amplitude at 4.5–6 kHz was 6.79 dB in the recording and 3.62 dB in the render. Median correlation in that band was about +0.56 versus near zero. Check bandwidth and stereo sharing together before changing the texture level.
- In HL the render was about 9.8 dB quieter in that band relative to pair 1. Other sounds in the MP3 can contribute to this difference. Verify the background in quiet intervals before adding EQ.

## Inputs and provenance

| Excerpt | Decoded length | Format | SHA-256 |
|---|---:|---|---|
| `HL-Intro-to-F18 excerpt.wav` | 103.215714 s | 44,100 Hz, stereo, 32-bit float WAV | `c40fa59e4472872e65023667cdc7e23a698df1dc18ae6edeba4b32cab7c1e9c0` |
| `The Heart Space Guided Meditation excerpt.wav` | 106.387104 s | 48,000 Hz, stereo, 32-bit float WAV | `cef1eeb85645ea0a6f1ab2665f5035fa8c8d5954cfd1185fcf036b8a15788aa2` |

The supplied excerpts were analyzed directly. No source audio, excerpts, samples or reconstructed original stems are included in this package. Short sections selected for minimal speech can still contain music or residual non-tonal program content. Do not infer any listener's brain state from these acoustic measurements.

## Original excerpt fit

Both excerpts contain three pairs about 4 Hz apart and one pair about 9.5 Hz apart. Heart Space uses the listed pitches in both ears at different times.

| Pair | HL L / R (Hz) | Difference | Heart Space low / high (Hz) | Difference |
|---|---|---:|---|---:|
| 1 | 193.9985 / 197.9985 | 4.0000 | 193.9981 / 197.9986 | 4.0005 |
| 2 | 244.9983 / 248.9981 | 3.9998 | 244.9408 / 248.9422 | 4.0014 |
| 3 | 291.9977 / 295.9973 | 3.9996 | 291.6646 / 295.6652 | 4.0006 |
| 4 | 367.2471 / 376.7472 | 9.5001 | 365.2454 / 374.7461 | 9.5007 |

Frequencies were refined in a 25–85 s analysis interval on anti-alias-resampled low-frequency audio. Six-second Hann-window complex projections at two-second hops were used to inspect occupancy, per-channel amplitude and modulation. Greater precision is shown to distinguish components; it should not be interpreted as a claim that the source oscillator was set to each displayed decimal.

### HL Intro to F18 — predominantly fixed-ear binaural

The 4 Hz and 9.5 Hz lines reside primarily in their designated ear. In the 25–85 s fit the principal 194 Hz line is approximately -42.41 dBFS peak in the left ear and -74.94 dBFS in the right; the 198 Hz line is approximately -42.57 dBFS in the right and -86.92 dBFS in the left. Other pairs show comparable hard-ear separation. Across short windows the stronger lines are mostly stable, and a 30-second rotational amplitude pattern was **not** established.

The recording's overall L/R correlation is approximately -0.0035; the noise-bed relationship is largely independent. The right channel has about 2.3 dB more integrated power below 120 Hz. A simple two-slope continuum fit suggests a broad peak around **33.3 Hz** with rise **+2.3 dB/decade** and fall **-33.9 dB/decade**, but its roughly **3.5 dB spectral RMSE** means the exact continuum is **not** captured. The render comparison above leaves bed calibration open.

Preset [`focus-18-hl-intro.yaml`](../../presets/focus-18-hl-intro.yaml).

### Heart Space Guided Meditation — rotating stereo carriers

The same general families recur on a different pitch grid. For a carrier in this excerpt, both output channels contain the line and its power moves rhythmically between them. A sinusoid fit to normalized differential carrier power gives periods close to **30.0 seconds** for all four pairs, with fits of **R² 0.991–0.993** and complementary ear motion. The approximately 30-second rotations, rather than duplicating equal-strength static mono tones, are represented by Farfield's `rotation` groups. Phase values are relative to the **start of this excerpt**, not to a full original-track time zero.

The measured differential-power sine amplitudes are approximately 1.08, slightly above the ideal 1.0 physical bound because of fit contamination/estimation effects. The prescribed **0.98** is therefore a plausible valid Farfield approximation rather than a measurement exact to the hundredth; the source's original pan law cannot be identified from these excerpts alone.

A separate approximately **7.5-second** stereo texture movement is clearly seen in the high band: a 7.5-second sinusoid explains approximately **98%** of the 1400–4000 Hz ILD-trace variance and **98%** in 4000–8000 Hz, with approximately 2.52 and 6.11 dB ILD sine amplitudes respectively (these are *final mixed-band measurements*, not raw `texture.pan.ild_amplitude_db` values). A related common-amplitude swell is observable. The render comparison above shows that the current pan and surf settings still underestimate the upper-band motion.

The overall L/R correlation is approximately **0.780**, but varies sharply by band: median magnitude-squared coherence is about 0.91 in 30–60 Hz, 0.77 in 60–120 Hz, 0.25 in 230–320 Hz, and 0.09 in 420–800 Hz. Above approximately 420 Hz the aggregate cross-spectrum can be near antiphase, which the synthesis approximates through local polarity-controlled sharing. The match varies by band.

A two-slope continuum fit suggests a peak near **65.9 Hz**, rise **+23.6 dB/decade**, fall **-29.0 dB/decade** (about **2.4 dB spectral RMSE**). Speech, music or layered program signals may bias this fit. Texture and bed levels remain provisional.

Preset [`focus-18-heart-space.yaml`](../../presets/focus-18-heart-space.yaml).

## Renderability and scope

Both candidate YAMLs use a **single `duration: hold`** segment (10 minutes by default, any duration through `--duration`). They are **not** full-program reconstructions: narrated passages, transitions, music and temporary cues are omitted. The two variants should remain separate, rather than forcibly mixing their different stereo/tonal arrangements into a hypothetical universal Focus 18 preset.

Use this checkout for `stereo.mode: independent` and `ear_levels_db` support. Heart Space also uses `correlated_bands` and `shared_polarity`.

For a local audition, [`render_focus18_examples.sh`](../../scripts/render_focus18_examples.sh) accepts either no arguments or the two private excerpt WAVs in HL, Heart Space order. Its short comparison starts ten seconds into each excerpt. For a full recording use [`focus18_compare.py`](../../scripts/focus18_compare.py) directly with a steady `--source-start` in seconds, such as 1200 for HL or 720 for Heart Space, and a render at the same sample rate. This helper checks band powers and correlations. The carrier analysis above requires separate spectral measurements.

Random-noise samples cannot be expected to reproduce the same waveform as the recordings; appropriate fidelity targets include carrier frequencies and relative gains, modulation periods/stereo presentation, frequency-band powers, cross-spectra and their evolution. No copyrighted WAV is in this bundle.

## Excerpt analysis parameters and caveats

- Source channels preserved; no downmix or normalization applied to the source.
- Anti-alias resampling for sub-800 Hz carrier and windowed analysis: 44.1 kHz / 15 → 2.94 kHz and 48 kHz / 20 → 2.4 kHz, respectively.
- Main coherent analysis: 25–85 seconds; Hann complex projection with 2/sum(window) normalization and bounded frequency optimization.
- Dynamics: 6-second Hann windows / 2-second hops, per-channel amplitude and channel differences.
- Noise-continuum fit: 20th-percentile Welch PSD values over approximately 2-second blocks, with principal carrier regions excluded. Source-only fitted spectral shape; no output-level calibration.
- Rotation: 27–33-second constrained sinusoidal fit to differential per-carrier power, plus fixed 30-second result; only 3–4 full cycles in the short excerpts.
- 7.5-second texture and common-envelope periodic fit based on band-filtered RMS/ILD traces; broadband waveform correlation is not a substitute for cross-spectral characterization.
- Do not infer or promise a special listener response; these are descriptions of audio signals.

[`focus18-excerpt-measurements.json`](focus18-excerpt-measurements.json) preserves the original source-only fit. The full-track checks and render comparison above supplement that earlier record.

## Follow-up on the stereo bed

The [background check](focus18-band-audit.md) compares five minutes per
recording with three seeded renders per variant. It separates high-band
energy, left/right similarity and movement after the noise join fix.
