# Steam Auto-Profiler foydalanuvchi qo'llanmasi

> Asl hujjat: [English User Guide](../../USER_GUIDE.md) · Barcha tillar: [i18n Index](../README.md)

Ushbu qo'llanma **Steam Auto-Profiler v2.7.0** uchun to'liq o'rnatish, rasmiy Steam ishga tushirgichida oddiy (flatscreen) va VR o'yinlarni ortiqcha oynalarsiz jim ishga tushirish orkestratsiyasi, nativ Wayland va PipeWire integratsiyasi, `steam-auto-ui` yagona boshqaruv markazi, kutubxonani sinxronlash (`localconfig.vdf`), benchmark o'lchash, Steam Controller 2026 (Wayland + HDR) yo'naltirishi, past kechikish ustuvorligi (ixtiyoriy `MLFG=1` / `AFMF=1` kadr generatsiyasi bilan), `share/rules.json` deklarativ reyestri, uch qatlamli o'z-o'zini yangilovchi kesh (`SAP_NO_CACHE=1`), faqat quloqchinlar uchun fazoviy 3D ovoz, RDNA 4 barqarorlik himoyalari, shovqinni kamaytiruvchi `dls:cas` `vkBasalt` presetlari, Proton-CachyOS `-llvm` kompilyator kanali, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale` buyruqlari, Auto-OptiScaler, KDE Plasma 6 avto-HDR almashinuvi, avto-arxivlash bilan uch bosqichli aqlli o'z-o'zini tiklash, Mesa sheyder keshini avto-tozalash, `CONSERVATIVE=1` umumiy qaytishi hamda muammolarni bartaraf etishni qamrab oladi.

Steam Auto-Profiler — Linux uchun yengil Bash/Python ishga tushirgich va boshqaruv markazi bo'lib, Steam AppID (yoki Non-Steam yorlig'i) ni tahlil qiladi, drayver, upscaler va anti-cheat himoya cheklovlariga qat'iy rioya qilgan holda kontekstga mos profilni qo'llaydi hamda mavjud o'yin buyrug'ini ishga tushiradi. U hech qachon uchinchi tomon Proton muhitini o'zi bilan qo'shib bermaydi yoki kiritmaydi.

---

## Talablar

- Linux ish stoli sessiyasi (KDE Plasma 6 / Wayland, GNOME, wlroots yoki X11), Bash 5+, Python 3.10+, Steam va standart asosiy utilitalar.
- Ixtiyoriy nativ boshqaruv markazi GUI interfeysi: `PyQt6` yoki `PySide6` (mavjud bo'lmasa, tashqi bog'liqliklarsiz standart kutubxonadagi `curses` TUI rejimiga avtomatik o'tadi).
- Ishga tushirishdan oldingi ixtiyoriy tekshiruv oynalari: `kdialog` yoki `zenity`.
- Kadr vaqtini (frametime) yashirin benchmark qilish uchun ixtiyoriy vosita: `mangohud`.
- Sessiya tarmoq yordamchisi uchun ixtiyoriy vositalar: `tc`, `ip` va `ethtool` (`sudo` faqat `--with-net-boost` bilan o'rnatish vaqtida kerak bo'ladi).

---

## O'rnatish va yangilash

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` barcha sakkizta bajariluvchi faylni (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` va `steam-auto-proton-update`) `~/.local/bin` jildiga nusxalaydi, umumiy `share/rules.json` deklarativ reyestrini `~/.local/share/steam-auto-profiler/rules.json` manziliga o'rnatadi, ish stoli yorlig'ini (`~/.local/share/applications/steam-auto-profiler.desktop`) qo'shadi, `~/.config/steam-auto-profiler/profiles` katalogini yaratadi hamda shovqinni kamaytiruvchi `dls:cas` asosidagi oltita `vkBasalt` presetini (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; sukut bo'yicha `depthCapture = off`, `enableOnLaunch = True` va `VKBASALT_TOGGLE_KEY=Pause`) o'rnatadi. `~/.local/bin` jildi `PATH` tarkibida ekanligiga ishonch hosil qiling.

O'rnatuvchining ixtiyoriy bayroqlarini birgalikda ishlatish mumkin:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` (shuningdek boshqa skriptlarning tizim nusxalari), `/usr/local/share/steam-auto-profiler/rules.json` va `steam-net-boost` uchun parolsiz, tor doiradagi `sudoers` qoidasini o'rnatadi.
- `--compat-cachy-run`: eski `/usr/local/bin/cachy-run.bak` faylini o'chiradi va `steam-auto-run` ga yo'naltiruvchi `/usr/local/bin/cachy-run` o'ramasini o'rnatadi.
- `--with-auto-sync` (`--enable-auto-sync`): topilgan barcha Steam kutubxonalari uchun foydalanuvchi systemd kuzatuvchisi `steam-auto-profiler-sync.path` va tegishli oneshot xizmatini o'rnatadi hamda yoqadi.
- `--with-proton-updater`: Proton-CachyOS SLR (`gcc` yoki `--toolchain llvm` yig'ilmalari) uchun kunlik `steam-auto-proton-update.timer` systemd taymerini o'rnatadi va yoqadi.
- `--with-steam-controller`: Steam Controller 2026 (`Triton`/`Proteus`) va Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) uchun `/etc/udev/rules.d/61-steam-controller-2026.rules` qoidasini o'rnatadi: muvofiqlashtirilgan `ACTION!="remove"` `uaccess`/`uucp` (`usb`, `hidraw`, `ttyACM*`) ruxsatlari, `ID_MM_DEVICE_IGNORE=1` (`ModemManager` e'tibordan chetda) va o'chirilgan USB tanlanma quvvat tejashi (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: `/usr/local/bin/steam-auto-clean-shaders` va `mesa`, `mesa-git`, `lib32-mesa`, `lib32-mesa-git` yangilanganda (`Upgrade`) eski sheyder keshini avtomatik tozalaydigan `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` hookini o'rnatadi.
- `--with-completions`: barcha sakkizta buyruq uchun `bash`, `zsh` va `fish` avtoto'ldirishlarini foydalanuvchi XDG kataloglariga (yoki `--system` bilan `/usr/share/...` ga) o'rnatadi.
- `--with-man`: barcha sakkizta buyruq uchun `man(1)` sahifalarini `~/.local/share/man/man1/` ga (yoki `--system` bilan `/usr/share/man/man1/` ga) o'rnatadi.
- `--system`: ixtiyoriy avtoto'ldirish va `man` sahifalarini foydalanuvchi XDG o'rniga tizim `/usr/share/...` kataloglariga o'rnatadi.
- `--uninstall`: o'rnatilgan bajariluvchi fayllar, `rules.json`, ish stoli yorlig'i, ixtiyoriy avtoto'ldirish/man sahifalari, tarmoq yordamchisi va `sudoers` qoidasi, Steam Controller udev qoidalari, Mesa pacman hooki, moslik o'ramasi hamda systemd unitlarini o'chiradi.

