# Original Human Plus · Focus 11

The best cue-linked marker in these three Function recordings is the upper
ear-specific pair. It appears around the spoken Eleven and falls below the
test threshold during closure. The two lower pairs continue well beyond it.
**HP001 Attention reverses all three channel assignments** relative to the
other two copies. Whether that happened in production or a later transfer
is unknown. Use the decoded channels as supplied.

## Find the right passage

Times below are approximate listening marks from the audio. The first and
last detections are **centers** of five-second windows advanced one second
at a time. Speech can hide a line. These are bounds on detection, not exact
synthesizer switch times.

| Function | Eleven | First passing center | Close instruction | First Ten | Last passing center | Closed |
| --- | --- | --- | --- | --- | --- | --- |
| HP001 Attention | 06:57 | 06:58.5 | 12:10 | 12:15 | 12:21.5 | 12:43–45 |
| Regenerate, cassette transfer | 06:48 | 06:49.5 | 11:58 | 12:03 | 12:08.5 | 12:30–32 |
| HP040 Sleep | 06:56 | 06:56.5 | 12:09 | 12:14 | 12:20.5 | 12:42–44 |

In Attention, the opening instruction begins near 06:50. The accompanying
cue sheet places Eleven at 06:51.88 and folds the close instruction into
a line starting at 11:58.64. Its timestamps do not track this FLAC closely
enough to set the spectral boundaries. The earlier five late samples at
17:00–25:00 all follow closure. They cannot characterize the access interval.

## Recorded frequencies

Each cell is **left / right, Hz**, at the pitch of the supplied file.
Columns use independent medians over passes for that pair. Counts use
non-overlapping five-second windows. The comparison spans include part
of closure. The stricter column only raises the prominence threshold.

| Recording and comparison span | Low | Middle | Upper | Upper at 12 dB | At 18 dB | Outside at 12 dB |
| --- | --- | --- | --- | --- | --- | --- |
| Attention 06:55–12:25 | 106.76 / 108.31 | 171.36 / 167.36 | 404.98 / 412.37 | 56/66 | 36/66 | 0/293 |
| Regenerate 06:50–12:10 | 109.91 / 108.33 | 169.70 / 173.76 | 418.14 / 410.63 | 41/64 | 36/64 | 0/290 |
| Sleep 06:55–12:25 | 108.29 / 106.73 | 167.34 / 171.34 | 412.33 / 404.94 | 48/66 | 30/66 | 0/294 |

A second breakdown follows the spoken instructions in **Attention**.
The upper pair passes in 0/83 windows before 06:55, 54/63 from 06:55 to
12:10, 2/7 from 12:10 to 12:45 and 0/206 thereafter. The final two
non-overlapping passes are 12:10–12:15 and 12:15–12:20. At 17:00–25:00,
the low and middle pairs each pass in 96/96 windows at 106.63/108.19 and
171.36/167.35 Hz. The upper pair passes in 0/96. Regenerate at 17:00–26:00
and Sleep at 17:20–26:20 each retain both lower pairs in 108/108 windows,
with 0/108 upper passes. The release-specific upper pair does not identify
a universal Focus level.

Confidence is **high** for the repeated channel assignments in these
copies, **moderate** for generalizing this cue association to other
Original Human Plus releases and **low** for uniqueness across programs.
These intervals reflect cue and spectrum inspection. The late controls and
outside counts overlap. They are descriptive checks, not independent trials.

## How the checks work

[Window counts and medians](focus11-human-plus-checks.csv) include both
ear orders, failed tests and earlier and later controls. Times run from the
start of each decoded file. Resample both channels to 6 kHz with a polyphase
Kaiser filter (beta 10). Use a periodic Hann window, 0.2 Hz bins and a
three-bin log-magnitude parabola limited to half a bin. For each ear choose
the strongest bin in the search band. Both must be local maxima at least
12 dB over the median 2–7 Hz away and 6 dB above the opposite ear at the
same bin. Repeat with the bands swapped and the gap sign reversed.

| Search | Left Hz | Right Hz | Required right minus left, Hz |
| --- | --- | --- | --- |
| Low | 106–113 | 104–111.5 | −1.59 ± 0.18 |
| Middle | 165–173.5 | 169–177.5 | +4.08 ± 0.28 |
| Upper | 400–422 | 397–417 | −7.50 ± 0.25 |

No upper detections passed in the opposite assignment for any file. The
broad ranges accommodate pitch drift. These are targeted searches and do
not rule out other components. Counting only the expected Regenerate
orientation would have missed every Attention hit.

