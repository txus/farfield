import os
from collections import deque

import numpy as np
import pytest

from farfield import cli
from farfield.feedback import Config, Feedback, demo_packet
from farfield.muse import MuseInput
from farfield.native import BedStream
from tests.support import load_preset, preset_path
from tests.test_playback import output


@pytest.fixture
def bed():
    with BedStream(load_preset("focus-10"), seed=7) as stream:
        yield stream


@pytest.fixture
def controller(bed):
    if not os.getenv("LIBEEG_LIBRARY"):
        pytest.skip("set LIBEEG_LIBRARY to exercise the libeeg ABI 2 integration")
    f = Feedback(bed, Config(window=4, ramp_seconds=0.01))
    yield f
    f.close()


def send(f, i, data=None, *, epoch=1, delay=0):
    ns = i * 8_000_000
    f.feed(demo_packet(i) if data is None else data, epoch=epoch, ordinal=i,
           source=19, arrival_ns=ns, now_ns=ns + delay)


def test_real_driver_to_stereo_and_stale_recovery(bed, controller):
    f = controller
    send(f, 0)
    assert not f.decisions
    send(f, 1)
    event = f.decisions[-1]
    assert event.frame == 0 and event.gain == pytest.approx(0.96875)
    assert (event.first.ordinal, event.last.ordinal, event.last.index) == (0, 1, 1)
    with BedStream(load_preset("focus-10"), seed=7) as ref:
        baseline = ref.read(2400)
        actual = bed.read(1200)
        np.testing.assert_array_equal(actual[480:], baseline[480:1200] * event.gain)
        f.tick(508_000_000)
        assert f.decisions[-1].reason == "stale"
        restored = bed.read(1200)
        np.testing.assert_array_equal(restored[480:], baseline[1680:])


@pytest.mark.parametrize("problem", ["counter", "malformed", "late", "rail", "ordinal", "epoch"])
def test_discontinuities_break_windows(controller, problem):
    f = controller
    send(f, 0)
    if problem == "counter":
        send(f, 1, demo_packet(0))
    elif problem == "malformed":
        send(f, 1, demo_packet(1) + b"\0")
    elif problem == "late":
        send(f, 1, delay=500_000_000)
    elif problem == "rail":
        send(f, 1, demo_packet(1)[:14] + bytes(28))
    elif problem == "ordinal":
        send(f, 2)
    else:
        send(f, 1, epoch=2)
    assert f.decisions and all(d.gain == 1 and d.reason != "window" for d in f.decisions)


def test_counter_wrap_and_mixed_packets(controller):
    f = controller
    send(f, 0, demo_packet(255) + demo_packet(256))
    assert f.decisions[-1].last.offset == 51
    send(f, 1, demo_packet(257))
    send(f, 2, demo_packet(259))
    assert f.decisions[-1].reason == "counter discontinuity"
    send(f, 3, demo_packet(260))
    assert f.decisions[-1].gain == 1
    send(f, 4, demo_packet(261))
    assert f.decisions[-1].gain == pytest.approx(0.75)


def test_disconnect_and_overrun(controller):
    f = controller
    send(f, 0)
    source = object.__new__(MuseInput)
    source.feedback = f
    source.pending = deque([(3, 0, 19, demo_packet(3))])
    source.disabled, source.failure, source.ready = False, None, None
    source.update()
    assert any(d.reason == "arrival gap" for d in f.decisions)
    source.failure = "test"
    source.update()
    assert source.disabled and f.decisions[-1].reason == "disconnected"


@pytest.mark.parametrize("size", [1, 257, 512, 1027])
def test_scheduled_gain_is_block_independent(size):
    def render(n):
        with BedStream(load_preset("focus-10"), seed=23) as stream:
            stream.schedule_gain(510, 0.75, 120)
            stream.schedule_gain(555, 1.0, 113)
            return np.concatenate([stream.read(min(n, 2400-i)) for i in range(0, 2400, n)])
    np.testing.assert_array_equal(render(size), render(2400))


def test_gain_limits_and_stop(bed):
    for gain in (-1, 1.01, float("nan")):
        with pytest.raises(ValueError):
            bed.schedule_gain(0, gain, 100)
    bed.read(1)
    with pytest.raises(ValueError, match="past"):
        bed.schedule_gain(0, 1, 10)
    bed.stop()
    with pytest.raises(ValueError, match="inactive"):
        bed.schedule_gain(1, 1, 10)


def test_cli_synthetic_playback(controller, monkeypatch, capsys):
    captured = output(monkeypatch)
    assert cli.main(["play", str(preset_path("focus-10")), "--bed",
                     "--feedback-demo", "--duration", "0:00.800"]) == 0
    assert "Feedback processed 192 EEG frames" in capsys.readouterr().out
    assert np.concatenate(captured).any()


def test_feedback_requires_bed(capsys):
    assert cli.main(["play", str(preset_path("focus-10")), "--feedback-demo"]) == 2
    assert "--bed" in capsys.readouterr().err


