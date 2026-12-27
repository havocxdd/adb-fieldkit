# ADB Fieldkit

A small, dependency-free command-line tool that produces a shareable Android device health report from Android Debug Bridge (ADB). Designed for device testers, open-source mobile developers and anyone diagnosing a USB-connected Android device.

**Status:** initial alpha release candidate. Please review before relying on the output; device compatibility testing is a work in progress.

## What it does

- Discovers authorized ADB devices and supports selecting one device.
- Reads manufacturer, model, Android version, SDK and security patch date.
- Reports battery charge, temperature, charging status and available /data storage when provided by the device.
- Emits human-readable text or versioned JSON.
- Continues with partial results and clear warnings if a query fails.

It does not require root. It does not install apps, change settings, read messages, collect app lists, read account data, upload telemetry or intentionally include ADB serial numbers. Diagnostic fields may nevertheless contain unexpected device-specific values; review reports before sharing them.

## Installation

Requirements: Python 3.9+, Android SDK Platform-Tools (ADB), a connected device with USB debugging enabled and the computer authorized by that device.

Get platform-tools from the [official Android developer site](https://developer.android.com/tools/releases/platform-tools).

After cloning or extracting this repository:

```bash
python -m pip install .
adb devices
adb-fieldkit
```

Without installing the Python package, on Linux/macOS:

```bash
PYTHONPATH=src python -m adb_fieldkit
```

On PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m adb_fieldkit
```

## Examples

```bash
adb-fieldkit --json
adb-fieldkit --serial YOUR_DEVICE_SERIAL --json
adb-fieldkit --adb /path/to/adb --timeout 10
adb-fieldkit --json > report.json
```

Example JSON below uses fictional demonstration values, not an actual device report.

```json
{
  "schema_version": 1,
  "device": {
    "manufacturer": "Example",
    "model": "Example Phone",
    "android_release": "15",
    "sdk": "35",
    "security_patch": "2025-01-01"
  },
  "battery": {
    "percent": 72.0,
    "temperature_c": 29.1,
    "charging": false
  },
  "storage": {
    "total_mib": 65536.0,
    "used_mib": 30720.0,
    "available_mib": 34816.0
  },
  "warnings": []
}
```

The reported capacity is the device's /data filesystem, not advertised phone storage. Temperature is the battery temperature reported by Android, not ambient temperature. Unsupported fields are null in JSON.

## Troubleshooting

- **ADB not found:** install platform-tools and add them to PATH or use `--adb`.
- **Device not ready:** run `adb devices` and approve the debugging prompt on your own device.
- **Multiple devices:** use `--serial` to choose the intended device.
- **Missing metrics:** Android versions and manufacturer customizations may differ. Review the warnings and file a sanitized issue if appropriate.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

The unit tests use synthetic responses and mocks. Contributions that improve parsing or portability are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).

No claims of download counts, community adoption or external contributions are made. Project usage and compatibility should be measured from actual releases and contributions.

## License

MIT. See [LICENSE](LICENSE).
