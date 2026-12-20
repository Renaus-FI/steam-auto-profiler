# Steam Auto-Profiler — Օգտատիրոջ ուղեցույց

> [English User Guide](../../USER_GUIDE.md) · [i18n Index](../README.md)

Այս ուղեցույցն ընդգրկում է **Steam Auto-Profiler v2.7.0**-ի ամբողջական տեղադրումը, սովորական էկրանի (flatscreen) և VR խաղերի անաղմուկ ավտոմատ գործարկումը Steam-ի պաշտոնական գործարկիչում, բնիկ Wayland + PipeWire սեսիայի ինտեգրումը, `steam-auto-ui` կառավարման կենտրոնը, գրադարանի համաժամեցումը (`localconfig.vdf`), արտադրողականության չափումը, Steam Controller 2026 Wayland+HDR երթուղավորումը, նվազագույն ուշացման (Low-Latency-First) լռելյայն կարգավորումները (ըստ ցանկության `MLFG=1` / `AFMF=1`), `share/rules.json` հայտարարագրային ռեեստրը, 3-շերտ ինքնաթարմացվող քեշը (`SAP_NO_CACHE=1`), միայն ականջակալների համար 3D տարածական աուդիոն, RDNA 4 կայունության պաշտպանությունները, կարգավորված `dls:cas` `vkBasalt` նախադրումները, Proton-CachyOS `-llvm` գործիքաշարի ալիքը, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale` գործիքները, Auto-OptiScaler-ը, ավտոմատ KDE Plasma 6 HDR-ը, 3-փուլ ինքնավերականգնումը, Mesa շեյդերների քեշի ավտոմատ մաքրումը, `CONSERVATIVE=1` անջատումը և անսարքությունների վերացումը։

Steam Auto-Profiler-ը Linux-ի համար նախատեսված թեթև Bash/Python գործարկիչ և կառավարման կենտրոն է, որը ստուգում է Steam AppID-ն (կամ ոչ Steam դյուրանցումը), կիրառում է համատեքստից կախված պրոֆիլ՝ դրայվերի, մասշտաբավորման (upscaler) և հակախաբեության (anti-cheat) խիստ պաշտպանիչ մեխանիզմներով, և գործարկում խաղի առկա հրամանը։ Այն երբեք չի ներառում կամ ներարկում երրորդ կողմի Proton միջավայր։

---

## Պահանջներ

- Linux աշխատասեղանի սեսիա (KDE Plasma 6 / Wayland, GNOME, wlroots կամ X11), Bash 5+, Python 3.10+, Steam և համակարգային հիմնական գործիքներ։
- Կամընտրական բնիկ կառավարման կենտրոնի GUI՝ `PyQt6` կամ `PySide6` (բացակայության դեպքում ավտոմատ կերպով անցնում է առանց արտաքին կախվածությունների ստանդարտ գրադարանի `curses` TUI-ին)։
- Կամընտրական նախագործարկման ստուգաթերթի երկխոսության պատուհաններ՝ `kdialog` կամ `zenity`։
- Կամընտրական անաղմուկ կադրերի ժամանակի (frametime) չափում՝ `mangohud`։
- Կամընտրական սեսիայի ցանցային օգնական՝ `tc`, `ip` և `ethtool` (`sudo`-ն անհրաժեշտ է միայն `--with-net-boost` տեղադրման ժամանակ)։

---

## Տեղադրում և թարմացումներ

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh`-ը բոլոր ութ գործարկվող ֆայլերը (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` և `steam-auto-proton-update`) պատճենում է `~/.local/bin` պանակում, տեղադրում է ընդհանուր հայտարարագրային ռեեստրը՝ `share/rules.json`, որպես `~/.local/share/steam-auto-profiler/rules.json`, տեղադրում աշխատասեղանի դյուրանցումը (`~/.local/share/applications/steam-auto-profiler.desktop`), ստեղծում `~/.config/steam-auto-profiler/profiles` պանակը և ավելացնում բոլոր վեց աղմուկի մաքրմամբ (denoised) `dls:cas` vkBasalt նախադրումները (`sharp-taa.conf` / `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`՝ `depthCapture = off`, `enableOnLaunch = True` և լռելյայն `VKBASALT_TOGGLE_KEY=Pause` կարգավորումներով)։ Համոզվեք, որ `~/.local/bin`-ը ներառված է `PATH`-ում։

Տեղադրման լրացուցիչ դրոշակները կարելի է համադրել․

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`․ տեղադրում է `/usr/local/bin/steam-net-boost`-ը (ինչպես նաև մյուս սկրիպտների համակարգային պատճենները), `/usr/local/share/steam-auto-profiler/rules.json`-ը և նեղ սահմանափակված առանց գաղտնաբառի sudoers կանոն `steam-net-boost`-ի համար։
- `--compat-cachy-run`․ հեռացնում է հնացած `/usr/local/bin/cachy-run.bak`-ը և տեղադրում `/usr/local/bin/cachy-run` ուղղորդող shim դեպի `steam-auto-run`։
- `--with-auto-sync` (`--enable-auto-sync`)․ տեղադրում և միացնում է օգտատիրոջ systemd `steam-auto-profiler-sync.path` դիտորդը և համապատասխան մեկանգամյա ծառայությունը բոլոր հայտնաբերված Steam գրադարանների համար։
- `--with-proton-updater`․ տեղադրում և միացնում է օգտատիրոջ systemd `steam-auto-proton-update.timer` ամենօրյա թարմացնողը Proton-CachyOS SLR (`gcc` կամ փորձարարական `--toolchain llvm`) հավաքումների համար։
- `--with-steam-controller`․ տեղադրում է `/etc/udev/rules.d/61-steam-controller-2026.rules` կանոնները Steam Controller 2026 (`Triton`/`Proteus`) և Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) սարքերի համար՝ `ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` իրավունքներով, `ID_MM_DEVICE_IGNORE=1` (`ModemManager` անտեսում) և USB ընտրովի քնեցման անջատմամբ (`power/control=on`, `power/autosuspend=-1`)։
- `--with-mesa-hook`․ տեղադրում է `/usr/local/bin/steam-auto-clean-shaders`-ը և `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` կեռիկը, որը գործարկվում է `mesa`, `mesa-git`, `lib32-mesa` և `lib32-mesa-git` փաթեթների `Upgrade` գործողության ժամանակ և ավտոմատ մաքրում է հին շեյդերների քեշերը։
- `--with-completions`․ տեղադրում է `bash`, `zsh` և `fish` ավտոլրացումները բոլոր ութ հրամանների համար XDG օգտատիրոջ պանակներում (կամ `/usr/share/...`՝ `--system`-ի հետ)։
- `--with-man`․ տեղադրում է `man(1)` էջերը բոլոր ութ հրամանների համար `~/.local/share/man/man1/` պանակում (կամ `/usr/share/man/man1/`՝ `--system`-ի հետ)։
- `--system`․ կամընտրական ավտոլրացումներն ու man էջերը տեղադրում է համակարգային `/usr/share/...` պանակներում՝ օգտատիրոջ XDG պանակների փոխարեն։
- `--uninstall`․ հեռացնում է տեղադրված գործարկվող ֆայլերը, `rules.json`-ը, աշխատասեղանի դյուրանցումը, ավտոլրացումները/man էջերը, ցանցային օգնականը/sudoers կանոնը, Steam Controller udev կանոնները, Mesa pacman hook-ը, համատեղելիության shim-ը և օգտատիրոջ systemd միավորները։

