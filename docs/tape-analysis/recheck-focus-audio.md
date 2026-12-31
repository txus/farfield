# Rechecking the 20 s comparison and stereo movement

From the repository root, use a local, untrimmed stereo recording. Choose its ID
in the [recording register](stereo-movement.md#recording-register). For example,
these commands check Lifeline Intro 23 and Gaia Step 4 independently.

```sh
uv run python scripts/recheck_focus_audio.py LI23 "/path/to/LL-Intro-F23.mp3" > LI23.json
uv run python scripts/recheck_focus_audio.py G4 "/path/to/The Heart Space Guided Meditation.flac" > G4.json
uv run pytest -q tests/test_recheck_focus_audio.py
```

The [script](../../scripts/recheck_focus_audio.py) uses the project's NumPy,
SciPy and SoundFile dependencies. It checks the encoded SHA-256 against the
[36-source inventory](recheck-sources.csv), preserves the native stereo channels
and uses the shorter of the decoded and listed durations. Append
`--allow-other-copy` before redirection to try another encoding. A hash mismatch
then reports `same_source: false`. Check alignment and window totals before
comparing. Decoder delay, edits and rounding can affect marginal detections.
The JSON contains measurements only.

| JSON key | Inputs and expected output |
|---|---|
| `comparison` | The [113 rows for 26 files](focus25-49-source-comparison.csv) supply intervals, channels, targets and widths. Match by SHA-256. The script resets and recomputes the four count columns. Other IDs yield an empty list. |
| `movement` | [36 passage fits](stereo-movement-fits.csv) supply only ID and times. Compare candidate, fit, held-out correlation, strongest band, level spans and all 22 lag scores. |
| `pair` | [Ten Gaia checks](stereo-movement-pairs.csv) supply ID and pitches. Compare the 30 s phase separation and three correlations. Other IDs yield null. |
| `local`, `signed` | 120 s fits every 60 s and 30 s signed correlations in ascending octaves from 500 Hz to 16 kHz. The complete survey has 1,326 fits and 2,736 signed checks. |

The [20 s rules](focus25-42-source-map.md#reading-the-comparison-csv) apply
to complete, disjoint windows from decoded zero. Use both inclusive sidebands
20–100 bins from the target. Each group must pass together in one window.
The shifted control moves every target up 47 bins. The separate [SyncCreation
controls](focus25-42-source-map.md#compare-the-carrier-as-well-as-the-40-hz-offset)
use a different channel combination. The original 16 s survey still uses
[map_focus_audio.py](../../scripts/map_focus_audio.py).

For the [stereo method](stereo-movement.md#measurement), use only complete
0.5 s frames within each passage. Split after half the frame count rounded
down. Search the training half on a zero-padded FFT grid
(`next_fast_len(10 * n)` for `n` training frames), then refine in frequency.
Local checks require another 0.25 s of coverage at the end. A fitted period
alone can be misleading. For instance, HL18 has a strong 9.75 s lag match
but held-out r of −0.159 across its full passage.

## Verification

This is a reconstruction from the recorded settings and measurements. The
historical 20 s work used FFmpeg float32 decoding. The exact shell history
for the later surveys was unavailable. All 113 sets of counts agree with
the retained exports, 52 from interval summaries and 61 by intersecting
per-window flags. Fresh decodes of LI23, LF23, G4 and HL18 matched all
applicable comparison rows, four primary fits and the G4 pair at published
precision. Across 155 local checks, two G4 periods differed by 0.0001 s.
For a quick check, LI23's 501.95/505.95 Hz pair gives 38/42 at 12 dB,
15/42 at 18 dB and 0/42 shifted. G4 gives 7.5001 s, held-out r of 0.857
and 179.8° pair separation.
