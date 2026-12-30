# What the recordings support

27 December 2026 · 38 distinct full recordings · approximately 23 h 57 min 56 s.

The strongest separation in the ten Gaia recordings is Heart Space’s fourth pair. The biggest preset correction is in Step 8. The two results answer different questions. A close fit to one recording can coexist with substantial overlap between levels.

## Confidence by label

**Recording** rates evidence for the listed sounds in the named audio. **Specificity** rates how well those sounds distinguish the label across the comparisons. High means clear and repeated, moderate means useful but limited, low means substantial overlap or weak separation, and unrated means insufficient direct evidence. These are qualitative assessments. They do not estimate listener effects, oscillator intent, or the fidelity of a whole synthesized mix.

| Focus | Recording | Specificity | Reason |
| --- | --- | --- | --- |
| C1 / 1 | High | Low | All four Gateway introductions end with pairs near 467/483, 592/608 and 568/632 Hz. Some recur earlier. |
| 3 | Unrated | Unrated | No verified isolated interval in this collection. The earlier 4 Hz candidate near 300 Hz also occurs beyond entry. |
| 10 | High | Low | Gaia Step 1 has 0.30, 1.50 and three 4 Hz gaps in 30/30 central windows. Several practices reuse these pairs. |
| 11 | High | Low | HP040 has 167.35/171.35 Hz in 16/16 selected windows. The access-linked upper pair reverses ears in Attention relative to Sleep and Regenerate. Both SyncCreation editions have six shared tones in 12/12 matched windows each. The three 2.0 groups with ±40 Hz flanks recur in its Focus 12. |
| 12 | High | Moderate | SyncCreation 2.0’s 495 L / 505 R passes 27/33 versus 0/33 for 11. The 10 Hz trio in Gaia Step 2 recurs in Step 10. |
| 15 | High | Moderate | Wave V sustains a signed +7.30, −7.30, −7.30 Hz trio. Other editions have different pitches and channel order. |
| 18 | High | Moderate | Heart Space and HL Intro both have 9.50 Hz spacing. The rotating 365.25/374.75 Hz pair distinguishes Heart Space here. |
| 21 | High | Low | Gaia Steps 5 and 8 share a low 0.80 Hz spacing, the retuned lower trio and three 16.5 Hz gaps. Older X27 uses 16 Hz. |
| 22, 24, 26 | Unrated | Unrated | No verified isolated passages for these three labels. Historical tables are excluded from the ratings. |
| 23 | High | Low | Lifeline has upward upper pairs and a 1,600 Hz group. Voyager sustains a different, reversed set also heard in transitions. |
| 25 | High | Moderate | Both older holds strengthen 502/506 Hz and sustain 2,016 ±36 Hz. Voyager retains the four upper pairs without that complete high group. |
| 27 | High | Moderate | Offsets of ±42 Hz recur around 2,397 Hz in older releases and around 1,175 and 2,349 Hz in Gaia. Other labels share this spacing. |
| 28 | Unrated | Unrated | No verified, dedicated interval in the recordings reviewed. |
| 34 / 35 | High | Low | Step 8 shares seven pairs with Step 5. Later ±40 Hz groups distinguish those recordings. No boundary separates 34 from 35. |
| 34–45* | High | Unrated | X27 has a 2,396.67 ±42 Hz group. The filename cannot assign a signal to each number in the range. |
| 42 | High | Low | Step 9 covers both 42 and 49. Its 7.33 Hz trio also occurs in Step 3. The older SLIV has a shared 42 Hz tone. |
| 49 | High | Low | Step 10 reuses the Step 2 upper trio. Older SLI and SLIV share 18.433 and 49 Hz lines that differ from the Gaia arrangement. |

\* The range identifies one X27 file. Unlisted numbers have no separate attribution. The direct-evidence rule leaves Focus 3 and 22/24/26 unrated even where earlier summaries included indirect candidates. Step 2 spans 12/15 and Step 3 spans 10/12. Their catalog labels cannot establish the exact stage in any one window.

## Counting and controls

