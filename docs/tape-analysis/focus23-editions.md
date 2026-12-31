# Focus 23 across Lifeline and Gateway Wave VII

> **30 December update.** See the [longer right-channel check](focus23-right-carrier.md) and [held-out bass and upper-band trial](focus23-calibration-trial.md) before interpreting the original screening counts and levels.

**25 December 2026.** Confidence is high that these patterns occur in the
named recordings. Confidence is low that any one of them identifies Focus 23
across releases. The listening experiments below used the original two-group
holds. See the [listening guide](focus23-testing-guide.md) for the
current best-effort presets. No source audio is included.

## Lifeline

The [listener's entry markers](focus23-narration-aligned-report.md) are
18:55 in Intro and 16:40 in Free Flow. The 198 L / 202 R Hz pair fades, but
[higher pairs](focus23-cross-level-carrier-grid.md) with similar spacing
remain. The low pair near 49.75 L / 50.50 R precedes the spoken entry in
both files. It passes all 18 windows of 04:00–10:00 in each file.

Counts below require both specified peaks in the same 20-second interval.
Each column covers 42 windows from 20:00 to 34:00. The two numbers give
counts at 12 dB and 18 dB above the local background, respectively.

| Search targets in Hz, left / right | LL Intro | LL Free Flow |
| --- | ---: | ---: |
| 49.75 / 50.50 | 42 / 42 | 10 / 1 |
| 199.22 / 200.72 | 0 / 0 | 0 / 0 |
| 501.95 / 505.95 | 38 / 15 | 3 / 0 |
| 597.95 / 601.95 | 42 / 40 | 23 / 10 |
| 752.95 / 756.95 | 42 / 40 | 29 / 21 |
| 897.95 / 901.95 | 42 / 41 | 26 / 23 |

- The possible 200.72 Hz partner fails this short-window paired test in
  both files. The [120-second check](focus23-right-carrier.md) resolves
  the right line in 7/7 Intro windows and 0/7 Free Flow windows.
  Only Intro retains that right tone by default.
- In Intro, three 120-second Hann checks starting at 22:00, 26:00 and
  30:00 locate **501.925 L / 505.925 R**. An 80-second Blackman–Harris
  check at 24:00 confirms both. This pair fails every early window in both
  recordings. Both older Focus 25 examples pass it in all 42 later windows
  even at 18 dB. Its presence alone cannot distinguish the two levels.
- The Free Flow left peak near 502 Hz passes in all 42 windows, while its
  right partner passes in three. Its higher pairs are also less consistent.
  Preserve these differences when comparing the two recordings.

## A high group in both Lifeline recordings

In Intro the 1,599.775 Hz carrier appears in both ears throughout the
comparison. Peaks 16 Hz either side pass together in 42 left and 41 right
windows at 12 dB. In Free Flow the corresponding center is near 1,599.975
Hz. Its two flanks pass together in 42 left and 26 right windows. These
counts are per ear and concern the flanks only.

In Intro the sum of the two flank phases minus twice the center phase was
within 2° of zero in both ears in all three 120-second checks. This supports
a coordinated group but leaves the production mechanism unresolved. The
flanks have unequal levels. At 22:00–24:00 the lower and upper levels were
about 6.4 and 9.1 dB below the carrier, respectively.

The [archived trials](focus23-missing-layers-followup.md#reproduce-the-archived-comparisons)
preserve the earlier `tones` control. One adds only the 501.925 / 505.925 Hz
pair, using median 20-second peak levels of −64.15 / −65.12 dBFS as
listening targets. Bin alignment limits absolute level accuracy. The other
adds only the two flanks with the above relative gains and zero phase
closure, using each ear's generated carrier phase. None of these observations
resolves the [background mismatch](focus23-independent-filter-crosscheck.md).

## Gateway Wave VII, Voyager

A separate 44.1 kHz, 16-bit stereo FLAC of
[Intro to Focus 23, track 2](https://hemi-sync.com/product/gateway-experience-wave-vii-voyager/)
has SHA-256 `d374339dfbfec811905b68f2abc1960709c8dd6c2fcfb89a5b7689b40b71909a`.
Its acoustic timestamps do not inherit Lifeline's spoken markers.

| Left / right Hz | Right minus left, Hz | 12 dB hits | 18 dB hits |
| --- | ---: | ---: | ---: |
| 202.00 / 198.00 | −4.00 | 18 | 18 |
| 247.96 / 251.96 | +4.00 | 17 | 3 |
| 261.00 / 257.00 | −4.00 | 18 | 18 |
| 302.00 / 298.00 | −4.00 | 18 | 18 |
| 403.75 / 396.25 | −7.50 | 18 | 18 |

The 18 windows cover 22:00–28:00. All four negative-gap pairs recur
together from 20:00 to 31:00 at 12 dB. They also occur briefly in the
Voyager introductions to 25 and 27. The low pair near 49.18 L / 48.81 R
spans 351 of 358 complete windows across these three Voyager tracks.
It is a poor separator. Peaks near 1,583.91, 1,599.93 and 1,615.60 Hz
coexist in both channels from 17:20 to 31:20. Those strongest peaks are
unequally spaced. Keep the Lifeline and Voyager high groups separate.

## The same pitches can occur in both ears

The four Voyager negative-gap tests also pass on SyncCreation Access
Channel. This matters when deciding whether a match establishes ear
assignment. The Eleven cue identifies 1.0 track 04 (11:26, despite a
Focus 12 title) and 2.0 track 03 (15:45).

| Twelve 20-second windows | Voyager L/R | Reversed R/L | All eight tones in both ears |
| --- | ---: | ---: | ---: |
| 1.0, 14:00–18:00 | 12 / 12 | 12 / 12 | 12 / 12 |
| 2.0, 21:00–25:00 | 9 / 6 | 10 / 10 | 9 / 6 |

Each cell gives the number of joint detections at **12 dB / 18 dB**.
Require all four pairs listed above except 247.96/251.96. The 1.0
spectrum contains strong shared lines near 257 and 261 Hz. The 2.0
recording has several close lines there. Removing that pair leaves six
tones in both ears in 12/12 windows per edition at 18 dB. The six-tone
test gives 0/102 across the 1.0 Free Flow 10 control and 0/33 at
16:00–27:00 of 2.0 Expanded Awareness.

A positive L/R test alone cannot establish dominance or a binaural
arrangement. Compare channel levels and phase before assigning a
direction. The [three Focus 11 variants](https://github.com/txus/farfield/pull/6)
illustrate the distinction. The two SyncCreation editions share pitches
between ears. In Original Human Plus, HP001 Attention has a 404.98 L /
412.37 R Hz pair near Eleven and reverses all three pairs relative to
Sleep and Regenerate. These comparisons leave Lifeline and Voyager tunings
unchanged.

## Movement inside the backgrounds

In 20:00–34:00, the Lifeline Free Flow and Intro sources each show a roughly 10 s change in frequency-dependent balance. Predictions across halves give r = 0.752 and 0.775 respectively. In the upper bands the measured pattern matches itself 120 s later with r = 0.988 and 0.973. Short fits near 9.84 s and a similar two-minute pattern can coexist. This does not prove a specific loop edit.

Voyager, 20:00–31:00, has a 9.87 s change (held-out r = 0.857). Similar motion in Voyager 25 weakens its value as a level identifier. Changes in shared loudness around 35 s do not establish a second rotating group. During the 39:40–41:00 return, 434 of 474 tone-frame tests favor the indexed ear, 40 are inconclusive and none qualify in reverse.

Confidence is high for recurring band movement in all three primary passages. This is distinct from which ear contains a particular pitch. Keep the tone tests and the changing background as separate listening checks. The current presets approximate the movement with periodic changes in band levels.

For the background check, sum power per ear in 40 eighth-octave bands from 500 Hz to 16 kHz, using 0.5 s Hann frames every 0.25 s. Fit a period and six harmonics to the first half of the left-minus-right dB series. Test the prediction against the second half without changing phase. Lag r instead compares the observed pattern with its delayed self. Upper-band lag checks use 2,828–8,000 Hz. Both are centered correlations within a recording.

## Rechecking the numbers

Use the native stereo decode, a periodic Hann window, no overlap or zero
padding and 0.05 Hz FFT bins. In the designated channel search the nearest
target bin and two bins on either side. Require a local maximum. Compute
20 log10 of its magnitude divided by the median magnitude 1–5 Hz either
side of the target. For Voyager's 247.96 / 251.96 pair use nominal search
targets 248 / 252. The Voyager pitches above are rounded medians from
80-second Blackman–Harris spectra at 22:00, 24:00 and 26:00, with
three-bin quadratic interpolation of log magnitude. Neither those checks
nor the revisited Lifeline windows are new independent validation data.
