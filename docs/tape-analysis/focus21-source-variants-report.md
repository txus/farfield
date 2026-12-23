# Focus 21 — three independent source recordings (initial research)

**Status:** Three source-derived steady-state, best-effort profiles; original recordings were analyzed locally, but the proposed Farfield YAML has **not** yet been rendered and independently compared to the source. No copyrighted audio is included.

## Inputs and provenance

Three distinct ~39–45-minute MP3 tracks were provided together in the F21 folder. All are 44.1 kHz, stereo, approximately 256 kbps. The source hashes and exact durations are in the accompanying JSON. We analyzed each independently; filename labels are context, not proof that their underlying recipes are identical.

## Main findings

| Source | Fixed-ear theta pairs | Higher pair family | Ear assignment | Representative bed continuum, 500–10,000 Hz |
| --- | --- | --- | --- | --- |
| GV Intro | 3 pairs near 200/250/300 Hz with differences ~3.92/4.45/3.78 Hz | ~16.5 Hz around 600/800/1000 Hz | Theta generally left-high; beta right-high | ~−21.5 dB/decade |
| GV Free Flow 21 | ~3.92/4.45/3.77 Hz, similarly centered but retuned | ~16.5–16.8 Hz around 600/800/1000 Hz | Theta right-high; beta left-high | ~−26 dB/decade |
| X27 Free Flow F21 | Three ~4.00 Hz pairs around 200/250/300 Hz | Three ~16.00 Hz pairs around 600/750/900 Hz | Predominantly right-high | ~−19 dB/decade |

GV files also contain sub-delta candidates around 49–50 Hz (~0.8 Hz split) and a much weaker ~1.5 Hz pair around 99–101 Hz. X27's persistent 60/120/180 Hz family might be electrical/transfer hum; we excluded it from the candidate synthesis rather than assuming it intentional. The short-window independent-fit SNR of the GV delta candidates is only around 6–7 dB; those groups are provisional.

The strongest lines drift or vary in intensity across the entire recordings, particularly in the GV material, so the YAML values are medians from a specific low-activity 20:00–22:00 section, **not** an exact reproduction of all 40+ minutes. A series of full-track 60-second FFT censuses identified persistent candidates, then twelve disjoint ten-second coherent fits refined levels. Multiple native 44.1k windows supplied band RMS, broadband continuum slopes and coherence, with 500–10,000 Hz slopes fitted from median PSD bands. Clear windows commonly show low 1–4 kHz magnitude-squared coherence (~0.005–0.03), suggesting a decorrelated bed; the presets use two almost-static independent streams from Farfield's existing crossfade mode as an approximation.

## Differences from existing Farfield Focus 21 presets

Farfield already has `focus-21.yaml` (measured tape) and `focus-21-mss.yaml` (measured MSS remaster), with different stated recording provenance, schedules and tonal arrangements. These three uploads are **additional, source-specific versions**, not replacements or evidence to change the fidelity of existing profiles. In particular the X27 beta centers differ from the established measured-tape 600/755/900 Hz grid.

## What is measured and what is provisional

- **Measured:** candidate per-ear carrier frequencies; approximate differences and polarity; occupancy across 60-second surveys; representative short-window carrier levels; observed continuum slopes; selected native-band stereo statistics.
- **Derived/approximated:** tone group reference levels and stochastic bed level, 10-minute steady hold, effective independent bed, and playback peak target.
- **Not established:** intentional design of all detected tones (particularly 60 Hz multiples); exact phase/oscillator dynamics; detailed modulation mechanisms or cue schedule; absolute production stems; agreement of a generated Farfield render with the source; whether all versions are perceptually identical.

## Proposed verification before maintainer merge

Use Farfield to render each YAML, then independently measure it against the *privately held* 20:00–22:00 source excerpt. Compare tonal frequency/level and signed ear assignments, band powers, noise slope, stereo coherence and time variation. Adjust only where source windows and held-out material justify changes. Keep all audio and private excerpts off GitHub. Both source and proposed rendering should be auditioned by the contributor. Until then these files remain `best-effort` and this PR stays Draft.

### Legal / scope

The repository contribution contains numerical measurements, new declarative recipes and prose only; no original or reconstructed audio, PCM samples or media excerpts. Focus-level labels describe program intent, not physiological measurements.
