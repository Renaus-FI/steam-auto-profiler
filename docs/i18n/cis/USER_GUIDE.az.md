# Steam Auto-Profiler — İstifadəçi Təlimatı

> [English User Guide](../../USER_GUIDE.md) · [i18n Index](../README.md)

Bu təlimat **Steam Auto-Profiler v2.7.0** üçün tam quraşdırma, rəsmi Steam başlatıcısı daxilində səssiz flatscreen və VR başlatma orkestrasiyası, yerli Wayland + PipeWire sessiya inteqrasiyası, `steam-auto-ui` İdarəetmə Mərkəzi, kitabxana sinxronizasiyası (`localconfig.vdf`), performans testi (benchmarking), Steam Controller 2026 Wayland+HDR marşrutlaması, aşağı gecikməli (Low-Latency-First) standart parametrlər (istəyə bağlı `MLFG=1` / `AFMF=1`), `share/rules.json` deklarativ reyestri, 3 qatlı özünü yeniləyən keş (`SAP_NO_CACHE=1`), yalnız qulaqlıqlar üçün 3D fəza səsi, RDNA 4 sabitlik qoruyucuları, tənzimlənmiş `dls:cas` `vkBasalt` presetləri, Proton-CachyOS `-llvm` kanal seçimi, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, avtomatik KDE Plasma 6 HDR, 3 mərhələli özünübərpa, Mesa şeyder keşinin avtomatik təmizlənməsi, `CONSERVATIVE=1` və problemlərin aradan qaldırılmasını əhatə edir.

Steam Auto-Profiler Linux üçün yüngül Bash/Python başlatıcısı və idarəetmə mərkəzidir: Steam AppID-ni (və ya qeyri-Steam qısayolunu) yoxlayır, ciddi drayver/miqyaslayıcı (upscaler)/anti-cheat qoruyucuları ilə kontekstə uyğun profil tətbiq edir və oyunun mövcud əmrini işə salır. O, heç vaxt üçüncü tərəf Proton mühitini paketləmir və ya yeritmir.

---

## Tələblər

- Linux iş masası sessiyası (KDE Plasma 6 / Wayland, GNOME, wlroots və ya X11), Bash 5+, Python 3.10+, Steam və standart sistem utilitləri.
- İstəyə bağlı yerli İdarəetmə Mərkəzi GUI: `PyQt6` və ya `PySide6` (olmadıqda avtomatik olaraq xarici asılılıqsız standart kitabxana `curses` TUI rejiminə keçir).
- İstəyə bağlı başlatma öncəsi yoxlama siyahısı pəncərələri: `kdialog` və ya `zenity`.
- İstəyə bağlı səssiz kadr vaxtı (frametime) testi: `mangohud`.
- İstəyə bağlı sessiya şəbəkə köməkçisi: `tc`, `ip` və `ethtool` (`sudo` yalnız `--with-net-boost` quraşdırılması zamanı tələb olunur).

---

