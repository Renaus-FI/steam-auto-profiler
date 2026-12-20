# Steam Auto-Profiler Benutzerhandbuch

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Dieses Handbuch beschreibt die vollständige Installation, die stille Zero-Touch-Startorchestrierung für Flatscreen- und VR-Spiele im offiziellen Steam-Launcher, die native Wayland- und PipeWire-Sitzungsintegration, das Kontrollzentrum `steam-auto-ui`, die Bibliothekssynchronisierung (`localconfig.vdf`), Benchmarking, das Wayland+HDR-Routing für den Steam Controller 2026, Low-Latency-First-Standardwerte (mit optionaler Frame Generation über `MLFG=1` / `AFMF=1`), das deklarative Register `share/rules.json`, den selbstinvalidierenden 3-Schichten-Cache (`SAP_NO_CACHE=1`), kopfhörerexklusives 3D-Raumklang-Audio, RDNA-4-Stabilitätsschutzregeln, abgestimmte entrauschte `dls:cas`-`vkBasalt`-Presets, den Proton-CachyOS-`-llvm`-Toolchain-Kanal, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, automatisches KDE Plasma 6 HDR, die selbstheilende 3-stufige Schnellabsturz-Wiederherstellung mit automatischem Ablauf, die automatische Bereinigung des Mesa-Shader-Caches, `CONSERVATIVE=1` als Opt-out sowie die Fehlerbehebung für **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler ist ein schlanker Bash/Python-Launcher samt Kontrollzentrum für Linux, der eine Steam-AppID (oder eine Non-Steam-Verknüpfung) prüft, ein kontextbewusstes Profil mit strengen Treiber-, Upscaler- und Anti-Cheat-Schutzmechanismen anwendet und anschließend den bestehenden Spielbefehl startet. Es bündelt oder injiziert niemals eine Drittanbieter-Proton-Runtime.

---

## Voraussetzungen

- Linux-Desktop-Sitzung (KDE Plasma 6 / Wayland, GNOME, wlroots oder X11), Bash 5+, Python 3.10+, Steam sowie Standard-Systemwerkzeuge.
- Optionale native GUI für das Kontrollzentrum: `PyQt6` oder `PySide6` (fällt automatisch auf die abhängigkeitsfreie `curses`-TUI aus der Python-Standardbibliothek zurück).
- Optionale Vorab-Checklisten-Dialoge vor dem Spielstart: `kdialog` oder `zenity`.
- Optionales stilles Frametime-Benchmarking: `mangohud`.
- Optionaler Sitzungs-Netzwerkhelfer: `tc`, `ip` und `ethtool` (`sudo` wird nur während der Installation mit `--with-net-boost` benötigt).

---

## Installation & Aktualisierungen

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` kopiert alle acht ausführbaren Dateien (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` und `steam-auto-proton-update`) nach `~/.local/bin`, installiert das gemeinsame deklarative Register `share/rules.json` nach `~/.local/share/steam-auto-profiler/rules.json`, richtet den Desktop-Eintrag (`~/.local/share/applications/steam-auto-profiler.desktop`) ein, erstellt `~/.config/steam-auto-profiler/profiles` und fügt alle sechs entrauschten `dls:cas`-vkBasalt-Presets hinzu (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, mit `depthCapture = off`, `enableOnLaunch = True` und Standardtaste `VKBASALT_TOGGLE_KEY=Pause`). Stelle sicher, dass `~/.local/bin` in `PATH` enthalten ist.

Optionale Installations-Flags lassen sich frei kombinieren:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: installiert `/usr/local/bin/steam-net-boost` (sowie Systemkopien der übrigen Skripte), `/usr/local/share/steam-auto-profiler/rules.json` und eine eng begrenzte, passwortlose `sudoers`-Regel für `steam-net-boost`.
- `--compat-cachy-run`: entfernt eine veraltete `/usr/local/bin/cachy-run.bak` und installiert einen Weiterleitungs-Shim `/usr/local/bin/cachy-run` auf `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): installiert und aktiviert den systemd-Benutzer-Watcher `steam-auto-profiler-sync.path` samt zugehörigem Oneshot-Dienst für alle erkannten Steam-Bibliotheken.
- `--with-proton-updater`: installiert und aktiviert den täglichen systemd-Benutzer-Timer `steam-auto-proton-update.timer` für Proton-CachyOS-SLR-Builds (`gcc` oder `--toolchain llvm`).
- `--with-steam-controller`: installiert `/etc/udev/rules.d/61-steam-controller-2026.rules` für den Steam Controller 2026 (`Triton`/`Proteus`) und den Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) mit einheitlichen `ACTION!="remove"`-`uaccess`/`uucp`-Berechtigungen für `usb`, `hidraw` und `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` (`ModemManager`-Ausschluss) sowie deaktiviertem USB-Selective-Suspend für minimale Latenz (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: installiert `/usr/local/bin/steam-auto-clean-shaders` und `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, der bei jedem `Upgrade` von `mesa`, `mesa-git`, `lib32-mesa` oder `lib32-mesa-git` ausgelöst wird und veraltete Shader-Caches automatisch entfernt.
- `--with-completions`: installiert Shell-Vervollständigungen für `bash`, `zsh` und `fish` für alle acht Befehle in den XDG-Benutzerverzeichnissen (oder in `/usr/share/...` zusammen mit `--system`).
- `--with-man`: installiert `man(1)`-Handbuchseiten für alle acht Befehle unter `~/.local/share/man/man1/` (oder `/usr/share/man/man1/` zusammen mit `--system`).
- `--system`: installiert optionale Vervollständigungen und Handbuchseiten systemweit unter `/usr/share/...` statt in Benutzer-XDG-Verzeichnissen.
- `--uninstall`: entfernt installierte Binärdateien, `rules.json`, Desktop-Eintrag, optionale Vervollständigungen/Handbuchseiten, Netzwerkhelfer/sudoers-Regel, Steam-Controller-udev-Regeln, Mesa-Pacman-Hook, Kompatibilitäts-Shim und systemd-Benutzereinheiten.

