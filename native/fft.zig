const Pair = @Vector(2, f64);

// Radix-2 unscaled inverse, with input written in bit-reversed order.
pub fn inverse(bins: []Pair, roots: []const Pair) void {
    var half: usize = 1;
    while (half < bins.len) : (half *= 2) {
        var base: usize = 0;
        while (base < bins.len) : (base += 2 * half) {
            for (0..half) |k| {
                const a = bins[base + k];
                const b = bins[base + k + half];
                const root = roots[k * (roots.len / half)];
                const c: Pair = .{ b[0] * root[0] - b[1] * root[1], b[1] * root[0] + b[0] * root[1] };
                bins[base + k] = a + c;
                bins[base + k + half] = a - c;
            }
        }
    }
}

// SplitMix64 drives a uniform lookup on both halves of the unit circle.
pub fn phase(seed: *u64, roots: []const Pair) Pair {
    seed.* +%= 0x9e3779b97f4a7c15;
    var z = seed.*;
    z = (z ^ (z >> 30)) *% 0xbf58476d1ce4e5b9;
    z = (z ^ (z >> 27)) *% 0x94d049bb133111eb;
    z ^= z >> 31;
    const p = roots[z & (roots.len - 1)];
    return if ((z & roots.len) != 0) -p else p;
}

