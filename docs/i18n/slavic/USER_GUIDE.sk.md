# Používateľská príručka Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) · [Architecture](../../ARCHITECTURE.md) · [Troubleshooting](../../TROUBLESHOOTING.md) · [FAQ](../../FAQ.md) · [i18n Index](../README.md)

Táto príručka pokrýva kompletnú inštaláciu, tichú a bezobslužnú orchestráciu spúšťania klasických aj VR hier v oficiálnom klientovi Steam, natívnu integráciu relácie Wayland + PipeWire, ovládacie centrum `steam-auto-ui`, synchronizáciu knižnice (`localconfig.vdf`), meranie výkonu, smerovanie Steam Controller 2026 Wayland+HDR, predvolené nastavenia Low-Latency-First (voliteľné generovanie snímok `MLFG=1` / `AFMF=1`), deklaratívny register `share/rules.json`, trojvrstvovú samozneplatňujúcu vyrovnávaciu pamäť (`SAP_NO_CACHE=1`), priestorový 3D zvuk iba pre slúchadlá, ochrany stability RDNA 4, vyladené odšumené presety `dls:cas` `vkBasalt`, kanál prekladača Proton-CachyOS `-llvm`, príkazy `--dry-run --json`, `--export-diag` a `--doctor --clean-stale`, Auto-OptiScaler, automatické HDR v KDE Plasma 6, trojfázové samoopravné zotavenie po pádoch s automatickou expiráciou, automatické čistenie shader cache Mesa, vypnutie experimentov cez `CONSERVATIVE=1` a riešenie problémov pre **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler je ľahký spúšťač a ovládacie centrum v Bash/Pythone pre Linux, ktorý skontroluje Steam AppID (alebo zástupcu hry mimo Steam), použije kontextový profil s prísnymi ochrannými pravidlami pre ovládače, upscalery a anti-cheat a spustí pôvodný príkaz hry. Nikdy nepribaľuje ani nevkladá externé behové prostredie Proton.

---

## Požiadavky

- Linuxová desktopová relácia (KDE Plasma 6 / Wayland, GNOME, wlroots alebo X11), Bash 5+, Python 3.10+, Steam a štandardné systémové nástroje.
- Voliteľné natívne GUI ovládacieho centra: `PyQt6` alebo `PySide6` (inak sa automaticky prepne do `curses` TUI zo štandardnej knižnice bez externých závislostí).
- Voliteľné predspúšťacie dialógy: `kdialog` alebo `zenity`.
- Voliteľné tiché meranie frametime (benchmarking): `mangohud`.
- Voliteľný sieťový pomocník relácie: `tc`, `ip` a `ethtool` (`sudo` je potrebné len počas inštalácie s voľbou `--with-net-boost`).

---

## Inštalácia a aktualizácie

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

