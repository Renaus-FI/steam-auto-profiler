# Guida utente di Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Questa guida copre l'installazione completa, l'orchestrazione silenziosa senza intervento dei lanci su schermo piatto e VR nel launcher ufficiale di Steam, l'integrazione nativa Wayland e PipeWire, il Centro di controllo `steam-auto-ui`, la sincronizzazione della libreria (`localconfig.vdf`), il benchmarking, il routing Wayland+HDR dello Steam Controller 2026, i valori predefiniti Low-Latency-First (frame generation opzionale tramite `MLFG=1` / `AFMF=1`), il registro dichiarativo `share/rules.json`, la cache autoinvalidante a 3 livelli (`SAP_NO_CACHE=1`), l'audio spaziale 3D solo per cuffie, le protezioni di stabilità RDNA 4, i preset `vkBasalt` `dls:cas` denoise, il canale toolchain `-llvm` di Proton-CachyOS, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, HDR automatico KDE Plasma 6, l'auto-ripristino intelligente a 3 fasi dopo crash rapidi con scadenza automatica, la pulizia automatica della shader cache Mesa, l'opt-out `CONSERVATIVE=1` e la risoluzione dei problemi per **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler è un launcher e centro di controllo leggero in Bash/Python per Linux che analizza uno Steam AppID (o un collegamento Non-Steam), applica un profilo consapevole del contesto con protezioni rigorose per driver, upscaler e anti-cheat e avvia il comando di gioco esistente. Non include né inietta mai un runtime Proton di terze parti.

---

## Requisiti

- Sessione desktop Linux (KDE Plasma 6 / Wayland, GNOME, wlroots o X11), Bash 5+, Python 3.10+, Steam e utility di sistema standard.
- GUI nativa opzionale per il Centro di controllo: `PyQt6` o `PySide6` (ripiega automaticamente sulla TUI `curses` della libreria standard senza dipendenze).
- Finestre di dialogo opzionali per la checklist pre-lancio: `kdialog` o `zenity`.
- Benchmarking silenzioso opzionale del frametime: `mangohud`.
- Helper di rete di sessione opzionale: `tc`, `ip` ed `ethtool` (`sudo` è richiesto solo durante l'installazione con `--with-net-boost`).

---

## Installazione e aggiornamenti

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` copia tutti e otto gli eseguibili (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` e `steam-auto-proton-update`) in `~/.local/bin`, installa il registro dichiarativo condiviso `share/rules.json` in `~/.local/share/steam-auto-profiler/rules.json`, installa il lanciatore desktop (`~/.local/share/applications/steam-auto-profiler.desktop`), crea `~/.config/steam-auto-profiler/profiles` e aggiunge tutti e sei i preset `vkBasalt` `dls:cas` denoise (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, con `depthCapture = off`, `enableOnLaunch = True` e tasto predefinito `VKBASALT_TOGGLE_KEY=Pause`). Assicurati che `~/.local/bin` sia nel `PATH`.

I flag opzionali dell'installer possono essere combinati:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: installa `/usr/local/bin/steam-net-boost` (più copie di sistema degli altri script), `/usr/local/share/steam-auto-profiler/rules.json` e una regola `sudoers` strettamente circoscritta senza password per `steam-net-boost`.
- `--compat-cachy-run`: rimuove eventuali `/usr/local/bin/cachy-run.bak` obsoleti e installa uno shim di inoltro `/usr/local/bin/cachy-run` verso `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): installa e abilita il watcher utente systemd `steam-auto-profiler-sync.path` e il relativo servizio `oneshot` su tutte le librerie Steam rilevate.
- `--with-proton-updater`: installa e abilita il timer giornaliero utente systemd `steam-auto-proton-update.timer` per le build Proton-CachyOS SLR (`gcc` o `--toolchain llvm`).
- `--with-steam-controller`: installa `/etc/udev/rules.d/61-steam-controller-2026.rules` per Steam Controller 2026 (`Triton`/`Proteus`) e Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) con permessi coerenti `ACTION!="remove"` `uaccess`/`uucp` su `usb`, `hidraw` e `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` (ignorato da `ModemManager`) e sospensione selettiva USB disattivata per latenza minima (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: installa `/usr/local/bin/steam-auto-clean-shaders` e `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, attivato in caso di `Upgrade` di `mesa`, `mesa-git`, `lib32-mesa` e `lib32-mesa-git` per pulire automaticamente le shader cache obsolete.
- `--with-completions`: installa i completamenti `bash`, `zsh` e `fish` per tutti e otto i comandi nelle directory XDG utente (o in `/usr/share/...` insieme a `--system`).
- `--with-man`: installa le pagine `man(1)` per tutti e otto i comandi in `~/.local/share/man/man1/` (o in `/usr/share/man/man1/` insieme a `--system`).
- `--system`: installa i completamenti e le pagine man opzionali in `/usr/share/...` anziché nelle directory XDG utente.
- `--uninstall`: rimuove i binari installati, `rules.json`, la voce desktop, completamenti/pagine man opzionali, helper di rete/regola sudoers, regole udev dello Steam Controller, hook pacman di Mesa, shim di compatibilità e unità utente systemd.

