# Gaia guided recordings versus Farfield's advanced Focus candidates

> **Historical comparison, updated 25 December 2026.** The original broad search included nearby preparation pitches. Its Home counts cannot resolve the sustained 4.00, 4.30 and 3.70 Hz tuning. See the [current measurements and confidence ratings](focus-evidence-summary.md).

**Research status — 24 December 2026:** five user-provided stereo FLAC recordings were compared to the measured Farfield MSS Focus 10–21 carrier grids and the independently measured LL/SLI advanced-level sources behind draft PRs #5 and #6. This document records *acoustic source features*, not a universal Focus-level mapping. **No source audio or transcript is included.**

## Source identity and intended context

The lesson association below comes from the user-provided Gaia course folder screenshot, not from a verified timecoded transcription. Each file lasts approximately 30m26s, is 48 kHz stereo FLAC, and decodes to 24-bit PCM. FLAC encoding alone does not verify the source/master lineage.

| Short name | Recording | Course context | SHA-256 (whole file) |
|---|---|---|---|
| Retrieve | `Retrieve Aspects Of Self From The Beyond Guided Meditation.flac` | Step 6: Focus 21–27 | `20fa0dd63fdbe2465a77e894c3ed61b2f847b2d2c315c31fee31c9dd6ac3889e` |
| Afterlife | `Afterlife Landscape & Energetic Restoration Guided Meditation.flac` | Step 7: Focus 27 | `10bc9a33a5ece05ae33508e2a3d838a41506e487ff9268b9b5e99d7b26054b53` |
| Home | `Interdimensional Home Guided Meditation.flac` | Step 8: Focus 34/35 | `075bc2742e25ab94d7a2971aa5c9a6a2a8f2e9426fb9b43a9fa97575f84ec6d8` |
| Expressions | `Multidimensional Expressions Guided Meditation.flac` | Step 9: Focus 42/49 | `2837b4367993a38b4309a6bf31e69aeaa97c3c91f51aa5abf06681032e5c4de0` |
| Wholeness | `Return to Wholeness Guided Meditation.flac` | Step 10: Focus 49 | `a3de55b77f49811b087ee3a1a01300ab2a0eb7aa111dcf1b2fa735af5b7da350` |

**There is no directly corresponding Gaia Focus 34–45 recording in this five-file batch.** The Home file belongs to F34/35, which is not interchangeable with the earlier X27 F34–45 source.

## Analysis methodology and safeguards

- Full-duration coarse survey: a native-rate stereo 16-second window once per minute, including signal power, signed interaural correlation, spectral-band power/ILD and candidate-line prominence.
- Persistent-line tests: **13 distinct 20-second windows, one per minute from 12:15 to 24:15** (start times). The magnitude peak at each expected left and right frequency is compared against the local ±2–8 Hz spectral continuum. We report counts above both 12 and 18 dB. These spectral detections are *not* hypothesis-test p-values, and narration/music can mask a present tone.
- Frequency provenance: compare actual L/R carrier values to Farfield's `focus-10-mss`, `focus-12-mss`, `focus-15-mss` and `focus-21-mss` measured YAMLs. Similarity alone does **not** prove these recordings reuse the exact same licensed master or DSP source.
- 30-second carrier-rotation fit: moving 4-second FFT estimates of signed same-frequency L/R level, fitted against a 30-second sinusoid in a central approximately 4-minute interval. A high R² establishes periodic *acoustic ear-level motion*, not its original synthesis algorithm.
- 7.5-second background-ILD fit: overlapping 3–4-second windows in the 3–6 kHz band, excluding higher-RMS narration/music intervals. The selected windows are correlated, so their count is **not** independent replication.
- Reference controls: original LL/SLI F27, F34–35, F34–45, F42 and F49 source windows at their separately mapped deeper sections. Different mastering levels and program mixtures mean source absolute RMS cannot be compared as if it were carrier gain.
- A dedicated 20-second frequency-bin check distinguishes the **48.85 L / 49.15 R Hz, 0.30 Hz binaural pair** from a genuine **shared/mono 49.00 Hz** component. A naive ±0.2 Hz peak search at 49 Hz conflates them.

### Persistent carrier families in the additional Gaia recordings

