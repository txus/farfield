# Native Farfield versus private-source cross-check — 2026-12-24

**Status: source-to-render validation INCOMPLETE.** These results belong
to the first six native preview models **before** the cross-level
1–16 kHz carrier audit added AM36/AM42, FM-like F34–35 and separate
F42/F49 high-frequency ear-asymmetric tones. They are a historical
baseline, NOT post-correction acceptance data. See
`focus25-49-high-carrier-mechanism-audit.md`. These data were
recorded against the **initial F34–45 noise-only baseline** before the
source re-audit identified the ~2396.67 Hz 42-Hz-AM high carrier. Do not
use the F34–45 row as the corrected model's validation. See the later
`focus34-45-high-carrier-am-source-review.md`. The six YAMLs produce valid
native Farfield audio and passed 18 focused tests on the corrected branch.
These comparisons were carried out with the complete private recordings
held outside the public repository. Only aggregate measurements are shared.

## Measurement protocol

- Render: six native Farfield 44.1-kHz 60-second stereo WAVs, produced in
  GitHub Actions from the Draft PR using deterministic seed 90210.
- Sources: two F25, three F27, both acoustically distinct F34–35 sources,
  one F34–45, one F42 measured in three stereo-state windows, and two F49.
  The duplicate F34–35 MP3 recording is counted once.
- Fit/holdout: 12–25-second excerpts selected **after acoustic entry** and
  before return. No transient or narration timestamp alignment is implied.
  F42's audition render compresses three real-time stages to 20 seconds each;
  compare the *stereo character*, not exact synchronous waveforms.
- Analyze original MP3 and generated WAV with **16,384-point, Hann, 50%
  overlapping Welch/CSD** at the original 44.1-kHz rate. Integrate the
  one-sided spectral powers and signed real cross-spectrum separately in
  20–80, 80–200, 200–500, 500–1000, 1–4k, 4–8k and 8–16k Hz.
- **Single linked RMS gain** is fitted per source/render comparison before
  comparing frequency-band powers. That eliminates *global* level offsets
  but does not claim the original and synthesized playback have equivalent
  absolute levels, intra-ear phase, narration, music or emotional effects.
- Source music, guidance, compression and mastering artifacts cannot
  confidently be separated from the designed sound, and a 25-second
  measurement is insufficient for slow LFO phase estimation.

## Independent results and current limits

| Model | Source used for this check | Source vs native total RMS, dBFS | Native-minus-source band power with linked RMS gain | Conclusion |
| --- | --- | --- | --- | --- |
| F25 | LL Intro 22m; LLV FF 28m | −29.6/−29.3; −31.4/−29.3 | 4–8k: −3.4..+2.6 dB; 8–16k: −8.0..−4.9 dB | Upper background still too weak. |
| F27 | SLI FF 25m; LL FF 26m; LLV Intro 27m | −29.5/−30.0; −30.3/−30.0; −32.7/−30.0 | 4–8k: −3.4..+1.7 dB; 8–16k: −12.7..−5.9 dB | Upper-band deficit varies considerably by variant. |
| F34–35 | Long FF 25m; shorter Reset 25m | −55.8/−37.3; −74.5/−37.3 | Long FF 4–8k: −22.7..−21.4 dB, 8–16k: ~−30 dB; 20–80 [*]: +17..+19 dB | **Large mismatch**; short Reset is not represented by long FF's right-heavy harmonic model. |
| F34–45 | X27 Intro 25m | −58.5/−45.8 | 20–80: +48.6..+49.2 dB; 4–8k: +7.8..+10.1 dB | **Large bass excess in the historical noise-only candidate.** The updated high-AM-carrier model requires a fresh native check. |
| F42 | SLIV Intro ~18:30, 25:00, 30:30 | Source ~−31.6..−32.1; render −26.0 dBFS | 4–8k: −10.6 dB (positive phase), +11.5 dB (negative phase), −8.0 dB (late positive phase) | Polarity sequence is confirmed but **band levels vary too much**. |
| F49 | SLI FF 24m; SLIV Intro 27m | −51.5/−34.4; −43.6/−34.4 | 4–8k: +1.8 vs +9.4 dB; 8–16k: +2.8 vs +12.3 dB | Mono-like correlation resembles both sources, but the two level balances disagree. |

[*] The 20–80 Hz values for F34–35 are **frequency-band differences**; the
strong near-60Hz tone cannot be compared with the shorter Reset's extremely
quiet background as if they were the same source.

**Stereo QA details:** F25 8–16k source signed correlation 0.804/0.849,
render 0.824. F27 source 0.786/0.888/0.882, render 0.840. For F42's
three distinct stages, the source 4–8k signed correlation is approximately
+1.000, −0.998, +0.998 versus native +0.995, −0.995, +0.708. F49
4–8k correlation is about +0.998 in both sources versus native +0.997;
8–16k ranges +0.975..+0.984 against native +0.980.

## Decisions

1. The draft currently meets its limited **engine compatibility and seed
   determinism** gates, not complete source/render acoustic matching.
2. Do not merge or reclassify any profile as measured-tape/MSS solely from
   these source-derived narrowband identities.
3. When time permits, improve F25/F27 correlated upper-band spectrum,
   develop the separate F34–35 variant-appropriate background, dramatically
   suppress the F34–45 false bass, and tune F42 per-stage band powers.
4. Source audio remains private; generated demonstration audio is uploaded
   as seven-day Actions artifacts only. This JSON and report have no PCM.

See `focus25-49-native-independent-check.json` for complete band-level
numbers for all 13 independent comparisons.
