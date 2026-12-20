# Steam Auto-Profiler пайдаланушы нұсқаулығы

> Түпнұсқа құжаттама: [English User Guide](../../USER_GUIDE.md) · Барлық тілдер: [i18n Index](../README.md)

Бұл нұсқаулық **Steam Auto-Profiler v2.7.0** үшін толық орнатуды, ресми Steam лаунчеріндегі кәдімгі (flatscreen) және VR ойындарын артық диалогсыз тыныш іске қосу оркестрациясын, Wayland пен PipeWire нативті интеграциясын, `steam-auto-ui` бірыңғай басқару орталығын, кітапхананы синхрондауды (`localconfig.vdf`), бенчмаркингті, Steam Controller 2026 (Wayland + HDR) бағыттауын, төмен кідіріс басымдығын (қосымша `MLFG=1` / `AFMF=1` кадр генерациясымен), `share/rules.json` декларативті тізілімін, үш қабатты өзін-өзі жаңартатын кэшті (`SAP_NO_CACHE=1`), тек құлаққапқа арналған кеңістіктік 3D дыбысты, RDNA 4 тұрақтылық қорғаныстарын, шуды басатын `dls:cas` `vkBasalt` пресеттерін, Proton-CachyOS `-llvm` құрастыру арнасын, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale` командаларын, Auto-OptiScaler, KDE Plasma 6 авто-HDR ауыстыруын, автомұрағаттауы бар үш сатылы ақылды өзін-өзі қалпына келтіруді, Mesa шейдер кэшін автотазалауды, `CONSERVATIVE=1` жалпы шегінісін және ақаулықтарды жоюды қамтиды.

Steam Auto-Profiler — Linux жүйесіне арналған жеңіл Bash/Python іске қосу құралы және басқару орталығы. Ол Steam AppID (немесе Non-Steam таңбашасын) тексереді, драйвер, апскейлер және античит шектеулерін қатаң сақтай отырып контекстке сай профиль қолданады және ойынның бастапқы командасын іске қосады. Ол ешқашан бөгде Proton ортасын бірге жеткізбейді немесе ендірмейді.

---

## Талаптар

- Linux жұмыс үстелі сессиясы (KDE Plasma 6 / Wayland, GNOME, wlroots немесе X11), Bash 5+, Python 3.10+, Steam және стандартты базалық утилиталар.
- Қосымша нативті басқару орталығының GUI интерфейсі: `PyQt6` немесе `PySide6` (болмаса, сыртқы тәуелділіктерсіз стандартты кітапханадағы `curses` TUI режиміне автоматты ауысады).
- Іске қосар алдындағы қосымша чек-лист диалогтары: `kdialog` немесе `zenity`.
- Кадр уақытын (frametime) жасырын бенчмаркингтен өткізуге арналған қосымша құрал: `mangohud`.
- Сессиялық желі көмекшісіне арналған қосымша құралдар: `tc`, `ip` және `ethtool` (`sudo` тек `--with-net-boost` орнату кезінде қажет).

---

## Орнату және жаңарту

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` барлық сегіз орындалатын файлды (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` және `steam-auto-proton-update`) `~/.local/bin` каталогына көшіреді, `share/rules.json` ортақ декларативті тізілімін `~/.local/share/steam-auto-profiler/rules.json` мекенжайына орнатады, жұмыс үстелі таңбашасын (`~/.local/share/applications/steam-auto-profiler.desktop`) қосады, `~/.config/steam-auto-profiler/profiles` бумасын жасайды және шуды басатын `dls:cas` негізіндегі алты `vkBasalt` пресетін (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; әдепкі `depthCapture = off`, `enableOnLaunch = True` және `VKBASALT_TOGGLE_KEY=Pause`) орнатады. `~/.local/bin` каталогы `PATH` ішінде екенін тексеріңіз.

Орнатушының қосымша жалаушаларын біріктіруге болады:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` (және басқа скрипттердің жүйелік көшірмелерін), `/usr/local/share/steam-auto-profiler/rules.json` файлын, сондай-ақ `steam-net-boost` үшін құпиясөзсіз тар ауқымды `sudoers` ережесін орнатады.
- `--compat-cachy-run`: ескі `/usr/local/bin/cachy-run.bak` файлын жояды және `steam-auto-run` бағыттаушы `/usr/local/bin/cachy-run` қабықшасын орнатады.
- `--with-auto-sync` (`--enable-auto-sync`): табылған барлық Steam кітапханалары үшін пайдаланушының `steam-auto-profiler-sync.path` systemd бақылаушысын және сәйкес oneshot қызметін орнатып іске қосады.
- `--with-proton-updater`: Proton-CachyOS SLR (`gcc` немесе `--toolchain llvm` жинақтары) үшін күнделікті `steam-auto-proton-update.timer` systemd таймерін орнатып қосады.
- `--with-steam-controller`: Steam Controller 2026 (`Triton`/`Proteus`) және Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) үшін `/etc/udev/rules.d/61-steam-controller-2026.rules` ережесін орнатады: үйлестірілген `ACTION!="remove"` `uaccess`/`uucp` (`usb`, `hidraw`, `ttyACM*`) рұқсаттары, `ID_MM_DEVICE_IGNORE=1` (`ModemManager` елемеу) және өшірілген USB таңдамалы қуат үнемдеуі (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: `/usr/local/bin/steam-auto-clean-shaders` және `mesa`, `mesa-git`, `lib32-mesa`, `lib32-mesa-git` жаңартылғанда (`Upgrade`) ескі шейдер кэшін автоматты тазалайтын `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` хукын орнатады.
- `--with-completions`: барлық сегіз команда үшін `bash`, `zsh` және `fish` автотолықтыруларын пайдаланушы XDG каталогтарына (немесе `--system` бірге берілсе `/usr/share/...` ішіне) орнатады.
- `--with-man`: барлық сегіз команда үшін `man(1)` беттерін `~/.local/share/man/man1/` каталогына (немесе `--system` бірге берілсе `/usr/share/man/man1/` ішіне) орнатады.
- `--system`: қосымша автотолықтырулар мен `man` беттерін пайдаланушы XDG орнына жүйелік `/usr/share/...` каталогтарына орнатады.
- `--uninstall`: орнатылған бинарлы файлдарды, `rules.json`, жұмыс үстелі таңбашасын, қосымша автотолықтыру/man беттерін, желі көмекшісі мен `sudoers` ережесін, Steam Controller udev ережелерін, Mesa pacman хукын, үйлесімділік қабықшасын және systemd юниттерін жояды.

Қолданыстағы репозиторийді жаңарту үшін:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Ойындарды синхрондамас бұрын жүйенің дайындығын тексеріңіз:

```bash
steam-auto-run --doctor
```

---

## Толық іске қосу конвейері

1. **AppID анықтау:** `SteamAppId`, `STEAM_COMPAT_APP_ID`, одан кейін `GAMEID` айнымалыларын тексереді (Lutris/Heroic/UMU үшін `umu-` префиксін алып тастайды).
2. **Кітапхана мен таңбашаларды табу:** `steam-auto-detect` Steam түбірлік бумаларын және `libraryfolders.vdf` ішіндегі қосымша кітапханаларды іздейді, `appmanifest_<APPID>.acf` файлын оқиды немесе тек оқу режимінде бинарлы `userdata/*/config/shortcuts.vdf` файлына жүгінеді, содан кейін 10 деңгейге дейінгі бір өтулі `find` жүргізеді (`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` бумаларын өткізіп жібереді).
3. **Бес деңгейлі жіктеу басымдығы:**
   - **1. `competitive-anticheat`:** белгілі жарыстық AppID немесе табылған античит ортасы (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE және т.б.). OptiScaler, MLFG, vkBasalt және асинхронды DXVK өшіріледі; төмен кідіріс және сессиялық желі QoS қосылады.
   - **2. `vr`:** `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` немесе `vr-run`/`-vr` таңбаша жалаушалары анықталғанда `AUTO_IS_VR=1` экспортталады.
   - **3. `native-fsr4` / `native-fsr`:** модульдік FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Драйвер деңгейіндегі FSR 4 жаңартуын қосады (`PROTON_FSR4_UPGRADE=1` немесе AMD RDNA 3 жүйесінде `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** ескірген DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) немесе FSR 2/3.0 DLL файлдары. `AUTO_OPTISCALER=1` белгісін қойып, `AUTO_UPSCALER_INFO` анықтамасын орнатады.
   - **5. `standard`:** нативті Wine Wayland және төмен кідірісті VRR бар қауіпсіз профиль.
4. **VRR жаңарту жиілігі бойынша кадр шектеуі:** нақты көрсетілген `VRR_CAP=<fps>` әрқашан басым болады (`VRR_CAP=0` шектеуді өшіреді). Басқа жағдайда дисплейдің белсенді жаңарту жиілігі `kscreen-doctor` (KDE Plasma 6 белсенді `*` режимі немесе ескі `Hz` шығысы), `wlr-randr` не `xrandr` арқылы анықталып, әдепкі бойынша 1:1 қолданылады (240 Гц кезінде `240 FPS`). Қосымша `-6%` VRR қауіпсіздік қоры үшін `VRR_MINUS_MARGIN=1` қосыңыз (`hz * 94 / 100`, мысалы 240 Гц кезінде `225 FPS`). Gamescope сессияларында `VRR_CAP` нақты берілмесе, DXVK/VKD3D шектеулері орнатылмайды.
5. **Өзара үйлеспейтін баптаулардан қорғау және әдепкі мәндер матрицасы (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` немесе `USE_OPTISCALER=1` белсенді болған кезде `ENABLE_VKBASALT=0` мәжбүрлі орнатылады (қос айқындау мен HDR10 клиппингінің алдын алады).
   - **MLFG + төмен кідіріс / VRR шектеулері:** `MLFG=1` (`USE_MLFG=1`) кезінде `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` экспортталады, `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` және `DXVK_FRAME_PACE` алынып тасталады, ал AMD RDNA 3 жүйесінде `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` экспортталады. `USE_MLFG=0` және VRR шектеуі белсенді болғанда `DXVK_FRAME_PACE=low-latency-vrr` экспортталады.
   - **Декларативті `share/rules.json` тізілімі және үш қабатты кэш:** ортақ GPU PCI ID мәндері, античиті бар AppID тізімдері, басқарылатын және ескірген Proton айнымалылары (`retired_proton_vars`), `vkBasalt` пресет атаулары мен жеке AppID қорғаныстары `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) ішінде сақталады. `steam-auto-detect` өзін-өзі жаңартатын үш қабатты кэш жүргізеді (`hw.env`, `audio.env`, `app-<APPID>.env`); оны `SAP_NO_CACHE=1` арқылы айналып өтуге болады.
   - **AMD RADV әдепкі баптаулары (барлық сыныптарда, соның ішінде `competitive-anticheat` қауіпсіз):** RDNA 4 / Mesa 27 жүйесінде әдепкі `USE_TRANSFER_QUEUE=0` (RDNA 3 жүйесінде UE/Godot/қорғалған ойындардан тыс — `1`; қолмен `TRANSFER_QUEUE=1` берілсе `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`). `USE_NATIVE_ANTILAG=1` (Mesa 26.3+/27.0 нативті `VK_AMD_anti_lag`, `USE_MLFG=0` кезінде `ENABLE_LAYER_MESA_ANTI_LAG=0`) және `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`) белсенді. Эксперименттік RDNA 4 есептеу жалаушалары (`hic,bfloat16,msrtss`) тек `RADV_EXP_COMPUTE=1` арқылы қосылады.
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** античитсіз Proton ойындарында әдепкі қосулы. `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` және `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` жалпы / `200` жарыстық; `DXVK_LOW_LATENCY_OFFSET` пен `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` бұрынғы `DXVK_CONFIG` мәндерін өшірмей біріктіріледі), RDNA 4 жүйесінде `PROTON_FSR4_UPGRADE=1` (RDNA 3 Proton-CachyOS жүйесінде `+ PROTON_FSR4_RDNA3_UPGRADE=1`), қосымша `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364` бойынша қайшы келетін `wmma_rdna3_workaround` мәнін алып тастайды), құлаққаптарда `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND`, AMD жүйесінде `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) және `WAYLANDDRV_RAWINPUT=1` (тек `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` және Steam Controller өшірулі кезде) экспорттайды. `competitive-anticheat`, `594650` және нативті Linux ойындарында қатаң бұғатталады (`=0`). `2073850` (THE FINALS) үшін Proton-CachyOS `11.0-20261203`/`20261204` нұсқаларына арналған XWayland қорғанысы бар (`#369`).
   - **Reflex -> Anti-Lag 2 қабаты (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4 жүйесінде (`Korthos-Software/low_latency_layer#39`) және `PROTON_VKD3D_LOWLATENCY=1` белсенді болғанда әдепкі өшірулі (`LOW_LATENCY_LAYER=0`); ескі AMD GPU-ларында античитсіз `sl.reflex.dll`/`sl.interposer.dll`/`nvngx_dlss*.dll` бар ойындарда қауіпсіз болса автоматты қосылады. `MLFG=1`, `competitive-anticheat` және нативті Linux ойындарында бұғатталады (`=0`).
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1` AMD RDNA 3/4 `legacy-upscaler`):** DLSS/XeSS/FSR 2 бар, бірақ нативті FSR 3.1+ жоқ античитсіз Proton ойындарында `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) автоматты қосады және `USE_AFMF=1` (`DISABLE_AFMF=1`) мәнін өзара болдырмайды. `competitive-anticheat`, `594650`, `2483190`, `548430` және нативті Linux жүйесінде өшіріледі; `OPTISCALER=0`, `USE_OPTISCALER=0` немесе `CONSERVATIVE=1` арқылы бас тартуға болады.
   - **Unreal Engine 4/5 және RDNA 4 compute-ring қорғаныстары (`AUTO_ENGINE_UE=1`):** UE4/UE5 құрылымын (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak`/`*.ucas`/`*.utoc`) анықтайды, AMD RADV жүйесінде әдепкі `USE_TRANSFER_QUEUE=0` және `USE_BLEEDING_EDGE=0` қояды және Forza Horizon 6 (`2483190`) пен Deep Rock Galactic (`548430`) ойындарына арнайы compute-ring қатып қалу қорғанысын қолданады.
   - **Төмен кідіріс басымдығы және қосымша кадр генерациясы (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` әдепкі):** `PROTON_DXVK_LOWLATENCY=1` және `PROTON_VKD3D_LOWLATENCY=1` белсенді қалуы үшін `MLFG` пен `afmf-linux` (`VK_LAYER_AFMF`, `AFMF_ENABLE=1`) әдепкі бойынша өшірулі. `AFMF=1` / `USE_AFMF=1` арқылы қолмен қосылғанда (античитсіз, VR емес) `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (Gamescope ішінде `AFMF_GAMESCOPE=1`) экспортталады, `PROTON_VKD3D_LOWLATENCY` өшіріледі, `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` екі есе азайтылады (`floor(VRR_CAP / 2)`), нативті RADV Anti-Lag белсенді қалады, `MLFG=1` өзара болдырмайды. `competitive-anticheat`, `594650`, `vr` және `vr-run` ішінде `DISABLE_AFMF=1` қатаң бекітіледі.
   - **Айқын `=0` бас тарту, `CONSERVATIVE=1` және профиль мұрагерлігі:** кез келген қысқа жалауша (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) немесе `.env` кілті (`USE_*=0`) әдепкі мәндерді қайта анықтайды; `CONSERVATIVE=1` барлық эксперименттік мәндерді бірден өшіреді; ескі `.env` файлдары жаңа әдепкі мәндерді автоматты мұра етеді.
   - **Wayland, оверлей және PipeWire бағыттауы:** `steam-auto-run` пен `steam-auto-detect` `$XDG_CONFIG_HOME/environment.d/*.conf` файлынан қауіпсіз сессия кілттерін басымдықпен жүктейді (`Шақыру ортасы > Ойын .env > environment.d > Ақылды әдепкі`). Ресми Steam ішінде `winewayland.drv`, PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) және динамикалық `PROTON_DISCORD_BRIDGE=1` (`SAP_DISCORD_IPC=0|1`) сақталады. `MESA_SHADER_CACHE_MAX_SIZE` мұрасы сақталады (тек бос болса `16G`), `LD_PRELOAD` таза қалады (`KEEP_OVERLAY=1` / `NO_OVERLAY=1`).
   - **Тыныш іске қосу және XWayland SDL оқшаулауы:** `NO_GUI=1` әдепкі белсенді (`FORCE_GUI=1` немесе `steam-auto-run --configure <APPID>` арқылы диалог ашылады). `USE_XWAYLAND=1` болғанда `SDL_VIDEODRIVER=x11` және `SDL_VIDEO_DRIVER=x11` айқын экспортталады.
   - **Hunt: Showdown 1896 (`AppID 594650`) қорғанысы:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` және `USE_NET_OPT=1` мәжбүрлейді. `SHARPEN=1` (`sharp-taa.conf` / `dls:cas`) қосымша қосыла алады, бірақ Crytek/EAC үйлесімділігіне қатысты ескертуді ескеріңіз. `--doctor` пен `steam-auto-ui` `config/config.vdf` файлындағы `CompatToolMapping` мәнін тексеріп, ресми `Proton 11.0-2` немесе `Proton Hotfix` ұсынады.
   - **Steam Controller 2026 және Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (әдепкі): `/sys/bus/usb/devices/*` және `/sys/class/hidraw/*` (BLE қоса) арқылы `28de:{1302,1303,1304,1305,1005,1007}` құрылғыларын тауып, Wayland жүйесінде `wayland-hdr`, X11 жүйесінде `xwayland` таңдайды.
     - `wayland-hdr`: нативті `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) режимін сақтайды, `WAYLANDDRV_RAWINPUT` басады, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (`sdlinput` жоқ) экспорттайды, `steam steam://forceinputappid/<APPID>` және `udevadm` қайта қосылу бақылаушысын іске қосады, шыққанда `EXIT`/`INT`/`TERM` арқылы жұмыс үстелі орналасуын (`steam://forceinputappid/413080`, содан кейін `0`) қайтарады.
     - `xwayland`: `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` резервтік режимі.
     - `off` (`0`): барлық контроллер қайта бағыттауларын өшіреді.
   - **Заманауи DX12 + Safe DX12:** `USE_SAFEDX12=0` болғанда AMD жүйесінде `PROTON_NATIVE_AGS=1` және `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` экспортталады (`SAFEDX12=1` кезінде `VKD3D_CONFIG=dxr12` қалдырылып, `vkd3dbindlesstb` өткізіледі).
6. **Compat-токендерді сәйкестендіру және ескірген айнымалыларды тазарту:** басқарылатын мүмкіндіктер `PROTON_ADD_CONFIG` пен `STEAM_COMPAT_CONFIG` екеуіне де қосылады: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json` (`retired_proton_vars`) ішінде тізімделген ескірген Proton/Wine айнымалылары іске қосу кезінде жойылып, `steam-auto-sync --sanitize` командасымен тазартылады.
7. **KDE Plasma 6 авто-HDR ауыстыруы (`AUTO_HDR_SWITCH=1` Wayland жүйесінде әдепкі):** `kscreen-doctor` және `DXVK_HDR=1` (немесе `USE_HDR=1`) болғанда негізгі экранды тексеріп, HDR өшірулі болса қосады және `EXIT`/`INT`/`TERM` кезінде SDR-ге қайтарады (`AUTO_HDR_SWITCH=0` немесе `DXVK_NO_HDR=1` арқылы өшіріледі).
8. **Кадр уақытын жасырын бенчмаркингтеу (`BENCH=1`):** MangoHud-ты жасырын CSV режимінде іске қосып (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), `Avg FPS`, `1% Low FPS` және `P99 (ms)` көрсеткіштерін `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` файлына сақтайды.
9. **Үш сатылы тыныш өзін-өзі қалпына келтіру:** жылдам/кешіктірілген құлауларды (`< 60s`, `SAP_CRASH_THRESHOLD_SEC`), `journalctl` ішіндегі `amdgpu` GPU қатып қалу/ring-timeout оқиғаларын, `coredumpctl` ішіндегі Wine/Proton апаттарын және `CrashReportClient`/`VkResult`/`EXCEPTION_ACCESS_VIOLATION` белгілерін (тіпті `exit_code=0` болса да) ұстайды:
   - **Құлау 1 -> 1-саты (`SAFE_LAYERS`):** белсенді эксперименттік қабаттарды (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) `0` етіп сақтайды, ойынның шейдер кэшін тазалайды және `recovery-<APPID>.state` файлына жазады. Барлығы бұрыннан `0` болса, бірден 2-сатыға өтеді.
   - **Құлау 2 -> 2-саты (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` қосады.
   - **Құлау 3+ -> 3-саты (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1` сақтап, қосымша Proton/DXVK/VKD3D баптауларын ең төменгі таза деңгейге дейін қысқартады.
   - Таза сессиядан кейін (`>= 120s`, `exit_code=0`, қатесіз) есептегіш нөлденеді, бірақ жұмыс істейтін `.env` қалпына келтіру профилі **сақталады**. Күй файлдары Proton/Mesa жаңартылғанда немесе >30 күн өткенде `recovery-archive/` ішіне автомұрағатталады. `steam-auto-run --reset <APPID>` профиль мен қалпына келтіру күйін толық тазалайды.
10. **Жоспарлаушы және желі өмірлік циклі:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (тек `ananicy-cpp.service` өшірулі болса) -> тікелей іске қосу (`PRIME=1` -> `prime-run`). `USE_NET_OPT=1` кезінде `steam-net-boost` `flock` арқылы статикалық CAKE және HTB + CAKE иерархиясын сақтай отырып жұмыс істейді.

---

## Бірыңғай басқару орталығы (`steam-auto-ui`)

`steam-auto-ui` құралын жұмыс үстелінің қолданбалар мәзірінен, `steam-auto-run --ui` арқылы немесе тікелей іске қосыңыз:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) немесе curses TUI автоматты анықтау
steam-auto-ui --gui           # Нативті Qt6 GUI терезесін мәжбүрлі ашу
steam-auto-ui --tui           # Стандартты curses TUI мәжбүрлі іске қосу (SSH арқылы жұмыс істейді)
steam-auto-ui --lang kk       # Интерфейс тілін нақты беру (27 тіл қолдау табады)
steam-auto-ui --check         # Автономды өзін-өзі тексеру (JSON диагностикасын шығарады)
```

`steam-auto-ui` жүйелік локальді `LC_ALL` / `LC_MESSAGES` / `LANG` арқылы автоматты анықтайды және бағдарламаны қайта іске қоспай-ақ барлық 27 тіл арасында ауысу үшін Qt6 GUI-де тіл таңдау тізімін (ал `curses` TUI-де `L` пернесін) ұсынады.

### Бес синхрондалған бөлім

1. **Ойындар және профильдер (Games & Profiles):** Steam ойындары мен тек оқу режиміндегі Non-Steam `shortcuts.vdf` жазбаларының сүзгіленетін кестесі (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), апскейлер SDK белгісі (`AUTO_UPSCALER_INFO`), барлық 18 профиль басқару элементі (соның ішінде `AFMF Frame Generation (afmf-linux)`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` және 4 режимді `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP` үшін тірі өзара үйлесімділік тексерісі, 5 жылдам пресет, дискіге жазбай `steam-auto-run --dry-run` орындайтын **Resolved Effective Env** панелі (`Guard:` ескертулерімен), `Dry-Run Preview`, `Benchmarks` өту батырмасы және `Reset Profile`.
2. **Жүйе және телеметрия (System & Telemetry):** `steam-auto-run --doctor` нәтижелерін блоктамай көрсету, `scxctl get` / `sched_ext` күйі, орнатылған стек нұсқалары (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), шейдер кэшінің көлемі (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR нұсқа төмендеу ескертулері, GPU VRAM/жүктеме/температурасы, `tc -s qdisc` LAN (`10:`) және WAN (`20:`/root) өткізу қабілеті мен `av_delay`, сондай-ақ `vr-mode status`.
3. **Кітапхананы синхрондау (Library Sync):** Steam жұмыс күйінің қорғау баннері және бір басу арқылы `--report`, `--sanitize --dry-run`, `--sanitize` (Steam іске қосулы кезде бұғатталады) мен `--migrate-cachy-run`.
4. **Журналдар және қалпына келтіру (Logs & Recovery):** `last-launch.log` және `last-<APPID>.log` файлдарын қарау, `crash_hint` ескертулерін тексеру және бір басумен Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) қолдану.
5. **Бенчмарктар (Benchmarks):** `BENCH=1` кадр уақыты сынақтарының сүзгіленетін салыстырмалы кестесі (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR оркестрациясы (`vr-run`)

Steam ішінде VR ойындары үшін **Properties > General > Launch Options** өрісіне келесіні жазыңыз:

```text
vr-run %command%
```

- Мұраланған flatscreen баптауларын тазартады (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) және `DISABLE_AFMF=1` айқын экспорттайды.
- `MESA_VK_DEVICE_SELECT` арқылы ең үлкен VRAM-ы бар дискретті GPU-ды автоматты таңдайды және AMD GPU үшін `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` орнатады.
- WiVRn және xrizer OpenXR/OpenVR жолдарын динамикалық іздейді (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) және пайдаланушының нақты айнымалыларын өшірмей `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` пен `LD_LIBRARY_PATH` мәндерін баптайды.
- `vr-mode` орнатылған болса, `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` файлында (`flock` арқылы) `vr-mode on` / `vr-mode off` сессияларын санайды (`VR_AUTO_MODE=0` мұны өшіреді).
- `ananicy-cpp` күйін ескеретін сол жоспарлаушы тізбегін пайдаланады (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> тікелей `exec`).
- Қорытынды айнымалыларды кез келген уақытта `vr-run --dry-run` арқылы алдын ала көруге болады.

`steam-auto-run` SteamVR (`250820`) пен `-vr`/`--vr` іске қосуларын автоматты түрде айналып өтеді, ал `steam-auto-sync` VR ойындарына `vr-run %command%` параметрін автоматты тағайындап сақтайды.

---

## Кітапхананы синхрондау (`steam-auto-sync`) және Proton-CachyOS жаңарту

`localconfig.vdf` файлына жазбас бұрын Steam-ді толық жабыңыз:

```bash
steam-auto-sync --report              # Кітапхана мен shortcuts.vdf тек оқу аудиті
steam-auto-sync --print-library-paths # Табылған барлық Steam кітапханаларын көрсету
steam-auto-sync --dry-run             # Өзгерістерді алдын ала көру
steam-auto-sync                       # steam-auto-run / vr-run қосу
steam-auto-sync --sanitize --dry-run  # Ескі жалаушаларды тазалауды алдын ала көру
steam-auto-sync --sanitize            # Артық/ескірген жалаушаларды тазалау (бүркеншік: --clean)
steam-auto-sync --migrate-cachy-run   # Ескі cachy-run профильдерін көшіру
steam-auto-sync --remove              # steam-auto-run қабықшасын алып тастау
```

- Уақыт белгісі бар `localconfig.vdf.bak.*` сақтық көшірмелері `--keep-backups N` параметрімен автоматты тазартылады (әдепкі `10`; `0` барлығын сақтайды).
- Белгілі бір AppID мәндерін өткізіп жіберу үшін оларды `~/.config/steam-auto-profiler/ignore_appids.txt` файлына (әр жолға бірден, `#` түсініктемелері рұқсат етілген) жазыңыз.
- Автосинхрондаудың systemd бақылаушысы (`./install.sh --with-auto-sync` немесе `steam-auto-sync --install-systemd`) Steam манифесттері өзгергенде `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` командасын іске қосады.
- Proton-CachyOS SLR жаңартушысы (`steam-auto-proton-update`) компилятор арнасын таңдауды (`--toolchain gcc|llvm`), оны сақтауды (`--set-toolchain`, `proton-updater.conf` файлына) және үйлесімділік келісімін тексеруді (`--audit-contract`) қолдайды.

---

## CLI және профильдер анықтамалығы

### Командалар

| Мақсаты | Команда |
| --- | --- |
| Жүйе дайындығын тексеру | `steam-auto-run --doctor` (бүркеншік `--check-system`) |
| Ескірген кэш/күйді тазалау | `steam-auto-run --doctor --clean-stale` |
| Диагностикалық буманы экспорттау | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input орналасуын қайта қолдану | `steam-auto-run --reapply-input <APPID\|0>` |
| Басқару орталығын ашу (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` немесе `steam-auto-run --ui` |
| Ойынды тексеру (адам оқитын түрде) | `steam-auto-run --inspect APPID` |
| Ойынды тексеру (JSON) | `steam-auto-detect --inspect --json APPID` |
| Профильді интерактивті қайта баптау | `steam-auto-run --configure APPID` |
| Іске қосу ортасын алдын ала көру | `steam-auto-run --dry-run [--json] APPID` |
| Профиль мен қалпына келтіруді тазалау | `steam-auto-run --reset APPID` |
| Сақталған профильдер тізімі | `steam-auto-run --list-profiles` |
| Соңғы іске қосу журналын көрсету | `steam-auto-run --last-log [APPID]` |
| VR іске қосу ортасын алдын ала көру | `vr-run --dry-run` |
| Mesa/Steam шейдер кэшін тазалау | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS SLR жаңарту | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Желі көмекшісін тексеру (тек оқу) | `steam-net-boost status [IFACE]` |

### Сақталған `.env` профиль кілттері мен орта айнымалылары

Профиль файлдары `~/.config/steam-auto-profiler/profiles/<APPID>.env` мекенжайында сақталады және рұқсат етілген `KEY=VALUE` пішімін қабылдайды (қабықша командаларын алмастыру және белгісіз кілттер қауіпсіз елеусіз қалады):

| `.env` кілті | Орта айнымалысы | Әсері |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Нативті Wine Wayland орнына XWayland-ты мәжбүрлі пайдалану |
| `USE_FSR4=0` | `FSR4=0` | Драйвер деңгейіндегі FSR 4 жаңартуын өшіру (әдепкі `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Қосымша кадр генерациясы (төмен кідіріс үшін әдепкі `0`); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF және VRR шектеулерін өшіреді |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Қосымша `VK_LAYER_AFMF` кадр генерациясы (әдепкі `0`); `PROTON_VKD3D_LOWLATENCY` өшіреді, VRR шегін жартылайды, `MLFG=1` өзара болдырмайды |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler көпірі (AMD RDNA 3/4 `legacy-upscaler` кезінде авто `1`; античитте өшірулі) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | `vkBasalt` айқындауын қосу (`sharp-taa.conf` т.б.; FSR 4/OptiScaler белсенді болса өшеді; `594650` үшін Crytek/EAC ескертпесімен) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | `vkBasalt` пресеті (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Эксперименттік `VKD3D_CONFIG` жалаушалары мен `vkd3dbindlesstb` токенін өткізіп жіберу |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` арқылы сессиялық желі QoS қосу |
| `USE_SDL=1` | `SDL=1` | Нативті SDL / Steam Input эмуляциясына басымдық беру |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam Overlay үшін `LD_PRELOAD` сақтау |
| `USE_CEF_FIX=1` | `CEF=1` | CEF лаунчерлері үшін `--in-process-gpu` қосу |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Ескі ойындар үшін NTSync өшіру |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Терезе менеджерінің жиектерін өшіру |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Арнайы DXVK/VKD3D кадр шектеуі (`0` шектеуді өшіреді) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Монитор жиілігінен `-6%` қор қолдану (мыс., 240 Гц кезінде `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland астында перне тіркесімдерін бұғаттауға рұқсат беру (әдепкі `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` өшіреді) | Іске қосқанда KDE Plasma 6 HDR-ді автоқосып, шыққанда SDR-ге қайтару (Wayland-та әдепкі `1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA кезегі `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27 әдепкі `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Тек құлаққапқа арналған 3D дыбыс (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound` токені); колонкалар мен бинауралды ойындарда (`594650` CrySpatial) `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Қайта жазбайтын OpenAL Soft HRTF (`ALSOFT_CONF`, әдепкі `0`; `ALSOFT_DRIVERS=pipewire` сақталады) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 ығысуы мкс (әдепкі `150` жалпы, `200` жарыстық) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | `DXVK_CONFIG` ішіне өшірмей біріктірілетін мкс ығысуы |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` ішіне біріктірілетін CPU кадр қабаттасуы |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 моделін таңдау (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 нативті RADV `VK_AMD_anti_lag` (AMD жүйесінде әдепкі `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` кезінде әдепкі `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan бейне декодтау `RADV_EXPERIMENTAL=video_decode` (AMD жүйесінде әдепкі `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge стегі (античитсіз ойындарда әдепкі `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Қолмен қосылатын `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (әдепкі `0`) |
| — | `SAP_NO_CACHE=1` | Үш қабатты кэшті (`hw.env`, `audio.env`, `app-<APPID>.env`) айналып өту |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Барлық эксперименттік әдепкі мәндерді өшіру |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) бағыттауы |
| — | `BENCH=1`, `BENCH_DURATION=60` | Жасырын MangoHud CSV бенчмаркін іске қосып, JSON қорытындысын сақтау |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Әдепкі тыныш іске қосу (`NO_GUI=1`); `FORCE_GUI=1` немесе `NO_GUI=0` диалог ашады |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD индикатор айнымалыларын экспорттау |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` қосу / `prime-run` арқылы іске қосу |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID мәндерін анықтау |

### Тек құлаққапқа арналған 3D кеңістіктік дыбыс және PipeWire виртуалды түйіндері

- **Саясат:** `steam-auto-profiler` Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` токені) мүмкіндігін **тек** құлаққап/гарнитура шығыстарында қосады. Колонкалар әрдайым `0` болып қалады.
- **Виртуалды PEQ / filter-chain белгілеуі:** `winepipewire.drv` PipeWire түйінінен `device.form-factor` мәнін тікелей оқиды. Виртуалды құлаққап түйінінің `capture.props` бөліміне келесі метадеректерді қосып, `systemctl --user restart pipewire pipewire-pulse wireplumber` орындаңыз:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Егер көрсетілмесе, `steam-auto-detect` `filter-chain` (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`) арқылы бастапқы құрылғыны өзі табады, ал `steam-auto-run --doctor` `[INFO]` кеңесін көрсетеді.
- **Қос HRTF жоқ:** Steam Audio / Windows Sonic үстіне сыртқы PipeWire SOFA сүзгілерін қоймаңыз және кіріктірілген бинауралды дыбысы бар ойындарда (`594650` CrySpatial) `USE_SPATIAL_SOUND=0` қалдырыңыз. Параметрлік эквалайзер (PEQ) HRTF-пен қайшы келмейді.

---

## Lutris, Heroic, Faugus және UMU

- **Lutris:** кеңейтілген баптауларды қосыңыз, `proton-cachyos-slr` (немесе өз Proton жинағыңызды) таңдаңыз, Lutris runtime-ды өшіріңіз, жүйелік кітапханаларға басымдық беріңіз және команда префиксі ретінде `steam-auto-run` көрсетіңіз.
- **Heroic / Faugus:** `proton-cachyos-slr` таңдап, қабықша / команда префиксі ретінде `steam-auto-run` қосыңыз.
- **UMU / Protonfixes:** қажет болғанда `PROTON_VERB=waitforexitandrun` және `GAMEID=umu-<appid>` экспорттаңыз.

---

## Ақаулықтарды жою

- **Wayland немесе DX12 кезінде жылдам құлау:** `steam-auto-ui` ішінде **Logs & Recovery** ашыңыз (немесе `steam-auto-run --last-log APPID` орындаңыз) да Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) қолданыңыз, не `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` арқылы іске қосыңыз.
- **Античиті бар ойындар іске қосылмайды:** `proton-cachyos-slr` (Steam Linux Runtime) пайдаланыңыз және EAC v2, `/dev/ntsync` пен `vm.max_map_count` күйін тексеру үшін `steam-auto-run --doctor` орындаңыз.
- **Steam іске қосу параметрлерін қайтарып тастайды:** `steam-auto-sync` немесе `steam-auto-sync --sanitize` орындамас бұрын Steam-ді толық жабыңыз.
- **Wayland жүйесіндегі Steam Overlay:** әдепкі бойынша `LD_PRELOAD` таза қалады; Valve оверлейі қажет болса ойынға `KEEP_OVERLAY=1` қойыңыз (`XWAYLAND=1` тек қолмен шегініс). Көп сатылы лаунчерлердің қалыпты `SIGTERM` (`exit_code=143`) шығуы жалған апаттық режимді іске қоспайды.
- **VRR шектеуі қате немесе жоқ:** `VRR_CAP=<fps>` мәнін нақты көрсетіңіз, өшіру үшін `VRR_CAP=0`, ал `-6%` қор үшін `VRR_MINUS_MARGIN=1` қойыңыз. Gamescope ішінде DXVK/VKD3D шектеулері тек `VRR_CAP` нақты берілгенде ғана экспортталады.
- **Желі QoS тексерісі:** `steam-net-boost status` орындаңыз (артықшылықсыз, тек оқу). Автоматты сессиялық QoS қажет болса, `./install.sh --with-net-boost` арқылы жүйелік көмекшіні орнатыңыз.

---

Сондай-ақ [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) және барлық 27 тілдегі нұсқаулықтар үшін [i18n Index](../README.md) бетін қараңыз.
