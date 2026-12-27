# Copilot repository instructions

- **SAP v4.0.0 (`SAP — Steam Auto-Profiler`)** is **100% Pure Blood (Zero Python)** (`blood/`, workspace pinned to `0.0.24`). Read `~/.blood/default/share/skill/SKILL.md` before modifying `.blood` files.
- Never reintroduce any `.py` files or `python3` invocations in source, tests, scripts, or CI.
- Use `cd blood && blood check && blood test` for the fast inner loop, and `./scripts/check.sh` as the mandatory gate before every commit or handoff.
- Keep `sap` (linking ONLY `libc` and `libm`, warm launch `< 2 ms`) strictly separate from the native Vulkan GUI binary `sap-gui` (`pkg/ui` + `wgpu-native v29`). Symlinks: `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`, `steam-auto-ui`. Keep `bin/steam-net-boost` minimal and auditable.
- Keep `blood/sap_gui` and `blood/sap_tui` strictly **EN + RU only**, backed 100% by `sap` and `machine.db` v2 with zero duplicated policy logic.
- Treat `share/rules.json` + `schemas/rules.schema.json` as the single source of truth; validate via `./build/sap --validate-rules`; never reintroduce retired variables (`PROTON_ENABLE_MEDIACONV`, `PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_FSR3_UPGRADE`, `PROTON_VKD3D_HEAP`, `RADV_PERFTEST=sam`, `PROTON_MEDIA_FORCE_GST`).
- Preserve `pkg/verify` formal proofs (`PolicySafetyModel`, `RecoveryModel`, triple `verify.breaks` mutation gates), `std.Tape` property tests, fail-open game launches, anti-cheat isolation, Chromium/CEF non-UE safety, RDNA 4 stability guards (`LOW_LATENCY_LAYER=0`), and headphones-only spatial audio.
- Never use Blood `pkg/tls` or `std.crypto` for HTTPS downloads, GitHub API calls, or checksum verification; always invoke host `curl` (`--proto =https`), `gh`, and `sha512sum`.
- Privacy is mandatory: zero hardcoded `/home/<user>`, usernames, emails, Steam64 IDs, private IPs/MACs, or static hardware/sink names in tracked files.
- Never write to Steam `.vdf` files while Steam is running, and keep `sap clean-prefixes --report` strictly read-only protecting Non-Steam IDs (`>= 2147483648`).
