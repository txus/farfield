# Focus 18 — two source-specific Farfield candidate profiles

**Status:** source-measured tonal structure and stereo motion; **best-effort** reconstruction settings. This document does **not** claim Farfield source-to-render fidelity has been verified. The two source excerpts are short; they may not represent every stage of either full program.

## Inputs and provenance

| Excerpt | Decoded length | Format | SHA-256 |
|---|---:|---|---|
| `HL-Intro-to-F18 excerpt.wav` | 103.215714 s | 44,100 Hz, stereo, 32-bit float WAV | `c40fa59e4472872e65023667cdc7e23a698df1dc18ae6edeba4b32cab7c1e9c0` |
| `The Heart Space Guided Meditation excerpt.wav` | 106.387104 s | 48,000 Hz, stereo, 32-bit float WAV | `cef1eeb85645ea0a6f1ab2665f5035fa8c8d5954cfd1185fcf036b8a15788aa2` |

The supplied excerpts were analyzed directly. No source audio, excerpts, samples or reconstructed original stems are included in this package. Short sections selected for minimal speech can still contain music or residual non-tonal program content. Do not infer any listener's brain state from these acoustic measurements.

## Main result: persistent carrier pairs

The strongest measurable layer in **both** excerpts is three approximately 4 Hz interaural-difference pairs, plus a fourth approximately 9.5 Hz pair. The carrier *frequencies and their stereo presentation differ*. These are observed acoustic components in recordings labeled Focus 18, **not** an established universal Focus 18 frequency mapping.

| Pair | HL L / R (Hz) | Difference | Heart Space L / R (Hz) | Difference |
|---|---|---:|---|---:|
| 1 | 193.9985 / 197.9985 | 4.0000 | 193.9981 / 197.9986 | 4.0005 |
| 2 | 244.9983 / 248.9981 | 3.9998 | 244.9408 / 248.9422 | 4.0014 |
| 3 | 291.9977 / 295.9973 | 3.9996 | 291.6646 / 295.6652 | 4.0006 |
| 4 | 367.2471 / 376.7472 | 9.5001 | 365.2454 / 374.7461 | 9.5007 |

Frequencies were refined in a 25–85 s analysis interval on anti-alias-resampled low-frequency audio. Six-second Hann-window complex projections at two-second hops were used to inspect occupancy, per-channel amplitude and modulation. Greater precision is shown to distinguish components; it should not be interpreted as a claim that the source oscillator was set to each displayed decimal.

### HL Intro to F18 — predominantly fixed-ear binaural

The 4 Hz and 9.5 Hz lines reside primarily in their designated ear. In the 25–85 s fit the principal 194 Hz line is approximately -42.41 dBFS peak in the left ear and -74.94 dBFS in the right; the 198 Hz line is approximately -42.57 dBFS in the right and -86.92 dBFS in the left. Other pairs show comparable hard-ear separation. Across short windows the stronger lines are mostly stable, and a 30-second rotational amplitude pattern was **not** established.

The recording's overall L/R correlation is approximately -0.0035; the noise-bed relationship is largely independent. The right channel has about 2.3 dB more integrated power below 120 Hz. A simple two-slope continuum fit suggests a broad peak around **33.3 Hz** with rise **+2.3 dB/decade** and fall **-33.9 dB/decade**, but its roughly **3.5 dB spectral RMSE** means the exact continuum is **not** captured. The proposed bed spectrum, level and peak target require actual render calibration.

Preset: [`focus-18-hl-intro.yaml`](../presets/focus-18-hl-intro.yaml).

### Heart Space Guided Meditation — rotating stereo carriers

The same general families recur on a different pitch grid. For a carrier in this excerpt, both output channels contain the line and its power moves rhythmically between them. A sinusoid fit to normalized differential carrier power gives periods close to **30.0 seconds** for all four pairs, with fits of **R² 0.991–0.993** and complementary ear motion. The approximately 30-second rotations, rather than duplicating equal-strength static mono tones, are represented by Farfield's `rotation` groups. Phase values are relative to the **start of this excerpt**, not to a full original-track time zero.

The measured differential-power sine amplitudes are approximately 1.08, slightly above the ideal 1.0 physical bound because of fit contamination/estimation effects. The prescribed **0.98** is therefore a plausible valid Farfield approximation rather than a measurement exact to the hundredth; the source's original pan law cannot be identified from these excerpts alone.

