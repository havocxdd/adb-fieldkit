# Contributing

Thank you for helping improve ADB Fieldkit.

1. Open an issue explaining the problem or proposed improvement.
2. Fork the repository and create a focused branch.
3. Add a regression test using synthetic or carefully sanitized ADB output.
4. Run `python -m unittest discover -s tests -v` after installing the package.
5. Open a pull request describing the change, tests and any limitations.

Please do not submit device serial numbers, IMEIs, private logs, account data or any other sensitive information. Obtain consent before testing devices you do not own.

We favor read-only diagnostics, a dependency-free runtime, explicit errors, deterministic parsers and small, reviewable changes. Do not add device modification, root bypass, telemetry or hidden collection features.

By contributing, you agree to license your changes under MIT.
