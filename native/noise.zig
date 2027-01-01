//! Streaming Farfield beds. Independent random-phase spectra are joined
//! with a power-complementary sine window. The caller's block size never
//! affects the FFT clock, random stream, filter state or modulation.
const std = @import("std");
const Allocator = std.mem.Allocator;
const pi: f64 = std.math.pi;
const tau = 2 * pi;
const Pair = @Vector(2, f64);
const zero: Pair = @splat(0);
const pan = 0;
const static = 1;
const crossfade = 2;
const texture = 3;
pub const independent = 4;

// For independent mode pan_amplitude is a fixed L-R level in dB. The
// otherwise unused hi slot counts this layer's signed band rows.
pub const Band = extern struct { lo: f64, hi: f64, rho: f64 };

pub fn validBands(bands: []const Band, rate: f64) bool {
    var lower: f64 = 20;
    for (bands) |band| {
        if (!(lower <= band.lo and band.lo < band.hi and band.hi < 20000 and
            band.hi <= rate / 2 and @abs(band.rho) <= 1)) return false;
        lower = band.hi;
    }
    return true;
}

pub const Noise = extern struct {
    start: f64,
    length: f64,
    fade_in: f64,
    fade_out: f64,
    gain: f64,
    mode: f64,
    lfsr: f64,
    slope: f64,
    peak: f64,
    rise: f64,
    fall: f64,
    comb: f64,
    comb_hz: f64,
    pan_hz: f64,
    surf_hz: f64,
    surf_depth: f64,
    surf_phase: f64,
    pan_period: f64,
    pan_amplitude: f64,
    pan_phase: f64,
    delay_us: f64,
    lo: f64,
    hi: f64,
    shared: f64,
};

fn float(i: anytype) f64 {
    return @floatFromInt(i);
}

pub fn valid(n: *const Noise, rate: f64, total: u64) bool {
    if (!(rate > 20 and rate <= 384000)) return false;
    inline for (@typeInfo(Noise).@"struct".field_names) |field| {
        if (!std.math.isFinite(@field(n, field)) or @abs(@field(n, field)) > 1e40) return false;
    }
    for ([_]f64{ n.start, n.length, n.fade_in, n.fade_out, n.mode, n.lfsr, n.comb }) |v| {
        if (v < 0 or v > 0x1p53 or v != @floor(v)) return false;
    }
    if (n.length == 0 or n.start + n.length > float(total) or n.fade_in + n.fade_out > n.length) return false;
    if (n.mode > independent or n.lfsr > 1 or n.comb > 1 or n.gain < 0 or n.gain > 1e12) return false;
    if (n.mode == independent and (n.lo != 0 or n.hi < 0 or n.hi > 65536 or n.hi != @floor(n.hi) or
        n.shared != 0 or @abs(n.pan_amplitude) > 24)) return false;
    if (n.lfsr == 1 and (n.mode >= crossfade or n.peak != 0 or n.slope != -10)) return false;
    if (n.slope < -30 or n.slope > 0 or n.peak < 0 or n.peak >= rate / 2 or (n.peak > 0 and !(n.rise > 0 and n.fall < 0))) return false;
    if (n.mode == texture and !(n.lo > 0 and n.lo < n.hi and n.hi < rate / 2)) return false;
    return @abs(n.delay_us) <= 1000 and n.shared >= 0 and n.shared <= 1 and
        n.surf_depth >= 0 and n.surf_depth < 1 and n.pan_period >= 1e-12 and
        @abs(n.pan_amplitude) <= 30 and @abs(n.comb_hz) <= rate and
        @abs(n.pan_hz) <= rate and n.surf_hz >= 0 and n.surf_hz <= rate;
}

fn mul(x: Pair, gain: f64) Pair {
    return x * @as(Pair, @splat(gain));
}

fn square(x: f64) f64 {
    return x * x;
}

