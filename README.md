<div align="center">

# SAP v4.5.0 — Steam Auto-Profiler

**100% Pure Blood (Zero Python, Zero runtime Bash) ~1.08ms Steam & Proton launch orchestrator, standalone privileged `sap-net-boost` QoS helper, per-game `scx_loader` (`SCHED_MODE`) control, ETag-cached game intelligence & network DB (`machine.db` v2, 22 tables) with stack-tuple regression detection, read-only `sap audit`, Proton channels with `stable-slr` fallback, native Vulkan GPU GUI (`sap-gui`), and formally verified guardrails for CachyOS / Arch Linux.**

[![CI](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/security/code-scanning)
[![Release](https://img.shields.io/github/v/release/Renaus-FI/steam-auto-profiler?label=release)](https://github.com/Renaus-FI/steam-auto-profiler/releases/latest)
[![License: MIT](https://img.shields.io/github/license/Renaus-FI/steam-auto-profiler)](LICENSE)
<br>
[![Platform](https://img.shields.io/badge/platform-CachyOS%20%7C%20Arch%20Linux-1793D1?logo=archlinux&logoColor=white)](docs/USER_GUIDE.md)
[![Blood](https://img.shields.io/badge/Blood-0.0.28%20Pure-E63946)](blood/workspace.blood)
[![SQLite](https://img.shields.io/badge/machine.db-v2%20(22%20tables)-003B57?logo=sqlite&logoColor=white)](docs/ARCHITECTURE.md)
[![GUI](https://img.shields.io/badge/GUI-Native%20Vulkan%20(wgpu%20v29)%20%7C%20TUI-41CD52)](blood/sap_gui/main.blood)

[Quick Start](#quick-start) · [Benchmarks](#benchmarks) · [Native Vulkan GUI](#control-center-sap-gui--sap-tui) · [Game Intelligence DB](#game-intelligence-db-machinedb-v2) · [User Guide](docs/USER_GUIDE.md) · [Русское руководство](docs/i18n/cis/USER_GUIDE.ru.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [Security](SECURITY.md)

</div>

**SAP v4.5.0 (`SAP — Steam Auto-Profiler`)** completes the **Blood `0.0.28`** upgrade (`c3b7430d145e`, store vintage `#b6a0044a`, 7-package workspace, **0 `.py` files**, **0 runtime Bash scripts** in `bin/`), preserving strict zero-crypto/TLS isolation (zero `crypto.awslc` / `tls.awslc` / OpenSSL deps and zero `Ffi.archives` fetches), confirming automatic smooth discrete mouse-wheel easing (`#12326`) across all 5 `sap-gui` scroll containers, adding targeted `v0.0.28` silent-behavior audit tests (`#12326`, `#12455`, `#12310`, `#12474`, `#12483`), and maintaining **`libc.so.6`-only** `sap-net-boost` linkage (`706,112 B` stripped, byte-identical to `v4.4.0`) with **1.08 ms** warm launch median (**110/110 tests**, **7 `pkg/verify` models**, **26 `verify.breaks` mutation gates**).
- **`sap`** — ultra-fast multi-call core CLI linking **ONLY `libc.so.6` and `libm.so.6`** (zero Vulkan/wgpu/`pkg/image`/libsqlite3 bloat, 100% offline warm path).
- **`sap-net-boost`** — standalone minimal privileged QoS helper linking **ONLY `libc.so.6`** (zero SQLite/GUI/TUI deps, zero shell interpolation, atomic flock, refcounted sessions, RFC1918 LAN/WiVRn exempt set, rollback guard).
- **`sap-gui`** — dedicated native **Vulkan GPU GUI** built with Blood `pkg/ui` + `pkg/image` + `wgpu-native v29` (EN + RU, 4 views), launched automatically by `sap ui` with seamless fallback to the native terminal UI `sap tui`.

> **Final Python-hybrid milestone archived:** `v3.1.0` is permanently preserved on branch [`archive/v3.1-last-python`](https://github.com/Renaus-FI/steam-auto-profiler/tree/archive/v3.1-last-python) (tag `v3.1-last-python`).

---

## How It Works

```mermaid
flowchart TD
    S["Steam %command% (sap run / sap vr)"] --> SAP["sap Multi-Call Native Blood Binary (libc + libm only)"]
    SAP --> DB["machine.db v2 (22 tables, RO warm handle) + Lazy mtime Check"]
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

| Metric | BEFORE (`v0.0.27`, `233b3a1`) | AFTER (`v4.5.0` / `v0.0.28`) | Notes |
| --- | --- | --- | --- |
| Cold `blood check` (fresh temp `--db`) | 4708.71 ms (4.709 s) | **4255.53 ms (4.256 s)** | **−9.6%** |
| Warm incremental `blood check` | 49.15 ms | **38.71 ms** | **−21.2%** |
| Steady-state `blood test` wall time | 10011.05 ms (107 picked, 68 exec) | **9460.83 ms** (110 picked, 71 exec) | **−5.5%** w/ +3 tests (`#12427`) |
| Warm launch resolution (5 runs, median) | 1.06 ms (min 1.03 ms) | **1.08 ms** (min **1.04 ms**) | Well below 1.5 ms target |
| `SAP_NO_CACHE=1` volatile refresh (median) | 18.43 ms (min 18.16 ms) | **18.28 ms** (min **17.88 ms**) | −0.8% |
| `blood profile` wall / RSS | 0.68 ms / 5.6 MiB | **0.71 ms / 5.5 MiB** | `FRONTEND_BOUND` (load 4.00 vs 2.31) |
| `blood profile` insns / cycles / IPC | 4.14M / 1.83M / 2.26 | **4.14M / 1.82M / 2.27** | fe 34.0%→**33.6%**, l1d 16.1K→**15.9K**, dtlb 527→**517** |
| `blood profile` allocs / bytes / buf-copies | 343 / 103.8 KiB / 0 | **343 / 103.8 KiB / 0** | **0 buf-copies** preserved |
| `sap db sync --force` (internal / wall) | 660 ms / 688.75 ms | **662 ms / 690.79 ms** | Virtually identical |
| Stripped `sap` / `sap-net-boost` / `sap-gui` | 9.17 MB / 0.71 MB / 9.63 MB | **9.19 MB / 0.71 MB / 9.67 MB** | `sap`: `libc`+`libm`; `sap-net-boost`: **`libc` only** (identical SHA-256) |
| Python files / runtime Bash in `bin/` | 0 / 0 | **0 / 0** | 100% Pure Blood + POSIX shims |
| Formal verification & tests | 7 models, 26 `verify.breaks`, 107 tests | **7 models, 26 `verify.breaks`, 110 tests** | 110/110 passing |

---

## Control Center (`sap-gui` & `sap tui`)

`sap ui` launches the dedicated native **Vulkan GPU GUI (`sap-gui`)** when a graphical session is active, and falls back seamlessly to the upgraded native Blood terminal UI **`sap tui`** (EN + RU, Game Intelligence badges, `[o]` online catalog sync, `bench_runs`, `storage_prefixes`):

![SAP v4.5.0 Native Vulkan GUI (Blood 0.0.28 pkg/ui + pkg/image + wgpu-native v29, synthetic zero-PII demo data)](docs/assets/sap-gui.png)

---

## Game Intelligence DB (`machine.db` v2)

22 pure-Blood SQLite tables (`SCHEMA_VERSION = 2`, seamless migration from v1/v4.0/v4.1):
- **Core (9 tables):** `meta`, `packages`, `driver_caps`, `proton_builds`, `hardware`, `games`, `launch_telemetry`, `recovery_states`, `changelog`.
- **v4.0–v4.2 Intelligence & Network (13 tables):**
  - `game_intel`, `external_anticheat`, `umu_catalog`, `protondb_ratings`, `save_coverage`, `bench_runs`, `storage_prefixes`
  - `save_backups` — detached post-exit `ludusavi` backup status & timestamps (`AUTO_SAVE_BACKUP=1`).
  - `bench_sessions` — persistent Steam-native 2-launch A/B benchmark sessions (`sap bench arm|status|cancel`).
  - `bench_run_stats` — sample variance, mean, median, and p95 frametimes powering exact two-sided Welch's t-test significance badges.
  - `net_probes`, `net_profiles`, `net_shaper_state` — SAP Net Engine measurements, per-AppID DSCP/tin policies, and CAKE/IFB calibration state.

All online catalog refreshes happen strictly inside `sap db sync --online` and the optional daily user timer `sap-db-online-sync.timer` via host `curl --proto =https` (Blood's unaudited `pkg/tls` and `std.crypto` are never used).

---

## Quick Start

### 1. Build & Install (User-Space, Zero `sudo`)

Requirements: Blood `0.0.28+`, Clang 16+, and (for `sap-gui`) `wgpu-native v29` + Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev libs.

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
