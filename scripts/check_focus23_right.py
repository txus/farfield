#!/usr/bin/env python3
"""Test whether longer integration resolves the Lifeline right-hand line.

Use FFmpeg and the same stereo decoder and peak criterion as the 45 s audit.
No source samples or phase angles are exported.
"""
import argparse
import json
import tempfile
from pathlib import Path

import numpy as np

if __package__:
    from . import audit_f23_narration_aligned as audit
else:
    import audit_f23_narration_aligned as audit


def check_windows(audio, start, stop, seconds, target, ear, rate):
    """Measure distinct Hann windows at the specified pitch and channel."""
    n = rate * seconds
    taper = np.hanning(n)
    freq = np.fft.rfftfreq(n, 1 / rate)
    rows = []
    for t in range(start, stop - seconds + 1, seconds):
        data = audio[t * rate:(t + seconds) * rate, ear]
        spectrum = 2 * np.abs(np.fft.rfft(data * taper)) / taper.sum()
        row = audit.project(freq, spectrum[:, None], target, 0)
        rows.append({"start_s": t, **row})
    return rows


def fit_frequency(data, target, rate):
    """Refine a training peak using a parabola through log magnitudes."""
    n = len(data)
    freq = np.fft.rfftfreq(n, 1 / rate)
    mag = np.abs(np.fft.rfft(data * np.hanning(n)))
    band = np.flatnonzero(np.abs(freq - target) <= audit.TOL_HZ)
    k = band[mag[band].argmax()]
    a, b, c = np.log(np.maximum(mag[k - 1:k + 2], 1e-15))
    curvature = a - 2 * b + c
    delta = 0.5 * (a - c) / curvature if curvature < 0 else 0.0
    return float((k + delta) * rate / n)


def phase_consistency(data, hz, rate, seconds=20):
    """Length of the mean unit phasor after a fixed-frequency demodulation."""
    n = rate * seconds
    frames = data.reshape(-1, n)
    probe = np.hanning(n) * np.exp(-2j * np.pi * hz * np.arange(n) / rate)
    local = frames @ probe
    # Correct for the time origin of each frame before pooling the phases.
    phasors = local * np.exp(-2j * np.pi * hz * np.arange(len(frames)) * seconds)
    return float(abs(np.mean(phasors / np.maximum(abs(phasors), 1e-15))))


def inspect(audio, rate=audit.SAMPLE_RATE):
    if len(audio) < 2040 * rate:
        raise ValueError("Need the complete interval 20:00 to 34:00")
    output = {}
    for label, target, ear in [
        ("left", 199.22, 0), ("right", 200.72, 1),
        ("right_shifted", 203.07, 1), ("opposite_channel", 200.72, 0),
    ]:
        pitch = fit_frequency(audio[1200 * rate:1560 * rate, ear], target, rate)
        holdout = audio[1560 * rate:2040 * rate, ear]
        output[label] = {
            "training_peak_hz": pitch,
            "test_phase_consistency": phase_consistency(holdout, pitch, rate),
            "windows": check_windows(audio, 1200, 2040, 120, target, ear, rate),
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Untrimmed stereo recording")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        audio = audit.open_pcm(args.source, Path(directory), False)
        print(json.dumps({"sha256": audit.sha256(args.source), **inspect(audio)}, indent=2))


if __name__ == "__main__":
    main()
