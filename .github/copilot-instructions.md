# Copilot repository instructions

- Steam Auto-Profiler v3.0 is implemented in **Blood** (`blood/`, workspace pinned to `0.0.24`). Read `~/.blood/default/share/skill/SKILL.md` before modifying `.blood` files.
- Use `cd blood && blood check && blood test` for the fast inner loop, and `./scripts/check.sh` as the mandatory gate before every commit or handoff.
- Keep `sap` as the single multi-call binary (symlinks: `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`). Keep `bin/steam-net-boost` minimal and auditable.
- Keep `bin/steam-auto-ui` and `blood/sap_tui` strictly **EN + RU only**, backed 100% by `sap` and `machine.db` with zero duplicated policy logic.
- Treat `share/rules.json` + `schemas/rules.schema.json` as the single source of truth; never reintroduce retired variables (`PROTON_ENABLE_MEDIACONV`, `PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_FSR3_UPGRADE`, `PROTON_VKD3D_HEAP`, `RADV_PERFTEST=sam`, `PROTON_MEDIA_FORCE_GST`).
- Preserve `pkg/verify` formal proofs (`PolicySafetyModel`, `RecoveryModel`, mutation gate), `std.Tape` property tests, fail-open game launches, anti-cheat isolation, RDNA 4 stability guards (`LOW_LATENCY_LAYER=0`), and headphones-only spatial audio.
- Never use Blood `pkg/tls` or `std.crypto` for HTTPS downloads, GitHub API calls, or checksum verification; always invoke host `curl`, `gh`, and `sha512sum`.
- Privacy is mandatory: zero hardcoded `/home/<user>`, usernames, emails, Steam64 IDs, private IPs/MACs, or static hardware/sink names in tracked files.
- Never write to Steam `.vdf` files while Steam is running.
