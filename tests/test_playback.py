"""Exercise the playback producer and device callback without live speakers."""
import sys
from types import SimpleNamespace

import numpy as np
import pytest

from farfield import cli, playback
from tests.support import preset_path


class Stop(Exception):
    pass


def output(monkeypatch, *, interrupt=False):
    captured = []

    class Device:
        def __init__(self, *, samplerate, channels, blocksize, dtype, callback):
            assert (samplerate, channels, dtype) == (48000, 2, "float32")
            self.size = blocksize
            self.callback = callback
            self.active = True

        def __enter__(self):
            monkeypatch.setattr(playback.time, "sleep", self.tick)
            return self

        def __exit__(self, *exc):
            pass

        def tick(self, seconds):
            nonlocal interrupt
            if interrupt and len(captured) == 3:
                interrupt = False
                raise KeyboardInterrupt
            assert len(captured) < 20
            buf = np.empty((self.size, 2), dtype=np.float32)
            captured.append(buf)
            try:
                self.callback(buf, self.size, None, SimpleNamespace(output_underflow=False))
            except Stop:
                self.active = False

    monkeypatch.setitem(sys.modules, "sounddevice", SimpleNamespace(
        OutputStream=Device, CallbackStop=Stop, PortAudioError=OSError))
    return captured


def test_preview_fixed_schedule_streams_and_pads(monkeypatch, tmp_path):
    captured = output(monkeypatch)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["play", str(preset_path("focus-10")), "--duration", "0:00.321",
                     "--volume", "1", "--seed", "4"]) == 0
    data = np.concatenate(captured)
    assert len(captured) == 7
    assert 0 < np.abs(data).max() <= 0.500001
    assert not data[0].any()
    assert not data[round(0.321 * 48000) - 1:].any()
    assert not list(tmp_path.iterdir())


def test_stop_fades_next_audible_block(monkeypatch):
    captured = output(monkeypatch, interrupt=True)
    assert cli.main(["play", str(preset_path("focus-21-gaia")), "--duration", "3"]) == 0
    assert len(captured) == 4
    assert captured[-1][0].any()
    assert not captured[-1][-1].any()


@pytest.mark.parametrize("volume", ["-1", "nan", "2"])
def test_invalid_volume(volume, capsys):
    assert cli.main(["play", str(preset_path("focus-10")), "--volume", volume]) == 2
    assert "--volume" in capsys.readouterr().err


def test_missing_portaudio(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "sounddevice", None)
    assert cli.main(["play", str(preset_path("focus-10"))]) == 2
    assert "PortAudio" in capsys.readouterr().err


def test_timed_bed_ignores_program_minimum(monkeypatch):
    # The full alert program has a long entry and return. A standalone
    # bed begins at the hold and can be shorter than either transition.
    captured = output(monkeypatch)
    assert cli.main(["play", str(preset_path("alert")), "--bed",
                     "--duration", "0:00.321"]) == 0
    data = np.concatenate(captured)
    assert len(captured) == 7
    end = round(0.321 * 48000)
    assert data[1:end - 1].any()
    assert not data[0].any()
    assert not data[end - 1:].any()


def test_indefinite_bed_ctrl_c_ignores_redirected_input(monkeypatch, capsys):
    captured = output(monkeypatch, interrupt=True)
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(isatty=lambda: False))
    assert cli.main(["play", str(preset_path("focus-10")), "--bed"]) == 0
    assert "until stopped" in capsys.readouterr().out
    assert len(captured) == 4
    assert captured[-1][0].any()
    assert not captured[-1][-1].any()


def test_terminal_extends_then_shortens_hold(monkeypatch):
    captured = output(monkeypatch)
    commands = ["forever", None, None, "0:00.073"]
    monkeypatch.setattr(playback, "_terminal_commands", lambda: iter(commands))
    assert cli.main(["play", str(preset_path("focus-10")), "--bed",
                     "--duration", "0.25"]) == 0
    # Four blocks prefilled, two more written before the 73 ms hold request.
    data = np.concatenate(captured)
    assert len(captured) == 8
    end = round(0.373 * 48000)
    assert data[round(0.25 * 48000):end - 1].any()
    assert not data[end - 1:].any()


def test_invalid_command_preserves_hold_until_stop(monkeypatch, capsys):
    captured = output(monkeypatch)
    monkeypatch.setattr(playback, "_terminal_commands", lambda: iter(["oops", "stop"]))
    assert cli.main(["play", str(preset_path("focus-10")), "--bed",
                     "--segment", "1"]) == 0
    assert "Hold unchanged" in capsys.readouterr().err
    assert len(captured) == 5
    # Native stop drains 30 ms of release in the final 50 ms block.
    assert captured[-1][0].any()
    assert not captured[-1][1439:].any()


def test_compile_reusable_bed_plan(tmp_path):
    from farfield.native import BedStream

    path = tmp_path / "test.ffbd"
    assert cli.main(["compile", str(preset_path("focus-10")), "--bed",
                     "--segment", "2", "-o", str(path)]) == 0
    plan = path.read_bytes()
    assert plan.startswith(b"FFBD")
    with BedStream(plan, duration=0.25) as bed:
        assert bed.total_samples == 12000
    with BedStream(plan) as bed:
        assert bed.total_samples is None


@pytest.mark.parametrize("options", [
    ["--segment", "0"],
    ["--bed", "--segment", "-1"],
    ["--bed", "--segment", "888"],
    ["--bed", "--duration", "0"],
])
def test_bad_bed_arguments(monkeypatch, options):
    captured = output(monkeypatch)
    assert cli.main(["play", str(preset_path("focus-10")), *options]) == 2
    assert not captured


def test_reject_compile_time_bed_timer(tmp_path):
    path = tmp_path / "bad.ffbd"
    assert cli.main(["compile", str(preset_path("alert")), "--bed",
                     "--duration", "500", "-o", str(path)]) == 2
    assert not path.exists()


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX terminal polling")
def test_terminal_polling_without_waiting_for_newline(monkeypatch):
    import os
    import select

    master, slave = os.openpty()
    with os.fdopen(master, "wb", buffering=0) as writer, os.fdopen(slave) as reader:
        monkeypatch.setattr(sys, "stdin", reader)
        commands = playback._terminal_commands()
        assert next(commands) is None
        writer.write(b"0:10")
        assert next(commands) is None
        writer.write(b"\n")
        assert select.select([reader], [], [], 1)[0]
        assert next(commands).strip() == "0:10"
        assert next(commands) is None
