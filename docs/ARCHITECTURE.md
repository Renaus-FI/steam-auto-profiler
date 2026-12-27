# Steam Auto-Profiler v3.1 Architecture (Blood)

## Design Goal

Deliver an ultra-fast, self-discovering, self-updating, formally verified launch orchestrator and machine knowledge base compiled into a **single native Blood binary (`sap`)**, preserving 100% drop-in `argv[0]` symlink compatibility with existing Steam Launch Options while keeping zero hardcoded user or hardware constants in tracked source code.

---

## Workspace & Module Map (`blood/workspace.blood`)

The Blood workspace is pinned to toolchain `0.0.24` (`blood/workspace.blood`) and split across five packages with strict capability isolation:

```text
blood/
├── sap_core/     (pure domain logic, caps: [])
│   ├── types.blood         where refinement types, @derive(std.Json) records, AppID & VRR helpers
│   ├── rules.blood         built-in defaults + share/rules.json & rules.local.json merger, regex class matcher
│   ├── env_parser.blood    allowlisted .env / environment.d loader, non-clobbering DXVK_CONFIG merger
│   ├── vdf.blood           text VDF + span-accurate localconfig.vdf editor + read-only binary shortcuts.vdf
│   ├── redact.blood        deterministic PII redactor (paths, Steam64, emails, MACs, private IPv4, sinks)
│   ├── classifier.blood    5-tier classifier + UE/Godot/Reflex/FG/binaural detection
│   ├── recovery.blood      3-stage crash recovery state machine & amdgpu ring-timeout signatures
│   ├── bench.blood         std.simd.u8x32 newline scanner + MangoHud CSV A/B comparator
│   ├── policy.blood        Bleeding-Edge Auto solver, ELF/Vulkan gating, mutual exclusions, JSON & --explain
│   ├── verify_tests.blood  pkg/verify formal proofs (PolicySafetyModel, RecoveryModel, verify.breaks)
│   └── core_tests.blood    std.Tape property tests & @budget checks
├── sap_db/       (pure-Blood SQLite via pkg/bsqlite + pkg/sql / sql.sqlite)
│   ├── schema.blood        9-table DDL + @derive(sql.Row, std.Json, Show) row structs
│   ├── store.blood         WAL-mode bound sql"..." queries, changelog diffs, telemetry & recovery persistence
│   └── store_tests.blood   in-memory sql.sqlite.Memory + Clock.Fixed round-trip test
├── sap_probe/    (zero-hardcoded live workstation discovery)
│   ├── elf_radv.blood      std.simd.u8x32 ELF64/ELF32 libvulkan_radeon.so token extractor (64 ∩ 32)
│   ├── pacman_probe.blood  /var/lib/pacman/local mtime fingerprint + direct desc file reader
│   ├── sysfs_hw.blood      /proc & /sys probes (CPU/EPP, sched_ext, DRM, USB/HID, NVMe, Discord IPC, PATH shadow)
│   ├── runtime_probe.blood kscreen-doctor, pw-dump (+ filter-chain parent trace), vulkaninfo, VR, Proton, Steam
│   ├── sync_engine.blood   scope/fork structured-concurrency parallel sync + fast lazy audio/HDR check
│   └── probe.blood         unit tests for pacman and display parsers
├── sap_tui/      (native Blood pkg/tui + pkg/fuzzy interactive terminal UI, EN + RU)
│   ├── app.blood           4-tab interactive control center (System & DB, Fuzzy Games & Toggles, Telemetry, Rules & Diag)
│   └── app_tests.blood     headless tui.TestApp tests (fuzzy filter, atomic MemFs toggles, recovery clear, PII export)
└── sap/          (multi-call native CLI binary)
    ├── argv.blood          /proc/self/cmdline + SAP_ARGV0 dispatch + atomic temp-write helper
    ├── commands_aux.blood  db, stats, recovery, detect, bench, clean-shaders, sync, proton-update
    ├── commands_run.blood  fail-open run, vr-run, doctor [--fix], --explain, --export-diag, recovery & notify-send
    └── main.blood          zero-PoolTasks warm fast path, TUI background worker, formatted CLI error boundary
```

Companion files outside `blood/`:
- `bin/{steam-auto-run,vr-run,steam-auto-detect,steam-auto-bench,steam-auto-clean-shaders,steam-auto-sync,steam-auto-proton-update}`: thin POSIX dispatch shims invoking `exec -a "$SELF_NAME" "$SAP_BIN" "$@"`.
- `bin/steam-auto-ui`: lean EN/RU PyQt6/PySide6 frontend backed 100% by `sap` and `machine.db` (falls back to `sap tui` when Qt6 is absent).
- `bin/steam-net-boost`: minimal auditable privileged QoS helper preserving static root CAKE and HTB + leaf CAKE hierarchies.
- `share/rules.json` + `schemas/rules.schema.json`: declarative single source of truth for GPU PCI IDs, anti-cheat AppIDs, retired/debug-only/managed Proton variables, vkBasalt presets, and per-AppID guards.

