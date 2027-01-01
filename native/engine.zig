const std = @import("std");
const tone = @import("tone.zig");
const noise = @import("noise.zig");
const alloc = std.heap.page_allocator;
const Frame = [2]f64;
const Stream = struct {
    rate: u32,
    total: u64,
    cursor: u64 = 0,
    tones: []tone.Tone,
    states: []noise.State,

    fn fill(self: *Stream, output: []Frame) void {
        @memset(output, .{ 0, 0 });
        for (self.tones) |*t| tone.mix(t, @floatFromInt(self.rate), self.cursor, output);
        for (self.states) |*s| s.mix(self.cursor, output);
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

fn open(plan: []const u8, seed: u64) !*Stream {
    if (plan.len < 32 or !std.mem.eql(u8, plan[0..4], "FFPL")) return error.Invalid;
    var buf = plan[4..];
    if (take(u32, &buf) != ff_version()) return error.Invalid;
    const rate = take(u32, &buf);
    const nt = take(u32, &buf);
    const nn = take(u32, &buf);
    if (take(u32, &buf) != 0) return error.Invalid;
    const total = take(u64, &buf);
    if (rate == 0 or rate > 384000 or total == 0 or total > 1 << 52 or nt > 65536 or nn > 128)
        return error.Invalid;
    if (buf.len != nt * @sizeOf(tone.Tone) + nn * @sizeOf(noise.Noise)) return error.Invalid;
    const tones = try records(tone.Tone, &buf, nt);
    errdefer alloc.free(tones);
    const beds = try records(noise.Noise, &buf, nn);
    defer alloc.free(beds);
    for (tones) |*t| if (!tone.valid(t, @floatFromInt(rate), total)) return error.Invalid;
    for (beds) |*n| if (!noise.valid(n, @floatFromInt(rate), total)) return error.Invalid;
    const states = try alloc.alloc(noise.State, nn);
    errdefer alloc.free(states);
    var initialized: usize = 0;
    errdefer for (states[0..initialized]) |*state| state.deinit(alloc);
    for (states, beds, 0..) |*s, *n, i| {
        s.* = try noise.State.init(alloc, n, @floatFromInt(rate), seed +% i);
        initialized += 1;
    }
    const stream = try alloc.create(Stream);
    stream.* = .{ .rate = rate, .total = total, .tones = tones, .states = states };
    return stream;
}

export fn ff_version() u32 {
    return 1;
}

export fn ff_open(data: ?[*]const u8, size: usize, seed: u64) ?*Stream {
    const bytes = data orelse return null;
    return open(bytes[0..size], seed) catch null;
}

export fn ff_close(handle: ?*Stream) void {
    const s = handle orelse return;
    for (s.states) |*state| state.deinit(alloc);
    alloc.free(s.states);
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
    const n: usize = @intCast(@min(frames, s.total - s.cursor));
    if (n != 0) s.fill(output[0..n]);
    @memset(output[n..frames], .{ 0, 0 });
    return n;
}

export fn ff_read_f32(s: *Stream, output: [*][2]f32, frames: usize) usize {
    const n: usize = @intCast(@min(frames, s.total - s.cursor));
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
    const stream = try open(plan, 0);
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
