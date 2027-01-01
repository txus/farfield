const std = @import("std");
const gain_control = @import("gain.zig");
const tone = @import("tone.zig");
const tables = @import("tables.zig");
const noise = @import("noise.zig");
const alloc = std.heap.page_allocator;
const Frame = [2]f64;
const Stream = struct {
    rate: u32,
    total: u64,
    cursor: u64 = 0,
    // total == 0 denotes an indefinite bed. All deadlines use the same
    // generated-frame clock as ff_position, independent of host buffering.
    bed: bool,
    stopping: bool = false,
    envelope: f64 = 0,
    gain_control_state: gain_control.Scheduler = .{},
    tones: []tone.Tone,
    states: []noise.State,
    extra: []tables.Layer = &.{},

    fn count(self: *const Stream, frames: usize) usize {
        const end = if (self.total == 0) std.math.maxInt(u64) else self.total;
        return @intCast(@min(frames, end - self.cursor));
    }

    fn fadeFrames(self: *const Stream) u64 {
        return @max(2, (@as(u64, self.rate) * 30 + 500) / 1000);
    }

    fn fadeBed(self: *Stream, output: []Frame) void {
        const end = if (self.total == 0) std.math.maxInt(u64) else self.total;
        const fade = @max(1, @min(self.fadeFrames(), end / 2));
        const step = 1.0 / @as(f64, @floatFromInt(fade));
        for (output, 0..) |*frame, i| {
            const left = end - (self.cursor + i);
            // Start any shortened release at the current envelope. Extending
            // during release ramps smoothly back up without resetting DSP.
            if (left <= fade) self.envelope -= self.envelope / @as(f64, @floatFromInt(left));
            const gain = self.envelope * self.envelope * (3 - 2 * self.envelope);
            frame[0] *= gain;
            frame[1] *= gain;
            if (left > fade) self.envelope = @min(1, self.envelope + step);
        }
    }

    fn fill(self: *Stream, output: []Frame) void {
        @memset(output, .{ 0, 0 });
        if (self.bed) {
            for (self.tones) |*t| tone.mixBed(t, @floatFromInt(self.rate), self.cursor, output);
            for (self.states) |*s| s.mixBed(self.cursor, output);
            for (self.extra) |*s| s.mix(self.cursor, output, true);
            self.fadeBed(output);
            self.gain_control_state.apply(self.cursor, output);
        } else {
            for (self.tones) |*t| tone.mix(t, @floatFromInt(self.rate), self.cursor, output);
            for (self.states) |*s| s.mix(self.cursor, output);
            for (self.extra) |*s| s.mix(self.cursor, output, false);
        }
        self.cursor += output.len;
    }
};

// Decode little-endian records from potentially unaligned host bytes.
fn take(comptime T: type, buf: *[]const u8) T {
    const n = @sizeOf(T);
    const v = std.mem.readInt(T, buf.*[0..n], .little);
    buf.* = buf.*[n..];
    return v;
}

fn records(comptime T: type, buf: *[]const u8, count: usize) ![]T {
    if (count > buf.len / @sizeOf(T)) return error.Invalid;
    const result = try alloc.alloc(T, count);
    errdefer alloc.free(result);
    for (result) |*item| {
        inline for (@typeInfo(T).@"struct".field_names) |field| {
            const v: f64 = @bitCast(take(u64, buf));
            if (!std.math.isFinite(v)) return error.Invalid;
            @field(item.*, field) = v;
        }
    }
    return result;
}