## Quraşdırma və Yeniləmələr

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` bütün səkkiz icraolunan faylı (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` və `steam-auto-proton-update`) `~/.local/bin` qovluğuna köçürür, ortaq deklarativ `share/rules.json` reyestrini `~/.local/share/steam-auto-profiler/rules.json` olaraq quraşdırır, iş masası qısayolunu (`~/.local/share/applications/steam-auto-profiler.desktop`) əlavə edir, `~/.config/steam-auto-profiler/profiles` qovluğunu yaradır və bütün altı səs-küyü azaldılmış `dls:cas` vkBasalt presetini (`sharp-taa.conf` / `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `depthCapture = off`, `enableOnLaunch = True` və standart `VKBASALT_TOGGLE_KEY=Pause`) quraşdırır. `~/.local/bin` yolunun `PATH` dəyişənində olduğundan əmin olun.

İstəyə bağlı quraşdırıcı bayraqları birləşdirilə bilər:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` faylını (və digər skriptlərin sistem nüsxələrini), `/usr/local/share/steam-auto-profiler/rules.json` faylını və `steam-net-boost` üçün dar çərçivəli şifrəsiz sudoers qaydasını quraşdırır.
- `--compat-cachy-run`: köhnəlmiş `/usr/local/bin/cachy-run.bak` faylını silir və `steam-auto-run`-a yönləndirən `/usr/local/bin/cachy-run` shim quraşdırır.
- `--with-auto-sync` (`--enable-auto-sync`): aşkar edilmiş bütün Steam kitabxanaları üzrə istifadəçi systemd `steam-auto-profiler-sync.path` izləyicisini və uyğun birdəfəlik xidməti quraşdırıb aktivləşdirir.
- `--with-proton-updater`: Proton-CachyOS SLR (`gcc` və ya eksperimental `--toolchain llvm` quruluşları) üçün gündəlik istifadəçi systemd `steam-auto-proton-update.timer` yeniləyicisini quraşdırıb aktivləşdirir.
- `--with-steam-controller`: Steam Controller 2026 (`Triton`/`Proteus`) və Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) üçün `/etc/udev/rules.d/61-steam-controller-2026.rules` faylını (`ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` icazələri, `ID_MM_DEVICE_IGNORE=1` və `power/control=on`, `power/autosuspend=-1` ilə) quraşdırır.
- `--with-mesa-hook`: `mesa`, `mesa-git`, `lib32-mesa` və `lib32-mesa-git` yenilənərkən (`Upgrade`) köhnə şeyder keşlərini avtomatik təmizləyən `/usr/local/bin/steam-auto-clean-shaders` və `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` fayllarını quraşdırır.
- `--with-completions`: bütün səkkiz əmr üçün `bash`, `zsh` və `fish` avtotamamlama fayllarını XDG istifadəçi qovluqlarına (və ya `--system` ilə `/usr/share/...`) quraşdırır.
- `--with-man`: bütün səkkiz əmr üçün `man(1)` səhifələrini `~/.local/share/man/man1/` qovluğuna (və ya `--system` ilə `/usr/share/man/man1/`) quraşdırır.
- `--system`: istəyə bağlı avtotamamlamaları və man səhifələrini istifadəçi XDG qovluqları əvəzinə sistem `/usr/share/...` qovluqlarına quraşdırır.
- `--uninstall`: quraşdırılmış icraolunan faylları, `rules.json`, iş masası qısayolunu, avtotamamlamaları/man səhifələrini, şəbəkə köməkçisini/sudoers qaydasını, Steam Controller udev qaydalarını, Mesa pacman hook-unu, uyğunluq shim-ini və istifadəçi systemd vahidlərini silir.

Mövcud quraşdırmanı yeniləmək üçün:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Oyunları sinxronlaşdırmadan əvvəl sistemin hazırlığını yoxlayın:

```bash
steam-auto-run --doctor
```

---

## Başdan-başa Başlatma Konveyeri

