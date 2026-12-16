# ChatGPT public directory release plan

## Target

Publish **Universal Android ADB** in the public ChatGPT app/plugin directory. The intended product is a desktop-only ChatGPT integration: the local MCP server runs on the user's computer and communicates with ADB on that same computer. A phone connected by USB is never accessed directly by a hosted ChatGPT service.

## Current implementation baseline

- The repository contains a Python MCP server using stdio.
- It exposes eleven read-only Android diagnostic tools.
- The root `plugin.json`, `mcp.json`, and `skills/android-device-diagnostics/SKILL.md` provide an initial portable package scaffold.
- The MCP configuration is for local stdio execution, not a remote HTTP endpoint.
- The existing Vercel API is a health endpoint only and is not part of the current ChatGPT integration path.

## Important OpenAI publication gate

OpenAI's current desktop-only plugin guidance states that public local-MCP submissions are limited to approved partners. The submitting organization must be allowlisted by OpenAI before submission. A desktop-only local MCP package is installed from the ChatGPT desktop app and can only be used in locally running threads.

This repository scaffold does **not** establish partner eligibility or publication approval. Confirm allowlisting with the OpenAI representative before attempting a public local-MCP submission.

## Work required before a public submission

1. **Portable runtime packaging**
   - Package the MCP server and all required runtime dependencies for supported desktop operating systems.
   - Do not assume that a reviewer's computer has this repository cloned or that Python dependencies are already installed.
   - Provide a reproducible installer/launcher and verify clean-machine installation.
2. **MCP tool metadata**
   - Add accurate `readOnlyHint`, `openWorldHint`, and `destructiveHint` annotations to every tool.
   - Supply clear justification for each annotation in the submission materials.
   - Keep the actual implementation read-only; annotations are hints, not security controls.
3. **Privacy and security**
   - Publish accurate HTTPS website, support, privacy and terms pages when required by the submission path.
   - Document local processing, diagnostic data categories, retention, logging and support boundaries.
   - Keep device serials and other identifiers out of unnecessary logs.
4. **Cross-platform verification**
   - Test installation and device discovery on clean Windows, macOS and Linux environments.
   - Verify no-device, unauthorized-device, offline-device and multiple-device scenarios.
   - Test all eleven tools against real devices and mocked failure cases.
5. **Review package**
   - Prepare five positive and three negative test cases.
   - Record a reviewer walkthrough after the final package works.
   - Complete developer/business identity verification and policy attestations in the OpenAI submission portal.
6. **Publication**
   - Upload the package only after partner eligibility and package checks are confirmed.
   - Resolve automated findings, submit for review, and publish only after approval.

## Deployment boundary

**Do not deploy to Vercel as part of this desktop-only integration milestone.** No Vercel deployment, domain verification, remote MCP endpoint, cloud relay or production cloud bridge is implied by this package scaffold.

If OpenAI later requires or approves a remote MCP architecture for the product, design and review that as a separate milestone. A remote architecture would still need a secure, explicitly paired local bridge to reach USB-connected devices.

## Local development

Install the project dependencies using the repository's existing development instructions, then run the MCP server locally:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m adb_mcp.server
```

The root `mcp.json` is an initial local integration configuration. It is not yet a self-contained public distribution: runtime/dependency packaging and clean-machine validation remain release blockers.
