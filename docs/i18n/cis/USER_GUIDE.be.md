# Кіраўніцтва карыстальніка Steam Auto-Profiler

> Арыгінальная дакументацыя: [English User Guide](../../USER_GUIDE.md) · Усе мовы: [i18n Index](../README.md)

Гэтае кіраўніцтва ахоплівае поўную ўстаноўку, ціхую (без лішніх дыялогаў) аркестрацыю запуску плоскіх (flatscreen) і VR-гульняў у афіцыйным лаўнчары Steam, натыўную інтэграцыю з Wayland і PipeWire, адзіны цэнтр кіравання `steam-auto-ui`, сінхранізацыю бібліятэкі (`localconfig.vdf`), бенчмаркінг, маршрутызацыю Steam Controller 2026 (Wayland + HDR), прыярытэт мінімальнай затрымкі (з апцыянальнай генерацыяй кадраў `MLFG=1` / `AFMF=1`), дэкларатыўны рэестр `share/rules.json`, трохслойны самаінвалідаваны кэш (`SAP_NO_CACHE=1`), прасторавы 3D-гук толькі для навушнікаў, аховы стабільнасці RDNA 4, наладжаныя прэсеты `vkBasalt` (`dls:cas` з шумападаўленнем), канал зборкі Proton-CachyOS `-llvm`, сцягі `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, аўтаматычнае пераключэнне HDR у KDE Plasma 6, разумнае трохэтапнае самааднаўленне пасля хуткіх збояў з аўтаархівацыяй, аўтаматычную ачыстку кэша шэйдараў Mesa, агульны адкат `CONSERVATIVE=1` і дыягностыку для **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler — гэта лёгкі запускальнік і цэнтр кіравання на Bash/Python для Linux, які аналізуе Steam AppID (або старонняе спасыланне Non-Steam), прымяняе кантэкстна-залежны профіль са строгімі ахоўнымі абмежаваннямі для драйвераў, апскейлераў і антычытаў і запускае існуючую каманду гульні. Ён ніколі не пастаўляе і не ўкараняе староннія асяроддзі выканання Proton.

---

## Патрабаванні

- Сесія працоўнага стала Linux (KDE Plasma 6 / Wayland, GNOME, wlroots або X11), Bash 5+, Python 3.10+, Steam і стандартныя базавыя ўтыліты.
- Апцыянальны натыўны графічны інтэрфейс цэнтра кіравання: `PyQt6` або `PySide6` (пры адсутнасці аўтаматычна пераключаецца на TUI на базе стандартнай бібліятэкі `curses` без знешніх залежнасцей).
- Апцыянальныя дыялогі перадзапусковага чэк-ліста: `kdialog` або `zenity`.
- Апцыянальны схаваны бенчмаркінг часу кадра (frametime): `mangohud`.
- Апцыянальны сеткавы памочнік для гульнявых сесій: `tc`, `ip` і `ethtool` (`sudo` патрэбны толькі падчас устаноўкі са сцягам `--with-net-boost`).

---

## Устаноўка і абнаўленні

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` капіруе ўсе восем выконваемых файлаў (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` і `steam-auto-proton-update`) у `~/.local/bin`, усталёўвае агульны дэкларатыўны рэестр `share/rules.json` у `~/.local/share/steam-auto-profiler/rules.json`, дадае ярлык працоўнага стала (`~/.local/share/applications/steam-auto-profiler.desktop`), стварае `~/.config/steam-auto-profiler/profiles` і ўсталёўвае ўсе шэсць прэсетаў `vkBasalt` на базе `dls:cas` з шумападаўленнем (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; па змаўчанні `depthCapture = off`, `enableOnLaunch = True` і `VKBASALT_TOGGLE_KEY=Pause`). Пераканайцеся, што `~/.local/bin` ёсць у `PATH`.

Апцыянальныя сцягі ўсталёўшчыка можна камбінаваць:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: усталёўвае `/usr/local/bin/steam-net-boost` (а таксама сістэмныя копіі іншых скрыптоў), `/usr/local/share/steam-auto-profiler/rules.json` і вузкаабмежаванае правіла `sudoers` без пароля для `steam-net-boost`.
- `--compat-cachy-run`: выдаляе састарэлы `/usr/local/bin/cachy-run.bak` і ўсталёўвае перанакіравальную абгортку `/usr/local/bin/cachy-run` на `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): усталёўвае і ўключае карыстальніцкі юніт systemd `steam-auto-profiler-sync.path` і адпаведны oneshot-сэрвіс для ўсіх знойдзеных бібліятэк Steam.
- `--with-proton-updater`: усталёўвае і ўключае штодзённы карыстальніцкі таймер systemd `steam-auto-proton-update.timer` для абнаўлення Proton-CachyOS SLR (зборкі `gcc` або `--toolchain llvm`).
- `--with-steam-controller`: усталёўвае `/etc/udev/rules.d/61-steam-controller-2026.rules` для Steam Controller 2026 (`Triton`/`Proteus`) і Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) з узгодненымі правамі `ACTION!="remove"` `uaccess`/`uucp` для `usb`, `hidraw` і `ttyACM*`, правілам `ID_MM_DEVICE_IGNORE=1` (ігнараванне `ModemManager`) і адключаным выбарачным энергазберажэннем USB (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: усталёўвае `/usr/local/bin/steam-auto-clean-shaders` і хук pacman `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, які спрацоўвае пры `Upgrade` пакетаў `mesa`, `mesa-git`, `lib32-mesa` і `lib32-mesa-git` для аўтаматычнай ачысткі састарэлага кэша шэйдараў.
- `--with-completions`: усталёўвае аўтадапаўненні для `bash`, `zsh` і `fish` для ўсіх васьмі каманд у карыстальніцкія каталогі XDG (або ў `/usr/share/...` разам з `--system`).
- `--with-man`: усталёўвае старонкі кіраўніцтва `man(1)` для ўсіх васьмі каманд у `~/.local/share/man/man1/` (або ў `/usr/share/man/man1/` разам з `--system`).
- `--system`: усталёўвае апцыянальныя аўтадапаўненні і старонкі `man` у сістэмныя каталогі `/usr/share/...` замест карыстальніцкіх XDG.
- `--uninstall`: выдаляе ўсталяваныя бінарнікі, `rules.json`, ярлык працоўнага стала, апцыянальныя аўтадапаўненні/man-старонкі, сеткавы памочнік і правіла `sudoers`, udev-правілы Steam Controller, хук pacman для Mesa, абгортку сумяшчальнасці і карыстальніцкія юніты systemd.

Каб абнавіць ужо кланаваны рэпазіторый:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Праверце гатоўнасць сістэмы перад сінхранізацыяй гульняў:

```bash
steam-auto-run --doctor
```

---

## Поўны канвеер запуску

1. **Вызначэнне AppID:** правярае `SteamAppId`, `STEAM_COMPAT_APP_ID`, затым `GAMEID` (выдаляючы прэфікс `umu-` для Lutris/Heroic/UMU).
2. **Пошук у бібліятэках і ярлыках:** `steam-auto-detect` скануе каранёвыя каталогі Steam і дадатковыя бібліятэкі з `libraryfolders.vdf`, чытае `appmanifest_<APPID>.acf` або ў рэжыме «толькі чытанне» звяртаецца да бінарнага `userdata/*/config/shortcuts.vdf`, пасля чаго выконвае аднапраходны `find` глыбінёй да 10 узроўняў (выключаючы `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Пяціўзроўневы прыярытэт класіфікацыі:**
   - **1. `competitive-anticheat`:** вядомы спаборніцкі AppID або выяўленае асяроддзе антычыта (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE і інш.). Адключае OptiScaler, MLFG, vkBasalt і асінхронны DXVK; уключае рэжым нізкай затрымкі і сеткавы QoS для сесіі.
   - **2. `vr`:** знойдзены `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` або сцягі ярлыка `vr-run`/`-vr`. Экспартуе `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** модульны FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Уключае абнаўленне да FSR 4 на ўзроўні драйвера (`PROTON_FSR4_UPGRADE=1` або `PROTON_FSR4_RDNA3_UPGRADE=1` на AMD RDNA 3).
   - **4. `legacy-upscaler`:** састарэлыя DLL для DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) або FSR 2/3.0. Задае `AUTO_OPTISCALER=1` і запаўняе падказку `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** бяспечны профіль з натыўным Wine Wayland і VRR з нізкай затрымкай.
4. **Абмежаванне частаты кадраў пад VRR:** яўнае значэнне `VRR_CAP=<fps>` заўсёды мае найвышэйшы прыярытэт (`VRR_CAP=0` адключае абмежаванне). У іншых выпадках актыўная частата абнаўлення дысплея вызначаецца праз `kscreen-doctor` (актыўны рэжым `*` у KDE Plasma 6 або стары вывад `Hz`), `wlr-randr` ці `xrandr` і па змаўчанні прымяняецца 1:1 (`240 FPS` на 240 Гц). Уключыце `VRR_MINUS_MARGIN=1` для апцыянальнага запасу VRR `-6%` (`hz * 94 / 100`, напрыклад `225 FPS` на 240 Гц). У сесіях Gamescope ліміты DXVK/VKD3D не задаюцца, калі `VRR_CAP` не ўказаны яўна.
5. **Абарона ад канфліктных параметраў і матрыца стандартных налад (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` прымусова прымяняецца заўсёды, калі актыўныя `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` або `USE_OPTISCALER=1` (прадухіляе падвойнае павышэнне рэзкасці і кліпінг HDR10).
   - **MLFG + Low-Latency / ліміты VRR:** `MLFG=1` (`USE_MLFG=1`) экспартуе `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, скідае `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` і `DXVK_FRAME_PACE`, а на AMD RDNA 3 экспартуе `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`. Калі `USE_MLFG=0` і абмежаванне VRR актыўнае, экспартуецца `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Дэкларатыўны рэестр `share/rules.json` і трохслойны кэш:** агульныя PCI ID відэакарт, AppID з антычытам, спісы кіруемых і састарэлых зменных Proton (`retired_proton_vars`), назвы прэсетаў `vkBasalt` і аховы па AppID захоўваюцца ў `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) з бяспечнымі ўбудаванымі запаснымі значэннямі. `steam-auto-detect` падтрымлівае самаінвалідаваны трохслойны кэш (`hw.env`, `audio.env`, `app-<APPID>.env`); абысці яго можна праз `SAP_NO_CACHE=1`.
   - **Налады AMD RADV па змаўчанні (бяспечныя для ўсіх класаў, уключна з `competitive-anticheat`):** на RDNA 4 / Mesa 27 па змаўчанні задаецца `USE_TRANSFER_QUEUE=0` (на RDNA 3 па-за UE/Godot/абароненымі гульнямі — `1`; ручное ўключэнне `TRANSFER_QUEUE=1` задае `RADV_EXPERIMENTAL=transfer_queue` і `radv_enable_transfer_queue=true`). Актыўныя `USE_NATIVE_ANTILAG=1` (натыўны `VK_AMD_anti_lag` у Mesa 26.3+/27.0 пры `USE_MLFG=0` з `ENABLE_LAYER_MESA_ANTI_LAG=0`) і `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode` без дублікатаў). Эксперыментальныя вылічальныя сцягі RDNA 4 (`hic,bfloat16,msrtss`) уключаюцца толькі яўна праз `RADV_EXP_COMPUTE=1`.
   - **Рэжым Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** уключаны па змаўчанні для Proton-гульняў без антычыту (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, па-за абароненымі AppID). Экспартуе `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` і `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` у звычайных гульнях і `200` у спаборніцкіх; `DXVK_LOW_LATENCY_OFFSET` і `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` аб'ядноўваюцца з `DXVK_CONFIG` без перазапісу), `PROTON_FSR4_UPGRADE=1` на RDNA 4 (`+ PROTON_FSR4_RDNA3_UPGRADE=1` на RDNA 3 у Proton-CachyOS), апцыянальны `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, які аўтаматычна здымае канфліктны `wmma_rdna3_workaround` па `#364`), аўтавызначэнне `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` для навушнікаў, `PROTON_NATIVE_AGS=1` на AMD, `PROTON_USE_WOW64=1` (`wow64`) і `WAYLANDDRV_RAWINPUT=1` (толькі пры `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` і адключаным Steam Controller). Жорстка заблакіраваны (`=0`) у `competitive-anticheat`, `AppID 594650` і натыўных гульнях Linux. Для старых GPU з Vulkan <1.3 без антычыту аўтаматычна выбіраецца `PROTON_DXVK_SAREK=1` (`dxvksarek`). Для `2073850` (THE FINALS) ёсць ахова XWayland з улікам версій Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Слой Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** адключаны па змаўчанні (`LOW_LATENCY_LAYER=0`) на RDNA 4 (`Korthos-Software/low_latency_layer#39`) і заўсёды, калі актыўны `PROTON_VKD3D_LOWLATENCY=1`; на старых GPU AMD без антычыту з `sl.reflex.dll`, `sl.interposer.dll` або `nvngx_dlss*.dll` уключаецца аўтаматычна, калі гэта бяспечна. Жорстка заблакіраваны (`=0`) пры `MLFG=1`, у `competitive-anticheat` і ў натыўных гульнях Linux.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1` на AMD RDNA 3/4 для `legacy-upscaler`):** аўтаматычна актывуе `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) у Proton-гульнях без антычыту з DLSS/XeSS/FSR 2 без натыўнага FSR 3.1+ і ўзаемна выключае `USE_AFMF=1` (`DISABLE_AFMF=1`). Жорстка адключаны ў `competitive-anticheat`, `594650`, `2483190`, `548430` і натыўным Linux; адключаецца праз `OPTISCALER=0`, `USE_OPTISCALER=0` або `CONSERVATIVE=1`.
   - **Аховы Unreal Engine 4/5 і стабільнасці compute-ring на RDNA 4 (`AUTO_ENGINE_UE=1`):** вызначае структуру UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak`/`*.ucas`/`*.utoc`), па змаўчанні задае `USE_TRANSFER_QUEUE=0` і `USE_BLEEDING_EDGE=0` на AMD RADV (захоўваючы `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` і бяспечныя сцягі `VKD3D_CONFIG`) і прымяняе асобныя аховы ад завісанняў compute-ring для Forza Horizon 6 (`2483190`) і Deep Rock Galactic (`548430`).
   - **Прыярытэт мінімальнай затрымкі і апцыянальная генерацыя кадраў (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` па змаўчанні):** і `MLFG`, і `afmf-linux` (`VK_LAYER_AFMF`, кіруецца праз `AFMF_ENABLE=1`) па змаўчанні выключаны, каб захоўваць актыўнымі `PROTON_DXVK_LOWLATENCY=1` і `PROTON_VKD3D_LOWLATENCY=1`. Пры яўным уключэнні (`AFMF=1` / `USE_AFMF=1`) у гульнях без антычыту і не ў VR экспартуюцца `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (і `AFMF_GAMESCOPE=1` у Gamescope), адключаецца `PROTON_VKD3D_LOWLATENCY`, ліміты `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` дзеляцца напалам (`floor(VRR_CAP / 2)`, напр. базавыя `120 FPS` на 240 Гц VRR), застаецца актыўным натыўны RADV Anti-Lag, узаемна выключаецца `MLFG=1`. Для `competitive-anticheat`, `594650`, `vr` і `vr-run` жорстка задаецца `DISABLE_AFMF=1`.
   - **Яўнае адключэнне `=0`, `CONSERVATIVE=1` і ўспадкаванне профіляў:** любы кароткі сцяг (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) або ключ `.env` (`USE_*=0`) карэктна перавызначае стандартныя значэнні; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) разам адключае ўсе эксперыментальныя параметры; старыя `.env`-файлы аўтаматычна ўспадкуюць актуальныя налады.
   - **Натыўная маршрутызацыя Wayland, аверлея і PipeWire:** `steam-auto-run` і `steam-auto-detect` загружаюць бяспечныя зменныя сесіі (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) з `$XDG_CONFIG_HOME/environment.d/*.conf` з прыярытэтам `Зменныя выкліку > .env гульні > environment.d > Разумныя стандартныя`. У афіцыйным лаўнчары Steam захоўваюцца `winewayland.drv`, PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) і дынамічны `PROTON_DISCORD_BRIDGE=1` (перавызначаецца праз `SAP_DISCORD_IPC=0|1`). Успадкаваны `MESA_SHADER_CACHE_MAX_SIZE` захоўваецца (па змаўчанні `16G`, толькі калі не зададзены), а `LD_PRELOAD` застаецца чыстым (`KEEP_OVERLAY=1` захоўвае аверлей Steam на натыўным Wayland; `NO_OVERLAY=1` адключае яго).
   - **Ціхі запуск і ізаляцыя SDL пад XWayland:** `NO_GUI=1` дзейнічае па змаўчанні, таму гульні без захаванага `.env` запускаюцца адразу без вокнаў `kdialog`/`zenity` (пры неабходнасці ўкажыце `FORCE_GUI=1` або `steam-auto-run --configure <APPID>`). Пры `USE_XWAYLAND=1` яўна экспартуюцца `SDL_VIDEODRIVER=x11` і `SDL_VIDEO_DRIVER=x11`, каб успадкаваны `SDL_VIDEO_DRIVER=wayland` не перашкаджаў XWayland-гульням накшталт `594650`.
   - **Абарона Hunt: Showdown 1896 (`AppID 594650`):** прымусова ўключае `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` і `USE_NET_OPT=1` без канфлікту з `USE_STEAM_CONTROLLER`. Дазваляе апцыянальны `SHARPEN=1` (прэсет `sharp-taa.conf` / `dls:cas`), але з агаворкай наконт сумяшчальнасці Crytek/EAC. `steam-auto-run --doctor` і `steam-auto-ui` правяраюць `CompatToolMapping` у `config/config.vdf` і папярэджваюць пры выбары `proton-cachyos*` (рэкамендаваны афіцыйныя `Proton 11.0-2` або `Proton Hotfix`).
   - **Steam Controller 2026 і Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (па змаўчанні): вызначае прылады Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) праз `/sys/bus/usb/devices/*` і `/sys/class/hidraw/*` (уключна з BLE) і выбірае `wayland-hdr` у Wayland або `xwayland` у X11.
     - `wayland-hdr`: захоўвае натыўны `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) без лішняга `LD_PRELOAD`, прыгнятае `WAYLANDDRV_RAWINPUT`, экспартуе `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`), запускае фонавы назіральнік для `steam steam://forceinputappid/<APPID>` (~3 с і паўтор ~8 с) і перападключэнняў праз `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (затрымка >= 2 с), а пры выхадзе ў апрацоўшчыку `EXIT`/`INT`/`TERM` вяртае раскладку працоўнага стала (`steam://forceinputappid/413080`, затым `0`).
     - `xwayland`: рэзервовы рэжым з `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (без `sdlinput`).
     - `off` (`0`): адключае ўсе перавызначэнні кантролера. Старое `USE_STEAM_CONTROLLER=1` адпавядае `wayland-hdr` у Wayland або `xwayland` у X11.
   - **Сучасны DX12 і Safe DX12:** экспартуе `PROTON_NATIVE_AGS=1` на AMD і `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` пры `USE_SAFEDX12=0` (пры `SAFEDX12=1` пакідае `VKD3D_CONFIG=dxr12` і прапускае `vkd3dbindlesstb`).
6. **Супастаўленне compat-токенаў і ачыстка састарэлых зменных:** кіраваныя функцыі дадаюцца без перазапісу існуючых карыстальніцкіх значэнняў адразу ў `PROTON_ADD_CONFIG` і `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Састарэлыя зменныя Proton/Wine, пералічаныя ў `share/rules.json` (секцыя `retired_proton_vars`), выдаляюцца пры запуску і прыбіраюцца камандай `steam-auto-sync --sanitize`.
7. **Аўтапераключэнне HDR у KDE Plasma 6 (`AUTO_HDR_SWITCH=1` па змаўчанні ў Wayland):** аўтаматычна працуе па-за XWayland і Gamescope пры наяўнасці `kscreen-doctor` і `DXVK_HDR=1` (або `USE_HDR=1`). Правярае асноўны экран праз `kscreen-doctor -o`: калі HDR ужо ўключаны — нічога не мяняе; калі выключаны — уключае перад запускам і вяртае SDR у апрацоўшчыку `EXIT`/`INT`/`TERM`. Адключаецца праз `AUTO_HDR_SWITCH=0` або `DXVK_NO_HDR=1`.
8. **Схаваны бенчмаркінг часу кадра (`BENCH=1`):** запускае MangoHud у схаваным CSV-рэжыме (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), пасля выхаду разбірае frametime, дадае `Avg FPS`, `1% Low FPS` і `P99 (ms)` у `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` і выдаляе часовыя CSV-файлы.
9. **Ціхае трохэтапнае самааднаўленне пасля збояў:** аўтаматычна перахоплівае як хуткія/адкладзеныя вылеты (ненулявы код выхаду хутчэй за `60s`, наладжваецца праз `SAP_CRASH_THRESHOLD_SEC`), так і завісанні GPU / ring-timeout `amdgpu` у `journalctl`, дампы збояў Wine/Proton у `coredumpctl` і сігнатуры `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (нават калі абгортка Steam `reaper`/`proton` вярнула `exit_code=0`). Эскалацыя вядзецца асобна для кожнага AppID (бачная ў `--inspect` і `steam-auto-sync --report`):
   - **Збой 1 -> Этап 1 (`SAFE_LAYERS`):** калі падчас збою быў актыўны любы эксперыментальны слой (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), захоўвае іх у `0`, ачышчае кэшы шэйдараў гульні (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) і запісвае `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` у `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Калі ўсе шэсць сцягоў ужо былі `0`, адразу пераходзіць да этапа 2 з ачысткай кэшаў.
   - **Збой 2 -> Этап 2 (`CONSERVATIVE_XWAYLAND`):** уключае `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Збой 3+ -> Этап 3 (`SAFE_BASELINE`):** захоўвае `USE_SAFE_BASELINE=1` і зводзіць апцыянальныя перавызначэнні Proton/DXVK/VKD3D да мінімальнага чыстага стандарту Proton (`RECOVERY_STAGE=3`).
   - Лічыльнік збояў аўтаматычна скідаецца пасля чыстай сесіі (`>= 120s`, `exit_code=0`, без сігналаў збою), **захоўваючы** працоўны `.env`-профіль аднаўлення. Файлы стану аўтаматычна састарваюцца і архівуюцца ў `recovery-archive/` пасля абнаўлення Proton/Mesa або праз >30 дзён. `steam-auto-run --reset <APPID>` (або **Reset Profile** у `steam-auto-ui`) ачышчае і профіль `.env`, і стан аднаўлення. Пры кожным збоі апрацоўшчык `EXIT` безумоўна вяртае раскладку працоўнага стала для Steam Controller 2026 (`steam://forceinputappid/413080` і `0`).
10. **Планіроўшчык і жыццёвы цыкл сеткі:** запускае па ланцужку `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (толькі калі `ananicy-cpp.service` неактыўны) -> прамы запуск, з апцыянальным `PRIME=1` (`prime-run`). Пры `USE_NET_OPT=1` утыліта `steam-net-boost` выконвае `on`/`off` з падлікам спасылак і `flock`, захоўваючы статычны каранёвы CAKE і іерархіі HTB + ліставы CAKE.

---

## Адзіны цэнтр кіравання (`steam-auto-ui`)

Запускайце `steam-auto-ui` з меню праграм працоўнага стала, праз `steam-auto-run --ui` або напрамую:

```bash
steam-auto-ui                 # Аўтавызначэнне Qt6 GUI (PyQt6/PySide6) або curses TUI
steam-auto-ui --gui           # Прымусова адкрыць натыўнае акно Qt6 GUI
steam-auto-ui --tui           # Прымусова запусціць curses TUI са stdlib (працуе праз SSH)
steam-auto-ui --lang be       # Запуск з яўным выбарам мовы інтэрфейсу (27 моў)
steam-auto-ui --check         # Аўтаномная самаправерка (выводзіць JSON-дыягностыку)
```

`steam-auto-ui` аўтаматычна вызначае сістэмную лакаль з `LC_ALL` / `LC_MESSAGES` / `LANG` і прадастаўляе выпадаючы спіс выбару мовы ў Qt6 GUI (і гарачую клавішу `L` у `curses` TUI) для імгненнага пераключэння паміж усімі 27 мовамі без перазапуску.

### Пяць сінхранізаваных раздзелаў

1. **Гульні і профілі (Games & Profiles):** фільтраваная табліца гульняў Steam і запісаў Non-Steam `shortcuts.vdf` толькі для чытання (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), бэйдж SDK апскейлера (`AUTO_UPSCALER_INFO`), папярэдняе запаўненне стандартных значэнняў і жывая праверка ўзаемных выключэнняў для ўсіх 18 элементаў кіравання профілем (уключна з `AFMF Frame Generation (afmf-linux)` з аўтаблакіроўкай на `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` і 4-рэжымным пераключальнікам `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 хуткіх прэсетаў (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), жывая панэль **Resolved Effective Env** (выконвае `steam-auto-run --dry-run` без запісу на дыск і паказвае заўвагі `Guard:`), `Dry-Run Preview`, пераход да `Benchmarks` і `Reset Profile`.
2. **Сістэма і тэлеметрыя (System & Telemetry):** неблакіруючы вывад у рэальным часе вынікаў `steam-auto-run --doctor`, стану `scxctl get` / `sched_ext`, версій усталяванага стэка (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), выкарыстання кэша шэйдараў (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), папярэджанняў пра даўнгрэйд git/AUR з `/var/log/pacman.log`, VRAM/загрузкі/тэмпературы GPU, прапускной здольнасці і `av_delay` з `tc -s qdisc` для LAN (`10:`) супраць WAN (`20:`/root), а таксама `vr-mode status`.
3. **Сінхранізацыя бібліятэкі (Library Sync):** жывы банер стану запушчанага Steam і запуск у адзін клік `--report`, `--sanitize --dry-run`, `--sanitize` (блакіруецца, пакуль Steam працуе) і `--migrate-cachy-run`.
4. **Логі і аднаўленне (Logs & Recovery):** прагляд `last-launch.log` і `last-<APPID>.log`, аналіз папярэджанняў `crash_hint` і прымяненне бяспечнага рэжыму Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) у адзін клік.
5. **Бенчмаркі (Benchmarks):** фільтраваная параўнальная табліца замераў часу кадра `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Аркестрацыя VR (`vr-run`)

У Steam адкрыйце **Уласцівасці > Агульныя > Параметры запуску** для VR-гульняў і задайце:

```text
vr-run %command%
```

- Ачышчае ўспадкаваныя flatscreen-перавызначэнні (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) і яўна экспартуе `DISABLE_AFMF=1`.
- Аўтаматычна выбірае дыскрэтную відэакарту з найбольшым аб'ёмам VRAM праз `MESA_VK_DEVICE_SELECT` і задае `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` на GPU AMD.
- Дынамічна вызначае шляхі OpenXR/OpenVR для WiVRn і xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) і наладжвае `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` і `LD_LIBRARY_PATH`, не перазапісваючы яўныя перавызначэнні карыстальніка.
- Вядзе падлік спасылак для `vr-mode on` / `vr-mode off` у `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (з `flock`), калі ўсталяваны `vr-mode` (`VR_AUTO_MODE=0` адключае гэта).
- Працуе праз той жа ланцужок планіроўшчыкаў з улікам `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> прамы `exec`).
- Праглядзець выніковыя зменныя можна ў любы момант камандай `vr-run --dry-run`.

`steam-auto-run` аўтаматычна абыходзіць SteamVR (`250820`) і запускі з `-vr`/`--vr`, а `steam-auto-sync` аўтаматычна прызначае і захоўвае `vr-run %command%` для VR-гульняў.

---

## Сінхранізацыя бібліятэкі (`steam-auto-sync`) і абнаўленне Proton-CachyOS

Цалкам закрыйце Steam перад запісам у `localconfig.vdf`:

```bash
steam-auto-sync --report              # Аўдыт бібліятэкі і shortcuts.vdf у рэжыме «толькі чытанне»
steam-auto-sync --print-library-paths # Паказаць усе знойдзеныя бібліятэкі Steam
steam-auto-sync --dry-run             # Папярэдні прагляд змен
steam-auto-sync                       # Дадаць steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Папярэдні прагляд ачысткі старых сцягоў
steam-auto-sync --sanitize            # Ачысціць лішнія/састарэлыя сцягі (аліяс: --clean)
steam-auto-sync --migrate-cachy-run   # Міграваць старыя профілі cachy-run
steam-auto-sync --remove              # Выдаліць абгортку steam-auto-run
```

- Рэзервовыя копіі `localconfig.vdf.bak.*` з пазнакай часу ачышчаюцца аўтаматычна параметрам `--keep-backups N` (па змаўчанні `10`; `0` захоўвае ўсе).
- Каб выключыць пэўныя AppID, пералічыце іх (па адным у радку, дазволены каментарыі `#`) у `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Назіральнік systemd для аўтасінхранізацыі (`./install.sh --with-auto-sync` або `steam-auto-sync --install-systemd`) запускае `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`, калі змяняюцца маніфесты Steam.
- Утыліта абнаўлення Proton-CachyOS SLR (`steam-auto-proton-update`) падтрымлівае выбар кампілятара (`--toolchain gcc|llvm`), захаванне выбару (`--set-toolchain` у `proton-updater.conf`) і праверку кантракту сумяшчальнасці (`--audit-contract`).

---

## Даведнік CLI і профіляў

### Каманды

| Прызначэнне | Каманда |
| --- | --- |
| Аўдыт гатоўнасці сістэмы | `steam-auto-run --doctor` (аліяс `--check-system`) |
| Ачыстка састарэлага кэша/стану | `steam-auto-run --doctor --clean-stale` |
| Экспарт дыягнастычнага пакета | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Паўторнае прымяненне раскладкі Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Запуск цэнтра кіравання (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` або `steam-auto-run --ui` |
| Інспекцыя гульні (чытэльны фармат) | `steam-auto-run --inspect APPID` |
| Інспекцыя гульні (JSON) | `steam-auto-detect --inspect --json APPID` |
| Інтэрактыўная перанастройка профілю | `steam-auto-run --configure APPID` |
| Папярэдні прагляд асяроддзя запуску | `steam-auto-run --dry-run [--json] APPID` |
| Скід захаванага профілю і аднаўлення | `steam-auto-run --reset APPID` |
| Спіс захаваных профіляў | `steam-auto-run --list-profiles` |
| Паказаць апошні лог запуску | `steam-auto-run --last-log [APPID]` |
| Папярэдні прагляд VR-асяроддзя | `vr-run --dry-run` |
| Ачыстка кэша шэйдараў Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Абнаўленне Proton-CachyOS SLR | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Праверка сеткавага памочніка (толькі чытанне) | `steam-net-boost status [IFACE]` |

### Ключы `.env`-профіляў і перавызначэнні зменных асяроддзя

Файлы профіляў захоўваюцца ў `~/.config/steam-auto-profiler/profiles/<APPID>.env` і прымаюць дазволены фармат `KEY=VALUE` (падстаноўкі каманд абалонкі і невядомыя ключы бяспечна ігнаруюцца):

| Ключ `.env` | Зменная асяроддзя | Дзеянне |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Прымусова выкарыстоўваць XWayland замест натыўнага Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Адключыць абнаўленне да FSR 4 на ўзроўні драйвера (па змаўчанні `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Апцыянальная генерацыя кадраў (па змаўчанні `0` для мінімальнай затрымкі); адключае `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF і ліміты VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Апцыянальная генерацыя кадраў `VK_LAYER_AFMF` (па змаўчанні `0`); адключае `PROTON_VKD3D_LOWLATENCY`, дзеліць ліміт VRR напалам, выключае `MLFG=1`; заблакіраваная ў антычыце / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Мост OptiScaler (аўтаматычна `1` на AMD RDNA 3/4 `legacy-upscaler`; заблакіраваны для `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Уключыць рэзкасць `vkBasalt` (`sharp-taa.conf` і інш.; адключаецца пры FSR 4/OptiScaler; на `594650` апцыянальна з агаворкай Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Выбар прэсета `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Прапусціць эксперыментальныя сцягі `VKD3D_CONFIG` і токен `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Актываваць сеткавы QoS на час сесіі праз `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Аддаць перавагу натыўнаму SDL / эмуляцыі Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Захаваць `LD_PRELOAD` для аверлея Steam |
| `USE_CEF_FIX=1` | `CEF=1` | Дадаць `--in-process-gpu` для лаўнчараў на базе CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Адключыць NTSync для старых гульняў |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Адключыць дэкарацыі аконнага менеджара |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Карыстальніцкі ліміт кадраў DXVK/VKD3D (`0` адключае абмежаванне) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Прымяніць запас `-6%` ад частаты абнаўлення манітора (напр., `225 FPS` на 240 Гц) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Дазволіць перахоп гарачых клавіш у Wine Wayland (па змаўчанні `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` адключае) | Аўтаматычна ўключаць HDR у KDE Plasma 6 пры запуску і вяртаць SDR пры выхадзе (па змаўчанні `1` у Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Чарга SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (па змаўчанні `0` на RDNA 4 / Mesa 27; `1` на RDNA 3 па-за UE/Godot/абароненымі гульнямі) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Прасторавы 3D-гук толькі для навушнікаў (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) па метаданых PipeWire `device.form-factor`/`device.icon-name` і трасіроўцы віртуальных PEQ-ланцужкоў; `0` на калонках і ў гульнях з убудаваным бінаўральным гукам (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Апцыянальны OpenAL Soft HRTF праз кэшаваны `ALSOFT_CONF` без перазапісу (па змаўчанні `0`; захоўвае `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Зрух планавання DX12 у мкс (па змаўчанні `150` агульны, `200` спаборніцкі) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Апцыянальны знакавы зрух у мкс, які аб'ядноўваецца з `DXVK_CONFIG` без перазапісу |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Апцыянальнае перакрыццё CPU-кадраў, якое аб'ядноўваецца з `DXVK_CONFIG` |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Яўны выбар мадэлі FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); здымае канфліктны `wmma_rdna3_workaround` на RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Натыўны RADV `VK_AMD_anti_lag` у Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; па змаўчанні `1` на AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Слой Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (па змаўчанні `0` на RDNA 4 / `#39` і пры `PROTON_VKD3D_LOWLATENCY=1`; блакіруецца ў антычыце/MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Апаратнае дэкадаванне відэа Vulkan у Mesa 27.0 праз `RADV_EXPERIMENTAL=video_decode` (па змаўчанні `1` на AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Стэк Ultra Bleeding-Edge (VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; па змаўчанні `1` для гульняў без антычыту) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Ручное ўключэнне эксперыментальных сцягоў RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (па змаўчанні `0`) |
| — | `SAP_NO_CACHE=1` | Абысці трохслойны кэш (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Агульны адкат, які адключае ўсе эксперыментальныя стандартныя параметры |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Маршрутызацыя Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr`, `xwayland` або `off` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Запусціць схаваны CSV-бенчмарк MangoHud і захаваць вынік у JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Ціхі запуск па змаўчанні (`NO_GUI=1`); `FORCE_GUI=1` або `NO_GUI=0` адкрывае чэк-ліст `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Экспартаваць зменныя індыкатараў HUD для FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Дадаць `-vulkan` / абгарнуць запуск праз `prime-run` |
| — | `GAMEID=umu-<appid>` | Вызначыць AppID для UMU / Lutris / Heroic |

### Прасторавы 3D-гук толькі для навушнікаў і віртуальныя вузлы PipeWire

- **Палітыка:** `steam-auto-profiler` уключае Steam Audio у Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токен `spatialsound`) **толькі** на выхадах для навушнікаў/гарнітур. Калонкі заўсёды застаюцца са значэннем `0`.
- **Тэгаванне віртуальных PEQ / filter-chain вузлоў:** `winepipewire.drv` чытае `device.form-factor` непасрэдна з вузла PipeWire. Дадайце стандартныя метаданыя ў `capture.props` вашага віртуальнага вузла навушнікаў і выканайце `systemctl --user restart pipewire pipewire-pulse wireplumber`:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Калі метаданыя адсутнічаюць, `steam-auto-detect` аўтаматычна адсочвае бацькоўскую прыладу ўздоўж `filter-chain` (`target.object`, `node.link-group`, сувязі `pw-dump` і `pw-link -l`), а `steam-auto-run --doctor` паказвае падказку `[INFO]`.
- **Без падвойнага HRTF:** не накладвайце знешнія прасторавыя фільтры PipeWire SOFA паверх Steam Audio / Windows Sonic і пакідайце `USE_SPATIAL_SOUND=0` для гульняў з убудаваным бінаўральным гукам (напрыклад, `594650` CrySpatial). Параметрычны эквалайзер (PEQ) не канфліктуе з HRTF і застаецца актыўным.

---

## Lutris, Heroic, Faugus і UMU

- **Lutris:** уключыце пашыраныя налады, выберіце `proton-cachyos-slr` (або вашу зборку Proton), адключыце Lutris runtime, уключыце прыярытэт сістэмных бібліятэк і задайце `steam-auto-run` у якасці прэфікса каманды.
- **Heroic / Faugus:** выберіце `proton-cachyos-slr` і дадайце `steam-auto-run` як абгортку / прэфікс каманды.
- **UMU / Protonfixes:** пры неабходнасці экспартуйце `PROTON_VERB=waitforexitandrun` і `GAMEID=umu-<appid>`.

---

## Вырашэнне праблем

- **Хуткі вылет на Wayland або DX12:** адкрыйце **Logs & Recovery** у `steam-auto-ui` (або выканайце `steam-auto-run --last-log APPID`) і прымяніце Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), альбо запусціце `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Гульні з антычытам не запускаюцца:** выкарыстоўвайце `proton-cachyos-slr` (Steam Linux Runtime) і выканайце `steam-auto-run --doctor`, каб праверыць EAC v2, `/dev/ntsync` і `vm.max_map_count`.
- **Steam скідае параметры запуску:** цалкам закрыйце Steam перад выкананнем `steam-auto-sync` або `steam-auto-sync --sanitize`.
- **Паводзіны аверлея Steam на Wayland:** па змаўчанні `steam-auto-run` захоўвае `LD_PRELOAD` чыстым на натыўным Wayland; задайце `KEEP_OVERLAY=1` для асобнай гульні, калі патрэбны аверлей Valve (`XWAYLAND=1` толькі як ручны адкат). Карэктны `SIGTERM` (`exit_code=143`) ад шматэтапных лаўнчараў (напрыклад, Battle.net для Overwatch 2) не выклікае ілжывага спрацоўвання аварыйнага рэжыму.
- **Няправільнае або адсутнае абмежаванне VRR:** задайце `VRR_CAP=<fps>` яўна, `VRR_CAP=0` для адключэння або `VRR_MINUS_MARGIN=1` для запасу `-6%`. У Gamescope ліміты DXVK/VKD3D экспартуюцца толькі пры яўна зададзеным `VRR_CAP`.
- **Праверка сеткавага QoS:** выканайце `steam-net-boost status` (без правоў root, толькі чытанне). Усталюйце сістэмны памочнік камандай `./install.sh --with-net-boost`, калі патрэбны аўтаматычны QoS для сесій.

---

Гл. таксама [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) і [i18n Index](../README.md) для ўсіх 27 лакалізаваных кіраўніцтваў.
