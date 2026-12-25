# Gaia-reference advanced Focus presets: MSS-informed extrapolation

Updated 25 December 2026. The [evidence summary](focus-evidence-summary.md) adds the ten-step comparison, the Step 8 gain check and edition-specific limits.

**Status:** user-selected, recent-public-source representative candidates; **best-effort and unverified**. 24 December 2026. This is not a uniquely identifying Focus-state frequency map, and audio is not copied into the repository.

## Priority and scope

The user requested **one preset per Focus level** and prioritization of the newer public Gaia / Monroe Institute Experience sessions when they directly represent the level and provide better signal evidence. The user also supplied older LL/SLI/SLIV recordings. Those remain genuine evidence of **edition-specific** DSP, but the representative model should not combine incompatible source constructions into a fabricated hybrid.

- **F25:** retain LL Intro / LLV Free Flow: no dedicated F25 Gaia file in this group.
- **F27:** select Gaia *Afterlife Landscape & Energetic Restoration Guided Meditation* (Step 7, F27). *Retrieve Aspects Of Self* (Step 6, F21–27) corroborates the same later-stage carrier grid; older SLI/LL differs.
- **F34–35:** select Gaia *Interdimensional Home Guided Meditation* (Step 8, F34/35). Older long SLIIV Free Flow's ~2407-Hz mixed-FM/harmonic construction is a different reference.
- **F34–45:** retain older X27 Intro because none of the five supplied Gaia guided recordings covers a direct F34–45 program.
- **F42:** select the principal steady acoustic region of Gaia *Multidimensional Expressions* (Step 9, F42 **and F49**). The source cannot isolate a unique F42-only mathematical signature; this is a transparent **stage-label hypothesis**.
- **F49:** select Gaia *Return to Wholeness* (Step 10, F49), with *Multidimensional Expressions* as a partial cross-check. Earlier SLI/SLIV F49 has a different mono-dominant recipe.

Public Gaia course descriptions confirm episode labels: https://www.gaia.com/course/the-monroe-institute-experience . These labels are *curriculum and intent*, not proof of a particular waveform.

## Audio structure and before/after transition evidence

Full decoded file timelines were surveyed in 20-second windows every minute. A separate stage fit uses 8–11 relatively quiet, disjoint 20-second windows plus a 4-minute 30-second carrier-rotation fit and 7.5-second 3–6 kHz stereo-ILD fit. Voice/music can mask some lines; flags are line prominence in a local spectrum, not statistical proof of oscillator intent.

| Source | Earlier structure | Primary sustained stage | Return |
|---|---|---|---|
| Gaia F27 (Afterlife) | ~0:00–7:40: MSS ~0.3/1.5/4 Hz families | ~8:00–25:00: alternate 4-Hz grid and ~2349.3 ±42-Hz sideband family | ~27:00–28:00 onward |
| Gaia F34/35 (Home) | ~0:00–9:00: MSS ground/delta/theta | ~10:00–24:00: 0.80 Hz low spacing, 4.00/4.30/3.70 Hz and ~16.5 Hz groups | ~25:00–28:00 onward |
| Gaia F42/49 (Expressions) | ~0:00–9:00: MSS ground/delta/theta | ~10:00–22:00: ~1.5/4/7.33-Hz groups; internal spoken F42/F49 boundary **unverified** | ~23:00 onward |
| Gaia F49 (Wholeness) | ~0:00–8:00: MSS ground/delta/theta | ~8:00–22:00: ~0.3/1.5/4/10-Hz groups | ~23:00 onward |

These are broad acoustic-stage intervals; their beginning does **not** imply the narrator has already announced the Focus level. Both start and end may be masked by narration/music and are approximate.

## Exact family choices and measured relative levels

Carrier numbers are **left/right frequencies in Hz**. The right-hand column expresses source line amplitude relative to the strongest pair in that same source, from independent 20-second fitting windows. Relative dB is not an absolute output setting and depends on the estimator.

| Target | L/R family members (Hz) | Relative levels (dB) |
|---|---|---|
| F27 | 390/394; 491.883/495.883; 585.332/589.332; **989.766/985.766 reversed** | 0, −1.58, −2.79, −4.73 |
| F27 supplementary | Near-shared ~2349.31-Hz component with ±42-Hz sidebands | ~−14.3 as single-tone corrected estimate; original two-frequency extraction can double-count this as one shared tone |
| F34/35 low | 48.5998 and 49.3992 in both ears | 0 (combined stereo peak reference) |
| F34/35 | 193.9976/197.9982, 244.7903/249.0927, 291.8160/295.5156 | −3.08, −5.72, −8.58 |
| F34/35 beta | 579.0818/595.5797, 775.7445/792.2450, 979.5153/996.0215 | −19.56, −21.18, −21.39 |
| F42 | 97.2484/98.7492; 193.9976/197.9982; 244.9410/248.9422; 291.6647/295.6651 | 0, −3.32, −6.25, −9.10 |
| F42 7.33 Hz | 490.2186/497.5476; 583.6631/590.9992; 780.3283/787.6580 | −17.43, −19.70, −21.73 |
| F49 | 48.85/49.15; 97.2484/98.7492; 193.9976/197.9982; 244.9410/248.9422; 291.6647/295.6651 | −2.49, 0, −3.22, −6.06, −8.83 |
| F49 alpha | 386.9951/396.9950; 488.8829/498.8806; 582.3309/592.3318 | −14.21, −17.08, −19.31 |

