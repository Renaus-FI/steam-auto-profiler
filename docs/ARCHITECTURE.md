# Steam Auto-Profiler Architecture

## Design Goal

Deliver a deterministic, zero-bloat, context-aware launch pipeline and control center for Steam on Linux (KDE Plasma 6 / Wayland, GNOME, wlroots, X11, and Gamescope) without vendoring Proton runtimes, injecting third-party binaries, or forcing users to maintain fragile environment strings.

---

## Component Topology

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    steam-auto-ui (PyQt6 / PySide6 / curses)             │
│  5 Views: Games & Profiles | Telemetry | Sync | Logs | Benchmarks       │
│  27-language live i18n · Daemon worker threads · Cancellable Popen PG   │
└───────────┬─────────────────────┬────────────────────┬──────────────────┘
            │                     │                    │
            ▼                     ▼                    ▼
                                  ┌────────────────────────┐
                                  │     share/rules.json   │
                                  │ Single source of truth │
                                  │ PCI/AppIDs/Proton vars │
                                  └───────────┬────────────┘
                                              │
            ┌─────────────────────────────────┴──────────────────────────┐
            ▼                                 ▼                          ▼
  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────────────┐
  │ steam-auto-detect│  │ steam-auto-sync  │  │ steam-auto-run / vr-run│
  │ 3-layer cache    │  │ Atomic flock VDF │  │ Launch orchestrators   │
  │ shortcuts.vdf RO │  │ span editor &    │  │ --dry-run --json       │
  │ AUTO_IS_VR / SDK │  │ backup pruner    │  │ --export-diag / Expiry │
  └──────────────────┘  └──────────────────┘  └───────────┬────────────┘
                                                          │
                                                          ▼
                                              ┌────────────────────────┐
                                              │    steam-net-boost     │
                                              │ flock ref-counted QoS  │
                                              │ HTB + CAKE preserving  │
                                              └────────────────────────┘
