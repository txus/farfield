# Farfield Focus-Level Reverse Engineering — Repeatable Project Protocol

**Status:** Project working method; applies to each future Focus 23, 25, 27, 34–35, 34–45, 42, and 49 recording batch. Store this document with the Farfield work and reuse it at the start of each analysis. It is not a claim that a Focus level has one universal acoustic fingerprint.

## Source integrity and labels

1. Preserve the complete original recordings locally and read-only. Record source SHA-256, codec, sample rate, stereo order, duration, and decoder provenance. Never upload recordings, PCM, excerpts, residuals, stems, or generated auditions to a public GitHub PR.
2. Map the **entire audio timeline** before identifying the target Focus body. Start with **timestamped narration**, noting every level entry, preparation, transition, and return. Use user-provided timestamps as externally supplied narration annotations; confirm acoustic changes independently. If transcription is unreliable, say so, rely on confirmed annotations, and do not invent transcript text.
3. For guided *Lifeline F23*, the user confirmed **LL Intro F23 begins at 18:55 (1,135 s)** and **LL Free Flow F23 begins at 16:40 (1,000 s)**. These refer to decoded audio starting at zero. They are not spectral or neural measurements. Change/append timestamps for each new source, never copy them across titles.
4. Prioritize the later target section (usually the middle-to-last two-thirds) and exclude the final waking/exit material. Do **not** assume that every early carrier in a program is the named target level.

## Known-Focus fingerprint matching before new parameter fitting

5. Extract fingerprints of *all applicable earlier* Farfield profiles: original-tape and MSS Focus 10, 12, 15, 18, 21 and other verified source-specific profiles. Keep **production lineage/provenance** separate (different releases may have different carrier grids and stereo processing). Measure a few controlled Farfield renders with the same estimator as the source when useful.
6. Screen complete recordings in bounded, overlapping windows for L/R tonal lines, signed ear polarity, frequency differences, persistence, phase, modulation, continuum and stereo. Compare **simultaneously present pairs and layered arrangements**, not one frequency in isolation; chart window-by-window matches to earlier recipes, changed/new components, and unresolved mixtures.
7. Verify target transitions in both narrator timing and acoustics. Audio may change before the spoken level cue; keep onset, settling, and return as intervals. Score earlier-Focus similarity independently of the intended Focus label. Existing Focus 21 tape already contains a ~0.75 Hz pair; its presence in F23 does not prove a new F23 recipe.

## Source-model identification

8. Select multiple *nonoverlapping* low-speech/low-music windows **after** confirmed target entry, plus controls just before entry and after return. Document objective selection, exclusions, sample indices, actual rates, and all windows used for fitting versus independent validation. Use short windows to find changes, long coherent windows to resolve close tonal lines; bin spacing is not the same as independent frequency precision.
9. Fit candidate frequencies and drift at native/appropriately antialiased rate, measure channel-specific levels and complex projections; resolve weak carriers and overlapping lines with a joint fit. Distinguish L/R carrier pairs from mono tones, music, electrical hum, phase modulation, amplitude modulation, stereo pan, and intermodulation sidebands. A peak is **not automatically a deliberately generated oscillator**.
10. Test modulation with independent controls: complex mid/side sideband symmetry (`M=(L+R)/2, S=(L-R)/2`), per-ear spectra, actual phase/depth/ILD trajectories, appropriate nonlinear corrections and low-SNR limits. No forced SAM/gamma or binaural beat claim from a single envelope peak. Explicit unknown/not-supported verdicts are acceptable.
11. Track occupancy, drift, and relative amplitude through the target section. A line detected only in a minority of windows, or music/harmonic candidates that rise and fade together, must **not** be represented as a permanent Focus stimulus unless documented as an arrangement.
12. For F23 specifically, the ~199.2 Hz LEFT component becomes persistent in the post-entry core; the ~200.7 Hz RIGHT candidate is not consistently detected (especially in Free Flow), so treating it as a continuous ~1.5 Hz binaural pair is unsupported. Source 110/220 Hz peaks are synchronized and time-varying across recordings and may be musical/harmonic content. Do not make them permanent oscillator layers by default. The 60/120 Hz family may be recording-chain hum; test before inclusion.

