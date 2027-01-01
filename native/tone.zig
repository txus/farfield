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

// Exact discrete integral of a linear ramp over [0, i).
inline fn cycles(i: f64, hz: f64, slope: f64, rate: f64) f64 {
    return i * (hz + 0.5 * (i - 1) * slope) / rate;
}

fn gate(t: *const Tone, i: f64, rate: f64) f64 {
    const turns = t.gate_phase + cycles(i, t.gate_hz, t.gate_slope, rate);
    const p = turns - @floor(turns);
    if (p >= t.gate_duty) return 1 - t.gate_depth;
    const edge = @min(t.gate_edge * (t.gate_hz + i * t.gate_slope), t.gate_duty / 2);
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

fn voice(t: *const Tone, i: f64, rate: f64) [2]f64 {
    var phase = t.phase + tau * cycles(i, t.hz, t.slope, rate);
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
    const local = start -| onset;
    for (out[@intCast(skip)..@intCast(stop)], 0..) |*frame, j| {
        const i: f64 = @floatFromInt(local + j);
        var gain = fade(t, i);
        if (t.gate_depth > 0) gain *= gate(t, i, rate);
        var s = if (t.sam_hz > 0) spatial(t, i, rate) else voice(t, i, rate);
        if (t.trem_l_depth > 0)
            s[0] *= 1 - t.trem_l_depth * 0.5 * (1 + @sin(t.trem_l_phase + tau * cycles(i, t.trem_l_hz, t.trem_l_slope, rate)));
        if (t.trem_r_depth > 0)
            s[1] *= 1 - t.trem_r_depth * 0.5 * (1 + @sin(t.trem_r_phase + tau * cycles(i, t.trem_r_hz, t.trem_r_slope, rate)));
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
