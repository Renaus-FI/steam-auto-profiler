# SAP v4.5.0 — Steam Auto-Profiler Architecture (100% Pure Blood)

## Design Goal

Deliver a **100% Pure Blood (Zero Python, Zero runtime Bash)**, sub-2ms launch orchestrator, self-updating game intelligence SQLite knowledge base (`machine.db` v2), standalone privileged QoS helper (`sap-net-boost`), and dedicated native Vulkan GPU GUI (`sap-gui`) — preserving drop-in `argv[0]` symlink compatibility with legacy Steam Launch Options while keeping zero hardcoded user or hardware constants in tracked source code.

Core `sap`, privileged helper `sap-net-boost`, and native Vulkan `sap-gui` are built as **three strictly separate binaries**:
- `sap`: links **ONLY `libc.so.6` and `libm.so.6`** (zero Vulkan/wgpu/Wayland/XCB bloat, zero `PoolTasks` on warm `run`, `< 2 ms` warm launch path, 100% offline).
- `sap-net-boost`: standalone minimal helper linking **ONLY `libc.so.6` and `libm.so.6`** (zero SQLite/GUI/TUI deps, zero shell interpolation, strict allowlists, atomic flock, refcounted sessions, rollback guard).
- `sap-gui`: links Blood `pkg/ui` + `wgpu-native v29` + Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig for hardware-accelerated dark-mode control center rendering.

---

## Workspace & Module Map (`blood/workspace.blood`)

The Blood workspace is pinned to toolchain `0.0.28` (`blood/workspace.blood`) and split across seven packages with strict capability isolation:

