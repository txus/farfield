"""Exercise libeeg feature reception without network discovery or hardware."""
import math
import sys
import threading
from types import SimpleNamespace

import pytest

from farfield import cli
from farfield.eeg import FEATURES
from farfield.lsl import FeatureInput
from farfield.native import BedStream
from tests.support import load_preset, preset_path
from tests.test_playback import output


class Channel:
    def __init__(self, names, units, i=0):
        self.names, self.units, self.i = names, units, i

    def empty(self):
        return self.i == len(self.names)

    def next_sibling(self, name):
        return Channel(self.names, self.units, self.i + 1)

    def child_value(self, key):
        return (self.names if key == "label" else self.units)[self.i]


def model(monkeypatch, kind="Normalized"):
    source = "kybos.libeeg.study." + kind.lower()
    values = {"slot": "0", "session": "study", "synthetic": "true"}
    units = ["z"] * 6 if kind == "Normalized" else ["counts"] + ["counts^2"] * 5
    channel = Channel(list(FEATURES), units)
    desc = SimpleNamespace(child_value=values.get,
                           child=lambda key: SimpleNamespace(child=lambda name: channel))
    info = SimpleNamespace(name=lambda: "Kybos." + kind, source_id=lambda: source,
                           type=lambda: kind, channel_count=lambda: 6, channel_format=lambda: 2,
                           nominal_srate=lambda: 0.0, desc=lambda: desc)
    host = threading.get_ident()
    read = threading.Event()
    incoming = [([128, 0, 0, 1, 0, 0], 102.0)]

    def pull(timeout):
        assert threading.get_ident() != host and timeout <= 0.1
        if incoming:
            return incoming.pop()
        read.set()
        threading.Event().wait(0.005)
        return None, None

    def resolve(prop, value, minimum, timeout):
        assert prop == "source_id" and value == source and minimum == 2 and timeout < 3
        return [info]

    inlet = SimpleNamespace(info=lambda timeout: info, pull_sample=pull,
                            time_correction=lambda timeout: -2.0, close_stream=lambda: None)
    api = SimpleNamespace(cf_double64=2, local_clock=lambda: 100.0,
                          resolve_byprop=resolve, StreamInlet=lambda *a, **k: inlet)
    monkeypatch.setitem(sys.modules, "pylsl", api)
    return api, info, channel, read


@pytest.fixture
def bed():
    with BedStream(load_preset("focus-10")) as stream:
        yield stream


@pytest.mark.parametrize("kind,feature", [("Normalized", "alpha"), ("Features", "rms")])
def test_corrected_feature_on_worker_and_timeout(bed, monkeypatch, kind, feature):
    api, _, _, read = model(monkeypatch, kind)
    with FeatureInput(bed, "study", feature) as control:
        assert read.wait(1)
        control.update()
        assert control.feedback.decisions[-1].gain == pytest.approx(0.875)
        api.local_clock = lambda: 101.6
        control.update()
        assert control.feedback.decisions[-1].reason == "stale"
        assert control.feedback.decisions[-1].gain == 1
        control.update()
        assert len(control.feedback.decisions) == 2


def test_bad_input_and_disconnect_restore_unity(monkeypatch, bed):
    api, _, _, _ = model(monkeypatch)
    c = FeatureInput(bed, "study", "alpha")
    def submit(seq, stamp, value):
        c._pending.append((seq, stamp, [0, 0, 0, value, 0, 0]))
        c.update()
        return c.feedback.decisions[-1]

    assert submit(1, 99.0, 4).gain == 0.75
    assert submit(2, 99.0, 4).gain == 1  # duplicate
    assert submit(3, 99.2, math.nan).reason == "unavailable"
    assert submit(4, 101.0, 4).gain == 1  # future
    assert submit(5, 95.0, 4).gain == 1  # expired
    assert submit(7, 100.0, 4).gain == 0.75
    assert c.feedback.decisions[-2].reason == "gap"
    c._failure = RuntimeError("lost")
    c.update()
    assert c.feedback.decisions[-1].reason == "disconnected"
    assert c.feedback.decisions[-1].gain == 1


@pytest.mark.parametrize("fault", ["wrong-id", "units", "labels", "multiple", "absent", "format"])
def test_fail_closed_on_wrong_stream(bed, monkeypatch, fault):
    api, info, channel, _ = model(monkeypatch)
    if fault == "wrong-id":
        info.source_id = lambda: "other"
    elif fault == "units":
        channel.units[3] = "counts^2"
    elif fault == "labels":
        channel.names[2] = "beta"
    elif fault in ("multiple", "absent"):
        api.resolve_byprop = lambda *a, **kw: [info, info] if fault == "multiple" else []
    else:
        info.channel_format = lambda: 1
    with pytest.raises(ValueError):
        with FeatureInput(bed, "study", "alpha"):
            pytest.fail("accepted invalid stream")


def test_cli_input_without_lib_or_bluetooth(monkeypatch):
    model(monkeypatch)
    monkeypatch.setitem(sys.modules, "bleak", None)
    monkeypatch.delenv("LIBEEG_LIBRARY", raising=False)
    captured = output(monkeypatch)
    args = ["play", str(preset_path("focus-10")), "--duration", "0.5",
            "--lsl-input", "study", "--eeg-feature", "alpha"]
    assert cli.main(args) == 2
    assert cli.main(args + ["--bed", "--eeg-slot", "0"]) == 2
    assert cli.main(args + ["--bed", "--baseline-windows", "4"]) == 2
    assert not captured
    assert cli.main(args + ["--bed"]) == 0
    assert captured
