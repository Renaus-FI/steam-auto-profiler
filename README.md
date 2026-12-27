<div align="center">

# Steam Auto-Profiler v3.1 (Blood)

**Sub-2ms, self-maintaining, formally verified Steam & Proton gaming orchestrator written in Blood for CachyOS / Arch Linux — native Wayland, HDR/VRR, AMD RDNA, anti-cheat and VR guardrails.**

[![CI](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/security/code-scanning)
[![Release](https://img.shields.io/github/v/release/Renaus-FI/steam-auto-profiler?label=release)](https://github.com/Renaus-FI/steam-auto-profiler/releases/latest)
[![License: MIT](https://img.shields.io/github/license/Renaus-FI/steam-auto-profiler)](LICENSE)
<br>
[![Platform](https://img.shields.io/badge/platform-CachyOS%20%7C%20Arch%20Linux-1793D1?logo=archlinux&logoColor=white)](docs/USER_GUIDE.md)
[![Blood](https://img.shields.io/badge/Blood-0.0.24-E63946)](blood/workspace.blood)
[![SQLite](https://img.shields.io/badge/Machine%20DB-pkg%2Fbsqlite-003B57?logo=sqlite&logoColor=white)](docs/ARCHITECTURE.md)
[![UI](https://img.shields.io/badge/UI-EN%20%7C%20RU%20(sap%20tui%20%2B%20Qt6)-41CD52)](bin/steam-auto-ui)

[Quick Start](#quick-start) · [Benchmarks](#benchmarks) · [Features](#features) · [Control Center](#control-center) · [Architecture](#architecture--machine-db) · [User Guide](docs/USER_GUIDE.md) · [Русское руководство](docs/i18n/cis/USER_GUIDE.ru.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [Security](SECURITY.md)

</div>

**Steam Auto-Profiler v3.1** compiles its entire launch orchestrator, hardware/driver discovery engine, persistent SQLite machine knowledge base (`machine.db`), MangoHud CSV benchmark comparator, VDF library synchronizer, shader cleaner, Proton updater, and interactive fuzzy terminal UI (`sap tui`) into a **single native multi-call Blood binary (`sap`)** with drop-in `argv[0]` symlink compatibility for every existing Steam Launch Option.

Nothing about the host workstation is hardcoded in source code: `sap db sync` discovers packages, 64-bit/32-bit ELF RADV tokens, Vulkan device extensions, displays, PipeWire audio sinks (including virtual DSP filter-chain parents), VR runtimes, Proton builds, USB/HID peripherals, and Steam/Non-Steam libraries dynamically into `~/.local/state/steam-auto-profiler/machine.db`.

---

## How It Works

```mermaid
flowchart TD
    S["Steam %command% (steam-auto-run / vr-run)"] --> SAP["sap Multi-Call Native Blood Binary (argv[0] symlinks)"]
    SAP --> DB["machine.db (SQLite via pkg/bsqlite) + Lazy mtime Fingerprint"]
    DB --> PR["Probes: ELF64 ∩ ELF32 RADV · PipeWire Graph · Display HDR/VRR · Pacman"]
    PR --> P["Policy & Conflict Solver (sap_core, caps: []) + pkg/verify Invariants"]
    P --> N["Native Linux: strip PROTON_ / WINE_ / DXVK_ / VKD3D_ / WAYLANDDRV_"]
    P --> B["Bleeding-Edge Auto: Wayland, HDR, PipeWire, NTSync, RADV, FSR4, low-latency"]
    P --> AC["Anti-Cheat: ban-safe subset (no OptiScaler, MLFG, AFMF, async DXVK)"]
    P --> VR["VR Isolation: scrub flatscreen HDR/VRR/low-latency; OpenXR / WiVRn / xrizer"]
    N & B & AC & VR --> E["Fail-Open Execution (game-performance / powerprofilesctl / direct)"]
    E --> H{"Fast crash or amdgpu ring timeout?"}
    H -- "yes" --> SHL["3-Stage Self-Healing in machine.db (auto-expires on Mesa/Proton upgrade)"]
    H -- "no, clean >= 120s" --> OK["Reset crash counter & record telemetry"]
```

---

## Benchmarks

Measured on a Linux desktop with `make bench` (`./build/sap run --dry-run --json 1091500`):

| Metric | v3.0.0 | v3.1.0 | Improvement |
| --- | --- | --- | --- |
| Warm launch resolution (5 runs, median) | 12.13 ms | **1.13 ms** (min 1.05 ms) | **10.7× faster** (55.6× vs v2.x 62.8 ms) |
| `SAP_NO_CACHE=1` volatile refresh (median) | 972.89 ms | **12.65 ms** (min 12.22 ms) | **76.9× faster** |
| Incremental `sap db sync` (warm wall) | 45.83 ms | **40.83 ms** (`elapsed_ms: 24`) | **1.12× faster** |
| `blood profile` wall / RSS | 11.70 ms / 14.1 MiB | **1.05 ms / 11.0 MiB** | **11.1× faster / −22% RSS** |
| `blood profile` allocs / bytes / buf-copies | 2.8K / 3.9 MiB / 216 | **933 / 556.8 KiB / 26** | **−66.7% allocs / 7.2× less bytes / −88% copies** |
| `blood profile` PMU (insns / cycles) | 9.17M / 5.17M | **4.06M / 2.47M** | **−55.7% insns / −52.2% cycles** |
| Live audio sink switch (cached sink) | `pw-dump` spawn | **1.16–1.23 ms** | **Zero subprocesses** |
| External shared libraries | `libc.so.6`, `libm.so.6` | **`libc.so.6`, `libm.so.6` only** | Zero `libsqlite3` dependency |
| Formal verification | `PolicySafetyModel` + `RecoveryModel` | **+ `USE_LSFG`, live sink & `ClearManual` proofs** | Dual `verify.breaks` mutation gates |

---

## Control Center

`sap tui` provides a native Blood terminal UI (`pkg/tui`), while `bin/steam-auto-ui` offers a lean **EN + RU** PyQt6/PySide6 GUI backed 100% by `sap` and `machine.db`:

![Steam Auto-Profiler Control Center (EN/RU PyQt6 UI with synthetic mock data)](docs/assets/steam-auto-ui.png)

---

## Features

- **Single Native Blood Binary (`sap`) with Multi-Call Dispatch:** Drop-in `argv[0]` symlinks preserve `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, and `steam-auto-proton-update`. Strictly fail-open on game launches with a formatted CLI error boundary (`sap.main`).
- **Self-Updating Local Machine Knowledge Base (`machine.db`):** 9-table pure-Blood SQLite database (`pkg/bsqlite` + `@derive(sql.Row)`) tracking installed packages (direct pacman `desc` reads), ELF64 ∩ ELF32 `libvulkan_radeon.so` tokens (`std.simd.u8x32` fast scanner), `vulkaninfo` device extensions, Proton builds & supported env switches, hardware/displays/PipeWire/USB/VR topology, games & upscaler/anti-cheat inventory, launch telemetry, recovery states, and change history (`sap db sync|inspect|diff`).
- **Parallel Fingerprint-Gated Refresh:** `sap db sync` probes independent subsystems concurrently via Blood structured concurrency (`scope`/`fork`), skipping unchanged subsystems in milliseconds. Automated via user systemd units (`sap-db-sync.service`, `sap-db-sync.path`, `sap-db-sync.timer`) plus lazy launch-time checks for PipeWire sink and monitor HDR changes.
- **Bleeding-Edge Auto Policy Engine (Pure & Formally Verified):**
  - Default mode enables every verified cutting-edge feature supported by `machine.db`: discrete GPU pinning (`MESA_VK_DEVICE_SELECT`), `AMD_VULKAN_ICD=RADV`, expanded `MESA_SHADER_CACHE_MAX_SIZE=16G+`, live-verified `RADV_EXPERIMENTAL` & `RADV_PERFTEST` tokens, `PROTON_USE_NTSYNC=1`, `PROTON_USE_WOW64=1` where safe, `PROTON_ENABLE_WAYLAND=1`, verified HDR, `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_MODEL` / `PROTON_FFX4_UPGRADE=1`, `VKD3D_CONFIG` (`descriptor_heap`, `dxr12`), `PROTON_DXVK_LOWLATENCY=1` / `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET`), headphones-only `PROTON_SPATIAL_SOUND=1` + OpenAL Soft 1.25 HRTF, `PROTON_LOCAL_SHADER_CACHE=1`, `PROTON_NATIVE_AGS=1`, and dynamic `PROTON_DISCORD_BRIDGE=1` when Discord/Vesktop/Equibop IPC is active.
  - Strictly enforces upstream late-December 2026 guards: `LOW_LATENCY_LAYER=0` on RDNA 4 (`Korthos-Software/low_latency_layer#39`), `wmma_rdna3_workaround` stripping when `PROTON_FSR4_MODEL` is set (`CachyOS/proton-cachyos#364`), version-gated XWayland guard for `2073850` (`CachyOS/proton-cachyos#369`), Hunt: Showdown 1896 (`594650`) EAC/CrySpatial guard, UE4/5 & Forza Horizon 6 (`2483190`) / Deep Rock Galactic (`548430`) stability guards, and zero `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*`/`WAYLANDDRV_*` leaks on native Linux games.
  - Automatically strips retired and debug-only variables listed in `share/rules.json` (`retired_proton_vars` and `debug_only_proton_vars`).
- **Formally Verified Safety Invariants (`pkg/verify` + `std.Tape`):**
  - `PolicySafetyModel` (`sp.explore`) proves anti-cheat isolation, FG vs VKD3D low-latency mutual exclusion, RDNA 4 hang protection, native-vs-Proton isolation, and headphones-only spatial audio across reachable states, verified by a `verify.breaks` mutation gate.
  - `RecoveryModel` proves 3-stage crash recovery always converges to a safe tier without looping infinitely.
  - `std.Tape` property tests cover `.env` injection rejection, non-clobbering `DXVK_CONFIG` merging, VDF span preservation, and PII redaction.
- **Host-Tool Security Boundary:** Blood's pre-alpha `pkg/tls` and `std.crypto` are never used for HTTPS, GitHub API calls, or checksums. `steam-auto-proton-update` invokes host `curl`, `gh`, and `sha512sum` directly via typed `std.sys.Process` effects.
- **Self-Maintaining Command Center (`stats`, `recovery`, `doctor --fix`):** `sap stats` summarizes top launched titles, median policy overhead (µs), active recovery tiers, and recent changelog diffs. `sap recovery list|clear <APPID|--all>` inspects or resets crash-recovery tiers. `sap doctor --fix` performs safe user-space maintenance (expires stale recovery states, maintains `machine.db` via WAL truncate checkpoint + integrity check + changelog cap, repairs `~/.local/bin` symlinks), runs realpath-aware `PATH` shadowing checks, discovers `$HOME/.blood/bin/blood`, and performs a live read-only Proton contract drift audit (`PROTON_*` keys vs registry).
- **Interactive Fuzzy Terminal UI (`sap tui`, `pkg/tui` + `pkg/fuzzy`, EN + RU):** 4-tab keyboard-driven control center with live `/` fuzzy game search, status badges (`[AC]`, `[VR]`, `[NON-STEAM]`, `[REC:S*]`, `[CUSTOM]`), live `--explain` preview, atomic quick-toggles (`w/h/u/m/x/a/b`), recovery clear (`r`), background command worker (`sync`, `doctor --fix`, diag export `e`), and instant EN ↔ RU switch (`L`). Lean EN/RU PyQt6/PySide6 GUI (`bin/steam-auto-ui`) stays in full parity.
- **Privileged Helper Preservation:** `bin/steam-net-boost` remains a minimal, auditable, `flock`-protected QoS helper preserving static root CAKE and HTB + leaf CAKE hierarchies (such as `wan-cake-shaper.service`).

---

## Classification Priority

| Priority | Class | Detection Signal | Default Behavior |
| --- | --- | --- | --- |
| 1 | `competitive-anticheat` | Known competitive AppID or anti-cheat runtime files (EAC, BattlEye, Ricochet, ACE) | Disables OptiScaler, MLFG, AFMF, vkBasalt, and async DXVK; preserves safe kernel/driver wins (NTSync, native `VK_AMD_anti_lag`, shader cache) |
| 2 | `vr` | VR runtimes/manifests (`openvr_api.dll`, `openxr_loader.dll`, `*.vrmanifest`, or `vr-run` shortcut) | Exports `AUTO_IS_VR=1`; `vr-run` scrubs flatscreen HDR/VRR/low-latency flags |
| 3 | `native-fsr4` / `native-fsr` | Modular FidelityFX SDK 3.1+ / `amdxcffx64.dll` | Prefers native driver-level `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_RDNA3_UPGRADE=1` |
| 4 | `legacy-upscaler` | DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline, or FSR 2/3.0 DLLs | Auto-enables `USE_OPTISCALER=1` on AMD RDNA 3/4 non-AC Proton titles (opt-out via `OPTISCALER=0` / `CONSERVATIVE=1`) |
| 5 | `standard` | No anti-cheat, VR, or modern upscaler detected | Bleeding-Edge Auto native Wayland + HDR + low-latency VRR profile |

---

## Quick Start

### 1. Build & Install (User-Space, Zero `sudo`)

Requirements: Blood `0.0.24+` (`~/.blood/bin/blood`), Clang 16+, and standard Linux user tools (`curl`/`gh`, `sha512sum`, `python3` only if running the optional Qt6 GUI). `sap` embeds pure-Blood `pkg/bsqlite`, so there is **zero `libsqlite3` runtime dependency** (only `libc` and `libm`).

```bash
make build
./install.sh --with-auto-sync --with-proton-updater --with-completions --with-man
```

This installs `~/.local/bin/sap`, direct `argv[0]` symlinks for all 7 CLI entrypoints, `steam-auto-ui`, `steam-net-boost`, `share/rules.json`, desktop entry, vkBasalt presets, and user systemd units (`sap-db-sync.{service,path,timer}`, optional auto-sync & proton updater).

### 2. Sync Machine DB & Audit

```bash
sap db sync                          # Incremental fingerprint-gated workstation probe
sap db sync --force                  # Full refresh of packages, ELF RADV, Vulkan, Proton, games
sap db inspect                       # Human-readable machine.db summary
sap db inspect --json                # Full JSON export consumed by steam-auto-ui
sap db diff                          # Changelog of package/driver/device changes

sap stats [--json] [--limit N]        # Launch telemetry, median overhead (us), active recoveries & diffs
sap recovery list [--json]            # Inspect crash-recovery tiers in machine.db
sap recovery clear <APPID|--all>      # Reset one or all crash-recovery states
sap doctor [--fix] [--json]           # Realpath PATH check, Blood discovery, drift audit & user-space repair
steam-auto-run --explain 1091500      # Full decision trace, matched rules, conflicts, and timing (us)
steam-auto-run --dry-run --json 1091500
steam-auto-run --export-diag 1091500 --output diag.txt   # PII-redacted bug report
SAP_NO_CACHE=1 steam-auto-run --dry-run 1091500          # Volatile refresh only (~12.6 ms)
SAP_FORCE_DB_REBUILD=1 steam-auto-run --dry-run 1091500  # Full packages/ELF/games rebuild
```

### 3. UI & Launch Templates

```bash
sap tui                              # Native Blood terminal UI (EN + RU)
steam-auto-ui                        # Qt6 GUI if installed, else sap tui
steam-auto-ui --gui --lang ru        # Explicit Qt6 GUI in Russian
steam-auto-ui --check                # Headless JSON health check
```

Steam Launch Options templates:

```text
steam-auto-run %command%                     # Standard / Competitive flatscreen games
vr-run %command%                             # VR titles (WiVRn / XRizer / OpenXR / SteamVR)
MLFG=1 steam-auto-run %command%              # Opt-in MLFG (auto-disables Anti-Lag, AFMF, VRR cap)
AFMF=1 steam-auto-run %command%              # Opt-in afmf-linux (auto-halves VRR cap, disables VKD3D low-latency)
BENCH=1 steam-auto-run %command%             # Hidden MangoHud CSV benchmark
CONSERVATIVE=1 steam-auto-run %command%      # Disable experimental defaults at once
```

---

## Architecture & Machine DB

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the 5-package Blood workspace map, 9-table `machine.db` schema, effect-handler design, and `pkg/verify` formal proofs.

| Command / Subcommand | Role |
| --- | --- |
| `sap run` / `steam-auto-run` | Fail-open pre-launch orchestrator (`--dry-run [--json]`, `--explain`, `--doctor`, `--export-diag`, `--reset`) |
| `sap vr-run` / `vr-run` | Isolated WiVRn/XRizer/OpenXR launcher with flatscreen scrubbing |
| `sap detect` / `steam-auto-detect` | 5-tier game, anti-cheat, upscaler, engine, and PipeWire audio classifier |
| `sap db` (`sync\|inspect\|diff`) | Incremental SQLite workstation knowledge base and change log |
| `sap stats` | Launch telemetry summary, median policy overhead (µs), active recoveries, and diffs |
| `sap recovery` (`list\|clear`) | Inspect and reset per-game crash-recovery tiers in `machine.db` |
| `sap doctor` (`[--fix] [--json]`) | Realpath PATH check, Blood discovery, Proton drift audit, and user-space repair |
| `sap bench` / `steam-auto-bench` | `std.simd.u8x32` MangoHud CSV A/B comparator (1%/0.1% lows, P99, JSON/Markdown) |
| `sap clean-shaders` / `steam-auto-clean-shaders` | Symlink-safe Mesa/RADV/Steam shader cache cleaner (`--report`, `--dry-run`, `--hook`) |
| `sap sync` / `steam-auto-sync` | Span-accurate VDF `LaunchOptions` sync (refuses writes while Steam is running) |
| `sap proton-update` / `steam-auto-proton-update` | Proton-CachyOS tracker (`stable`/`nightly`, `gcc`/`llvm`, host `curl`/`gh` + `sha512sum`) |
| `sap tui` | Native Blood `pkg/tui` control center (EN + RU) |
| `bin/steam-auto-ui` | Lean EN/RU PyQt6/PySide6 frontend backed 100% by `sap` + `machine.db` |
| `bin/steam-net-boost` | Minimal auditable session QoS helper preserving CAKE / HTB+CAKE |

---

## Documentation (EN + RU)

Starting with v3.0, documentation and UI localization are streamlined to **English** and **Russian** only:

- **English (canonical):** [User Guide](docs/USER_GUIDE.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md)
- **Russian (Русский):** [Руководство пользователя (RU)](docs/i18n/cis/USER_GUIDE.ru.md) · [i18n Index](docs/i18n/README.md)

---

## Development & Quality Gate

```bash
make check       # Runs ./scripts/check.sh (Blood check/test/build, shellcheck, py_compile, schema, PII audit, isolated install, smoke)
make test        # Runs `blood test` (includes pkg/verify formal proofs and std.Tape property tests)
make verify      # Runs formal verification & property tests in sap_core
make profile     # Profiles `sap run --dry-run --json 1091500` with `blood profile`
make bench       # Runs 5 cold + 5 warm latency benchmarks on ./build/sap
```

---

## License

MIT — see [LICENSE](LICENSE). Security disclosures follow [SECURITY.md](SECURITY.md).
