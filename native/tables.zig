//! Optional layers encoded after ordinary bed records. No allocation during reads.
const std = @import("std");
const fft = @import("fft.zig");
const Noise = @import("noise.zig").Noise;
const Pair = @Vector(2, f64);
const Frame = [2]f64;
const zero: Pair = @splat(0);
const pi: f64 = std.math.pi;
const tau = 2 * pi;
const db = std.math.log2e * std.math.ln10 / 20.0;
const alloc = std.heap.page_allocator;

pub const spectral = 5;
pub const swells = 6;
const Density = extern struct { hz: f64, l: f64, r: f64 };
const Motion = extern struct { low: f64, high: f64, cycles: f64, l: f64, r: f64, lp: f64, rp: f64 };
const Tone = extern struct { start: f64, full: f64, release: f64, end: f64, hz: f64, l: f64, r: f64, offset: f64 };

fn splat(x: f64) Pair {
    return @splat(x);
}
fn float(x: anytype) f64 {
    return @floatFromInt(x);
}
fn integer(x: f64, max: f64) bool {
    return x >= 0 and x <= max and @floor(x) == x;
}

pub fn valid(n: Noise, rate: f64, total: u64) bool {
    if (!integer(n.start, float(total)) or !integer(n.length, float(total)) or n.length < 1 or n.start + n.length > float(total) or
        !integer(n.fade_in, n.length) or !integer(n.fade_out, n.length) or n.fade_in + n.fade_out > n.length or
        n.gain < 0 or n.gain > 1e4 or n.pan_period * rate < 1 or n.pan_period * rate > 0x1p52) return false;
    for ([_]f64{ n.lfsr, n.slope, n.peak, n.rise, n.fall, n.comb, n.comb_hz, n.pan_hz, n.surf_hz, n.surf_depth, n.surf_phase, n.pan_phase, n.delay_us }) |v| if (v != 0) return false;
    if (n.mode == spectral) return rate >= 32 and integer(n.lo, 65536) and n.lo >= 2 and integer(n.hi, 128) and n.pan_amplitude >= 0 and n.pan_amplitude < rate / 2 and @abs(n.shared) <= 1;
    return n.mode == swells and n.lo == 0 and n.hi >= 1 and integer(n.hi, 4096) and n.pan_amplitude == 0 and n.shared == 0;
}