fn open(plan: []const u8, seed: u64, bed: bool) !*Stream {
    if (plan.len < 32 or !std.mem.eql(u8, plan[0..4], if (bed) "FFBD" else "FFPL")) return error.Invalid;
    var buf = plan[4..];
    if (take(u32, &buf) != ff_version()) return error.Invalid;
    const rate = take(u32, &buf);
    const nt = take(u32, &buf);
    const nn = take(u32, &buf);
    if (take(u32, &buf) != 0) return error.Invalid;
    const total = take(u64, &buf);
    if (rate == 0 or rate > 384000 or total == 0 or total > 1 << 52 or nt > 65536 or nn > 128)
        return error.Invalid;
    if (buf.len < nt * @sizeOf(tone.Tone) + nn * @sizeOf(noise.Noise)) return error.Invalid;
    const tones = try records(tone.Tone, &buf, nt);
    errdefer alloc.free(tones);
    const all = try records(noise.Noise, &buf, nn);
    defer alloc.free(all);
    var standard: usize = 0;
    while (standard < nn and all[standard].mode < tables.spectral) standard += 1;
    const beds = all[0..standard];
    for (all[standard..]) |n| if (!tables.valid(n, @floatFromInt(rate), total)) return error.Invalid;
    for (tones) |*t| if (!tone.valid(t, @floatFromInt(rate), total)) return error.Invalid;
    // Optional tails follow the fixed rows in layer order. Validate lengths
    // and all frequency ranges before allocating any FFT state.
    var offsets: [129]usize = undefined;
    offsets[0] = 0;
    for (beds, 0..) |*n, i| {
        if (!noise.valid(n, @floatFromInt(rate), total)) return error.Invalid;
        const count: usize = if (n.mode == noise.independent) @intFromFloat(n.hi) else 0;
        offsets[i + 1] = offsets[i] + count;
    }
    const bands = try records(noise.Band, &buf, offsets[standard]);
    defer alloc.free(bands);
    for (0..standard) |i| {
        if (!noise.validBands(bands[offsets[i]..offsets[i + 1]], @floatFromInt(rate))) return error.Invalid;
    }
    if (bed) {
        if (nt == 0 and nn == 0) return error.Invalid;
        const length: f64 = @floatFromInt(total);
        for (tones) |t| if (t.start != 0 or t.length != length or t.attack != 0 or t.release != 0) return error.Invalid;
        for (all) |n| if (n.start != 0 or n.length != length or n.fade_in != 0 or n.fade_out != 0) return error.Invalid;
    }
    const extra = try alloc.alloc(tables.Layer, nn - standard);
    errdefer alloc.free(extra);
    var built: usize = 0;
    errdefer for (extra[0..built]) |*table| table.deinit();
    for (extra, all[standard..], 0..) |*table, n, i| {
        table.* = try tables.Layer.init(n, @floatFromInt(rate), seed +% standard +% i, &buf, records);
        built += 1;
    }
    if (buf.len != 0) return error.Invalid;
    const states = try alloc.alloc(noise.State, standard);
    errdefer alloc.free(states);
    var initialized: usize = 0;
    errdefer for (states[0..initialized]) |*state| state.deinit(alloc);
    for (states, beds, 0..) |*s, *n, i| {
        s.* = try noise.State.initBands(alloc, n, @floatFromInt(rate), seed +% i, bands[offsets[i]..offsets[i + 1]]);
        initialized += 1;
    }
    const stream = try alloc.create(Stream);
    stream.* = .{ .rate = rate, .total = if (bed) 0 else total, .bed = bed, .tones = tones, .states = states, .extra = extra };
    return stream;
}

export fn ff_version() u32 {
    return 1;
}

export fn ff_open(data: ?[*]const u8, size: usize, seed: u64) ?*Stream {
    const bytes = data orelse return null;
    return open(bytes[0..size], seed, false) catch null;
}

export fn ff_open_bed(data: ?[*]const u8, size: usize, seed: u64) ?*Stream {
    const bytes = data orelse return null;
    return open(bytes[0..size], seed, true) catch null;
}

export fn ff_set_hold(s: *Stream, frames: u64) bool {
    if (!s.bed or s.stopping or (s.total != 0 and s.cursor == s.total)) return false;
    if (frames > std.math.maxInt(u64) - s.cursor) return false;
    s.total = if (frames == 0) 0 else s.cursor + frames;
    return true;
}

export fn ff_schedule_gain(s: *Stream, frame: u64, target: f64, duration: u64) c_int {
    if (!s.bed or s.stopping or (s.total != 0 and s.cursor == s.total)) return @backingInt(gain_control.Status.inactive);
    return @backingInt(s.gain_control_state.schedule(s.cursor, s.total, frame, target, duration));
}

export fn ff_cancel_gain(s: *Stream) void {
    if (s.bed) s.gain_control_state.cancel(s.cursor);
}

export fn ff_stop(s: *Stream) void {
    if (!s.bed or s.stopping) return;
    ff_cancel_gain(s);
    s.stopping = true;
    const stop = s.cursor +| s.fadeFrames();
    if (s.total == 0 or s.total > stop) s.total = stop;
}

export fn ff_close(handle: ?*Stream) void {
    const s = handle orelse return;
    for (s.states) |*state| state.deinit(alloc);
    alloc.free(s.states);
    for (s.extra) |*table| table.deinit();
    alloc.free(s.extra);
    alloc.free(s.tones);
    alloc.destroy(s);
}

export fn ff_position(s: *const Stream) u64 {
    return s.cursor;
}
export fn ff_frames(s: *const Stream) u64 {
    return s.total;
}
export fn ff_rate(s: *const Stream) u32 {
    return s.rate;
}

export fn ff_read(s: *Stream, output: [*]Frame, frames: usize) usize {
    const n = s.count(frames);
    if (n != 0) s.fill(output[0..n]);
    @memset(output[n..frames], .{ 0, 0 });
    return n;
}

export fn ff_read_f32(s: *Stream, output: [*][2]f32, frames: usize) usize {
    const n = s.count(frames);
    var scratch: [512]Frame = undefined;
    var i: usize = 0;
    while (i < n) {
        const part = scratch[0..@min(n - i, scratch.len)];
        s.fill(part);
        for (part) |v| {
            output[i] = .{ @floatCast(v[0]), @floatCast(v[1]) };
            i += 1;
        }
    }
    @memset(output[n..frames], .{ 0, 0 });
    return n;
}

