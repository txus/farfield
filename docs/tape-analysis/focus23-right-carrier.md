# Does the 200.72 Hz right tone persist in Lifeline?

**Use a continuous right tone as a listening hypothesis for Intro only.**
A narrow right-channel line recurs throughout the measured 14 minutes of
Intro. Its strength and timing do not transfer to Free Flow. Intro now
sets the 200.722 Hz right tone 3.5 dB below the 199.222 Hz left tone.
The original short-window hit rate cannot establish the duty cycle or gain.

## Evidence from the same two recordings

| Check | LL Intro | LL Free Flow |
|---|---:|---:|
| Earlier 45 s right detections in the announced core, 15 s hop | 13/62 | 0/71 |
| Earlier 20 s paired detections from 20:00–34:00 at 12 dB | 0/42 | 0/42 |
| New non-overlapping 120 s checks, 199.22 Hz left | 7/7 | 7/7 |
| Same checks, 200.72 Hz right | 7/7 | 0/7 |
| Right contrast range, dB | 12.84–15.39 | 5.25–7.50 |
| Shifted right control, 203.07 Hz | 0/7 | 0/7 |
| Same 200.72 Hz target on the left | 0/7 | 0/7 |

The [45 s screen](focus23-narration-aligned-report.md) and [20 s group
check](focus23-editions.md) have distinct definitions. The new screen uses
the seven complete two-minute windows from 20:00 through 34:00. It retains
the 45 s procedure's stereo 4 kHz FFmpeg decode, Hann taper, ±0.13 Hz
search, −68 dBFS peak floor and 12 dB minimum prominence over the median
within ±5 Hz, excluding 0.4 Hz around the peak. A longer observation can
resolve a line hidden by background in a shorter one. No window here
directly measures uninterrupted oscillator activity.

## Independent check of phase across time

Estimate the pitch once in 20:00–26:00 from the highest Hann FFT peak in
the same search band, with a three-bin parabolic fit in log magnitude.
At that fixed pitch demodulate each of 24 disjoint 20 s Hann frames in
26:00–34:00. Reference phases to the start of the test interval and take
the magnitude of the mean unit phasor. A value near one indicates phases
that remain aligned with this clock. It is not a probability.

| Channel and search | Intro fitted Hz | Intro alignment | Free Flow fitted Hz | Free Flow alignment |
|---|---:|---:|---:|---:|
| Left 199.22 | 199.22136 | 0.980 | 199.24640 | 0.980 |
| Right 200.72 | 200.72165 | 0.911 | 200.74628 | 0.285 |
| Right 203.07 | 203.13345 | 0.176 | 203.15897 | 0.171 |
| Left 200.72 | 200.66657 | 0.163 | 200.69185 | 0.147 |

The controls also fit the largest local peak, including when that peak
fails detection. The phase check reuses the two-minute survey's recordings
and time range. It tests temporal stability within each file. A repeated
loop, sideband or periodically masked source could also preserve phase.
The evidence supports a sustained approximation in Intro without
establishing the exact generator, envelope, relative gain or listener effect.
Free Flow omits the right member by default.

## Compare the right tone

Run `uv run python -m scripts.audition_focus23_right` from the repository
root. Compare files in `.farfield-work/focus23-right/` at fixed gain.

- For Intro, compare `intro-baseline.wav` with `intro-right-muted.wav`
  and `intro-right-minus24.wav` (the earlier 24 dB attenuation).
- For Free Flow, compare `free-flow-baseline.wav` with
  `free-flow-right-minus18.wav`, which adds a 200.7277 Hz right tone
  18 dB below the left tone.

## Reproduction

Use the complete private MP3s with FFmpeg available on the command line.
The script outputs the encoded SHA-256 and measurements only.

```sh
uv run python scripts/check_focus23_right.py "$PRIVATE_F23/LL-Intro-F23.mp3"
uv run python scripts/check_focus23_right.py "$PRIVATE_F23/LL-Free-Flow-F23.mp3"
uv run pytest -q tests/test_focus23_right.py
```

See also the [bass and upper-band trial](focus23-calibration-trial.md).
The two tests vary different aspects of the reconstruction.
