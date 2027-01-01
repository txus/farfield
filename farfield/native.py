"""Python compiler and streaming bindings for the Zig engine."""
from __future__ import annotations

import ctypes as ct
from dataclasses import replace
import math
from functools import cache
import operator
import os
from pathlib import Path
import struct
import sys
import threading
import weakref

import numpy as np

from ._noise import noises
from ._tones import tones
from ._tables import tables
from ._validation import db_to_gain, validate_timeline
from .session import Session
from .timeline import Timeline, resolve

_VERSION = 1
_HEADER = struct.Struct("<4sIIIIIQ")


def _path() -> Path:
    if path := os.environ.get("FARFIELD_LIBRARY"):
        return Path(path).resolve()
    package = Path(__file__).resolve().parent
    name = {"darwin": "libfarfield.dylib", "win32": "farfield.dll"}.get(sys.platform, "libfarfield.so")
    bundled = package / name
    if bundled.is_file():
        return bundled
    return package.parent / "zig-out" / ("bin" if sys.platform == "win32" else "lib") / name


def available() -> bool:
    """Is there a native build? Incompatible builds raise on first use."""
    return _path().is_file()


@cache
def _library(path: Path):
    try:
        lib = ct.CDLL(str(path))
    except OSError as exc:
        raise RuntimeError(
            f"Cannot load {path}. Run zig build -Doptimize=ReleaseFast or set FARFIELD_LIBRARY."
        ) from exc
    p, size, u64 = ct.c_void_p, ct.c_size_t, ct.c_uint64
    for name, result, args in (
        ("ff_version", ct.c_uint32, []),
        ("ff_open", p, [ct.c_char_p, size, u64]),
        ("ff_open_bed", p, [ct.c_char_p, size, u64]),
        ("ff_set_hold", ct.c_bool, [p, u64]),
        ("ff_schedule_gain", ct.c_int, [p, u64, ct.c_double, u64]),
        ("ff_cancel_gain", None, [p]),
        ("ff_feature_gain", ct.c_double, [ct.c_double, ct.c_double, ct.c_double]),
        ("ff_stop", None, [p]),
        ("ff_close", None, [p]),
        ("ff_rate", ct.c_uint32, [p]),
        ("ff_position", u64, [p]),
        ("ff_frames", u64, [p]),
        ("ff_master", ct.c_bool, [p, size, ct.c_double, size]),
        ("ff_read", size, [p, p, size]),
        ("ff_read_f32", size, [p, p, size]),
    ):
        func = getattr(lib, name, None)
        if func is None:
            raise RuntimeError(f"Native library lacks {name}. Rebuild the Zig library.")
        func.restype, func.argtypes = result, args
    if lib.ff_version() != _VERSION:
        raise RuntimeError("Farfield ABI mismatch. Rebuild the Zig library.")
    return lib


def feature_gain(value: float, full_scale: float, max_attenuation: float) -> float:
    """Map a scalar feature to a bounded stereo gain, with unity for invalid inputs."""
    return _library(_path()).ff_feature_gain(value, full_scale, max_attenuation)


def compile_plan(source: Session | Timeline) -> bytes:
    """Compile a resolved finite schedule for a native host without loading Zig."""
    tl = resolve(source) if isinstance(source, Session) else source
    return _encode(tl, b"FFPL")


# Zero-based sustained sections in the multi-section Quick Play presets.
# Keep the selection in the compiler. Hosts need only the resulting plan.
_BED_SEGMENTS = {
    "alert": 1, "attention": 1, "concentration": 1, "relaxation": 1, "focus-3": 1,
    "focus-10": 2, "focus-12": 2, "focus-15": 4, "focus-21": 4,
    "focus-10-mss": 1, "focus-12-mss": 2, "focus-15-mss": 3, "focus-21-mss": 6,
}


def compile_bed(session: Session, *, segment: int | None = None) -> bytes:
    """Compile a standalone section with a 20-minute glide and no program return."""
    if segment is None:
        segment = 0 if len(session.segments) == 1 else _BED_SEGMENTS.get(session.name)
    if segment is None:
        raise ValueError(f"{session.name} has no default bed. Select a zero-based --segment index.")
    index = operator.index(segment)
    if not 0 <= index < len(session.segments):
        raise ValueError(f"segment must be between 0 and {len(session.segments) - 1}")
    section = replace(session.segments[index], duration_s=1200, overlap_s=0)
    standalone = replace(session, segments=(section,), emerge=None)
    return _encode(resolve(standalone), b"FFBD")


def _encode(tl: Timeline, magic: bytes) -> bytes:
    validate_timeline(tl)
    if not 0 < tl.sample_rate <= 384000 or not 0 < tl.total_samples <= 2**52:
        raise ValueError("Invalid native rate or frame count")
    voices = tones(tl)
    beds, bands = noises(tl)
    extra, payload = tables(tl)
    if len(extra):
        beds = np.concatenate((beds, extra))
    if len(voices) > 65536 or len(beds) > 128:
        raise ValueError("Too many native voices or noise layers")
    return b"".join((
        _HEADER.pack(magic, _VERSION, tl.sample_rate, len(voices), len(beds), 0, tl.total_samples),
        voices.astype("<f8", copy=False).tobytes(),
        beds.astype("<f8", copy=False).tobytes(),
        bands,
        payload,
    ))


