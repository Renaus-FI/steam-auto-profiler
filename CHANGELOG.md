# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [4.5.0] - 2026-12-30

### Changed
- **Blood `v0.0.28` (`c3b7430d145ebedb7248e0b92a86780d14c8c211`, store vintage `#b6a0044a`) Toolchain Upgrade & Lockfile:** Upgraded `blood/workspace.blood`, `.github/workflows/ci.yml`, and `.github/workflows/release.yml` to pinned Blood `v0.0.28` (SHA-256 `6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b`), refreshed all 19 locked dependencies (`635fdfc3b31d` → `c3b7430d145e`), verified `blood rewrite --to 0.0.28 --from 0.0.27` reports `0 files would change`, confirmed offline `BLOOD_OFFLINE=1 blood --frozen check` passes, and confirmed **zero** `crypto.awslc` / `tls.awslc` / `openssl` / `otel` / `mcp` / `audio` deps and **zero** `Ffi.archives` downloads into `v1/pkgs/native/`. `blood --json check` and `blood lint` report 0 errors and 0 warnings across all 7 packages.
- **Refreshed Synthetic Screenshot & Documentation Sync:** Re-rendered zero-PII EN screenshot `docs/assets/sap-gui.png` (`SAP v4.5.0`, `blood 0.0.28`), verified both EN and RU headless Vulkan renders cleanly, bumped all 7 package manifests, `sap_core/version.blood`, CLI E2E assertions, `install.sh`, `scripts/check.sh`, completions headers, all 10 man pages, EN/RU user guides, `docs/ARCHITECTURE.md`, `.github/copilot-instructions.md`, and `AGENTS.md`.
- **Automatic Smooth Discrete Wheel Scrolling (`#12326`):** Verified directly in fetched `pkg/ui` `v0.0.28` that `wayland_linux.c` / `x11_linux.c` tag discrete scroll events with `UI_WHEEL_NOTCH` and `step.blood` eases them via `Ephemera.scroll_wheel_notch` (`motion.WheelCurve.Chromium`) automatically across all 5 `v.scroll(...)` boxes in `sap_gui/view.blood`.

### Added
- **Blood `v0.0.28` Silent-Behavior Audit Regression Tests (107 → 110 tests):**
  - `sap_gui/gui_tests.blood`: verified discrete wheel scroll easing (`ui.Input.Wheel { notch: true }`, `page: true`, `Input.Tick` advancement via `scroll_of`) (`#12326`) and Unicode punctuation word separation (`ui.edit_class`, `ui.edit_is_word`, `ui.edit_step`, `ui.edit_run` on ASCII `:`, `.`, and Cyrillic/UTF-8 em-dash `—`) (`#12455`).
  - `sap_tui/app_tests.blood`: verified settled `tui.Runtime` redraws emit `0` bytes and tab/diff clears leave zero stale cells across all 4 tabs and changelog view (`#12310`).
  - `sap_db/store_tests.blood`: verified `bsqlite` v0.0.28 FTS5 tombstone delete + reinsert + `MATCH` stability (`#12474`) and confirmed `json_group_array` remains unsupported (`sql.Error.Usage`).
  - Confirmed `verify:` formal models (7 models, 26 `verify.breaks`) pass 11/11 across two consecutive runs under the `#12483` seeded VM fiber scheduler, and confirmed zero `std.cli.report` (`#12488`) usage.

### Benchmarks (BEFORE `v0.0.27` @ `233b3a1` vs AFTER `v4.5.0` / `v0.0.28`)
- Cold `blood check` (fresh temp `--db`): **4708.71 ms → 4255.53 ms** (−9.6%).
- Warm incremental `blood check`: **49.15 ms → 38.71 ms** (−21.2%).
- Steady-state `blood test` wall time: **10011.05 ms** (107 picked, 68 exec, 39 cached) → **9460.83 ms** (110 picked, 71 exec, 39 cached, −5.5% with +3 tests; cold-after-bump `executed=107 cached=3`: `14022.94 ms`).
- Warm launch (`make bench`, 5 runs): **1.06 ms → 1.08 ms** median (min **1.04 ms**, `< 1.5 ms` target).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **18.43 ms → 18.28 ms** median (min **17.88 ms**, −0.8%).
- `blood profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500`:
  - Wall: **0.68 ms → 0.71 ms** | RSS: **5.6 MiB → 5.5 MiB**
  - PMU: insns **4.14M → 4.14M**, cycles **1.83M → 1.82M**, IPC **2.26 → 2.27**, fe **34.0% → 33.6%**, br-miss **17.6K → 17.8K**, l1d **16.1K → 15.9K**, dtlb **527 → 517**
  - Allocations: allocs **343 → 343**, bytes **103.8 KiB → 103.8 KiB**, **buf-copies 0 → 0**
- `sap db sync --force`: internal **660 ms → 662 ms**, wall **688.75 ms → 690.79 ms**.
- Stripped binary sizes: `build/sap` **9,166,472 B → 9,189,896 B** (`libc.so.6` + `libm.so.6` only); `build/sap-net-boost` **706,112 B → 706,112 B** (`libc.so.6` only, identical SHA-256); `build/sap-gui` **9,627,664 B → 9,667,744 B**.
- Formal verification & tests: **7 `pkg/verify` models, 26 `verify.breaks` mutation gates, 110/110 tests passing, 0 Python files, 0 runtime Bash scripts in `bin/`**.

## [4.4.0] - 2026-12-30

