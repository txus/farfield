# Focus 25–49: one source-informed profile per target group

**Status:** six best-effort, **unverified**, audition-only presets. Source
recordings are private; neither source MP3s nor extracts/decoded audio are
committed. This is a multi-level Draft contribution, not a measured-tape
fidelity claim.

## Evidence hierarchy

1. **Source measurements:** prior source-only research [Focus 25–42 draft
   #5](https://github.com/txus/farfield/pull/5), this contribution's
   Focus 49 report and numerical JSON.
2. **Common structure:** preserve persistent/independently corroborated
   carrier families and stereo behavior seen in more than one recording.
3. **Variant differences:** where two sources disagree, prefer a named
   representative rather than silently averaging or inventing consensus.
4. **Generator parameters:** levels, noise colors, band sharing, playback
   time and target peak are modeling *hypotheses* until validated by native
   Farfield WAV output and held-out source-window checks.

## Profiles

| YAML | Acoustic target window in source | Representative structure | Important caveat |
| --- | --- | --- | --- |
| `focus-25.yaml` | LL Intro 14:48–36:36; LLV FF 14:56–36:36 | Inherited ~0.75 Hz ground and 598/602–753/757–898/902 upper ~4 Hz triad, adds ~502/506 | 502/506 is an additional *source-associated* pair, not a unique physiological signature |
| `focus-27.yaml` | SLI 12:12–40:16; LL 15:28–36:52; LLV 15:20–36:48 | F25 lineage plus ~398/402 Hz | ~199/201 Hz lower pair seen in SLI omitted; right member does not persist uniformly in LL versions |
| `focus-34-35.yaml` | SLIIV/X27 Free Flow 15:18–43:36 | Quiet 60.253 Hz right-heavy odd-harmonic series plus stereo bed | Two long FF MP3s are sample-identical after decoding; SLIIV Reset is a different much quieter source |
| `focus-34-45.yaml` | X27 Intro 20:50–31:02 | Ambient-only band-shaped stereo noise | Very faint ~1.43 kHz peaks (~−120 dBFS) are **not** asserted to be designed carrier generators |
| `focus-42.yaml` | SLIV Intro 16:32–36:12 | Shared 42 Hz (NOT binaural 42 Hz), ~4 and 3 Hz pairs; **time-varying** signed bed stereo | Coarse three-stage polarity timing; original phase and music are not reproduced |
| `focus-49.yaml` | SLI FF ~16:44–34:24; SLIV Intro ~19:40–34:24 | Dominantly mono background, ~18.43 and ~154.1 Hz source-associated lines; weak 49 Hz variant | These lines are **not** demonstrated independent binaural beats; the source versions differ in level |

The time ranges are decoded-audio **acoustic** boundaries, independent from
a narrator's Focus announcements. The signal can change before any spoken
entry. No verified source narration timestamps are claimed in this table.

### Stereo source observations

- **F25:** 4–8 kHz L/R signed covariance near +0.22 to +0.26; 8–16 kHz
  +0.79 to +0.87 depending on recording. Different source levels are
  represented by a compromise shared-noise model.
- **F27:** SLI 8–16 kHz +0.79 vs LL/LLV +0.88; 4–8 kHz ranges approximately
  +0.04 to +0.42. The preset cannot exactly describe every release.
- **F34–35 long Free Flow:** ~60.25 Hz and higher odd harmonics are much
  stronger in the right channel; upper-band correlation is positive.
  SLIIV Reset, in contrast, has no confidently verified carrier grid in
  its extremely quiet deep section.
- **F34–45:** ~+0.94 correlation in 2–8 kHz; only ~+0.26 in 8–16 kHz.
  A noise-only segment is more faithful to what is established than
  assigning deliberately generated oscillators from near-noise-floor peaks.
- **F42:** 42 Hz is an in-phase **mono** tone. Higher bands are strongly
  positive near 18–19 minutes, become strongly *negative* near 20–28½
  minutes, then return toward positive around 29 minutes. The segment
  schedule preserves this coarse mechanism.
- **F49:** Deep-body source L/R correlation is nearly +1 below 2 kHz and
  above 4 kHz. The shared 49 Hz component is more conspicuous in SLI
  than SLIV, but is not an interaural 49 Hz difference. The wide 2–4
  kHz covariance is lower and is modeled separately.

### Proposed renderer changes

These six presets depend on the opt-in `bed.stereo.mode: independent`
frequency-local correlation / polarity control and `ear_levels_db` already
proposed in [Focus 18 Draft PR #2](https://github.com/txus/farfield/pull/2).
The composite branch is stacked on that Focus 18 contribution; shared DSP
should be reconciled before merging independently. This PR adds one more
small, opt-in parser improvement: `ambient_only: true` permits a segment
with `groups: []` **only** when a bed exists and there is no emerge action.
Legacy empty-group errors remain unchanged without the opt-in flag.

### Verification gates

- Exact schema/metadata and deterministic short native renders for all six
  presets, including a bed-only Focus 34–45 segment.
- Focus 42 positive/negative/positive noise-band signs tested from generated
  short segment renders, not merely assumed from YAML.
- Native Farfield export of representative listening previews with fixed
  seeds; no private source audio in CI or PR artifacts.
- Match two disjoint source windows per available recording for carrier
  occupancy, L/R levels, FFT sidebands and signed band correlations.
- Acknowledge production music, narration and codec artifacts that cannot
  be represented as original independent oscillators.
- Keep Draft until listening review and independent native source/render
  calibration support the specific implementation.

**No focused preset claims uniqueness of an objective neurological state or
reconstructs copyrighted original speech/music.**