// The same spectral laws as shaped_fft and the 4th-order Butterworth
// texture bandpass. Its magnitude suffices for stationary white noise.
fn shape(n: Noise, hz: f64, rate: f64) f64 {
    if (n.mode == texture) {
        const lo = @tan(pi * n.lo / rate);
        const hi = @tan(pi * n.hi / rate);
        const w = @tan(pi * hz / rate);
        const u = (w * w - lo * hi) / (w * (hi - lo));
        return 1 / @sqrt(1 + square(square(square(u))));
    }
    if (hz <= 10) return 0;
    const taper = if (hz >= 20) 1 else 0.5 - 0.5 * @cos(pi * (hz - 10) / 10);
    if (n.peak == 0) return taper * @exp2(@log2(hz) * n.slope / 20);
    const a = n.rise / 20;
    const b = n.fall / 20;
    const x = @log2(hz / n.peak) + @log2(-b / a) / (2 * b - 2 * a);
    return taper / @sqrt(@exp2(-2 * a * x) + @exp2(-2 * b * x));
}

const size = 32768;
const hop = size / 2;

const BandMix = struct {
    begin: usize,
    end: usize,
    common: f64,
    separate: f64,
    polarity: f64,
};

fn reverse(k: usize) usize {
    return @bitReverse(@as(u15, @intCast(k)));
}

const Spectrum = struct {
    bins: [size]Pair,
    roots: [hop]Pair,
    weights: [hop]f64,
    window: [hop]Pair,
    tail: [hop]Pair,
    at: usize,
    seed: u64,
    mixes: []BandMix,

    // Radix-2 unscaled inverse, with input written in bit-reversed order.
    fn inverse(self: *Spectrum) void {
        var half: usize = 1;
        while (half < size) : (half *= 2) {
            var base: usize = 0;
            while (base < size) : (base += 2 * half) {
                for (0..half) |k| {
                    const a = self.bins[base + k];
                    const b = self.bins[base + k + half];
                    const root = self.roots[k * (hop / half)];
                    const c: Pair = .{ b[0] * root[0] - b[1] * root[1], b[1] * root[0] + b[0] * root[1] };
                    self.bins[base + k] = a + c;
                    self.bins[base + k + half] = a - c;
                }
            }
        }
    }

    fn prepare(self: *Spectrum, n: Noise, rate: f64, seed: u64) !void {
        self.seed = seed;
        self.at = hop;
        var power: f64 = 0;
        for (0..hop) |k| {
            const angle = tau * float(k) / size;
            self.roots[k] = .{ @cos(angle), @sin(angle) };
            self.window[k] = .{ @sin(angle / 2), @cos(angle / 2) };
            self.weights[k] = if (k == 0) 0 else shape(n, float(k) * rate / size, rate);
            power += square(self.weights[k]);
            self.tail[k] = zero;
        }
        // Each conjugate pair contributes 2w² to expected channel power.
        if (power < 1e-250 or !std.math.isFinite(power)) return error.InvalidSpectrum;
        for (&self.weights) |*w| w.* /= @sqrt(2 * power);
        // Autocorrelation needed to compensate fractional delays and comb.
        self.bins[0] = zero;
        self.bins[1] = zero;
        for (1..hop) |k| {
            const p: Pair = .{ square(self.weights[k]), 0 };
            self.bins[reverse(k)] = p;
            self.bins[reverse(size - k)] = p;
        }
        self.inverse();
    }

    // SplitMix64 drives a uniform lookup on both halves of the unit circle.
    fn phase(self: *Spectrum) Pair {
        self.seed +%= 0x9e3779b97f4a7c15;
        var z = self.seed;
        z = (z ^ (z >> 30)) *% 0xbf58476d1ce4e5b9;
        z = (z ^ (z >> 27)) *% 0x94d049bb133111eb;
        z ^= z >> 31;
        const p = self.roots[z & (hop - 1)];
        return if ((z & hop) != 0) -p else p;
    }

    fn generate(self: *Spectrum, stereo: bool) void {
        self.bins[0] = zero;
        self.bins[1] = zero;
        var mixes = self.mixes;
        for (1..hop) |k| {
            var l = mul(self.phase(), self.weights[k]);
            var r = if (stereo) mul(self.phase(), self.weights[k]) else zero;
            // Mix before conjugate packing. For unit-power inputs the two
            // outputs still have unit expected power and covariance rho.
            // Both channels then pass through the same overlap window.
            while (mixes.len != 0 and k >= mixes[0].end) mixes = mixes[1..];
            if (mixes.len != 0 and k >= mixes[0].begin) {
                const band = mixes[0];
                const a = mul(l, band.common);
                const b = mul(r, band.separate);
                l = a + b;
                r = mul(a - b, band.polarity);
            }
            // Two real streams in one complex transform.
            self.bins[reverse(k)] = .{ l[0] - r[1], l[1] + r[0] };
            self.bins[reverse(size - k)] = .{ l[0] + r[1], r[0] - l[1] };
        }
        self.inverse();
        for (0..hop) |k| {
            self.bins[k] = self.tail[k] + mul(self.bins[k], self.window[k][0]);
            self.tail[k] = mul(self.bins[hop + k], self.window[k][1]);
        }
        self.at = 0;
    }

    fn next(self: *Spectrum, stereo: bool) Pair {
        if (self.at == hop) self.generate(stereo);
        defer self.at += 1;
        return self.bins[self.at];
    }
};

