# Steam Auto-Profiler — Колдонуучунун колдонмосу

> [English User Guide](../../USER_GUIDE.md) · [i18n Index](../README.md)

Бул колдонмо **Steam Auto-Profiler v2.7.0** системасын толук орнотууну, расмий Steam ишке киргизгичинин ичиндеги үнсүз flatscreen жана VR оюндарын иштетүү оркестрациясын, нативдүү Wayland + PipeWire сессия интеграциясын, `steam-auto-ui` башкаруу борборун, китепкананы шайкештештирүүнү (`localconfig.vdf`), өндүрүмдүүлүктү өлчөөнү (бенчмаркинг), Steam Controller 2026 Wayland+HDR маршрутизациясын, төмөнкү кечигүү (Low-Latency-First) демейки жөндөөлөрүн (каалоо боюнча `MLFG=1` / `AFMF=1`), `share/rules.json` декларативдик реестрин, 3 катмарлуу өзүн-өзү жаңыртуучу кэшти (`SAP_NO_CACHE=1`), кулакчындар үчүн гана 3D мейкиндик аудиосун, RDNA 4 туруктуулук коргоолорун, жөндөлгөн `dls:cas` `vkBasalt` пресеттерин, Proton-CachyOS `-llvm` каналын, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale` куралдарын, Auto-OptiScaler, автоматтык KDE Plasma 6 HDR, 3 баскычтуу өзүн-өзү калыбына келтирүүнү, Mesa шейдер кэшин автоматтык тазалоону, `CONSERVATIVE=1` жана мүчүлүштүктөрдү оңдоону камтыйт.

Steam Auto-Profiler — Linux үчүн жеңил Bash/Python ишке киргизгич жана башкаруу борбору. Ал Steam AppID'син (же Steam'ге кирбеген жарлыкты) текшерип, драйвер, масштабдагыч (upscaler) жана античит боюнча катаал коргоо эрежелери менен контекстке ылайыктуу профилди колдонот да, оюндун бар болгон буйругун иштетет. Ал эч качан үчүнчү тараптын Proton чөйрөсүн камтыбайт жана киргизбейт.

---

## Талаптар

- Linux иш столунун сессиясы (KDE Plasma 6 / Wayland, GNOME, wlroots же X11), Bash 5+, Python 3.10+, Steam жана стандарттуу системалык куралдар.
- Кошумча нативдүү башкаруу борборунун GUI'си: `PyQt6` же `PySide6` (болбогондо автоматтык түрдө кошумча көз карандылыгы жок стандарттуу китепканадагы `curses` TUI режимине өтөт).
- Кошумча ишке киргизүү алдындагы текшерүү тизмеси терезелери: `kdialog` же `zenity`.
- Кошумча үнсүз кадр убактысын (frametime) өлчөө: `mangohud`.
- Кошумча сессиялык тармак жардамчысы: `tc`, `ip` жана `ethtool` (`sudo` бир гана `--with-net-boost` орнотуу учурунда талап кылынат).

---

## Орнотуу жана жаңыртуулар

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` бардык сегиз аткарылуучу файлды (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` жана `steam-auto-proton-update`) `~/.local/bin` папкасына көчүрөт, жалпы декларативдик `share/rules.json` реестрин `~/.local/share/steam-auto-profiler/rules.json` катары орнотот, иш столунун жарлыгын (`~/.local/share/applications/steam-auto-profiler.desktop`) кошот, `~/.config/steam-auto-profiler/profiles` папкасын түзөт жана ызы-чуусу тазаланган бардык алты `dls:cas` vkBasalt пресетин (`sharp-taa.conf` / `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `depthCapture = off`, `enableOnLaunch = True` жана демейки `VKBASALT_TOGGLE_KEY=Pause`) орнотот. `~/.local/bin` папкасы `PATH` тизмесинде бар экенин текшериңиз.