**Provenance caution:** the F34/35 ~4/16.5-Hz family, F42 ~1.5/4/7.33-Hz family, and F49 ~0.3/1.5/4/10-Hz family each closely match subsets of Farfield's already measured **Focus 21 MSS** grid. This suggests reuse of source *families*, not new frequencies unique to the advanced Focus label, nor proof of byte-identical source masters. The different arrangements, time envelopes, carrier gains, stereo motion and noise processing still matter.

### Partial stereo texture sharing (experimental DSP)

The private Gaia source windows show positive L/R signed correlation in
the 4–8 kHz background (approximately +0.45 for F27, F34/35 and F42;
approximately +0.465 for Step 10 F49 in the quiet-window check). The existing MSS
`render_texture` deliberately uses *independent* L/R noise and therefore
produced lower correlation in the native previews (~0.06–0.10) even when
band loudness was similar. An opt-in `texture.shared_fraction` creates two
partially correlated, still independently gain-swept noise streams. The
default remains zero for bitwise compatibility with the existing MSS
presets. The earlier Step 10 value of 0.72 was superseded. The preset
uses 0.46 as its fallback with band-specific sharing. Inspect the YAMLs
for the actual per-band coefficients. Correlation depends on the window.
The 7.5-second interaural-level motion remains controlled by the existing
`texture.pan` law. Native-render covariance and held-out-window tests
remain necessary.

### Measured time-domain stereo mechanisms

- **30-second counter-rotation**: strong Fourier/ILD fits in the relevant theta and higher families. Levels move in opposite directions for the paired carrier members. Approximate fitted phases in current file timebase:
  - F27: `48°, 3°, −42°, 93°` on the four 4-Hz pairs; supplementary 2349 Hz element around `101°`.
  - F34/35: `61°, 14°, −30°` on theta and `36°, −7°, −52°` on beta. The approximate preset phases differ by under one degree. The low pair has little 30-second movement. Its crossfeed phases are −26.25° and −23.35° relative to each direct voice.
  - F42: `66°, 22°, −23°` on theta; `46°, 1°, −47°` on 7.33 Hz pairs; the delta pair does not show an independently strong 30-second rotation.
  - F49: `71°, 25°, −20°` on theta; `47°, 3°, −43°` on alpha; the 0.30 Hz ground and 1.50 Hz delta do **not** show independent strong 30-second rotation.
- **7.5-second moving stereo texture** in the source 3–6 kHz band: F27 amplitude ~4.21 dB; F34/35 ~4.56 dB; F42 ~3.15 dB; F49 ~3.52 dB in the selected fixed four-minute windows. Earlier cross-window fits spanning different times can give ~4–5 dB; these are not immutable production parameters.
- **Noise continuum:** independently measured 20–100 Hz and 100–300 Hz band powers are much higher than the 4–8 kHz/8–16 kHz powers. Signed interaural correlation varies substantially with frequency; this favors an opt-in frequency-local shared noise model over assuming one uniform stereo law. The MSS-like low-hump spectral form (near 88 Hz, rise ~16 dB/decade, fall ~−35) is a model choice, not an exact fit to these Gaia masters.
- **F27 ±42 Hz sidebands:** the Gaia ~2349.3-Hz element has both amplitude and phase structure that is **not** fully explained by a single pure-AM law in every inspected source window. The mixed low-depth AM/FM and rotation arrangement in the draft is expressly provisional.

### Rejected overgeneralizations

- **F49:** Gaia 48.85 L / 49.15 R Hz is a **0.3-Hz binaural pair**, NOT a shared 49-Hz oscillator or a 49-Hz binaural difference. The older SLI/SLIV F49's *true shared 49 Hz* component remains a valid observation for those other versions only.
- **F42:** the shared 42-Hz component, high-band polarity inversion, and 3024/3066-Hz channel-weighted tones are from the older SLIV source, **not a corroborated invariant** of the Gaia combined F42/F49 source. They are intentionally absent from the new single Gaia-referenced F42 preset.
- **F34/35:** the older 2407-Hz FM-like line and right-heavy 60.25-Hz odd harmonics are not independently present as corresponding dominant structures in the Gaia Step 8 target core; they are not combined into the newer preset.
- **F25 and F34–45:** their existing LL/X27 models are preserved because no directly matching Gaia source was supplied. The F34–45 ~2396.67-Hz 42-Hz amplitude-modulated high-frequency line remains an edition-specific hypothesis.

## Native-render acceptance gates

The four newer Gaia-referenced YAMLs retain `best-effort` fidelity. Before declaring a source match: (1) run Farfield parser and focused CI tests; (2) render **actual Farfield WAVs**; (3) measure tone ratios and modulation, stereo signed correlation and both low/high-band powers against multiple source fit and independent held-out windows; (4) examine remaining audio including narrator/music interference separately; and (5) audition the submitted result. Padded and voice-containing windows must not be treated as exact background stems. Output mastering peak is a separate knob from spectral relative loudness.

**No copyrighted recordings, source snippets/PCM, narration, raw lyrics or exact source audio are published.**
