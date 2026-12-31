# Independent Focus 23 source/native/A-B cross-check — 24 December 2026

> **30 December update.** See the [longer right-channel check](focus23-right-carrier.md) and [held-out bass and upper-band trial](focus23-calibration-trial.md) before interpreting the original screening counts and levels.

> **Update, 25 December 2026.** These measurements cover the original native holds and the earlier
> tones-plus-background experiment. The [later LL Intro trials](focus23-editions.md)
> isolate two tonal changes. Neither changes the background bands tested here.

**Status:** source-backed numerical recheck, not final source-to-render acceptance. Original MP3 files and decoded audio are not included.

## Methodological independence

This cross-check uses a freshly written reader with native-rate 60 s stereo chunks, third-order Butterworth bandpasses with zero-phase SOS filtering, and the central 56 seconds per window. It does **not** call the previous PR band/correlation analysis functions. It also measures a 60 s Hann FFT at each candidate tone independently.

The earlier PR measurements used a different filter and window convention. Correlation and band-RMS comparisons depend on those conventions and are not universally fixed properties of a nominal octave band.

## Fit versus held-out band energy (dBFS per channel)

| Source | Band | Original fit L/R | Original held-out L/R | Native Farfield L/R | Enhanced A/B L/R |
|---|---|---|---|---|
| LL Intro | 20-40Hz | -57.52/-55.78 | -57.50/-55.79 | -44.47/-44.27 | -44.47/-44.27 |
| LL Intro | 4000-8000Hz | -62.55/-63.52 | -62.54/-63.52 | -69.95/-69.63 | -62.40/-63.36 |
| LL Intro | 8000-16000Hz | -62.88/-60.91 | -62.84/-60.87 | -77.52/-77.20 | -61.71/-59.37 |
| LL Free Flow | 20-40Hz | -60.78/-59.04 | -60.79/-59.12 | -47.66/-47.45 | -47.66/-47.45 |
| LL Free Flow | 4000-8000Hz | -67.04/-67.97 | -67.02/-67.96 | -77.81/-77.47 | -66.95/-68.04 |
| LL Free Flow | 8000-16000Hz | -66.85/-64.85 | -66.84/-64.86 | -86.29/-85.95 | -65.60/-63.22 |

## Stereo correlation: filter-sensitive in the upper band

| Source | Band | Source fit | Held out | Native Farfield | Enhanced A/B |
|---|---|---:|---:|---:|---:|
| LL Intro | 4000-8000Hz | 0.0436 | 0.0450 | 0.0007 | 0.0565 |
| LL Intro | 8000-16000Hz | 0.7859 | 0.7873 | 0.0016 | 0.8739 |
| LL Free Flow | 4000-8000Hz | 0.0468 | 0.0479 | 0.0007 | 0.0679 |
| LL Free Flow | 8000-16000Hz | 0.8010 | 0.8015 | 0.0016 | 0.8793 |

**Audit interpretation:** The 4–8 kHz A/B band-RMS matches sources within roughly 0.2 dB by this independent estimator. For 8–16 kHz, the A/B is about 1.1–1.6 dB louder than the source, and its Pearson L/R correlation is roughly +0.07 to +0.09 higher. The earlier ~0.01 correlation agreement was obtained under a different valid filter convention, so it must not be presented as a universally validated stereo match.

**Remaining low-frequency issue:** 20–40 Hz native Farfield band RMS is still roughly 11–13 dB stronger than the original in the fitting windows, and the high-band postprocessor leaves that untouched.

## Tonal families and prior-Focus comparison

- F23 entry is confirmed by listener narration at **18:55** (LL Intro, 1135 s) and **16:40** (LL Free Flow, 1000 s).
- Near **597.9 L / 601.9 R**, **752.9 L / 756.9 R**, and **897.9 L / 901.9 R Hz**, the LL Intro source exhibits strong, stable opposite-ear tones in both 22:00 and 30:00 representative windows. They are ~4 Hz differences, but no assertion of an independent oscillator or Focus-exclusive neural rate follows from the spectrum alone.
- LL Free Flow exhibits strong left members near ~598, 753, and 898 Hz. Its right members near ~602, 757, 902 Hz are weaker in the fit window and substantially weaker or absent in the later holdout. They should not become unverified fixed, balanced binaural pairs.
- A ~1600 Hz line is present in LL Intro post-entry and remains in LL Free Flow left; it is **not** a conventional, fused high-frequency binaural beat at that pitch.
- The 49.75/50.5 Hz (~0.75 Hz) ground pair is also recorded in the original-tape Focus 12/15/21 profiles. It is not uniquely diagnostic of F23.
- The new higher 4 Hz candidate groups are **different carrier centers** from the existing Focus 10/12/15/18/21 theta families. The 16 Hz / 64 Hz exit events in Focus 12/15/21 are not continuous state carriers.

## Accept/reject gates

- Do not merge a claim that the Focus 23 background is spectrally and spatially calibrated until the band-RMS and stereo agreement survive multiple independent filters, separate held-out windows, and headphone listening.
- Retain original source-to-render peak levels when possible; avoid hiding discrepancies by independently rescaling each ear or each frequency band.
- Separate persistent tonal oscillator hypotheses, harmonic/AM/FM sidebands, possible music, MP3 joint-stereo artifacts, and recording-chain hum.
- The added tones-and-background track remains **postprocessed native Farfield audio**, not a YAML-native supported tone/noise configuration.

Reference audio remains private. This document contains only numerical frequency and covariance measurements.
