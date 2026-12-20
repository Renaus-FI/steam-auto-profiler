# Frequently Asked Questions (FAQ)

Quick answers to common design choices, flags, and workflows in **Steam Auto-Profiler**.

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

### How does the 3-layer cache work, and how do I bypass it?

`steam-auto-detect` maintains three atomic, fingerprint-validated cache files in `$XDG_CACHE_HOME/steam-auto-profiler/`:
- `hw.env` — GPU vendor/architecture (RDNA 3/4), Vulkan API version, and `afmf-linux` presence.
- `audio.env` — PipeWire default sink classification, form factor, virtual status, and traced parent sink.
- `app-<APPID>.env` — Per-game directory scan, engine detection (UE/Godot), upscaler/anti-cheat flags, and resolved Proton flavor/version.

Each file starts with a `#FP=<fingerprint>` header and invalidates automatically when underlying inputs change. To bypass all cache layers while debugging, prefix any command with:
```bash
SAP_NO_CACHE=1 steam-auto-run --dry-run <APPID>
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

- **Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`):** Automatically enabled **only** when the active PipeWire sink is classified as headphones/headset (via `device.form-factor`, `device.icon-name`, `Active Port`, or downstream filter-chain parent tracing). It stays `0` on speaker sinks and on titles with built-in binaural audio (such as `594650` CrySpatial), and is stripped on native Linux, Valve Proton, and GE-Proton.
- **OpenAL Soft HRTF (`USE_OPENAL_HRTF=0|1|auto`):** Defaults to `0` and is completely opt-in. When enabled, it writes a cached `ALSOFT_CONF` while keeping `ALSOFT_DRIVERS=pipewire` and never overwriting a caller's `ALSOFT_CONF` or your existing `~/.alsoftrc` / `~/.config/alsoft.conf`.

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
2. **Stage 2 (`CONSERVATIVE_XWAYLAND`):** Persists `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, and `RADV_PERFTEST=sam`.
3. **Stage 3 (`SAFE_BASELINE`):** Strips optional Proton/DXVK/VKD3D overrides down to minimal clean Proton defaults.

A clean session (`>= 120s`, `exit_code=0`, zero crash signals) resets the consecutive crash counter while preserving the working override profile. Recovery state files automatically expire and archive into `recovery-archive/` after a Proton/Mesa upgrade or after 30 days. Graceful `SIGTERM` (`exit_code=143`) handoffs from multi-stage launchers (such as Battle.net) do not trigger false lockouts. Reset manually anytime with `steam-auto-run --reset <APPID>`.

---

### Are shell completions, man pages, and AUR packaging available?

- **Shell completions (`bash`, `zsh`, `fish`):**
  ```bash
  ./install.sh --with-completions
  ```
- **Man pages (`man(1)` for all eight commands):**
  ```bash
  ./install.sh --with-man
  ```
  Combine either flag with `--system` to install into `/usr/share/...` instead of user XDG directories.
- **AUR packaging:** Packaging assets live under `packaging/aur/` when present in your checkout or release branch.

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
