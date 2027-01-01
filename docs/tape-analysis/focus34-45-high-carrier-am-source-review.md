# Focus 34–45: high-carrier / 42 Hz amplitude-modulation source re-audit

**Evidence:** X27-Intro-F34-45.mp3, private source. This technical report
contains frequency, amplitude and stereo-phase measurements only. The
original MP3 and no audio excerpt is included in the repository.

## Why the initial model was incorrect

The earlier source audit concentrated primarily on low-frequency carriers
and treated the 20:50–31:02 deeper section as extremely quiet, without
verified binaural pairs. A later independent Welch-band comparison of the
**native Farfield render** against the original discovered a >40 dB
excess in the native bass and a large missing 1–4 kHz source component.
The new scan therefore examined the 1–16 kHz range, with 12-second Hann
FFTs of both channels at the **original 44.1 kHz sampling rate**.

The source's deep section contains a large shared carrier centered near
**2,396.67 Hz**, about **−58.1 dBFS peak amplitude in each ear** over the
23:00–29:00 stable section, with ~**3° interaural phase difference**.
The most prominent symmetric sidebands are approximately **2,354.67 Hz**
and **2,438.67 Hz**, each ~**10.0 dB below** the carrier. The sideband
complex-product phase closure relative to twice the carrier phase is
**+1.34° left and +1.41° right** in a detailed 25:00–25:12 window.
That symmetric frequency spacing plus near-zero complex closure supports
**ordinary 42 Hz amplitude modulation**. It does **not** imply a 42 Hz
binaural difference; the main carrier and sidebands are effectively shared
between ears.

The matching near-mono odd harmonic series is measurable at:

| Line | L dBFS amplitude | R dBFS amplitude | Comment |
| --- | ---: | ---: | --- |
| 2,396.67 Hz | −58.1 | −58.1 | Shared carrier (phase ~+3°) |
| 2,354.67 Hz | −68.2 | −67.8 | Lower 42 Hz AM sideband |
| 2,438.67 Hz | −68.2 | −67.8 | Upper 42 Hz AM sideband |
| 7,190.08 Hz | −92.2 | −88.3 | ~third harmonic; right stronger |
| 11,983.50 Hz | −98.5 | −95.0 | ~fifth harmonic; right stronger |

The narrow main carrier is also present by 16:00 (approximately −64 dBFS
in a 12-second spectrum), stabilizes around 21–30 minutes, then fades
markedly after ~31 minutes and becomes undetectable by ~39 minutes. Thus,
**the acoustic entrance may precede the later full Focus-level narration**;
the sustained candidate represents a stable body, not the entire intro.

The earlier narrow ~1.43 kHz source components were far weaker and did not
justify assuming the overall deeper section was noise-only. The deep-body
**20–1000 Hz power is around −102 dBFS**, but the 1–4 kHz band is around
−58.5 dBFS because of the carrier. The high source bands 4–8/8–16 kHz
are around −92 dBFS from harmonics plus residual processing/noise.

## Synthetic interpretation and limits

The revised `presets/focus-34-45.yaml` contains exactly one representative
stationary arrangement: a **mono 2396.667 Hz carrier with 42.0 Hz tremolo**,
a much quieter 7,190 Hz and 11,983.335 Hz shared harmonic approximation,
and low-level band-shaped independent stereo ambience. Under Farfield's
sinusoidal, positive-envelope tremolo law, a depth of **0.78** yields an
expected sideband-to-carrier amplitude ratio of approximately −10 dB.
This is an engineering model, **not proof of the original source code**.

For a conventional intensity-modulated sinusoid, phase closure near zero
is a useful distinguishing clue versus simple sinusoidal frequency
modulation, but dynamics, noise, mixtures and compression can distort
these diagnostics. A source file title is not an experimental validation
of a unique physiological state. The 2.4 kHz main tone is **above the
traditional binaural-fusion ceiling**, so the renderer must allow it only
as a shared mono voice below Nyquist; independent ear-specific binaural
voices must retain their existing 1500 Hz maximum.

The public audition version is intentionally louder than the extremely
quiet recorded section, because the user is reviewing from a phone.
Absolute source playback level, long-term modulation phase, narration,
and all original mixed content remain unverified. Subsequent native
source-to-render held-out comparisons and personal listening are required
before this Draft PR can be considered for merging.
