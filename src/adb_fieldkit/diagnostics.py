"""ADB execution, parsing and report generation."""
from dataclasses import dataclass
from typing import Optional, Sequence
import subprocess

class ADBError(RuntimeError):
    """ADB is unavailable or did not complete successfully."""

@dataclass(frozen=True)
class Device:
    serial: str
    state: str

@dataclass(frozen=True)
class Result:
    value: Optional[str]
    error: Optional[str] = None

class ADB:
    def __init__(self, executable: str = "adb", timeout: float = 5):
        self.executable = executable
        self.timeout = timeout

    def run(self, args: Sequence[str]) -> str:
        try:
            completed = subprocess.run(
                [self.executable, *args], check=False, capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=self.timeout,
            )
        except FileNotFoundError as exc:
            raise ADBError("ADB executable not found. Install Android platform-tools.") from exc
        except subprocess.TimeoutExpired as exc:
            raise ADBError("ADB command timed out.") from exc
        except OSError as exc:
            raise ADBError("Could not start ADB.") from exc
        if completed.returncode:
            # ADB stderr can contain serials; avoid exposing it in reports.
            raise ADBError(f"ADB returned exit code {completed.returncode}.")
        return completed.stdout.strip()

    def devices(self):
        return parse_devices(self.run(["devices"]))

    def query(self, serial: str, args: Sequence[str]) -> Result:
        try:
            return Result(self.run(["-s", serial, "shell", *args]))
        except ADBError as exc:
            return Result(None, str(exc))

def parse_devices(text: str):
    devices = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("List of devices", "*")):
            continue
        parts = line.split()
        if len(parts) >= 2:
            devices.append(Device(parts[0], parts[1]))
    return devices

def select_device(devices, serial=None):
    if serial:
        matches = [d for d in devices if d.serial == serial]
        if not matches:
            raise ADBError("Requested device not found; run 'adb devices' locally.")
        device = matches[0]
    else:
        ready = [d for d in devices if d.state == "device"]
        if len(ready) != 1:
            raise ADBError("Connect and authorize exactly one device, or pass --serial.")
        device = ready[0]
    if device.state != "device":
        raise ADBError(f"Device is not ready (state: {device.state}).")
    return device

def parse_battery(text):
    fields = {}
    for line in text.splitlines():
        if ":" in line:
            key, value = (part.strip() for part in line.split(":", 1))
            fields[key] = value
    def number(key):
        try:
            return int(fields[key])
        except (KeyError, ValueError):
            return None
    level, scale, temperature = number("level"), number("scale"), number("temperature")
    percent = round(100 * level / scale, 1) if level is not None and scale and scale > 0 else None
    return {
        "percent": percent if percent is not None and 0 <= percent <= 100 else None,
        "temperature_c": temperature / 10 if temperature is not None else None,
        "charging": any(fields.get(key) == "true" for key in ("AC powered", "USB powered", "Wireless powered"))
        if any(key in fields for key in ("AC powered", "USB powered", "Wireless powered")) else None,
    }

def parse_data_storage(text):
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 6 and parts[-1] == "/data":
            try:
                total, used, free = (int(x) for x in parts[-5:-2])
            except ValueError:
                return None
            if total < 0 or used < 0 or free < 0:
                return None
            return {"total_mib": round(total / 1024, 1),
                    "used_mib": round(used / 1024, 1),
                    "available_mib": round(free / 1024, 1)}
    return None

def collect(adb, device):
    report = {"schema_version": 1, "device": {}, "battery": None, "storage": None, "warnings": []}
    for name, prop in (
        ("manufacturer", "ro.product.manufacturer"),
        ("model", "ro.product.model"),
        ("android_release", "ro.build.version.release"),
        ("sdk", "ro.build.version.sdk"),
        ("security_patch", "ro.build.version.security_patch"),
    ):
        result = adb.query(device.serial, ["getprop", prop])
        report["device"][name] = result.value or None
        if result.error:
            report["warnings"].append(f"{name}: {result.error}")
    for key, command, parser in (
        ("battery", ["dumpsys", "battery"], parse_battery),
        ("storage", ["df", "-k", "/data"], parse_data_storage),
    ):
        result = adb.query(device.serial, command)
        if result.error:
            report["warnings"].append(f"{key}: {result.error}")
        else:
            report[key] = parser(result.value or "")
            if report[key] is None or all(v is None for v in report[key].values()):
                report["warnings"].append(f"{key}: no recognized values.")
    return report