```text
blood/
├── sap_core/     (pure domain logic, caps: [])
│   ├── types.blood            where refinement types, @derive(std.Json), ProfileToggleState, catalog & scan structs
│   ├── rules.blood            share/rules.json + rules.local.json merger & strict schema validator
│   ├── catalog_parsers.blood  AWACY JSON, UMU CSV, ProtonDB JSON, streaming SIMD Ludusavi YAML parsers
│   ├── env_parser.blood       allowlisted .env / environment.d loader, non-clobbering DXVK_CONFIG merger
│   ├── vdf.blood              text VDF + span-accurate localconfig.vdf editor (--migrate-to-sap) + binary shortcuts.vdf
│   ├── redact.blood           deterministic PII redactor (paths, Steam64, emails, MACs, private IPv4, sinks)
│   ├── classifier.blood       5-tier classifier + AWACY promotion + Chromium/CEF non-UE guard + PE/ELF merge
│   ├── recovery.blood         3-stage crash recovery state machine & amdgpu ring-timeout signatures
│   ├── bench.blood            std.simd.u8x32 newline scanner + MangoHud CSV A/B comparator + exact Welch's t-test
│   ├── policy_conflicts.blood conflict rules, LSFG 4.0+HDR, LACT guard helpers, backup eligibility, trace helper
│   ├── policy_resolve.blood   Bleeding-Edge Auto solver, VKD3D 3.2+, ELF/Vulkan gating, mutual exclusions
│   ├── policy_explain.blood   JSON & --explain provenance formatting
│   ├── verify_tests.blood     pkg/verify proofs (7 models: PolicySafety, Recovery, LactGuard, NetPolicy, NetHelperPrivilege, ScxSession, ProtonChannelRecovery, 26 verify.breaks)
│   ├── net.blood              SAP Net Engine pure logic (diffserv4 DSCP/CAKE calibration, bufferbloat grading)
│   ├── net_helper.blood       allowlists, traversal checks, RFC1918 LAN-exempt & refcount primitives
│   ├── scx_guard.blood        refcounted concurrent scx_loader session & priority coordinator
│   └── core_tests.blood       std.Tape property tests, Welch, LSFG/VKD3D, catalog/migration/rules & v0.0.26 regression tests
├── sap_net_helper/ (standalone minimal privileged QoS helper -> build/sap-net-boost, libc+libm only)
│   └── main.blood             zero-shell execve tc/nft/ip/ethtool/sysctl, flock, refcount, rollback guard
├── sap_db/       (pure-Blood SQLite via pkg/bsqlite + pkg/sql / sql.sqlite, SCHEMA_VERSION = 2, 22 tables)
│   ├── schema.blood           22-table DDL + additive v4.3.0 columns + @derive(sql.Row, std.Json, Show) structs
│   ├── store.blood            WAL-mode bound queries, WARM_CACHE_VERSION=3 sidecar cache, bench/backup/net tables
│   └── store_tests.blood      v1->v2 & pre-v4.3 migration, CRUD, net tables, warm RO & stale-cache/uninit-DB tests
├── sap_probe/    (zero-hardcoded live workstation discovery)
│   ├── elf_radv.blood         std.simd.u8x32 ELF64/ELF32 libvulkan_radeon.so token extractor (64 ∩ 32, AMD_USERQ check)
│   ├── scx_probe.blood        read-only org.scx.Loader D-Bus & non-interactive pkcheck probe
│   ├── audit_probe.blood      read-only CompatToolMapping, environment.d, orphan locks, shortcuts & RDNA 4 readiness audit
│   ├── game_scanner.blood     bounded SIMD PE/ELF engine/API/upscaler/DirectStorage scanner (4 MiB cap)
│   ├── storage_probe.blood    read-only compatdata/shadercache audit protecting Non-Steam (>= 2^31) & whitelist
│   ├── online_sync.blood      ETag-cached host curl (--proto =https) sync for AWACY, UMU, ProtonDB, Ludusavi
│   ├── pacman_probe.blood     /var/lib/pacman/local mtime fingerprint + direct desc file reader
│   ├── sysfs_hw.blood         /proc & /sys probes (CPU/EPP, sched_ext, DRM, USB/HID, NVMe, Discord IPC, PATH shadow)
│   ├── runtime_probe.blood    kscreen-doctor (HDR nits/override), OpenAL, LACT VR, pw-dump, vulkaninfo, VR, Proton, Steam
│   ├── sync_engine.blood      scope/fork parallel sync + game_intel & storage_prefixes persistence
│   └── probe.blood            unit tests for pacman, display HDR override, OpenAL, LACT, and PATH shadowing
├── sap_tui/      (native Blood pkg/tui + pkg/fuzzy interactive terminal UI, EN + RU)
│   ├── app.blood              4-tab TUI (Game Intelligence badges, [o] online sync, bench_runs, storage_prefixes)
│   └── app_tests.blood        headless tui.TestApp tests (fuzzy filter, toggles, recovery clear, SyncOnline, PII export)
├── sap_gui/      (dedicated native Vulkan GPU GUI binary, pkg/ui + pkg/image + wgpu-native v29, EN + RU)
│   ├── state.blood            EN/RU i18n, Steam header lookup, local rules merger, --demo state, profile+LACT persistence
│   ├── view.blood             4 views: GPU bench chart (ui.canvas), Steam banners, direct launch, toggles, rules editor
│   ├── main.blood             --check, --demo, --headless-test, --headless-render, pkg/image loader, detached worker
│   └── gui_tests.blood        i18n parity, headless 4-tab render, chart, rules merger & MemFs tests
└── sap/          (multi-call native CLI binary + pure Blood repo/E2E/parity tests)
    ├── argv.blood             /proc/self/cmdline + SAP_ARGV0 dispatch + atomic temp-write helper
    ├── cmd_bench.blood        MangoHud CSV comparator, arm/status/cancel/run, Welch-aware history
    ├── cmd_db.blood           db sync [--online], inspect, diff, stats, recovery
    ├── cmd_proton.blood       proton-update (host curl/gh + sha512sum)
    ├── cmd_rules.blood        rules update [--check] [--json], --validate-rules
    ├── cmd_storage.blood      clean-shaders, clean-prefixes (read-only), _backup-save (ludusavi)
    ├── cmd_sync.blood         detect, sync [--migrate-to-sap]
    ├── commands_run.blood     fail-open run, armed A/B hook, LACT defer guard, vr/vr-run, doctor [--fix]
    ├── main.blood             zero-PoolTasks warm fast path, smart `ui` dispatcher, TUI worker, CLI error boundary
    ├── bench_cli_tests.blood  MangoHud CSV A/B + v4 bench --save/history tests
    ├── cli_e2e_tests.blood    end-to-end sap/sap-gui/shims/migration/doctor/clean-prefixes tests
    ├── net_boost_tests.blood  steam-net-boost preservation & safety tests
    ├── install_tests.blood    isolated temp-HOME install.sh idempotency & uninstall tests
    └── repo_parity_tests.blood zero-Python, shellcheck, groff, completions/man parity, rules & EN/RU doc tests
```