const Lfsr = struct {
    bits: u16 = 0xACE1,
    filters: [3]f64 = @splat(0),

    fn next(self: *Lfsr) Pair {
        const b = self.bits;
        self.bits = (b >> 1) | ((b ^ (b >> 2) ^ (b >> 3) ^ (b >> 5)) << 15);
        const x: f64 = if ((self.bits & 1) == 1) 1 else -1;
        var y: f64 = 0.1848 * x;
        inline for (.{ 0.0990460, 0.2965164, 1.0526913 }, .{ 0.99765, 0.96300, 0.57000 }, &self.filters) |g, p, *f| {
            f.* = g * x + p * f.*;
            y += f.*;
        }
        return .{ y, 0 };
    }
};

const Delay = struct {
    buf: []Pair,
    index: usize = 0,
    ready: bool = false,

    fn push(self: *Delay, x: Pair, frames: f64) Pair {
        if (!self.ready) {
            @memset(self.buf, x);
            self.ready = true;
        }
        self.buf[self.index] = x;
        const i: usize = @intFromFloat(frames);
        const a = if (self.index >= i) self.index - i else self.index + self.buf.len - i;
        const b = if (a == 0) self.buf.len - 1 else a - 1;
        self.index += 1;
        if (self.index == self.buf.len) self.index = 0;
        return self.buf[a] + mul(self.buf[b] - self.buf[a], frames - float(i));
    }
};

