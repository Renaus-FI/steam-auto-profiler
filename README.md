<div align="center">

# SAP v4.1.3 — Steam Auto-Profiler

**100% Pure Blood (Zero Python) ~1.0ms Steam & Proton launch orchestrator, ETag-cached game intelligence DB (`machine.db` v2, 19 tables), Steam-native A/B bench with Welch's t-test, native Vulkan GPU GUI (`sap-gui`), and formally verified guardrails for CachyOS / Arch Linux.**

[![CI](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/security/code-scanning)
[![Release](https://img.shields.io/github/v/release/Renaus-FI/steam-auto-profiler?label=release)](https://github.com/Renaus-FI/steam-auto-profiler/releases/latest)
[![License: MIT](https://img.shields.io/github/license/Renaus-FI/steam-auto-profiler)](LICENSE)
<br>
[![Platform](https://img.shields.io/badge/platform-CachyOS%20%7C%20Arch%20Linux-1793D1?logo=archlinux&logoColor=white)](docs/USER_GUIDE.md)
[![Blood](https://img.shields.io/badge/Blood-0.0.25%20Pure-E63946)](blood/workspace.blood)
[![SQLite](https://img.shields.io/badge/machine.db-v2%20(19%20tables)-003B57?logo=sqlite&logoColor=white)](docs/ARCHITECTURE.md)
[![GUI](https://img.shields.io/badge/GUI-Native%20Vulkan%20(wgpu%20v29)%20%7C%20TUI-41CD52)](blood/sap_gui/main.blood)

[Quick Start](#quick-start) · [Benchmarks](#benchmarks) · [Native Vulkan GUI](#control-center-sap-gui--sap-tui) · [Game Intelligence DB](#game-intelligence-db-machinedb-v2) · [User Guide](docs/USER_GUIDE.md) · [Русское руководство](docs/i18n/cis/USER_GUIDE.ru.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [Security](SECURITY.md)

</div>

**SAP v4.1.3 (`SAP — Steam Auto-Profiler`)** upgrades the workspace to **Blood `0.0.25`** with a strict **Wayland-Only architecture** (zero automatic XWayland fallbacks; explicit shell `PROTON_ENABLE_WAYLAND=0` diagnostic override only), zero-throttle lean defaults (`PROTON_DXVK_LOWLATENCY` and `PROTON_VKD3D_LOWLATENCY` opt-in only, headless display-poisoning protection, unprobed-display VRR guard), `SAP_MINIMAL=1` clean isolation mode, decoupled game HDR (`HDR_MODE=auto|on|off` vs `AUTO_HDR_SWITCH=0|1`), strict shell-override precedence with zero macro clashes, **~1.0 ms** warm Steam launch overhead, CLI ↔ `sap-gui` / `sap tui` single-source-of-truth parity, `sap doctor` Perf / Wayland Refresh Audit + Profile Hygiene Audit + `sap profiles migrate`, `sap bench bisect` / `--preset` A/B bisector (including `hdr-on-vs-off`), and **3 formal `pkg/verify` models with 11 `verify.breaks` mutation gates**.
- **`sap`** — ultra-fast multi-call core CLI linking **ONLY `libc.so.6` and `libm.so.6`** (zero Vulkan/wgpu/`pkg/image`/libsqlite3 bloat, 100% offline warm path).
- **`sap-gui`** — dedicated native **Vulkan GPU GUI** built with Blood `pkg/ui` + `pkg/image` + `wgpu-native v29` (EN + RU, 4 views), launched automatically by `sap ui` with seamless fallback to the native terminal UI `sap tui`.

> **Final Python-hybrid milestone archived:** `v3.1.0` is permanently preserved on branch [`archive/v3.1-last-python`](https://github.com/Renaus-FI/steam-auto-profiler/tree/archive/v3.1-last-python) (tag `v3.1-last-python`).

---

## How It Works

```mermaid
flowchart TD
    S["Steam %command% (sap run / sap vr)"] --> SAP["sap Multi-Call Native Blood Binary (libc + libm only)"]
    SAP --> DB["machine.db v2 (16 tables, RO warm handle) + Lazy mtime Check"]
    CAT["sap db sync --online (daily timer, host curl ETag)"] -.->|"offline-from-launch"| DB
    DB --> PR["Probes: ELF64 ∩ ELF32 RADV · SIMD PE/ELF Scanner · PipeWire · HDR/LACT/OpenAL"]
    PR --> P["Policy & Conflict Solver (sap_core, caps: []) + pkg/verify Proofs"]
    P --> N["Native Linux: strip PROTON_ / WINE_ / DXVK_ / VKD3D_ / WAYLANDDRV_"]
    P --> B["Bleeding-Edge Auto: Wayland, HDR, PipeWire, NTSync, RADV, FSR4, low-latency"]
    P --> AC["Anti-Cheat (Local + AWACY): ban-safe subset only"]
    P --> VR["VR Isolation (sap vr): scrub flatscreen HDR/VRR/low-latency; WiVRn / XRizer"]
    N & B & AC & VR --> E["Fail-Open Execution"]
```

---

## Benchmarks

Measured with `LC_ALL=C` (`make bench` and `make profile`, `sap run --dry-run --json 1091500`):

| Metric | v4.0.1 (Blood `0.0.24`) | v4.1.0 (Blood `0.0.25`) | Notes |
| --- | --- | --- | --- |
| Warm launch resolution (5 runs, median) | 1.62 ms | **1.02 ms** (min **0.98 ms**) | **1.59× faster**, fingerprinted sidecar cache |
| `SAP_NO_CACHE=1` volatile refresh (median) | 14.38 ms | **12.72 ms** (min **12.42 ms**) | **−11.5%**, display/audio/session only |
| `blood profile` wall / RSS | 1.22 ms / 11.6 MiB | **0.63 ms / 5.4 MiB** | **1.94× faster**, **−53.4% RSS** |
| `blood profile` insns / cycles | 5.04M / 2.93M | **2.54M / 1.54M** | **−49.6% insns**, **−47.4% cycles** |
| `blood profile` allocs / bytes / buf-copies | 1.4K / 1006.1 KiB / 38 | **293 / 105.8 KiB / 12** | **9.5× fewer bytes**, **−79% allocs** |
| Cold `blood check` (same v4.0.1 code) | 3924.0 ms | **3676.7 ms** (v4.1.0: 4380 ms) | **−6.3%** pure `0.0.25` speedup (19 deps in v4.1.0) |
| `sap db sync --force` / warm / `--online` | 1051 ms / — / — | **1096 ms / 55 ms / 923 ms** | Includes VKD3D 3.2+ DLL scan + ETag `304-cached` |
| `sap` dynamic libs (`ldd`) | `libc.so.6`, `libm.so.6` | **`libc.so.6`, `libm.so.6` only** | `pkg/ui` & `pkg/image` isolated to `sap-gui` |
| Python files in repository | 0 files | **0 files** | 100% Pure Blood + POSIX shims |
| Formal verification | 2 models, 3 `verify.breaks` | **3 models, 11 `verify.breaks`** | + silent pacer, minimal mode & unprobed 56 FPS gates |

---

## Control Center (`sap-gui` & `sap tui`)

`sap ui` launches the dedicated native **Vulkan GPU GUI (`sap-gui`)** when a graphical session is active, and falls back seamlessly to the upgraded native Blood terminal UI **`sap tui`** (EN + RU, Game Intelligence badges, `[o]` online catalog sync, `bench_runs`, `storage_prefixes`):

![SAP v4.1.3 Native Vulkan GUI (Blood pkg/ui + pkg/image + wgpu-native v29, synthetic zero-PII demo data)](docs/assets/sap-gui.png)

---

## Game Intelligence DB (`machine.db` v2)

19 pure-Blood SQLite tables (`SCHEMA_VERSION = 2`, seamless migration from v1/v4.0):
- **Core (9 tables):** `meta`, `packages`, `driver_caps`, `proton_builds`, `hardware`, `games`, `launch_telemetry`, `recovery_states`, `changelog`.
- **v4.0–v4.1 Intelligence (10 tables):**
  - `game_intel`, `external_anticheat`, `umu_catalog`, `protondb_ratings`, `save_coverage`, `bench_runs`, `storage_prefixes`
  - `save_backups` — detached post-exit `ludusavi` backup status & timestamps (`AUTO_SAVE_BACKUP=1`).
  - `bench_sessions` — persistent Steam-native 2-launch A/B benchmark sessions (`sap bench arm|status|cancel`).
  - `bench_run_stats` — sample variance, mean, median, and p95 frametimes powering exact two-sided Welch's t-test significance badges.

All online catalog refreshes happen strictly inside `sap db sync --online` and the optional daily user timer `sap-db-online-sync.timer` via host `curl --proto =https` (Blood's unaudited `pkg/tls` and `std.crypto` are never used).

---

## Quick Start

### 1. Build & Install (User-Space, Zero `sudo`)

Requirements: Blood `0.0.25+`, Clang 16+, and (for `sap-gui`) `wgpu-native v29` + Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev libs.

```bash
make build
./install.sh --with-auto-sync --with-proton-updater --with-online-db-sync --with-completions --with-man
```

### 2. Primary Steam Launch Options & Migration

```text
sap run %command%     # Standard & competitive flatscreen (alias: steam-auto-run %command%)
sap vr %command%      # Isolated VR via WiVRn / XRizer / SteamVR (alias: vr-run %command%)
```

Existing `steam-auto-run %command%` and `vr-run %command%` entries continue working unchanged via symlinks. To migrate cleanly once Steam is closed:

```bash
sap sync --migrate-to-sap --dry-run
sap sync --migrate-to-sap
```

### 3. Common Commands

```bash
sap db sync                          # Offline incremental local refresh
sap db sync --online                 # ETag-cached AWACY, UMU, ProtonDB, Ludusavi sync
sap doctor [--fix] [--json]          # HDR headroom, LACT VR, OpenAL, catalog freshness & repair
sap run --explain 1091500            # Decision trace with engine/API, AWACY, ProtonDB, timing
sap run --dry-run --json 594650      # Verify EAC / native Wayland / spatial-off protection
sap profiles migrate --dry-run       # Audit legacy USE_XWAYLAND / AUTO_HDR_SWITCH=0 profile keys
sap bench --save --appid 1091500 --label test run.csv
sap bench arm 1091500 --label-a base --env-a "USE_FSR4=0" --label-b cand --env-b "USE_FSR4=1"
sap bench run 1091500 --label-a base --env-a "USE_FSR4=0" --label-b cand --env-b "USE_FSR4=1" -- ./bench-cmd
sap bench history [APPID] [--json]   # Track FPS/frametime regressions + Welch's t-test
sap rules update [--check] [--json]  # Schema-validated upstream rules overlay
sap clean-prefixes --report [--json] # Read-only compatdata/shadercache orphan audit
sap ui                               # Native Vulkan sap-gui (or sap tui fallback)
sap ui --tui                         # Force native Blood terminal UI (EN + RU)
sap --validate-rules                 # Pure Blood rules.json schema validator
```

---

## Development & Quality Gate

```bash
make check       # Runs ./scripts/check.sh (zero-Python check, Blood check/lint/builds/ldd/tests, shellcheck, rules validation, PII audit, isolated install, smoke)
make test        # Runs full pure-Blood test suite across all 6 packages
make verify      # Runs pkg/verify formal proofs & std.Tape property tests
make profile     # Profiles warm `sap run --dry-run --json 1091500`
make bench       # Pure POSIX/awk 5 cold + 5 warm latency benchmark (zero Python)
```

---

## Documentation (EN + RU)

- **English (canonical):** [User Guide](docs/USER_GUIDE.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md)
- **Russian (Русский):** [Руководство пользователя (RU)](docs/i18n/cis/USER_GUIDE.ru.md) · [i18n Index](docs/i18n/README.md)

## License

MIT — see [LICENSE](LICENSE). Security disclosures follow [SECURITY.md](SECURITY.md).
