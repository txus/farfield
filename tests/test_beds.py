"""Check standalone sections, runtime hold changes and stream clocks."""
from dataclasses import replace
import struct

import numpy as np
import pytest

from farfield.native import BedStream, Stream, compile_bed, compile_plan
from tests.support import load_preset, preset_names


@pytest.mark.parametrize("name", preset_names())
def test_default_section(name):
    session = load_preset(name)
    if name in {"sam-gamma", "sleep-90"}:
        with pytest.raises(ValueError, match="segment"):
            compile_bed(session)
        plan = compile_bed(session, segment=0)
    else:
        plan = compile_bed(session)
        section = {
            "alert": 1, "attention": 1, "relaxation": 1, "concentration": 1, "focus-3": 1,
            "focus-10": 2, "focus-12": 2, "focus-15": 4, "focus-21": 4,
            "focus-10-mss": 1, "focus-12-mss": 2, "focus-15-mss": 3, "focus-21-mss": 6,
        }.get(name, 0)
        single = replace(session.segments[section], duration_s=1200, overlap_s=0)
        expected = compile_plan(replace(session, segments=(single,), emerge=None))
        assert plan == b"FFBD" + expected[4:]
    with BedStream(plan) as s:
        assert s.total_samples is None
        buf = s.read(4096)
        assert np.isfinite(buf).all() and buf.any()


def test_hold_changes_leave_glides_and_noise_untouched():
    plan = compile_bed(load_preset("focus-10"))
    with BedStream(plan, seed=7) as ref, BedStream(plan, seed=7, duration=1) as bed:
        expected = ref.read(88000)
        first = bed.read(12345)
        bed.set_hold(2)
        assert bed.total_samples == 12345 + 96000
        middle = bed.read(40000)
        bed.set_hold(None)
        assert bed.total_samples is None
        actual = np.vstack((first, middle, bed.read(88000 - bed.position)))
        np.testing.assert_array_equal(actual, expected)
        bed.set_hold(0.01)
        assert bed.total_samples == 88480
        out = np.ones((1000, 2), dtype=np.float32)
        assert bed.read_into(out) == 480
        assert out[0].any() and not out[479:].any()
        assert bed.read_into(out) == 0 and not out.any()
        with pytest.raises(ValueError):
            bed.set_hold(None)


def test_stop_is_idempotent():
    with BedStream(load_preset("focus-10")) as bed:
        bed.read(9000)
        bed.stop()
        assert bed.total_samples == 10440
        bed.read(500)
        bed.stop()
        assert bed.total_samples == 10440
        with pytest.raises(ValueError):
            bed.set_hold(2)
        tail = bed.read(4096)
        assert tail.shape == (940, 2)
        assert tail[0].any() and not tail[-1].any()
        assert not len(bed.read(3))


def test_short_bed_and_rearm_during_release():
    with BedStream(load_preset("focus-10"), duration=0.02) as bed:
        a = bed.read(720)
        assert not a[0].any() and a[480].any()
        bed.set_hold(None)
        assert bed.read(2000)[-1].any()
        bed.set_hold(0.01)
        bed.stop()
        assert len(bed.read(2000)) == 480


def test_bad_plan_or_hold_never_becomes_indefinite():
    s = load_preset("focus-10")
    plan = compile_bed(s)
    with pytest.raises(ValueError):
        Stream(plan)
    with pytest.raises(ValueError):
        BedStream(compile_plan(s))
    with pytest.raises(ValueError):
        BedStream(plan, segment=1)
    bad = bytearray(plan)
    struct.pack_into("<d", bad, 32 + 16, 1)  # forbidden attack on a standalone layer
    with pytest.raises(ValueError):
        BedStream(bytes(bad))
    with BedStream(plan, duration=1) as bed:
        for bad_duration in (0, -1, 1e-12, 1e30, np.inf, np.nan):
            with pytest.raises(ValueError):
                bed.set_hold(bad_duration)
        assert bed.total_samples == bed.sample_rate
