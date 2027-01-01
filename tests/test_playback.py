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
