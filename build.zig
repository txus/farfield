const std = @import("std");

pub fn build(b: *std.Build) void {
    const module = b.createModule(.{
        .root_source_file = b.path("native/engine.zig"),
        .pic = true, // Static hosts may link the engine into a PIE or shared library.
        .target = b.standardTargetOptions(.{}),
        .optimize = b.standardOptimizeOption(.{}),
    });
    const lib = b.addLibrary(.{
        .name = "farfield",
        .root_module = module,
        .linkage = if (b.option(bool, "static", "Build an embeddable archive") orelse false) .static else .dynamic,
    });
    b.installArtifact(lib);
    b.installFile("native/farfield.h", "include/farfield.h");
    const tests = b.addRunArtifact(b.addTest(.{ .root_module = module }));
    b.step("test", "Run native tests").dependOn(&tests.step);
}
