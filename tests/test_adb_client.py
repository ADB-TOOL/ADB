from types import SimpleNamespace
from unittest.mock import patch
import subprocess

import pytest

from adb_mcp import adb_client as adb


def test_parse_devices_and_authorization():
    sample = (
        "List of devices attached\n"
        "ABC123 device product:RMX2170 model:RMX2170\n"
        "XYZ offline transport_id:2\n"
        "NOPE unauthorized usb:1-1\n"
    )
    with patch.object(adb, "run_adb", return_value=sample):
        rows = adb.list_devices()
    assert rows[0]["device_id"] == "ABC123"
    assert rows[0]["state"] == "device"
    assert rows[1]["authorized"] == "false"
    assert rows[2]["state"] == "unauthorized"


def test_ignores_adb_daemon_startup_lines():
    sample = (
        "* daemon not running; starting now at tcp:5037\n"
        "* daemon started successfully\n"
        "List of devices attached\n"
        "PHONE123 device product:test\n"
    )
    with patch.object(adb, "run_adb", return_value=sample):
        rows = adb.list_devices()
    assert len(rows) == 1
    assert rows[0]["device_id"] == "PHONE123"


def test_rejects_unexpected_device_list_response():
    with patch.object(adb, "run_adb", return_value="ADB server is unavailable"):
        with pytest.raises(adb.ADBError, match="unexpected"):
            adb.list_devices()


def test_resolve_single_ready_device():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "ABC", "state": "device"}]):
        assert adb.resolve_device() == "ABC"


def test_resolve_requires_selection_for_multiple_devices():
    with patch.object(adb, "list_devices", return_value=[
        {"device_id": "A", "state": "device"},
        {"device_id": "B", "state": "device"},
    ]):
        with pytest.raises(adb.ADBError, match="Multiple"):
            adb.resolve_device()


def test_resolve_rejects_offline_device():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "A", "state": "offline"}]):
        with pytest.raises(adb.ADBError, match="No authorized"):
            adb.resolve_device()


def test_rejects_requested_device_that_is_not_ready():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "A", "state": "offline"}]):
        with pytest.raises(adb.ADBError, match="not connected"):
            adb.resolve_device("A")


def test_getprops_uses_fixed_property_names():
    with patch.object(adb, "resolve_device", return_value="ABC"), patch.object(
        adb,
        "getprops",
        return_value={
            "ro.build.version.release": "13",
            "ro.build.version.sdk": "33",
            "ro.build.version.codename": "REL",
        },
    ):
        result = adb.android_version()
    assert result["android_version"] == "13"
    assert result["sdk"] == "33"


def test_adb_missing_has_actionable_error():
    with patch.object(adb.os, "environ", {}), patch.object(adb.shutil, "which", return_value=None):
        with pytest.raises(adb.ADBError, match="ADB executable not found"):
            adb.adb_path()


def test_run_adb_uses_argument_list_and_utf8_without_shell():
    completed = SimpleNamespace(returncode=0, stdout="  device output\n", stderr="")
    with patch.object(adb, "adb_path", return_value="/tools/adb"), patch.object(
        adb.subprocess, "run", return_value=completed
    ) as run:
        assert adb.run_adb(["devices", "-l"]) == "device output"

    command = run.call_args.args[0]
    options = run.call_args.kwargs
    assert command == ["/tools/adb", "devices", "-l"]
    assert options["encoding"] == "utf-8"
    assert options["errors"] == "replace"
    assert options["timeout"] == 15
    assert options["check"] is False
    assert "shell" not in options


def test_run_adb_reports_nonzero_exit_with_bounded_stderr():
    completed = SimpleNamespace(returncode=1, stdout="", stderr="device offline")
    with patch.object(adb, "adb_path", return_value="/tools/adb"), patch.object(
        adb.subprocess, "run", return_value=completed
    ):
        with pytest.raises(adb.ADBError, match="device offline"):
            adb.run_adb(["devices"])


def test_run_adb_converts_timeout_to_actionable_error():
    with patch.object(adb, "adb_path", return_value="/tools/adb"), patch.object(
        adb.subprocess, "run", side_effect=subprocess.TimeoutExpired("adb", 3)
    ):
        with pytest.raises(adb.ADBError, match="timed out after 3 seconds"):
            adb.run_adb(["devices"], timeout=3)


def test_run_adb_converts_process_start_error():
    with patch.object(adb, "adb_path", return_value="/tools/adb"), patch.object(
        adb.subprocess, "run", side_effect=OSError("permission denied")
    ):
        with pytest.raises(adb.ADBError, match="Could not start ADB"):
            adb.run_adb(["devices"])


@pytest.mark.parametrize("timeout", [0, -1, 121, True, 1.5, "15"])
def test_run_adb_rejects_invalid_timeout(timeout):
    with patch.object(adb.subprocess, "run") as run:
        with pytest.raises(adb.ADBError, match="between 1 and 120"):
            adb.run_adb(["devices"], timeout=timeout)
    run.assert_not_called()


def test_server_entrypoint_uses_stdio_transport():
    from unittest.mock import patch

    from adb_mcp import server

    with patch.object(server.mcp, "run") as run:
        server.main()

    run.assert_called_once_with(transport="stdio")
