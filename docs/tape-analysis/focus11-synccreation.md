# Focus 11 in two SyncCreation editions

Use [1.0](../../presets/focus-11-synccreation-1-0.yaml) and
[2.0](../../presets/focus-11-synccreation-2-0.yaml) for separate four-minute
Access Channel holds. The original three Focus 11 presets retain their
names and settings. [Original Human Plus](https://github.com/meramsey/farfield/blob/489744de9febe1a644a3d78cb0c8a6694a061aaa/docs/tape-analysis/focus11-original-human-plus.md) adds a
separate three-pair hold. All six are best-effort reconstructions. Confidence
is **high** that the two measured passages contain the six common tones
and **low** that the pattern uniquely identifies Focus 11 across series.

## Choosing the passage

The edition names come from the supplied sets. Spoken cues identify the
exercises in these particular copies. The 1.0 identifiers conflict with
the file titles. Other copies may be ordered differently.

| Recording | Listening landmarks | Comparison |
| --- | --- | --- |
| 1.0 FLAC, track 03 titled Focus 11 | Focus 10 at 08:08 and 10:44, followed by free exploration | Focus 10 control, 14:00–18:00 |
| 1.0 FLAC, track 04 titled Focus 12 | Access Channel at 10:14, Eleven at 11:26, closing starts at 19:00, Ten at 19:08 | 14:00–18:00 |
| 2.0 MP3, track 03 | Eleven at 15:45, closing starts at 26:01, return to Ten near 27:00 | 21:00–25:00 |
| 2.0 MP3, track 04 | Expanded Awareness | Focus 12 control, 16:00–27:00 |

The two 1.0 files add two recordings to the [inventory](https://github.com/meramsey/farfield/blob/1caa1406435f48302b9c5552a256178a9da9c79b/docs/tape-analysis/focus-evidence-summary.md).
The 2.0 files were already present. The earlier 16:00–27:00 interval for
2.0 Eleven includes part of the return. It is retained for comparison
with Twelve. The shorter sample is a subset of that interval.

## Shared peaks and tuning

Pitches in Hz come from the channel average over the four-minute samples.
Each listed pitch occurs in both ears. For example, a gap near 7.5 Hz
between two tones in each channel does not establish an interaural beat.
Digits help distinguish nearby peaks within the files. They carry no
claim of calibrated absolute precision.

| Region | 1.0 | 2.0 |
| --- | --- | --- |
| 50 | 49.7496, 49.9997, 50.4996 | 49.6633, 49.7975, 49.9316, 50.0659, 50.2002, 50.3344, 50.4686, 50.6027, 50.7370 |
| 100 | 99.2492, 100.7491 | 99.1923, 99.3265, 100.6688, 100.8029 |
| 200 | 197.9985, 201.9985 | 197.9817, 202.0087 |
| 259 | 256.9981, 260.9981 | 256.9065 (tentative), 257.0409, 260.9334, 261.0676 |
| 300 | 297.9978, 301.9978 | 297.9795, 302.0062 |
| 400 | 396.2472, 403.7471 | 396.2321, 403.7487 |

All 13 shared 1.0 lines recur in each one-minute spectrum. In 2.0 the
256.9065 Hz candidate separates from the 256.8698 Hz carrier in both
two-minute halves but fails all four one-minute local-maximum checks.
The 2.0 hold uses the remaining 22 shared lines plus three modulated
carriers. Treat the fine structure with care. A 7.4501 s delay gives
normalized correlation −0.027 in 1.0 and +0.850 in 2.0 for the 22–440 Hz
channel average. Repetition can produce the observed 0.1342 Hz spacing
without a separate source for each pitch.

## Common six-tone check

Search 198, 202, 298, 302, 396.25 and 403.75 Hz in both ears. Require all
twelve channel measurements in the same window. Counts below use 12 dB.
The two four-minute samples also pass 12/12 at 18 dB and 12/12 with the
narrower one-bin search at 12 dB. Offsetting all targets together by
+2.35 or −2.35 Hz gives zero hits. The wider intervals include the samples.

| Source | Before | Sample | Wider interval | After |
| --- | --- | --- | --- | --- |
| 1.0 | 09:00–11:00, 0/6 | 12/12 | 12:00–19:00, 20/21 | 20:00–22:00, 0/6 |
| 2.0 | 11:00–13:00, 0/6 | 12/12 | 16:00–26:00, 22/30 | 27:40–29:40, 0/6 |

The six-tone check also gives 0/102 on the 1.0 Focus 10 recording and
0/33 in the 2.0 Focus 12 control. The two fixed 175 L / 179 R and
262 L / 266 R Hz pairs together pass 12/12 in the Focus 10 sample at
18 dB and 0/12 in each Eleven sample at 12 dB. The [Voyager comparison](https://github.com/txus/farfield/pull/4)
illustrates why the channel assignments must be tested independently.

## The three 40 Hz groups

Each triplet requires the center and both sidebands at 12 dB in the
same window. All three pass in each of four one-minute checks in 2.0.
None pass in any of the 102 complete windows of 1.0 Access Channel.

| Lower, center, upper (Hz) | Flank placement | 1.0 sample | 2.0 sample | 2.0 Eleven, 16:00–27:00 | 2.0 Twelve, 16:00–27:00 |
| --- | --- | ---: | ---: | ---: | ---: |
| 216.87, 256.87, 296.87 | Shared | 0/12 | 7/12 | 13/33 | 22/33 |
| 283.63, 323.63, 363.63 | Opposing | 0/12 | 12/12 | 24/33 | 28/33 |
| 344.87, 384.87, 424.87 | Opposing | 0/12 | 12/12 | 25/33 | 30/33 |

Testing only for opposite-polarity sidebands at 256.87 Hz misses the
shared flanks in both longer intervals. The shared test gives zero at
18 dB in those two intervals. The two opposing groups occur together
in 4/6 before and 4/6 after Eleven in 2.0. None of these offsets is a
unique identifier. The [advanced carrier comparison](https://github.com/txus/farfield/pull/5)
checks higher centers separately.

## Repeating the measurements

1. Decode stereo at the native 44.1 kHz. Take complete non-overlapping
   20-second periodic Hann windows. Bin spacing is 0.05 Hz. For fixed
   tones take the strongest bin within two bins of the rounded target
   and require a local maximum. Measure 20 log10 of its magnitude over
   the median magnitude 20–100 bins to either side of the target.
2. For triplets use the strongest channel-average bin within three bins
   of the rounded 256.87, 323.625 or 384.875 Hz target. Test both flanks
   exactly 800 bins away. Use the half-sum for shared flanks and the
   half-difference for opposing flanks. Compare each bin to the median
   magnitude at offsets of 21–100 bins on either side.
3. For close peaks, low-pass and reduce by ten using a polyphase filter
   with Kaiser beta 9. Fit three bins around a local maximum in log
   magnitude from a four-minute Hann spectrum. Check the halves and
   individual minutes. A short-window hit may match a nearby pitch.
   [Selected counts](focus11-synccreation-checks.csv) retain the failed
   and shifted tests. Blank narrower checks are inapplicable to triplets.

## What moves in the source audio

| Edition | Background evidence | Continuity |
| --- | --- | --- |
| 1.0, track 04 | Several spectral dips move together near 9.83 s from 16:40. The right pattern leads the left by about 1.9 s there. | Moderate. Across 14:00–18:00 the balance repeats at a 9.75 s lag (r = 0.83), but a single fit loses phase across halves (r = 0.185). |
| 2.0, track 03 | A pronounced dip travels through roughly 1.1–9.7 kHz and back in 12.50 s. The right pattern follows by about 1.56 s. | High. Across 21:00–25:00 the second half tracks the first-half model (r = 0.942). Expanded Awareness 2.0 also carries a 12.50 s cycle (r = 0.773). |

The offsets describe the timing of changes in spectral color. They do not specify a delay for an entire audio channel. The detailed offsets come from short passage fits. The longer test uses left-minus-right level in 40 bands between 500 Hz and 16 kHz, 0.5 s Hann frames every 0.25 s and a fixed six-harmonic prediction across halves. Lag r compares the data with a delayed copy. Both correlations describe the recordings.

The recordings support two distinct variants. The sideband spacings and the much slower background cycles are different quantities. Matching the pitches and average noise level alone can still leave a static-sounding result. Neither steady example should be treated as a recreation of those moving dips.

## What the renders approximate

The 1.0 hold uses thirteen common tones. The 2.0 hold uses shared FM near
256.87 Hz and opposing closed SAM paths near 323.63 and 384.87 Hz. The
modulation indices 0.46551, 0.57845 and 0.70210 come from matching the
first sideband to carrier amplitude ratio with J1/J0. Carrier levels
compensate for J0 attenuation. These choices approximate the observed
phase and relative levels. They can also generate weaker higher orders.
The original generator, exact loop, fades and complete texture are unknown.

At seed 90210 both four-minute renders had 10,584,000 stereo frames with
finite peaks at −16 dBFS. The six common tones passed 12/12 at 18 dB in
each render. Each ±40 Hz group passed 0/12 in 1.0 and 12/12 in 2.0 at
12 dB. The steady 2.0 model therefore sustains the 256.87 Hz group that
passed in only 7/12 source windows. The simplified stereo beds approximate
low-band balance. The 1.0 spectrum above 1 kHz and the 2.0 recurrence
remain imperfect. The render check uses the same recordings as calibration.

Run the [synthetic regression tests](../../tests/test_focus11_synccreation.py)
with `python -m pytest -q tests/test_focus11_synccreation.py`. These checks
need no private recordings. The measurements describe recorded sound only.
