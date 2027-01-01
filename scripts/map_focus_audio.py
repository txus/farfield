#!/usr/bin/env python3
"""Source-safe stereo fingerprint survey for Focus-level audio research.

This tool does NOT classify consciousness or prove a signal's synthesis
mechanism. It measures candidate narrow frequency lines, known-prior
left/right configurations, RMS, and signed stereo covariance in sliding
windows. It writes numerical JSON only, never WAV/MP3 or decoded PCM.

Usage:
    python scripts/map_focus_audio.py /private/original.mp3 \
        --label 'F27 LL Free Flow' --out /tmp/f27-measurements.json

Dependencies: numpy, scipy, soundfile (the same core stack as Farfield).
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import find_peaks, medfilt

try:
    from scripts._research_output import check_output, write_report
except ModuleNotFoundError:  # Running python scripts/<name>.py directly.
    from _research_output import check_output, write_report

REPORT_PEAK_LIMIT = 55
KNOWN_FAMILIES = {
    "f21_deep_16hz": ((592.0, 608.0), (747.0, 763.0), (892.0, 908.0)),
    "f23_high_4hz": ((597.94, 601.94), (752.9, 756.9), (897.9, 901.9)),
    "f25_extra_4hz": ((501.94, 505.94),),
    "f27_extra_4hz": ((397.94, 401.94),),
    "f27_candidate_1p5hz": ((199.23, 200.73),),
    "f42_lower_4hz": ((200.0, 204.0), (254.0, 250.0), (300.0, 304.0)),
    "f42_higher_3hz": ((435.0, 432.0), (867.0, 864.0), (1299.0, 1296.0)),
    "f42_shared_42hz": ((42.0, 42.0),),
}
BANDS_HZ = ((40, 80), (200, 500), (500, 2000), (4000, 8000), (8000, 16000))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(2**20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def signed_correlation_by_band(spec: np.ndarray, freqs: np.ndarray) -> dict:
    """Signed real cross-power ratio in each band (not Welch coherence)."""
    data = {}
    for low, high in BANDS_HZ:
        selected = (freqs >= low) & (freqs < high)
        if not selected.any():
            continue
        left, right = spec[selected, 0], spec[selected, 1]
        left_power = float(np.vdot(left, left).real)
        right_power = float(np.vdot(right, right).real)
        denominator = np.sqrt(left_power * right_power)
        correlation = float(np.vdot(left, right).real / denominator) if denominator else 0.0
        ild = 10.0 * np.log10((left_power + 1e-30) / (right_power + 1e-30))
        data[f"{low}-{high}"] = {
            "signed_left_right_correlation": round(correlation, 4),
            "left_minus_right_power_db": round(float(ild), 3),
        }
    return data


def line_peaks(freqs: np.ndarray, dbfs: np.ndarray, limit: int | None = None) -> list[dict]:
    """Select local narrow spectral maxima; never infer intent from a peak."""
    used = (freqs >= 24.0) & (freqs <= 1800.0)
    freq, level = freqs[used], dbfs[used]
    if len(level) < 201:
        return []
    noise_floor = medfilt(level, kernel_size=181)
    excess = level - noise_floor
    where, _ = find_peaks(excess, height=9.0, prominence=5.0, distance=6)
    ranked = where[np.argsort(excess[where])[::-1]]
    return [
        {"hz": round(float(freq[i]), 3), "dbfs": round(float(level[i]), 1),
         "snr_db": round(float(excess[i]), 1)}
        for i in ranked[:limit]
    ]


def family_support(left: list[dict], right: list[dict], tolerance_hz: float = 0.33) -> dict:
    """Retain signed ear assignments; missing partners are never invented."""
    results = {}
    for name, pairs in KNOWN_FAMILIES.items():
        estimates = []
        for lf, rf in pairs:
            a = max((x["snr_db"] for x in left if abs(x["hz"]-lf) <= tolerance_hz), default=0.0)
            b = max((x["snr_db"] for x in right if abs(x["hz"]-rf) <= tolerance_hz), default=0.0)
            estimates.append({"left_hz": lf, "right_hz": rf,
                              "left_snr_db": a, "right_snr_db": b,
                              "pair_supported_snr_db": round(min(a, b), 1),
                              "both_ears_above_12db": bool(min(a, b) >= 12.0)})
        results[name] = estimates
    return results


def analyze_audio(
    path: Path, window_seconds: float = 16.0, hop_seconds: float = 60.0,
    start_seconds: float = 0.0, end_seconds: float | None = None,
    label: str = "",
) -> dict:
    if window_seconds < 4.0 or hop_seconds <= 0.0 or start_seconds < 0.0:
        raise ValueError("window must be >=4s; hop positive; start nonnegative")
    with sf.SoundFile(path) as src:
        if src.channels != 2:
            raise ValueError("Source must have exactly two stereo channels")
        if src.samplerate < 16000:
            raise ValueError("Source sample rate must be >=16000 Hz")
        sample_rate = src.samplerate
        duration_seconds = src.frames / sample_rate
        stop = duration_seconds if end_seconds is None else min(end_seconds, duration_seconds)
        n_samples = round(window_seconds * sample_rate)
        if stop - start_seconds < window_seconds:
            raise ValueError("Selected time interval must fit a full analysis window")
        window = np.hanning(n_samples).astype("float32")
        freqs = np.fft.rfftfreq(n_samples, 1.0 / sample_rate)
        rows = []
        for t in np.arange(start_seconds, stop - window_seconds + 0.00001, hop_seconds):
            src.seek(round(t * sample_rate))
            audio = src.read(n_samples, dtype="float32", always_2d=True)
            if len(audio) != n_samples or not np.isfinite(audio).all():
                raise ValueError("Nonfinite or incomplete source window")
            spectrum = np.fft.rfft((audio - audio.mean(axis=0)) * window[:, None], axis=0)
            levels = 20 * np.log10(np.maximum(np.abs(spectrum) * 2 / window.sum(), 1e-12))
            left = line_peaks(freqs, levels[:, 0])
            right = line_peaks(freqs, levels[:, 1])
            rows.append({
                "start_seconds": round(float(t), 2),
                "rms_dbfs": [round(float(20 * np.log10(np.sqrt(np.mean(audio[:,k]**2)) + 1e-12)), 2)
                             for k in (0, 1)],
                # Limit only the display list. A weak known carrier can
                # pass the local contrast test in a crowded spectrum.
                "ear_line_peaks": {
                    "left": left[:REPORT_PEAK_LIMIT],
                    "right": right[:REPORT_PEAK_LIMIT],
                },
                "ear_assigned_prior_carriers": family_support(left, right),
                "stereo_bands": signed_correlation_by_band(spectrum, freqs),
            })
    return {
        "schema_version": "1.0",
        "status": "source-measured acoustic features; not an original-generator or consciousness-state identification",
        "recording": {"filename": path.name, "label": label, "sha256_original_file": sha256_file(path),
                      "sample_rate_hz": sample_rate, "duration_decoded_seconds": round(duration_seconds, 3)},
        "method": {"window_s": window_seconds, "hop_s": hop_seconds,
                   "local_fft_peak_threshold_db": 9.0,
                   "phase_relation": "signed cross-power, not magnitude-squared coherence",
                   "absent_pair_handling": "report both ear strengths; absent ear is not inferred"},
        "windows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Private stereo FLAC/WAV/MP3 source")
    parser.add_argument("--label", default="", help="Research label only; never a classifier")
    parser.add_argument("--window", type=float, default=16.0, help="Analysis window, seconds")
    parser.add_argument("--hop", type=float, default=60.0, help="Hop between windows, seconds")
    parser.add_argument("--start", type=float, default=0.0, help="Source offset, seconds")
    parser.add_argument("--end", type=float, default=None, help="End of source interval, seconds")
    parser.add_argument("--out", required=True, type=Path, help="Numerical JSON output")
    args = parser.parse_args()
    check_output(parser, args.out, args.source)
    if not args.source.is_file():
        parser.error("source path does not exist")
    result = analyze_audio(args.source, args.window, args.hop, args.start, args.end, args.label)
    write_report(args.out, result)
    print(f"Wrote {args.out} with {len(result['windows'])} numerical source windows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