Mavjud repozitoriyni yangilash uchun:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

O'yinlarni sinxronlashdan oldin tizim tayyorligini tekshiring:

```bash
steam-auto-run --doctor
```

---

## To'liq ishga tushirish konveyeri

1. **AppID aniqlash:** avval `SteamAppId`, keyin `STEAM_COMPAT_APP_ID`, so'ng `GAMEID` ni tekshiradi (Lutris/Heroic/UMU uchun `umu-` prefiksini olib tashlaydi).
2. **Kutubxona va yorliqlarni aniqlash:** `steam-auto-detect` Steam ildiz kataloglari va `libraryfolders.vdf` ichidagi qo'shimcha kutubxonalarni qidiradi, `appmanifest_<APPID>.acf` ni o'qiydi yoki faqat o'qish rejimida binar `userdata/*/config/shortcuts.vdf` fayliga murojaat qiladi, so'ngra 10 darajagacha chuqurlikda bir martalik `find` bajaradi (`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` jildlarini chetlab o'tadi).
3. **Besh darajali tasniflash ustuvorligi:**
   - **1. `competitive-anticheat`:** ma'lum musobaqaviy AppID yoki aniqlangan anti-cheat muhiti (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE va boshqalar). OptiScaler, MLFG, vkBasalt va asinxron DXVK ni o'chiradi; past kechikish va sessiya tarmoq QoS ni yoqadi.
   - **2. `vr`:** `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` yoki `vr-run`/`-vr` yorliq bayroqlari topilganda `AUTO_IS_VR=1` eksport qiladi.
   - **3. `native-fsr4` / `native-fsr`:** modulli FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Drayver darajasidagi FSR 4 yangilanishini yoqadi (`PROTON_FSR4_UPGRADE=1` yoki AMD RDNA 3 da `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** eski DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) yoki FSR 2/3.0 DLL fayllari. `AUTO_OPTISCALER=1` belgilaydi va `AUTO_UPSCALER_INFO` yo'riqnomasini o'rnatadi.
   - **5. `standard`:** xavfsiz nativ Wine Wayland + past kechikishli VRR profili.
4. **VRR yangilanish chastotasi bo'yicha kadr cheklovi:** aniq ko'rsatilgan `VRR_CAP=<fps>` har doim ustun turadi (`VRR_CAP=0` cheklovni o'chiradi). Aks holda displeyning faol yangilanish chastotasi `kscreen-doctor` (KDE Plasma 6 faol `*` rejimi yoki eski `Hz`), `wlr-randr` yoki `xrandr` orqali aniqlanadi va sukut bo'yicha 1:1 qo'llanadi (240 Hz da `240 FPS`). Ixtiyoriy `-6%` VRR zaxira chegarasi uchun `VRR_MINUS_MARGIN=1` ni yoqing (`hz * 94 / 100`, masalan 240 Hz da `225 FPS`). Gamescope sessiyalarida `VRR_CAP` aniq berilmagan bo'lsa, DXVK/VKD3D cheklovlari qo'yilmaydi.
5. **O'zaro istisno qiluvchi himoya qoidalari va sukut matritsasi (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` yoki `USE_OPTISCALER=1` faol bo'lganda `ENABLE_VKBASALT=0` majburiy qo'llanadi (ikki karra keskinlashtirish va HDR10 klippingining oldini oladi).
   - **MLFG + past kechikish / VRR cheklovlari:** `MLFG=1` (`USE_MLFG=1`) bo'lganda `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` eksport qilinadi, `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` va `DXVK_FRAME_PACE` olib tashlanadi, AMD RDNA 3 da esa `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` eksport qilinadi. `USE_MLFG=0` va VRR cheklovi faol bo'lganda `DXVK_FRAME_PACE=low-latency-vrr` eksport qilinadi.
   - **Deklarativ `share/rules.json` reyestri va uch qatlamli kesh:** umumiy GPU PCI ID lar, anti-cheat AppID lar, boshqariladigan va eskirgan Proton o'zgaruvchilari (`retired_proton_vars`), `vkBasalt` preset nomlari hamda alohida AppID himoyalari `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) da saqlanadi. `steam-auto-detect` o'z-o'zini yangilovchi uch qatlamli kesh yuritadi (`hw.env`, `audio.env`, `app-<APPID>.env`); uni `SAP_NO_CACHE=1` orqali chetlab o'tish mumkin.
   - **AMD RADV sukut sozlamalari (barcha sinflar, jumladan `competitive-anticheat` uchun xavfsiz):** RDNA 4 / Mesa 27 da sukut bo'yicha `USE_TRANSFER_QUEUE=0` (RDNA 3 da UE/Godot/himoyalangan o'yinlardan tashqari — `1`; qo'lda `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`). `USE_NATIVE_ANTILAG=1` (Mesa 26.3+/27.0 nativ `VK_AMD_anti_lag`, `USE_MLFG=0` da `ENABLE_LAYER_MESA_ANTI_LAG=0`) va `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`) faol. Eksperimental RDNA 4 hisoblash bayroqlari (`hic,bfloat16,msrtss`) faqat `RADV_EXP_COMPUTE=1` bilan yoqiladi.
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** anti-cheatsiz Proton o'yinlarida sukut bo'yicha yoqilgan. `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` va `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` umumiy / `200` musobaqaviy; `DXVK_LOW_LATENCY_OFFSET` va `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` mavjud `DXVK_CONFIG` ni o'chirmasdan birlashtiriladi), RDNA 4 da `PROTON_FSR4_UPGRADE=1` (RDNA 3 Proton-CachyOS da `+ PROTON_FSR4_RDNA3_UPGRADE=1`), ixtiyoriy `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364` bo'yicha ziddiyatli `wmma_rdna3_workaround` ni olib tashlaydi), quloqchinlarda `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND`, AMD da `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) hamda `WAYLANDDRV_RAWINPUT=1` (faqat `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` va Steam Controller o'chiq bo'lganda) eksport qiladi. `competitive-anticheat`, `594650` va nativ Linux o'yinlarida qat'iy bloklanadi (`=0`). `2073850` (THE FINALS) uchun Proton-CachyOS `11.0-20261203`/`20261204` XWayland himoyasi mavjud (`#369`).
   - **Reflex -> Anti-Lag 2 qatlami (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4 da (`Korthos-Software/low_latency_layer#39`) va `PROTON_VKD3D_LOWLATENCY=1` faol bo'lganda sukut bo'yicha o'chiq (`LOW_LATENCY_LAYER=0`); eski AMD GPU larda anti-cheatsiz `sl.reflex.dll`/`sl.interposer.dll`/`nvngx_dlss*.dll` o'yinlarida xavfsiz bo'lsa avtomatik yoqiladi. `MLFG=1`, `competitive-anticheat` va nativ Linux da bloklanadi (`=0`).
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1` AMD RDNA 3/4 `legacy-upscaler`):** DLSS/XeSS/FSR 2 bor, ammo nativ FSR 3.1+ yo'q anti-cheatsiz Proton o'yinlarida `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) ni avtomatik yoqadi va `USE_AFMF=1` (`DISABLE_AFMF=1`) ni o'zaro istisno qiladi. `competitive-anticheat`, `594650`, `2483190`, `548430` va nativ Linux da o'chirilgan; `OPTISCALER=0`, `USE_OPTISCALER=0` yoki `CONSERVATIVE=1` orqali voz kechish mumkin.
   - **Unreal Engine 4/5 va RDNA 4 compute-ring himoyalari (`AUTO_ENGINE_UE=1`):** UE4/UE5 tuzilmasini (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak`/`*.ucas`/`*.utoc`) aniqlab, AMD RADV da sukut bo'yicha `USE_TRANSFER_QUEUE=0` va `USE_BLEEDING_EDGE=0` qo'yadi hamda Forza Horizon 6 (`2483190`) va Deep Rock Galactic (`548430`) uchun maxsus compute-ring himoyalarini qo'llaydi.
   - **Past kechikish ustuvorligi va ixtiyoriy kadr generatsiyasi (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` sukut):** `PROTON_DXVK_LOWLATENCY=1` va `PROTON_VKD3D_LOWLATENCY=1` faol qolishi uchun `MLFG` ham, `afmf-linux` (`VK_LAYER_AFMF`, `AFMF_ENABLE=1`) ham sukut bo'yicha o'chiq. `AFMF=1` / `USE_AFMF=1` bilan qo'lda yoqilganda (anti-cheatsiz, VR emas) `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (Gamescope da `AFMF_GAMESCOPE=1`) eksport qilinadi, `PROTON_VKD3D_LOWLATENCY` o'chiriladi, `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` ikki barobar kamaytiriladi (`floor(VRR_CAP / 2)`), nativ RADV Anti-Lag faol qoladi, `MLFG=1` o'zaro istisno qilinadi. `competitive-anticheat`, `594650`, `vr` va `vr-run` da `DISABLE_AFMF=1` qat'iy qo'yiladi.
   - **Aniq `=0` voz kechish, `CONSERVATIVE=1` va profil merosi:** har qanday qisqa bayroq (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) yoki `.env` kaliti (`USE_*=0`) sukut qiymatlarni bekor qiladi; `CONSERVATIVE=1` barcha eksperimental sozlamalarni biryo'la o'chiradi; eski `.env` fayllari yangi sukut qiymatlarni avtomatik meros qilib oladi.
   - **Wayland, overlay va PipeWire yo'naltirishi:** `steam-auto-run` va `steam-auto-detect` `$XDG_CONFIG_HOME/environment.d/*.conf` dan xavfsiz sessiya kalitlarini ustuvorlik tartibida yuklaydi (`Chaqiruv muhiti > O'yin .env > environment.d > Aqlli sukut`). Rasmiy Steam da `winewayland.drv`, PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) va dinamik `PROTON_DISCORD_BRIDGE=1` (`SAP_DISCORD_IPC=0|1`) saqlanadi. `MESA_SHADER_CACHE_MAX_SIZE` saqlanadi (bo'sh bo'lsa `16G`), `LD_PRELOAD` toza qoladi (`KEEP_OVERLAY=1` / `NO_OVERLAY=1`).
   - **Jim ishga tushirish va XWayland SDL izolyatsiyasi:** `NO_GUI=1` sukut bo'yicha faol (`FORCE_GUI=1` yoki `steam-auto-run --configure <APPID>` bilan dialog ochiladi). `USE_XWAYLAND=1` bo'lganda `SDL_VIDEODRIVER=x11` va `SDL_VIDEO_DRIVER=x11` aniq eksport qilinadi.
   - **Hunt: Showdown 1896 (`AppID 594650`) himoyasi:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` va `USE_NET_OPT=1` majburlaydi. `SHARPEN=1` (`sharp-taa.conf` / `dls:cas`) ixtiyoriy yoqilishi mumkin, biroq Crytek/EAC mosligi bo'yicha ehtiyotkorlik bilan ishlating. `--doctor` va `steam-auto-ui` `config/config.vdf` dagi `CompatToolMapping` ni tekshirib, rasmiy `Proton 11.0-2` yoki `Proton Hotfix` ni tavsiya qiladi.
   - **Steam Controller 2026 va Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (sukut): `/sys/bus/usb/devices/*` va `/sys/class/hidraw/*` (BLE bilan) orqali `28de:{1302,1303,1304,1305,1005,1007}` qurilmalarini aniqlab, Wayland da `wayland-hdr`, X11 da `xwayland` tanlaydi.
     - `wayland-hdr`: nativ `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) ni saqlaydi, `WAYLANDDRV_RAWINPUT` ni bosadi, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (`sdlinput` siz) eksport qiladi, `steam steam://forceinputappid/<APPID>` va `udevadm` qayta ulanish kuzatuvchisini ishga tushiradi, chiqishda `EXIT`/`INT`/`TERM` orqali ish stoli tartibini (`steam://forceinputappid/413080`, so'ng `0`) tiklaydi.
     - `xwayland`: `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` zaxira rejimi.
     - `off` (`0`): barcha kontroller yo'naltirishlarini o'chiradi.
   - **Zamonaviy DX12 + Safe DX12:** `USE_SAFEDX12=0` bo'lganda AMD da `PROTON_NATIVE_AGS=1` va `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` eksport qilinadi (`SAFEDX12=1` da `VKD3D_CONFIG=dxr12` qoldiriladi va `vkd3dbindlesstb` o'tkazib yuboriladi).
