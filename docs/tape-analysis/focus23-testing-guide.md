# Focus 23 — Private listening and draft review

The proposed profiles are source-specific, **best-effort, unverified** 10-minute stationary Focus 23 holds. They are not the complete narrated Lifeline recordings.

The listener confirmed the Focus 23 entries at 18:55 in LL Intro and 16:40 in LL Free Flow. Prior Focus 21-style components were screened out as inherited; a persistent 199.2 Hz left-hand tonal component is retained as a source observation, but its possible right-ear counterpart is not verified as continuous. Timed 110/220 Hz harmonic/musical structures are intentionally omitted from the stationary variant.

## Testing on the actual Farfield PR checkout

From the repository root:

```sh
python -m pytest -q tests/test_focus23_profiles.py tests/test_presets_best_effort.py tests/test_presets_library.py
bash scripts/render_focus23_examples.sh
```

Generated **original procedural audio** remains in `.farfield-work/focus23-preview/` and must never be committed. Each profile creates a 60-second WAV; FFmpeg provides 320-kbps CBR MP3 if available. For independent local source/render checks use `scripts/compare_f23_render.py` and your own private WAVs.

Review the waveform and sound **from the final Farfield renderer**, not just the independently generated preview samples. Only after the actual export is measured and listened to should the PR change from Draft to Ready. See the full shared protocol in `docs/tape-analysis/focus-level-reverse-engineering-protocol.md` and the target-specific report in `docs/tape-analysis/focus23-post-entry-source-render-review.md`.

## Scientific status

The underlying source spectrum is a mixture with changing material, not uniquely separable Focus 23 carrier stems. Avoid claims of an official Monroe signal design, universal Focus-state mapping, or neurological effect. Neither the stereo offsets nor the high-band noise balance have been confirmed by a native Farfield output against private original audio.