pub const State = struct {
    n: Noise,
    rate: f64,
    level: f64,
    spectrum: ?*Spectrum,
    lfsr: Lfsr = .{},
    comb: Delay,
    delay: Delay,
    phase: f64 = 0,
    gains: Pair = zero,

    pub fn init(allocator: Allocator, n: *const Noise, rate: f64, seed: u64) !State {
        return initBands(allocator, n, rate, seed, &.{});
    }

    pub fn initBands(allocator: Allocator, n: *const Noise, rate: f64, seed: u64, bands: []const Band) !State {
        if (n.mode == independent) {
            if (n.lfsr != 0 or n.hi != float(bands.len) or !validBands(bands, rate)) return error.InvalidSpectrum;
        } else if (bands.len != 0) return error.InvalidSpectrum;
        const fft = if (n.lfsr == 0) try allocator.create(Spectrum) else null;
        errdefer if (fft) |s| allocator.destroy(s);
        const comb = try allocator.alloc(Pair, if (n.comb == 1) @as(usize, @intFromFloat(rate * 0.03)) + 2 else 0);
        errdefer allocator.free(comb);
        const delay = try allocator.alloc(Pair, if (n.mode == static) @as(usize, @intFromFloat(rate * 0.001)) + 2 else 0);
        errdefer allocator.free(delay);
        var state: State = .{ .n = n.*, .rate = rate, .level = n.gain, .spectrum = fft, .comb = .{ .buf = comb }, .delay = .{ .buf = delay } };
        if (fft) |s| {
            s.mixes = try allocator.alloc(BandMix, bands.len);
            errdefer allocator.free(s.mixes);
            for (s.mixes, bands) |*entry, band| {
                entry.* = .{
                    .begin = @intFromFloat(@ceil(band.lo * size / rate)),
                    .end = @intFromFloat(@ceil(band.hi * size / rate)),
                    .common = @sqrt((1 + @abs(band.rho)) / 2),
                    .separate = @sqrt((1 - @abs(band.rho)) / 2),
                    .polarity = if (band.rho < 0) -1 else 1,
                };
            }
            if (n.mode == independent) {
                const ratio = @exp2(n.pan_amplitude * (std.math.log2e * std.math.ln10 / 20.0));
                state.gains = mul(.{ ratio, 1 }, 1 / @sqrt(1 + square(ratio)));
            }
            try s.prepare(n.*, rate, seed);
            const power = state.expectedPower(s);
            if (!(power > 1e-250) or !std.math.isFinite(power)) return error.InvalidSpectrum;
            state.level /= @sqrt(power);
            // Prime the falling half before the first audible frame.
            s.generate(n.mode >= crossfade);
            s.at = hop;
        } else {
            // Probe at most one LFSR period. Distribute modulation samples
            // over the authored duration to capture slow surf and pan cycles.
            var probe = state;
            const count: usize = @intFromFloat(@min(n.length, 65535));
            var power: f64 = 0;
            for (0..count) |i| {
                // Interleave 16 sweeps so a loud passage of the fixed
                // noise sequence never dominates the modulation estimate.
                const t = if (n.length <= float(count)) float(i) else @mod(float(i) * 16, float(count)) * n.length / float(count);
                const x = probe.sample(t / rate);
                power += square(x[0]) + square(x[1]);
            }
            if (power > 0) state.level *= @sqrt(float(count) / power);
        }
        return state;
    }

    pub fn deinit(self: *State, allocator: Allocator) void {
        allocator.free(self.delay.buf);
        allocator.free(self.comb.buf);
        if (self.spectrum) |s| {
            allocator.free(s.mixes);
            allocator.destroy(s);
        }
    }

    fn envelope(self: *const State, t: f64) f64 {
        const n = self.n;
        if (n.surf_hz == 0) return 1;
        return 1 - n.surf_depth * 0.5 * (1 + @sin(tau * n.surf_hz * t + n.surf_phase));
    }

    fn sweep(self: *const State, t: f64) f64 {
        return self.rate * (0.020 + 0.010 * @sin(tau * self.n.comb_hz * t));
    }

    // Estimate summed channel power once over the authored interval rather
    // than normalizing each hop, which would cancel slow amplitude changes.
    fn expectedPower(self: *const State, s: *const Spectrum) f64 {
        const n = self.n;
        const r1 = s.bins[1][0];
        const delay_frames = @abs(n.delay_us) * 1e-6 * self.rate;
        const frac = delay_frames - @floor(delay_frames);
        const stereo = if (n.mode == static) 2 - 2 * frac * (1 - frac) * (1 - r1) else 1;
        const count = 4096;
        var sum: f64 = 0;
        for (0..count) |j| {
            const t = (float(j) + 0.5) * n.length / (count * self.rate);
            var p = square(self.envelope(t));
            if (n.mode == pan) p *= square(0.85 - 0.15 * @sin(tau * 0.017 * t));
            if (n.comb == 1) {
                const frames = self.sweep(t);
                const k: usize = @intFromFloat(frames);
                const f = frames - float(k);
                const r = (1 - f) * s.bins[k][0] + f * s.bins[k + 1][0];
                p *= 0.5 * (1 + r - f * (1 - f) * (1 - r1));
            }
            sum += p;
        }
        return stereo * sum / count;
    }

    fn sample(self: *State, t: f64) Pair {
        const n = self.n;
        var x = if (self.spectrum) |s| s.next(n.mode >= crossfade) else self.lfsr.next();
        if (n.comb == 1) x = mul(x + self.comb.push(x, self.sweep(t)), 0.5);
        x = mul(x, self.envelope(t));
        if (n.mode == independent) return x * self.gains;
        if (n.mode == static) {
            const d = self.delay.push(x, @abs(n.delay_us) * 1e-6 * self.rate)[0];
            return if (n.delay_us < 0) .{ d, x[0] } else .{ x[0], d };
        }
        if (n.mode == pan) {
            self.phase += tau * n.pan_hz * (1 + 0.5 * @sin(tau * 0.011 * t)) / self.rate;
            const theta = pi / 4.0 * (1 + @sin(self.phase));
            return mul(.{ @cos(theta), @sin(theta) }, x[0] * (0.85 - 0.15 * @sin(tau * 0.017 * t)));
        }
        const ild = n.pan_amplitude * @sin(tau * t / n.pan_period + n.pan_phase);
        const ratio = @exp2(ild * (std.math.log2e * std.math.ln10 / 20.0));
        const right = n.shared * x[0] + @sqrt(1 - square(n.shared)) * x[1];
        return mul(.{ x[0] * ratio, right }, 1 / @sqrt(1 + square(ratio)));
    }

    pub fn mix(self: *State, start: u64, out: [][2]f64) void {
        const n = self.n;
        const begin: u64 = @intFromFloat(n.start);
        const end = begin + @as(u64, @intFromFloat(n.length));
        if (start >= end or start + out.len <= begin) return;
        const first: usize = @intCast(begin -| start);
        const last: usize = @intCast(@min(out.len, end - start));
        self.mixSpan(start -| begin, out[first..last], false);
    }

    /// Keep the random source, FFT overlap, delays and modulation running
    /// on the same clock through any number of hold extensions.
    pub fn mixBed(self: *State, start: u64, out: [][2]f64) void {
        self.mixSpan(start, out, true);
    }

    fn mixSpan(self: *State, local: u64, out: [][2]f64, comptime bed: bool) void {
        const n = self.n;
        for (out, 0..) |*frame, i| {
            const j = float(local + i);
            var gain = self.level;
            if (!bed) {
                if (j < n.fade_in) gain *= @sin(pi / 2.0 * j / n.fade_in);
                if (j >= n.length - n.fade_out) gain *= @sin(pi / 2.0 * (n.length - j) / n.fade_out);
            }
            const x = self.sample(j / self.rate);
            frame[0] += gain * x[0];
            frame[1] += gain * x[1];
        }
    }
};

