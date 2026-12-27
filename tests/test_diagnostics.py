import unittest
from unittest.mock import patch
import subprocess
from adb_fieldkit.diagnostics import ADB, ADBError, Device, Result, collect, parse_battery, parse_data_storage, parse_devices, select_device
from adb_fieldkit.cli import render

class DiagnosticsTests(unittest.TestCase):
    def test_devices(self):
        self.assertEqual(parse_devices("List of devices attached\nabc\tdevice\nxyz\tunauthorized\n"), [Device("abc", "device"), Device("xyz", "unauthorized")])

    def test_select_one(self):
        self.assertEqual(select_device([Device("abc", "device"), Device("xyz", "offline")]).serial, "abc")

    def test_select_multiple(self):
        devices = [Device("a", "device"), Device("b", "device")]
        with self.assertRaises(ADBError):
            select_device(devices)
        self.assertEqual(select_device(devices, "b").serial, "b")

    def test_select_unauthorized(self):
        with self.assertRaises(ADBError):
            select_device([Device("a", "unauthorized")], "a")

    def test_battery(self):
        self.assertEqual(parse_battery(" USB powered: true\n level: 75\n scale: 100\n temperature: 310"), {"percent": 75.0, "temperature_c": 31.0, "charging": True})

    def test_battery_unknown(self):
        self.assertEqual(parse_battery("level: bad\nscale: 0"), {"percent": None, "temperature_c": None, "charging": None})

    def test_battery_power_sources(self):
        wired = "AC powered: false\nUSB powered: false\n"
        for wireless, expected in (("true", True), ("false", False)):
            with self.subTest(wireless=wireless):
                battery = parse_battery(wired + "Wireless powered: " + wireless)
                self.assertIs(battery["charging"], expected)
                self.assertIsNone(battery["percent"])

    def test_battery_incomplete_readings(self):
        self.assertEqual(parse_battery("level: 57\ntemperature: 238"), {
            "percent": None, "temperature_c": 23.8, "charging": None,
        })
        for invalid in ("", "unknown", "29C"):
            with self.subTest(temperature=invalid):
                battery = parse_battery("level: 1\nscale: 4\ntemperature: " + invalid)
                self.assertIsNone(battery["temperature_c"])
                self.assertEqual(battery["percent"], 25.0)

    def test_storage(self):
        self.assertEqual(parse_data_storage("/dev/block/data 2048 1024 1024 50% /data"), {"total_mib": 2.0, "used_mib": 1.0, "available_mib": 1.0})
        self.assertIsNone(parse_data_storage("malformed"))

    @patch("adb_fieldkit.diagnostics.subprocess.run")
    def test_missing_adb(self, mocked):
        mocked.side_effect = FileNotFoundError()
        with self.assertRaisesRegex(ADBError, "not found"):
            ADB().devices()

    @patch("adb_fieldkit.diagnostics.subprocess.run")
    def test_adb_timeout(self, mocked):
        mocked.side_effect = subprocess.TimeoutExpired("adb", 5)
        with self.assertRaisesRegex(ADBError, "timed out"):
            ADB().devices()

    @patch("adb_fieldkit.diagnostics.subprocess.run")
    def test_adb_does_not_include_raw_stderr(self, mocked):
        mocked.return_value = subprocess.CompletedProcess([], 1, "", "serial-secret")
        with self.assertRaises(ADBError) as caught:
            ADB().devices()
        self.assertNotIn("serial-secret", str(caught.exception))

    def test_partial_report(self):
        class FakeADB:
            def query(self, serial, args):
                if args[0] == "getprop":
                    return Result("example")
                if args[0] == "df":
                    return Result(None, "failed")
                return Result("level: 50\nscale: 100")
        report = collect(FakeADB(), Device("secret-serial", "device"))
        self.assertEqual(report["battery"]["percent"], 50)
        self.assertIsNone(report["storage"])
        self.assertEqual(report["warnings"], ["storage: failed"])
        self.assertNotIn("secret-serial", repr(report))
        self.assertIn("Warnings", render(report))

if __name__ == "__main__":
    unittest.main()
