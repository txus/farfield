"""Plan round trips, buffer ownership and offline integration."""
from dataclasses import replace
import json
import struct

import numpy as np
import pytest

from farfield import cli, native, render
from tests.reference import render as reference
from farfield.timeline import resolve
from tests.support import load_preset, preset_names, preset_path


def short_session():
    session = load_preset("focus-10")
    part = replace(session.segments[2], duration_s=0.15, overlap_s=0)
    return replace(session, segments=(part,), emerge=None, edge_fade_s=0.06)


def test_compile_requires_no_library(monkeypatch, tmp_path):
    monkeypatch.setenv("FARFIELD_LIBRARY", "/missing/libfarfield.so")
    output = tmp_path / "short.ffpl"
    assert cli.main(["compile", str(preset_path("focus-21-gaia")), "--duration", "5",
                     "-o", str(output)]) == 0
    plan = output.read_bytes()
    assert plan == native.compile_plan(load_preset("focus-21-gaia", 5))
    assert struct.unpack_from("<4sII", plan) == (b"FFPL", 1, 48000)
    with pytest.raises(RuntimeError, match="zig build"):
        native.Stream(plan)
    with pytest.raises(RuntimeError, match="zig build"):
        render.render_session(short_session())


def test_no_engine_selection(capsys):
    assert render.render_session is native.render_session
    assert render.render_timeline is native.render_timeline
    with pytest.raises(SystemExit) as exc:
        cli.main(["render", "--help"])
    assert exc.value.code == 0
    assert "--engine" not in capsys.readouterr().out


@pytest.mark.parametrize("name", preset_names())
def test_open_unmodified_schedule(name):
    timeline = resolve(load_preset(name))
    with native.Stream(native.compile_plan(timeline)) as stream:
        assert stream.total_samples == timeline.total_samples
        assert stream.sample_rate == timeline.sample_rate
        assert np.isfinite(stream.read(513)).all()


def test_precision_position_and_lifetime():
    session = short_session()
    raw = native.render_timeline(resolve(session), seed=49)
    with native.Stream(session, seed=49) as stream:
        np.testing.assert_array_equal(stream.read(99), raw[:99])
        assert stream.position == 99
        out = np.empty((len(raw), 2), dtype=np.float32)
        assert stream.read_into(out) == len(raw) - 99
        np.testing.assert_array_equal(out[:-99], raw[99:].astype(np.float32))
        assert not out[-99:].any()
        assert stream.position == len(raw)
        assert stream.read(128).shape == (0, 2)
    stream.close()
    with pytest.raises(ValueError, match="closed"):
        stream.read(1)


def test_reject_bad_inputs():
    plan = native.compile_plan(short_session())
    for bad in [b"", plan[:-1], plan + b"!", b"FAIL" + plan[4:],
                plan[:4] + bytes(4) + plan[8:], plan[:32] + struct.pack("<d", np.nan) + plan[40:]]:
        with pytest.raises(ValueError):
            native.Stream(bad)
    with pytest.raises(ValueError):
        native.Stream(plan, seed=-1)
    with native.Stream(plan) as s:
        frozen = np.empty((4, 2))
        frozen.flags.writeable = False
        for bad in [np.empty(2), np.empty((2, 3)), np.empty((2, 2), dtype=int),
                    np.empty((4, 2))[::2], frozen]:
            with pytest.raises(ValueError):
                s.read_into(bad)
        assert s.position == 0


def test_offline_mastering():
    session = short_session()
    raw = native.render_timeline(resolve(session))
    expected = reference._edge_fade(reference.normalize(raw, session.peak_dbfs),
                                 session.sample_rate, session.edge_fade_s)
    np.testing.assert_allclose(native.render_session(session), expected, atol=1e-14, rtol=0)


def test_cli_native(tmp_path):
    output = tmp_path / "short.wav"
    assert cli.main(["render", str(preset_path("focus-21-gaia")), "--duration", "1",
                     "--seed", "37", "--json", "-o", str(output)]) == 0
    assert output.stat().st_size > 1000
    data = json.loads(output.with_suffix(".json").read_text())
    assert data["engine"] == "zig" and data["seed"] == 37
