# Steam Auto-Profiler — Дастури корбар

> [English User Guide](../../USER_GUIDE.md) · [i18n Index](../README.md)

Ин дастур барои **Steam Auto-Profiler v2.7.0** насби пурра, идоракунии хомӯшонаи оғози бозиҳои flatscreen ва VR дар дохили оғозкунандаи расмии Steam, ҳамгироии аслии Wayland + PipeWire, Маркази идоракунии `steam-auto-ui`, ҳамоҳангсозии китобхона (`localconfig.vdf`), санҷиши самаранокӣ (benchmarking), масирбандии Steam Controller 2026 Wayland+HDR, пешфарзҳои таъхири пасттарин (Low-Latency-First бо `MLFG=1` / `AFMF=1`-и ихтиёрӣ), феҳристи эъломии `share/rules.json`, кэши худнавшавандаи 3-қабата (`SAP_NO_CACHE=1`), аудиои фазоии 3D танҳо барои гӯшмонакҳо, муҳофизатҳои устувории RDNA 4, пресетҳои танзимшудаи `dls:cas` `vkBasalt`, канали Proton-CachyOS `-llvm`, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, KDE Plasma 6 HDR-и худкор, худбарқарорсозии 3-марҳилаӣ, тозакунии худкори кэши шейдерҳои Mesa, `CONSERVATIVE=1` ва бартараф кардани мушкилотро фаро мегирад.

Steam Auto-Profiler як оғозкунанда ва маркази идоракунии сабуки Bash/Python барои Linux мебошад, ки Steam AppID (ё миёнбури ғайри-Steam)-ро месанҷад, профили мувофиқи вазъро бо маҳдудиятҳои қатъии драйвер/миқёссоз (upscaler)/античит татбиқ мекунад ва фармони мавҷудаи бозиро иҷро менамояд. Он ҳеҷ гоҳ муҳити Proton-и тарафи сеюмро ворид ё ҳамроҳ намекунад.

---

## Талабот

- Сессияи мизи кории Linux (KDE Plasma 6 / Wayland, GNOME, wlroots ё X11), Bash 5+, Python 3.10+, Steam ва абзорҳои асосии система.
- Интерфейси графикии ихтиёрии Маркази идоракунӣ (GUI): `PyQt6` ё `PySide6` (дар сурати набудан ба таври худкор ба режими `curses` TUI-и китобхонаи стандартӣ бидуни вобастагиҳои иловагӣ мегузарад).
- Тирезаҳои ихтиёрии рӯйхати санҷиш пеш аз оғоз: `kdialog` ё `zenity`.
- Санҷиши ихтиёрии хомӯшонаи вақти кадр (frametime): `mangohud`.
- Ёрдамчии ихтиёрии шабакаи сессия: `tc`, `ip` ва `ethtool` (`sudo` танҳо ҳангоми насби `--with-net-boost` лозим аст).

---

## Насб ва навсозиҳо

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` ҳамаи ҳашт файли иҷрошавандаро (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` ва `steam-auto-proton-update`) ба `~/.local/bin` нусхабардорӣ мекунад, феҳристи муштараки `share/rules.json`-ро ҳамчун `~/.local/share/steam-auto-profiler/rules.json` насб менамояд, миёнбури мизи кориро (`~/.local/share/applications/steam-auto-profiler.desktop`) илова мекунад, ҷузвдони `~/.config/steam-auto-profiler/profiles`-ро месозад ва ҳамаи шаш пресети тозашудаи `dls:cas` vkBasalt (`sharp-taa.conf` / `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `depthCapture = off`, `enableOnLaunch = True` ва пешфарзи `VKBASALT_TOGGLE_KEY=Pause`)-ро насб мекунад. Боварӣ ҳосил кунед, ки `~/.local/bin` дар `PATH` мавҷуд аст.

Парчамҳои ихтиёрии насбкунандаро якҷоя истифода бурдан мумкин аст:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` (бо нусхаҳои системавии скриптҳои дигар), `/usr/local/share/steam-auto-profiler/rules.json` ва қоидаи маҳдуди бепароли sudoers-ро барои `steam-net-boost` насб мекунад.
- `--compat-cachy-run`: `/usr/local/bin/cachy-run.bak`-и кӯҳнаро нест карда, shim-и равонакунандаи `/usr/local/bin/cachy-run` ба `steam-auto-run`-ро насб мекунад.
- `--with-auto-sync` (`--enable-auto-sync`): нозири корбарии systemd `steam-auto-profiler-sync.path` ва хидмати якдафъаинаи мувофиқро барои ҳамаи китобхонаҳои ёфтшудаи Steam насб ва фаъол мекунад.
- `--with-proton-updater`: навсозандаи ҳаррӯзаи корбарии systemd `steam-auto-proton-update.timer`-ро барои Proton-CachyOS SLR (`gcc` ё сохтҳои таҷрибавии `--toolchain llvm`) насб ва фаъол мекунад.
- `--with-steam-controller`: қоидаҳои `/etc/udev/rules.d/61-steam-controller-2026.rules`-ро барои Steam Controller 2026 (`Triton`/`Proteus`) ва Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) бо иҷозатҳои `ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` ва `power/control=on`, `power/autosuspend=-1` насб менамояд.
- `--with-mesa-hook`: `/usr/local/bin/steam-auto-clean-shaders` ва `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`-ро насб мекунад, ки ҳангоми `Upgrade`-и `mesa`, `mesa-git`, `lib32-mesa` ва `lib32-mesa-git` кэши кӯҳнаи шейдерҳоро худкор пок менамояд.
- `--with-completions`: автопуркуниҳои `bash`, `zsh` ва `fish`-ро барои ҳамаи ҳашт фармон дар ҷузвдонҳои корбарии XDG (ё `/usr/share/...` бо `--system`) насб мекунад.
- `--with-man`: саҳифаҳои `man(1)`-ро барои ҳамаи ҳашт фармон дар `~/.local/share/man/man1/` (ё `/usr/share/man/man1/` бо `--system`) насб мекунад.
- `--system`: автопуркуниҳо ва саҳифаҳои man-ро ба ҷузвдонҳои системавии `/usr/share/...` ба ҷои XDG-и корбар насб мекунад.
- `--uninstall`: файлҳои иҷрошаванда, `rules.json`, миёнбури мизи корӣ, автопуркуниҳо/man, ёрдамчии шабака/sudoers, қоидаҳои udev-и Steam Controller, hook-и Mesa pacman, shim-и мувофиқат ва воҳидҳои корбарии systemd-ро нест мекунад.

