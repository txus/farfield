"""Optional libeeg ABI 2 adapter. The caller owns transport and timing."""
from __future__ import annotations

import ctypes as ct
from ctypes.util import find_library
from dataclasses import dataclass
import operator
import weakref
import os
from typing import Literal

SERVICE_UUID = "0000fe8d-0000-1000-8000-00805f9b34fb"
CONTROL_UUID = "273e0001-4c4d-454d-96be-f03bac821358"
DATA_UUIDS = ("273e0013-4c4d-454d-96be-f03bac821358", "273e0014-4c4d-454d-96be-f03bac821358")
STOP_INDEX = 255
_ABI = 2
_KINDS = {1: "samples", 2: "aux", 3: "rejected"}


@dataclass(frozen=True, slots=True)
class Block:
    """An owned copy of one event. Offsets refer to the original notification."""

    kind: Literal["samples", "aux", "rejected"]
    sequence: int | None
    tag: int | None
    packet_offset: int
    offset: int
    frames: tuple[tuple[int, ...], ...] = ()
    reason: int = 0
    epoch: int = 0
    ordinal: int = 0
    arrival_ns: int = 0
    source: int = 0
    length: int = 0


_U32, _U64, _Size = ct.c_uint32, ct.c_uint64, ct.c_size_t


class _Message(ct.Structure):
    _fields_ = [
        ("epoch", _U64), ("ordinal", _U64), ("arrival_ns", _U64), ("source", _U32),
        ("data", ct.c_char_p), ("length", _Size),
    ]


class _Event(ct.Structure):
    _fields_ = [
        ("message", ct.POINTER(_Message)), ("counts", ct.POINTER(ct.c_int32)),
        ("offset", _Size), ("length", _Size), ("kind", _U32), ("sequence", _U32),
        ("tag", _U32), ("channels", _U32), ("frames", _U32), ("packet_offset", _Size),
        ("reason", _U32), ("flags", _U32),
    ]


_Emit = ct.CFUNCTYPE(None, ct.c_void_p, ct.POINTER(_Event))
_Decode = ct.CFUNCTYPE(ct.c_int, ct.POINTER(_Message), _Emit, ct.c_void_p)
_Command = ct.CFUNCTYPE(ct.c_int, _U32, ct.c_void_p, _Size, ct.POINTER(_U32))


class _Driver(ct.Structure):
    _fields_ = [
        ("abi_version", _U32), ("nominal_hz", _U32), ("decode", _Decode), ("command", _Command),
    ]


def _uint(value: int, bits: int) -> int:
    n = operator.index(value)
    if not 0 <= n < 1 << bits:
        raise ValueError(f"{n} does not fit an unsigned {bits}-bit field")
    return n


def _copy(event: _Event, message: _Message) -> Block:
    frames = ()
    if event.kind == 1:
        if (event.channels, event.frames) not in ((4, 4), (8, 2)) or not event.counts:
            raise RuntimeError("Unexpected Athena sample layout")
        # The driver reuses this memory as soon as the callback returns.
        counts = event.counts[:16]
        frames = tuple(tuple(counts[i:i + event.channels]) for i in range(0, 16, event.channels))
    return Block(
        kind=_KINDS[event.kind],
        sequence=event.sequence if event.flags & 1 else None,
        tag=event.tag if event.flags & 2 else None,
        packet_offset=event.packet_offset, offset=event.offset, length=event.length,
        frames=frames, reason=event.reason,
        epoch=message.epoch, ordinal=message.ordinal, arrival_ns=message.arrival_ns,
        source=message.source,
    )