### Changed
- **Blood `v0.0.27` (`635fdfc3b31d20361847ba01d5da6d3fd8193937`, store vintage `#b6a0044a`) Toolchain Upgrade & Lockfile:** Upgraded `blood/workspace.blood`, `.github/workflows/ci.yml`, and `.github/workflows/release.yml` to pinned Blood `v0.0.27` (SHA-256 `cf8ed8424b7a6bf28425c3464ba9f4d4c005bd0a3c424a14df612ece0e28878a`), refreshed all 19 locked dependencies (`5e39bf1df33b` → `635fdfc3b31d`, adding `.Random` to `bsqlite` and `sql.sqlite`), added direct `ui.doc` edge to `sap_gui`, propagated `std.sys.Random` across all non-entry `sql.sqlite.Open` callers and `std.sys.Random.Fixed` across DB/TUI tests, and resolved the stricter `v0.0.27` owned mutated local rule in `sap/repo_parity_tests.blood`. `blood lint` reports 0 errors and 0 `unwired_export` warnings (#11570).
- **Idiomatic Blood `v0.0.27` Modernization:**
  - `sap_db/store_tests.blood`: added zero-disk-I/O `sql.sqlite.Sqlite.export_bytes()` + `sql.sqlite.OpenBytes(...)` snapshot round-trip test (#11390).
  - `sap/repo_parity_tests.blood`: adopted `std.path.anchor_in(.Posix, doc_dir, target)` for markdown link resolution (#11790).
  - `sap_gui/main.blood`: added `image.resample_region(..., 440, 206, .Lanczos)` downsampling for oversized Steam header banners (#11166).
  - `sap_gui/view.blood`: migrated legacy pipe closures to brace closures and enforced grapheme-safe input bounds using `ui.doc.LengthLimit` (`96` for search, `16` for AppID) (#11194).
  - `sap_gui/gui_tests.blood`: added coverage for `image.crop`, `image.resample_region`, and Cyrillic/UTF-8 `ui.doc.LengthLimit` clamping.
- **Tightened Verification Gate (`scripts/check.sh`):** Enforced strict `libc.so.6`-only linkage for `build/sap-net-boost` (removing the `libm.so.` allowance) and added `groff -ww -man -Tutf8 docs/man/*.1` checks inside stage `[7/8]`.
- **Refreshed Synthetic Screenshot:** Re-rendered zero-PII EN screenshot `docs/assets/sap-gui.png` (`SAP v4.4.0`, `blood 0.0.27`) and verified both EN/RU headless Vulkan renders show zero `#12182` layout/inset regressions.

### Added
- **Blood `v0.0.27` Silent-Behavior Audit Regression Tests (103 → 107 tests):**
  - `sap_tui/app_tests.blood`: verified legacy LF (`0x0A`) decodes as `('j', MOD_CTRL)` (#12037) without triggering `NextItem` or accepting/mutating search, while CR (`0x0D`) decodes as `KEY_ENTER`.
  - `sap_db/store_tests.blood`: verified `bsqlite` JSON row decoding (`json_object`, `json_array`, `json_extract`) and seeded SQL `random()` under `std.sys.Random.Fixed` (#11005; noted `json_group_array` returns `Error.Usage` in `bsqlite` `v0.0.27`).

### Fixed
- **`vr-run` Session Tracking, `comp_ipc` Readiness & OpenXR/NTSync/PipeWire Environment (`ec40e63`):** Added `vr-run.sessions` PID registration/unregistration (preserving WayVR during headset sleep and unregistering before `vr-mode off`), non-weakening `comp_ipc` readiness wait loop, host `LD_LIBRARY_PATH` preservation, `last-vr.log` / `last-<appid>.log` exit summaries, and `PROTON_USE_NTSYNC=1` / `PROTON_USE_PIPEWIRE=1` / `PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1` exports.

### Benchmarks (BEFORE `v0.0.26` @ `ec40e63` vs AFTER `v4.4.0` / `v0.0.27`)
- Cold `blood check` (fresh temp `--db`): **4577.35 ms → 4543.07 ms** (−0.7%).
- Warm launch (`make bench`, 5 runs): **1.06 ms → 1.06 ms** median (min **1.02 ms**, `< 1.5 ms` target).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **17.95 ms → 18.81 ms** median (min **18.10 ms**).
- `blood profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500`:
  - Wall: **0.73 ms → 0.68 ms** (−6.8%) | RSS: **5.9 MiB → 5.5 MiB**
  - PMU: insns **4.12M → 4.11M**, cycles **1.84M → 1.83M**, IPC **2.24 → 2.24**, br-miss **17.8K → 17.6K**, l1d **16.0K → 15.4K**, dtlb **509 → 509**
  - Allocations: allocs **325 → 325**, bytes **102.6 KiB → 102.6 KiB**, **buf-copies 0 → 0**
- `sap db sync --force`: internal **755 ms → 657 ms** (−13.0%), wall **788.09 ms → 686.00 ms** (−13.0%).
- Stripped binary sizes: `build/sap` **9,195,080 B → 9,166,472 B** (`libc.so.6` + `libm.so.6` only); `build/sap-net-boost` **733,536 B → 706,112 B** (−3.7%, `libc.so.6` only); `build/sap-gui` **9,493,856 B → 9,627,664 B**.
- Formal verification & tests: **7 `pkg/verify` models, 26 `verify.breaks` mutation gates, 107/107 tests passing, 0 Python files, 0 runtime Bash scripts in `bin/`**.

## [4.3.0] - 2026-12-29

### Added
- **Standalone Native Pure Blood `sap-net-boost` (`blood/sap_net_helper/`):** Replaced the final 25.7 KB runtime Bash script in `bin/steam-net-boost` with a dedicated minimal Pure Blood binary (`728,928 B` stripped, links **`libc.so.6` only**; zero SQLite/GUI/TUI deps, zero shell interpolation via direct `execve` argv arrays to `tc`/`nft`/`ip`/`ethtool`/`sysctl`, strict interface/cgroup/PID/rate allowlists, atomic `flock`, refcounted multi-session tracking, RFC1918 LAN/WiVRn bypass set, rollback guard, and `sap-net-shaper.service` + legacy `wan-cake-shaper.service` detection). `bin/steam-net-boost` is now a thin POSIX launcher shim. Added `pkg/verify` Model 5 (`NetHelperPrivilegeModel`, 4 `verify.breaks` gates).
- **Per-Game `sched_ext` (`scx_loader`) Policy & Non-Interactive D-Bus Control:** Added `SCHED_MODE` (`auto|gaming|lowlatency|powersave|off`) across `rules.schema.json`, `env_parser`, `policy_resolve`, `policy_conflicts`, `policy_explain`, `sap doctor`, `sap-gui` (`Sched:` button + `scx_loader` row), and `sap tui` (`[c]Sched:`, `[SCHED:...]`, `scx_ldr`). Implemented non-interactive `org.scx.Loader` probing (`dbus-send` + `pkcheck` without `-u`), refcounted concurrent session coordinator (`scx_guard.blood` + `scx_session.blood` using `busctl --allow-interactive-authorization=no --timeout=2`, fail-open), and `pkg/verify` Model 6 (`ScxSessionModel`, 3 `verify.breaks` gates).
- **Closed-Loop Benchmark Stack Tagging & Regression Detector (`sap bench regress [APPID] [--json]`):** Added idempotent additive v4.3.0 columns on `bench_runs` (`proton_build`, `scx_mode`, `net_profile`, `sap_flags_hash` via FNV-1a `@overflow(wrap)`, `stutter_spikes`) and `recovery_states` (`channel_fallback`, `recorded_channel`), bumped `WARM_CACHE_VERSION = 3`, and added `detect_bench_regressions` using Welch's t-test significance (`p < 0.05` and `avg < -3%` or `1% low < -5%`), surfaced in `sap doctor` and `sap stats`.
- **Native Vulkan `sap-gui` & `sap tui` Upgrades + Refreshed Screenshot:** Added smooth **A/B benchmark overlay curve mode** (toggleable with bars, vertex markers, Welch badge, stack-diff badge), **4-column live CAKE per-tin health strip** (`Bulk`, `Best Effort`, `Video`, `Voice` with `av_delay`, `pk_delay`, `pkts`, `drops`, `marks`), `scx_loader` Dashboard row, and `Sched:` selectors (EN + RU). Re-rendered synthetic zero-PII `docs/assets/sap-gui.png` for `v4.3.0`.
- **Read-Only Environment Auditor (`sap audit [--json]`) & RDNA 4 Readiness:** Checks stale `CompatToolMapping` entries, conflicting global `environment.d/*.conf` gaming vars, orphaned `recovery-*.state*` files and dead-PID session locks, unwrapped Steam / Non-Steam / umu shortcuts, and live `AMD_USERQ` (**strictly opt-in only**, never auto-forced) + `VK_EXT_descriptor_heap` readiness. Surfaced concisely in `sap doctor`.
- **Proton Channel Management & Safe Recovery Step-Down (`sap proton list|channel|update|audit`):** Tracks `stable-slr | llvm-slr | nightly` channels in `proton-updater.conf` and `machine.db`, automatically steps crashing experimental channels down to `stable-slr` (`SAP_PROTON_CHANNEL_FALLBACK=stable-slr`), auto-expires the fallback when the experimental build updates, and proves convergence with `pkg/verify` Model 7 (`ProtonChannelRecoveryModel`, 2 `verify.breaks` gates).

### Benchmarks (BEFORE `v4.2.0` @ `55cdda4` vs AFTER `v4.3.0`)
- Warm launch (`make bench`, 5 runs): **1.09 ms → 1.07 ms** median (min **1.03 ms**).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **13.64 ms → 19.07 ms** median (includes read-only `scx_loader` probe).
- `blood profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500`:
  - Wall: **0.69 ms → 0.74 ms** | RSS: **5.8 MiB → 5.8 MiB**
  - PMU: insns **4.06M → 4.13M**, cycles **1.86M → 1.93M**, IPC **2.18 → 2.15**, br-miss **18.3K → 18.6K**, l1d **15.4K → 15.7K**, dtlb **565 → 603**
  - Allocations: allocs **317 → 319**, bytes **98.8 KiB → 99.9 KiB**, **buf-copies 0 → 0**
- `sap db sync --force`: **693 ms → 662 ms** (−4.5%).
- Stripped binary sizes: `build/sap` **8,925,864 B → 9,163,144 B** (`libc.so.6` + `libm.so.6` only); `build/sap-net-boost` **728,928 B** (`libc.so.6` only); `build/sap-gui` **9,395,424 B → 9,492,128 B**.
- Formal verification & tests: **7 `pkg/verify` models, 26 `verify.breaks` mutation gates, 99/99 tests passing, 0 Python files, 0 runtime Bash scripts in `bin/`**.

## [4.2.0] - 2026-12-29

### Added
- **SAP Net Engine (`sap net probe|status|apply|calibrate|explain`):** Auto-detects bufferbloat, link type, and NIC parameters, calibrates HTB + `sch_cake` diffserv4 (with optional IFB ingress and 1 Gbps LAN bypass for WiVRn VR streaming), enforces cgroupv2 nftables DSCP QoS (`AF41` Video tin for co-op, `EF` Voice tin guarded against low-UL starvation, `CS1` Bulk), persists history in 3 new `machine.db` v2 tables (`net_probes`, `net_profiles`, `net_shaper_state`, bringing the schema to **22 tables**), and verifies invariants via `pkg/verify` Model 4 (`NetPolicyModel`) + 6 `verify.breaks` mutation gates (**4 models, 17 `verify.breaks` total**).
- **Blood `0.0.26` Regression Tests (87 → 91 tests):** Added targeted regression coverage for explicit `#7118` field/constant matching, malformed/fused-tail JSON fail-open handling, `std.NonEmptyVec` / `std.Option.cloned` / `std.bytes.Bytes.with_vec`, `WARM_CACHE_VERSION` sidecar invalidation, uninitialized SQLite missing-schema fail-open behavior, fallible `pkg/image` decoding, non-finite `NaN`/`Inf` GPU canvas stroke sanitization, and `terminal.caps_from_env()` under explicit `std.sys.Env` capability.

### Changed
- **Blood `0.0.26` (`5e39bf1df33b`, store vintage `#33f2e756`) Toolchain Upgrade & Lockfile:** Upgraded `blood/workspace.blood`, `.github/workflows/ci.yml`, and `.github/workflows/release.yml` to pinned Blood `v0.0.26` (SHA-256 `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`), refreshed all 19 locked packages (`427981f4d5a5` → `5e39bf1df33b`), declared direct `#8925` package edges (`terminal` in `sap`, `sql`/`sql.sqlite` in `sap_probe`, `sql`/`sql.sqlite`/`terminal`/`ui.tokens` in `sap_tui`), and removed the redundant `Grant { via: ["tui", "terminal"] }` from `blood/workspace.blood`.
- **Idiomatic Blood `0.0.26` Modernization & Hot-Path Optimization:**
  - `sap_core/rules.blood` + `sap_probe/sync_engine.blood`: mutated `RulesRegistry` in-place inside `merge_rules_json`, eliminating the 23.6 KiB / 28-allocation `reg.clone()`.
  - `sap_core/policy_explain.blood` & `sap_db/store.blood`: pre-sized JSON output buffer to `8192` bytes and replaced `b.to_str()` with zero-copy `std.bytes.Bytes.into_str(move b)`.
  - `sap_core/types.blood` & `sap_core/env_parser.blood`: switched ASCII case helpers to `Bytes.into_str`, guarded CRLF `.replace(...)` behind `text.contains("\r")`, removed the extra `text.clone()` in the LF path, and adopted `std.Option.cloned(m.known_audio_sinks.get_view(i))`.
  - `sap_core/bench.blood`: adopted `std.f64.is_finite`, `std.f64.is_nan`, hardware `std.u32.trailing_zeros`, slice-borrowed `summarize_frametimes(frametimes_ms: [f64])` (eliminating 6 caller `.clone()`s), and `std.NonEmptyVec.from_vec` + `.first()`/`.last()`.
  - `sap_probe/elf_radv.blood` & `sap_probe/runtime_probe.blood`: adopted `std.bytes.Bytes.with_vec` for C-string needle construction and added `@derive(Copy)` to `Vkd3dDllCaps`.
  - `sap_gui/view.blood`: adopted `std.NonEmptyVec.one("")` in `cycle_lact_value` and added `finite_pos_f64` sanitization guards for `v.canvas` under `v0.0.26` `in_clip` non-finite stroke culling.
  - `sap_db/store.blood`: added `WARM_CACHE_VERSION: u64 = 2` and `cache_ver` to `WarmCacheRecord` so any pre-`0.0.26` `.warm-cache/*.json` invalidates cleanly on first launch.
  - Eliminated 22 `blood lint[needless_clone]` sites across `sap_core`, `sap_gui`, and `sap` and removed dead `let pick` in `verify_tests.blood`.

### Benchmarks (BEFORE Blood `0.0.25` @ `1dc252b` vs AFTER v4.2.0 / Blood `0.0.26`)
- Warm launch (`make bench`, 5 runs): **1.11 ms → 1.07 ms** median (min **1.02 ms**).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **13.83 ms → 13.53 ms** median (min **13.43 ms**).
- `blood profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500`:
  - Wall: **0.78 ms → 0.76 ms** | RSS: **5.6 MiB → 5.7 MiB**
  - PMU: insns **4.14M → 4.07M**, cycles **2.18M → 1.98M** (−9.2%), IPC **1.90 → 2.06** (+8.4%), br-miss **19.9K → 19.2K**, l1d **17.4K → 15.7K**, dtlb **544 → 533**
  - Allocations: allocs **374 → 317** (−15.2%), bytes **140.9 KiB → 98.8 KiB** (−29.9%), buf-copies **30 → 0**
- `sap db sync --force`: wall **1251.42 ms → 723.97 ms** (**1.73× faster**, internal `1222 ms → 696 ms`).
- Cold `blood check` (fresh temp `--db`): **4.319 s → 4.424 s** (19 locked deps).
- Stripped binary sizes: `build/sap` **8,852,136 B → 8,925,864 B** (`libc.so.6` + `libm.so.6` only); `build/sap-gui` **9,202,848 B → 9,395,424 B**.

## [4.1.3] - 2026-12-28

### Fixed
- **Cross-Game 56 FPS Display-Poisoning Bug (`sync_machine_db` + `probe_display`):** Changed `DisplayInfo.hz` default from fake `60` to `0` (`unknown`). When `kscreen-doctor -o` / `wlr-randr` fails during headless execution (such as a legacy root pacman hook, SSH/TTY session, or DPMS screen-off), `sync_machine_db()` now preserves the last valid display (and PipeWire audio) snapshot from `machine.db` — or falls back read-only to `${XDG_CONFIG_HOME}/kwinoutputconfig.json` (`parse_kwin_output_config`, supporting both direct `refreshRate` mHz and CVT timings while skipping `Virtual-` outputs) — instead of overwriting `240 Hz` HDR/VRR state with `0x0@60Hz` (which with `VRR_MINUS_MARGIN=1` computed `(60 * 94) / 100 = 56` and injected `DXVK_FRAME_RATE=56` / `VKD3D_FRAME_RATE=56` into every game while dropping `DXVK_HDR=1`).
- **Unprobed-Display Automatic VRR Guard:** `resolve_launch_plan()` now refuses to apply an automatic VRR frame rate cap when display metadata is unprobed (`0x0` at `0 Hz` or default `60 Hz`), setting `vrr_cap=0` (`guard:unprobed-display`) and emitting a diagnostic guard note.
- **Demoted `PROTON_DXVK_LOWLATENCY`, `DXVK_FRAME_PACE=low-latency-vrr`, & `PROTON_VKD3D_LOWLATENCY` to Explicit Opt-In:** Disabled automatic low-latency fork injection across ALL default launches (both anti-cheat and non-AC Reflex/FG titles), preventing the `dxvk-low-latency` fork from overwriting `dxgi.dll` in DX12 prefixes and preventing `vkd3d-low-latency` FramePacer stalls alongside HDR and native frame generation under `winewayland.drv` + KWin 6.8.4 (especially when `wp_commit_timing_manager_v1` is absent or EDID prefers `59.97 Hz`). Explicit opt-in (`USE_DXVK_LOWLATENCY=1` / `USE_VKD3D_LOWLATENCY=1`) remains supported; `DXVK_FRAME_PACE=low-latency-vrr` stays pinned to the explicit `VRR_CAP` and is withheld if the display is unprobed or `vrr_cap == 0`.
- **Clear `MLFG` Toggle Labeling in `sap-gui` & `sap tui`:** Displays `OFF (AC)` (disabled button in `sap-gui`) on anti-cheat titles and `OFF (opt-in)` on non-AC titles instead of ambiguous `AUTO`.
- **Clean `VRR_CAP=0` / `VRR_CAP=off` & Anti-Cheat `VKD3D_CONFIG` Hardening:** `env_parser.blood` now accepts `VRR_CAP=off|none|disabled|false` as `0`, and `vrr_cap == 0` strictly omits and unsets `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, and `DXVK_FRAME_PACE`. Stopped emitting speculative `VKD3D_CONFIG=dxr12` by default on competitive anti-cheat titles.

### Added
- **Clean Wayland-Only Minimal Mode (`SAP_MINIMAL=1` / `MINIMAL_MODE=1`):** Emits only the proven-safe Wayland-only + optional `DXVK_HDR=1` core (NTSync, discrete GPU pin, local shader cache, PipeWire, and VR/anti-cheat isolation) with zero frame pacers, zero external FPS limiters, zero `VKD3D_CONFIG`, and zero `RADV_EXPERIMENTAL` overrides. Synced across CLI, `sap tui` (`[n]`), and `sap-gui` (`Minimal: OFF/ON`, `DXVK LL: OFF (opt-in)`).
- **Perf / Wayland Refresh Audit in `sap doctor`:** Added strictly read-only diagnostics checking (1) active display Hz vs EDID preferred mode (`!` token in `kscreen-doctor -o`), (2) legacy headless `/etc/pacman.d/hooks/96-sap-db-sync.hook`, (3) KWin `VRR` / `AllowTearing` / `wp_commit_timing_manager_v1` status, (4) hidden `fps_limit` / `vsync` / `DXVK_FRAME_PACE` / low-latency leaks in `environment.d/*.conf` and `MangoHud.conf`, (5) GPU DPM / `powerprofilesctl` power state, and (6) active Proton build currency note.
- **One-Command A/B Bisector (`sap bench bisect` & `sap bench arm --preset`):** Added built-in presets `minimal-vs-full` (alias `wayland-55fps`), `hdr-on-vs-off`, `wayland-vs-xwayland`, and `pacers` to isolate any future frame-rate bottleneck in two Steam launches with MangoHud CSV capture and Welch's t-test.
- **Expanded Formal Verification (`pkg/verify` — 11 `verify.breaks` Gates):** Extended `PolicySafetyModel` with Invariants 11–13 (no silent default DXVK low-latency VRR pacer, clean `SAP_MINIMAL=1` isolation, and zero cap/pacer on `VRR_CAP=0` or unprobed `0x0@60Hz` displays) plus 3 new mutation gates (`planted_default_dxvk_lowlatency_vrr`, `planted_minimal_mode_leaks_pacer_or_cap`, `planted_unprobed_display_56fps_cap`).

## [4.1.2] - 2026-12-28

### Added
- **Wayland-Only Architecture & One-Shot Diagnostic Override:** Native Wayland (`PROTON_ENABLE_WAYLAND=1`) is now strictly the only automatic display mode for all non-VR Wayland-capable Proton builds across all crash-recovery stages (`0..=3`) and legacy `USE_XWAYLAND=1` profiles. XWayland is strictly limited to an explicit one-shot shell `PROTON_ENABLE_WAYLAND=0` override, tagged `xwayland <- env:PROTON_ENABLE_WAYLAND=0 [diagnostic-override]` with `wayland` stripped from every emitted variable (`PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `SDL_VIDEO_DRIVER`, `SDL_VIDEODRIVER`, `PROTON_ADD_CONFIG`, `STEAM_COMPAT_CONFIG`).
- **Decoupled Game HDR (`HDR_MODE=auto|on|off`):** Separated optional per-game HDR negotiation (`DXVK_HDR=1`) from monitor HDR switching (`AUTO_HDR_SWITCH=0|1`), enabled `DXVK_HDR=1` on anti-cheat titles when desktop HDR is active, added collapsed-headroom advisory notices, and kept legacy `PROTON_ENABLE_HDR=1` strictly limited to older Proton builds lacking `DXVK_HDR`.
- **Multi-Monitor `WAYLANDDRV_PRIMARY_MONITOR`:** Counts all enabled outputs in `kscreen-doctor -o` / `wlr-randr`, selects `priority 1` output, and emits `WAYLANDDRV_PRIMARY_MONITOR` automatically on multi-monitor setups (or when explicitly pinned via shell/profile).
- **Profile Hygiene Audit & Safe Migration (`sap profiles migrate`):** Added strict `<digits>.env`-only profile filtering everywhere (ignoring `*.bak.*`, `*.tmp`, dotfiles, and subdirectories), integrated Profile Hygiene Audit into `sap doctor`, and introduced `sap profiles migrate [--dry-run] [--apply] [--json]` (default read-only; `--apply` writes timestamped `.bak.<epoch>` backups before removing deprecated `USE_XWAYLAND=*` and redundant `AUTO_HDR_SWITCH=0` keys).
- **Expanded Formal Verification & Mutation Gates:** Expanded `PolicySafetyModel` in `blood/sap_core/verify_tests.blood` with Wayland-only, diagnostic override stripping, HDR decoupling, shell precedence, and macro sanitization invariants, plus 4 new `verify.breaks` gates (`planted_recovery_xwayland_fallback`, `planted_auto_hdr_switch_blocks_dxvk_hdr`, `planted_profile_clobbers_shell_override`, `planted_macro_token_re_enables_disabled_flag`).

### Fixed
- **Shell Environment Override Clobbering:** Expanded `caller_keys` in `load_profile_overrides()` and `env_parser.blood` to cover `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `PROTON_VKD3D_LOWLATENCY`, `PROTON_DXVK_LOWLATENCY`, `PROTON_FSR4_UPGRADE`, `HDR_MODE`, `DXVK_HDR`, `DXVK_NO_HDR`, `USE_SAFE_BASELINE`, and all remaining overridable keys, while preventing unchanged systemd `environment.d` ambient copies from clobbering differing per-game profile overrides or fabricating shell provenance.
- **Auto-Wayland DX12 Pacing & Proton Macro Consistency:** Stopped emitting redundant `PROTON_ADD_CONFIG` / `STEAM_COMPAT_CONFIG` macro copies alongside explicit `PROTON_*` variables (and sanitized caller-supplied macro CSVs to strip tokens for disabled flags), unified `SDL_VIDEODRIVER=wayland` with `SDL_VIDEO_DRIVER=wayland`, gated `PROTON_VKD3D_LOWLATENCY` auto-enablement to non-AC Reflex-signaled titles with upstream default offset `100` (eliminating `vkd3d-low-latency` FramePacer stalls on non-Reflex DX12 titles), emitted explicit `PROTON_FSR4_UPGRADE=0` when disabled (preventing `proton-cachyos-slr` from re-enabling `fsr4`), made `PROTON_NATIVE_AGS` and `RADV_EXPERIMENTAL=video_decode` opt-in on anti-cheat titles, and gated `DXVK_FRAME_PACE=low-latency-vrr` on active `dxvk-low-latency`.
- **CLI ↔ `sap-gui` / `sap tui` VRR Cap Parity:** Refactored `sap-gui` and `sap tui` to load the exact same `sap_probe.load_profile_overrides()` context (`environment.d/*.conf` + `<appid>.env` + caller env) as `sap run --explain`, eliminating the `cap=225` vs `cap=240` divergence, removing XWayland toggles from GUI/TUI, and displaying `Wayland: NATIVE`, `HDR: AUTO/ON/OFF`, and `Mon HDR Switch: ON/OFF`.
- **PE/ELF Scanner `RAGE` False Positive:** Tightened `game_scanner.blood` RAGE signatures to word-bounded Rockstar namespaces (`rage::grc`, `rage::fiDevice`, etc.) plus Rockstar/title markers, excluded `BlizzardBrowser.exe` and other crash/redist helper executables (`CrashReport.exe`, `crs-handler.exe`, `bpreport.exe`, `EpicOnlineServicesInstaller.exe`, `QC_Eyes.exe`, `NDP461-*.exe`), and prioritized root game binaries above nested helpers.
- **Recovery Mode Rename (Backward-Compatible):** Renamed `RecoveryMode.ConservativeXWayland` to `ConservativeWayland` (`"CONSERVATIVE_WAYLAND"`) while continuing to parse legacy `"CONSERVATIVE_XWAYLAND"` rows from existing `machine.db` databases.

## [4.1.1] - 2026-12-27

### Fixed
- **GitHub Immutable Releases Support (`.github/workflows/release.yml`):** Updated the tag release workflow to follow the immutable-releases-native `draft -> upload -> publish` sequence (`gh release create --draft --verify-tag`, `gh release upload --clobber`, `gh release edit --draft=false`, or upload-and-publish when a draft already exists), ensuring prebuilt `sap-linux-x86_64`, `sap-gui-linux-x86_64`, `sap-v4.1.1-linux-x86_64.tar.gz`, and `SHA256SUMS` attach cleanly before the release locks immutable. Supersedes the asset-less immutable `v4.1.0` release.

## [4.1.0] - 2026-12-27

### Highlights
- **Blood `0.0.25` (`427981f`) Toolchain Upgrade & Modular Refactor:** Upgraded workspace and CI to pinned Blood `v0.0.25` (SHA-256 `0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84`), split `blood/sap/commands_aux.blood` into 6 cohesive `cmd_*.blood` modules and `blood/sap_core/policy.blood` into 3 `policy_*.blood` modules, and added a nanosecond `(mtime_ns, size)` fingerprinted read-through warm sidecar cache plus zero-copy `std.sys.Fs.mmap_ro_os` probes for ELF64/32 RADV and PE/ELF game scanning.
- **Bleeding-Edge Runtime Automation & Formal Proofs:**
  - Live VKD3D-Proton 3.2+ DLL capability probing (`descriptor_heap_robustness`, `dxr12`, `no_descriptor_heap`, `VK_EXT_present_timing`, `VK_KHR_unified_image_layouts`, `VK_KHR_opacity_micromap`) with clean `VKD3D_CONFIG` emission.
  - First-class `lsfg-vk 2.1.0+` orchestration (`USE_LSFG`, `LSFG_MULTIPLIER=2|3|4`, `LSFG_MODEL=auto|3.1|4.0`, `LSFG_HDR_MODE`) with anti-cheat blocking, VR scrubbing (`DISABLE_LSFGVK=1`), and mutual exclusion against `PROTON_VKD3D_LOWLATENCY` / `PROTON_MLFG_UPGRADE` / Anti-Lag.
  - Per-game `LACT_PROFILE` switching (and `"VR"` default in `sap vr`) with unconditional fail-open `defer` restore, formally verified by new `pkg/verify` Model 3 (`LactGuardModel`) and `verify.breaks` mutation gate (`planted_lact_leak_on_spawn_error`).
  - Detached post-exit automatic save backups via `ludusavi` (`AUTO_SAVE_BACKUP=1`, `save_backups` table, `sap _backup-save`, strictly fail-open).
  - Hot-updatable `rules.upstream.json` overlay (`sap rules update [--check] [--json]`) fetched via host `curl --proto =https` with `ETag` caching and strict schema validation before atomic write.
  - Verified `PROTON_FSR4_MODEL`, `PROTON_NATIVE_AGS`, `PROTON_OPTISCALER_CONFIG`, and `RADV_EXP_COMPUTE` controls.
- **Steam-Native A/B Benchmark Orchestrator & Exact Welch's t-Test:** Added `sap bench arm|status|cancel|run` (`bench_sessions` and `bench_run_stats` tables) supporting both real two-launch Steam DRM flows (`sap run %command%`) and direct CLI runs, anti-cheat refusal without `--allow-anticheat`, isolated MangoHud CSV capture, and exact two-sided Welch's t-test significance badges (`*** p<0.001`, `** p<0.01`, `* p<0.05`, `ns`).
- **Next-Gen Native Vulkan `sap-gui` (`pkg/ui` + `pkg/image`) & `sap tui` Sync:** Added GPU-drawn grouped A/B benchmark bar charts (`ui.canvas`), local Steam header JPEG decoding (`pkg/image` isolated to `sap_gui` only — `sap` still links `libc` + `libm` only), one-click Launch Game / Launch VR actions, armed A/B session cancel card, experimental runtime toggles (`FSR4M`, `LSFG`, `LSFGM`, `LSFGx`, `LACT`, `Backup`, contextual `OptiScaler`), interactive schema-validated `rules.local.json` editor, and matching `sap tui` badges & `[u]` rules update.
- **Automated Tag Release Workflow:** Added race-free `.github/workflows/release.yml` building, checking, stripping, packaging, checksumming, and uploading `sap-linux-x86_64`, `sap-gui-linux-x86_64`, `sap-v${VERSION}-linux-x86_64.tar.gz`, and `SHA256SUMS` on version tags.

### Benchmarks (v4.0.1 / Blood `0.0.24` vs v4.1.0 / Blood `0.0.25`)
- Cold `blood check`: **3924.0 ms → 3676.7 ms** (−6.3% pure Blood `0.0.25` speedup on identical v4.0.1 code; **4380 ms** for full v4.1.0 with `pkg/image` / 19 deps).
- Warm launch (`make bench`, 5 runs): **1.62 ms → 1.02 ms** median (min **0.98 ms**, **1.59× faster**).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **14.38 ms → 12.72 ms** median (min **12.42 ms**).
- `blood profile` (`sap.main --alloc --no-checksum -- run --dry-run --json 1091500`): **1.22 ms → 0.63 ms** (**1.94× faster**), RSS **11.6 MiB → 5.4 MiB**, insns **5.04M → 2.54M**, cycles **2.93M → 1.54M**, allocs **1.4K → 293**, bytes **1006.1 KiB → 105.8 KiB** (**9.5× less**), buf-copies **38 → 12**.
- `sap db sync`: `--force` **1096 ms** (internal `1065 ms`, includes VKD3D 3.2+ DLL probing & LACT list), warm **55 ms** (`27 ms`), `--online` ETag `304-cached` **923 ms** (`905 ms`).
- `ldd sap`: `libc.so.6` + `libm.so.6` only (`text 7.0 MiB`, `stripped 7.9 MiB`); `sap-gui` unstripped `8.96 MB` / stripped `8.6 MiB`.

## [4.0.1] - 2026-12-27

### Fixed
- **Critical Steam Launch Regression (`sap run` / `steam-auto-run` / `sap vr` / `vr-run`):** Fixed argument parsers in `blood/sap/commands_run.blood` that swallowed `--` separators after the first game command token (`steam-launch-wrapper -- reaper SteamLaunch AppId=<N> -- ...`). Valve's `steam-launch-wrapper` received `reaper` as `argv[1]` and aborted with `Unrecognised option .../reaper` (exit code `1` in `0s`), preventing all Steam games from launching and falsely escalating titles into crash-recovery stages 1–3.
- **POSIX Stop-at-First-Command Parsing:** Unified the three duplicated `cmd_run` parsers into a single `parse_run_args` helper (plus matching `parse_vr_args`) that treats `--` and SAP flags strictly as SAP options *before* the first game command token and forwards all subsequent arguments (`--`, `--verb=...`, `-vulkan`, `-h`, `--dry-run`) verbatim.
- **Child `stdin` Inheritance & Raw `EnvMap` Semantics:** Replaced `std.sys.Process.run_status` with `std.sys.run_raw_inherit` (`stdin: .Inherit`, `stdout: .Inherit`, `stderr: .Inherit`, `own_group: false`, `reset_sigpipe: true`) using `std.sys.Env.snapshot()` + `std.sys.EnvPatch`.
- **Fallback `AppId=` Extraction:** Added `extract_appid_from_cmd_args` to resolve numeric AppIDs from `SteamLaunch AppId=<N>` when `SteamAppId`/`STEAM_COMPAT_APP_ID`/`GAMEID` environment variables are absent.
- **Strict Fail-Open Wrapper/Env Fallback & Diagnostics:** Added `exec_game_fail_open` and `log_launch_error` (stderr + `~/.local/state/steam-auto-profiler/last-error.log`) so wrapper or computed-env spawn failures retry the raw game command directly and fall back to the unmodified host environment.

### Changed
- Wired runtime banners (`sap run --dry-run`, `sap vr --dry-run`, `sap doctor`, `sap stats`, `--explain`, `sap tui`, `sap-gui`) to `sap_core.VERSION` so version strings never drift (fixing the stale `v3.1` stats banner).

### Tests
- Added unit tests for `parse_run_args`, `parse_vr_args`, `extract_appid_from_cmd_args`, and VDF `--migrate-to-sap` span-edit round-tripping (`blood/sap/run_launch_tests.blood`).
- Added real-execution E2E regression tests (`blood/sap/cli_e2e_tests.blood`) covering fake `steam-launch-wrapper` + `reaper` + Proton-shaped `%command%` chains, trailing `-vulkan`/`-h`/`--`, inherited Steam & computed SAP env vars, `stdin` piping, exit-code propagation, `AppId=` fallback, `sap vr`/`vr-run`, and fail-open `game-performance` wrapper fallback.

## [4.0.0] - 2026-12-27

### Highlights
- **100% Pure Blood (Zero Python):** Eliminated every Python file from the repository (`find . -name '*.py'` = 0 files). Replaced PyQt6 `bin/steam-auto-ui` with a POSIX dispatch shim to `sap ui`, ported all 8 `tests/*.py` suites into pure Blood tests under `blood/sap/`, and removed all `python3` invocations from `scripts/check.sh`, `Makefile`, `install.sh`, and `.github/workflows/ci.yml`.
- **Archived Last Python-Hybrid Milestone:** Preserved `v3.1.0` permanently at branch `archive/v3.1-last-python` and annotated tag `v3.1-last-python`.
- **Dedicated Native Vulkan GPU GUI (`sap-gui`):** Added `blood/sap_gui/` built on Blood `pkg/ui` + `wgpu-native v29` (EN + RU, 4 views, `--check`, `--demo`, `--headless-test`, `--headless-render`). Strictly separated from core `sap`, which continues linking **ONLY `libc.so.6` and `libm.so.6`**.
- **SAP-First Branding & Steam Migration:** Canonical Launch Options are now `sap run %command%` and `sap vr %command%`. Added `sap sync --migrate-to-sap [--dry-run]`, `bin/sap`, `completions/{bash/sap,zsh/_sap,fish/sap.fish}`, and `docs/man/sap.1`, while preserving all 8 legacy `argv[0]` compatibility symlinks.
- **Expanded `machine.db` v2 (16 Tables, auto-migrated from v1):**
  - `external_anticheat` (`AreWeAntiCheatYet`), `umu_catalog` (`umu-database`), `protondb_ratings` (installed AppIDs only, 7-day TTL), and `save_coverage` (streaming SIMD `ludusavi-manifest` scan) synced strictly in `sap db sync --online` and daily `sap-db-online-sync.timer` via host `curl --proto =https` with `ETag` caching.
  - `game_intel` — bounded SIMD PE/ELF executable/DLL scanner detecting true engines, graphics APIs, DirectStorage, and upscalers with Chromium/CEF `.pak` non-UE protection.
  - `bench_runs` — persistent `sap bench --save` and `sap bench history [APPID] [--json]` stamped with live Kernel, Mesa, Proton (`gcc`/`llvm`), and `sched_ext` metadata.
  - `storage_prefixes` — strictly read-only `sap clean-prefixes --report [--json]` disk usage and orphan audit protecting Non-Steam IDs (`>= 2147483648`), `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, and `ignored_appids`.
- **Enhanced `sap doctor` Drift Sensors:** KDE HDR headroom sanity check (`SDR brightness` vs effective `Peak brightness`), read-only LACT `"VR"` power profile check, OpenAL Soft user config vs PipeWire sink form-factor check, and online catalog freshness reporting.
- **Formal Verification & Strict Rules Validation:** Expanded `PolicySafetyModel` with `EvalAwacyAnticheat` and a 3rd `verify.breaks` mutation gate (`planted_awacy_bypass`), plus Chromium/CEF non-UE safety, `ProfileToggleState` round-trip property test, and pure Blood `sap --validate-rules`.
- **CI Modernization:** Updated `.github/workflows/ci.yml` to install Linux Vulkan/Wayland/Fontconfig dev dependencies, cache `wgpu-native v29.0.1.1` in `/usr/local`, and run the entire zero-Python `./scripts/check.sh` suite.

### Benchmarks (v3.1.0 vs v4.0.0)
- Warm launch resolution (`sap run --dry-run --json 1091500`, 5 runs): **1.91 ms → 1.67 ms** median (min **1.55 ms**, 100% offline with 16-table `machine.db` v2 enrichment).
- `SAP_NO_CACHE=1` volatile refresh (5 runs): **13.73 ms → 13.65 ms** median (min **13.31 ms**).
- `blood profile` wall / RSS / allocs: **0.98 ms / 11.1 MiB / 934** → **1.27 ms / 11.4 MiB / 1.4K** (`1007.8 KiB`, `38` buf-copies, `5.06M` insns / `3.03M` cycles, IPC `1.67`).
- Online catalog sync (`sap db sync --online --json`): **10,496 ms** cold (`749 ms` local PE/ELF scan + `9,747 ms` online) → **212 ms** cached (`14 ms` local + `198 ms` `304-cached` / 7-day TTL, **49.5× faster**).
- `sap` dynamic libs: `libc.so.6` + `libm.so.6` only (`sap-gui` strictly separate).

## [3.1.0] - 2026-12-27

### Benchmarks (BEFORE v3.0.0 vs AFTER v3.1.0)
- Warm launch resolution (`steam-auto-run --dry-run --json 1091500`, 5 runs): **12.13 ms → 1.13 ms** median (min **1.05 ms**, **10.7× faster** than v3.0.0, **55.6× faster** than v2.x's 62.8 ms).
- `SAP_NO_CACHE=1` volatile-only refresh (5 runs): **972.89 ms → 12.65 ms** median (min **12.22 ms**, **76.9× faster**).
- Incremental `sap db sync` (warm wall): **45.83 ms → 40.83 ms** (`elapsed_ms: 24`).
- `blood profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500`:
  - Wall: **11.70 ms → 1.05 ms** (**11.1× faster**), RSS: **14.1 MiB → 11.0 MiB** (**−22%**)
  - PMU: **9.17M → 4.06M insns** (**−55.7%**), **5.17M → 2.47M cycles** (**−52.2%**)
  - Allocs: **2.8K → 933** (**−66.7%**), bytes: **3.9 MiB → 556.8 KiB** (**7.2× less**), buf-copies: **216 → 26** (**−88.0%**)
- Live audio sink switch (`SAP_DEFAULT_AUDIO_SINK`, cached sinks): **1.16–1.23 ms** (zero `pw-dump` subprocess spawns).

### Added
- Read-only single-handle `sap_db.load_warm_bundle_ro` via `bsqlite.Database.open` (zero WAL recovery, zero `stmt_cache_new`, zero `std.tasks.PoolTasks` initialization on warm `run`) and `sap_db.local_open_options()` (`trusted: true`, `stmt_cache: .Lru { cap: 16 }`).
- Instant WirePlumber live sink switching via `known_audio_sinks` cached in `machine.db`, `parse_wireplumber_default_sink`, and `SAP_DEFAULT_AUDIO_SINK`, flipping `PROTON_SPATIAL_SOUND` and OpenAL HRTF in ~1.2 ms without spawning `pw-dump` for known sinks.
- Scoped `SAP_NO_CACHE=1` refreshing only volatile display/audio/session state while keeping `SAP_FORCE_DB_REBUILD=1` and `sap db sync --force` for full package/ELF/game rescans.
- `sap stats [--json] [--limit N]`, `sap recovery list [--json]`, `sap recovery clear <APPID|--all> [--json]`, and `sap doctor [--fix] [--clean-stale] [--json]` (strictly user-space: stale recovery expiry/prune, `maintain_db` WAL truncate checkpoint + integrity check + changelog retention cap, `~/.local/bin` multi-call symlink verification/repair, user systemd unit checks).
- Realpath-aware `PATH` shadowing check (`inspect_path_shadowing`), `$HOME/.blood/bin/blood` fallback discovery (`find_blood_binary`), live read-only Proton contract drift audit (`audit_proton_contract` using SIMD scanner, flagging newly introduced upstream `PROTON_*` variables), `explicit_layer.d` `lsfg-vk` detection, `shortcuts.vdf` mtime tracking in `fp_games`, and `umu-run`/`GAMEID` `launcher_client` detection.
- Interactive fuzzy `sap tui` (`pkg/tui` + `pkg/fuzzy`, EN + RU): 4 tabs (`System & DB`, `Games & Profiles`, `Telemetry`, `Rules & Diag`), live `/` fuzzy filtering, status badges (`[AC]`, `[VR]`, `[NON-STEAM]`, `[REC:S*]`, `[CUSTOM]`), live `--explain` preview, atomic quick-toggles (`w/h/u/m/x/a/b`), recovery clear (`r`), PII-scrubbed diagnostic export (`e`), and non-blocking background worker with `terminal.Waker`.
- `bin/steam-auto-ui` parity updates for `Doctor --fix`, `Clear Recovery`, `Clear All Recovery`, and `sap stats`.
- Expanded `pkg/verify` proofs (`EvalAcLsfg`, `EvalRdna4LsfgLowLatency`, `EvalLiveSinkHeadphone`, `EvalLiveSinkSpeaker`, second `verify.breaks` mutation gate for LSFG + `PROTON_VKD3D_LOWLATENCY`, and `RecAct.ClearManual`).

### Changed
- Upgraded `.github/workflows/ci.yml` from `actions/cache@v4` to `actions/cache@v5` (Node 24 native, zero deprecation warnings).
- Removed obsolete v2.x `packaging/aur/` definitions and updated `scripts/check.sh`, `scripts/prepare-release.sh`, `tests/test_cli_parity.py`, `tests/test_i18n_docs.py`, and `docs/FAQ.md`.
- Added `PROTON_FSR4_MODEL` to `share/rules.json` `managed_proton_vars`, updated `steam-auto-run` completions & man page (`--fix`, `sap stats`, `sap recovery`, `SAP_NO_CACHE`, `SAP_FORCE_DB_REBUILD`, `SAP_DEFAULT_AUDIO_SINK`), and removed the outdated `libsqlite3` requirement from EN/RU guides.

### Fixed
- Eliminated false `[WARN] PATH shadowing` messages in `--doctor` when multiple `PATH` entries resolve to the same canonical binary.
- Fixed `blood lint` `clone_in_loop` warning in `sap/commands_run.blood` and cleaned unused `fails`/`needs` annotations in `sap/main.blood`.

## [3.0.0] - 2026-12-27

### Benchmarks
- Warm end-to-end launch resolution (`sap run --dry-run --json`): **62.8 ms → 12.2 ms** (~5.1× faster than v2.x; `11.98 ms` median measured on local `make bench`).
- Pure `sap_core` policy & conflict solver: **16–18 µs** (`caps: []`, verified with `@budget` and `blood profile`).
- Runtime linkage: `libc.so.6` and `libm.so.6` only (pure-Blood `pkg/bsqlite`, zero `libsqlite3` runtime dependency).

### Added
- Re-architected the entire orchestrator in **Blood** (`blood/`, pinned to toolchain `0.0.24`), compiling into a single multi-call native binary (`sap`) with drop-in `argv[0]` symlink dispatch for `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, and `steam-auto-proton-update`.
- Self-updating 9-table pure-Blood SQLite knowledge base (`machine.db` via `pkg/bsqlite` + `@derive(sql.Row, std.Json, Show)`) with `sap db sync|inspect|diff`, parallel `scope`/`fork` fingerprint-gated probing, `std.simd.u8x32` ELF64/ELF32 RADV token extraction, direct `/var/lib/pacman/local/*/desc` reads, changelog diffs, and user systemd refresh units (`sap-db-sync.{service,path,timer}`).
- Formal verification (`pkg/verify`): `PolicySafetyModel`, `RecoveryModel`, and `verify.breaks` mutation gate proving anti-cheat isolation, FG vs VKD3D low-latency mutual exclusion, RDNA 4 hang protection, native-vs-Proton isolation, headphones-only spatial audio, and crash-recovery termination.
- Property-based testing (`std.Tape`) covering `.env` injection rejection, `DXVK_CONFIG` merging, VDF span preservation, and PII redaction, plus `@budget` checks and `blood profile` hot-path tracking.
- Native Blood terminal UI (`sap tui`, `pkg/tui`, EN + RU) with 4 tabs (Games, Machine DB, Doctor, Telemetry), live EN/RU toggle (`L`), and DB Diff view (`D`).
- `schemas/rules.schema.json`, root `Makefile` (`build`, `check`, `test`, `verify`, `profile`, `db-sync`, `install`, `bench`), and Blood `0.0.24` Ubuntu CI workflow (`.github/workflows/ci.yml`) with `blood lint` enforced in `scripts/check.sh`.

### Changed
- Replaced monolithic Bash/Python `bin/*` launchers with thin dispatch shims to `sap` (keeping `bin/steam-net-boost` minimal and auditable).
- Refactored `bin/steam-auto-ui` into a lean **EN + RU only** PyQt6/PySide6 frontend backed 100% by `sap` and `machine.db`, removing duplicated policy logic and 24 unused UI languages.
- Pruned 24 non-EN/RU guides under `docs/i18n/`, retaining canonical `docs/USER_GUIDE.md` (EN) and `docs/i18n/cis/USER_GUIDE.ru.md` (RU).
- Enforced strict fail-open game launches with formatted CLI error boundary (`sap.main`), explicit fail-open lint allowlist (`blood/blood-lint.json` documented in `docs/ARCHITECTURE.md`), and host-tool security boundary (`curl`/`gh` + `sha512sum`, never Blood `pkg/tls` or `std.crypto`).

### Breaking / Packaging Notes
- Building from source now requires **Blood `0.0.24`** and **Clang 16+** (with `lld` recommended).
- Localization for UI and translated user guides is streamlined to **English** and **Russian** only.
- Existing Steam Launch Options (`steam-auto-run %command%`, `vr-run %command%`) remain drop-in compatible via `argv[0]` symlinks to `sap`.

## [2.7.2] - 2026-12-24

### Security
- Harden privileged helpers (`bin/steam-net-boost`, `bin/steam-auto-clean-shaders`) with an absolute Bash interpreter and trusted root `PATH`.
- Strip GitHub `Authorization` headers across origins on HTTPS redirects and reject non-HTTPS redirect targets in `bin/steam-auto-proton-update`.
- Guard against slot-name traversal, unsafe archive extraction, permissive SHA-512 matching, partial downloads, and symlink-following writes in `bin/steam-auto-proton-update` and `install.sh`.

### Fixed
- Harden malformed VDF parsing (`bin/steam-auto-sync`), BOM/non-finite/malformed CSV handling (`bin/steam-auto-bench`), non-interactive `--tui` handling (`bin/steam-auto-ui`), and atomic same-directory temp files (`bin/vr-run`, `install.sh`).
- Fix shellcheck control-flow edge cases in `bin/steam-auto-detect` and `bin/steam-auto-run`.

### CI & Tests
- Add `.github/copilot-instructions.md`, AUR ShellCheck coverage in `scripts/check.sh`, and cross-repo CLI/completions/man/AUR/rules parity tests (`tests/test_cli_parity.py`).

## [2.7.1] - 2026-12-21

### Fixed
- `bin/steam-auto-detect`: require genuine Unreal Engine markers instead of bare `*.pak` files, eliminating UE false positives.
- `bin/steam-auto-detect`: detect the actual Vulkan API minor version (e.g., `1.4` on Mesa 27 RADV) instead of hardcoding `1.3`.
- `bin/steam-auto-run`: include `AUTO_HAS_FSR=1` in the `fsr4` compat-token parity check used by `steam-auto-sync --report`.
- `bin/steam-auto-run`: enforce speaker-safe OpenAL `basic` encoding via a cached `ALSOFT_CONF` even when `~/.alsoftrc` exists, and warn in `--doctor` on unconditional `stereo-encoding = hrtf`.
- `bin/steam-auto-run`: detect broken Vulkan ICD manifests in `--doctor`, add read-only KDE HDR headroom and `bpftune` `gaming_tuner` sysctl mutation warnings, and update stale `--help` AFMF text.
- `bin/steam-auto-run`: add `no_descriptor_heap` to SafeDX12 and Stage-2 crash-recovery `VKD3D_CONFIG`.
- `bin/steam-auto-run` / `bin/vr-run` / docs: remove dead `RADV_PERFTEST=sam` exports from launchers, recovery profiles, and translated user guides.
- `share/rules.json`: add HELLDIVERS 2 (`553850`) Easy Anti-Cheat (EOS, post-7.2.0) metadata.

### Changed
- `.github/workflows/ci.yml`: bump `actions/checkout` from `v6` to `v7` (#20).

## [2.7.0] - 2026-12-20

### Added
- Universal headphones-first 3D spatial audio pipeline (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1` with `spatialsound` compat token on Proton-CachyOS; strictly `0` on speakers and verified built-in binaural titles; cleanly stripped on native Linux, Valve Proton, and GE-Proton).
- Upgraded OpenAL Soft 1.25 integration (`USE_OPENAL_HRTF=auto|0|1`, default `auto`) using non-deprecated `stereo-mode` + `stereo-encoding` (`headphones`/`hrtf` on headphones; `speakers`/`basic` on speakers and built-in binaural titles) while preserving caller `ALSOFT_CONF`, `~/.alsoftrc`, and `~/.config/alsoft.conf` (plus `--doctor` deprecation warning for unconditional `hrtf = true`).
- Gated `WINEALSA_SPATIAL=1` fallback activated **only** when the caller explicitly sets `WINE_AUDIO_DRIVER=alsa` and `WINEALSA_CHANNELS>=2` (never injected on default `winepipewire.drv` launches).
- Generic PipeWire sink classification in `steam-auto-detect` (`--audio-info`) matching `device.form-factor`/`device.form_factor`, `device.icon-name`/`device.icon_name`, `Active Port`, and virtual filter-chain downstream parent tracing (`target.object`, `node.link-group`, `PipeWire:Interface:Link`, and `pw-link -l` fallback) with explicit reason metadata (`form-factor`, `icon`, `port`, `parent-target`, `name`, `speaker`, `override`, `builtin-binaural`, `none`).
- Expanded verified spatial audio metadata in `share/rules.json`: built-in binaural exclusions (`594650` CrySpatial, `730` CS2, `546560` Half-Life: Alyx, `414340` / `2461850` Hellblade) and Windows Sonic / `ISpatialAudioClient` titles (`1091500`, `2483190`, `1551360`, `2357570`, `2054970`, `668580`, `581320`) with source URLs / binary verification notes.
- Actionable `--doctor` hints for untagged virtual filter-chain sinks, deprecated OpenAL configs, active Proton `PROTON_SPATIAL_SOUND` capability, and concise double-HRTF reminders across `--doctor`, `--inspect`, `--dry-run`, `--explain`, and `steam-auto-ui`.
- Tri-state `USE_SPATIAL_SOUND` (`auto|1|0`) and `USE_OPENAL_HRTF` (`auto|1|0`) selectors in `steam-auto-ui` (GUI combo boxes, TUI hotkeys `S`/`H`, `preview_env()`, and all 27 `_I18N_PACKS` locales).
- Shared declarative rules registry (`share/rules.json`, installed to `$XDG_DATA_HOME/steam-auto-profiler/` and `/usr/local/share/steam-auto-profiler/` under `--with-net-boost`) with fail-open fallbacks across all Bash and Python tools.
- 3-layer self-invalidating hardware/audio/app cache (`hw.env`, `audio.env`, `app-<APPID>.env`; bypass with `SAP_NO_CACHE=1`), cutting warm `steam-auto-run --dry-run` startup latency from ~212–244 ms down to ~50 ms.
- Structured `steam-auto-run --dry-run --json <APPID>` wired into `steam-auto-ui` `preview_env_structured()` (with safe plain-text fallback and GUI extra-key preservation), including `openal_mode` and `openal_conf` fields.
- Decision-trace CLI (`steam-auto-run --explain [APPID]`), A/B MangoHud CSV comparator (`steam-auto-bench`), read-only shader cache size report (`steam-auto-clean-shaders --report [--json]`), and dry-run release helper (`scripts/prepare-release.sh`).
- Self-healing `recovery-*.state` expiry & archiving on Proton/Mesa version upgrades or >30 days age (preserving legacy timestamp-less states).
- Read-only `PROTON_*` contract drift check in `steam-auto-proton-update` (`--audit-contract` + `.sap-managed.json`) and `steam-auto-run --doctor`.
- Sanitized diagnostic bundle `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` and safe user-space cleanup `steam-auto-run --doctor --clean-stale`.
- Synchronized all 26 translated guides in `docs/i18n/`, added `docs/TROUBLESHOOTING.md` & `docs/FAQ.md` (including manual Source 1 cvars & PipeWire 7.1→HRTF SOFA recipe), shell completions (`bash`/`zsh`/`fish`) and `man(1)` pages for all nine commands, and AUR packaging under `packaging/aur/`.
- Unified verification entrypoint (`scripts/check.sh`), upgraded CI workflow (`.github/workflows/ci.yml`), and `.github/dependabot.yml`.

### Security & Fixed
- `bin/steam-auto-clean-shaders`: drop root privileges via `runuser`/`su` for per-user cleanup, eliminate symlink traversal & arbitrary `chown` escalation in pacman hook mode, guard `flock` contention cleanly (skipping duplicate runs and bypassing lock for `--dry-run`), and suppress duplicate summary output on delegated root runs.
- `install.sh`: validate `USER_NAME` and stage `sudoers` via `mktemp` + `chmod 440` + `visudo -cf` before installing; restore user ownership (`fix_user_owner`) when invoked via `sudo` for user-space targets; clean up partial GUI venv on `pip` failure.
- `bin/steam-auto-sync`: atomic `fsync` + `os.replace()` writes for `localconfig.vdf`, safe `acquire_sync_lock()` on empty `XDG_RUNTIME_DIR`, Steam re-check under lock, `TimeoutExpired` handling, and shared `profiles.lock`.
- `bin/steam-auto-proton-update`: `flock` serialization, pre-replace running-game deferral, backup outside `stage_dir` with rollback on failure, temp symlink cleanup, `pgrep` timeout, `fsync` + `0644` config writes, and SUID/SGID tar stripping.
- `bin/steam-net-boost`: reject `.`/leading-`-` interfaces, survive non-EEE NICs under `set -euo pipefail`, atomic state updates, and live pidfile recounting.
- `bin/vr-run`: UID-safe runtime/state dir (no `/tmp` fallback), hybrid AMD iGPU + NVIDIA dGPU detection, proper `INT`/`TERM` exit traps, and non-clobbering AMD VR power profile backup.
- `bin/steam-auto-run` / `bin/steam-auto-detect`: allow `;` strictly in `DXVK_CONFIG` / `PROTON_OPTISCALER_CONFIG`, add `--explain` to SteamVR `250820` bypass exclusions, persist `AUTO_CEF_FIX` in `app-<APPID>.env`, invalidate cache on system Proton-CachyOS & XDG/local `afmf-linux.json` updates, drive built-in binaural checks from `share/rules.json`, tighten diagnostic sink/parent redaction regexes, fix `pw-dump` link ID coercion, fix `AUTO_HDR_STATE` typo, fix RDNA 4 `AUTO_TRANSFER_QUEUE` fallback, and guard GUI popups during `--dry-run`.
- `scripts/check.sh` & `tests/test_install.py`: isolate `STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR` and `STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR` across all installer uninstall tests.

## [2.6.1] - 2026-12-19

### Fixed
- Mitigated RDNA 4 / `mesa-git` `comp_1.0.1` (`vkd3d_queue`) GPU hangs (confirmed in Cyberpunk 2077 `1091500` and upstream `Korthos-Software/low_latency_layer#39`): disabled `LOW_LATENCY_LAYER=1` (`AUTO_REFLEX_LAYER=0`) by default on RDNA 4 and whenever `PROTON_VKD3D_LOWLATENCY=1` is active, and moved `RADV_EXPERIMENTAL` `transfer_queue` (on RDNA 4) and `hic,bfloat16,msrtss` (`RADV_EXP_COMPUTE=1`) to explicit opt-ins while keeping `video_decode`, `PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`, native Wayland, HDR, and FSR 4 defaults intact.
- Allowed explicit opt-in `USE_SHARPEN=1` / `SHARPEN=1` (`SHARPEN_PRESET=sharp-taa`) on Hunt: Showdown 1896 (`594650`) under Valve Proton (with Crytek/EAC caveat) while keeping anti-cheat defaults at `ENABLE_VKBASALT=0`.

### Changed
- Upgraded stock `vkBasalt` presets to denoised `dls:cas` (`depthCapture = off`, `enableOnLaunch = True`, configurable `VKBASALT_TOGGLE_KEY` defaulting to `Pause`) and added `sharp-taa.conf` (`dlsSharpness = 0.40`, `dlsDenoise = 0.25`, `casSharpness = 0.30`).

## [2.6.0] - 2026-12-19

### Added
- Low-Latency-First default policy: `USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`, `PROTON_MLFG_UPGRADE=0`, and `MLFG_UPGRADE=0` are exported by default (omitting the `mlfg` compat token) so `PROTON_DXVK_LOWLATENCY=1` and `PROTON_VKD3D_LOWLATENCY=1` stay active while regular FSR 4 upscaling remains enabled. Explicit opt-in (`USE_MLFG=1`, `USE_AFMF=1`, `PROTON_MLFG_UPGRADE=1`, or `MLFG_UPGRADE=1` on non-anti-cheat titles) remains fully supported and automatically disables mutually exclusive `PROTON_VKD3D_LOWLATENCY`.
- Competitive `VKD3D_LOW_LATENCY_OFFSET=200` µs default for `competitive-anticheat` / `competitive` profiles (`150` µs for general DX12 titles; explicit values always preserved).
- Non-clobbering `DXVK_CONFIG` merge helper for optional `DXVK_LOW_LATENCY_OFFSET` and opt-in `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` (`dxvk.lowLatencyOffset` / `dxvk.lowLatencyAllowCpuFramesOverlap`).
- `steam-auto-proton-update`: optional `--toolchain {gcc,llvm}` and `--set-toolchain {gcc,llvm}` support (default remains `stable` / `gcc`) with toolchain tracking in `.sap-managed.json` and `[llvm]` display tags.
- Smart `PROTON_SPATIAL_SOUND` auto-detection on generic headphone/headset PipeWire sinks (`USE_SPATIAL_SOUND=auto|0|1` in CLI, detector, and all 27 `steam-auto-ui` languages).
- `PROTON_FSR4_MODEL` / `FSR4_MODEL` validation (`fp8`, `int8`, `int8_lite`, `int8_rdna2`) with RDNA 3 `wmma_rdna3_workaround` conflict guard (`CachyOS/proton-cachyos#364`).
- Legacy Vulkan <1.3 `PROTON_DXVK_SAREK=1` (`dxvksarek`) support with `DXVK_SHADER_COMPILATION_METHOD=dyasync` (blocked on anti-cheat).
- Intel GPU guard disabling `PROTON_VKD3D_LOWLATENCY` by default (per upstream timestamp constraints).
- Version-aware THE FINALS (`2073850`) XWayland guard for Proton-CachyOS `11.0-20261203`/`20261204` (`CachyOS/proton-cachyos#369`) in `steam-auto-detect`, `steam-auto-run`, `--doctor`, and `steam-auto-ui`.
- Runtime-ID filtering for Legacy Steam Runtime (`4690330`) and Steam Linux Runtime tools in `steam-auto-sync` and `steam-auto-ui`.

### Fixed
- `steam-auto-sync --sanitize`: strip managed wrappers (such as `steam-auto-run %command%`) from ignored Steam runtime/tool AppIDs (including `4690330`) while still refusing to write while Steam is running.
- `steam-auto-proton-update`: fixed referenced-slot catchup bug where `proton-cachyos-auto-slr` could remain stranded on an older build after the system package caught up.
- `steam-auto-detect`: cleared bogus Proton compat tokens (`AUTO_PROTON_ADD_CONFIG`) for native Linux games, removed hardcoded headphone model names in favor of generic PipeWire properties, and exposed `AUTO_PROTON_VERSION` / `AUTO_PROTON_TOOLCHAIN`.
- `steam-auto-run`: ensured crash-recovery Stage 2/3 always overrides `environment.d` Wayland defaults, fixed RDNA 3 FSR 4 on Proton-CachyOS (`PROTON_FSR4_UPGRADE=1` alongside `PROTON_FSR4_RDNA3_UPGRADE=1`), disabled `PROTON_VKD3D_LOWLATENCY` when explicit `USE_AFMF=1` is enabled, and cleaned `DXVK_NO_HDR=1` hygiene.
- Updated documentation to reflect Mesa 27.0+ `RADV_EXPERIMENTAL=transfer_queue` and retired `PROTON_MEDIA_FORCE_GST`.

## [2.5.0] - 2026-12-14

### Added
- Native Wayland Steam modernization with Mesa 27 / RDNA 4 defaults and Steam Controller 2026 BLE + udev support.
- Bleeding-edge default tier, Steam Linux Runtime metadata detection, and a live resolved-environment preview in `steam-auto-ui`.
- Isolated OptiScaler (`dbghelp.dll`) with FSR 4.1.1 for Red Dead Redemption 1 (`2668510`) and 2 (`1174180`).
- GitHub issue forms (bug report, game profile), pull request template, release-note categories, `CONTRIBUTING.md`, and this changelog.
- README hero header, launch-pipeline diagram, and `steam-auto-ui` screenshot.

### Changed
- Retired the debug-only `PROTON_ENABLE_MEDIACONV` export.
- `WAYLANDDRV_SHORTCUT_INHIBIT=0` is now the default so desktop shortcuts such as `Alt+Tab` keep working on KDE Wayland.
- Removed the Aurora overlay integration.
- Updated the supported versions table in `SECURITY.md`.

### Fixed
- Forza Horizon 6 (`2483190`): enforce SafeDX12 and upstream vkd3d against gfx-ring hangs; harden crash detection and shader purge.
- Added a Sea of Thieves (`1172620`) RADV SafeDX12, XWayland/CEF, and EAC guard.
- Added Red Dead Redemption 1 / 2 SafeDX12, XWayland, and CEF guards with Visual C++ prefix self-healing.
- `steam-net-boost`: prefer `/usr/local/bin/steam-net-boost` when matching the sudoers rule.
- Enforce `LC_ALL=C.UTF-8` for `kscreen-doctor` and Qt6 tools.
- Isolate OpenVR/xrizer for non-VR launches and harden Hunt: Showdown 1896 (`594650`) environment precedence.
- Make doctor and Qt binding tests portable on headless CI runners.

## [2.4.5] - 2026-12-01

### Added
- Aurora Wayland overlay support, official Steam XWayland bridge, and PipeWire routing.

## [2.4.4] - 2026-11-30

### Added
- `vr-run` automatically enables the AMDGPU VR power profile.

### Fixed
- Auto-sync WiVRn Steam Linux Runtime libraries, self-heal `openvrpaths.vrpath`, and harden VR detection and sync.
- Preserve the Aurora overlay and ignore graceful `SIGTERM` (`143`) exits during crash detection.

## [2.4.3] - 2026-11-28

### Added
- Three-stage self-healing crash recovery.
- Unreal Engine 4/5 and Deep Rock Galactic (`548430`) RDNA 4 guards; OptiScaler and AFMF are mutually excluded.

## [2.4.2] - 2026-11-28

### Fixed
- Guard Forza Horizon 6 (`2483190`) against RDNA 4 compute-ring hangs.
- Fix the Steam Controller 2026 right trackpad.

## [2.4.1] - 2026-11-28

### Fixed
- Eliminate a `steam-auto-detect` hang on unsafe shortcut directories and parallelize the sync report.

## [2.4.0] - 2026-11-28

### Added
- Zero-touch smart automatic AFMF routing via `afmf-linux`.

## [2.3.0] - 2026-11-27

### Added
- Zero-touch silent automation, automatic OptiScaler and HDR switching, two-stage crash self-healing, and Mesa shader cache cleanup.

## [2.2.0] - 2026-11-27

### Added
- Smart experimental-by-default Mesa 27 / RADV / Proton 11 matrix, Reflex to Anti-Lag auto-activation, explicit `=0` and `CONSERVATIVE` opt-outs, and UI smart defaults.

## [2.1.0] - 2026-11-27

### Added
- Mesa 27 RDNA 4 transfer queue, native Anti-Lag, Reflex layer, and retired-flag purge.
- Ultra bleeding-edge mode, Hunt: Showdown 1896 (`594650`) guard, and Steam Controller 2026 Wayland + HDR routing.
- Enhanced `--doctor` and 27-language documentation updates.

## [2.0.0] - 2026-11-27

### Added
- `vr-run` VR orchestrator with lifecycle hooks and HTB + CAKE QoS protection.
- Unified Qt6 GUI and curses TUI control center (`steam-auto-ui`) with 27-language UI i18n and full multilingual docs.
- Non-Steam `shortcuts.vdf` support, upscaler SDK hints, `AUTO_HDR_SWITCH`, `BENCH=1` benchmarks, and a stack watchdog.
- Crash auto-recovery and hardened FSR 4 / MLFG / VKD3D guards.

### Fixed
- Cancel background workers and subprocesses cleanly on Qt6 close and `SIGINT`.
- Keep read-only `steam-auto-run` commands free of profile directory creation.

## [1.0.2] - 2026-11-20

### Changed
- Use the detected display refresh rate for the default VRR cap.

## [1.0.1] - 2026-11-20

### Changed
- Expanded user guides and translations.

## [1.0.0] - 2026-11-20

### Added
- Initial release: `steam-auto-run`, `steam-auto-detect`, and `steam-auto-sync` with a CachyOS system doctor, self-healing launch profiles, FSR 4 detection, Steam library sync, and CI.

[Unreleased]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v4.0.1...HEAD
[4.0.1]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v4.0.0...v4.0.1
[4.0.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v3.1.0...v4.0.0
[3.1.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.7.2...v3.0.0
[2.7.2]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.7.1...v2.7.2
[2.7.1]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.7.0...v2.7.1
[2.7.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.6.1...v2.7.0
[2.6.1]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.6.0...v2.6.1
[2.6.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.5.0...v2.6.0
[2.5.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.5...v2.5.0
[2.4.5]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.4...v2.4.5
[2.4.4]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.3...v2.4.4
[2.4.3]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.2...v2.4.3
[2.4.2]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.1...v2.4.2
[2.4.1]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.4.0...v2.4.1
[2.4.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v1.0.2...v2.0.0
[1.0.2]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/Renaus-FI/steam-auto-profiler/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Renaus-FI/steam-auto-profiler/releases/tag/v1.0.0