test "silent plan, bounded reads, zero fill and EOF" {
    const plan = "FFPL\x01\x00\x00\x00\x80\xbb\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x03\x00\x00\x00\x00\x00\x00\x00";
    try std.testing.expect(ff_open(plan, plan.len - 1, 0) == null);
    const stream = try open(plan, 0, false);
    defer ff_close(stream);
    try std.testing.expectEqual(48000, ff_rate(stream));
    var frames: [4]Frame = undefined;
    try std.testing.expectEqual(3, ff_read(stream, &frames, frames.len));
    try std.testing.expectEqual(3, ff_position(stream));
    for (frames) |v| try std.testing.expectEqual(Frame{ 0, 0 }, v);
    try std.testing.expectEqual(0, ff_read(stream, &frames, frames.len));
}

// Offline mastering needs the final peak. Scan once, then apply gain and
// authored raised-cosine edges directly in the caller's full-length mix.
export fn ff_master(output: [*]Frame, frames: usize, target: f64, fade_frames: usize) bool {
    if (!(target >= 0 and target <= 1)) return false;
    const audio = output[0..frames];
    var peak: f64 = 0;
    for (audio) |v| {
        if (!std.math.isFinite(v[0]) or !std.math.isFinite(v[1])) return false;
        peak = @max(peak, @abs(v[0]), @abs(v[1]));
    }
    if (peak == 0) return true;
    const gain = target / peak;
    if (!std.math.isFinite(gain)) return false;
    for (audio) |*v| {
        v[0] *= gain;
        v[1] *= gain;
    }
    const n = @min(fade_frames, frames / 2);
    for (0..n) |i| {
        const x = @as(f64, @floatFromInt(i)) / @as(f64, @floatFromInt(n));
        const level = 0.5 - 0.5 * @cos(std.math.pi * x);
        inline for (0..2) |ch| {
            audio[i][ch] *= level;
            audio[frames - 1 - i][ch] *= level;
        }
    }
    return true;
}

test "linked stereo peak, clamped clip edges, nonfinite rejection" {
    var buf = [_]Frame{ .{ 1, 0 }, .{ 4, -2 }, .{ -1, 1 } };
    try std.testing.expect(ff_master(&buf, buf.len, 0.5, 6));
    try std.testing.expectEqual(Frame{ 0.5, -0.25 }, buf[1]);
    try std.testing.expectEqual(Frame{ 0, 0 }, buf[2]);
    buf[0][0] = std.math.nan(f64);
    try std.testing.expect(!ff_master(&buf, buf.len, 1, 0));
}

test "bed gain preserves sample positions across float32 slices, tiny reads and stop" {
    const expect = std.testing.expectEqual;
    var tones: [1]tone.Tone = @splat(std.mem.zeroes(tone.Tone));
    // Exact, constant signal lets us observe only the gain and stop envelopes.
    tones[0].phase = std.math.pi / 2.0;
    tones[0].length = 1;
    tones[0].left = 1;
    tones[0].right = -0.5;
    const initial = Stream{ .rate = 1000, .bed = true, .total = 0, .tones = &tones, .states = &.{}, .envelope = 1 };
    var s = initial;
    var untouched: [1030]Frame = undefined;
    try expect(untouched.len, ff_read(&s, &untouched, untouched.len));
    for (untouched) |pair| try expect(Frame{ 1, -0.5 }, pair);

    s = initial;
    try expect(0, ff_schedule_gain(&s, 510, 0, 8));
    try expect(0, ff_schedule_gain(&s, 514, 1, 4));
    var other = s;
    var floats: [1030][2]f32 = undefined;
    try expect(floats.len, ff_read_f32(&s, &floats, floats.len));
    try expect([2]f32{ 0.75, -0.375 }, floats[512]);
    try expect([2]f32{ 0.5, -0.25 }, floats[514]);
    try expect([2]f32{ 1, -0.5 }, floats[518]);
    for (floats) |pair| {
        var one: [1]Frame = undefined;
        try expect(1, ff_read(&other, &one, 1));
        try expect(Frame{ pair[0], pair[1] }, one[0]);
    }

    s = initial;
    try expect(0, ff_schedule_gain(&s, 0, 0, 8));
    try expect(0, ff_schedule_gain(&s, 5, 1, 1));
    try expect(4, ff_read(&s, &untouched, 4));
    ff_stop(&s);
    try expect(1, ff_schedule_gain(&s, 4, 1, 1));
    var baseline = initial;
    baseline.cursor = s.cursor;
    ff_stop(&baseline);
    var released: [30]Frame = undefined;
    try expect(30, ff_read(&baseline, &released, 30));
    try expect(30, ff_read(&s, &untouched, 30));
    for (released, untouched[0..30]) |ref, actual| try expect(Frame{ ref[0] * 0.5, ref[1] * 0.5 }, actual);

    s = initial;
    s.bed = false;
    try expect(1, ff_schedule_gain(&s, 0, 0, 1));
}

comptime {
    _ = @import("strategy.zig");
}
