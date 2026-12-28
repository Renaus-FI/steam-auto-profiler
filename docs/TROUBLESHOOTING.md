# Troubleshooting Guide

This guide documents real diagnosed issues, upstream bugs, and verified recovery workflows for **SAP v4.0.0 (`SAP — Steam Auto-Profiler`, 100% Pure Blood)**. Each entry follows a **Symptom / Root Cause / Diagnosis / Fix** format and matches the exact runtime guards enforced by `sap run` (`steam-auto-run`), `sap detect` (`steam-auto-detect`), `sap vr` (`vr-run`), `steam-net-boost`, and `install.sh`.

For general questions, see [FAQ.md](FAQ.md). For full launch pipeline details, see [USER_GUIDE.md](USER_GUIDE.md) and [ARCHITECTURE.md](ARCHITECTURE.md).

---

## 1. RDNA 4 `comp_1.0.1` / `vkd3d_queue` GPU Hangs

### Symptom
- Sudden screen freeze, black screen, or game crash in DirectX 12 titles on AMD RDNA 4 GPUs (for example, AppIDs `1091500` Cyberpunk 2077, `2483190` Forza Horizon 6, or `548430` Deep Rock Galactic).
- Kernel logs show `amdgpu` ring timeouts on `comp_1.0.1` (or `comp_1.x.x` / `gfx_0.0.0`) attributed to `vkd3d_queue`.

### Root Cause
- Stacking the external Reflex -> Anti-Lag 2 Vulkan layer (`LOW_LATENCY_LAYER=1` / `USE_REFLEX_LAYER=1`) on RDNA 4 triggers GPU hangs under `vkd3d-proton` (tracked upstream in `Korthos-Software/low_latency_layer#39`).
- Experimental SDMA transfer queues (`RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`) and experimental RDNA 4 compute flags (`hic`, `bfloat16`, `msrtss`) can trigger `comp_1.x.x` / `gfx_0.0.0` ring resets under certain Unreal Engine and DX12 workloads.
- Stale Mesa/RADV or VKD3D shader caches after driver upgrades can also provoke GPU faults on first launch.

### Diagnosis
```bash
# Inspect kernel GPU hang or ring timeout messages from the current boot
journalctl -k -b | grep -iE 'amdgpu.*(ring|timeout|reset|hang)|comp_1\.|vkd3d_queue'

# Preview resolved RADV / Reflex / VKD3D settings without launching
SAP_NO_CACHE=1 steam-auto-run --dry-run 1091500
SAP_NO_CACHE=1 steam-auto-run --dry-run 2483190
SAP_NO_CACHE=1 steam-auto-run --dry-run 548430
```

### Fix
- **Keep defaults safe:** `steam-auto-run` disables the external Reflex layer by default on RDNA 4 (`LOW_LATENCY_LAYER=0`, `USE_REFLEX_LAYER=0`), defaults `USE_TRANSFER_QUEUE=0` on RDNA 4 / Mesa 27 (opt-in only via `TRANSFER_QUEUE=1`), and gates `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` behind explicit opt-in `RADV_EXP_COMPUTE=1`.
- **Per-AppID guards:** Guarded titles such as `2483190` (Forza Horizon 6) and `548430` (Deep Rock Galactic) automatically disable bleeding-edge overrides, `transfer_queue`, `lowlatencylayer`, and `video_decode` (`2483190` also forces SafeDX12). For `1091500` or any unguarded DX12 title experiencing hangs, test:
  ```text
  SAFEDX12=1 REFLEX_LAYER=0 steam-auto-run %command%
  ```
- **Disable all experimental defaults at once:**
  ```text
  CONSERVATIVE=1 steam-auto-run %command%
  ```
- **Clear stale shader caches** (close Steam first if cleaning Steam `shadercache/*`):
  ```bash
  steam-auto-clean-shaders --dry-run
  steam-auto-clean-shaders
  ```
  Consider installing the automatic pacman upgrade hook with `./install.sh --with-mesa-hook`.

---

## 2. `THE FINALS` (`2073850`) `winewayland` Crash

### Symptom
- `THE FINALS` (AppID `2073850`) crashes immediately on launch under native Wine Wayland (`winewayland.drv`) when running affected Proton-CachyOS builds.

### Root Cause
- Known upstream regression in `CachyOS/proton-cachyos#369` affecting Proton-CachyOS `11.0-20261203` and `11.0-20261204`.

