# Focus 23: matched carrier centers against Focus 21's measured deep beta grid

> **Update, 25 December 2026.** The [edition comparison](focus23-editions.md) adds a weaker pair near
> 504 Hz and a separate Voyager control. The 600/755/900 Hz shift below
> describes the two Lifeline tracks. It cannot identify Focus 23 across editions.

**Research status:** independently verified acoustic frequency comparison, not a finalized Focus 23 synthesis claim. The original user-provided recordings are private and are not attached or committed.

## Frequency reuse with a different interaural difference

The existing Farfield measured original-tape Focus 21 preset contains a deep 16 Hz beta triad with nominal centers at **600, 755 and 900 Hz**:

| Carrier center | Focus 21 tape pair L/R | F21 beat | LL Intro F23 late-source pair L/R | F23 approximate beat |
|---|---|---:|---|---:|
| 600 Hz | 592 / 608 Hz | 16 Hz | 597.9167 / 601.9167 Hz | 4.0000 Hz |
| 755 Hz | 747 / 763 Hz | 16 Hz | 752.8917 / 756.8917 Hz | 4.0000 Hz |
| 900 Hz | 892 / 908 Hz | 16 Hz | 897.8750 / 901.8750 Hz | 4.0000 Hz |

These center frequencies align to **within 0.125 Hz** in LL Intro (centers 599.9167, 754.8917, 899.8750 Hz). LL Free Flow fits also align near 600, 755 and 900 Hz, but the corresponding right-ear members become weak or disappear in held-out windows; treat a continuous 4 Hz binaural interpretation of that recording as **provisional**.

This is a *more discriminative cross-Focus observation* than simply finding the shared ~0.75 Hz low pair. It is evidence that corresponding carrier **centers** occur with different measured L/R separations, not proof of original oscillator intent, causation, unique brainwave entrainment or production process.

## Timeline check against verified narration

Original private MP3s were screened with **30-second Hann FFT windows every 15 seconds**, using three measured left/right pairs in both candidate families and taking their median peak level. The older reference family is the F21 original-tape 16 Hz grid; the newer family is the 4 Hz upper-carrier grid reported above. The comparison does not use synthesized audio.

| Recording | Earlier window showing F21-like 16 Hz dominance | First 30 s window where upper 4 Hz family exceeded old family by ≥5 dB | Listener-confirmed spoken F23 entry |
|---|---|---|---|
| LL Intro | 15:00 start, old exceeds new by 12.4 dB | **15:30–16:00**, new exceeds old by 13.8 dB | **18:55** |
| LL Free Flow | 13:00 start, old exceeds new by 26.3 dB | **15:30–16:00**, new exceeds old by 14.3 dB | **16:40** |

**The acoustic crossover precedes both narration-confirmed announcements.** The full switch is not known to occur precisely at 15:30: these are overlapping 30-second windows and the ±5 dB criterion is deliberately exploratory. The different narration offsets and the coincident rough acoustic schedule could reflect program structure, reused beds or a transition arranged ahead of the spoken cue. It does **not** justify moving either confirmed narration marker.

## Consequences for Farfield

1. The F23 core is not described fully by a 49.75/50.50 Hz low pair and a weak ~199.2/200.7 Hz candidate. The 600/755/900 Hz family is a robust additional source feature (with meaningful differences in Free Flow ear stability), and the actual current F23 YAMLs do not yet implement it natively.
2. In the earlier F21-like stage, the same center grid can support ~16 Hz differences; in the later section it supports ~4 Hz in the cleanest LL Intro windows. That pattern is more diagnostic of stage change than any one beat value in isolation.
3. High-band stereo noise and other production effects remain separate from the carrier-family change. The additional generated A/B postprocessor is an experiment, not a built-in Farfield YAML mode.
4. Maintain both narration entry markers and the frequency-based transition markers as **different kinds of evidence** for future reverse engineering.

### Source-safe provenance

Original measured Focus 21 source profile: [`presets/focus-21.yaml`](https://github.com/txus/farfield/blob/main/presets/focus-21.yaml). F23 draft: [PR #4](https://github.com/txus/farfield/pull/4). The quantitative carrier timing check was produced from the user-supplied private F23 MP3s with 30 s native-rate Hann spectra and ±0.8 Hz peak searches. No original audio, quoted narration or decoded PCM is stored here.