Барои навсозии нусхаи мавҷуда:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Пеш аз ҳамоҳангсозии бозиҳо омодагии системаро санҷед:

```bash
steam-auto-run --doctor
```

---

## Занҷираи пурраи оғозкунӣ

1. **Муайянкунии AppID:** Пайдарпай `SteamAppId`, `STEAM_COMPAT_APP_ID` ва сипас `GAMEID`-ро месанҷад (пешванди `umu-`-ро барои Lutris/Heroic/UMU тоза мекунад).
2. **Кашфи китобхона ва миёнбурҳо:** `steam-auto-detect` решаҳои Steam ва китобхонаҳои иловагиро дар `libraryfolders.vdf` меҷӯяд, `appmanifest_<APPID>.acf`-ро мехонад ё дар режими танҳо-хониш ба файли бинарии `userdata/*/config/shortcuts.vdf` муроҷиат мекунад; сипас як даври `find`-ро то умқи 10 сатҳ иҷро менамояд (бо сарфи назар кардани ҷузвдонҳои `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Афзалияти таснифи панҷсатҳа:**
   - **1. `competitive-anticheat`:** AppID-и маъруфи рақобатӣ ё модули античити ошкоршуда (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE ва ғ.). OptiScaler, MLFG, vkBasalt ва DXVK-и асинхрониро хомӯш мекунад; таъхири кам ва QoS-и шабакавии сессияро фаъол месозад.
   - **2. `vr`:** Ошкор шудани `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` ё парчамҳои миёнбури `vr-run`/`-vr`. `AUTO_IS_VR=1`-ро содир мекунад.
   - **3. `native-fsr4` / `native-fsr`:** FidelityFX SDK 3.1+ модулӣ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Навсозии сатҳи драйвери FSR 4-ро фаъол мекунад (`PROTON_FSR4_UPGRADE=1` ё `PROTON_FSR4_RDNA3_UPGRADE=1` дар AMD RDNA 3).
   - **4. `legacy-upscaler`:** Файлҳои кӯҳнаи DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) ё FSR 2/3.0 DLL. `AUTO_OPTISCALER=1`-ро қайд карда, маълумоти роҳнамои `AUTO_UPSCALER_INFO`-ро мегузорад.
   - **5. `standard`:** Профили бехатари аслии Wine Wayland + VRR бо таъхири кам.
4. **Маҳдудкунии басомади навсозии VRR:** Арзиши ошкоро гузошташудаи `VRR_CAP=<fps>` ҳамеша афзалият дорад (`VRR_CAP=0` маҳдудкуниро хомӯш мекунад). Дар акси ҳол басомади экрани фаъол тавассути `kscreen-doctor` (режими фаъоли `*` дар KDE Plasma 6 ё `Hz`-и анъанавӣ), `wlr-randr` ё `xrandr` санҷида шуда, ба таври пешфарз 1:1 татбиқ мегардад (`240 FPS` дар экрани 240 Гс). Барои захираи ихтиёрии бехатарии `-6%` VRR (`hz * 94 / 100`, мас. `225 FPS` дар 240 Гс) `VRR_MINUS_MARGIN=1`-ро фаъол созед. Дар сессияҳои Gamescope маҳдудиятҳои DXVK/VKD3D гузошта намешаванд, агар `VRR_CAP` ошкоро таъин нашуда бошад.
5. **Қоидаҳои истиснои мутақобила ва матритсаи Low-Latency-First (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** Ҳар гоҳ `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` ё `USE_OPTISCALER=1` фаъол бошад, `ENABLE_VKBASALT=0` ҳатман таъин мешавад (аз тезкунии дукарата ва буридашавии HDR10 пешгирӣ мекунад).
   - **MLFG / AFMF + Таъхири кам / Маҳдудиятҳои VRR:** Ба таври пешфарз тавлиди кадрҳо хомӯш аст (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`), то `PROTON_DXVK_LOWLATENCY=1` ва `PROTON_VKD3D_LOWLATENCY=1` фаъол монанд (`VKD3D_LOW_LATENCY_OFFSET=150` умумӣ / `200` рақобатӣ, инчунин якҷояшавии бехатари `DXVK_CONFIG` барои `DXVK_LOW_LATENCY_OFFSET` ва `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`). Ҳангоми интихоби `MLFG=1` (`USE_MLFG=1`) тағйирёбандаҳои `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` содир мешаванд, `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE` пок карда мешаванд ва дар AMD RDNA 3 `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` гузошта мешавад. Ҳангоми интихоби `AFMF=1` (`USE_AFMF=1`, дар бозиҳои бе античит ва ғайри-VR) `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (дар Gamescope `AFMF_GAMESCOPE=1`) содир шуда, `PROTON_VKD3D_LOWLATENCY` хомӯш мегардад, маҳдудият ба `floor(VRR_CAP / 2)` (мас. `120 FPS` дар 240 Гс) кам мешавад ва `MLFG=1` манъ мегардад. `DISABLE_AFMF=1` дар `competitive-anticheat`, `AppID 594650`, `vr` ва `vr-run` қатъӣ қулф аст. Вақте `USE_MLFG=0` аст ва маҳдудияти VRR фаъол мебошад, `DXVK_FRAME_PACE=low-latency-vrr` содир мешавад.
   - **Феҳристи муштараки `share/rules.json` ва кэши 3-қабата:** ID-ҳои PCI-и GPU, AppID-ҳои античит, тағйирёбандаҳои кӯҳна/идорашавандаи Proton, номҳои пресети vkBasalt ва муҳофизатҳои алоҳидаи AppID дар `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) нигоҳ дошта мешаванд. `steam-auto-detect` кэши худнавшавандаи 3-қабата (`hw.env`, `audio.env`, `app-<APPID>.env`)-ро нигоҳ медорад; онро бо `SAP_NO_CACHE=1` гузаштан мумкин аст.
   - **Пешфарзҳои AMD RADV / Mesa 27.0 ва RDNA 4:** Дар RDNA 4 / Mesa 27 `USE_TRANSFER_QUEUE=0` пешфарз аст (ихтиёрӣ `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`; дар RDNA 3 барои бозиҳои ғайри-UE/ғайри-Godot `1`), `USE_NATIVE_ANTILAG=1` (AMD, вақте `USE_MLFG=0`: `VK_AMD_anti_lag`-и аслӣ, `ENABLE_LAYER_MESA_ANTI_LAG=0`), `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`). Парчамҳои таҷрибавии ҳисоббарории RDNA 4 (`hic,bfloat16,msrtss`) танҳо бо `RADV_EXP_COMPUTE=1` фаъол мешаванд.
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Дар бозиҳои Proton бе античит ба таври пешфарз фаъол аст (ба ҷуз бозиҳои муҳофизатшуда ва Linux-и аслӣ): `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`, `PROTON_FSR4_UPGRADE=1` (дар RDNA 3 `PROTON_FSR4_RDNA3_UPGRADE=1` ва `PROTON_FSR4_MODEL`/`FSR4_MODEL`: `fp8`, `int8`, `int8_lite`, `int8_rdna2`, тибқи `#364` `wmma_rdna3_workaround`-ро хориҷ мекунад), `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) ва `WAYLANDDRV_RAWINPUT=1` (танҳо вақте `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` ва Steam Controller `off` аст). GPU-ҳои кӯҳнаи Vulkan <1.3 худкор `PROTON_DXVK_SAREK=1` (`dxvksarek`)-ро интихоб мекунанд. `2073850` (THE FINALS) барои Proton-CachyOS `11.0-20261203`/`20261204` муҳофизати XWayland дорад (`#369`).
   - **Қабати Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Дар RDNA 4 (`Korthos-Software/low_latency_layer#39`) ва ҳангоми фаъол будани `PROTON_VKD3D_LOWLATENCY=1` ба таври пешфарз хомӯш аст (`LOW_LATENCY_LAYER=0`). Дар `MLFG=1`, `competitive-anticheat` ва Linux-и аслӣ қатъӣ манъ мешавад.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** Дар бозиҳои AMD RDNA 3/4 `legacy-upscaler` худкор `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`)-ро фаъол карда, `USE_AFMF=1`-ро истисно мекунад. Дар `competitive-anticheat`, `594650`, `2483190`, `548430` ва Linux-и аслӣ манъ аст (`OPTISCALER=0` ё `CONSERVATIVE=1` хомӯш мекунад).
   - **Муҳофизатҳои Unreal Engine 4/5 ва RDNA 4 (`AUTO_ENGINE_UE=1`):** Дар бозиҳои UE4/UE5 `USE_TRANSFER_QUEUE=0` ва `USE_BLEEDING_EDGE=0`-ро нигоҳ медорад ва Forza Horizon 6 (`2483190`) ва Deep Rock Galactic (`548430`)-ро аз овезоншавии RDNA 4 compute-ring муҳофизат мекунад.
   - **Муҳофизати Hunt: Showdown 1896 (`AppID 594650`):** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1` ва `USE_SPATIAL_SOUND=0` (бинобар аудиои дарунсохти CrySpatial)-ро татбиқ мекунад. `SHARPEN=1`-ро ихтиёрӣ бо эҳтиёт ба сиёсати Crytek/EAC фаъол кардан мумкин аст (баъзе қоидаҳои античит қабатҳои берунии Vulkan-ро маҳдуд мекунанд). `--doctor` ва `steam-auto-ui` дар `config.vdf` `Proton 11.0-2` / `Proton Hotfix`-ро месанҷанд.
   - **Steam Controller 2026 ва Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** `auto` (пешфарз) дастгоҳҳои `28de:{1302,1303,1304,1305,1005,1007}`-ро тавассути USB/hidraw (аз ҷумла BLE) муайян карда, дар Wayland `wayland-hdr` (дар X11 `xwayland`)-ро интихоб мекунад. `wayland-hdr` Wayland + HDR10-ро нигоҳ медорад (`PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`), `steam steam://forceinputappid/<APPID>` (~3с + ~8с тасдиқ) ва мушоҳидачии `udevadm`-ро оғоз мекунад ва ҳангоми баромад `steam://forceinputappid/413080`, сипас `0`-ро барқарор месозад. `off` (`0`) масирбандиро хомӯш мекунад.
   - **DX12-и муосир + Safe DX12 ва `environment.d`:** Дар AMD `PROTON_NATIVE_AGS=1` ва `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (`USE_SAFEDX12=0`) ё `VKD3D_CONFIG=dxr12` (`SAFEDX12=1`)-ро содир мекунад. Калидҳои бехатарро аз `$XDG_CONFIG_HOME/environment.d/*.conf` мехонад (`Caller Env > Per-Game .env > environment.d > Smart Defaults`), `PROTON_DISCORD_BRIDGE=1`-ро динамикӣ фаъол мекунад (Discord/Vesktop/Equibop; `SAP_DISCORD_IPC=0|1`), ба таври пешфарз бе тиреза оғоз мешавад (`NO_GUI=1`; барои муколама `FORCE_GUI=1`) ва ҳангоми `USE_XWAYLAND=1` `SDL_VIDEODRIVER=x11` ва `SDL_VIDEO_DRIVER=x11`-ро содир менамояд.
6. **Харитасозии токенҳои мувофиқат ва поккунии тағйирёбандаҳои кӯҳна:** Имкониятҳои идорашаванда бидуни нест кардани арзишҳои корбар ба `PROTON_ADD_CONFIG` ва `STEAM_COMPAT_CONFIG` илова мешаванд: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Тағйирёбандаҳои кӯҳнашудаи Proton/Wine дар `share/rules.json` (`retired_proton_vars`) ҳангоми оғоз пок карда шуда, бо `steam-auto-sync --sanitize` нест мешаванд.
7. **KDE Plasma 6 HDR-и худкор (`AUTO_HDR_SWITCH=1` пешфарз дар Wayland):** Вақте `kscreen-doctor` мавҷуд аст ва `DXVK_HDR=1` (ё `USE_HDR=1`) таъин шудааст, дар оғозҳои ғайри-XWayland ва ғайри-Gamescope экрани асосиро бо `kscreen-doctor -o` месанҷад; агар HDR хомӯш бошад, пеш аз оғоз онро фаъол карда, ҳангоми баромад бо `EXIT`/`INT`/`TERM` trap режими SDR-ро барқарор мекунад. Хомӯш кардан: `AUTO_HDR_SWITCH=0` ё `DXVK_NO_HDR=1`.
8. **Санҷиши хомӯшонаи вақти кадр (`BENCH=1`):** MangoHud-ро дар режими пинҳонии CSV иҷро мекунад (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), ҳангоми баромад вақти кадрҳоро таҳлил мекунад, `Avg FPS`, `1% Low FPS` ва `P99 (ms)`-ро ба `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` илова мекунад ва файлҳои муваққатии CSV-ро нест месозад.
9. **Худбарқарорсозии хомӯшонаи 3-марҳилаӣ (Crash Recovery):** Шикастҳои зуд/таъхирдодашуда (`< 60s` баромади ғайрисифрӣ, `SAP_CRASH_THRESHOLD_SEC`), овезоншавии `amdgpu` дар ядро (`journalctl`), coredump-ҳои Wine/Proton (`coredumpctl`) ва нишонаҳои `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION`-ро (ҳатто бо `exit_code=0`) ошкор мекунад:
   - **Нокомӣ 1 -> Марҳилаи 1 (`SAFE_LAYERS`):** Агар қабатҳои таҷрибавӣ (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) фаъол буданд, онҳоро `=0` захира мекунад, кэши шейдерҳоро (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) пок карда, `RECOVERY_STAGE=1` менависад (`$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`).
   - **Нокомӣ 2 -> Марҳилаи 2 (`CONSERVATIVE_XWAYLAND`):** Ба `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` мегузарад (`RECOVERY_STAGE=2`).
   - **Нокомӣ 3+ -> Марҳилаи 3 (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1`-ро захира карда, танзимоти иловагии Proton/DXVK/VKD3D-ро то ҳадди ақали тоза кам мекунад (`RECOVERY_STAGE=3`).
   - Пас аз сессияи тоза (`>= 120s`, `exit_code=0`, бидуни нишонаи шикаст) ҳисобкунак сифр мешавад, вале профили коркунандаи `.env` ҳифз мегардад. Файлҳои барқарорсозӣ пас аз навсозии Proton/Mesa ё гузаштани >30 рӯз худкор ба `recovery-archive/` бойгонӣ мешаванд. Бозгардонии пурра: `steam-auto-run --reset <APPID>`.
10. **Давраи ҳаёти нақшасоз ва шабака:** Тавассути занҷираи `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (танҳо вақте ки `ananicy-cpp.service` фаъол нест) -> иҷрои мустақим кор мекунад, бо дастгирии ихтиёрии `PRIME=1` (`prime-run`). Агар `USE_NET_OPT=1` бошад, `steam-net-boost` бо `flock` иерархияҳои CAKE ва HTB-ро ҳифз менамояд.

---

## Маркази ягонаи идоракунӣ (`steam-auto-ui`)

`steam-auto-ui`-ро аз менюи барномаҳои мизи корӣ, тавассути `steam-auto-run --ui` ё мустақиман оғоз кунед:

```bash
steam-auto-ui                 # Ба таври худкор Qt6 GUI (PyQt6/PySide6) ё curses TUI-ро интихоб мекунад
steam-auto-ui --gui           # Маҷбуран кушодани тирезаи аслии Qt6 GUI
steam-auto-ui --tui           # Маҷбуран кушодани curses TUI-и китобхонаи стандартӣ (тавассути SSH кор мекунад)
steam-auto-ui --lang tg       # Оғоз бо забони муайяншудаи UI (27 забон дастгирӣ мешавад)
steam-auto-ui --check         # Иҷрои худсанҷиши беэкран (ташхиси JSON-ро чоп мекунад)
```

`steam-auto-ui` забони системаро аз `LC_ALL` / `LC_MESSAGES` / `LANG` муайян мекунад ва дар Qt6 GUI рӯйхати зиндаи интихоби забон (дар `curses` TUI тугмаи `L`)-ро барои гузариш байни 27 забон бидуни бозоғозӣ пешниҳод мекунад.

### Панҷ намоиши ҳамоҳангшуда

1. **Games & Profiles:** Ҷадвали филтршавандаи бозиҳои Steam ва сабтҳои танҳо-хониши ғайри-Steam `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), нишони Upscaler SDK (`AUTO_UPSCALER_INFO`), пуркунии оқилонаи пешфарзҳо ва санҷиши зиндаи истиснои мутақобила барои ҳамаи 18 элементи идоракунӣ (`AFMF`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `game-performance` ва интихобгари 4-режимаи Steam Controller 2026) + `VRR_CAP`, 5 пресети зуд (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), панели пешнамоиши зиндаи **Resolved Effective Env**, `Dry-Run Preview`, тугмаи `Benchmarks` ва `Reset Profile`.
2. **System & Telemetry:** Намоиши зиндаи ғайрибандкунандаи `steam-auto-run --doctor`, `scxctl get` / `sched_ext`, версияҳои бастаҳо (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), ҳаҷми кэши шейдерҳо, огоҳиҳои пастшавии версия аз `/var/log/pacman.log`, VRAM/сарборӣ/ҳарорати GPU, `tc -s qdisc` LAN (`10:`) / WAN (`20:`/root) ва `av_delay`, инчунин `vr-mode status`.
3. **Library Sync:** Баннери муҳофизатии вазъи фаъоли Steam ва фармонҳои яккликаи `--report`, `--sanitize --dry-run`, `--sanitize` (ҳангоми фаъол будани Steam рад мешавад) ва `--migrate-cachy-run`.
4. **Logs & Recovery:** Журналҳои `last-launch.log` ва `last-<APPID>.log`-ро бинед, огоҳиҳои `crash_hint`-ро тафтиш кунед ва бо як клик Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`)-ро татбиқ намоед.
5. **Benchmarks:** Ҷадвали филтршавандаи муқоисавии санҷишҳои `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Идоракунии VR (`vr-run`)

Барои бозиҳои VR дар Steam дар бахши **Хосиятҳо > Умумӣ > Имконоти оғоз** инро ворид кунед:

```text
vr-run %command%
```

- Танзимоти меросии flatscreen-ро пок мекунад (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) ва ошкоро `DISABLE_AFMF=1`-ро содир мекунад.
- GPU-и дискретии дорои баландтарин VRAM-ро тавассути `MESA_VK_DEVICE_SELECT` интихоб мекунад ва дар кортҳои AMD `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`-ро таъин менамояд.
- Масирҳои OpenXR/OpenVR-и WiVRn ва xrizer-ро динамикӣ месанҷад (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) ва бидуни тағйир додани арзишҳои корбар `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW`, `LD_LIBRARY_PATH`-ро танзим мекунад.
- Ҳангоми насб будани `vr-mode`, дар `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (бо `flock`) ҳисоби истинодҳои `vr-mode on` / `vr-mode off`-ро иҷро мекунад (`VR_AUTO_MODE=0` хомӯш мекунад).
- Тавассути ҳамон занҷираи нақшасози ба `ananicy-cpp` ҳассос кор мекунад ва пешнамоиши `vr-run --dry-run`-ро дастгирӣ менамояд.

`steam-auto-run` ба таври худкор SteamVR (`250820`) ва оғозҳои `-vr`/`--vr`-ро давр мезанад, ва `steam-auto-sync` барои бозиҳои VR `vr-run %command%`-ро нигоҳ медорад.

---

## Ҳамоҳангсозии китобхонаи Steam (`steam-auto-sync`)

Пеш аз навиштан ба `localconfig.vdf` Steam-ро пурра пӯшед:

```bash
steam-auto-sync --report              # Аудити танҳо-хониши китобхона + shortcuts.vdf
steam-auto-sync --print-library-paths # Намоиши ҳамаи китобхонаҳои ёфтшудаи Steam
steam-auto-sync --dry-run             # Пешнамоиши тағйирот
steam-auto-sync                       # Ворид кардани steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Пешнамоиши тозакунии парчамҳои кӯҳна
steam-auto-sync --sanitize            # Тоза кардани парчамҳои номураттаб/бесоҳиб ва кӯҳна (ҳаммаъно: --clean)
steam-auto-sync --migrate-cachy-run   # Кӯчонидани профилҳои кӯҳнаи cachy-run
steam-auto-sync --remove              # Бардоштани қабати steam-auto-run
```

- Нусхаҳои эҳтиётии бо тамғаи вақт `localconfig.vdf.bak.*` бо `--keep-backups N` ба таври худкор кам карда мешаванд (пешфарз `10`; `0` ҳамаро нигоҳ медорад).
- Барои истисно кардани AppID-ҳои муайян онҳоро дар `~/.config/steam-auto-profiler/ignore_appids.txt` номбар кунед.
- Нозири systemd auto-sync (`./install.sh --with-auto-sync` ё `steam-auto-sync --install-systemd`) ҳангоми тағйири манифестҳои Steam `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`-ро иҷро мекунад.

---

## Маълумотномаи CLI ва профилҳо

### Фармонҳо

| Мақсад | Фармон |
| --- | --- |
| Санҷиши омодагии система | `steam-auto-run --doctor` (ҳаммаъно `--check-system`) |
| Тозакунии ҳолатҳо/кэши кӯҳна | `steam-auto-run --doctor --clean-stale` |
| Содироти бастаи ташхисӣ | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Татбиқи дубораи тарҳи Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Оғози Маркази идоракунӣ (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` ё `steam-auto-run --ui` |
| Санҷиши бозӣ (хондашаванда) | `steam-auto-run --inspect APPID` |
| Санҷиши бозӣ (JSON) | `steam-auto-detect --inspect --json APPID` |
| Аз нав танзимкунии интерактивии профил | `steam-auto-run --configure APPID` |
| Пешнамоиши муҳити оғоз (матн / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Бозгардонии профили захирашуда | `steam-auto-run --reset APPID` |
| Рӯйхати профилҳои захирашуда | `steam-auto-run --list-profiles` |
| Намоиши журнали охирини оғоз | `steam-auto-run --last-log [APPID]` |
| Пешнамоиши муҳити оғози VR | `vr-run --dry-run` |
| Тозакунии кэши шейдерҳои Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Навсозии Proton-CachyOS SLR | `steam-auto-proton-update --toolchain gcc\|llvm` (`--set-toolchain`, `--audit-contract`) |
| Санҷиши ёрдамчии шабака (танҳо-хониш) | `steam-net-boost status [IFACE]` |

### Калидҳои профили `.env` ва ивазкунандаҳои муҳит

Файлҳои профил дар `~/.config/steam-auto-profiler/profiles/<APPID>.env` ҷойгиранд ва формати `KEY=VALUE`-ро аз рӯи рӯйхати иҷозатдодашуда қабул мекунанд (ивазкунии фармонҳои shell ва калидҳои номаълум бехатар сарфи назар карда мешаванд):

| Калиди `.env` | Ивазкунандаи муҳит | Таъсир |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Маҷбур кардани XWayland ба ҷои Wine Wayland-и аслӣ |
| `USE_FSR4=0` | `FSR4=0` | Хомӯш кардани навсозии сатҳи драйвери FSR 4 (пешфарз `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Тавлиди ихтиёрии кадрҳо (пешфарз `0` барои таъхири камтарин); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF ва маҳдудиятҳои VRR-ро хомӯш мекунад |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Ихтиёрии `VK_LAYER_AFMF` (пешфарз `0`); `PROTON_VKD3D_LOWLATENCY`-ро хомӯш мекунад, маҳдудияти VRR-ро ним мекунад, бо `MLFG=1` истиснои мутақобила дорад; дар античит / `594650` / VR манъ аст |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Пули OptiScaler (дар AMD RDNA 3/4 `legacy-upscaler` худкор `1`; барои `competitive-anticheat` манъ аст) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Тезкунии vkBasalt (ҳангоми фаъол будани FSR 4 ё OptiScaler хомӯш мешавад) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Интихоби пресети vkBasalt (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Сарфи назар кардани парчамҳои таҷрибавии `VKD3D_CONFIG` ва токени `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Фаъол кардани QoS-и шабакавии сессия тавассути `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Бартарӣ додан ба эмулятсияи аслии SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Нигоҳ доштани `LD_PRELOAD`-и Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Илова кардани `--in-process-gpu` барои оғозкунандаҳои CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Хомӯш кардани NTSync барои бозиҳои кӯҳна |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Хомӯш кардани чорчӯбаҳои мудири тиреза |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Маҳдудияти фардии кадрҳои DXVK/VKD3D (`0` маҳдудкуниро хомӯш мекунад) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Татбиқи захираи `-6%` ба басомади монитор (мас. `225 FPS` дар 240 Гс) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Иҷозат додани боздошти миёнбурҳо дар Wine Wayland (пешфарз `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` хомӯш) | Фаъолсозии худкори KDE Plasma 6 HDR ҳангоми оғоз ва барқарорсозии SDR ҳангоми баромад |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Навбати SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (дар RDNA 4 / Mesa 27 пешфарз `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Аудиои фазоии 3D танҳо барои гӯшмонакҳо (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токени `spatialsound`) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Ихтиёрии OpenAL Soft HRTF бо кэши `ALSOFT_CONF` бидуни тағйири файлҳои корбар (пешфарз `0`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Силҷиши ҳамоҳангсозии DX12 бо мкс (пешфарз `150` умумӣ / `200` рақобатӣ) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Силҷиши ихтиёрӣ бо мкс, ки бе вайрон кардани арзишҳои мавҷуда ба `DXVK_CONFIG` илова мешавад |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Ҳамбастагии ихтиёрии кадрҳои CPU дар `DXVK_CONFIG` |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Интихоби модели FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 RADV `VK_AMD_anti_lag`-и аслӣ (пешфарз `1` дар AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (дар RDNA 4 / `#39` пешфарз `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Рамзкушоии видеои Vulkan дар Mesa 27.0 (`RADV_EXPERIMENTAL=video_decode`, пешфарз `1` дар AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (дар бозиҳои бе античит пешфарз `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Таҷрибавии RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (пешфарз `0`) |
| — | `SAP_NO_CACHE=1` | Гузаштан аз кэши 3-қабата (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Калиди асосӣ барои хомӯш кардани ҳамаи пешфарзҳои таҷрибавӣ |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Масирбандии Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Иҷрои санҷиши хомӯшонаи MangoHud CSV ва захираи хулосаи JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Оғози хомӯшона пешфарз аст (`NO_GUI=1`); барои муколама `FORCE_GUI=1` |
| — | `FSR_HUD=1` | Содир кардани тағйирёбандаҳои нишондиҳандаи FSR/DLSS/MLFG HUD |
| — | `VULKAN=1` / `PRIME=1` | Илова кардани `-vulkan` / печонидан бо `prime-run` |
| — | `GAMEID=umu-<appid>` | Муайян кардани AppID-ҳои UMU / Lutris / Heroic |

### Аудиои фазоии 3D танҳо барои гӯшмонакҳо ва баромадҳои виртуалии PipeWire

- **Сиёсат:** Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, токени `spatialsound`) **танҳо** дар баромадҳои гӯшмонаки PipeWire фаъол мешавад. Дар баландгӯякҳо ва бозиҳои дорои аудиои бинауралии дарунсохт (мас. `594650` CrySpatial) `0` мемонад.
- **Нишонгузории PEQ / filter-chain виртуалӣ:** Метамаълумоти стандартиро ба `capture.props`-и баромади виртуалии гӯшмонак илова кунед (ва `pipewire`, `pipewire-pulse`, `wireplumber`-ро бозоғоз намоед):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Агар онҳо набошанд, `steam-auto-detect` ҳадафҳои поёнии filter-chain (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`)-ро пайгирӣ мекунад ва `--doctor` маслиҳати `[INFO]` нишон медиҳад.
- **Бидуни ҷамъшавии дукаратаи HRTF:** Протсессорҳои фазоии берунии PipeWire SOFA-ро болои Steam Audio / Windows Sonic нагузоред. Эквалайзери параметрикӣ (PEQ) бо HRTF мухолифат намекунад.

---

## Lutris, Heroic, Faugus ва UMU

- **Lutris:** Имконоти пешрафтаро фаъол кунед, `proton-cachyos-slr` (ё сохти Proton-и худро) интихоб кунед, Lutris runtime-ро хомӯш созед, ба китобхонаҳои системавӣ бартарӣ диҳед ва пешванди фармонро `steam-auto-run` гузоред.
- **Heroic / Faugus:** `proton-cachyos-slr`-ро интихоб кунед ва `steam-auto-run`-ро ҳамчун қабат/пешванди фармон илова намоед.
- **UMU / Protonfixes:** Ҳангоми зарурат `PROTON_VERB=waitforexitandrun` ва `GAMEID=umu-<appid>`-ро содир кунед.

---

## Бартараф кардани мушкилот

- **Шикасти зуд дар Wayland ё DX12:** Дар `steam-auto-ui` бахши **Logs & Recovery**-ро кушоед (ё `steam-auto-run --last-log APPID`-ро иҷро кунед) ва Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`)-ро татбиқ намоед, ё `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`-ро иҷро кунед.
- **Бозиҳои дорои античит оғоз намешаванд:** `proton-cachyos-slr` (Steam Linux Runtime)-ро истифода баред ва барои санҷиши EAC v2, `/dev/ntsync` ва `vm.max_map_count` фармони `steam-auto-run --doctor`-ро иҷро кунед.
- **Steam имконоти оғозро бармегардонад:** Пеш аз иҷрои `steam-auto-sync` ё `steam-auto-sync --sanitize` Steam-ро пурра пӯшед.
- **Steam Overlay дар Wayland:** Ба таври пешфарз `LD_PRELOAD` дар Wayland-и аслӣ тоза нигоҳ дошта мешавад; ҳангоми зарурат `KEEP_OVERLAY=1` гузоред. Баромадҳои `SIGTERM` (`exit_code=143`) аз оғозкунандаҳои бисёрмарҳилаӣ бандшавии бардурӯғи барқарорсозиро ба вуҷуд намеоранд.
- **Маҳдудияти нодуруст ё набудаи VRR:** `VRR_CAP=<fps>`-ро ошкоро таъин кунед, `VRR_CAP=0` барои хомӯш кардан, ё `VRR_MINUS_MARGIN=1` барои захираи `-6%`.
- **Санҷиши QoS-и шабака:** `steam-net-boost status`-ро иҷро кунед (танҳо-хониш). Барои QoS-и худкори сессия `./install.sh --with-net-boost`-ро истифода баред.
- **Ташхис ва тозакунӣ:** Ҳангоми гузориш додани хато бо `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` бастаи ташхисӣ созед ва ҳолатҳои кӯҳнаро бо `steam-auto-run --doctor --clean-stale` пок намоед.

---

Барои ҷузъиёти меъморӣ ба [ARCHITECTURE.md](../../ARCHITECTURE.md), барои ҳалли мушкилоти ташхисшуда ба [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), барои саволҳои маъмул ба [FAQ.md](../../FAQ.md), барои дастури асосии англисӣ ба [English User Guide](../../USER_GUIDE.md) ва барои ҳамаи 27 дастури тарҷумашуда ба [i18n Index](../README.md) нигаред.
