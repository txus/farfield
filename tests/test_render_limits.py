"""Preflight checks for clipping, aliasing and unsupported noise settings."""

from dataclasses import replace

import numpy as np
import pytest
import soundfile as sf

from farfield.noise import render_bed
from farfield.render import (
    normalize, render_session, validate_timeline, write_wav,
)
from farfield.session import load_session_dict
from farfield.timeline import resolve


def _session(*, rate=48000, peak=-3, bed=None, texture=None, **group):
    tone = {"name": "tone", "pairs": [{"mono": 200}], "harmonics": [1], **group}
    segment = {"duration": 1, "groups": [tone], "bed": bed}
    if texture is not None:
        segment["texture"] = texture
    return load_session_dict({
        "sample_rate": rate, "output": {"peak_dbfs": peak}, "segments": [segment],
    })


@pytest.mark.parametrize("peak", [6, np.nan, np.inf, -np.inf])
def test_bad_output_level_is_rejected(peak):
    with pytest.raises(ValueError, match="peak_dbfs"):
        _session(peak=peak)
    with pytest.raises(ValueError, match="peak_dbfs"):
        normalize(np.zeros((4, 2)), peak)


@pytest.mark.parametrize("peak", [-6, 0])
def test_pcm24_round_trip_preserves_legal_peaks(tmp_path, peak):
    session = _session(peak=peak)
    audio = render_session(session)
    path = tmp_path / "tone.wav"
    write_wav(path, audio, session.sample_rate)
    decoded, _ = sf.read(path)
    assert np.abs(decoded).max() == pytest.approx(10 ** (peak / 20), abs=2**-23)
    np.testing.assert_allclose(audio, decoded, atol=2**-23, rtol=0)


@pytest.mark.parametrize("value", [np.inf, np.nan, -1.02, 1.02])
def test_invalid_samples_leave_existing_wav_untouched(tmp_path, value):
    path = tmp_path / "out.wav"
    path.write_bytes(b"original")
    audio = np.array([[0.0, value]])
    with pytest.raises(ValueError, match="finite"):
        write_wav(path, audio, 48000)
    assert path.read_bytes() == b"original"
    if not np.isfinite(value):
        with pytest.raises(ValueError, match="nonfinite"):
            normalize(audio, -3)


@pytest.mark.parametrize("settings", [
    {"level_db": np.nan},
    {"bed": {"level_db": -10, "surf": {"rate_hz": np.nan, "depth": 0.1}}},
    {"tremolo": {"rate_hz": {"from": 2, "to": np.inf}, "depth": 0.5}},
    {"bed": {"level_db": -10, "pan_rate_hz": np.inf}},
])
def test_nonfinite_controls_fail_before_render(settings):
    with pytest.raises(ValueError, match="finite"):
        _session(**settings)


@pytest.mark.parametrize("rate", [0, -1, 2000.5, np.inf, np.nan, True])
def test_sample_rate_must_be_a_positive_integer(rate):
    with pytest.raises(ValueError, match="sample_rate"):
        _session(rate=rate)


@pytest.mark.parametrize("settings", [
    {"rate": 2000, "pairs": [{"left": 1200, "right": 1204}]},
    {"rate": 2000, "pairs": [{"mono": 1000}]},
    {"rate": 2000, "pairs": [{"mono": 600}], "harmonics": [1, 0.25]},
    {"rate": 8000, "pairs": [{"mono": 3850}],
     "fm": {"rate_hz": 200, "deviation_hz": 95}},
    {"rate": 8000, "pairs": [{"mono": 3970}],
     "tremolo": {"rate_hz": 42, "depth": 0.5}},
    {"rate": 8000, "bed": {"level_db": -10}, "texture": {
        "level_db": -15, "band_hz": [3000, 6000],
        "pan": {"period_s": 5, "phase_deg": 0, "ild_amplitude_db": 2}}},
])
def test_aliasing_rejected_by_describe_preflight(settings):
    with pytest.raises(ValueError, match="Nyquist"):
        validate_timeline(resolve(_session(**settings)))


def test_same_fm_carrier_at_higher_rate_preserves_upper_sideband():
    session = _session(pairs=[{"mono": 3850}], fm={"rate_hz": 200, "deviation_hz": 95})
    audio = render_session(session)
    spectrum = np.abs(np.fft.rfft(audio[:, 0] * np.hanning(len(audio))))
    assert spectrum[4050] > 1000 * spectrum[3950]


@pytest.mark.parametrize("options", [
    {"stereo": {"mode": "crossfade", "lfo_period_s": 10, "depth_db": 3}},
    {"slope_db_per_decade": -27},
    {"shape": {"peak_hz": 90, "rise_db_per_decade": 15, "fall_db_per_decade": -34}},
])
def test_lfsr_rejects_settings_that_require_fft(options):
    bed = {"level_db": -10, "algorithm": "lfsr"}
    with pytest.raises(ValueError, match="lfsr"):
        _session(bed={**bed, **options})
    fft = _session(bed={**bed, **options, "algorithm": "fft"})
    spec = replace(fft.segments[0].pink, algorithm="lfsr")
    with pytest.raises(ValueError, match="lfsr"):
        render_bed(4800, 48000, spec, np.random.default_rng(42))


def test_fixed_lfsr_stream_remains_available():
    session = _session(bed={"level_db": -10, "algorithm": "lfsr"})
    np.testing.assert_array_equal(render_session(session, seed=1), render_session(session, seed=2))
