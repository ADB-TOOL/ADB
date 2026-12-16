# Universal Android ADB

A cross-platform, **read-only Android diagnostics MCP server** built on Android Debug Bridge (ADB) and the Model Context Protocol (MCP).

It lets an MCP-compatible client inspect Android device information through a local process. The phone stays connected to the computer running ADB; the current hosted endpoint does not provide remote access to that phone.

> **Project status:** Local diagnostics (Phase 1), ChatGPT desktop plugin packaging workflow and private Supabase schema foundation are present. The authenticated cloud bridge and hosted remote MCP service (Phase 2) are not implemented or production-ready.

## Features

- Windows, macOS and Linux support.
- Multiple-device discovery with explicit device selection.
- 11 read-only diagnostic tools.
- Fixed ADB command shapes; no arbitrary shell-command tool.
- No device modification, rooting, bootloader unlocking, flashing or file deletion features.
- Local-first operation: Phase 1 does not upload phone diagnostics to a cloud service.

## MCP tools

| Tool | Information returned |
|---|---|
| `list_devices` | ADB-visible devices and authorization state |
| `get_device_info` | Manufacturer, brand, model, Android release, SDK and security patch |
| `get_android_version` | Android release, SDK and codename |
| `get_build_info` | Selected build and product properties |
| `get_fingerprint_info` | Build fingerprint, security patch and verified-boot properties |
| `get_cpu_info` | CPU ABI, SoC properties and a bounded CPU information excerpt |
| `get_battery_info` | Android battery diagnostics |
| `get_storage_info` | Filesystem usage for `/data` and `/sdcard` |
| `get_memory_info` | Selected `/proc/meminfo` counters |
| `get_display_info` | Display resolution and density |
| `get_device_status` | ADB readiness and basic boot status |

Diagnostic results can contain device identifiers and system details. Review output before sharing it publicly.

## Requirements

- Python 3.11 or newer for source development.
- Android SDK Platform Tools, with `adb` available on `PATH`.
- USB debugging enabled on the Android device.
- The computer authorized by the device's USB-debugging prompt.
- An MCP-compatible client for MCP tool access.

The packaged desktop runtime bundles the Python MCP application and its Python dependencies. **Android SDK Platform Tools are not bundled** and must be installed separately. If ADB is not on `PATH`, set `ADB_PATH` to the full path of the ADB executable.

## Quick start

### Windows (PowerShell)

From the repository directory:

```powershell
.\scripts\setup-windows.ps1
adb devices -l
.\scripts\run-windows.ps1
```

If local script execution is restricted, create the environment and install dependencies manually:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m adb_mcp.server
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
adb devices -l
python -m adb_mcp.server
```

The server uses the MCP **stdio** transport for local client integration. Configure your MCP client to launch the Python interpreter in the project environment and run:

```text
python -m adb_mcp.server
```

After installing the project with `python -m pip install -e .`, the equivalent console command is:

```bash
universal-android-adb
```

Use an absolute interpreter path in the client configuration when possible, and set the working directory to the repository root if your client supports it.

## ChatGPT desktop plugin packages

The repository contains the portable plugin metadata and a GitHub Actions workflow that builds a separate ZIP package for each supported desktop target:

- Windows x64
- Linux x64
- macOS x64
- macOS ARM64

The package includes `plugin.json`, a platform-specific `mcp.json`, the Android diagnostics skill and a PyInstaller-built local MCP runtime. It does **not** include Android Platform Tools.

To build packages, open **Actions → Desktop plugin packages → Run workflow** in GitHub. The workflow is also triggered by a `plugin-v*` tag. Download the generated platform-specific workflow artifact from the completed run. These are development packages, not signed consumer installers. macOS signing/notarization and clean-machine installation checks remain release gates.

The source checkout's root `mcp.json` is for Python-based development. The packaging script generates the executable-based MCP configuration inside each OS-specific ZIP.

**Public ChatGPT directory publication is not yet approved or submitted.** OpenAI currently limits public desktop-only local-MCP submissions to approved partners; organization allowlisting must be confirmed before submission. Developer identity verification, final package validation, legal/support pages and review approval are also outstanding. See [the public release plan](docs/CHATGPT_PUBLIC_RELEASE.md).

## Connecting Android devices

1. Install Android SDK Platform Tools.
2. Enable Developer options and USB debugging on the phone.
3. Connect the phone with a data-capable USB cable.
4. Accept the computer authorization prompt on the phone.
5. Run `adb devices -l`.
6. Start the MCP server and call `list_devices`.

If exactly one authorized device is connected, diagnostic tools can select it automatically. If multiple authorized devices are connected, pass the exact `device_id` returned by `list_devices` to the diagnostic tool.

Do not post device serials, IMEI values, account details or unredacted diagnostic logs in public issues.

## Configuration

| Variable | Purpose |
|---|---|
| `ADB_PATH` | Optional absolute path to the ADB executable |

No Supabase service-role key, bridge token or other cloud secret is required for local Phase 1 use.

## Development and tests

Install the project and its test dependencies in an activated virtual environment:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
python -m pytest -q
```

