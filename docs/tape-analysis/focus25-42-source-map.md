# Farfield source-only acoustic map — Focus 25, 27, 34/35, 34–45 and 42

**Research stage:** Source-backed frequency and transition observations, not production-quality synthesis presets.

**Scope:** Ten original stereo MP3 files (nine unique decoded waveforms); 16-second acoustic windows across each entire recording, refined transition windows and independent 30-second stereo-band checks. **No source audio is included here.**

## Estimated acoustic transitions (not spoken Focus announcements)

| Focus | Recording | New acoustic body appears | Returns/changes toward exit | Evidence quality |
|---|---|---|---|---|
| F25 | LL Intro | **14:48–15:00** | 36:36–36:52 | High acoustic; no narration verification |
| F25 | LLV Free Flow | **14:56–15:08** | 36:36–36:52 | High acoustic; no narration verification |
| F27 | SLI Free Flow | **12:12–12:24** | 40:16–40:40 | High acoustic; direct distinct family |
| F27 | LL Free Flow | **15:28–15:40** | 36:52–37:04 | High crossover; medium F27-specific evidence |
| F27 | LLV Intro | **15:20–15:32** | 36:48–37:00 | High crossover; weak F27-specific evidence |
| F34–35 | SLIIV Reset | **20:40–20:50** | 30:50–31:10 | High attenuation change; mechanism unresolved |
| F34–35 | SLIIV Reset Freeflow | **15:18–15:30** | 43:36–43:50 | High attenuation change; carrier intent unresolved |
| F34–35 | X27 Free Flow | **15:18–15:30** | 43:36–43:50 | Exact duplicate decoded signal; not new evidence |
| F34–45 | X27 Intro | **20:50–21:02** | 31:02–31:16 | High attenuation change; faint peaks not classified as beat oscillators |
| F42 | SLIV Intro | **16:32–16:48** | 36:12–36:40 | High acoustic; no narration verification |

Timestamps indicate bounded **acoustic signal changes** on the decoded MP3 timeline. They do not establish when a guide declares a Focus level, and cannot demonstrate a neurological or experiential state. The first time is the earliest reliable post-transition FFT/RMS window; the actual processing boundary may be within roughly one window length (4–20 seconds).

## Signal families and important differences

| Focus | Variant or evidence | Beat/modulation difference | Observed frequencies / structure | Classification |
|---|---|---|---|---|
| F25 | Both LL variants | 0.75 Hz | ≈49.74 L / 50.49 R | Inherited (F21 and F23); Source-measured |
| F25 | Both LL variants | ~4.0 Hz | ≈597.94/601.94; ≈752.9/756.9; ≈897.9/901.9 (L/R) | Inherited F23 high family; Source-measured |
| F25 | Both LL variants | ~4.0 Hz | ≈501.94 L / 505.94 R (LLV ≈502.0 / 506.0) | Characteristic increase vs F23; Source-measured in multiple held-out windows |
| F27 | SLI, LL, LLV | ~4.0 Hz | ≈597.94/601.94; 752.9/756.9; 897.9/901.9 (L/R) | Inherited F23 family; Source-measured |
| F27 | SLI, LL, LLV | ~4.0 Hz | ≈501.94 L / 505.94 R | Inherited F25 characteristic; Source-measured |
| F27 | SLI strongest | ~4.0 Hz | ≈397.94 L / 401.94 R | F27-associated extra pair; Source-measured |
| F27 | SLI strongest | ~1.5 Hz | ≈199.22 L / 200.73 R | Possible additional F27-associated pair; Source-measured but occupancy varies |
| F34–35 | SLIIV Reset Freeflow = X27 Free Flow | Not a binaural beat | ≈60.25 Hz harmonic fundamental; ≈180.76, 301.27, 421.78, 542.29, 662.80, 783.31 Hz, etc. | Distinct F34–35 free-flow audio feature; Source-measured harmonic sequence |
| F34–35 | SLIIV Reset | No verified pair | Deep body ~74.5 dBFS total RMS; weak spectral content | Quiet sustained stage; Source-measured |
| F34–45 | X27 Intro | No verified pair | Faint clusters ≈1432.8, 1434.3, 1437.3, 1441.8 Hz | Unresolved 1.43 kHz pattern; Source-measured low absolute amplitude |
| F42 | SLIV Intro | 0 Hz L/R difference | 42.000 Hz shared L+R | Distinctive shared tone; Source-measured |
| F42 | SLIV Intro | 4.0 Hz | 200 L/204 R; 254 L/250 R; 300 L/304 R | Different carrier polarity within group; Source-measured |
| F42 | SLIV Intro | 3.0 Hz | 435 L/432 R; 867 L/864 R; 1299 L/1296 R | Distinct higher stack; Source-measured |
| F42 | SLIV Intro | ≈7.5 Hz within-ear | ≈396.25 and ≈403.75 Hz in both ears | Monaural/within-ear component; Source-measured |