## Reconstruction and validation

13. Produce **source-specific** Farfield `best-effort` YAML(s), never overwrite measured-tape/MSS presets. The YAML is a clearly defined steady hold unless entry/exit automation has been measured. Prefer supported existing DSP; add new opt-in engine features only if independently justified and backward compatible.
14. Use a measured tonal and *line-masked* continuum recipe, source-supported stereo and envelope motion, and explicit output-level calibration. Do not silently normalize component stems independently. Record all seed and linked gain changes. Distinguish absolute source levels from relative YAML group levels.
15. **Render the actual final YAML with Farfield**, then remeasure the exported WAV using the same estimator and source windows. Compare carrier frequencies and relative levels, L/R polarity, beat/modulation mechanism, spectral sidebands, low/high band-integrated power, stereo correlation/coherence/phase, slow RMS envelopes, and genuine 60–120 s continuous behavior. Reject obviously wrong listening comparisons even if a few spectral averages match.
16. Hold out at least one source window not used for fitting. Check more than one random seed if using procedural beds. Random-noise sample identity is not expected; statistical and perceptual agreement remain separate claims. Produce local generated-only auditions and matched-level source/render pairs for the user's listening review.
17. Do not call a profile measured/accepted solely because it loads, tests pass, or a fitted render agrees with its own parameters. Explicitly label **measured source facts**, **estimated/conditional mechanisms**, **synthesis approximations**, **omissions**, and **user narration cues**.

## Efficiency and resources

18. Cache decoder outputs and source features with original hash, analysis configuration, and *working-code digest* (including uncommitted changes). Keep a persistent resume/checkpoint, commands log, and a compact evidence manifest. Do not repeatedly transcribe, re-decode, or rescan unaffected windows.
19. Run one significant numerical job at a time, with BLAS/OpenMP threads set to 1 and at most two allowed CPUs where practical. Avoid full-length direct cross-correlations and giant in-memory multi-hour audio buffers. Prefer bounded-window FFTs, independent short calibrations, and streaming export for long sessions.
20. When analysis reveals a mismatch, correct the isolated measured source-model issue rather than tweaking all controls until an aggregate number appears close. Retain earlier evidence as history but mark it superseded.

## GitHub contribution policy

21. Submit one **Draft** upstream PR per genuinely missing Focus level, from a separate branch rooted in upstream main, containing source-safe measurement JSON, concise reports, reproducible scripts, YAML, opt-in DSP changes and focused tests. Reuse shared engine changes via dependency/rebase, not duplicated feature implementations. Existing Focus 21 already has measured tape and MSS presets: its exploratory PR #3 was closed, with evidence preserved.
22. Before any commit/push, scan exact staged content for proprietary recording bytes, audio snippets, waveform arrays, local absolute paths, secrets, base64 encoded audio, `.farfield-work`, temporary decodes and license issues. Do not include full lyrics/transcripts in public PRs. Numerical source summaries are preferable to reversible per-sample transforms.
23. Keep each PR in **Draft** until the user can listen and a real Farfield source-vs-render comparison supports its scope. Do not merge or promote fidelity without the owner's review. Report the PR link, exact commit, reproducible commands, private listening paths, and remaining uncertainty.

## Standard batch handoff

For each recording supply and save: source manifest → timecoded level timeline → known-prior-level comparison → stable post-entry windows → source-model evidence and controls → complete candidate YAML → actual Farfield source/render measurements → independent held-out and listening artifacts → source-safe PR and Draft URL. Publish a concise final table noting what was **verified**, **provisional**, and **not done**.
