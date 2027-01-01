//! Audio policy for a scalar feature selected by the host. The analysis
//! library supplies the feature, quality and calibration independently.
const std = @import("std");

export fn ff_feature_gain(value: f64, full_scale: f64, max_attenuation: f64) f64 {
    if (!std.math.isFinite(value) or !std.math.isFinite(full_scale) or
        !std.math.isFinite(max_attenuation) or full_scale <= 0 or
        max_attenuation < 0 or max_attenuation > 1) return 1;
    if (value <= 0) return 1;
    // Saturate before division to handle very small positive scales.
    if (value >= full_scale) return 1 - max_attenuation;
    return 1 - max_attenuation * (value / full_scale);
}

test "map amplitude, power and positive baseline deviations with a fixed floor" {
    const expect = std.testing.expectEqual;
    try expect(0.96875, ff_feature_gain(32, 256, 0.25));
    try expect(0.875, ff_feature_gain(8192, 16384, 0.25));
    try expect(1.0, ff_feature_gain(-1.5, 2, 0.5));
    try expect(1.0, ff_feature_gain(0, 2, 0.5));
    try expect(0.5, ff_feature_gain(2, 2, 0.5));
    try expect(0.5, ff_feature_gain(3, 2, 0.5));
    try expect(1.0, ff_feature_gain(1, 1, 0));
    try expect(0.0, ff_feature_gain(std.math.floatMax(f64), std.math.floatMin(f64), 1));
}

test "invalid feature parameters fail to unity" {
    const expect = std.testing.expectEqual;
    for ([_]f64{ -std.math.inf(f64), std.math.inf(f64), std.math.nan(f64) }) |bad| {
        try expect(1.0, ff_feature_gain(bad, 1, 0.25));
        try expect(1.0, ff_feature_gain(1, bad, 0.25));
        try expect(1.0, ff_feature_gain(1, 1, bad));
    }
    for ([_]f64{ 0, -1 }) |bad| try expect(1.0, ff_feature_gain(1, bad, 0.25));
    for ([_]f64{ -0.5, 1.5 }) |bad| try expect(1.0, ff_feature_gain(1, 1, bad));
}
