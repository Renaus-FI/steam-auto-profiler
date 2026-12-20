# Steam Auto-Profiler User Guide

This guide covers the complete installation, zero-touch silent flatscreen & VR launch orchestration inside the official Steam launcher, native Wayland + PipeWire session integration, `steam-auto-ui` Control Center, library synchronization (`localconfig.vdf`), benchmarking, Steam Controller 2026 Wayland+HDR routing, Low-Latency-First defaults (opt-in `MLFG=1` / `AFMF=1` frame generation), `share/rules.json` declarative registry, 3-layer self-invalidating cache (`SAP_NO_CACHE=1`), headphones-only 3D spatial audio, RDNA 4 stability guards, tuned denoised `dls:cas` `vkBasalt` presets, Proton-CachyOS `-llvm` toolchain channel, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, Auto KDE Plasma 6 HDR, smart 3-stage fast-crash self-healing with automatic expiry, automatic Mesa shader cache cleanup, `CONSERVATIVE=1` opt-out, and troubleshooting workflow for **Steam Auto-Profiler v2.7.1**.

Steam Auto-Profiler is a lightweight Bash/Python launcher and control center for Linux that inspects a Steam AppID (or Non-Steam shortcut), applies a context-aware profile with strict driver/upscaler/anti-cheat guardrails, and starts the existing game command. It never bundles or injects a third-party Proton runtime.

---

## Requirements

- Linux desktop session (KDE Plasma 6 / Wayland, GNOME, wlroots, or X11), Bash 5+, Python 3.10+, Steam, and standard core utilities.
- Optional native Control Center GUI: `PyQt6` or `PySide6` (falls back automatically to zero-dependency stdlib `curses` TUI).
- Optional pre-launch checklist dialogs: `kdialog` or `zenity`.
- Optional silent frametime benchmarking: `mangohud`.
- Optional session network helper: `tc`, `ip`, and `ethtool` (`sudo` required only during `--with-net-boost` installation).

---

## Installation & Updates

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` copies all nine executables (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders`, `steam-auto-proton-update`, and `steam-auto-bench`) into `~/.local/bin`, installs the shared declarative registry `share/rules.json` into `~/.local/share/steam-auto-profiler/rules.json`, installs the desktop entry (`~/.local/share/applications/steam-auto-profiler.desktop`), creates `~/.config/steam-auto-profiler/profiles`, and adds all six denoised `dls:cas` vkBasalt presets (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, with `VKBASALT_TOGGLE_KEY=Pause` default). Ensure `~/.local/bin` is in `PATH`.

