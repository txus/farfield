//! Bed-only stereo attenuation on the generated-frame clock.
//! Controls and reads share one serialized synthesis worker.
const std = @import("std");

pub const Status = enum(c_int) {
    ok = 0,
    inactive,
    past,
    invalid_gain,
    zero_length,
    overflow,
    full,
    after_end,
};

const Event = struct {
    frame: u64,
    target: f64,
    duration: u64,
};

const Ramp = struct {
    start: u64 = 0,
    end: u64 = 0,
    from: f64 = 1,
    target: f64 = 1,

    fn value(self: Ramp, frame: u64) f64 {
        if (frame >= self.end) return self.target;
        const elapsed: f64 = @floatFromInt(frame - self.start);
        const length: f64 = @floatFromInt(self.end - self.start);
        return self.from + (self.target - self.from) * (elapsed / length);
    }
};

pub const capacity = 64;
pub const Scheduler = struct {
    // Descending by frame, so consuming the next event is O(1).
    events: [capacity]Event = undefined,
    len: usize = 0,
    active: Ramp = .{},

    pub fn schedule(self: *Scheduler, cursor: u64, deadline: u64, frame: u64, target: f64, duration: u64) Status {
        if (frame < cursor) return .past;
        if (!(target >= 0 and target <= 1)) return .invalid_gain;
        if (duration == 0) return .zero_length;
        if (duration > std.math.maxInt(u64) - frame) return .overflow;
        if (deadline != 0 and frame >= deadline) return .after_end;
        const event = Event{ .frame = frame, .target = target, .duration = duration };
        var i: usize = 0;
        while (i < self.len and self.events[i].frame > frame) : (i += 1) {}
        if (i < self.len and self.events[i].frame == frame) {
            self.events[i] = event;
            return .ok;
        }
        if (self.len == capacity) return .full;
        var j = self.len;
        while (j > i) : (j -= 1) self.events[j] = self.events[j - 1];
        self.events[i] = event;
        self.len += 1;
        return .ok;
    }

    pub fn cancel(self: *Scheduler, cursor: u64) void {
        self.len = 0;
        self.active = .{ .target = self.active.value(cursor) };
    }

    pub fn apply(self: *Scheduler, cursor: u64, frames: [][2]f64) void {
        if (self.len == 0 and cursor >= self.active.end and self.active.target == 1) return;
        for (frames, 0..) |*sample, i| {
            const frame = cursor + i;
            const value = self.active.value(frame);
            if (self.len > 0 and self.events[self.len - 1].frame == frame) {
                self.len -= 1;
                const event = self.events[self.len];
                // At the interruption frame both ramps share the same value.
                self.active = .{ .start = frame, .end = frame + event.duration, .from = value, .target = event.target };
            }
            sample[0] *= value;
            sample[1] *= value;
        }
    }
};

test "out-of-order commands, same-frame replacement and mid-ramp interruption" {
    var s = Scheduler{};
    try std.testing.expectEqual(Status.ok, s.schedule(0, 0, 4, 0, 2));
    try std.testing.expectEqual(Status.ok, s.schedule(0, 0, 2, 0, 4));
    try std.testing.expectEqual(Status.ok, s.schedule(0, 0, 4, 1, 2));
    var samples: [8][2]f64 = @splat(.{ 1, -0.5 });
    s.apply(0, &samples);
    const expected = [_]f64{ 1, 1, 1, 0.75, 0.5, 0.75, 1, 1 };
    for (samples, expected) |pair, value| try std.testing.expectEqual([2]f64{ value, -0.5 * value }, pair);
}

test "validation, queue pressure and cancellation" {
    var s = Scheduler{};
    try std.testing.expectEqual(Status.past, s.schedule(1, 0, 0, 0, 1));
    try std.testing.expectEqual(Status.after_end, s.schedule(1, 5, 5, 0, 1));
    try std.testing.expectEqual(Status.zero_length, s.schedule(0, 0, 0, 0, 0));
    try std.testing.expectEqual(Status.overflow, s.schedule(0, 0, std.math.maxInt(u64), 0, 1));
    for ([_]f64{ -0.1, 1.1, std.math.nan(f64), std.math.inf(f64) }) |value| {
        try std.testing.expectEqual(Status.invalid_gain, s.schedule(0, 0, 0, value, 1));
    }
    for (0..capacity) |i| try std.testing.expectEqual(Status.ok, s.schedule(0, 0, i * 8, 1, 1));
    try std.testing.expectEqual(Status.full, s.schedule(0, 0, 1, 1, 1));
    try std.testing.expectEqual(Status.ok, s.schedule(0, 0, 0, 0, 8));
    var samples: [16][2]f64 = @splat(.{ 1, 1 });
    s.apply(0, samples[0..2]);
    s.cancel(2);
    s.apply(2, samples[2..]);
    for (samples[2..]) |pair| try std.testing.expectEqual([2]f64{ 0.75, 0.75 }, pair);
}
