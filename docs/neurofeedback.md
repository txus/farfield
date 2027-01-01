# Experimental neurofeedback for Farfield

Farfield uses a single scalar feature to control linked stereo gain. It takes input from a synthetic stream or a Muse S Athena. Neither mode records EEG. This is a demonstration of closed-loop audio. A change in one feature cannot establish a mental state or indicate whether a preset is effective.

## Setup

Build [libeeg](https://github.com/kybos-science/libeeg) with **analysis API 1** and driver ABI 2. A checkout with only driver ABI 2 is too old. The commands below assume sibling repositories on macOS. For Linux substitute `libeeg.so` and for Windows select `zig-out/bin/eeg.dll`. Normal playback and rendering work without libeeg.

```sh
(cd ../libeeg && zig build -Dshared=true -Doptimize=ReleaseFast)
export LIBEEG_LIBRARY="$PWD/../libeeg/zig-out/lib/libeeg.dylib"
uv run farfield play presets/focus-10.yaml --bed --feedback-demo --eeg-feature alpha --duration 12
```

The demo packs synthetic notifications with changing amplitudes. Listen for attenuation after the first four one-second windows of calibration. For live playback, first list nearby candidates and then supply an exact local identifier.

```sh
uv run --with bleak ../libeeg/examples/python/live.py
uv run --with bleak farfield play presets/focus-10.yaml --bed --muse 'IDENTIFIER' --eeg-slot 0 --eeg-feature alpha --baseline-windows 20
```

The default slot is zero. Labels come from the driver profile and need confirmation for the particular headset. Start with a quiet, stable reference period. The player stays at the selected volume during calibration and when the headset is unavailable. Type `stop` to end a live bed. A new session is required to reconnect.

## Responsibility of each library

- **libeeg** owns packet continuity, input quality, RMS, integrated band powers and personal normalization. Its [feature interface](https://github.com/kybos-science/libeeg/blob/40ace28d27d1f792f56d6edab103bd933e4dc3e8/include/eeg_analysis.h) returns clean windows or quality events. It reports a separate rolling summary over up to eight consecutive clean windows. The session reference freezes after calibration. It is cleared on a new acquisition epoch or incompatible slot layout and never written to disk.
- **Farfield** chooses the feature and decides how to respond. [Feedback](../farfield/feedback.py) calls the [native gain policy](../native/strategy.zig) and schedules a 150 ms stereo ramp. A quality failure, stale input, disconnect or unusable baseline restores unity. The policy leaves frequency, phase and the noise generator untouched.
- **The desktop host** queues up to 64 notifications. The synthesis worker feeds whole messages through [the binding](../farfield/eeg.py) and calls the timeout check even during silence. The device callback only consumes buffered stereo audio. The controller retains the last 256 decisions with gain, reason, target frame and sample references in memory.

Choose `--eeg-feature rms` (default), `delta`, `theta`, `alpha`, `beta` or `gamma`. Raw RMS uses a scale of 256 counts. Band power needs a personal reference and uses four clean windows by default. Set `--baseline-windows` to at least two for calibration, including optional RMS calibration. These defaults are for testing. A calibrated signal only attenuates for positive deviations. The multiplier reaches 0.75 at two population standard deviations above baseline. A constant reference has no usable scale and leaves the sound at unity.

The native analyzer checks clipping, abrupt steps, flat or excessive variation, motion flags, dropped or malformed data and 500 ms without fresh EEG. Signal quality is an estimate. The desktop host has no independent contact measurement. Contact, jaw movement and electrical noise may affect the signal. A labeled slot or clean window does not verify electrode impedance.

[BedStream](../farfield/native.py) and [the native scheduler](../native/farfield.h) accept up to 64 distinct future gain changes. Desktop updates target the next generated frame. While feedback is enabled it owns that bed's gain schedule. Actual response includes window collection, worker update intervals and output buffering.

## Verification

With the environment variable above, run `uv run pytest -q`, `zig build test` and `uv run python -m scripts.benchmark_feedback`. The latter times synthetic input through decoding, feature extraction, policy and 50 ms audio blocks, excluding the radio and audio device. CI uses [libeeg 40ace28](https://github.com/kybos-science/libeeg/commit/40ace28d27d1f792f56d6edab103bd933e4dc3e8). Use that exact revision for a reproducible local build.

## Remaining requirements for a mobile host

The sections below describe the target contract. Persistent replay, clock fitting, direct impedance measurement, artifact classification, mobile Bluetooth and acoustic latency measurement remain future work.

## Goal

A listener can start a bed without a headset. With a connected headset, the app can capture every delivered notification and explain which input samples drove each audible change. The first demonstration should modulate one bounded stereo gain from a deterministic replay. No voice layer, account, cloud service or headset dependency belongs in the audio engine.

There are two distinct guarantees. We can retain every delivered sample or report an explicit failure, and schedule an accepted change at a precise future audio frame. BLE cannot guarantee every sample acquired reached the app. A sample's arrival time alone cannot establish when it was acquired or when a listener heard the result.

## Components and ownership

| Boundary | Responsibility | Must stay outside |
| --- | --- | --- |
| Swift transport | CoreBluetooth discovery, subscription, control replies, reconnects and monotonic receive timestamps | DSP and blocking file I/O in BLE callbacks |
| libeeg | Decode packets, preserve provenance, check quality and compute calibrated features | Apple frameworks and audio generation |
| Controller | Clock estimation, handling quality events, bounded mapping and event log | UI thread and audio device callback |
| Farfield Zig engine | Consume scheduled parameter ramps on the stream clock | BLE, EEG units and models |
| Audio host | Serialize controls with generation, buffer output, record consumed frames, route and presentation estimates | Allocation, locking or BLE work in the audio callback |

Use the [libeeg C interface](https://github.com/kybos-science/libeeg/blob/40ace28d27d1f792f56d6edab103bd933e4dc3e8/include/eeg_analysis.h) from Swift and Python. Keep protocol code in libeeg. Python is useful for comparisons and recorded replay. An installed iOS app should only need the native libraries and compiled FFBD data. Preserve existing FFPL and FFBD v1 playback when no control events are supplied.

## Transport and evidence

Use [CoreBluetooth characteristic notifications](https://developer.apple.com/documentation/corebluetooth/cbperipheral/setnotifyvalue(_:for:)) directly. The lowest boundary we target on iOS is the GATT value delivered to the application. This does not expose radio retransmissions or analog samples before headset processing.

1. Request Bluetooth only when the user connects. Select the device explicitly. Probe services and characteristics before choosing a profile. Log model, firmware, preset, negotiated capabilities and session-local IDs. Do not select by advertised name alone.
2. For Athena, probe service `FE8D` and the UUID family `273eXXXX-4c4d-454d-96be-f03bac821358`. Observe control `0001` and both multiplexed data characteristics `0013` and `0014`. Wait for subscription confirmations and bound every handshake step by a timeout.
3. Treat [OpenMuse](https://github.com/DominiqueMakowski/OpenMuse/blob/main/OpenMuse/muse.py) and [BlueMuse](https://github.com/kowalej/BlueMuse#muse-s-athena) as implementation evidence, not a normative protocol. The candidate control sequence is `v6 → s → h → p1041 → s → dc001 → dc001 → L1 → s`. Commands use an unsigned byte length followed by ASCII including the final LF. Pace writes, retain replies and verify actual data tags and rate before marking the stream ready. Unknown firmware, negative replies and unexpected layouts must be visible. Never silently substitute a classic Muse profile.
4. Copy each notification once into a bounded queue. Stamp monotonic receive time before parsing. Keep the stream live independently of saving. On overflow, account for the lost notification range and invalidate continuity. Do not block the Bluetooth or audio thread.
5. Recording is explicit and local. Keep exact notification bytes, including unknown tags and duplicates, only with recording enabled. Separate replay files from diagnostics. Provide export and deletion, avoid stable device identifiers in diagnostics and use synthetic data in the repository.

## Decoder contract

The [OpenMuse decoder](https://github.com/DominiqueMakowski/OpenMuse/blob/main/OpenMuse/decode.py) and [muse-lsl hardware report](https://github.com/alexandrebarachant/muse-lsl/pull/228) inform the initial profile.

- Maintain three levels of identity. A notification has a connection epoch, characteristic, arrival ordinal, monotonic timestamp and original bytes. A packet references its notification and byte range. A frame references its packet, sensor block, in-block index, channel count, raw values and quality flags. Use 64-bit local ordinals. Keep packet counters and header fields separately.
- Walk declared lengths in wire order. Candidate header fields include length at byte 0, wrapping counter at byte 1, opaque bytes 2–8, tag at 9 and metadata at 10–13. The first payload starts at 14. Subsequent sensor blocks have a tag and four metadata bytes. Check every bound and require forward progress. Preserve unknown data and flag the unresolved packet tail instead of scanning for plausible tags inside it.
- EEG tag `0x11` carries four frames of four values. `0x12` carries two frames of eight. Each 28-byte payload holds sixteen unsigned 14-bit counts, sample-major and least-significant bit first. Preserve all slots including auxiliary channels. Confirm the scalp mapping on hardware. The candidate EEG sample rate is 256 frames/s. Keep voltage conversion, midpoint subtraction, referencing, filtering and artifact removal as versioned derived views. Raw counts must remain recoverable.
- Keep the original arrival sequence and a separate bounded reorder view. Verify whether counters are shared across characteristics. Test 254, 255, 0, 1 both within and across notifications. A repeated counter with different contents is ambiguous. A late packet is not evidence that 255 packets were lost. A missing multiplexed packet does not tell us how many EEG frames it contained. Report an unknown gap length when necessary. Never synthesize samples in the raw stream.
- On reconnect, incompatible profile change or device reset, start a new acquisition epoch. Track malformed lengths, unknown tags, duplicates, reordered arrivals, inferred gaps and host overruns separately. Each delivered byte must belong to a decoded range or an explicit diagnostic.

## First hardware check

Two short macOS BLE sessions with one Athena on `p1041` delivered data on `0013`. The prototype used Bleak for transport and Python for packet framing. Zig decoded 2,219 blocks tagged `0x12` into 4,438 frames. All 35,504 integer values matched the [OpenMuse reference](https://github.com/DominiqueMakowski/OpenMuse/blob/a9be252188321e269537eabf609bc207be293f8c/OpenMuse/decode.py) after reversing its scale and rounding. A later integrated libeeg test delivered 1,686 frames in 566 notifications with zero rejected spans after allowing variable-length status tails. Only aggregate diagnostics were retained. This validates unpacking for the observed layout. Channel identity, calibration, uninterrupted delivery and iOS behavior remain open.

The longer run averaged 255.85 frames/s by arrival time and had one repeated packet counter. The shorter run averaged 240.04 frames/s and had no repeats. The repeated counter remains unclassified. In the shorter run, interpreting bytes 2–5 as a little-endian 256 kHz clock yielded a span of 0.135 s over 4.516 s of EEG arrivals. Keep this field opaque until its meaning is established.

## Timing and feedback

**Do not assign a device clock until it has been measured.** OpenMuse interprets bytes 2–5 as a 256 kHz counter. The [muse-lsl Athena hardware test](https://github.com/alexandrebarachant/muse-lsl/pull/228) reports compressed timestamps with this approach. Preserve those bytes. Fit sample index to monotonic arrival times over contiguous stretches per stream. Record the fit, uncertainty and drift. Never let a model update rewrite raw records or move a decision back in time.

On the output side, `ff_position` is the next frame to be generated. Farfield's desktop queue can already be about 200 ms ahead of playback. The app must record audio sample time and host time from valid [AVAudioTime](https://developer.apple.com/documentation/avfaudio/avaudiotime) pairs, buffered frames, resampler delays and route changes. Start a new audio epoch on discontinuity. Treat [presentation latency](https://developer.apple.com/documentation/avfaudio/avaudionode/outputpresentationlatency) as an estimate. Use physical loopback to measure acoustic latency.

### First controller contract

1. Build each feature from a named, contiguous input window with explicit first and last frame, channel mask, timing uncertainty, quality, computation time and algorithm version. Use a simple synthetic feature for the first demonstration. No physiological interpretation is assumed.
2. Missing, stale, saturated or poor-contact inputs suspend adaptation. Ramp back to the user's baseline and wait for a complete clean window. A disconnected sensor must never prevent manual playback or stop. Log state transitions and their reasons. Feature windows, quality thresholds, timeout, bounds and smoothing must be explicit configuration values saved with the event log.
3. Enqueue a bounded stereo gain ramp on the synthesis worker. Each event carries a unique ID, stream epoch, target audio frame, target linear gain, ramp length and input-window ID. Initially permit attenuation only, from zero to the user-selected baseline. Both ears receive the same multiplier before final output protection.
4. Reject stale epochs, past frames, nonfinite or out-of-range values, zero-length ramps, overflow and full queues with distinct results. For an accepted ramp at frame F of length N, use the existing gain at F and reach the target at F+N. If interrupted, start at the current interpolated value. For equal-frame events use insertion order with the last target winning. Stop takes precedence and cancels pending events. No locks, allocations or sensor calls in the device callback.
5. The event clock must work within a read, including the 512-frame slices used by float32 conversion. Log requested and actual frame plus estimated presentation time. Preserve phase and noise state across changes. Later beat-frequency controls require stable group IDs, explicit ear pairing and phase integration from the current phase. FFBD v1's flattened oscillator list lacks that grouping.

## Acceptance plan

| Milestone | Evidence required |
| --- | --- |
| Packed EEG | Synthetic golden vectors for both layouts, zero, midpoint, maximum, alternating bits, truncation and unknown tags. Compare raw counts against an independent implementation. |
| Capture and replay | Multiple packets per notification, mixed sensors, variable metadata, duplicate, reordered, missing, truncated, counter wrap, queue overflow and reconnect. Replay reproduces frame provenance and diagnostics exactly. |
| Physical headset | Record firmware and selected profile. Compare direct capture against an independent decoder on the same bytes. Verify channel order, counter scope, scaling and timing over a sustained session. Test disconnect and recovery. |
| Audio scheduler | Replay one plan, seed and event log using reads of 1, 257, 512 and irregular frame counts. Require identical PCM within the same build and precision. Include mid-ramp changes, stop and backpressure. No events must preserve existing output. |
| Closed loop | Replay a synthetic pattern with known window boundaries and a deliberate gap. Verify exact scheduled gain, neutral recovery, and no response to invalid windows. Repeat with authorized device data. |
| Latency | Report median, p95 and p99 for arrival to decision, decision to generated target, and target to estimated presentation. Report feature window duration separately. Compare wired and Bluetooth routes, power, underruns, drift, drops and uncertainty. |

## Next experiment

Verify slot identity, contact and sustained sample continuity with the headset worn. Compare quiet intervals with deliberate movements, logging aggregate quality counters and timing only. Compare the reproducibility of different reference durations before interpreting band power. Measure the complete response time, including feature collection, synthesis buffering and the audio route.
