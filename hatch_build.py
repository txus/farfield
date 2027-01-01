"""Build the ctypes library for source checkouts and platform wheels."""

import platform
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class ZigBuildHook(BuildHookInterface):
    def initialize(self, version, build_data):
        zig = shutil.which("zig")
        if not zig:
            raise RuntimeError("Building Farfield from source requires Zig 0.17.1 on PATH")

        root = Path(self.root)
        command = [zig, "build", "-Doptimize=ReleaseFast"]
        if version == "editable":
            # Imports resolve to the checkout, where the loader uses zig-out.
            subprocess.run(command, cwd=root, check=True)
            return

        # A wheel can travel to CPUs older than the build machine. Keep its
        # artifacts separate from host-optimized editable or developer builds.
        prefix = root / ".zig-cache" / "wheel"
        command += ["-Dcpu=baseline", "--prefix", str(prefix)]
        tag = sysconfig.get_platform().replace("-", "_").replace(".", "_")
        if sys.platform == "darwin":
            # A universal Python can run under either architecture. This
            # wheel contains only the architecture of the running interpreter.
            arch = platform.machine()
            cpu = {"arm64": "aarch64", "x86_64": "x86_64"}[arch]
            command.append(f"-Dtarget={cpu}-macos.11.0")
            tag = f"macosx_11_0_{arch}"
            library = prefix / "lib/libfarfield.dylib"
        elif sys.platform == "win32":
            library = prefix / "bin/farfield.dll"
        else:
            library = prefix / "lib/libfarfield.so"

        subprocess.run(command, cwd=root, check=True)
        build_data["pure_python"] = False
        build_data["tag"] = f"py3-none-{tag}"
        build_data["force_include"][str(library)] = f"farfield/{library.name}"