Companion files outside `blood/`:
- `bin/{sap,steam-auto-run,vr-run,steam-auto-detect,steam-auto-bench,steam-auto-clean-shaders,steam-auto-sync,steam-auto-proton-update,steam-auto-ui}`: thin POSIX dispatch shims invoking `exec -a "$SELF_NAME" "$SAP_BIN" "$@"`.
- `bin/steam-net-boost`: minimal auditable privileged QoS helper preserving static root CAKE and HTB + leaf CAKE hierarchies.
- `share/rules.json` + `schemas/rules.schema.json`: declarative single source of truth for GPU PCI IDs, anti-cheat AppIDs, retired/debug-only/managed Proton variables, vkBasalt presets, and per-AppID guards.

---

## Machine Knowledge Database (`machine.db` v2 — 22 Tables)

Stored at `${XDG_STATE_HOME:-$HOME/.local/state}/steam-auto-profiler/machine.db` (WAL mode, `busy_ms: 5000`, `SCHEMA_VERSION = 2`; auto-migrates v1 databases seamlessly without losing user telemetry or recovery states).

| Table | Primary Key | Contents |
| --- | --- | --- |
| `meta` | `key` | Schema version, subsystem fingerprints, ETag headers & online catalog sync timestamps |
| `packages` | `name` | Installed versions and build timestamps (direct `/var/lib/pacman/local/*/desc` reads) |
| `driver_caps` | `(kind, token)` | ELF64 ∩ ELF32 `RADV_EXPERIMENTAL`, `RADV_PERFTEST`, `RADV_DEBUG` tokens and `vulkaninfo` extensions |
| `proton_builds` | `slot_name` | Installed Proton builds, version, toolchain (`gcc`/`llvm`), SLR status, and verified `PROTON_*` switches |
| `hardware` | `(category, item_key)` | CPU/EPP, `sched_ext`, GPUs/PCI pin, display HDR nits/override/WCG/VRR, PipeWire graph, OpenAL, LACT VR, USB/HID, VR, NVMe |
| `games` | `appid` | Steam + Non-Steam (`shortcuts.vdf`) library, runtime target, 5-tier class, anti-cheat, VR, upscaler flags, `CompatToolMapping` |
| `launch_telemetry` | `id` (auto) | Launch timing (`resolve_us`), elapsed seconds, exit code, crash flag/reason, recovery stage |
| `recovery_states` | `appid` | Stage (`0..3`), mode, consecutive crashes, last crash reason, Proton/Mesa versions, auto-expiry epoch |
| `changelog` | `id` (auto) | Structured diff entries recorded whenever packages, driver caps, Proton builds, hardware, or games change |
| `game_intel` | `appid` | Bounded SIMD PE/ELF scan results (`engine_name`, `graphics_api`, `has_directstorage`, `upscaler_info`, `pe_exe`, `scanned_at`) |
| `external_anticheat` | `steam_appid` | `AreWeAntiCheatYet` catalog (`name`, `anticheats`, `status`, `updated_at`) |
| `umu_catalog` | `(store, codename)` | `umu-database` catalog (`umu_id`, `title`) |
| `protondb_ratings` | `appid` | Installed AppIDs only, 7-day TTL (`tier`, `trending_tier`, `confidence`, `total_reports`, `fetched_at`) |
| `save_coverage` | `appid` | `ludusavi-manifest` match & local backup presence (`game_name`, `has_manifest`, `has_local_backup`, `updated_at`) |
| `bench_runs` | `id` (auto) | Saved `sap bench --save` runs stamped with Kernel, Mesa, Proton (`gcc`/`llvm`), `sched_ext` ops, FPS, lows, p99, stutter |
| `storage_prefixes` | `appid` | Strictly read-only `compatdata` and `shadercache` byte usage, `is_protected`, and `is_orphan` flags |
| `save_backups` | `appid` | Detached post-exit `ludusavi` backup status & timestamps (`AUTO_SAVE_BACKUP=1`) |
| `bench_sessions` | `appid` | Persistent Steam-native 2-launch A/B benchmark sessions (`sap bench arm|status|cancel`) |
| `bench_run_stats` | `run_id` | Sample `avg_ms`, `var_ms`, `median_ms`, `p95_ms` for exact Welch's t-test significance |
| `net_probes` | `id` (auto) | Live bufferbloat, RTT, jitter, packet loss, DNS latency, and stability score history |
| `net_profiles` | `appid` | Resolved per-AppID DSCP/CAKE tin policy and provenance |
| `net_shaper_state` | `iface` | Calibrated HTB + CAKE / IFB ingress shaper parameters and LAN bypass state |

