# Focus 25–49: one source-informed profile per target group

> **Historical comparison, updated 25 December 2026.** The earlier edition choices and model settings below are retained for provenance. Use the current YAMLs for rendering. See the [current measurements and confidence ratings](focus-evidence-summary.md).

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
| `focus-25.yaml` | LL Intro 14:48–36:36; LLV FF 14:56–36:36 | Inherited ~0.75 Hz ground and high ~4 Hz triad; adds ~502/506 Hz and consistent ~2015.8 Hz **36 Hz AM** source layer | 502/506 is an additional *source-associated* pair, not a unique physiological signature |
| `focus-27.yaml` | SLI 12:12–40:16; LL 15:28–36:52; LLV 15:20–36:48 | F25 lineage plus ~398/402 Hz and common ~2396.8 Hz **42 Hz AM** high carrier | ~199/201 Hz lower pair seen in SLI omitted; right member does not persist uniformly in LL versions |
| `focus-34-35.yaml` | SLIIV/X27 Free Flow 15:18–43:36 | Long-FF representative ~2407 Hz mixed-FM/AM carrier with quieter right-heavy ~60.253 Hz harmonic series; short Reset differs and uses ~2397 Hz AM | Two long FF MP3s are sample-identical after decoding; SLIIV Reset is a different much quieter source |
| `focus-34-45.yaml` | X27 Intro 20:50–31:02 | Mono ~2396.67 Hz high carrier with 42 Hz AM sidebands, quiet odd harmonics ~7190/~11983 Hz and stereo high-band remainder | Not a 42 Hz binaural beat; source generation mechanism remains inferred |
| `focus-42.yaml` | SLIV Intro 16:32–36:12 | Shared 42 Hz (NOT binaural 42 Hz), ~4/3 Hz pairs, high opposite-ear ~3024/3066 Hz, and **time-varying** signed bed stereo | Coarse three-stage polarity timing; original phase and music are not reproduced |
| `focus-49.yaml` | SLI FF ~16:44–34:24; SLIV Intro ~19:40–34:24 | Dominantly mono background and ~18.43/154.1 Hz lines; shared 49 Hz component AND opposite-ear high ~3431.5/3480.5 Hz source lines | These lines are **not** demonstrated independent binaural beats; the source versions differ in level |

The time ranges are decoded-audio **acoustic** boundaries, independent from
a narrator's Focus announcements. The signal can change before any spoken
entry. No verified source narration timestamps are claimed in this table.

### Correction to the F34–45 source interpretation

A deeper 12-second, native-rate complex FFT audit of the X27 Intro F34–45
source at 23–29 minutes found a **2,396.67 Hz shared carrier** stable in both
ears (about −58 dBFS amplitude), with symmetric **2,354.67/2,438.67 Hz**
sidebands about 10 dB lower. The sideband complex-product phase closure
is approximately +1.3 to +1.4 degrees on each ear, supporting 42 Hz
**amplitude** modulation rather than independent 42 Hz binaural tones.
Odd harmonics around **7,190.08 and 11,983.50 Hz** persist approximately
30–40 dB below the fundamental, with the right ear modestly stronger.
The earlier noise-only interpretation was wrong because the diagnostic
frequency survey focused below the significant 2.4 kHz line. These
source-associated tones are now modeled procedurally, without copying audio.
See `focus34-45-high-carrier-am-source-review.md` for further details.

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
- **F34–45:** ~+0.94 correlation in 2–4 kHz, ~+0.65 in 4–8 kHz,
  and only ~+0.26 in 8–16 kHz. The high 2.397 kHz AM carrier and its
  harmonics dominate the meaningful narrowband source structure; the
  remaining colored stereo noise is a deliberately uncertain fit.
- **F42:** 42 Hz is an in-phase **mono** tone. Higher bands are strongly
  positive near 18–19 minutes, become strongly *negative* near 20–28½
  minutes, then return toward positive around 29 minutes. The segment
  schedule preserves this coarse mechanism.
- **F49:** Deep-body source L/R correlation is nearly +1 below 2 kHz and
  above 4 kHz. The shared 49 Hz component is more conspicuous in SLI
  than SLIV, but is not an interaural 49 Hz difference. The wide 2–4
  kHz covariance is lower and is modeled separately.

### Renderer dependencies