### Diagnosis
```bash
# Check CompatToolMapping warning and active guard note
steam-auto-run --doctor
SAP_NO_CACHE=1 steam-auto-run --dry-run 2073850
```
On affected versions, `steam-auto-run` emits a guard notice: `AppID 2073850 (#369) guard: XWayland defaulted on Proton-CachyOS ...`.

### Fix
- **Wayland-only default (v4.1.2+):** `sap` strictly keeps native Wayland active across automatic launches and all recovery stages. Legacy `default_xwayland_when_affected` rule flags for `2073850` (`CachyOS/proton-cachyos#369`) are ignored at launch.
- **Update Proton-CachyOS:** Keep Proton-CachyOS up to date to receive upstream `winewayland.drv` fixes.
- **One-shot diagnostic override (A/B testing only):**
  ```text
  PROTON_ENABLE_WAYLAND=0 sap run %command%
  ```

---

## 3. RDNA 3 `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` vs `PROTON_FSR4_MODEL`

### Symptom
- Selecting an explicit integer FSR 4 model (`int8`, `int8_lite`, or `int8_rdna2`) on an AMD RDNA 3 GPU does not take effect, or falls back to an unintended shader path.

### Root Cause
- Tracked in `CachyOS/proton-cachyos#364`: `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` overrides explicit `int8*` model selections on RDNA 3.

### Diagnosis
```bash
# Verify FSR 4 variables and DXIL_SPIRV_CONFIG in the resolved launch environment
PROTON_FSR4_MODEL=int8_lite SAP_NO_CACHE=1 steam-auto-run --dry-run <APPID>
```

### Fix
- **Automatic stripping:** When `PROTON_FSR4_UPGRADE=1` or `PROTON_FSR4_RDNA3_UPGRADE=1` is active on RDNA 3 and you explicitly choose `int8`, `int8_lite`, or `int8_rdna2` via `PROTON_FSR4_MODEL` or `FSR4_MODEL`, `steam-auto-run` automatically strips the conflicting `wmma_rdna3_workaround` token from `DXIL_SPIRV_CONFIG` (leaving any other tokens intact).
- **Explicit launch example:**
  ```text
  PROTON_FSR4_UPGRADE=1 PROTON_FSR4_RDNA3_UPGRADE=1 PROTON_FSR4_MODEL=int8_lite steam-auto-run %command%
  ```
- Valid model values are `fp8`, `int8`, `int8_lite`, and `int8_rdna2`. Invalid values are automatically unset.

---

## 4. `Hunt: Showdown 1896` (`594650`) Compatibility, Audio & Sharpening

### Symptom
- EAC launch failures or Wayland focus/input lockups under `proton-cachyos*`.
- Hollow or doubled directional audio cues ("double-HRTF").
- Uncertainty about using `vkBasalt` sharpening with anti-cheat active.

### Root Cause
- **Proton / EAC compatibility:** `594650` stays on native Wayland under SAP v4.1.3's Wayland-only zero-throttle policy with conservative EAC-safe defaults (`USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, `RADV_EXPERIMENTAL` unset, `VKD3D_CONFIG=no_descriptor_heap`, `LOW_LATENCY_LAYER=0`, `USE_BLEEDING_EDGE=0`, `USE_AFMF=0`, `USE_MLFG=0`, `USE_OPTISCALER=0`).
- **Built-in binaural audio:** Hunt: Showdown 1896 ships **CrySpatial** built-in binaural audio. Enabling Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1` / `WINE_SPATIAL_SOUND=1`) on top causes double-HRTF distortion.
- **Anti-cheat post-processing caveat:** Post-processing layers such as ReShade/vkBasalt carry Crytek/EAC policy caveats, so sharpening stays off (`USE_SHARPEN=0`) by default on `594650`.

### Diagnosis
```bash
# Checks Steam config/config.vdf CompatToolMapping for AppID 594650
steam-auto-run --doctor