The prior 36-recording scans cover 4,121 non-overlapping 20-second windows. Of those, 2,568 have at least one targeted pair test in the numerical exports. The remainder contribute timeline spectra, level or stereo measurements. The count excludes nested excerpts, an unverified ten-second clip and one duplicate decoded Free Flow recording. It includes 22 other full recordings, ten Gaia practices and four Gateway introductions. The two 1.0 FLACs add 204 windows. The complete 2.0 Access Channel scan adds 63 targeted windows to the prior 33 without adding another recording. Window counts measure persistence within a mix. Adjacent windows and different releases can share material.

The two additional full files, Attention and Regenerate, bring coverage to 4,298 complete 20-second windows. The [Original Human Plus comparison](https://github.com/meramsey/farfield/blob/489744de9febe1a644a3d78cb0c8a6694a061aaa/docs/tape-analysis/focus11-original-human-plus.md) uses a separate five-second screen across those two recordings and the existing Sleep file. Its 1,073 windows overlap the longer analysis.

The newer comparisons use a Hann window, 0.05 Hz bin spacing and local prominence above nearby bins. A group passes when all required members pass together. Use the designated channels for fixed pairs and allow the stronger channel per pitch for rotating groups. Compare 12 dB with 18 dB and check shifted frequencies, adjacent stages, longer transforms and other releases. The earlier selected-window studies have their own search tolerances. Their hit rates should not be pooled into one detection probability. A line in both ears, a within-channel sideband and an interaural frequency difference are separate observations.

## Decisions by release

- **11.** Use [separate 1.0 and 2.0 Access Channel holds](https://github.com/meramsey/farfield/blob/148a0124c8ac721b6763de0f360c277b9a525368/docs/tape-analysis/focus11-synccreation.md). In the 1.0 set, spoken cues identify track 04 as Eleven and track 03 as a Focus 10 control. In 2.0, track 03 guides Eleven. At 256.87 Hz the shared ±40 Hz flanks pass in 13/33 windows in 2.0 Eleven and 22/33 in 2.0 Twelve. Testing only opposing flanks misses them. No such group passes in the 1.0 Eleven scan. Use the separate [Original Human Plus hold](https://github.com/meramsey/farfield/blob/148a0124c8ac721b6763de0f360c277b9a525368/presets/focus-11-original-human-plus.yaml) for the three ear-specific pairs.
- **18.** Prefer [Heart Space](https://github.com/meramsey/farfield/blob/b3541af0a271b4ee2aded6d4efa003e1b88f8840/docs/tape-analysis/focus18-excerpt-analysis.md) for the moving version. Its 365.25/374.75 Hz pair passes 52/91 windows at 12 dB, 40/91 at 18 dB and 0/819 in the other Gaia tracks. HL Intro uses 367.25/376.75 Hz with predominantly fixed ears. Retain both versions.
- **23.** In the [Lifeline comparison](https://github.com/txus/farfield/pull/4), the 501.925/505.925 Hz pair passes 38/42 Intro windows but only 3/42 Free Flow windows at 12 dB. Keep the two lower controls. Test the extra pair and the 1,599.775 ±16 Hz flanks separately. Voyager has four reversed pairs at 22:00–28:00.
- **25 and 27.** Keep LL for 25 and Step 7 for 27. The Voyager upper spacings resolve near 3.966 and 3.999 Hz respectively. The LL/LLV 25 high group is absent at both tested tunings in all 110 Voyager 25 windows. Step 7’s two ±42 Hz groups pass together in 44/91 windows. The model includes only the higher group. See the [cross-edition research](https://github.com/txus/farfield/pull/5).
- **34/35, 42 and 49.** Preserve Steps 8, 9 and 10 as separate references. Both triplets near 784 ±40 and 1,174.65 ±40 Hz occur together in 39, 28 and 22 of 91 windows respectively at 12 dB, versus 0/637 across Steps 1–7. Their timing and stereo phase vary. Leave them out of permanent steady layers. Step 9 is provisional for 42 until the 42/49 boundary is established.
- **34–45.** Keep the X27 model separate. At 22:00–30:00 a +2.35 Hz shifted left-ear flank control passes 22/24 windows. This weakens the inference of a unique isolated modulation mechanism.

## Stereo movement and listening checks

The [36-recording movement register](https://github.com/meramsey/farfield/blob/489744de9febe1a644a3d78cb0c8a6694a061aaa/docs/tape-analysis/stereo-movement.md) separates the balance of individual tones from the changing background, shared loudness and signed stereo correlation. In all ten Gaia steps, 30 s exchanges of the reference pitches coexist with a 7.5 s background cycle. The two balance curves of each reference pair are 177.8–180.0° apart. This includes the mixed Step 2, Step 3, Step 6 and Step 9 recordings.

A single movement model would erase differences between editions. The older 21 recordings separate into a roughly 13.19 s GV background and roughly 9.8 s in X27. A narrow 4 s change near 2.4 kHz in older 34/35 material does not imply a whole-mix pan. The two older 49 passages have changes in stereo correlation without a reliable repeated exchange through the middle. [SyncCreation](https://github.com/meramsey/farfield/blob/148a0124c8ac721b6763de0f360c277b9a525368/docs/tape-analysis/focus11-synccreation.md) 1.0 and 2.0 use different moving spectral patterns.

These observations refine the listening criteria. Existing checks of frequency, tone level and phase placement alone do not validate the motion of a synthesized background. The new Original Human Plus hold approximates one moving band. Existing presets and playback defaults are unchanged.

## Step 8 tuning and render check

In the central ten minutes, the shifted lower trio passes 29/30 windows in Step 8 and 30/30 in Step 5. The three signed gaps are approximately +4.00, +4.30 and +3.70 Hz. The earlier ±0.18 Hz search also admitted neighboring preparation pitches. The [stage estimator](../../scripts/fit_gaia_mss_stages.py) now uses ±0.075 Hz for Step 8. Its [20-second stereo peak estimates](gaia-source-stage-fit.json) use the strongest pair as reference.

The following independent **level calculation** integrates both ears in ±0.13 Hz bands around each member of each pair, using 60-second periodic Hann windows after polyphase resampling from 48 to 6 kHz. Sum both members’ powers, normalize each window to the pair near 194/198 Hz and take the median in dB. The source columns use four consecutive minutes each. Compare seconds 10–70 of 80-second native renders with seeds 90210, 90211 and 90212. Both presets were measured at the same seven target bands.

| Members (Hz) | 14–18 min fit | 18–22 min check | Earlier | Revised | Abs. error |
| --- | --- | --- | --- | --- | --- |
| 48.5998 / 49.3992 | 2.792 | 2.862 | -16.821 | 2.649 | 0.213 |
| 193.9976 / 197.9982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 244.7903 / 249.0927 | -2.252 | -2.165 | -12.238 | -2.277 | 0.112 |
| 291.8160 / 295.5156 | -4.898 | -4.767 | -16.757 | -4.811 | 0.044 |
| 579.0818 / 595.5797 | -15.750 | -15.554 | -16.522 | -15.777 | 0.223 |
| 775.7445 / 792.2450 | -17.689 | -17.545 | -18.211 | -17.800 | 0.255 |
| 979.5153 / 996.0215 | -17.633 | -17.545 | -18.335 | -17.666 | 0.121 |

The largest absolute discrepancy in the median relative levels drops from 19.683 dB to 0.255 dB. The check covers different minutes of the **same** production. The broader survey and peak fit include some of those minutes. This is a check of gain calibration, not a blind test on a new recording. The reference row is zero by definition.

Both low members occur in both channels. Median left-minus-right levels in the check are +1.40 and −1.29 dB, versus +1.43 and −1.22 dB in the revised renders. Phases from the summed left times conjugated right cross-spectrum are +26.2° and −25.0°, versus +26.9° and −23.2°. In the [preset](../../presets/focus-34-35.yaml) each copy is −1.38 dB from its direct member. The low copy is −26.25° and the high copy is −23.35° relative to its own direct channel. Omitting `high_ear_crossfeed_phase_deg` keeps the prior mirrored phase behavior.

The six advanced presets remain best-effort steady sections. A measured tone balance does not establish matching ambience, time-varying stereo texture, entry and return timing, subjective sound or an effect on a listener. Keep source editions separate until their differences can be tested.