class Athena:
    """Decode complete Athena notifications in arrival order, preserving raw counts."""

    service_uuid = SERVICE_UUID
    control_uuid = CONTROL_UUID
    data_uuids = DATA_UUIDS
    stop_index = STOP_INDEX

    def __init__(self, library: str | os.PathLike | None = None):
        path = library or os.environ.get("LIBEEG_LIBRARY") or find_library("eeg")
        if not path:
            raise RuntimeError("Set LIBEEG_LIBRARY to the libeeg ABI 2 shared library.")
        try:
            self._lib = ct.CDLL(os.fspath(path))
            accessor = self._lib.eeg_athena
        except (OSError, AttributeError) as exc:
            raise RuntimeError(f"Cannot load the libeeg Athena driver from {path}") from exc
        accessor.argtypes = []
        accessor.restype = ct.POINTER(_Driver)
        ptr = accessor()
        if not ptr or ptr.contents.abi_version != _ABI:
            raise RuntimeError("Incompatible libeeg driver. Rebuild with ABI 2.")
        self._driver = ptr.contents
        if not self._driver.decode or not self._driver.command:
            raise RuntimeError("Incomplete libeeg Athena driver")
        self.nominal_hz = self._driver.nominal_hz

    def command(self, index: int) -> tuple[bytes, float] | None:
        """Return the control write and wait in seconds, or None at end of setup."""
        buf, delay = ct.create_string_buffer(7), _U32()
        n = self._driver.command(_uint(index, 32), buf, len(buf), ct.byref(delay))
        if not 0 <= n <= len(buf):
            raise ValueError(f"Invalid Athena command index {index}")
        return (buf.raw[:n], delay.value / 1000) if n else None

    def decode(self, data: bytes, *, epoch: int, ordinal: int, arrival_ns: int,
               source: int) -> list[Block]:
        """Retain valid blocks around a malformed span. Empty input breaks continuity."""
        message = _Message(_uint(epoch, 64), _uint(ordinal, 64), _uint(arrival_ns, 64),
                           _uint(source, 32), bytes(data), len(data))
        if not data:
            # libeeg reports EEG_LENGTH without emitting an event for an empty message.
            return [_copy(_Event(kind=3, reason=1), message)]
        blocks = []
        failure = None

        @_Emit
        def receive(_, event):
            nonlocal failure
            # ctypes would otherwise swallow callback exceptions and return a partial window.
            try:
                blocks.append(_copy(event.contents, message))
            except BaseException as exc:
                failure = exc

        status = self._driver.decode(ct.byref(message), receive, None)
        if failure is not None:
            raise failure
        if not blocks or status != int(any(b.kind == "rejected" for b in blocks)):
            raise RuntimeError(f"Unexpected libeeg decode status {status}")
        return blocks


# Analysis API v1 is additive to the driver ABI. Only feedback loads it.
FEATURES = ("rms", "delta", "theta", "alpha", "beta", "gamma")
QUALITY = ("clean", "rail", "step", "flat", "excess power", "contact", "malformed",
           "counter discontinuity", "arrival gap", "stale", "late", "reconnect",
           "layout change", "missing slot", "out of order", "motion")


class _Config(ct.Structure):
    _fields_ = [
        ("rate", _U32), ("slot", _U32), ("window", _U32), ("baseline_windows", _U32),
        ("low", ct.c_int32), ("high", ct.c_int32), ("max_step", ct.c_double),
        ("min_rms", ct.c_double), ("max_rms", ct.c_double), ("stale_ns", _U64),
        ("counter_modulus", _U32),
    ]


@dataclass(frozen=True)
class Sample:
    epoch: int
    ordinal: int
    offset: int
    index: int


class _Ref(ct.Structure):
    _fields_ = [("epoch", _U64), ("ordinal", _U64), ("offset", _Size), ("index", _U32)]

    def copy(self):
        return Sample(self.epoch, self.ordinal, self.offset, self.index)


class _Features(ct.Structure):
    _fields_ = [
        ("quality", _U32), ("spectral", _U32), ("baseline_count", _U32), ("normalized", _U32),
        ("first", _Ref), ("last", _Ref), ("values", ct.c_double * 6),
        ("mean", ct.c_double * 6), ("deviation", ct.c_double * 6), ("z", ct.c_double * 6),
        ("recent_count", _U32), ("recent_mean", ct.c_double * 6),
        ("recent_deviation", ct.c_double * 6),
    ]


