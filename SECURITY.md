# Security

ADB Fieldkit intentionally runs fixed, read-only ADB shell queries against a device selected by the user. ADB may start its local server when invoked.

Do not run ADB commands against devices without the owner's authorization. Only enable USB debugging on trusted computers, and revoke authorization when finished.

Review diagnostic reports before posting them publicly. Do not publish secrets or unique device identifiers.

For a vulnerability, use the repository's private security advisory reporting feature if available, or open a minimal public issue requesting a private contact channel without including exploit details or sensitive data.