# Confirm active per-title guardrails and audio state
SAP_NO_CACHE=1 steam-auto-run --dry-run 594650
```

### Fix
- **Select Valve Proton:** In Steam **Properties > Compatibility** for `594650`, select Valve's **Proton 11.0-2** or **Proton Hotfix** instead of `proton-cachyos*`.
- **Keep spatial sound disabled:** Leave `USE_SPATIAL_SOUND=0` for `594650` so CrySpatial handles binaural positioning alone (normal parametric EQ does not conflict with CrySpatial).
- **Optional sharpening opt-in (at your own risk):** To opt in to the denoised `dls:cas` preset (`sharp-taa.conf`, `depthCapture = off`, no gamma/tonemap filters):
  ```text
  SHARPEN=1 SHARPEN_PRESET=sharp-taa steam-auto-run %command%
  ```
  Note the explicit guard warning emitted by `steam-auto-run` regarding the Crytek/EAC ReShade caveat.

---

## 5. `vkBasalt` Toggle Key, Wayland Input & `depthCapture`

### Symptom
- Pressing `Home` does not toggle `vkBasalt`, or toggling fails inside a native Wayland game window.
- Depth-based artifacts, crashes, or anti-cheat/Vulkan validation issues when `vkBasalt` is enabled.

### Root Cause
- Stock presets installed by `steam-auto-profiler` default to `toggleKey = Pause` (avoiding collisions with `Home`, which is frequently bound by overlays or launchers).
- `vkBasalt`'s runtime key polling targets X11/XWayland windows; under native `winewayland.drv`, runtime hotkey toggling may not register, so `enableOnLaunch = True` ensures the preset applies cleanly from startup.
- Depth buffer capture (`depthCapture = on`) is a known source of instability and overhead (tracked in `vkBasalt` issue `#251`), so all six stock presets disable it.

### Diagnosis
```bash
# Inspect your active preset configuration
grep -E '^(effects|depthCapture|enableOnLaunch|toggleKey)' ~/.config/vkBasalt/presets/sharp-taa.conf
```

### Fix
- **Customize the toggle key during install:**
  ```bash
  VKBASALT_TOGGLE_KEY=Insert ./install.sh
  ```
  (Or edit `toggleKey = <Key>` directly in `~/.config/vkBasalt/presets/<preset>.conf`.)
- **On native Wayland:** Rely on `enableOnLaunch = True` (already set in all six stock presets: `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`). If you need interactive live toggling, launch that specific game under `XWAYLAND=1`.
- **Keep `depthCapture = off`:** Do not re-enable `depthCapture = on` on Vulkan/Proton titles affected by `#251`.

---

## 6. KDE Plasma 6 `SDR brightness` vs `Peak brightness` (HDR)

### Symptom
- HDR games look washed out, overly dim, or blindingly bright on the desktop after launching or exiting a game with `DXVK_HDR=1`.
- Desktop HDR does not turn on automatically when launching a Wayland HDR title.

### Root Cause
- In KDE Plasma 6 Display Configuration, **SDR brightness** controls only the white level of sRGB/SDR content (desktop windows, browsers, Steam UI), whereas **Peak brightness** reports the display's HDR metadata ceiling (in nits) to games and compositors. Setting SDR brightness too high washes out desktop contrast; confusing it with Peak brightness causes clipped highlights in games.
- **Decoupled desktop HDR switching (v4.1.2+):** `AUTO_HDR_SWITCH=0|1` (default `0`) controls ONLY whether `kscreen-doctor` toggles desktop HDR on launch/exit; it NEVER blocks `DXVK_HDR=1` when desktop HDR is already enabled. Use `HDR_MODE=auto|on|off` (default `auto`) or `DXVK_NO_HDR=1` to control per-game HDR.
- **Cross-game ~56 FPS capping diagnostics (v4.1.3+):** SAP protects `machine.db` from headless display-probe poisoning (falling back to the last valid snapshot or `kwinoutputconfig.json`), skips automatic VRR capping on unprobed `0x0` displays, demotes both `PROTON_DXVK_LOWLATENCY` / `DXVK_FRAME_PACE=low-latency-vrr` and `PROTON_VKD3D_LOWLATENCY` to explicit opt-in (`USE_DXVK_LOWLATENCY=1`, `USE_VKD3D_LOWLATENCY=1`), and supports `VRR_CAP=0` / `VRR_CAP=off`, `SAP_MINIMAL=1`, and `sap bench bisect <APPID>` (including `--preset hdr-on-vs-off`). Run `sap doctor` for the full Perf / Wayland Refresh Audit.

### Diagnosis
```bash
# Check active output, HDR state, SDR brightness, and peak brightness metadata
kscreen-doctor -o

# Check whether AUTO_HDR_SWITCH and DXVK_HDR are active for a title
SAP_NO_CACHE=1 steam-auto-run --dry-run <APPID>
```

