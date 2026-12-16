---
name: android-device-diagnostics
description: Guide read-only Android device inspection with the Universal Android ADB MCP tools. Use when the user asks to identify a connected Android device or inspect its Android version, build, CPU, battery, storage, memory, display, fingerprint, or connection status.
---

# Android Device Diagnostics

Use the Universal Android ADB MCP tools only for read-only inspection of Android devices connected by USB to the computer running the local MCP server.

## Operating rules

- Start with `list_devices` when the target device is not already known.
- If no device is connected, explain that the phone must be connected to this computer with USB debugging enabled and authorized.
- If multiple devices are listed, ask the user which exact device ID to inspect. Never guess.
- Use the narrowest diagnostic tool that answers the user's question.
- For a general health overview, gather device info, Android version, battery, storage, memory, display and device status.
- Clearly distinguish reported values from interpretation. Explain that battery and storage readings are snapshots and may vary.
- Redact or avoid repeating serial numbers and other unique identifiers unless the user explicitly needs them.
- Do not claim that a device was tested if the MCP tool did not return a successful result.

## Safety and privacy boundaries

- These tools are read-only. Do not suggest that they can repair, unlock, root, flash, reset, wipe or modify a phone.
- Do not invent ADB results or infer hardware faults from one metric.
- Never request passwords, one-time codes, account credentials or private device identifiers.
- Diagnostic output can contain personal or device-specific information. Warn the user before they share raw logs publicly.
- If the user asks for a change to device settings or data, explain that this diagnostics integration does not perform device modifications.

## Available diagnostics

- `list_devices`: discover connected devices and authorization state.
- `get_device_info`: manufacturer, model and Android device information.
- `get_android_version`: Android release and SDK details.
- `get_build_info`: selected build properties.
- `get_fingerprint_info`: build fingerprint and verified-boot properties.
- `get_cpu_info`: CPU ABI and SoC information.
- `get_battery_info`: battery diagnostic snapshot.
- `get_storage_info`: filesystem usage.
- `get_memory_info`: selected memory counters.
- `get_display_info`: display resolution and density.
- `get_device_status`: ADB readiness and basic boot status.

## Example prompts

- "List the Android devices connected to this computer."
- "Show the model and Android version of my connected phone."
- "Give me a read-only battery and storage report."
- "Explain the CPU, memory and display information for device ID <device-id>."