### Refresh Triggers
1. **Local Background (`systemd --user`):** `sap-db-sync.{service,path,timer}` watches `/var/lib/pacman/local`, `~/.config/pipewire`, WirePlumber `default-nodes`, and `compatibilitytools.d`.
2. **Online Background (`systemd --user`, opt-in via `--with-online-db-sync`):** `sap-db-online-sync.{service,timer}` runs `sap db sync --online` daily via host `curl` (`--proto =https`, timeouts, `If-None-Match` ETag caching). Never invoked on game launches.
3. **Zero-PoolTasks Warm Read Path:** Warm `sap run` executes via `sap_db.load_warm_bundle_ro` (single read-only `bsqlite.Database.open` handle) enriched with fail-open PK lookups on `game_intel`, `external_anticheat`, and `protondb_ratings`, plus instant cached WirePlumber sink switching.

---

## Security & Fail-Open Design

- **Zero Python Surface:** No `.py` scripts, PyQt6 runtime, or `python3` build/CI steps exist anywhere in the repository.
- **Host-Tool Security Boundary:** Blood's pre-alpha `pkg/tls` and `std.crypto` are never imported. Online catalog fetches (`sap db sync --online`) and Proton release checks (`sap proton-update`) invoke host `curl` (`--proto =https`), `gh`, and `sha512sum` via typed `std.sys.Process` effects.
- **Strictly Offline & Fail-Open Launch Hot Path:** `sap run` never touches the network and degrades gracefully to safe defaults if SQLite, PipeWire, or `kscreen-doctor` fails.
- **Read-Only Storage Audit:** `sap clean-prefixes --report` never deletes files and unconditionally protects `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, `0`, `ignored_appids`, Non-Steam shortcuts, and numeric IDs `>= 2147483648`.
- **VDF Safety:** `sap sync` (including `--migrate-to-sap`) strictly refuses all writes while Steam is running and creates timestamped backups before byte-exact span edits.
- **Zero Hardcoded PII or Machine Constants:** Enforced by `./scripts/check.sh` across every tracked and untracked non-binary file.

---

## Formal Verification & Property Testing

- **Effect Isolation:** All core domain modules in `sap_core` declare pure signatures (`caps: []`).
- **`pkg/verify` Model Checking (`blood/sap_core/verify_tests.blood`):**
  - `PolicySafetyModel` (`sp.explore`) proves anti-cheat isolation (including `EvalAwacyAnticheat`), FG vs `PROTON_VKD3D_LOWLATENCY` mutual exclusion, RDNA 4 hang protection, native-vs-Proton isolation, and headphones-only spatial audio.
  - Triple `verify.breaks` mutation gates verify planted anti-cheat OptiScaler, LSFG+low-latency, and AWACY bypass regressions are caught.
  - `RecoveryModel` proves 3-stage crash recovery always converges cleanly.
  - Unit & property tests cover Chromium/CEF non-UE safety and `ProfileToggleState` round-trip fidelity.
- **`std.Tape` Property Tests:** Cover `.env` injection rejection, non-clobbering `DXVK_CONFIG` merging, VDF span preservation, and PII redaction.