### Fix
- **Calibrate both sliders separately** in KDE Plasma 6 System Settings > Display & Monitor: set **Peak brightness** to your monitor's true HDR capability and **SDR brightness** to a comfortable desktop luminance (commonly 200–350 nits depending on ambient lighting).
- **Control automatic switching per game or globally:**
  - Default automatic toggle + SDR restore on exit: `AUTO_HDR_SWITCH=1 DXVK_HDR=1` (no-op if HDR is already enabled).
  - Opt out of automatic desktop HDR switching while keeping HDR flags: `AUTO_HDR_SWITCH=0 steam-auto-run %command%`.
  - Disable HDR entirely for a specific title: `DXVK_NO_HDR=1 steam-auto-run %command%`.

---

## 7. PipeWire Virtual PEQ Sink Detection & `capture.props` Tagging

### Symptom
- Headphone 3D spatial audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`) does not activate automatically when routing through a PipeWire virtual parametric EQ (`filter-chain`) sink.
- `steam-auto-run --doctor` prints an `[INFO]` hint about missing headphone metadata on a virtual sink.

### Root Cause
- `winepipewire.drv` reads `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) directly from the PipeWire sink node. Virtual `filter-chain` sinks without explicit metadata appear generic rather than as headphones.
- Although `steam-auto-detect` traces downstream filter-chain targets (`target.object`, `node.link-group`, `pw-dump` links, and `pw-link -l`) to identify headphone parents, tagging `capture.props` directly is the cleanest and most reliable solution for both `steam-auto-profiler` and Wine.

### Diagnosis
```bash
# Inspect detected default sink, form factor, virtual status, and parent tracing
steam-auto-detect --audio-info

# Full system readiness check including PipeWire tagging hints
steam-auto-run --doctor
```

### Fix
- Add standard PipeWire properties inside your virtual headphone sink's `capture.props` block (typically under `~/.config/pipewire/pipewire.conf.d/`):
  ```ini
  capture.props = {
      device.form-factor = "headphone"
      device.icon-name   = "audio-headphones"
  }
  ```
- Restart the PipeWire user stack:
  ```bash
  systemctl --user restart pipewire pipewire-pulse wireplumber
  ```
- **Avoid double-HRTF:** Parametric EQ (PEQ) is fully compatible with HRTF and can stay active. Do **not** stack external PipeWire SOFA spatializers on top of Proton-CachyOS Steam Audio, and keep `USE_SPATIAL_SOUND=0` on titles with built-in binaural engines (for example, `594650` CrySpatial).

---

## 8. OpenXR / XRizer Flatscreen Leakage

### Symptom
- Launching a regular flatscreen game attempts to open SteamVR/WiVRn/OpenXR, stalls during startup, or crashes with an XRizer FFI panic when no headset is connected.
- VR games fail to locate the active OpenXR runtime.

### Root Cause
- Inherited environment variables (`XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PROTON_VR_RUNTIME`) or an existing `~/.config/openvr/openvrpaths.vrpath` can cause flatscreen Proton games to initialize OpenVR/XRizer even when no OpenXR runtime is active.
- A broken or dangling `~/.config/openxr/1/active_runtime.json` symlink prevents VR launchers (`vr-run`) and OpenXR clients from locating the runtime cleanly.

### Diagnosis
```bash
# Check for broken OpenXR runtime symlink
ls -l ~/.config/openxr/1/active_runtime.json

# Verify flatscreen OpenXR/OpenVR isolation
SAP_NO_CACHE=1 steam-auto-run --dry-run <NON_VR_APPID>

# Preview VR runtime probing without starting a game
vr-run --dry-run
```

### Fix
- **Flatscreen isolation (automatic):** For non-VR launches, `steam-auto-run` automatically unsets `XR_RUNTIME_JSON`, `VR_OVERRIDE`, and `PROTON_VR_RUNTIME`, and exports `VR_PATHREG_OVERRIDE=""` for Proton launches so Proton's `setup_openvr_paths()` returns cleanly without reading `openvrpaths.vrpath` (preventing XRizer FFI panics).
- **Broken OpenXR symlink:** Point `~/.config/openxr/1/active_runtime.json` back to your valid runtime manifest (or remove the broken symlink so `vr-run` can probe available WiVRn/OpenXR manifests dynamically).
- **VR titles:** Always launch VR titles with `vr-run %command%` rather than `steam-auto-run %command%`.

---

## 9. `steam-net-boost` `SUDO_USER` / `visudo` & QoS Errors

