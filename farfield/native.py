"""Python compiler and streaming bindings for the Zig engine."""
from __future__ import annotations

import ctypes as ct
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
        ("ff_close", None, [p]),
        ("ff_rate", ct.c_uint32, [p]),
        ("ff_position", u64, [p]),
        ("ff_frames", u64, [p]),
        ("ff_master", ct.c_bool, [p, size, ct.c_double, size]),
        ("ff_read", size, [p, p, size]),
        ("ff_read_f32", size, [p, p, size]),
    ):
        func = getattr(lib, name)
        func.restype, func.argtypes = result, args
    if lib.ff_version() != _VERSION:
        raise RuntimeError("Farfield ABI mismatch. Rebuild the Zig library.")
    return lib


def compile_plan(source: Session | Timeline) -> bytes:
    """Compile a resolved finite schedule for a native host without loading Zig."""
    tl = resolve(source) if isinstance(source, Session) else source
    validate_timeline(tl)
    if not 0 < tl.sample_rate <= 384000 or not 0 < tl.total_samples <= 2**52:
        raise ValueError("Invalid native rate or frame count")
    voices, beds = tones(tl), noises(tl)
    if len(voices) > 65536 or len(beds) > 128:
        raise ValueError("Too many native voices or noise layers")
    return b"".join((
        _HEADER.pack(b"FFPL", _VERSION, tl.sample_rate, len(voices), len(beds), 0, tl.total_samples),
        voices.astype("<f8", copy=False).tobytes(),
        beds.astype("<f8", copy=False).tobytes(),
    ))


class Stream:
    """Pull raw stereo frames on a worker. The host owns playback gain and buffering."""

    def __init__(self, source: Session | Timeline | bytes, seed: int = 0):
        plan = source if isinstance(source, bytes) else compile_plan(source)
        seed = operator.index(seed)
        if not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        self._lib = _library(_path())
        self._lock = threading.Lock()
        self._ptr = self._lib.ff_open(plan, len(plan), seed)
        if not self._ptr:
            raise ValueError("Native engine rejected plan or could not allocate stream")
        self._close = weakref.finalize(self, self._lib.ff_close, self._ptr)
        self.sample_rate = self._lib.ff_rate(self._ptr)
        self.total_samples = self._lib.ff_frames(self._ptr)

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
