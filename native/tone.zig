//! One record per resolved oscillator, laid out by farfield/_tones.py.
//! Positions and lengths are integer samples. Frequencies are in Hz, slopes
//! in Hz/sample, phases in radians (gate phase in cycles). No per-read state.
const std = @import("std");
const pi: f64 = std.math.pi;
const tau = 2 * pi;

pub const Tone = extern struct {
    start: f64,
    length: f64,
    attack: f64,
    release: f64,
    linear_in: f64,
    linear_out: f64,
    left: f64,
    right: f64,
    phase: f64,
    hz: f64,
    slope: f64,
    ear: f64, // -1 left, 0 both, +1 right
    cross: f64,
    offset: f64,
    rotation_step: f64,
    rotation_depth: f64,
    rotation_phase: f64,
    fm_half_step: f64,
    fm_phase: f64,
    fm_scale: f64,
    sam_phase: f64,
    sam_hz: f64,
    sam_depth: f64,
    sam_theta: f64,
    sam_step: f64,
    sam_left: f64,
    sam_right: f64,
    trem_l_phase: f64,
    trem_l_hz: f64,
    trem_l_slope: f64,
    trem_l_depth: f64,
    trem_r_phase: f64,
    trem_r_hz: f64,
    trem_r_slope: f64,
    trem_r_depth: f64,
    gate_phase: f64,
    gate_hz: f64,
    gate_slope: f64,
    gate_depth: f64,
    gate_duty: f64,
    gate_edge: f64,
};

pub fn valid(t: *const Tone, rate: f64, total: u64) bool {
    if (!std.math.isFinite(rate) or rate < 1) return false;
    const values: *const [@sizeOf(Tone) / @sizeOf(f64)]f64 = @ptrCast(t);
    // Keep every intermediate finite even for externally supplied records.
    for (values) |v| if (!std.math.isFinite(v) or @abs(v) > 1e40) return false;
    for (values[0..4]) |v| if (v < 0 or v != @floor(v)) return false;
    if (t.length < 1 or t.start + t.length > @min(@as(f64, @floatFromInt(total)), 0x1p53) or
        t.attack + t.release > t.length) return false;
    // A mix of up to 65536 oscillators must also fit the float32 output.
    if (@abs(t.left) > 1e30 or @abs(t.right) > 1e30) return false;
    for ([_]f64{
        t.linear_in,    t.linear_out,   t.cross,      t.rotation_depth,
        t.trem_l_depth, t.trem_r_depth, t.gate_depth, t.gate_duty,
    }) |v| if (v < 0 or v > 1) return false;
    return @abs(t.ear) <= 1 and t.ear == @floor(t.ear) and
        t.gate_edge >= 0 and t.sam_theta >= 0 and t.sam_theta <= pi / 2 and
        (t.sam_step == 0 or t.sam_step >= 1e-40);
}

fn fade(t: *const Tone, i: f64) f64 {
    if (i < t.attack) {
        const x = i / t.attack;
        return if (t.linear_in == 1) x else @sin(pi / 2 * x);
    }
    if (i >= t.length - t.release) {
        const x = (i - (t.length - t.release)) / t.release;
        return if (t.linear_out == 1) 1 - x else @cos(pi / 2 * x);
    }
    return 1;
}

// Integrate a discrete ramp over [0, i). After the last glide sample,
// keep adding its frequency to the accumulated phase. The timer never
// enters this calculation, so extending a bed cannot change its pitch.
inline fn cycles(i: f64, hz: f64, slope: f64, rate: f64, length: f64, comptime bed: bool) f64 {
    if (bed and i >= length and slope != 0) {
        const delta = (length - 1) * slope;
        return (length * (hz + 0.5 * delta) + (i - length) * (hz + delta)) / rate;
    }
    return i * (hz + 0.5 * (i - 1) * slope) / rate;
}

fn gate(t: *const Tone, i: f64, rate: f64, comptime bed: bool) f64 {
    const turns = t.gate_phase + cycles(i, t.gate_hz, t.gate_slope, rate, t.length, bed);
    const p = turns - @floor(turns);
    if (p >= t.gate_duty) return 1 - t.gate_depth;
    const index = if (bed) @min(i, t.length - 1) else i;
    const edge = @min(t.gate_edge * (t.gate_hz + index * t.gate_slope), t.gate_duty / 2);
    const distance = @min(p, t.gate_duty - p);
    if (distance >= edge) return 1;
    return 1 - t.gate_depth * 0.5 * (1 + @cos(pi * distance / edge));
}