Optional installer flags may be combined:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: installs `/usr/local/bin/steam-net-boost` (plus system copies of the other scripts), `/usr/local/share/steam-auto-profiler/rules.json`, and a narrowly scoped passwordless sudoers rule for `steam-net-boost`.
- `--compat-cachy-run`: removes any stale `/usr/local/bin/cachy-run.bak` and installs a `/usr/local/bin/cachy-run` forwarding shim to `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): installs and enables the systemd user `steam-auto-profiler-sync.path` watcher and matching oneshot service across all discovered Steam libraries.
- `--with-proton-updater`: installs and enables the systemd user `steam-auto-proton-update.timer` daily updater for Proton-CachyOS SLR (`gcc` or `--toolchain llvm` builds).
- `--with-steam-controller`: installs `/etc/udev/rules.d/61-steam-controller-2026.rules` for Steam Controller 2026 (`Triton`/`Proteus`) and Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) with consistent `ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` firmware permissions, `ID_MM_DEVICE_IGNORE=1` (`ModemManager` ignore), and zero-latency disabled USB selective suspend (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: installs `/usr/local/bin/steam-auto-clean-shaders` and `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` triggered on `Upgrade` of `mesa`, `mesa-git`, `lib32-mesa`, and `lib32-mesa-git` so Mesa updates wipe stale shader caches automatically.
- `--with-completions`: installs `bash`, `zsh`, and `fish` completions for all nine commands into XDG user completion directories (or `/usr/share/...` when combined with `--system`).
- `--with-man`: installs `man(1)` pages for all nine commands into `~/.local/share/man/man1/` (or `/usr/share/man/man1/` when combined with `--system`).
- `--system`: installs optional completions and man pages into system `/usr/share/...` directories instead of user XDG directories.
- `--uninstall`: removes installed binaries, `rules.json`, desktop entry, optional completions/man pages, network helper/sudoers rule, Steam Controller udev rules, Mesa pacman hook, compatibility shim, and systemd user units.

To update an existing checkout:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Verify host readiness before syncing games:

```bash
steam-auto-run --doctor
```

---

## End-to-End Launch Pipeline

1. **AppID Resolution:** Checks `SteamAppId`, `STEAM_COMPAT_APP_ID`, then `GAMEID` (stripping any `umu-` prefix for Lutris/Heroic/UMU).
2. **Library & Shortcut Discovery:** `steam-auto-detect` searches Steam roots and secondary libraries in `libraryfolders.vdf`, reads `appmanifest_<APPID>.acf`, or falls back read-only to binary `userdata/*/config/shortcuts.vdf`, then performs a single-pass `find` up to 10 levels deep (pruning `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Five-Tier Classification Precedence:**
   - **1. `competitive-anticheat`:** Known competitive AppID or detected anti-cheat runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE, etc.). Disables OptiScaler, MLFG, vkBasalt, and async DXVK; enables low-latency and session network QoS.
   - **2. `vr`:** Detected `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest`, or `vr-run`/`-vr` shortcut flags. Exports `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modular FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Enables driver-level FSR4 upgrade (`PROTON_FSR4_UPGRADE=1` or `PROTON_FSR4_RDNA3_UPGRADE=1` on AMD RDNA 3).
   - **4. `legacy-upscaler`:** Legacy DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`), or FSR 2/3.0 DLLs. Marks `AUTO_OPTISCALER=1` and sets `AUTO_UPSCALER_INFO` guidance.
   - **5. `standard`:** Safe native Wine Wayland + low-latency VRR profile.
4. **VRR Refresh-Rate Capping:** Explicit `VRR_CAP=<fps>` always wins (`VRR_CAP=0` disables capping). Otherwise active display refresh is probed via `kscreen-doctor` (KDE Plasma 6 active `*` mode or legacy `Hz`), `wlr-randr`, or `xrandr` and applied 1:1 by default (`240 FPS` on 240 Hz). Enable `VRR_MINUS_MARGIN=1` for the optional `-6%` VRR safety margin (`hz * 94 / 100`, e.g., `225 FPS` on 240 Hz). In Gamescope sessions, DXVK/VKD3D caps are omitted unless `VRR_CAP` is explicit.
5. **Mutual-Exclusion Guardrails:**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` is enforced whenever `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1`, or `USE_OPTISCALER=1` (prevents double-sharpening and HDR10 clipping).
   - **MLFG + Low-Latency / VRR Caps:** `MLFG=1` (`USE_MLFG=1`) exports `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, unsets `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, and `DXVK_FRAME_PACE`, and exports `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` on AMD RDNA 3. When `USE_MLFG=0` and VRR capping is active, `DXVK_FRAME_PACE=low-latency-vrr` is exported.
   - **Low-Latency-First & Smart Defaults Matrix (`v2.7.1` — Mesa 27.0 / RDNA 4, `share/rules.json`, 3-Layer Cache):**
     - **Shared Declarative Registry & 3-Layer Cache:** Common GPU PCI IDs, anti-cheat AppIDs, retired/managed Proton variable sets, vkBasalt preset names, and per-AppID guards are stored in `share/rules.json` (with fail-open inline fallbacks). `steam-auto-detect` maintains a self-invalidating 3-layer cache (`hw.env`, `audio.env`, `app-<APPID>.env`); bypass it anytime with `SAP_NO_CACHE=1`.
     - **Driver-Level AMD RADV Defaults (Safe on ALL classes including `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` by default on RDNA 4 / Mesa 27 (`1` on RDNA 3 non-UE non-Godot non-guarded titles; opt in via `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD, when `USE_MLFG=0` -> Mesa 26.3+/27.0 native `VK_AMD_anti_lag` with `ENABLE_LAYER_MESA_ANTI_LAG=0`), and `USE_VK_VIDEO_DECODE=1` (AMD -> deduplicated `RADV_EXPERIMENTAL=video_decode`). Experimental RDNA 4 compute flags (`hic,bfloat16,msrtss`) remain opt-in behind `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge Default (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Enabled by default on non-anticheat Proton titles (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, outside guarded titles), exporting `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` general / `200` competitive), `PROTON_FSR4_UPGRADE=1` on RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` on RDNA 3 for Proton-CachyOS), optional `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, automatically stripping conflicting `wmma_rdna3_workaround` per `#364`), `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` auto on headphone PipeWire sinks, `PROTON_NATIVE_AGS=1` on AMD, `PROTON_USE_WOW64=1` (`wow64`), and `WAYLANDDRV_RAWINPUT=1` (exported **only** when `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0`, and Steam Controller mode is `off`). Hard-blocked (`=0`) in `competitive-anticheat`, `AppID 594650`, and native Linux games. Legacy Vulkan <1.3 non-AC GPUs automatically select `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) includes a version-aware XWayland guard for Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Reflex -> Anti-Lag 2 Layer (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Disabled by default (`LOW_LATENCY_LAYER=0`) on RDNA 4 (`Korthos-Software/low_latency_layer#39`) and whenever `PROTON_VKD3D_LOWLATENCY=1` is active; auto-activates on older AMD non-anticheat titles shipping `sl.reflex.dll`, `sl.interposer.dll`, or `nvngx_dlss*.dll` when safe. Hard-blocked (`=0`) when `MLFG=1`, in `competitive-anticheat`, and in native Linux games.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` on AMD RDNA 3/4 `legacy-upscaler`):** Automatically activates `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) on AMD RDNA 3/4 non-anticheat Proton titles shipping DLSS/XeSS/FSR 2 DLLs without native FSR 3.1+, and mutually excludes `USE_AFMF=1` (`DISABLE_AFMF=1`) so OptiScaler and `VK_LAYER_AFMF` never stack on the swapchain. Hard-locked off on `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430`, and native Linux; opt out anytime via `OPTISCALER=0`, `USE_OPTISCALER=0`, or `CONSERVATIVE=1`.
     - **Unreal Engine 4/5 & RDNA 4 Compute-Ring Stability Guards (`AUTO_ENGINE_UE=1`):** Detects UE4/UE5 layouts (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.ucas` / `*.utoc` / `pakchunk*.pak` / `*-WindowsNoEditor.pak` / `*-WindowsClient.pak`), defaults `USE_TRANSFER_QUEUE=0` and `USE_BLEEDING_EDGE=0` on AMD RADV unless explicitly requested (keeping `PROTON_FSR4_UPGRADE=1` and safe `VKD3D_CONFIG` defaults; Mesa 27 enables SAM/ReBAR automatically), and applies dedicated RDNA 4 compute-ring hang guards to Forza Horizon 6 (`2483190`) and Deep Rock Galactic (`548430`).
     - **Low-Latency-First Frame Generation (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` default):** Both `MLFG` and user-space `afmf-linux` (`VK_LAYER_AFMF`, env-gated via `enable_environment: {"AFMF_ENABLE": "1"}`) stay disabled by default so DX11/DX12 low-latency pacing stays active. When explicitly opted in on a non-anticheat, non-VR title (`AFMF=1` / `USE_AFMF=1`), `steam-auto-run` exports `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` under Gamescope, disables `PROTON_VKD3D_LOWLATENCY`, halves `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` to `floor(VRR_CAP / 2)` (e.g. `120 FPS` base on 240 Hz VRR), keeps native RADV Anti-Lag active, mutually excludes `MLFG=1`, and hard-locks `DISABLE_AFMF=1` on `competitive-anticheat`, `AppID 594650`, `vr`, and `vr-run`.
     - **Explicit `=0` Opt-Out, `CONSERVATIVE=1` & Profile Inheritance:** Any shorthand (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) or `.env` key (`USE_*=0`) cleanly overrides smart defaults; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) disables all experimental defaults at once; older `.env` files missing newer keys inherit current defaults automatically.
     - **Native Wayland Overlay & PipeWire Session Routing:**
       - **Live `environment.d/*.conf` Loading:** `steam-auto-run` and `steam-auto-detect` load safe session keys (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) from `$XDG_CONFIG_HOME/environment.d/*.conf` with strict precedence (`Caller Env > Per-Game .env > environment.d > Smart Defaults`).
       - **Official Steam Launcher Policy:** Keeps native `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + dynamic `PROTON_DISCORD_BRIDGE=1` (auto-enabled when a Discord/Vesktop/Equibop IPC socket or process is detected; override with `SAP_DISCORD_IPC=0|1`) active inside the official Steam launcher. Preserves inherited `MESA_SHADER_CACHE_MAX_SIZE` (defaulting to `16G` only if unset), purges Valve's debug-only `PROTON_ENABLE_MEDIACONV` unless explicitly passed by the caller, and keeps `LD_PRELOAD` clean by default (`KEEP_OVERLAY=1` preserves Valve's overlay on native Wayland; `NO_OVERLAY=1` disables it).
     - **Zero-Touch Silent Launches & XWayland SDL Isolation (`v2.3.0`):** `NO_GUI=1` is the default so games without a saved `.env` launch immediately with zero interrupting `kdialog`/`zenity` dialogs (opt in via `FORCE_GUI=1` or `steam-auto-run --configure <APPID>`, or use `steam-auto-ui`). Under `USE_XWAYLAND=1`, both `SDL_VIDEODRIVER=x11` and `SDL_VIDEO_DRIVER=x11` are explicitly exported to prevent inherited `SDL_VIDEO_DRIVER=wayland` from leaking into XWayland games such as AppID `594650`.
   - **Hunt: Showdown 1896 (`AppID 594650`) Compatibility Guard:** Enforces `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, and `USE_NET_OPT=1` without conflicting with `USE_STEAM_CONTROLLER`. Both `steam-auto-run --doctor` and `steam-auto-ui` inspect Steam `config/config.vdf` `CompatToolMapping` for `594650` and warn if unset or set to `proton-cachyos*` (recommending Valve's `Proton 11.0-2` or `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (default): detects Valve 2026 hardware (`28de:{1302,1303,1304,1305,1005,1007}`) via `/sys/bus/usb/devices/*` and `/sys/class/hidraw/*` (including BLE) and selects `wayland-hdr` on Wayland sessions (or `xwayland` on X11).
     - `wayland-hdr`: preserves native `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) without forcing `LD_PRELOAD` overlay overhead, suppresses `WAYLANDDRV_RAWINPUT`, exports `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitting `sdlinput`), launches a background watcher that applies `steam steam://forceinputappid/<APPID>` (~3s + ~8s confirmation nudge) and monitors `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounced >= 2s) to re-apply on mid-game controller sleep/reconnect, and restores Desktop layout (`steam://forceinputappid/413080` then `0`) in the unified `EXIT`/`INT`/`TERM` trap.
     - `xwayland`: fallback forcing `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitting `sdlinput`) for engines requiring XWayland Steam Input.
     - `off` (`0`): disables all Steam Controller routing overrides. Legacy `USE_STEAM_CONTROLLER=1` maps to `wayland-hdr` on Wayland or `xwayland` on X11.
   - **Modern DX12 + Safe DX12:** Exports `PROTON_NATIVE_AGS=1` on AMD and `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` when `USE_SAFEDX12=0` (sets `VKD3D_CONFIG=dxr12` and omits `vkd3dbindlesstb` when `SAFEDX12=1`).
6. **Compat-Token Mapping & Retired Flag Purge:** Managed features are appended without clobbering existing user values into both `PROTON_ADD_CONFIG` and `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Retired Proton/Wine variables (`PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_MEDIA_USE_GST`, `PROTON_MEDIA_FORCE_GST`, `PROTON_ENABLE_MEDIACONV`, `PROTON_FSR3_UPGRADE`, `PROTON_VKD3D_HEAP`, `WINEPULSE_FAST_POLLING`) are purged on launch and stripped during `steam-auto-sync --sanitize`.
7. **Auto KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` by default on Wayland):** Enabled automatically for non-XWayland, non-Gamescope launches when `kscreen-doctor` is available and `DXVK_HDR=1` (or `USE_HDR=1`). Probes the primary enabled output via `kscreen-doctor -o`: if desktop HDR is already enabled, performs a zero-flicker no-op; if disabled, enables HDR before launch and restores SDR in the unified `EXIT`/`INT`/`TERM` trap. Opt out with `AUTO_HDR_SWITCH=0` or `DXVK_NO_HDR=1`.
8. **Silent Frametime Benchmarking (`BENCH=1`):** Runs MangoHud in hidden CSV mode (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), parses frametimes on exit, appends `Avg FPS`, `1% Low FPS`, and `P99 (ms)` to `~/.config/steam-auto-profiler/benchmarks/<APPID>.json`, and removes temporary CSVs.
9. **Silent Escalating 3-Stage Self-Healing Crash Recovery (`v2.4.3`):** Automatically catches both fast/delayed crashes (`< 60s` non-zero exit, configurable via `SAP_CRASH_THRESHOLD_SEC`, so UE4 `CrashReportClient.exe` delays are never missed) AND kernel `amdgpu` GPU-hang / ring-timeout events (`journalctl`), Wine/Proton segfault coredumps (`coredumpctl`), or `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` signatures (even when Steam's `reaper`/`proton` wrapper returns `exit_code=0`). Escalates deterministically per AppID (visible in `--inspect` and `steam-auto-sync --report`):
   - **Failure 1 -> Stage 1 (`SAFE_LAYERS`):** when any Stage 1 experimental feature (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) was active during the crashing run, persists `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, purges the game's Steam shader caches (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`), and records `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` in `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. If all six experimental flags were already `0`, recovery skips redundant Stage 1 and escalates directly to Stage 2 while purging shader caches.
   - **Failure 2 -> Stage 2 (`CONSERVATIVE_XWAYLAND`):** escalates to `CONSERVATIVE=1`, `USE_SAFEDX12=1` (`VKD3D_CONFIG=no_descriptor_heap,dxr12`), `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` (`RECOVERY_STAGE=2`).
   - **Failure 3+ -> Stage 3 (`SAFE_BASELINE`):** persists `USE_SAFE_BASELINE=1` and strips optional Proton/DXVK/VKD3D overrides down to minimal clean Proton defaults (`RECOVERY_STAGE=3`).
   - The consecutive crash counter resets automatically after a clean session (`>= 120s`, `exit_code=0`, zero crash signals) while **preserving** the working `.env` recovery profile override that made the game succeed. Recovery state files automatically expire and archive into `recovery-archive/` after a Proton or Mesa version upgrade or after >30 days (legacy timestamp-less states are preserved). Use `steam-auto-run --reset <APPID>` (or **Reset Profile** in `steam-auto-ui`) to wipe both the `.env` profile and recovery state. Steam Controller 2026 Desktop layout restoration (`steam://forceinputappid/413080` + `0`) runs unconditionally in the `EXIT` trap on every crash.
10. **Scheduler & Network Lifecycle:** Runs through `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (only when `ananicy-cpp.service` is inactive) -> direct execution, with optional `PRIME=1` (`prime-run`). If `USE_NET_OPT=1`, `steam-net-boost` runs ref-counted `on`/`off` with `flock` while preserving static root CAKE and HTB + leaf CAKE hierarchies.

---

## Unified Control Center (`steam-auto-ui`)

Launch `steam-auto-ui` from your desktop application menu, via `steam-auto-run --ui`, or directly:

```bash
steam-auto-ui                 # Auto-detects Qt6 GUI (PyQt6/PySide6) or curses TUI
steam-auto-ui --gui           # Force native Qt6 GUI window
steam-auto-ui --tui           # Force stdlib curses TUI (works over SSH)
steam-auto-ui --lang fi       # Launch with explicit UI language (27 languages supported)
steam-auto-ui --check         # Run headless self-check (prints JSON diagnostics)
```

`steam-auto-ui` auto-detects the system locale from `LC_ALL` / `LC_MESSAGES` / `LANG` and provides a live language selector dropdown in the Qt6 GUI (and the `L` hotkey in the `curses` TUI) to switch between all 27 languages at runtime without restarting.

### Five Synchronized Views

1. **Games & Profiles:** Filterable table of Steam titles and read-only Non-Steam `shortcuts.vdf` entries (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Upscaler SDK badge (`AUTO_UPSCALER_INFO`), smart-default pre-population & live mutual-exclusion validation across all 18 profile controls (including `AFMF Frame Generation (afmf-linux)` with automatic lock/tooltip on `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper`, and the 4-mode `Steam Controller 2026 / Puck Routing` selector: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 quick presets (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), a live debounced **Resolved Effective Env** preview panel (running `steam-auto-run --dry-run` with in-memory toggles and active `Guard:` notices without writing to disk), `Dry-Run Preview`, `Benchmarks` jump button, and `Reset Profile` (immediately reloading smart defaults and Dry-Run output).
2. **System & Telemetry:** Non-blocking live readout of `steam-auto-run --doctor`, `scxctl get` / `sched_ext` state, installed stack versions (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), shader cache usage (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR downgrade alerts, GPU VRAM/utilization/temperature, `tc -s qdisc` LAN (`10:`) vs WAN (`20:`/root) throughput and `av_delay`, and `vr-mode status`.
3. **Library Sync:** Live Steam running-state guard banner plus one-click `--report`, `--sanitize --dry-run`, `--sanitize` (refused while Steam is running), and `--migrate-cachy-run` across `localconfig.vdf`.
4. **Logs & Recovery:** Browse `last-launch.log` and `last-<APPID>.log`, inspect `crash_hint` alerts, and apply one-click Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Filterable side-by-side comparison table of `BENCH=1` frametime runs (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR Orchestration (`vr-run`)

Set Steam **Properties > General > Launch Options** for VR titles to:

```text
vr-run %command%
```

- Scrubs inherited flatscreen overrides (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) and explicitly exports `DISABLE_AFMF=1`.
- Auto-selects the highest-VRAM discrete GPU via `MESA_VK_DEVICE_SELECT` and sets `AMD_VULKAN_ICD=RADV` on AMD GPUs (Mesa 27 enables SAM/ReBAR automatically; legacy `RADV_PERFTEST` `sam` token is stripped).
- Dynamically probes WiVRn & xrizer OpenXR/OpenVR paths (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) and configures `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW`, and `LD_LIBRARY_PATH` without overwriting explicit user overrides.
- Ref-counts `vr-mode on` / `vr-mode off` in `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (with `flock`) when `vr-mode` is installed (`VR_AUTO_MODE=0` disables it).
- Runs through the same `ananicy-cpp`-aware scheduler chain (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> direct `exec`).
- Preview resolved variables at any time with `vr-run --dry-run`.

`steam-auto-run` bypasses SteamVR (`250820`) and `-vr`/`--vr` launches automatically, and `steam-auto-sync` auto-assigns and preserves `vr-run %command%` for VR titles.

---

## Steam Library Sync (`steam-auto-sync`)

Close Steam completely before writing to `localconfig.vdf`:

```bash
steam-auto-sync --report              # Read-only library + shortcuts.vdf audit
steam-auto-sync --print-library-paths # Show all discovered Steam libraries
steam-auto-sync --dry-run             # Preview edits
steam-auto-sync                       # Inject steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Preview legacy flag cleanup
steam-auto-sync --sanitize            # Clean messy/orphan flags (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migrate legacy cachy-run profiles
steam-auto-sync --remove              # Remove steam-auto-run wrapper
```

- Timestamped `localconfig.vdf.bak.*` backups are pruned automatically with `--keep-backups N` (default `10`; `0` keeps all).
- Exclude specific AppIDs by listing them (one per line, `#` comments allowed) in `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systemd auto-sync watcher (`./install.sh --with-auto-sync` or `steam-auto-sync --install-systemd`) runs `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` when Steam manifests change.

---

## CLI & Profile Reference

### Commands

| Purpose | Command |
| --- | --- |
| System readiness audit | `steam-auto-run --doctor` (alias `--check-system`) |
| Re-apply Steam Input layout | `steam-auto-run --reapply-input <APPID\|0>` |
| Launch Control Center (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` or `steam-auto-run --ui` |
| Inspect a game (human-readable) | `steam-auto-run --inspect APPID` |
| Inspect a game (JSON) | `steam-auto-detect --inspect --json APPID` |
| Reconfigure profile interactively | `steam-auto-run --configure APPID` |
| Preview resolved launch env | `steam-auto-run --dry-run APPID` |
| Reset saved profile | `steam-auto-run --reset APPID` |
| List saved profiles | `steam-auto-run --list-profiles` |
| Show latest launch log | `steam-auto-run --last-log [APPID]` |
| Preview VR launch env | `vr-run --dry-run` |
| Clean Mesa/Steam shader caches | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Inspect network helper (read-only) | `steam-net-boost status [IFACE]` |

### Saved `.env` Profile Keys & Environment Overrides

Profile files live at `~/.config/steam-auto-profiler/profiles/<APPID>.env` and accept an allowlisted `KEY=VALUE` format (shell command substitutions and unknown keys are safely ignored):

| `.env` Key | Env Override | Effect |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Force XWayland instead of native Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Disable driver-level FSR 4 upgrade (default `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Opt-in frame generation (default `0` for minimum latency); automatically disables `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF, and VRR caps |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Opt-in `VK_LAYER_AFMF` frame generation (default `0` for minimum latency); disables `PROTON_VKD3D_LOWLATENCY`, applies VRR half-cap; mutually exclusive with `MLFG=1`; hard-locked off on anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler bridge (auto `1` on AMD RDNA 3/4 `legacy-upscaler` titles; guarded off for `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Enable vkBasalt sharpening (disabled when FSR 4 or OptiScaler is active) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Omit experimental `VKD3D_CONFIG` flags and `vkd3dbindlesstb` token |
| `USE_NET_OPT=1` | `NETOPT=1` | Activate session network QoS via `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Prefer native SDL / Steam Input emulation |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Preserve Steam Overlay `LD_PRELOAD` |
| `USE_CEF_FIX=1` | `CEF=1` | Append `--in-process-gpu` for CEF launchers |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Disable NTSync for legacy titles |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Disable window manager decorations |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Custom DXVK/VKD3D frame cap (`0` disables capping) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Apply `-6%` monitor-refresh headroom (e.g. `225 FPS` on 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Allow shortcut inhibition under Wine Wayland (default `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` opts out) | Auto-enable KDE Plasma 6 HDR on launch and restore SDR on exit (default `1` on Wayland when `kscreen-doctor` & `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA queue `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (default `0` on RDNA 4 / Mesa 27, `1` on RDNA 3 non-UE non-Godot non-guarded titles) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Headphones-only 3D spatial audio (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound` token) via generic PipeWire `device.form-factor`/`icon`/`port` detection + virtual filter-chain parent tracing; `0` on speakers & built-in binaural titles (e.g., `594650` CrySpatial); stripped on native Linux / Valve Proton / GE-Proton |
| `USE_OPENAL_HRTF=auto\|0\|1` | `OPENAL_HRTF=auto\|0\|1` | Non-clobbering OpenAL Soft 1.25 HRTF via cached `ALSOFT_CONF` (default `auto`: headphones -> `stereo-mode = headphones` + `stereo-encoding = hrtf`; speakers / built-in binaural -> `stereo-mode = speakers` + `stereo-encoding = basic`; preserves caller `ALSOFT_CONF` and user `~/.alsoftrc` / `~/.config/alsoft.conf` unless `USE_OPENAL_HRTF=1`) |
| — | `WINEALSA_SPATIAL=0\|1` | Gated `winealsa` spatial downmix fallback (including height channels); auto-enabled **only** when caller explicitly sets `WINE_AUDIO_DRIVER=alsa` and `WINEALSA_CHANNELS>=2` (never injected on default `winepipewire.drv`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 pacing offset in µs (default `150` general, `200` on `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Optional signed µs offset merged into `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) without clobbering existing entries |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Optional opt-in merged into `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Explicit FSR 4 model selector (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); suppresses conflicting `wmma_rdna3_workaround` on RDNA 3 (`#364`) |
| — | `steam-auto-proton-update --toolchain gcc\|llvm` | Select default GCC or experimental LLVM Proton-CachyOS SLR builds (`--set-toolchain` persists in `proton-updater.conf`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 native RADV `VK_AMD_anti_lag` (`ENABLE_LAYER_MESA_ANTI_LAG=0`; default `1` on AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (default `0` on RDNA 4 / `#39` and when `PROTON_VKD3D_LOWLATENCY=1`; blocked in anti-cheat / MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan video decode via `RADV_EXPERIMENTAL=video_decode` (default `1` on AMD; `0` opts out) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput stack (default `1` on non-anticheat Proton titles; hard-blocked on anti-cheat / guarded titles / native Linux) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt in to experimental RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (default `0` for GPU-hang safety) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Select vkBasalt preset (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Bypass the self-invalidating hardware/audio/app cache in `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Master opt-out disabling all experimental defaults (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Route Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` keeps native Wayland+HDR + `forceinputappid` & reconnect watcher; `xwayland` fallback; `off` disables (legacy `1`/`0` supported) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Run silent MangoHud CSV benchmark and save JSON summary |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Silent launch is default (`NO_GUI=1`); set `FORCE_GUI=1` or `NO_GUI=0` to open the pre-launch `kdialog`/`zenity` checklist |
| — | `FSR_HUD=1` | Export FSR/DLSS/MLFG HUD indicator variables |
| — | `VULKAN=1` / `PRIME=1` | Append `-vulkan` / wrap with `prime-run` |
| — | `GAMEID=umu-<appid>` | Resolve UMU / Lutris / Heroic AppIDs |

### Headphones-Only 3D Spatial Audio & PipeWire Virtual Sinks
- **Policy:** `steam-auto-profiler` enables Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` compat token) **only** on headphone/headset sinks. Speaker sinks stay `0`.
- **OpenAL Soft 1.25 (`USE_OPENAL_HRTF=auto` default):** Uses the modern non-deprecated OpenAL Soft keys (`stereo-mode` + `stereo-encoding` instead of deprecated `hrtf = true`): headphones without a user config receive `stereo-mode = headphones` + `stereo-encoding = hrtf`; speakers and built-in binaural titles receive `stereo-mode = speakers` + `stereo-encoding = basic`. Existing caller `ALSOFT_CONF`, `~/.alsoftrc`, and `~/.config/alsoft.conf` are preserved in `auto` mode (`steam-auto-run --doctor` warns if an existing file still uses unconditional `hrtf = true`).
- **Gated `winealsa` Fallback (`WINEALSA_SPATIAL=1`):** Kept unset on default PipeWire (`PROTON_USE_PIPEWIRE=1`, `winepipewire.drv`) launches. Activated only when the caller explicitly passes `WINE_AUDIO_DRIVER=alsa` with `WINEALSA_CHANNELS>=2` (for headphones or multichannel surround downmixes).
- **Virtual PEQ / Filter-Chain Tagging:** `winepipewire.drv` reads `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) directly from the PipeWire node. Add standard metadata to your virtual headphone sink's `capture.props` (and run `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  If omitted, `steam-auto-detect` traces downstream filter-chain targets (`target.object`, `node.link-group`, `pw-dump` links, `pw-link -l`) and `steam-auto-run --doctor` prints an `[INFO]` tagging hint.
- **No Double-HRTF Stacking:** Do not layer external PipeWire SOFA spatializers on top of Steam Audio / Windows Sonic, and keep `USE_SPATIAL_SOUND=0` for verified built-in binaural titles in `share/rules.json`: `594650` (Hunt: Showdown 1896 CrySpatial), `730` (Counter-Strike 2 Steam Audio), `546560` (Half-Life: Alyx Steam Audio), `414340` (Hellblade: Senua's Sacrifice), and `2461850` (Senua's Saga: Hellblade II). Parametric EQ (PEQ) does **not** conflict with HRTF and stays active.

#### Advanced / Manual 3D Audio Options (Not Auto-Enabled Globally)
- **Source 1 Console Cvars:** For legacy Source 1 titles that expose audio cvars in `autoexec.cfg` / developer console:
  ```text
  dsp_slow_cpu 1
  snd_spatialize_roundrobin 1
  dsp_enhance_stereo 0
  snd_pitchquality 1
  ```
- **Optional PipeWire 7.1→HRTF SOFA Filter-Chain (Legacy Surround-Only Games):** For older surround-only games that lack Windows Sonic (`ISpatialAudioClient`), OpenAL Soft, and built-in binaural audio, you can configure a manual `libpipewire-module-filter-chain` virtual 7.1 sink backed by a `.sofa` HRIR file:
  ```ini
  # ~/.config/pipewire/filter-chain.conf.d/99-hrtf-71.conf (example — select manually per game)
  context.modules = [
    { name = libpipewire-module-filter-chain
      args = {
        node.description = "Virtual 7.1 HRTF (SOFA)"
        media.name       = "Virtual 7.1 HRTF (SOFA)"
        filter.graph = {
          nodes = [
            { type = sofa label = spatializer name = sp config = { filename = "/path/to/your.sofa" } }
          ]
        }
        capture.props = {
          node.name          = "virtual_hrtf_71_sink"
          media.class        = Audio/Sink
          audio.channels     = 8
          audio.position     = [ FL FR FC LFE RL RR SL SR ]
          device.form-factor = "headphone"
          device.icon-name   = "audio-headphones"
        }
        playback.props = {
          node.name    = "output.virtual_hrtf_71"
          node.passive = true
          audio.position = [ FL FR ]
        }
      }
    }
  ]
  ```
  > **Warning (No Double-HRTF):** Do **NOT** route games through a PipeWire SOFA spatializer when `PROTON_SPATIAL_SOUND=1`, OpenAL Soft HRTF, or a built-in binaural engine (CrySpatial, Steam Audio, Hellblade) is active. Always switch back to your plain stereo sink (or disable `USE_SPATIAL_SOUND=0`) before stacking any external virtualizer.

---

## Lutris, Heroic, Faugus & UMU

- **Lutris:** Enable advanced options, select `proton-cachyos-slr` (or your Proton build), disable the Lutris runtime, prefer system libraries, and set the command prefix to `steam-auto-run`.
- **Heroic / Faugus:** Choose `proton-cachyos-slr` and add `steam-auto-run` as the wrapper/command prefix.
- **UMU / Protonfixes:** Export `PROTON_VERB=waitforexitandrun` and `GAMEID=umu-<appid>` when needed.

---

## Troubleshooting

- **Fast crash on Wayland or DX12:** Open **Logs & Recovery** in `steam-auto-ui` (or run `steam-auto-run --last-log APPID`) and apply Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), or run `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Anti-cheat titles fail to launch:** Use `proton-cachyos-slr` (Steam Linux Runtime) and run `steam-auto-run --doctor` to verify EAC v2, `/dev/ntsync`, and `vm.max_map_count`.
- **Steam reverts launch options:** Close Steam completely before running `steam-auto-sync` or `steam-auto-sync --sanitize`.
- **Steam Overlay behavior on Wayland:** By default, `steam-auto-run` keeps `LD_PRELOAD` clean on native Wayland; set `KEEP_OVERLAY=1` per-game if you want Valve's overlay preserved on native Wayland (`XWAYLAND=1` only as a manual fallback if needed). Graceful `SIGTERM` (`exit_code=143`) transitions from multi-stage launchers (such as Battle.net for Overwatch 2) do not trigger false Stage 1/2 safe-mode lockouts.
- **Wrong or missing VRR cap:** Set `VRR_CAP=<fps>` explicitly, `VRR_CAP=0` to disable, or `VRR_MINUS_MARGIN=1` for `-6%` headroom. In Gamescope, only an explicit `VRR_CAP` exports DXVK/VKD3D caps.
- **Network QoS check:** Run `steam-net-boost status` (unprivileged read-only). Install the root helper with `./install.sh --with-net-boost` if you want automatic session QoS.

See [ARCHITECTURE.md](ARCHITECTURE.md) for design internals, [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for diagnosed fixes, [FAQ.md](FAQ.md) for common questions, and [i18n/README.md](i18n/README.md) for all 27 localized guides.
