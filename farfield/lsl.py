"""Opt-in LSL event outlet. All times describe host observations."""
from collections import deque
from dataclasses import asdict
import math
import json
from queue import Full, Queue
import re
import sys
from threading import Event, Thread
from uuid import uuid4

from .eeg import FEATURES

_SESSION = re.compile(r"[a-zA-Z0-9_-]{1,64}")


class Markers:
    """One producer, bounded backlog, and no LSL writes on playback threads."""

    def __init__(self, session=None):
        self.session = uuid4().hex if session is None else session
        if not _SESSION.fullmatch(self.session):
            raise ValueError("--lsl-session needs 1–64 letters, digits, underscores or hyphens")
        try:
            from pylsl import StreamInfo, StreamOutlet, local_clock

            info = StreamInfo("Kybos.Farfield", "Markers", 1, 0.0, "string",
                              f"kybos.farfield.{self.session}")
            self.outlet = StreamOutlet(info)
        except (ImportError, OSError, RuntimeError) as exc:
            raise RuntimeError(f"Cannot open LSL markers. Install pylsl and liblsl "
                               f"(uv run --extra lsl farfield play …): {exc}") from exc
        self._clock = local_clock
        self._queue = Queue(maxsize=256)
        self._seq = self._dropped = self._failed = 0
        self._closed = False
        self._thread = Thread(target=self._send, daemon=True, name="farfield-lsl")

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        # The producer and audio device have stopped. Never wait indefinitely
        # for a stalled network library at shutdown.
        self._closed = True
        try:
            self._queue.put_nowait(None)
        except Full:
            pass
        self._thread.join(timeout=1)
        if self._thread.is_alive():
            print("LSL marker delivery did not finish", file=sys.stderr)
        if self._dropped or self._failed:
            print(f"LSL markers dropped: {self._dropped + self._failed}", file=sys.stderr)

    def emit(self, event, *, frame, **details):
        self._seq += 1
        data = dict(schema="kybos.events.v1", session=self.session, source="farfield",
                    event=event, seq=self._seq, frame=frame, **details)
        try:
            self._queue.put_nowait((self._clock(), data))
        except Full:
            self._dropped += 1

    def decision(self, decision):
        self.emit("feedback", **asdict(decision))

    def _send(self):
        while not self._closed or not self._queue.empty():
            item = self._queue.get()
            if item is None:
                break
            timestamp, data = item
            try:
                payload = json.dumps(data, allow_nan=False, separators=(",", ":"))
                self.outlet.push_sample([payload], timestamp=timestamp)
            except Exception as exc:
                # A broken optional recorder must not stop playback.
                if not self._failed:
                    print(f"LSL marker failed: {exc}", file=sys.stderr)
                self._failed += 1


class FeatureInput:
    """Receive one-second libeeg observations, never raw samples or BLE."""

    MAX_AGE = 1.5

    def __init__(self, bed, session, feature="rms", *, on_decision=None):
        from .feedback import Config, GainController

        if not _SESSION.fullmatch(session):
            raise ValueError("--lsl-input requires a valid libeeg session ID")
        try:
            import pylsl
        except (ImportError, OSError, RuntimeError) as exc:
            raise RuntimeError("LSL input needs pylsl and liblsl. Install the lsl extra.") from exc
        self._lsl = pylsl
        self.feedback = GainController(bed, Config(feature=feature), on_decision=on_decision)
        self._index = FEATURES.index(feature)
        self._kind = "Normalized" if self._index else "Features"
        self.session = session
        self.source_id = f"kybos.libeeg.{session}.{self._kind.lower()}"
        self._pending = deque(maxlen=8)
        self._closing = Event()
        self._thread = Thread(target=self._receive, daemon=True, name="farfield-features")
        self._failure = None
        self._disabled = False
        self._last = None
        self._seq = self._seen = 0

    def _validate(self, info):
        if (info.source_id() != self.source_id or info.name() != "Kybos." + self._kind or
                info.type() != self._kind or info.channel_count() != len(FEATURES) or
                info.channel_format() != self._lsl.cf_double64 or info.nominal_srate() != 0):
            raise ValueError("Unexpected libeeg feature stream")
        desc = info.desc()
        self.slot = desc.child_value("slot")
        self.synthetic = desc.child_value("synthetic")
        if (desc.child_value("session") != self.session or self.slot not in tuple("01234567")
                or self.synthetic not in ("true", "false")):
            raise ValueError("Invalid libeeg source metadata")
        channel = desc.child("channels").child("channel")
        for index, name in enumerate(FEATURES):
            unit = "z" if self._index else ("counts" if index == 0 else "counts^2")
            if (channel.empty() or channel.child_value("label") != name
                    or channel.child_value("unit") != unit):
                raise ValueError(f"Expected libeeg channel {name} in {unit}")
            channel = channel.next_sibling("channel")
        if not channel.empty():
            raise ValueError("Too many libeeg channels")

    def __enter__(self):
        # Resolve before starting the device. Wait for possible duplicates,
        # and never reconnect silently to a publisher with different metadata.
        matches = self._lsl.resolve_byprop("source_id", self.source_id, minimum=2, timeout=1.5)
        if len(matches) != 1:
            raise ValueError(f"Expected one LSL source {self.source_id}, found {len(matches)}")
        self._inlet = self._lsl.StreamInlet(matches[0], max_buflen=1, recover=False)
        try:
            self._validate(self._inlet.info(timeout=2))
        except Exception:
            self._inlet.close_stream()
            raise
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._closing.set()
        self._thread.join(timeout=1)

    def _receive(self):
        try:
            while not self._closing.is_set():
                sample, stamp = self._inlet.pull_sample(timeout=0.1)
                if sample is not None:
                    corrected = stamp + self._inlet.time_correction(timeout=0.5)
                    self._seq += 1
                    self._pending.append((self._seq, corrected, sample))
        except Exception as exc:
            self._failure = exc
        finally:
            self._inlet.close_stream()

    def update(self):
        """Called only by the synthesis worker. Stalled input returns to unity."""
        if self._disabled:
            return
        if self._failure is not None:
            self._disabled = True
            self.feedback.neutral("disconnected")
            print(f"LSL input unavailable ({self._failure}). Continuing at baseline.", file=sys.stderr)
            return
        now = self._lsl.local_clock()
        if self._last is not None and now - self._last > self.MAX_AGE:
            self.feedback.neutral("stale")
            self._last = None
        for _ in range(len(self._pending)):
            seq, stamp, sample = self._pending.popleft()
            if seq != self._seen + 1:
                self.feedback.neutral("gap")
                self._last = None
            self._seen = seq
            # Allow for small clock-fit error across machines.
            if (not -0.05 <= now - stamp <= self.MAX_AGE or
                    (self._last is not None and stamp <= self._last)):
                self.feedback.neutral("invalid timestamp")
                continue
            self._last = stamp
            if len(sample) != len(FEATURES) or not math.isfinite(sample[self._index]) or (
                    not self._index and sample[0] < 0):
                self.feedback.neutral("unavailable")
                continue
            self.feedback.window_count += 1
            self.feedback.apply_window(sample[self._index], normalized=bool(self._index))
