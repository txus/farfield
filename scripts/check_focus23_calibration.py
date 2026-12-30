#!/usr/bin/env python3
"""Measure linked shelf trials against private LL windows. Export synthetic previews only."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, csd, sosfiltfilt, welch

SAMPLE_RATE = 44100
SEED = 90210

# The first minute is used for fitting and the later minute only for evaluation.
REFERENCES = {
    "intro": (22, 30, "01450308235e72c263d0da9727ef6900ccb9f6657dcc493d2b34f2e4e68428a6"),
    "free-flow": (25, 33, "59a89fb198671789487f35ff2011d6b629e01731006303685db972512bf4ee78"),
}
BANDS = ((20, 40), (40, 80), (4000, 8000), (8000, 16000))
FRAMES = 60 * SAMPLE_RATE
CORE = slice(2 * SAMPLE_RATE, -2 * SAMPLE_RATE)


def minute(path, start_min):
    """Read an exact, unscaled native-rate stereo minute."""
    audio, rate = sf.read(path, start=start_min * FRAMES, frames=FRAMES)
    if rate != SAMPLE_RATE or audio.shape != (FRAMES, 2) or not np.isfinite(audio).all():
        raise ValueError(f"Expected 60 s of finite stereo audio at {SAMPLE_RATE} Hz")
    return audio


def linked_shelves(audio, bass_db, treble_db):
    """Apply one real-valued gain per frequency to both ears, without normalization."""
    freqs = np.fft.rfftfreq(len(audio), 1 / SAMPLE_RATE)

    def transition(low, high):
        t = np.clip((freqs - low) / (high - low), 0, 1)
        return 0.5 - 0.5 * np.cos(np.pi * t)

    db = bass_db * (1 - transition(40, 48)) + treble_db * transition(8000, 9000)
    spectrum = np.fft.rfft(audio, axis=0)
    return np.fft.irfft(spectrum * (10 ** (db / 20))[:, None], n=len(audio), axis=0)


def measurements(audio):
    """Return [L dBFS, R dBFS, L/R correlation] using two band definitions."""
    core = audio[CORE]
    options = dict(fs=SAMPLE_RATE, window="hann", nperseg=4 * SAMPLE_RATE,
                   noverlap=2 * SAMPLE_RATE, detrend=False)
    freqs, power = welch(core, axis=0, **options)
    _, cross = csd(core[:, 0], core[:, 1], **options)
    df = freqs[1] - freqs[0]
    result = {"butter": {}, "welch": {}}
    for lo, hi in BANDS:
        band = f"{lo}-{hi}"
        sos = butter(3, (lo, hi), btype="bandpass", fs=SAMPLE_RATE, output="sos")
        filtered = sosfiltfilt(sos, audio, axis=0)[CORE]
        levels = 10 * np.log10(np.mean(filtered ** 2, axis=0))
        result["butter"][band] = [*levels, np.corrcoef(filtered.T)[0, 1]]
        keep = (lo <= freqs) & (freqs < hi)
        energy = df * power[keep].sum(axis=0)
        rho = df * cross[keep].real.sum() / np.sqrt(energy.prod())
        result["welch"][band] = [*(10 * np.log10(energy)), rho]
    # Exploratory sensitivity check, selected after seeing the large edge peaks.
    upper = (8000 <= freqs) & (freqs < 16000)
    narrow = (15720 <= freqs) & (freqs < 15750)
    total = power[upper].sum(axis=0)
    result["upper"] = {
        "peak_hz": freqs[upper][power[upper].argmax(axis=0)].tolist(),
        "15720_15750_energy_fraction": (power[narrow].sum(axis=0) / total).tolist(),
        "remaining_dbfs": (10 * np.log10(df * power[upper & ~narrow].sum(axis=0))).tolist(),
    }
    return result


def gains(fits):
    """Pool both ears and programs, rounding the mean correction to 0.5 dB."""
    def correction(band):
        errors = [
            source["butter"][band][ear] - preview["butter"][band][ear]
            for source, preview in fits for ear in (0, 1)
        ]
        return round(2 * float(np.mean(errors))) / 2

    return correction("20-40"), correction("8000-16000")


def synthesized(checkout, name):
    """Recreate the 60 s generated preview, including the native 24-bit WAV step."""
    from farfield.render import fade_edges, render_session
    from farfield.session import load_session
    from scripts.supplement_focus23_preview import FITS, supplement

    preset = checkout / "presets" / f"focus-23-ll-{name}.yaml"
    session = load_session(preset, total_duration_s=60)
    if session.sample_rate != SAMPLE_RATE:
        raise ValueError("Expected a 44.1 kHz Lifeline preset")
    audio = fade_edges(render_session(session, seed=SEED), SAMPLE_RATE, 2)
    with io.BytesIO() as wav:
        sf.write(wav, audio, SAMPLE_RATE, format="WAV", subtype="PCM_24")
        wav.seek(0)
        native, _ = sf.read(wav)
    return supplement(native, SAMPLE_RATE, FITS[name], "all", SEED)


def write_preview(directory, name, variant, audio):
    """Keep original gain and refuse to clip or overwrite any existing file."""
    if not np.isfinite(audio).all() or np.max(np.abs(audio)) >= 1:
        raise ValueError("Cannot export a non-finite or clipping preview")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"focus-23-ll-{name}-{variant}.wav"
    with path.open("xb") as stream:
        sf.write(stream, audio, SAMPLE_RATE, format="WAV", subtype="PCM_24")


def compare(paths, checkout, preview_dir):
    rows, previews = {}, {}
    for name, source in paths.items():
        fit, _, expected = REFERENCES[name]
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"{name} source differs from the documented edition")
        previews[name] = synthesized(checkout, name)
        rows[name] = {
            "fit": measurements(minute(source, fit)),
            "before": measurements(previews[name]),
        }

    # Freeze a single shared curve before opening any evaluation windows.
    bass, treble = gains([(r["fit"], r["before"]) for r in rows.values()])
    for name, source in paths.items():
        preview = previews[name]
        for variant, audio in (
            ("before", preview),
            ("bass-only", linked_shelves(preview, bass, 0)),
            ("after", linked_shelves(preview, bass, treble)),
        ):
            if variant != "before":
                rows[name][variant] = measurements(audio)
            if preview_dir is not None:
                write_preview(preview_dir, name, variant, audio)
        rows[name]["held"] = measurements(minute(source, REFERENCES[name][1]))
    return {"bass_db": bass, "treble_db": treble, "seed": SEED, "results": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset-checkout", type=Path, required=True,
                        help="Trusted checkout with the LL presets, renderer and supplement")
    parser.add_argument("--preview-dir", type=Path, help="Write six generated 24-bit WAVs")
    for name in REFERENCES:
        parser.add_argument(f"--{name}", type=Path, required=True, metavar="SOURCE_MP3")
    args = parser.parse_args()
    checkout = args.preset_checkout.resolve()
    for module in ("scripts/supplement_focus23_preview.py", "farfield/render.py"):
        if not (checkout / module).is_file():
            parser.error(f"Missing {module} in --preset-checkout")
    sys.path.insert(0, str(checkout))
    report = compare({"intro": args.intro, "free-flow": args.free_flow},
                     checkout, args.preview_dir)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