The six holds use [fixed ear gains](https://github.com/txus/farfield/pull/8),
[high shared carriers and adaptive plots](https://github.com/txus/farfield/pull/9),
[FM and crossfeed phases](https://github.com/txus/farfield/pull/10),
[texture sharing](https://github.com/txus/farfield/pull/11) and
[signed noise bands](https://github.com/txus/farfield/pull/12).
The original 1,500 Hz limit remains for ear-specific carriers. Shared
mono tones must stay below both Nyquist and 20 kHz. The latter path
allows the 2.397/7.190/11.983 kHz arrangement in the 34–45 example.

The [research survey](focus25-42-source-map.md) is available alongside
this analysis. [Focus 18](https://github.com/txus/farfield/pull/2) and
[Focus 11](https://github.com/txus/farfield/pull/13) have separate changes. Step 9 remains provisional pending confirmation of
the narrated Focus 42/49 boundary.

### Verification gates

- Exact schema/metadata and deterministic short native renders for all six
  presets, including the Focus 34–45 42 Hz amplitude-modulated high mono carrier.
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

### High-carrier mechanism correction across all six levels

An independent 1–16k Hz source audit revealed inherited high-frequency
processing previously missed by the older <=1500 Hz fundamental surveys.
F25 uses AM-like ±36 Hz sidebands around ~2015.8 Hz, while all F27
variants show AM-like ±42 Hz around ~2396.8 Hz. Long F34–35 instead
shows a ~2407 Hz high carrier with ~177° phase closure across ±42.1 Hz
sidebands, consistent with FM/phase modulation or a mixed generator; its
short Reset has AM-like sidebands around ~2397 Hz. F34–45 has an
AM-like ~2396.67 Hz shared tone and weak 3rd/5th harmonics. F42 has
~3024/3066 Hz opposite-ear high spectral lines (42 Hz apart); F49 has
~3431.5/3480.5 Hz opposite-ear high spectral lines (49 Hz apart).
The high-ear splits exceed conventional binaural fusion; they are modeled
procedurally using individually levelled shared mono oscillators. See
`focus25-49-high-carrier-mechanism-audit.md` for source-backed details.

## Additional Gaia-guided FLAC sources (December 24, 2026)

Five user-provided 48-kHz, 24-bit stereo FLACs associated with Gaia Steps
6–10 provide a **second acoustic production lineage** for several of these
levels. Source-safe [full report](gaia-advanced-variant-audit.md),
[carrier persistence](gaia-advanced-carrier-occupancy.csv),
[30-s rotation fits](gaia-advanced-rotations.csv),
[7.5-s texture fits](gaia-advanced-texture.csv) and
[F27 high-carrier sidebands](gaia-advanced-f27-sidebands.csv) are included.

All five have independently measurable **30-second counter-rotating
carrier amplitude** and approximately **7.5-second, 3–6 kHz moving stereo
texture** (about 4–5 dB ILD amplitude) in their steady sampled material.
Their carrier families differ substantially from some older LL/SLI/SLIV
recordings. In particular:

- Gaia Step 8 / F34–35 includes MSS-like 4-Hz and 16.5-Hz stereo pairs;
  the older SLIIV long Free Flow instead has a prominent ~2407-Hz
  FM/PM-like high carrier with 60.25-Hz odd-harmonic material.
- Gaia Step 9 / F42–49 uses the MSS-like 1.5/4/7.33-Hz families and
  moving stereo; SLIV F42 has an independently verified shared 42-Hz
  line and polarity-inverted upper background in its deeper material.
- Gaia Step 10 / F49 uses a 48.85/49.15-Hz stereo **0.3-Hz beat**, plus
  1.5/4/10-Hz pairs; the earlier SLI/SLIV F49 deep body is nearly mono,
  including a different true **shared 49.0-Hz** line.
- The new Gaia F27-related recordings show a different ~2349.3-Hz
  carrier with ±42-Hz sidebands, whereas the earlier F27 recordings
  have ~2396.7-Hz ±42-Hz sidebands. The shared spacing does not
  establish identical complex modulation laws.
- No additional direct F34–45 source was provided in this Gaia batch.

These findings **strengthen the case for source-specific disclosure**, not
for summing the incompatible signal grids in the same synthesis. The six
existing YAMLs deliberately retain their previous reference lineages and
their DSP parameters are unchanged by this research addendum. Native
rendering, quantitative held-out tests for any later Gaia-informed
synthesis change, and contributor listening remain required. No new
presets, original FLACs, excerpts or narration are committed.
