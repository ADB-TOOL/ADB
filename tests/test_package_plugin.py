from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "package_plugin.py"


@pytest.mark.parametrize(
    ("platform", "runtime_name"),
    [
        ("windows-x64", "universal-android-adb.exe"),
        ("macos-arm64", "universal-android-adb"),
    ],
)
def test_package_plugin_builds_valid_platform_archive(tmp_path: Path, platform: str, runtime_name: str) -> None:
    binary = tmp_path / runtime_name
    binary.write_bytes(b"test executable placeholder")
    output = tmp_path / f"{platform}.zip"

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--binary", str(binary),
            "--platform", platform,
            "--output", str(output),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert output.is_file()
    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        assert "plugin.json" in names
        assert "mcp.json" in names
        assert "skills/android-device-diagnostics/SKILL.md" in names
        assert f"runtime/{runtime_name}" in names

        plugin = json.loads(archive.read("plugin.json"))
        assert plugin["mcpServers"] == "./mcp.json"
        assert plugin["skills"] == "./skills/"

        mcp = json.loads(archive.read("mcp.json"))
        command = mcp["mcpServers"]["universal-android-adb"]["command"]
        assert command == f"${{PLUGIN_ROOT}}/runtime/{runtime_name}"

        if platform != "windows-x64":
            mode = archive.getinfo(f"runtime/{runtime_name}").external_attr >> 16
            assert mode & 0o111