Առկա տարբերակը թարմացնելու համար․

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Ստուգեք համակարգի պատրաստվածությունը խաղերը համաժամեցնելուց առաջ․

```bash
steam-auto-run --doctor
```

---

## Գործարկման ամբողջական խողովակաշար

1. **AppID-ի որոշում․** Հերթականությամբ ստուգում է `SteamAppId`, `STEAM_COMPAT_APP_ID`, ապա `GAMEID` փոփոխականները (հեռացնելով `umu-` նախածանցը Lutris/Heroic/UMU-ի համար)։
2. **Գրադարանի և դյուրանցումների հայտնաբերում․** `steam-auto-detect`-ը որոնում է Steam-ի արմատային և լրացուցիչ գրադարանները `libraryfolders.vdf`-ում, կարդում է `appmanifest_<APPID>.acf`-ը կամ միայն ընթերցման ռեժիմով դիմում է երկուական `userdata/*/config/shortcuts.vdf` ֆայլին, այնուհետև կատարում է մեկ անցումով `find` մինչև 10 մակարդակ խորությամբ (բացառելով `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` պանակները)։
3. **Հինգ մակարդակի դասակարգման առաջնահերթություն․**
   - **1. `competitive-anticheat`․** Հայտնի մրցակցային AppID կամ հայտնաբերված հակախաբեության համակարգ (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE և այլն)։ Անջատում է OptiScaler-ը, MLFG-ն, vkBasalt-ը և ասինխրոն DXVK-ն, միացնում է ցածր ուշացման ռեժիմը և սեսիայի ցանցային QoS-ը։
   - **2. `vr`․** Հայտնաբերված `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` կամ `vr-run`/`-vr` դյուրանցման դրոշակներ։ Արտահանում է `AUTO_IS_VR=1`։
   - **3. `native-fsr4` / `native-fsr`․** Մոդուլային FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`)։ Միացնում է դրայվերի մակարդակի FSR 4 թարմացումը (`PROTON_FSR4_UPGRADE=1` կամ `PROTON_FSR4_RDNA3_UPGRADE=1` AMD RDNA 3-ի վրա)։
   - **4. `legacy-upscaler`․** Հին DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) կամ FSR 2/3.0 DLL-ներ։ Նշում է `AUTO_OPTISCALER=1` և սահմանում `AUTO_UPSCALER_INFO` ուղղորդիչ տեղեկությունը։
   - **5. `standard`․** Անվտանգ բնիկ Wine Wayland + ցածր ուշացման VRR պրոֆիլ։
4. **VRR թարմացման հաճախականության սահմանափակում․** Բացահայտ սահմանված `VRR_CAP=<fps>` արժեքը միշտ գերակայում է (`VRR_CAP=0`-ը անջատում է սահմանափակումը)։ Հակառակ դեպքում ակտիվ էկրանի թարմացման հաճախականությունը որոշվում է `kscreen-doctor` (KDE Plasma 6-ի ակտիվ `*` ռեժիմ կամ ավանդական `Hz`), `wlr-randr` կամ `xrandr` գործիքներով և լռելյայն կիրառվում է 1:1 հարաբերակցությամբ (`240 FPS`՝ 240 Հց էկրանին)։ Միացրեք `VRR_MINUS_MARGIN=1`-ը՝ լրացուցիչ `-6%` VRR անվտանգության պաշար կիրառելու համար (`hz * 94 / 100`, օրինակ՝ `225 FPS`՝ 240 Հց-ի դեպքում)։ Gamescope սեսիաներում DXVK/VKD3D սահմանափակումները բաց են թողնվում, եթե `VRR_CAP`-ը բացահայտ նշված չէ։
5. **Փոխադարձ բացառման պաշտպանիչ կանոններ և Low-Latency-First մատրիցա (`v2.7.0`)․**
   - **FSR 4 / OptiScaler + vkBasalt․** `ENABLE_VKBASALT=0`-ը պարտադրվում է ամեն անգամ, երբ ակտիվ է `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` կամ `USE_OPTISCALER=1` (կանխում է կրկնակի սրացումը և HDR10-ի կտրատումը)։
   - **MLFG / AFMF + ցածր ուշացում / VRR սահմանափակումներ․** Լռելյայն կադրերի գեներացիան անջատված է (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`), որպեսզի `PROTON_DXVK_LOWLATENCY=1` և `PROTON_VKD3D_LOWLATENCY=1` ռեժիմները մնան ակտիվ (`VKD3D_LOW_LATENCY_OFFSET=150` ընդհանուր, `200` մրցակցային խաղերում, ինչպես նաև `DXVK_CONFIG`-ի չվերագրանցող միաձուլում `DXVK_LOW_LATENCY_OFFSET`-ի և `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`-ի համար)։ Ըստ ցանկության `MLFG=1` (`USE_MLFG=1`) միացնելիս արտահանվում են `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, մաքրվում են `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` և `DXVK_FRAME_PACE` փոփոխականները, իսկ AMD RDNA 3-ում արտահանվում է `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`։ Ըստ ցանկության `AFMF=1` (`USE_AFMF=1`) միացնելիս (միայն ոչ հակախաբեության և ոչ VR խաղերում) արտահանվում են `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (և `AFMF_GAMESCOPE=1` Gamescope-ում), անջատվում է `PROTON_VKD3D_LOWLATENCY`-ն, կադրերի սահմանաչափը կիսվում է մինչև `floor(VRR_CAP / 2)` (օր.՝ `120 FPS`՝ 240 Հց-ում), և այն փոխադարձ բացառում է `MLFG=1`-ը։ `DISABLE_AFMF=1`-ը կոշտ արգելափակված է `competitive-anticheat`, `AppID 594650`, `vr` և `vr-run` դեպքերում։ Երբ `USE_MLFG=0` է և VRR սահմանափակումը միացված է, արտահանվում է `DXVK_FRAME_PACE=low-latency-vrr`։
   - **Ընդհանուր `share/rules.json` ռեեստր և 3-շերտ ինքնաթարմացվող քեշ․** GPU PCI ID-ները, հակախաբեության AppID-ները, հնացած/կառավարվող Proton փոփոխականների ցանկերը, vkBasalt նախադրումների անունները և առանձին AppID պաշտպանությունները պահվում են `share/rules.json`-ում (`~/.local/share/steam-auto-profiler/rules.json`)։ `steam-auto-detect`-ը պահպանում է ինքնաթարմացվող 3-շերտ քեշ (`hw.env`, `audio.env`, `app-<APPID>.env`), որը կարելի է շրջանցել `SAP_NO_CACHE=1` փոփոխականով։
   - **AMD RADV / Mesa 27.0 և RDNA 4 դրայվերի լռելյայններ․** RDNA 4 / Mesa 27-ի վրա `USE_TRANSFER_QUEUE=0` է լռելյայն (ըստ ցանկության `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`; RDNA 3-ում `1` է ոչ UE/ոչ Godot խաղերի համար), `USE_NATIVE_ANTILAG=1` (AMD, երբ `USE_MLFG=0`՝ բնիկ `VK_AMD_anti_lag`՝ `ENABLE_LAYER_MESA_ANTI_LAG=0`-ով), `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`)։ Փորձարարական RDNA 4 հաշվողական դրոշակները (`hic,bfloat16,msrtss`) հասանելի են միայն `RADV_EXP_COMPUTE=1`-ով։
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`)․** Լռելյայն ակտիվ է ոչ հակախաբեության Proton խաղերում (բացի պաշտպանված խաղերից և բնիկ Linux-ից)՝ արտահանելով `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`, `PROTON_FSR4_UPGRADE=1` (`PROTON_FSR4_RDNA3_UPGRADE=1` RDNA 3-ում՝ `PROTON_FSR4_MODEL`/`FSR4_MODEL` ընտրանքով՝ `fp8`, `int8`, `int8_lite`, `int8_rdna2`, որն ավտոմատ հանում է հակասող `wmma_rdna3_workaround`-ը `#364`-ի համաձայն), `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) և `WAYLANDDRV_RAWINPUT=1` (միայն երբ `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` և Steam Controller ռեժիմը `off` է)։ Հին Vulkan <1.3 GPU-ները ավտոմատ ընտրում են `PROTON_DXVK_SAREK=1` (`dxvksarek`)։ THE FINALS (`2073850`) խաղն ունի տարբերակի վրա հիմնված XWayland պաշտպանություն Proton-CachyOS `11.0-20261203`/`20261204`-ի համար (`#369`)։
   - **Reflex -> Anti-Lag 2 շերտ (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`)․** Լռելյայն անջատված է (`LOW_LATENCY_LAYER=0`) RDNA 4-ում (`Korthos-Software/low_latency_layer#39`) և ամեն անգամ, երբ ակտիվ է `PROTON_VKD3D_LOWLATENCY=1`։ Կոշտ արգելափակված է `MLFG=1`, `competitive-anticheat` և բնիկ Linux խաղերում։
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`)․** Ավտոմատ միացնում է `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) AMD RDNA 3/4 `legacy-upscaler` խաղերում (փոխադարձ բացառում է `USE_AFMF=1`-ը)։ Արգելափակված է `competitive-anticheat`, `594650`, `2483190`, `548430` և բնիկ Linux խաղերում։ Անջատում՝ `OPTISCALER=0` կամ `CONSERVATIVE=1`։
   - **Unreal Engine 4/5 և RDNA 4 կայունության պաշտպանություններ (`AUTO_ENGINE_UE=1`)․** UE4/UE5 խաղերում լռելյայն պահում է `USE_TRANSFER_QUEUE=0` և `USE_BLEEDING_EDGE=0` և պաշտպանում է Forza Horizon 6 (`2483190`) ու Deep Rock Galactic (`548430`) խաղերը RDNA 4 compute-ring կախումներից։
   - **Hunt: Showdown 1896 (`AppID 594650`) պաշտպանություն․** Պարտադրում է `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1` և `USE_SPATIAL_SOUND=0` (ներկառուցված CrySpatial բինաուրալ աուդիոյի պատճառով)։ `SHARPEN=1` սրացումը կարելի է միացնել ըստ ցանկության՝ հաշվի առնելով Crytek/EAC-ի վերաբերյալ զգուշացումը (որոշ anti-cheat կանոններ կարող են անտեսել կամ արգելել արտաքին Vulkan շերտերը)։ `--doctor`-ը և `steam-auto-ui`-ն ստուգում են `config.vdf`-ում `Proton 11.0-2` կամ `Proton Hotfix` տարբերակը։
   - **Steam Controller 2026 և Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`)․** `auto` (լռելյայն) ռեժիմը հայտնաբերում է `28de:{1302,1303,1304,1305,1005,1007}` սարքերը USB/hidraw-ով (ներառյալ BLE) և ընտրում է `wayland-hdr` Wayland-ում (կամ `xwayland` X11-ում)։ `wayland-hdr`-ը պահպանում է բնիկ Wayland + HDR10 (`PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`), գործարկում է `steam steam://forceinputappid/<APPID>` (~3վ + ~8վ հաստատում) և `udevadm` վերամիացման դիտարկիչը, իսկ ելքի ժամանակ վերականգնում է `steam://forceinputappid/413080`, ապա `0`։ `off` (`0`) ռեժիմն անջատում է միջամտությունը։
   - **Ժամանակակից DX12 + Safe DX12 և `environment.d` բեռնում․** AMD-ում արտահանում է `PROTON_NATIVE_AGS=1` և `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (`USE_SAFEDX12=0`), կամ `VKD3D_CONFIG=dxr12` (`SAFEDX12=1`)։ Կարդում է անվտանգ բանալիներ `$XDG_CONFIG_HOME/environment.d/*.conf`-ից (`Caller Env > Per-Game .env > environment.d > Smart Defaults` առաջնահերթությամբ), միացնում է դինամիկ `PROTON_DISCORD_BRIDGE=1` (Discord/Vesktop/Equibop; `SAP_DISCORD_IPC=0|1`), լռելյայն գործարկում է առանց երկխոսության պատուհանների (`NO_GUI=1`; բացելու համար՝ `FORCE_GUI=1`) և `USE_XWAYLAND=1` ռեժիմում արտահանում է `SDL_VIDEODRIVER=x11` և `SDL_VIDEO_DRIVER=x11`։
6. **Compat-տոկենների քարտեզագրում և հնացած փոփոխականների մաքրում․** Կառավարվող գործառույթները առանց օգտատիրոջ առկա արժեքները ջնջելու ավելացվում են `PROTON_ADD_CONFIG` և `STEAM_COMPAT_CONFIG` փոփոխականներում՝ `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`։ `share/rules.json`-ում (`retired_proton_vars`) թվարկված հնացած Proton/Wine փոփոխականները ավտոմատ մաքրվում են գործարկման ժամանակ և հեռացվում `steam-auto-sync --sanitize`-ով։
7. **Ավտոմատ KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` լռելյայն Wayland-ում)․** Երբ միացված է ոչ XWayland և ոչ Gamescope սեսիայում՝ `kscreen-doctor`-ի առկայությամբ և `DXVK_HDR=1` (կամ `USE_HDR=1`) արժեքով, ստուգում է հիմնական ակտիվ էկրանը `kscreen-doctor -o`-ով․ եթե HDR-ն անջատված է, միացնում է այն գործարկումից առաջ և վերականգնում SDR-ը `EXIT`/`INT`/`TERM` թակարդում։ Անջատում՝ `AUTO_HDR_SWITCH=0` կամ `DXVK_NO_HDR=1`։
8. **Անաղմուկ կադրերի ժամանակի չափում (`BENCH=1`)․** Գործարկում է MangoHud-ը թաքնված CSV ռեժիմում (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), խաղի ավարտից հետո վերլուծում է կադրերի ժամանակները, ավելացնում `Avg FPS`, `1% Low FPS` և `P99 (ms)` ցուցանիշները `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` ֆայլում և հեռացնում ժամանակավոր CSV ֆայլերը։
9. **Անաղմուկ 3-փուլ ինքնավերականգնում վթարներից հետո․** Հայտնաբերում է արագ/հետաձգված վթարները (`< 60s` ոչ զրոյական ելք, կարգավորելի `SAP_CRASH_THRESHOLD_SEC`-ով), ինչպես նաև միջուկի `amdgpu` GPU կախումները (`journalctl`), Wine/Proton segfault-երը (`coredumpctl`) և `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` ստորագրությունները (նույնիսկ երբ Steam wrapper-ը վերադարձնում է `exit_code=0`)․
   - **Ձախողում 1 -> Փուլ 1 (`SAFE_LAYERS`)․** Եթե ակտիվ էին փորձարարական շերտերը (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), պահպանում է դրանց `=0` արժեքները, մաքրում է խաղի շեյդերների քեշերը (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) և գրանցում `RECOVERY_STAGE=1` (`$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`)։
   - **Ձախողում 2 -> Փուլ 2 (`CONSERVATIVE_XWAYLAND`)․** Անցնում է `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`)։
   - **Ձախողում 3+ -> Փուլ 3 (`SAFE_BASELINE`)․** Պահպանում է `USE_SAFE_BASELINE=1` և մաքրում կամընտրական Proton/DXVK/VKD3D վերասահմանումները (`RECOVERY_STAGE=3`)։
   - Հաջող սեսիայից հետո (`>= 120s`, `exit_code=0`, առանց վթարի նշանների) հաշվիչը զրոյացվում է՝ պահպանելով աշխատող `.env` պրոֆիլը։ Վերականգնման վիճակի ֆայլերը ավտոմատ կերպով հնանում և արխիվացվում են `recovery-archive/` պանակում Proton-ի կամ Mesa-ի թարմացումից հետո կամ >30 օր անց։ Ամբողջական զրոյացման համար օգտագործեք `steam-auto-run --reset <APPID>`։
10. **Պլանավորիչի և ցանցի կենսացիկլ․** Աշխատում է `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (միայն երբ `ananicy-cpp.service`-ն ակտիվ չէ) -> ուղիղ գործարկում շղթայով, կամընտրական `PRIME=1` (`prime-run`) աջակցությամբ։ Եթե `USE_NET_OPT=1`, `steam-net-boost`-ը կատարում է `on`/`off` անցում `flock` կողպմամբ՝ պահպանելով CAKE և HTB հիերարխիաները։

---

## Միասնական կառավարման կենտրոն (`steam-auto-ui`)

Գործարկեք `steam-auto-ui`-ը աշխատասեղանի հավելվածների ընտրացանկից, `steam-auto-run --ui` հրամանով կամ ուղիղ․

```bash
steam-auto-ui                 # Ավտոմատ ընտրում է Qt6 GUI (PyQt6/PySide6) կամ curses TUI
steam-auto-ui --gui           # Պարտադրել բնիկ Qt6 GUI պատուհան
steam-auto-ui --tui           # Պարտադրել ստանդարտ գրադարանի curses TUI (աշխատում է SSH-ով)
steam-auto-ui --lang hy       # Գործարկել ընտրված UI լեզվով (աջակցվում է 27 լեզու)
steam-auto-ui --check         # Կատարել առանց էկրանի ինքնաստուգում (տպում է JSON ախտորոշում)
```

`steam-auto-ui`-ն ավտոմատ կերպով հայտնաբերում է համակարգի լոկալը `LC_ALL` / `LC_MESSAGES` / `LANG` փոփոխականներից և ապահովում է լեզվի ակնթարթային ընտրիչ Qt6 GUI-ում (և `L` ստեղնը `curses` TUI-ում)՝ բոլոր 27 լեզուների միջև առանց վերագործարկման անցնելու համար։

### Հինգ համաժամեցված դիտումներ

1. **Games & Profiles․** Steam խաղերի և միայն ընթերցման ոչ Steam `shortcuts.vdf` գրառումների զտվող աղյուսակ (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Upscaler SDK նշան (`AUTO_UPSCALER_INFO`), խելացի լռելյայնների նախալրացում և փոխադարձ բացառման կենդանի ստուգում բոլոր 18 պրոֆիլի կառավարման տարրերի վրա (ներառյալ `AFMF`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `game-performance` և Steam Controller 2026-ի 4 ռեժիմները) + `VRR_CAP`, 5 արագ նախադրում (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), **Resolved Effective Env** կենդանի նախադիտում, `Dry-Run Preview`, `Benchmarks` անցման կոճակ և `Reset Profile`։
2. **System & Telemetry․** Անարգել կենդանի ցուցադրում՝ `steam-auto-run --doctor`, `scxctl get` / `sched_ext` վիճակ, տեղադրված բաղադրիչների տարբերակներ (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), շեյդերների քեշի ծավալ, `/var/log/pacman.log` git/AUR տարբերակի իջեցման զգուշացումներ, GPU VRAM/ծանրաբեռնվածություն/ջերմաստիճան, `tc -s qdisc` LAN (`10:`) և WAN (`20:`/root) թողունակություն ու `av_delay`, ինչպես նաև `vr-mode status`։
3. **Library Sync․** Steam-ի գործարկված լինելու կենդանի պաշտպանիչ զգուշացում, ինչպես նաև մեկ սեղմումով `--report`, `--sanitize --dry-run`, `--sanitize` (մերժվում է, քանի դեռ Steam-ն աշխատում է) և `--migrate-cachy-run`։
4. **Logs & Recovery․** Դիտեք `last-launch.log` և `last-<APPID>.log` մատյանները, ստուգեք `crash_hint` ահազանգերը և մեկ սեղմումով կիրառեք Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`)։
5. **Benchmarks․** `BENCH=1` կադրերի ժամանակի թեստերի զտվող համեմատական աղյուսակ (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`)։

---

## VR կազմակերպում (`vr-run`)

VR խաղերի համար Steam-ում **Հատկություններ > Ընդհանուր > Գործարկման ընտրանքներ** դաշտում սահմանեք․

```text
vr-run %command%
```

- Մաքրում է ժառանգված flatscreen վերասահմանումները (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) և բացահայտ արտահանում է `DISABLE_AFMF=1`։
- Ավտոմատ ընտրում է ամենամեծ VRAM-ով առանձին (discrete) GPU-ն՝ `MESA_VK_DEVICE_SELECT`-ով, և AMD GPU-ների վրա սահմանում է `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`։
- Դինամիկորեն հայտնաբերում է WiVRn և xrizer OpenXR/OpenVR ուղիները (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) և կարգավորում է `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` և `LD_LIBRARY_PATH`՝ չվերագրանցելով օգտատիրոջ բացահայտ կարգավորումները։
- Կատարում է `vr-mode on` / `vr-mode off` հղումների հաշվարկ `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` ֆայլում (`flock`-ով), երբ տեղադրված է `vr-mode` (`VR_AUTO_MODE=0`-ը անջատում է այն)։
- Աշխատում է նույն `ananicy-cpp`-ն հաշվի առնող պլանավորիչի շղթայով (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> ուղիղ `exec`) և աջակցում է `vr-run --dry-run` նախադիտումը։

`steam-auto-run`-ը ավտոմատ կերպով շրջանցում է SteamVR-ը (`250820`) և `-vr`/`--vr` գործարկումները, իսկ `steam-auto-sync`-ը ավտոմատ նշանակում և պահպանում է `vr-run %command%`-ը VR խաղերի համար։

---

## Steam գրադարանի համաժամեցում (`steam-auto-sync`)

Ամբողջությամբ փակեք Steam-ը նախքան `localconfig.vdf`-ում փոփոխություններ գրելը․

```bash
steam-auto-sync --report              # Միայն ընթերցման աուդիտ՝ գրադարան + shortcuts.vdf
steam-auto-sync --print-library-paths # Ցույց տալ հայտնաբերված բոլոր Steam գրադարանները
steam-auto-sync --dry-run             # Նախադիտել փոփոխությունները
steam-auto-sync                       # Ներդնել steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Նախադիտել հին դրոշակների մաքրումը
steam-auto-sync --sanitize            # Մաքրել խառը/որբ և հնացած դրոշակները (հոմանիշ՝ --clean)
steam-auto-sync --migrate-cachy-run   # Տեղափոխել հին cachy-run պրոֆիլները
steam-auto-sync --remove              # Հեռացնել steam-auto-run փաթաթիչը
```

- Ժամանակային դրոշմով `localconfig.vdf.bak.*` պահուստային պատճենները ավտոմատ մաքրվում են `--keep-backups N` պարամետրով (լռելյայն՝ `10`, `0`-ը պահում է բոլորը)։
- Որոշակի AppID-ներ բացառելու համար թվարկեք դրանք (յուրաքանչյուր տողում մեկը, `#` մեկնաբանությունները թույլատրվում են) `~/.config/steam-auto-profiler/ignore_appids.txt` ֆայլում։
- Systemd auto-sync դիտորդը (`./install.sh --with-auto-sync` կամ `steam-auto-sync --install-systemd`) գործարկում է `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`, երբ Steam-ի մանիֆեստները փոխվում են։

---

## CLI և պրոֆիլների տեղեկատու

### Հրամաններ

| Նպատակ | Հրաման |
| --- | --- |
| Համակարգի պատրաստվածության ստուգում | `steam-auto-run --doctor` (հոմանիշ՝ `--check-system`) |
| Մաքրել հնացած վիճակներն ու քեշերը | `steam-auto-run --doctor --clean-stale` |
| Արտահանել ախտորոշիչ փաթեթ | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Կրկին կիրառել Steam Input դասավորությունը | `steam-auto-run --reapply-input <APPID\|0>` |
| Գործարկել կառավարման կենտրոնը (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` կամ `steam-auto-run --ui` |
| Ստուգել խաղը (ընթեռնելի ձևաչափ) | `steam-auto-run --inspect APPID` |
| Ստուգել խաղը (JSON) | `steam-auto-detect --inspect --json APPID` |
| Ինտերակտիվ վերակարգավորել պրոֆիլը | `steam-auto-run --configure APPID` |
| Նախադիտել գործարկման միջավայրը (տեքստ / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Վերակայել պահպանված պրոֆիլը | `steam-auto-run --reset APPID` |
| Ցուցակագրել պահպանված պրոֆիլները | `steam-auto-run --list-profiles` |
| Ցույց տալ վերջին գործարկման մատյանը | `steam-auto-run --last-log [APPID]` |
| Նախադիտել VR գործարկման միջավայրը | `vr-run --dry-run` |
| Մաքրել Mesa/Steam շեյդերների քեշերը | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Թարմացնել Proton-CachyOS SLR-ը | `steam-auto-proton-update --toolchain gcc\|llvm` (`--set-toolchain`, `--audit-contract`) |
| Ստուգել ցանցային օգնականը (միայն ընթերցում) | `steam-net-boost status [IFACE]` |

### Պահպանված `.env` պրոֆիլի բանալիներ և միջավայրի վերասահմանումներ

Պրոֆիլի ֆայլերը պահվում են `~/.config/steam-auto-profiler/profiles/<APPID>.env` հասցեում և ընդունում են թույլատրված ցանկով `KEY=VALUE` ձևաչափ (shell հրամանների փոխարինումները և անհայտ բանալիներն անվտանգ կերպով անտեսվում են)․

| `.env` բանալի | Միջավայրի վերասահմանում | Ազդեցություն |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Պարտադրել XWayland՝ բնիկ Wine Wayland-ի փոխարեն |
| `USE_FSR4=0` | `FSR4=0` | Անջատել դրայվերի մակարդակի FSR 4 թարմացումը (լռելյայն՝ `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Ըստ ցանկության կադրերի գեներացիա (լռելյայն՝ `0`՝ նվազագույն ուշացման համար)․ անջատում է `PROTON_VKD3D_LOWLATENCY`-ն, Anti-Lag-ը, AFMF-ը և VRR սահմանափակումները |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Ըստ ցանկության `VK_LAYER_AFMF` (լռելյայն՝ `0`)․ անջատում է `PROTON_VKD3D_LOWLATENCY`-ն, կիսում է VRR սահմանաչափը, բացառում է `MLFG=1`-ը և կոշտ արգելափակված է anti-cheat / `594650` / VR-ում |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler կամուրջ (ավտոմատ `1` AMD RDNA 3/4 `legacy-upscaler`-ում, արգելափակված է `competitive-anticheat`-ում) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Միացնել vkBasalt սրացումը (անջատվում է, երբ ակտիվ է FSR 4 կամ OptiScaler) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Ընտրել vkBasalt նախադրում (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Բաց թողնել փորձարարական `VKD3D_CONFIG` դրոշակները և `vkd3dbindlesstb` տոկենը |
| `USE_NET_OPT=1` | `NETOPT=1` | Ակտիվացնել սեսիայի ցանցային QoS-ը `steam-net-boost`-ով |
| `USE_SDL=1` | `SDL=1` | Նախընտրել բնիկ SDL / Steam Input էմուլյացիան |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Պահպանել Steam Overlay-ի `LD_PRELOAD`-ը |
| `USE_CEF_FIX=1` | `CEF=1` | Ավելացնել `--in-process-gpu` CEF գործարկիչների համար |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Անջատել NTSync-ը հին խաղերի համար |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Անջատել պատուհանների կառավարչի եզրագծերը |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Ընտրովի DXVK/VKD3D կադրերի սահմանաչափ (`0`-ն անջատում է) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Կիրառել `-6%` պաշար մոնիտորի հաճախականությունից (օր.՝ `225 FPS`՝ 240 Հց-ում) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Թույլատրել դյուրանցումների արգելափակումը Wine Wayland-ում (լռելյայն՝ `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` անջատում) | Ավտոմատ միացնել KDE Plasma 6 HDR-ը գործարկման ժամանակ և վերականգնել SDR-ը դուրս գալիս |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA հերթ՝ `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (լռելյայն՝ `0` RDNA 4 / Mesa 27-ում) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Միայն ականջակալների 3D տարածական աուդիո (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` տոկեն) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Ըստ ցանկության չվերագրանցող OpenAL Soft HRTF քեշավորված `ALSOFT_CONF`-ով (լռելյայն՝ `0`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 համաժամեցման շեղում մկվ-ով (լռելյայն՝ `150` ընդհանուր, `200` մրցակցային) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Ընտրովի նշանով շեղում մկվ-ով՝ չվերագրանցող միաձուլմամբ `DXVK_CONFIG`-ում |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Ընտրովի CPU կադրերի համընկնում `DXVK_CONFIG`-ում |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 մոդելի ընտրություն (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 բնիկ RADV `VK_AMD_anti_lag` (լռելյայն՝ `1` AMD-ում) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (լռելյայն՝ `0` RDNA 4-ում / `#39`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan վիդեո վերծանում (`RADV_EXPERIMENTAL=video_decode`, լռելյայն՝ `1` AMD-ում) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (լռելյայն՝ `1` ոչ anti-cheat խաղերում) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Ըստ ցանկության փորձարարական RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (լռելյայն՝ `0`) |
| — | `SAP_NO_CACHE=1` | Շրջանցել 3-շերտ ինքնաթարմացվող քեշը (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Համընդհանուր անջատիչ՝ բոլոր փորձարարական լռելյայնները անջատելու համար |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) երթուղավորում |
| — | `BENCH=1`, `BENCH_DURATION=60` | Գործարկել անաղմուկ MangoHud CSV չափում և պահպանել JSON ամփոփագիրը |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Անաղմուկ գործարկումը լռելյայն է (`NO_GUI=1`), երկխոսության համար՝ `FORCE_GUI=1` |
| — | `FSR_HUD=1` | Արտահանել FSR/DLSS/MLFG HUD ցուցիչների փոփոխականները |
| — | `VULKAN=1` / `PRIME=1` | Ավելացնել `-vulkan` / փաթաթել `prime-run`-ով |
| — | `GAMEID=umu-<appid>` | Որոշել UMU / Lutris / Heroic AppID-ները |

### Միայն ականջակալների 3D տարածական աուդիո և PipeWire վիրտուալ ելքեր

- **Քաղաքականություն․** Proton-CachyOS Steam Audio-ն (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` տոկեն) միացվում է **միայն** ականջակալների PipeWire ելքերում։ Բարձրախոսներում և ներկառուցված բինաուրալ աուդիոյով խաղերում (օր.՝ `594650` CrySpatial) այն մնում է `0`։
- **Վիրտուալ PEQ / filter-chain պիտակավորում․** Ավելացրեք ստանդարտ մետատվյալներ վիրտուալ ականջակալների ելքի `capture.props` բաժնում (և վերագործարկեք `pipewire`, `pipewire-pulse`, `wireplumber`)․
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Եթե դրանք բացակայում են, `steam-auto-detect`-ը հետևում է filter-chain-ի ստորին նպատակային հանգույցներին (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`), իսկ `--doctor`-ը տպում է `[INFO]` հուշում։
- **Առանց կրկնակի HRTF-ի․** Մի համադրեք արտաքին PipeWire SOFA տարածականացուցիչները Steam Audio / Windows Sonic-ի հետ։ Պարամետրային EQ-ն (PEQ) չի հակասում HRTF-ին։

---

## Lutris, Heroic, Faugus և UMU

- **Lutris․** Միացրեք ընդլայնված կարգավորումները, ընտրեք `proton-cachyos-slr` (կամ ձեր Proton տարբերակը), անջատեք Lutris runtime-ը, նախընտրեք համակարգային գրադարանները և հրամանի նախածանցը սահմանեք `steam-auto-run`։
- **Heroic / Faugus․** Ընտրեք `proton-cachyos-slr` և որպես wrapper/հրամանի նախածանց ավելացրեք `steam-auto-run`։
- **UMU / Protonfixes․** Անհրաժեշտության դեպքում արտահանեք `PROTON_VERB=waitforexitandrun` և `GAMEID=umu-<appid>`։

---

## Անսարքությունների վերացում

- **Արագ վթար Wayland-ի կամ DX12-ի վրա․** Բացեք **Logs & Recovery** բաժինը `steam-auto-ui`-ում (կամ գործարկեք `steam-auto-run --last-log APPID`) և կիրառեք Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), կամ գործարկեք `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`։
- **Հակախաբեության համակարգով խաղերը չեն գործարկվում․** Օգտագործեք `proton-cachyos-slr` (Steam Linux Runtime) և գործարկեք `steam-auto-run --doctor`՝ ստուգելու EAC v2-ը, `/dev/ntsync`-ը և `vm.max_map_count`-ը։
- **Steam-ը հետ է բերում գործարկման ընտրանքները․** Ամբողջությամբ փակեք Steam-ը նախքան `steam-auto-sync` կամ `steam-auto-sync --sanitize` գործարկելը։
- **Steam Overlay-ը Wayland-ում․** Լռելյայն `LD_PRELOAD`-ը մաքուր է մնում բնիկ Wayland-ում։ Անհրաժեշտության դեպքում սահմանեք `KEEP_OVERLAY=1`։ `SIGTERM` (`exit_code=143`) ելքերը բազմափուլ գործարկիչներից չեն առաջացնում կեղծ ինքնավերականգնման արգելափակում։
- **Սխալ կամ բացակայող VRR սահմանափակում․** Բացահայտ սահմանեք `VRR_CAP=<fps>`, `VRR_CAP=0`՝ անջատելու համար, կամ `VRR_MINUS_MARGIN=1`՝ `-6%` պաշարի համար։
- **Ցանցային QoS-ի ստուգում․** Գործարկեք `steam-net-boost status` (միայն ընթերցում)։ Ավտոմատ սեսիայի QoS-ի համար տեղադրեք root օգնականը `./install.sh --with-net-boost` հրամանով։
- **Ախտորոշիչ փաթեթ և մաքրում․** Սխալի մասին զեկուցելիս ստեղծեք փաթեթ `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` հրամանով, իսկ հին վիճակների մաքրման համար գործարկեք `steam-auto-run --doctor --clean-stale`։

---

Ճարտարապետության մանրամասների համար տես [ARCHITECTURE.md](../../ARCHITECTURE.md), ախտորոշված լուծումների համար՝ [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), հաճախակի հարցերի համար՝ [FAQ.md](../../FAQ.md), անգլերեն հիմնական ուղեցույցի համար՝ [English User Guide](../../USER_GUIDE.md), իսկ բոլոր 27 լեզուների համար՝ [i18n Index](../README.md)։
