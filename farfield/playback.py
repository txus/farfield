"""Buffered stereo playback. Only the producer thread calls the Zig stream."""
from collections import deque
import math
import sys
import time

import numpy as np

from .native import Stream
from .session import Session


def _blocks(stream, total, size, volume):
    # Gain is fixed for the session. Limit both ears together so peaks
    # cannot change the stereo image. No full-file normalization in play.
    fade = min(round(0.1 * stream.sample_rate), total // 2)
    for start in range(0, total, size):
        n = min(size, total - start)
        audio = np.zeros((size, 2), dtype=np.float32)
        if stream.read_into(audio[:n]) != n:
            raise RuntimeError("Unexpected end of native stream")
        if not np.isfinite(audio).all():
            raise RuntimeError("Nonfinite samples during playback")
        audio *= volume
        peaks = np.max(np.abs(audio), axis=1)
        audio /= np.maximum(1, peaks * 2)[:, None]
        if fade and (start < fade or start + n > total - fade):
            i = np.arange(start, start + n)
            distance = np.minimum(i, total - 1 - i)
            audio[:n] *= np.sin(np.minimum(distance / fade, 1) * (np.pi / 2))[:, None] ** 2
        yield audio, start + n == total


def _output(sd, stream, total, volume):
    # About 200 ms of audio ahead. The PortAudio thread only consumes
    # ready blocks and never waits on synthesis, disk or a Python queue lock.
    size = max(2, round(stream.sample_rate * 0.05))
    blocks = _blocks(stream, total, size, volume)
    pending = deque()
    stopping = False
    finished = False
    underruns = 0
    ramp = np.linspace(1, 0, size, dtype=np.float32)[:, None]

    def callback(out, frames, timing, status):
        nonlocal finished, underruns
        if status.output_underflow:
            underruns += 1
        if pending:
            audio, last = pending.popleft()
            out[:] = audio
        else:
            out.fill(0)
            underruns += 1
            last = False
        if stopping:
            out *= ramp
            last = True
        if last:
            finished = True
            raise sd.CallbackStop

    def fill():
        while len(pending) < 4 and not finished:
            item = next(blocks, None)
            if item is None:
                break
            pending.append(item)

    fill()
    with sd.OutputStream(samplerate=stream.sample_rate, channels=2, dtype="float32",
                         blocksize=size, callback=callback) as device:
        try:
            while device.active:
                fill()
                time.sleep(0.01)
        except KeyboardInterrupt:
            stopping = True
            while device.active:
                time.sleep(0.01)
    if not finished:
        raise RuntimeError("Audio device stopped unexpectedly")
    if underruns:
        print(f"Playback reported {underruns} underruns", file=sys.stderr)


def play(session: Session, *, seed=0, duration=None, volume=0.2):
    """Stream a session or a shorter preview through the default stereo output."""
    if not math.isfinite(volume) or not 0 <= volume <= 1:
        raise ValueError("--volume must be between 0 and 1")
    try:
        import sounddevice as sd
    except (ImportError, OSError) as exc:
        raise RuntimeError("Playback requires sounddevice and PortAudio (Linux: libportaudio2)") from exc

    with Stream(session, seed) as stream:
        total = stream.total_samples
        if duration is not None:
            total = min(total, round(duration * stream.sample_rate))
        if total <= 0:
            raise ValueError("Playback duration must be at least one frame")
        print(f"Playing {session.name} at {stream.sample_rate} Hz for "
              f"{total / stream.sample_rate:g}s. Press Ctrl-C to stop.", flush=True)
        try:
            _output(sd, stream, total, volume)
        except sd.PortAudioError as exc:
            raise RuntimeError(f"Cannot play through the default stereo output: {exc}") from exc
