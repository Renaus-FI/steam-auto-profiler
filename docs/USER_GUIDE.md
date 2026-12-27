# Steam Auto-Profiler v3.1 User Guide (English)

> Russian edition: [Руководство пользователя (RU)](i18n/cis/USER_GUIDE.ru.md) · Architecture: [ARCHITECTURE.md](ARCHITECTURE.md) · Troubleshooting: [TROUBLESHOOTING.md](TROUBLESHOOTING.md) · FAQ: [FAQ.md](FAQ.md)

**Steam Auto-Profiler v3.1** is a native **Blood** (`sap`) pre-launch gaming orchestrator, self-updating workstation SQLite knowledge base (`machine.db`), and interactive EN/RU control center for CachyOS / Arch Linux. Every CLI entrypoint (`steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`) dispatches through a single compiled binary via `argv[0]` symlinks.

---

## Requirements

- Linux desktop session (KDE Plasma 6 / Wayland, GNOME, wlroots, or X11) and Steam.
- **To build from source:** Blood `0.0.24+` (`~/.blood/bin/blood`) and Clang 16+. **Zero `libsqlite3` runtime dependency** — `sap` embeds pure-Blood `pkg/bsqlite` (links `libc` and `libm` only).
- **Optional UI:** `PyQt6` or `PySide6` for the lean EN/RU Qt6 window; zero Python dependencies needed for the built-in native Blood terminal UI (`sap tui`).
- **Optional host helpers:** `curl` / `gh` and `sha512sum` (used by `steam-auto-proton-update`), `mangohud` (`BENCH=1`), `tc` / `ip` / `ethtool` (`steam-net-boost`).

---