Per aggiornare un repository già clonato:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Verifica lo stato del sistema prima di sincronizzare i giochi:

```bash
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale   # Pulisce cache e stati di ripristino obsoleti
```

---

## Pipeline di lancio end-to-end

1. **Risoluzione AppID:** Controlla `SteamAppId`, `STEAM_COMPAT_APP_ID`, poi `GAMEID` (rimuovendo l'eventuale prefisso `umu-` per Lutris/Heroic/UMU).
2. **Rilevamento di librerie e collegamenti:** `steam-auto-detect` esamina le radici Steam e le librerie secondarie in `libraryfolders.vdf`, legge `appmanifest_<APPID>.acf` oppure ripiega in sola lettura sul file binario `userdata/*/config/shortcuts.vdf`, quindi esegue un `find` a passaggio singolo fino a 10 livelli di profondità (escludendo `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Priorità di classificazione a cinque livelli:**
   - **1. `competitive-anticheat`:** AppID competitivo noto o runtime anti-cheat rilevato (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE, ecc.). Disattiva OptiScaler, MLFG, vkBasalt e DXVK asincrono; abilita bassa latenza e QoS di rete di sessione.
   - **2. `vr`:** Rilevamento di `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` o flag `vr-run`/`-vr` nel collegamento. Esporta `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** FidelityFX SDK 3.1+ modulare (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Abilita l'upgrade FSR4 a livello di driver (`PROTON_FSR4_UPGRADE=1` o `PROTON_FSR4_RDNA3_UPGRADE=1` su AMD RDNA 3).
   - **4. `legacy-upscaler`:** DLL legacy DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) o FSR 2/3.0. Imposta `AUTO_OPTISCALER=1` e popola le indicazioni in `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Profilo sicuro Wine Wayland nativo + VRR a bassa latenza.
4. **Limitazione frequenza di aggiornamento VRR:** Un `VRR_CAP=<fps>` esplicito prevale sempre (`VRR_CAP=0` disattiva il limite). Altrimenti la frequenza attiva del display viene rilevata tramite `kscreen-doctor` (modalità attiva `*` di KDE Plasma 6 o `Hz` legacy), `wlr-randr` o `xrandr` e applicata 1:1 per impostazione predefinita (`240 FPS` su 240 Hz). Abilita `VRR_MINUS_MARGIN=1` per il margine di sicurezza VRR opzionale del `-6%` (`hz * 94 / 100`, ad es. `225 FPS` su 240 Hz). Nelle sessioni Gamescope i limiti DXVK/VKD3D vengono omessi salvo `VRR_CAP` esplicito.
5. **Protezioni di mutua esclusione:**
   - **FSR 4 / OptiScaler + vkBasalt:** Viene imposto `ENABLE_VKBASALT=0` ogni volta che `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` o `USE_OPTISCALER=1` è attivo (evita doppio sharpening e clipping HDR10). I sei preset `dls:cas` denoise (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) usano `depthCapture = off`, `enableOnLaunch = True` e `VKBASALT_TOGGLE_KEY=Pause`. Su `AppID 594650` è possibile abilitare `SHARPEN=1` come opzione, tenendo conto dell'avvertenza Crytek/EAC sui layer di post-processing di terze parti.
   - **MLFG + Bassa latenza / Limiti VRR:** `MLFG=1` (`USE_MLFG=1`) esporta `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, rimuove `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` e `DXVK_FRAME_PACE`, ed esporta `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` su AMD RDNA 3. Quando `USE_MLFG=0` e il limite VRR è attivo, viene esportato `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Matrice Low-Latency-First e Smart Defaults (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, cache a 3 livelli):**
     - **Registro dichiarativo condiviso e cache a 3 livelli:** PCI ID GPU comuni, AppID anti-cheat, elenchi di variabili Proton ritirate/gestite (`retired_proton_vars`), nomi dei preset vkBasalt e protezioni per AppID risiedono in `share/rules.json` (con fallback integrati fail-open). `steam-auto-detect` gestisce una cache autoinvalidante a 3 livelli (`hw.env`, `audio.env`, `app-<APPID>.env`), aggirabile in qualsiasi momento con `SAP_NO_CACHE=1`.
     - **Predefiniti driver AMD RADV (sicuri su TUTTE le classi inclusa `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` per impostazione predefinita su RDNA 4 / Mesa 27 (`1` su RDNA 3 senza UE/Godot/protezioni; opt-in con `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD con `USE_MLFG=0` -> `VK_AMD_anti_lag` nativo di Mesa 26.3+/27.0 con `ENABLE_LAYER_MESA_ANTI_LAG=0`) e `USE_VK_VIDEO_DECODE=1` (AMD -> `RADV_EXPERIMENTAL=video_decode` deduplicato). I flag sperimentali di calcolo RDNA 4 (`hic,bfloat16,msrtss`) restano opzionali dietro `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge predefinito (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Attivo per impostazione predefinita sui titoli Proton senza anti-cheat (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, esclusi i titoli protetti). Esporta `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` generale / `200` competitivo; merge non distruttivo in `DXVK_CONFIG` per `DXVK_LOW_LATENCY_OFFSET` e `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` su RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` su RDNA 3 con Proton-CachyOS), selettore opzionale `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, che rimuove automaticamente `wmma_rdna3_workaround` in conflitto secondo `#364`), `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` automatici sui sink PipeWire per cuffie, `PROTON_NATIVE_AGS=1` su AMD, `PROTON_USE_WOW64=1` (`wow64`) e `WAYLANDDRV_RAWINPUT=1` (esportato **solo** se `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` e modalità Steam Controller `off`). Bloccato (`=0`) in `competitive-anticheat`, `AppID 594650` e giochi Linux nativi. Le GPU legacy Vulkan <1.3 senza anti-cheat selezionano automaticamente `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) include una protezione XWayland consapevole della versione per Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Layer Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Disattivato per impostazione predefinita (`LOW_LATENCY_LAYER=0`) su RDNA 4 (upstream `Korthos-Software/low_latency_layer#39`) e ogni volta che `PROTON_VKD3D_LOWLATENCY=1` è attivo; si attiva automaticamente solo su vecchi titoli AMD senza anti-cheat con `sl.reflex.dll`, `sl.interposer.dll` o `nvngx_dlss*.dll` quando sicuro. Bloccato (`=0`) con `MLFG=1`, in `competitive-anticheat` e su Linux nativo.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` su AMD RDNA 3/4 `legacy-upscaler`):** Attiva automaticamente `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) sui titoli Proton AMD RDNA 3/4 senza anti-cheat dotati di DLL DLSS/XeSS/FSR 2 senza FSR 3.1+ nativo, escludendo mutuamente `USE_AFMF=1` (`DISABLE_AFMF=1`). Disabilitato forzatamente su `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` e Linux nativo; disattivabile con `OPTISCALER=0`, `USE_OPTISCALER=0` o `CONSERVATIVE=1`.
     - **Protezioni Unreal Engine 4/5 e compute ring RDNA 4 (`AUTO_ENGINE_UE=1`):** Riconosce layout UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), imposta `USE_TRANSFER_QUEUE=0` e `USE_BLEEDING_EDGE=0` per impostazione predefinita su AMD RADV (mantenendo `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` e impostazioni sicure di `VKD3D_CONFIG`) e applica protezioni dedicate per blocchi del compute ring RDNA 4 a Forza Horizon 6 (`2483190`) e Deep Rock Galactic (`548430`).
     - **Frame Generation Low-Latency-First (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` predefiniti):** Sia `MLFG` sia il layer user-space `afmf-linux` (`VK_LAYER_AFMF`, controllato da `enable_environment: {"AFMF_ENABLE": "1"}`) restano disattivati per impostazione predefinita affinché `PROTON_DXVK_LOWLATENCY=1` e `PROTON_VKD3D_LOWLATENCY=1` rimangano attivi. Abilitando esplicitamente `AFMF=1` / `USE_AFMF=1` su un titolo senza anti-cheat né VR, `steam-auto-run` esporta `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` sotto Gamescope, disattiva `PROTON_VKD3D_LOWLATENCY`, dimezza `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` a `floor(VRR_CAP / 2)` (es. `120 FPS` base su 240 Hz VRR), mantiene attivo RADV Anti-Lag nativo, esclude `MLFG=1` e blocca `DISABLE_AFMF=1` su `competitive-anticheat`, `AppID 594650`, `vr` e `vr-run`.
     - **Opt-out esplicito `=0`, `CONSERVATIVE=1` ed ereditarietà del profilo:** Qualsiasi scorciatoia (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) o chiave `.env` (`USE_*=0`) sovrascrive in modo pulito i valori intelligenti; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) disattiva in blocco tutti i predefiniti sperimentali; i vecchi file `.env` privi delle nuove chiavi ereditano automaticamente i valori correnti.
     - **Overlay nativo Wayland e routing di sessione PipeWire:**
       - **Caricamento live di `environment.d/*.conf`:** `steam-auto-run` e `steam-auto-detect` leggono chiavi di sessione sicure (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) da `$XDG_CONFIG_HOME/environment.d/*.conf` con priorità rigorosa (`Env chiamante > .env del gioco > environment.d > Smart Defaults`).
       - **Policy del launcher ufficiale Steam:** Mantiene attivi `winewayland.drv` nativo + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) e `PROTON_DISCORD_BRIDGE=1` dinamico (attivato quando rileva un socket IPC o processo Discord/Vesktop/Equibop; sovrascrivibile con `SAP_DISCORD_IPC=0|1`). Preserva `MESA_SHADER_CACHE_MAX_SIZE` ereditato (`16G` solo se non impostato), elimina le variabili ritirate elencate in `share/rules.json` (`retired_proton_vars`) e mantiene `LD_PRELOAD` pulito per impostazione predefinita (`KEEP_OVERLAY=1` preserva l'overlay Valve su Wayland nativo; `NO_OVERLAY=1` lo disattiva).
     - **Lanci silenziosi Zero-Touch e isolamento SDL XWayland:** `NO_GUI=1` è predefinito così i giochi privi di `.env` salvato si avviano subito senza dialoghi `kdialog`/`zenity` (opt-in tramite `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` o `steam-auto-ui`). Con `USE_XWAYLAND=1`, sia `SDL_VIDEODRIVER=x11` sia `SDL_VIDEO_DRIVER=x11` vengono esportati esplicitamente per evitare che `SDL_VIDEO_DRIVER=wayland` trapeli in titoli XWayland come `AppID 594650`.
   - **Protezione di compatibilità Hunt: Showdown 1896 (`AppID 594650`):** Impone `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` e `USE_NET_OPT=1` senza conflitti con `USE_STEAM_CONTROLLER`. Sia `steam-auto-run --doctor` sia `steam-auto-ui` controllano `CompatToolMapping` in `config/config.vdf` per `594650` e segnalano se non è impostato o punta a `proton-cachyos*` (consigliando `Proton 11.0-2` o `Proton Hotfix` di Valve).
   - **Steam Controller 2026 e Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (predefinito): rileva hardware Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) tramite `/sys/bus/usb/devices/*` e `/sys/class/hidraw/*` (BLE incluso) e seleziona `wayland-hdr` su sessioni Wayland (o `xwayland` su X11).
     - `wayland-hdr`: preserva `winewayland.drv` nativo + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) senza sovraccarico `LD_PRELOAD` forzato, sopprime `WAYLANDDRV_RAWINPUT`, esporta `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omettendo `sdlinput`), avvia un watcher in background che applica `steam steam://forceinputappid/<APPID>` (~3s + ~8s di conferma), monitora `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounce >= 2s) per le riconnessioni e ripristina il layout desktop (`steam://forceinputappid/413080` poi `0`) nel trap unificato `EXIT`/`INT`/`TERM`.
     - `xwayland`: fallback che forza `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omettendo `sdlinput`) per motori che richiedono Steam Input sotto XWayland.
     - `off` (`0`): disattiva tutti gli override di routing dello Steam Controller. Il legacy `USE_STEAM_CONTROLLER=1` viene mappato su `wayland-hdr` su Wayland o `xwayland` su X11.
   - **DX12 moderno + Safe DX12:** Esporta `PROTON_NATIVE_AGS=1` su AMD e `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` quando `USE_SAFEDX12=0` (imposta `VKD3D_CONFIG=dxr12` e omette `vkd3dbindlesstb` quando `SAFEDX12=1`).
6. **Mappatura dei token di compatibilità e pulizia delle variabili ritirate:** Le funzionalità gestite vengono aggiunte senza sovrascrivere i valori esistenti dell'utente sia in `PROTON_ADD_CONFIG` sia in `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Le variabili Proton/Wine ritirate elencate in `share/rules.json` (`retired_proton_vars`) vengono rimosse all'avvio ed eliminate durante `steam-auto-sync --sanitize`.
7. **HDR automatico KDE Plasma 6 (`AUTO_HDR_SWITCH=1` predefinito su Wayland):** Si attiva automaticamente per lanci senza XWayland né Gamescope quando `kscreen-doctor` è disponibile e `DXVK_HDR=1` (o `USE_HDR=1`). Interroga l'uscita principale abilitata tramite `kscreen-doctor -o`: se HDR è già attivo, non provoca sfarfallii; se è disattivato, lo abilita prima del lancio e ripristina SDR nel trap unificato `EXIT`/`INT`/`TERM`. Opt-out tramite `AUTO_HDR_SWITCH=0` o `DXVK_NO_HDR=1`.
8. **Benchmarking silenzioso del frametime (`BENCH=1`):** Avvia MangoHud in modalità CSV nascosta (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), elabora i frametime all'uscita, aggiunge `Avg FPS`, `1% Low FPS` e `P99 (ms)` in `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` e rimuove i CSV temporanei.
9. **Auto-ripristino silenzioso a 3 fasi dopo crash:** Intercetta sia i crash rapidi/ritardati (`< 60s` con uscita diversa da zero, configurabile via `SAP_CRASH_THRESHOLD_SEC` per includere i ritardi di `CrashReportClient.exe` su UE4) SIA blocchi GPU `amdgpu` / timeout di ring (`journalctl`), coredump Wine/Proton (`coredumpctl`) o firme `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (anche quando il wrapper `reaper`/`proton` di Steam restituisce `exit_code=0`). Escalation deterministica per AppID (visibile in `--inspect` e `steam-auto-sync --report`):
   - **Errore 1 -> Fase 1 (`SAFE_LAYERS`):** se era attiva almeno una funzione sperimentale della fase 1 (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), salva `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, pulisce le shader cache del gioco (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) e registra `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` in `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Se tutti e sei i flag erano già `0`, salta direttamente alla fase 2.
   - **Errore 2 -> Fase 2 (`CONSERVATIVE_XWAYLAND`):** scala a `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` e `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Errore 3+ -> Fase 3 (`SAFE_BASELINE`):** salva `USE_SAFE_BASELINE=1` e riduce gli override opzionali di Proton/DXVK/VKD3D ai valori minimi puliti (`RECOVERY_STAGE=3`).
   - Il contatore dei crash consecutivi si azzera automaticamente dopo una sessione pulita (`>= 120s`, `exit_code=0`, nessun segnale di errore) **preservando** il profilo `.env` funzionante. I file di stato scadono e vengono archiviati in `recovery-archive/` dopo un aggiornamento di Proton o Mesa o dopo >30 giorni. Usa `steam-auto-run --reset <APPID>` (o **Reset Profile** in `steam-auto-ui`) per azzerare entrambi. Il ripristino del layout desktop dello Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) viene eseguito sempre nel trap `EXIT`.
10. **Ciclo di vita dello scheduler e della rete:** Esegue tramite `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (solo se `ananicy-cpp.service` è inattivo) -> esecuzione diretta, con supporto opzionale per `PRIME=1` (`prime-run`). Se `USE_NET_OPT=1`, `steam-net-boost` esegue `on`/`off` con conteggio dei riferimenti e `flock`, preservando le gerarchie statiche root CAKE e HTB + leaf CAKE.

---

## Centro di controllo unificato (`steam-auto-ui`)

Avvia `steam-auto-ui` dal menu applicazioni del desktop, tramite `steam-auto-run --ui` o direttamente:

```bash
steam-auto-ui                 # Rileva automaticamente la GUI Qt6 (PyQt6/PySide6) o la TUI curses
steam-auto-ui --gui           # Forza la finestra GUI nativa Qt6
steam-auto-ui --tui           # Forza la TUI curses stdlib (funziona via SSH)
steam-auto-ui --lang fi       # Avvia con lingua interfaccia esplicita (27 lingue supportate)
steam-auto-ui --check         # Esegue autocontrollo headless (stampa diagnostica JSON)
```

`steam-auto-ui` rileva automaticamente la localizzazione di sistema da `LC_ALL` / `LC_MESSAGES` / `LANG` e offre un menu a discesa per la lingua in tempo reale nella GUI Qt6 (e il tasto rapido `L` nella TUI `curses`) per cambiare tra tutte le 27 lingue senza riavviare.

### Cinque viste sincronizzate

1. **Giochi e profili:** Tabella filtrabile dei titoli Steam e delle voci Non-Steam `shortcuts.vdf` in sola lettura (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), badge SDK upscaler (`AUTO_UPSCALER_INFO`), precompilazione con predefiniti intelligenti e validazione in tempo reale di mutua esclusione su tutti i 18 controlli profilo (inclusi `AFMF Frame Generation (afmf-linux)` con blocco/tooltip automatico su `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` e il selettore a 4 modalità `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 preset rapidi (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), pannello live **Resolved Effective Env** (esegue `steam-auto-run --dry-run` in memoria con avvisi `Guard:` senza scrivere su disco), `Dry-Run Preview`, pulsante rapido per `Benchmarks` e `Reset Profile`.
2. **Sistema e telemetria:** Lettura live non bloccante di `steam-auto-run --doctor`, stato `scxctl get` / `sched_ext`, versioni installate dello stack (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), utilizzo della shader cache (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), avvisi di downgrade git/AUR da `/var/log/pacman.log`, VRAM/utilizzo/temperatura GPU, throughput LAN (`10:`) vs WAN (`20:`/root) e `av_delay` da `tc -s qdisc`, e `vr-mode status`.
3. **Sincronizzazione libreria:** Banner live di controllo sullo stato di esecuzione di Steam più pulsanti con un clic per `--report`, `--sanitize --dry-run`, `--sanitize` (bloccato mentre Steam è aperto) e `--migrate-cachy-run`.
4. **Log e ripristino:** Consulta `last-launch.log` e `last-<APPID>.log`, controlla gli avvisi `crash_hint` e applica la Modalità Sicura con un clic (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Tabella comparativa filtrabile affiancata delle esecuzioni frametime `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orchestrazione VR (`vr-run`)

Imposta su Steam **Proprietà > Generali > Opzioni di avvio** per i titoli VR su:

```text
vr-run %command%
```

- Rimuove le sovrascritture ereditate per schermo piatto (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) ed esporta esplicitamente `DISABLE_AFMF=1`.
- Seleziona automaticamente la GPU dedicata con la maggiore VRAM tramite `MESA_VK_DEVICE_SELECT` e imposta `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` su GPU AMD.
- Rileva dinamicamente i percorsi OpenXR/OpenVR di WiVRn e xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) e configura `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` e `LD_LIBRARY_PATH` senza sovrascrivere override espliciti dell'utente.
- Gestisce `vr-mode on` / `vr-mode off` con conteggio riferimenti in `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (con `flock`) quando `vr-mode` è installato (`VR_AUTO_MODE=0` lo disattiva).
- Passa attraverso la stessa catena di scheduler compatibile con `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> `exec` diretto).
- Visualizza in anteprima le variabili risolte in qualsiasi momento con `vr-run --dry-run`.

`steam-auto-run` ignora automaticamente SteamVR (`250820`) e i lanci `-vr`/`--vr`, mentre `steam-auto-sync` assegna e preserva automaticamente `vr-run %command%` per i titoli VR.

---

## Sincronizzazione libreria Steam (`steam-auto-sync`)

Chiudi completamente Steam prima di scrivere su `localconfig.vdf`:

```bash
steam-auto-sync --report              # Audit in sola lettura della libreria + shortcuts.vdf
steam-auto-sync --print-library-paths # Mostra tutte le librerie Steam rilevate
steam-auto-sync --dry-run             # Anteprima delle modifiche
steam-auto-sync                       # Inietta steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Anteprima pulizia flag obsoleti
steam-auto-sync --sanitize            # Pulisce flag obsoleti/ritirati (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migra vecchi profili cachy-run
steam-auto-sync --remove              # Rimuove il wrapper steam-auto-run
```

- I backup con timestamp `localconfig.vdf.bak.*` vengono sfoltiti automaticamente tramite `--keep-backups N` (predefinito `10`; `0` li conserva tutti).
- Escludi specifici AppID elencandoli (uno per riga, commenti `#` consentiti) in `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Il watcher systemd di sincronizzazione automatica (`./install.sh --with-auto-sync` o `steam-auto-sync --install-systemd`) esegue `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` quando i manifesti di Steam cambiano.

---

## Riferimento CLI e profili

### Comandi

| Scopo | Comando |
| --- | --- |
| Audit di prontezza del sistema | `steam-auto-run --doctor` (alias `--check-system`) |
| Pulizia cache e stati obsoleti | `steam-auto-run --doctor --clean-stale` |
| Esporta pacchetto diagnostico | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Riapplica layout Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Avvia Centro di controllo (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` o `steam-auto-run --ui` |
| Ispeziona un gioco (leggibile) | `steam-auto-run --inspect APPID` |
| Ispeziona un gioco (JSON) | `steam-auto-detect --inspect --json APPID` |
| Riconfigura profilo interattivamente | `steam-auto-run --configure APPID` |
| Anteprima ambiente risolto (testo / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Ripristina profilo salvato | `steam-auto-run --reset APPID` |
| Elenca profili salvati | `steam-auto-run --list-profiles` |
| Mostra ultimo log di lancio | `steam-auto-run --last-log [APPID]` |
| Anteprima ambiente di lancio VR | `vr-run --dry-run` |
| Pulisci shader cache Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Gestione updater/toolchain Proton-CachyOS SLR | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Ispeziona helper di rete (sola lettura) | `steam-net-boost status [IFACE]` |

### Updater Proton-CachyOS SLR e toolchain `-llvm`

`steam-auto-proton-update` gestisce le installazioni Proton-CachyOS SLR e supporta sia il canale predefinito `gcc` sia il canale sperimentale `-llvm`:

```bash
steam-auto-proton-update --toolchain gcc          # Usa una tantum il canale GCC predefinito
steam-auto-proton-update --toolchain llvm         # Usa una tantum il canale sperimentale LLVM
steam-auto-proton-update --set-toolchain llvm     # Salva la scelta in proton-updater.conf
steam-auto-proton-update --audit-contract         # Verifica il contratto di compatibilità flag/runtime
```

### Chiavi profilo `.env` salvate e override di ambiente

I file di profilo si trovano in `~/.config/steam-auto-profiler/profiles/<APPID>.env` e accettano un formato `KEY=VALUE` con allowlist (le sostituzioni di comandi shell e le chiavi sconosciute vengono ignorate in sicurezza):

| Chiave `.env` | Variabile d'ambiente | Effetto |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Forza XWayland invece di Wine Wayland nativo |
| `USE_FSR4=0` | `FSR4=0` | Disattiva l'upgrade FSR 4 a livello di driver (predefinito `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Frame generation opzionale (`0` predefinito per latenza minima); disattiva `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF e limiti VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Frame generation `VK_LAYER_AFMF` opzionale (`0` predefinito); disattiva `PROTON_VKD3D_LOWLATENCY`, dimezza il limite VRR; esclude `MLFG=1`; bloccata su anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Bridge OptiScaler (`1` auto su AMD RDNA 3/4 `legacy-upscaler`; bloccato per `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Abilita sharpening vkBasalt (disattivato se FSR 4 o OptiScaler è attivo; opzionale su `594650` con avviso Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Omette flag sperimentali `VKD3D_CONFIG` e il token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Attiva QoS di rete di sessione tramite `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Preferisce emulazione nativa SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Mantiene `LD_PRELOAD` dello Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Aggiunge `--in-process-gpu` per launcher CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Disattiva NTSync per titoli legacy |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Disattiva le decorazioni del window manager |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Limite FPS personalizzato DXVK/VKD3D (`0` disattiva il limite) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Applica un margine del `-6%` sulla frequenza del monitor (es. `225 FPS` su 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Consente inibizione scorciatoie sotto Wine Wayland (predefinito `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` disattiva) | Abilita HDR KDE Plasma 6 all'avvio e ripristina SDR all'uscita (`1` predefinito su Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Coda SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (`0` predefinito su RDNA 4 / Mesa 27, `1` su RDNA 3 senza UE/Godot/protezioni) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Audio spaziale 3D solo per cuffie (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`) tramite metadati PipeWire e tracciamento filter-chain; `0` su altoparlanti e titoli binaurali integrati (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | HRTF OpenAL Soft opzionale e non distruttivo tramite `ALSOFT_CONF` in cache (`0` predefinito; conserva `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Offset di pacing DX12 in µs (`150` generale, `200` su `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Offset opzionale in µs unito in `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) senza sovrascrivere voci esistenti |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Opzione unita in `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Selettore esplicito modello FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); rimuove `wmma_rdna3_workaround` su RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | `VK_AMD_anti_lag` nativo RADV Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; `1` predefinito su AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (`0` predefinito su RDNA 4 / `#39` e con `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Decodifica video Vulkan Mesa 27.0 via `RADV_EXPERIMENTAL=video_decode` (`1` predefinito su AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Stack Ultra Bleeding-Edge (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; `1` predefinito senza anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt-in per `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` su RDNA 4 (`0` predefinito per sicurezza GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Seleziona il preset vkBasalt (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Ignora la cache autoinvalidante hardware/audio/app in `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Opt-out principale che disattiva tutti i predefiniti sperimentali (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Gestisce Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` mantiene Wayland+HDR + `forceinputappid` e watcher di riconnessione |
| — | `BENCH=1`, `BENCH_DURATION=60` | Esegue benchmark CSV silenzioso con MangoHud e salva riepilogo JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Avvio silenzioso predefinito (`NO_GUI=1`); imposta `FORCE_GUI=1` o `NO_GUI=0` per aprire la checklist `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Esporta le variabili indicatore HUD FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Aggiunge `-vulkan` / avvolge con `prime-run` |
| — | `GAMEID=umu-<appid>` | Risolve gli AppID UMU / Lutris / Heroic |

### Audio spaziale 3D solo per cuffie e sink virtuali PipeWire

- **Policy:** `steam-auto-profiler` abilita Steam Audio di Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token di compatibilità `spatialsound`) **solo** su sink cuffie/headset. Gli altoparlanti restano a `0`.
- **Etichettatura sink virtuali PEQ / filter-chain:** `winepipewire.drv` legge `device.form-factor` (`PW_KEY_DEVICE_FORM_FACTOR`) direttamente dal nodo PipeWire. Aggiungi questi metadati standard in `capture.props` del tuo sink cuffie virtuale (poi esegui `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Se omessi, `steam-auto-detect` traccia i target filter-chain a valle (`target.object`, `node.link-group`, collegamenti `pw-dump`, `pw-link -l`) e `steam-auto-run --doctor` stampa un suggerimento `[INFO]`.
- **Nessun doppio stacking HRTF:** Non sovrapporre spazializzatori SOFA esterni di PipeWire a Steam Audio / Windows Sonic e lascia `USE_SPATIAL_SOUND=0` per titoli con audio binaurale integrato (es. `594650` CrySpatial). L'equalizzazione parametrica (PEQ) **non** va in conflitto con HRTF e resta attiva.

---

## Lutris, Heroic, Faugus e UMU

- **Lutris:** Abilita le opzioni avanzate, seleziona `proton-cachyos-slr` (o la tua build Proton), disattiva il runtime Lutris, preferisci le librerie di sistema e imposta il prefisso comando su `steam-auto-run`.
- **Heroic / Faugus:** Scegli `proton-cachyos-slr` e aggiungi `steam-auto-run` come wrapper/prefisso comando.
- **UMU / Protonfixes:** Esporta `PROTON_VERB=waitforexitandrun` e `GAMEID=umu-<appid>` quando necessario.

---

## Risoluzione dei problemi

- **Crash rapido su Wayland o DX12:** Apri **Log e ripristino** in `steam-auto-ui` (oppure esegui `steam-auto-run --last-log APPID`) e applica la Modalità Sicura (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), oppure avvia con `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **I giochi con anti-cheat non si avviano:** Usa `proton-cachyos-slr` (Steam Linux Runtime) ed esegui `steam-auto-run --doctor` per verificare EAC v2, `/dev/ntsync` e `vm.max_map_count`.
- **Steam ripristina le opzioni di avvio:** Chiudi completamente Steam prima di eseguire `steam-auto-sync` o `steam-auto-sync --sanitize`.
- **Comportamento dello Steam Overlay su Wayland:** Per impostazione predefinita, `steam-auto-run` mantiene `LD_PRELOAD` pulito su Wayland nativo; imposta `KEEP_OVERLAY=1` per gioco se vuoi preservare l'overlay Valve (`XWAYLAND=1` solo come fallback manuale). Le chiusure ordinate `SIGTERM` (`exit_code=143`) dei launcher multistadio (come Battle.net per Overwatch 2) non attivano falsi blocchi di fase 1/2.
- **Limite VRR errato o mancante:** Imposta esplicitamente `VRR_CAP=<fps>`, `VRR_CAP=0` per disattivarlo o `VRR_MINUS_MARGIN=1` per il margine del `-6%`. In Gamescope, solo un `VRR_CAP` esplicito esporta i limiti DXVK/VKD3D.
- **Verifica QoS di rete:** Esegui `steam-net-boost status` (sola lettura senza privilegi). Installa l'helper root con `./install.sh --with-net-boost` se desideri QoS automatico di sessione.

---

Consulta [ARCHITECTURE.md](../../ARCHITECTURE.md) per i dettagli architetturali interni, [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md) per le soluzioni diagnosticate, [FAQ.md](../../FAQ.md) per le domande frequenti, [English User Guide](../../USER_GUIDE.md) per la guida canonica in inglese e [i18n Index](../README.md) per tutte le 27 guide localizzate.