1. **AppID Təyini:** Ardıcıllıqla `SteamAppId`, `STEAM_COMPAT_APP_ID`, sonra `GAMEID` dəyişənlərini yoxlayır (Lutris/Heroic/UMU üçün `umu-` prefiksini təmizləyir).
2. **Kitabxana və Qısayol Aşkarlanması:** `steam-auto-detect` əsas Steam qovluqlarını və `libraryfolders.vdf` faylındakı əlavə kitabxanaları axtarır, `appmanifest_<APPID>.acf` faylını oxuyur və ya yalnız-oxuma rejimində ikili `userdata/*/config/shortcuts.vdf` faylına müraciət edir; daha sonra 10 səviyyə dərinliyə qədər təkkeçidli `find` icra edir (`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` qovluqlarını ötürərək).
3. **Beşpilləli Təsnifat Prioriteti:**
   - **1. `competitive-anticheat`:** Tanınmış rəqabətli AppID və ya aşkar edilmiş anti-cheat modulu (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE və s.). OptiScaler, MLFG, vkBasalt və asinxron DXVK-nı söndürür; aşağı gecikmə rejimini və sessiya şəbəkə QoS-unu aktivləşdirir.
   - **2. `vr`:** Aşkar edilmiş `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` və ya `vr-run`/`-vr` qısayol bayraqları. `AUTO_IS_VR=1` ixrac edir.
   - **3. `native-fsr4` / `native-fsr`:** Modullu FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Drayver səviyyəli FSR 4 yüksəltməsini aktivləşdirir (`PROTON_FSR4_UPGRADE=1` və ya AMD RDNA 3-də `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** Köhnə DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) və ya FSR 2/3.0 DLL faylları. `AUTO_OPTISCALER=1` işarələyir və `AUTO_UPSCALER_INFO` yönləndirmə məlumatını təyin edir.
   - **5. `standard`:** Təhlükəsiz yerli Wine Wayland + aşağı gecikməli VRR profili.
4. **VRR Yenilənmə Tezliyi Məhdudiyyəti:** Açıq şəkildə təyin edilmiş `VRR_CAP=<fps>` həmişə üstünlük təşkil edir (`VRR_CAP=0` məhdudiyyəti söndürür). Əks halda aktiv ekranın yenilənmə tezliyi `kscreen-doctor` (KDE Plasma 6 aktiv `*` rejimi və ya ənənəvi `Hz`), `wlr-randr` və ya `xrandr` vasitəsilə yoxlanılır və standart olaraq 1:1 nisbətində tətbiq edilir (240 Hz ekranda `240 FPS`). İstəyə bağlı `-6%` VRR təhlükəsizlik ehtiyatı üçün `VRR_MINUS_MARGIN=1` aktivləşdirin (`hz * 94 / 100`, məsələn 240 Hz-də `225 FPS`). Gamescope sessiyalarında `VRR_CAP` açıq göstərilmədikcə DXVK/VKD3D limitləri tətbiq olunmur.
5. **Qarşılıqlı İstisna Qoruyucuları və Low-Latency-First Matrisi (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` və ya `USE_OPTISCALER=1` aktiv olduqda `ENABLE_VKBASALT=0` məcburi tətbiq edilir (ikiqat kəskinləşdirmənin və HDR10 kəsilməsinin qarşısını alır).
   - **MLFG / AFMF + Aşağı Gecikmə / VRR Limitləri:** Standart olaraq kadr generasiyası söndürülüb (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`) ki, `PROTON_DXVK_LOWLATENCY=1` və `PROTON_VKD3D_LOWLATENCY=1` aktiv qalsın (`VKD3D_LOW_LATENCY_OFFSET=150` ümumi / `200` rəqabətli, həmçinin `DXVK_LOW_LATENCY_OFFSET` və `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` üçün mövcud dəyərləri pozmayan `DXVK_CONFIG` birləşməsi). İstəyə bağlı `MLFG=1` (`USE_MLFG=1`) seçildikdə `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` ixrac olunur, `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE` silinir və AMD RDNA 3-də `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` təyin edilir. İstəyə bağlı `AFMF=1` (`USE_AFMF=1`) seçildikdə (anti-cheat olmayan, VR olmayan oyunlarda) `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (Gamescope-da `AFMF_GAMESCOPE=1`) ixrac edilir, `PROTON_VKD3D_LOWLATENCY` söndürülür, limit `floor(VRR_CAP / 2)` olaraq yarıya endirilir (məs. 240 Hz-də `120 FPS`) və `MLFG=1` ilə qarşılıqlı istisna edilir. `DISABLE_AFMF=1` isə `competitive-anticheat`, `AppID 594650`, `vr` və `vr-run` üçün sərt kilidlidir. `USE_MLFG=0` və VRR limiti aktiv olduqda `DXVK_FRAME_PACE=low-latency-vrr` ixrac edilir.
   - **Ortaq `share/rules.json` Reyestri və 3 Qatlı Keş:** GPU PCI ID-ləri, anti-cheat AppID-ləri, köhnəlmiş/idarə olunan Proton dəyişənləri, vkBasalt preset adları və fərdi AppID qoruyucuları `share/rules.json` (`~/.local/share/steam-auto-profiler/rules.json`) faylında saxlanılır. `steam-auto-detect` özünü etibarsız edən 3 qatlı keş saxlayır (`hw.env`, `audio.env`, `app-<APPID>.env`); onu istənilən vaxt `SAP_NO_CACHE=1` ilə keçmək olar.
   - **AMD RADV / Mesa 27.0 və RDNA 4 Standartları:** RDNA 4 / Mesa 27-də `USE_TRANSFER_QUEUE=0` standartdır (istəyə bağlı `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`; RDNA 3-də UE/Godot olmayan oyunlar üçün `1`), `USE_NATIVE_ANTILAG=1` (AMD, `USE_MLFG=0` olduqda yerli `VK_AMD_anti_lag`, `ENABLE_LAYER_MESA_ANTI_LAG=0`), `USE_VK_VIDEO_DECODE=1` (`RADV_EXPERIMENTAL=video_decode`). Eksperimental RDNA 4 hesablama bayraqları (`hic,bfloat16,msrtss`) `RADV_EXP_COMPUTE=1` arxasında qalır.
   - **Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Anti-cheat olmayan Proton oyunlarında standart aktivdir (qorunan oyunlar və yerli Linux istisna olmaqla): `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`, `PROTON_FSR4_UPGRADE=1` (RDNA 3-də `PROTON_FSR4_RDNA3_UPGRADE=1` və `PROTON_FSR4_MODEL`/`FSR4_MODEL`: `fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`-ə uyğun olaraq `wmma_rdna3_workaround` ziddiyyətini silir), `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) və `WAYLANDDRV_RAWINPUT=1` (yalnız `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` və Steam Controller `off` olduqda). Köhnə Vulkan <1.3 GPU-ları avtomatik `PROTON_DXVK_SAREK=1` (`dxvksarek`) seçir. `2073850` (THE FINALS) üçün Proton-CachyOS `11.0-20261203`/`20261204` versiyalarında XWayland qoruması mövcuddur (`#369`).
   - **Reflex -> Anti-Lag 2 Qatı (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4-də (`Korthos-Software/low_latency_layer#39`) və `PROTON_VKD3D_LOWLATENCY=1` aktiv olduqda standart söndürülüb (`LOW_LATENCY_LAYER=0`). `MLFG=1`, `competitive-anticheat` və yerli Linux-da sərt bloklanır.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** AMD RDNA 3/4 `legacy-upscaler` oyunlarında `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) avtomatik aktivləşir və `USE_AFMF=1` ilə qarşılıqlı istisna edilir. `competitive-anticheat`, `594650`, `2483190`, `548430` və yerli Linux-da bloklanır (`OPTISCALER=0` və ya `CONSERVATIVE=1` ilə söndürülə bilər).
   - **Unreal Engine 4/5 və RDNA 4 Sabitlik Qoruyucuları (`AUTO_ENGINE_UE=1`):** UE4/UE5 oyunlarında `USE_TRANSFER_QUEUE=0` və `USE_BLEEDING_EDGE=0` saxlayır, Forza Horizon 6 (`2483190`) və Deep Rock Galactic (`548430`) üçün RDNA 4 compute-ring donma qoruyucularını tətbiq edir.
   - **Hunt: Showdown 1896 (`AppID 594650`) Qoruması:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1` və `USE_SPATIAL_SOUND=0` (daxili CrySpatial binaural səs səbəbiylə) tətbiq edir. İstəyə bağlı `SHARPEN=1` Crytek/EAC xəbərdarlığı ilə aktivləşdirilə bilər (bəzi anti-cheat siyasətləri xarici Vulkan qatlarını bloklaya bilər). `--doctor` və `steam-auto-ui` `config.vdf`-də `Proton 11.0-2` / `Proton Hotfix` yoxlayır.
   - **Steam Controller 2026 və Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** `auto` (standart) `28de:{1302,1303,1304,1305,1005,1007}` cihazlarını USB/hidraw (BLE daxil) üzərindən aşkar edir və Wayland-da `wayland-hdr` (X11-də `xwayland`) seçir. `wayland-hdr` yerli Wayland + HDR10 saxlayır (`PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`), `steam steam://forceinputappid/<APPID>` (~3s + ~8s təsdiq) və `udevadm` yenidən qoşulma izləyicisini işə salır, çıxışda isə `steam://forceinputappid/413080`, sonra `0` bərpa edir. `off` (`0`) marşrutlamanı söndürür.
   - **Müasir DX12 + Safe DX12 və `environment.d`:** AMD-də `PROTON_NATIVE_AGS=1` və `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` (`USE_SAFEDX12=0`) və ya `VKD3D_CONFIG=dxr12` (`SAFEDX12=1`) ixrac edir. `$XDG_CONFIG_HOME/environment.d/*.conf` fayllarından təhlükəsiz açarları yükləyir (`Caller Env > Per-Game .env > environment.d > Smart Defaults`), dinamik `PROTON_DISCORD_BRIDGE=1` (Discord/Vesktop/Equibop; `SAP_DISCORD_IPC=0|1`) aktivləşdirir, standart olaraq pəncərəsiz (`NO_GUI=1`; açmaq üçün `FORCE_GUI=1`) başladır və `USE_XWAYLAND=1` zamanı `SDL_VIDEODRIVER=x11` və `SDL_VIDEO_DRIVER=x11` ixrac edir.
6. **Compat-Token Xəritələməsi və Köhnəlmiş Dəyişənlərin Təmizlənməsi:** İdarə olunan funksiyalar istifadəçinin mövcud dəyərlərini pozmadan `PROTON_ADD_CONFIG` və `STEAM_COMPAT_CONFIG` dəyişənlərinə əlavə edilir: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json` (`retired_proton_vars`) siyahısındakı köhnəlmiş Proton/Wine dəyişənləri başlatma zamanı təmizlənir və `steam-auto-sync --sanitize` ilə silinir.
7. **Avtomatik KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` Wayland-da standart):** `kscreen-doctor` mövcud olduqda və `DXVK_HDR=1` (və ya `USE_HDR=1`) təyin edildikdə qeyri-XWayland, qeyri-Gamescope başlatmalarda `kscreen-doctor -o` ilə əsas ekranı yoxlayır; HDR söndürülübsə başlatmadan əvvəl açır və `EXIT`/`INT`/`TERM` tutucusu ilə SDR-i bərpa edir. Söndürmək üçün `AUTO_HDR_SWITCH=0` və ya `DXVK_NO_HDR=1`.
8. **Səssiz Kadr Vaxtı Testi (`BENCH=1`):** MangoHud-u gizli CSV rejimində işə salır (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), çıxış zamanı kadr vaxtlarını təhlil edir, `Avg FPS`, `1% Low FPS` və `P99 (ms)` nəticələrini `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` faylına əlavə edir və müvəqqəti CSV fayllarını silir.
9. **Səssiz 3 Mərhələli Özünübərpa (Crash Recovery):** Sürətli/gecikmiş çökmələri (`< 60s` sıfırdan fərqli çıxış, `SAP_CRASH_THRESHOLD_SEC`), nüvə `amdgpu` GPU donma/timeout hadisələrini (`journalctl`), Wine/Proton segfault coredump-larını (`coredumpctl`) və `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` imzalarını (hətta `exit_code=0` olduqda belə) aşkar edir:
   - **Uğursuzluq 1 -> Mərhələ 1 (`SAFE_LAYERS`):** Eksperimental qatlar (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) aktiv idisə, onları `=0` olaraq saxlayır, şeyder keşlərini (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) təmizləyir və `RECOVERY_STAGE=1` yazır (`$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`).
   - **Uğursuzluq 2 -> Mərhələ 2 (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` rejiminə keçir (`RECOVERY_STAGE=2`).
   - **Uğursuzluq 3+ -> Mərhələ 3 (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1` saxlayır və əlavə Proton/DXVK/VKD3D dəyişikliklərini minimal təmiz standartlara endirir (`RECOVERY_STAGE=3`).
   - Təmiz sessiyadan sonra (`>= 120s`, `exit_code=0`, çökmə siqnalı olmadan) sayğac sıfırlanır, lakin işlək `.env` profili qorunur. Bərpa faylları Proton/Mesa yenilənməsindən sonra və ya >30 gün keçdikdə avtomatik olaraq `recovery-archive/` qovluğuna arxivlənir. Tam sıfırlama: `steam-auto-run --reset <APPID>`.
10. **Planlaşdırıcı və Şəbəkə Həyat Dövrü:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (yalnız `ananicy-cpp.service` qeyri-aktiv olduqda) -> birbaşa icra zənciri, istəyə bağlı `PRIME=1` (`prime-run`). `USE_NET_OPT=1` olduqda `steam-net-boost` CAKE və HTB iyerarxiyalarını qoruyaraq `flock` ilə `on`/`off` icra edir.

---

## Vahid İdarəetmə Mərkəzi (`steam-auto-ui`)

`steam-auto-ui` proqramını iş masasının tətbiq menyusundan, `steam-auto-run --ui` əmri ilə və ya birbaşa başladın:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) və ya curses TUI rejimini avtomatik seçir
steam-auto-ui --gui           # Yerli Qt6 GUI pəncərəsini məcburi aç
steam-auto-ui --tui           # Standart kitabxana curses TUI rejimini məcburi aç (SSH üzərindən işləyir)
steam-auto-ui --lang az       # Açıq şəkildə seçilmiş UI dili ilə başlat (27 dil dəstəklənir)
steam-auto-ui --check         # Başsız özünüyoxlama icra et (JSON diaqnostikasını çap edir)
```

`steam-auto-ui` sistem dilini `LC_ALL` / `LC_MESSAGES` / `LANG` dəyişənlərindən avtomatik müəyyən edir və proqramı yenidən başlatmadan 27 dil arasında canlı keçid etmək üçün Qt6 GUI-də dil seçici siyahısı (`curses` TUI-də `L` düyməsi) təqdim edir.

### Beş Sinxronlaşdırılmış Görünüş

1. **Games & Profiles:** Steam oyunlarının və yalnız-oxuma qeyri-Steam `shortcuts.vdf` qeydlərinin filtrlənə bilən cədvəli (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Upscaler SDK nişanı (`AUTO_UPSCALER_INFO`), bütün 18 profil idarəetmə elementi (`AFMF`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `game-performance` və 4 rejimli Steam Controller 2026 seçicisi daxil) + `VRR_CAP` üzrə ağıllı standart doldurma və canlı qarşılıqlı istisna yoxlaması, 5 sürətli preset (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), **Resolved Effective Env** canlı önizləmə paneli, `Dry-Run Preview`, `Benchmarks` düyməsi və `Reset Profile`.
2. **System & Telemetry:** Bloklamayan canlı göstəricilər: `steam-auto-run --doctor`, `scxctl get` / `sched_ext` statusu, paket versiyaları (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), şeyder keşi istifadəsi, `/var/log/pacman.log` versiya enməsi xəbərdarlıqları, GPU VRAM/yüklənmə/temperatur, `tc -s qdisc` LAN (`10:`) / WAN (`20:`/root) və `av_delay`, həmçinin `vr-mode status`.
3. **Library Sync:** Steam-in işlək vəziyyətini göstərən qoruyucu banner və bir kliklə `--report`, `--sanitize --dry-run`, `--sanitize` (Steam işləyərkən rədd edilir) və `--migrate-cachy-run`.
4. **Logs & Recovery:** `last-launch.log` və `last-<APPID>.log` jurnallarına baxın, `crash_hint` xəbərdarlıqlarını yoxlayın və bir kliklə Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) tətbiq edin.
5. **Benchmarks:** `BENCH=1` kadr vaxtı sınaqlarının filtrlənə bilən müqayisə cədvəli (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR Orkestrasiyası (`vr-run`)

VR oyunları üçün Steam-də **Xüsusiyyətlər > Ümumi > Başlatma Seçimləri** bölməsinə bunu daxil edin:

```text
vr-run %command%
```

- Miras qalmış flatscreen tənzimləmələrini təmizləyir (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) və açıq şəkildə `DISABLE_AFMF=1` ixrac edir.
- `MESA_VK_DEVICE_SELECT` vasitəsilə ən yüksək VRAM-a malik diskret GPU-nu seçir və AMD GPU-larında `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` təyin edir.
- WiVRn və xrizer OpenXR/OpenVR yollarını dinamik yoxlayır (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) və istifadəçi dəyərlərini pozmadan `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW`, `LD_LIBRARY_PATH` təyin edir.
- `vr-mode` quraşdırıldıqda `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` faylında (`flock` ilə) istinad sayğaclı `vr-mode on` / `vr-mode off` idarə edir (`VR_AUTO_MODE=0` söndürür).
- Eyni `ananicy-cpp` nəzərə alan planlaşdırıcı zəncirindən keçir və `vr-run --dry-run` önizləməsini dəstəkləyir.

`steam-auto-run` SteamVR (`250820`) və `-vr`/`--vr` başlatmalarını avtomatik ötürür, `steam-auto-sync` isə VR oyunları üçün `vr-run %command%` əmrini qoruyur.

---

## Steam Kitabxana Sinxronizasiyası (`steam-auto-sync`)

`localconfig.vdf` faylına yazmazdan əvvəl Steam-i tamamilə bağlayın:

```bash
steam-auto-sync --report              # Yalnız-oxuma kitabxana + shortcuts.vdf auditi
steam-auto-sync --print-library-paths # Aşkar edilmiş bütün Steam kitabxanalarını göstər
steam-auto-sync --dry-run             # Dəyişiklikləri önizlə
steam-auto-sync                       # steam-auto-run / vr-run əlavə et
steam-auto-sync --sanitize --dry-run  # Köhnə bayraqların təmizlənməsini önizlə
steam-auto-sync --sanitize            # Qarışıq/yetim və köhnəlmiş bayraqları təmizlə (alternativ: --clean)
steam-auto-sync --migrate-cachy-run   # Köhnə cachy-run profillərini miqrasiya et
steam-auto-sync --remove              # steam-auto-run qabığını sil
```

- Zaman damğalı `localconfig.vdf.bak.*` ehtiyat nüsxələri `--keep-backups N` parametri ilə avtomatik azaldılır (standart `10`; `0` hamısını saxlayır).
- İstisna ediləcək AppID-ləri `~/.config/steam-auto-profiler/ignore_appids.txt` faylında siyahılayın.
- Systemd auto-sync izləyicisi (`./install.sh --with-auto-sync` və ya `steam-auto-sync --install-systemd`) Steam manifestləri dəyişdikdə `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` işə salır.

---

## CLI və Profil Arayışı

### Əmrlər

| Məqsəd | Əmr |
| --- | --- |
| Sistemin hazırlıq yoxlaması | `steam-auto-run --doctor` (alternativ `--check-system`) |
| Köhnə vəziyyət/keş təmizliyi | `steam-auto-run --doctor --clean-stale` |
| Diaqnostika paketini ixrac et | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input düzümünü yenidən tətbiq et | `steam-auto-run --reapply-input <APPID\|0>` |
| İdarəetmə Mərkəzini başlat (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` və ya `steam-auto-run --ui` |
| Oyunu yoxla (oxunaqlı format) | `steam-auto-run --inspect APPID` |
| Oyunu yoxla (JSON) | `steam-auto-detect --inspect --json APPID` |
| Profili interaktiv yenidən qur | `steam-auto-run --configure APPID` |
| Başlatma mühitini önizlə (mətn / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Saxlanmış profili sıfırla | `steam-auto-run --reset APPID` |
| Saxlanmış profilləri siyahıla | `steam-auto-run --list-profiles` |
| Son başlatma jurnalını göstər | `steam-auto-run --last-log [APPID]` |
| VR başlatma mühitini önizlə | `vr-run --dry-run` |
| Mesa/Steam şeyder keşlərini təmizlə | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS SLR yeniləyicisi | `steam-auto-proton-update --toolchain gcc\|llvm` (`--set-toolchain`, `--audit-contract`) |
| Şəbəkə köməkçisini yoxla (yalnız-oxuma) | `steam-net-boost status [IFACE]` |

### Saxlanmış `.env` Profil Açarları və Mühit Ötürmələri

Profil faylları `~/.config/steam-auto-profiler/profiles/<APPID>.env` yolunda saxlanılır və icazə verilən açarlar siyahısı üzrə `KEY=VALUE` formatını qəbul edir (shell əmr əvəzetmələri və naməlum açarlar təhlükəsiz şəkildə iqnor edilir):

| `.env` Açarı | Mühit Ötürməsi | Təsir |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Yerli Wine Wayland əvəzinə XWayland-ı məcbur et |
| `USE_FSR4=0` | `FSR4=0` | Drayver səviyyəli FSR 4 yüksəltməsini söndür (standart `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | İstəyə bağlı kadr generasiyası (minimum gecikmə üçün standart `0`); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF və VRR limitlərini söndürür |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | İstəyə bağlı `VK_LAYER_AFMF` (standart `0`); `PROTON_VKD3D_LOWLATENCY` söndürür, VRR limitini yarıya endirir, `MLFG=1` ilə qarşılıqlı istisna; anti-cheat / `594650` / VR-da bloklanır |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler körpüsü (AMD RDNA 3/4 `legacy-upscaler`-də avtomatik `1`; `competitive-anticheat`-də bloklanır) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | vkBasalt kəskinləşdirməsi (FSR 4 və ya OptiScaler aktiv olduqda söndürülür) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | vkBasalt preset seçimi (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Eksperimental `VKD3D_CONFIG` bayraqlarını və `vkd3dbindlesstb` tokenini burax |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` vasitəsilə sessiya şəbəkə QoS-unu aktivləşdir |
| `USE_SDL=1` | `SDL=1` | Yerli SDL / Steam Input emulyasiyasına üstünlük ver |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam Overlay `LD_PRELOAD` dəyərini qoru |
| `USE_CEF_FIX=1` | `CEF=1` | CEF başlatıcıları üçün `--in-process-gpu` əlavə et |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Köhnə oyunlar üçün NTSync-i söndür |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Pəncərə idarəedicisinin çərçivələrini söndür |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Fərdi DXVK/VKD3D kadr limiti (`0` məhdudiyyəti söndürür) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Monitor tezliyinə `-6%` ehtiyat tətbiq et (məs. 240 Hz-də `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland altında qısayol bloklamasına icazə ver (standart `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` imtina) | Başlatmada KDE Plasma 6 HDR aç və çıxışda SDR bərpa et |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA növbəsi `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27-də standart `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Yalnız qulaqlıqlar üçün 3D fəza səsi (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` token) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | İstəyə bağlı pozmayan OpenAL Soft HRTF keşlənmiş `ALSOFT_CONF` ilə (standart `0`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | µs ilə DX12 sinxronizasiya sürüşməsi (standart `150` ümumi / `200` rəqabətli) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Mövcud dəyərləri pozmadan `DXVK_CONFIG`-ə birləşdirilən µs sürüşməsi |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` daxilində istəyə bağlı CPU kadr üst-üstə düşməsi |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 model seçimi (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 yerli RADV `VK_AMD_anti_lag` (AMD-də standart `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` standart `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan video dekodlaşdırması (`RADV_EXPERIMENTAL=video_decode`, AMD-də standart `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (anti-cheatsiz oyunlarda standart `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Eksperimental RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (standart `0`) |
| — | `SAP_NO_CACHE=1` | 3 qatlı keşi (`hw.env`, `audio.env`, `app-<APPID>.env`) ötür |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Bütün eksperimental standartları birdəfəlik söndürən əsas açar |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) marşrutlaması |
| — | `BENCH=1`, `BENCH_DURATION=60` | Səssiz MangoHud CSV testi icra et və JSON xülasəsini saxla |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Səssiz başlatma standartdır (`NO_GUI=1`); dialoq üçün `FORCE_GUI=1` |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD göstərici dəyişənlərini ixrac et |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` əlavə et / `prime-run` ilə sar |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID-lərini təyin et |

### Yalnız Qulaqlıqlar Üçün 3D Fəza Səsi və PipeWire Virtual Çıxışları

- **Siyasət:** Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` tokeni) **yalnız** qulaqlıq PipeWire çıxışlarında aktivləşdirilir. Dinamiklərdə və daxili binaural səsli oyunlarda (məs. `594650` CrySpatial) `0` qalır.
- **Virtual PEQ / filter-chain etiketləməsi:** Virtual qulaqlıq çıxışının `capture.props` bölməsinə standart metadata əlavə edin (və `pipewire`, `pipewire-pulse`, `wireplumber` xidmətlərini yenidən başladın):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Əgər bunlar buraxılıbsa, `steam-auto-detect` aşağı axın filter-chain hədəflərini (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`) izləyir və `--doctor` `[INFO]` məsləhəti göstərir.
- **İkiqat HRTF yığımı yoxdur:** Xarici PipeWire SOFA spatializer-lərini Steam Audio / Windows Sonic üzərinə qatlamayın. Parametrik EQ (PEQ) HRTF ilə ziddiyyət yaratmır.

---

## Lutris, Heroic, Faugus və UMU

- **Lutris:** Təkmil seçimləri aktivləşdirin, `proton-cachyos-slr` (və ya öz Proton quruluşunuzu) seçin, Lutris runtime-ı söndürün, sistem kitabxanalarına üstünlük verin və əmr prefiksini `steam-auto-run` təyin edin.
- **Heroic / Faugus:** `proton-cachyos-slr` seçin və qabıq/əmr prefiksi kimi `steam-auto-run` əlavə edin.
- **UMU / Protonfixes:** Lazım olduqda `PROTON_VERB=waitforexitandrun` və `GAMEID=umu-<appid>` dəyişənlərini ixrac edin.

---

## Problemlərin Aradan Qaldırılması

- **Wayland və ya DX12-də sürətli çökmə:** `steam-auto-ui` daxilində **Logs & Recovery** bölməsini açın (və ya `steam-auto-run --last-log APPID` icra edin) və Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) tətbiq edin, yaxud `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` ilə başladın.
- **Anti-cheat oyunları açılmır:** `proton-cachyos-slr` (Steam Linux Runtime) istifadə edin və EAC v2, `/dev/ntsync` və `vm.max_map_count` parametrlərini yoxlamaq üçün `steam-auto-run --doctor` icra edin.
- **Steam başlatma seçimlərini geri qaytarır:** `steam-auto-sync` və ya `steam-auto-sync --sanitize` əmrlərini işə salmadan əvvəl Steam-i tamamilə bağlayın.
- **Wayland-da Steam Overlay:** Standart olaraq `LD_PRELOAD` yerli Wayland-da təmiz saxlanılır; lazım olduqda `KEEP_OVERLAY=1` təyin edin. Çoxmərhələli başlatıcılardan gələn `SIGTERM` (`exit_code=143`) çıxışları yalnış bərpa bloklanması yaratmır.
- **Yanlış və ya çatışmayan VRR limiti:** `VRR_CAP=<fps>` dəyərini açıq təyin edin, söndürmək üçün `VRR_CAP=0`, `-6%` ehtiyat üçün isə `VRR_MINUS_MARGIN=1` istifadə edin.
- **Şəbəkə QoS yoxlaması:** `steam-net-boost status` əmrini icra edin (yalnız-oxuma). Avtomatik sessiya QoS-u üçün `./install.sh --with-net-boost` istifadə edin.
- **Diaqnostika və təmizləmə:** Problem bildirərkən `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` ilə diaqnostika paketi yaradın, köhnə vəziyyətləri isə `steam-auto-run --doctor --clean-stale` ilə təmizləyin.

---

Dizayn detalları üçün [ARCHITECTURE.md](../../ARCHITECTURE.md), diaqnoz edilmiş həllər üçün [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), tez-tez verilən suallar üçün [FAQ.md](../../FAQ.md), əsas ingiliscə təlimat üçün [English User Guide](../../USER_GUIDE.md) və bütün 27 tərcümə edilmiş bələdçi üçün [i18n Index](../README.md) səhifəsinə baxın.
