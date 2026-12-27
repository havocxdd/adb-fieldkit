# ADB Fieldkit

Generate portable, read-only Android ADB diagnostic reports for device testers: battery, storage, Android version and security patch.

**Status:** alpha · MIT license · self-contained CLI

[Quick demo](docs/demo.md) · [Report an issue](https://github.com/havocxdd/adb-fieldkit/issues) · [Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

![Terminal demonstration; text version available in docs/demo.md](docs/demo.svg)

## Install directly from GitHub

With Git and Python installed, try the latest source without cloning manually:

```bash
python -m pip install "git+https://github.com/havocxdd/adb-fieldkit.git"
adb-fieldkit --help
```

Prefer isolated CLI tools? If you already use pipx, run `pipx install "git+https://github.com/havocxdd/adb-fieldkit.git"`.

The project is not being advertised as a published PyPI package. For the included example files, clone the repository instead:

```bash
git clone https://github.com/havocxdd/adb-fieldkit.git
cd adb-fieldkit
python -m pip install .
```

## Who this is for

- Compare battery and storage metrics while testing an Android device.
- Generate a JSON report for a reproducible issue without deliberately sharing device serial numbers.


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

## Related tools

- [webhook-fixture-kit](https://github.com/havocxdd/webhook-fixture-kit)
- [local-markdown-search](https://github.com/havocxdd/local-markdown-search)

[Find a beginner-friendly contribution](https://github.com/havocxdd/adb-fieldkit/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) or share a real reproducible use case.