### Symptom
- `./install.sh --with-net-boost` refuses to generate a sudoers rule with:
  `Refusing to generate .../steam-net-boost for root; run ./install.sh --with-net-boost as your regular user (without sudo).`
- `steam-net-boost` exits with `Invalid network interface` or fails to change EEE settings on a virtual/USB/wireless NIC.

### Root Cause
- Running the entire installer under `sudo` can lose the target user identity or risk generating a rule for `root`. `install.sh` explicitly rejects `root` and stages the sudoers file with `mktemp`, sets mode `0440`, and validates it with `visudo -cf` before installing atomically.
- `steam-net-boost` validates interface names strictly against `/sys/class/net/<iface>` (rejecting path traversal or invalid characters). Some NICs do not expose Energy-Efficient Ethernet (EEE) controls via `ethtool`, which is harmless and handled gracefully.

### Diagnosis
```bash
# Unprivileged read-only check of interface QoS, CAKE detection, and refcount
steam-net-boost status
steam-net-boost status <IFACE>

# Inspect the active root qdisc hierarchy
tc qdisc show
```

### Fix
- **Install correctly as a regular user (without `sudo`):**
  ```bash
  ./install.sh --with-net-boost
  ```
  `install.sh` invokes `sudo` only for the validated `visudo -cf` check and installation into `/usr/local/bin`, `/usr/local/share/steam-auto-profiler/rules.json`, and the sudoers drop-in (`0440`, `root:root`).
- **Non-EEE NICs:** `ethtool --show-eee` returning `unknown` is safe; `steam-net-boost` ignores failed `ethtool --set-eee` calls and does not abort launch.
- **Static CAKE and HTB + CAKE preservation:** If `wan-cake-shaper.service`, `cake-shaper.service`, a static root CAKE qdisc, or an HTB + leaf CAKE hierarchy is active, `steam-net-boost` leaves your qdisc, `txqueuelen`, and EEE configuration untouched.

---

## 10. `machine.db` Refresh & Self-Healing Recovery

### Symptom
- Outdated GPU/audio/game classification appears after changing hardware, switching audio outputs, updating Proton, or editing Steam manifests.
- A game is stuck in Stage 1/2/3 self-healing safe mode after crashes that are now resolved.
- You need a sanitized diagnostic report to attach to a bug report without leaking personal paths or IDs.

### Root Cause
- In **SAP v4.0.0 (100% Pure Blood)**, `sap` maintains a 16-table SQLite v2 knowledge base at `$XDG_STATE_HOME/steam-auto-profiler/machine.db`, combining local fingerprint-gated state (`fp_pacman`, `fp_driver`, `fp_proton`, `fp_games`, `fp_audio`), SIMD PE/ELF `game_intel`, `bench_runs`, read-only `storage_prefixes`, and `ETag`-cached external catalogs (`sap db sync --online`).
- `sap doctor` additionally checks KDE HDR headroom (`SDR brightness` vs effective `Peak brightness`), LACT `"VR"` power profile presence, OpenAL Soft user config vs PipeWire sink form-factor drift, and online catalog freshness.
- Escalating 3-stage self-healing persists per-AppID recovery flags in `machine.db` (`recovery_states` table) and auto-expires when Mesa or Proton upgrades (or after 30 days).

### Diagnosis
```bash
# Force a full refresh of machine.db and inspect what changed
sap db sync --force
sap db diff

# Bypass cached lookups for a single preview
SAP_NO_CACHE=1 steam-auto-run --dry-run <APPID>

# Inspect active recovery stage and decision trace
steam-auto-run --explain <APPID>
steam-auto-run --last-log <APPID>
```

### Fix
- **Reset a single game's saved profile and recovery state:**
  ```bash
  steam-auto-run --reset <APPID>
  ```
- **Run a readiness audit and clean stale user-space files:**
  ```bash
  steam-auto-run --doctor --clean-stale
  ```
- **Export a privacy-safe diagnostic report** (automatically runs with `SAP_NO_CACHE=1` and redacts home paths, usernames, hostnames, SteamID64 values, `userdata/<id>`, emails, local IPs, MAC addresses, and personal PipeWire sink names):
  ```bash
  steam-auto-run --export-diag <APPID> --output diag.txt
  # Include VR runtime preview as well:
  steam-auto-run --export-diag <APPID> --vr --output diag.txt
  ```
  Always skim `diag.txt` before attaching it publicly to a GitHub issue.
