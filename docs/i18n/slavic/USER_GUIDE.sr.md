# Кориснички водич за Steam Auto-Profiler

> 🌐 [English User Guide](../../USER_GUIDE.md) | [ARCHITECTURE](../../ARCHITECTURE.md) | [TROUBLESHOOTING](../../TROUBLESHOOTING.md) | [FAQ](../../FAQ.md) | [i18n Index](../README.md)

Овај водич покрива потпуну инсталацију, тиху оркестрацију покретања стандардних и VR игара унутар званичног Steam покретача, нативну интеграцију Wayland и PipeWire сесије, контролни центар `steam-auto-ui`, синхронизацију библиотеке (`localconfig.vdf`), бенчмаркинг, рутирање Steam Controller 2026 за Wayland+HDR, подразумеване поставке са приоритетом ниске латенције (генерисање фрејмова `MLFG=1` / `AFMF=1` само по изричитом избору), декларативни регистар `share/rules.json`, трослојни самообнављајући кеш (`SAP_NO_CACHE=1`), 3D просторни звук само за слушалице, заштите стабилности за RDNA 4, фино подешене `dls:cas` пресете за `vkBasalt` са уклањањем шума, канал `-llvm` за Proton-CachyOS, команде `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, аутоматски HDR за KDE Plasma 6, паметни тростепени самоопоравак после пада са аутоматским истеком, аутоматско чишћење Mesa кеша шејдера, главну опцију искључења `CONSERVATIVE=1` и решавање проблема за **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler је лагани Bash/Python покретач и контролни центар за Linux који проверава Steam AppID (или пречицу за игру ван Steam-а), примењује контекстно прилагођен профил са строгим заштитним правилима за драјвере, апскејлере и анти-чит системе и покреће постојећу команду игре. Никада не пакује нити убризгава спољно Proton окружење за извршавање.

---

## Захтеви

- Linux десктоп сесија (KDE Plasma 6 / Wayland, GNOME, wlroots или X11), Bash 5+, Python 3.10+, Steam и стандардни системски алати.
- Опциони нативни GUI контролног центра: `PyQt6` или `PySide6` (аутоматски се пребацује на `curses` TUI из стандардне библиотеке без спољних зависности).
- Опциони дијалози са контролном листом пре покретања: `kdialog` или `zenity`.
- Опционо тихо мерење времена фрејмова (frametime benchmarking): `mangohud`.
- Опциони мрежни помоћник за сесију: `tc`, `ip` и `ethtool` (`sudo` је потребан само током инсталације са `--with-net-boost`).

---

## Инсталација и ажурирања

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` копира свих осам извршних датотека (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` и `steam-auto-proton-update`) у `~/.local/bin`, инсталира дељени декларативни регистар `share/rules.json` у `~/.local/share/steam-auto-profiler/rules.json`, инсталира десктоп пречицу (`~/.local/share/applications/steam-auto-profiler.desktop`), креира `~/.config/steam-auto-profiler/profiles` и додаје свих шест подешених `dls:cas` пресета за `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, са подразумеваним `VKBASALT_TOGGLE_KEY=Pause`). Уверите се да је `~/.local/bin` у променљивој `PATH`.

