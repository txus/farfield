"""Pack spectral beds and repeating swell layers into native plan extensions."""

from math import radians

import numpy as np

from .timeline import Timeline
from .tonal_swells import TonalSwells, _validate_frequency, validate_swell_level


def tables(timeline: Timeline) -> tuple[np.ndarray, bytes]:
    rows = []
    payload = bytearray()
    for layer in (*timeline.pink_layers, *timeline.swell_layers):
        spec = layer.spec
        if isinstance(spec, TonalSwells):
            validate_swell_level(spec.level_db)
            if not spec.enabled:
                continue
            tones = []
            for event in spec.events:
                for tone in event.tones:
                    _validate_frequency(tone.hz, timeline.sample_rate)
                    tones.append((*event.window_s, tone.hz,
                                  *(10 ** (db / 20) for db in tone.peaks_db),
                                  radians(tone.right_phase_deg)))
            mode = 6
            count, extra = 0, len(tones)
            period, threshold, rho = spec.period_s, 0, 0
            payload.extend(np.asarray(tones, dtype="<f8").tobytes())
        elif spec.spectrum is not None:
            spectrum = spec.spectrum
            if spectrum.density_db[-1][0] > timeline.sample_rate / 2:
                raise ValueError("spectrum.density_db extends above Nyquist")
            mode = 5
            count, extra = len(spectrum.density_db), len(spectrum.motion)
            period = spectrum.period_s
            threshold, rho = spectrum.correlation_above_hz, spectrum.correlation
            for table in (spectrum.density_db, spectrum.motion):
                payload.extend(np.asarray(table, dtype="<f8").tobytes())
        else:
            continue
        n = layer.n_samples
        a, b = min(n, layer.fade_in_samples), min(n, layer.fade_out_samples)
        if a + b > n:
            a = int(a * (n / (a + b)))
            b = n - a
        rows.append((layer.start_sample, n, a, b, 10 ** (spec.level_db / 20), mode,
                     *(0,) * 11, period, threshold, 0, 0, count, extra, rho))
    return np.asarray(rows, dtype=np.float64).reshape(-1, 24), bytes(payload)