## Installation (User-Space, Zero `sudo`)

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
make build
./install.sh --with-auto-sync --with-proton-updater --with-completions --with-man
```

`./install.sh` installs strictly into user space (`~/.local/bin`, `~/.local/share`, `~/.config`):
- `~/.local/bin/sap` plus 7 drop-in symlinks (`steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`).
- `~/.local/bin/steam-auto-ui` (lean EN/RU Qt6 frontend backed by `sap`, automatically launching `sap tui` if Qt6 is absent).
- `~/.local/bin/steam-net-boost` (minimal auditable QoS helper).
- `~/.local/share/steam-auto-profiler/rules.json` and denoised `dls:cas` `vkBasalt` presets (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, `VKBASALT_TOGGLE_KEY=Pause`).
- User systemd units: `sap-db-sync.service`, `sap-db-sync.path` (watching `/var/lib/pacman/local`, `~/.config/pipewire`, and Steam `compatibilitytools.d`), and `sap-db-sync.timer`.

Ensure `~/.local/bin` precedes `/usr/local/bin` in `PATH` if older system-wide v2.x copies exist (checked automatically by `steam-auto-run --doctor`).

To remove user-space files:

```bash
./install.sh --uninstall
```

---

## Machine Knowledge Database (`sap db`)

Instead of hardcoding hardware or driver versions, `sap` maintains `~/.local/state/steam-auto-profiler/machine.db`:

```bash
sap db sync                          # Parallel fingerprint-gated incremental refresh
sap db sync --force                  # Rebuild every subsystem snapshot
sap db inspect                       # Human-readable summary
sap db inspect --json                # Full JSON export (packages, caps, hardware, games, recovery)
sap db diff                          # Change history across packages, drivers, Proton, and hardware
```

`machine.db` tracks:
- Installed gaming/system packages (read directly from `/var/lib/pacman/local/*/desc`).
- Live ELF64 ∩ ELF32 `RADV_EXPERIMENTAL`, `RADV_PERFTEST`, and `RADV_DEBUG` tokens extracted from `libvulkan_radeon.so` via `std.simd.u8x32`, plus `vulkaninfo` device extensions (`VK_AMD_anti_lag`, `VK_EXT_descriptor_heap`, `VK_EXT_present_timing`, `VK_KHR_present_wait2`, video decode/encode).
- Every installed Proton/SLR/Native/Nightly/LLVM/GE build and its verified `PROTON_*` switches.
- CPU/EPP, `sched_ext`, discrete GPU PCI pin, active display (mode, Hz, HDR, VRR), PipeWire audio graph (resolving virtual DSP filter-chains to physical parent sinks), USB/HID devices, VR runtimes, and NVMe schedulers.
- Steam + Non-Steam (`shortcuts.vdf` read-only) library inventory, anti-cheat & upscaler DLL classification, `CompatToolMapping` overrides, launch latency telemetry, crash-recovery state, and change diffs.

---

## Launch Pipeline & Bleeding-Edge Auto Mode

1. **AppID & Facts Resolution:** Resolves `SteamAppId`, `STEAM_COMPAT_APP_ID`, or `GAMEID` (stripping `umu-`), reads cached facts from `machine.db`, and runs a zero-subprocess mtime check for PipeWire sink / display HDR changes. Strictly fail-open if any DB or probe call fails.
2. **5-Tier Classification Priority:**
   1. `competitive-anticheat` (EAC, BattlEye, Ricochet, ACE — ban-safe subset only).
   2. `vr` (`openvr_api.*`, `openxr_loader.*`, `*.vrmanifest`, or `vr-run` shortcut).
   3. `native-fsr4` / `native-fsr` (FidelityFX SDK 3.1+ / `amdxcffx64.dll`).
   4. `legacy-upscaler` (DLSS, XeSS, Streamline, FSR 2/3.0 -> `USE_OPTISCALER=1` on AMD RDNA 3/4 non-AC Proton).
   5. `standard` (Bleeding-Edge Auto native Wayland + HDR + low-latency VRR).
3. **Precedence:** Caller inline env > per-game `.env` profile > `$XDG_CONFIG_HOME/environment.d/*.conf` > `share/rules.json` (+ optional `rules.local.json`) > `machine.db` Bleeding-Edge Auto defaults.
4. **Driver, Proton & Audio Policy:**
   - **Native Wayland & PipeWire:** `PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`, `PROTON_USE_NTSYNC=1`, `WAYLANDDRV_SHORTCUT_INHIBIT=0`, and dynamic `PROTON_DISCORD_BRIDGE=1` when Discord/Vesktop/Equibop IPC is active.
   - **AMD RADV & VKD3D:** Pins discrete GPU (`MESA_VK_DEVICE_SELECT`), sets `AMD_VULKAN_ICD=RADV`, keeps `MESA_SHADER_CACHE_MAX_SIZE=16G+`, enables only live-verified `RADV_EXPERIMENTAL` (`video_decode`) / `RADV_PERFTEST` tokens, uses native `VK_AMD_anti_lag`, enables `PROTON_NATIVE_AGS=1`, `PROTON_LOCAL_SHADER_CACHE=1`, `PROTON_USE_WOW64=1` where safe, and `VKD3D_CONFIG=descriptor_heap,dxr12` (`no_descriptor_heap,dxr12` on SafeDX12 / Stage-2 recovery). Experimental RDNA 4 compute flags (`hic,bfloat16,msrtss`) stay opt-in behind `RADV_EXP_COMPUTE=1`.
   - **Low-Latency-First Frame Generation:** `USE_MLFG=0` and `USE_AFMF=0` (`DISABLE_AFMF=1`) by default so `PROTON_DXVK_LOWLATENCY=1` and `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` general / `200` competitive) stay active. Explicit `MLFG=1` disables Anti-Lag, AFMF, VKD3D low-latency, and VRR caps; explicit `AFMF=1` disables MLFG and VKD3D low-latency and halves VRR caps (`floor(VRR_CAP / 2)`).
   - **Headphones-Only 3D Spatial Audio & OpenAL Soft 1.25:** Enables `PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1` strictly on headphone/headset PipeWire sinks (never on speakers or built-in binaural titles such as `594650`). `USE_OPENAL_HRTF=auto|0|1` defaults to `auto` using non-deprecated `stereo-mode` + `stereo-encoding` (`headphones`/`hrtf` vs `speakers`/`basic`).
   - **Retired Variable Purge:** Deprecated and debug-only variables listed in `share/rules.json` (`retired_proton_vars` and `debug_only_proton_vars`) are automatically stripped at launch and during `steam-auto-sync --sanitize`.
   - **Late-December 2026 Guards:** Forces `LOW_LATENCY_LAYER=0` on RDNA 4 (`Korthos-Software/low_latency_layer#39`), strips `wmma_rdna3_workaround` when `PROTON_FSR4_MODEL` is set (`CachyOS/proton-cachyos#364`), applies version-gated XWayland guard for `2073850` (`CachyOS/proton-cachyos#369`), and protects `594650`, `1172620`, `2483190`, `548430`, and UE4/5 titles.
5. **3-Stage Self-Healing Crash Recovery:** Catches rapid crashes (`< 60s` non-zero exit), `amdgpu` ring timeouts (`journalctl -k`), and crash signatures (`CrashReportClient`, `EXCEPTION_ACCESS_VIOLATION`, `VK_ERROR_DEVICE_LOST`, `VkResult`, `SIGSEGV`). Escalates per AppID across **Stage 1 (`SAFE_LAYERS`)** -> **Stage 2 (`CONSERVATIVE_XWAYLAND`)** -> **Stage 3 (`SAFE_BASELINE`)** inside `machine.db`, resetting consecutive crashes after a clean `>= 120s` session and **auto-expiring** once Mesa or Proton updates in `machine.db` (or after 30 days).

---

## Command Reference

### `steam-auto-run` / `sap run`
```bash
steam-auto-run --doctor [--fix] [--clean-stale] [--json] # Realpath PATH check + Blood discovery + drift audit + repair
sap doctor --fix                                      # Alias for automated user-space self-maintenance (zero sudo)
sap stats [--json] [--limit N]                        # Top launched titles, median overhead (us), active recoveries & diffs
sap recovery list [--json]                            # Inspect crash-recovery tiers stored in machine.db
sap recovery clear <APPID|--all> [--json]             # Reset one or all crash-recovery states cleanly
steam-auto-run --dry-run --json 1091500               # Structured launch preview (schema_version: 1)
steam-auto-run --explain 1091500                      # Decision trace, matched rules, conflicts, timing (us)
steam-auto-run --export-diag 1091500 --output d.txt   # PII-redacted diagnostic bundle
steam-auto-run --inspect 2073850                      # Inspect classification and active guards
steam-auto-run --reset 1091500                        # Wipe saved profile and recovery state
steam-auto-run --list-profiles                        # List saved .env profiles
steam-auto-run --last-log [APPID]                     # Print bounded recent launch log
steam-auto-run --reapply-input <APPID|0>              # Re-trigger Steam Input layout
SAP_NO_CACHE=1 steam-auto-run --dry-run 1091500       # Refresh volatile display/audio/session state only
SAP_FORCE_DB_REBUILD=1 steam-auto-run --dry-run 1091500 # Force full packages/ELF/games rebuild
SAP_DEFAULT_AUDIO_SINK=<node> steam-auto-run --explain 1091500 # Test sink switch without changing PipeWire
```

### `vr-run` / `sap vr-run`
Scrubs flatscreen HDR/VRR/Wayland/low-latency/AFMF overrides (`DISABLE_AFMF=1`), pins discrete GPU, probes WiVRn/XRizer/OpenXR paths, and sets up VR launch execution:
```bash
vr-run %command%
vr-run --dry-run true
```

### `steam-auto-detect` / `sap detect`
```bash
steam-auto-detect --inspect --json 1091500
steam-auto-detect --audio-info --json
```

### `steam-auto-bench` / `sap bench`
Fast `std.simd.u8x32` MangoHud CSV A/B comparator computing Avg FPS, 1%/0.1% Lows, P99 frametime, and stutter spikes:
```bash
steam-auto-bench baseline.csv candidate.csv
steam-auto-bench --json --baseline-label gcc --candidate-label llvm a.csv b.csv
steam-auto-bench --markdown a.csv b.csv
```

### `steam-auto-clean-shaders` / `sap clean-shaders`
Symlink-safe cache cleaner protecting `PrismLauncher` shaderpacks:
```bash
steam-auto-clean-shaders --report --json
steam-auto-clean-shaders --dry-run
steam-auto-clean-shaders
```

### `steam-auto-sync` / `sap sync`
Span-accurate `localconfig.vdf` editor (strictly refuses writes while Steam is running; `shortcuts.vdf` is read-only):
```bash
steam-auto-sync --report
steam-auto-sync --dry-run
steam-auto-sync --sanitize --dry-run
steam-auto-sync --migrate-cachy-run
steam-auto-sync --keep-backups 5
```

### `steam-auto-proton-update` / `sap proton-update`
Tracks Proton-CachyOS (`stable` / `nightly`, `gcc` / `llvm`) using host `curl` / `gh` and `sha512sum` (Blood's pre-alpha `pkg/tls` and `std.crypto` are never used):
```bash
steam-auto-proton-update --check
steam-auto-proton-update --channel nightly --toolchain llvm --json
steam-auto-proton-update --set-channel stable --set-toolchain gcc
steam-auto-proton-update --audit-contract
steam-auto-proton-update --rollback
steam-auto-proton-update --cleanup-only
```

### Control Center (`sap tui` & `steam-auto-ui`)
EN + RU only, backed 100% by `sap` and `machine.db`:
```bash
sap tui                              # Native Blood pkg/tui (4 tabs, L=EN/RU, D=DB diff, j/k=select, Q=quit)
steam-auto-ui                        # PyQt6/PySide6 GUI if available, otherwise sap tui
steam-auto-ui --gui --lang ru        # Explicit Qt6 GUI in Russian
steam-auto-ui --tui                  # Launch sap tui directly
steam-auto-ui --check                # Headless JSON health check
```

---

## Steam Launch Option Templates

```text
steam-auto-run %command%                     # Standard / Competitive flatscreen
vr-run %command%                             # VR (WiVRn / XRizer / OpenXR)
MLFG=1 steam-auto-run %command%              # Opt-in MLFG frame generation
AFMF=1 steam-auto-run %command%              # Opt-in afmf-linux frame generation
BENCH=1 steam-auto-run %command%             # Hidden MangoHud CSV benchmark
VRR_MINUS_MARGIN=1 steam-auto-run %command%  # Optional -6% VRR FPS headroom
CONSERVATIVE=1 steam-auto-run %command%      # Disable experimental defaults
GAMEID=umu-2357570 steam-auto-run %command%  # Lutris / Heroic / UMU
```

---

## Optional `sudo` Integration

This repo never executes `sudo` automatically. If you previously installed v2.x system-wide into `/usr/local/bin` or want a pacman hook to trigger `sap db sync` on every `pacman -Syu`, run `steam-auto-run --doctor` to inspect PATH shadowing and apply optional root symlinks/hooks manually.
