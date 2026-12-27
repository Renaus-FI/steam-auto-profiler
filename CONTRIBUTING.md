# Contributing to Steam Auto-Profiler

Thanks for helping improve Steam on Linux. Bug reports, per-game rules, anti-cheat guardrails, EN/RU documentation updates, and code changes are all welcome.

- **Bugs & game profiles:** use the [issue forms](https://github.com/Renaus-FI/steam-auto-profiler/issues/new/choose).
- **Security issues:** follow [SECURITY.md](SECURITY.md) instead of opening a public issue.
- **Questions & ideas:** use [Discussions](https://github.com/Renaus-FI/steam-auto-profiler/discussions).

## Requirements

- **Blood `0.0.24`** (`~/.blood/bin/blood`) and **Clang 16+** (with `lld` recommended).
- **Bash 5+**, **Python 3.10+**, `shellcheck`, `desktop-file-utils`, and `groff`.
- Optional: `PyQt6` or `PySide6` for the EN/RU Qt6 GUI (`sap tui` and the test suite work without Qt).

## Repository layout

| Path | Purpose |
| --- | --- |
| `blood/` | 5-package Blood `0.0.24` workspace (`sap_core`, `sap_db`, `sap_probe`, `sap_tui`, `sap`) |
| `blood/sap_core/verify_tests.blood` | `pkg/verify` formal proofs (`PolicySafetyModel`, `RecoveryModel`, `verify.breaks`) |
| `bin/` | Thin POSIX dispatch shims to `sap`, lean EN/RU `steam-auto-ui`, and minimal `steam-net-boost` |
| `share/rules.json` + `schemas/rules.schema.json` | Declarative single-source-of-truth rules registry and schema |
| `scripts/check.sh` | Unified local and CI verification entrypoint |
| `Makefile` | Developer entrypoints (`build`, `check`, `test`, `verify`, `profile`, `db-sync`, `bench`) |
| `install.sh` | User-space installer (symlinks, `rules.json`, desktop entry, user systemd units) |
| `tests/` | Python `unittest` integration, parity, installer, UI, benchmark, and docs tests |
| `docs/` | Canonical English docs (`USER_GUIDE.md`, `ARCHITECTURE.md`, `TROUBLESHOOTING.md`, `FAQ.md`) and Russian guide (`docs/i18n/cis/USER_GUIDE.ru.md`) |

## Local quality gates

Run the Blood inner loop while editing `.blood` files, then run the unified gate before opening a pull request (mirrors [`ci.yml`](.github/workflows/ci.yml)):

```bash
cd blood && blood check && blood lint && blood test
cd .. && ./scripts/check.sh
```

## Testing notes

- Tests isolate `HOME` and `XDG_*` in temporary directories; they must never read or write your real Steam library or config.
- The only home-directory path allowed in tracked files is the mock `/home/user`. Everything else must use `$HOME`, `$XDG_*`, or `Path.home()`. `scripts/check.sh` audits tracked files for personal paths, Steam64 IDs, emails, MACs, private IPs, and hardcoded hardware/audio sink names.
- Tests must pass on a headless CI runner (no Qt binding, no display, no Steam installed).
- Never commit `__pycache__/`, `*.pyc`, or `*.pyo`.

## Design policies

- Prefer native Wayland, PipeWire, and NTSync inside the official Steam launcher. Use XWayland or SafeDX12 only as a per-AppID fallback for anti-cheat, CEF, or RDNA stability guards.
- Do not inject overlays (`gamescope`, `vkBasalt`, forced `mangohud`) by default.
- Never import Blood's pre-alpha `pkg/tls` or `std.crypto` for HTTPS, GitHub API calls, or checksum verification; always invoke host `curl`, `gh`, and `sha512sum`.
- Keep the five-tier classification order: `competitive-anticheat` → `vr` → `native-fsr4` / `native-fsr` → `legacy-upscaler` → `standard`.
- Keep mutual exclusions intact (for example `MLFG=1` disables Anti-Lag, AFMF, VKD3D low-latency, and VRR frame caps).

## Adding a game profile or anti-cheat guardrail

1. Add the per-AppID rule in `share/rules.json` (matching `schemas/rules.schema.json`) and, if needed, update the built-in fallback in `blood/sap_core/rules.blood` / `blood/sap_core/policy.blood`.
2. Add or extend formal checks in `blood/sap_core/verify_tests.blood` and CLI integration assertions in `tests/test_sap_cli.py`.
3. Document user-visible guards in `docs/USER_GUIDE.md`, `docs/i18n/cis/USER_GUIDE.ru.md`, and `docs/ARCHITECTURE.md`.

## Documentation and localization

Starting with v3.0, documentation and UI localization are streamlined to **English** (canonical) and **Russian** (`docs/i18n/cis/USER_GUIDE.ru.md`). Relative links and parity across completions and man pages are validated by `scripts/check.sh`.

## Commit messages

Write code, comments, and commits in English using Conventional Commits: `feat:`, `fix:`, `test:`, `docs:`, `ci:`, `chore:` (optionally scoped, for example `fix(vr): ...`).
