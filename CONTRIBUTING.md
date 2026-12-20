# Contributing to Steam Auto-Profiler

Thanks for helping improve Steam on Linux. Bug reports, per-game rules, anti-cheat guardrails, translations, and code changes are all welcome.

- **Bugs & game profiles:** use the [issue forms](https://github.com/Renaus-FI/steam-auto-profiler/issues/new/choose).
- **Security issues:** follow [SECURITY.md](SECURITY.md) instead of opening a public issue.
- **Questions & ideas:** use [Discussions](https://github.com/Renaus-FI/steam-auto-profiler/discussions).

## Requirements

- Bash 5+, Python 3.10+, and `shellcheck`.
- Optional: `PyQt6` or `PySide6` for the Qt6 GUI (the curses TUI and the test suite work without it).

## Repository layout

| Path | Purpose |
| --- | --- |
| `bin/steam-auto-run` | Pre-launch orchestrator (`--doctor [--clean-stale]`, `--inspect`, `--dry-run [--json]`, `--export-diag`) |
| `bin/steam-auto-detect` | Heuristic game, upscaler, and anti-cheat classifier (with 3-layer cache) |
| `bin/steam-auto-sync` | Batch library scanner and atomic launch-option sync (`localconfig.vdf`, `shortcuts.vdf`) |
| `bin/steam-auto-proton-update` | User-space Proton-CachyOS SLR updater (`--toolchain gcc\|llvm`, `--audit-contract`) |
| `bin/steam-auto-ui` | Qt6 GUI and curses TUI control center |
| `bin/vr-run` | Isolated VR launcher (WiVRn, xrizer, OpenXR) |
| `bin/steam-net-boost` | Scoped session network QoS helper |
| `bin/steam-auto-clean-shaders` | Privilege-dropping Mesa/RADV/Steam shader cache cleaner |
| `share/rules.json` | Declarative single-source-of-truth rules registry |
| `scripts/check.sh` | Unified local and CI verification entrypoint |
| `install.sh` | System and user installer |
| `tests/` | `unittest` suite |
| `docs/` | Architecture, user guide, and 27-language i18n guides |

## Local quality gates

Run the unified verification entrypoint from the repository root before opening a pull request (mirrors [`ci.yml`](.github/workflows/ci.yml)):

```bash
./scripts/check.sh
```

## Testing notes

- Tests isolate `HOME` and `XDG_*` in temporary directories; they must never read or write your real Steam library or config.
- The only home-directory path allowed in the repository is the mock `/home/user`. Everything else must use `$HOME`, `$XDG_*`, or `Path.home()`. A test scans `bin/`, `docs/`, `tests/`, `install.sh`, and `README.md` for personal paths.
- Tests must pass on a headless CI runner (no Qt binding, no display, no Steam installed).
- Never commit `__pycache__/`, `*.pyc`, or `*.pyo`.

## Design policies

- Prefer native Wayland, PipeWire, and NTSync inside the official Steam launcher. Use XWayland or SafeDX12 only as a per-AppID fallback for anti-cheat, CEF, or RDNA 4 compatibility guards.
- Do not inject overlays (`gamescope`, `vkBasalt`, forced `mangohud`) by default.
- Keep the five-tier classification order: `competitive-anticheat` → `vr` → `native-fsr4` / `native-fsr` → `legacy-upscaler` → `standard`.
- Keep mutual exclusions intact (for example `MLFG=1` disables Anti-Lag, AFMF, and VRR frame caps).

## Adding a game profile or anti-cheat guardrail

1. Add the per-AppID guard in `bin/steam-auto-run` and/or `bin/steam-auto-detect`.
2. Add a regression test in `tests/test_run.py` (or the matching test module) that asserts the resolved environment via `--dry-run`.
3. Document the guard in `docs/USER_GUIDE.md` / `docs/ARCHITECTURE.md` when it is user-visible.

## Documentation and translations

English docs under `docs/` are canonical. Update the matching guides in `docs/i18n/` when a change is user-facing; relative links in the README and i18n indexes are validated by the test suite.

## Commit messages

Write code, comments, and commits in English using Conventional Commits, matching the existing history: `feat:`, `fix:`, `test:`, `docs:`, `ci:`, `chore:` (optionally scoped, for example `fix(vr): ...`).