// Below 2^52 the integral sample rate times the integer quotient is exact.
// Keep the full remainder operation for long clocks and discontinuous SAM,
// where a tiny rounding change can select a different step.
inline fn wrap(product: f64, rate: f64) f64 {
    if (@abs(product) >= 0x1p52) return @mod(product, rate);
    return product - @floor(product / rate) * rate;
}

fn spatial(t: *const Tone, i: f64, rate: f64) [2]f64 {
    const carrier = t.phase + (tau / rate) * wrap(i * t.hz, rate);
    const turns = if (t.sam_step > 0) @mod(i * t.sam_hz, rate) else wrap(i * t.sam_hz, rate);
    const phase = t.sam_phase + (tau / rate) * turns;
    // The reference snaps ties to the next step after wrapping at a seam.
    const m = if (t.sam_step > 0)
        @sin(@floor(@round(phase / t.sam_step * 1e9) / 1e9) * t.sam_step)
    else if (t.sam_theta > 1e-12)
        @sin(t.sam_theta * @sin(phase)) / @sin(t.sam_theta)
    else
        @sin(phase);
    const deviation = t.sam_depth * m;
    return .{ @sin(carrier + deviation + t.sam_left), @sin(carrier - deviation + t.sam_right) };
}

fn voice(t: *const Tone, i: f64, rate: f64, comptime bed: bool) [2]f64 {
    var phase = t.phase + tau * cycles(i, t.hz, t.slope, rate, t.length, bed);
    if (t.fm_scale != 0) {
        // Sum the sinusoidal FM increments in closed form. The compiled LFO
        // phase already includes this layer's absolute start.
        phase += t.fm_scale * @sin(i * t.fm_half_step) *
            @sin(t.fm_phase + (i - 1) * t.fm_half_step);
    }
    const sample = @sin(phase);
    if (t.rotation_depth != 0) {
        const pan = t.rotation_depth * @sin((i + t.start) * t.rotation_step + t.rotation_phase);
        const signed = if (t.ear == 1) -pan else pan;
        return .{ sample * @sqrt(0.5 * (1 + signed)), sample * @sqrt(0.5 * (1 - signed)) };
    }
    if (t.ear == 0) return .{ sample, sample };
    const cross = if (t.cross != 0) t.cross * @sin(phase + t.offset) else 0;
    return if (t.ear < 0) .{ sample, cross } else .{ cross, sample };
}

/// Add the intersection of one oscillator and the requested timeline span.
pub fn mix(t: *const Tone, rate: f64, start: u64, out: [][2]f64) void {
    const onset: u64 = @intFromFloat(t.start);
    const end = onset + @as(u64, @intFromFloat(t.length));
    if (end <= start) return;
    const skip = onset -| start;
    if (skip >= out.len) return;
    const stop = @min(out.len, end - start);
    mixSpan(t, rate, start -| onset, out[@intCast(skip)..@intCast(stop)], false);
}

/// A bed begins at sample zero. Its length is the glide span alone.
/// The engine applies its attack and release to the combined mix.
pub fn mixBed(t: *const Tone, rate: f64, start: u64, out: [][2]f64) void {
    mixSpan(t, rate, start, out, true);
}

fn mixSpan(t: *const Tone, rate: f64, local: u64, out: [][2]f64, comptime bed: bool) void {
    for (out, 0..) |*frame, j| {
        const i: f64 = @floatFromInt(local + j);
        var gain: f64 = if (bed) 1 else fade(t, i);
        if (t.gate_depth > 0) gain *= gate(t, i, rate, bed);
        var s = if (t.sam_hz > 0) spatial(t, i, rate) else voice(t, i, rate, bed);
        if (t.trem_l_depth > 0)
            s[0] *= 1 - t.trem_l_depth * 0.5 * (1 + @sin(t.trem_l_phase + tau * cycles(i, t.trem_l_hz, t.trem_l_slope, rate, t.length, bed)));
        if (t.trem_r_depth > 0)
            s[1] *= 1 - t.trem_r_depth * 0.5 * (1 + @sin(t.trem_r_phase + tau * cycles(i, t.trem_r_hz, t.trem_r_slope, rate, t.length, bed)));
        frame[0] += s[0] * gain * t.left;
        frame[1] += s[1] * gain * t.right;
    }
}

