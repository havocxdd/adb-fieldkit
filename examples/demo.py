"""Offline example using synthetic ADB responses. No device or ADB needed."""
from adb_fieldkit.diagnostics import Device, Result, collect
from adb_fieldkit.cli import render

class DemoADB:
    def query(self, serial, args):
        properties = {
            "ro.product.manufacturer": "Example",
            "ro.product.model": "Demo Phone",
            "ro.build.version.release": "15",
            "ro.build.version.sdk": "35",
            "ro.build.version.security_patch": "2025-01-01",
        }
        if args[0] == "getprop":
            return Result(properties.get(args[1]))
        if args[0] == "dumpsys":
            return Result("USB powered: true\nlevel: 72\nscale: 100\ntemperature: 291")
        if args[0] == "df":
            return Result("/dev/block/demo 67108864 31457280 35651584 47% /data")
        return Result(None, "Unknown demo command")

print("SIMULATED DEVICE — no hardware involved")
print(render(collect(DemoADB(), Device("demo-only", "device"))))
