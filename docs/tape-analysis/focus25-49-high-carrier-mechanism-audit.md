# Cross-level high-carrier and modulation audit: Focus 25–49

**Source-backed, but provisional production-mechanism interpretation.**
Eleven original source audio files were examined; two F34–35 long Free Flow
MP3s decoded identically and are not independent source confirmations.
No audio samples, stems, narration or encoded audio are published here.

## Why the second frequency census mattered

Farfield's historical default binaural carrier validator prevents independent
ear-specific carriers above approximately 1500 Hz because conventional
binaural fusion becomes unreliable. That is a **perceptual binaural limit**,
not a statement that a source cannot contain higher-frequency mono/ear-
asymmetric tones or amplitude/frequency modulation. Initial low-frequency
searches missed high carriers that become crucial in quieter late sections.

A full-band 12-second Hann complex FFT at source 44.1 kHz, with a second
post-entry window many minutes apart, identified the following structures:

| Target | Sources and carrier Hz | Sideband separation | Measured interpretation | Notes |
| --- | --- | --- | --- | --- |
| F25 | LL Intro / LLV Free Flow, ~2015.7–2015.9 both ears | ±36 Hz | AM-like; sidebands ~8.0–8.4 dB below carrier, closure ~0° | Right carrier ~2.7–3.7 dB stronger; persistent in both |
| F27 | SLI/LL/LLV, ~2396.7–2397.0 both ears | ±42 Hz | AM-like; sidebands ~9–10 dB down, closure near 0° | L/R dominance varies by release; in all three late sections |
| F34–35, short Reset | SLIIV Reset, ~2397 Hz both ears | ±42 Hz | AM-like; ~8.7–8.9 dB down, closure ~+1° | Overall levels far below the long FF |
| F34–35, long Free Flow | SLIIV / X27 *same decoded source*, ~2407.0 Hz both ears | ±42.1 Hz | Near **177°** sideband phase closure, evidence for FM/phase modulation or mixed AM/FM | Carrier near −55 dBFS, generally dominates the late RMS; 60.25 Hz odd series much quieter |
| F34–45 | X27 Intro, ~2396.67 Hz both ears | ±42 Hz | AM-like; sidebands ~10.0 dB down, closure +1.3–1.4° | Additional weak odd harmonics near 7190/11983 Hz |
| F42 | SLIV Intro, ~3024 Hz strongly right; ~3066 Hz strongly left | ~42 Hz **between opposite-ear high carriers** | Stereo spectral difference above fusion ceiling, not established as an ordinarily fused binaural beat | Shared 42 Hz low tone and changing phase-correlated background remain separate |
| F49 | SLI Free Flow / SLIV Intro, ~3431.5 Hz strongly right; ~3480.5 Hz strongly left | 49 Hz **between opposite-ear high carriers** | Stereo spectral difference above fusion ceiling, not necessarily conventional binaural entrainment | Both sources also contain a *shared* ~49 Hz line, separate from this high-frequency difference |

For F25 and F27, the symmetric sidebands' complex-product phase closure
near zero is compatible with AM-like processing, while F34–35 long FF's
near-180° closure supports an FM-like component. These are hypotheses based
on sideband structure, not definitive access to the original synthesis.
The sources could contain combinations of AM, FM, pre-existing harmonics,
equalization, compression and production music. A single constant carrier
ratio/phase cannot establish all of these operations unambiguously.

## One representative synthesis per level

- **F25:** Retain inherited low carriers plus ~502/506 Hz; add low-level
  shared ~2015.8 Hz mono carrier with 36 Hz tremolo.
- **F27:** Retain inherited F25 structure plus ~398/402 Hz; add the widely
  corroborated mono ~2396.8 Hz carrier with 42 Hz tremolo.
- **F34–35:** Choose the long Free Flow reference (one independent waveform)
  for the shared ~2407 Hz FM-like carrier. Add a modest 42.12 Hz carrier
  frequency LFO, small AM depth and a greatly attenuated right-heavy
  ~60.25 Hz odd-harmonic production series. Disclose that the short Reset
  instead uses a ~2397 Hz AM-like source arrangement, not the same model.
- **F34–45:** Shared ~2396.67 Hz, ordinary 42 Hz AM-like sidebands, and weak
  high odd harmonics, with separately modeled colored background.
- **F42:** Two distinct shared mono carrier generators at ~3024 and 3066 Hz
  with opposing ear gains. Keep low 42 Hz mono, lower ~3–4 Hz pairs, and
  three-stage high-band stereo phase changes independent of those tones.
- **F49:** Two distinct high mono carrier generators at ~3431.5 and 3480.5 Hz
  with opposing ear gains, in addition to the already identified common
  ~18.43/49/154.1 Hz source-associated low components and near-mono bed.

A new opt-in per-group `fm` frequency LFO (rate, deviation and phase) can
model the F34–35 long FF hypothesis. The renderer must preserve phase
continuity at block boundaries and validate modulated instantaneous
frequencies against Nyquist and the ordinary 1500 Hz binaural fusion limit.
High shared mono carriers may exceed 1500 Hz up to the lower of 20 kHz and
Nyquist. Independent left/right *binaural* voices are still restricted.

## Validation status

The above frequencies/sideband patterns come from privately held MP3s.
Prototype YAML levels and matching ear gains are source-informed but not
identical to the source waveforms. Validate the newly rendered high
components using a generated-only Actions artifact; compare multiple
original post-entry windows privately. One intentionally compromised preset
per level cannot satisfy incompatible mastering and soundtrack variants.
The Draft PR remains unmerged until user audition and complete CI.
