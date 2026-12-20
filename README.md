<div align="center">

# Steam Auto-Profiler

**Zero-touch Steam & Proton launch profiles for CachyOS / Arch Linux — native Wayland, HDR/VRR, AMD RDNA, anti-cheat and VR guardrails.**

[![CI](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Renaus-FI/steam-auto-profiler/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/Renaus-FI/steam-auto-profiler/security/code-scanning)
[![Latest Release](https://img.shields.io/github/v/release/Renaus-FI/steam-auto-profiler?sort=semver&display_name=tag)](https://github.com/Renaus-FI/steam-auto-profiler/releases/latest)
[![License: MIT](https://img.shields.io/github/license/Renaus-FI/steam-auto-profiler)](LICENSE)
<br>
[![Platform](https://img.shields.io/badge/platform-CachyOS%20%7C%20Arch%20Linux-1793D1?logo=archlinux&logoColor=white)](docs/USER_GUIDE.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](bin/steam-auto-ui)
[![Bash](https://img.shields.io/badge/Bash-5%2B-4EAA25?logo=gnubash&logoColor=white)](bin/steam-auto-run)
[![GUI](https://img.shields.io/badge/GUI-PyQt6%20%2F%20PySide6-41CD52?logo=qt&logoColor=white)](bin/steam-auto-ui)

[Quick Start](#quick-start) · [Features](#features) · [Architecture](#architecture--guardrails) · [User Guide](docs/USER_GUIDE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [27 Languages](docs/i18n/README.md) · [Security](SECURITY.md)

</div>

Steam Auto-Profiler inspects your local Steam libraries and Non-Steam `shortcuts.vdf` entries, classifies each title with deterministic priority rules, enforces driver/upscaler/anti-cheat mutual-exclusion guardrails, and launches flatscreen and VR games cleanly inside the official Steam launcher without hand-maintained launch option strings.

<p align="center">
  <img src="docs/assets/steam-auto-ui.png" alt="steam-auto-ui Qt6 control center showing the five classification tiers on a mock Steam library" width="900">
</p>
<p align="center"><sub><code>steam-auto-ui</code> Games &amp; Profiles view, rendered headless against a mock library with placeholder titles.</sub></p>

---

## How It Works

```mermaid
flowchart TD
    S["Steam Launch Options: steam-auto-run %command%"] --> R["steam-auto-run (pre-launch orchestrator)"]
    V["VR titles: vr-run %command%"] --> VR["vr-run (WiVRn / xrizer / OpenXR session)"]
    R --> D["steam-auto-detect (5-tier classifier)"]
    D --> G{"Runtime & class guardrails"}
    G --> N["Native Linux: strip PROTON_ / WINE_ / DXVK_ / VKD3D_ / WAYLANDDRV_ vars"]
    G --> P["Valve Proton / Proton-CachyOS: native Wayland, PipeWire, NTSync, compat tokens"]
    G --> AC["Anti-Cheat: no OptiScaler, MLFG, AFMF or vkBasalt; low-latency + QoS"]
    G --> OV["OpenVR isolation: scrub xrizer / OpenVR overrides on non-VR launches"]
    N & P & AC & OV --> E["Execution: game-performance / powerprofilesctl / gamemoderun"]
    VR --> E
    E --> H{"Crash or GPU hang?"}
    H -- "yes" --> SH["Self-healing: Stage 1 SAFE_LAYERS -> Stage 2 CONSERVATIVE_XWAYLAND -> Stage 3 SAFE_BASELINE"]
    H -- "no, clean session >= 120s" --> OK["Reset crash counter, keep working profile"]
```

See the [End-to-End Launch Pipeline](docs/USER_GUIDE.md#end-to-end-launch-pipeline) for every step in detail.

---

## Features

- **Strict Native Wayland & Clean PipeWire Routing:** Enforces native `winewayland.drv` (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `WINE_DISABLE_VULKAN_OPWR=1`) + PipeWire (`PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + `/dev/ntsync` (`PROTON_USE_NTSYNC=1`) + dynamic `PROTON_DISCORD_BRIDGE=1` (auto-enabled when a Discord/Vesktop/Equibop IPC socket or process is detected; override via `SAP_DISCORD_IPC=0|1`) inside the official Steam launcher while loading safe keys from `$XDG_CONFIG_HOME/environment.d/*.conf` (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`). Preserves inherited `MESA_SHADER_CACHE_MAX_SIZE` (defaulting to `16G` only when unset), purges Valve's debug-only `PROTON_ENABLE_MEDIACONV` unless explicitly passed by the caller, strips `WAYLANDDRV_*` alongside `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*` on native Linux titles, defaults `WAYLANDDRV_SHORTCUT_INHIBIT=0` across all Wayland titles so desktop shortcuts like `Alt+Tab` keep working (opt-in via `WAYLANDDRV_SHORTCUT_INHIBIT=1`), and keeps `LD_PRELOAD` clean by default (`KEEP_OVERLAY=1` preserves Valve's overlay while staying on native Wayland). Prevents graceful `SIGTERM` (`143`) launcher handoffs (e.g., Battle.net in Overwatch 2) from triggering false crash-recovery lockouts.

- **Low-Latency-First Opt-In AFMF Routing (`afmf-linux`, `USE_AFMF=0` default):** Keeps user-space `VK_LAYER_AFMF` **disabled by default** (`USE_AFMF=0`, `DISABLE_AFMF=1`) so DX11/DX12 low-latency pacing stays active. When explicitly opted in per game (`AFMF=1` / `USE_AFMF=1`) on an eligible 3D non-anticheat, non-VR title with `afmf-linux` installed (`AUTO_HAS_NATIVE_FG=0`, `AUTO_IS_TOOL_OR_2D=0`), `steam-auto-run` activates `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (`AFMF_GAMESCOPE=1` under Gamescope), disables `PROTON_VKD3D_LOWLATENCY`, halves `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` (`floor(VRR_CAP / 2)`, e.g. `120 FPS` base -> `240 FPS` output on 240 Hz VRR), keeps native RADV Anti-Lag active, mutually excludes `MLFG=1`, hard-locks off (`DISABLE_AFMF=1`) on `competitive-anticheat`, `AppID 594650`, `vr`, and `vr-run`, and auto-disables in Stage 1 crash self-healing.
- **100% Zero-Touch Silent Flatscreen Orchestration (`steam-auto-run`):** Click Play & Forget — silent launches by default (`NO_GUI=1`, zero interrupting `kdialog`/`zenity` popups; interactive dialogs on demand via `FORCE_GUI=1` or `--configure <APPID>`), native Wine Wayland + HDR (`DXVK_HDR=1`, `WAYLANDDRV_SHORTCUT_INHIBIT=0`), XWayland `SDL_VIDEODRIVER=x11` + `SDL_VIDEO_DRIVER=x11` isolation, automatic monitor-refresh VRR capping (`240 FPS` 1:1 on 240 Hz, `120 FPS` half-cap when AFMF active, optional `-6%` headroom `225 FPS` / `112 FPS` via `VRR_MINUS_MARGIN=1`, automatic Gamescope bypass), `PROTON_ADD_CONFIG` / `STEAM_COMPAT_CONFIG` token mapping, and `ananicy-cpp`-aware scheduler chaining.
- **Dedicated VR Launch Orchestrator (`vr-run`):** Scrubs flatscreen VRR/Wayland/Anti-Lag/vkBasalt/MLFG/AFMF overrides (`unset AFMF_ENABLE`, `DISABLE_AFMF=1`), auto-selects the discrete GPU (`MESA_VK_DEVICE_SELECT`), probes WiVRn & xrizer OpenXR/OpenVR paths for Steam Linux Runtime pass-through, and manages ref-counted `vr-mode on/off` sessions (`VR_AUTO_MODE=1`).
- **Unified Qt6 GUI & `curses` TUI Control Center (`steam-auto-ui`):** Five live views (Games & Profiles, System & Telemetry, Library Sync, Logs & Recovery, Benchmarks), 27 built-in UI languages with live runtime switching (`--lang <code>`), smart-default pre-population (`AUTO_OPTISCALER`, `AUTO_HDR_SWITCH`, Mesa 27/RADV), non-blocking background workers, and clean instant window/SIGINT shutdown.
- **Non-Steam Shortcuts (`shortcuts.vdf`):** Safely parsed read-only across `steam-auto-detect`, `steam-auto-sync --report`, and `steam-auto-ui` with per-shortcut `.env` profile support and `vr-run` preservation.
- **Auto-OptiScaler & Upscaler DLL SDK Hints (`AUTO_OPTISCALER=1`, `AUTO_UPSCALER_INFO`):** Distinguishes FidelityFX 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amdxcffx64.dll` -> native `PROTON_FSR4_UPGRADE=1`) from legacy FSR 2 / DLSS / XeSS DLLs, automatically activating `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) on AMD RDNA 3/4 non-anticheat Proton titles while keeping anti-cheat / `594650` / native Linux hard-locked off.
- **Automatic KDE Plasma 6 HDR Switch (`AUTO_HDR_SWITCH=1` by default on Wayland):** Automatically enables HDR on the primary output via `kscreen-doctor` before non-XWayland, non-Gamescope launches when `DXVK_HDR=1` and desktop HDR is disabled, restores SDR cleanly on exit, and performs a zero-flicker no-op when desktop HDR is already active (opt out via `AUTO_HDR_SWITCH=0` or `DXVK_NO_HDR=1`).
- **Silent Frametime Benchmarks (`BENCH=1`):** Runs hidden MangoHud CSV logging (`no_display`), computes `Avg FPS`, `1% Low FPS`, and `P99 (ms)` into `~/.config/steam-auto-profiler/benchmarks/<APPID>.json`, and compares runs side-by-side in `steam-auto-ui`.
- **Unreal Engine 4/5 Detection & RDNA 4 Stability Guards (`v2.4.3`, `AUTO_ENGINE_UE=1`):** Automatically detects Unreal Engine 4/5 titles (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.ucas` / `*.utoc` / `pakchunk*.pak` / `*-WindowsNoEditor.pak` / `*-WindowsClient.pak`), defaults `USE_TRANSFER_QUEUE=0` and `USE_BLEEDING_EDGE=0` on AMD RADV unless explicitly requested (preventing DX12 compute/copy-queue hangs while keeping `PROTON_FSR4_UPGRADE=1` and safe `VKD3D_CONFIG` defaults), mutually excludes `USE_OPTISCALER=1` + `USE_AFMF=1` (preventing swapchain/DXGI layer conflicts), and protects Forza Horizon 6 (`2483190`) and Deep Rock Galactic (`548430`) against RDNA 4 `vkd3d_queue` compute-ring timeouts.
- **Silent Escalating 3-Stage Self-Healing Crash Recovery (`v2.4.3`):** Widened non-blocking crash detection (`< 60s` non-zero exits, kernel `amdgpu` GPU-hang / ring-timeout logs via `journalctl`, Wine/Proton `coredumpctl` segfaults, and `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` signatures — even when Steam's `reaper`/`proton` wrapper returns `exit_code=0` or `CrashReportClient.exe` delays exit past 20s). Deterministically escalates per-AppID (surfaced in `--inspect` and `steam-auto-sync --report`): **Stage 1 (`SAFE_LAYERS`)** disables experimental layers (`USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, `USE_REFLEX_LAYER=0`) and purges per-game shader caches (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`); **Stage 2 (`CONSERVATIVE_XWAYLAND`)** persists `CONSERVATIVE=1`, `USE_SAFEDX12=1` (`VKD3D_CONFIG=no_descriptor_heap,dxr12`), `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`; **Stage 3 (`SAFE_BASELINE`)** strips optional Proton/DXVK/VKD3D overrides to minimal clean Proton defaults. Automatically resets the consecutive crash counter after a clean `>= 120s` (`exit_code=0`) session while preserving the working recovery profile, and always restores Steam Controller Desktop layout (`forceinputappid/413080` + `0`) in the `EXIT` trap.
- **Automatic Mesa Upgrade Shader Cache Cleanup (`steam-auto-clean-shaders` & `--with-mesa-hook`):** Portable cleaner (`--dry-run`, `--user <username>`) and optional pacman post-transaction hook (`95-steam-auto-profiler-mesa-shaders.hook`) triggered on `mesa` / `mesa-git` / `lib32-mesa` / `lib32-mesa-git` upgrades that safely clears Mesa/RADV/Vulkan/Qt, Steam `shadercache/*`, and DXVK/VKD3D/DirectX/Unreal caches while strictly preserving `PrismLauncher` shaderpacks and never disrupting running Steam processes.
- **HTB + CAKE Network QoS Protection (`steam-net-boost`):** Recognizes static root CAKE, LAN-exempted HTB + leaf CAKE hierarchies, and `wan-cake-shaper.service` / `cake-shaper.service`; restores pre-existing qdisc, EEE, and `txqueuelen` atomically with `flock`.

---

## Classification Priority

| Priority | Class | Detection Signal | Default Behavior |
| --- | --- | --- | --- |
| 1 | `competitive-anticheat` | Known competitive AppID or anti-cheat runtime files (EAC, BattlEye, Ricochet, ACE, etc.) | Disables OptiScaler, MLFG, vkBasalt, and async DXVK; enables low-latency and session network QoS |
| 2 | `vr` | VR runtimes/manifests (`openvr_api.dll`, `openxr_loader.dll`, `*.vrmanifest`, or `vr-run` shortcut) | Exports `AUTO_IS_VR=1`; `steam-auto-sync` assigns and preserves `vr-run %command%` automatically |
| 3 | `native-fsr4` / `native-fsr` | Modular FidelityFX SDK 3.1+ / `amdxcffx64.dll` | Prefers native driver-level `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_RDNA3_UPGRADE=1` |
| 4 | `legacy-upscaler` | DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline, or FSR 2/3.0 DLLs | Auto-enables `USE_OPTISCALER=1` on AMD RDNA 3/4 (opt-out via `OPTISCALER=0` / `CONSERVATIVE=1`) and upstream `PROTON_*_UPGRADE=1` fallback |
| 5 | `standard` | No anti-cheat, VR, or modern upscaler detected | Uses safe native Wayland + low-latency VRR profile |

---

## Quick Start

### 1. Install

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

Optional installer flags can be combined:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater
```

- `--with-net-boost`: installs `/usr/local/bin/steam-net-boost`, `/usr/local/share/steam-auto-profiler/rules.json`, and a validated passwordless sudoers rule.
- `--compat-cachy-run`: installs a `/usr/local/bin/cachy-run` forwarding shim (removing any stale `.bak`).
- `--with-auto-sync`: installs and enables the systemd user `steam-auto-profiler-sync.path` watcher.
- `--with-proton-updater`: installs and enables the systemd user `steam-auto-proton-update.timer` daily updater for Proton-CachyOS SLR (`gcc` or `--toolchain llvm`).
- `--with-steam-controller`: installs `/etc/udev/rules.d/61-steam-controller-2026.rules` for Steam Controller 2026 (`Triton`/`Proteus`) and Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) with consistent `ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` permissions, `ModemManager` ignore, and zero-latency disabled USB selective suspend.
- `--with-mesa-hook`: installs `/usr/local/bin/steam-auto-clean-shaders` and `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` to automatically wipe stale Mesa/RADV/Steam shader caches on `mesa` / `mesa-git` / `lib32-mesa` / `lib32-mesa-git` upgrades.
- `--uninstall`: cleanly removes all installed binaries, `rules.json`, desktop entry, shim, sudoers rule, udev rules, Mesa pacman hook, and user units.

### 2. Audit & Launch Templates

```bash
# Read-only CachyOS / Linux gaming readiness audit (+ optional safe user-space cleanup)
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale

# Structured JSON launch preview & sanitized bug-report diagnostic bundle
steam-auto-run --dry-run --json 1091500
steam-auto-run --export-diag 1091500 --output diag.txt

# Inspect any Steam AppID or Non-Steam shortcut without launching
steam-auto-run --inspect 2357570
steam-auto-detect --inspect --json 2357570

# Bypass the self-invalidating hardware/audio/app cache when debugging
SAP_NO_CACHE=1 steam-auto-run --dry-run 1091500

# Open the unified Control Center (auto-selects Qt6 GUI or curses TUI)
steam-auto-ui
steam-auto-ui --gui --lang fi
steam-auto-ui --tui
steam-auto-ui --check
```

**Steam Launch Options Templates:**

```text
# Standard / Competitive flatscreen games
steam-auto-run %command%

# VR titles (OpenXR / WiVRn / xrizer / SteamVR)
vr-run %command%

# Frame generation (automatically disables Anti-Lag, AFMF & VRR caps)
MLFG=1 steam-auto-run %command%

# Opt in to user-space afmf-linux frame generation on a specific non-AC title (default 0)
AFMF=1 steam-auto-run %command%

# Silent 60s MangoHud frametime benchmark + Auto KDE Plasma 6 HDR
BENCH=1 AUTO_HDR_SWITCH=1 steam-auto-run %command%

# Optional -6% VRR safety margin (e.g. 225 FPS on 240 Hz)
VRR_MINUS_MARGIN=1 steam-auto-run %command%

# Baseline conservative mode (disables all v2.2 experimental defaults)
CONSERVATIVE=1 steam-auto-run %command%

# Lutris / Heroic / UMU Launcher
GAMEID=umu-2357570 steam-auto-run %command%
```

### 3. Batch Library Sync (Close Steam First)

```bash
steam-auto-sync --report              # Read-only table (Steam + Non-Steam shortcuts)
steam-auto-sync --dry-run             # Preview launch option updates across localconfig.vdf
steam-auto-sync                       # Apply steam-auto-run / vr-run across Steam libraries
steam-auto-sync --sanitize --dry-run  # Preview cleanup of legacy/orphan flags
steam-auto-sync --sanitize            # Clean messy launch strings (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migrate ~/.config/cachy-run/profiles/*.env
```

---

## Architecture & Guardrails

Steam Auto-Profiler consists of eight focused tools in `bin/` backed by a shared declarative registry (`share/rules.json`):

| Tool | Role |
| --- | --- |
| `steam-auto-run` | Zero-touch silent flatscreen orchestrator, `environment.d` live config loader, Native Wayland & PipeWire router, `--doctor [--clean-stale]`, `--dry-run [--json]`, `--export-diag`, `--ui`, `--last-log`, `--list-profiles`, `BENCH=1`, `AUTO_HDR_SWITCH=1`, smart 3-stage self-healing with automatic version/age expiry |
| `vr-run` | Dedicated VR orchestrator, flatscreen override scrubbing, dGPU selection, WiVRn/xrizer probing, `openvrpaths.vrpath` self-healing, ref-counted `vr-mode` & AMD VR power profile |
| `steam-auto-ui` | Unified PyQt6/PySide6 GUI & stdlib `curses` TUI control center with 27-language live i18n, `--dry-run --json` live preview, Steam running guard & stack watchdog telemetry |
| `steam-auto-detect` | Single-pass game directory & `shortcuts.vdf` heuristic classifier with 3-layer self-invalidating cache (`hw.env`, `audio.env`, `app-<APPID>.env`; bypass with `SAP_NO_CACHE=1`) |
| `steam-auto-sync` | Atomic `flock`-protected VDF lossless span editor, VR auto-assignment, `--sanitize`, `--migrate-cachy-run`, `--keep-backups N` |
| `steam-auto-proton-update` | Automated user-space Proton-CachyOS SLR updater (`gcc`/`llvm`, SHA-512 verification, `flock`, rollback, Proton contract drift audit) |
| `steam-net-boost` | Optional `flock`-protected session QoS helper (`on`/`off`/`status`) preserving static root CAKE and HTB + CAKE hierarchies |
| `steam-auto-clean-shaders` | Safe privilege-dropping Mesa/RADV/Vulkan/Qt/Steam/DXVK/VKD3D/Unreal shader cache cleaner (`--dry-run`, `--user`, `--hook`) preserving `PrismLauncher` shaderpacks |

Key built-in mutual-exclusion rules:
- **FSR 4 / OptiScaler vs vkBasalt:** `ENABLE_VKBASALT=0` is enforced whenever `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1`, or `USE_OPTISCALER=1` (prevents double-sharpening and HDR10 clipping).
- **MLFG vs Low-Latency / VRR Caps:** `MLFG=1` sets `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, unsets `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` / `DXVK_FRAME_PACE`, and adds `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` on AMD RDNA 3.
- **Smart Experimental-by-Default Matrix (`v2.2.0` — Mesa 27.0 / RDNA 4 & Proton-CachyOS 11.0):**
  - **Driver-Level AMD RADV Defaults (Safe across ALL classes including `competitive-anticheat`):**
    - `USE_TRANSFER_QUEUE=0` on RDNA 4 / Mesa 27 (default `1` on RDNA 3 non-UE non-Godot non-guarded titles; opt in via `TRANSFER_QUEUE=1`), exporting `RADV_EXPERIMENTAL=...,transfer_queue` and driconf `radv_enable_transfer_queue=true` (Mesa 27 enables SAM/ReBAR automatically; legacy `sam` is stripped).
    - `USE_NATIVE_ANTILAG=1` (`NATIVE_ANTILAG=0|1`): automatically enabled on AMD GPUs (when `USE_MLFG=0`), using Mesa 26.3+/27.0 driver-native `VK_AMD_anti_lag` (`ENABLE_LAYER_MESA_ANTI_LAG=0`) instead of the legacy external Vulkan layer.
    - `USE_VK_VIDEO_DECODE=1` (`VK_VIDEO_DECODE=0|1`): automatically enabled on AMD GPUs, exporting deduplicated `RADV_EXPERIMENTAL=video_decode` (stripping unstable `video_encode`/`lowlatencydec`/`lowlatencyenc` unless caller-explicit).
  - **Ultra Bleeding-Edge Default (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Automatically enabled for non-anticheat Proton titles (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, outside guarded titles), activating `VKD3D_CONFIG="descriptor_heap,dxr12,force_bindless_texel_buffer"`, `VKD3D_FEATURE_LEVEL="12_2"`, `VKD3D_SHADER_MODEL="6_8"` (experimental RDNA 4 `hic,bfloat16,msrtss` gated behind explicit `RADV_EXP_COMPUTE=1`), `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` general / `200` competitive), `PROTON_FSR4_UPGRADE=1` on RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` on RDNA 3 for Proton-CachyOS), optional `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`), headphones-only 3D spatial audio (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1` on Proton-CachyOS via generic PipeWire `device.form-factor` / `icon` / `port` detection and virtual filter-chain parent tracing; `0` on speakers and built-in binaural titles like `594650` CrySpatial; opt-in non-clobbering `USE_OPENAL_HRTF=0|1|auto`), `PROTON_NATIVE_AGS=1` on AMD, `PROTON_USE_WOW64=1` (`wow64`), and `WAYLANDDRV_RAWINPUT=1` (strictly scoped to native Wayland outside Gamescope when Steam Controller mode is `off`). **Low-Latency-First:** frame generation (`USE_MLFG`, `USE_AFMF`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`) stays `0` by default and is opt-in per game/profile on non-anti-cheat titles (explicitly enabling FG automatically yields `PROTON_VKD3D_LOWLATENCY=0`). Optional non-clobbering `DXVK_LOW_LATENCY_OFFSET` and `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` merge into `DXVK_CONFIG` when set. Hard-blocked (`=0`) on `competitive-anticheat`, `AppID 594650`, and native Linux games. Legacy Vulkan <1.3 non-AC GPUs automatically select `PROTON_DXVK_SAREK=1` (`dxvksarek`). `steam-auto-proton-update` supports both default `gcc` and experimental `--toolchain llvm` Proton-CachyOS SLR builds.
  - **Opt-In Reflex -> Anti-Lag 2 Layer (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Disabled by default on RDNA 4 (`Korthos-Software/low_latency_layer#39`) and when `PROTON_VKD3D_LOWLATENCY=1` is active; auto-activates on older AMD non-anticheat titles shipping Reflex/Streamline/DLSS DLLs when safe, and hard-blocked (`=0`) in `competitive-anticheat` / `MLFG=1` / native Linux games.
  - **Auto-OptiScaler & Auto-HDR Defaults (`v2.3.0`):** On AMD RDNA 3/4, `legacy-upscaler` Proton titles automatically activate `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`); on KDE Plasma 6 Wayland with `kscreen-doctor` and `DXVK_HDR=1`, `AUTO_HDR_SWITCH=1` activates automatically (no-op if HDR is already on, auto-toggle + SDR restore if off).
  - **Low-Latency-First Frame Generation (`USE_AFMF=0` default):** User-space `afmf-linux` (`VK_LAYER_AFMF`, env-gated via `AFMF_ENABLE=1`) stays `0` by default so DX12/DX11 low-latency pacing stays active. When explicitly opted in (`AFMF=1`), `steam-auto-run` sets `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (+ `AFMF_GAMESCOPE=1` under Gamescope), disables `PROTON_VKD3D_LOWLATENCY`, halves `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` (`floor(VRR_CAP / 2)`), mutually excludes `MLFG=1`, and hard-locks `DISABLE_AFMF=1` on `competitive-anticheat`, `AppID 594650`, `vr`, and `vr-run`.
  - **Explicit `=0` Opt-Out, `CONSERVATIVE=1` & Legacy `.env` Inheritance:** Every toggle supports explicit `=0` opt-out via env var (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) or per-game `.env` (`USE_*=0`), `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) disables all experimental defaults at once, and older `.env` files missing newer keys inherit the smart defaults automatically. `USE_MLFG` and `USE_XWAYLAND` remain opt-in (`=0`) by default.
- **Hunt: Showdown 1896 (`AppID 594650`) Compatibility Guard & Diagnostics:** Automatically enforces `competitive-anticheat`, `USE_XWAYLAND=1` (`PROTON_ENABLE_WAYLAND=0`), `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, and `USE_NET_OPT=1`; `--doctor` and `steam-auto-ui` also inspect Steam `config/config.vdf` `CompatToolMapping` for `594650` and warn when unset or mapped to `proton-cachyos*` (advising Valve's `Proton 11.0-2` or `Proton Hotfix`).
- **Steam Controller (2026, `Triton`/`Proteus`) & Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) Next-Gen Routing:**
  - `USE_STEAM_CONTROLLER=auto` (default; selectable across `Auto`, `Wayland + HDR`, `XWayland`, and `Off` in `steam-auto-ui` across all 27 languages, with legacy `1`/`0` compatibility) detects connected Valve 2026 hardware via `/sys/bus/usb/devices/*` and `/sys/class/hidraw/*` (including BLE) and selects **`wayland-hdr`** on Wayland sessions (or `xwayland` on X11).
  - **`wayland-hdr`** keeps native `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) without forcing `LD_PRELOAD` overlay overhead, explicitly exports `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitting `sdlinput`), suppresses `WAYLANDDRV_RAWINPUT`, automatically runs `steam steam://forceinputappid/<APPID>` with a background `udevadm` mid-game sleep/reconnect watcher so full Steam Input layouts (paddles L4/R4/L5/R5, trackpads, gyro) stay locked, and restores Desktop touchpad layout (`steam://forceinputappid/413080` then `0`) on exit. Use `steam-auto-run --reapply-input <APPID|0>` for manual re-triggering, or `xwayland` as a fallback for engines requiring XWayland Steam Input.
- **Modern DX12 vs Safe DX12:** Exports `PROTON_NATIVE_AGS=1` on AMD and `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` by default; `SAFEDX12=1` switches safely to `VKD3D_CONFIG=dxr12` and omits `vkd3dbindlesstb`.
- **Compat-Token Mapping & Retired Flag Purge:** Maps managed features into both `PROTON_ADD_CONFIG` and `STEAM_COMPAT_CONFIG` (`wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`) while purging retired Proton/Wine variables (`PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_MEDIA_USE_GST`, `PROTON_MEDIA_FORCE_GST`, `PROTON_ENABLE_MEDIACONV`, `PROTON_FSR3_UPGRADE`, `PROTON_VKD3D_HEAP`, `WINEPULSE_FAST_POLLING`).

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/USER_GUIDE.md](docs/USER_GUIDE.md) for the full technical specification.

---

## Languages & Documentation

All guides are complete, up-to-date practical references covering Steam Auto-Profiler, and `steam-auto-ui` supports all 27 languages natively via `--lang <code>` or the in-app language switcher.

| Region / Group | Languages | Index / Guides |
| --- | --- | --- |
| **Canonical English** | English (`en`) | [User Guide](docs/USER_GUIDE.md) · [Architecture](docs/ARCHITECTURE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md) · [Master i18n Index](docs/i18n/README.md) |
| **Nordic / Featured** | Finnish (`fi`) | [Nordic Index](docs/i18n/nordic/README.md) · [Suomi (fi)](docs/i18n/nordic/USER_GUIDE.fi.md) |
| **CIS / СНГ** | Russian (`ru`), Ukrainian (`uk`), Belarusian (`be`), Kazakh (`kk`), Uzbek (`uz`), Armenian (`hy`), Azerbaijani (`az`), Kyrgyz (`ky`), Tajik (`tg`) | [CIS Index](docs/i18n/cis/README.md) · [ru](docs/i18n/cis/USER_GUIDE.ru.md) · [uk](docs/i18n/cis/USER_GUIDE.uk.md) · [be](docs/i18n/cis/USER_GUIDE.be.md) · [kk](docs/i18n/cis/USER_GUIDE.kk.md) · [uz](docs/i18n/cis/USER_GUIDE.uz.md) · [hy](docs/i18n/cis/USER_GUIDE.hy.md) · [az](docs/i18n/cis/USER_GUIDE.az.md) · [ky](docs/i18n/cis/USER_GUIDE.ky.md) · [tg](docs/i18n/cis/USER_GUIDE.tg.md) |
| **Slavic** | Polish (`pl`), Czech (`cs`), Slovak (`sk`), Bulgarian (`bg`), Serbian (`sr`), Croatian (`hr`), Slovenian (`sl`) *(plus East Slavic links)* | [Slavic Index](docs/i18n/slavic/README.md) · [pl](docs/i18n/slavic/USER_GUIDE.pl.md) · [cs](docs/i18n/slavic/USER_GUIDE.cs.md) · [sk](docs/i18n/slavic/USER_GUIDE.sk.md) · [bg](docs/i18n/slavic/USER_GUIDE.bg.md) · [sr](docs/i18n/slavic/USER_GUIDE.sr.md) · [hr](docs/i18n/slavic/USER_GUIDE.hr.md) · [sl](docs/i18n/slavic/USER_GUIDE.sl.md) |
| **Major Global** | Spanish (`es`), German (`de`), French (`fr`), Portuguese (`pt`), Italian (`it`), Japanese (`ja`), Korean (`ko`), Simplified Chinese (`zh-CN`), Turkish (`tr`) | [Global Index](docs/i18n/global/README.md) · [es](docs/i18n/global/USER_GUIDE.es.md) · [de](docs/i18n/global/USER_GUIDE.de.md) · [fr](docs/i18n/global/USER_GUIDE.fr.md) · [pt](docs/i18n/global/USER_GUIDE.pt.md) · [it](docs/i18n/global/USER_GUIDE.it.md) · [ja](docs/i18n/global/USER_GUIDE.ja.md) · [ko](docs/i18n/global/USER_GUIDE.ko.md) · [zh-CN](docs/i18n/global/USER_GUIDE.zh-CN.md) · [tr](docs/i18n/global/USER_GUIDE.tr.md) |

---

## Contributing

Bug reports, per-game rules, and anti-cheat guardrail submissions are welcome via the [issue forms](https://github.com/Renaus-FI/steam-auto-profiler/issues/new/choose). See [CONTRIBUTING.md](CONTRIBUTING.md) for local quality gates and [CHANGELOG.md](CHANGELOG.md) for release history.

---

## License

MIT — see [LICENSE](LICENSE). Security disclosures follow [SECURITY.md](SECURITY.md).
