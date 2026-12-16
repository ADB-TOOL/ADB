"""Assemble a platform-specific ChatGPT desktop plugin ZIP package."""
from __future__ import annotations

import argparse
import json
import shutil
import stat
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_NAME = "universal-android-adb"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path, help="PyInstaller executable")
    parser.add_argument("--platform", required=True, choices=("windows-x64", "macos-x64", "macos-arm64", "linux-x64"))
    parser.add_argument("--output", required=True, type=Path, help="Output ZIP path")
    args = parser.parse_args()

    binary = args.binary.resolve()
    if not binary.is_file():
        parser.error(f"runtime executable does not exist: {binary}")

    suffix = ".exe" if args.platform == "windows-x64" else ""
    runtime_name = f"{PLUGIN_NAME}{suffix}"
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("mcpServers") != "./mcp.json" or manifest.get("skills") != "./skills/":
        raise SystemExit("plugin.json must reference ./mcp.json and ./skills/")

    mcp_manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        "mcpServers": {
            PLUGIN_NAME: {
                "type": "stdio",
                "command": "${PLUGIN_ROOT}/runtime/" + runtime_name,
                "args": [],
                "cwd": "${PLUGIN_ROOT}",
            }
        },
    }
    readme = f"""Universal Android ADB — {args.platform}

This archive contains the local MCP runtime and the ChatGPT plugin metadata.

Requirements:
- Install Android SDK Platform Tools separately and make adb available on PATH.
- Connect an Android device by USB and approve its USB-debugging authorization prompt.
- Install this package only through a supported ChatGPT desktop plugin workflow.

Privacy:
- The MCP server runs on this computer and communicates with the local adb executable.
- This package does not include a cloud relay or upload diagnostic output to a hosted ADB service.
- Device diagnostics can contain unique identifiers; review output before sharing it.

Limitations:
- This is an unsigned development package, not a production installer.
- macOS distribution may require developer signing and notarization before frictionless installation.
- OpenAI public desktop-only local-MCP publication requires partner allowlisting and review approval.
"""

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.write(ROOT / "plugin.json", "plugin.json")
        archive.writestr("mcp.json", json.dumps(mcp_manifest, indent=2) + "\n")
        archive.write(ROOT / "skills/android-device-diagnostics/SKILL.md", "skills/android-device-diagnostics/SKILL.md")
        archive.writestr("PACKAGE-README.txt", readme)
        archive.write(binary, f"runtime/{runtime_name}")
        if args.platform != "windows-x64":
            info = archive.getinfo(f"runtime/{runtime_name}")
            info.external_attr = (stat.S_IFREG | 0o755) << 16

    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        required = {"plugin.json", "mcp.json", "skills/android-device-diagnostics/SKILL.md", f"runtime/{runtime_name}"}
        missing = required - names
        if missing:
            raise SystemExit(f"package missing required files: {sorted(missing)}")
        json.loads(archive.read("plugin.json"))
        packaged_mcp = json.loads(archive.read("mcp.json"))
        command = packaged_mcp["mcpServers"][PLUGIN_NAME]["command"]
        if not command.startswith("${PLUGIN_ROOT}/runtime/"):
            raise SystemExit("packaged MCP command must resolve inside PLUGIN_ROOT")

    print(f"Created {output} ({output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