---

## Machine Knowledge Database (`machine.db`)

Stored at `${XDG_STATE_HOME:-$HOME/.local/state}/steam-auto-profiler/machine.db` (WAL mode, `busy_ms: 5000`, `SCHEMA_VERSION = 1`).

| Table | Primary Key | Contents |
| --- | --- | --- |
| `meta` | `key` | Schema version, subsystem fingerprints (`fp_pacman`, `fp_driver`, `fp_proton`, `fp_games`, `fp_audio`), sync timestamps |
| `packages` | `name` | Installed versions and build timestamps of gaming/system packages (read directly from `/var/lib/pacman/local/*/desc`) |
| `driver_caps` | `(kind, token)` | Live ELF-extracted `RADV_EXPERIMENTAL`, `RADV_PERFTEST`, `RADV_DEBUG` tokens (64-bit & 32-bit flags), driconf flags, and `vulkaninfo` device extensions |
| `proton_builds` | `slot_name` | Installed Proton/SLR/Native/Nightly/LLVM/GE builds, version, toolchain, SLR status, and verified `PROTON_*` env switches |
| `hardware` | `(category, item_key)` | CPU/EPP, `sched_ext`, GPUs/VRAM/PCI pin, active display (mode, Hz, HDR, VRR), PipeWire audio graph & parent sink, USB/HID peripherals, VR runtimes, NVMe schedulers |
| `games` | `appid` | Steam + Non-Steam (`shortcuts.vdf`) library, runtime target, 5-tier class, anti-cheat, VR, upscaler/DLSS/XeSS/Reflex/FG flags, engine (UE/Godot), `CompatToolMapping` override |
| `launch_telemetry` | `id` (auto) | Launch timing (`resolve_us`), duration (`elapsed_secs`), exit code, crash flag/reason, active recovery stage |
| `recovery_states` | `appid` | Current stage (`0..3`), mode, consecutive crashes, last crash reason, recorded Proton/Mesa versions, epoch for auto-expiry |
| `changelog` | `id` (auto) | Structured diff entries recorded automatically whenever packages, driver capabilities, Proton builds, hardware, or games change |

### Refresh Triggers
1. **Background (`systemd --user`):** `sap-db-sync.path` watches `/var/lib/pacman/local`, `~/.config/pipewire`, and Steam `compatibilitytools.d`; `sap-db-sync.timer` provides a lightweight periodic refresh.
2. **Incremental Fingerprinting:** `sap db sync` compares `fp_pacman`, `fp_driver`, `fp_proton`, `fp_games`, and `fp_audio` and skips unchanged subsystems in parallel (`scope`/`fork`).
3. **Zero-PoolTasks Warm Read Path & Live Sink Switching:** Warm `sap run` executes via `sap_db.load_warm_bundle_ro` (a single read-only `bsqlite.Database.open` handle with zero WAL recovery, zero `stmt_cache_new`, and zero `std.tasks.PoolTasks` initialization). It reads `~/.local/state/wireplumber/default-nodes` directly and resolves cached sinks from `machine.db`'s `known_audio_sinks` in memory with zero `pw-dump` subprocess spawns unless a brand-new sink appears. `SAP_NO_CACHE=1` refreshes only volatile session facts (`probe_display`, `probe_pipewire`, `discord_ipc`, `sched_ext`), while `SAP_FORCE_DB_REBUILD=1` / `sap db sync --force` triggers a full rebuild.

---

## Security & Fail-Open Design

- **Host-Tool Security Boundary:** Blood's pre-alpha `pkg/tls` and `std.crypto` are never imported or used for HTTPS downloads, GitHub API queries, or checksum verification. `steam-auto-proton-update` invokes host `curl`, `gh`, and `sha512sum` via typed `std.sys.Process` effects.
- **Formatted Error Boundary & Fail-Open Launch:** `sap.main` catches all `std.sys.IoError` errors and formats clear messages instead of emitting bare error type names. `cmd_run` degrades gracefully to in-memory `minimal_fallback_facts` if SQLite, PipeWire, or `kscreen-doctor` fails so a profiling error never blocks game execution.
- **Explicit Fail-Open Lint Policy (`blood/blood-lint.json`):** `silent_catch`, `empty_catch_swallow`, and `silent_try_discard` are explicitly allowed because optional OS, sysfs, JSON (`pw-dump`, `kscreen-doctor`, `vulkaninfo`), and SQLite probes intentionally fall back to safe defaults without aborting game launches. All other Blood checks, lint warnings, and `pkg/verify` formal proofs remain strictly enforced in `./scripts/check.sh`.
- **VDF Safety:** `steam-auto-sync` refuses all writes while Steam is running and reads `shortcuts.vdf` strictly read-only. Span edits modify only `LaunchOptions` values byte-for-byte.
- **Zero Hardcoded PII or Machine Constants:** All host paths use `$HOME` / `$XDG_*` / `Path.home()`, and all hardware/sink names are discovered dynamically into `machine.db`.