class _Reader:
    """Pull raw stereo frames on a worker. The host owns playback gain and buffering."""

    def _open(self, plan: bytes, seed: int, *, bed: bool):
        seed = operator.index(seed)
        if not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        self._lib = _library(_path())
        self._lock = threading.Lock()
        opener = self._lib.ff_open_bed if bed else self._lib.ff_open
        self._ptr = opener(plan, len(plan), seed)
        if not self._ptr:
            raise ValueError("Native engine rejected plan or could not allocate stream")
        self._close = weakref.finalize(self, self._lib.ff_close, self._ptr)
        self.sample_rate = self._lib.ff_rate(self._ptr)

    def __enter__(self):
        return self

    def close(self):
        with self._lock:
            self._close()

    def __exit__(self, *exc):
        self.close()

    def _handle(self):
        if not self._close.alive:
            raise ValueError("Stream is closed")
        return self._ptr

    @property
    def position(self) -> int:
        with self._lock:
            return self._lib.ff_position(self._handle())

    def read_into(self, out: np.ndarray) -> int:
        """Return frames written, zero-padding any unused tail on EOF."""
        if (not isinstance(out, np.ndarray) or out.ndim != 2 or out.shape[1] != 2
                or out.dtype not in (np.float32, np.float64) or not out.flags.carray):
            raise ValueError("Expected writable, aligned C-contiguous (frames, 2) float32/64")
        read = self._lib.ff_read if out.dtype == np.float64 else self._lib.ff_read_f32
        with self._lock:
            return read(self._handle(), out.ctypes.data, len(out))

    def read(self, frames: int) -> np.ndarray:
        out = np.empty((frames, 2), dtype=np.float64)
        return out[:self.read_into(out)]


class Stream(_Reader):
    """Read an entire finite program at its authored sample rate."""

    def __init__(self, source: Session | Timeline | bytes, seed: int = 0):
        plan = source if isinstance(source, bytes) else compile_plan(source)
        self._open(plan, seed, bed=False)
        self.total_samples = self._lib.ff_frames(self._ptr)


class BedStream(_Reader):
    """Sustain a standalone section until stopped or its optional timer expires."""

    def __init__(self, source: Session | bytes, seed: int = 0, *,
                 segment: int | None = None, duration: float | None = None):
        if isinstance(source, bytes):
            if segment is not None:
                raise ValueError("A compiled bed already selects its segment")
            plan = source
        else:
            plan = compile_bed(source, segment=segment)
        self._open(plan, seed, bed=True)
        if duration is not None:
            try:
                self.set_hold(duration)
            except Exception:
                self.close()
                raise

    @property
    def total_samples(self) -> int | None:
        """Absolute end frame, or None while indefinite."""
        with self._lock:
            return self._lib.ff_frames(self._handle()) or None

    def set_hold(self, seconds: float | None) -> None:
        """Set time remaining from the next generated frame. None clears the timer."""
        frames = 0
        if seconds is not None:
            value = seconds * self.sample_rate
            if not math.isfinite(value) or not 1 <= round(value) < 2**64:
                raise ValueError("Hold duration must be positive and fit the frame clock")
            frames = round(value)
        with self._lock:
            if not self._lib.ff_set_hold(self._handle(), frames):
                raise ValueError("Bed is stopping, ended or the deadline exceeds the frame clock")

    def schedule_gain(self, frame: int, gain: float, ramp_frames: int) -> None:
        """Ramp both ears at an absolute synthesis frame. A gain of 1 is neutral."""
        frame, ramp_frames = operator.index(frame), operator.index(ramp_frames)
        if not (0 <= frame < 2**64 and 0 < ramp_frames < 2**64):
            raise ValueError("Invalid gain frame or ramp length")
        with self._lock:
            status = self._lib.ff_schedule_gain(self._handle(), frame, gain, ramp_frames)
        if status:
            errors = {1: "inactive bed", 2: "past frame", 3: "invalid gain",
                      4: "empty ramp", 5: "frame overflow", 6: "queue full", 7: "past hold"}
            raise ValueError(f"Gain rejected ({errors.get(status, status)})")

    def cancel_gain(self) -> None:
        """Cancel pending ramps and hold the gain at the current synthesis frame."""
        with self._lock:
            self._lib.ff_cancel_gain(self._handle())

    def stop(self) -> None:
        """Schedule a 30 ms release. Continue reading until EOF."""
        with self._lock:
            self._lib.ff_stop(self._handle())


def render_timeline(timeline: Timeline, seed: int = 0, block_samples: int | None = None) -> np.ndarray:
    """Render an unmastered stereo float64 mix."""
    block = 65536 if block_samples is None else operator.index(block_samples)
    if block <= 0:
        raise ValueError("block_samples must be positive")
    with Stream(timeline, seed) as stream:
        out = np.empty((stream.total_samples, 2), dtype=np.float64)
        for start in range(0, len(out), block):
            stream.read_into(out[start:start + block])
        return out


def render_session(session: Session, seed: int = 0) -> np.ndarray:
    """Apply Farfield's offline peak normalization and authored edge fade."""
    if not np.isfinite(session.peak_dbfs) or session.peak_dbfs > 0:
        raise ValueError("peak_dbfs must be finite and at most 0 dBFS")
    audio = render_timeline(resolve(session), seed)
    fade = max(0, round(session.sample_rate * session.edge_fade_s))
    if not _library(_path()).ff_master(audio.ctypes.data, len(audio), db_to_gain(session.peak_dbfs), fade):
        raise ValueError("Cannot normalize nonfinite audio")
    return audio