A separate approximately **7.5-second** stereo texture movement is clearly seen in the high band: a 7.5-second sinusoid explains approximately **98%** of the 1400–4000 Hz ILD-trace variance and **98%** in 4000–8000 Hz, with approximately 2.52 and 6.11 dB ILD sine amplitudes respectively (these are *final mixed-band measurements*, not raw `texture.pan.ild_amplitude_db` values). A related common-amplitude swell is observable; the proposed texture pan and bed/texture surf settings are starting parameter estimates, **not** independently verified from a completed Farfield render.

The overall L/R correlation is approximately **0.780**, but varies sharply by band: median magnitude-squared coherence is about 0.91 in 30–60 Hz, 0.77 in 60–120 Hz, 0.25 in 230–320 Hz, and 0.09 in 420–800 Hz. Above approximately 420 Hz the aggregate cross-spectrum can be near antiphase, which the proposal approximates through local polarity-controlled sharing; this should be rechecked against an actual render.

A two-slope continuum fit suggests a peak near **65.9 Hz**, rise **+23.6 dB/decade**, fall **-29.0 dB/decade** (about **2.4 dB spectral RMSE**). Speech/music or layered program signals may bias this fit; this and the relative texture/bed levels require source-to-render verification.

Preset: [`focus-18-heart-space.yaml`](../presets/focus-18-heart-space.yaml).

## Renderability and scope

Both candidate YAMLs use a **single `duration: hold`** segment (10 minutes by default, any duration through `--duration`). They are **not** full-program reconstructions: narrated passages, transitions, music and temporary cues are omitted. The two variants should remain separate, rather than forcibly mixing their different stereo/tonal arrangements into a hypothetical universal Focus 18 preset.

The HL variant needs Farfield's `stereo.mode: independent` and `ear_levels_db` support. Heart Space additionally needs `correlated_bands` and `shared_polarity`, available in the user's local extended renderer from the Focus 11 work but not necessarily in a globally installed Farfield binary. The baseline upstream version lacks those extensions. **Use the locally modified Farfield Python source**, not a stale globally installed CLI.

The YAML content and input identities have been checked, but **the actual Farfield render has not been run in this analysis environment**; the profile peak targets and bed/texture levels remain provisional. Run the bundled [`render_focus18_examples.sh`](../scripts/render_focus18_examples.sh) on the local Farfield checkout and use [`focus18_compare.py`](../scripts/focus18_compare.py) to measure source versus rendered power and stereo correlation. Compare on matched source excerpts and use a single stereo-linked gain. If differences are significant, adjust the proposed parameters and rerun; do not certify an untested numerical match.

Random-noise samples cannot be expected to reproduce the same waveform as the recordings; appropriate fidelity targets include carrier frequencies and relative gains, modulation periods/stereo presentation, frequency-band powers, cross-spectra and their evolution. No copyrighted WAV is in this bundle.

## Analysis parameters and caveats

- Source channels preserved; no downmix or normalization applied to the source.
- Anti-alias resampling for sub-800 Hz carrier and windowed analysis: 44.1 kHz / 15 → 2.94 kHz and 48 kHz / 20 → 2.4 kHz, respectively.
- Main coherent analysis: 25–85 seconds; Hann complex projection with 2/sum(window) normalization and bounded frequency optimization.
- Dynamics: 6-second Hann windows / 2-second hops, per-channel amplitude and channel differences.
- Noise-continuum fit: 20th-percentile Welch PSD values over approximately 2-second blocks, with principal carrier regions excluded. Source-only fitted spectral shape; no output-level calibration.
- Rotation: 27–33-second constrained sinusoidal fit to differential per-carrier power, plus fixed 30-second result; only 3–4 full cycles in the short excerpts.
- 7.5-second texture and common-envelope periodic fit based on band-filtered RMS/ILD traces; broadband waveform correlation is not a substitute for cross-spectral characterization.
- Do not infer or promise a special listener response; these are descriptions of audio signals.

See [`focus18-excerpt-measurements.json`](../evidence/focus18-excerpt-measurements.json) and the charts for the supporting numerical record. The frequency and modulation estimates have been checked against the supplied source files; a full source-versus-Farfield-render comparison still remains to be completed on the local checkout.