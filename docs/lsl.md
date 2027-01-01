# Record Farfield events with Lab Streaming Layer

Recording markers is optional. Ordinary playback needs no LSL software. On a
trusted lab network, install [liblsl](https://github.com/sccn/liblsl/releases)
if your pylsl wheel does not bundle it. Open
[LabRecorder](https://github.com/labstreaminglayer/App-LabRecorder) and run

```sh
uv run --extra lsl farfield play presets/focus-10.yaml --bed --duration 60 \
  --lsl --lsl-session run_01
```

Refresh LabRecorder, select **Kybos.Farfield** alongside any other streams and
start recording to XDF. The command waits up to five seconds for a receiver.
Playback continues after that deadline even without one. A late receiver
misses earlier events. Check for the first marker and sequence gaps before
analyzing a run. Keep recording until the last marker arrives.

Choose a unique, anonymous session ID of 1–64 ASCII letters, digits,
underscores or hyphens. The default is random. Use the same ID in other
Kybos tools for the same run. LSL advertises the stream on the network.
Markers include feedback decisions and EEG sample references when feedback
is enabled. They exclude EEG samples, file paths and Bluetooth addresses.
For a synthetic feedback run, follow [the libeeg setup](neurofeedback.md)
and add `--feedback-demo` to the command above.

## Use libeeg without a second Bluetooth connection

Run the [libeeg publisher](https://github.com/kybos-science/libeeg) on a
trusted lab network. The publisher owns acquisition, quality checks and
calibration. Farfield only receives the resulting feature stream. The
session label identifies a stream and provides no authentication.

For an end-to-end synthetic test, first build libeeg as described in
[the setup guide](neurofeedback.md#setup). In a terminal with
`LIBEEG_LIBRARY` set, run the following from the libeeg checkout.

```sh
uv run --extra lsl libeeg-lsl --synthetic --lsl-session run_01 --seconds 60
```

While it runs, start the bed from the Farfield checkout.

```sh
uv run --extra lsl farfield play presets/focus-10.yaml --bed --duration 20   --lsl-input run_01 --eeg-feature alpha
```

For a live session, only the publisher connects to the headset. Choose its
slot there. Do not combine `--lsl-input` with `--muse`, `--feedback-demo`,
`--eeg-slot` or `--baseline-windows`. Add `--lsl` separately to publish
Farfield markers. They default to the input session ID in this mode.
Incoming feature windows have no raw sample references. Record the
libeeg marker stream alongside Farfield markers for provenance.

Farfield requires a single matching source during discovery. It checks
the session, slot, synthetic flag, name, type, and six irregular double
channels in order (rms, delta, theta, alpha, beta, gamma).

| Selection | Stream and source ID | Gain input |
|---|---|---|
| RMS (default) | Kybos.Features · `kybos.libeeg.<session>.features` | RMS in counts, full scale 256. The remaining fields are powers in counts². |
| Any band | Kybos.Normalized · `kybos.libeeg.<session>.normalized` | Publisher's z score for that band, full scale +2. Calibration and unusable windows produce NaN. |

A background inlet applies LSL time correction. The producer uses the
same 150 ms gain ramp and 25% attenuation limit as direct feedback.
Missing data for over 1.5 seconds, an invalid selected value, a duplicate
or out-of-order timestamp, or a disconnect restores ordinary gain.
Timestamps refer to the publisher's host receipt time. Restart playback
after a disconnected publisher returns to validate the stream again.

## Wire format and timing

Stream type `Markers`, source ID `kybos.farfield.<session>`, one irregular
string channel. Each sample contains a JSON object. A typical hold change is

```json
{"schema":"kybos.events.v1","session":"run_01","source":"farfield","event":"hold","seq":2,"frame":96000,"end_frame":null}
```

- `seq` counts attempted markers from 1. The producer stamps each event
  with the host's LSL local clock. A separate worker serializes and sends
  markers from a 256-entry queue. Full queues drop new markers. Failures
  and unfinished delivery are reported on stderr. Shutdown waits up to
  one second for the sender.
- `frame` is the next stereo frame to generate, starting at zero.
  `playback_start` precedes prebuffering and includes the sample rate,
  seed, volume, bed selection, feedback mode and initial end frame.
  `hold` updates the absolute end frame, with null for an open-ended bed.
  `stop` records a terminal request or interrupt. `playback_end` follows a
  normal device shutdown and includes the underrun count. An interrupt
  can discard already generated frames.
- `feedback` records each controller decision, even if the gain stayed
  unchanged. It includes the decision ID, target gain, reason and, when
  available, first and last EEG sample references within that input.
  These references belong to Farfield's own acquisition or replay.

**These timestamps describe host observations.** The playback queue can
hold around 200 ms of audio ahead of output. Device buffering adds latency.
Measure actual stimulus onset with a physical loopback when timing matters.
See [timing and feedback](neurofeedback.md#timing-and-feedback).

## Cross-project check

With matching sibling checkouts named `farfield`, `libeeg` and `qreg-2000`,
build the libeeg shared library and run this from Farfield on a trusted network.

```sh
uv run --extra lsl --with pyserial --with tqdm python -m scripts.check_lsl
```

The check advertises synthetic streams using a fresh session label. It verifies
a second-process QREG draw, raw sample delivery, 10 Hz alpha power, four
calibration windows, Farfield feedback and return to baseline. It reads a bed
in memory without opening Bluetooth, a serial port or an audio device.
