# Руководство пользователя Steam Auto-Profiler

> Оригинальная документация: [English User Guide](../../USER_GUIDE.md) · Все языки: [i18n Index](../README.md)

Это руководство охватывает полную установку, тихую (без лишних диалогов) оркестрацию запуска плоских (flatscreen) и VR-игр в официальном лаунчере Steam, нативную интеграцию с Wayland и PipeWire, единый центр управления `steam-auto-ui`, синхронизацию библиотеки (`localconfig.vdf`), бенчмаркинг, маршрутизацию Steam Controller 2026 (Wayland + HDR), приоритет минимальной задержки (с опциональной генерацией кадров `MLFG=1` / `AFMF=1`), декларативный реестр `share/rules.json`, трёхслойный самоинвалидирующийся кэш (`SAP_NO_CACHE=1`), пространственный 3D-звук только для наушников, защиты стабильности RDNA 4, настроенные пресеты `vkBasalt` (`dls:cas` с шумоподавлением), канал сборки Proton-CachyOS `-llvm`, флаги `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, автоматическое переключение HDR в KDE Plasma 6, умное трёхэтапное самовосстановление после быстрых сбоев с автоархивацией, автоматическую очистку кэша шейдеров Mesa, общий откат `CONSERVATIVE=1` и диагностику для **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler — это лёгкий запускающий инструмент и центр управления на Bash/Python для Linux, который анализирует Steam AppID (или сторонний ярлык Non-Steam), применяет контекстно-зависимый профиль со строгими защитными ограничениями для драйверов, апскейлеров и античитов и запускает исходную команду игры. Он никогда не поставляет и не внедряет сторонние среды выполнения Proton.

---

## Требования

- Рабочий стол Linux (KDE Plasma 6 / Wayland, GNOME, wlroots или X11), Bash 5+, Python 3.10+, Steam и стандартные базовые утилиты.
- Опциональный нативный графический интерфейс центра управления: `PyQt6` или `PySide6` (при отсутствии автоматически переключается на TUI на базе стандартной библиотеки `curses` без внешних зависимостей).
- Опциональные диалоги предзапускового чек-листа: `kdialog` или `zenity`.
- Опциональный скрытый бенчмаркинг времени кадра (frametime): `mangohud`.
- Опциональный сетевой помощник для игровых сессий: `tc`, `ip` и `ethtool` (`sudo` требуется только во время установки с флагом `--with-net-boost`).

---

## Установка и обновления

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` копирует все восемь исполняемых файлов (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` и `steam-auto-proton-update`) в `~/.local/bin`, устанавливает общий декларативный реестр `share/rules.json` в `~/.local/share/steam-auto-profiler/rules.json`, добавляет ярлык рабочего стола (`~/.local/share/applications/steam-auto-profiler.desktop`), создаёт `~/.config/steam-auto-profiler/profiles` и устанавливает все шесть пресетов `vkBasalt` на базе `dls:cas` с шумоподавлением (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; по умолчанию `depthCapture = off`, `enableOnLaunch = True` и `VKBASALT_TOGGLE_KEY=Pause`). Убедитесь, что `~/.local/bin` присутствует в `PATH`.

Опциональные флаги установщика можно комбинировать:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: устанавливает `/usr/local/bin/steam-net-boost` (а также системные копии остальных скриптов), `/usr/local/share/steam-auto-profiler/rules.json` и узкоограниченное правило `sudoers` без запроса пароля для `steam-net-boost`.
- `--compat-cachy-run`: удаляет устаревший `/usr/local/bin/cachy-run.bak` и устанавливает перенаправляющую обёртку `/usr/local/bin/cachy-run` на `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): устанавливает и включает пользовательский юнит systemd `steam-auto-profiler-sync.path` и соответствующий oneshot-сервис для всех обнаруженных библиотек Steam.
- `--with-proton-updater`: устанавливает и включает ежедневный пользовательский таймер systemd `steam-auto-proton-update.timer` для обновления Proton-CachyOS SLR (сборки `gcc` или `--toolchain llvm`).
- `--with-steam-controller`: устанавливает `/etc/udev/rules.d/61-steam-controller-2026.rules` для Steam Controller 2026 (`Triton`/`Proteus`) и Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) с согласованными правами `ACTION!="remove"` `uaccess`/`uucp` для `usb`, `hidraw` и `ttyACM*`, правилом `ID_MM_DEVICE_IGNORE=1` (игнорирование `ModemManager`) и отключением выборочного энергосбережения USB для минимальной задержки (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: устанавливает `/usr/local/bin/steam-auto-clean-shaders` и хук pacman `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, срабатывающий при обновлении (`Upgrade`) пакетов `mesa`, `mesa-git`, `lib32-mesa` и `lib32-mesa-git`, чтобы автоматически очищать устаревшие кэши шейдеров.
- `--with-completions`: устанавливает автодополнение для `bash`, `zsh` и `fish` для всех восьми команд в пользовательские каталоги XDG (или в `/usr/share/...` при сочетании с `--system`).
- `--with-man`: устанавливает страницы руководства `man(1)` для всех восьми команд в `~/.local/share/man/man1/` (или в `/usr/share/man/man1/` при сочетании с `--system`).
- `--system`: устанавливает опциональные автодополнения и страницы `man` в системные каталоги `/usr/share/...` вместо пользовательских каталогов XDG.
- `--uninstall`: удаляет установленные бинарники, `rules.json`, ярлык рабочего стола, опциональные автодополнения/man-страницы, сетевой помощник и правило `sudoers`, udev-правила Steam Controller, хук pacman для Mesa, обёртку совместимости и пользовательские юниты systemd.

Чтобы обновить уже клонированный репозиторий:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Проверьте готовность системы перед синхронизацией игр:

```bash
steam-auto-run --doctor
```

---

## Полный конвейер запуска

1. **Определение AppID:** проверяет `SteamAppId`, `STEAM_COMPAT_APP_ID`, затем `GAMEID` (удаляя префикс `umu-` для Lutris/Heroic/UMU).
2. **Поиск в библиотеках и ярлыках:** `steam-auto-detect` сканирует корневые каталоги Steam и дополнительные библиотеки из `libraryfolders.vdf`, читает `appmanifest_<APPID>.acf` или в режиме «только чтение» обращается к бинарному файлу `userdata/*/config/shortcuts.vdf`, после чего выполняет однопроходный `find` глубиной до 10 уровней (исключая `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Пятиуровневый приоритет классификации:**
   - **1. `competitive-anticheat`:** известный соревновательный AppID или обнаруженная среда античита (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE и др.). Отключает OptiScaler, MLFG, vkBasalt и асинхронный DXVK; включает режим низкой задержки и сетевой QoS для сессии.
   - **2. `vr`:** обнаружены `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` или флаги ярлыка `vr-run`/`-vr`. Экспортирует `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** модульный FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Включает обновление до FSR 4 на уровне драйвера (`PROTON_FSR4_UPGRADE=1` или `PROTON_FSR4_RDNA3_UPGRADE=1` на AMD RDNA 3).
   - **4. `legacy-upscaler`:** устаревшие DLL для DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) или FSR 2/3.0. Устанавливает `AUTO_OPTISCALER=1` и заполняет подсказку `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** безопасный профиль с нативным Wine Wayland и VRR с низкой задержкой.
4. **Ограничение FPS под частоту VRR:** явное значение `VRR_CAP=<fps>` всегда имеет наивысший приоритет (`VRR_CAP=0` отключает ограничение). В остальных случаях активная частота обновления дисплея определяется через `kscreen-doctor` (активный режим `*` в KDE Plasma 6 или устаревший вывод `Hz`), `wlr-randr` либо `xrandr` и по умолчанию применяется 1:1 (`240 FPS` на 240 Гц). Включите `VRR_MINUS_MARGIN=1` для опционального запаса VRR `-6%` (`hz * 94 / 100`, например `225 FPS` на 240 Гц). В сессиях Gamescope лимиты DXVK/VKD3D не задаются, если `VRR_CAP` не указан явно.
5. **Защита от конфликтующих параметров и матрица настроек по умолчанию (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` принудительно применяется всегда, когда активны `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` или `USE_OPTISCALER=1` (предотвращает двойное повышение резкости и клиппинг HDR10).
   - **MLFG + Low-Latency / лимиты VRR:** `MLFG=1` (`USE_MLFG=1`) экспортирует `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, сбрасывает `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` и `DXVK_FRAME_PACE`, а на AMD RDNA 3 экспортирует `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Когда `USE_MLFG=0` и ограничение VRR активно, экспортируется `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Декларативный реестр `share/rules.json` и трёхслойный кэш:** общие PCI ID видеокарт, AppID с античитом, списки управляемых и устаревших переменных Proton (`retired_proton_vars`), имена пресетов `vkBasalt` и защиты по AppID хранятся в `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) с безопасными встроенными резервными значениями. `steam-auto-detect` поддерживает самоинвалидирующийся трёхслойный кэш (`hw.env`, `audio.env`, `app-<APPID>.env`); его можно в любой момент обойти через `SAP_NO_CACHE=1`.
   - **Настройки AMD RADV по умолчанию (безопасны для всех классов, включая `competitive-anticheat`):** на RDNA 4 / Mesa 27 по умолчанию установлено `USE_TRANSFER_QUEUE=0` (на RDNA 3 вне UE/Godot/защищённых игр — `1`; ручное включение `TRANSFER_QUEUE=1` задаёт `RADV_EXPERIMENTAL=transfer_queue` и `radv_enable_transfer_queue=true`). Активны `USE_NATIVE_ANTILAG=1` (нативный `VK_AMD_anti_lag` в Mesa 26.3+/27.0 при `USE_MLFG=0` с `ENABLE_LAYER_MESA_ANTI_LAG=0`) и `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode` без дубликатов). Экспериментальные флаги вычислений RDNA 4 (`hic,bfloat16,msrtss`) включаются только вручную через `RADV_EXP_COMPUTE=1`.
   - **Режим Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** включён по умолчанию для Proton-игр без античита (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, вне защищённых AppID). Экспортирует `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` и `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` в обычных играх и `200` в соревновательных; `DXVK_LOW_LATENCY_OFFSET` и `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` бережно объединяются с `DXVK_CONFIG` без перезаписи), `PROTON_FSR4_UPGRADE=1` на RDNA 4 (`+ PROTON_FSR4_RDNA3_UPGRADE=1` на RDNA 3 в Proton-CachyOS), опциональный `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, автоматически снимающий конфликтующий `wmma_rdna3_workaround` по `#364`), автоопределение `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` для наушников, `PROTON_NATIVE_AGS=1` на AMD, `PROTON_USE_WOW64=1` (`wow64`) и `WAYLANDDRV_RAWINPUT=1` (только при `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` и отключённом режиме Steam Controller). Жёстко заблокирован (`=0`) в `competitive-anticheat`, `AppID 594650` и нативных играх Linux. Для старых GPU с Vulkan <1.3 без античита автоматически выбирается `PROTON_DXVK_SAREK=1` (`dxvksarek`). Для `2073850` (THE FINALS) предусмотрена защита XWayland с учётом версии Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Слой Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** отключён по умолчанию (`LOW_LATENCY_LAYER=0`) на RDNA 4 (проблема апстрима `Korthos-Software/low_latency_layer#39`) и всегда, когда активен `PROTON_VKD3D_LOWLATENCY=1`; на более старых GPU AMD без античита с `sl.reflex.dll`, `sl.interposer.dll` или `nvngx_dlss*.dll` включается автоматически, если это безопасно. Жёстко заблокирован (`=0`) при `MLFG=1`, в `competitive-anticheat` и в нативных играх Linux.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1` на AMD RDNA 3/4 для `legacy-upscaler`):** автоматически активирует `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) в Proton-играх без античита с DLSS/XeSS/FSR 2 без нативного FSR 3.1+ и взаимно исключает `USE_AFMF=1` (`DISABLE_AFMF=1`). Жёстко отключён в `competitive-anticheat`, `594650`, `2483190`, `548430` и нативном Linux; отключается через `OPTISCALER=0`, `USE_OPTISCALER=0` или `CONSERVATIVE=1`.
   - **Защиты Unreal Engine 4/5 и стабильности compute-ring на RDNA 4 (`AUTO_ENGINE_UE=1`):** определяет структуру UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak`/`*.ucas`/`*.utoc`), по умолчанию задаёт `USE_TRANSFER_QUEUE=0` и `USE_BLEEDING_EDGE=0` на AMD RADV (сохраняя `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` и безопасные флаги `VKD3D_CONFIG`) и применяет отдельные защиты от зависания compute-ring для Forza Horizon 6 (`2483190`) и Deep Rock Galactic (`548430`).
   - **Приоритет минимальной задержки и опциональная генерация кадров (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` по умолчанию):** и `MLFG`, и `afmf-linux` (`VK_LAYER_AFMF`, управляется через `AFMF_ENABLE=1`) по умолчанию выключены, чтобы сохранять активными `PROTON_DXVK_LOWLATENCY=1` и `PROTON_VKD3D_LOWLATENCY=1`. При явном включении (`AFMF=1` / `USE_AFMF=1`) на игре без античита и не в VR экспортируются `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (и `AFMF_GAMESCOPE=1` под Gamescope), отключается `PROTON_VKD3D_LOWLATENCY`, ограничители `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` делятся пополам (`floor(VRR_CAP / 2)`, например базовые `120 FPS` на 240 Гц VRR), остаётся активным нативный RADV Anti-Lag, взаимно исключается `MLFG=1`. На `competitive-anticheat`, `594650`, `vr` и в `vr-run` жёстко задаётся `DISABLE_AFMF=1`.
   - **Явное отключение `=0`, `CONSERVATIVE=1` и наследование профилей:** любой короткий флаг (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) или ключ `.env` (`USE_*=0`) корректно переопределяет значения по умолчанию; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) разом отключает все экспериментальные параметры; старые файлы `.env` автоматически наследуют актуальные значения по умолчанию.
   - **Нативная маршрутизация Wayland, оверлея и PipeWire:** `steam-auto-run` и `steam-auto-detect` загружают безопасные переменные сессии (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) из `$XDG_CONFIG_HOME/environment.d/*.conf` с приоритетом `Переменные вызова > .env игры > environment.d > Умные настройки по умолчанию`. Внутри официального лаунчера Steam сохраняются `winewayland.drv`, PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) и динамический `PROTON_DISCORD_BRIDGE=1` (при наличии сокета/процесса Discord/Vesktop/Equibop; переопределяется через `SAP_DISCORD_IPC=0|1`). Сохраняется унаследованный `MESA_SHADER_CACHE_MAX_SIZE` (значение `16G` задаётся только если переменная не определена), а `LD_PRELOAD` остаётся чистым по умолчанию (`KEEP_OVERLAY=1` сохраняет оверлей Steam на нативном Wayland; `NO_OVERLAY=1` отключает его).
   - **Тихий запуск без диалогов и изоляция SDL под XWayland:** `NO_GUI=1` действует по умолчанию, поэтому игры без сохранённого `.env` запускаются мгновенно без всплывающих окон `kdialog`/`zenity` (при необходимости включите `FORCE_GUI=1` или `steam-auto-run --configure <APPID>`). При `USE_XWAYLAND=1` явно экспортируются `SDL_VIDEODRIVER=x11` и `SDL_VIDEO_DRIVER=x11`, чтобы унаследованный `SDL_VIDEO_DRIVER=wayland` не мешал играм под XWayland, таким как `594650`.
   - **Защита Hunt: Showdown 1896 (`AppID 594650`):** принудительно применяет `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` и `USE_NET_OPT=1` без конфликта с `USE_STEAM_CONTROLLER`. Включает опциональный `SHARPEN=1` (пресет `sharp-taa.conf` / `dls:cas`), но с оговоркой по совместимости Crytek/EAC — используйте осторожно на свой риск. `steam-auto-run --doctor` и `steam-auto-ui` проверяют `CompatToolMapping` в `config/config.vdf` для `594650` и предупреждают, если выбрана сборка `proton-cachyos*` (рекомендуются официальные `Proton 11.0-2` или `Proton Hotfix`).
   - **Steam Controller 2026 и Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (по умолчанию): обнаруживает устройства Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) через `/sys/bus/usb/devices/*` и `/sys/class/hidraw/*` (включая BLE) и выбирает `wayland-hdr` в Wayland или `xwayland` в X11.
     - `wayland-hdr`: сохраняет нативный `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) без лишнего `LD_PRELOAD`, подавляет `WAYLANDDRV_RAWINPUT`, экспортирует `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без токена `sdlinput`), запускает фоновый наблюдатель для `steam steam://forceinputappid/<APPID>` (~3 с и повтор ~8 с) и отслеживания переподключений через `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (задержка дребезга >= 2 с), а при выходе в общем обработчике `EXIT`/`INT`/`TERM` возвращает раскладку рабочего стола (`steam://forceinputappid/413080`, затем `0`).
     - `xwayland`: резервный режим с `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`).
     - `off` (`0`): отключает все переопределения маршрутизации контроллера. Устаревшее `USE_STEAM_CONTROLLER=1` отображается на `wayland-hdr` в Wayland или `xwayland` в X11.
   - **Современный DX12 и Safe DX12:** экспортирует `PROTON_NATIVE_AGS=1` на AMD и `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` при `USE_SAFEDX12=0` (при `SAFEDX12=1` оставляет `VKD3D_CONFIG=dxr12` и опускает токен `vkd3dbindlesstb`).
6. **Сопоставление compat-токенов и очистка устаревших переменных:** управляемые функции добавляются без перезаписи существующих пользовательских значений сразу в `PROTON_ADD_CONFIG` и `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Устаревшие переменные Proton/Wine, перечисленные в `share/rules.json` (секция `retired_proton_vars`), автоматически удаляются при запуске и вычищаются командой `steam-auto-sync --sanitize`.
7. **Автопереключение HDR в KDE Plasma 6 (`AUTO_HDR_SWITCH=1` по умолчанию на Wayland):** автоматически работает для запусков вне XWayland и Gamescope при наличии `kscreen-doctor` и `DXVK_HDR=1` (или `USE_HDR=1`). Проверяет основной активный экран через `kscreen-doctor -o`: если HDR уже включён, ничего не меняет (без мерцания); если выключен — включает перед запуском и возвращает SDR в обработчике `EXIT`/`INT`/`TERM`. Отключается через `AUTO_HDR_SWITCH=0` или `DXVK_NO_HDR=1`.
8. **Скрытый бенчмаркинг времени кадра (`BENCH=1`):** запускает MangoHud в скрытом CSV-режиме (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), по завершении игры разбирает frametime, дописывает `Avg FPS`, `1% Low FPS` и `P99 (ms)` в `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` и удаляет временные CSV-файлы.
9. **Тихое трёхэтапное самовосстановление после сбоев:** автоматически перехватывает как быстрые/отложенные вылеты (код выхода != 0 быстрее `60s`, настраивается через `SAP_CRASH_THRESHOLD_SEC`, чтобы не пропустить задержки `CrashReportClient.exe` в UE4), так и события зависания GPU / ring-timeout `amdgpu` в `journalctl`, дампы падений Wine/Proton в `coredumpctl` и сигнатуры `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (даже если обёртка Steam `reaper`/`proton` вернула `exit_code=0`). Эскалация выполняется по AppID (видна в `--inspect` и `steam-auto-sync --report`):
   - **Сбой 1 -> Этап 1 (`SAFE_LAYERS`):** если в упавшей сессии был активен любой экспериментальный слой (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), сохраняет `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, очищает кэши шейдеров игры (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) и записывает `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` в `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Если все шесть флагов уже были `0`, этап 1 пропускается с переходом сразу к этапу 2 и очисткой кэшей.
   - **Сбой 2 -> Этап 2 (`CONSERVATIVE_XWAYLAND`):** включает `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Сбой 3+ -> Этап 3 (`SAFE_BASELINE`):** сохраняет `USE_SAFE_BASELINE=1` и убирает опциональные переопределения Proton/DXVK/VKD3D до минимальных чистых настроек Proton (`RECOVERY_STAGE=3`).
   - Счётчик последовательных сбоев сбрасывается автоматически после чистой сессии (`>= 120s`, `exit_code=0`, без сигналов сбоя), **сохраняя** рабочий `.env`-профиль восстановления. Файлы состояния восстановления автоматически устаревают и архивируются в `recovery-archive/` после обновления Proton или Mesa либо спустя более 30 дней. Команда `steam-auto-run --reset <APPID>` (или **Reset Profile** в `steam-auto-ui`) очищает и `.env`-профиль, и состояние восстановления. При каждом сбое обработчик `EXIT` безусловно возвращает раскладку рабочего стола для Steam Controller 2026 (`steam://forceinputappid/413080` и `0`).
10. **Планировщик и жизненный цикл сети:** выполняет запуск по цепочке `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (только если `ananicy-cpp.service` неактивен) -> прямой запуск, с опциональным `PRIME=1` (`prime-run`). При `USE_NET_OPT=1` утилита `steam-net-boost` запускает `on`/`off` с подсчётом ссылок и блокировкой `flock`, сохраняя статическую корневую дисциплину CAKE и иерархии HTB + листовой CAKE.

---

## Единый центр управления (`steam-auto-ui`)

Запускайте `steam-auto-ui` из меню приложений рабочего стола, командой `steam-auto-run --ui` или напрямую:

```bash
steam-auto-ui                 # Автоопределение Qt6 GUI (PyQt6/PySide6) или curses TUI
steam-auto-ui --gui           # Принудительный запуск нативного окна Qt6 GUI
steam-auto-ui --tui           # Принудительный запуск curses TUI из stdlib (работает по SSH)
steam-auto-ui --lang ru       # Запуск с явным выбором языка интерфейса (27 языков)
steam-auto-ui --check         # Автономная самодиагностика (выводит JSON-диагностику)
```

`steam-auto-ui` автоматически определяет системную локаль из `LC_ALL` / `LC_MESSAGES` / `LANG` и предоставляет выпадающий список выбора языка в Qt6 GUI (а также горячую клавишу `L` в `curses` TUI) для мгновенного переключения между всеми 27 языками без перезапуска.

### Пять синхронизированных разделов

1. **Игры и профили (Games & Profiles):** фильтруемая таблица игр Steam и записей Non-Steam `shortcuts.vdf` только для чтения (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), бейдж SDK апскейлера (`AUTO_UPSCALER_INFO`), предзаполнение значений по умолчанию и проверка взаимных исключений в реальном времени для всех 18 элементов управления профилем (включая `AFMF Frame Generation (afmf-linux)` с автоблокировкой и подсказкой на `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` и 4-режимный переключатель `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 быстрых пресетов (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), живая панель **Resolved Effective Env** (вызывает `steam-auto-run --dry-run` без записи на диск и отображает заметки `Guard:`), `Dry-Run Preview`, переход к `Benchmarks` и `Reset Profile`.
2. **Система и телеметрия (System & Telemetry):** неблокирующий вывод в реальном времени результатов `steam-auto-run --doctor`, статуса `scxctl get` / `sched_ext`, версий установленного стека (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), объёма кэша шейдеров (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), предупреждений о даунгрейде git/AUR из `/var/log/pacman.log`, VRAM/загрузки/температуры GPU, пропускной способности и `av_delay` из `tc -s qdisc` для LAN (`10:`) и WAN (`20:`/root), а также `vr-mode status`.
3. **Синхронизация библиотеки (Library Sync):** индикатор запущенного процесса Steam и запуск в один клик `--report`, `--sanitize --dry-run`, `--sanitize` (блокируется, пока Steam запущен) и `--migrate-cachy-run`.
4. **Логи и восстановление (Logs & Recovery):** просмотр `last-launch.log` и `last-<APPID>.log`, анализ предупреждений `crash_hint` и применение безопасного режима Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) в один клик.
5. **Бенчмарки (Benchmarks):** фильтруемая сравнительная таблица замеров времени кадра `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Оркестрация VR (`vr-run`)

В Steam откройте **Свойства > Общие > Параметры запуска** для VR-игр и укажите:

```text
vr-run %command%
```

- Очищает унаследованные flatscreen-переопределения (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) и явно экспортирует `DISABLE_AFMF=1`.
- Автоматически выбирает дискретную видеокарту с наибольшим объёмом VRAM через `MESA_VK_DEVICE_SELECT` и задаёт `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` для GPU AMD.
- Динамически определяет пути OpenXR/OpenVR для WiVRn и xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) и настраивает `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` и `LD_LIBRARY_PATH`, не перезаписывая явно заданные пользователем переменные.
- Ведёт подсчёт активных сессий для `vr-mode on` / `vr-mode off` в `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (с `flock`), если установлен `vr-mode` (`VR_AUTO_MODE=0` отключает это поведение).
- Использует ту же цепочку планировщиков с учётом `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> прямой `exec`).
- Посмотреть итоговые переменные окружения можно в любой момент командой `vr-run --dry-run`.

`steam-auto-run` автоматически пропускает SteamVR (`250820`) и запуски с `-vr`/`--vr`, а `steam-auto-sync` автоматически назначает и сохраняет `vr-run %command%` для VR-игр.

---

## Steam Library Sync (`steam-auto-sync`) и обновление Proton-CachyOS

Полностью закройте Steam перед записью изменений в `localconfig.vdf`:

```bash
steam-auto-sync --report              # Аудит библиотеки и shortcuts.vdf в режиме «только чтение»
steam-auto-sync --print-library-paths # Показать все обнаруженные библиотеки Steam
steam-auto-sync --dry-run             # Предпросмотр изменений
steam-auto-sync                       # Прописать steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Предпросмотр очистки устаревших флагов
steam-auto-sync --sanitize            # Очистить лишние/устаревшие флаги (алиас: --clean)
steam-auto-sync --migrate-cachy-run   # Мигрировать старые профили cachy-run
steam-auto-sync --remove              # Удалить обёртку steam-auto-run
```

- Резервные копии `localconfig.vdf.bak.*` с отметкой времени автоматически очищаются с учётом `--keep-backups N` (по умолчанию `10`; `0` сохраняет все).
- Чтобы исключить конкретные AppID, перечислите их (по одному в строке, поддерживаются комментарии `#`) в `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Наблюдатель systemd для автосинхронизации (`./install.sh --with-auto-sync` или `steam-auto-sync --install-systemd`) запускает `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` при изменении манифестов Steam.
- Обновление Proton-CachyOS SLR (`steam-auto-proton-update`) поддерживает выбор канала компилятора (`--toolchain gcc|llvm`), сохранение выбора (`--set-toolchain`, записывается в `proton-updater.conf`) и проверку контракта совместимости (`--audit-contract`).

---

## Справочник CLI и профилей

### Команды

| Назначение | Команда |
| --- | --- |
| Аудит готовности системы | `steam-auto-run --doctor` (алиас `--check-system`) |
| Очистка устаревшего кэша/состояния | `steam-auto-run --doctor --clean-stale` |
| Экспорт диагностического архива | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Повторное применение раскладки Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Запуск центра управления (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` или `steam-auto-run --ui` |
| Инспекция игры (читаемый формат) | `steam-auto-run --inspect APPID` |
| Инспекция игры (JSON) | `steam-auto-detect --inspect --json APPID` |
| Интерактивная перенастройка профиля | `steam-auto-run --configure APPID` |
| Предпросмотр итогового окружения запуска | `steam-auto-run --dry-run [--json] APPID` |
| Сброс сохранённого профиля и восстановления | `steam-auto-run --reset APPID` |
| Список сохранённых профилей | `steam-auto-run --list-profiles` |
| Показать последний лог запуска | `steam-auto-run --last-log [APPID]` |
| Предпросмотр VR-окружения запуска | `vr-run --dry-run` |
| Очистка кэша шейдеров Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Обновление Proton-CachyOS SLR | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Проверка сетевого помощника (только чтение) | `steam-net-boost status [IFACE]` |

### Ключи `.env`-профилей и переопределения переменных окружения

Файлы профилей хранятся в `~/.config/steam-auto-profiler/profiles/<APPID>.env` и принимают строго разрешённый формат `KEY=VALUE` (подстановки команд оболочки и неизвестные ключи безопасно игнорируются):

| Ключ `.env` | Переменная окружения | Действие |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Принудительно использовать XWayland вместо нативного Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Отключить обновление до FSR 4 на уровне драйвера (по умолчанию `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Опциональная генерация кадров (по умолчанию `0` для минимальной задержки); отключает `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF и лимиты VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Опциональная генерация кадров `VK_LAYER_AFMF` (по умолчанию `0`); отключает `PROTON_VKD3D_LOWLATENCY`, делит лимит VRR пополам, исключает `MLFG=1`; заблокирована в античите / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Мост OptiScaler (автоматически `1` на AMD RDNA 3/4 `legacy-upscaler`; заблокирован для `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Включить резкость `vkBasalt` (`sharp-taa.conf` и др.; отключается при активных FSR 4 или OptiScaler; на `594650` опционально с оговоркой Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Выбрать пресет `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Исключить экспериментальные флаги `VKD3D_CONFIG` и токен `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Активировать сетевой QoS на время сессии через `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Предпочитать нативный SDL / эмуляцию Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Сохранить `LD_PRELOAD` для оверлея Steam |
| `USE_CEF_FIX=1` | `CEF=1` | Добавить `--in-process-gpu` для лаунчеров на базе CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Отключить NTSync для старых игр |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Отключить декорации оконного менеджера |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Пользовательский лимит кадров DXVK/VKD3D (`0` отключает ограничение) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Применить запас `-6%` от частоты обновления монитора (напр., `225 FPS` на 240 Гц) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Разрешить перехват системных горячих клавиш в Wine Wayland (по умолчанию `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` отключает) | Автоматически включать HDR в KDE Plasma 6 при запуске и возвращать SDR при выходе (по умолчанию `1` на Wayland при `kscreen-doctor` и `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Очередь SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (по умолчанию `0` на RDNA 4 / Mesa 27; `1` на RDNA 3 вне UE/Godot/защищённых игр) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Пространственный 3D-звук только для наушников (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) по метаданным PipeWire `device.form-factor`/`device.icon-name` и трассировке виртуальных PEQ-цепочек; `0` на колонках и в играх со встроенным бинауральным звуком (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Опциональный OpenAL Soft HRTF через кэшированный `ALSOFT_CONF` без перезаписи настроек пользователя (по умолчанию `0`; сохраняет `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Смещение планирования DX12 в мкс (по умолчанию `150` обычные игры, `200` соревновательные) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Опциональное знаковое смещение в мкс, объединяемое с `DXVK_CONFIG` без перезаписи |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Опциональный флаг перекрытия CPU-кадров, объединяемый с `DXVK_CONFIG` |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Явный выбор модели FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); снимает конфликтующий `wmma_rdna3_workaround` на RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Нативный RADV `VK_AMD_anti_lag` в Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; по умолчанию `1` на AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Слой Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (по умолчанию `0` на RDNA 4 / `#39` и при `PROTON_VKD3D_LOWLATENCY=1`; заблокирован в античите и MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Аппаратное декодирование видео Vulkan в Mesa 27.0 через `RADV_EXPERIMENTAL=video_decode` (по умолчанию `1` на AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Стек Ultra Bleeding-Edge (VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; по умолчанию `1` для игр без античита) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Ручное включение экспериментальных флагов RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (по умолчанию `0`) |
| — | `SAP_NO_CACHE=1` | Обойти самоинвалидирующийся трёхслойный кэш (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Общий откат, отключающий все экспериментальные параметры по умолчанию |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Маршрутизация Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr`, `xwayland` или `off` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Запустить скрытый CSV-бенчмарк MangoHud и сохранить сводку в JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Тихий запуск по умолчанию (`NO_GUI=1`); `FORCE_GUI=1` или `NO_GUI=0` открывает чек-лист `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Экспортировать переменные индикаторов HUD для FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Добавить `-vulkan` / обернуть запуск через `prime-run` |
| — | `GAMEID=umu-<appid>` | Разрешить AppID для UMU / Lutris / Heroic |

### Пространственный 3D-звук только для наушников и виртуальные узлы PipeWire

- **Политика:** `steam-auto-profiler` включает Steam Audio в Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) **только** на выходах для наушников/гарнитур. Колонки всегда остаются со значением `0`.
- **Тегирование виртуальных PEQ / filter-chain узлов:** `winepipewire.drv` читает `device.form-factor` напрямую с узла PipeWire. Добавьте стандартные метаданные в `capture.props` виртуального узла наушников и перезапустите `systemctl --user restart pipewire pipewire-pulse wireplumber`:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Если метаданные не указаны, `steam-auto-detect` автоматически отслеживает родительское устройство по цепочке `filter-chain` (`target.object`, `node.link-group`, связи `pw-dump` и `pw-link -l`), а `steam-auto-run --doctor` выводит подсказку `[INFO]`.
- **Без двойного HRTF:** не накладывайте внешние пространственные фильтры PipeWire SOFA поверх Steam Audio / Windows Sonic и оставляйте `USE_SPATIAL_SOUND=0` для игр со встроенным бинауральным звуком (например, `594650` CrySpatial). Параметрический эквалайзер (PEQ) не конфликтует с HRTF и остаётся активным.

---

## Lutris, Heroic, Faugus и UMU

- **Lutris:** включите расширенные настройки, выберите `proton-cachyos-slr` (или вашу сборку Proton), отключите Lutris runtime, включите приоритет системных библиотек и укажите `steam-auto-run` в качестве префикса команды.
- **Heroic / Faugus:** выберите `proton-cachyos-slr` и добавьте `steam-auto-run` как обёртку / префикс команды.
- **UMU / Protonfixes:** при необходимости экспортируйте `PROTON_VERB=waitforexitandrun` и `GAMEID=umu-<appid>`.

---

## Устранение неполадок

- **Быстрый вылет на Wayland или DX12:** откройте **Logs & Recovery** в `steam-auto-ui` (или выполните `steam-auto-run --last-log APPID`) и примените Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), либо запустите `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Игры с античитом не запускаются:** используйте `proton-cachyos-slr` (Steam Linux Runtime) и выполните `steam-auto-run --doctor`, чтобы проверить EAC v2, `/dev/ntsync` и `vm.max_map_count`.
- **Steam сбрасывает параметры запуска:** полностью закройте Steam перед выполнением `steam-auto-sync` или `steam-auto-sync --sanitize`.
- **Поведение оверлея Steam на Wayland:** по умолчанию `steam-auto-run` сохраняет `LD_PRELOAD` чистым на нативном Wayland; задайте `KEEP_OVERLAY=1` для конкретной игры, если нужен оверлей Valve (`XWAYLAND=1` только как ручной откат). Корректный `SIGTERM` (`exit_code=143`) от многоэтапных лаунчеров (например, Battle.net для Overwatch 2) не вызывает ложного срабатывания аварийного режима.
- **Неверный или отсутствующий лимит VRR:** задайте `VRR_CAP=<fps>` явно, `VRR_CAP=0` для отключения или `VRR_MINUS_MARGIN=1` для запаса `-6%`. В Gamescope лимиты DXVK/VKD3D экспортируются только при явно заданном `VRR_CAP`.
- **Проверка сетевого QoS:** выполните `steam-net-boost status` (без прав root, только чтение). Установите системный помощник командой `./install.sh --with-net-boost`, если нужен автоматический QoS для сессий.

---

См. также [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) и [i18n Index](../README.md) для всех 27 локализованных руководств.
