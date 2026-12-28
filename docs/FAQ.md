# Frequently Asked Questions (FAQ)

Quick answers to common design choices, flags, and workflows in **SAP v4.0.0 (`SAP — Steam Auto-Profiler`, 100% Pure Blood)**.

For specific crash or hardware fixes, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md). For the full flag reference, see [USER_GUIDE.md](USER_GUIDE.md).

---

### Why are Frame Generation (`MLFG` and `AFMF`) disabled by default?

Steam Auto-Profiler follows a **Low-Latency-First** default policy:
- By default, `USE_MLFG=0`, `USE_AFMF=0`, and `DISABLE_AFMF=1` so native RADV Anti-Lag, `PROTON_DXVK_LOWLATENCY=1`, and `PROTON_VKD3D_LOWLATENCY=1` pacing remain active alongside FSR 4 upscaling.
- Frame generation is strictly opt-in per game on non-anticheat, non-VR titles:
  - `MLFG=1 steam-auto-run %command%` (disables Anti-Lag, AFMF, `PROTON_VKD3D_LOWLATENCY`, and VRR frame caps).
  - `AFMF=1 steam-auto-run %command%` (enables user-space `afmf-linux` `VK_LAYER_AFMF`, disables `PROTON_VKD3D_LOWLATENCY`, halves `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` to `floor(VRR_CAP / 2)`, and mutually excludes `MLFG=1`).
- Both remain hard-locked off on `competitive-anticheat`, `AppID 594650`, `vr`, and `vr-run`.

---

### How does `machine.db` refresh work, and how do I bypass cached lookups?

In **SAP v4.0.0 (100% Pure Blood)**, `sap` stores live workstation state and game intelligence in `$XDG_STATE_HOME/steam-auto-profiler/machine.db` (16-table SQLite DB v2 via `pkg/bsqlite`):
- Tracked fingerprints: `fp_pacman`, `fp_driver`, `fp_proton`, `fp_games`, and `fp_audio`.
- Local `sap db sync` probes independent subsystems in parallel (`scope`/`fork`) and skips unchanged ones in milliseconds.
- Online catalogs (`AreWeAntiCheatYet`, `umu-database`, `ProtonDB`, `ludusavi-manifest`) sync strictly offline-from-launch via `sap db sync --online` and the optional daily `sap-db-online-sync.timer` (host `curl --proto =https` with `ETag` caching).
- `sap-db-sync.path` and `sap-db-sync.timer` refresh local state automatically; `sap db diff` shows what changed.

To force a full rescan or bypass cached lookups while debugging:
```bash
sap db sync --force
sap db sync --online --force
SAP_NO_CACHE=1 sap run --dry-run <APPID>
```

---

### Should I use the Proton-CachyOS `gcc` or experimental `llvm` toolchain?

`steam-auto-proton-update` supports both Proton-CachyOS SLR toolchains:
- **`gcc` (default):** Recommended daily-driver build for maximum compatibility and stability.
- **`llvm` (experimental):** Optional Clang/LLVM-built Proton-CachyOS SLR channel for testing.

Select or persist a channel with:
```bash
steam-auto-proton-update --toolchain gcc
steam-auto-proton-update --toolchain llvm
steam-auto-proton-update --set-toolchain llvm
```
`--set-toolchain` persists your choice in `proton-updater.conf` for the optional daily systemd timer (`./install.sh --with-proton-updater`).

---

### When is 3D spatial audio enabled, and how does `USE_OPENAL_HRTF` differ?

