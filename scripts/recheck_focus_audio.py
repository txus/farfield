#!/usr/bin/env python3
"""Recheck the later 20 s and stereo survey tables against a local recording."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import fft, signal
from scipy.optimize import minimize_scalar

DATA = Path(__file__).resolve().parents[1] / "docs" / "tape-analysis"
EDGES = np.rint(250 * 2 ** (np.arange(41) / 8)).astype(int)  # 2 Hz bins
LAGS = (4, 7.5, 9.75, 10, 10.25, 12, 12.5, 13.25, 30, 60, 120)


def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def peak(magnitude, target, side, width, shift):
    """Select the strongest magnitude first, then check its prominence."""
    c = round(target * 20) + shift
    region = magnitude[:, c - width : c + width + 1]
    ear = int(region.max(axis=1).argmax()) if side == "X" else "LR".index(side)
    k = c - width + region[ear].argmax()
    x = magnitude[ear]
    if x[k] < max(x[k - 1], x[k + 1]):
        return -np.inf
    reference = np.median(np.r_[x[c - 100 : c - 19], x[c + 20 : c + 101]])
    return 20 * np.log10(max(x[k], 1e-20) / max(reference, 1e-20))


def count_targets(row, magnitude):
    """Update counts for one complete 20 s window, including the shifted control."""
    targets = [(float(f), side) for pair in row["target_pairs_Hz"].split("|")
               for f, side in zip(pair.split("/"), row["channels"], strict=True)]
    for shift, thresholds in [(0, [(12, "pass12"), (18, "pass18")]),
                              (47, [(12, "control_up_2p35")])]:
        grade = min(peak(magnitude, f, side, int(row["search_half_bins"]), shift)
                    for f, side in targets)
        for cutoff, key in thresholds:
            row[key] += int(grade >= cutoff)
    row["windows"] += 1


def band_powers(audio, window):
    """Sum L power, R power and real cross-power for 0.5 s frames at 0.25 s hops."""
    frames = np.lib.stride_tricks.sliding_window_view(audio, len(window), axis=0)
    z = fft.rfft(frames[::len(window) // 2] * window, workers=1)
    cross = (z[:, 0] * z[:, 1].conj()).real
    spectra = np.concatenate((abs(z) ** 2, cross[:, None, :]), axis=1)
    return np.add.reduceat(spectra, EDGES, axis=2)[:, :, :-1].astype(float)


def measure(track, duration, tests, pair, start, end):
    """Bound working memory. Carry one hop across successive 20 s blocks."""
    rate = track.samplerate
    window = signal.windows.hann(rate // 2, sym=False).astype("f")
    long_window = signal.windows.hann(rate * 20, sym=False).astype("f")
    powers, decimated = [], []
    tail = np.empty((0, 2), dtype="f")
    for t in range(0, int(np.ceil(duration)), 20):
        audio = track.read(min(rate * 20, round((duration - t) * rate)), dtype="float32")
        if not np.isfinite(audio).all():
            raise ValueError("Non-finite audio sample")
        if pair and start <= t < end:
            decimated.append(signal.resample_poly(audio, 1, 3, axis=0))
        active = [row for row in tests if int(row["start_s"]) <= t < int(row["end_s"])]
        if active and len(audio) == len(long_window):
            z = fft.rfft(audio.T * long_window, workers=1) * (4 / len(long_window))
            magnitude = abs(z)
            for row in active:
                count_targets(row, magnitude)
        block = np.concatenate((tail, audio))
        if len(block) >= len(window):
            powers.append(band_powers(block, window))
        tail = block[-rate // 4:]
    return np.concatenate(powers), decimated


def clip(x):
    return np.clip(x, *np.percentile(x, [2, 98], axis=0))


def center(x):
    return x - x.mean(axis=0)


def corr(x, y, digits=3):
    x, y = center(x), center(y)
    norm = np.linalg.norm(x) * np.linalg.norm(y)
    return round(float(np.sum(x * y) / norm), digits) if norm else None


def ild(powers):
    return 10 * np.log10((powers[:, 0] + 1e-25) / (powers[:, 1] + 1e-25))


def fit(balance):
    """Select and fit on the first half only. Continue unchanged into the second."""
    n = len(balance) // 2
    train, test = clip(balance[:n]), clip(balance[n:])
    harmonics = np.arange(1, 7)
    length = n / 4
    nfft = fft.next_fast_len(10 * n)
    taper = signal.windows.hann(n, sym=False)[:, None]
    power = (abs(fft.rfft(center(train) * taper, nfft, axis=0, workers=1)) ** 2).sum(1)
    hz = fft.rfftfreq(nfft, 0.25)
    grid = np.flatnonzero((hz >= max(3 / length, 1 / 60)) & (hz <= 1 / 3.5))
    score = power[grid[:, None] * harmonics] @ harmonics ** -0.45
    if not score.max():
        return {"candidate_s": None, "fit_r": None, "heldout_r": None}
    best = hz[grid[score.argmax()]]
    phase = 2 * np.pi * np.outer(np.arange(len(balance)) / 4, harmonics)

    def predict(freq):
        design = np.c_[np.ones(len(phase)), np.sin(phase * freq), np.cos(phase * freq)]
        return design @ np.linalg.lstsq(design[:n], train, rcond=None)[0]

    def residual(freq):
        return np.sum((predict(freq)[:n] - train) ** 2)

    span = 0.6 / length
    freq = minimize_scalar(residual, bounds=(best - span, best + span),
                           method="bounded", options={"xatol": 1e-9}).x
    predicted = predict(freq)
    a, b = predicted[:n], predicted[n:]
    k = a.std(axis=0).argmax()
    lo, hi = np.percentile(a[:, k], [5, 95])
    return dict(candidate_s=round(float(1 / freq), 4), fit_r=corr(a, train),
                heldout_r=corr(b, test), peak_band_Hz=f"{2 * EDGES[k]}–{2 * EDGES[k + 1]}",
                peak_fit_p95_minus_p5_dB=round(float(hi - lo), 2),
                peak_heldout_r=corr(b[:, k], test[:, k]))


def movement(powers):
    balance = ild(powers)
    result = fit(balance)
    summed = ild(powers[:, :, 21:29].sum(axis=2))
    for p in (5, 95):
        result[f"ILD_3084_6168Hz_p{p}_dB"] = round(float(np.percentile(summed, p)), 2)
    clipped = clip(balance)
    for label, bands in [("all", clipped), ("upper", clipped[:, 20:32])]:
        for seconds in LAGS:
            lag = int(4 * seconds)
            key = f"{label}_r_{str(seconds).replace('.', 'p')}s"
            result[key] = corr(bands[:-lag], bands[lag:])
    return result


def exchange(decimated, rate, pair):
    """Predict Gaia pitch balance at 30 s, skipping the central 2 s frame."""
    samples = np.concatenate(decimated)
    n = 2 * rate
    window = signal.windows.hann(n, sym=False)
    bins = [2 * int(pair[key]) for key in ("low_Hz", "high_Hz")]
    levels = []
    for j in range(0, len(samples) - n + 1, rate):
        z = fft.rfft(samples[j:j + n].T * window, workers=1)[:, bins]
        db = 20 * np.log10(np.maximum(abs(z) * (4 / n), 1e-20))
        levels.append(np.rint(db * 1.5) / 1.5)
    values = np.array(levels)
    balance = clip(values[:, 0] - values[:, 1])
    half = len(balance) // 2
    phase = 2 * np.pi * np.arange(len(balance)) / 30
    design = np.c_[np.ones(len(phase)), np.sin(phase), np.cos(phase)]
    coeff = np.linalg.lstsq(design[:half], balance[:half], rcond=None)[0]
    a, b = coeff[1:].T
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    angle = np.degrees(np.arccos(np.clip(a @ b / norm, -1, 1))) if norm else None
    predicted = design[half + 1:] @ coeff
    low, high = [corr(predicted[:, i], balance[half + 1:, i]) for i in range(2)]
    return dict(low_Hz=bins[0] // 2, high_Hz=bins[1] // 2,
                ILD_phase_separation_deg=round(float(angle), 1) if norm else None,
                low_heldout_r=low, high_heldout_r=high,
                actual_ILD_r=corr(balance[:, 0], balance[:, 1]))


def signed(powers):
    left, right, cross = powers.sum(0).reshape(3, 5, 8).sum(2)
    return [round(float(c / np.sqrt(l * r)), 4) if l * r else None
            for l, r, c in zip(left, right, cross)]


def analyze(path, source, allow_other_copy=False):
    key = source["id"]
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    matched = digest == source["file_sha256"]
    if not matched and not allow_other_copy:
        raise ValueError("File hash differs. Check the ID or use --allow-other-copy.")
    passage = next(r for r in rows("stereo-movement-fits.csv") if r["id"] == key)
    pair = next((r for r in rows("stereo-movement-pairs.csv") if r["id"] == key), None)
    start, end = int(passage["start_s"]), int(passage["end_s"])
    tests = []
    for row in rows("focus25-49-source-comparison.csv"):
        if row["file_sha256"] == source["file_sha256"]:
            row.update(windows=0, pass12=0, pass18=0, control_up_2p35=0, file_sha256=digest)
            tests.append(row)

    with sf.SoundFile(path) as track:
        rate = track.samplerate
        if track.channels != 2 or rate not in (44100, 48000):
            raise ValueError("Expected 44.1 or 48 kHz stereo.")
        duration = min(len(track) / rate, float(source["decoded_duration_s"]))
        if duration < end:
            raise ValueError(f"Recording ends before the primary passage ends at {end} s.")
        powers, tones = measure(track, duration, tests, pair, start, end)

    def section(a, b):
        # Only complete 0.5 s frames, including the frame ending exactly at b.
        return powers[4 * a:4 * b - 1]

    return dict(id=key, file_sha256=digest, same_source=matched, sample_rate_Hz=rate,
                analyzed_s=duration, comparison=tests,
                movement=dict(start_s=start, end_s=end, **movement(section(start, end))),
                pair=exchange(tones, rate // 3, pair) if pair else None,
                local=[dict(start_s=t, end_s=t + 120, **fit(ild(section(t, t + 120))))
                       for t in range(0, int(duration - 0.25) - 119, 60)],
                signed=[dict(start_s=t, r=signed(section(t, t + 30)))
                        for t in range(0, int(duration) - 29, 30)])


def main():
    sources = {r["id"]: r for r in rows("recheck-sources.csv")}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", choices=sources)
    parser.add_argument("file", type=Path)
    parser.add_argument("--allow-other-copy", action="store_true",
                        help="Measure another encoding or edit at the same absolute times.")
    args = parser.parse_args()
    try:
        report = analyze(args.file, sources[args.id], args.allow_other_copy)
    except (ValueError, OSError, sf.LibsndfileError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