| Source | Detected midprogram stereo families (approximate L/R Hz) | Count in 13 survey windows | Interpretive context |
|---|---|---|---|
| Retrieve | 390/394; 491.9/495.9; 585.3/589.3; **989.75/985.75** (reversed) | 9, 9, 10, **12** windows above 18-dB threshold | ~4 Hz octave/pitch-grid carriers; centers follow G/B/D pitches with a fourth upper-B line; *not* the 398/402 and 502/506 grid of the older F27/25 sources. |
| Afterlife | Same 4-Hz family | 11, 11, 9, **13** above 18 dB | Essentially the same tonal specification as Retrieve at different levels and narration; not automatically independent confirmation of a separately invented mechanism. |
| Home (original search targets only) | MSS-like 194/198; 244.94/248.94; 291.66/295.66 **~4 Hz**, and 579.08/595.58; 775.74/792.25; 979.52/996.02 **~16.5 Hz** | Theta 12/10/8; beta 10/10/11 above 18 dB | Strikingly close to the measured **MSS F21 carrier grid**. Source also has a variant ~48.6/49.4-Hz ground structure. |
| Expressions | MSS-like 97.248/98.749 **1.5008 Hz**; 194/198, 244.94/248.94, 291.66/295.66 **~4 Hz**; 490.219/497.548, 583.663/590.999, 780.328/787.658 **~7.33 Hz** | Delta 11; theta 10/7/3; 7.33 family 9/8/8 above 18 dB | Reuses the MSS-tuned grid and 7.33-Hz layer. These are not evidence of a unique shared 42-Hz mono signal. |
| Wholeness | MSS 48.85/49.15 **0.300 Hz**; 97.248/98.749 **1.5008 Hz**; 194/198, 244.94/248.94, 291.66/295.66 **~4 Hz**; 386.995/396.995, 488.883/498.881, 582.331/592.332 **~10 Hz** | Ground 11; delta 10; strongest theta 11; alpha 6/5/4 above 18 dB | A binaural/carrier-rich source mix, **not** the largely mono deep-stage arrangement measured in the earlier SLI/SLIV F49 sources. |

The table counts pairs only when the *expected left line in the left ear* and the *expected right line in the right ear* both exceed the local spectral prominence threshold. Some are also audible in the other ear because of periodic rotation.

### Common periodic stereo processing

| Source | 30 s carrier-ILD amplitude | 30 s fit R² | 7.5 s 3–6 kHz ILD amplitude | 7.5 s fit R² |
|---|---:|---:|---:|---:|
| Retrieve | 16.59 dB | 0.963 | 5.07 dB | 0.999 |
| Afterlife | 16.36 dB | 0.962 | 5.06 dB | 0.999 |
| Home | 18.37 dB | 0.961 | 5.07 dB | 0.999 |
| Expressions | 16.84 dB | 0.943 | 4.10 dB | 0.816 |
| Wholeness | 17.89 dB | 0.973 | 5.13 dB | 0.990 |

Carrier phases for two members of the same ~4 Hz pair are separated by approximately **180°** in the fitted left/right amplitude motion. These source measurements strongly support *counter-rotating* 30-second carrier amplitude and an **independent 7.5-second stereo moving texture**, as in Farfield's MSS-era models. They do not establish the exact original noise streams or pan implementation.

### Additional F27 high-frequency modulation — important but different

The Retrieve and Afterlife programs carry a persistent stronger-left ~**2349.3 Hz** line with symmetrical first sidebands near **2307.3/2391.3 Hz** (±42 Hz) and weaker second sidebands near 2265.3/2433.3 (±84 Hz). In the earlier SLI and LL F27 sources, a different **2396.7–2397.0 Hz** carrier also has ±42 Hz sidebands. This is evidence of a **repeated 42 Hz spacing/modulation family across production variants** despite their different pitch grids.

**Do not assert both are identical AM.** The older SLI/LL 2397-Hz complex-product phase closure stays near 0°, whereas the Gaia 2349-Hz closure is inconsistent across windows/channels, sometimes nearer 130° in the left. This may represent mixed phase/amplitude processing, sideband contamination, phase offsets, or a different source construction; the original generator cannot be uniquely recovered from the spectral lines alone.

### Why the one-per-level draft synthesis cannot automatically absorb everything

