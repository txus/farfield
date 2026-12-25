# Focus 23 — Private listening and draft review

The proposed profiles are source-specific, **best-effort, unverified** 10-minute stationary Focus 23 holds. They are not the complete narrated Lifeline recordings.

The listener confirmed the Focus 23 entries at 18:55 in LL Intro and 16:40 in LL Free Flow. Both holds retain the inherited low pair and a left tone near 199.2 Hz. The possible right partner remains uncertain. Both omit the changing 110/220 Hz family. See the [edition comparison](focus23-editions.md) for the upper tones and the Wave VII control.

## Testing on the actual Farfield PR checkout

From the repository root:

```sh
python -m pytest -q tests/test_focus23_profiles.py tests/test_focus23_supplement.py tests/test_presets_best_effort.py tests/test_presets_library.py
bash scripts/render_focus23_examples.sh
```

Generated **original procedural audio** remains in `.farfield-work/focus23-preview/` and must never be committed. Each profile creates a 60-second WAV; FFmpeg provides 320-kbps CBR MP3 if available. For independent local source/render checks use `scripts/compare_f23_render.py` and your own private WAVs.

Review the waveform and sound **from the final Farfield renderer**, not just the independently generated preview samples. Only after the actual export is measured and listened to should the PR change from Draft to Ready. See the full shared protocol in `docs/tape-analysis/focus-level-reverse-engineering-protocol.md` and the target-specific report in `docs/tape-analysis/focus23-post-entry-source-render-review.md`.

## Isolate two LL Intro changes

Use the same native WAV and seed for all three files. Run from the repository
root after the preview script above.

```sh
dir=.farfield-work/focus23-preview
base="$dir/focus-23-ll-intro-60s"
for variant in tones tones-504 tones-sidebands; do
  python scripts/supplement_focus23_preview.py \
    --profile intro --variant "$variant" --seed 90210 \
    --input "$base.wav" --output "$base-$variant.wav"
done
```

- Compare `tones` with `tones-504` to isolate 501.925 L / 505.925 R.
- Compare `tones` with `tones-sidebands` to isolate the two peaks around
  1,599.775 Hz. The carrier keeps its synthetic phase in each ear.

Each trial adds one feature to the same `tones` arrangement. The older
`all` mix still means `tones` plus the experimental background. Both new
trials exclude that background and reject Free Flow. Compare at the same
playback gain and avoid chaining generated files. The shared peak limiter
can change the overall gain on exceptionally hot inputs.

## Scientific status

The source mixes changing material. Avoid claims of an official Monroe signal design, universal Focus-state mapping or neurological effect. The [native render check](focus23-independent-filter-crosscheck.md) found substantial low-band errors and filter-sensitive stereo agreement. The upper layers remain listening experiments.
