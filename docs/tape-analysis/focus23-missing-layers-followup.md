# Focus 23 — missing background layer follow-up (2026-12-24)

> **Update, 25 December 2026.** The tables below describe the original `tones` and `all` comparisons.
> The [edition comparison](focus23-editions.md) adds separate LL Intro
> trials for 501.925 L / 505.925 R and the flanks 16 Hz either side of
> 1,599.775 Hz. The earlier results still apply to the original variants.

This historical comparison uses the original two-group renders. Its results do not establish a universal Focus 23 mechanism. No private source audio or PCM samples are included in the PR.

The listener reported that the first synthetic Focus 23 previews sounded close but lacked a background line. We compared two private LL source MP3s with actual 60-second WAVs rendered by the **Farfield repository's own code**, through GitHub Actions from this branch. The Focus 23 profile smoke tests passed (11/11). A packaging-only failure in the first preview workflow arose because `ffmpeg` was absent from the runner; installing FFmpeg fixed it. Native WAV/MP3 artifact creation then passed.

## Carrier families absent from the original presets

A 120-second Hann spectrum measured in two separated, post-entry source windows exposes the following clusters. These are frequencies in the acoustic signal, not necessarily a list of independent designed oscillators:

| Family (L/R Hz) | LL Intro source, 22:00–24:00 | LL Intro holdout, 30:00–32:00 | LL Free Flow, 25:00–27:00 | FF holdout, 33:00–35:00 |
| --- | --- | --- | --- | --- |
| 597.917 / 601.917 | strong in opposite ears | strong in opposite ears | 597.992 L, 601.992 R weaker | L persists; R weak/variable |
| 752.892 / 756.892 | strong in opposite ears | strong in opposite ears | 752.983 L, 756.992 R weaker | L persists; R weak/variable |
| 897.875 / 901.875 | strong in opposite ears | strong in opposite ears | 897.983 L, 901.983 R weaker | L persists; R weak/variable |
| ~1,599.775 | nearly equal L/R | nearly equal L/R | ~1,599.975 L > R | L persists, R not persistent |

In both recordings these upper families are strongest **after** the earlier introductory ~198/202 Hz theta pairs fade. The LL Intro families are remarkably stable across independent post-entry windows; LL Free Flow retains reliable **left members** but its right-channel levels fluctuate. The 1,600 Hz component is above Farfield's binaural-fusion ceiling, so it should be considered an explicitly mono or one-ear tone hypothesis, **not** a high-frequency binaural pair.

The ~110/220 Hz family occurs on a changing program schedule and remains excluded as a *permanent* oscillator. The narrow ~120 Hz component appears well before the announced Focus 23 entry; its source is unresolved (possible production or electrical line). It has not been added as a Focus 23-exclusive cue.

## Missing background spectrum and stereo covariance

These band-level errors were computed by comparing real Farfield output against the private source windows after a single linked-RMS gain, without separately normalizing the ears:

| Band | LL Intro initial native render minus original, L/R | LL Free Flow initial native render minus original, L/R |
| --- | --- | --- |
| 4–8 kHz | −7.4 / −5.9 dB | −10.8 / −9.4 dB |
| 8–16 kHz | −15.6 / −17.5 dB | −20.5 / −22.4 dB |

The original 8–16 kHz energy stays essentially fixed across the deep body, with source L/R Pearson correlation ≈0.84–0.86 and right-channel RMS ≈2.3 dB above left. By contrast, the original 4–8 kHz band has correlation ≈0.05. **One steep broadband brown-noise bed does not capture these different stereo behaviors.**

## Isolated, original-synthesis A/B tests

The historical supplement script renders the archived control without reading any source recording. It adds independently generated carriers from the measured families and optionally two statistically defined, freshly generated high-frequency background bands, one decorrelated and one shared. Fixed PRNG seed and full original script make the process reproducible.

For the selected fit-window reference minutes, the combined tones+background prototype gave these post-matched **band powers**:

| Band | Intro: enhanced render minus source L/R | Free Flow: enhanced render minus source L/R |
| --- | --- | --- |
| 4–8 kHz | +0.4 / +1.0 dB | −0.1 / +0.4 dB |
| 8–16 kHz | 0.0 / −0.2 dB | −0.3 / −0.5 dB |

A second fit iterated the upper-band shared fraction and residual 4–8 kHz
balance, still using only the two preselected fitting windows. Its diagnostic
measurements used *independently generated* source-safe noise and the native
Farfield WAVs. No source phases or source samples entered the new audio.

| Fitting interval | Source 8–16 kHz L/R correlation | Enhanced 8–16 kHz L/R correlation | Enhanced 8–16 kHz RMS error L/R | Enhanced 4–8 kHz RMS error L/R |
| --- | ---: | ---: | --- | --- |
| Intro, 22:00–23:00 | 0.841 | **0.849** | −0.03 / −0.01 dB | +0.11 / +0.41 dB |
| Free Flow, 25:00–26:00 | 0.852 | **0.857** | −0.01 / +0.03 dB | +0.08 / +0.19 dB |

This refined shared-band model is a promising match for one measure of stereo
covariance; 4–8 kHz correlations still differ (Intro source 0.046, experimental
0.083; Free Flow source 0.049, experimental 0.099). These are **training
windows**. The [independent filter check](focus23-independent-filter-crosscheck.md)
tested a second interval.

This is promising band-RMS agreement for the reference intervals, **not** proof that the upper signal is noise, that its phases or time behavior match the originals, or that the sound is subjectively identical. The original 20–40 Hz output was ~10–12 dB too strong. The **right-ear Free Flow upper carrier candidates are intermittent** and should not be promoted to persistent measured pairs without further work.

## Reproduce the archived comparisons

Run from the repository root. Each command renders its own 60-second
[two-group control](../../scripts/fixtures/focus23) from `3a69b37` with
seed 90210. The [current presets](focus23-testing-guide.md) already include
upper tones. Applying the supplement to them would duplicate those layers.

```sh
python -m scripts.supplement_focus23_preview \
  --profile intro --variant tones \
  --output .farfield-work/focus23-archive/intro-tones.wav

python -m scripts.supplement_focus23_preview \
  --profile intro --variant all \
  --output .farfield-work/focus23-archive/intro-all.wav

python -m scripts.supplement_focus23_preview \
  --profile free-flow --variant all \
  --output .farfield-work/focus23-archive/free-flow-all.wav
```

For the isolated Intro trials, replace `tones` with `tones-504` or
`tones-sidebands` in both the variant and output name. No private recording
is needed. Keep all audio local.
