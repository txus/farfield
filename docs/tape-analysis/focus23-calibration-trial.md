# Lifeline Focus 23 · linked shelf trial

**Historical trial.** These results apply to the archived two-group controls, which predate the [current presets](focus23-testing-guide.md). In both recordings, the same bass shelf brought the 20–40 Hz error within 1.20 dB on each channel under two analysis methods. The upper trim improved one measure and worsened the other. A narrow spectral line near 15.73 kHz explains much of that disagreement.

## Held-out comparison

Each cell gives **left / right error in dB**, calculated as synthetic level minus reference level. Positive values mean the synthesized signal has more energy in that band. The baseline is the archived hold with the `all` supplement. The trial applies both linked shelves to that same mix.

| Program | Band (Hz) | Butterworth before | Butterworth trial | Welch before | Welch trial |
|---|---|---:|---:|---:|---:|
| Intro | 20–40 | +13.03 / +11.52 | +0.99 / −0.63 | +12.82 / +11.50 | +0.32 / −1.00 |
| Intro | 40–80 | +2.66 / +1.14 | +2.42 / +0.88 | +2.58 / +1.05 | +2.27 / +0.69 |
| Intro | 4,000–8,000 | +0.14 / +0.16 | +0.14 / +0.15 | +0.28 / +0.27 | +0.28 / +0.27 |
| Intro | 8,000–16,000 | +1.13 / +1.50 | −0.27 / +0.07 | −1.40 / −1.46 | −2.77 / −2.87 |
| Free Flow | 20–40 | +13.13 / +11.67 | +1.20 / −0.55 | +13.12 / +11.56 | +0.62 / −0.94 |
| Free Flow | 40–80 | +3.84 / +1.36 | +3.64 / +1.04 | +3.64 / +1.22 | +3.38 / +0.80 |
| Free Flow | 4,000–8,000 | +0.07 / −0.08 | +0.06 / −0.09 | +0.18 / +0.09 | +0.18 / +0.09 |
| Free Flow | 8,000–16,000 | +1.24 / +1.64 | −0.17 / +0.20 | −1.36 / −1.39 | −2.75 / −2.80 |

The bass-only preview gives the same 20–40 Hz results to two decimal places. The adjacent 40–80 Hz band remains high, especially on Free Flow left. At 8–16 kHz, Butterworth L/R correlations for the trial versus reference are 0.866 versus 0.787 in Intro and 0.873 versus 0.802 in Free Flow. Matching band energy alone does not establish a stereo match.

## Why the upper estimates disagree

The strongest 8–16 kHz Welch bin in each ear sits at 15,732 Hz in Intro and 15,734 Hz in Free Flow, in both fitting and evaluation minutes. The Butterworth filter attenuates frequencies near the top of the band. Direct Welch integration counts the entire peak.

An **exploratory** 15,720–15,750 Hz exclusion, chosen after inspecting the spectra, shows how much the peak matters. That strip accounts for 81.8% / 91.1% of Intro and 83.2% / 91.8% of Free Flow held-out upper-band energy, versus about 0.25% in the synthetic mixes. Excluding the strip, the trimmed synthetic remainder is still +4.61 / +7.62 dB high for Intro and +4.98 / +8.07 dB high for Free Flow. The source of that line is unresolved. Neither a new oscillator nor a permanent treble adjustment is justified by this test.

## Method and reproduction

- Fit on Intro 22:00–23:00 and Free Flow 25:00–26:00. Evaluate on Intro 30:00–31:00 and Free Flow 33:00–34:00. Each measurement uses the central 56 seconds. The minutes do not overlap, but each pair comes from the same recording.
- Average the fitting errors over both ears and programs using the [third-order zero-phase Butterworth check](focus23-independent-filter-crosscheck.md). Round the inverse correction to 0.5 dB. The resulting linked FFT gain is −12.5 dB through 40 Hz, unity from 48 Hz to 8 kHz, then −1.5 dB above 9 kHz, with raised-cosine transitions in dB. Both ears receive the same curve. No output renormalization.
- Cross-check with a 4 s Hann Welch estimate, 50% overlap, summing bins from the lower edge up to but excluding the upper edge. Use integrated real cross-power divided by the geometric mean of channel power for correlation. The [numerical results](focus23-calibration-trial.json) include absolute L/R dBFS and correlation, in that order.
- Run from the repository root. The original [preset revision](https://github.com/meramsey/farfield/tree/41a06448f328d86d9da4c78ad7053a023b73a8a3) is retained for comparison. The script verifies both source hashes, renders the [archived controls](../../scripts/fixtures/focus23) from `3a69b37` for 60 s with seed 90210, a 2 s fade and a 24-bit native WAV step, then runs the historical supplement. The recorded run used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and libsndfile 1.2.2.

```sh
uv run python scripts/check_focus23_calibration.py \
  --preset-checkout . \
  --intro "$PRIVATE_F23/LL-Intro-F23.mp3" \
  --free-flow "$PRIVATE_F23/LL-Free-Flow-F23.mp3" \
  --preview-dir "$PRIVATE_F23/linked-trial" > trial.json
```

Omit `--preview-dir` for measurements only. The optional output is six newly synthesized WAVs. Compare `before` against `bass-only`, then `bass-only` against `after` at the same player gain. The script writes no source excerpts. The 200.72 Hz right-ear hypothesis stays fixed across previews so it requires a separate listening comparison.