test "validate frame ranges before numeric conversion and mix only the overlap" {
    var tone = std.mem.zeroes(Tone);
    tone.start = 2;
    tone.length = 4;
    tone.left = 1;
    tone.ear = -1;
    tone.hz = 2000;
    try std.testing.expect(valid(&tone, 8000, 6));
    try std.testing.expect(!valid(&tone, 8000, 5));
    var frames: [5][2]f64 = @splat(.{ 0, 1 });
    mix(&tone, 8000, 1, &frames);
    try std.testing.expectEqual(@as(f64, 0), frames[0][0]);
    try std.testing.expectApproxEqAbs(@as(f64, 1), frames[2][0], 1e-14);
    try std.testing.expectApproxEqAbs(@as(f64, -1), frames[4][0], 1e-14);
    for (frames) |frame| try std.testing.expectEqual(@as(f64, 1), frame[1]);
    tone.start = -1;
    try std.testing.expect(!valid(&tone, 8000, 6));
    tone.start = 0.1;
    try std.testing.expect(!valid(&tone, 8000, 6));
    tone.start = std.math.nan(f64);
    try std.testing.expect(!valid(&tone, 8000, 6));
}

test "bed holds the final carrier, tremolo and gate frequencies without resetting phase" {
    var t = std.mem.zeroes(Tone);
    t.length = 5;
    t.hz = 8;
    t.slope = 2;
    t.phase = 0.3;
    t.left = 1;
    t.right = 1;
    t.trem_l_hz = 4;
    t.trem_l_slope = 0.5;
    t.trem_l_depth = 0.8;
    t.trem_r_hz = 8;
    t.trem_r_slope = -1;
    t.trem_r_depth = 0.5;
    t.gate_hz = 3;
    t.gate_slope = 1.5;
    t.gate_depth = 0.6;
    t.gate_duty = 0.5;
    t.gate_edge = 0.01;
    const rate = 128.0;
    var whole = std.mem.zeroes([513][2]f64);
    mixBed(&t, rate, 0, &whole);
    var parts = std.mem.zeroes(@TypeOf(whole));
    mixBed(&t, rate, 0, parts[0..3]);
    mixBed(&t, rate, 3, parts[3..6]);
    mixBed(&t, rate, 6, parts[6..]);
    try std.testing.expectEqualSlices([2]f64, &whole, &parts);

    // Independent per-sample integration, including the first held sample.
    var carrier: f64 = 0;
    var left: f64 = 0;
    var right: f64 = 0;
    var turns: f64 = 0;
    for (whole, 0..) |v, j| {
        const k: f64 = @floatFromInt(@min(j, 4));
        const gate_rate = 3 + 1.5 * k;
        const p = turns - @floor(turns);
        const edge = gate_rate * 0.01;
        const z = @min(0.5 - p, p);
        const gain: f64 = if (p >= 0.5) 0.4 else if (z >= edge) 1 else 0.7 - 0.3 * @cos(pi * z / edge);
        const sample = gain * @sin(0.3 + tau * carrier);
        try std.testing.expectApproxEqAbs(sample * (0.6 - 0.4 * @sin(tau * left)), v[0], 1e-12);
        try std.testing.expectApproxEqAbs(sample * (0.75 - 0.25 * @sin(tau * right)), v[1], 1e-12);
        carrier += (8 + 2 * k) / rate;
        left += (4 + 0.5 * k) / rate;
        right += (8 - k) / rate;
        turns += gate_rate / rate;
    }
}

test "bed modulation retains the absolute clock beyond 32-bit frame positions" {
    var t = std.mem.zeroes(Tone);
    t.length = 48000 * 1200;
    t.left = 1;
    t.right = 1;
    t.hz = 192;
    t.rotation_step = tau / (48000 * 30);
    t.rotation_depth = 0.6;
    t.fm_half_step = pi * 8 / 48000;
    t.fm_scale = 0.8;
    t.sam_depth = 0.45;
    const start = (1 << 32) + 77;
    for ([_]f64{ 0, 40 }) |sam_hz| {
        t.sam_hz = sam_hz;
        var long = t;
        long.length = 0x1p34;
        var expected = std.mem.zeroes([128][2]f64);
        var actual = std.mem.zeroes(@TypeOf(expected));
        mix(&long, 48000, start, &expected);
        mixBed(&t, 48000, start, &actual);
        try std.testing.expectEqualSlices([2]f64, &expected, &actual);
    }
}