Skript `./install.sh` skopíruje všetkých osem spustiteľných súborov (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` a `steam-auto-proton-update`) do `~/.local/bin`, nainštaluje zdieľaný deklaratívny register `share/rules.json` do `~/.local/share/steam-auto-profiler/rules.json`, nainštaluje zástupcu pracovnej plochy (`~/.local/share/applications/steam-auto-profiler.desktop`), vytvorí adresár `~/.config/steam-auto-profiler/profiles` a pridá všetkých šesť odšumených presetov `dls:cas` vkBasalt (`sharp-taa.conf` spolu s `competitive`, `standard`, `vivid`, `shooter` a `oled-clean`; predvolené `depthCapture = off`, `enableOnLaunch = True` a `VKBASALT_TOGGLE_KEY=Pause`). Uistite sa, že adresár `~/.local/bin` je v premennej `PATH`.

Voliteľné prepínače inštalátora možno kombinovať:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: nainštaluje `/usr/local/bin/steam-net-boost` (spolu so systémovými kópiami ostatných skriptov), `/usr/local/share/steam-auto-profiler/rules.json` a úzko vymedzené pravidlo sudoers bez hesla pre `steam-net-boost`.
- `--compat-cachy-run`: odstráni zastaraný súbor `/usr/local/bin/cachy-run.bak` a nainštaluje presmerovaciu vrstvu `/usr/local/bin/cachy-run` na `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): nainštaluje a povolí používateľskú jednotku systemd `steam-auto-profiler-sync.path` spolu s prislúchajúcou oneshot službou pre všetky objavené knižnice Steam.
- `--with-proton-updater`: nainštaluje a povolí denný používateľský časovač systemd `steam-auto-proton-update.timer` pre aktualizácie Proton-CachyOS SLR (`gcc` alebo `--toolchain llvm`).
- `--with-steam-controller`: nainštaluje `/etc/udev/rules.d/61-steam-controller-2026.rules` pre Steam Controller 2026 (`Triton`/`Proteus`) a Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) s konzistentnými právami `ACTION!="remove"` `uaccess`/`uucp` pre `usb` + `hidraw` + `ttyACM*`, príznakom `ID_MM_DEVICE_IGNORE=1` (ignorovanie v `ModemManager`) a vypnutým selektívnym uspávaním USB (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: nainštaluje `/usr/local/bin/steam-auto-clean-shaders` a pacman hook `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` spúšťaný pri aktualizácii (`Upgrade`) balíkov `mesa`, `mesa-git`, `lib32-mesa` a `lib32-mesa-git`, aby sa automaticky mazali zastarané shader cache.
- `--with-completions`: nainštaluje dopĺňanie príkazov pre `bash`, `zsh` a `fish` pre všetkých osem nástrojov do používateľských adresárov XDG (alebo `/usr/share/...` s voľbou `--system`).
- `--with-man`: nainštaluje manuálové stránky `man(1)` pre všetkých osem nástrojov do `~/.local/share/man/man1/` (alebo `/usr/share/man/man1/` s voľbou `--system`).
- `--system`: nainštaluje voliteľné dopĺňania a manuálové stránky do systémových adresárov `/usr/share/...` namiesto používateľských XDG adresárov.
- `--uninstall`: odstráni nainštalované spustiteľné súbory, `rules.json`, záznam plochy, voliteľné dopĺňania a `man` stránky, sieťový pomocník a pravidlo sudoers, udev pravidlá Steam Controllera, pacman hook Mesa, vrstvu kompatibility a používateľské jednotky systemd.

Aktualizácia existujúcej kópie repozitára:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Pred synchronizáciou hier overte pripravenosť systému:

```bash
steam-auto-run --doctor
```

---

## Kompletný spúšťací reťazec (End-to-End)

1. **Rozpoznanie AppID:** Kontroluje `SteamAppId`, `STEAM_COMPAT_APP_ID` a potom `GAMEID` (odstráni prípadnú predponu `umu-` pre Lutris/Heroic/UMU).
2. **Zisťovanie knižníc a zástupcov:** `steam-auto-detect` prehľadá koreňové priečinky Steam aj sekundárne knižnice v `libraryfolders.vdf`, načíta `appmanifest_<APPID>.acf`, prípadne v režime len na čítanie prečíta binárny súbor `userdata/*/config/shortcuts.vdf`, a vykoná jednopriechodové hľadanie `find` do hĺbky 10 úrovní (s vynechaním `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Päťstupňová priorita klasifikácie:**
   - **1. `competitive-anticheat`:** Známe súťažné AppID alebo zistený anti-cheat runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE atď.). Vypne OptiScaler, MLFG, vkBasalt a asynchrónny DXVK; zapne nízku latenciu a sieťový QoS relácie.
   - **2. `vr`:** Zistené súbory `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` alebo prepínače zástupcu `vr-run`/`-vr`. Exportuje `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modulárny FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Zapne upgrade FSR4 na úrovni ovládača (`PROTON_FSR4_UPGRADE=1` alebo `PROTON_FSR4_RDNA3_UPGRADE=1` na AMD RDNA 3).
   - **4. `legacy-upscaler`:** Staršie DLL knižnice DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) alebo FSR 2/3.0. Nastaví `AUTO_OPTISCALER=1` a odporúčania v `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Bezpečný profil s natívnym Wine Wayland a VRR s nízkou latenciou.
4. **Obmedzenie snímok pre VRR:** Explicitné `VRR_CAP=<fps>` má vždy prednosť (`VRR_CAP=0` limit vypína). Inak sa aktívna obnovovacia frekvencia monitora zistí cez `kscreen-doctor` (aktívny režim `*` v KDE Plasma 6 alebo starší `Hz`), `wlr-randr` či `xrandr` a predvolene sa uplatní v pomere 1:1 (`240 FPS` pri 240 Hz). Zapnutím `VRR_MINUS_MARGIN=1` pridáte voliteľnú bezpečnostnú rezervu VRR `-6%` (`hz * 94 / 100`, napr. `225 FPS` pri 240 Hz). V reláciách Gamescope sa limity DXVK/VKD3D vynechávajú, pokiaľ `VRR_CAP` nie je zadané explicitne.
5. **Ochranné pravidlá vzájomného vylúčenia a predvolená matica (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** Vždy vynúti `ENABLE_VKBASALT=0`, keď je aktívne `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` alebo `USE_OPTISCALER=1` (zabraňuje dvojitému doostrovaniu a orezaniu HDR10).
   - **MLFG + nízka latencia / limity VRR:** `MLFG=1` (`USE_MLFG=1`) exportuje `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, zruší `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` a `DXVK_FRAME_PACE` a na AMD RDNA 3 exportuje `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Keď je `USE_MLFG=0` a VRR limit je aktívny, exportuje sa `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Zdieľaný deklaratívny register a trojvrstvová vyrovnávacia pamäť:** PCI ID grafických kariet, anti-cheat AppID, spravované a vyradené premenné Protonu (`retired_proton_vars`), názvy presetov vkBasalt a ochrany pre konkrétne tituly sú uložené v `share/rules.json`. `steam-auto-detect` udržiava samozneplatňujúcu trojvrstvovú vyrovnávaciu pamäť (`hw.env`, `audio.env`, `app-<APPID>.env`); kedykoľvek ju možno obísť pomocou `SAP_NO_CACHE=1`.
   - **Predvolené prepínače AMD RADV (Mesa 27.0 / RDNA 4, bezpečné vo všetkých triedach):** `USE_TRANSFER_QUEUE=0` predvolene na RDNA 4 a Mesa 27 (`1` na vhodných RDNA 3 tituloch mimo UE/Godot; manuálne zapnutie `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD pri `USE_MLFG=0` -> natívne Mesa 26.3+/27.0 `VK_AMD_anti_lag` s `ENABLE_LAYER_MESA_ANTI_LAG=0`) a `USE_VK_VIDEO_DECODE=1` (AMD -> deduplikované `RADV_EXPERIMENTAL=video_decode`). Experimentálne výpočtové príznaky RDNA 4 (`hic,bfloat16,msrtss`) vyžadujú explicitné `RADV_EXP_COMPUTE=1`.
   - **Predvolený režim Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Predvolene zapnuté pre tituly pod Protonom bez anti-cheatu (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`). Exportuje `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` všeobecne / `200` súťažné, a nekonfliktné zlúčenie `DXVK_CONFIG` pre `DXVK_LOW_LATENCY_OFFSET` a `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` na RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` na RDNA 3 v Proton-CachyOS), voliteľné `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, ktoré odstráni konfliktné `wmma_rdna3_workaround` podľa `#364`), automatický `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` na slúchadlových PipeWire výstupoch, `PROTON_NATIVE_AGS=1` na AMD, `PROTON_USE_WOW64=1` (`wow64`) a `WAYLANDDRV_RAWINPUT=1` (len pri `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` a vypnutom režime Steam Controllera). Tvrdo blokované v `competitive-anticheat`, `AppID 594650` a natívnych Linux hrách. Staršie GPU Vulkan <1.3 volia `PROTON_DXVK_SAREK=1` (`dxvksarek`). Titul `2073850` (THE FINALS) obsahuje verzovanú XWayland ochranu pre Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Vrstva Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Predvolene vypnutá (`LOW_LATENCY_LAYER=0`) na RDNA 4 (`Korthos-Software/low_latency_layer#39`) a vždy pri aktívnom `PROTON_VKD3D_LOWLATENCY=1`; môže sa aktivovať bezpečne na starších konfiguráciách AMD alebo ručne. Blokovaná pri `MLFG=1`, v `competitive-anticheat` a natívnych Linux hrách.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** Automaticky aktivuje `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) na AMD RDNA 3/4 pri tituloch `legacy-upscaler` bez anti-cheatu a bez natívneho FSR 3.1+, pričom vzájomne vylučuje `USE_AFMF=1` (`DISABLE_AFMF=1`). Blokovaný pre `competitive-anticheat`, `594650`, `2483190`, `548430` a natívny Linux; vypnutie cez `OPTISCALER=0`, `USE_OPTISCALER=0` alebo `CONSERVATIVE=1`.
   - **Ochrana Unreal Engine 4/5 a výpočtového prstenca RDNA 4 (`AUTO_ENGINE_UE=1`):** Detekuje štruktúru UE4/UE5, nastavuje `USE_TRANSFER_QUEUE=0` a `USE_BLEEDING_EDGE=0` na AMD RADV a aplikuje cielené ochrany pre Forza Horizon 6 (`2483190`) a Deep Rock Galactic (`548430`).
   - **Low-Latency-First a voliteľné generovanie snímok (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` predvolené):** Tak `MLFG`, ako aj `afmf-linux` (`VK_LAYER_AFMF`) zostávajú predvolene vypnuté, aby zostalo aktívne `PROTON_DXVK_LOWLATENCY=1` aj `PROTON_VKD3D_LOWLATENCY=1`. Pri explicitnom `AFMF=1` (`USE_AFMF=1`) na titule bez anti-cheatu a mimo VR sa exportuje `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` a `AFMF_GAMESCOPE=1` (pod Gamescope), vypne sa `PROTON_VKD3D_LOWLATENCY`, obmedzí sa `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` na `floor(VRR_CAP / 2)` (napr. `120 FPS` na 240 Hz VRR), zachová sa natívny RADV Anti-Lag, vylúči sa `MLFG=1` a natvrdo sa nastaví `DISABLE_AFMF=1` pre `competitive-anticheat`, `594650`, `vr` a `vr-run`.
   - **Explicitné vypnutie `=0`, `CONSERVATIVE=1` a dedenie profilov:** Ľubovoľná skratka (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) alebo kľúč `.env` (`USE_*=0`) prepíše predvolené hodnoty. `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) vypne všetky experimentálne funkcie naraz. Staršie `.env` súbory automaticky dedia nové predvolené nastavenia.
   - **Natívny Wayland a PipeWire smerovanie:** Načítava bezpečné kľúče relácie z `$XDG_CONFIG_HOME/environment.d/*.conf` s prioritou `Env volajúceho > .env hry > environment.d > Inteligentné predvolené hodnoty`. Udržiava natívny `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) a dynamický most `PROTON_DISCORD_BRIDGE=1` (prepis `SAP_DISCORD_IPC=0|1`). `LD_PRELOAD` je predvolene čisté (`KEEP_OVERLAY=1` zachová Steam Overlay; `NO_OVERLAY=1` ho vypne).
   - **Tiché spúšťanie a izolácia SDL v XWaylande:** Predvolené je `NO_GUI=1` (`FORCE_GUI=1` alebo `steam-auto-run --configure <APPID>` otvorí dialóg). V režime `USE_XWAYLAND=1` sa exportuje ako `SDL_VIDEODRIVER=x11`, tak aj `SDL_VIDEO_DRIVER=x11`.
   - **Ochrana Hunt: Showdown 1896 (`AppID 594650`):** Vynucuje `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` a `USE_NET_OPT=1` bez konfliktu s `USE_STEAM_CONTROLLER`. Príkaz `steam-auto-run --doctor` a `steam-auto-ui` kontrolujú `CompatToolMapping` v `config/config.vdf` (odporúčané `Proton 11.0-2` alebo `Proton Hotfix`). Voliteľné `SHARPEN=1` pri `594650` používajte opatrne vzhľadom na pravidlá Crytek/EAC pre post-processing vrstvy Vulkan.
   - **Steam Controller 2026 a Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (predvolené): deteguje hardvér Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) v `/sys/bus/usb/devices/*` a `/sys/class/hidraw/*` (vrátane BLE) a volí `wayland-hdr` na Waylande (alebo `xwayland` na X11).
     - `wayland-hdr`: zachová natívny `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) bez réžie `LD_PRELOAD`, potlačí `WAYLANDDRV_RAWINPUT`, exportuje `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (bez tokenu `sdlinput`), posiela `steam steam://forceinputappid/<APPID>` s `udevadm monitor` (debounce >= 2 s) a pri ukončení obnovuje rozloženie plochy (`steam://forceinputappid/413080`, potom `0`) v obsluhe `EXIT`/`INT`/`TERM`.
     - `xwayland`: záložný režim (`USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0`, bez `sdlinput`).
     - `off` (`0`): vypne všetky prepisovacie pravidlá smerovania. Staršie `USE_STEAM_CONTROLLER=1` sa mapuje na `wayland-hdr` alebo `xwayland`.
   - **Moderný DX12 + Safe DX12:** Na AMD exportuje `PROTON_NATIVE_AGS=1` a pri `USE_SAFEDX12=0` aj `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (pri `SAFEDX12=1` nastaví `VKD3D_CONFIG=dxr12` a vynechá `vkd3dbindlesstb`).
6. **Mapovanie tokenov kompatibility a odstránenie vyradených premenných:** Spravované funkcie sa bez prepísania existujúcich používateľských hodnôt pripoja do `PROTON_ADD_CONFIG` aj `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Vyradené premenné Protonu/Wine uvedené v `share/rules.json` (`retired_proton_vars`) sú automaticky odstránené pri spustení a vyčistené príkazom `steam-auto-sync --sanitize`.
7. **Automatické HDR v KDE Plasma 6 (`AUTO_HDR_SWITCH=1` predvolene na Waylande):** Aktivuje sa automaticky pre spustenia mimo XWayland a Gamescope, ak je dostupný `kscreen-doctor` a nastavené `DXVK_HDR=1` (alebo `USE_HDR=1`). Ak je HDR už zapnuté, nevykoná žiadnu zmenu (bez blikania); inak zapne HDR pred štartom a po ukončení vráti SDR v obsluhe `EXIT`/`INT`/`TERM`. Vypnutie: `AUTO_HDR_SWITCH=0` alebo `DXVK_NO_HDR=1`.
8. **Tiché meranie frametime (`BENCH=1`):** Spustí MangoHud v skrytom CSV režime (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), po ukončení spracuje frametime, pridá `Avg FPS`, `1% Low FPS` a `P99 (ms)` do `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` a vymaže dočasné CSV súbory.
9. **Trojfázové samoopravné zotavenie po pádoch:** Automaticky zachytí tak rýchle/oneskorené pády (`< 60s` nenulový koniec, nastaviteľné cez `SAP_CRASH_THRESHOLD_SEC`), ako aj zamrznutia GPU `amdgpu` / ring-timeout (`journalctl`), coredumpy Wine/Protonu (`coredumpctl`) a signatúry `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (aj keď wrapper Steamu vráti `exit_code=0`). Eskaluje deterministicky podľa AppID:
   - **Pád 1 -> Fáza 1 (`SAFE_LAYERS`):** ak bola aktívna ktorákoľvek z experimentálnych volieb (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), uloží pre ne `=0`, premaže shader cache hry (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) a zapíše `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` do `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Ak bolo všetkých šesť už `0`, rovno preskočí do Fázy 2.
   - **Pád 2 -> Fáza 2 (`CONSERVATIVE_XWAYLAND`):** uloží `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Pád 3+ -> Fáza 3 (`SAFE_BASELINE`):** uloží `USE_SAFE_BASELINE=1` a zredukuje voliteľné prepisy Proton/DXVK/VKD3D na čistý základ (`RECOVERY_STAGE=3`).
   - Počítadlo pádov sa automaticky vynuluje po úspešnej relácii (`>= 120s`, `exit_code=0`, bez pádových signálov) so zachovaním funkčného profilu `.env`. Stavové súbory automaticky expirujú a archivujú sa do `recovery-archive/` po aktualizácii Protonu/Mesy alebo po >30 dňoch. Príkaz `steam-auto-run --reset <APPID>` (alebo **Reset Profile** v `steam-auto-ui`) zmaže tak `.env`, ako aj stav zotavenia. Obnova rozloženia plochy pre Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) beží vždy v obsluhe `EXIT`.
10. **Životný cyklus plánovača a siete:** Spúšťa cez reťazec `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (iba ak je `ananicy-cpp.service` neaktívna) -> priame spustenie, s voliteľným `PRIME=1` (`prime-run`). Ak je `USE_NET_OPT=1`, `steam-net-boost` vykonáva referenčne počítané `on`/`off` s `flock`, pričom zachováva statický koreňový CAKE a hierarchie HTB + listový CAKE.

---

## Jednotné ovládacie centrum (`steam-auto-ui`)

Spustite `steam-auto-ui` z ponuky aplikácií, príkazom `steam-auto-run --ui` alebo priamo:

```bash
steam-auto-ui                 # Automaticky zvolí Qt6 GUI (PyQt6/PySide6) alebo curses TUI
steam-auto-ui --gui           # Vynúti natívne okno Qt6 GUI
steam-auto-ui --tui           # Vynúti curses TUI zo stdlib (funguje cez SSH)
steam-auto-ui --lang sk       # Spustí s explicitným jazykom UI (podporovaných 27 jazykov)
steam-auto-ui --check         # Spustí bezhlavú samokontrolu (vypíše JSON diagnostiku)
```

`steam-auto-ui` automaticky rozpozná systémové locale z `LC_ALL` / `LC_MESSAGES` / `LANG` a v Qt6 GUI poskytuje rozbaľovací výber jazyka za behu (v `curses` TUI kláves `L`) na okamžité prepínanie medzi všetkými 27 jazykmi (vrátane `sk`) bez reštartu.

### Päť synchronizovaných pohľadov

1. **Hry a profily (Games & Profiles):** Filtrovateľná tabuľka titulov Steam a položiek mimo Steam zo `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), štítok upscaler SDK (`AUTO_UPSCALER_INFO`), predvyplnenie inteligentných predvolených hodnôt a živá validácia vzájomného vylúčenia pre všetkých 18 ovládacích prvkov profilu (vrátane `AFMF Frame Generation (afmf-linux)` so zámkom pre `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` a 4-režimového prepínača `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 rýchlych presetov (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), živý náhľad **Resolved Effective Env**, `Dry-Run Preview`, prechod do `Benchmarks` a `Reset Profile`.
2. **Systém a telemetria (System & Telemetry):** Neblokujúci živý výpis z `steam-auto-run --doctor`, stav `scxctl get` / `sched_ext`, verzie nainštalovaného stacku (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), využitie shader cache (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), upozornenia na downgrade git/AUR balíkov z `/var/log/pacman.log`, VRAM/vyťaženie/teplota GPU, priepustnosť a `av_delay` z `tc -s qdisc` pre LAN (`10:`) vs WAN (`20:`/root) a stav `vr-mode status`.
3. **Synchronizácia knižnice (Library Sync):** Živý ochranný banner stavu bežiaceho Steamu a jedno-klikové akcie `--report`, `--sanitize --dry-run`, `--sanitize` (odmietnuté, kým Steam beží) a `--migrate-cachy-run`.
4. **Logy a obnova (Logs & Recovery):** Prehliadanie `last-launch.log` a `last-<APPID>.log`, kontrola upozornení `crash_hint` a aktivácia núdzového režimu jedným kliknutím (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarky (Benchmarks):** Filtrovateľná porovnávacia tabuľka meraní frametime z `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orchestrácia VR (`vr-run`)

Vo Steame nastavte **Vlastnosti > Všeobecné > Možnosti spustenia** pre VR tituly na:

```text
vr-run %command%
```

- Odstráni zdedené prepisy pre klasické monitory (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) a explicitne exportuje `DISABLE_AFMF=1`.
- Automaticky vyberie dedikovanú GPU s najväčšou VRAM cez `MESA_VK_DEVICE_SELECT` a na AMD GPU nastaví `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`.
- Dynamicky zistí cesty OpenXR/OpenVR pre WiVRn a xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) a nakonfiguruje `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` a `LD_LIBRARY_PATH` bez prepísania explicitných používateľských nastavení.
- Referenčne počíta `vr-mode on` / `vr-mode off` v `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (s `flock`), ak je nainštalovaný `vr-mode` (`VR_AUTO_MODE=0` funkciu vypne).
- Používa rovnaký reťazec plánovača zohľadňujúci `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> priamy `exec`).
- Vyhodnotené premenné si môžete kedykoľvek prezrieť príkazom `vr-run --dry-run`.

`steam-auto-run` automaticky obchádza SteamVR (`250820`) a spustenia s `-vr`/`--vr`; `steam-auto-sync` pre VR tituly automaticky priraďuje a zachováva `vr-run %command%`.

---

## Synchronizácia knižnice Steam (`steam-auto-sync`)

Pred zápisom do `localconfig.vdf` Steam úplne ukončite:

```bash
steam-auto-sync --report              # Audit knižnice a shortcuts.vdf len na čítanie
steam-auto-sync --print-library-paths # Zobrazí všetky objavené knižnice Steam
steam-auto-sync --dry-run             # Náhľad úprav
steam-auto-sync                       # Vloží steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Náhľad čistenia starých prepínačov
steam-auto-sync --sanitize            # Vyčistí neplatné/osirelé prepínače (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migruje staršie profily cachy-run
steam-auto-sync --remove              # Odstráni obal steam-auto-run
```

- Zálohy `localconfig.vdf.bak.*` s časovou pečiatkou sa automaticky prerezávajú podľa `--keep-backups N` (predvolene `10`; `0` ponechá všetky).
- Konkrétne AppID môžete vylúčiť ich uvedením (jedno na riadok, komentáre `#` sú povolené) v `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Sledovač auto-synchronizácie systemd (`./install.sh --with-auto-sync` alebo `steam-auto-sync --install-systemd`) pri zmene manifestov Steam spúšťa `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`.

---

## Referencia CLI a profilov

### Príkazy

| Účel | Príkaz |
| --- | --- |
| Audit pripravenosti systému | `steam-auto-run --doctor` (alias `--check-system`) |
| Upratanie zastaraných stavových súborov a cache | `steam-auto-run --doctor --clean-stale` |
| Export diagnostického balíka | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Náhľad spúšťacieho prostredia (JSON) | `steam-auto-run --dry-run --json APPID` |
| Opätovné použitie rozloženia Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Spustenie ovládacieho centra (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` alebo `steam-auto-run --ui` |
| Inšpekcia hry (čitateľná pre človeka) | `steam-auto-run --inspect APPID` |
| Inšpekcia hry (JSON) | `steam-auto-detect --inspect --json APPID` |
| Interaktívna zmena profilu | `steam-auto-run --configure APPID` |
| Náhľad výsledného spúšťacieho prostredia | `steam-auto-run --dry-run APPID` |
| Reset uloženého profilu | `steam-auto-run --reset APPID` |
| Zoznam uložených profilov | `steam-auto-run --list-profiles` |
| Zobrazenie posledného logu spustenia | `steam-auto-run --last-log [APPID]` |
| Náhľad spúšťacieho prostredia VR | `vr-run --dry-run` |
| Čistenie shader cache Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Aktualizácia Proton-CachyOS SLR a toolchain | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Kontrola sieťového pomocníka (len na čítanie) | `steam-net-boost status [IFACE]` |

### Kľúče uložených profilov `.env` a prepisy prostredia

Súbory profilov sa nachádzajú v `~/.config/steam-auto-profiler/profiles/<APPID>.env` a akceptujú iba povolený zoznam kľúčov vo formáte `KEY=VALUE` (substitúcie príkazov shellu a neznáme kľúče sa bezpečne ignorujú):

| Kľúč `.env` | Prepis v prostredí | Účinok |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Vynúti XWayland namiesto natívneho Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Vypne upgrade FSR 4 na úrovni ovládača (predvolene `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Voliteľné generovanie snímok (predvolene `0` pre najnižšiu latenciu); vypína `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF a VRR limity |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Voliteľné `VK_LAYER_AFMF` (predvolene `0`); vypína `PROTON_VKD3D_LOWLATENCY`, použije polovičný VRR limit; blokované pre anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Mostík OptiScaler (auto `1` na AMD RDNA 3/4 `legacy-upscaler`; blokovaný pre `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Zapne doostrovanie `dls:cas` `vkBasalt` (vypnuté pri FSR 4/OptiScaler; pri `594650` s výhradou Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Preset vkBasalt (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `VKBASALT_TOGGLE_KEY=Pause`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Vynechá experimentálne prepínače `VKD3D_CONFIG` a token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktivuje sieťový QoS relácie cez `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Uprednostní natívnu emuláciu SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Zachová `LD_PRELOAD` pre Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Pridá `--in-process-gpu` pre spúšťače založené na CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Vypne NTSync pre staršie tituly |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Vypne dekorácie správcu okien |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Vlastný limit snímok DXVK/VKD3D (`0` obmedzenie vypína) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Použije rezervu `-6%` voči frekvencii monitora (napr. `225 FPS` pri 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Povolí blokovanie skratiek vo Wine Wayland (predvolene `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` vypína) | Automaticky zapne HDR v KDE Plasma 6 pri štarte a po ukončení vráti SDR (predvolene `1` na Waylande) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA front `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (predvolene `0` na RDNA 4 / Mesa 27) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D zvuk iba pre slúchadlá (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`); `0` na reproduktoroch a tituloch s vlastným binaurálnym zvukom (napr. `594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Voliteľné OpenAL Soft HRTF cez vyrovnávaciu pamäť `ALSOFT_CONF` (predvolene `0`; neprepíše `ALSOFT_CONF` ani `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Posun DX12 v µs (predvolene `150` všeobecne, `200` súťažné) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Voliteľný posun v µs zlúčený do `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Voliteľná voľba zlúčená do `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Výber modelu FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; potlačí konfliktné `wmma_rdna3_workaround` `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Natívne RADV `VK_AMD_anti_lag` v Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; predvolene `1` na AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (predvolene `0` na RDNA 4 / `#39` a pri `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Vulkan dekódovanie videa v Mesa 27.0 (`RADV_EXPERIMENTAL=video_decode`; predvolene `1` na AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (predvolene `1` mimo anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Voliteľné experimentálne príznaky RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (predvolene `0`) |
| — | `SAP_NO_CACHE=1` | Obíde trojvrstvovú vyrovnávaciu pamäť hardvéru/audia/hry (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Hlavný prepínač vypínajúci všetky experimentálne predvolené nastavenia |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Smerovanie Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` zachováva Wayland+HDR a `forceinputappid` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Spustí tichý CSV benchmark v MangoHud a uloží JSON súhrn |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Tiché spúšťanie je predvolené (`NO_GUI=1`); `FORCE_GUI=1` alebo `NO_GUI=0` otvorí dialóg `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Exportuje premenné indikátora HUD pre FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Pripojí `-vulkan` / spustí cez `prime-run` |
| — | `GAMEID=umu-<appid>` | Rozpozná AppID pre UMU / Lutris / Heroic |

### Priestorový 3D zvuk iba pre slúchadlá a virtuálne uzly PipeWire

- **Zásada:** Steam Audio v Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token `spatialsound`) sa zapína **iba** pre slúchadlové výstupy. Reproduktory zostávajú na hodnote `0`.
- **Označovanie virtuálneho PEQ / reťazca filtrov:** `winepipewire.drv` číta `device.form-factor` priamo z uzla PipeWire. Pridajte štandardné metadáta do `capture.props` virtuálneho slúchadlového výstupu (a spustite `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Ak metadáta chýbajú, `steam-auto-detect` dohľadá cieľový uzol reťazca (`target.object`, `node.link-group`, linky `pw-dump`, `pw-link -l`) a `steam-auto-run --doctor` vypíše nápoveď `[INFO]`.
- **Zákaz dvojitého HRTF:** Nevrstvite externé SOFA priestorové filtre v PipeWire cez Steam Audio / Windows Sonic a pre tituly so vstavaným binaurálnym zvukom (napr. `594650` CrySpatial) ponechajte `USE_SPATIAL_SOUND=0`. Parametrický ekvalizér (PEQ) s HRTF nekoliduje.

### Aktualizátor Proton-CachyOS SLR a kanál `-llvm`

`steam-auto-proton-update` udržiava zostavenia Proton-CachyOS SLR aktuálne a podporuje výber predvoleného reťazca nástrojov `gcc` alebo experimentálneho `llvm`:

```bash
steam-auto-proton-update --toolchain gcc
steam-auto-proton-update --toolchain llvm --set-toolchain
steam-auto-proton-update --audit-contract
```

Voľba `--set-toolchain` uloží výber do `proton-updater.conf` a `--audit-contract` overí zmluvu premenných a tokenov kompatibility Proton-CachyOS.

---

## Lutris, Heroic, Faugus a UMU

- **Lutris:** Zapnite pokročilé nastavenia, vyberte `proton-cachyos-slr` (alebo svoje zostavenie Protonu), vypnite Lutris runtime, uprednostnite systémové knižnice a nastavte predponu príkazu na `steam-auto-run`.
- **Heroic / Faugus:** Vyberte `proton-cachyos-slr` a pridajte `steam-auto-run` ako wrapper / predponu príkazu.
- **UMU / Protonfixes:** Podľa potreby exportujte `PROTON_VERB=waitforexitandrun` a `GAMEID=umu-<appid>`.

---

## Riešenie problémov

- **Rýchly pád na Waylande alebo DX12:** Otvorte kartu **Logs & Recovery** v `steam-auto-ui` (alebo spustite `steam-auto-run --last-log APPID`) a použite núdzový režim (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), prípadne spustite `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Hry s anti-cheatom sa nespustia:** Použite `proton-cachyos-slr` (Steam Linux Runtime) a spustite `steam-auto-run --doctor` na overenie EAC v2, `/dev/ntsync` a `vm.max_map_count`.
- **Export diagnostiky a upratanie:** Spustite `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` alebo `steam-auto-run --doctor --clean-stale`.
- **Steam vracia pôvodné možnosti spustenia:** Pred spustením `steam-auto-sync` alebo `steam-auto-sync --sanitize` Steam úplne ukončite.
- **Správanie Steam Overlay na Waylande:** Predvolene zostáva `LD_PRELOAD` na natívnom Waylande čisté; pre zachovanie prekrytia Valve nastavte `KEEP_OVERLAY=1` pre konkrétnu hru (`XWAYLAND=1` len ako ručnú zálohu). Korektné `SIGTERM` (`exit_code=143`) z viacstupňových spúšťačov nespúšťa falošný núdzový režim.
- **Nesprávny alebo chýbajúci VRR limit:** Nastavte explicitne `VRR_CAP=<fps>`, zadajte `VRR_CAP=0` na vypnutie alebo `VRR_MINUS_MARGIN=1` pre rezervu `-6%`. V Gamescope exportuje limity DXVK/VKD3D iba explicitné `VRR_CAP`.
- **Kontrola sieťového QoS:** Spustite `steam-net-boost status` (bez oprávnení root, len na čítanie). Pre automatický sieťový QoS relácie nainštalujte root pomocník príkazom `./install.sh --with-net-boost`.

Pozrite si aj [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) a [i18n Index](../README.md) so všetkými 27 jazykovými verziami.