```
*Plus `bin/steam-auto-proton-update` (user-space Proton-CachyOS SLR updater with SHA-512 verification, `flock`, rollback, and `PROTON_*` contract drift audit) and `bin/steam-auto-clean-shaders` (privilege-dropping pacman hook cleaner).*

---

## 1. Heuristic Classifier (`bin/steam-auto-detect`)

- **Library & Shortcut Discovery:** Scans standard and Flatpak Steam roots and secondary libraries listed in `libraryfolders.vdf`. Also checks native PipeWire routing (`AUTO_PIPEWIRE=1`), active overlay mode (`AUTO_OVERLAY_MODE`), and Valve Steam Controller 2026 USB/BLE hardware (`SAP_USB_DIR` / `SAP_HIDRAW_DIR`). When no Steam `appmanifest_<APPID>.acf` matches, falls back to a read-only binary parser for `userdata/*/config/shortcuts.vdf` (preserving exact bytes on disk).
- **Single-Pass Directory Traversal:** Performs one pruned `find` (depth `<= 10`, skipping `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`) to classify titles in strict precedence order:
  1. `competitive-anticheat` (known competitive AppIDs + anti-cheat DLL/SYS/EXE/SO signatures)
  2. `vr` (`openvr_api.dll`/`so`, `openxr_loader.dll`/`so*`, `*.vrmanifest`, or `vr-run`/`-vr` shortcut flags -> `AUTO_IS_VR=1`)
  3. `native-fsr4` / `native-fsr` (modular FidelityFX SDK 3.1+ & `amdxcffx64.dll`)
  4. `legacy-upscaler` (`nvngx_dlss*.dll`, `libxess*.dll`, `sl.interposer.dll`, `ffx_fsr2*.dll`, `ffx_fsr3*.dll`)
  5. `standard`
- **Reflex / Streamline / DLSS, Native FG, 2D/Tool & Hardware-Aware Smart Defaults (`v2.2.0` / `v2.3.0` / `v2.4.0`):** Detects `sl.reflex.dll`, `sl.interposer.dll`, and `nvngx_dlss*.dll` (`AUTO_HAS_REFLEX=1`), detects built-in Frame Generation libraries (`amd_fidelityfx_framegeneration*.dll`, `ffx_fsr3fg*.dll`, `ffx_frameinterpolation*.dll`, `nvngx_dlssg*.dll`, `sl.dlss_g*.dll`, `libxefg*.dll`, `xefg*.dll`, OptiScaler FG -> `AUTO_HAS_NATIVE_FG=1`), classifies Steam tools/runtimes and 2D/Electron-only apps (`AUTO_IS_TOOL_OR_2D=1`), probes user-space/system Vulkan implicit layer manifests for `VK_LAYER_AFMF` (`AUTO_AFMF_INSTALLED`), probes AMD RDNA 3/4 PCI IDs via `SAP_DRM_DIR`/`/sys/class/drm`, and computes hardware- and class-aware defaults (`AUTO_AFMF`, `AUTO_TRANSFER_QUEUE`, `AUTO_NATIVE_ANTILAG`, `AUTO_VK_VIDEO_DECODE`, `AUTO_REFLEX_LAYER`, `AUTO_BLEEDING_EDGE`, `AUTO_OPTISCALER=1` for AMD RDNA 3/4 `legacy-upscaler` titles, and `AUTO_HDR_SWITCH=1` on Wayland with `kscreen-doctor`) plus a pure `smart_defaults` map in `--json` for `steam-auto-ui`.
- **3-Layer Self-Invalidating Cache (`XDG_CACHE_HOME/steam-auto-profiler/cache-v1/`):**
  - `hw.env` keyed on kernel release, DRM `card[0-9]*` `vendor`/`uevent`, Vulkan ICD / `libvulkan_radeon.so` stats, and AFMF manifest stat.
  - `audio.env` keyed on live `pactl get-default-sink`, PipeWire socket inode/mtime, and user PipeWire config dir mtimes (reacts immediately to headphone/speaker swaps).
  - `app-<APPID>.env` keyed on detector script stat, `rules.json` stat, `config.vdf`, active compat slot symlink/`version`/`.sap-managed.json`, `appmanifest_<APPID>.acf`, `localconfig.vdf`, and `shortcuts.vdf` stats.
  - Automatically bypassed whenever `SAP_NO_CACHE=1` or any `SAP_*` override variable is set (unless `SAP_FORCE_CACHE=1`).
- **Declarative Rules Registry (`share/rules.json`):** Single source of truth for GPU PCI IDs, Steam Controller 2026 PIDs, ignored/tool/anti-cheat AppIDs, retired/managed `PROTON_*` vars, vkBasalt presets, and per-AppID guards (`594650`, `2073850` `#369`, `1172620` `#3501`, `2483190`, `548430`, `2668510`, `1174180`, `5246700`, `5592220`). All tools fail-open cleanly to inline defaults if absent.
- **Compat-Token Preview:** Computes `AUTO_PROTON_ADD_CONFIG` respecting saved `.env` profiles and runtime overrides (`SAFEDX12=1`, `FSR4=0`, `USE_FSR4=0`, `CONSERVATIVE=1`, explicit `=0` opt-outs, and anti-cheat guards).

---

## 2. Flatscreen Pre-Launch Orchestrator (`bin/steam-auto-run`)

- **Structured JSON Preview (`--dry-run --json`), Sanitized Diagnostics (`--export-diag`), Contract Drift & Self-Healing Expiry:**
  - `steam-auto-run --dry-run --json <APPID>` emits a versioned JSON payload consumed directly by `steam-auto-ui` `preview_env_structured()` (with safe plain-text fallback for older binaries).
  - `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` generates a scrubbed report matching `.github/ISSUE_TEMPLATE/bug_report.yml`, redacting `/home/<user>`, usernames, hostnames, emails, Steam64 IDs, `userdata/<id>`, private IPs/MACs, and personal audio sink names.
  - `recovery-*.state` records `RECORDED_PROTON_VERSION`, `RECORDED_MESA_VERSION`, and `RECORDED_EPOCH` atomically under `flock`; stale states are automatically archived into `recovery-archive/` when Proton or Mesa upgrades or after 30 days (legacy states without version/epoch remain intact until mtime > 30 days).
  - `--doctor` (with optional `--clean-stale`) and `steam-auto-proton-update --audit-contract` scan the active `proton-cachyos*` script for `PROTON_*` drift against `share/rules.json`.
- **Safe `.env` & `environment.d/*.conf` Loading:** Allowlist-only parsers (`load_environment_d_defaults` and `load_profile_safe`) supporting CRLF and quoted values while rejecting shell command substitutions (`$(...)`, backticks), unknown keys, and `;` (strictly permitted only on multi-option `DXVK_CONFIG` and `PROTON_OPTISCALER_CONFIG`), with deterministic precedence (`Caller Env > Per-Game .env > environment.d/*.conf > Smart Defaults`).
- **Official Steam Overlay & Native Wayland + PipeWire Routing:**
  - Always executes flatscreen Proton titles inside the official Steam launcher using native `winewayland.drv` (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `WINE_DISABLE_VULKAN_OPWR=1`) and PipeWire (`PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`, `pipewire` compat token) + dynamic `PROTON_DISCORD_BRIDGE=1` (auto-enabled when a Discord/Vesktop/Equibop IPC socket or process is detected; override via `SAP_DISCORD_IPC=0|1`), without automatic XWayland overlay fallbacks. Preserves inherited `MESA_SHADER_CACHE_MAX_SIZE` (defaulting to `16G` only when unset), purges Valve's debug-only `PROTON_ENABLE_MEDIACONV` unless explicitly passed by the caller, and strips `WAYLANDDRV_*` alongside `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*` on native Linux titles.
  - Keeps `LD_PRELOAD` clean (`OVERLAY_MODE=disabled`) by default; `KEEP_OVERLAY=1` preserves `LD_PRELOAD` (`OVERLAY_MODE=steam-overlay`) on native Wayland, while `NO_OVERLAY=1` sets `DISABLE_VK_LAYER_VALVE_steam_overlay_1=1`.
- **Discrete GPU & Hardware Detection:** Selects the highest-VRAM discrete GPU (`vram > 2 GiB` and `vram >= best_vram`, or non-`boot_vga` fallback) for `MESA_VK_DEVICE_SELECT`. RDNA 3 / RDNA 4 PCI ID probing runs only when `GPU_VENDOR=amd`.
- **VRR Frame Capping:** Probes active display refresh once (after profile load) via `kscreen-doctor` (Plasma 6 `*` active mode + legacy `Hz` fallback), `wlr-randr`, or `xrandr`. Applies 1:1 refresh by default, `-6%` when `VRR_MINUS_MARGIN=1`, and suppresses DXVK/VKD3D frame caps inside Gamescope unless `VRR_CAP` is explicit.
- **Mutual-Exclusion Invariants & v2.2 Smart Experimental-by-Default Stack Guards:**
  - `ENABLE_VKBASALT=0` whenever `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1`, `USE_OPTISCALER=1`, or `USE_BLEEDING_EDGE=1`.
  - `USE_MLFG=1` enforces `USE_AFMF=0`, `DISABLE_AFMF=1` (unsetting `AFMF_ENABLE`), `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, unsets `DXVK_FRAME_RATE`/`VKD3D_FRAME_RATE`/`DXVK_FRAME_PACE`, and sets `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` on RDNA 3.
  - **Low-Latency-First Frame Generation (`USE_AFMF=0` default, opt-in `AFMF=1`):** Keeps `PROTON_DXVK_LOWLATENCY=1` / `PROTON_VKD3D_LOWLATENCY=1` active by default. When explicitly opted in (`USE_AFMF=1`), exports `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (+ `AFMF_GAMESCOPE=1` in Gamescope), forces `PROTON_MLFG_UPGRADE=0` / `MLFG_UPGRADE=0` and `ENABLE_LAYER_MESA_ANTI_LAG=0`, disables `PROTON_VKD3D_LOWLATENCY`, and halves `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` to `floor(AUTO_VRR_CAP / 2)`. Hard-locked off (`USE_AFMF=0`, `unset AFMF_ENABLE`, `DISABLE_AFMF=1`) on `competitive-anticheat`, `AppID 594650`, `vr`, SteamVR (`250820`), `-vr`/`--vr`, and `vr-run`.
  - `competitive-anticheat` forces `USE_OPTISCALER=0`, `USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`, `USE_REFLEX_LAYER=0`, `USE_BLEEDING_EDGE=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_SAREK=0`, `PROTON_DXVK_GPLASYNC=0`, `PROTON_DXVK_LLASYNC=0`, and unsets `AFMF_ENABLE`, `PROTON_USE_WOW64`, `PROTON_MEDIA_FORCE_GST`, `VKD3D_FEATURE_LEVEL`, `VKD3D_SHADER_MODEL`, `WAYLANDDRV_RAWINPUT` (while preserving safe driver-level AMD RADV defaults `transfer_queue`, `native_antilag`, and `video_decode`).
  - **Hunt: Showdown 1896 (`AppID 594650`):** Enforces `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1`, and audits `config/config.vdf` `CompatToolMapping` in `--doctor` and `steam-auto-ui` (recommending Valve `Proton 11.0-2` / `Proton Hotfix`).
  - **Smart Experimental-by-Default (`v2.2.0`–`v2.6.x`), Low-Latency-First, Explicit `=0`/`=1` Overrides & `CONSERVATIVE=1`:** Driver-level AMD RADV defaults (`AUTO_NATIVE_ANTILAG=1`, `AUTO_TRANSFER_QUEUE=0` on RDNA 4 / `1` on RDNA 3 non-UE non-Godot non-guarded titles via `RADV_EXPERIMENTAL=transfer_queue`, `AUTO_VK_VIDEO_DECODE=1` via `video_decode`) are active across classes; non-anticheat Proton titles default to `AUTO_BLEEDING_EDGE=1` (`VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_RDNA3_UPGRADE=1`, optional `PROTON_FSR4_MODEL`/`FSR4_MODEL`, `PROTON_NATIVE_AGS=1` on AMD, `PROTON_USE_WOW64=1`, and `WAYLANDDRV_RAWINPUT=1` strictly on native Wayland outside Gamescope; experimental RDNA 4 `hic,bfloat16,msrtss` requires explicit `RADV_EXP_COMPUTE=1`), and `LOW_LATENCY_LAYER` defaults `0` on RDNA 4 (`Korthos-Software/low_latency_layer#39`). **Low-Latency-First:** default/auto mode keeps `USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`, `PROTON_MLFG_UPGRADE=0`, and `MLFG_UPGRADE=0` (omitting the `mlfg` token) so `PROTON_DXVK_LOWLATENCY=1` and `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` general / `200` competitive) stay active alongside FSR 4 upscaling; explicit opt-in FG (`USE_MLFG=1`, `USE_AFMF=1`, `PROTON_MLFG_UPGRADE=1`, `MLFG_UPGRADE=1`) automatically disables `PROTON_VKD3D_LOWLATENCY`. Optional `DXVK_LOW_LATENCY_OFFSET` / `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` merge into `DXVK_CONFIG` without clobbering user entries. `PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1` auto-enable strictly on headphones/headsets for Proton-CachyOS via generic PipeWire inspection (`device.form-factor`, `device.icon-name`/`device.icon_name`, `Active Port`, and virtual filter-chain downstream parent tracing through `target.object` / `node.link-group` / `PipeWire:Interface:Link` / `pw-link -l`, matching `winepipewire.drv`'s `PW_KEY_DEVICE_FORM_FACTOR` check), stay `0` on speakers and built-in binaural titles (e.g., `594650` CrySpatial), and strip cleanly on native Linux / Valve Proton / GE-Proton. Optional `USE_OPENAL_HRTF=0|1|auto` (default `0`) writes a cached `ALSOFT_CONF` only when no caller `ALSOFT_CONF` or user `~/.alsoftrc` / `~/.config/alsoft.conf` exists. `PROTON_DXVK_SAREK` is strictly gated to legacy Vulkan <1.3 non-AC GPUs; Intel GPUs disable `PROTON_VKD3D_LOWLATENCY` by default. `2073850` (THE FINALS) includes a version-aware XWayland guard for Proton-CachyOS `11.0-20261203`/`20261204` (`#369`). `steam-auto-sync --sanitize` strips managed wrappers from ignored Steam runtime/tool AppIDs (including `4690330`). All shorthand and `USE_*` overrides support explicit `=0` and `=1`, and `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) disables experimental defaults cleanly.
  - **Steam Controller 2026 Routing (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** Detects Valve `28de:{1302,1303,1304,1305,1005,1007}` via `/sys/bus/usb/devices/*` (`SAP_USB_DIR`) and `/sys/class/hidraw/*` (`SAP_HIDRAW_DIR`). In `wayland-hdr` mode, preserves `winewayland.drv` + `DXVK_HDR=1` without forcing `LD_PRELOAD`, suppresses `WAYLANDDRV_RAWINPUT`, sets `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitting `sdlinput`), spawns an isolated `setsid` watcher process group that triggers `steam steam://forceinputappid/<APPID>` (~3s + ~8s) and re-applies on debounced (`>= 2s`) `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` wake/reconnect events, and tears down the watcher + restores Desktop layout (`steam://forceinputappid/413080` then `0`) inside the unified `EXIT`/`INT`/`TERM` trap. Also exposes `--reapply-input <APPID|0>` and `--with-steam-controller` udev rule installation.
  - `USE_SAFEDX12=0` exports `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` and `vkd3dbindlesstb`; `SAFEDX12=1` sets safe `VKD3D_CONFIG=dxr12` and omits `vkd3dbindlesstb`.
- **Compat-Token Mapping & Retired Flag Purge:** Appends managed tokens (`wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`) into both `PROTON_ADD_CONFIG` and `STEAM_COMPAT_CONFIG` without clobbering existing values, while purging retired variables (`PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_MEDIA_USE_GST`, `PROTON_MEDIA_FORCE_GST`, `PROTON_ENABLE_MEDIACONV`, `PROTON_FSR3_UPGRADE`, `PROTON_VKD3D_HEAP`, `WINEPULSE_FAST_POLLING`).
- **Zero-Touch Silent Launch & XWayland SDL Isolation (`v2.3.0`):** `NO_GUI=1` is the default so games with no saved `.env` apply smart defaults and launch immediately with zero interrupting `kdialog`/`zenity` popups (`FORCE_GUI=1` and `--configure <APPID>` remain available on demand). Under `USE_XWAYLAND=1`, both `SDL_VIDEODRIVER=x11` and `SDL_VIDEO_DRIVER=x11` are explicitly exported so inherited `SDL_VIDEO_DRIVER=wayland` from `~/.config/environment.d/` never leaks into XWayland games (e.g. AppID `594650`).
- **Enhanced System Doctor (`--doctor`):** Performs read-only checks for Vulkan RADV extensions (`VK_AMD_anti_lag`, `VK_EXT_descriptor_heap`, `VK_KHR_maintenance12`), RADV VCN video decode/encode, active overlay & PipeWire routing, user-space `afmf-linux` (`VK_LAYER_AFMF`) installation & `AFMF_ENABLE=1` env-gate status (`[OK]` / `[INFO]`, never `[WARN]` if absent), CachyOS gaming stack (`scx_cake`, `bpftune`/`bpftune-gaming`, `cachyos-drm-awaiter`, `game-devices-udev`, `systemd-oomd`), Hunt `594650` `config.vdf` mapping, Steam Controller 2026 udev rules / `power/control=on` / `ModemManager` ignore, and automatic Mesa shader-cleanup pacman hook status (`95-steam-auto-profiler-mesa-shaders.hook` + `pending-shader-cleanup` flag).
- **Auto KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` by default on Wayland):** Automatically enabled for non-XWayland, non-Gamescope launches when `kscreen-doctor` is present and `DXVK_HDR=1`. Detects the primary enabled output and current HDR state via `kscreen-doctor -o`; skips toggling when desktop HDR is already enabled, or enables HDR from SDR and restores SDR cleanly in the unified `EXIT`/`INT`/`TERM` trap. Honors explicit `AUTO_HDR_SWITCH=0` or `DXVK_NO_HDR=1`.
- **Silent Benchmarks (`BENCH=1`):** Runs MangoHud in `no_display` CSV mode and computes `Avg FPS`, `1% Low FPS`, and `P99 (ms)` into `~/.config/steam-auto-profiler/benchmarks/<APPID>.json`.
- **Unreal Engine 4/5 Detection, OptiScaler/AFMF Exclusion & Recovery Visibility (`v2.4.3`):** Detects UE4/UE5 signatures (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc` -> `AUTO_ENGINE_UE=1`, exposed in `--json` as `engine_ue` / `AUTO_ENGINE_UE`), defaults `AUTO_TRANSFER_QUEUE=0` and `AUTO_BLEEDING_EDGE=0` on AMD RADV for UE titles unless explicitly requested, enforces strict mutual exclusion between `USE_OPTISCALER=1` and `USE_AFMF=1`, applies RDNA 4 compute-ring stability guards for Forza Horizon 6 (`2483190`) and Deep Rock Galactic (`548430`), and surfaces per-AppID recovery state (`recovery_stage`, `recovery_mode`, `consecutive_crashes`) in `--json`, `--inspect`, and `steam-auto-sync --report`.
- **Silent Escalating 3-Stage Self-Healing Crash Recovery (`v2.4.3`):** Records bounded launch logs (`last-<APPID>.log` & `last-launch.log`, 200 lines max) and structured per-AppID recovery state (`RECOVERY_STAGE`, `RECOVERY_MODE`, `CONSECUTIVE_CRASHES`, `LAST_CRASH_REASON`) in `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Widened detection catches `< 60s` non-zero exits (covering delayed UE4 `CrashReportClient.exe` exits), kernel `amdgpu` ring timeouts / GPU resets via `journalctl --since @<start>`, Wine/Proton segfaults via `coredumpctl`, and `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` signatures (even when `reaper`/`proton` returns `exit_code=0`). Escalates deterministically across - **Failure 1 -> Stage 1 (`SAFE_LAYERS` + automatic per-AppID shader cache purge)** -> **Stage 2 (`CONSERVATIVE_XWAYLAND`: automatically entered directly from Stage 0 if all six Stage 1 experimental flags were already `0` during the crashing launch)** -> **Stage 3 (`SAFE_BASELINE`)**. Resets the consecutive crash counter automatically after a clean `>= 120s` (`exit_code=0`) session while preserving the working recovery profile override.
- **VR & Native Linux Isolation:** SteamVR (`250820`) and `-vr`/`--vr` launches scrub `AFMF_ENABLE`, export `DISABLE_AFMF=1`, and bypass orchestration immediately; Native Linux launches strip all `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*` variables while keeping native Vulkan `VK_LAYER_AFMF` routing intact when eligible.
- **Scheduler Chain:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (only if `ananicy-cpp.service` is inactive) -> direct execution (with optional `prime-run` when `PRIME=1`).

---

## 3. VR Orchestrator (`bin/vr-run`)

- Scrubs inherited flatscreen overrides (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) and explicitly exports `DISABLE_AFMF=1`.
- Auto-selects the highest-VRAM discrete GPU (`MESA_VK_DEVICE_SELECT`) and sets RADV flags on AMD.
- Probes WiVRn & xrizer OpenXR/OpenVR paths (`~/.local/share/wivrn-slr`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) and configures Steam Linux Runtime pass-through (`PRESSURE_VESSEL_FILESYSTEMS_RO`/`RW`, `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `LD_LIBRARY_PATH`) without overriding user values.
- Manages ref-counted `vr-mode on/off` sessions and AMD VR power profiles (`lact` / sysfs) in `${XDG_RUNTIME_DIR:-$XDG_STATE_HOME/steam-auto-profiler}/vr-run.sessions` guarded by `flock`, with safe `INT`/`TERM` exit traps and WiVRn SLR / `openvrpaths.vrpath` self-healing.

---

## 4. Unified Control Center (`bin/steam-auto-ui`)

- **Dual Frontend, Shared Backend:** Single-file Python application supporting PyQt6/PySide6 GUI and zero-dependency `curses` TUI backed by `ProfilerBackend`.
- **Non-Blocking & Clean Exit Architecture:**
  - All library scans and telemetry probes run in daemon `threading.Thread` workers bridged to Qt via queued signals (`WorkerBridge`), eliminating `concurrent.futures` `atexit` `t.join()` hangs and Qt `QThread` destruction aborts.
  - Child subprocesses run in their own POSIX session (`start_new_session=True`) and are tracked in `ProfilerBackend._active_procs`. Window `closeEvent`, `app.aboutToQuit`, and `SIGINT` immediately stop timers, set `cancel_event`, terminate/kill active process groups, and exit within `<= 0.2s` with exit status `0`.
- **Zero-Dependency 27-Language i18n:** Auto-detects `LC_ALL`/`LC_MESSAGES`/`LANG`, supports `--lang <code>`, and supports live runtime language switching in both GUI and TUI with automatic fallback to English.

---

## 5. VDF Synchronizer (`bin/steam-auto-sync`), Network Helper (`bin/steam-net-boost`) & Shader Cleaner (`bin/steam-auto-clean-shaders`)

- **`steam-auto-sync`:** Uses span-accurate VDF token editing to modify only `LaunchOptions` values in `localconfig.vdf` while leaving unrelated keys intact. Serializes writes with `flock`, enforces running-client guards for `steam`, creates timestamped backups (`localconfig.vdf.bak.*`) with `--keep-backups N` pruning, respects `XDG_CONFIG_HOME`/`XDG_DATA_HOME` across all subcommands, automatically assigns `vr-run %command%` to detected VR titles, and reads `shortcuts.vdf` strictly read-only in `--report`.
- **`steam-net-boost`:** Hardens `PATH` under `uid == 0`, validates interface names against `/sys/class/net/` (rejecting whitespace, shell metacharacters, and `..`), refuses symlink state directories in `on`, `off`, and `status`, guards session ref-counting with `flock`, detects and preserves static root CAKE, HTB + leaf CAKE hierarchies, and `wan-cake-shaper.service` / `cake-shaper.service`, and restores pre-existing root qdisc (`cake` vs `fq_codel`), EEE, and `txqueuelen` after the last session exits.
- **`steam-auto-clean-shaders`:** Portable shader cache cleaner (`--dry-run`, `--user <username>`, `--hook`) invoked manually or automatically via `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` (`./install.sh --with-mesa-hook`) on `Upgrade` of `mesa`, `mesa-git`, `lib32-mesa`, and `lib32-mesa-git`. Cleans Mesa/RADV/Vulkan/Qt caches safely at all times; when Steam is idle, also clears Steam `shadercache/*` across all `libraryfolders.vdf` paths plus DXVK/VKD3D/DirectX/Unreal caches; when Steam is running, avoids disrupting Steam and writes `$XDG_STATE_HOME/steam-auto-profiler/pending-shader-cleanup`. Strictly protects `PrismLauncher` and `shaderpacks` directories via an explicit path-guard allowlist.

---

## Proton Runtime Compatibility Matrix

| Runtime | Steam Linux Runtime | Recommendation |
| --- | --- | --- |
| `proton-cachyos-slr` | SteamRT3 / SteamRT4 | Recommended for EAC/BattlEye and full CachyOS Wayland/FSR4/MLFG support |
| Valve Official Proton 10 / 11 / Experimental | SteamRT3 / SteamRT4 | Hardware-agnostic upstream baseline |
| Proton-EM 11 | Community CachyOS build | Supports native Wayland, FSR4/MLFG, and controller fixes |
| Proton-GE | Community build | Upstream-compatible defaults; prefer SLR for anti-cheat titles |