test "bounded noise state allocation" {
    const allocator = std.testing.allocator;
    var n = std.mem.zeroes(Noise);
    n.length = 48000;
    n.slope = -10;
    n.pan_period = 1;
    n.gain = 1;
    n.comb = 1;
    try std.testing.expect(valid(&n, 48000, 48000));
    var state = try State.init(allocator, &n, 48000, 123);
    defer state.deinit(allocator);
    var out = std.mem.zeroes([128][2]f64);
    state.mix(0, &out);
    try std.testing.expect(out[0][0] != 0);
}

test "independent noise rejects invalid bands, counts and fixed-seed LFSR" {
    const expect = std.testing.expect;
    const band = Band{ .lo = 20, .hi = 80, .rho = -1 };
    try expect(validBands(&.{ band, .{ .lo = 80, .hi = 200, .rho = 1 } }, 48000));
    try expect(!validBands(&.{ band, band }, 48000));
    try expect(!validBands(&.{band}, 100));
    try expect(!validBands(&.{.{ .lo = 50, .hi = 60, .rho = std.math.nan(f64) }}, 48000));
    try expect(!validBands(&.{.{ .lo = 50, .hi = 60, .rho = -1.01 }}, 48000));
    var n = std.mem.zeroes(Noise);
    n.length = 48000;
    n.slope = -10;
    n.pan_period = 1;
    n.mode = independent;
    n.hi = 1;
    try expect(valid(&n, 48000, 48000));
    try std.testing.expectError(error.InvalidSpectrum, State.init(std.testing.allocator, &n, 48000, 0));
    n.hi = 1.5;
    try expect(!valid(&n, 48000, 48000));
    n.hi = 0;
    n.lfsr = 1;
    try expect(!valid(&n, 48000, 48000));
}