const Spectrum = struct {
    workspace: []Pair,
    bins: []Pair,
    roots: []Pair,
    tail: []Pair,
    window: []Pair,
    magnitude: []Pair,
    current: []Pair,
    motions: []Motion,
    seed: u64,
    index: usize,
    shift: std.math.Log2Int(usize),
    rate: f64,
    center: f64 = 0,
    period: f64,
    threshold: f64,
    shared: f64,

    fn create(n: Noise, rate: f64, seed: u64, knots: []const Density, motions: []Motion) !Spectrum {
        var prev: f64 = -1;
        for (knots) |d| {
            if (d.hz <= prev or d.hz < 0 or d.hz > rate / 2 or d.l > 0 or d.l < -300 or d.r > 0 or d.r < -300) return error.Invalid;
            prev = d.hz;
        }
        if (n.pan_amplitude >= prev) return error.Invalid;
        for (motions) |m| {
            if (m.low < knots[0].hz or m.low >= m.high or m.high > prev or m.cycles < 1 or !integer(m.cycles, n.pan_period) or m.cycles >= n.pan_period or
                m.l < 0 or m.l > 30 or m.r < 0 or m.r > 30 or @abs(m.lp) > 1e12 or @abs(m.rp) > 1e12) return error.Invalid;
        }
        // Each conjugate pair contributes 2 * magnitude^2 to channel power.
        const size: usize = std.math.floorPowerOfTwo(usize, @as(usize, @intFromFloat(rate)));
        const hop = size / 2;
        const workspace = try alloc.alloc(Pair, 7 * hop);
        errdefer alloc.free(workspace);
        var s = Spectrum{
            .workspace = workspace,
            .bins = workspace[0..size],
            .roots = workspace[size .. 3 * hop],
            .tail = workspace[3 * hop .. 4 * hop],
            .window = workspace[4 * hop .. 5 * hop],
            .magnitude = workspace[5 * hop .. 6 * hop],
            .current = workspace[6 * hop ..],
            .motions = motions,
            .seed = seed,
            .index = hop,
            .rate = rate,
            .shift = @intCast(@clz(size) + 1),
            .period = n.pan_period,
            .threshold = n.pan_amplitude,
            .shared = n.shared,
        };
        var upper: usize = 1;
        const width = rate / float(size);
        var nonempty = false;
        for (0..hop) |k| {
            const angle = tau * float(k) / float(size);
            s.roots[k] = .{ @cos(angle), @sin(angle) };
            s.tail[k] = zero;
            s.window[k] = .{ @sin(angle / 2), @cos(angle / 2) };
            s.magnitude[k] = zero;
            const hz = float(k) * width;
            if (k == 0 or hz < knots[0].hz or hz > prev) continue;
            while (knots[upper].hz < hz) upper += 1;
            const a = knots[upper - 1];
            const b = knots[upper];
            const f = (hz - a.hz) / (b.hz - a.hz);
            s.magnitude[k] = splat(@sqrt(width / 2)) * Pair{
                @exp2(db * (a.l + f * (b.l - a.l))),
                @exp2(db * (a.r + f * (b.r - a.r))),
            };
            nonempty = true;
        }
        if (!nonempty) return error.Invalid;
        // Bound total overlapping boost before the first synthesis block.
        @memset(s.current, zero);
        for (motions) |m| {
            const start: usize = @intFromFloat(@ceil(m.low / width));
            const end: usize = @intFromFloat(@ceil(m.high / width));
            for (s.current[start..end]) |*v| {
                v.* += Pair{ m.l, m.r };
                if (@reduce(.Max, v.*) > 300) return error.Invalid;
            }
        }
        s.generate();
        s.index = hop;
        return s;
    }

    fn generate(self: *Spectrum) void {
        const size = self.bins.len;
        const hop = self.roots.len;
        const width = self.rate / float(size);
        @memcpy(self.current, self.magnitude);
        for (self.motions) |m| {
            const start: usize = @intFromFloat(@ceil(m.low / width));
            const end: usize = @intFromFloat(@ceil(m.high / width));
            const phase = tau * m.cycles * self.center / self.period;
            const factors: Pair = .{
                @exp2(db * m.l * @sin(phase + pi / 180 * m.lp)),
                @exp2(db * m.r * @sin(phase + pi / 180 * m.rp)),
            };
            for (self.current[start..end]) |*v| v.* *= factors;
        }
        self.center = @mod(self.center + float(hop) / self.rate, self.period);
        self.bins[0] = zero;
        self.bins[1] = zero;
        const private = @sqrt(1 - self.shared * self.shared);
        for (1..hop) |k| {
            const left = fft.phase(&self.seed, self.roots);
            const right = fft.phase(&self.seed, self.roots);
            const l = left * splat(self.current[k][0]);
            const shared = if (float(k) * width >= self.threshold) left * splat(self.shared) + right * splat(private) else right;
            const r = shared * splat(self.current[k][1]);
            self.bins[@bitReverse(k) >> self.shift] = .{ l[0] - r[1], l[1] + r[0] };
            self.bins[@bitReverse(size - k) >> self.shift] = .{ l[0] + r[1], r[0] - l[1] };
        }
        fft.inverse(self.bins, self.roots);
        for (0..hop) |k| {
            self.bins[k] = self.tail[k] + self.bins[k] * splat(self.window[k][0]);
            self.tail[k] = self.bins[hop + k] * splat(self.window[k][1]);
        }
        self.index = 0;
    }

    fn next(self: *Spectrum) Pair {
        if (self.index == self.roots.len) self.generate();
        defer self.index += 1;
        return self.bins[self.index];
    }
};