### Lineage control: F21 → F23 → F25 → F27

The previously measured original-tape Focus 21 deep section has 16 Hz L/R pairs centered at 600, 755 and 900 Hz. The previously supplied F23 sources show approximately 4 Hz L/R differences near these **same carrier centers**. Both new F25 recordings retain that F23-like triad and add a relatively strong balanced 502/506 Hz pair. The F27 sources likewise retain the triad and 502/506 Hz, but introduce 398/402 Hz more strongly in SLI, with a possible 199/200.7 Hz lower pair in that variant. This is a source-specific lineage observation, **not** a claim that one carrier or beat universally equals a Focus state.

### F34–35 is not two independent 54-minute recordings

The SLIIV Reset Freeflow and X27 Free Flow files have **different original MP3 file SHA-256 hashes** but their decoded, complete stereo float32 streams are **sample-for-sample identical** across 287,122,176 individual channel samples. Decoded PCM SHA-256 for both: `da1efbe07af0724594ca20d713d59a8dad6ee871424ff1a54fcd3626fb06ae5c`. Do not count this as cross-version corroboration.

The long Free Flow deep section starts with a large level drop around **15:18**, settling around **−55.7 dBFS RMS**. A narrow set of tones follows an odd-harmonic series with a fitted fundamental close to **60.253 Hz** (60.25, 180.76, 301.27, 421.78, 542.29, 662.80, 783.31 Hz, etc.) and strong right-channel asymmetry. Treat these as **harmonics of one repeating structure**, not seven independent binaural beat generators. Its precise source, including possible recording-chain artifacts, is not established.

The shorter Reset file enters a **much quieter** core around **20:40**, ≈−74.5 dBFS RMS. The X27 Intro F34–45 file falls to ≈−58.5 dBFS around **20:50**; weak ~1.43 kHz lines in that section are only around −120 dBFS and not independently verified as deliberately generated carriers. The two quiet variants differ in high-band coherence and should not be collapsed into one profile.

An independent Monroe Institute account describes reaching Focus 34/35 as involving an unusual **lack of sound**, sometimes with cricket-like sounds. This is a **qualitative external consistency check**, not a source for the numeric frequencies or the claim of any exact waveform. Source: https://www.monroeinstitute.org/blogs/blog/how-i-perceive-the-gathering

### F42 — an important time-dependent phase pattern

The SLIV F42 recording shifts near **16:32–16:48** into a new arrangement containing a strong **shared 42.000 Hz L/R tone** (it is **not** a 42 Hz binaural difference), three ~4 Hz pairs (200/204, 254/250, 300/304 Hz) and a ~3 Hz higher harmonic-like triad (435/432, 867/864, 1299/1296 Hz). A pair of tones around 396.25/403.75 Hz occurs **in each ear**, so that 7.5 Hz spacing is a *within-ear* observation, not automatically a binaural beat.

More importantly, the stereo high-frequency bed is **not stationary**. Source windows show near-positive L/R correlation around 18–19 minutes, near-negative correlation around 20–28½ minutes, and further transitions around 29–36 minutes. A single static-polarity bed would misrepresent it.

## Independent held-out stereo checks

| Recording | Window | 4–8 kHz signed L/R correlation | 8–16 kHz signed L/R correlation | 8–16 kHz L−R (dB) |
|---|---:|---:|---:|---:|
| F23 LL Intro | 22:00 | +0.043 | +0.887 | -2.40 |
| F23 LL Intro | 25:00 | +0.052 | +0.887 | -2.40 |
| F25 LL Intro | 21:00 | +0.223 | +0.786 | -1.08 |
| F25 LL Intro | 25:00 | +0.265 | +0.785 | -1.05 |
| F25 LLV Free Flow | 21:00 | +0.223 | +0.875 | -2.15 |
| F25 LLV Free Flow | 25:00 | +0.264 | +0.872 | -2.15 |
| F27 SLI Free Flow | 25:00 | +0.036 | +0.786 | +0.42 |
| F27 LL Free Flow | 22:00 | +0.048 | +0.887 | -2.23 |
| F27 LL Free Flow | 25:00 | +0.042 | +0.887 | -2.23 |
| F27 LL Free Flow | 33:00 | +0.043 | +0.887 | -2.21 |
| F27 LLV Intro | 22:00 | +0.051 | +0.881 | -2.24 |
| F27 LLV Intro | 25:00 | +0.042 | +0.881 | -2.23 |
| F27 LLV Intro | 33:00 | +0.042 | +0.881 | -2.24 |
| F34-35 SLIIV Reset | 22:00 | +0.160 | +0.028 | -0.03 |
| F34-35 SLIIV Reset | 25:00 | +0.169 | +0.026 | -0.02 |
| F34-35 SLIIV Reset Freeflow | 22:00 | +0.193 | +0.848 | +0.68 |
| F34-35 SLIIV Reset Freeflow | 25:00 | +0.193 | +0.848 | +0.70 |
| F34-35 SLIIV Reset Freeflow | 33:00 | +0.193 | +0.848 | +0.70 |
| F34-45 X27 Intro | 25:00 | +0.653 | +0.265 | -1.27 |
| F42 SLIV Intro | 21:00 | -0.997 | -0.976 | -0.00 |
| F42 SLIV Intro | 25:00 | -0.998 | -0.992 | +0.00 |
| F42 SLIV Intro | 29:00 | +0.696 | +0.822 | +0.14 |
| F42 SLIV Intro | 33:00 | +0.111 | +0.302 | +0.24 |

