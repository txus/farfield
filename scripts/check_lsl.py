"""Opt-in LSL integration smoke test with sibling checkouts. No audio or hardware."""
import json
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

import pylsl

from farfield.lsl import FeatureInput, Markers
from farfield.native import BedStream
from farfield.session import load_session


ROOT = Path(__file__).resolve().parents[1]


def inlet(source_id):
    hits = pylsl.resolve_byprop("source_id", source_id, timeout=5)
    assert len(hits) == 1, source_id
    target = pylsl.StreamInlet(hits[0], recover=False)
    target.open_stream(4)
    return target


def marker(target, session, source, seq):
    row, timestamp = target.pull_sample(timeout=4)
    assert row and timestamp, (source, seq)
    msg = json.loads(row[0])
    assert msg["source"] == source and msg["session"] == session, msg
    assert msg["schema"] == "kybos.events.v1" and msg["seq"] == seq
    return msg["event"]


def check_draw(session):
    script = ROOT.parent / "qreg-2000/host/lsl_draw.py"
    with subprocess.Popen([sys.executable, str(script), "--lsl", "--lsl-session", session,
                           "--synthetic", "--wait", "10"]) as draw:
        receiver = inlet("kybos.qreg." + session)
        assert marker(receiver, session, "qreg", 1) == "draw_requested"
        assert marker(receiver, session, "qreg", 2) == "draw_completed"
        receiver.close_stream()
        assert draw.wait(5) == 0


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions for this smoke test")
    sys.path.insert(0, str(ROOT.parent / "libeeg/python"))
    from libeeg.lsl import Publisher, simulated

    session = "smoke_" + uuid4().hex[:12]
    check_draw(session)
    pub = Publisher(session, synthetic=True)
    prefix = f"kybos.libeeg.{session}."
    eeg = inlet(prefix + "libeeg")
    features = inlet(prefix + "features")
    counts = inlet(prefix + "counts8")
    preset = load_session(ROOT / "presets/focus-10.yaml")
    try:
        with BedStream(preset, seed=3) as bed, Markers(session) as audio, FeatureInput(
            bed, session, "alpha", on_decision=audio.decision
        ) as control:
            events = inlet("kybos.farfield." + session)
            for out in (audio.outlet, pub.markers, pub.features, pub.normalized, pub.raw[8]):
                assert out.wait_for_consumers(3)
            audio.emit("playback_start", frame=0, sample_rate=bed.sample_rate)
            assert marker(events, session, "farfield", 1) == "playback_start"
            start = time.monotonic()
            for i in range(6 * 128):
                time.sleep(max(0, start + i / 128 - time.monotonic()))
                pub.feed(simulated(i))
                control.update()
                bed.read(375)
            time.sleep(0.25)
            control.update()
            assert marker(eeg, session, "libeeg", 1) == "connected"
            assert marker(eeg, session, "libeeg", 2) == "packet"
            assert marker(events, session, "farfield", 2) == "feedback"
            values, _ = features.pull_sample(timeout=2)
            assert len(values) == 6 and 1900 < values[3] < 2200, values
            rows = [counts.pull_sample(timeout=1)[0] for _ in range(256)]
            assert all(rows) and rows[0] == [8192] * 8
            decisions = control.feedback.decisions
            assert any(d.gain == 0.75 for d in decisions), decisions
            assert decisions[-1].gain == 1
            time.sleep(1.6)
            control.update()
            assert decisions[-1].reason == "stale"
            events.close_stream()
    finally:
        pub.close()
        for receiver in (eeg, features, counts):
            receiver.close_stream()
    print("Passed QREG draw, raw samples, alpha power, feedback markers and stale recovery.")


if __name__ == "__main__":
    main()
