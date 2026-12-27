# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 3.0.x   | :white_check_mark: |
| 2.7.x   | Security fixes only |
| < 2.7   | :x: |

## Security Architecture

- **Host-tool security boundary:** `sap proton-update` (`steam-auto-proton-update`) delegates HTTPS downloads, GitHub API queries, and SHA-512 verification exclusively to host `curl`, `gh`, and `sha512sum`. Blood's pre-alpha `pkg/tls` and `std.crypto` are never used for production transport or checksum verification.
- **Pure-Blood SQLite & minimal runtime surface:** `sap` uses `pkg/bsqlite` and links only against `libc` and `libm`.
- **Fail-open isolation:** `sap.main` catches and formats I/O errors at the CLI boundary; profiling errors never abort game launches.
- **VDF safety:** `sap sync` refuses all writes while Steam is running and reads binary `shortcuts.vdf` strictly read-only.
- **Privacy guarantee:** Diagnostic exports (`--export-diag`) redact personal paths, Steam64 IDs, emails, MAC addresses, private IPv4 addresses, and audio sink names; `scripts/check.sh` scans tracked files for PII leaks.

## Reporting a Vulnerability

Please report security vulnerabilities or unsafe privilege/file-handling issues (for example in `blood/`, `sap`, `install.sh`, `bin/steam-net-boost`, `localconfig.vdf` span editing, or `.env` profile loading) via GitHub Security Advisories or by opening a private report instead of posting exploit details publicly.

- **Response target:** Acknowledgment within a few days, followed by a triage status and fix plan.
- **Accepted reports:** Fixes are prepared on a branch, verified with `./scripts/check.sh` (`blood check`, `blood lint`, `blood test` including `pkg/verify`, `shellcheck -x`, `py_compile`, schema/PII audits, and Python tests) and CI/CodeQL checks, and published in a new patch release without altering immutable tags.
- **Declined reports:** If an issue is out of scope or not a security vulnerability, a brief explanation will be provided.