Опционе заставице инсталатера могу се комбиновати:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: инсталира `/usr/local/bin/steam-net-boost` (уз системске копије осталих скрипти), `/usr/local/share/steam-auto-profiler/rules.json` и уско ограничено sudoers правило без лозинке за `steam-net-boost`.
- `--compat-cachy-run`: уклања евентуални застарели `/usr/local/bin/cachy-run.bak` и инсталира прослеђујући shim `/usr/local/bin/cachy-run` ка `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): инсталира и омогућава корисничку systemd јединицу `steam-auto-profiler-sync.path` и пратећи oneshot сервис за све пронађене Steam библиотеке.
- `--with-proton-updater`: инсталира и омогућава дневни кориснички systemd тајмер `steam-auto-proton-update.timer` за Proton-CachyOS SLR (`gcc` или `--toolchain llvm` издања).
- `--with-steam-controller`: инсталира `/etc/udev/rules.d/61-steam-controller-2026.rules` за Steam Controller 2026 (`Triton`/`Proteus`) и Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) са доследним `ACTION!="remove"` правима `uaccess`/`uucp` за `usb`, `hidraw` и `ttyACM*` (фирмвер), `ID_MM_DEVICE_IGNORE=1` (`ModemManager` игнорисање) и онемогућеном селективном USB суспензијом ради нулте латенције (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: инсталира `/usr/local/bin/steam-auto-clean-shaders` и `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` који се покрећу при `Upgrade` пакета `mesa`, `mesa-git`, `lib32-mesa` и `lib32-mesa-git` како би ажурирања Mesa драјвера аутоматски очистила застареле кешеве шејдера.
- `--with-completions`: инсталира допуне команди за `bash`, `zsh` и `fish` за свих осам алата у корисничке XDG директоријуме допуна (или у `/usr/share/...` уз `--system`).
- `--with-man`: инсталира `man(1)` странице за свих осам алата у `~/.local/share/man/man1/` (или у `/usr/share/man/man1/` уз `--system`).
- `--system`: инсталира опционе допуне и `man` странице у системске директоријуме `/usr/share/...` уместо корисничких XDG директоријума.
- `--uninstall`: уклања инсталиране извршне датотеке, `rules.json`, десктоп ставку, опционе допуне/`man` странице, мрежни помоћник/sudoers правило, udev правила за Steam Controller, Mesa pacman куку, слој компатибилности и корисничке systemd јединице.

За ажурирање постојећег локалног репозиторијума:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Проверите спремност система пре синхронизације игара:

```bash
steam-auto-run --doctor
```

---

## Комплетан ланац покретања (End-to-End)

1. **Одређивање AppID-а:** Проверава редом `SteamAppId`, `STEAM_COMPAT_APP_ID`, затим `GAMEID` (уклањајући евентуални префикс `umu-` за Lutris/Heroic/UMU).
2. **Откривање библиотека и пречица:** `steam-auto-detect` претражује основне Steam директоријуме и секундарне библиотеке у `libraryfolders.vdf`, чита `appmanifest_<APPID>.acf`, или у режиму само за читање прелази на бинарни `userdata/*/config/shortcuts.vdf`, а затим извршава једнопролазни `find` до 10 нивоа дубине (изостављајући `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Петостепени приоритет класификације:**
   - **1. `competitive-anticheat`:** Познати такмичарски AppID или детектовани анти-чит runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE итд.). Искључује OptiScaler, MLFG, vkBasalt и асинхрони DXVK; укључује ниску латенцију и мрежни QoS за сесију.
   - **2. `vr`:** Детектовани `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` или заставице пречице `vr-run`/`-vr`. Извози `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Модуларни FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Омогућава надоградњу на FSR4 на нивоу драјвера (`PROTON_FSR4_UPGRADE=1` или `PROTON_FSR4_RDNA3_UPGRADE=1` на AMD RDNA 3).
   - **4. `legacy-upscaler`:** Старије DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) или FSR 2/3.0 DLL библиотеке. Поставља `AUTO_OPTISCALER=1` и смернице у `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Безбедан нативни Wine Wayland + VRR профил ниске латенције.
4. **Ограничавање фрејмова за VRR:** Експлицитни `VRR_CAP=<fps>` увек има предност (`VRR_CAP=0` искључује ограничење). У супротном се активна фреквенција освежавања екрана очитава преко `kscreen-doctor` (активни `*` режим у KDE Plasma 6 или старији `Hz`), `wlr-randr` или `xrandr` и подразумевано примењује 1:1 (`240 FPS` на 240 Hz). Укључите `VRR_MINUS_MARGIN=1` за опциону `-6%` VRR безбедносну маргину (`hz * 94 / 100`, нпр. `225 FPS` на 240 Hz). У Gamescope сесијама DXVK/VKD3D ограничења се изостављају осим ако `VRR_CAP` није експлицитно задат.
5. **Заштитна правила међусобног искључивања:**
   - **FSR 4 / OptiScaler + vkBasalt:** Увек намеће `ENABLE_VKBASALT=0` када је активан `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` или `USE_OPTISCALER=1` (спречава двоструко изоштравање и HDR10 клипинг).
   - **MLFG + ниска латенција / VRR ограничења:** `MLFG=1` (`USE_MLFG=1`) извози `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, поништава `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` и `DXVK_FRAME_PACE`, и извози `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` на AMD RDNA 3. Када је `USE_MLFG=0` и VRR ограничење активно, извози се `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Матрица ниске латенције и паметних подразумеваних поставки (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, трослојни кеш):**
     - **Дељени декларативни регистар и трослојни кеш:** Заједнички PCI ID-ови графичких картица, анти-чит AppID-ови, скупови управљаних и застарелих Proton променљивих, називи `vkBasalt` пресета и заштите по игри чувају се у `share/rules.json` (са уграђеним резервним вредностима). `steam-auto-detect` одржава трослојни самообнављајући кеш (`hw.env`, `audio.env`, `app-<APPID>.env`); можете га заобићи у сваком тренутку преко `SAP_NO_CACHE=1`.
     - **Подразумеване поставке AMD RADV драјвера (безбедне за СВЕ класе укључујући `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` подразумевано на RDNA 4 / Mesa 27 (`1` на RDNA 3 за наслове ван UE/Godot без посебних заштита; укључивање преко `TRANSFER_QUEUE=1` поставља `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD, када је `USE_MLFG=0` -> нативни `VK_AMD_anti_lag` у Mesa 26.3+/27.0 уз `ENABLE_LAYER_MESA_ANTI_LAG=0`) и `USE_VK_VIDEO_DECODE=1` (AMD -> дедупликовани `RADV_EXPERIMENTAL=video_decode`). Експерименталне RDNA 4 рачунске заставице (`hic,bfloat16,msrtss`) остају опционе преко `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge као подразумевани режим (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Подразумевано укључен за Proton наслове без анти-чита (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, ван заштићених игара), извози `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` опште / `200` такмичарски), `PROTON_FSR4_UPGRADE=1` на RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` на RDNA 3 за Proton-CachyOS), опциони `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, аутоматски уклања конфликтни `wmma_rdna3_workaround` према `#364`), аутоматски `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` на PipeWire излазима за слушалице, `PROTON_NATIVE_AGS=1` на AMD-у, `PROTON_USE_WOW64=1` (`wow64`) и `WAYLANDDRV_RAWINPUT=1` (извози се **само** када је `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` и режим Steam Controller је `off`). Чврсто блокиран (`=0`) у `competitive-anticheat`, `AppID 594650` и нативним Linux играма. Старије картице са Vulkan-ом <1.3 без анти-чита аутоматски бирају `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) укључује XWayland заштиту свесну верзије за Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Слој Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Подразумевано искључен (`LOW_LATENCY_LAYER=0`) на RDNA 4 (`Korthos-Software/low_latency_layer#39`) и кад год је активан `PROTON_VKD3D_LOWLATENCY=1`; аутоматски се активира на старијим AMD конфигурацијама без анти-чита са `sl.reflex.dll`, `sl.interposer.dll` или `nvngx_dlss*.dll` када је безбедно. Чврсто блокиран (`=0`) при `MLFG=1`, у `competitive-anticheat` и у нативним Linux играма.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` на AMD RDNA 3/4 `legacy-upscaler`):** Аутоматски активира `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) на AMD RDNA 3/4 Proton насловима без анти-чита са DLSS/XeSS/FSR 2 DLL библиотекама без нативног FSR 3.1+ и међусобно искључује `USE_AFMF=1` (`DISABLE_AFMF=1`) како се OptiScaler и `VK_LAYER_AFMF` никада не би слагали на swapchain-у. Чврсто закључан на искључено у `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` и нативном Linux-у; искључење преко `OPTISCALER=0`, `USE_OPTISCALER=0` или `CONSERVATIVE=1`.
     - **Заштите за Unreal Engine 4/5 и стабилност compute ring-а на RDNA 4 (`AUTO_ENGINE_UE=1`):** Препознаје структуру UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), подразумевано поставља `USE_TRANSFER_QUEUE=0` и `USE_BLEEDING_EDGE=0` на AMD RADV (осим уз изричит захтев), задржава `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` и безбедне `VKD3D_CONFIG` поставке и примењује наменске заштите против замрзавања compute ring-а на RDNA 4 за Forza Horizon 6 (`2483190`) и Deep Rock Galactic (`548430`).
     - **Генерисање фрејмова са приоритетом ниске латенције (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` подразумевано):** И `MLFG` и кориснички слој `afmf-linux` (`VK_LAYER_AFMF`, активиран преко `enable_environment: {"AFMF_ENABLE": "1"}`) остају подразумевано искључени да би DX11/DX12 механизми ниске латенције остали активни. Када се изричито укључи за наслов без анти-чита и ван VR-а (`AFMF=1` / `USE_AFMF=1`), `steam-auto-run` извози `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` под Gamescope-ом, искључује `PROTON_VKD3D_LOWLATENCY`, преполовљава `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` на `floor(VRR_CAP / 2)` (нпр. основа `120 FPS` на 240 Hz VRR), задржава нативни RADV Anti-Lag, међусобно искључује `MLFG=1` и чврсто закључава `DISABLE_AFMF=1` за `competitive-anticheat`, `AppID 594650`, `vr` и `vr-run`.
     - **Изричито искључење са `=0`, `CONSERVATIVE=1` и наслеђивање профила:** Свака скраћеница (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) или `.env` кључ (`USE_*=0`) чисто замењује паметне подразумеване поставке; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) истовремено искључује све експерименталне поставке; старије `.env` датотеке без нових кључева аутоматски наслеђују тренутне подразумеване вредности.
     - **Рутирање нативног Wayland overlay-а и PipeWire сесије:**
       - **Учитавање `environment.d/*.conf` уживо:** `steam-auto-run` и `steam-auto-detect` учитавају безбедне кључеве сесије (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) из `$XDG_CONFIG_HOME/environment.d/*.conf` са строгим редоследом приоритета (`Caller Env > Per-Game .env > environment.d > Smart Defaults`).
       - **Политика званичног Steam покретача:** Задржава нативни `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + динамички `PROTON_DISCORD_BRIDGE=1` (аутоматски активан када се открије IPC socket или процес за Discord/Vesktop/Equibop; измена преко `SAP_DISCORD_IPC=0|1`) унутар званичног Steam-а. Чува наслеђени `MESA_SHADER_CACHE_MAX_SIZE` (задаје `16G` само ако није постављен) и држи `LD_PRELOAD` чистим (`KEEP_OVERLAY=1` чува Valve-ов overlay под нативним Wayland-ом; `NO_OVERLAY=1` га искључује).
     - **Тиха покретања без дијалога и XWayland SDL изолација:** `NO_GUI=1` је подразумевана вредност па се игре без сачуваног `.env` профила покрећу одмах без прекидајућих `kdialog`/`zenity` прозора (укључите преко `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` или кроз `steam-auto-ui`). Под `USE_XWAYLAND=1` изричито се извозе и `SDL_VIDEODRIVER=x11` и `SDL_VIDEO_DRIVER=x11` како наслеђени `SDL_VIDEO_DRIVER=wayland` не би процурео у XWayland игре попут `AppID 594650`.
   - **Заштита компатибилности за Hunt: Showdown 1896 (`AppID 594650`):** Намеће `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` и `USE_NET_OPT=1` без сукоба са `USE_STEAM_CONTROLLER`. Изричити избор `SHARPEN=1` активира `sharp-taa.conf` (`dls:cas` са уклањањем шума, `depthCapture = off`, `enableOnLaunch = True`, без гаме/тонмапа), уз напомену о компатибилности Crytek-а и EAC-а са ReShade-ом и overlay-има. И `steam-auto-run --doctor` и `steam-auto-ui` проверавају `CompatToolMapping` у `config/config.vdf` за `594650` и упозоравају ако није постављен или показује на `proton-cachyos*` (препоручују `Proton 11.0-2` или `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (подразумевано): препознаје Valve хардвер из 2026. (`28de:{1302,1303,1304,1305,1005,1007}`) преко `/sys/bus/usb/devices/*` и `/sys/class/hidraw/*` (укључујући BLE) и бира `wayland-hdr` на Wayland сесијама (или `xwayland` на X11).
     - `wayland-hdr`: задржава нативни `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) без присилног `LD_PRELOAD` оптерећења overlay-а, потискује `WAYLANDDRV_RAWINPUT`, извози `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (изоставља `sdlinput`), покреће позадински надзор који примењује `steam steam://forceinputappid/<APPID>` (~3s + потврдни сигнал ~8s) и прати `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounce >= 2s) за поновну примену при поновном повезивању контролера, и враћа Desktop распоред (`steam://forceinputappid/413080` па `0`) у јединственом `EXIT`/`INT`/`TERM` trap-у.
     - `xwayland`: резервни режим који намеће `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`) за моторе који захтевају Steam Input под XWayland-ом.
     - `off` (`0`): искључује сва правила рутирања за Steam Controller. Наслеђени `USE_STEAM_CONTROLLER=1` мапира се на `wayland-hdr` на Wayland-у или `xwayland` на X11.
   - **Модерни DX12 + Safe DX12:** На AMD-у извози `PROTON_NATIVE_AGS=1` и `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` када је `USE_SAFEDX12=0` (поставља `VKD3D_CONFIG=dxr12` и изоставља `vkd3dbindlesstb` када је `SAFEDX12=1`).
6. **Мапирање токена компатибилности и уклањање застарелих променљивих:** Управљане опције се додају без преписивања постојећих корисничких вредности у обе променљиве `PROTON_ADD_CONFIG` и `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Застареле Proton/Wine променљиве наведене у `share/rules.json` (`retired_proton_vars`) аутоматски се чисте при покретању и уклањају током `steam-auto-sync --sanitize`.
7. **Аутоматски HDR у KDE Plasma 6 (`AUTO_HDR_SWITCH=1` подразумевано на Wayland-у):** Активира се аутоматски за покретања ван XWayland-а и Gamescope-а када је доступан `kscreen-doctor` и активно `DXVK_HDR=1` (или `USE_HDR=1`). Проверава примарни активни излаз преко `kscreen-doctor -o`: ако је HDR већ укључен, не ради ништа без треперења; ако је искључен, укључује га пре покретања и враћа SDR у јединственом `EXIT`/`INT`/`TERM` trap-у. Искључење преко `AUTO_HDR_SWITCH=0` или `DXVK_NO_HDR=1`.
8. **Тихи frametime бенчмаркинг (`BENCH=1`):** Покреће MangoHud у скривеном CSV режиму (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), по изласку анализира времена фрејмова, додаје `Avg FPS`, `1% Low FPS` и `P99 (ms)` у `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` и брише привремене CSV датотеке.
9. **Тихи ескалирајући тростепени самоопоравак после пада:** Аутоматски хвата брзе и одложене падове (ненулти излаз за `< 60s`, подесиво преко `SAP_CRASH_THRESHOLD_SEC`, да не промакну кашњења процеса UE4 `CrashReportClient.exe`) КАО И језгрене догађаје `amdgpu` GPU-hang / ring-timeout (`journalctl`), Wine/Proton segfault дампове (`coredumpctl`) или потписе `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (чак и када Steam-ов `reaper`/`proton` врати `exit_code=0`). Детерминистички ескалира по AppID-у (видљиво у `--inspect` и `steam-auto-sync --report`):
   - **Пад 1 -> Фаза 1 (`SAFE_LAYERS`):** када је нека експериментална опција 1. фазе (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) била активна при паду, чува `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, брише Steam-ове кешеве шејдера за игру (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) и бележи `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` у `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Ако су свих шест заставица већ биле `0`, прескаче сувишну 1. фазу и прелази директно на 2. фазу уз брисање кешева.
   - **Пад 2 -> Фаза 2 (`CONSERVATIVE_XWAYLAND`):** ескалира на `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Пад 3+ -> Фаза 3 (`SAFE_BASELINE`):** чува `USE_SAFE_BASELINE=1` и уклања опционе Proton/DXVK/VKD3D поставке до минималних чистих Proton подразумеваних вредности (`RECOVERY_STAGE=3`).
   - Бројач узастопних падова аутоматски се ресетује након чисте сесије (`>= 120s`, `exit_code=0`, без сигнала пада), уз **очување** радних `.env` поставки опоравка захваљујући којима је игра прорадила. Датотеке стања опоравка аутоматски истичу и архивирају се у `recovery-archive/` након надоградње Proton-а или Mese или након >30 дана (старије датотеке без временске ознаке се чувају). Користите `steam-auto-run --reset <APPID>` (или **Reset Profile** у `steam-auto-ui`) за брисање `.env` профила и стања опоравка. Враћање Desktop распореда за Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) извршава се безусловно у `EXIT` trap-у при сваком паду.
10. **Животни циклус планера и мреже:** Извршава се кроз ланац `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (само када `ananicy-cpp.service` није активан) -> директно покретање, уз опциони `PRIME=1` (`prime-run`). Ако је `USE_NET_OPT=1`, `steam-net-boost` позива референтно бројани `on`/`off` са `flock` уз очување статичних коренских CAKE и HTB + лисних CAKE хијерархија.

---

## Јединствени контролни центар (`steam-auto-ui`)

Покрените `steam-auto-ui` из менија апликација, преко `steam-auto-run --ui` или директно:

```bash
steam-auto-ui                 # Аутоматски бира Qt6 GUI (PyQt6/PySide6) или curses TUI
steam-auto-ui --gui           # Присиљава нативни Qt6 GUI прозор
steam-auto-ui --tui           # Присиљава stdlib curses TUI (ради преко SSH)
steam-auto-ui --lang sr       # Покреће са експлицитним језиком интерфејса (подржано 27 језика)
steam-auto-ui --check         # Извршава headless самопроверу (исписује JSON дијагностику)
```

`steam-auto-ui` аутоматски детектује системски локал из `LC_ALL` / `LC_MESSAGES` / `LANG` и нуди падајући мени за промену језика уживо у Qt6 GUI (и тастер `L` у `curses` TUI) ради тренутног пребацивања између свих 27 језика (укључујући `sr`) без поновног покретања.

### Пет синхронизованих приказа

1. **Игре и профили (Games & Profiles):** Филтрирајућа табела Steam игара и Non-Steam ставки само за читање из `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), значка Upscaler SDK (`AUTO_UPSCALER_INFO`), унапред попуњене паметне подразумеване поставке и валидација међусобног искључивања уживо за свих 18 контрола профила (укључујући `AFMF Frame Generation (afmf-linux)` са аутоматским закључавањем/описом за `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` и четворорежимни изборник `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 брзих пресета (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), панел **Resolved Effective Env** уживо са одлагањем (извршава `steam-auto-run --dry-run` са опцијама у меморији и активним `Guard:` напоменама без уписа на диск), `Dry-Run Preview`, дугме за прелазак на `Benchmarks` и `Reset Profile` (одмах поново учитава паметне подразумеване поставке и Dry-Run испис).
2. **Систем и телеметрија (System & Telemetry):** Неблокирајући приказ уживо за `steam-auto-run --doctor`, стање `scxctl get` / `sched_ext`, верзије инсталираног стека (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), заузеће кеша шејдера (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), упозорења о downgrade-у git/AUR пакета из `/var/log/pacman.log`, VRAM/оптерећење/температура GPU-а, проток и `av_delay` из `tc -s qdisc` за LAN (`10:`) наспрам WAN (`20:`/root) и `vr-mode status`.
3. **Синхронизација библиотеке (Library Sync):** Упозоравајући банер уживо када је Steam покренут, плус акције једним кликом за `--report`, `--sanitize --dry-run`, `--sanitize` (одбијено док Steam ради) и `--migrate-cachy-run`.
4. **Логови и опоравак (Logs & Recovery):** Преглед `last-launch.log` и `last-<APPID>.log`, провера `crash_hint` упозорења и примена Безбедног режима једним кликом (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Бенчмаркови (Benchmarks):** Филтрирајућа упоредна табела `BENCH=1` мерења фрејмова (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR оркестрација (`vr-run`)

У Steam-у поставите **Properties > General > Launch Options** за VR наслове на:

```text
vr-run %command%
```

- Уклања наслеђене поставке за равне екране (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) и изричито извози `DISABLE_AFMF=1`.
- Аутоматски бира дискретну GPU са највише VRAM-а преко `MESA_VK_DEVICE_SELECT` и поставља `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` на AMD GPU-овима.
- Динамички открива WiVRn и xrizer OpenXR/OpenVR путање (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) и конфигурише `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` и `LD_LIBRARY_PATH` без преписивања експлицитних корисничких променљивих.
- Референтно броји `vr-mode on` / `vr-mode off` у `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (са `flock`) када је `vr-mode` инсталиран (`VR_AUTO_MODE=0` искључује ову функцију).
- Извршава се кроз исти ланац планера који уважава `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> директан `exec`).
- Израчунате променљиве можете прегледати у било ком тренутку помоћу `vr-run --dry-run`.

`steam-auto-run` аутоматски заобилази SteamVR (`250820`) и покретања са `-vr`/`--vr`, док `steam-auto-sync` аутоматски додељује и чува `vr-run %command%` за VR наслове.

---

## Синхронизација Steam библиотеке (`steam-auto-sync`)

Потпуно затворите Steam пре уписа у `localconfig.vdf`:

```bash
steam-auto-sync --report              # Ревизија библиотеке и shortcuts.vdf само за читање
steam-auto-sync --print-library-paths # Приказује све откривене Steam библиотеке
steam-auto-sync --dry-run             # Преглед измена
steam-auto-sync                       # Убацује steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Преглед чишћења старих заставица
steam-auto-sync --sanitize            # Чисти неуредне/заостале заставице и застареле Proton променљиве (алијас: --clean)
steam-auto-sync --migrate-cachy-run   # Мигрира старе cachy-run профиле
steam-auto-sync --remove              # Уклања steam-auto-run омотач
```

- Резервне копије са временском ознаком `localconfig.vdf.bak.*` аутоматски се скраћују опцијом `--keep-backups N` (подразумевано `10`; `0` чува све).
- Конкретне AppID-ове можете искључити навођењем (један по реду, дозвољени су `#` коментари) у `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systemd посматрач ауто-синхронизације (`./install.sh --with-auto-sync` или `steam-auto-sync --install-systemd`) покреће `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` приликом промене Steam манифеста.

---

## Референца за CLI и профиле

### Команде

| Намена | Команда |
| --- | --- |
| Провера спремности система | `steam-auto-run --doctor` (алијас `--check-system`) |
| Чишћење застарелих стања/кешева | `steam-auto-run --doctor --clean-stale` |
| Извоз дијагностичког пакета | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Поновна примена Steam Input профила | `steam-auto-run --reapply-input <APPID\|0>` |
| Покретање Контролног центра (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` или `steam-auto-run --ui` |
| Инспекција игре (читљиво за људе) | `steam-auto-run --inspect APPID` |
| Инспекција игре (JSON) | `steam-auto-detect --inspect --json APPID` |
| Интерактивна измена профила | `steam-auto-run --configure APPID` |
| Преглед разрешеног окружења (текст/JSON) | `steam-auto-run --dry-run [--json] [APPID]` |
| Ресетовање сачуваног профила | `steam-auto-run --reset APPID` |
| Листа сачуваних профила | `steam-auto-run --list-profiles` |
| Приказ последњег лога покретања | `steam-auto-run --last-log [APPID]` |
| Преглед VR окружења за покретање | `vr-run --dry-run` |
| Чишћење Mesa/Steam кешева шејдера | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Ажурирање Proton-CachyOS SLR (`gcc`/`llvm`) | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Провера мрежног помоћника (само за читање) | `steam-net-boost status [IFACE]` |

### Кључеви сачуваних `.env` профила и променљиве окружења

Датотеке профила налазе се у `~/.config/steam-auto-profiler/profiles/<APPID>.env` и прихватају искључиво дозвољен списак уноса у формату `KEY=VALUE` (супституције shell команди и непознати кључеви се безбедно игноришу):

| `.env` кључ | Env замена | Ефекат |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Присиљава XWayland уместо нативног Wine Wayland-а |
| `USE_FSR4=0` | `FSR4=0` | Искључује FSR 4 надоградњу на нивоу драјвера (подразумевано `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Генерисање фрејмова по избору (подразумевано `0` за минималну латенцију); аутоматски искључује `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF и VRR лимите |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | `VK_LAYER_AFMF` по избору (подразумевано `0` за минималну латенцију); искључује `PROTON_VKD3D_LOWLATENCY`, примењује половину VRR лимита; међусобно искључује `MLFG=1`; закључан на искључено за анти-чит / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler мост (аутоматски `1` на AMD RDNA 3/4 `legacy-upscaler` насловима; блокиран за `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Укључује vkBasalt изоштравање (искључено када је активан FSR 4 или OptiScaler; на `594650` само уз изричит избор и напомену Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Изоставља експерименталне `VKD3D_CONFIG` заставице и токен `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Активира мрежни QoS сесије преко `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Преферира нативну SDL / Steam Input емулацију |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Чува Steam Overlay `LD_PRELOAD` |
| `USE_CEF_FIX=1` | `CEF=1` | Додаје `--in-process-gpu` за CEF покретаче |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Искључује NTSync за старије наслове |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Искључује декорације менаџера прозора |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Прилагођени DXVK/VKD3D лимит фрејмова (`0` искључује ограничење) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Примењује `-6%` маргину у односу на освежавање монитора (нпр. `225 FPS` на 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Дозвољава блокирање пречица под Wine Wayland-ом (подразумевано `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` искључује) | Аутоматски укључује HDR у KDE Plasma 6 при покретању и враћа SDR при изласку (подразумевано `1` на Wayland-у уз `kscreen-doctor` и `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA ред `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (подразумевано `0` на RDNA 4 / Mesa 27, `1` на RDNA 3 ван UE/Godot/заштићених игара) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D просторни звук само за слушалице (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) преко PipeWire ознака `device.form-factor` / `device.icon-name` и праћења надређених чворова; `0` на звучницима и насловима са уграђеним бинауралним звуком (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Опциони OpenAL Soft HRTF преко кешираног `ALSOFT_CONF` (подразумевано `0`; задржава `ALSOFT_DRIVERS=pipewire`, не преписује кориснички `ALSOFT_CONF` ни `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 помак ниске латенције у µs (подразумевано `150` опште, `200` за `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Опциони помак у µs спојен у `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) без преписивања постојећих уноса |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Опциона поставка спојена у `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Изричити избор FSR 4 модела (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); уклања конфликтни `wmma_rdna3_workaround` на RDNA 3 (`#364`) |
| — | `steam-auto-proton-update --toolchain gcc\|llvm` | Избор подразумеваног GCC или експерименталног LLVM канала за Proton-CachyOS SLR (`--set-toolchain` чува у `proton-updater.conf`, `--audit-contract` проверава променљиве према `share/rules.json`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Нативни RADV `VK_AMD_anti_lag` у Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; подразумевано `1` на AMD-у) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` на Proton-CachyOS (подразумевано `0` на RDNA 4 / `#39` и при активном `PROTON_VKD3D_LOWLATENCY=1`; блокирано у анти-читу / MLFG-у) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan видео декодирање преко `RADV_EXPERIMENTAL=video_decode` (подразумевано `1` на AMD-у; `0` искључује) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge стек (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; подразумевано `1` на Proton играма без анти-чита; блокирано за анти-чит / заштићене игре / нативни Linux) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Изричито укључивање експерименталних RDNA 4 ознака `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (подразумевано `0` ради сигурности од GPU падова) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Избор `vkBasalt` пресета (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `dls:cas`, `depthCapture = off`, `enableOnLaunch = True`, тастер `VKBASALT_TOGGLE_KEY=Pause`) |
| — | `SAP_NO_CACHE=1` | Заобилази трослојни самообнављајући кеш (`hw.env`, `audio.env`, `app-<APPID>.env`) у `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Главно искључење које деактивира све експерименталне подразумеване поставке (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Рутирање за Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` чува нативни Wayland+HDR + `forceinputappid` и надзор поновног повезивања; `xwayland` резервни режим; `off` искључује (стари `1`/`0` подржани) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Покреће тихи MangoHud CSV бенчмарк и чува JSON резиме |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Тихо покретање је подразумевано (`NO_GUI=1`); поставите `FORCE_GUI=1` или `NO_GUI=0` за `kdialog`/`zenity` контролну листу пре покретања |
| — | `FSR_HUD=1` | Извози променљиве HUD индикатора за FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Додаје `-vulkan` / омотава са `prime-run` |
| — | `GAMEID=umu-<appid>` | Одређује AppID за UMU / Lutris / Heroic |

### 3D просторни звук само за слушалице и виртуелни PipeWire излази

- **Политика:** `steam-auto-profiler` укључује Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) **само** на излазима за слушалице/хедсетове. На звучницима остаје `0`.
- **Означавање виртуелних PEQ / filter-chain излаза:** `winepipewire.drv` чита `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) директно из PipeWire чвора. Додајте стандардне метаподатке у `capture.props` свог виртуелног излаза за слушалице (и покрените `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Ако су изостављени, `steam-auto-detect` прати циљне чворове filter-chain ланца (`target.object`, `node.link-group`, `pw-dump` везе, `pw-link -l`), а `steam-auto-run --doctor` исписује `[INFO]` напомену за означавање.
- **Без двоструког HRTF слагања:** Не стављајте спољне PipeWire SOFA просторне филтере преко Steam Audio / Windows Sonic система и оставите `USE_SPATIAL_SOUND=0` за наслове са уграђеним бинауралним звуком (нпр. `594650` CrySpatial). Параметријски еквилајзер (PEQ) **не** улази у сукоб са HRTF-ом и остаје активан.

---

## Lutris, Heroic, Faugus и UMU

- **Lutris:** Укључите напредне опције, изаберите `proton-cachyos-slr` (или своју верзију Proton-а), искључите Lutris runtime, преферирајте системске библиотеке и поставите префикс команде на `steam-auto-run`.
- **Heroic / Faugus:** Изаберите `proton-cachyos-slr` и додајте `steam-auto-run` као wrapper / префикс команде.
- **UMU / Protonfixes:** По потреби извезите `PROTON_VERB=waitforexitandrun` и `GAMEID=umu-<appid>`.

---

## Решавање проблема

- **Брз пад на Wayland-у или DX12:** Отворите **Logs & Recovery** у `steam-auto-ui` (или покрените `steam-auto-run --last-log APPID`) и примените Безбедни режим (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), или покрените `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Анти-чит игре се не покрећу:** Користите `proton-cachyos-slr` (Steam Linux Runtime) и покрените `steam-auto-run --doctor` да проверите EAC v2, `/dev/ntsync` и `vm.max_map_count`.
- **Steam враћа старе опције покретања:** Потпуно затворите Steam пре покретања `steam-auto-sync` или `steam-auto-sync --sanitize`.
- **Понашање Steam Overlay-а на Wayland-у:** Подразумевано `steam-auto-run` држи `LD_PRELOAD` чистим под нативним Wayland-ом; поставите `KEEP_OVERLAY=1` по игри ако желите да задржите Valve-ов overlay (`XWAYLAND=1` само као ручну резерву по потреби). Уредни завршеци са `SIGTERM` (`exit_code=143`) из вишефазних покретача (попут Battle.net за Overwatch 2) не покрећу лажно закључавање 1./2. фазе.
- **Погрешан или непостојећи VRR лимит:** Поставите експлицитно `VRR_CAP=<fps>`, `VRR_CAP=0` да га искључите или `VRR_MINUS_MARGIN=1` за `-6%` маргину. У Gamescope-у само експлицитни `VRR_CAP` извози DXVK/VKD3D лимите.
- **Провера мрежног QoS-а:** Покрените `steam-net-boost status` (без root привилегија, само за читање). Инсталирајте root помоћник преко `./install.sh --with-net-boost` ако желите аутоматски мрежни QoS за сесију.
- **Дијагностика и одржавање:** Користите `steam-auto-run --dry-run --json APPID`, `steam-auto-run --export-diag APPID --output diag.tar.gz` или `steam-auto-run --doctor --clean-stale` за брзу проверу и чишћење застарелих стања.

---

Погледајте и [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) и [i18n Index](../README.md) са свих 27 локализованих водича.
