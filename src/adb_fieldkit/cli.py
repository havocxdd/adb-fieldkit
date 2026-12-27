"""Command-line entry point."""
import argparse
import json
import math
import sys
from .diagnostics import ADB, ADBError, collect, select_device

def positive_timeout(value):
    try:
        seconds = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("timeout must be a positive number") from exc
    if not math.isfinite(seconds) or seconds <= 0:
        raise argparse.ArgumentTypeError("timeout must be a positive finite number")
    return seconds

def render(report):
    lines = ["Android diagnostics", "-------------------"]
    for key, value in report["device"].items():
        lines.append(f"{key.replace('_', ' ').title()}: {value if value is not None else 'Unavailable'}")
    for section in ("battery", "storage"):
        lines.append(f"\n{section.title()}")
        contents = report[section]
        if contents is None:
            lines.append("  Unavailable")
        else:
            for key, value in contents.items():
                lines.append(f"  {key.replace('_', ' ')}: {value if value is not None else 'Unavailable'}")
    if report["warnings"]:
        lines.append("\nWarnings")
        lines.extend("  - " + warning for warning in report["warnings"])
    return "\n".join(lines)

def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only Android diagnostics via ADB.")
    parser.add_argument("--adb", default="adb", help="Path to the Android Debug Bridge executable.")
    parser.add_argument("--timeout", type=positive_timeout, default=5, help="Per-command timeout in seconds.")
    parser.add_argument("--serial", help="Select a device identifier from adb devices; not included in output.")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable JSON report.")
    parser.add_argument("--version", action="version", version="adb-fieldkit 0.1.0")
    args = parser.parse_args(argv)
    try:
        adb = ADB(args.adb, args.timeout)
        device = select_device(adb.devices(), args.serial)
        report = collect(adb, device)
    except ADBError as exc:
        print(f"adb-fieldkit: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else render(report))
    return 0