- **Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`):** Automatically enabled **only** when the active PipeWire sink is classified as headphones/headset (via `device.form-factor`, `device.icon-name`, `Active Port`, or downstream filter-chain parent tracing). It stays `0` on speaker sinks and on verified built-in binaural titles (`594650` CrySpatial, `730` CS2, `546560` Half-Life: Alyx, `414340` / `2461850` Hellblade), and is stripped on native Linux, Valve Proton, and GE-Proton.
- **OpenAL Soft 1.25 HRTF (`USE_OPENAL_HRTF=auto|0|1`):** Defaults to `auto` using non-deprecated OpenAL Soft 1.25 keys (`stereo-mode` + `stereo-encoding`). When no user config exists, headphones receive `stereo-mode = headphones` + `stereo-encoding = hrtf`, while speakers and built-in binaural titles receive `stereo-mode = speakers` + `stereo-encoding = basic`. Caller `ALSOFT_CONF` and existing `~/.alsoftrc` / `~/.config/alsoft.conf` are always preserved in `auto` mode (and `--doctor` warns if an existing file still uses unconditional `hrtf = true`).
- **Gated `winealsa` Fallback (`WINEALSA_SPATIAL=1`):** Only enabled when you explicitly pass `WINE_AUDIO_DRIVER=alsa` with `WINEALSA_CHANNELS>=2` (never injected on default `winepipewire.drv`).
- **Manual Advanced Options (Not Auto-Enabled):** Source 1 console cvars (`dsp_slow_cpu 1`, `snd_spatialize_roundrobin 1`, `dsp_enhance_stereo 0`, `snd_pitchquality 1`) and an optional PipeWire 7.1→HRTF SOFA `filter-chain` recipe for legacy surround-only games (never stack with `PROTON_SPATIAL_SOUND=1`, OpenAL HRTF, or built-in binaural engines) are documented in [USER_GUIDE.md](USER_GUIDE.md#headphones-only-3d-spatial-audio--pipewire-virtual-sinks).

---

### Why is `LD_PRELOAD` stripped by default on native Wayland?

On native Wine Wayland (`winewayland.drv`), keeping `LD_PRELOAD` clean avoids unnecessary overlay/hook interference and reduces launch issues while preserving native Wayland, HDR, PipeWire, and NTSync. If you want Valve's Steam Overlay preserved on native Wayland, opt in per game (or via `environment.d`):
```text
KEEP_OVERLAY=1 steam-auto-run %command%
```
You can also set `NO_OVERLAY=1` to force overlay suppression explicitly.

---

### Are Non-Steam shortcuts, Lutris, Heroic, Faugus, and UMU supported?

Yes:
- **Non-Steam `shortcuts.vdf`:** Parsed read-only by `steam-auto-detect`, `steam-auto-sync --report`, and `steam-auto-ui`, with per-shortcut `.env` profile support and `vr-run` preservation.
- **Lutris:** Select your Proton build (for example, `proton-cachyos-slr`), disable the Lutris runtime, prefer system libraries, and set the command prefix to `steam-auto-run`.
- **Heroic / Faugus:** Select your Proton build and add `steam-auto-run` as the wrapper/command prefix.
- **UMU / Protonfixes:** Pass `GAMEID=umu-<appid>` (and `PROTON_VERB=waitforexitandrun` if needed) so `steam-auto-run` strips the `umu-` prefix and resolves the right AppID rules.

---

### Why does `steam-auto-sync` refuse to write while Steam is running?

Steam caches `localconfig.vdf` in memory and overwrites edits on exit. To prevent lost changes or corrupted VDF state, `steam-auto-sync` enforces a live Steam running guard and refuses write operations while Steam is active (unless waiting cleanly via `--wait-for-steam-exit`, used by the systemd watcher). Close Steam completely before running `steam-auto-sync` or `steam-auto-sync --sanitize`. Read-only commands (`--report`, `--dry-run`, `--print-library-paths`) are always safe while Steam is open.

---

### How does 3-stage self-healing crash recovery work, and does it expire?

When `steam-auto-run` detects a fast crash (`< 60s` non-zero exit), an `amdgpu` GPU-hang/ring timeout (`journalctl`), a Wine/Proton coredump (`coredumpctl`), or crash log signatures (`CrashReportClient`, `VkResult`, `EXCEPTION_ACCESS_VIOLATION`), it escalates deterministically per AppID:
1. **Stage 1 (`SAFE_LAYERS`):** Disables active experimental layers (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) and purges per-game shader caches. (Skipped if all six were already `0`.)
2. **Stage 2 (`CONSERVATIVE_WAYLAND`):** Persists `CONSERVATIVE=1`, `USE_SAFEDX12=1` (`VKD3D_CONFIG=no_descriptor_heap,dxr12`), and `PROTON_FSR4_UPGRADE=0` while strictly keeping native Wayland active (zero automatic XWayland fallback).
3. **Stage 3 (`SAFE_BASELINE`):** Strips optional Proton/DXVK/VKD3D overrides down to minimal clean Proton defaults.

A clean session (`>= 120s`, `exit_code=0`, zero crash signals) resets the consecutive crash counter while preserving the working override profile. Recovery state files automatically expire and archive into `recovery-archive/` after a Proton/Mesa upgrade or after 30 days. Graceful `SIGTERM` (`exit_code=143`) handoffs from multi-stage launchers (such as Battle.net) do not trigger false lockouts. Reset manually anytime with `steam-auto-run --reset <APPID>`.

---

### Are shell completions, man pages, and user-space installation supported?

- **Shell completions (`bash`, `zsh`, `fish`):**
  ```bash
  ./install.sh --with-completions
  ```
- **Man pages (`man(1)` for `sap` and all 9 legacy command names):**
  ```bash
  ./install.sh --with-man
  ```
  Combine either flag with `--system` to install into `/usr/share/...` instead of user XDG directories.
- **Installation:** Build and install strictly in user space with `make build && ./install.sh --with-auto-sync --with-proton-updater --with-online-db-sync --with-completions --with-man` (zero `sudo`, zero Python, no external `libsqlite3` dependency).
- **Migrating from v3.1.0:** Close Steam and run `sap sync --migrate-to-sap --dry-run` followed by `sap sync --migrate-to-sap` to rewrite `steam-auto-run` / `vr-run` entries to canonical `sap run %command%` / `sap vr %command%`. Legacy symlinks remain supported.
- **Does `sap clean-prefixes --report` ever delete saves?** No. It is strictly read-only and unconditionally protects `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, `ignored_appids`, Non-Steam shortcuts, and numeric IDs `>= 2147483648`.

---

### What does `steam-auto-run --export-diag` include and redact?

`--export-diag` collects system info (version, distro, desktop/session, kernel, GPU PCI line), `steam-auto-run --doctor`, `steam-auto-run --dry-run <APPID>`, the latest per-AppID launch log, and optionally `vr-run --dry-run` (`--vr`), running with `SAP_NO_CACHE=1`.

Before writing output (with mode `0600` when using `--output`), it automatically redacts:
- Home directory paths (`/home/<user>` -> `~`) and usernames/hostnames.
- Steam `userdata/<id>` paths and 17-digit SteamID64 values (`<steamid64>`).
- Email addresses, private RFC 1918 IP addresses, and MAC addresses.
- Personal PipeWire sink and virtual parent node names (`<redacted-sink>`).

```bash
steam-auto-run --export-diag <APPID> --output diag.txt
```
Review `diag.txt` briefly before posting it publicly.