Кошумча орнотуу желекчелерин бириктирип колдонууга болот:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` файлын (башка скрипттердин системалык көчүрмөлөрү менен), `/usr/local/share/steam-auto-profiler/rules.json` файлын жана `steam-net-boost` үчүн тар чектелген сырсөзсүз sudoers эрежесин орнотот.
- `--compat-cachy-run`: эскирген `/usr/local/bin/cachy-run.bak` файлын өчүрөт жана `steam-auto-run` буйругуна багыттоочу `/usr/local/bin/cachy-run` shim орнотот.
- `--with-auto-sync` (`--enable-auto-sync`): табылган бардык Steam китепканалары боюнча колдонуучунун systemd `steam-auto-profiler-sync.path` байкоочусун жана тиешелүү бир жолку кызматын орнотуп иштетет.
- `--with-proton-updater`: Proton-CachyOS SLR (`gcc` же эксперименталдык `--toolchain llvm` курамдары) үчүн күнүмдүк колдонуучунун systemd `steam-auto-proton-update.timer` жаңыртуучусун орнотуп иштетет.
- `--with-steam-controller`: Steam Controller 2026 (`Triton`/`Proteus`) жана Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) үчүн `/etc/udev/rules.d/61-steam-controller-2026.rules` эрежелерин (`ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` уруксаттары, `ID_MM_DEVICE_IGNORE=1` жана `power/control=on`, `power/autosuspend=-1`) орнотот.
- `--with-mesa-hook`: `mesa`, `mesa-git`, `lib32-mesa` жана `lib32-mesa-git` жаңыртылганда (`Upgrade`) эски шейдер кэштерин автоматтык тазалоочу `/usr/local/bin/steam-auto-clean-shaders` жана `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` орнотот.
- `--with-completions`: бардык сегиз буйрук үчүн `bash`, `zsh` жана `fish` автотолуктоолорун XDG колдонуучу папкаларына (же `--system` менен `/usr/share/...`) орнотот.
- `--with-man`: бардык сегиз буйрук үчүн `man(1)` барактарын `~/.local/share/man/man1/` папкасына (же `--system` менен `/usr/share/man/man1/`) орнотот.
- `--system`: кошумча автотолуктоолорду жана man барактарын колдонуучунун XDG папкаларынын ордуна системалык `/usr/share/...` папкаларына орнотот.
- `--uninstall`: орнотулган аткарылуучу файлдарды, `rules.json`, иш столунун жарлыгын, автотолуктоолорду/man барактарын, тармак жардамчысын/sudoers эрежесин, Steam Controller udev эрежелерин, Mesa pacman hook'ун, шайкештик shim'ин жана колдонуучунун systemd бирдиктерин өчүрөт.

Бар болгон орнотууну жаңыртуу үчүн:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Оюндарды шайкештештирүүдөн мурун системанын даярдыгын текшериңиз:

```bash
steam-auto-run --doctor
```

---

## Башынан аягына чейин ишке киргизүү конвейери

1. **AppID аныктоо:** Ирети менен `SteamAppId`, `STEAM_COMPAT_APP_ID`, андан кийин `GAMEID` өзгөрмөлөрүн текшерет (Lutris/Heroic/UMU үчүн `umu-` префиксин алып салат).
2. **Китепканаларды жана жарлыктарды табуу:** `steam-auto-detect` Steam'дин негизги папкаларын жана `libraryfolders.vdf` ичиндеги кошумча китепканаларды издейт, `appmanifest_<APPID>.acf` файлын окуйт же окууга гана уруксат берилген режимде бинардык `userdata/*/config/shortcuts.vdf` файлына кайрылат; андан соң 10 деңгээл тереңдикке чейин бир өтмөктүү `find` аткарат (`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` папкаларын өткөрүп жиберүү менен).
3. **Беш деңгээлдүү классификация артыкчылыгы:**
   - **1. `competitive-anticheat`:** Белгилүү мелдештик AppID же аныкталган античит модулу (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE ж.б.). OptiScaler, MLFG, vkBasalt жана асинхрондук DXVK'ны өчүрөт; төмөнкү кечигүү режимин жана сессиялык тармак QoS'ту иштетет.
   - **2. `vr`:** Табылган `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` же `vr-run`/`-vr` жарлык желекчелери. `AUTO_IS_VR=1` экспорттойт.
   - **3. `native-fsr4` / `native-fsr`:** Модулдук FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Драйвер деңгээлиндеги FSR 4 жаңыртуусун иштетет (`PROTON_FSR4_UPGRADE=1` же AMD RDNA 3 видеокартасында `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** Эски DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) же FSR 2/3.0 DLL файлдары. `AUTO_OPTISCALER=1` белгилейт жана `AUTO_UPSCALER_INFO` көрсөтмө маалыматын орнотот.
   - **5. `standard`:** Коопсуз нативдүү Wine Wayland + төмөнкү кечигүүлүү VRR профили.
4. **VRR жаңылануу жыштыгын чектөө:** Так көрсөтүлгөн `VRR_CAP=<fps>` ар дайым үстөмдүк кылат (`VRR_CAP=0` чектөөнү өчүрөт). Болбосо активдүү экрандын жаңылануу жыштыгы `kscreen-doctor` (KDE Plasma 6 активдүү `*` режими же эски `Hz`), `wlr-randr` же `xrandr` аркылуу аныкталып, демейки боюнча 1:1 колдонулат (240 Гц монитордо `240 FPS`). Кошумча `-6%` VRR коопсуздук кору үчүн `VRR_MINUS_MARGIN=1` күйгүзүңүз (`hz * 94 / 100`, мисалы 240 Гцте `225 FPS`). Gamescope сессияларында `VRR_CAP` атайын көрсөтүлбөсө, DXVK/VKD3D чектөөлөрү коюлбайт.
5. **Өз ара жокко чыгаруучу коргоо эрежелери жана Low-Latency-First матрицасы (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` же `USE_OPTISCALER=1` активдүү болгондо `ENABLE_VKBASALT=0` мажбурлап коюлат (кош курчутууну жана HDR10 кесилишин алдын алат).
   - **MLFG / AFMF + Төмөнкү кечигүү / VRR чектөөлөрү:** Демейки боюнча кадр генерациясы өчүрүлгөн (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`), андыктан `PROTON_DXVK_LOWLATENCY=1` жана `PROTON_VKD3D_LOWLATENCY=1` активдүү бойдон калат (`VKD3D_LOW_LATENCY_OFFSET=150` жалпы / `200` мелдештик, ошондой эле `DXVK_LOW_LATENCY_OFFSET` жана `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` үчүн бар маанилерди бузбаган `DXVK_CONFIG` бириктирүүсү). Каалоо боюнча `MLFG=1` (`USE_MLFG=1`) күйгүзүлгөндө `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` экспорттолот, `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE` тазаланат жана AMD RDNA 3'тө `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` коюлат. Каалоо боюнча `AFMF=1` (`USE_AFMF=1`) күйгүзүлгөндө (античитсиз, VR эмес оюндарда) `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (Gamescope'то `AFMF_GAMESCOPE=1`) экспорттолот, `PROTON_VKD3D_LOWLATENCY` өчүрүлөт, чектөө `floor(VRR_CAP / 2)` чейин эки эсе азаят (мис. 240 Гцте `120 FPS`) жана `MLFG=1` менен өз ара жокко чыгарылат. `DISABLE_AFMF=1` `competitive-anticheat`, `AppID 594650`, `vr` жана `vr-run` үчүн катуу кулпуланган. `USE_MLFG=0` жана VRR чектөөсү активдүү болгондо `DXVK_FRAME_PACE=low-latency-vrr` экспорттолот.
   - **Жалпы `share/rules.json` реестри жана 3 катмарлуу кэш:** GPU PCI ID'лери, античит AppID'лери, эскирген/башкарылуучу Proton өзгөрмөлөрү, vkBasalt пресеттеринин аттары жана жекече AppID коргоолору `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) файлында сакталат. `steam-auto-detect` өзүн-өзү жаңыртуучу 3 катмарлуу кэш кармайт (`hw.env`, `audio.env`, `app-<APPID>.env`); аны `SAP_NO_CACHE=1` менен айланып өтүүгө болот.
   - **AMD RADV / Mesa 27.0 жана RDNA 4 демейкилери:** RDNA 4 / Mesa 27'де `USE_TRANSFER_QUEUE=0` демейки (каалоо боюнча `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`; RDNA 3'тө UE/Godot эмес оюндарда `1`), `USE_NATIVE_ANTILAG=1` (AMD, `USE_MLFG=0` болгондо нативдик `VK_AMD_anti_lag`, `ENABLE_LAYER_MESA_ANTI_LAG=0`), `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`). Эксперименталдык RDNA 4 эсептөө желектери (`hic,bfloat16,msrtss`) `RADV_EXP_COMPUTE=1` артында турат.
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Античитсиз Proton оюндарында демейки күйгүзүлгөн (корголгон оюндар жана нативдүү Linux тышында): `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`, `PROTON_FSR4_UPGRADE=1` (RDNA 3'тө `PROTON_FSR4_RDNA3_UPGRADE=1` жана `PROTON_FSR4_MODEL`/`FSR4_MODEL`: `fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364` боюнча `wmma_rdna3_workaround` чыр-чатагын өчүрөт), `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) жана `WAYLANDDRV_RAWINPUT=1` (бир гана `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` жана Steam Controller `off` болгондо). Эски Vulkan <1.3 GPU'лар автоматтык `PROTON_DXVK_SAREK=1` (`dxvksarek`) тандайт. `2073850` (THE FINALS) Proton-CachyOS `11.0-20261203`/`20261204` версияларында XWayland коргоосуна ээ (`#369`).
   - **Reflex -> Anti-Lag 2 катмары (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4'тө (`Korthos-Software/low_latency_layer#39`) жана `PROTON_VKD3D_LOWLATENCY=1` күйүк болгондо демейки өчүрүлгөн (`LOW_LATENCY_LAYER=0`). `MLFG=1`, `competitive-anticheat` жана нативдүү Linux'та катуу бөгөттөлөт.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** AMD RDNA 3/4 `legacy-upscaler` оюндарында `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) автоматтык күйгүзүлөт жана `USE_AFMF=1` менен өз ара жокко чыгарылат. `competitive-anticheat`, `594650`, `2483190`, `548430` жана нативдүү Linux'та бөгөттөлөт (`OPTISCALER=0` же `CONSERVATIVE=1` менен өчүрүүгө болот).
   - **Unreal Engine 4/5 жана RDNA 4 туруктуулук коргоолору (`AUTO_ENGINE_UE=1`):** UE4/UE5 оюндарында `USE_TRANSFER_QUEUE=0` жана `USE_BLEEDING_EDGE=0` кармап, Forza Horizon 6 (`2483190`) жана Deep Rock Galactic (`548430`) оюндарын RDNA 4 compute-ring катып калууларынан коргойт.
   - **Hunt: Showdown 1896 (`AppID 594650`) коргоосу:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1` жана `USE_SPATIAL_SOUND=0` (орнотулган CrySpatial бинауралдык аудиосунан улам) орнотот. Каалоо боюнча `SHARPEN=1` Crytek/EAC эскертүүсү менен күйгүзүлүшү мүмкүн (айрым античит саясаттары сырткы Vulkan катмарларын бөгөттөшү ыктымал). `--doctor` жана `steam-auto-ui` `config.vdf` ичинде `Proton 11.0-2` / `Proton Hotfix` текшерет.
   - **Steam Controller 2026 жана Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** `auto` (демейки) `28de:{1302,1303,1304,1305,1005,1007}` түзмөктөрүн USB/hidraw (BLE камтыган) аркылуу аныктап, Wayland'да `wayland-hdr` (X11'де `xwayland`) тандайт. `wayland-hdr` нативдүү Wayland + HDR10 сактайт (`PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`), `steam steam://forceinputappid/<APPID>` (~3с + ~8с ырастоо) жана `udevadm` кайра туташуу байкоочусун иштетет, чыкканда `steam://forceinputappid/413080`, анан `0` калыбына келтирет. `off` (`0`) маршрутизацияны өчүрөт.
   - **Заманбап DX12 + Safe DX12 жана `environment.d`:** AMD'де `PROTON_NATIVE_AGS=1` жана `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (`USE_SAFEDX12=0`) же `VKD3D_CONFIG=dxr12` (`SAFEDX12=1`) экспорттойт. `$XDG_CONFIG_HOME/environment.d/*.conf` файлдарынан коопсуз ачкычтарды жүктөйт (`Caller Env > Per-Game .env > environment.d > Smart Defaults`), динамикалык `PROTON_DISCORD_BRIDGE=1` (Discord/Vesktop/Equibop; `SAP_DISCORD_IPC=0|1`) күйгүзөт, демейки боюнча диалогсуз (`NO_GUI=1`; ачуу үчүн `FORCE_GUI=1`) ишке киргизет жана `USE_XWAYLAND=1` болгондо `SDL_VIDEODRIVER=x11` менен `SDL_VIDEO_DRIVER=x11` экспорттойт.
6. **Compat-токендерди шайкештештирүү жана эскирген өзгөрмөлөрдү тазалоо:** Башкарылуучу функциялар колдонуучунун бар маанилерин өчүрбөстөн `PROTON_ADD_CONFIG` жана `STEAM_COMPAT_CONFIG` өзгөрмөлөрүнө кошулат: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json` (`retired_proton_vars`) ичиндеги эскирген Proton/Wine өзгөрмөлөрү ишке киргизүүдө тазаланып, `steam-auto-sync --sanitize` аркылуу өчүрүлөт.
7. **Автоматтык KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` Wayland'да демейки):** `kscreen-doctor` бар болгондо жана `DXVK_HDR=1` (же `USE_HDR=1`) коюлганда XWayland/Gamescope эмес сессияларда `kscreen-doctor -o` аркылуу негизги экранды текшерет; HDR өчүк болсо ишке киргизүү алдында күйгүзүп, `EXIT`/`INT`/`TERM` кармагычы менен SDR'ди калыбына келтирет. Өчүрүү: `AUTO_HDR_SWITCH=0` же `DXVK_NO_HDR=1`.
8. **Үнсүз кадр убактысын өлчөө (`BENCH=1`):** MangoHud'ду жашыруун CSV режиминде иштетет (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), чыккандан кийин кадр убактыларын талдап, `Avg FPS`, `1% Low FPS` жана `P99 (ms)` маанилерин `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` файлына кошот жана убактылуу CSV файлдарын өчүрөт.
9. **Үнсүз 3 баскычтуу өзүн-өзү калыбына келтирүү (Crash Recovery):** Тез/кечиктирилген бузулууларды (`< 60s` нөлдөн айырмаланган чыгуу, `SAP_CRASH_THRESHOLD_SEC`), ядронун `amdgpu` GPU катып калуу/таймаут окуяларын (`journalctl`), Wine/Proton segfault coredump'тарын (`coredumpctl`) жана `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` белгилерин (`exit_code=0` болгондо да) аныктайт:
   - **Ката 1 -> 1-баскыч (`SAFE_LAYERS`):** Эксперименталдык катмарлар (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) күйүк болсо, аларды `=0` кылып сактайт, шейдер кэштерин (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) тазалап, `RECOVERY_STAGE=1` жазат (`$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`).
   - **Ката 2 -> 2-баскыч (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` режимине өтөт (`RECOVERY_STAGE=2`).
   - **Ката 3+ -> 3-баскыч (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1` сактап, кошумча Proton/DXVK/VKD3D жөндөөлөрүн минималдуу таза демейкилерге түшүрөт (`RECOVERY_STAGE=3`).
   - Таза сессиядан кийин (`>= 120s`, `exit_code=0`, бузулуу белгилери жок) эсептегич нөлдөнөт, бирок иштеген `.env` профили сакталат. Калыбына келтирүү файлдары Proton/Mesa жаңыртылганда же >30 күн өткөндө автоматтык түрдө `recovery-archive/` папкасына архивделет. Толук баштапкы абалга келтирүү: `steam-auto-run --reset <APPID>`.
10. **Пландоочу жана тармактын жашоо цикли:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (`ananicy-cpp.service` активдүү эмес болгондо гана) -> түз аткаруу чынжыры, кошумча `PRIME=1` (`prime-run`). `USE_NET_OPT=1` болгондо `steam-net-boost` CAKE жана HTB иерархияларын сактап, `flock` менен `on`/`off` аткарат.

---

## Бирдиктүү башкаруу борбору (`steam-auto-ui`)

`steam-auto-ui` программасын иш столунун тиркемелер менюсунан, `steam-auto-run --ui` буйругу аркылуу же түз ишке киргизиңиз:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) же curses TUI режимин автоматтык аныктайт
steam-auto-ui --gui           # Нативдүү Qt6 GUI терезесин мажбурлап ачуу
steam-auto-ui --tui           # Стандарттуу китепканадагы curses TUI режимин мажбурлап ачуу (SSH аркылуу иштейт)
steam-auto-ui --lang ky       # Көрсөтүлгөн UI тили менен ишке киргизүү (27 тил колдоого алынат)
steam-auto-ui --check         # Экрансыз өзүн-өзү текшерүү (JSON диагностикасын чыгарат)
```

`steam-auto-ui` системанын тилин `LC_ALL` / `LC_MESSAGES` / `LANG` өзгөрмөлөрүнөн автоматтык аныктайт жана кайра иштетпестен 27 тилдин ортосунда дароо которулуу үчүн Qt6 GUI'де тил тандоо тизмесин (`curses` TUI'де `L` баскычын) сунуштайт.

### Беш шайкештештирилген көрүнүш

1. **Games & Profiles:** Steam оюндарынын жана окууга гана мүмкүн болгон Steam'ден тышкаркы `shortcuts.vdf` жазууларынын чыпкалануучу таблицасы (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Upscaler SDK белгиси (`AUTO_UPSCALER_INFO`), бардык 18 профиль башкаруу элементи (`AFMF`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `game-performance` жана 4 режимдүү Steam Controller 2026 тандоосу) + `VRR_CAP` боюнча акылдуу демейки толтуруу жана жандуу өз ара жокко чыгаруу текшерүүсү, 5 тез пресет (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), **Resolved Effective Env** жандуу алдын ала көрүү панели, `Dry-Run Preview`, `Benchmarks` баскычы жана `Reset Profile`.
2. **System & Telemetry:** Бөгөттөбөгөн жандуу көрсөткүчтөр: `steam-auto-run --doctor`, `scxctl get` / `sched_ext` абалы, орнотулган пакет версиялары (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), шейдер кэшинин көлөмү, `/var/log/pacman.log` төмөндөө эскертүүлөрү, GPU VRAM/жүктөмү/температурасы, `tc -s qdisc` LAN (`10:`) / WAN (`20:`/root) жана `av_delay`, ошондой эле `vr-mode status`.
3. **Library Sync:** Steam иштеп жаткан абалын көрсөткөн коргоо баннери жана бир басуу менен `--report`, `--sanitize --dry-run`, `--sanitize` (Steam иштеп турганда баш тартылат) жана `--migrate-cachy-run`.
4. **Logs & Recovery:** `last-launch.log` жана `last-<APPID>.log` журналдарын көрүңүз, `crash_hint` эскертүүлөрүн текшериңиз жана бир басуу менен Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) колдонуңуз.
5. **Benchmarks:** `BENCH=1` кадр убактысы сыноолорунун чыпкалануучу салыштырма таблицасы (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR оркестрациясы (`vr-run`)

VR оюндары үчүн Steam'де **Касиеттер > Жалпы > Ишке киргизүү параметрлери** бөлүмүнө муну жазыңыз:

```text
vr-run %command%
```

- Калып калган flatscreen жөндөөлөрүн тазалайт (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) жана так `DISABLE_AFMF=1` экспорттойт.
- `MESA_VK_DEVICE_SELECT` аркылуу эң чоң VRAM'дуу дискреттүү GPU'ну тандайт жана AMD GPU'ларында `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` орнотот.
- WiVRn жана xrizer OpenXR/OpenVR жолдорун динамикалык текшерет (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) жана колдонуучунун маанилерин бузбастан `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW`, `LD_LIBRARY_PATH` орнотот.
- `vr-mode` орнотулган болсо, `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` файлында (`flock` менен) шилтеме эсептегичтүү `vr-mode on` / `vr-mode off` иштетет (`VR_AUTO_MODE=0` өчүрөт).
- Ошол эле `ananicy-cpp` эске алган пландоочу чынжырынан өтөт жана `vr-run --dry-run` алдын ала көрүүсүн колдойт.

`steam-auto-run` SteamVR (`250820`) жана `-vr`/`--vr` ишке киргизүүлөрүн автоматтык өткөрүп жиберет, `steam-auto-sync` болсо VR оюндары үчүн `vr-run %command%` буйругун сактайт.

---

## Steam китепканасын шайкештештирүү (`steam-auto-sync`)

`localconfig.vdf` файлына жазуудан мурун Steam'ди толугу менен жабыңыз:

```bash
steam-auto-sync --report              # Окууга гана китепкана + shortcuts.vdf аудити
steam-auto-sync --print-library-paths # Табылган бардык Steam китепканаларын көрсөтүү
steam-auto-sync --dry-run             # Өзгөртүүлөрдү алдын ала көрүү
steam-auto-sync                       # steam-auto-run / vr-run кошуу
steam-auto-sync --sanitize --dry-run  # Эски желекчелерди тазалоону алдын ала көрүү
steam-auto-sync --sanitize            # Башаламан/жетим жана эскирген желекчелерди тазалоо (синоним: --clean)
steam-auto-sync --migrate-cachy-run   # Эски cachy-run профилдерин көчүрүү
steam-auto-sync --remove              # steam-auto-run орогучун алып салуу
```

- Убакыт белгиси бар `localconfig.vdf.bak.*` камдык көчүрмөлөрү `--keep-backups N` аркылуу автоматтык тазаланат (демейки `10`; `0` баарын сактайт).
- Чыгарып салынуучу AppID'лерди `~/.config/steam-auto-profiler/ignore_appids.txt` файлына жазыңыз.
- Systemd auto-sync байкоочусу (`./install.sh --with-auto-sync` же `steam-auto-sync --install-systemd`) Steam манифесттери өзгөргөндө `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` буйругун аткарат.

---

## CLI жана профиль маалымдамасы

### Буйруктар

| Максаты | Буйрук |
| --- | --- |
| Системанын даярдыгын текшерүү | `steam-auto-run --doctor` (синоним `--check-system`) |
| Эски абалдарды/кэштерди тазалоо | `steam-auto-run --doctor --clean-stale` |
| Диагностикалык пакетти экспорттоо | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input жайгашуусун кайра колдонуу | `steam-auto-run --reapply-input <APPID\|0>` |
| Башкаруу борборун ишке киргизүү (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` же `steam-auto-run --ui` |
| Оюнду текшерүү (адам окуй турган) | `steam-auto-run --inspect APPID` |
| Оюнду текшерүү (JSON) | `steam-auto-detect --inspect --json APPID` |
| Профилди интерактивдүү кайра жөндөө | `steam-auto-run --configure APPID` |
| Ишке киргизүү чөйрөсүн алдын ала көрүү (текст / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Сакталган профилди баштапкы абалга келтирүү | `steam-auto-run --reset APPID` |
| Сакталган профилдердин тизмеси | `steam-auto-run --list-profiles` |
| Акыркы ишке киргизүү журналын көрсөтүү | `steam-auto-run --last-log [APPID]` |
| VR ишке киргизүү чөйрөсүн алдын ала көрүү | `vr-run --dry-run` |
| Mesa/Steam шейдер кэштерин тазалоо | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS SLR жаңыртуучусу | `steam-auto-proton-update --toolchain gcc\|llvm` (`--set-toolchain`, `--audit-contract`) |
| Тармак жардамчысын текшерүү (окууга гана) | `steam-net-boost status [IFACE]` |

### Сакталган `.env` профиль ачкычтары жана чөйрө өзгөрмөлөрү

Профиль файлдары `~/.config/steam-auto-profiler/profiles/<APPID>.env` дарегинде жайгашат жана уруксат берилген ачкычтардын `KEY=VALUE` форматын кабыл алат (shell буйруктарын алмаштыруулар жана белгисиз ачкычтар коопсуз өткөрүп жиберилет):

| `.env` ачкычы | Чөйрө өзгөрмөсү | Таасири |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Нативдүү Wine Wayland ордуна XWayland мажбурлоо |
| `USE_FSR4=0` | `FSR4=0` | Драйвер деңгээлиндеги FSR 4 жаңыртуусун өчүрүү (демейки `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Каалоо боюнча кадр генерациясы (эң аз кечигүү үчүн демейки `0`); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF жана VRR чектөөлөрүн өчүрөт |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Каалоо боюнча `VK_LAYER_AFMF` (демейки `0`); `PROTON_VKD3D_LOWLATENCY` өчүрөт, VRR чектөөсүн экиге бөлөт, `MLFG=1` менен өз ара жокко чыгарылат; античит / `594650` / VR'да бөгөттөлөт |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler көпүрөсү (AMD RDNA 3/4 `legacy-upscaler` оюндарында авто `1`; `competitive-anticheat` бөгөттөлгөн) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | vkBasalt курчутуусу (FSR 4 же OptiScaler активдүү болгондо өчүрүлөт) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | vkBasalt пресетин тандоо (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Эксперименталдык `VKD3D_CONFIG` желекчелерин жана `vkd3dbindlesstb` токенин өткөрүп жиберүү |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` аркылуу сессиялык тармак QoS'ту иштетүү |
| `USE_SDL=1` | `SDL=1` | Нативдүү SDL / Steam Input эмуляциясына артыкчылык берүү |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam Overlay `LD_PRELOAD` маанисин сактоо |
| `USE_CEF_FIX=1` | `CEF=1` | CEF ишке киргизгичтери үчүн `--in-process-gpu` кошуу |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Эски оюндар үчүн NTSync өчүрүү |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Терезе башкаргычтын алкактарын өчүрүү |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Ыңгайлаштырылган DXVK/VKD3D кадр чектөөсү (`0` чектөөнү өчүрөт) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Монитор жыштыгына `-6%` кор колдонуу (мис., 240 Гцте `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland алдында жарлыктарды бөгөттөөгө уруксат берүү (демейки `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` өчүрүү) | Ишке киргизүүдө KDE Plasma 6 HDR күйгүзүү жана чыкканда SDR калыбына келтирүү |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA кезеги `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27'де демейки `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Кулакчындар үчүн гана 3D мейкиндик аудиосу (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` токен) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Каалоо боюнча кэштелген `ALSOFT_CONF` аркылуу OpenAL Soft HRTF (демейки `0`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 шайкештештирүү жылышы, мкс (демейки `150` жалпы / `200` мелдештик) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Бар маанилерди бузбастан `DXVK_CONFIG` ичине бириктирилүүчү мкс жылышы |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` ичиндеги каалоо боюнча CPU кадр кабатталышы |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 моделин тандоо (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 нативдик RADV `VK_AMD_anti_lag` (AMD'де демейки `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` демейки `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan видео декоддоо (`RADV_EXPERIMENTAL=video_decode`, AMD'де демейки `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (античитсиз оюндарда демейки `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Эксперименталдык RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (демейки `0`) |
| — | `SAP_NO_CACHE=1` | 3 катмарлуу кэшти (`hw.env`, `audio.env`, `app-<APPID>.env`) айланып өтүү |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Бардык эксперименталдык демейкилерди бир жолу өчүрүүчү башкы которгуч |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) маршрутизациясы |
| — | `BENCH=1`, `BENCH_DURATION=60` | Үнсүз MangoHud CSV бенчмаркын иштетип, JSON жыйынтыгын сактоо |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Үнсүз ишке киргизүү демейки (`NO_GUI=1`); диалог үчүн `FORCE_GUI=1` |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD индикатор өзгөрмөлөрүн экспорттоо |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` кошуу / `prime-run` менен ороо |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID'лерин аныктоо |

### Кулакчындар үчүн гана 3D мейкиндик аудиосу жана PipeWire виртуалдык чыгыштары

- **Саясат:** Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` токени) **бир гана** кулакчын PipeWire чыгыштарында күйгүзүлөт. Динамиктерде жана орнотулган бинауралдык аудиосу бар оюндарда (мис. `594650` CrySpatial) `0` бойдон калат.
- **Виртуалдык PEQ / filter-chain белгилөө:** Виртуалдык кулакчын чыгышынын `capture.props` бөлүмүнө стандарттуу метадайындарды кошуңуз (жана `pipewire`, `pipewire-pulse`, `wireplumber` кызматтарын кайра иштетиңиз):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Булар жок болсо, `steam-auto-detect` төмөнкү filter-chain максаттарын (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`) изилдейт, ал эми `--doctor` `[INFO]` кеңешин чыгарат.
- **Кош HRTF жок:** Сырткы PipeWire SOFA spatializer'лерди Steam Audio / Windows Sonic үстүнө кошпоңуз. Параметрдик EQ (PEQ) HRTF менен карама-каршы келбейт.

---

## Lutris, Heroic, Faugus жана UMU

- **Lutris:** Кеңейтилген параметрлерди күйгүзүңүз, `proton-cachyos-slr` (же өз Proton курамыңызды) тандаңыз, Lutris runtime'ды өчүрүңүз, системалык китепканаларга артыкчылык бериңиз жана буйрук префиксин `steam-auto-run` деп орнотуңуз.
- **Heroic / Faugus:** `proton-cachyos-slr` тандап, орогуч/буйрук префикси катары `steam-auto-run` кошуңуз.
- **UMU / Protonfixes:** Зарыл болгондо `PROTON_VERB=waitforexitandrun` жана `GAMEID=umu-<appid>` экспорттоңуз.

---

## Мүчүлүштүктөрдү оңдоо

- **Wayland же DX12'де тез бузулуу:** `steam-auto-ui` ичинен **Logs & Recovery** бөлүмүн ачыңыз (же `steam-auto-run --last-log APPID` иштетиңиз) жана Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) колдонуңуз, же `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` буйругун аткарыңыз.
- **Античит оюндары ачылбай жатат:** `proton-cachyos-slr` (Steam Linux Runtime) колдонуңуз жана EAC v2, `/dev/ntsync`, ошондой эле `vm.max_map_count` текшерүү үчүн `steam-auto-run --doctor` иштетиңиз.
- **Steam ишке киргизүү параметрлерин кайтарып салууда:** `steam-auto-sync` же `steam-auto-sync --sanitize` иштетүүдөн мурун Steam'ди толугу менен жабыңыз.
- **Wayland'дагы Steam Overlay:** Демейки боюнча `LD_PRELOAD` нативдүү Wayland'да таза бойдон калат; зарыл болсо `KEEP_OVERLAY=1` орнотуңуз. Көп баскычтуу ишке киргизгичтерден келген `SIGTERM` (`exit_code=143`) жалган бөгөттөө жаратпайт.
- **Туура эмес же жок VRR чектөөсү:** `VRR_CAP=<fps>` так орнотуңуз, өчүрүү үчүн `VRR_CAP=0`, же `-6%` кор үчүн `VRR_MINUS_MARGIN=1` колдонуңуз.
- **Тармак QoS текшерүүсү:** `steam-net-boost status` иштетиңиз (окууга гана). Автоматтык сессиялык QoS үчүн `./install.sh --with-net-boost` колдонуңуз.
- **Диагностика жана тазалоо:** Мүчүлүштүк тууралуу билдирүүдө `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` менен пакет даярдаңыз, эски абалдарды `steam-auto-run --doctor --clean-stale` менен тазалаңыз.

---

Дизайн чоо-жайы үчүн [ARCHITECTURE.md](../../ARCHITECTURE.md), аныкталган чечимдер үчүн [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), көп берилүүчү суроолор үчүн [FAQ.md](../../FAQ.md), англисче негизги колдонмо үчүн [English User Guide](../../USER_GUIDE.md) жана бардык 27 тилдеги колдонмолор үчүн [i18n Index](../README.md) караңыз.
