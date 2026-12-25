# Focus 23 — provisional Lifeline holds

The [edition comparison](focus23-editions.md) covers both full Lifeline
recordings and a separate Wave VII introduction. It updates the evidence
for the upper pairs and separates the native holds from the
[optional listening experiments](focus23-testing-guide.md).

This is the public-safe source-derived candidate package for a **draft** Farfield PR.
It contains two measured excerpt summaries and two best-effort 10-minute
stationary arrangements. The original recordings and generated comparison
WAVs are not redistributed.

The sources are distinct 256 kbps MP3 tracks:
`LL-Intro-F23.mp3` and `LL-Free-Flow-F23.mp3`, each about 44–45 minutes long.
Both were screened in 60-second blocks; the detailed evidence uses two
independent 120-second intervals per source. Refer to
`docs/tape-analysis/focus23-source-report.md` and
`docs/tape-analysis/focus23-source-measurements.json` for exact findings.

The source tracks contain narration/music and changing tonal structures. Both
proposed presets are *best-effort* source-window arrangements, not verified
Focus-state recipes or original production stems. New opt-in
`ear_levels_db` controls allow measurements with highly asymmetric ear levels.
The change overlaps the still-draft Focus 18 stereo extension in PR #2 and
must be reconciled before merging either PR upstream.

To make local listening previews after fetching the Draft PR branch:

```sh
bash scripts/render_focus23_examples.sh
```

To measure a privately decoded source against a local render:

```sh
python scripts/compare_f23_render.py \
  --source-pcm /path/to/decoded-private-stereo.wav \
  --source-start 1320 --duration 60 \
  --render .farfield-work/focus23-preview/focus-23-ll-intro-60s.wav \
  --output /path/to/private-compare.json
```

These commands require the local environment to have Farfield, NumPy,
SoundFile, PyYAML and SciPy. The source measurement tool also requires
an FFmpeg-decoded stereo WAV. Do not commit comparison files or source audio.