def test_mixed_notification_cannot_apply_partial_decision(controller):
    f = controller
    send(f, 0, demo_packet(0) + demo_packet(1) + b"\x00")
    assert f.sample_count == 0 and f.window_count == 0
    assert f.decisions[-1].reason == "malformed"
    send(f, 1, demo_packet(2))
    assert f.window_count == 0
    send(f, 2, demo_packet(3))
    assert f.window_count == 1
    f.close()
    with pytest.raises(ValueError, match="closed"):
        send(f, 3)


def test_auxiliary_does_not_keep_data_fresh(controller):
    f = controller
    send(f, 0)
    send(f, 1)
    motion = bytes([50, 2]) + bytes(7) + b"\x47" + bytes(40)
    send(f, 2, motion)
    f.tick(508_000_000)
    assert f.decisions[-1].reason == "stale"
    assert f.decisions[-1].gain == 1


def test_rail_returns_to_baseline(controller):
    f = controller
    send(f, 0)
    send(f, 1)
    assert f.decisions[-1].gain < 1
    send(f, 2, demo_packet(2)[:14] + bytes(28))
    assert f.decisions[-1].reason == "rail" and f.decisions[-1].gain == 1


@pytest.mark.parametrize("feature", ["delta", "theta", "alpha", "beta", "gamma"])
def test_personal_band_feedback_and_reconnect(bed, controller, feature):
    from farfield.eeg import FEATURES
    f = Feedback(bed, Config(feature=feature, baseline_windows=4), decoder=controller.decoder)
    try:
        index = FEATURES.index(feature)
        for i in range(6 * 128):
            send(f, i, demo_packet(i, feature))
            if i % 128 == 127:
                assert f.latest.spectral
                assert max(f.latest.values[1:]) == f.latest.values[index]
                if i < 512:
                    assert f.decisions[-1].reason == "calibrating"
                    assert f.decisions[-1].gain == 1
                elif i == 639:
                    assert f.latest.normalized and f.latest.z[index] > 2
                    assert f.decisions[-1].gain == 0.75
                else:
                    assert f.latest.z[index] < 0 and f.decisions[-1].gain == 1
        assert f.latest.baseline_count == 4
        send(f, 768, demo_packet(0, feature), epoch=2)
        assert f.decisions[-1].reason == "reconnect"
        for i in range(1, 128):
            send(f, i + 768, demo_packet(i, feature), epoch=2)
        assert f.latest.baseline_count == 1 and not f.latest.normalized
    finally:
        f.close()


def test_motion_contact_and_silent_input_veto(controller):
    f = controller
    send(f, 0)
    motion = bytearray(50)
    motion[0], motion[1], motion[9] = 50, 2, 0x47
    motion[20:22] = (-4096).to_bytes(2, "little", signed=True)
    send(f, 1, demo_packet(1) + motion)
    assert f.latest.quality == "motion" and f.window_count == 0
    f.feed(demo_packet(3), epoch=1, ordinal=2, source=19,
           arrival_ns=20_000_000, now_ns=20_000_000, contact_ok=False)
    assert f.latest.quality == "contact"
    for i in (3, 4):
        packet = demo_packet(i)
        send(f, i, packet[:28] + packet[14:28])
    assert f.latest.quality == "flat" and f.decisions[-1].gain == 1


def test_constant_baseline_stays_neutral(bed, controller):
    f = Feedback(bed, Config(window=4, baseline_windows=2), decoder=controller.decoder)
    try:
        for i in range(6):
            send(f, i)
        assert f.latest.normalized and f.latest.deviation[0] == 0
        assert f.decisions[-1].reason == "constant baseline"
        assert f.decisions[-1].gain == 1
    finally:
        f.close()


def test_feature_gain_limits():
    from farfield.native import feature_gain
    assert feature_gain(1, 2, .25) == .875
    assert feature_gain(10, 2, .25) == .75
    assert feature_gain(-2, 2, .25) == 1
    assert feature_gain(float("nan"), 2, .25) == 1


def test_cli_rejects_bad_calibration(capsys):
    assert cli.main(["play", str(preset_path("focus-10")), "--bed", "--feedback-demo",
                     "--eeg-feature", "alpha", "--baseline-windows", "1"]) == 2
    assert "--baseline-windows" in capsys.readouterr().err


def test_recent_statistics_and_calibration_survive_different_events(controller):
    f = controller
    for i in range(20):
        send(f, i)
    assert f.latest.recent_count == 8
    assert f.latest.recent_mean[0] == pytest.approx(32)
    assert f.latest.recent_deviation[0] == 0
    send(f, 20, b"")
    assert f.latest.quality == "malformed"
    send(f, 21)
    send(f, 22)
    assert f.latest.recent_count == 1


def test_cli_band_playback_and_selection(controller, monkeypatch, capsys):
    captured = output(monkeypatch)
    assert cli.main(["play", str(preset_path("focus-10")), "--bed",
                     "--feedback-demo", "--eeg-feature", "alpha",
                     "--duration", "0:00.800"]) == 0
    assert "alpha feedback" in capsys.readouterr().out
    assert np.concatenate(captured).any()