**SyncCreation control.** In Attention at 07:00–11:00, the shared
396.25/403.75 Hz test and the full six-tone test adding 198, 202, 298
and 302 Hz both pass in 0/48 five-second windows. Require local peaks
in both ears within three bins of each target and 12 dB prominence.
For ±40 Hz flanks around 256.87, 323.63 and 384.87 Hz, use 20-second
Hann windows, center in the channel mean and both flanks in either
the mean or half-difference. At ±0.25 Hz search tolerance and 12 dB
over bins 1–4 Hz away, each complete triplet passes in 0/12 windows
in both arrangements. This control is limited to these fixed groups.
Keep Original Human Plus separate from SyncCreation 1.0 and 2.0.

## Motion and pitch

Attention has a 12.08 s change of background balance at 07:00–12:10.
A first-half six-harmonic fit predicts the second half at r = 0.74.
Measure left-minus-right band levels in 32 eighth-octave bands from
500 Hz to 8 kHz, using 0.5 s Hann windows and 0.25 s steps. Clip each
band to its 2nd–98th percentiles and center within each half. Choose a
Sleep offset in the first half for the strongest inverse match within
±6 s at quarter-second steps. Keep it fixed for the second half.

| Attention interval | Sleep time minus Attention time | Second-half balance correlation |
| --- | --- | --- |
| 07:00–12:10 | −1.25 s | −0.687 |
| 17:00–25:00 | +3.25 s | −0.987 |

The late background is especially similar with channels reversed. This
measures balance changes, not sample identity. The 11.90 s movement in
Regenerate at 07:00–11:50 corresponds to 12.07 s on the Sleep pitch
scale. A separate pitch-aligned comparison to Sleep yields positive
second-half r = 0.74. The movement continues beyond access.

For a steady reference use the quietest well-supported Regenerate span,
09:35–11:25. All three pairs pass together in 22/22 windows. Divide each
frequency by the local middle-pair midpoint divided by 169.35 Hz, using
valid one-second-step anchors (gap 4.06 ± 0.21 Hz), three-anchor median
smoothing and linear interpolation. Compare independent channel medians.
This normalizes the pitch for audition without claiming a calibrated
cassette speed or a recovered studio tuning.

| Pair | Regenerate, recorded L/R Hz | Aligned L/R Hz | Group dB | L/R offsets, dB |
| --- | --- | --- | --- | --- |
| Low | 109.89 / 108.31 | 108.33 / 106.76 | 0.00 | +0.96 / −0.96 |
| Middle | 169.76 / 173.82 | 167.36 / 171.36 | −0.56 | +2.46 / −2.46 |
| Upper | 418.42 / 410.91 | 412.39 / 405.00 | −0.71 | +0.74 / −0.74 |

Group values use the mean of the two median ear levels in dB relative
to the low pair. Offsets retain the measured asymmetry. For the Attention
orientation exchange the complete left and right outputs. A fixed hold
omits the changing pitch, spoken transitions, weak shared lines and return.

## Playing the approximation

[Original Human Plus](../../presets/focus-11-original-human-plus.yaml)
is a separate four-minute, adjustable hold. The two SyncCreation profiles
and the previous two-pair Sleep approximation retain their names and settings.
The three steady pairs use the Regenerate/Sleep channel order. Swap the
stereo output for an Attention-style audition. This does not recover
Attention's exact levels.

The background uses independent shaped noise plus one moving 180–395 Hz
band. In half-second Hann windows at quarter-second steps, the fitted
left-minus-right amplitude in this band was 4.57 dB at 11.90 s in the
quiet transfer passage. In a 60-second render with seed 90210, excluding
two seconds at either edge, the corresponding amplitude was 4.03 dB at
12.07 s. The 17 dB parameter acts on the texture alone, before mixing
with the stationary layer. Other measured bands also move in the source,
including higher frequencies. The synthesized phase, depth and noise
spectrum are approximate. No whole-mix rotation is applied.

Run `python -m pytest -q tests/test_focus11_original_human_plus.py`
for the synthetic pitch, ear dominance, duration and motion checks.

## Encoded source fingerprints (SHA-256)

- HP01 `f4a92eae4ac5b01f8144cb06f61503227f83900af84164ba0ee24f61dbf68837`
- HPR `e7d022ed2ef6573249979d4fed2dd6401ff234760289285fa35d13a8f95be726`
- HP11 `d56729aa014314c5e132bf628cb9e7b9fbf3cf2b15d923244c0c8eccf732d641`
