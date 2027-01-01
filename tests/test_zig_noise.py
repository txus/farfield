"""Signal-level parity for the native streaming beds."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.signal import welch

from farfield import native
from tests.reference.render import render_timeline as reference
from farfield.session import BedShape, PinkSpec, TextureSpec
from farfield.timeline import PinkLayer, TextureLayer, Timeline

BED = PinkSpec(-20, 0.125, 0.05, "fft")
TEXTURE = TextureSpec((1000, 4800), -32, 7.5, 8.5, -13,
                      surf_rate_hz=0.13, surf_depth=0.114, shared_fraction=0.4)
STATIC = replace(BED, stereo_mode="static", interaural_delay_us=-500, comb_enabled=False)
CROSS = replace(BED, stereo_mode="crossfade", lfo_period_s=3, stereo_depth_db=8,
                shape=BedShape(140, 7.7, -26.3), comb_enabled=False,
                surf_rate_hz=0.4, surf_depth=0.4, surf_phase_deg=45)


def timeline(spec, length=96000, *, offset=0, fade=0, rate=48000):
    args = (spec, offset, length, fade, fade)
    if isinstance(spec, TextureSpec):
        return Timeline(rate, length + offset, (), (), (TextureLayer(*args),))
    return Timeline(rate, length + offset, (), (PinkLayer(*args),))


@pytest.mark.parametrize("spec", [BED, STATIC, CROSS, TEXTURE, replace(BED, algorithm="lfsr")])
def test_read_size_independence_including_delay_and_fades(spec):
    plan = timeline(spec, 52013, offset=183, fade=991, rate=44100)
    whole = native.render_timeline(plan, seed=3, block_samples=plan.total_samples)
    chunks = native.render_timeline(plan, seed=3, block_samples=257)
    np.testing.assert_array_equal(chunks, whole)
    assert np.isfinite(whole).all() and np.any(whole)
    assert not whole[:184].any()
    if spec != TEXTURE and spec.algorithm == "lfsr":
        # A fixed shift register, as in the Python path.
        np.testing.assert_allclose(whole, reference(plan), atol=1e-12)
    else:
        assert not np.array_equal(whole, native.render_timeline(plan, seed=4))


@pytest.mark.parametrize("spec", [BED, STATIC, CROSS, TEXTURE])
def test_spectral_parity(spec):
    # Streaming FFT frames have their own phases. Compare ear levels and
    # broad-band power over several independent hops, never individual PCM.
    plan = timeline(spec, 6 * 48000)
    a = reference(plan, seed=11)
    b = native.render_timeline(plan, seed=11)
    rms_db = 10 * np.log10((b**2).mean(axis=0) / (a**2).mean(axis=0))
    assert np.abs(rms_db).max() < 1
    f, p = welch(np.stack([a, b]), fs=48000, nperseg=8192, axis=1)
    for lo, hi in [(40, 250), (250, 1000), (1000, 4000), (4000, 12000)]:
        pa, pb = p[:, (f >= lo) & (f < hi), :].sum(axis=(1, 2))
        if pa > 1e-6 * p[0].sum():
            assert abs(10 * np.log10(pb / pa)) < 1.5


def test_stereo_laws():
    static = native.render_timeline(timeline(STATIC))
    # Negative 500 us gives the right ear a 24-frame lead at 48 kHz.
    np.testing.assert_array_equal(static[24:, 0], static[:-24, 1])
    cross = native.render_timeline(timeline(CROSS))
    assert abs(np.corrcoef(cross.T)[0, 1]) < 0.1
    textured = native.render_timeline(timeline(replace(TEXTURE, pan_ild_amplitude_db=0)))
    assert np.corrcoef(textured.T)[0, 1] == pytest.approx(0.4, abs=0.04)


def test_reject_malformed_noise_plan():
    import struct

    plan = bytearray(native.compile_plan(timeline(STATIC)))
    for column, value in [(0, -1), (2, 0.1), (5, 9), (8, 24000), (20, 1e300)]:
        invalid = plan.copy()
        struct.pack_into("<d", invalid, 32 + 8 * column, value)
        with pytest.raises(ValueError):
            native.Stream(bytes(invalid))


def test_long_lfsr_normalization_spans_surf_cycle():
    spec = replace(BED, algorithm="lfsr", surf_rate_hz=0.1, surf_depth=0.8, surf_phase_deg=90)
    plan = timeline(spec, 10 * 48000)
    a = reference(plan)
    b = native.render_timeline(plan)
    assert np.linalg.norm(b) / np.linalg.norm(a) == pytest.approx(1, abs=0.05)
    assert np.corrcoef(a.ravel(), b.ravel())[0, 1] > 0.99999
