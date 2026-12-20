# Uživatelská příručka Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) · [Architecture](../../ARCHITECTURE.md) · [Troubleshooting](../../TROUBLESHOOTING.md) · [FAQ](../../FAQ.md) · [i18n Index](../README.md)

Tato příručka popisuje kompletní instalaci, tichou a bezobslužnou orchestraci spouštění klasických i VR her v oficiálním klientu Steam, nativní integraci relace Wayland + PipeWire, ovládací centrum `steam-auto-ui`, synchronizaci knihovny (`localconfig.vdf`), měření výkonu, směrování Steam Controller 2026 Wayland+HDR, výchozí nastavení Low-Latency-First (volitelné generování snímků `MLFG=1` / `AFMF=1`), deklarativní registr `share/rules.json`, třívrstvou samo-zneplatňující mezipaměť (`SAP_NO_CACHE=1`), prostorový 3D zvuk pouze pro sluchátka, ochrany stability RDNA 4, vyladěné odšuměné presety `dls:cas` `vkBasalt`, kanál překladače Proton-CachyOS `-llvm`, příkazy `--dry-run --json`, `--export-diag` a `--doctor --clean-stale`, Auto-OptiScaler, automatické HDR v KDE Plasma 6, třífázové samoopravné zotavení po pádech s automatickou expirací, automatické čištění shader cache Mesa, vypnutí experimentů přes `CONSERVATIVE=1` a řešení problémů pro **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler je lehký spouštěč a ovládací centrum v Bash/Pythonu pro Linux, který zkontroluje Steam AppID (nebo zástupce hry mimo Steam), použije kontextově řízený profil s přísnými ochrannými pravidly pro ovladače, upscalery i anti-cheat a spustí původní příkaz hry. Nikdy nepřibaluje ani nevkládá cizí běhové prostředí Proton.

---

## Požadavky

- Linuxová desktopová relace (KDE Plasma 6 / Wayland, GNOME, wlroots nebo X11), Bash 5+, Python 3.10+, Steam a standardní systémové nástroje.
- Volitelné nativní GUI ovládacího centra: `PyQt6` nebo `PySide6` (jinak se automaticky přepne do `curses` TUI bez externích závislostí ze standardní knihovny).
- Volitelné dialogy před spuštěním: `kdialog` nebo `zenity`.
- Volitelné tiché měření frametime (benchmarking): `mangohud`.
- Volitelný síťový pomocník pro herní relace: `tc`, `ip` a `ethtool` (`sudo` je nutné pouze během instalace s volbou `--with-net-boost`).

---

## Instalace a aktualizace

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