The Python test workflow runs on Python 3.11, 3.12 and 3.13. Unit tests mock ADB process responses; they do not replace physical-device testing on Windows, macOS and Linux. The desktop packaging workflow is manually runnable and builds one platform package per runner.

## Troubleshooting

### `ADB executable not found`

Install Android SDK Platform Tools, add the folder containing `adb` to `PATH`, or set `ADB_PATH` to the full executable path. Restart the terminal after changing environment variables.

### Device is `unauthorized`

Unlock the phone, accept the USB-debugging authorization prompt, reconnect the cable and run `adb devices -l` again. Only an authorized `device` state can be used for diagnostics.

### Device is `offline` or missing

Try another data-capable cable and USB port, reconnect the device, and restart the ADB server with `adb kill-server` followed by `adb start-server`. Then check `adb devices -l`.

### More than one device is connected

Call `list_devices` and pass the selected device's exact `device_id` to each diagnostic tool.

### MCP client cannot start the server

For source mode, confirm Python 3.11+, install the requirements in the same Python environment used by the client, verify the working directory, and use an absolute path to the virtual-environment interpreter. For a packaged plugin, verify that you downloaded the ZIP matching your operating system and CPU architecture.

## Architecture and cloud status

The local MCP server communicates with ADB on the same computer as the connected phone. A hosted Vercel function cannot directly see a phone connected by USB to a user's PC.

A Supabase project has been provisioned for future bridge metadata (project reference: `dkdzcdrxvchmlzxvfvfh`, region: `ap-south-1`). The SQL migrations establish a private `adb_private` schema for device registration, expiring pairing codes, hashed/revocable bridge credentials, bounded diagnostic jobs and audit events. Row-level security is enabled and direct `anon` / `authenticated` table access is revoked.

**The following cloud components remain unimplemented and must not be treated as available:**

- Authenticated hosted Streamable HTTP MCP endpoint.
- User/device pairing and credential issuance API.
- Local desktop bridge agent and secure outbound connection.
- Bounded job claim, execution and result-delivery protocol.
- Credential expiry, rotation and revocation workflow.
- End-to-end tests for cloud-to-local device diagnostics.

The Vercel deployment currently exposes health-check endpoints only. A healthy response means the web function is responding; it does not mean an Android bridge is paired or remote MCP is ready. **No Vercel deployment is part of the current desktop plugin milestone.**

## Security and privacy principles

- Keep the Supabase `service_role` key server-side only. Never commit it or place it in a desktop client, browser bundle, public environment variable or log.
- Do not expose arbitrary shell execution or unrestricted ADB arguments.
- Require explicit user pairing and per-user/per-device authorization before any future cloud diagnostic job.
- Use short-lived, scoped credentials with revocation and replay protection.
- Bound job count, payload size and execution time; audit security-relevant events without collecting unnecessary device data.
- Keep phone diagnostics local unless a clearly disclosed, authenticated cloud feature is deliberately enabled.

## Repository layout

```text
adb_mcp/       Local MCP server and safe ADB client
api/           Vercel health-check API
docs/          Architecture and release notes
packaging/     Desktop executable entry point
scripts/       Windows helpers and plugin package builder
skills/        Android diagnostic workflow guidance
supabase/      Database migrations
tests/         Automated tests
```

## License

No `LICENSE` file is currently included in this repository. All rights remain with the repository owner; do not assume the code is licensed for reuse, redistribution or commercial use. A license must be added by the owner before those permissions can be granted.
