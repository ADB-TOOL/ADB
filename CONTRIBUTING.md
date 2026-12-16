# Contributing

Thank you for helping improve Universal Android ADB.

## Development setup

Requirements:

- Python 3.11 or newer.
- Android SDK Platform Tools for physical-device checks.
- An MCP-compatible client for local integration checks.

Create and activate a virtual environment, then install the project with test dependencies:

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

## Run automated tests

```bash
python -m pytest -q
```

Tests use mocked ADB process responses and must not require a connected phone. GitHub Actions runs the suite on Python 3.11, 3.12 and 3.13.

## Contribution requirements

- Keep diagnostics read-only and use fixed, reviewed ADB command shapes.
- Do not add arbitrary shell execution, flashing, rooting, bootloader unlocking, device deletion or other device-modifying features.
- Validate device selection, process failures, timeouts and output bounds.
- Do not log or commit device serials, IMEI values, credentials, pairing codes or personal diagnostic data.
- Keep secrets out of source code, examples and client-side configuration.
- Update the README and architecture documentation when behavior or project status changes.
- Add or update automated tests for every behavior change.
- Do not describe the hosted health endpoint as a working remote ADB bridge.

## Physical-device checks

When a change needs a real Android device, document the tested operating system, Python version, Android version and ADB version. Redact device identifiers and personal data from logs before sharing them.
