"""Buffered stereo playback. Only the producer thread calls the Zig stream."""
from collections import deque
from contextlib import ExitStack
import math
import sys
import time

import numpy as np

from .native import BedStream, Stream
from .session import Session, parse_duration


def _terminal_commands():
    """Poll a real terminal on the producer thread. Never consume redirected input."""
    if sys.stdin is None or not sys.stdin.isatty():
        return
    print("Enter a remaining duration (seconds or M:SS), forever, or stop.", flush=True)
    if sys.platform == "win32":
        import msvcrt

        line = ""
        while True:
            if not msvcrt.kbhit():
                yield None
                continue
            key = msvcrt.getwch()
            if key in ("\x00", "\xe0"):
                msvcrt.getwch()  # extended key code
            elif key in ("\r", "\n"):
                print(flush=True)
                yield line
                line = ""
            elif key == "\b" and line:
                print("\b \b", end="", flush=True)
                line = line[:-1]
            elif key.isprintable():
                print(key, end="", flush=True)
                line += key
    else:
        import os
        import select

        fd = sys.stdin.fileno()
        while True:
            if not select.select([fd], [], [], 0)[0]:
                yield None
                continue
            # One canonical terminal read. readline() can block again if
            # Ctrl-D submitted a partial line without a trailing newline.
            line = os.read(fd, 4096)
            if not line:
                return
            yield line.decode(errors="replace")


def _adjust(stream, command):
    command = command.strip().lower()
    if not command:
        return
    if command == "stop":
        stream.stop()
        return
    try:
        seconds = None if command == "forever" else parse_duration(command)
        if seconds == 0:
            raise ValueError("use stop to end playback")
        stream.set_hold(seconds)
    except ValueError as exc:
        print(f"Hold unchanged: {exc}", file=sys.stderr)
        return
    remaining = "until stopped" if seconds is None else f"for another {seconds:g}s"
    print(f"Holding {remaining}.", flush=True)


def _blocks(stream, total, size, volume, *, bed=False):
    # User volume is fixed. Limit both ears together so peaks
    # cannot change the stereo image. Native beds own their adjustable fades.
    fade = 0 if bed else min(round(0.1 * stream.sample_rate), total // 2)
    start = 0
    while True:
        audio = np.zeros((size, 2), dtype=np.float32)
        if bed:
            n = stream.read_into(audio)
            last = n < size or stream.total_samples == start + n
        else:
            n = min(size, total - start)
            if stream.read_into(audio[:n]) != n:
                raise RuntimeError("Unexpected end of native stream")
            last = start + n == total
        if not np.isfinite(audio).all():
            raise RuntimeError("Nonfinite samples during playback")
        audio *= volume
        peaks = np.max(np.abs(audio), axis=1)
        audio /= np.maximum(1, peaks * 2)[:, None]
        if fade and (start < fade or start + n > total - fade):
            i = np.arange(start, start + n)
            distance = np.minimum(i, total - 1 - i)
            audio[:n] *= np.sin(np.minimum(distance / fade, 1) * (np.pi / 2))[:, None] ** 2
        yield audio, last
        if last:
            return
        start += n


def _output(sd, stream, total, volume, *, bed=False, feedback=None):
    # About 200 ms of audio ahead. The PortAudio thread only consumes
    # ready blocks and never waits on synthesis, disk or a Python queue lock.
    size = max(2, round(stream.sample_rate * 0.05))
    blocks = _blocks(stream, total, size, volume, bed=bed)
    commands = _terminal_commands() if bed else iter(())
    pending = deque()
    stopping = False
    finished = False
    draining = False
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

    feedback_status = None

    def fill():
        nonlocal draining, feedback_status
        while len(pending) < 4 and not draining and not finished:
            if feedback is not None:
                feedback.update()
                decisions = feedback.feedback.decisions
                if decisions:
                    latest = decisions[-1]
                    active = latest.reason == "window"
                    if latest.reason != feedback_status:
                        feedback_status = latest.reason
                        message = ("Feedback active" if active else
                                   f"Feedback at baseline ({latest.reason})")
                        print(message, file=sys.stderr)
            audio, draining = next(blocks)
            pending.append((audio, draining))

    fill()
    with sd.OutputStream(samplerate=stream.sample_rate, channels=2, dtype="float32",
                         blocksize=size, callback=callback) as device:
        try:
            while device.active:
                if not draining:
                    command = next(commands, None)
                    if command:
                        if command.strip().lower() == "stop":
                            feedback = None
                        _adjust(stream, command)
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


def play(session: Session, *, seed=0, duration=None, volume=0.2, bed=False, segment=None,
         muse=None, feedback_demo=False, eeg_slot=0, eeg_feature=None, baseline_windows=None):
    """Stream a session, preview or adjustable standalone bed through stereo output."""
    if (muse is not None or feedback_demo) and not bed:
        raise ValueError("Feedback requires --bed")
    if muse is not None and (not muse.strip() or feedback_demo):
        raise ValueError("Select exactly one Muse identifier or demo")
    if (eeg_slot or eeg_feature or baseline_windows is not None) and not (muse or feedback_demo):
        raise ValueError("EEG options require --muse or --feedback-demo")
    eeg_feature = eeg_feature or "rms"
    if baseline_windows is None:
        baseline_windows = 0 if eeg_feature == "rms" else 4
    if baseline_windows < 2 and not (baseline_windows == 0 and eeg_feature == "rms"):
        raise ValueError("--baseline-windows must be at least 2, or 0 for raw rms")
    if not math.isfinite(volume) or not 0 <= volume <= 1:
        raise ValueError("--volume must be between 0 and 1")
    if duration is not None and duration <= 0:
        raise ValueError("Playback duration must be positive")
    try:
        import sounddevice as sd
    except (ImportError, OSError) as exc:
        raise RuntimeError("Playback requires sounddevice and PortAudio (Linux: libportaudio2)") from exc

    source = (BedStream(session, segment=segment, seed=seed, duration=duration)
              if bed else Stream(session, seed))
    with source as stream, ExitStack() as stack:
        total = stream.total_samples
        if not bed and duration is not None:
            total = min(total, round(duration * stream.sample_rate))
        if total is not None and total <= 0:
            raise ValueError("Playback duration must be at least one frame")
        length = "until stopped" if total is None else f"for {total / stream.sample_rate:g}s"
        mode = " bed" if bed else ""
        print(f"Playing {session.name}{mode} at {stream.sample_rate} Hz "
              f"{length}. Press Ctrl-C to stop.", flush=True)
        control = None
        if muse or feedback_demo:
            from .feedback import Config, Feedback, Replay
            feedback = Feedback(stream, Config(slot=eeg_slot, feature=eeg_feature,
                                               baseline_windows=baseline_windows))
            stack.callback(feedback.close)
            if feedback_demo:
                control = Replay(feedback)
            else:
                from .muse import MuseInput
                control = stack.enter_context(MuseInput(feedback, muse))
            print(f"Experimental {eeg_feature} feedback on slot {eeg_slot} "
                  f"({feedback.analyzer.label}). Waiting for a clean window.", flush=True)
        try:
            _output(sd, stream, total, volume, bed=bed, feedback=control)
            if control is not None:
                print(f"Feedback processed {feedback.sample_count} EEG frames "
                      f"and {feedback.window_count} complete windows.", flush=True)
        except sd.PortAudioError as exc:
            raise RuntimeError(f"Cannot play through the default stereo output: {exc}") from exc
