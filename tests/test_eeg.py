"""Synthetic ABI fixtures run everywhere. Set LIBEEG_LIBRARY for real driver tests."""
import ctypes as ct
from dataclasses import FrozenInstanceError
import os
from unittest.mock import Mock

import pytest

from farfield import eeg

MESSAGE = dict(epoch=2, ordinal=2**40, arrival_ns=2**60, source=19)


def _install(monkeypatch, *, version=2, invalid_layout=False):
    @eeg._Decode
    def decode(message, emit, ctx):
        raw = (ct.c_int32 * 16)(*range(16))
        event = eeg._Event(message, raw, 9, 33, 1, 0, 0x12, 8, 2, 0, 0, 3)
        if invalid_layout:
            event.channels = 999
        emit(ctx, ct.byref(event))
        raw[0] = 777  # Reuse the borrowed memory before decode returns.
        emit(ctx, ct.byref(event))
        return 0

    @eeg._Command
    def command(index, buf, size, delay):
        if index == 9:
            return 0
        if index != 3:
            return -1
        delay[0] = 200
        ct.memmove(buf, b"\x06p1041\n", 7)
        return 7

    lib = Mock()
    lib.eeg_athena.return_value = ct.pointer(eeg._Driver(version, 256, decode, command))
    load = Mock(return_value=lib)
    monkeypatch.setattr(eeg.ct, "CDLL", load)
    return load


def test_optional_library_lookup(monkeypatch):
    monkeypatch.delenv("LIBEEG_LIBRARY", raising=False)
    monkeypatch.setattr(eeg, "find_library", lambda name: None)
    with pytest.raises(RuntimeError, match="LIBEEG_LIBRARY"):
        eeg.Athena()
    load = _install(monkeypatch)
    monkeypatch.setattr(eeg, "find_library", lambda name: "system")
    assert eeg.Athena().nominal_hz == 256
    load.assert_called_with("system")
    monkeypatch.setenv("LIBEEG_LIBRARY", "env")
    eeg.Athena()
    load.assert_called_with("env")
    eeg.Athena("explicit")
    load.assert_called_with("explicit")


def test_old_driver_rejected_before_decode(monkeypatch):
    _install(monkeypatch, version=1)
    with pytest.raises(RuntimeError, match="ABI 2"):
        eeg.Athena("fixture")


def test_owned_frames_and_provenance(monkeypatch):
    _install(monkeypatch)
    driver = eeg.Athena("fixture")
    first, second = driver.decode(bytes(42), **MESSAGE)
    assert first.frames == (tuple(range(8)), tuple(range(8, 16)))
    assert second.frames[0][0] == 777
    assert (first.sequence, first.tag, first.offset) == (0, 0x12, 9)
    assert all(getattr(first, key) == value for key, value in MESSAGE.items())
    with pytest.raises(FrozenInstanceError):
        first.reason = 3
    assert driver.command(3) == (b"\x06p1041\n", 0.2)
    assert driver.command(9) is None
    with pytest.raises(ValueError):
        driver.command(10)
    with pytest.raises(ValueError):
        driver.command(2**32 + 3)
    with pytest.raises(ValueError):
        driver.decode(b"1", **(MESSAGE | {"ordinal": -1}))
    empty, = driver.decode(b"", **MESSAGE)
    assert (empty.kind, empty.reason, empty.sequence, empty.tag) == ("rejected", 1, None, None)


def test_callback_failure_is_not_swallowed(monkeypatch):
    _install(monkeypatch, invalid_layout=True)
    with pytest.raises(RuntimeError, match="layout"):
        eeg.Athena("fixture").decode(bytes(42), **MESSAGE)


@pytest.mark.skipif(not os.getenv("LIBEEG_LIBRARY"), reason="requires libeeg ABI 2")
def test_real_athena_abi():
    driver = eeg.Athena()
    assert driver.nominal_hz == 256
    assert driver.command(3) == (b"\x06p1041\n", 0.2)
    assert driver.command(driver.stop_index) == (b"\x02h\n", 0)
    assert driver.command(9) is None
    packed = sum(i << (14 * i) for i in range(16)).to_bytes(28, "little")
    packet = bytes([83, 255]) + bytes(7) + b"\x11" + bytes(4) + packed + b"\x47" + bytes(40)
    bad = bytes([14, 0]) + bytes(7) + b"\xff" + bytes(4)
    following = bytes([42, 1]) + bytes(7) + b"\x12" + bytes(4) + packed
    four, motion, rejected, eight = driver.decode(packet + bad + following, **MESSAGE)
    assert four.frames == tuple(tuple(range(i, i + 4)) for i in range(0, 16, 4))
    assert (motion.kind, motion.tag, motion.sequence, motion.offset) == ("aux", 0x47, 255, 42)
    assert (rejected.kind, rejected.tag, rejected.sequence, rejected.reason) == ("rejected", 255, 0, 5)
    assert (rejected.packet_offset, rejected.offset, rejected.length) == (83, 92, 5)
    assert eight.frames == (tuple(range(8)), tuple(range(8, 16)))
    assert (eight.packet_offset, eight.offset, eight.sequence) == (97, 106, 1)
    short, = driver.decode(b"\x2a", **MESSAGE)
    assert (short.kind, short.sequence, short.tag, short.reason) == ("rejected", None, None, 2)