## Research quality and next work

1. **Stage identification:** use earlier-Focus fingerprints to identify inherited carrier families. The stage-inferred labels follow filenames, not verified timecoded narration.
2. **Mechanism identification:** harmonic trains, mono tones, signed stereo correlation, per-ear amplitudes, FM/AM sidebands, and FFT peaks require separate hypotheses. Do not model everything as binaural pairs.
3. **Held-out reconstruction:** Farfield native renders must be compared against *different* post-entry source windows, including relative phase, stereo covariance, and broadband spectrum. The present files are **analysis only** and should not be presented as full Focus-level presets yet.
4. **Missing evidence:** no F49 original was uploaded in this batch; there is no source-backed F49 frequency table.

## Reproducible source provenance

| Focus | Source recording | Decoded duration | SHA-256 of original MP3 |
|---|---|---|---|
| F25 | LL-Intro-F25.mp3 | 45:16 | `926f6bdcbe1daa350d270a6d81f1a779749cf0b74557fd64650a8bea04844825` |
| F25 | LLV-Free-Flow-F25.mp3 | 45:09 | `ac8c318afd47eb156374b151d4bd87406414555151b748bda08068d1fa02f1f1` |
| F27 | SLI-Free-Flow-F27.mp3 | 45:38 | `2e2c60e68d4646bad5e95047b8bdb73df188f3b159c021cac551cb6e374e4480` |
| F27 | LL-Free-Flow-F27.mp3 | 45:02 | `a26f7c130a334c8441d6513cb3268c0aefe767449b6e1d24b804f669f15a7dc2` |
| F27 | LLV-Intro-F27.mp3 | 44:55 | `36ef6c8f45a973dc54f77aec2f4f4f3f1388e2884a2a85d6cd8fae8aaa3bdd75` |
| F34-35 | SLIIV-Reset-F34-F35.mp3 | 39:07 | `245a709c98989937b5ab70d9bec45206d6025e6d34c331f85e57cfcffb9976cc` |
| F34-35 | SLIIV-Reset-Freeflow-34-35.mp3 | 54:19 | `5c68e7acf3832dd97e0206f891812a358d73d91d56ba965ee8c1a6594a6ebbdc` |
| F34-35 | X27-Free-Flow-34-35.mp3 | 54:19 | `dbce8f6d83f647f4a4d792b67c64b1a6188aa5571fc020585bbe41bb908dd105` |
| F34-45 | X27-Intro-F34-45.mp3 | 39:24 | `8c714729970371eb10f954b581121f1a033afa7da73e6e8ffb74ce3e2d3ae5d0` |
| F42 | SLIV-Intro-F42-(Visit-AC-&-Sirius).mp3 | 49:20 | `f4ed622ee48a4e3ff6fc748a8c12951fdf9f89966ba60405de52ca37f8212247` |

## Supporting files

- `focus25_42_source_safe_summary.json`: structured stage claims, evidence, signed stereo statistics, F42 phase sequence, hashes.
- `focus25_42_acoustic_transitions.csv`: separate per-recording acoustic entry and exit ranges.
- `focus25_42_carrier_families.csv`: source-measured lines and provenance/confidence labels.
- `focus25_42_minute_census.csv`: 16-second/minute source acoustic lineage scores, not neurological diagnoses.
- `focus25_42_stereo_validation.csv`: independent 30-second window spectral covariances and per-ear level ratios.
- `scan_focus_audio.py`: portable source-only acoustic analysis CLI (no source audio exported).

### Reference links

- Farfield upstream measured Focus 21: https://github.com/txus/farfield/blob/main/presets/focus-21.yaml
- Existing best-effort Focus 23: https://github.com/txus/farfield/pull/4
- Monroe description of Focus labels: https://www.monroeinstituteuk.org/focus-levels/
- Monroe qualitative Focus 34/35 silence: https://www.monroeinstitute.org/blogs/blog/how-i-perceive-the-gathering

**Copyright/privacy:** All original stereo MP3 sources remain private. This report contains numerical frequencies, timing and derived statistics only.
