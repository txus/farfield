#!/usr/bin/env python3
"""Source-safe stereo signal census for guided Focus-level audio variants.

This is a read-only analysis utility. It never exports, re-encodes, or
reconstructs the input recordings. Its outputs contain only aggregate
frequency measurements, energy ratios and fitted modulation parameters.

Example:
    python scripts/audit_gaia_variants.py \
        --source home='/path/to/Interdimensional Home.flac' \
        --rotation home=194.0 \
        --out-dir ./focus-research

The expected frequency grid is drawn from existing measured Farfield MSS
presets and independent numerical candidate measurements; a detection is
not evidence that a tone was deliberately emitted or causes a Focus state.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf

# Each stereo candidate records its frequency in the *intended channel*.
# Nonexclusive/rotating mixes can also carry the same line in the other ear.
PAIRS_HZ = {
    "upper_theta_392": (390.000, 394.000),
    "upper_theta_494": (491.883, 495.883),
    "upper_theta_587": (585.332, 589.332),
    "upper_theta_988_reversed": (989.766, 985.766),
    "mss_ground_0p30": (48.850, 49.150),
    "mss_delta_1p50": (97.2484, 98.7492),
    "mss_theta_196": (193.9976, 197.9982),
    "mss_theta_247": (244.9410, 248.9422),
    "mss_theta_294": (291.6647, 295.6651),
    "mss_alpha_392": (386.9951, 396.9950),
    "mss_alpha_494": (488.8829, 498.8806),
    "mss_alpha_587": (582.3309, 592.3318),
    "mss_seven33_494": (490.2186, 497.5476),
    "mss_seven33_587": (583.6631, 590.9992),
    "mss_seven33_784": (780.3283, 787.6580),
    "mss_beta_587": (579.0818, 595.5797),
    "mss_beta_784": (775.7445, 792.2450),
    "mss_beta_988": (979.5153, 996.0215),
}

MONO_CANDIDATES_HZ = {
    "shared_42_candidate": 42.0,
    "shared_49_candidate": 49.0,
    "shared_18p433_candidate": 18.433,
    "shared_154p1_candidate": 154.1,
    "higher_2396p67_candidate": 2396.667,
    "higher_2407_candidate": 2407.0,
}



def read_window(path: Path, start_s: float, duration_s: float) -> tuple[np.ndarray, int]:
    """Seek directly to a bounded, native-rate stereo window."""
    if start_s < 0 or duration_s <= 0:
        raise ValueError("window start must be >=0 and duration >0")
    with sf.SoundFile(path) as source:
        if source.channels != 2:
            raise ValueError(f"input must be stereo: {path.name}")
        count = int(round(duration_s * source.samplerate))
        offset = int(round(start_s * source.samplerate))
        if offset + count > source.frames:
            raise ValueError(f"requested window extends past end of {path.name}")
        source.seek(offset)
        audio = source.read(count, dtype="float32", always_2d=True)
        sample_rate = source.samplerate
    if len(audio) != count or not np.isfinite(audio).all():
        raise ValueError(f"bad or incomplete decoded audio: {path.name}")
    return audio, sample_rate


def window_spectrum(audio: np.ndarray, sample_rate: int) -> tuple[np.ndarray, np.ndarray]:
    """Complex per-ear FFT at native resolution with a Hann window."""
    if audio.ndim != 2 or audio.shape[1] != 2:
        raise ValueError("requires two channels")
    n = len(audio)
    window = np.hanning(n).astype(np.float32)
    spectrum = np.fft.rfft(audio * window[:, None], axis=0)
    frequencies = np.fft.rfftfreq(n, 1.0 / sample_rate)
    return frequencies, spectrum


def peak_snr(
    frequencies: np.ndarray,
    spectrum: np.ndarray,
    center_hz: float,
    ear: int,
    tolerance_hz: float = 0.18,
) -> tuple[float, float]:
    """Return highest nearby peak and dB above local ±2–8 Hz continuum.

    This guard measures spectral prominence, not significance or oscillator
    provenance. It also does not establish a stereo beat on its own.
    """
    selected = (frequencies >= center_hz - tolerance_hz) & (
        frequencies <= center_hz + tolerance_hz
    )
    side = (
        ((frequencies >= center_hz - 8) & (frequencies < center_hz - 2))
        | ((frequencies > center_hz + 2) & (frequencies <= center_hz + 8))
    )
    if not np.any(selected) or not np.any(side):
        raise ValueError("analysis window too short or frequency out of range")
    peak_values = np.abs(spectrum[selected, ear])
    index = int(np.argmax(peak_values))
    frequency = float(frequencies[selected][index])
    local_floor = float(np.median(np.abs(spectrum[side, ear])))
    strength_db = 20 * math.log10(
        max(1e-15, float(peak_values[index])) / max(1e-15, local_floor)
    )
    return frequency, strength_db


def classify_49_hz(frequencies: np.ndarray, spectrum: np.ndarray) -> dict:
    """Do not confuse a 48.85/49.15 stereo pair with a mono 49 Hz tone.

    A 20-second or longer window is recommended, providing <=0.05-Hz bins.
    The positive classification only describes which *spectral lines* are
    stronger; it does not infer intent or stereo-fusion biology.
    """
    resolution = float(frequencies[1] - frequencies[0])
    if resolution > 0.055:
        return {"classification": "unresolved", "resolution_hz": resolution}

    def near_power(hz: float, ear: int) -> float:
        selector = np.abs(frequencies - hz) < 0.055
        return float(np.max(np.abs(spectrum[selector, ear]) ** 2))

    pair = near_power(48.85, 0) + near_power(49.15, 1)
    mono = near_power(49.0, 0) + near_power(49.0, 1)
    ratio = 10 * math.log10(max(1e-25, pair) / max(1e-25, mono))
    state = "pair-dominant" if ratio > 6 else "mono-dominant" if ratio < -6 else "mixed-or-ambiguous"
    return {"classification": state, "pair_minus_mono_power_db": round(ratio, 3), "resolution_hz": resolution}


def fit_period(t: np.ndarray, values: np.ndarray, period_s: float) -> dict:
    """Fit a fixed-period sine to signed interaural level in dB."""
    if period_s <= 0 or len(t) < 6 or len(t) != len(values):
        raise ValueError("invalid period or insufficient samples")
    basis = np.column_stack(
        (np.ones(len(t)), np.sin(2 * np.pi * t / period_s), np.cos(2 * np.pi * t / period_s))
    )
    coefficients = np.linalg.lstsq(basis, values, rcond=None)[0]
    fitted = basis @ coefficients
    total = float(np.sum((values - np.mean(values)) ** 2))
    residual = float(np.sum((values - fitted) ** 2))
    return {
        "period_s": float(period_s),
        "ild_mean_db": round(float(coefficients[0]), 3),
        "amplitude_db": round(float(np.hypot(coefficients[1], coefficients[2])), 3),
        "phase_deg": round(float(np.degrees(np.arctan2(coefficients[2], coefficients[1]))), 2),
        "r_squared": round(1.0 - residual / max(1e-30, total), 5),
        "windows": len(t),
    }


def inspect_source(
    label: str,
    path: Path,
    start_min: int,
    end_min: int,
    movement_min: int,
    movement_duration_s: float,
    rotation_hz: float | None,
) -> dict:
    """Numerical analysis only; input samples never enter the output."""
    meta = sf.info(path)
    rows = []
    for minute in range(start_min, end_min):
        start_s = minute * 60 + 15
        if start_s + 20 > meta.duration:
            break
        audio, rate = read_window(path, start_s, 20)
        freq, spec = window_spectrum(audio, rate)
        for name, (left_hz, right_hz) in PAIRS_HZ.items():
            actual_l, snr_l = peak_snr(freq, spec, left_hz, 0)
            actual_r, snr_r = peak_snr(freq, spec, right_hz, 1)
            rows.append({"source": label, "minute": minute, "candidate": name,
                "left_expected_hz": left_hz, "right_expected_hz": right_hz,
                "left_measured_hz": round(actual_l, 3), "right_measured_hz": round(actual_r, 3),
                "left_snr_db": round(snr_l, 2), "right_snr_db": round(snr_r, 2)})
        for name, hz in MONO_CANDIDATES_HZ.items():
            actual_l, snr_l = peak_snr(freq, spec, hz, 0)
            actual_r, snr_r = peak_snr(freq, spec, hz, 1)
            rows.append({"source": label, "minute": minute, "candidate": name,
                "left_expected_hz": hz, "right_expected_hz": hz,
                "left_measured_hz": round(actual_l, 3), "right_measured_hz": round(actual_r, 3),
                "left_snr_db": round(snr_l, 2), "right_snr_db": round(snr_r, 2)})
    # Apply the 49-Hz diagnostic to one central well-resolved window.
    central_s = min(max(0, ((start_min + end_min) / 2) * 60), meta.duration - 20)
    central_audio, rate = read_window(path, central_s, 20)
    central_freq, central_spec = window_spectrum(central_audio, rate)
    hz49 = classify_49_hz(central_freq, central_spec)

    # Move through only a bounded portion of the file with short windows.
    movement = []
    for start_s in np.arange(movement_min * 60, movement_min * 60 + movement_duration_s, 1.5):
        if start_s + 4 > meta.duration:
            break
        audio, rate = read_window(path, float(start_s), 4)
        freq, spec = window_spectrum(audio, rate)
        rms_db = 20 * math.log10(max(1e-15, float(np.sqrt(np.mean(audio**2)))))
        mask = (freq >= 3000) & (freq < 6000)
        left_power = float(np.sum(abs(spec[mask, 0]) ** 2))
        right_power = float(np.sum(abs(spec[mask, 1]) ** 2))
        noise_ild = 10 * math.log10(max(1e-30, left_power) / max(1e-30, right_power))
        note = {"t": float(start_s + 2), "rms": rms_db, "texture_ild": noise_ild}
        if rotation_hz is not None:
            idx = np.abs(freq - rotation_hz) <= 0.5
            line = np.max(abs(spec[idx]), axis=0)
            note["tone_ild"] = 20 * math.log10(max(1e-15, line[0]) / max(1e-15, line[1]))
        movement.append(note)
    # Exclude the upper ~25% loudest intervals, normally voice/music inserts.
    loud_cut = float(np.quantile([v["rms"] for v in movement], 0.75))
    quiet = [v for v in movement if v["rms"] <= loud_cut]
    t = np.array([v["t"] for v in quiet])
    texture = fit_period(t, np.array([v["texture_ild"] for v in quiet]), 7.5)
    rotation = None
    if rotation_hz is not None:
        rotation = fit_period(t, np.array([v["tone_ild"] for v in quiet]), 30.0)
    summary = []
    for candidate in (*PAIRS_HZ, *MONO_CANDIDATES_HZ):
        relevant = [v for v in rows if v["candidate"] == candidate]
        summary.append({"candidate": candidate, "count": len(relevant),
            "both_12db": sum(min(v["left_snr_db"], v["right_snr_db"]) > 12 for v in relevant),
            "both_18db": sum(min(v["left_snr_db"], v["right_snr_db"]) > 18 for v in relevant),
            "median_left_snr_db": round(float(np.median([v["left_snr_db"] for v in relevant])), 2),
            "median_right_snr_db": round(float(np.median([v["right_snr_db"] for v in relevant])), 2)})
    return {"source": label, "filename": path.name, "duration_s": round(meta.duration, 3),
        "rate_hz": meta.samplerate, "core_windows": rows, "summary": summary,
        "49_hz_diagnostic": hz49, "texture_7p5s_fit": texture,
        "rotation_30s_fit": rotation}


def parse_assignment(text: str) -> tuple[str, str]:
    label, separator, value = text.partition("=")
    if not separator or not label or not value:
        raise argparse.ArgumentTypeError("use LABEL=VALUE")
    return label, value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", required=True, type=parse_assignment,
                        help="repeat LABEL=/path/to/private_source.flac")
    parser.add_argument("--rotation", action="append", default=[], type=parse_assignment,
                        help="optional LABEL=carrierHz to test 30-second rotation")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--start-minute", type=int, default=12)
    parser.add_argument("--end-minute", type=int, default=25)
    parser.add_argument("--movement-start-minute", type=int, default=14)
    parser.add_argument("--movement-duration-seconds", type=float, default=240)
    args = parser.parse_args()
    if args.start_minute < 0 or args.end_minute <= args.start_minute:
        parser.error("invalid start or end minute")
    rotation = {label: float(value) for label, value in args.rotation}
    if not np.isfinite(args.movement_duration_seconds) or args.movement_duration_seconds <= 0:
        parser.error("movement duration must be positive and finite")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    report = []
    for label, source_path in args.source:
        result = inspect_source(label, Path(source_path), args.start_minute, args.end_minute,
                                args.movement_start_minute, args.movement_duration_seconds,
                                rotation.get(label))
        report.append(result)
        print(label, "windows", len(result["core_windows"]),
              "7.5s fit", result["texture_7p5s_fit"]["r_squared"])
    # Intentionally remove absolute paths and PCM before serialization.
    (args.out_dir / "focus_variant_source_audit.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
