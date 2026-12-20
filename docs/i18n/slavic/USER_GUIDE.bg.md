# Ръководство за потребителя на Steam Auto-Profiler

> 🌐 [English User Guide](../../USER_GUIDE.md) | [ARCHITECTURE](../../ARCHITECTURE.md) | [TROUBLESHOOTING](../../TROUBLESHOOTING.md) | [FAQ](../../FAQ.md) | [i18n Index](../README.md)

Това ръководство обхваща пълната инсталация, безшумната оркестрация за стартиране на плоски и VR игри в официалния клиент на Steam, нативната интеграция на сесията с Wayland и PipeWire, контролния център `steam-auto-ui`, синхронизацията на библиотеката (`localconfig.vdf`), бенчмаркинга, маршрутизацията на Steam Controller 2026 за Wayland+HDR, настройките по подразбиране с приоритет на ниската латентност (генериране на кадри `MLFG=1` / `AFMF=1` само по изричен избор), декларативния регистър `share/rules.json`, трислойния самообновяващ се кеш (`SAP_NO_CACHE=1`), 3D пространствения звук само за слушалки, защитите за стабилност при RDNA 4, оптимизираните пресети `vkBasalt` (`dls:cas` с потискане на шума), канала за компилация `-llvm` на Proton-CachyOS, командите `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, автоматичния HDR за KDE Plasma 6, интелигентното тристепенно самовъзстановяване при сривове с автоматично изтичане, автоматичното почистване на шейдър кеша на Mesa, глобалната опция за отказ `CONSERVATIVE=1` и отстраняването на проблеми за **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler е лек Bash/Python стартер и контролен център за Linux, който проверява Steam AppID (или пряк път към игра извън Steam), прилага контекстно-съобразен профил със строги защитни правила за драйвери, ъпскейлъри и античийт системи и стартира съществуващата команда на играта. Той никога не пакетира и не инжектира външна Proton среда за изпълнение.

---

## Изисквания

- Linux десктоп сесия (KDE Plasma 6 / Wayland, GNOME, wlroots или X11), Bash 5+, Python 3.10+, Steam и стандартни системни инструменти.
- Незадължителен нативен GUI контролен център: `PyQt6` или `PySide6` (автоматично преминава към `curses` TUI от стандартната библиотека без външни зависимости).
- Незадължителни диалози с контролен списък преди стартиране: `kdialog` или `zenity`.
- Незадължително тихо измерване на времето за кадър (frametime benchmarking): `mangohud`.
- Незадължителен мрежов помощник за сесията: `tc`, `ip` и `ethtool` (`sudo` е необходимо само по време на инсталация с `--with-net-boost`).

---

## Инсталация и актуализации

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` копира всички осем изпълними файла (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` и `steam-auto-proton-update`) в `~/.local/bin`, инсталира споделения декларативен регистър `share/rules.json` в `~/.local/share/steam-auto-profiler/rules.json`, инсталира десктоп прекия път (`~/.local/share/applications/steam-auto-profiler.desktop`), създава `~/.config/steam-auto-profiler/profiles` и добавя всички шест оптимизирани `dls:cas` пресети за `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, със стойност по подразбиране `VKBASALT_TOGGLE_KEY=Pause`). Уверете се, че `~/.local/bin` е включена в `PATH`.

Незадължителните флагове на инсталатора могат да се комбинират:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: инсталира `/usr/local/bin/steam-net-boost` (плюс системни копия на останалите скриптове), `/usr/local/share/steam-auto-profiler/rules.json` и тясно ограничено правило в sudoers без парола за `steam-net-boost`.
- `--compat-cachy-run`: премахва евентуален остарял `/usr/local/bin/cachy-run.bak` и инсталира препращащ shim `/usr/local/bin/cachy-run` към `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): инсталира и активира потребителската systemd единица `steam-auto-profiler-sync.path` и съответната oneshot услуга за всички открити библиотеки на Steam.
- `--with-proton-updater`: инсталира и активира ежедневния потребителски systemd таймер `steam-auto-proton-update.timer` за автоматично обновяване на Proton-CachyOS SLR (компилации с `gcc` или `--toolchain llvm`).
- `--with-steam-controller`: инсталира `/etc/udev/rules.d/61-steam-controller-2026.rules` за Steam Controller 2026 (`Triton`/`Proteus`) и Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) с последователни `ACTION!="remove"` права `uaccess`/`uucp` за `usb`, `hidraw` и `ttyACM*` (за фърмуер), `ID_MM_DEVICE_IGNORE=1` (игнориране от `ModemManager`) и изключено селективно приспиване на USB за минимална латентност (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: инсталира `/usr/local/bin/steam-auto-clean-shaders` и `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, задействани при `Upgrade` на `mesa`, `mesa-git`, `lib32-mesa` и `lib32-mesa-git`, така че актуализациите на Mesa автоматично да почистват остарелите шейдър кешове.
- `--with-completions`: инсталира автодопълвания за `bash`, `zsh` и `fish` за всички осем команди в потребителските XDG директории за автодопълване (или в `/usr/share/...` при комбиниране с `--system`).
- `--with-man`: инсталира `man(1)` страници за всички осем команди в `~/.local/share/man/man1/` (или в `/usr/share/man/man1/` при комбиниране с `--system`).
- `--system`: инсталира незадължителните автодопълвания и `man` страници в системните директории `/usr/share/...` вместо в потребителските XDG директории.
- `--uninstall`: премахва инсталираните изпълними файлове, `rules.json`, десктоп прекия път, незадължителните автодопълвания/`man` страници, мрежовия помощник/sudoers правилото, udev правилата за Steam Controller, pacman куката за Mesa, слоя за съвместимост и потребителските systemd единици.

