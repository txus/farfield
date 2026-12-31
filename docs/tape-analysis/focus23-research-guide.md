# Rechecking the Lifeline measurements

Start with the [right-channel test](focus23-right-carrier.md) and [linked calibration trial](focus23-calibration-trial.md). The two best-effort holds and the listening tools live in [PR #4](https://github.com/txus/farfield/pull/4). This research change includes measurements and analysis tools only.

The sources are distinct 256 kbps MP3 tracks:
`LL-Intro-F23.mp3` and `LL-Free-Flow-F23.mp3`, each about 44–45 minutes long.
Both were screened in 60-second blocks; the detailed evidence uses two
independent 120-second intervals per source. Refer to
`docs/tape-analysis/focus23-source-report.md` and
`docs/tape-analysis/focus23-source-measurements.json` for exact findings.

To make previews, run the following in a separate checkout of #4.

```sh
bash scripts/render_focus23_examples.sh
```

To measure a privately decoded source against a local render:

```sh
python "$RESEARCH_CHECKOUT/scripts/compare_f23_render.py" \
  --source-pcm /path/to/decoded-private-stereo.wav \
  --source-start 1320 --duration 60 \
  --render .farfield-work/focus23-preview/focus-23-ll-intro-60s.wav \
  --output /path/to/private-compare.json
```

These commands require the local environment to have Farfield, NumPy,
SoundFile, PyYAML and SciPy. The source measurement tool also requires
an FFmpeg-decoded stereo WAV. Do not commit comparison files or source audio.
