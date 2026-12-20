# Посібник користувача Steam Auto-Profiler

> Оригінальна документація: [English User Guide](../../USER_GUIDE.md) · Усі мови: [i18n Index](../README.md)

Цей посібник охоплює повне встановлення, тиху (без зайвих діалогів) оркестрацію запуску плоских (flatscreen) і VR-ігор в офіційному лаунчері Steam, нативну інтеграцію з Wayland і PipeWire, єдиний центр керування `steam-auto-ui`, синхронізацію бібліотеки (`localconfig.vdf`), бенчмаркінг, маршрутизацію Steam Controller 2026 (Wayland + HDR), пріоритет мінімальної затримки (з опціональною генерацією кадрів `MLFG=1` / `AFMF=1`), декларативний реєстр `share/rules.json`, тришаровий самоінвалідований кеш (`SAP_NO_CACHE=1`), просторовий 3D-звук лише для навушників, захисти стабільності RDNA 4, налаштовані пресети `vkBasalt` (`dls:cas` із шумозаглушенням), канал збірки Proton-CachyOS `-llvm`, прапорці `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, автоматичне перемикання HDR у KDE Plasma 6, розумне триетапне самовідновлення після швидких збоїв з автоархівацією, автоматичне очищення кешу шейдерів Mesa, загальний відкат `CONSERVATIVE=1` та діагностику для **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler — це легкий запускач і центр керування на Bash/Python для Linux, який аналізує Steam AppID (або сторонній ярлик Non-Steam), застосовує контекстно-залежний профіль із жорсткими захисними обмеженнями для драйверів, апскейлерів та античитів і запускає наявну команду гри. Він ніколи не постачає й не впроваджує сторонні середовища виконання Proton.

---

## Вимоги

- Сесія робочого столу Linux (KDE Plasma 6 / Wayland, GNOME, wlroots або X11), Bash 5+, Python 3.10+, Steam і стандартні базові утиліти.
- Опціональний нативний графічний інтерфейс центру керування: `PyQt6` або `PySide6` (за відсутності автоматично переходить на TUI на базі стандартної бібліотеки `curses` без зовнішніх залежностей).
- Опціональні діалоги передзапускового чек-листа: `kdialog` або `zenity`.
- Опціональний прихований бенчмаркінг часу кадру (frametime): `mangohud`.
- Опціональний мережевий помічник для ігрових сесій: `tc`, `ip` і `ethtool` (`sudo` потрібен лише під час встановлення з прапорцем `--with-net-boost`).

---

## Встановлення та оновлення

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` копіює всі вісім виконуваних файлів (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` та `steam-auto-proton-update`) до `~/.local/bin`, встановлює спільний декларативний реєстр `share/rules.json` до `~/.local/share/steam-auto-profiler/rules.json`, додає ярлик робочого столу (`~/.local/share/applications/steam-auto-profiler.desktop`), створює `~/.config/steam-auto-profiler/profiles` і встановлює всі шість пресетів `vkBasalt` на базі `dls:cas` із шумозаглушенням (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; типово `depthCapture = off`, `enableOnLaunch = True` і `VKBASALT_TOGGLE_KEY=Pause`). Переконайтеся, що `~/.local/bin` є у `PATH`.

Опціональні прапорці інсталятора можна поєднувати:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: встановлює `/usr/local/bin/steam-net-boost` (а також системні копії інших скриптів), `/usr/local/share/steam-auto-profiler/rules.json` і вузькообмежене правило `sudoers` без пароля для `steam-net-boost`.
- `--compat-cachy-run`: видаляє застарілий `/usr/local/bin/cachy-run.bak` та встановлює перенаправляючу обгортку `/usr/local/bin/cachy-run` на `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): встановлює та вмикає користувацький юніт systemd `steam-auto-profiler-sync.path` і відповідний oneshot-сервіс для всіх виявлених бібліотек Steam.
- `--with-proton-updater`: встановлює та вмикає щоденний користувацький таймер systemd `steam-auto-proton-update.timer` для оновлення Proton-CachyOS SLR (збірки `gcc` або `--toolchain llvm`).
- `--with-steam-controller`: встановлює `/etc/udev/rules.d/61-steam-controller-2026.rules` для Steam Controller 2026 (`Triton`/`Proteus`) та Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) з узгодженими правами `ACTION!="remove"` `uaccess`/`uucp` для `usb`, `hidraw` і `ttyACM*`, правилом `ID_MM_DEVICE_IGNORE=1` (ігнорування `ModemManager`) та вимкненим вибірковим енергозбереженням USB (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: встановлює `/usr/local/bin/steam-auto-clean-shaders` і хук pacman `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, що спрацьовує під час `Upgrade` пакетів `mesa`, `mesa-git`, `lib32-mesa` і `lib32-mesa-git` для автоматичного очищення застарілого кешу шейдерів.
- `--with-completions`: встановлює автодоповнення для `bash`, `zsh` і `fish` для всіх восьми команд у користувацькі каталоги XDG (або до `/usr/share/...` разом із `--system`).
- `--with-man`: встановлює сторінки посібника `man(1)` для всіх восьми команд у `~/.local/share/man/man1/` (або до `/usr/share/man/man1/` разом із `--system`).
- `--system`: встановлює опціональні автодоповнення та сторінки `man` у системні каталоги `/usr/share/...` замість користувацьких XDG.
- `--uninstall`: видаляє встановлені бінарники, `rules.json`, ярлик робочого столу, опціональні автодоповнення/man-сторінки, мережевий помічник і правило `sudoers`, udev-правила Steam Controller, хук pacman для Mesa, обгортку сумісності та користувацькі юніти systemd.

Щоб оновити наявну копію репозиторію:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Перевірте готовність системи перед синхронізацією ігор:

```bash
steam-auto-run --doctor
```

---

## Повний конвеєр запуску

1. **Визначення AppID:** перевіряє `SteamAppId`, `STEAM_COMPAT_APP_ID`, а потім `GAMEID` (видаляючи префікс `umu-` для Lutris/Heroic/UMU).
2. **Пошук у бібліотеках і ярликах:** `steam-auto-detect` сканує кореневі каталоги Steam та додаткові бібліотеки з `libraryfolders.vdf`, читає `appmanifest_<APPID>.acf` або в режимі «лише читання» звертається до бінарного `userdata/*/config/shortcuts.vdf`, після чого виконує однопрохідний `find` глибиною до 10 рівнів (відсікаючи `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **П'ятирівневий пріоритет класифікації:**
   - **1. `competitive-anticheat`:** відомий змагальний AppID або виявлене середовище античиту (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE тощо). Вимикає OptiScaler, MLFG, vkBasalt і асинхронний DXVK; вмикає режим низької затримки та мережевий QoS для сесії.
   - **2. `vr`:** виявлено `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` або прапорці ярлика `vr-run`/`-vr`. Експортує `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** модульний FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Вмикає оновлення до FSR 4 на рівні драйвера (`PROTON_FSR4_UPGRADE=1` або `PROTON_FSR4_RDNA3_UPGRADE=1` на AMD RDNA 3).
   - **4. `legacy-upscaler`:** застарілі DLL для DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) або FSR 2/3.0. Встановлює `AUTO_OPTISCALER=1` і формує підказку `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** безпечний профіль із нативним Wine Wayland і VRR із низькою затримкою.
4. **Обмеження частоти кадрів під VRR:** явне значення `VRR_CAP=<fps>` завжди має пріоритет (`VRR_CAP=0` вимикає обмеження). Інакше активна частота оновлення дисплея визначається через `kscreen-doctor` (активний режим `*` у KDE Plasma 6 або застарілий вивід `Hz`), `wlr-randr` або `xrandr` і типово застосовується 1:1 (`240 FPS` на 240 Гц). Увімкніть `VRR_MINUS_MARGIN=1` для опціонального запасу VRR `-6%` (`hz * 94 / 100`, наприклад `225 FPS` на 240 Гц). У сесіях Gamescope обмеження DXVK/VKD3D не задаються, якщо `VRR_CAP` не вказано явно.
5. **Захист від конфліктуючих параметрів і матриця типових налаштувань (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` примусово застосовується щоразу, коли активні `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` або `USE_OPTISCALER=1` (запобігає подвійному підвищенню різкості та кліпінгу HDR10).
   - **MLFG + Low-Latency / обмеження VRR:** `MLFG=1` (`USE_MLFG=1`) експортує `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, скидає `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` і `DXVK_FRAME_PACE`, а на AMD RDNA 3 експортує `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Коли `USE_MLFG=0` і обмеження VRR активне, експортується `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Декларативний реєстр `share/rules.json` і тришаровий кеш:** спільні PCI ID відеокарт, AppID з античитом, переліки керованих і застарілих змінних Proton (`retired_proton_vars`), назви пресетів `vkBasalt` та захисти за AppID зберігаються в `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) із безпечними резервними значеннями. `steam-auto-detect` підтримує самоінвалідований тришаровий кеш (`hw.env`, `audio.env`, `app-<APPID>.env`); обійти його будь-коли можна через `SAP_NO_CACHE=1`.
   - **Типові параметри AMD RADV (безпечні для всіх класів, зокрема `competitive-anticheat`):** на RDNA 4 / Mesa 27 типово `USE_TRANSFER_QUEUE=0` (на RDNA 3 поза UE/Godot/захищеними іграми — `1`; ручне увімкнення `TRANSFER_QUEUE=1` задає `RADV_EXPERIMENTAL=transfer_queue` і `radv_enable_transfer_queue=true`). Активні `USE_NATIVE_ANTILAG=1` (нативний `VK_AMD_anti_lag` у Mesa 26.3+/27.0 при `USE_MLFG=0` з `ENABLE_LAYER_MESA_ANTI_LAG=0`) і `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode` без дублікатів). Експериментальні обчислювальні прапорці RDNA 4 (`hic,bfloat16,msrtss`) вмикаються лише явно через `RADV_EXP_COMPUTE=1`.
   - **Режим Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** типово увімкнено для Proton-ігор без античиту (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, поза захищеними AppID). Експортує `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` і `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` у звичайних іграх та `200` у змагальних; `DXVK_LOW_LATENCY_OFFSET` і `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` об'єднуються з `DXVK_CONFIG` без перезапису), `PROTON_FSR4_UPGRADE=1` на RDNA 4 (`+ PROTON_FSR4_RDNA3_UPGRADE=1` на RDNA 3 у Proton-CachyOS), опціональний `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, який автоматично прибирає конфліктний `wmma_rdna3_workaround` згідно з `#364`), автовизначення `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` для навушників, `PROTON_NATIVE_AGS=1` на AMD, `PROTON_USE_WOW64=1` (`wow64`) та `WAYLANDDRV_RAWINPUT=1` (лише при `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` і вимкненому Steam Controller). Жорстко заблоковано (`=0`) у `competitive-anticheat`, `AppID 594650` та нативних іграх Linux. Для старіших GPU із Vulkan <1.3 без античиту автоматично обирається `PROTON_DXVK_SAREK=1` (`dxvksarek`). Для `2073850` (THE FINALS) передбачено захист XWayland з урахуванням версій Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Шар Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** типово вимкнено (`LOW_LATENCY_LAYER=0`) на RDNA 4 (`Korthos-Software/low_latency_layer#39`) і завжди, коли активний `PROTON_VKD3D_LOWLATENCY=1`; на старіших GPU AMD без античиту з `sl.reflex.dll`, `sl.interposer.dll` або `nvngx_dlss*.dll` вмикається автоматично, коли це безпечно. Жорстко заблоковано (`=0`) при `MLFG=1`, у `competitive-anticheat` і в нативних іграх Linux.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1` на AMD RDNA 3/4 для `legacy-upscaler`):** автоматично вмикає `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) у Proton-іграх без античиту з DLSS/XeSS/FSR 2 без нативного FSR 3.1+ та взаємно виключає `USE_AFMF=1` (`DISABLE_AFMF=1`). Жорстко вимкнено в `competitive-anticheat`, `594650`, `2483190`, `548430` і нативному Linux; вимикається через `OPTISCALER=0`, `USE_OPTISCALER=0` або `CONSERVATIVE=1`.
   - **Захисти Unreal Engine 4/5 і стабільності compute-ring на RDNA 4 (`AUTO_ENGINE_UE=1`):** виявляє структуру UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak`/`*.ucas`/`*.utoc`), типово задає `USE_TRANSFER_QUEUE=0` і `USE_BLEEDING_EDGE=0` на AMD RADV (зберігаючи `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` і безпечні прапорці `VKD3D_CONFIG`) та застосовує окремі захисти від зависань compute-ring для Forza Horizon 6 (`2483190`) і Deep Rock Galactic (`548430`).
   - **Пріоритет мінімальної затримки та опціональна генерація кадрів (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` типово):** і `MLFG`, і `afmf-linux` (`VK_LAYER_AFMF`, керується через `AFMF_ENABLE=1`) типово вимкнені, щоб зберігати активними `PROTON_DXVK_LOWLATENCY=1` і `PROTON_VKD3D_LOWLATENCY=1`. У разі явного ввімкнення (`AFMF=1` / `USE_AFMF=1`) в іграх без античиту й не в VR експортуються `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (та `AFMF_GAMESCOPE=1` у Gamescope), вимикається `PROTON_VKD3D_LOWLATENCY`, ліміти `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` діляться навпіл (`floor(VRR_CAP / 2)`, напр. базові `120 FPS` на 240 Гц VRR), зберігається нативний RADV Anti-Lag, взаємно виключається `MLFG=1`. Для `competitive-anticheat`, `594650`, `vr` і `vr-run` жорстко задається `DISABLE_AFMF=1`.
   - **Явне вимкнення `=0`, `CONSERVATIVE=1` та успадкування профілів:** будь-який короткий прапорець (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) або ключ `.env` (`USE_*=0`) коректно перевизначає типові значення; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) одночасно вимикає всі експериментальні параметри; старіші `.env`-файли автоматично успадковують актуальні типові налаштування.
   - **Нативна маршрутизація Wayland, оверлея та PipeWire:** `steam-auto-run` і `steam-auto-detect` завантажують безпечні змінні сесії (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) із `$XDG_CONFIG_HOME/environment.d/*.conf` із пріоритетом `Змінні виклику > .env гри > environment.d > Розумні типові`. В офіційному лаунчері Steam зберігаються `winewayland.drv`, PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) та динамічний `PROTON_DISCORD_BRIDGE=1` (перевизначається через `SAP_DISCORD_IPC=0|1`). Успадкований `MESA_SHADER_CACHE_MAX_SIZE` зберігається (типово `16G`, лише якщо не задано), а `LD_PRELOAD` лишається чистим (`KEEP_OVERLAY=1` зберігає оверлей Steam на нативному Wayland; `NO_OVERLAY=1` вимикає його).
   - **Тихий запуск та ізоляція SDL під XWayland:** `NO_GUI=1` діє типово, тому ігри без збереженого `.env` стартують одразу без вікон `kdialog`/`zenity` (за потреби задайте `FORCE_GUI=1` або `steam-auto-run --configure <APPID>`). За `USE_XWAYLAND=1` явно експортуються `SDL_VIDEODRIVER=x11` і `SDL_VIDEO_DRIVER=x11`, щоб успадкований `SDL_VIDEO_DRIVER=wayland` не потрапляв в XWayland-ігри на кшталт `594650`.
   - **Захист Hunt: Showdown 1896 (`AppID 594650`):** примусово вмикає `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` і `USE_NET_OPT=1` без конфлікту з `USE_STEAM_CONTROLLER`. Дозволяє опціональний `SHARPEN=1` (пресет `sharp-taa.conf` / `dls:cas`), але з застереженням щодо сумісності Crytek/EAC. `steam-auto-run --doctor` і `steam-auto-ui` перевіряють `CompatToolMapping` у `config/config.vdf` і попереджають у разі вибору `proton-cachyos*` (рекомендовано офіційні `Proton 11.0-2` або `Proton Hotfix`).
   - **Steam Controller 2026 і Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (типово): виявляє пристрої Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) через `/sys/bus/usb/devices/*` і `/sys/class/hidraw/*` (включно з BLE) та обирає `wayland-hdr` у Wayland або `xwayland` в X11.
     - `wayland-hdr`: зберігає нативний `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) без зайвого `LD_PRELOAD`, пригнічує `WAYLANDDRV_RAWINPUT`, експортує `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`), запускає фоновий наглядач для `steam steam://forceinputappid/<APPID>` (~3 с і повтор ~8 с) та перепідключень через `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (затримка >= 2 с), а на виході в обробнику `EXIT`/`INT`/`TERM` повертає розкладку робочого столу (`steam://forceinputappid/413080`, потім `0`).
     - `xwayland`: резервний режим із `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`).
     - `off` (`0`): вимикає всі перевизначення контролера. Застаріле `USE_STEAM_CONTROLLER=1` відповідає `wayland-hdr` у Wayland або `xwayland` в X11.
   - **Сучасний DX12 і Safe DX12:** експортує `PROTON_NATIVE_AGS=1` на AMD і `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` за `USE_SAFEDX12=0` (при `SAFEDX12=1` залишає `VKD3D_CONFIG=dxr12` і пропускає `vkd3dbindlesstb`).
6. **Зіставлення compat-токенів та очищення застарілих змінних:** керовані функції додаються без перезапису наявних користувацьких значень одночасно до `PROTON_ADD_CONFIG` і `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Застарілі змінні Proton/Wine, перелічені у `share/rules.json` (секція `retired_proton_vars`), очищаються під час запуску й прибираються командою `steam-auto-sync --sanitize`.
7. **Автоперемикання HDR у KDE Plasma 6 (`AUTO_HDR_SWITCH=1` типово у Wayland):** автоматично діє поза XWayland і Gamescope за наявності `kscreen-doctor` і `DXVK_HDR=1` (або `USE_HDR=1`). Перевіряє основний екран через `kscreen-doctor -o`: якщо HDR уже увімкнено — нічого не змінює; якщо вимкнено — вмикає перед запуском і повертає SDR в обробнику `EXIT`/`INT`/`TERM`. Вимикається через `AUTO_HDR_SWITCH=0` або `DXVK_NO_HDR=1`.
8. **Прихований бенчмаркінг часу кадру (`BENCH=1`):** запускає MangoHud у прихованому CSV-режимі (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), після завершення гри аналізує frametime, додає `Avg FPS`, `1% Low FPS` і `P99 (ms)` до `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` і видаляє тимчасові CSV-файли.
9. **Тихе триетапне самовідновлення після збоїв:** автоматично виявляє як швидкі/відкладені вильоти (ненульовий код виходу швидше ніж за `60s`, налаштовується через `SAP_CRASH_THRESHOLD_SEC`), так і зависання GPU / ring-timeout `amdgpu` у `journalctl`, дампи збоїв Wine/Proton у `coredumpctl` та сигнатури `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (навіть якщо обгортка Steam `reaper`/`proton` повернула `exit_code=0`). Ескалація виконується окремо для кожного AppID (видима в `--inspect` і `steam-auto-sync --report`):
   - **Збій 1 -> Етап 1 (`SAFE_LAYERS`):** якщо під час збою був активний будь-який експериментальний шар (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), зберігає їх у `0`, очищає кеші шейдерів гри (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) і записує `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` у `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Якщо всі шість прапорців уже були `0`, одразу переходить до етапу 2 з очищенням кешів.
   - **Збій 2 -> Етап 2 (`CONSERVATIVE_XWAYLAND`):** вмикає `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Збій 3+ -> Етап 3 (`SAFE_BASELINE`):** зберігає `USE_SAFE_BASELINE=1` та зводить опціональні перевизначення Proton/DXVK/VKD3D до мінімального чистого стандарту Proton (`RECOVERY_STAGE=3`).
   - Лічильник збоїв автоматично скидається після чистої сесії (`>= 120s`, `exit_code=0`, без ознак збою), **зберігаючи** робочий `.env`-профіль відновлення. Файли стану автоматично застарівають і архівуються до `recovery-archive/` після оновлення Proton/Mesa або через >30 днів. `steam-auto-run --reset <APPID>` (або **Reset Profile** у `steam-auto-ui`) очищає і профіль `.env`, і стан відновлення. У разі кожного збою обробник `EXIT` безумовно повертає розкладку робочого столу для Steam Controller 2026 (`steam://forceinputappid/413080` і `0`).
10. **Планувальник і життєвий цикл мережі:** виконує запуск ланцюжком `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (лише коли `ananicy-cpp.service` неактивний) -> прямий запуск, з опціональним `PRIME=1` (`prime-run`). Якщо `USE_NET_OPT=1`, `steam-net-boost` виконує `on`/`off` із підрахунком посилань і `flock`, зберігаючи статичний кореневий CAKE та ієрархії HTB + листовий CAKE.

---

## Єдиний центр керування (`steam-auto-ui`)

Запускайте `steam-auto-ui` із меню програм робочого столу, через `steam-auto-run --ui` або напряму:

```bash
steam-auto-ui                 # Автовизначення Qt6 GUI (PyQt6/PySide6) або curses TUI
steam-auto-ui --gui           # Примусово відкрити нативне вікно Qt6 GUI
steam-auto-ui --tui           # Примусово запустити curses TUI зі stdlib (працює через SSH)
steam-auto-ui --lang uk       # Запуск із явним вибором мови інтерфейсу (27 мов)
steam-auto-ui --check         # Автономна самоперевірка (виводить JSON-діагностику)
```

`steam-auto-ui` автоматично визначає системну локаль із `LC_ALL` / `LC_MESSAGES` / `LANG` і надає випадаючий список вибору мови у Qt6 GUI (та гарячу клавішу `L` у `curses` TUI) для миттєвого перемикання між усіма 27 мовами без перезапуску.

### П'ять синхронізованих розділів

1. **Ігри та профілі (Games & Profiles):** фільтрована таблиця ігор Steam і записів Non-Steam `shortcuts.vdf` лише для читання (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), бейдж SDK апскейлера (`AUTO_UPSCALER_INFO`), попереднє заповнення типових значень і жива перевірка взаємних виключень для всіх 18 елементів керування профілем (включно з `AFMF Frame Generation (afmf-linux)` з автоблокуванням на `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` та 4-режимним перемикачем `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 швидких пресетів (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), жива панель **Resolved Effective Env** (виконує `steam-auto-run --dry-run` без запису на диск і показує нотатки `Guard:`), `Dry-Run Preview`, перехід до `Benchmarks` і `Reset Profile`.
2. **Система та телеметрія (System & Telemetry):** неблокувальний вивід наживо результатів `steam-auto-run --doctor`, стану `scxctl get` / `sched_ext`, версій встановленого стеку (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), обсягу кешу шейдерів (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), попереджень про даунгрейд git/AUR із `/var/log/pacman.log`, VRAM/завантаження/температури GPU, пропускної здатності та `av_delay` із `tc -s qdisc` для LAN (`10:`) проти WAN (`20:`/root), а також `vr-mode status`.
3. **Синхронізація бібліотеки (Library Sync):** живий банер стану запущеного Steam і запуск в один клік `--report`, `--sanitize --dry-run`, `--sanitize` (блокується, доки Steam працює) та `--migrate-cachy-run`.
4. **Логи та відновлення (Logs & Recovery):** перегляд `last-launch.log` і `last-<APPID>.log`, перевірка сповіщень `crash_hint` і застосування безпечного режиму Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) в один клік.
5. **Бенчмарки (Benchmarks):** фільтрована порівняльна таблиця прогонів часу кадру `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Оркестрація VR (`vr-run`)

У Steam відкрийте **Властивості > Загальні > Параметри запуску** для VR-ігор і задайте:

```text
vr-run %command%
```

- Очищає успадковані flatscreen-перевизначення (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) та явно експортує `DISABLE_AFMF=1`.
- Автоматично обирає дискретну відеокарту з найбільшим обсягом VRAM через `MESA_VK_DEVICE_SELECT` і встановлює `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` на GPU AMD.
- Динамічно визначає шляхи OpenXR/OpenVR для WiVRn та xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) і налаштовує `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` та `LD_LIBRARY_PATH`, не перезаписуючи явні перевизначення користувача.
- Веде підрахунок посилань для `vr-mode on` / `vr-mode off` у `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (із `flock`), якщо встановлено `vr-mode` (`VR_AUTO_MODE=0` вимикає це).
- Працює через той самий ланцюжок планувальників з урахуванням `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> прямий `exec`).
- Попередньо переглянути визначені змінні можна будь-коли командою `vr-run --dry-run`.

`steam-auto-run` автоматично обходить SteamVR (`250820`) і запуски з `-vr`/`--vr`, а `steam-auto-sync` автоматично призначає та зберігає `vr-run %command%` для VR-ігор.

---

## Синхронізація бібліотеки (`steam-auto-sync`) та оновлення Proton-CachyOS

Повністю закрийте Steam перед записом до `localconfig.vdf`:

```bash
steam-auto-sync --report              # Аудит бібліотеки та shortcuts.vdf у режимі «лише читання»
steam-auto-sync --print-library-paths # Показати всі виявлені бібліотеки Steam
steam-auto-sync --dry-run             # Попередній перегляд змін
steam-auto-sync                       # Додати steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Попередній перегляд очищення застарілих прапорців
steam-auto-sync --sanitize            # Очистити зайві/застарілі прапорці (аліас: --clean)
steam-auto-sync --migrate-cachy-run   # Мігрувати старі профілі cachy-run
steam-auto-sync --remove              # Видалити обгортку steam-auto-run
```

- Резервні копії `localconfig.vdf.bak.*` із мітками часу очищаються автоматично параметром `--keep-backups N` (типово `10`; `0` зберігає всі).
- Щоб виключити певні AppID, перелічіть їх (по одному в рядку, дозволено коментарі `#`) у `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Спостерігач systemd для автосинхронізації (`./install.sh --with-auto-sync` або `steam-auto-sync --install-systemd`) запускає `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`, коли змінюються маніфести Steam.
- Утиліта оновлення Proton-CachyOS SLR (`steam-auto-proton-update`) підтримує вибір компілятора (`--toolchain gcc|llvm`), збереження вибору (`--set-toolchain` у `proton-updater.conf`) і перевірку контракту сумісності (`--audit-contract`).

---

## Довідник CLI та профілів

### Команди

| Призначення | Команда |
| --- | --- |
| Аудит готовності системи | `steam-auto-run --doctor` (аліас `--check-system`) |
| Очищення застарілого кешу/стану | `steam-auto-run --doctor --clean-stale` |
| Експорт діагностичного пакета | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Повторне застосування розкладки Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Запуск центру керування (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` або `steam-auto-run --ui` |
| Інспекція гри (читабельний формат) | `steam-auto-run --inspect APPID` |
| Інспекція гри (JSON) | `steam-auto-detect --inspect --json APPID` |
| Інтерактивне переналаштування профілю | `steam-auto-run --configure APPID` |
| Попередній перегляд середовища запуску | `steam-auto-run --dry-run [--json] APPID` |
| Скидання збереженого профілю й відновлення | `steam-auto-run --reset APPID` |
| Список збережених профілів | `steam-auto-run --list-profiles` |
| Показати останній лог запуску | `steam-auto-run --last-log [APPID]` |
| Попередній перегляд VR-середовища | `vr-run --dry-run` |
| Очищення кешу шейдерів Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Оновлення Proton-CachyOS SLR | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Перевірка мережевого помічника (лише читання) | `steam-net-boost status [IFACE]` |

### Ключі `.env`-профілів і перевизначення змінних середовища

Файли профілів зберігаються у `~/.config/steam-auto-profiler/profiles/<APPID>.env` і приймають дозволений формат `KEY=VALUE` (підстановки команд оболонки та невідомі ключі безпечно ігноруються):

| Ключ `.env` | Змінна середовища | Дія |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Примусово використовувати XWayland замість нативного Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Вимкнути оновлення до FSR 4 на рівні драйвера (типово `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Опціональна генерація кадрів (типово `0` для мінімальної затримки); вимикає `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF і ліміти VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Опціональна генерація кадрів `VK_LAYER_AFMF` (типово `0`); вимикає `PROTON_VKD3D_LOWLATENCY`, ділить ліміт VRR навпіл, взаємно виключає `MLFG=1`; заблокована в античиті / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Міст OptiScaler (автоматично `1` на AMD RDNA 3/4 `legacy-upscaler`; заблоковано для `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Увімкнути різкість `vkBasalt` (`sharp-taa.conf` тощо; вимикається за FSR 4/OptiScaler; на `594650` опціонально із застереженням Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Вибір пресета `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Пропустити експериментальні прапорці `VKD3D_CONFIG` і токен `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Активувати мережевий QoS на час сесії через `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Надати перевагу нативному SDL / емуляції Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Зберегти `LD_PRELOAD` для оверлея Steam |
| `USE_CEF_FIX=1` | `CEF=1` | Додати `--in-process-gpu` для лаунчерів на базі CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Вимкнути NTSync для старих ігор |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Вимкнути декорації віконного менеджера |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Власне обмеження кадрів DXVK/VKD3D (`0` вимикає обмеження) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Застосувати запас `-6%` від частоти оновлення монітора (напр., `225 FPS` на 240 Гц) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Дозволити перехоплення гарячих клавіш у Wine Wayland (типово `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` вимикає) | Автоматично вмикати HDR у KDE Plasma 6 під час запуску й повертати SDR при виході (типово `1` у Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Черга SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (типово `0` на RDNA 4 / Mesa 27; `1` на RDNA 3 поза UE/Godot/захищеними іграми) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Просторовий 3D-звук лише для навушників (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) через метадані PipeWire `device.form-factor`/`device.icon-name` і трасування віртуальних PEQ-ланцюжків; `0` на колонках і в іграх із вбудованим бінауральним звуком (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Опціональний OpenAL Soft HRTF через кешований `ALSOFT_CONF` без перезапису (типово `0`; зберігає `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Зсув планування DX12 у мкс (типово `150` загальний, `200` змагальний) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Опціональний знаковий зсув у мкс, що об'єднується з `DXVK_CONFIG` без перезапису |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Опціональне перекриття CPU-кадрів, що об'єднується з `DXVK_CONFIG` |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Явний вибір моделі FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); знімає конфліктний `wmma_rdna3_workaround` на RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Нативний RADV `VK_AMD_anti_lag` у Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; типово `1` на AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Шар Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (типово `0` на RDNA 4 / `#39` і при `PROTON_VKD3D_LOWLATENCY=1`; блокується в античиті/MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Апаратне декодування відео Vulkan у Mesa 27.0 через `RADV_EXPERIMENTAL=video_decode` (типово `1` на AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Стек Ultra Bleeding-Edge (VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; типово `1` для ігор без античиту) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Ручне ввімкнення експериментальних прапорців RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (типово `0`) |
| — | `SAP_NO_CACHE=1` | Обійти тришаровий кеш (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Загальний відкат, що вимикає всі експериментальні типові параметри |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Маршрутизація Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr`, `xwayland` або `off` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Запустити прихований CSV-бенчмарк MangoHud і зберегти підсумок у JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Тихий запуск типово (`NO_GUI=1`); `FORCE_GUI=1` або `NO_GUI=0` відкриває чек-лист `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Експортувати змінні індикаторів HUD для FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Додати `-vulkan` / обгорнути запуск через `prime-run` |
| — | `GAMEID=umu-<appid>` | Визначити AppID для UMU / Lutris / Heroic |

### Просторовий 3D-звук лише для навушників і віртуальні вузли PipeWire

- **Політика:** `steam-auto-profiler` вмикає Steam Audio у Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) **лише** на виходах для навушників/гарнітур. Колонки завжди залишаються зі значенням `0`.
- **Тегування віртуальних PEQ / filter-chain вузлів:** `winepipewire.drv` читає `device.form-factor` безпосередньо з вузла PipeWire. Додайте стандартні метадані до `capture.props` вашого віртуального вузла навушників і виконайте `systemctl --user restart pipewire pipewire-pulse wireplumber`:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Якщо метадані не задані, `steam-auto-detect` автоматично відстежує батьківський пристрій уздовж `filter-chain` (`target.object`, `node.link-group`, зв'язки `pw-dump` і `pw-link -l`), а `steam-auto-run --doctor` показує підказку `[INFO]`.
- **Без подвійного HRTF:** не накладайте зовнішні просторові фільтри PipeWire SOFA поверх Steam Audio / Windows Sonic і залишайте `USE_SPATIAL_SOUND=0` для ігор із вбудованим бінауральним звуком (наприклад, `594650` CrySpatial). Параметричний еквалайзер (PEQ) не конфліктує з HRTF і залишається активним.

---

## Lutris, Heroic, Faugus та UMU

- **Lutris:** увімкніть розширені параметри, виберіть `proton-cachyos-slr` (або вашу збірку Proton), вимкніть Lutris runtime, увімкніть перевагу системних бібліотек і задайте `steam-auto-run` як префікс команди.
- **Heroic / Faugus:** виберіть `proton-cachyos-slr` і додайте `steam-auto-run` як обгортку / префікс команди.
- **UMU / Protonfixes:** за потреби експортуйте `PROTON_VERB=waitforexitandrun` і `GAMEID=umu-<appid>`.

---

## Вирішення проблем

- **Швидкий виліт на Wayland або DX12:** відкрийте **Logs & Recovery** у `steam-auto-ui` (або виконайте `steam-auto-run --last-log APPID`) та застосуйте Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), або запустіть `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Ігри з античитом не запускаються:** використовуйте `proton-cachyos-slr` (Steam Linux Runtime) і виконайте `steam-auto-run --doctor`, щоб перевірити EAC v2, `/dev/ntsync` і `vm.max_map_count`.
- **Steam скидає параметри запуску:** повністю закрийте Steam перед виконанням `steam-auto-sync` або `steam-auto-sync --sanitize`.
- **Поведінка оверлея Steam на Wayland:** типово `steam-auto-run` зберігає `LD_PRELOAD` чистим на нативному Wayland; задайте `KEEP_OVERLAY=1` для окремої гри, якщо потрібен оверлей Valve (`XWAYLAND=1` лише як ручний відкат). Коректний `SIGTERM` (`exit_code=143`) від багатоетапних лаунчерів (наприклад, Battle.net для Overwatch 2) не спричиняє хибного спрацьовування аварійного режиму.
- **Неправильне або відсутнє обмеження VRR:** задайте `VRR_CAP=<fps>` явно, `VRR_CAP=0` для вимкнення або `VRR_MINUS_MARGIN=1` для запасу `-6%`. У Gamescope обмеження DXVK/VKD3D експортуються лише за явно заданого `VRR_CAP`.
- **Перевірка мережевого QoS:** виконайте `steam-net-boost status` (без прав root, лише читання). Встановіть системний помічник командою `./install.sh --with-net-boost`, якщо потрібен автоматичний QoS для сесій.

---

Див. також [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) та [i18n Index](../README.md) для всіх 27 локалізованих посібників.
