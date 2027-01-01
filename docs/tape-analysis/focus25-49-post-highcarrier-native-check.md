# Native Farfield post-highcarrier verification — 2026-12-24

**Status: preliminary.** The analysis uses native 60-second WAVs from the successful GitHub Actions [six-preset run](https://github.com/txus/farfield/actions/runs/51675269669) at commit `e79ece91c20058a55742cb3b72aabae76bdcaf59`. The six profiles already contain the newly identified F25 AM36, F27 AM42, F34–35 FM-like, F34–45 AM42, F42 opposite-ear, and F49 opposite-ear high-frequency components. **These are not final source-matched recreations.**

The 13 comparison windows, sources, filters and the numeric L/R statistics are in [`focus25-49-post-highcarrier-native-check.json`](focus25-49-post-highcarrier-native-check.json). Only aggregate frequency powers and covariance are included; no source audio. Reference windows lie after independently detected acoustic transitions. Compare each native WAV with the private source under a **single stereo-linked RMS gain**; the output does not certify absolute playback levels.

| Preset | 4–8 kHz native-minus-source range (dB) | 8–16 kHz range (dB) | Main remaining limitation |
| --- | ---: | ---: | --- |
| `focus-25` | -3.4 to +2.6 | -8.0 to -4.9 | Good 4–8k fit; upper 8–16k still weak. Added ~2015.8 Hz mono AM36 carrier is ~8 dB quieter than its two source examples. Follow-up YAML raises it. |
| `focus-27` | -3.4 to +1.7 | -12.7 to -5.9 | Good/moderate 4–8k fit; upper 8–16k too quiet. Added ~2396.8 Hz mono AM42 carrier is ~9–11 dB too quiet versus the three source examples. Follow-up YAML raises it. |
| `focus-34-35` | -42.9 to -39.2 | -49.2 to -47.9 | Large 4–16k difference. Source has an additional narrow ~15,800 Hz line (unknown purpose). Do not force it into a claimed entrainment profile solely to improve metrics. Long Free Flow also differs from shorter Reset. |
| `focus-34-45` | +3.4 to +4.3 | +0.4 to +1.1 | Big improvement over initial noise-only model. Source ~2396.67 ±42Hz component is now synthesized with correct frequency; highbands close under this estimator. Lower frequencies still differ. |
| `focus-42` | -10.6 to +11.5 | -9.4 to +10.8 | Signed correlation and phase sequence qualitatively reproduced, but segment-specific 4–16k band powers differ markedly. 60s preview compresses full stage schedule. |
| `focus-49` | +1.7 to +9.4 | +2.7 to +12.3 | Near-mono stereo correlation matches reasonably; source variants have different broadband balances. One common hold cannot match both without variation. |

## Carrier-level cross-check: corrected source measurements

Native 12-second Hann FFT amplitudes were compared with 12-second source windows around prominent high carriers; values are individual coherent peak levels in dBFS **before** per-comparison linked loudness adjustment. The F25/F27 high groups are lower than the source at the measured highcarrier bands while total program RMS is comparable. The follow-up values target a group-wise median across sources without treating one release as a universal recipe.

| Focus | Frequency | Source carrier L/R dBFS across variants | Native carrier L/R dBFS | Action |
| --- | ---: | --- | --- | --- |
| F25 | ~2015.8 Hz | LL Intro −62.6/−59.7; LLV FF −64.6/−60.8 | −71.2/−69.0 | Raise group by +8.2 dB, increase right advantage by 1.2 dB L/R differential; pending render confirmation. |
| F27 | ~2396.8 Hz | SLI −60.9/−66.6; LL −61.8/−57.8; LLV −64.2/−60.4 | −70.8/−71.0 | Raise group +9.8 dB, slight +1.6 dB right tilt. The sources disagree strongly on ear balance. |
| F34–35 long FF | ~2407 Hz | −55.7/−56.2 | −32.8/−32.8 | Since a −21 dB linked comparison gain is required, highcarrier level is near source after adjustment. Sideband phase closure source +177° /native +180° supports **FM-like** model; the other high-frequency material is incomplete. |
| F34–45 | ~2396.67 Hz | −58.1/−58.1 | −36.5/−36.5 | After ~−20 dB linked gain this is within ~2 dB; ±42Hz AM sidebands ~−10 dB relative source and native, phase closure ~0°. |

## Remaining scientific controls

- Source recordings may contain speech, music, production artifacts or mastering signals. Shared high-frequency oscillators, sidebands and odd harmonics are **not** automatically intentional neural entrainment.
- Hann/Welch bandpower depends on spectral window and filter convention. Future acceptance requires a second filter/window estimator and held-out time windows.
- Do not treat high opposite-ear 42/49 Hz differences above 1.5 kHz as verified fused binaural beats.
- F34–35 short Reset is materially different from long Free Flow; the single representative intentionally selects long Free Flow.
- Full repository CI and headphone listening approval are independent gates. Keep the PR Draft.
