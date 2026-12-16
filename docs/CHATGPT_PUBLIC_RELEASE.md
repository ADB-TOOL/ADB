# ChatGPT public directory release plan

## Target

Publish **Universal Android ADB** in the public ChatGPT plugin directory as a desktop-only integration. The local MCP server runs on the user's computer and communicates with ADB on that same computer. A phone connected by USB is not accessed directly by a hosted ChatGPT service.

## Current implementation

- Python MCP stdio server with eleven read-only diagnostic tools.
- Root portable package manifests: `plugin.json` and `mcp.json`.
- `plugin.json` explicitly references the bundled skill directory and MCP configuration.
- Android device diagnostics skill under `skills/android-device-diagnostics/SKILL.md`.
- PyInstaller entry point and a package builder that creates OS-specific ZIP archives.
- Manual/tag-triggered GitHub Actions workflow for Windows x64, Linux x64, macOS x64 and macOS ARM64 package builds.
- Unit tests for the generated package structure and platform-specific runtime path.
- The root source `mcp.json` launches Python for development. The package builder generates a platform-specific MCP manifest that launches the bundled executable.

## Package boundaries

The generated ZIP bundles the Python MCP application and Python dependencies in a PyInstaller executable. It does **not** bundle Android SDK Platform Tools; users must install ADB separately and make it available on `PATH`, or configure `ADB_PATH`.

The current ZIPs are development packages, not signed consumer installers. In particular:

- Windows code signing and installer/SmartScreen experience are not yet addressed.
- macOS signing and notarization are not yet addressed.
- Clean-machine install and launch tests on every supported OS/architecture are still required.
- ADB Platform Tools installation and detection need explicit end-user testing.
- The generated package has not yet been validated in OpenAI's submission portal.

Do not describe the package as a finished one-click installer.

## OpenAI publication gate

OpenAI's current desktop-only plugin guidance states that public local-MCP submissions are limited to approved partners. The submitting organization must be allowlisted by OpenAI before submission. A desktop-only local MCP package is installed from the ChatGPT desktop app and can only be used in locally running threads.

This repository scaffold does **not** establish partner eligibility or publication approval. Confirm allowlisting with the OpenAI representative before attempting a public local-MCP submission.

## Remaining work before public submission

1. **Package validation**
   - Validate the portable manifest and MCP configuration against the current official package requirements.
   - Upload a test ZIP through the official validation flow only after submission access is confirmed.
   - Resolve every blocking automated finding.
2. **Signing and installation**
   - Define trusted Windows distribution and signing.
   - Sign and notarize macOS binaries/packages where required.
   - Verify Linux runtime dependencies and executable permissions.
   - Test installation, launch, upgrade and uninstall on clean machines.
3. **ADB dependency**
   - Document the official Android Platform Tools prerequisite and supported installation paths.
   - Verify ADB discovery and error messages when ADB is missing or multiple versions exist.
   - Do not silently download or execute ADB binaries from untrusted sources.
4. **Privacy and security**
   - Publish accurate HTTPS website, support, privacy and terms pages when required by the submission path.
   - Document local processing, diagnostic data categories, retention, logging and support boundaries.
   - Keep device serials and other identifiers out of unnecessary logs.
5. **Cross-platform verification**
   - Test no-device, unauthorized-device, offline-device and multiple-device scenarios.
   - Test all eleven tools against real devices and mocked failure cases.
   - Verify the packaged binary starts correctly through MCP stdio on every target.
6. **Review package**
   - Prepare five positive and three negative test cases.
   - Record a reviewer walkthrough after the final package works.
   - Complete developer/business identity verification and policy attestations in the OpenAI submission portal.
7. **Publication**
   - Confirm partner allowlisting and submission access.
   - Upload the package only after package checks and clean-machine tests are complete.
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

The root `mcp.json` is the source-development configuration. The package builder creates an OS-specific MCP configuration that launches the bundled executable inside the plugin package.