const Swells = struct {
    tones: []Tone,
    period: u64,
    phases: []f64,

    fn create(tones: []Tone, rate: f64, period: f64, seed: u64) !Swells {
        var random = std.Random.DefaultPrng.init(seed);
        for (tones) |t| {
            if (t.start < 0 or t.start >= period or t.start >= t.full or t.full > t.release or t.release >= t.end or t.end > t.start + period or
                t.hz <= 0 or t.hz >= @min(rate / 2, 20000) or @abs(t.offset) > 1e12 or t.l < 0 or t.l > 1 or t.r < 0 or t.r > 1) return error.Invalid;
        }
        const phases = try alloc.alloc(f64, tones.len);
        for (phases) |*p| p.* = tau * random.random().float(f64);
        return .{ .tones = tones, .period = @intFromFloat(@round(period * rate)), .phases = phases };
    }

    fn mix(self: Swells, n: Noise, rate: f64, local: u64, out: []Frame, bed: bool) void {
        var index: usize = 0;
        while (index < out.len) {
            const within = (local + index) % self.period;
            const count: usize = @intCast(@min(out.len - index, self.period - within));
            for (self.tones, self.phases) |t, phase| {
                // A tone can span a period boundary. Use unwrapped event time
                // to retain its phase through the wrapped half of the attack.
                for ([_]u64{ 0, self.period }) |offset| {
                    const base = within + offset;
                    const first: u64 = @intFromFloat(@ceil(t.start * rate));
                    const last: u64 = @intFromFloat(@ceil(t.end * rate));
                    if (base >= last or base + count <= first) continue;
                    const lo: usize = @intCast(first -| base);
                    const hi: usize = @intCast(@min(count, last - base));
                    for (lo..hi) |i| {
                        const time = float(base + i) / rate;
                        const ramp = @min((time - t.start) / (t.full - t.start), (t.end - time) / (t.end - t.release));
                        const env = 0.5 - 0.5 * @cos(pi * std.math.clamp(ramp, 0, 1));
                        const angle = tau * t.hz * (time - t.start) + phase;
                        const gain = env * level(n, local + index + i, bed);
                        out[index + i][0] += gain * t.l * @sin(angle);
                        out[index + i][1] += gain * t.r * @sin(angle + t.offset);
                    }
                }
            }
            index += count;
        }
    }
};

fn level(n: Noise, local: u64, bed: bool) f64 {
    if (bed) return n.gain;
    const i = float(local);
    if (i < n.fade_in) return n.gain * @sin(pi / 2 * i / n.fade_in);
    if (i >= n.length - n.fade_out) return n.gain * @sin(pi / 2 * (n.length - i) / n.fade_out);
    return n.gain;
}

pub const Layer = struct {
    n: Noise,
    rate: f64,
    source: union(enum) { spectrum: Spectrum, tones: Swells },

    pub fn init(n: Noise, rate: f64, seed: u64, buf: *[]const u8, comptime records: anytype) !Layer {
        const rows: usize = @intFromFloat(n.hi);
        if (n.mode == spectral) {
            const knots = try records(Density, buf, @intFromFloat(n.lo));
            defer alloc.free(knots);
            const motions = try records(Motion, buf, rows);
            errdefer alloc.free(motions);
            const spectrum = try Spectrum.create(n, rate, seed, knots, motions);
            return .{ .n = n, .rate = rate, .source = .{ .spectrum = spectrum } };
        }
        const data = try records(Tone, buf, rows);
        errdefer alloc.free(data);
        const tones = try Swells.create(data, rate, n.pan_period, seed);
        return .{ .n = n, .rate = rate, .source = .{ .tones = tones } };
    }
    pub fn deinit(self: *Layer) void {
        switch (self.source) {
            .spectrum => |s| {
                alloc.free(s.workspace);
                alloc.free(s.motions);
            },
            .tones => |s| {
                alloc.free(s.tones);
                alloc.free(s.phases);
            },
        }
    }
    pub fn mix(self: *Layer, cursor: u64, frames: []Frame, bed: bool) void {
        const n = self.n;
        const begin: u64 = @intFromFloat(n.start);
        const end: u64 = if (bed) std.math.maxInt(u64) else @intFromFloat(n.start + n.length);
        if (cursor >= end or cursor + frames.len <= begin) return;
        const output = frames[@intCast(begin -| cursor)..@intCast(@min(frames.len, end - cursor))];
        const local = cursor -| begin;
        switch (self.source) {
            .spectrum => |*s| for (output, 0..) |*frame, i| {
                const x = s.next() * splat(level(n, local + i, bed));
                frame[0] += x[0];
                frame[1] += x[1];
            },
            .tones => |s| s.mix(n, self.rate, local, output, bed),
        }
    }
};
