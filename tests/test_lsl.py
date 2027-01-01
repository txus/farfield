"""Playback event contract without radio, network or audio hardware."""
import json
import sys
import threading
from types import SimpleNamespace

import pytest

from farfield import cli, playback
from farfield.lsl import Markers
from tests.support import preset_path
from tests.test_playback import output


@pytest.fixture
def outlet(monkeypatch):
    received = []
    producer = threading.get_ident()

    def clock():
        assert threading.get_ident() == producer
        return 12.5

    def send(sample, timestamp):
        assert threading.get_ident() != producer
        assert timestamp == 12.5
        marker, = sample
        received.append(json.loads(marker))

    def make(info):
        assert info == ("Kybos.Farfield", "Markers", 1, 0.0, "string", "kybos.farfield.run-1")
        return SimpleNamespace(push_sample=send, wait_for_consumers=lambda timeout: True)

    monkeypatch.setitem(sys.modules, "pylsl", SimpleNamespace(
        StreamInfo=lambda *args: args, StreamOutlet=make, local_clock=clock))
    return received


def test_playback_markers_keep_generated_frame_clock(monkeypatch, outlet):
    output(monkeypatch)
    monkeypatch.setattr(playback, "_terminal_commands", lambda: iter(["oops", "forever", "stop"]))
    assert cli.main(["play", str(preset_path("focus-10")), "--bed", "--duration", "1",
                     "--lsl", "--lsl-session", "run-1"]) == 0
    assert [m["event"] for m in outlet] == ["playback_start", "hold", "stop", "playback_end"]
    for seq, marker in enumerate(outlet, 1):
        assert marker["schema"] == "kybos.events.v1"
        assert marker["source"] == "farfield"
        assert marker["session"] == "run-1"
        assert marker["seq"] == seq
    assert outlet[0]["sample_rate"] == outlet[0]["end_frame"] == 48000
    assert outlet[1]["end_frame"] is None
    assert outlet[-1]["frame"] == outlet[2]["frame"] + 1440  # 30 ms release
    assert outlet[-1]["underruns"] == 0


def test_truncated_preview_and_interrupt(monkeypatch, outlet):
    output(monkeypatch, interrupt=True)
    assert cli.main(["play", str(preset_path("focus-10")), "--duration", "3",
                     "--lsl", "--lsl-session", "run-1"]) == 0
    assert [m["event"] for m in outlet] == ["playback_start", "stop", "playback_end"]
    assert outlet[1]["reason"] == "interrupt"
    assert 0 < outlet[1]["frame"] == outlet[2]["frame"] < outlet[0]["end_frame"]


def test_lsl_is_optional(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "pylsl", None)
    audio = output(monkeypatch)
    args = ["play", str(preset_path("focus-10")), "--duration", "0.25"]
    assert cli.main(args + ["--lsl-session", "run-1"]) == 2
    assert "--lsl-session requires --lsl" in capsys.readouterr().err
    assert cli.main(args + ["--lsl", "--lsl-session", "bad.id"]) == 2
    assert cli.main(args + ["--lsl"]) == 2
    assert "pylsl" in capsys.readouterr().err
    assert not audio
    assert cli.main(args) == 0 and audio


def test_slow_outlet_has_bounded_backlog(outlet, capsys):
    started = threading.Event()
    release = threading.Event()
    with Markers("run-1") as markers:
        send = markers.outlet.push_sample

        def stall(*args, **kwargs):
            started.set()
            assert release.wait(2)
            send(*args, **kwargs)

        markers.outlet.push_sample = stall
        markers.emit("playback_start", frame=0)
        assert started.wait(2)
        for i in range(258):
            markers.emit("feedback", frame=i)
        release.set()
    assert len(outlet) == 257
    assert "LSL markers dropped: 2" in capsys.readouterr().err


def test_feedback_markers_keep_all_decisions(outlet):
    import os
    from farfield.feedback import Config, Feedback, demo_packet
    from farfield.native import BedStream
    from tests.support import load_preset

    if not os.getenv("LIBEEG_LIBRARY"):
        pytest.skip("requires libeeg")
    with Markers("run-1") as markers, BedStream(load_preset("focus-10")) as bed:
        feedback = Feedback(bed, Config(window=4), on_decision=markers.decision)
        try:
            for i in range(4):
                t = i * 10**9 // 128
                feedback.feed(demo_packet(i), epoch=1, ordinal=i,
                              source=19, arrival_ns=t, now_ns=t)
            feedback.reset("disconnected")
        finally:
            feedback.close()
    assert [m["event"] for m in outlet] == ["feedback"] * 3
    assert [m["id"] for m in outlet] == [1, 2, 3]
    assert outlet[0]["first"]["ordinal"] == 0 and outlet[1]["last"]["ordinal"] == 3
    assert outlet[0]["reason"] == "window" and outlet[0]["gain"] < 1
    assert outlet[2]["reason"] == "disconnected" and outlet[2]["gain"] == 1
