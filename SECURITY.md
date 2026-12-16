# Security Policy

## Supported code

The latest code on the default branch is the only actively maintained version until the project publishes a versioned release.

## Reporting a vulnerability

Please do not publish credentials, private device information, exploit details or an unpatched vulnerability in a public issue.

If GitHub private vulnerability reporting is enabled for this repository, use the repository's **Security → Advisories → Report a vulnerability** workflow. If that option is unavailable, contact the repository maintainers privately through GitHub before sharing sensitive details.

Reports should include the affected commit or file, the impact, reproducible steps where safe, and a suggested mitigation. Do not include real device serial numbers, IMEI values, access tokens, passwords or unredacted diagnostic output.

## Security boundaries

- The local MCP server is designed for read-only diagnostics using fixed ADB command shapes.
- The project does not expose an arbitrary shell-command tool.
- The hosted health endpoint does not provide USB-device access.
- Cloud bridge and remote MCP functionality must not be considered available until separately implemented, reviewed and tested.
- Never commit Supabase service-role keys, bridge credentials, pairing codes or other secrets.