Zum Aktualisieren eines vorhandenen Klons:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Systembereitschaft vor dem Synchronisieren von Spielen prüfen:

```bash
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale   # Veraltete Cache- und Wiederherstellungsdateien bereinigen
```

---

## End-to-End-Startpipeline

1. **AppID-Auflösung:** Prüft `SteamAppId`, `STEAM_COMPAT_APP_ID` und danach `GAMEID` (entfernt ein etwaiges `umu-`-Präfix für Lutris/Heroic/UMU).
2. **Bibliotheks- & Verknüpfungserkennung:** `steam-auto-detect` durchsucht Steam-Stammverzeichnisse und sekundäre Bibliotheken aus `libraryfolders.vdf`, liest `appmanifest_<APPID>.acf` oder greift schreibgeschützt auf binäre `userdata/*/config/shortcuts.vdf` zurück und führt anschließend ein Single-Pass-`find` bis zu einer Tiefe von 10 Ebenen aus (unter Auslassung von `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Fünfstufige Klassifizierungsrangfolge:**
   - **1. `competitive-anticheat`:** Bekannte kompetitive AppID oder erkannte Anti-Cheat-Runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE usw.). Deaktiviert OptiScaler, MLFG, vkBasalt und asynchrones DXVK; aktiviert Low-Latency und Sitzungs-Netzwerk-QoS.
   - **2. `vr`:** Erkannte `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` oder `vr-run`/`-vr`-Verknüpfungs-Flags. Exportiert `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modulares FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Aktiviert das treiberseitige FSR4-Upgrade (`PROTON_FSR4_UPGRADE=1` bzw. `PROTON_FSR4_RDNA3_UPGRADE=1` auf AMD RDNA 3).
   - **4. `legacy-upscaler`:** Ältere DLSS- (`nvngx_dlss*.dll`), XeSS- (`libxess*.dll`), Streamline- (`sl.interposer.dll`) oder FSR-2/3.0-DLLs. Setzt `AUTO_OPTISCALER=1` und befüllt die Hinweise in `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Sicheres natives Wine-Wayland-Profil mit Low-Latency-VRR.
4. **VRR-Bildwiederholraten-Begrenzung:** Ein explizites `VRR_CAP=<fps>` hat immer Vorrang (`VRR_CAP=0` deaktiviert die Begrenzung). Andernfalls wird die aktive Bildschirmfrequenz über `kscreen-doctor` (KDE Plasma 6 aktiver `*`-Modus oder klassisches `Hz`), `wlr-randr` oder `xrandr` ermittelt und standardmäßig 1:1 angewendet (`240 FPS` bei 240 Hz). Mit `VRR_MINUS_MARGIN=1` wird die optionale VRR-Sicherheitsreserve von `-6%` aktiviert (`hz * 94 / 100`, z. B. `225 FPS` bei 240 Hz). In Gamescope-Sitzungen werden DXVK/VKD3D-Limits weggelassen, sofern `VRR_CAP` nicht explizit gesetzt ist.
5. **Schutzmechanismen gegen Konflikte (Mutual-Exclusion):**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` wird erzwungen, sobald `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` oder `USE_OPTISCALER=1` aktiv ist (verhindert doppeltes Nachschärfen und HDR10-Clipping). Die sechs mitgelieferten entrauschten `dls:cas`-Presets (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) setzen standardmäßig `depthCapture = off`, `enableOnLaunch = True` und `VKBASALT_TOGGLE_KEY=Pause`. Auf `AppID 594650` kann `SHARPEN=1` optional gesetzt werden – prüfe zuvor jedoch die Crytek-/EAC-Richtlinien für Post-Processing-Layer von Drittanbietern.
   - **MLFG + Low-Latency / VRR-Caps:** `MLFG=1` (`USE_MLFG=1`) exportiert `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, entfernt `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` sowie `DXVK_FRAME_PACE` und exportiert auf AMD RDNA 3 `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Wenn `USE_MLFG=0` und ein VRR-Cap aktiv ist, wird `DXVK_FRAME_PACE=low-latency-vrr` exportiert.
   - **Low-Latency-First- & Smart-Defaults-Matrix (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, 3-Schichten-Cache):**
     - **Gemeinsames deklaratives Register & 3-Schichten-Cache:** Gemeinsame GPU-PCI-IDs, Anti-Cheat-AppIDs, ausgemusterte und verwaltete Proton-Variablensätze (`retired_proton_vars`), vkBasalt-Preset-Namen sowie AppID-Schutzregeln liegen zentral in `share/rules.json` (mit Fail-Open-Inline-Fallbacks). `steam-auto-detect` verwaltet einen selbstinvalidierenden 3-Schichten-Cache (`hw.env`, `audio.env`, `app-<APPID>.env`), der sich jederzeit mit `SAP_NO_CACHE=1` umgehen lässt.
     - **Treiber-Standardwerte für AMD RADV (sicher in ALLEN Klassen inkl. `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` standardmäßig auf RDNA 4 / Mesa 27 (`1` auf RDNA 3 ohne UE/Godot/Schutzregel; Opt-in über `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD bei `USE_MLFG=0` -> natives `VK_AMD_anti_lag` in Mesa 26.3+/27.0 mit `ENABLE_LAYER_MESA_ANTI_LAG=0`) sowie `USE_VK_VIDEO_DECODE=1` (AMD -> dedupliziertes `RADV_EXPERIMENTAL=video_decode`). Experimentelle RDNA-4-Compute-Flags (`hic,bfloat16,msrtss`) bleiben per Opt-in hinter `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge Standard (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Standardmäßig bei Proton-Titeln ohne Anti-Cheat aktiv (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, außerhalb geschützter Titel). Exportiert `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` allgemein / `200` kompetitiv; nicht-überschreibender `DXVK_CONFIG`-Merge für `DXVK_LOW_LATENCY_OFFSET` und `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` auf RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` auf RDNA 3 mit Proton-CachyOS), optionales `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; entfernt automatisch widersprüchliches `wmma_rdna3_workaround` gemäß `#364`), automatisches `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` auf Kopfhörer-PipeWire-Sinks, `PROTON_NATIVE_AGS=1` auf AMD, `PROTON_USE_WOW64=1` (`wow64`) und `WAYLANDDRV_RAWINPUT=1` (**nur** wenn `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` und Steam-Controller-Modus `off`). Hart gesperrt (`=0`) bei `competitive-anticheat`, `AppID 594650` und nativen Linux-Spielen. Ältere GPUs ohne Anti-Cheat mit Vulkan <1.3 wählen automatisch `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) enthält eine versionsbewusste XWayland-Schutzregel für Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Reflex -> Anti-Lag 2 Layer (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Auf RDNA 4 standardmäßig deaktiviert (`LOW_LATENCY_LAYER=0`, upstream `Korthos-Software/low_latency_layer#39`) sowie immer dann, wenn `PROTON_VKD3D_LOWLATENCY=1` aktiv ist; aktiviert sich automatisch nur bei älteren AMD-Titeln ohne Anti-Cheat mit `sl.reflex.dll`, `sl.interposer.dll` oder `nvngx_dlss*.dll`, wenn dies sicher ist. Hart gesperrt (`=0`) bei `MLFG=1`, `competitive-anticheat` und nativen Linux-Spielen.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` auf AMD RDNA 3/4 `legacy-upscaler`):** Aktiviert automatisch `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) auf AMD-RDNA-3/4-Proton-Titeln ohne Anti-Cheat, die DLSS/XeSS/FSR-2-DLLs ohne natives FSR 3.1+ mitliefern, und schließt `USE_AFMF=1` (`DISABLE_AFMF=1`) gegenseitig aus. Hart deaktiviert bei `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` und nativem Linux; jederzeit abwählbar über `OPTISCALER=0`, `USE_OPTISCALER=0` oder `CONSERVATIVE=1`.
     - **Unreal Engine 4/5 & RDNA-4-Compute-Ring-Schutz (`AUTO_ENGINE_UE=1`):** Erkennt UE4/UE5-Strukturen (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), setzt auf AMD RADV standardmäßig `USE_TRANSFER_QUEUE=0` und `USE_BLEEDING_EDGE=0` (behält `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` und sichere `VKD3D_CONFIG`-Werte bei) und wendet dedizierte RDNA-4-Compute-Ring-Schutzregeln auf Forza Horizon 6 (`2483190`) sowie Deep Rock Galactic (`548430`) an.
     - **Low-Latency-First Frame Generation (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` Standard):** Sowohl `MLFG` als auch das Userspace-Layer `afmf-linux` (`VK_LAYER_AFMF`, umgebungsgesteuert über `enable_environment: {"AFMF_ENABLE": "1"}`) bleiben standardmäßig deaktiviert, damit die DX11/DX12-Low-Latency-Steuerung (`PROTON_DXVK_LOWLATENCY=1` und `PROTON_VKD3D_LOWLATENCY=1`) aktiv bleibt. Wird auf einem Titel ohne Anti-Cheat und ohne VR explizit `AFMF=1` / `USE_AFMF=1` gewählt, exportiert `steam-auto-run` `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (sowie `AFMF_GAMESCOPE=1` unter Gamescope), deaktiviert `PROTON_VKD3D_LOWLATENCY`, halbiert `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` auf `floor(VRR_CAP / 2)` (z. B. `120 FPS` Basis bei 240 Hz VRR), lässt natives RADV Anti-Lag aktiv, schließt `MLFG=1` aus und sperrt `DISABLE_AFMF=1` fest bei `competitive-anticheat`, `AppID 594650`, `vr` und `vr-run`.
     - **Explizites `=0`-Opt-out, `CONSERVATIVE=1` & Profilvererbung:** Jedes Kürzel (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) oder jeder `.env`-Schlüssel (`USE_*=0`) überschreibt die Smart-Defaults sauber; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) deaktiviert alle experimentellen Standardwerte auf einmal; ältere `.env`-Dateien ohne neue Schlüssel erben aktuelle Standardwerte automatisch.
     - **Natives Wayland-Overlay & PipeWire-Sitzungsrouting:**
       - **Live-Laden von `environment.d/*.conf`:** `steam-auto-run` und `steam-auto-detect` lesen sichere Sitzungsschlüssel (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) aus `$XDG_CONFIG_HOME/environment.d/*.conf` mit fester Rangfolge (`Aufrufer-Env > Spiel-.env > environment.d > Smart Defaults`).
       - **Richtlinie für den offiziellen Steam-Launcher:** Hält natives `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) sowie dynamisches `PROTON_DISCORD_BRIDGE=1` (automatisch aktiv bei erkanntem Discord-/Vesktop-/Equibop-IPC-Socket oder -Prozess; über `SAP_DISCORD_IPC=0|1` überschreibbar) aktiv. Bewahrt ein geerbtes `MESA_SHADER_CACHE_MAX_SIZE` (Standard `16G` nur falls ungesetzt), bereinigt die in `share/rules.json` (`retired_proton_vars`) geführten ausgemusterten Debug-/Legacy-Variablen und hält `LD_PRELOAD` standardmäßig sauber (`KEEP_OVERLAY=1` erhält das Valve-Overlay unter nativem Wayland; `NO_OVERLAY=1` deaktiviert es).
     - **Stille Zero-Touch-Starts & XWayland-SDL-Isolation:** `NO_GUI=1` ist Standard, sodass Spiele ohne gespeicherte `.env`-Datei sofort ohne störende `kdialog`/`zenity`-Dialoge starten (Opt-in über `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` oder `steam-auto-ui`). Bei `USE_XWAYLAND=1` werden sowohl `SDL_VIDEODRIVER=x11` als auch `SDL_VIDEO_DRIVER=x11` explizit gesetzt, damit kein geerbtes `SDL_VIDEO_DRIVER=wayland` in XWayland-Titel wie `AppID 594650` einsickert.
   - **Hunt: Showdown 1896 (`AppID 594650`) Schutzregel:** Erzwingt `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` und `USE_NET_OPT=1` ohne Konflikt mit `USE_STEAM_CONTROLLER`. Sowohl `steam-auto-run --doctor` als auch `steam-auto-ui` prüfen `CompatToolMapping` in `config/config.vdf` für `594650` und warnen, falls der Eintrag fehlt oder auf `proton-cachyos*` zeigt (empfohlen: Valves `Proton 11.0-2` oder `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (Standard): erkennt Valve-2026-Hardware (`28de:{1302,1303,1304,1305,1005,1007}`) über `/sys/bus/usb/devices/*` und `/sys/class/hidraw/*` (inkl. BLE) und wählt `wayland-hdr` unter Wayland (bzw. `xwayland` unter X11).
     - `wayland-hdr`: bewahrt natives `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) ohne erzwungenen `LD_PRELOAD`-Overlay-Overhead, unterdrückt `WAYLANDDRV_RAWINPUT`, exportiert `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (ohne `sdlinput`), startet einen Hintergrund-Watcher für `steam steam://forceinputappid/<APPID>` (~3s + ~8s Bestätigung), überwacht `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (entprellt >= 2s) für Reconnects nach Standby und stellt im gemeinsamen `EXIT`/`INT`/`TERM`-Trap das Desktop-Layout wieder her (`steam://forceinputappid/413080`, danach `0`).
     - `xwayland`: Fallback mit `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (ohne `sdlinput`) für Engines, die XWayland Steam Input benötigen.
     - `off` (`0`): deaktiviert alle Steam-Controller-Routing-Overrides. Das ältere `USE_STEAM_CONTROLLER=1` wird auf `wayland-hdr` (Wayland) bzw. `xwayland` (X11) abgebildet.
   - **Modernes DX12 + Safe DX12:** Exportiert `PROTON_NATIVE_AGS=1` auf AMD sowie `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, wenn `USE_SAFEDX12=0` (setzt bei `SAFEDX12=1` `VKD3D_CONFIG=dxr12` und lässt `vkd3dbindlesstb` weg).
6. **Compat-Token-Zuordnung & Bereinigung ausgemusterter Flags:** Verwaltete Funktionen werden ohne Überschreiben vorhandener Benutzerwerte sowohl an `PROTON_ADD_CONFIG` als auch an `STEAM_COMPAT_CONFIG` angehängt: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Ausgemusterte Proton-/Wine-Variablen aus dem Register `share/rules.json` (`retired_proton_vars`) werden beim Start automatisch bereinigt und von `steam-auto-sync --sanitize` entfernt.
7. **Automatisches KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` standardmäßig unter Wayland):** Wird automatisch für Starts ohne XWayland und ohne Gamescope aktiviert, sobald `kscreen-doctor` verfügbar und `DXVK_HDR=1` (oder `USE_HDR=1`) gesetzt ist. Prüft den primären aktiven Ausgang via `kscreen-doctor -o`: Ist HDR bereits aktiv, erfolgt ein flackerfreier No-op; ist es deaktiviert, wird HDR vor dem Start eingeschaltet und im gemeinsamen `EXIT`/`INT`/`TERM`-Trap wieder auf SDR zurückgesetzt. Opt-out über `AUTO_HDR_SWITCH=0` oder `DXVK_NO_HDR=1`.
8. **Stilles Frametime-Benchmarking (`BENCH=1`):** Startet MangoHud im verdeckten CSV-Modus (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), wertet die Frametimes nach Beendigung aus, hängt `Avg FPS`, `1% Low FPS` und `P99 (ms)` an `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` an und entfernt temporäre CSV-Dateien.
9. **Stille, eskalierende 3-stufige Selbstheilungs-Wiederherstellung:** Erkennt sowohl schnelle bzw. verzögerte Abstürze (`< 60s` mit Exit-Code ungleich Null, konfigurierbar über `SAP_CRASH_THRESHOLD_SEC`, sodass auch Verzögerungen durch UE4 `CrashReportClient.exe` erfasst werden) ALS AUCH Kernel-`amdgpu`-GPU-Hangs / Ring-Timeouts (`journalctl`), Wine/Proton-Segfault-Coredumps (`coredumpctl`) sowie `CrashReportClient`-/`VkResult`-/`EXCEPTION_ACCESS_VIOLATION`-Signaturen (selbst wenn Steams `reaper`/`proton`-Wrapper `exit_code=0` zurückgibt). Eskaliert pro AppID deterministisch (sichtbar in `--inspect` und `steam-auto-sync --report`):
   - **Absturz 1 -> Stufe 1 (`SAFE_LAYERS`):** War beim Absturz eine der experimentellen Stufe-1-Funktionen (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) aktiv, werden `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0` und `USE_VK_VIDEO_DECODE=0` gespeichert, die Steam-Shader-Caches des Spiels (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) geleert und `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` in `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state` vermerkt. Waren alle sechs Flags bereits `0`, wird Stufe 1 übersprungen und direkt zu Stufe 2 eskaliert.
   - **Absturz 2 -> Stufe 2 (`CONSERVATIVE_XWAYLAND`):** Eskaliert auf `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` und `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Absturz 3+ -> Stufe 3 (`SAFE_BASELINE`):** Speichert `USE_SAFE_BASELINE=1` und reduziert optionale Proton-/DXVK-/VKD3D-Overrides auf minimale, saubere Proton-Standardwerte (`RECOVERY_STAGE=3`).
   - Nach einer fehlerfreien Sitzung (`>= 120s`, `exit_code=0`, keine Absturzsignale) wird der Absturzzähler automatisch zurückgesetzt, während das funktionierende `.env`-Wiederherstellungsprofil **erhalten bleibt**. Wiederherstellungsdateien laufen nach einem Proton- oder Mesa-Upgrade sowie nach >30 Tagen automatisch ab und werden in `recovery-archive/` archiviert. Mit `steam-auto-run --reset <APPID>` (oder **Reset Profile** in `steam-auto-ui`) werden sowohl `.env`-Profil als auch Wiederherstellungsstatus gelöscht. Die Wiederherstellung des Desktop-Layouts für den Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) läuft bei jedem Absturz bedingungslos im `EXIT`-Trap.
10. **Scheduler- & Netzwerk-Lebenszyklus:** Läuft über `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (nur wenn `ananicy-cpp.service` inaktiv ist) -> direkte Ausführung, optional mit `PRIME=1` (`prime-run`). Bei `USE_NET_OPT=1` führt `steam-net-boost` referenzgezähltes `on`/`off` mit `flock` aus und bewahrt dabei statische Root-CAKE- sowie HTB + Leaf-CAKE-Hierarchien.

---

## Einheitliches Kontrollzentrum (`steam-auto-ui`)

Starte `steam-auto-ui` über das Anwendungsmenü, via `steam-auto-run --ui` oder direkt:

```bash
steam-auto-ui                 # Erkennt automatisch Qt6-GUI (PyQt6/PySide6) oder curses-TUI
steam-auto-ui --gui           # Erzwingt das native Qt6-GUI-Fenster
steam-auto-ui --tui           # Erzwingt die stdlib-curses-TUI (funktioniert über SSH)
steam-auto-ui --lang fi       # Start mit expliziter UI-Sprache (27 Sprachen unterstützt)
steam-auto-ui --check         # Headless-Selbstprüfung (gibt JSON-Diagnose aus)
```

`steam-auto-ui` erkennt die System-Locale automatisch über `LC_ALL` / `LC_MESSAGES` / `LANG` und bietet in der Qt6-GUI ein Live-Sprachauswahl-Dropdown (sowie das Tastenkürzel `L` in der `curses`-TUI), um zur Laufzeit ohne Neustart zwischen allen 27 Sprachen zu wechseln.

### Fünf synchronisierte Ansichten

1. **Spiele & Profile:** Filterbare Tabelle aller Steam-Titel und schreibgeschützter Non-Steam-`shortcuts.vdf`-Einträge (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Upscaler-SDK-Badge (`AUTO_UPSCALER_INFO`), Vorbefüllung mit Smart-Defaults und Live-Validierung gegenseitiger Ausschlüsse über alle 18 Profilsteuerungen (inkl. `AFMF Frame Generation (afmf-linux)` mit automatischer Sperre/Tooltip bei `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` und dem 4-Modi-Wähler `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 Schnell-Presets (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), eine entprellte Live-Vorschau **Resolved Effective Env** (über `steam-auto-run --dry-run` ohne Schreibzugriff auf die Festplatte samt aktiven `Guard:`-Hinweisen), `Dry-Run Preview`, Sprungschaltfläche zu `Benchmarks` und `Reset Profile`.
2. **System & Telemetrie:** Nicht-blockierende Live-Anzeige von `steam-auto-run --doctor`, `scxctl get` / `sched_ext`-Status, installierten Stack-Versionen (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), Shader-Cache-Belegung (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), git/AUR-Downgrade-Warnungen aus `/var/log/pacman.log`, GPU-VRAM/Auslastung/Temperatur, `tc -s qdisc` LAN- (`10:`) vs. WAN- (`20:`/root) Durchsatz und `av_delay` sowie `vr-mode status`.
3. **Bibliothekssynchronisierung:** Live-Warnbanner für laufendes Steam plus Ein-Klick-Aktionen für `--report`, `--sanitize --dry-run`, `--sanitize` (bei laufendem Steam gesperrt) und `--migrate-cachy-run`.
4. **Protokolle & Wiederherstellung:** Durchsuche `last-launch.log` und `last-<APPID>.log`, prüfe `crash_hint`-Warnungen und aktiviere per Klick den Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Filterbare Vergleichstabelle der Frametime-Messungen aus `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR-Orchestrierung (`vr-run`)

Setze in Steam unter **Eigenschaften > Allgemein > Startoptionen** für VR-Titel:

```text
vr-run %command%
```

- Bereinigt geerbte Flatscreen-Überschreibungen (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) und exportiert explizit `DISABLE_AFMF=1`.
- Wählt über `MESA_VK_DEVICE_SELECT` automatisch die dedizierte GPU mit dem größten VRAM und setzt auf AMD-GPUs `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`.
- Ermittelt dynamisch WiVRn- und xrizer-OpenXR/OpenVR-Pfade (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) und konfiguriert `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` sowie `LD_LIBRARY_PATH`, ohne explizite Benutzerwerte zu überschreiben.
- Führt referenzgezähltes `vr-mode on` / `vr-mode off` in `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (mit `flock`) aus, sofern `vr-mode` installiert ist (`VR_AUTO_MODE=0` deaktiviert dies).
- Nutzt dieselbe `ananicy-cpp`-bewusste Scheduler-Kette (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> direktes `exec`).
- Aufgelöste Variablen jederzeit vorab prüfen mit `vr-run --dry-run`.

`steam-auto-run` umgeht SteamVR (`250820`) und `-vr`/`--vr`-Starts automatisch, und `steam-auto-sync` weist VR-Titeln automatisch `vr-run %command%` zu und behält es bei.

---

## Steam-Bibliothekssynchronisierung (`steam-auto-sync`)

Schließe Steam vollständig, bevor in `localconfig.vdf` geschrieben wird:

```bash
steam-auto-sync --report              # Schreibgeschütztes Audit von Bibliothek + shortcuts.vdf
steam-auto-sync --print-library-paths # Alle erkannten Steam-Bibliotheken anzeigen
steam-auto-sync --dry-run             # Änderungen vorab anzeigen
steam-auto-sync                       # steam-auto-run / vr-run eintragen
steam-auto-sync --sanitize --dry-run  # Bereinigung veralteter Flags vorab anzeigen
steam-auto-sync --sanitize            # Veraltete/ausgemusterte Flags bereinigen (Alias: --clean)
steam-auto-sync --migrate-cachy-run   # Alte cachy-run-Profile migrieren
steam-auto-sync --remove              # steam-auto-run-Wrapper entfernen
```

- Zeitgestempelte Sicherungen `localconfig.vdf.bak.*` werden über `--keep-backups N` automatisch bereinigt (Standard `10`; `0` behält alle).
- Schließe einzelne AppIDs aus, indem du sie zeilenweise (`#`-Kommentare erlaubt) in `~/.config/steam-auto-profiler/ignore_appids.txt` einträgst.
- Der systemd-Auto-Sync-Watcher (`./install.sh --with-auto-sync` oder `steam-auto-sync --install-systemd`) führt bei Änderungen an Steam-Manifesten `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` aus.

---

## CLI- & Profilreferenz

### Befehle

| Zweck | Befehl |
| --- | --- |
| Systembereitschaft prüfen | `steam-auto-run --doctor` (Alias `--check-system`) |
| Veraltete Zustands-/Cache-Dateien bereinigen | `steam-auto-run --doctor --clean-stale` |
| Diagnosepaket exportieren | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam-Input-Layout erneut anwenden | `steam-auto-run --reapply-input <APPID\|0>` |
| Kontrollzentrum starten (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` oder `steam-auto-run --ui` |
| Spiel inspizieren (lesbar) | `steam-auto-run --inspect APPID` |
| Spiel inspizieren (JSON) | `steam-auto-detect --inspect --json APPID` |
| Profil interaktiv neu konfigurieren | `steam-auto-run --configure APPID` |
| Aufgelöste Startumgebung anzeigen (Text / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Gespeichertes Profil zurücksetzen | `steam-auto-run --reset APPID` |
| Gespeicherte Profile auflisten | `steam-auto-run --list-profiles` |
| Letztes Startprotokoll anzeigen | `steam-auto-run --last-log [APPID]` |
| VR-Startumgebung vorab anzeigen | `vr-run --dry-run` |
| Mesa-/Steam-Shader-Caches bereinigen | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS-SLR-Toolchain & Updates | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Netzwerkhelfer prüfen (schreibgeschützt) | `steam-net-boost status [IFACE]` |

### Proton-CachyOS-SLR-Updater & `-llvm`-Toolchain

`steam-auto-proton-update` verwaltet Proton-CachyOS-SLR-Installationen und unterstützt sowohl den Standard-`gcc`-Kanal als auch den experimentellen `-llvm`-Toolchain-Kanal:

```bash
steam-auto-proton-update --toolchain gcc          # Einmalig den Standard-GCC-Kanal nutzen
steam-auto-proton-update --toolchain llvm         # Einmalig den experimentellen LLVM-Kanal nutzen
steam-auto-proton-update --set-toolchain llvm     # Auswahl dauerhaft in proton-updater.conf speichern
steam-auto-proton-update --audit-contract         # Vertragskompatibilität von Flags/Runtime prüfen
```

### Gespeicherte `.env`-Profilschlüssel & Umgebungs-Overrides

Profildateien liegen unter `~/.config/steam-auto-profiler/profiles/<APPID>.env` und akzeptieren ein Allowlist-Format `KEY=VALUE` (Shell-Befehlssubstitutionen und unbekannte Schlüssel werden sicher ignoriert):

| `.env`-Schlüssel | Umgebungs-Override | Wirkung |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Erzwingt XWayland statt nativem Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Deaktiviert das treiberseitige FSR-4-Upgrade (Standard `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Optionale Frame Generation (Standard `0` für minimale Latenz); deaktiviert automatisch `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF und VRR-Caps |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Optionale `VK_LAYER_AFMF`-Frame-Generation (Standard `0` für minimale Latenz); deaktiviert `PROTON_VKD3D_LOWLATENCY`, halbiert das VRR-Cap; schließt `MLFG=1` aus; bei Anti-Cheat / `594650` / VR gesperrt |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler-Brücke (automatisch `1` auf AMD RDNA 3/4 `legacy-upscaler`; bei `competitive-anticheat` gesperrt) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Aktiviert vkBasalt-Nachschärfung (deaktiviert bei aktivem FSR 4 oder OptiScaler; auf `594650` optional mit Crytek-/EAC-Hinweis) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Lässt experimentelle `VKD3D_CONFIG`-Flags und das Token `vkd3dbindlesstb` weg |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktiviert Sitzungs-Netzwerk-QoS über `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Bevorzugt native SDL- / Steam-Input-Emulation |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Behält Steam-Overlay-`LD_PRELOAD` bei |
| `USE_CEF_FIX=1` | `CEF=1` | Hängt `--in-process-gpu` für CEF-Launcher an |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Deaktiviert NTSync für ältere Titel |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Deaktiviert Fenstermanager-Dekorationen |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Benutzerdefiniertes DXVK/VKD3D-FPS-Limit (`0` deaktiviert das Limit) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Wendet `-6%` Spielraum zur Monitor-Refresh-Rate an (z. B. `225 FPS` bei 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Erlaubt Tastenkürzel-Inhibition unter Wine Wayland (Standard `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` Opt-out) | Aktiviert KDE Plasma 6 HDR beim Start automatisch und stellt beim Beenden SDR wieder her (Standard `1` unter Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA-Queue `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (Standard `0` auf RDNA 4 / Mesa 27, `1` auf RDNA 3 ohne UE/Godot/Schutzregel) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Kopfhörerexklusives 3D-Raumklang-Audio (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, Token `spatialsound`) via PipeWire-Metadaten & Filter-Chain-Verfolgung; `0` auf Lautsprechern & Titeln mit eigenem Binaural-Audio (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Optionales, nicht-überschreibendes OpenAL-Soft-HRTF über gecachtes `ALSOFT_CONF` (Standard `0`; behält `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12-Pacing-Offset in µs (Standard `150` allgemein, `200` bei `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Optionaler vorzeichenbehafteter µs-Offset, nicht-überschreibend in `DXVK_CONFIG` zusammengeführt (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Optionale Einstellung für `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Explizite FSR-4-Modellauswahl (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); entfernt widersprüchliches `wmma_rdna3_workaround` auf RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Natives RADV-`VK_AMD_anti_lag` ab Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; Standard `1` auf AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (Standard `0` auf RDNA 4 / `#39` und bei aktivem `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa-27.0-Vulkan-Videodekodierung über `RADV_EXPERIMENTAL=video_decode` (Standard `1` auf AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra-Bleeding-Edge-Stack (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; Standard `1` ohne Anti-Cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt-in für experimentelles RDNA-4-`RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (Standard `0` zum Schutz vor GPU-Hangs) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Wählt vkBasalt-Preset (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Umgeht den selbstinvalidierenden Hardware-/Audio-/App-Cache in `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Master-Opt-out für alle experimentellen Standardwerte (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steuert Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` erhält Wayland+HDR + `forceinputappid` & Reconnect-Watcher |
| — | `BENCH=1`, `BENCH_DURATION=60` | Führt einen stillen MangoHud-CSV-Benchmark aus und speichert eine JSON-Zusammenfassung |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Stiller Start ist Standard (`NO_GUI=1`); `FORCE_GUI=1` oder `NO_GUI=0` öffnet die `kdialog`/`zenity`-Checkliste |
| — | `FSR_HUD=1` | Exportiert HUD-Indikatorvariablen für FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Hängt `-vulkan` an / umschließt den Start mit `prime-run` |
| — | `GAMEID=umu-<appid>` | Löst UMU- / Lutris- / Heroic-AppIDs auf |

### Kopfhörerexklusives 3D-Raumklang-Audio & virtuelle PipeWire-Sinks

- **Richtlinie:** `steam-auto-profiler` aktiviert Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, Compat-Token `spatialsound`) **ausschließlich** auf Kopfhörer-/Headset-Ausgängen. Lautsprecher bleiben auf `0`.
- **Markierung virtueller PEQ-/Filter-Chain-Sinks:** `winepipewire.drv` liest `device.form-factor` (`PW_KEY_DEVICE_FORM_FACTOR`) direkt vom PipeWire-Node. Ergänze folgende Standard-Metadaten in `capture.props` deines virtuellen Kopfhörer-Sinks (danach `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Fehlen diese Angaben, verfolgt `steam-auto-detect` die nachgelagerten Filter-Chain-Ziele (`target.object`, `node.link-group`, `pw-dump`-Links, `pw-link -l`), und `steam-auto-run --doctor` gibt einen `[INFO]`-Hinweis zur Markierung aus.
- **Kein doppeltes HRTF:** Lege keine externen PipeWire-SOFA-Spatializer über Steam Audio / Windows Sonic und belasse `USE_SPATIAL_SOUND=0` bei Titeln mit integriertem Binaural-Audio (z. B. `594650` CrySpatial). Parametrischer Equalizer (PEQ) steht **nicht** im Konflikt mit HRTF und bleibt aktiv.

---

## Lutris, Heroic, Faugus & UMU

- **Lutris:** Erweiterte Optionen aktivieren, `proton-cachyos-slr` (oder deinen Proton-Build) wählen, Lutris-Runtime deaktivieren, Systembibliotheken bevorzugen und als Befehlspräfix `steam-auto-run` eintragen.
- **Heroic / Faugus:** `proton-cachyos-slr` auswählen und `steam-auto-run` als Wrapper/Befehlspräfix hinzufügen.
- **UMU / Protonfixes:** Bei Bedarf `PROTON_VERB=waitforexitandrun` und `GAMEID=umu-<appid>` exportieren.

---

## Fehlerbehebung

- **Schnellabsturz unter Wayland oder DX12:** Öffne **Protokolle & Wiederherstellung** in `steam-auto-ui` (oder führe `steam-auto-run --last-log APPID` aus) und aktiviere den Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), oder starte mit `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Anti-Cheat-Titel starten nicht:** Verwende `proton-cachyos-slr` (Steam Linux Runtime) und prüfe mit `steam-auto-run --doctor` EAC v2, `/dev/ntsync` und `vm.max_map_count`.
- **Steam setzt Startoptionen zurück:** Beende Steam vollständig, bevor du `steam-auto-sync` oder `steam-auto-sync --sanitize` ausführst.
- **Verhalten des Steam-Overlays unter Wayland:** Standardmäßig hält `steam-auto-run` `LD_PRELOAD` unter nativem Wayland sauber; setze pro Spiel `KEEP_OVERLAY=1`, falls Valves Overlay erhalten bleiben soll (`XWAYLAND=1` nur als manueller Fallback). Geordnete `SIGTERM`-Übergänge (`exit_code=143`) mehrstufiger Launcher (etwa Battle.net bei Overwatch 2) lösen keine falschen Stufe-1/2-Sperren aus.
- **Falsches oder fehlendes VRR-Limit:** Setze `VRR_CAP=<fps>` explizit, `VRR_CAP=0` zum Deaktivieren oder `VRR_MINUS_MARGIN=1` für `-6%` Reserve. Unter Gamescope exportiert nur ein explizites `VRR_CAP` DXVK/VKD3D-Limits.
- **Netzwerk-QoS prüfen:** Führe `steam-net-boost status` aus (unprivilegiert, schreibgeschützt). Installiere den Root-Helfer mit `./install.sh --with-net-boost`, wenn automatisches Sitzungs-QoS gewünscht ist.

---

Weitere Details findest du in [ARCHITECTURE.md](../../ARCHITECTURE.md), diagnostizierte Lösungen in [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), häufige Fragen in [FAQ.md](../../FAQ.md), das englische Original im [English User Guide](../../USER_GUIDE.md) und alle 27 Sprachversionen im [i18n Index](../README.md).
