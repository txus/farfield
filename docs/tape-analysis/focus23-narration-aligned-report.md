# Focus 23 — narration-aligned re-assessment of two Lifeline recordings

> **30 December update.** See the [longer right-channel check](focus23-right-carrier.md) and [held-out bass and upper-band trial](focus23-calibration-trial.md) before interpreting the original screening counts and levels.

> **Update, 25 December 2026.** The listener’s time references still apply. The [later analysis](focus23-editions.md)
> uses 20-second windows and distinguishes the fading 198/202 Hz pair
> from higher pairs with similar gaps. Its counts use a different window
> length and threshold rule from this overlapping screen.

**Status:** Source-derived temporal screening; the existing F23 YAML presets are **not yet independently source-to-render validated**. The narrator timestamps below were provided by the listener. They identify intended Focus 23 entry, not an independently measured EEG or cognitive state.

## Source identity and known entry points

| Recording | Original SHA-256 | Narration-confirmed F23 entry | Decoded duration |
| --- | --- | --- | --- |
| LL Intro F23 | `01450308235e72c263d0da9727ef6900ccb9f6657dcc493d2b34f2e4e68428a6` | **18:55 (1135 s)** | 45:27.3 |
| LL Free Flow F23 | `59a89fb198671789487f35ff2011d6b629e01731006303685db972512bf4ee78` | **16:40 (1000 s)** | 44:28.2 |

The recordings were screened independently at their decoded source timelines. A previously prepared private copy, anti-aliased to 4 kHz stereo, was analyzed with 45-second Hann windows on 15-second hops. These overlap and are **not statistically independent**. Local-tone presence is a screening condition: at least 12 dB above the nearby amplitude spectrum and at least -68 dBFS peak, with +/-0.13 Hz search tolerance. It is not a calibrated detection probability. The full per-window private timeline and a compact public summary are retained separately.

## Earlier-focus controls versus the narration-backed core

Prior-Focus labels below describe **acoustic-family resemblance**, not a claim that one frequency uniquely identifies a consciousness state. In particular, Farfield's existing measured `focus-21.yaml` contains a ~49.75/50.50 Hz **0.75 Hz pair** and additional delta/theta pairs.

| Measured family | LL Intro opening / preparation | LL Intro F23 core | LL Free Flow opening / preparation | LL Free Flow F23 core |
| --- | --- | --- | --- | --- |
| Earlier ~198/202 Hz theta pair (both ears) | 42/64 windows | **0/62** | 37/55 | **0/71** |
| ~49.75/50.50 Hz lower pair (both ears) | 46/64 | 62/62 | 42/55 | 23/71 |
| New candidate ~199.2 Hz LEFT line | 0/64 | 62/62 | 0/55 | 71/71 |
| Proposed ~200.7 Hz RIGHT member | no persistent detection | 13/62 | no persistent detection | **0/71** |

The core counts combine the `early_focus23` and `focus23_candidate_body` screening stages. They indicate **which spectral components recur in the announced section**, not whether any is a separate deliberately generated oscillator. The 0.75 Hz pair is not newly discovered Focus 23 machinery: it is already present in Focus 21-related earlier material. The distinctive post-entry ~199.2 Hz left line is not paired reliably enough with ~200.7 Hz right to establish a persistent ~1.5 Hz binaural beat in either program, particularly not in Free Flow.

## Audio changes begin around, and sometimes precede, the narration

The earlier 4 Hz pair becomes weak well **before** the announced F23 entry. A ~199.2 Hz left-channel line also appears before the F23 announcement in Intro (briefly from approximately 16:00 and then more persistently around 18:15), while its Free Flow version becomes sustained around 16:30, near the 16:40 cue. Therefore, acoustic changes cannot be naively assigned to a single exact narrator-announced second: these programs appear to have staged transitions and lead-in material. A reappearance of earlier ~4 Hz features around approximately 35:45–36:00 is a **possible** return-stage cue, not narrator-verified return timing.

## Recurrent 110 Hz production structure — cross-recording alignment

A pair of closely spaced ~110 Hz lines, with possible ~220 Hz related products, enters and leaves the source mix rather than remaining on continuously. The measured 110 Hz spectral-contrast curves exhibit similar schedules in both recordings after shifting Intro approximately **120–135 seconds later** relative to Free Flow:

- Overlapping 15-second-hop comparison at +120 s: four left/right 110 Hz features have correlation approximately **0.80–0.93** across 61 aligned windows. These overlapping windows cannot be treated as independent measurements.
- Nonoverlapping 45-second-window comparison at +135 s: four corresponding correlations approximately **0.82–0.95** across 20 aligned windows.

The 135 s offset is also the difference between the user-supplied narration times. This supports a **shared timed pattern**, but does **not** establish whether it is a binaural stimulus, a common musical cue, or another reused production layer. It does not justify making 110/220 Hz components continuous in a steady-state reconstruction.

## Required profile corrections and gates

1. **Do not identify the 0.75 Hz pair as unique to F23**; distinguish it from inherited F21-style structure.
2. **Do not call the 199.2/200.7 Hz pair stable in Free Flow**, where its right member is not detected in these announced-core windows. In Intro, right-side occupancy is limited and its interpretation remains conditional.
3. **Treat 110/220 Hz lines as time-varying unresolved program material** until controlled harmonic/modulation fitting and speech/music discrimination support an oscillator model.
4. Preserve both recordings as separately produced variants. Do not infer a universal F23 signature from the shared label.
5. Fit representative low-narration post-entry windows and validate the *actual Farfield renders* against unseen source windows. The previous 10-minute YAMLs and their bed/texture/output gains remain provisional arrangements. Do not promote beyond `best-effort` or claim the reconstruction is source-matched until that loop closes.
6. For future files, first locate narration-based changes where possible, then compare full-track windows against **all available earlier Farfield preset fingerprints**, including multiple simultaneously present carrier pairs, ear polarity, modulation, and stereo/noise behavior. A frequency match alone is insufficient; use model comparisons and explicit unknown/unmatched states.

This analysis contains only numerical results and timing annotations. Source MP3s, PCM, transcripts, excerpts, and generated listening WAVs remain private. The `README FIRST.pdf` supplied by the user describes a separate creator's experimental PCC signal series; its general system-identification advice is relevant, but its M-series session schedule must not be copied onto these Lifeline recordings.
