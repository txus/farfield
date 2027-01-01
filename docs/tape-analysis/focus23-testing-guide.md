# Listening to the two Lifeline Focus 23 holds

Both presets are **best-effort, unverified** ten-minute holds. The listener
preferred the revised mix for both editions after the earlier two-group
renders sounded mostly like static. The revised layers now render directly
in Farfield. The holds omit narration, entry and return.

| Preset | Entry in source | Check in the 60 s render | What to listen for |
| --- | --- | --- | --- |
| `focus-23-ll-intro` | 18:55 | 0:30–0:50 | Changing notes near 294, 735 and 1175 Hz above a low stereo pair |
| `focus-23-ll-free-flow` | 16:40 | 0:10–0:30 | Notes near 277 and 440 Hz above left-channel anchors and a moving stereo background |

## Make the comparisons

From a checkout of the PR, run the tests and the same script used in CI.

```sh
uv run python -m pytest -q tests/test_focus23*.py tests/test_spectral_noise.py tests/test_tonal_swells.py
uv run bash scripts/render_focus23_examples.sh
uv run python -m scripts.audition_focus23_right
```

The preview script writes six 44.1 kHz stereo WAVs, JSON settings, descriptions
and checksums under `.farfield-work/focus23-preview/`. With FFmpeg installed it
also produces six 320 kbps MP3s. Use the WAVs for measurements. Start with
the unsuffixed `-60s.wav`, then switch to `-no-swells` and `-less-noise` at
the same position. Compare at matched loudness. The second version mutes
the changing notes and the third lowers the noise bed by 6 dB.

For example, to soften the swells in Intro or mute them in Free Flow, run

```sh
uv run farfield render presets/focus-23-ll-intro.yaml --duration 1:00 --fade 2 --seed 90210 --swells-db -6 -o soft.wav
uv run farfield render presets/focus-23-ll-free-flow.yaml --duration 1:00 --fade 2 --seed 90210 --no-swells -o steady.wav
```

| Setting on `render`, `describe` or `plot` | Effect before final peak normalization |
| --- | --- |
| No override | Use the preset. Both enable the swells at 0 dB. |
| `--no-swells` or `--swells` | Mute or enable the configured layer. |
| `--swells-db -6` | Enable and set the swell gain to −6 dB. Incompatible with `--no-swells`. |
| `--bed-trim-db -6` | Subtract 6 dB from the noise alone. Can be combined with either swell mode. |

Both gain controls accept −120 to +24 dB. For persistent changes edit
`tonal_swells.enabled`, `tonal_swells.level_db` or `bed.level_db` in the segment.
Each swell's `window_s` specifies start, end of attack, beginning of release
and end. Windows can cross the 60 s boundary. The raised-cosine ramps and
the oscillator phase continue across that join. Each tone specifies frequency,
left and right peak levels and relative phase. Absolute phases use an independent
seed so disabling swells preserves the underlying synthesis. Peak normalization
can change the final gain of the complete mix.

## What differs between editions

* **Intro** retains 49.7431 L / 50.4928 R and 199.2222 L / 200.7220 R.
  The right member of the second pair passed seven of seven disjoint two-minute
  checks. Its median right-minus-left peak difference was −2.93 dB.
  A continuous −3.5 dB setting is a listening approximation. The duty cycle
  and isolated gain remain uncertain. Four upper pairs are separated by 4 Hz.
* **Free Flow** retains the left members alone, including 49.7491 and
  199.2465 Hz. The corresponding right tone near 200.7 Hz passed zero of
  seven checks. The late comparison does not justify a continuous right
  partner. The noise and changing notes still play in stereo.
* **Both** add a left component near 398 Hz and model the flanks of a
  1.6 kHz tone with 16 Hz amplitude modulation. Intro uses both ears at
  1.6 kHz. The noise follows separate power density curves per ear. A
  120 s motion pattern includes a prominent 10 s left/right cycle in the
  upper bands. The noise samples themselves do not loop.

The right-tone script holds playback gain fixed within each edition. In
`.farfield-work/focus23-right/`, compare Intro's `baseline`, `right-muted` and
`right-minus24`. For Free Flow, compare `baseline` and `right-minus18`.
These controls change only the right oscillator near 200.72 Hz. See the
[right-carrier evidence](focus23-right-carrier.md) and [edition comparison](focus23-editions.md).

## Calibration check

The bed estimates use earlier passages starting at 22:00 in Intro and
25:00 in Free Flow. The comparison minutes start at 30:00 and 33:00,
respectively. The optional events were fitted to these later passages.
Their band levels are **in-sample checks**, and the notes may be accompaniment.
No specific effect or universal Focus 23 mapping follows from the match.

The tables give render minus source in dB. Use the script's seed 90210 and
two-second edge fades. For each stereo minute measure integrated loudness
over seconds 2–58 with the default pyloudnorm meter and apply one linked
gain to reach −26 LUFS. Average power across both channels, then convert
to dB. For band power, sum one-sided Welch density times bin width within
each half-open range. Use 4 s Hann frames with no overlap or detrending.

| Entire 2–58 s interior | Intro, prior | Intro, revised | Free Flow, prior | Free Flow, revised |
| --- | ---: | ---: | ---: | ---: |
| 20–40 Hz | +12.36 | +0.01 | +12.22 | +0.06 |
| 40–80 Hz | +1.86 | +0.17 | +2.41 | +0.11 |
| 4–8 kHz | −6.48 | +0.19 | −10.02 | +0.12 |
| 8–16 kHz, all bins | −18.08 | −9.15 | −23.09 | −9.46 |
| 8–16 kHz, excluding 15715–15751 Hz | −8.98 | −0.06 | −13.63 | −0.01 |

The narrow line near 15.7 kHz dominates the full top-band difference.
Both presets omit that line. The last row applies the same exclusion to
both source and render. A power match alone does not establish identical
interchannel phase or perceived texture.

| Source passage | Band (Hz) | Prior | Revised |
| --- | ---: | ---: | ---: |
| Intro 30:30–30:50 | 291–297 | −9.69 | +0.15 |
| Intro 30:30–30:50 | 730–741 | −12.31 | −0.28 |
| Intro 30:30–30:50 | 1160–1195 | −17.04 | −0.20 |
| Free Flow 33:10–33:30 | 275–280 | −12.09 | −0.57 |
| Free Flow 33:10–33:30 | 435–445 | −13.08 | −0.14 |

A separate check pools 620–960 Hz bin powers across both ears and the
same 56 s interior using 0.5 s Hann frames and a 0.25 s hop. The median
floor error fell from +9.76 to −0.34 dB for Intro and from +7.79 to +0.19 dB
for Free Flow. The 6–8 kHz left-minus-right level span (95th minus 5th
percentile over those frames) was 13.73 and 13.54 dB. The corresponding
source spans were 13.86 and 13.49 dB.

## Reproducing older listening trials

The [research guide](focus23-research-guide.md) and
[historical calibration](focus23-calibration-trial.md) describe the earlier
two-group controls. The archived supplement starts from the pinned fixtures
in `scripts/fixtures/focus23/`. Applying it to current presets would double
some tones. To isolate the older Intro 504 Hz pair and sideband hypotheses,
run the following from the repository root after the preview script.

```sh
for variant in tones tones-504 tones-sidebands; do
  uv run python -m scripts.supplement_focus23_preview \
    --profile intro --variant "$variant" --seed 90210 \
    --output ".farfield-work/focus23-preview/archived-$variant.wav"
done
```

Keep all recordings and generated audio outside version control.