| Draft preset | Existing primary source construction | Newly observed Gaia alternative | Decision |
|---|---|---|---|
| F27 | F25/F23 lineage plus 397.94/401.94 Hz and ~2396.8 Hz ±42 Hz AM-like carrier | Retuned ~390/394, ~491.9/495.9, ~585.3/589.3 and reversed ~989.75/985.75 Hz pairs; ~2349.3 Hz ±42 Hz high-frequency arrangement | **Retain one existing best-effort preset; document Gaia as a different carrier/pan variant**, not sum both high-carrier grids. |
| F34–35 | Near-2407 Hz FM/PM-like high carrier and right-heavy 60.25-Hz odd-harmonic series in old long Free Flow | Strong MSS-style 4-Hz theta + ~16.5-Hz beta carriers and stereo rotation/texture | **Not a shared invariant**. Gaia shows why a universal noise-only or FM-only claim would be false; mixing both versions would invent a third sound not directly measured. |
| F34–45 | Near-2396.67 Hz with 42-Hz AM-like sidebands in X27 Intro | **No new Gaia F34–45 source** | Retain earlier F34–45 evidence; do not transfer Step 8 F34/35's carrier grid to F34–45 without a corresponding source. |
| F42 | Old SLIV: shared 42 Hz component, ~3–4 Hz families, evolving positive/inverted 4–16 kHz phase | Expressions: MSS-like ~1.5/~4/~7.33 Hz carrier groups and 30s/7.5s motion; no comparable 42-Hz shared line detectable in the sampled core | Explicitly document a **different source lineage**; do not erase the old time-varying stereo-polarity finding. |
| F49 | Old SLI/SLIV: nearly mono deep section, ~18.43 and 154.1 Hz mono/shared structure, and upper 49-Hz-spaced ear-weighted tones | Wholeness: 0.3, 1.5, 4, and 10-Hz MSS-style pairs, with 30s rotation and 7.5s texture | The Wholeness center near 49 Hz is mainly **48.85 L / 49.15 R**: a 0.3-Hz pair, not the old *shared 49.0 Hz*. Retain source-specific interpretation. |

Reference cross-check: **Old SLI F49 shared-mono 49 Hz** dominates the two-frequency pair bins by ~38.7 dB in the tested window; **Gaia Wholeness 48.85/49.15 Hz pair** dominates the exact 49.0-Hz bins by ~17.1 dB. This is an observational separation of spectral components, not a claim about physiological effects.

### Independent band-stereo cross-check

Between approximately 13–23 minutes, relatively quiet windows of Retrieve, Afterlife, Home, and Expressions have **positive** interaural correlation around **+0.47 to +0.49 in 4–8 kHz** and **+0.29 to +0.31 in 8–16 kHz**. Their sample waveforms are not time-aligned/identical, despite similar stereo statistics. In contrast, the old SLIV F42 deep section around 24 min has **strongly negative** correlation (near −1) across these high bands. The differing phase structures are not a small tuning or level adjustment.

## Research conclusions and next verification gate

1. **User's concern is supported.** These guided recordings have significant measured tone layers and periodic stereo backgrounds, especially Home and Wholeness. Such features must not be dismissed as noise or as a mono-only universal representation.
2. **No new universal Focus mapping is established.** Similar MSS-era tones may be inherited preparation, retained support layers, or an alternate sound-production method. The course folder labels multiple target levels in some tracks; their Focus-entry narration timestamps are not available in this batch.
3. **Keep exactly one best-effort preset per level**, as requested, while adding this variant-specific evidence. Do not blend mutually incompatible source carriers/phase laws without A/B measurement and listening; that would produce an undocumented third mixture.
4. If improving the composite model later, first choose an explicit reference lineage for each level, validate a native Farfield render against held-out sections of *that* lineage, and only then promote any changes. A 7.5-second moving texture is now strongly established in all five **Gaia** tracks but not necessarily in the earlier ultraquiet long-FF or F49 sources.
5. The current PR must remain **Draft**, and no original audio is to be pushed to GitHub.

### Reproducibility files

- `gaia-advanced-source-inventory.csv` — original source filenames, sampling and SHA-256 identity (no PCM).
- `gaia-advanced-carrier-occupancy.csv` — 12–25 minute per-candidate persistence summary.
- `gaia-advanced-rotations.csv` — carrier ILD 30-second periodic fits.
- `gaia-advanced-texture.csv` — 7.5-second background ILD fits by frequency band.
- `gaia-advanced-f27-sidebands.csv` — F27 carrier/sideband amplitudes, frequency and phase closure; includes older SLI/LL controls.
- `gaia-advanced-stereo-bands.csv` — quieter-window median signed correlation and L/R levels per frequency band.
- `scripts/audit_gaia_variants.py` — portable, read-only numeric census; it requires private sources **locally** to reproduce and does not send recordings anywhere.
- `tests/test_gaia_variants.py` — synthetic tests, including mono-49/pair-0.3 discrimination. Source recordings are not required by tests.