6. **Compat-tokenlarni moslashtirish va eskirgan o'zgaruvchilarni tozalash:** boshqariladigan funksiyalar `PROTON_ADD_CONFIG` va `STEAM_COMPAT_CONFIG` ikkalasiga ham qo'shiladi: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json` (`retired_proton_vars`) da ko'rsatilgan eskirgan Proton/Wine o'zgaruvchilari ishga tushirishda olib tashlanadi va `steam-auto-sync --sanitize` bilan tozalanadi.
7. **KDE Plasma 6 avto-HDR almashinuvi (`AUTO_HDR_SWITCH=1` Wayland da sukut):** `kscreen-doctor` va `DXVK_HDR=1` (yoki `USE_HDR=1`) mavjud bo'lganda asosiy ekranni tekshirib, HDR o'chiq bo'lsa yoqadi va `EXIT`/`INT`/`TERM` da SDR ga qaytaradi (`AUTO_HDR_SWITCH=0` yoki `DXVK_NO_HDR=1` bilan o'chiriladi).
8. **Yashirin frametime benchmarki (`BENCH=1`):** MangoHud ni yashirin CSV rejimida ishga tushirib (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), `Avg FPS`, `1% Low FPS` va `P99 (ms)` ko'rsatkichlarini `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` ga saqlaydi.
9. **Uch bosqichli jim o'z-o'zini tiklash:** tez/kechikkan qulashlarni (`< 60s`, `SAP_CRASH_THRESHOLD_SEC`), `journalctl` dagi `amdgpu` GPU qotish/ring-timeout hodisalarini, `coredumpctl` dagi Wine/Proton xatolarini hamda `CrashReportClient`/`VkResult`/`EXCEPTION_ACCESS_VIOLATION` belgilarini (hatto `exit_code=0` bo'lsa ham) tutib oladi:
   - **Qulash 1 -> 1-bosqich (`SAFE_LAYERS`):** faol eksperimental qatlamlarni (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) `0` qilib saqlaydi, o'yinning sheyder keshini tozalaydi va `recovery-<APPID>.state` ga yozadi. Barchasi allaqachon `0` bo'lsa, to'g'ridan-to'g'ri 2-bosqichga o'tadi.
   - **Qulash 2 -> 2-bosqich (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` ni yoqadi.
   - **Qulash 3+ -> 3-bosqich (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1` ni saqlab, ixtiyoriy Proton/DXVK/VKD3D o'zgaruvchilarini minimal toza darajaga tushiradi.
   - Toza sessiyadan keyin (`>= 120s`, `exit_code=0`, xatosiz) hisoblagich nolga tushadi, ammo ishlayotgan `.env` tiklash profili **saqlanib qoladi**. Holat fayllari Proton/Mesa yangilanganda yoki >30 kun o'tgach `recovery-archive/` ga avto-arxivlanadi. `steam-auto-run --reset <APPID>` profil va tiklash holatini to'liq tozalaydi.
10. **Rejalashtiruvchi va tarmoq hayot sikli:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (faqat `ananicy-cpp.service` nofaol bo'lganda) -> to'g'ridan-to'g'ri ishga tushirish (`PRIME=1` -> `prime-run`). `USE_NET_OPT=1` da `steam-net-boost` `flock` bilan statik CAKE va HTB + CAKE iyerarxiyasini saqlagan holda ishlaydi.

---

## Yagona boshqaruv markazi (`steam-auto-ui`)

`steam-auto-ui` ni ish stoli ilovalar menyusidan, `steam-auto-run --ui` orqali yoki to'g'ridan-to'g'ri ishga tushiring:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) yoki curses TUI ni avtomatik aniqlash
steam-auto-ui --gui           # Nativ Qt6 GUI oynasini majburiy ochish
steam-auto-ui --tui           # Standart kutubxonadagi curses TUI ni majburiy ochish (SSH da ishlaydi)
steam-auto-ui --lang uz       # Interfeys tilini aniq belgilash (27 ta til)
steam-auto-ui --check         # Avtonom o'z-o'zini tekshirish (JSON diagnostikasini chiqaradi)
```

`steam-auto-ui` tizim lokalini `LC_ALL` / `LC_MESSAGES` / `LANG` orqali avtomatik aniqlaydi va qayta ishga tushirmasdan barcha 27 til orasida almashish uchun Qt6 GUI da til tanlash menyusini (`curses` TUI da esa `L` tezkor tugmasini) taqdim etadi.

### Besh sinxronlashtirilgan bo'lim

1. **O'yinlar va profillar (Games & Profiles):** Steam o'yinlari va faqat o'qish rejimidagi Non-Steam `shortcuts.vdf` yozuvlarining filtrlanadigan jadvali (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), upscaler SDK belgisi (`AUTO_UPSCALER_INFO`), barcha 18 ta profil boshqaruv elementi (jumladan `AFMF Frame Generation (afmf-linux)`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` va 4 rejimli `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP` bo'yicha jonli o'zaro istisno tekshiruvi, 5 ta tezkor preset, diskka yozmasdan `steam-auto-run --dry-run` ni bajaruvchi **Resolved Effective Env** paneli (`Guard:` eslatmalari bilan), `Dry-Run Preview`, `Benchmarks` ga o'tish va `Reset Profile`.
2. **Tizim va telemetriya (System & Telemetry):** `steam-auto-run --doctor` natijalarining bloklamaydigan jonli ko'rinishi, `scxctl get` / `sched_ext` holati, o'rnatilgan stek versiyalari (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), sheyder keshi hajmi (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR versiya pasayishi ogohlantirishlari, GPU VRAM/yuklama/harorati, `tc -s qdisc` LAN (`10:`) va WAN (`20:`/root) o'tkazuvchanligi hamda `av_delay`, shuningdek `vr-mode status`.
3. **Kutubxonani sinxronlash (Library Sync):** Steam ishlayotganligini ko'rsatuvchi jonli himoya banneri hamda bir bosish bilan `--report`, `--sanitize --dry-run`, `--sanitize` (Steam ishlayotgan paytda bloklanadi) va `--migrate-cachy-run`.
4. **Jurnallar va tiklash (Logs & Recovery):** `last-launch.log` va `last-<APPID>.log` ni ko'rish, `crash_hint` ogohlantirishlarini tekshirish hamda bir bosishda Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) ni qo'llash.
5. **Benchmarklar (Benchmarks):** `BENCH=1` frametime sinovlarining filtrlanadigan taqqoslash jadvali (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR orkestratsiyasi (`vr-run`)

Steam da VR o'yinlar uchun **Properties > General > Launch Options** maydoniga quyidagini kiriting:

```text
vr-run %command%
```

- Meros olingan flatscreen sozlamalarini tozalaydi (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) va `DISABLE_AFMF=1` ni aniq eksport qiladi.
- `MESA_VK_DEVICE_SELECT` orqali eng katta VRAM ga ega diskret GPU ni avtomatik tanlaydi va AMD GPU larda `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` ni o'rnatadi.
- WiVRn va xrizer OpenXR/OpenVR yo'llarini dinamik tekshiradi (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) va foydalanuvchining aniq o'zgaruvchilarini buzmasdan `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` hamda `LD_LIBRARY_PATH` ni sozlaydi.
- `vr-mode` o'rnatilgan bo'lsa, `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` da (`flock` bilan) `vr-mode on` / `vr-mode off` sessiyalarini hisoblaydi (`VR_AUTO_MODE=0` buni o'chiradi).
- Xuddi shu `ananicy-cpp` ni hisobga oluvchi rejalashtiruvchi zanjiridan foydalanadi (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> to'g'ridan-to'g'ri `exec`).
- Yakuniy o'zgaruvchilarni istalgan vaqtda `vr-run --dry-run` orqali oldindan ko'rish mumkin.

`steam-auto-run` SteamVR (`250820`) va `-vr`/`--vr` ishga tushirishlarini avtomatik chetlab o'tadi, `steam-auto-sync` esa VR o'yinlar uchun `vr-run %command%` ni avtomatik tayinlaydi va saqlab qoladi.

---

## Kutubxonani sinxronlash (`steam-auto-sync`) va Proton-CachyOS yangilash

`localconfig.vdf` fayliga yozishdan oldin Steam ni to'liq yoping:

```bash
steam-auto-sync --report              # Kutubxona va shortcuts.vdf ni faqat o'qish rejimida audit qilish
steam-auto-sync --print-library-paths # Topilgan barcha Steam kutubxonalarini ko'rsatish
steam-auto-sync --dry-run             # O'zgarishlarni oldindan ko'rish
steam-auto-sync                       # steam-auto-run / vr-run qo'shish
steam-auto-sync --sanitize --dry-run  # Eski bayroqlarni tozalashni oldindan ko'rish
steam-auto-sync --sanitize            # Ortiqcha/eski bayroqlarni tozalash (taxallus: --clean)
steam-auto-sync --migrate-cachy-run   # Eski cachy-run profillarini ko'chirish
steam-auto-sync --remove              # steam-auto-run o'ramasini olib tashlash
```

- Vaqt belgili `localconfig.vdf.bak.*` zaxira nusxalari `--keep-backups N` bilan avtomatik tozalanadi (sukut bo'yicha `10`; `0` barchasini saqlaydi).
- Muayyan AppID larni istisno qilish uchun ularni `~/.config/steam-auto-profiler/ignore_appids.txt` fayliga (har bir qatorda bittadan, `#` izohlari ruxsat etilgan) yozing.
- Avtosinxronlash systemd kuzatuvchisi (`./install.sh --with-auto-sync` yoki `steam-auto-sync --install-systemd`) Steam manifestlari o'zgarganda `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` ni ishga tushiradi.
- Proton-CachyOS SLR yangilovchisi (`steam-auto-proton-update`) kompilyator kanalini tanlash (`--toolchain gcc|llvm`), uni saqlash (`--set-toolchain`, `proton-updater.conf` fayliga) hamda moslik kontraktini tekshirish (`--audit-contract`) ni qo'llab-quvvatlaydi.

---

## CLI va profillar ma'lumotnomasi

### Buyruqlar

| Vazifa | Buyruq |
| --- | --- |
| Tizim tayyorligini tekshirish | `steam-auto-run --doctor` (taxallus `--check-system`) |
| Eski kesh/holatni tozalash | `steam-auto-run --doctor --clean-stale` |
| Diagnostika paketini eksport qilish | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input tartibini qayta qo'llash | `steam-auto-run --reapply-input <APPID\|0>` |
| Boshqaruv markazini ochish (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` yoki `steam-auto-run --ui` |
| O'yinni tekshirish (o'qishga qulay) | `steam-auto-run --inspect APPID` |
| O'yinni tekshirish (JSON) | `steam-auto-detect --inspect --json APPID` |
| Profilni interaktiv qayta sozlash | `steam-auto-run --configure APPID` |
| Ishga tushirish muhitini oldindan ko'rish | `steam-auto-run --dry-run [--json] APPID` |
| Profil va tiklash holatini tozalash | `steam-auto-run --reset APPID` |
| Saqlangan profillar ro'yxati | `steam-auto-run --list-profiles` |
| So'nggi ishga tushirish jurnalini ko'rsatish | `steam-auto-run --last-log [APPID]` |
| VR ishga tushirish muhitini oldindan ko'rish | `vr-run --dry-run` |
| Mesa/Steam sheyder keshini tozalash | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS SLR yangilash | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Tarmoq yordamchisini tekshirish (faqat o'qish) | `steam-net-boost status [IFACE]` |

### Saqlangan `.env` profil kalitlari va muhit o'zgaruvchilari

Profil fayllari `~/.config/steam-auto-profiler/profiles/<APPID>.env` manzilida saqlanadi va ruxsat etilgan `KEY=VALUE` formatini qabul qiladi (qobiq buyruqlarini almashtirish va noma'lum kalitlar xavfsiz e'tiborsiz qoldiriladi):

| `.env` kaliti | Muhit o'zgaruvchisi | Ta'siri |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Nativ Wine Wayland o'rniga XWayland dan majburiy foydalanish |
| `USE_FSR4=0` | `FSR4=0` | Drayver darajasidagi FSR 4 yangilanishini o'chirish (sukut bo'yicha `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Ixtiyoriy kadr generatsiyasi (past kechikish uchun sukut `0`); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF va VRR cheklovlarini o'chiradi |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Ixtiyoriy `VK_LAYER_AFMF` kadr generatsiyasi (sukut `0`); `PROTON_VKD3D_LOWLATENCY` ni o'chiradi, VRR chegara qiymatini yarimlaydi, `MLFG=1` ni o'zaro istisno qiladi |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler ko'prigi (AMD RDNA 3/4 `legacy-upscaler` da avto `1`; anti-cheat da o'chiq) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | `vkBasalt` keskinlashtirishini yoqish (`sharp-taa.conf` va b.; FSR 4/OptiScaler da o'chadi; `594650` da Crytek/EAC eslatmasi bilan) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | `vkBasalt` preseti (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Eksperimental `VKD3D_CONFIG` bayroqlari va `vkd3dbindlesstb` tokenini o'tkazib yuborish |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` orqali sessiya tarmoq QoS ni faollashtirish |
| `USE_SDL=1` | `SDL=1` | Nativ SDL / Steam Input emulyatsiyasiga ustuvorlik berish |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam Overlay uchun `LD_PRELOAD` ni saqlab qolish |
| `USE_CEF_FIX=1` | `CEF=1` | CEF ishga tushirgichlari uchun `--in-process-gpu` qo'shish |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Eski o'yinlar uchun NTSync ni o'chirish |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Oyna menejeri bezaklarini o'chirish |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Maxsus DXVK/VKD3D kadr cheklovi (`0` cheklovni o'chiradi) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Monitor yangilanish chastotasidan `-6%` zaxira qo'llash (mas., 240 Hz da `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland ostida tugma birikmalarini bloklashga ruxsat berish (sukut bo'yicha `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` o'chiradi) | Ishga tushganda KDE Plasma 6 HDR ni avto-yoqish va chiqishda SDR ni tiklash (Wayland da sukut `1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA navbati `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27 sukut `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Faqat quloqchinlar uchun 3D ovoz (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound` tokeni); karnaylar va binaural o'yinlarda (`594650` CrySpatial) `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Qayta yozmaydigan OpenAL Soft HRTF (`ALSOFT_CONF`, sukut `0`; `ALSOFT_DRIVERS=pipewire` saqlanadi) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 siljishi mks (sukut `150` umumiy, `200` musobaqaviy) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | `DXVK_CONFIG` ga o'chirmasdan birlashtiriladigan mks siljishi |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` ga birlashtiriladigan CPU kadr ustma-ustligi |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 modelini tanlash (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 nativ RADV `VK_AMD_anti_lag` (AMD da sukut `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` da sukut `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan video dekodlash `RADV_EXPERIMENTAL=video_decode` (AMD da sukut `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge steki (anti-cheatsiz o'yinlarda sukut `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Qo'lda yoqiladigan `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (sukut `0`) |
| — | `SAP_NO_CACHE=1` | Uch qatlamli keshni (`hw.env`, `audio.env`, `app-<APPID>.env`) chetlab o'tish |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Barcha eksperimental sukut sozlamalarni o'chirish |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) yo'naltirishi |
| — | `BENCH=1`, `BENCH_DURATION=60` | Yashirin MangoHud CSV benchmarkini ishga tushirish va JSON xulosani saqlash |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Sukut jim ishga tushirish (`NO_GUI=1`); `FORCE_GUI=1` yoki `NO_GUI=0` dialog ochadi |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD indikator o'zgaruvchilarini eksport qilish |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` qo'shish / `prime-run` bilan o'rash |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID larini aniqlash |

### Faqat quloqchinlar uchun fazoviy 3D ovoz va PipeWire virtual tugunlari

- **Siyosat:** `steam-auto-profiler` Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` tokeni) ni **faqat** quloqchin/garnitura chiqishlarida yoqadi. Karnaylar doimo `0` bo'lib qoladi.
- **Virtual PEQ / filter-chain teglash:** `winepipewire.drv` PipeWire tugunidan `device.form-factor` ni bevosita o'qiydi. Virtual quloqchin tugunining `capture.props` bo'limiga quyidagi metama'lumotlarni qo'shib, `systemctl --user restart pipewire pipewire-pulse wireplumber` ni bajaring:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Ko'rsatilmagan bo'lsa, `steam-auto-detect` `filter-chain` (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`) orqali asosiy qurilmani o'zi kuzatib topadi, `steam-auto-run --doctor` esa `[INFO]` maslahatini ko'rsatadi.
- **Ikki karra HRTF yo'q:** Steam Audio / Windows Sonic ustiga tashqi PipeWire SOFA filtrlarini qo'ymang va o'rnatilgan binaural ovozli o'yinlarda (`594650` CrySpatial) `USE_SPATIAL_SOUND=0` qoldiring. Parametrik ekvalayzer (PEQ) HRTF bilan ziddiyat qilmaydi.

---

## Lutris, Heroic, Faugus va UMU

- **Lutris:** kengaytirilgan sozlamalarni yoqing, `proton-cachyos-slr` (yoki o'z Proton yig'ilmangizni) tanlang, Lutris runtime ni o'chiring, tizim kutubxonalariga ustuvorlik bering va buyruq prefiksini `steam-auto-run` qilib belgilang.
- **Heroic / Faugus:** `proton-cachyos-slr` ni tanlang va o'rama / buyruq prefiksi sifatida `steam-auto-run` qo'shing.
- **UMU / Protonfixes:** zarur bo'lganda `PROTON_VERB=waitforexitandrun` va `GAMEID=umu-<appid>` eksport qiling.

---

## Muammolarni bartaraf etish

- **Wayland yoki DX12 da tez qulash:** `steam-auto-ui` da **Logs & Recovery** ni oching (yoki `steam-auto-run --last-log APPID` ni ishga tushiring) va Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) ni qo'llang, yoki `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` orqali ishga tushiring.
- **Anti-cheat li o'yinlar ishga tushmayapti:** `proton-cachyos-slr` (Steam Linux Runtime) dan foydalaning hamda EAC v2, `/dev/ntsync` va `vm.max_map_count` ni tekshirish uchun `steam-auto-run --doctor` ni ishga tushiring.
- **Steam ishga tushirish parametrlarini qaytarib qo'ymoqda:** `steam-auto-sync` yoki `steam-auto-sync --sanitize` ni ishga tushirishdan oldin Steam ni to'liq yoping.
- **Wayland da Steam Overlay xatti-harakati:** sukut bo'yicha `LD_PRELOAD` toza qoladi; Valve overlay kerak bo'lsa o'yinga `KEEP_OVERLAY=1` qo'ying (`XWAYLAND=1` faqat qo'lda qaytish). Ko'p bosqichli ishga tushirgichlarning normal `SIGTERM` (`exit_code=143`) chiqishi yolg'on avariya rejimini ishga tushirmaydi.
- **Noto'g'ri yoki yo'q VRR cheklovi:** `VRR_CAP=<fps>` ni aniq ko'rsating, o'chirish uchun `VRR_CAP=0` yoki `-6%` zaxira uchun `VRR_MINUS_MARGIN=1` qo'ying. Gamescope da DXVK/VKD3D cheklovlari faqat aniq `VRR_CAP` berilgandagina eksport qilinadi.
- **Tarmoq QoS tekshiruvi:** `steam-net-boost status` ni bajaring (imtiyozsiz, faqat o'qish). Avtomatik sessiya QoS kerak bo'lsa, `./install.sh --with-net-boost` bilan tizim yordamchisini o'rnating.

---

Shuningdek, [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) va barcha 27 ta mahalliylashtirilgan qo'llanmalar uchun [i18n Index](../README.md) ga qarang.