За актуализиране на съществуващо локално копие:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Проверете готовността на системата преди синхронизиране на игрите:

```bash
steam-auto-run --doctor
```

---

## Пълен конвейер за стартиране (End-to-End)

1. **Определяне на AppID:** Проверява последователно `SteamAppId`, `STEAM_COMPAT_APP_ID`, след това `GAMEID` (премахвайки евентуален префикс `umu-` за Lutris/Heroic/UMU).
2. **Откриване на библиотеки и преки пътища:** `steam-auto-detect` претърсва основните папки на Steam и вторичните библиотеки в `libraryfolders.vdf`, чете `appmanifest_<APPID>.acf` или преминава в режим само за четене към двоичния `userdata/*/config/shortcuts.vdf`, след което извършва еднократно търсене с `find` до 10 нива дълбочина (пропускайки `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Петстепенна йерархия на класификация:**
   - **1. `competitive-anticheat`:** Известно състезателно AppID или засечена античийт среда (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE и др.). Изключва OptiScaler, MLFG, vkBasalt и асинхронен DXVK; включва ниска латентност и мрежов QoS за сесията.
   - **2. `vr`:** Засечени `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` или флагове на прекия път `vr-run`/`-vr`. Експортира `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Модулен FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Активира FSR4 надграждане на ниво драйвер (`PROTON_FSR4_UPGRADE=1` или `PROTON_FSR4_RDNA3_UPGRADE=1` при AMD RDNA 3).
   - **4. `legacy-upscaler`:** По-стари DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) или FSR 2/3.0 DLL библиотеки. Задава `AUTO_OPTISCALER=1` и насоки в `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Безопасен нативен Wine Wayland + VRR профил с ниска латентност.
4. **Ограничаване на кадрите за VRR:** Изрично зададено `VRR_CAP=<fps>` винаги има приоритет (`VRR_CAP=0` изключва ограничението). В противен случай активната честота на опресняване се определя чрез `kscreen-doctor` (активен `*` режим в KDE Plasma 6 или по-стария `Hz`), `wlr-randr` или `xrandr` и по подразбиране се прилага 1:1 (`240 FPS` на 240 Hz). Активирайте `VRR_MINUS_MARGIN=1` за незадължителния `-6%` VRR резерв (`hz * 94 / 100`, напр. `225 FPS` на 240 Hz). В Gamescope сесии лимитите за DXVK/VKD3D се пропускат, освен ако `VRR_CAP` не е зададен изрично.
5. **Защитни правила за взаимно изключване:**
   - **FSR 4 / OptiScaler + vkBasalt:** Винаги налага `ENABLE_VKBASALT=0`, когато е активно `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` или `USE_OPTISCALER=1` (предотвратява двойно изостряне и изрязване при HDR10).
   - **MLFG + ниска латентност / VRR лимити:** `MLFG=1` (`USE_MLFG=1`) експортира `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, премахва `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` и `DXVK_FRAME_PACE`, и експортира `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` при AMD RDNA 3. Когато `USE_MLFG=0` и VRR лимитът е активен, се експортира `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Матрица с приоритет на ниската латентност и интелигентни настройки по подразбиране (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, трислоен кеш):**
     - **Споделен декларативен регистър и трислоен кеш:** Общите PCI идентификатори на видеокарти, античийт AppID, списъците с управлявани и остарели Proton променливи, имената на `vkBasalt` пресети и защитите за отделни заглавия се съхраняват в `share/rules.json` (с вградени резервни стойности при отказ). `steam-auto-detect` поддържа трислоен самообновяващ се кеш (`hw.env`, `audio.env`, `app-<APPID>.env`); можете да го заобиколите по всяко време чрез `SAP_NO_CACHE=1`.
     - **AMD RADV настройки по подразбиране на ниво драйвер (безопасни за ВСИЧКИ класове, включително `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` по подразбиране при RDNA 4 / Mesa 27 (`1` при RDNA 3 за игри извън UE/Godot и без специална защита; изборът `TRANSFER_QUEUE=1` задава `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD при `USE_MLFG=0` -> нативен `VK_AMD_anti_lag` в Mesa 26.3+/27.0 с `ENABLE_LAYER_MESA_ANTI_LAG=0`) и `USE_VK_VIDEO_DECODE=1` (AMD -> дедупликиран `RADV_EXPERIMENTAL=video_decode`). Експерименталните изчислителни флагове за RDNA 4 (`hic,bfloat16,msrtss`) остават достъпни само при изрично включване на `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge по подразбиране (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Включен по подразбиране за Proton заглавия без античийт (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, извън защитените игри), като експортира `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` общо / `200` състезателно), `PROTON_FSR4_UPGRADE=1` при RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` при RDNA 3 за Proton-CachyOS), по избор `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, като автоматично премахва конфликтния `wmma_rdna3_workaround` съгласно `#364`), автоматични `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` за PipeWire изходи за слушалки, `PROTON_NATIVE_AGS=1` при AMD, `PROTON_USE_WOW64=1` (`wow64`) и `WAYLANDDRV_RAWINPUT=1` (експортира се **само** при `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` и изключен режим за Steam Controller). Твърдо блокиран (`=0`) в `competitive-anticheat`, `AppID 594650` и нативни Linux игри. При по-стари видеокарти с Vulkan <1.3 без античийт автоматично се избира `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) включва XWayland защита според версията за Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Слой Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Изключен по подразбиране (`LOW_LATENCY_LAYER=0`) при RDNA 4 (`Korthos-Software/low_latency_layer#39`) и винаги когато е активен `PROTON_VKD3D_LOWLATENCY=1`; автоматично се активира на по-стари AMD конфигурации за игри без античийт, съдържащи `sl.reflex.dll`, `sl.interposer.dll` или `nvngx_dlss*.dll`, когато е безопасно. Твърдо блокиран (`=0`) при `MLFG=1`, `competitive-anticheat` и нативни Linux игри.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` при AMD RDNA 3/4 `legacy-upscaler`):** Автоматично активира `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) при AMD RDNA 3/4 Proton игри без античийт с DLSS/XeSS/FSR 2 DLL без нативен FSR 3.1+, като взаимно изключва `USE_AFMF=1` (`DISABLE_AFMF=1`), за да не се наслагват OptiScaler и `VK_LAYER_AFMF` върху swapchain. Твърдо заключен на изключено за `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` и нативни Linux заглавия; отказът е възможен чрез `OPTISCALER=0`, `USE_OPTISCALER=0` или `CONSERVATIVE=1`.
     - **Защити за Unreal Engine 4/5 и стабилност на compute ring при RDNA 4 (`AUTO_ENGINE_UE=1`):** Разпознава структурите на UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), по подразбиране задава `USE_TRANSFER_QUEUE=0` и `USE_BLEEDING_EDGE=0` за AMD RADV (освен при изричен избор), като запазва `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` и безопасни `VKD3D_CONFIG` стойности, и прилага специални защити срещу забиване на compute ring при RDNA 4 за Forza Horizon 6 (`2483190`) и Deep Rock Galactic (`548430`).
     - **Генериране на кадри с приоритет на ниската латентност (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` по подразбиране):** Както `MLFG`, така и потребителският слой `afmf-linux` (`VK_LAYER_AFMF`, активиран чрез `enable_environment: {"AFMF_ENABLE": "1"}`) остават изключени по подразбиране, за да останат активни механизмите за ниска латентност на DX11/DX12. При изрично включване за игра без античийт и извън VR (`AFMF=1` / `USE_AFMF=1`), `steam-auto-run` експортира `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` под Gamescope, изключва `PROTON_VKD3D_LOWLATENCY`, намалява наполовина `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` до `floor(VRR_CAP / 2)` (напр. базови `120 FPS` при 240 Hz VRR), запазва нативния RADV Anti-Lag активен, взаимно изключва `MLFG=1` и твърдо заключва `DISABLE_AFMF=1` за `competitive-anticheat`, `AppID 594650`, `vr` и `vr-run`.
     - **Изричен отказ с `=0`, `CONSERVATIVE=1` и наследяване на профили:** Всяка кратка променлива (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) или `.env` ключ (`USE_*=0`) презаписва чисто интелигентните настройки по подразбиране; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) изключва всички експериментални стойности наведнъж; по-стари `.env` файлове без новите ключове наследяват актуалните настройки автоматично.
     - **Маршрутизация на нативен Wayland overlay и PipeWire сесия:**
       - **Зареждане на живо от `environment.d/*.conf`:** `steam-auto-run` и `steam-auto-detect` зареждат безопасни ключове на сесията (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) от `$XDG_CONFIG_HOME/environment.d/*.conf` със строг приоритет (`Caller Env > Per-Game .env > environment.d > Smart Defaults`).
       - **Политика за официалния клиент на Steam:** Запазва нативния `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + динамичен `PROTON_DISCORD_BRIDGE=1` (активира се автоматично при открит IPC сокет или процес на Discord/Vesktop/Equibop; презаписване чрез `SAP_DISCORD_IPC=0|1`) в официалния Steam стартер. Запазва наследения `MESA_SHADER_CACHE_MAX_SIZE` (задава `16G` само ако не е дефиниран) и поддържа `LD_PRELOAD` чист по подразбиране (`KEEP_OVERLAY=1` запазва овърлея на Valve при нативен Wayland; `NO_OVERLAY=1` го изключва).
     - **Безшумно стартиране без диалози и изолация на SDL в XWayland:** `NO_GUI=1` е стойността по подразбиране, така че игри без запазен `.env` стартират незабавно без прекъсващи `kdialog`/`zenity` прозорци (изрично включване чрез `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` или чрез `steam-auto-ui`). При `USE_XWAYLAND=1` се експортират едновременно `SDL_VIDEODRIVER=x11` и `SDL_VIDEO_DRIVER=x11`, за да не прониква наследен `SDL_VIDEO_DRIVER=wayland` в XWayland игри като `AppID 594650`.
   - **Защита за съвместимост на Hunt: Showdown 1896 (`AppID 594650`):** Налага `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` и `USE_NET_OPT=1` без конфликт с `USE_STEAM_CONTROLLER`. Изричното включване на `SHARPEN=1` избира `sharp-taa.conf` (`dls:cas` с потискане на шума, `depthCapture = off`, `enableOnLaunch = True`, без корекция на гама/тонмапинг), като важи забележката за съвместимост на Crytek/EAC с ReShade и външни овърлеи. Както `steam-auto-run --doctor`, така и `steam-auto-ui` проверяват `CompatToolMapping` в Steam `config/config.vdf` за `594650` и предупреждават, ако не е зададен или е настроен на `proton-cachyos*` (препоръчва се официалният `Proton 11.0-2` или `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (по подразбиране): открива хардуера на Valve от 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) чрез `/sys/bus/usb/devices/*` и `/sys/class/hidraw/*` (включително BLE) и избира `wayland-hdr` при Wayland сесия (или `xwayland` при X11).
     - `wayland-hdr`: запазва нативния `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) без да налага излишен `LD_PRELOAD` за овърлея, потиска `WAYLANDDRV_RAWINPUT`, експортира `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (като пропуска `sdlinput`), стартира фонов наблюдател, който прилага `steam steam://forceinputappid/<APPID>` (първо след ~3s + потвърждаващ сигнал след ~8s) и следи `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (с debounce >= 2s) за повторно прилагане при заспиване/повторно свързване на контролера по време на игра, и възстановява десктоп профила (`steam://forceinputappid/413080`, след това `0`) в общия `EXIT`/`INT`/`TERM` trap.
     - `xwayland`: резервен режим, който налага `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`) за двигатели, изискващи Steam Input под XWayland.
     - `off` (`0`): изключва всички правила за маршрутизация на Steam Controller. По-старата стойност `USE_STEAM_CONTROLLER=1` се преобразува в `wayland-hdr` на Wayland или `xwayland` на X11.
   - **Модерен DX12 + Safe DX12:** Експортира `PROTON_NATIVE_AGS=1` при AMD и `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, когато `USE_SAFEDX12=0` (задава `VKD3D_CONFIG=dxr12` и пропуска `vkd3dbindlesstb` при `SAFEDX12=1`).
6. **Картографиране на токени за съвместимост и почистване на остарели променливи:** Управляваните функции се добавят, без да презаписват съществуващи потребителски стойности, едновременно в `PROTON_ADD_CONFIG` и `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Остарелите променливи на Proton/Wine, описани в `share/rules.json` (`retired_proton_vars`), се изчистват автоматично при стартиране и се премахват по време на `steam-auto-sync --sanitize`.
7. **Автоматичен HDR за KDE Plasma 6 (`AUTO_HDR_SWITCH=1` по подразбиране под Wayland):** Активира се автоматично за стартирания извън XWayland и Gamescope, когато е наличен `kscreen-doctor` и е активно `DXVK_HDR=1` (или `USE_HDR=1`). Проверява основния активен дисплей чрез `kscreen-doctor -o`: ако HDR вече е включен, не извършва нищо без трептене; ако е изключен, го активира преди стартиране и възстановява SDR в общия `EXIT`/`INT`/`TERM` trap. Отказ чрез `AUTO_HDR_SWITCH=0` или `DXVK_NO_HDR=1`.
8. **Тих frametime бенчмаркинг (`BENCH=1`):** Стартира MangoHud в скрит CSV режим (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), анализира времената за кадър при изход, добавя `Avg FPS`, `1% Low FPS` и `P99 (ms)` в `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` и изтрива временните CSV файлове.
9. **Безшумно ескалиращо тристепенно самовъзстановяване след сривове:** Автоматично улавя както бързи/забавени сривове (ненулев изход за `< 60s`, настройваемо чрез `SAP_CRASH_THRESHOLD_SEC`, за да не се пропускат закъсненията от UE4 `CrashReportClient.exe`), така и ядрени `amdgpu` GPU-hang / ring-timeout събития (`journalctl`), Wine/Proton segfault дъмпове (`coredumpctl`) или сигнатури `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (дори когато обвивката `reaper`/`proton` на Steam върне `exit_code=0`). Ескалира детерминистично за всяко AppID (видимо в `--inspect` и `steam-auto-sync --report`):
   - **Срив 1 -> Етап 1 (`SAFE_LAYERS`):** когато поне една експериментална функция от Етап 1 (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) е била активна по време на сриналия се запуск, записва `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, почиства шейдър кешовете на играта (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) и отбелязва `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` в `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Ако и шестте флага вече са били `0`, системата пропуска излишния Етап 1 и преминава направо към Етап 2, като отново почиства шейдър кешовете.
   - **Срив 2 -> Етап 2 (`CONSERVATIVE_XWAYLAND`):** ескалира към `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Срив 3+ -> Етап 3 (`SAFE_BASELINE`):** записва `USE_SAFE_BASELINE=1` и премахва незадължителните Proton/DXVK/VKD3D настройки до минимални чисти стойности по подразбиране за Proton (`RECOVERY_STAGE=3`).
   - Поредният брояч на сривовете се нулира автоматично след чиста сесия (`>= 120s`, `exit_code=0`, без сигнали за срив), като **запазва** работещите `.env` корекции от възстановяването, довели до успешно стартиране. Файловете за състоянието на възстановяване автоматично изтичат и се архивират в `recovery-archive/` след обновяване на Proton или Mesa или след повече от 30 дни (по-старите файлове без времеви отпечатък се запазват). Използвайте `steam-auto-run --reset <APPID>` (или **Reset Profile** в `steam-auto-ui`), за да изтриете едновременно `.env` профила и състоянието за възстановяване. Възстановяването на десктоп оформлението на Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) се изпълнява безусловно в `EXIT` trap при всеки срив.
10. **Жизнен цикъл на диспечера и мрежата:** Преминава през веригата `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (само когато `ananicy-cpp.service` не е активна) -> директно изпълнение, с незадължителен `PRIME=1` (`prime-run`). При `USE_NET_OPT=1` `steam-net-boost` изпълнява `on`/`off` с броене на сесиите и `flock`, като запазва статичните коренови CAKE и HTB + листови CAKE йерархии.

---

## Единен контролен център (`steam-auto-ui`)

Стартирайте `steam-auto-ui` от менюто с приложения, чрез `steam-auto-run --ui` или директно:

```bash
steam-auto-ui                 # Автоматично открива Qt6 GUI (PyQt6/PySide6) или curses TUI
steam-auto-ui --gui           # Принудително стартира нативен Qt6 GUI прозорец
steam-auto-ui --tui           # Принудително стартира stdlib curses TUI (работи през SSH)
steam-auto-ui --lang bg       # Стартира с изричен език на интерфейса (поддържат се 27 езика)
steam-auto-ui --check         # Изпълнява headless самопроверка (извежда JSON диагностика)
```

`steam-auto-ui` автоматично разпознава системния локал от `LC_ALL` / `LC_MESSAGES` / `LANG` и предлага падащо меню за смяна на езика в реално време в Qt6 GUI (и клавиша `L` в `curses` TUI) за превключване между всички 27 езика (включително `bg`) без рестартиране.

### Пет синхронизирани изгледа

1. **Игри и профили (Games & Profiles):** Филтрируема таблица със Steam заглавия и записи извън Steam само за четене от `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), значка за Upscaler SDK (`AUTO_UPSCALER_INFO`), предварително попълване с интелигентни настройки по подразбиране и валидация на живо за взаимно изключване на всички 18 контроли на профила (включително `AFMF Frame Generation (afmf-linux)` с автоматично заключване/подсказка за `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` и четирирежимния селектор `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 бързи пресета (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), жив панел **Resolved Effective Env** с debounce (изпълнява `steam-auto-run --dry-run` с текущите превключватели в паметта и активните `Guard:` бележки без запис на диска), `Dry-Run Preview`, бутон за преход към `Benchmarks` и `Reset Profile` (незабавно презарежда интелигентните стойности по подразбиране и Dry-Run изхода).
2. **Система и телеметрия (System & Telemetry):** Неблокиращо отчитане на живо от `steam-auto-run --doctor`, състояние на `scxctl get` / `sched_ext`, инсталирани версии на стека (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), използване на шейдър кеша (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), предупреждения за downgrade на git/AUR пакети от `/var/log/pacman.log`, VRAM/натоварване/температура на GPU, пропускателна способност и `av_delay` от `tc -s qdisc` за LAN (`10:`) спрямо WAN (`20:`/root) и `vr-mode status`.
3. **Синхронизация на библиотеката (Library Sync):** Предупредителен банер на живо при работещ Steam плюс бутони с едно кликване за `--report`, `--sanitize --dry-run`, `--sanitize` (отказано, докато Steam работи) и `--migrate-cachy-run`.
4. **Логове и възстановяване (Logs & Recovery):** Преглед на `last-launch.log` и `last-<APPID>.log`, проверка на предупрежденията `crash_hint` и прилагане на Безопасен режим с едно кликване (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Бенчмаркове (Benchmarks):** Филтрируема сравнителна таблица на `BENCH=1` измерванията (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR оркестрация (`vr-run`)

В Steam задайте **Properties > General > Launch Options** за VR заглавия на:

```text
vr-run %command%
```

- Почиства наследените настройки за плосък екран (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) и изрично експортира `DISABLE_AFMF=1`.
- Автоматично избира дискретната видеокарта с най-много VRAM чрез `MESA_VK_DEVICE_SELECT` и задава `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` при AMD GPU.
- Динамично открива OpenXR/OpenVR пътищата на WiVRn и xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) и конфигурира `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` и `LD_LIBRARY_PATH`, без да презаписва изрични потребителски настройки.
- Управлява с броене на референции `vr-mode on` / `vr-mode off` в `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (с `flock`), когато е инсталиран `vr-mode` (`VR_AUTO_MODE=0` го изключва).
- Изпълнява се през същата верига на диспечера, съобразена с `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> директен `exec`).
- Можете да прегледате изчислените променливи по всяко време с `vr-run --dry-run`.

`steam-auto-run` автоматично пропуска SteamVR (`250820`) и стартирания с `-vr`/`--vr`, а `steam-auto-sync` автоматично задава и запазва `vr-run %command%` за VR заглавия.

---

## Синхронизация на Steam библиотеката (`steam-auto-sync`)

Затворете Steam напълно преди запис в `localconfig.vdf`:

```bash
steam-auto-sync --report              # Одит на библиотеката и shortcuts.vdf само за четене
steam-auto-sync --print-library-paths # Показва всички открити библиотеки на Steam
steam-auto-sync --dry-run             # Преглед на промените
steam-auto-sync                       # Инжектира steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Преглед на почистването на стари флагове
steam-auto-sync --sanitize            # Почиства объркани/осиротели флагове и остарели Proton променливи (псевдоним: --clean)
steam-auto-sync --migrate-cachy-run   # Мигрира стари cachy-run профили
steam-auto-sync --remove              # Премахва обвивката steam-auto-run
```

- Резервните копия с времеви отпечатък `localconfig.vdf.bak.*` се почистват автоматично чрез `--keep-backups N` (по подразбиране `10`; `0` запазва всички).
- Можете да изключите конкретни AppID, като ги запишете (по едно на ред, позволени са `#` коментари) в `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systemd наблюдателят за автосинхронизация (`./install.sh --with-auto-sync` или `steam-auto-sync --install-systemd`) стартира `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` при промяна на Steam манифестите.

---

## Справочник за CLI и профили

### Команди

| Предназначение | Команда |
| --- | --- |
| Одит на системната готовност | `steam-auto-run --doctor` (псевдоним `--check-system`) |
| Почистване на остарели състояния/кешове | `steam-auto-run --doctor --clean-stale` |
| Експорт на диагностичен пакет | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Повторно прилагане на Steam Input профил | `steam-auto-run --reapply-input <APPID\|0>` |
| Стартиране на Контролния център (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` или `steam-auto-run --ui` |
| Инспекция на игра (четима за човек) | `steam-auto-run --inspect APPID` |
| Инспекция на игра (JSON) | `steam-auto-detect --inspect --json APPID` |
| Интерактивна промяна на профил | `steam-auto-run --configure APPID` |
| Преглед на изчислената среда (текст/JSON) | `steam-auto-run --dry-run [--json] [APPID]` |
| Нулиране на запазен профил | `steam-auto-run --reset APPID` |
| Списък със запазени профили | `steam-auto-run --list-profiles` |
| Показване на последния лог от стартиране | `steam-auto-run --last-log [APPID]` |
| Преглед на VR средата за стартиране | `vr-run --dry-run` |
| Почистване на Mesa/Steam шейдър кешове | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Обновяване на Proton-CachyOS SLR (`gcc`/`llvm`) | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Проверка на мрежовия помощник (само за четене) | `steam-net-boost status [IFACE]` |

### Ключове в запазените `.env` профили и променливи на средата

Файловете с профили се намират в `~/.config/steam-auto-profiler/profiles/<APPID>.env` и приемат само разрешен списък от ключове във формат `KEY=VALUE` (командни субституции на shell и непознати ключове се игнорират безопасно):

| `.env` ключ | Env заместване | Ефект |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Принудително използва XWayland вместо нативен Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Изключва FSR 4 надграждането на ниво драйвер (по подразбиране `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Генериране на кадри по избор (по подразбиране `0` за минимална латентност); автоматично изключва `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF и VRR лимитите |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | `VK_LAYER_AFMF` по избор (по подразбиране `0` за минимална латентност); изключва `PROTON_VKD3D_LOWLATENCY`, прилага половин VRR лимит; взаимно изключва `MLFG=1`; заключен на изключено при античийт / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler мост (автоматично `1` при AMD RDNA 3/4 `legacy-upscaler` игри; блокиран за `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Включва изостряне чрез vkBasalt (изключва се при активен FSR 4 или OptiScaler; при `594650` е само с изричен избор и забележка Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Пропуска експерименталните `VKD3D_CONFIG` флагове и токена `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Активира мрежов QoS за сесията чрез `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Предпочита нативна SDL / Steam Input емулация |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Запазва `LD_PRELOAD` за Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Добавя `--in-process-gpu` за CEF стартери |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Изключва NTSync за по-стари заглавия |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Изключва декорациите на прозоречния мениджър |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Персонален лимит на кадрите за DXVK/VKD3D (`0` изключва ограничението) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Прилага `-6%` резерв спрямо честотата на монитора (напр. `225 FPS` на 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Позволява прихващане на клавишни комбинации под Wine Wayland (по подразбиране `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` отказва) | Автоматично включва HDR в KDE Plasma 6 при стартиране и възстановява SDR при изход (по подразбиране `1` под Wayland при `kscreen-doctor` и `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA опашка `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (по подразбиране `0` при RDNA 4 / Mesa 27, `1` при RDNA 3 извън UE/Godot/защитени игри) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D пространствен звук само за слушалки (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) чрез `device.form-factor` / `device.icon-name` в PipeWire и проследяване на родителски възли; `0` при тонколони и вградено бинаурално аудио (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Незадължителен OpenAL Soft HRTF чрез кеширан `ALSOFT_CONF` (по подразбиране `0`; запазва `ALSOFT_DRIVERS=pipewire`, не презаписва потребителски `ALSOFT_CONF` или `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 отместване за ниска латентност в µs (по подразбиране `150` общо, `200` при `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Незадължително отместване в µs, обединено в `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) без презаписване на съществуващи опции |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Незадължителна опция, обединена в `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Изричен избор на FSR 4 модел (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); премахва конфликтния `wmma_rdna3_workaround` на RDNA 3 (`#364`) |
| — | `steam-auto-proton-update --toolchain gcc\|llvm` | Избор между стандартния GCC или експерименталния LLVM канал за Proton-CachyOS SLR (`--set-toolchain` го записва в `proton-updater.conf`, `--audit-contract` проверява променливите спрямо `share/rules.json`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Нативен RADV `VK_AMD_anti_lag` в Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; по подразбиране `1` при AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` на Proton-CachyOS (по подразбиране `0` при RDNA 4 / `#39` и при активен `PROTON_VKD3D_LOWLATENCY=1`; блокиран при античийт / MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Vulkan видео декодиране в Mesa 27.0 чрез `RADV_EXPERIMENTAL=video_decode` (по подразбиране `1` при AMD; `0` отказва) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge стек (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; по подразбиране `1` за Proton игри без античийт; блокиран при античийт / защитени игри / нативен Linux) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Изрично включване на експерименталните RDNA 4 флагове `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (по подразбиране `0` за защита от забивания на GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Избор на `vkBasalt` пресет (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `dls:cas`, `depthCapture = off`, `enableOnLaunch = True`, клавиш `VKBASALT_TOGGLE_KEY=Pause`) |
| — | `SAP_NO_CACHE=1` | Заобикаля трислойния самообновяващ се кеш (`hw.env`, `audio.env`, `app-<APPID>.env`) в `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Главен отказ, който изключва всички експериментални стойности по подразбиране (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Маршрутизация за Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` запазва нативен Wayland+HDR + `forceinputappid` и наблюдател за повторно свързване; `xwayland` е резервен режим; `off` изключва (старите `1`/`0` се поддържат) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Изпълнява тих CSV бенчмарк с MangoHud и записва JSON обобщение |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Тихото стартиране е по подразбиране (`NO_GUI=1`); задайте `FORCE_GUI=1` или `NO_GUI=0` за диалог `kdialog`/`zenity` преди стартиране |
| — | `FSR_HUD=1` | Експортира HUD индикаторни променливи за FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Добавя `-vulkan` / стартира чрез `prime-run` |
| — | `GAMEID=umu-<appid>` | Разпознава AppID за UMU / Lutris / Heroic |

### 3D пространствен звук само за слушалки и виртуални PipeWire изходи

- **Политика:** `steam-auto-profiler` активира Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) **само** за изходи за слушалки/хедсети. При тонколони остава `0`.
- **Маркиране на виртуални PEQ / filter-chain изходи:** `winepipewire.drv` чете `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) директно от PipeWire възела. Добавете стандартните метаданни в `capture.props` на вашия виртуален изход за слушалки (и изпълнете `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Ако липсват, `steam-auto-detect` проследява надолу по веригата целевите filter-chain възли (`target.object`, `node.link-group`, `pw-dump` връзки, `pw-link -l`), а `steam-auto-run --doctor` извежда `[INFO]` подсказка за маркиране.
- **Без двойно наслагване на HRTF:** Не наслагвайте външни PipeWire SOFA пространствени филтри върху Steam Audio / Windows Sonic и оставете `USE_SPATIAL_SOUND=0` за заглавия с вградено бинаурално аудио (напр. `594650` CrySpatial). Параметричният еквалайзер (PEQ) **не** влиза в конфликт с HRTF и остава активен.

---

## Lutris, Heroic, Faugus и UMU

- **Lutris:** Включете разширените настройки, изберете `proton-cachyos-slr` (или вашата Proton версия), изключете Lutris runtime, предпочетете системните библиотеки и задайте `steam-auto-run` като префикс на командата.
- **Heroic / Faugus:** Изберете `proton-cachyos-slr` и добавете `steam-auto-run` като wrapper / префикс на командата.
- **UMU / Protonfixes:** При необходимост експортирайте `PROTON_VERB=waitforexitandrun` и `GAMEID=umu-<appid>`.

---

## Отстраняване на проблеми

- **Бърз срив под Wayland или DX12:** Отворете раздела **Logs & Recovery** в `steam-auto-ui` (или изпълнете `steam-auto-run --last-log APPID`) и приложете Безопасен режим (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), или стартирайте с `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Игрите с античийт не стартират:** Използвайте `proton-cachyos-slr` (Steam Linux Runtime) и изпълнете `steam-auto-run --doctor`, за да проверите EAC v2, `/dev/ntsync` и `vm.max_map_count`.
- **Steam връща старите опции за стартиране:** Затворете Steam напълно преди да изпълните `steam-auto-sync` или `steam-auto-sync --sanitize`.
- **Поведение на Steam Overlay под Wayland:** По подразбиране `steam-auto-run` поддържа `LD_PRELOAD` чист при нативен Wayland; задайте `KEEP_OVERLAY=1` за конкретна игра, ако искате да запазите овърлея на Valve (`XWAYLAND=1` само като ръчен резервен вариант при нужда). Плавното приключване със `SIGTERM` (`exit_code=143`) от многоетапни стартери (като Battle.net за Overwatch 2) не предизвиква фалшиво заключване в Етап 1/2.
- **Грешен или липсващ VRR лимит:** Задайте изрично `VRR_CAP=<fps>`, `VRR_CAP=0` за изключване или `VRR_MINUS_MARGIN=1` за `-6%` резерв. В Gamescope само изрично зададен `VRR_CAP` експортира DXVK/VKD3D лимити.
- **Проверка на мрежовия QoS:** Изпълнете `steam-net-boost status` (без root права, само за четене). Инсталирайте root помощника чрез `./install.sh --with-net-boost`, ако желаете автоматичен мрежов QoS за сесията.
- **Диагностичен пакет и почистване на остарели данни:** Изпълнете `steam-auto-run --dry-run --json APPID`, `steam-auto-run --export-diag APPID --output diag.tar.gz` или `steam-auto-run --doctor --clean-stale` за бърза проверка и поддръжка.

---

Вижте също [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) и [i18n Index](../README.md) за всички 27 локализирани ръководства.
