# Focus 18 background check

**Heart Space needs more stereo movement in the upper band.** Its typical
4.5–6 kHz power is within 0.5 dB of the recording, but its 7.5 s left/right
level swing is about half as large. **HL Intro stays about 10 dB low in
that band.** These checks leave the tone gains and texture settings unchanged.

| Band | Heart Space, typical second | Heart Space, whole minute | HL Intro, typical second | HL Intro, whole minute |
|---|---:|---:|---:|---:|
| 20–80 Hz | +1.24 | +3.68 | +1.48 | +1.46 |
| 80–120 Hz | −1.65 | −0.25 | +0.31 | +0.35 |
| 4–10 kHz | +0.53 | −16.33 | −8.50 | −8.40 |
| 4.5–6 kHz | +0.49 | −11.35 | −9.79 | −9.71 |

Values are render minus source in dB. Positive values mean the band contains
a larger share of the render's total power. Each measurement uses one
common level reference for both ears. Absolute output level remains untested.

- **Typical second** uses the median of 300 one-second recording levels and
  the median of 180 render levels. Each level is 10 log₁₀ of the sum of
  both channels' band powers divided by their summed full-band power.
- **Whole minute** sums energy over each minute before taking the ratio.
  The table shows the median of all 5 × 3 render-minus-recording differences.
  This matches linked stereo RMS normalization with pooled channel power.
  The 15 differences reuse the same windows.

Loud passages have more influence on whole-minute energy. The Heart Space
4.5–6 kHz whole-minute differences range from −15.10 to +0.95 dB. A boost
based on −11.35 dB could overshoot quieter passages. The HL Intro differences
range from −24.41 to −9.58 dB. Narration, music and other program material
remain in the recordings, so these comparisons cannot isolate the noise bed.

## Stereo movement

In the 4.5–6 kHz band, median one-second normalized L/R dot products were
+0.547 in Heart Space and −0.002 in its render. HL Intro measured +0.026
and approximately zero respectively. For Heart Space, the median fitted
7.5 s level-difference amplitude was **6.63 dB recorded and 3.64 dB
rendered**. Each minute uses 250 ms non-overlapping left-minus-right RMS
levels in dB, with a constant, sine and cosine fit. Amplitudes are
single-sided. This protocol measures mixed audio. It cannot identify the
original pan or sharing settings.

## Reproduce

Use the full stereo recordings identified by SHA-256 in the
[Focus 18 analysis](focus18-excerpt-analysis.md). From the repository root
with the project dependencies installed, run the following command.

```sh
python -m scripts.focus18_band_audit \
  --heart-space "The Heart Space Guided Meditation.flac" \
  --hl-intro "HL-Intro-to-F18.mp3" \
  --output focus18-band-results.json
```

The [script](../../scripts/focus18_band_audit.py) reads 60 s at 09, 12,
16, 19 and 22 minutes for Heart Space (48 kHz) and 20, 22, 24, 28 and 30
minutes for HL Intro (44.1 kHz). It compares seconds 30–90 of 120 s holds
rendered with the overlapping noise-band fix and seeds 90210, 90211 and
90212. Each fourth-order Butterworth bandpass runs continuously across a
minute before subdivision, using the same filter design as
[focus18_compare.py](../../scripts/focus18_compare.py). No audio is exported.
These numerical checks leave listening and calibration open.
