<div align="center">

# SAP v4.0.0 — Steam Auto-Profiler

**100% Pure Blood (Zero Python) sub-2ms Steam & Proton launch orchestrator, ETag-cached game intelligence DB (`machine.db` v2), native Vulkan GPU GUI (`sap-gui`), and formally verified guardrails for CachyOS / Arch Linux.**

[![CI](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/security/code-scanning)
[![Release](https://img.shields.io/github/v/release/Renaus-FI/steam-auto-profiler?label=release)](https://github.com/Renaus-FI/steam-auto-profiler/releases/latest)
[![License: MIT](https://img.shields.io/github/license/Renaus-FI/steam-auto-profiler)](LICENSE)
<br>
[![Platform](https://img.shields.io/badge/platform-CachyOS%20%7C%20Arch%20Linux-1793D1?logo=archlinux&logoColor=white)](docs/USER_GUIDE.md)
[![Blood](https://img.shields.io/badge/Blood-0.0.24%20Pure-E63946)](blood/workspace.blood)
[![SQLite](https://img.shields.io/badge/machine.db-v2%20(16%20tables)-003B57?logo=sqlite&logoColor=white)](docs/ARCHITECTURE.md)
[![GUI](https://img.shields.io/badge/GUI-Native%20Vulkan%20(wgpu%20v29)%20%7C%20TUI-41CD52)](blood/sap_gui/main.blood)

[Quick Start](#quick-start) · [Benchmarks](#benchmarks) · [Native Vulkan GUI](#control-center-sap-gui--sap-tui) · [Game Intelligence DB](#game-intelligence-db-machinedb-v2) · [User Guide](docs/USER_GUIDE.md) · [Русское руководство](docs/i18n/cis/USER_GUIDE.ru.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [Security](SECURITY.md)

</div>

**SAP v4.0.0 (`SAP — Steam Auto-Profiler`)** eliminates **100% of Python** from the repository (UI, CLI, tests, validation scripts, and CI) and delivers a clean two-binary **Blood `0.0.24`** architecture:
- **`sap`** — ultra-fast multi-call core CLI linking **ONLY `libc.so.6` and `libm.so.6`** (zero Vulkan/wgpu/libsqlite3 bloat, 100% offline warm path, `< 2 ms` median launch overhead).
- **`sap-gui`** — dedicated native **Vulkan GPU GUI** built with Blood `pkg/ui` + `wgpu-native v29` (EN + RU, 4 views), launched automatically by `sap ui` with seamless fallback to the native terminal UI `sap tui`.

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

Measured with `LC_ALL=C` (`~/.local/bin/sap run --dry-run --json 1091500` and `make profile`):

| Metric | v3.1.0 (Last Python-Hybrid) | v4.0.0 (100% Pure Blood) | Notes |
| --- | --- | --- | --- |
| Warm launch resolution (5 runs, median) | 1.91 ms | **1.67 ms** (min 1.55 ms) | **< 2.0 ms**, 100% offline, 16-table DB |
| `SAP_NO_CACHE=1` volatile refresh (median) | 13.73 ms | **13.65 ms** (min 13.31 ms) | Display/audio/session refresh only |
| `blood profile` wall / RSS | 0.98 ms / 11.1 MiB | **1.27 ms / 11.4 MiB** | +3 enriched v2 PK lookups, zero Vulkan |
| `blood profile` allocs / bytes / buf-copies | 934 / 568.9 KiB / 26 | **1.4K / 1007.8 KiB / 38** | 16 tables vs 9 tables, IPC 1.67 |
| `sap db sync --online` (Run #1 vs #2 cached) | n/a | **10.50 s → 212 ms** | **49.5× faster** via ETag `304` + ProtonDB TTL |
| `sap` dynamic libs (`ldd`) | `libc.so.6`, `libm.so.6` | **`libc.so.6`, `libm.so.6` only** | Strictly separate from `sap-gui` |
| Python files in repository | 9 files (`bin/steam-auto-ui` + `tests/*.py`) | **0 files** | 100% Pure Blood + POSIX shims |
| Formal verification | Dual `verify.breaks` | **Triple `verify.breaks`** | + AWACY bypass & Chromium/CEF safety |

---

## Control Center (`sap-gui` & `sap tui`)

`sap ui` launches the dedicated native **Vulkan GPU GUI (`sap-gui`)** when a graphical session is active, and falls back seamlessly to the upgraded native Blood terminal UI **`sap tui`** (EN + RU, Game Intelligence badges, `[o]` online catalog sync, `bench_runs`, `storage_prefixes`):

![SAP v4.0.0 Native Vulkan GUI (Blood pkg/ui + wgpu-native v29, synthetic zero-PII demo data)](docs/assets/sap-gui.png)

---

## Game Intelligence DB (`machine.db` v2)

16 pure-Blood SQLite tables (`SCHEMA_VERSION = 2`, seamless migration from v3.1.0):
- **Core (9 tables):** `meta`, `packages`, `driver_caps`, `proton_builds`, `hardware`, `games`, `launch_telemetry`, `recovery_states`, `changelog`.
- **v4 Intelligence (7 tables):**
  - `game_intel` — bounded SIMD PE/ELF scanner detecting true engines (`UE5`, `UE4`, `Unity`, `Godot`, `REDengine`, `Source2`, `CryEngine`), APIs (`DX12`, `DX11`, `Vulkan`, `OpenGL`), DirectStorage, and upscalers (with Chromium/CEF `.pak` non-UE protection).
  - `external_anticheat` — `ETag`-cached `AreWeAntiCheatYet` catalog (promotes competitive anti-cheat protection even before DLL scans).
  - `umu_catalog` — `ETag`-cached `umu-database` catalog.
  - `protondb_ratings` — installed Steam AppIDs only, 7-day TTL.
  - `save_coverage` — streaming SIMD `ludusavi-manifest` scan cross-checked against local backup directories.
  - `bench_runs` — persistent `sap bench --save` FPS/1%/0.1%/p99/stutter history stamped with Kernel, Mesa, Proton (`gcc`/`llvm`), and `sched_ext` metadata (`sap bench history`).
  - `storage_prefixes` — strictly read-only `compatdata` / `shadercache` disk & orphan audit (`sap clean-prefixes --report`), unconditionally protecting `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, Non-Steam shortcuts, and numeric IDs `>= 2147483648`.

All online catalog refreshes happen strictly inside `sap db sync --online` and the optional daily user timer `sap-db-online-sync.timer` via host `curl --proto =https` (Blood's unaudited `pkg/tls` and `std.crypto` are never used).

---

## Quick Start

### 1. Build & Install (User-Space, Zero `sudo`)

Requirements: Blood `0.0.24+`, Clang 16+, and (for `sap-gui`) `wgpu-native v29` + Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev libs.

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
sap run --dry-run --json 594650      # Verify EAC / XWayland / spatial-off protection
sap bench --save --appid 1091500 --label test run.csv
sap bench history [APPID] [--json]   # Track FPS/frametime regressions over time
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
