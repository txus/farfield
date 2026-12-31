# Acoustic transitions in Focus 25–42 and comparisons through Focus 49

The original transition survey covers ten MP3 files with nine unique decoded waveforms. It uses 16-second windows sampled every minute, narrower boundary scans and separate 30-second stereo checks. Its timings below apply to those files only.

The [follow-up measurements](focus25-49-source-comparison.csv) compare 26 recordings, including the nine distinct originals, two Lifeline F23 controls, two older F49 exercises, three Gateway Wave VII introductions and all ten Gaia practices. The [edition comparison](#edition-comparison) distinguishes repeatable features within a recording from their usefulness for identifying a level. All source audio remains private.

[Run the 20 s and stereo checks on a local recording](recheck-focus-audio.md).

## Estimated acoustic transitions in the original survey

| Focus | Recording | New acoustic body appears | Returns/changes toward exit | Evidence quality |
|---|---|---|---|---|
| F25 | LL Intro | **14:48–15:00** | 36:36–36:52 | High acoustic; no narration verification |
| F25 | LLV Free Flow | **14:56–15:08** | 36:36–36:52 | High acoustic; no narration verification |
| F27 | SLI Free Flow | **12:12–12:24** | 40:16–40:40 | High acoustic; direct distinct family |
| F27 | LL Free Flow | **15:28–15:40** | 36:52–37:04 | High crossover; medium F27-specific evidence |
| F27 | LLV Intro | **15:20–15:32** | 36:48–37:00 | High crossover; weak F27-specific evidence |
| F34–35 | SLIIV Reset | **20:40–20:50** | 30:50–31:10 | High attenuation change; mechanism unresolved |
| F34–35 | SLIIV Reset Freeflow | **15:18–15:30** | 43:36–43:50 | High attenuation change; carrier intent unresolved |
| F34–35 | X27 Free Flow | **15:18–15:30** | 43:36–43:50 | Exact duplicate decoded signal; not new evidence |
| F34–45 | X27 Intro | **20:50–21:02** | 31:02–31:16 | High attenuation change; faint peaks not classified as beat oscillators |
| F42 | SLIV Intro | **16:32–16:48** | 36:12–36:40 | High acoustic; no narration verification |

Timestamps indicate bounded **acoustic signal changes** on the decoded MP3 timeline. They do not establish when a guide declares a Focus level, and cannot demonstrate a neurological or experiential state. The first time is the earliest reliable post-transition FFT/RMS window; the actual processing boundary may be within roughly one window length (4–20 seconds).

## Signal families and important differences

| Focus | Variant or evidence | Beat/modulation difference | Observed frequencies / structure | Classification |
|---|---|---|---|---|
| F25 | Both LL variants | 0.75 Hz | ≈49.74 L / 50.49 R | Inherited (F21 and F23); Source-measured |
| F25 | Both LL variants | ~4.0 Hz | ≈597.94/601.94; ≈752.9/756.9; ≈897.9/901.9 (L/R) | Inherited F23 high family; Source-measured |
| F25 | Both LL variants | ~4.0 Hz | ≈501.94 L / 505.94 R (LLV ≈502.0 / 506.0) | Characteristic increase vs F23; Source-measured in multiple held-out windows |
| F27 | SLI, LL, LLV | ~4.0 Hz | ≈597.94/601.94; 752.9/756.9; 897.9/901.9 (L/R) | Inherited F23 family; Source-measured |
| F27 | SLI, LL, LLV | ~4.0 Hz | ≈501.94 L / 505.94 R | Also present in F23 Intro and F25, with varying strength |
| F27 | SLI strongest | ~4.0 Hz | ≈397.94 L / 401.94 R | Strongest in this SLI example, also present in F25 |
| F27 | SLI strongest | ~1.5 Hz | ≈199.22 L / 200.73 R | Possible additional F27-associated pair; Source-measured but occupancy varies |
| F34–35 | SLIIV Reset Freeflow = X27 Free Flow | Not a binaural beat | ≈60.25 Hz harmonic fundamental; ≈180.76, 301.27, 421.78, 542.29, 662.80, 783.31 Hz, etc. | Distinct F34–35 free-flow audio feature; Source-measured harmonic sequence |
| F34–35 | SLIIV Reset | No verified pair | Deep body ~−74.5 dBFS total RMS; weak spectral content | Quiet sustained stage; Source-measured |
| F34–45 | X27 Intro | No verified pair | Faint clusters ≈1432.8, 1434.3, 1437.3, 1441.8 Hz | Unresolved 1.43 kHz pattern; Source-measured low absolute amplitude |
| F42 | SLIV Intro | 0 Hz L/R difference | 42.000 Hz shared L+R | Distinctive shared tone; Source-measured |
| F42 | SLIV Intro | 4.0 Hz | 200 L/204 R; 254 L/250 R; 300 L/304 R | Different carrier polarity within group; Source-measured |
| F42 | SLIV Intro | 3.0 Hz | 435 L/432 R; 867 L/864 R; 1299 L/1296 R | Distinct higher stack; Source-measured |
| F42 | SLIV Intro | ≈7.5 Hz within-ear | ≈396.25 and ≈403.75 Hz in both ears | Monaural/within-ear component; Source-measured |

### Comparing F21, F23, F25 and F27

The older F21 deep section has 16 Hz left/right differences near 600, 755 and 900 Hz. The Lifeline F23, F25 and F27 examples share about 4 Hz differences at those centers. The strength of the 502/506 Hz pair changes within this sequence. Its presence alone cannot locate the F25 boundary.

From 20:00 to 34:00, the 501.95 L / 505.95 R target passes 38 of 42 windows in LL Intro F23 and 3 of 42 in LL Free Flow F23 at 12 dB. At 18 dB these counts fall to 15 and zero. Both F25 tracks pass all 42 windows even at 18 dB. The roughly 398/402 Hz pair likewise appears in multiple recordings. Of the seven older F23–27 recordings, only SLI Free Flow F27 passes that test in all 42 windows at 18 dB. The 199/200.7 Hz candidate remains less consistent.

### The two long F34–35 files have identical audio

The SLIIV Reset Freeflow and X27 Free Flow files have **different original MP3 file SHA-256 hashes** but their decoded, complete stereo float32 streams are **sample-for-sample identical** across 287,122,176 individual channel samples. Decoded PCM SHA-256 for both: `da1efbe07af0724594ca20d713d59a8dad6ee871424ff1a54fcd3626fb06ae5c`. Do not count this as cross-version corroboration.

The long Free Flow deep section starts with a large level drop around **15:18**, settling around **−55.7 dBFS RMS**. A narrow set of tones follows an odd-harmonic series with a fitted fundamental close to **60.253 Hz** (60.25, 180.76, 301.27, 421.78, 542.29, 662.80, 783.31 Hz, etc.) and strong right-channel asymmetry. Treat these as **harmonics of one repeating structure**, not seven independent binaural beat generators. Its precise source, including possible recording-chain artifacts, is not established.

The shorter Reset file enters a **much quieter** core around **20:40**, ≈−74.5 dBFS RMS. The X27 Intro F34–45 file falls to ≈−58.5 dBFS around **20:50**; weak ~1.43 kHz lines in that section are only around −120 dBFS and not independently verified as deliberately generated carriers. The two quiet variants differ in high-band coherence and should not be collapsed into one profile.

An independent Monroe Institute account describes reaching Focus 34/35 as involving an unusual **lack of sound**, sometimes with cricket-like sounds. This is a **qualitative external consistency check**, not a source for the numeric frequencies or the claim of any exact waveform. Source: https://www.monroeinstitute.org/blogs/blog/how-i-perceive-the-gathering

### F42 — an important time-dependent phase pattern

The SLIV F42 recording shifts near **16:32–16:48** into a new arrangement containing a strong **shared 42.000 Hz L/R tone** (it is **not** a 42 Hz binaural difference), three ~4 Hz pairs (200/204, 254/250, 300/304 Hz) and a ~3 Hz higher harmonic-like triad (435/432, 867/864, 1299/1296 Hz). A pair of tones around 396.25/403.75 Hz occurs **in each ear**, so that 7.5 Hz spacing is a *within-ear* observation, not automatically a binaural beat.

More importantly, the stereo high-frequency bed is **not stationary**. Source windows show near-positive L/R correlation around 18–19 minutes, near-negative correlation around 20–28½ minutes, and further transitions around 29–36 minutes. A single static-polarity bed would misrepresent it.

## Independent held-out stereo checks

| Recording | Window | 4–8 kHz signed L/R correlation | 8–16 kHz signed L/R correlation | 8–16 kHz L−R (dB) |
|---|---:|---:|---:|---:|
| F23 LL Intro | 22:00 | +0.043 | +0.887 | -2.40 |
| F23 LL Intro | 25:00 | +0.052 | +0.887 | -2.40 |
| F25 LL Intro | 21:00 | +0.223 | +0.786 | -1.08 |
| F25 LL Intro | 25:00 | +0.265 | +0.785 | -1.05 |
| F25 LLV Free Flow | 21:00 | +0.223 | +0.875 | -2.15 |
| F25 LLV Free Flow | 25:00 | +0.264 | +0.872 | -2.15 |
| F27 SLI Free Flow | 25:00 | +0.036 | +0.786 | +0.42 |
| F27 LL Free Flow | 22:00 | +0.048 | +0.887 | -2.23 |
| F27 LL Free Flow | 25:00 | +0.042 | +0.887 | -2.23 |
| F27 LL Free Flow | 33:00 | +0.043 | +0.887 | -2.21 |
| F27 LLV Intro | 22:00 | +0.051 | +0.881 | -2.24 |
| F27 LLV Intro | 25:00 | +0.042 | +0.881 | -2.23 |
| F27 LLV Intro | 33:00 | +0.042 | +0.881 | -2.24 |
| F34-35 SLIIV Reset | 22:00 | +0.160 | +0.028 | -0.03 |
| F34-35 SLIIV Reset | 25:00 | +0.169 | +0.026 | -0.02 |
| F34-35 SLIIV Reset Freeflow | 22:00 | +0.193 | +0.848 | +0.68 |
| F34-35 SLIIV Reset Freeflow | 25:00 | +0.193 | +0.848 | +0.70 |
| F34-35 SLIIV Reset Freeflow | 33:00 | +0.193 | +0.848 | +0.70 |
| F34-45 X27 Intro | 25:00 | +0.653 | +0.265 | -1.27 |
| F42 SLIV Intro | 21:00 | -0.997 | -0.976 | -0.00 |
| F42 SLIV Intro | 25:00 | -0.998 | -0.992 | +0.00 |
| F42 SLIV Intro | 29:00 | +0.696 | +0.822 | +0.14 |
| F42 SLIV Intro | 33:00 | +0.111 | +0.302 | +0.24 |

## Edition comparison

**Signal confidence** is high for the sustained spectral groups below. They recur in multiple windows and survive stricter thresholds or longer transforms. **Specificity** rates whether those features distinguish the label across the available recordings. Moderate means the combination separates some relevant comparisons. Low means substantial overlap or conflicting assignments. Unrated means no defensible comparison. These are qualitative evidence grades. They do not rate synthesis fidelity or effects on listeners.

| Focus | Specificity | What limits the assignment |
|---|---|---|
| 23 | Low | Lifeline and Voyager have different sustained arrangements. Voyager also reuses the reversed set during other tracks. |
| 25 | Moderate | Consistent 502/506 Hz strength and a higher 2,016 Hz group distinguish the older holds. Voyager lacks the complete high group at the tested tunings. |
| 27 | Moderate | The ±42 Hz spacing recurs across several releases. The center pitch varies and the spacing also occurs outside F27. |
| 34/35 | Low | Gaia Step 8 shares seven pairs with Step 5. The two levels have no verified separate intervals. |
| 34–45 | Unrated | One X27 filename supplies a range. It cannot define a distinct frequency for each number in it. |
| 42 | Low | The older SLIV arrangement differs from Gaia Step 9, which covers both 42 and 49. |
| 49 | Low | The shared lines in the older examples differ from the stereo pair in Gaia Step 10. |

### Gateway Wave VII and the older F25/27 recordings

A low pair near 49.18 L / 48.81 R Hz passes 351 of the 358 complete Voyager windows. It spans the three introductions. The reversed F23 set (202/198, 261/257, 302/298 and 403.75/396.25 Hz) passes all 18 windows at 18 dB in the 22:00–28:00 comparison, while shorter runs appear during the F25 and F27 transitions.

| Upper pair center | Voyager F25 left / right (Hz) | Voyager F27 left / right (Hz) |
|---|---|---|
| 504 | 501.978 / 505.943 | 501.929 / 505.929 |
| 600 | 598.010 / 601.976 | 597.916 / 601.915 |
| 755 | 752.966 / 756.932 | 752.894 / 756.894 |
| 900 | 898.006 / 901.972 | 897.874 / 901.873 |

These are median peak estimates from 80-second Blackman–Harris windows starting at 22:00, 24:00 and 26:00. A separate 120-second Hann spectrum at 23:00–25:00 also resolves the gaps near **3.966 Hz for F25** and **3.999 Hz for F27**. Both checks use three-point quadratic interpolation of log magnitude. The overlapping checks establish measurement stability within these releases. They cannot establish intentional tuning or a universal difference.

- **F25.** Across 20:00–34:00, both original F25 recordings have a center near 2,015.70 or 2,015.95 Hz with flanks ±36 Hz in each ear in all 42 windows at 18 dB. Neither complete tuning passes even at 12 dB in any of the 110 Voyager F25 windows. A much weaker shared line near 4,329.41 Hz passes in 28 of 110 windows and also appears briefly in Voyager F27. Keep that observation separate from the older high group.
- **F27.** In Voyager the 2,396.66 Hz center and ±42 Hz flanks pass together in both ears in 36 of 125 windows, including all 18 windows at 18 dB from 22:00 to 28:00. The older SLI, LL and LLV F27 examples also support this family. Gaia Step 7 uses four higher pairs near 392, 494, 587 and 988 Hz with gaps near 4 Hz. Groups near 1,174.65 and 2,349.31 Hz have ±42 Hz flanks together in 44/91 windows in Step 7 and 37/91 in the multi-level Step 6.

### F34–35, X27 and Gaia

From 22:00 to 30:00, the short Reset and X27 Intro 34–45 have high centers near 2,397 and 2,396.67 Hz respectively. Both flanks at ±42 Hz pass 24/24 windows per ear. A nearby control shifted up 2.35 Hz also passes 23/24 and 22/24 left-ear flank tests respectively. Nearby lines complicate the choice of an isolated triplet. The long Free Flow has a different center near 2,407 Hz alongside its 60.25 Hz harmonic series. Selecting the strongest symmetric lines near 2,406.975 ±42.175 Hz gives phase closure within 2° of zero at 22:00–24:00 and 26:00–28:00. Closure is the sum of the two flank phases minus twice the central phase. Neighboring lines can yield different closure, so a unique AM or FM mechanism remains unresolved.

In Gaia Step 8, the middle section contains **48.60 / 49.40 Hz** in both channels and a lower trio near **194/198, 244.79/249.09 and 291.82/295.52 Hz**. The gaps are **4.00, 4.30 and 3.70 Hz**. All three pairs pass together in 29/30 windows from 12:00 to 22:00, versus 30/30 in Step 5 (F21). Both practices also have an upper trio with gaps near 16.5 Hz. The two low lines do not establish a fixed ear assignment.

Two later groups near 784 ±40 and 1,174.65 ±40 Hz first become prominent around minute 13. Both groups pass together in **39, 28 and 22 of 91** windows in Steps 8, 9 and 10 respectively. At 18 dB the counts are 16, 11 and 10. Steps 1–7 have zero joint hits. This distinguishes these later arrangements from Step 5 without isolating a particular Focus level.

### Compare the carrier as well as the 40 Hz offset

Two SyncCreation Access Channel recordings provide a separate check on
what a ±40 Hz spacing can identify. These additional controls sit outside
the 26-recording comparison CSV. The 1.0 and 2.0 versions use the same
six prominent pitches near 200, 300 and 400 Hz in both ears, with different
fine tuning. Only the 2.0 sample shows the three groups below.

| Center and flank placement | 1.0 track 04, 14:00–18:00 | 2.0 track 03, 21:00–25:00 | 2.0 track 03, 16:00–27:00 | 2.0 Focus 12, 16:00–27:00 |
| --- | ---: | ---: | ---: | ---: |
| 256.87 Hz, shared | 0/12 | 7/12 | 13/33 | 22/33 |
| 323.63 Hz, opposing | 0/12 | 12/12 | 24/33 | 28/33 |
| 384.87 Hz, opposing | 0/12 | 12/12 | 25/33 | 30/33 |

For these controls, use non-overlapping 20-second Hann spectra. Select the
strongest channel-average bin within three bins of the rounded carrier
target (256.87, 323.625 or 384.875 Hz). Test both flanks exactly 800 bins
away in the channel average for shared signals or the half-difference
for opposing signals. All three bins must reach 12 dB above their local
median magnitude at offsets of 21–100 bins. An opposing-only test gives
zero hits for the first group in both longer samples. The shorter 2.0
sample is inside the longer one.

At 784 and 1,174.65 Hz neither fixed triplet passes with either flank
placement in any of the 102 complete 1.0 Access Channel windows or 96 in
2.0. This additional screen uses a fixed offset and channel combination.
Keep the Gaia measurements above separate. The [three Focus 11
variants](https://github.com/txus/farfield/pull/6) illustrate why a spacing
alone cannot identify a recording or level. In [Original Human Plus](focus11-original-human-plus.md),
the 404.98 L / 412.37 R Hz pair in Attention reverses the direction in
Sleep and Regenerate. The lower two pairs persist after closure.

### Separate the older F42 and F49 observations from Gaia

The shared 42 Hz line passes 42/42 windows in SLIV F42 from 20:00 to 34:00. In the same interval in **both** SLI Freeflow F49 and SLIV Intro F49, shared 18.433 and 49 Hz lines each pass 42/42. A shared line near 154.1 Hz passes 42/42 in Freeflow and 33/42 in Intro. A common pitch in both ears has zero interaural frequency difference.

In Gaia from 12:00 to 24:00, Step 9 has zero of 36 hits for a shared 42 Hz line and Step 10 has zero of 36 for shared 49 Hz. The 48.85 L / 49.15 R Hz pair passes 34/36 in Step 10. Step 9's 7.33 Hz trio occurs in Step 3 too, and Step 10's 10 Hz trio recurs in Step 2. Keep Step 9 labeled **F42/49** until timecoded evidence resolves the internal boundary.

### Reading the comparison CSV

The 20-second follow-up uses different windows from the 16-second transition survey. Each row gives seconds from decoded start, with the end excluded. Some intervals overlap. Each encoded source has a SHA-256 identifier. The duplicate long Free Flow contributes once.

1. Use non-overlapping 20-second periodic Hann windows at native rate, without zero padding. Bin spacing is 0.05 Hz. For each target, find the strongest magnitude within the listed half-width in bins of the nearest bin and require a local maximum.
2. In each pair, the slash separates target frequencies. LR fixes left then right, LL and RR check two lines in one ear, and XX selects the stronger ear independently for each line. A vertical bar separates pairs that must all pass simultaneously.
3. Compare each peak with the median magnitude 1–5 Hz either side of its target bin in the selected ear, using 20 log10 of the ratio. Columns `pass12` and `pass18` count windows clearing the respective dB thresholds. The control moves every target up 2.35 Hz and uses 12 dB. It tests sensitivity to nearby peaks, without estimating a false-positive probability.
4. Frequencies in the CSV are search targets. The finer Voyager estimates above come from longer windows. A miss may reflect masking, detuning or insufficient signal.

## Stereo movement across editions

The [recording register and method](stereo-movement.md) add a separate check of left-minus-right level in 40 frequency bands. The original transition times and CSV keep their original scope. These checks cover fixed passages and overlapping two-minute windows throughout 36 recordings.

- In all ten Gaia steps the paired tones exchange sides over about 30 s, while the higher background repeats every 7.5 s. This also occurs in mixed exercises, so neither rate identifies a level.
- Voyager 25 has a stable 9.87 s background. The Lifeline 25 examples are less regular. In both Lifeline 27 passages the movement recurs around 10 s and correlates strongly with itself 120 s later.
- The roughly 4 s change in Reset, Reset Freeflow and X27 Intro 34–45 is concentrated near 2.4 kHz. The whole background need not follow that cycle.
- The earlier SLIV 42 sign change is confirmed. In 30 s excerpts at 18:00, 22:30 and 31:30 the 4–8 kHz signed correlation is +0.998, −0.997 and +0.300. In both older 49 files upper-band correlation also changes sign around the middle passage, without a reliable continuous pan inside 20:00–34:00.

## Research quality and next work

1. **Stage identification:** use earlier-Focus fingerprints to identify inherited carrier families. The stage-inferred labels follow filenames, not verified timecoded narration.
2. **Mechanism identification:** harmonic trains, mono tones, signed stereo correlation, per-ear amplitudes, FM/AM sidebands, and FFT peaks require separate hypotheses. Do not model everything as binaural pairs.
3. **Held-out reconstruction:** Farfield native renders must be compared against *different* post-entry source windows, including relative phase, stereo covariance, and broadband spectrum. The present files are **analysis only** and should not be presented as full Focus-level presets yet.
4. **Remaining evidence.** Timecoded narration for Gaia Steps 6 and 9 would help align the mixed-stage passages. Keep open the mechanism of the high-frequency groups and the relation between level names and observed timings.

## Reproducible source provenance

| Focus | Source recording | Decoded duration | SHA-256 of original MP3 |
|---|---|---|---|
| F25 | LL-Intro-F25.mp3 | 45:16 | `926f6bdcbe1daa350d270a6d81f1a779749cf0b74557fd64650a8bea04844825` |
| F25 | LLV-Free-Flow-F25.mp3 | 45:09 | `ac8c318afd47eb156374b151d4bd87406414555151b748bda08068d1fa02f1f1` |
| F27 | SLI-Free-Flow-F27.mp3 | 45:38 | `2e2c60e68d4646bad5e95047b8bdb73df188f3b159c021cac551cb6e374e4480` |
| F27 | LL-Free-Flow-F27.mp3 | 45:02 | `a26f7c130a334c8441d6513cb3268c0aefe767449b6e1d24b804f669f15a7dc2` |
| F27 | LLV-Intro-F27.mp3 | 44:55 | `36ef6c8f45a973dc54f77aec2f4f4f3f1388e2884a2a85d6cd8fae8aaa3bdd75` |
| F34-35 | SLIIV-Reset-F34-F35.mp3 | 39:07 | `245a709c98989937b5ab70d9bec45206d6025e6d34c331f85e57cfcffb9976cc` |
| F34-35 | SLIIV-Reset-Freeflow-34-35.mp3 | 54:19 | `5c68e7acf3832dd97e0206f891812a358d73d91d56ba965ee8c1a6594a6ebbdc` |
| F34-35 | X27-Free-Flow-34-35.mp3 | 54:19 | `dbce8f6d83f647f4a4d792b67c64b1a6188aa5571fc020585bbe41bb908dd105` |
| F34-45 | X27-Intro-F34-45.mp3 | 39:24 | `8c714729970371eb10f954b581121f1a033afa7da73e6e8ffb74ce3e2d3ae5d0` |
| F42 | SLIV-Intro-F42-(Visit-AC-&-Sirius).mp3 | 49:20 | `f4ed622ee48a4e3ff6fc748a8c12951fdf9f89966ba60405de52ca37f8212247` |

## Supporting files

- [Original recording identities and duplicate audit](focus25-42-source-inventory.csv)
- [Acoustic entry and exit windows](focus25-42-stage-transitions.csv)
- [Original carrier families](focus25-42-carrier-families.csv)
- [Per-minute 16-second survey](focus25-42-minute-survey.csv)
- [30-second stereo checks](focus25-42-stereo-validation.csv)
- [F42 phase timeline](focus42-stereo-phase-timeline.json)
- [Cross-edition 20-second comparisons](focus25-49-source-comparison.csv)
- [Original survey CLI](../../scripts/map_focus_audio.py) for the 16-second method. Its historical family names identify search targets. They do not certify a stage or implement the separate 20-second follow-up.

### Reference links

- [Gateway Wave VII exercise order](https://hemi-sync.com/product/gateway-experience-wave-vii-voyager/)
- [Gaia practice labels](https://www.gaia.com/course/the-monroe-institute-experience)
- Farfield upstream measured Focus 21: https://github.com/txus/farfield/blob/main/presets/focus-21.yaml
- Existing best-effort Focus 23: https://github.com/txus/farfield/pull/4
- Monroe description of Focus labels: https://www.monroeinstituteuk.org/focus-levels/
- Monroe qualitative Focus 34/35 silence: https://www.monroeinstitute.org/blogs/blog/how-i-perceive-the-gathering

**Copyright/privacy:** All original stereo MP3 and FLAC sources remain private. This report contains numerical frequencies, timing and derived statistics only.