test "full sharing polarity is localized and continuous across hops" {
    var n = std.mem.zeroes(Noise);
    n.length = hop;
    n.gain = 1;
    n.slope = -10;
    n.pan_period = 1;
    n.mode = independent;
    n.hi = 2;
    const bands = [_]Band{
        .{ .lo = 20, .hi = 150, .rho = 1 },
        .{ .lo = 150, .hi = 4000, .rho = -1 },
    };
    var bed = try State.initBands(std.testing.allocator, &n, 8000, 71, &bands);
    defer bed.deinit(std.testing.allocator);
    const s = bed.spectrum.?;
    try std.testing.expectEqual(s.mixes[0].end, s.mixes[1].begin);
    try std.testing.expectEqual(hop, s.mixes[1].end);
    // The entire low band cancels on subtraction. Only the high band
    // survives, so its relative step energy should be much larger.
    var previous = zero;
    var power = zero;
    var steps = zero;
    for (0..hop * 2 + 1) |i| {
        const x = bed.sample(float(i) / 8000);
        const y = Pair{ x[0] + x[1], x[0] - x[1] };
        power += y * y;
        const delta = y - previous;
        steps += delta * delta;
        previous = y;
    }
    try std.testing.expect(power[0] > 0 and power[1] > 0);
    try std.testing.expect(steps[0] / power[0] < 0.02);
    try std.testing.expect(steps[1] / power[1] > 0.2);
}

test "bed noise carries FFT overlap and delay through the glide boundary" {
    const allocator = std.testing.allocator;
    var n = std.mem.zeroes(Noise);
    n.length = hop - 7;
    n.slope = -10;
    n.pan_period = 1;
    n.pan_hz = 0.1;
    n.gain = 1;
    n.comb = 1;
    n.comb_hz = 0.125;
    var bed = try State.init(allocator, &n, 48000, 123);
    defer bed.deinit(allocator);
    var program = try State.init(allocator, &n, 48000, 123);
    defer program.deinit(allocator);

    const length = hop * 2 + 97;
    const actual = try allocator.alloc([2]f64, length);
    defer allocator.free(actual);
    const expected = try allocator.alloc([2]f64, length);
    defer allocator.free(expected);
    @memset(actual, .{ 0, 0 });
    @memset(expected, .{ 0, 0 });
    // Preserve the same normalization while extending the finite layer.
    program.n.length = length;
    program.mix(0, expected);
    bed.mixBed(0, actual[0 .. hop - 8]);
    bed.mixBed(hop - 8, actual[hop - 8 .. hop + 9]);
    bed.mixBed(hop + 9, actual[hop + 9 ..]);
    try std.testing.expectEqualSlices([2]f64, expected, actual);
    try std.testing.expect(actual[length - 1][0] != 0);
}
