# SAP v4.4.0 — Steam Auto-Profiler User Guide (English)

> Russian edition: [Руководство пользователя (RU)](i18n/cis/USER_GUIDE.ru.md) · Architecture: [ARCHITECTURE.md](ARCHITECTURE.md) · Troubleshooting: [TROUBLESHOOTING.md](TROUBLESHOOTING.md) · FAQ: [FAQ.md](FAQ.md)

**SAP v4.4.0 (`SAP — Steam Auto-Profiler`)** is a **100% Pure Blood (Zero Python, Zero runtime Bash)** pre-launch gaming orchestrator, standalone privileged QoS helper (`sap-net-boost`), per-game `scx_loader` (`SCHED_MODE`) controller, self-updating game intelligence & network SQLite knowledge base (`machine.db` v2, 22 tables with stack-tuple regression detection), read-only environment auditor (`sap audit`), Proton channel manager (`sap proton list|channel|update|audit`), Steam-native A/B benchmark orchestrator with Welch's t-test and `--preset` / `bisect` workflows, native **Vulkan GPU GUI (`sap-gui`)**, and interactive EN/RU terminal UI (`sap tui`) for CachyOS / Arch Linux.

Primary Steam Launch Options are **`sap run %command%`** and **`sap vr %command%`**. All legacy aliases (`steam-auto-run`, `vr-run`, `steam-auto-ui`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`) remain supported via `argv[0]` symlinks to `sap`, and `sap sync --migrate-to-sap` migrates existing Steam configs cleanly while Steam is closed.

---

## Requirements

- Linux desktop session (KDE Plasma 6 / Wayland, GNOME, wlroots, or X11) and Steam.
- **To build core `sap` from source:** Blood `0.0.27+` (`~/.blood/bin/blood`) and Clang 16+. **Zero Python and zero `libsqlite3` runtime dependency** — core `sap` links `libc` and `libm` only.
- **To build native Vulkan `sap-gui`:** `wgpu-native v29` in `/usr/local` plus Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig development libraries. Without `sap-gui`, `sap ui` falls back automatically to `sap tui`.
- **Optional host helpers:** `curl` / `gh` and `sha512sum` (used by `sap db sync --online` and `steam-auto-proton-update`), `mangohud` (`BENCH=1`), `tc` / `ip` / `ethtool` (`steam-net-boost`).

---

## Installation (User-Space, Zero `sudo`)

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
make build
./install.sh --with-auto-sync --with-proton-updater --with-online-db-sync --with-completions --with-man
```

`./install.sh` installs strictly into user space (`~/.local/bin`, `~/.local/share`, `~/.config`):
- `~/.local/bin/sap` (core CLI, `libc` + `libm` only) and `~/.local/bin/sap-gui` (native Vulkan GUI on Blood `pkg/ui` + `wgpu-native v29`).
- 8 drop-in symlinks pointing to `sap`: `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`, `steam-auto-ui`.
- `~/.local/bin/sap-net-boost` and thin shim `~/.local/bin/steam-net-boost` (native Pure Blood QoS helper, `libc` + `libm` only).
- `~/.local/share/steam-auto-profiler/rules.json` and denoised `dls:cas` `vkBasalt` presets (`sharp-taa.conf`, `VKBASALT_TOGGLE_KEY=Pause`).
- User systemd units: `sap-db-sync.{service,path,timer}` (local mtime refresh) and optional `sap-db-online-sync.{service,timer}` (daily `ETag`-cached online catalog refresh).

To uninstall user-space files cleanly:

```bash
./install.sh --uninstall
```

---

## Machine Knowledge Database (`machine.db` v2 & Online Catalogs)

`sap` maintains a 19-table SQLite database at `~/.local/state/steam-auto-profiler/machine.db` (auto-migrating v3.1.0/v4.0 databases without losing telemetry or recovery states):

```bash
sap db sync                          # Incremental local fingerprint-gated refresh (offline)
sap db sync --online                 # ETag-cached sync of AWACY, UMU, ProtonDB, and Ludusavi catalogs
sap db sync --online --force         # Bypass ETag and 7-day ProtonDB TTL caches
sap db inspect [--json]              # Full DB inspection (packages, caps, intel, catalogs, bench_runs, prefixes)
sap db diff                          # Change history across packages, drivers, Proton, and hardware
```

- **Online Catalogs (`sap db sync --online`):** Never invoked during game launches. Uses host `curl --proto =https` with `If-None-Match` ETags for `AreWeAntiCheatYet` (`external_anticheat`), `umu-database` (`umu_catalog`), `ProtonDB` (installed Steam AppIDs only, 7-day TTL), and `ludusavi-manifest` (`save_coverage` cross-checked against local backup dirs).
- **Bounded SIMD PE/ELF Scanner (`game_intel`):** Scans installed executables & DLLs (capped reads) to detect true engines (`UE5`, `UE4`, `Unity`, `Godot`, `REDengine`, `Source2`, `CryEngine`), graphics APIs (`DX12`, `DX11`, `Vulkan`, `OpenGL`), DirectStorage, and upscalers — eliminating Chromium/CEF `.pak` Unreal false positives.
- **Persistent Benchmarks (`bench_runs`):** `sap bench --save --appid <ID> --label <LABEL> <csv>` records Avg FPS, 1%/0.1% lows, p99, and stutter alongside live Kernel, Mesa, Proton (`gcc`/`llvm`), and `sched_ext` metadata. Query regressions anytime with `sap bench history [APPID] [--json]`.
- **Read-Only Storage Prefix Audit (`storage_prefixes`):** `sap clean-prefixes --report [--json]` audits `compatdata` and `shadercache` disk usage and flags orphaned AppIDs while unconditionally protecting `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, `ignored_appids`, Non-Steam shortcuts, and numeric IDs `>= 2147483648`.

---

## Launch Pipeline & Bleeding-Edge Auto Mode

1. **Offline & Fail-Open Launch Path:** `sap run` never touches the network, reads `machine.db` through a single read-only handle (`load_warm_bundle_ro`), refreshes volatile PipeWire/display state when needed, and degrades safely on any error.
2. **5-Tier Classification Priority:** `competitive-anticheat` (local files + `AreWeAntiCheatYet`) > `vr` > `native-fsr4` / `native-fsr` > `legacy-upscaler` > `standard`.
3. **Driver, Proton & Audio Policy:**
   - Native Wayland-only policy (`PROTON_ENABLE_WAYLAND=1`), decoupled game HDR (`HDR_MODE=auto|on|off` emitting `DXVK_HDR=1` regardless of `AUTO_HDR_SWITCH=0`), PipeWire, `/dev/ntsync`, discrete GPU pinning, verified `RADV_EXPERIMENTAL` / `RADV_PERFTEST` tokens, `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_MODEL`, `VKD3D_CONFIG=dxr12`, `PROTON_DXVK_LOWLATENCY=1` (and Reflex-gated `PROTON_VKD3D_LOWLATENCY=1`), multi-monitor `WAYLANDDRV_PRIMARY_MONITOR`, and dynamic `PROTON_DISCORD_BRIDGE=1`.
   - Experimental RDNA 4 compute flags (`hic,bfloat16,msrtss`) stay opt-in behind `RADV_EXP_COMPUTE=1`.
   - Headphones-only spatial audio (`PROTON_SPATIAL_SOUND=1` + OpenAL Soft 1.25 HRTF) never triggers on speaker setups or built-in binaural titles (`594650`).
   - Guards enforced automatically: `LOW_LATENCY_LAYER=0` on RDNA 4 (`Korthos-Software/low_latency_layer#39`), `wmma_rdna3_workaround` stripping with `PROTON_FSR4_MODEL` (`#364`), one-shot shell `PROTON_ENABLE_WAYLAND=0` diagnostic override only (legacy profile `USE_XWAYLAND` ignored and audited by `sap doctor` / `sap profiles migrate`), and full `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*`/`WAYLANDDRV_*` scrubbing on native Linux games.
4. **3-Stage Self-Healing Recovery (Wayland-Only):** Escalates fast crashes and `amdgpu` ring timeouts across `SAFE_LAYERS` -> `CONSERVATIVE_WAYLAND` -> `SAFE_BASELINE` inside `machine.db` without ever dropping native Wayland, auto-expiring on Mesa/Proton upgrades or after 30 days.

---

## Command Reference

### `sap run` / `steam-auto-run`
```bash
sap run %command%                                     # Canonical Steam Launch Option
sap doctor [--fix] [--clean-stale] [--json]           # HDR headroom, LACT VR, OpenAL, catalog freshness & repair
sap stats [--json] [--limit N]                        # Launch telemetry, median overhead (us), active recoveries
sap recovery list [--json]                            # Inspect crash-recovery tiers
sap recovery clear <APPID|--all> [--json]             # Reset one or all crash-recovery states
sap run --dry-run --json 1091500                      # Structured launch preview (schema_version: 1)
sap run --explain 1091500                             # Decision trace (engine/API, AWACY, ProtonDB, timing)
sap run --export-diag 1091500 --output diag.txt       # PII-redacted diagnostic bundle
sap run --doctor                                      # Alias for sap doctor
sap profiles migrate [--dry-run] [--apply] [--json]   # Audit & safely migrate legacy USE_XWAYLAND / AUTO_HDR_SWITCH=0 profiles
SAP_NO_CACHE=1 sap run --dry-run 1091500              # Volatile display/audio/session refresh only
SAP_FORCE_DB_REBUILD=1 sap run --dry-run 1091500      # Full local packages/ELF/games rebuild
```

### `sap vr` / `vr-run`
```bash
sap vr %command%                                      # Canonical VR Steam Launch Option
sap vr --dry-run true                                 # Preview isolated VR env (DISABLE_AFMF=1)
```

### `sap ui` / `sap-gui` / `sap tui`
```bash
sap ui                                                # Native Vulkan sap-gui (or sap tui fallback if headless)
sap ui --gui --lang ru                                # Force native Vulkan GUI in Russian
sap ui --tui                                          # Force native Blood terminal UI (EN + RU, [o]=online sync)
sap ui --check                                        # Headless JSON health check
sap-gui --demo --headless-render out.png --frames 3   # Offscreen Vulkan render with synthetic zero-PII data
```

### `sap bench` / `steam-auto-bench`
```bash
sap bench --json baseline.csv candidate.csv           # SIMD MangoHud CSV A/B comparator + Welch's t-test
sap bench --save --appid 1091500 --label mesa27 a.csv # Persist benchmark stamped with live stack
sap bench arm 1091500 --label-a base --env-a "USE_FSR4=0" --label-b cand --env-b "USE_FSR4=1"
sap bench status [APPID] [--json]                     # Inspect armed Steam-native A/B sessions
sap bench cancel <APPID|--all> [--json]               # Cancel armed session(s)
sap bench run 1091500 --label-a a --env-a "..." --label-b b --env-b "..." -- ./bench-cmd
sap bench history [APPID] [--json] [--limit N]        # Query historical benchmark runs + Welch badges
```

### `sap net` (SAP Net Engine — Bufferbloat & cgroupv2 DSCP QoS)
```bash
sap net probe [--quick|--full] [--skip-if-gaming] [--json]  # Measure DL/UL Mbps, idle vs loaded RTT, grade & DNS
sap net status [--json]                                       # Inspect NIC, HTB+CAKE tins, LAN bypass, sysctl & helper
sap net apply [--auto|--dry-run] [--no-ifb] [--json]          # Apply calibrated HTB+CAKE (optional IFB ingress)
sap net calibrate [--quick|--full] [--apply|--dry-run]        # Probe + compute/apply optimal framing, RTT & caps
sap net explain <APPID> [--json]                              # Show resolved NET_PROFILE, DSCP & CAKE diffserv4 tin
```

- Uses kernel-native `nftables` (`table inet sap_net_qos`, `socket cgroupv2`) inside an isolated user scope (`systemd-run --user --scope`), never touching `ufw`, `LD_PRELOAD`, or anti-cheat invariants.
- **CAKE `diffserv4` mapping safety:** Linux `sch_cake` places `CS4`/`CS5` inside the 25% **Voice** tin (not Video). SAP strictly assigns `AF41` (Video tin, 50% ceiling) to `mmo-coop-extraction` and low/uncalibrated-upload titles, reserving `EF` (Voice tin, 25%) for `competitive-fps` on calibrated links with `>= 12 Mbps` upload headroom, while demoting bulk background apps to `CS1` (Bulk tin, 6.25%).
- Override per game via `NET_PROFILE=auto|competitive-fps|mmo-coop-extraction|vr-lan-stream|singleplayer-offline|off` in `~/.config/steam-auto-profiler/profiles/<APPID>.env`, or cycle inside `sap tui` / `sap-gui`.

### `sap rules`, `sap sync`, `sap clean-prefixes`, `steam-auto-clean-shaders`, `steam-auto-proton-update`
```bash
sap rules update [--check] [--json]                   # ETag-cached upstream rules overlay (schema-validated)
sap sync --migrate-to-sap --dry-run                   # Preview steam-auto-run/vr-run -> sap run/sap vr migration
sap sync --migrate-to-sap                             # Apply migration (refuses while Steam is running)
sap clean-prefixes --report [--json]                  # Strictly read-only compatdata/shadercache orphan audit
steam-auto-clean-shaders --report --json              # Safe Mesa/RADV shader cache audit
steam-auto-proton-update --check                      # Host curl/gh + sha512sum release check
sap --validate-rules share/rules.json schemas/rules.schema.json
```

---

## Migrating from v3.1.0 (Last Python-Hybrid Release)

v3.1.0 is permanently archived at branch `archive/v3.1-last-python` (tag `v3.1-last-python`). Existing `steam-auto-run %command%` and `vr-run %command%` Launch Options continue working unchanged via symlinks. When you are ready to switch to canonical `sap run %command%` / `sap vr %command%`, close Steam and run:

```bash
sap sync --migrate-to-sap --dry-run
sap sync --migrate-to-sap
```