Skript `./install.sh` zkopíruje všech osm spustitelných souborů (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` a `steam-auto-proton-update`) do `~/.local/bin`, nainstaluje sdílený deklarativní registr `share/rules.json` do `~/.local/share/steam-auto-profiler/rules.json`, nainstaluje zástupce plochy (`~/.local/share/applications/steam-auto-profiler.desktop`), vytvoří adresář `~/.config/steam-auto-profiler/profiles` a přidá všech šest odšuměných presetů `dls:cas` vkBasalt (`sharp-taa.conf` spolu s `competitive`, `standard`, `vivid`, `shooter` a `oled-clean`; výchozí `depthCapture = off`, `enableOnLaunch = True` a `VKBASALT_TOGGLE_KEY=Pause`). Ujistěte se, že adresář `~/.local/bin` je obsažen v proměnné `PATH`.

Volitelné přepínače instalátoru lze libovolně kombinovat:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: nainstaluje `/usr/local/bin/steam-net-boost` (spolu se systémovými kopiemi ostatních skriptů), `/usr/local/share/steam-auto-profiler/rules.json` a úzce omezené pravidlo sudoers bez hesla pro `steam-net-boost`.
- `--compat-cachy-run`: odstraní zastaralý soubor `/usr/local/bin/cachy-run.bak` a nainstaluje přesměrovací vrstvu `/usr/local/bin/cachy-run` na `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): nainstaluje a povolí uživatelskou jednotku systemd `steam-auto-profiler-sync.path` spolu s odpovídající oneshot službou pro všechny nalezené knihovny Steam.
- `--with-proton-updater`: nainstaluje a povolí denní uživatelský časovač systemd `steam-auto-proton-update.timer` pro aktualizace Proton-CachyOS SLR (`gcc` nebo `--toolchain llvm`).
- `--with-steam-controller`: nainstaluje `/etc/udev/rules.d/61-steam-controller-2026.rules` pro Steam Controller 2026 (`Triton`/`Proteus`) a Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) s konzistentními právy `ACTION!="remove"` `uaccess`/`uucp` pro `usb` + `hidraw` + `ttyACM*`, příznakem `ID_MM_DEVICE_IGNORE=1` (ignorování v `ModemManager`) a vypnutým selektivním uspáváním USB (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: nainstaluje `/usr/local/bin/steam-auto-clean-shaders` a pacman hook `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` spouštěný při aktualizaci (`Upgrade`) balíčků `mesa`, `mesa-git`, `lib32-mesa` a `lib32-mesa-git`, aby se automaticky mazaly zastaralé shader cache.
- `--with-completions`: nainstaluje doplňování příkazů pro `bash`, `zsh` a `fish` pro všech osm nástrojů do uživatelských XDG adresářů (nebo `/usr/share/...` s volbou `--system`).
- `--with-man`: nainstaluje manuálové stránky `man(1)` pro všech osm nástrojů do `~/.local/share/man/man1/` (nebo `/usr/share/man/man1/` s volbou `--system`).
- `--system`: nainstaluje volitelná doplňování a manuálové stránky do systémových adresářů `/usr/share/...` místo uživatelských XDG adresářů.
- `--uninstall`: odstraní nainstalované binární soubory, `rules.json`, položku plochy, volitelná doplňování a `man` stránky, síťový pomocník a pravidlo sudoers, udev pravidla Steam Controlleru, pacman hook Mesa, vrstvu kompatibility i uživatelské jednotky systemd.

Aktualizace stávající kopie repozitáře:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Před synchronizací her ověřte připravenost systému:

```bash
steam-auto-run --doctor
```

---

## Kompletní spouštěcí řetězec (End-to-End)

1. **Rozpoznání AppID:** Zkontroluje `SteamAppId`, `STEAM_COMPAT_APP_ID` a následně `GAMEID` (odstraní případnou předponu `umu-` pro Lutris/Heroic/UMU).
2. **Zjišťování knihoven a zástupců:** `steam-auto-detect` prohledá kořenové složky Steam i sekundární knihovny v `libraryfolders.vdf`, přečte `appmanifest_<APPID>.acf`, případně v režimu jen pro čtení načte binární `userdata/*/config/shortcuts.vdf`, a provede jednoprůchodový `find` do hloubky 10 úrovní (s vynecháním složek `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Pětistupňová priorita klasifikace:**
   - **1. `competitive-anticheat`:** Známé soutěžní AppID nebo detekovaný anti-cheat runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE aj.). Vypne OptiScaler, MLFG, vkBasalt a asynchronní DXVK; aktivuje nízkou latenci a síťový QoS pro relaci.
   - **2. `vr`:** Detekované soubory `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` nebo přepínače zástupce `vr-run`/`-vr`. Exportuje `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modulární FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Zapne upgrade na FSR4 na úrovni ovladače (`PROTON_FSR4_UPGRADE=1`, případně `PROTON_FSR4_RDNA3_UPGRADE=1` na AMD RDNA 3).
   - **4. `legacy-upscaler`:** Starší DLL knihovny DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) nebo FSR 2/3.0. Nastaví `AUTO_OPTISCALER=1` a doporučení v `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Bezpečný profil s nativním Wine Wayland a VRR s nízkou latencí.
4. **Omezení snímků pro VRR:** Explicitní `VRR_CAP=<fps>` má vždy přednost (`VRR_CAP=0` omezení vypíná). Jinak se aktivní obnovovací frekvence monitoru zjistí přes `kscreen-doctor` (aktivní režim `*` v KDE Plasma 6 nebo starší `Hz`), `wlr-randr` či `xrandr` a výchozím způsobem se použije v poměru 1:1 (`240 FPS` na 240 Hz). Zapnutím `VRR_MINUS_MARGIN=1` přidáte volitelnou bezpečnostní rezervu VRR `-6%` (`hz * 94 / 100`, např. `225 FPS` na 240 Hz). V relacích Gamescope se limity DXVK/VKD3D vynechávají, pokud `VRR_CAP` není zadáno explicitně.
5. **Ochranná pravidla vzájemného vyloučení a výchozí matice (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** Vždy vynutí `ENABLE_VKBASALT=0`, pokud je zapnuto `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` nebo `USE_OPTISCALER=1` (brání dvojitému doostřování a ořezu HDR10).
   - **MLFG + nízká latence / limity VRR:** `MLFG=1` (`USE_MLFG=1`) exportuje `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, odstraní `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` a `DXVK_FRAME_PACE` a na AMD RDNA 3 nastaví `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Když je `USE_MLFG=0` a omezení VRR je aktivní, exportuje se `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Sdílený deklarativní registr a třívrstvá mezipaměť:** PCI ID grafických karet, anti-cheat AppID, spravované a vyřazené proměnné Protonu (`retired_proton_vars`), názvy presetů vkBasalt a ochrany pro konkrétní tituly jsou uloženy v `share/rules.json`. `steam-auto-detect` udržuje samo-zneplatňující třívrstvou mezipaměť (`hw.env`, `audio.env`, `app-<APPID>.env`); kdykoli ji lze obejít pomocí `SAP_NO_CACHE=1`.
   - **Výchozí přepínače AMD RADV (Mesa 27.0 / RDNA 4, bezpečné ve všech třídách):** `USE_TRANSFER_QUEUE=0` ve výchozím nastavení na RDNA 4 a Mesa 27 (`1` na vhodných RDNA 3 titulech mimo UE/Godot; ruční zapnutí `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD při `USE_MLFG=0` -> nativní Mesa 26.3+/27.0 `VK_AMD_anti_lag` s `ENABLE_LAYER_MESA_ANTI_LAG=0`) a `USE_VK_VIDEO_DECODE=1` (AMD -> deduplikované `RADV_EXPERIMENTAL=video_decode`). Experimentální výpočetní příznaky RDNA 4 (`hic,bfloat16,msrtss`) vyžadují explicitní `RADV_EXP_COMPUTE=1`.
   - **Výchozí režim Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Ve výchozím stavu zapnuto pro tituly pod Protonem bez anti-cheatu (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`). Exportuje `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` obecně / `200` soutěžní, a nekonfliktní sloučení `DXVK_CONFIG` pro `DXVK_LOW_LATENCY_OFFSET` a `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` na RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` na RDNA 3 v Proton-CachyOS), volitelné `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, jež odstraní konfliktní `wmma_rdna3_workaround` dle `#364`), automatický `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` na sluchátkových PipeWire výstupech, `PROTON_NATIVE_AGS=1` na AMD, `PROTON_USE_WOW64=1` (`wow64`) a `WAYLANDDRV_RAWINPUT=1` (pouze při `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` a vypnutém režimu Steam Controlleru). Tvrdě blokováno v `competitive-anticheat`, `AppID 594650` a nativních Linux hrách. Starší GPU Vulkan <1.3 volí `PROTON_DXVK_SAREK=1` (`dxvksarek`). Titul `2073850` (THE FINALS) obsahuje verzovanou XWayland ochranu pro Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Vrstva Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Ve výchozím nastavení vypnuta (`LOW_LATENCY_LAYER=0`) na RDNA 4 (`Korthos-Software/low_latency_layer#39`) a vždy při aktivním `PROTON_VKD3D_LOWLATENCY=1`; může se aktivovat bezpečně na starších konfiguracích AMD nebo ručně. Blokována při `MLFG=1`, v `competitive-anticheat` a nativních Linux hrách.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** Automaticky aktivuje `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) na AMD RDNA 3/4 u titulů `legacy-upscaler` bez anti-cheatu a bez nativního FSR 3.1+, přičemž vzájemně vylučuje `USE_AFMF=1` (`DISABLE_AFMF=1`). Blokován pro `competitive-anticheat`, `594650`, `2483190`, `548430` a nativní Linux; vypnutí přes `OPTISCALER=0`, `USE_OPTISCALER=0` nebo `CONSERVATIVE=1`.
   - **Ochrana Unreal Engine 4/5 a výpočetního prstence RDNA 4 (`AUTO_ENGINE_UE=1`):** Detekuje rozložení UE4/UE5, nastavuje `USE_TRANSFER_QUEUE=0` a `USE_BLEEDING_EDGE=0` na AMD RADV a aplikuje cílené ochrany pro Forza Horizon 6 (`2483190`) a Deep Rock Galactic (`548430`).
   - **Low-Latency-First a volitelné generování snímků (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` výchozí):** Jak `MLFG`, tak `afmf-linux` (`VK_LAYER_AFMF`) zůstávají ve výchozím stavu vypnuté, aby zůstalo aktivní `PROTON_DXVK_LOWLATENCY=1` i `PROTON_VKD3D_LOWLATENCY=1`. Při explicitním `AFMF=1` (`USE_AFMF=1`) na titulu bez anti-cheatu a mimo VR se exportuje `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` a `AFMF_GAMESCOPE=1` (pod Gamescope), vypne se `PROTON_VKD3D_LOWLATENCY`, omezí se `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` na `floor(VRR_CAP / 2)` (např. `120 FPS` na 240 Hz VRR), zachová se nativní RADV Anti-Lag, vyloučí se `MLFG=1` a natvrdo se nastaví `DISABLE_AFMF=1` pro `competitive-anticheat`, `594650`, `vr` a `vr-run`.
   - **Explicitní vypnutí `=0`, `CONSERVATIVE=1` a dědičnost profilů:** Libovolná zkratka (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) nebo klíč `.env` (`USE_*=0`) přepíše výchozí hodnoty. `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) vypne všechny experimentální funkce najednou. Starší `.env` soubory automaticky dědí nová výchozí nastavení.
   - **Nativní Wayland a PipeWire směrování:** Načítá bezpečné klíče relace z `$XDG_CONFIG_HOME/environment.d/*.conf` s prioritou `Env volajícího > .env hry > environment.d > Chytré výchozí hodnoty`. Udržuje nativní `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) a dynamický most `PROTON_DISCORD_BRIDGE=1` (přepis `SAP_DISCORD_IPC=0|1`). `LD_PRELOAD` je ve výchozím stavu čisté (`KEEP_OVERLAY=1` zachová Steam Overlay; `NO_OVERLAY=1` jej vypne).
   - **Tiché spouštění a izolace SDL v XWaylandu:** Výchozí je `NO_GUI=1` (`FORCE_GUI=1` nebo `steam-auto-run --configure <APPID>` otevře dialog). V režimu `USE_XWAYLAND=1` se exportuje jak `SDL_VIDEODRIVER=x11`, tak `SDL_VIDEO_DRIVER=x11`.
   - **Ochrana Hunt: Showdown 1896 (`AppID 594650`):** Vynucuje `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` a `USE_NET_OPT=1` bez konfliktu s `USE_STEAM_CONTROLLER`. Příkaz `steam-auto-run --doctor` a `steam-auto-ui` kontrolují `CompatToolMapping` v `config/config.vdf` (doporučeno `Proton 11.0-2` nebo `Proton Hotfix`). Volitelné `SHARPEN=1` u `594650` používejte s uvážením vzhledem k pravidlům Crytek/EAC pro post-processing vrstvy Vulkan.
   - **Steam Controller 2026 a Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (výchozí): detekuje hardware Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) v `/sys/bus/usb/devices/*` a `/sys/class/hidraw/*` (včetně BLE) a volí `wayland-hdr` na Waylandu (nebo `xwayland` na X11).
     - `wayland-hdr`: zachová nativní `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) bez režie `LD_PRELOAD`, potlačí `WAYLANDDRV_RAWINPUT`, exportuje `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (bez tokenu `sdlinput`), posílá `steam steam://forceinputappid/<APPID>` s `udevadm monitor` (debounce >= 2 s) a při ukončení vrací rozložení plochy (`steam://forceinputappid/413080`, poté `0`) v obsluze `EXIT`/`INT`/`TERM`.
     - `xwayland`: záložní režim (`USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0`, bez `sdlinput`).
     - `off` (`0`): vypne všechna přepisovací pravidla směrování. Starší `USE_STEAM_CONTROLLER=1` se mapuje na `wayland-hdr` nebo `xwayland`.
   - **Moderní DX12 + Safe DX12:** Na AMD exportuje `PROTON_NATIVE_AGS=1` a při `USE_SAFEDX12=0` také `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (při `SAFEDX12=1` nastaví `VKD3D_CONFIG=dxr12` a vynechá `vkd3dbindlesstb`).
6. **Mapování tokenů kompatibility a odstranění vyřazených proměnných:** Spravované funkce se bez přepsání stávajících uživatelských hodnot připojí do `PROTON_ADD_CONFIG` i `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Vyřazené proměnné Protonu/Wine uvedené v `share/rules.json` (`retired_proton_vars`) jsou automaticky odstraněny při spuštění a vyčištěny příkazem `steam-auto-sync --sanitize`.
7. **Automatické HDR v KDE Plasma 6 (`AUTO_HDR_SWITCH=1` výchozí na Waylandu):** Aktivuje se automaticky pro spuštění mimo XWayland a Gamescope, je-li dostupný `kscreen-doctor` a nastaveno `DXVK_HDR=1` (nebo `USE_HDR=1`). Pokud je HDR už zapnuté, neprovede žádnou změnu (bez blikání); jinak zapne HDR před startem a po ukončení vrátí SDR v obsluze `EXIT`/`INT`/`TERM`. Vypnutí: `AUTO_HDR_SWITCH=0` nebo `DXVK_NO_HDR=1`.
8. **Tiché měření frametime (`BENCH=1`):** Spustí MangoHud ve skrytém CSV režimu (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), po ukončení zpracuje frametime, uloží `Avg FPS`, `1% Low FPS` a `P99 (ms)` do `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` a smaže dočasné CSV soubory.
9. **Třífázové samoopravné zotavení po pádech:** Automaticky zachytí jak rychlé/zpožděné pády (`< 60s` nenulový konec, nastavitelné přes `SAP_CRASH_THRESHOLD_SEC`), tak zamrznutí GPU `amdgpu` / ring-timeout (`journalctl`), coredumpy Wine/Protonu (`coredumpctl`) a signatury `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (i když wrapper Steamu vrátí `exit_code=0`). Eskaluje deterministicky podle AppID:
   - **Pád 1 -> Fáze 1 (`SAFE_LAYERS`):** pokud byla aktivní kterákoli z experimentálních voleb (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), uloží pro ně `=0`, promaže shader cache hry (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) a zapíše `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` do `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Pokud bylo všech šest už `0`, rovnou přeskočí do Fáze 2.
   - **Pád 2 -> Fáze 2 (`CONSERVATIVE_XWAYLAND`):** uloží `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Pád 3+ -> Fáze 3 (`SAFE_BASELINE`):** uloží `USE_SAFE_BASELINE=1` a zredukuje volitelné přepisy Proton/DXVK/VKD3D na čistý základ (`RECOVERY_STAGE=3`).
   - Počitadlo pádů se automaticky vynuluje po úspěšné relaci (`>= 120s`, `exit_code=0`, bez pádových signálů) se zachováním funkčního profilu `.env`. Stavové soubory automaticky expirují a archivují se do `recovery-archive/` po aktualizaci Protonu/Mesy nebo po >30 dnech. Příkaz `steam-auto-run --reset <APPID>` (nebo **Reset Profile** v `steam-auto-ui`) smaže jak `.env`, tak stav zotavení. Obnova rozložení plochy pro Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) běží vždy v obsluze `EXIT`.
10. **Životní cyklus plánovače a sítě:** Spouští přes řetězec `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (pouze pokud je `ananicy-cpp.service` neaktivní) -> přímé spuštění, s volitelným `PRIME=1` (`prime-run`). Při `USE_NET_OPT=1` volá `steam-net-boost` referenčně počítané `on`/`off` s `flock`, přičemž zachovává statický kořenový CAKE i hierarchie HTB + listový CAKE.

---

## Jednotné ovládací centrum (`steam-auto-ui`)

Spusťte `steam-auto-ui` z nabídky aplikací, pomocí `steam-auto-run --ui` nebo přímo:

```bash
steam-auto-ui                 # Automaticky zvolí Qt6 GUI (PyQt6/PySide6) nebo curses TUI
steam-auto-ui --gui           # Vynutí nativní okno Qt6 GUI
steam-auto-ui --tui           # Vynutí curses TUI ze stdlib (funguje přes SSH)
steam-auto-ui --lang cs       # Spustí s explicitním jazykem UI (podporováno 27 jazyků)
steam-auto-ui --check         # Spustí bezhlavou samokontrolu (vypíše JSON diagnostiku)
```

`steam-auto-ui` automaticky zjišťuje systémové locale z `LC_ALL` / `LC_MESSAGES` / `LANG` a v Qt6 GUI nabízí rozbalovací výběr jazyka za běhu (v `curses` TUI klávesu `L`) pro okamžité přepínání mezi všemi 27 jazyky (včetně `cs`) bez restartu.

### Pět synchronizovaných pohledů

1. **Hry a profily (Games & Profiles):** Filtrovatelná tabulka titulů Steam a položek mimo Steam ze `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), štítek upscaler SDK (`AUTO_UPSCALER_INFO`), předvyplnění chytrých výchozích hodnot a živá kontrola vzájemného vyloučení pro všech 18 ovládacích prvků profilu (včetně `AFMF Frame Generation (afmf-linux)` se zámkem pro `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` a 4režimového přepínače `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 rychlých presetů (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), živý náhled **Resolved Effective Env**, `Dry-Run Preview`, přechod na `Benchmarks` a `Reset Profile`.
2. **Systém a telemetrie (System & Telemetry):** Neblokující živý výpis z `steam-auto-run --doctor`, stav `scxctl get` / `sched_ext`, verze nainstalovaného stacku (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), obsazení shader cache (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), upozornění na downgrade git/AUR balíčků z `/var/log/pacman.log`, VRAM/vytížení/teplota GPU, propustnost a `av_delay` z `tc -s qdisc` pro LAN (`10:`) vs WAN (`20:`/root) a stav `vr-mode status`.
3. **Synchronizace knihovny (Library Sync):** Živý ochranný banner stavu běžícího Steamu a jedno-klikové akce `--report`, `--sanitize --dry-run`, `--sanitize` (odmítnuto, pokud Steam běží) a `--migrate-cachy-run`.
4. **Logy a obnova (Logs & Recovery):** Prohlížení `last-launch.log` a `last-<APPID>.log`, kontrola varování `crash_hint` a aktivace nouzového režimu jedním kliknutím (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarky (Benchmarks):** Filtrovatelná srovnávací tabulka měření frametime z `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orchestrace VR (`vr-run`)

Ve Steamu nastavte **Vlastnosti > Obecné > Možnosti spuštění** pro VR tituly na:

```text
vr-run %command%
```

- Odstraní zděděné přepisy pro klasické monitory (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) a explicitně exportuje `DISABLE_AFMF=1`.
- Automaticky vybere dedikovanou GPU s největší VRAM přes `MESA_VK_DEVICE_SELECT` a na AMD GPU nastaví `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`.
- Dynamicky vyhledá cesty OpenXR/OpenVR pro WiVRn a xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) a nastaví `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` a `LD_LIBRARY_PATH` bez přepsání explicitních uživatelských proměnných.
- Referenčně počítá `vr-mode on` / `vr-mode off` v `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (pomocí `flock`), pokud je nainstalován `vr-mode` (`VR_AUTO_MODE=0` funkci vypne).
- Používá stejný řetězec plánovače respektující `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> přímý `exec`).
- Vyhodnocené proměnné lze kdykoli zobrazit příkazem `vr-run --dry-run`.

`steam-auto-run` automaticky obchází SteamVR (`250820`) a spuštění s `-vr`/`--vr`; `steam-auto-sync` pro VR tituly automaticky přiřazuje a zachovává `vr-run %command%`.

---

## Synchronizace knihovny Steam (`steam-auto-sync`)

Před zápisem do `localconfig.vdf` Steam úplně ukončete:

```bash
steam-auto-sync --report              # Audit knihovny a shortcuts.vdf jen pro čtení
steam-auto-sync --print-library-paths # Zobrazí všechny nalezené knihovny Steam
steam-auto-sync --dry-run             # Náhled úprav
steam-auto-sync                       # Vloží steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Náhled čištění starých přepínačů
steam-auto-sync --sanitize            # Vyčistí neplatné/osiřelé přepínače (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Převede starší profily cachy-run
steam-auto-sync --remove              # Odstraní obal steam-auto-run
```

- Zálohy `localconfig.vdf.bak.*` s časovým razítkem se automaticky prořezávají podle `--keep-backups N` (výchozí `10`; `0` ponechá všechny).
- Konkrétní AppID můžete vyloučit jejich zapsáním (jedno na řádek, komentáře `#` jsou povoleny) do `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systémový sledovač systemd (`./install.sh --with-auto-sync` nebo `steam-auto-sync --install-systemd`) spouští při změně manifestů Steam příkaz `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`.

---

## Přehled CLI a profilů

### Příkazy

| Účel | Příkaz |
| --- | --- |
| Audit připravenosti systému | `steam-auto-run --doctor` (alias `--check-system`) |
| Úklid zastaralých stavových souborů a cache | `steam-auto-run --doctor --clean-stale` |
| Export diagnostického balíčku | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Náhled spouštěcího prostředí (JSON) | `steam-auto-run --dry-run --json APPID` |
| Opětovné použití rozložení Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Spuštění ovládacího centra (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` nebo `steam-auto-run --ui` |
| Inspekce hry (čitelná pro člověka) | `steam-auto-run --inspect APPID` |
| Inspekce hry (JSON) | `steam-auto-detect --inspect --json APPID` |
| Interaktivní přenastavení profilu | `steam-auto-run --configure APPID` |
| Náhled výsledného spouštěcího prostředí | `steam-auto-run --dry-run APPID` |
| Obnovení uloženého profilu | `steam-auto-run --reset APPID` |
| Výpis uložených profilů | `steam-auto-run --list-profiles` |
| Zobrazení posledního logu spuštění | `steam-auto-run --last-log [APPID]` |
| Náhled spouštěcího prostředí VR | `vr-run --dry-run` |
| Čištění shader cache Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Aktualizace Proton-CachyOS SLR a toolchain | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Kontrola síťového pomocníka (jen pro čtení) | `steam-net-boost status [IFACE]` |

### Klíče uložených profilů `.env` a přepisy prostředí

Soubory profilů leží v `~/.config/steam-auto-profiler/profiles/<APPID>.env` a přijímají pouze povolený seznam klíčů ve formátu `KEY=VALUE` (substituce příkazů shellu a neznámé klíče se bezpečně ignorují):

| Klíč `.env` | Přepis v prostředí | Účinek |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Vynutí XWayland místo nativního Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Vypne upgrade FSR 4 na úrovni ovladače (výchozí `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Volitelné generování snímků (výchozí `0` pro nejnižší latenci); vypíná `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF a VRR limity |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Volitelné `VK_LAYER_AFMF` (výchozí `0`); vypíná `PROTON_VKD3D_LOWLATENCY`, použije poloviční VRR limit; blokováno pro anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Můstek OptiScaler (auto `1` na AMD RDNA 3/4 `legacy-upscaler`; blokován pro `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Zapne doostřování `dls:cas` `vkBasalt` (vypnuto při FSR 4/OptiScaler; u `594650` s výhradou Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Preset vkBasalt (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `VKBASALT_TOGGLE_KEY=Pause`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Vynechá experimentální přepínače `VKD3D_CONFIG` a token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktivuje síťový QoS relace přes `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Upřednostní nativní emulaci SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Zachová `LD_PRELOAD` pro Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Přidá `--in-process-gpu` pro spouštěče postavené na CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Vypne NTSync pro starší tituly |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Vypne dekorace správce oken |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Vlastní limit snímků DXVK/VKD3D (`0` omezení vypíná) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Použije rezervu `-6%` vůči frekvenci monitoru (např. `225 FPS` na 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Povolí blokování zkratek ve Wine Wayland (výchozí `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` vypíná) | Automaticky zapne HDR v KDE Plasma 6 při startu a po ukončení vrátí SDR (výchozí `1` na Waylandu) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA fronta `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (výchozí `0` na RDNA 4 / Mesa 27) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D zvuk pouze pro sluchátka (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`); `0` na reproduktorech a titulech s vlastním binaurálním zvukem (např. `594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Volitelné OpenAL Soft HRTF přes mezipaměť `ALSOFT_CONF` (výchozí `0`; nepřepisuje `ALSOFT_CONF` ani `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Posun DX12 v µs (výchozí `150` obecně, `200` soutěžní) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Volitelný posun v µs sloučený do `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Volitelná volba sloučená do `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Výběr modelu FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; potlačí konfliktní `wmma_rdna3_workaround` `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Nativní RADV `VK_AMD_anti_lag` v Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; výchozí `1` na AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (výchozí `0` na RDNA 4 / `#39` a při `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Vulkan dekódování videa v Mesa 27.0 (`RADV_EXPERIMENTAL=video_decode`; výchozí `1` na AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (výchozí `1` mimo anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Volitelné experimentální příznaky RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (výchozí `0`) |
| — | `SAP_NO_CACHE=1` | Obejde třívrstvou mezipaměť hardwaru/audia/hry (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Hlavní přepínač vypínající všechna experimentální výchozí nastavení |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Směrování Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` zachovává Wayland+HDR a `forceinputappid` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Spustí tichý CSV benchmark v MangoHud a uloží JSON souhrn |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Tiché spouštění je výchozí (`NO_GUI=1`); `FORCE_GUI=1` nebo `NO_GUI=0` otevře dialog `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Exportuje proměnné indikátoru HUD pro FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Připojí `-vulkan` / spustí přes `prime-run` |
| — | `GAMEID=umu-<appid>` | Rozpozná AppID pro UMU / Lutris / Heroic |

### Prostorový 3D zvuk pouze pro sluchátka a virtuální uzly PipeWire

- **Zásada:** Steam Audio v Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token `spatialsound`) se zapíná **pouze** pro sluchátkové výstupy. Reproduktory zůstávají na hodnotě `0`.
- **Označování virtuálního PEQ / řetězce filtrů:** `winepipewire.drv` čte `device.form-factor` přímo z uzlu PipeWire. Přidejte standardní metadata do `capture.props` virtuálního sluchátkového výstupu (a spusťte `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Pokud metadata chybí, `steam-auto-detect` dohledá cílový uzel řetězce (`target.object`, `node.link-group`, linky `pw-dump`, `pw-link -l`) a `steam-auto-run --doctor` vypíše nápovědu `[INFO]`.
- **Zákaz dvojitého HRTF:** Nevrstvěte externí SOFA prostorové filtry v PipeWire přes Steam Audio / Windows Sonic a pro tituly s vestavěným binaurálním zvukem (např. `594650` CrySpatial) ponechte `USE_SPATIAL_SOUND=0`. Parametrický ekvalizér (PEQ) s HRTF nekoliduje.

### Aktualizátor Proton-CachyOS SLR a kanál `-llvm`

`steam-auto-proton-update` udržuje sestavení Proton-CachyOS SLR aktuální a podporuje výběr výchozího nástrojového řetězce `gcc` nebo experimentálního `llvm`:

```bash
steam-auto-proton-update --toolchain gcc
steam-auto-proton-update --toolchain llvm --set-toolchain
steam-auto-proton-update --audit-contract
```

Volba `--set-toolchain` uloží výběr do `proton-updater.conf` a `--audit-contract` ověří smlouvu proměnných a tokenů kompatibility Proton-CachyOS.

---

## Lutris, Heroic, Faugus a UMU

- **Lutris:** Zapněte pokročilé volby, vyberte `proton-cachyos-slr` (nebo své sestavení Protonu), vypněte Lutris runtime, upřednostněte systémové knihovny a nastavte předponu příkazu na `steam-auto-run`.
- **Heroic / Faugus:** Zvolte `proton-cachyos-slr` a přidejte `steam-auto-run` jako wrapper / předponu příkazu.
- **UMU / Protonfixes:** Podle potřeby exportujte `PROTON_VERB=waitforexitandrun` a `GAMEID=umu-<appid>`.

---

## Řešení problémů

- **Rychlý pád na Waylandu nebo DX12:** Otevřete kartu **Logs & Recovery** v `steam-auto-ui` (nebo spusťte `steam-auto-run --last-log APPID`) a použijte nouzový režim (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), případně spusťte `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Hry s anti-cheatem se nespustí:** Použijte `proton-cachyos-slr` (Steam Linux Runtime) a spusťte `steam-auto-run --doctor` pro kontrolu EAC v2, `/dev/ntsync` a `vm.max_map_count`.
- **Export diagnostiky a úklid:** Spusťte `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` nebo `steam-auto-run --doctor --clean-stale`.
- **Steam vrací původní možnosti spuštění:** Před spuštěním `steam-auto-sync` nebo `steam-auto-sync --sanitize` Steam kompletně ukončete.
- **Chování Steam Overlay na Waylandu:** Ve výchozím nastavení zůstává `LD_PRELOAD` na nativním Waylandu čisté; pro zachování překryvu Valve nastavte `KEEP_OVERLAY=1` pro konkrétní hru (`XWAYLAND=1` jen jako ruční zálohu). Korektní `SIGTERM` (`exit_code=143`) z vícestupňových spouštěčů nespouští falešný nouzový režim.
- **Chybný nebo chybějící VRR limit:** Nastavte explicitně `VRR_CAP=<fps>`, zadejte `VRR_CAP=0` pro vypnutí nebo `VRR_MINUS_MARGIN=1` pro rezervu `-6%`. V Gamescope exportuje limity DXVK/VKD3D pouze explicitní `VRR_CAP`.
- **Kontrola síťového QoS:** Spusťte `steam-net-boost status` (bez práv root, jen pro čtení). Pro automatický síťový QoS relace nainstalujte root pomocník příkazem `./install.sh --with-net-boost`.

Viz také [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) a [i18n Index](../README.md) se všemi 27 jazykovými verzemi.
