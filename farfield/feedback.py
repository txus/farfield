"""Farfield audio policy. libeeg owns signal interpretation and continuity."""
from collections import deque
from dataclasses import dataclass
import math
import time

from .eeg import Analyzer, Athena, FEATURES, Sample
from .native import BedStream, feature_gain


@dataclass(frozen=True)
class Config:
    slot: int = 0
    window: int = 256
    feature: str = "rms"
    baseline_windows: int = 0
    full_scale_rms: float = 256.0
    full_scale_z: float = 2.0
    max_attenuation: float = 0.25
    ramp_seconds: float = 0.15
    stale_seconds: float = 0.5


@dataclass(frozen=True)
class Decision:
    id: int
    frame: int
    gain: float
    reason: str
    first: Sample | None
    last: Sample | None


class GainController:
    """Apply local or externally measured features on the synthesis worker."""

    def __init__(self, bed: BedStream, config: Config, *, on_decision=None):
        self._on_decision = on_decision
        if config.feature not in FEATURES:
            raise ValueError("Unknown EEG feature")
        if not all(math.isfinite(x) and x > 0 for x in
                   (config.ramp_seconds, config.stale_seconds, config.full_scale_rms, config.full_scale_z)):
            raise ValueError("Invalid feedback timing or gain scale")
        if not 0 <= config.max_attenuation <= 1:
            raise ValueError("Invalid maximum attenuation")
        self.bed, self.config = bed, config
        self.ramp = max(1, round(config.ramp_seconds * bed.sample_rate))
        self.decisions = deque(maxlen=256)
        self._id = self.window_count = 0
        self._target = 1.0

    def _apply(self, gain, reason, features=None):
        frame = self.bed.position
        if gain != self._target:
            self.bed.cancel_gain()
            self.bed.schedule_gain(frame, gain, self.ramp)
            self._target = gain
        self._id += 1
        self.decisions.append(Decision(self._id, frame, gain, reason,
                                       features.first if features else None,
                                       features.last if features else None))
        if self._on_decision is not None:
            self._on_decision(self.decisions[-1])

    def neutral(self, reason):
        self._apply(1.0, reason)

    def apply_window(self, value, *, normalized, features=None):
        scale = self.config.full_scale_z if normalized else self.config.full_scale_rms
        self._apply(feature_gain(value, scale, self.config.max_attenuation), "window", features)


class Feedback(GainController):
    """Analyze local device notifications with libeeg."""

    def __init__(self, bed: BedStream, config=Config(), *, decoder=None, on_decision=None):
        super().__init__(bed, config, on_decision=on_decision)
        self.latest = None
        self.decoder = Athena() if decoder is None else decoder
        if config.feature != "rms" and (config.window < self.decoder.nominal_hz or config.baseline_windows < 2):
            raise ValueError("Band feedback requires spectral windows and calibration")
        self.analyzer = Analyzer(self.decoder, slot=config.slot, window=config.window,
                                 baseline_windows=config.baseline_windows,
                                 stale_ns=round(config.stale_seconds * 1e9))

    @property
    def sample_count(self):
        return self.analyzer.samples

    def close(self):
        self.analyzer.close()

    def reset(self, reason):
        self.analyzer.reset(recalibrate=True)
        self.latest = None
        self._apply(1.0, reason)

    def tick(self, now_ns=None):
        if self.analyzer.tick(time.monotonic_ns() if now_ns is None else now_ns):
            self.latest = None
            self._apply(1.0, "stale")

    def feed(self, data, *, epoch, ordinal, arrival_ns, source, now_ns=None, contact_ok=True):
        now = time.monotonic_ns() if now_ns is None else now_ns
        for f in self.analyzer.feed(data, epoch=epoch, ordinal=ordinal, arrival_ns=arrival_ns,
                                    source=source, now_ns=now, contact_ok=contact_ok):
            self.latest = f
            if f.quality != "clean":
                self._apply(1.0, f.quality, f)
                continue
            self.window_count += 1
            index = FEATURES.index(self.config.feature)
            if self.config.baseline_windows:
                if not f.normalized:
                    self._apply(1.0, "calibrating", f)
                    continue
                if not f.deviation[index]:
                    self._apply(1.0, "constant baseline", f)
                    continue
            normalized = bool(self.config.baseline_windows)
            self.apply_window(f.z[index] if normalized else f.values[index],
                              normalized=normalized, features=f)


def demo_packet(index, feature="rms"):
    """Two synthetic eight-slot frames. Alternate low/high variation every two seconds."""
    amplitude = 32 if (index // 256) % 2 == 0 else 256
    if feature == "rms":
        counts = [8192 - amplitude] * 8 + [8192 + amplitude] * 8
    else:
        hz = {"delta": 2, "theta": 6, "alpha": 10, "beta": 20, "gamma": 36}[feature]
        amplitude = (64, 96, 64, 96, 160, 32)[(index // 128) % 6]
        counts = []
        for i in (0, 1):
            angle = 2 * math.pi * hz * ((index * 2 + i) % 256) / 256
            counts.extend([8192 + round(amplitude * math.sin(angle))] * 8)
    payload = sum(v << (14 * i) for i, v in enumerate(counts)).to_bytes(28, "little")
    return bytes([42, index % 256]) + bytes(7) + b"\x12" + bytes(4) + payload


class Replay:
    """Feed synthetic Athena notifications against the generated-frame clock."""

    def __init__(self, feedback):
        self.feedback = feedback
        self.index = 0

    def update(self):
        bed = self.feedback.bed
        now = bed.position * 10**9 // bed.sample_rate
        while (self.index + 1) * 10**9 // 128 <= now:
            arrival = (self.index + 1) * 10**9 // 128
            self.feedback.feed(demo_packet(self.index, self.feedback.config.feature),
                               epoch=1, ordinal=self.index,
                               source=19, arrival_ns=arrival, now_ns=now)
            self.index += 1
        self.feedback.tick(now)
