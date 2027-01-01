"""Signal checks for power-calibrated stereo noise, with no recording fixtures."""

import numpy as np
import pytest
from scipy.signal import welch

from farfield.spectral_noise import parse_spectrum, render_spectrum


DENSITY = [[100, -60, -66], [1800, -60, -66]]


def render(samples, *, rate=4000, seed=123, **params):
    spec = parse_spectrum({"density_db": DENSITY, **params}, sample_rate=rate)
    return render_spectrum(samples, rate, spec, np.random.default_rng(seed))


@pytest.mark.parametrize("rate", [4000, 4001])
def test_prefix_invariance_and_partial_final_frame(rate):
    reference = render(rate * 3, rate=rate)
    assert np.isfinite(reference).all()
    for count in (1, rate // 2 - 1, rate // 2, rate // 2 + 1, 2 * rate + 1):
        short = render(count, rate=rate)
        assert short.shape == (count, 2)
        np.testing.assert_array_equal(short, reference[:count])
    assert not np.array_equal(reference, render(rate * 3, rate=rate, seed=124))


def test_density_and_signed_sharing_are_band_local():
    audio = render(4000 * 12, correlation=-0.65, correlation_above_hz=900)
    hz, power = welch(audio, 4000, nperseg=4000, axis=0, detrend=False)
    db = 10 * np.log10(power[(hz > 150) & (hz < 1750)].mean(axis=0))
    np.testing.assert_allclose(db, [-60, -66], atol=0.25)
    assert power[hz < 50].mean() < 1e-12

    bins = np.fft.rfft(audio.reshape(-1, 4000, 2), axis=1)
    for lo, hi, expected in [(150, 850, 0), (950, 1750, -0.65)]:
        left, right = bins[:, lo:hi].reshape(-1, 2).T
        rho = np.vdot(left, right).real / (np.linalg.norm(left) * np.linalg.norm(right))
        assert rho == pytest.approx(expected, abs=0.035)


def test_motion_repeats_in_level_but_not_in_samples():
    rate = 4000
    audio = render(rate * 40, period_s=20, motion=[
        [100, 900, 2, 4, 4, 0, 180],
        [100, 900, 4, 1, 1, 90, -90],
    ])
    assert not np.array_equal(audio[:20 * rate], audio[20 * rate:])
    windows = audio.reshape(-1, rate // 2, 2)
    z = np.fft.rfft(windows * np.hanning(rate // 2)[None, :, None], axis=1)
    for band, moving in [(slice(80, 400), True), (slice(550, 850), False)]:
        power = np.mean(np.abs(z[:, band])**2, axis=1)
        ild = 10 * np.log10(power[:, 0] / power[:, 1])
        if moving:
            t = 0.25 + 0.5 * np.arange(len(ild))
            expected = 6 + 8 * np.sin(2 * np.pi * t / 10) + 2 * np.cos(2 * np.pi * t / 5)
            assert np.std(ild - expected) < 0.8
        else:
            assert np.std(ild) < 0.8


@pytest.mark.parametrize("params", [
    {"density_db": []},
    {"density_db": [[10, 0, 0], [10, -70, -70]]},
    {"density_db": [[10, -60], [900, -80]]},
    {"density_db": [[10, -60, -60], [900, np.nan, -70]]},
    {"density_db": [[10, -60, -60], [2001, -70, -70]]},
    {"correlation": np.inf},
    {"correlation": 1.01},
    {"correlation_above_hz": 500},
    {"period_s": 0},
    {"motion": [[500, 600, 1, 1, 1, 0, 90]]},
    {"motion": [[900, 600, 1, 1, 1, 0, 90]], "period_s": 10},
    {"motion": [[500, 600, 10, 1, 1, 0, 90]], "period_s": 10},
    {"motion": [[500, 600, 1, 1, 1, False, 90]], "period_s": 10},
    {"unknown": 12},
])
def test_bad_spectrum_rejected(params):
    with pytest.raises(ValueError, match="spectrum|Nyquist"):
        render(1000, **params)


def test_runtime_nyquist_guard_for_sample_rate_override():
    spec = parse_spectrum({"density_db": DENSITY})
    with pytest.raises(ValueError, match="Nyquist"):
        render_spectrum(1000, 3200, spec, np.random.default_rng(0))
