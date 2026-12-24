# Copilot repository instructions

- Work in `/workspaces/steam-auto-profiler/Renaus-FI/steam-auto-profiler`. Use Bash/Python and existing tests; do not add dependencies without a clear need.
- Run `./scripts/check.sh` as the mandatory verification gate before every commit or handoff.
- Keep `bin/steam-auto-run`, `bin/steam-auto-detect`, and `bin/steam-auto-ui` as their existing entry points. Changes must remain backward-compatible with `install.sh`, AUR packaging, CLI flags, completions, and man pages.
- Treat `share/rules.json` as the single source of truth for AppID and compatibility rules. Keep duplicate AppIDs, invalid key types, and retired/obsolete variable names out of it; validate every consumer still has the repo, XDG, `/usr/local/share`, and `/usr/share` lookup fallback.
- Preserve low-latency-first behavior: Frame Generation/MLFG is opt-in, VKD3D low-latency is mutually exclusive with Frame Generation, anti-cheat titles stay protected, native Linux games stay isolated from Proton/Wine/DXVK/VKD3D/Wayland variables, and Valve/GE Proton do not receive CachyOS-only tokens.
- Preserve RDNA 4 stability guards and headphones-only spatial audio with no double-HRTF on built-in-binaural titles.
- Never reintroduce retired variables such as `PROTON_ENABLE_MEDIACONV`, `PROTON_ENABLE_HDR`, `PROTON_VKREFLEX`, `PROTON_FSR3_UPGRADE`, `RADV_PERFTEST=sam`, or `PROTON_MEDIA_FORCE_GST`.
- Keep `steam-auto-run --dry-run --json`, `--explain`, and `steam-auto-ui` on one consistent decision path.
- Keep all 9 executable names, Bash/Zsh/Fish completions, and man pages in parity. `bin/steam-auto-ui` must keep identical key sets and placeholders across all 27 `_I18N_PACKS` locales.
- Privacy is mandatory: no hardcoded `/home/<user>` paths, personal usernames, emails, SteamIDs, hostnames, private IP/MAC/device strings, or test fixtures tied to a real host. Use temp homes and mocks.
- Prefer narrow, tested fixes with isolated temp-`HOME` runs. Never require a live Steam client, GPU, display, Qt, sudo, or privileged network operations for tests.
- Keep AUR `PKGBUILD` and `.install` scripts in the `./scripts/check.sh` ShellCheck gate.