@dataclass(frozen=True)
class Features:
    quality: str
    spectral: bool
    baseline_count: int
    normalized: bool
    first: Sample
    last: Sample
    values: tuple[float, ...]
    mean: tuple[float, ...]
    deviation: tuple[float, ...]
    z: tuple[float, ...]
    recent_count: int
    recent_mean: tuple[float, ...]
    recent_deviation: tuple[float, ...]


_FeatureEmit = ct.CFUNCTYPE(None, ct.c_void_p, ct.POINTER(_Features))


class Analyzer:
    """One serialized native feature stream. Each callback result is copied by value."""

    def __init__(self, driver, *, slot, window, baseline_windows, stale_ns):
        self.driver = driver
        lib = self.lib = driver._lib
        p = ct.c_void_p
        try:
            lib.eeg_analysis_version.restype = _U32
            if lib.eeg_analysis_version() != 1:
                raise RuntimeError("Unsupported libeeg analysis API")
            for name, result, args in (
                ("eeg_athena_config", _Config, [_U32]),
                ("eeg_athena_slot_name", ct.c_char_p, [_U32]),
                ("eeg_analyzer_open", p, [ct.POINTER(_Config)]),
                ("eeg_analyzer_close", None, [p]),
                ("eeg_analyzer_reset", None, [p, ct.c_int]),
                ("eeg_analyzer_tick", ct.c_int, [p, _U64]),
                ("eeg_analyzer_samples", _U64, [p]),
                ("eeg_analyzer_feed", ct.c_int, [p, ct.POINTER(_Driver), ct.POINTER(_Message),
                                                 _U64, ct.c_int, _FeatureEmit, p]),
            ):
                symbol = getattr(lib, name)
                symbol.restype, symbol.argtypes = result, args
        except AttributeError as exc:
            raise RuntimeError("Rebuild libeeg with analysis API v1 and set LIBEEG_LIBRARY") from exc
        config = lib.eeg_athena_config(_uint(slot, 32))
        name = lib.eeg_athena_slot_name(slot)
        if not name:
            raise ValueError("Invalid Athena slot")
        self.label = name.decode()
        config.window = _uint(window, 32)
        config.baseline_windows = _uint(baseline_windows, 32)
        config.stale_ns = _uint(stale_ns, 64)
        self._ptr = lib.eeg_analyzer_open(ct.byref(config))
        if not self._ptr:
            raise ValueError("Invalid libeeg analysis parameters or allocation failure")
        self._release = weakref.finalize(self, lib.eeg_analyzer_close, self._ptr)

    def close(self):
        self._release()

    def _handle(self):
        if not self._release.alive:
            raise ValueError("Feedback controller closed")
        return self._ptr

    @property
    def samples(self):
        return self.lib.eeg_analyzer_samples(self._handle())

    def reset(self, *, recalibrate=False):
        self.lib.eeg_analyzer_reset(self._handle(), recalibrate)

    def tick(self, now_ns):
        return bool(self.lib.eeg_analyzer_tick(self._handle(), _uint(now_ns, 64)))

    def feed(self, data, *, epoch, ordinal, arrival_ns, source, now_ns, contact_ok=True):
        message = _Message(_uint(epoch, 64), _uint(ordinal, 64), _uint(arrival_ns, 64),
                           _uint(source, 32), bytes(data), len(data))
        results = []
        failure = None

        @_FeatureEmit
        def receive(_, ptr):
            nonlocal failure
            try:
                f = ptr.contents
                results.append(Features(QUALITY[f.quality], bool(f.spectral), f.baseline_count,
                                        bool(f.normalized), f.first.copy(), f.last.copy(),
                                        tuple(f.values), tuple(f.mean), tuple(f.deviation), tuple(f.z),
                                        f.recent_count, tuple(f.recent_mean), tuple(f.recent_deviation)))
            except BaseException as exc:
                failure = exc

        status = self.lib.eeg_analyzer_feed(self._handle(), ct.byref(self.driver._driver),
                                            ct.byref(message), _uint(now_ns, 64),
                                            bool(contact_ok), receive, None)
        if failure is not None:
            raise failure
        if status:
            raise RuntimeError("libeeg rejected the driver or analysis configuration")
        return results