---

## Formal Verification & Property Testing

- **Effect Isolation:** All core domain modules in `sap_core` declare pure signatures (`caps: []`). All filesystem, env, clock, SQLite, and subprocess calls sit behind Blood effects (`needs {}` / `fails {}` + `provide`) so tests run deterministically in memory (`std.sys.MemFs`, `sql.sqlite.Memory`, `std.sys.Clock.Fixed`).
- **Refinement Types (`where`):** Enforce bounded invariants for `RefreshHz`, `VrrCapFps`, `RecoveryStage`, `Vkd3dOffsetUs`, and `AppIdNum`.
- **`pkg/verify` Model Checking (`blood/sap_core/verify_tests.blood`):**
  - `PolicySafetyModel` (`sp.explore`) proves anti-cheat titles never receive unsafe tweaks/DLL overrides, mutually exclusive stacks (FG vs `PROTON_VKD3D_LOWLATENCY`, RDNA 4 `LOW_LATENCY_LAYER=0`, native vs Proton env isolation) never co-occur, and headphones-only spatial audio never activates on speakers.
  - `verify.breaks` mutation gate confirms a planted anti-cheat OptiScaler regression is caught.
  - `RecoveryModel` proves 3-stage crash recovery always converges cleanly without infinite loops.
- **`std.Tape` Property Tests (`blood/sap_core/core_tests.blood`):** Cover `.env` injection rejection, non-clobbering `DXVK_CONFIG` merging, VDF span preservation, and PII redaction.
- **Performance Budgets:** `@budget(max_steps: 500000)` guards hot policy paths, paired with `blood profile` checks.

---

## Policy Engine & Guardrails

1. **Precedence Order:** Inline caller env > per-game `.env` profile > global `$XDG_CONFIG_HOME/environment.d/*.conf` > `share/rules.json` (+ optional `rules.local.json`) > auto-discovered `machine.db` Bleeding-Edge Auto defaults.
2. **Low-Latency-First & Mutual Exclusions:** Frame generation (`MLFG`, `AFMF`) defaults to `0` so `PROTON_DXVK_LOWLATENCY=1` and `PROTON_VKD3D_LOWLATENCY=1` stay active. Explicit `MLFG=1` disables Anti-Lag, AFMF, VKD3D low-latency, and VRR caps; explicit `AFMF=1` disables MLFG and VKD3D low-latency and halves VRR caps.
3. **Late-December 2026 Upstream Guards:**
   - `LOW_LATENCY_LAYER=0` on RDNA 4 (`Korthos-Software/low_latency_layer#39`).
   - Strip `wmma_rdna3_workaround` from `DXIL_SPIRV_CONFIG` when `PROTON_FSR4_MODEL` is set (`CachyOS/proton-cachyos#364`).
   - Version-gated XWayland guard for `2073850` (THE FINALS) on affected Proton-CachyOS builds (`CachyOS/proton-cachyos#369`).
   - Automatic purge of deprecated and debug-only variables defined in `share/rules.json` (`retired_proton_vars` and `debug_only_proton_vars`).
   - `VK_EXT_descriptor_heap` is enabled natively by VKD3D-Proton 3.2+ (`no_descriptor_heap` disables it on SafeDX12 / Stage-2 recovery).
4. **3-Stage Self-Healing Recovery:** Stage 1 (`SAFE_LAYERS` + shader cache purge; skipped if no Stage-1 flags were active) -> Stage 2 (`CONSERVATIVE_XWAYLAND`) -> Stage 3 (`SAFE_BASELINE`). Auto-expires upon Mesa/Proton version upgrade in `machine.db` or after 30 days.
5. **VR & Native Linux Isolation:** Native Linux titles receive zero `PROTON_*`/`WINE_*`/`DXVK_*`/`VKD3D_*`/`WAYLANDDRV_*` leaks; VR titles run via `vr-run` with flatscreen HDR/VRR/low-latency flags scrubbed and `DISABLE_AFMF=1`.
