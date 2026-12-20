# Steam Auto-Profiler Kullanıcı Kılavuzu

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Bu kılavuz, **Steam Auto-Profiler v2.7.0** için eksiksiz kurulumu, resmî Steam başlatıcısı içinde sıfır dokunuşlu sessiz düz ekran ve VR başlatma orkestrasyonunu, yerel Wayland + PipeWire oturum entegrasyonunu, `steam-auto-ui` Kontrol Merkezini, kütüphane senkronizasyonunu (`localconfig.vdf`), kıyaslama (benchmark) ölçümlerini, Steam Controller 2026 Wayland+HDR yönlendirmesini, düşük gecikme öncelikli varsayılanları (isteğe bağlı `MLFG=1` / `AFMF=1` kare oluşturma), bildirimsel `share/rules.json` kayıt defterini, 3 katmanlı kendi kendini geçersiz kılan önbelleği (`SAP_NO_CACHE=1`), yalnızca kulaklık için 3B uzamsal sesi, RDNA 4 kararlılık korumalarını, gürültü azaltmalı `dls:cas` `vkBasalt` ön ayarlarını, Proton-CachyOS `-llvm` araç zinciri kanalını, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, otomatik KDE Plasma 6 HDR, otomatik süre sonlu 3 aşamalı akıllı çökme kurtarmayı, otomatik Mesa gölgelendirici önbellek temizliğini, `CONSERVATIVE=1` devre dışı bırakma seçeneğini ve sorun giderme adımlarını kapsar.

Steam Auto-Profiler; bir Steam AppID'sini (veya Steam dışı bir kısayolu) inceleyen, sürücü/ölçekleyici/anti-cheat için sıkı koruma kurallarıyla bağlama duyarlı bir profil uygulayan ve mevcut oyun komutunu başlatan hafif bir Linux Bash/Python başlatıcısı ve kontrol merkezidir. Asla üçüncü taraf bir Proton çalışma zamanı paketlemez veya enjekte etmez.

---

## Gereksinimler

- Linux masaüstü oturumu (KDE Plasma 6 / Wayland, GNOME, wlroots veya X11), Bash 5+, Python 3.10+, Steam ve standart temel araçlar.
- İsteğe bağlı yerel Kontrol Merkezi arayüzü (GUI): `PyQt6` veya `PySide6` (kurulu değilse bağımlılıksız standart kütüphane `curses` TUI'sine otomatik olarak geçer).
- İsteğe bağlı başlatma öncesi kontrol listesi pencereleri: `kdialog` veya `zenity`.
- İsteğe bağlı sessiz kare süresi (frametime) benchmark ölçümü: `mangohud`.
- İsteğe bağlı oturum ağ yardımcısı: `tc`, `ip` ve `ethtool` (`sudo` yalnızca `--with-net-boost` kurulumu sırasında gerekir).

---

## Kurulum ve Güncellemeler

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` sekiz çalıştırılabilir dosyanın tamamını (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` ve `steam-auto-proton-update`) `~/.local/bin` dizinine kopyalar, paylaşılan bildirimsel `share/rules.json` kayıt defterini `~/.local/share/steam-auto-profiler/rules.json` konumuna kurar, masaüstü kısayolunu (`~/.local/share/applications/steam-auto-profiler.desktop`) ekler, `~/.config/steam-auto-profiler/profiles` dizinini oluşturur ve altı gürültü azaltmalı `dls:cas` vkBasalt ön ayarını (`sharp-taa.conf` dahil `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; varsayılan `depthCapture = off`, `enableOnLaunch = True`, `VKBASALT_TOGGLE_KEY=Pause`) kurar. `~/.local/bin` dizininin `PATH` içinde olduğundan emin olun.

İsteğe bağlı kurulum bayrakları birleştirilebilir:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost` dosyasını (diğer betiklerin sistem kopyalarıyla birlikte), `/usr/local/share/steam-auto-profiler/rules.json` dosyasını ve `steam-net-boost` için dar kapsamlı, parolasız bir `sudoers` kuralını kurar.
- `--compat-cachy-run`: Eski `/usr/local/bin/cachy-run.bak` dosyasını kaldırır ve `steam-auto-run` komutuna yönlendiren `/usr/local/bin/cachy-run` uyumluluk katmanını (shim) kurar.
- `--with-auto-sync` (`--enable-auto-sync`): Keşfedilen tüm Steam kütüphanelerinde `steam-auto-profiler-sync.path` systemd kullanıcı izleyicisini ve eşleşen oneshot hizmetini kurup etkinleştirir.
- `--with-proton-updater`: Proton-CachyOS SLR (`gcc` veya `--toolchain llvm` derlemeleri) için günlük `steam-auto-proton-update.timer` systemd kullanıcı güncelleyicisini kurup etkinleştirir.
- `--with-steam-controller`: Steam Controller 2026 (`Triton`/`Proteus`) ve Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) için `/etc/udev/rules.d/61-steam-controller-2026.rules` dosyasını kurar; tutarlı `ACTION!="remove"`, `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` aygıt yazılımı izinleri, `ID_MM_DEVICE_IGNORE=1` (`ModemManager` yoksayma) ve düşük gecikmeli USB seçici askıya alma devre dışı bırakma (`power/control=on`, `power/autosuspend=-1`) uygular.
- `--with-mesa-hook`: `/usr/local/bin/steam-auto-clean-shaders` ile `mesa`, `mesa-git`, `lib32-mesa` ve `lib32-mesa-git` paketlerinin `Upgrade` işleminde tetiklenen `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` dosyasını kurarak eski gölgelendirici önbelleklerini otomatik temizler.
- `--with-completions`: Sekiz komutun tamamı için `bash`, `zsh` ve `fish` tamamlamalarını XDG kullanıcı tamamlama dizinlerine (veya `--system` ile birlikte `/usr/share/...` altına) kurar.
- `--with-man`: Sekiz komutun tamamı için `man(1)` sayfalarını `~/.local/share/man/man1/` (veya `--system` ile birlikte `/usr/share/man/man1/`) dizinine kurar.
- `--system`: İsteğe bağlı tamamlama ve man sayfalarını kullanıcı XDG dizinleri yerine sistem `/usr/share/...` dizinlerine kurar.
- `--uninstall`: Kurulu ikili dosyaları, `rules.json` dosyasını, masaüstü kısayolunu, isteğe bağlı tamamlama/man sayfalarını, ağ yardımcısını/sudoers kuralını, Steam Controller udev kurallarını, Mesa pacman kancasını, uyumluluk katmanını ve systemd kullanıcı birimlerini kaldırır.

Mevcut bir depoyu güncellemek için:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Oyunları senkronize etmeden önce sistemin hazır olduğunu doğrulayın:

```bash
steam-auto-run --doctor
```

Bayat önbellek ve süresi dolmuş kurtarma kayıtlarını temizlemek için:

```bash
steam-auto-run --doctor --clean-stale
```

---

## Uçtan Uca Başlatma Hattı

1. **AppID Çözümleme:** Sırasıyla `SteamAppId`, `STEAM_COMPAT_APP_ID` ve ardından `GAMEID` değerlerini kontrol eder (Lutris/Heroic/UMU için `umu-` önekini temizler).
2. **Kütüphane ve Kısayol Keşfi:** `steam-auto-detect`, Steam kök dizinlerini ve `libraryfolders.vdf` içindeki ikincil kütüphaneleri tarar, `appmanifest_<APPID>.acf` dosyasını okur veya salt okunur olarak ikili `userdata/*/config/shortcuts.vdf` dosyasına geçer; ardından en fazla 10 düzey derinlikte tek geçişli bir `find` çalıştırır (`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` dizinlerini atlar).
3. **Beş Katmanlı Sınıflandırma Önceliği:**
   - **1. `competitive-anticheat`:** Bilinen rekabetçi AppID veya algılanan anti-cheat çalışma zamanı (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE vb.). OptiScaler, MLFG, vkBasalt ve asenkron DXVK'yi devre dışı bırakır; düşük gecikmeyi ve oturum ağı QoS'unu etkinleştirir.
   - **2. `vr`:** `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` veya `vr-run`/`-vr` kısayol bayraklarını algılar. `AUTO_IS_VR=1` değişkenini dışa aktarır.
   - **3. `native-fsr4` / `native-fsr`:** Modüler FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Sürücü düzeyinde FSR4 yükseltmesini etkinleştirir (`PROTON_FSR4_UPGRADE=1` veya AMD RDNA 3 üzerinde `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** Eski DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) veya FSR 2/3.0 DLL'leri. `AUTO_OPTISCALER=1` olarak işaretler ve `AUTO_UPSCALER_INFO` rehberliğini ayarlar.
   - **5. `standard`:** Güvenli yerel Wine Wayland + düşük gecikmeli VRR profili.
4. **VRR Yenileme Hızı Sınırlama:** Açıkça belirtilen `VRR_CAP=<fps>` her zaman önceliklidir (`VRR_CAP=0` sınırlamayı devre dışı bırakır). Aksi halde etkin ekran yenileme hızı `kscreen-doctor` (KDE Plasma 6 etkin `*` modu veya eski `Hz`), `wlr-randr` ya da `xrandr` üzerinden algılanır ve varsayılan olarak 1:1 uygulanır (240 Hz üzerinde `240 FPS`). İsteğe bağlı `-6%` VRR güvenlik payı (`hz * 94 / 100`, örn. 240 Hz'de `225 FPS`) için `VRR_MINUS_MARGIN=1` etkinleştirilir. Gamescope oturumlarında, açıkça `VRR_CAP` verilmedikçe DXVK/VKD3D sınırları eklenmez.
5. **Karşılıklı Dışlama Korumaları ve Akıllı Varsayılanlar (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` veya `USE_OPTISCALER=1` etkin olduğunda `ENABLE_VKBASALT=0` zorunlu tutulur (çift keskinleştirme ve HDR10 kırpılmasını önler).
   - **MLFG + Düşük Gecikme / VRR Sınırları:** `MLFG=1` (`USE_MLFG=1`) etkin olduğunda `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0` dışa aktarılır; `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` ve `DXVK_FRAME_PACE` kaldırılır; AMD RDNA 3 üzerinde `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` dışa aktarılır. `USE_MLFG=0` ve VRR sınırlaması etkinse `DXVK_FRAME_PACE=low-latency-vrr` dışa aktarılır.
   - **Paylaşılan Bildirimsel Kayıt Defteri ve 3 Katmanlı Önbellek:** Ortak GPU PCI kimlikleri, anti-cheat AppID'leri, kullanımdan kaldırılmış/yönetilen Proton değişken kümeleri, vkBasalt ön ayar adları ve AppID korumaları `share/rules.json` dosyasında tutulur (satır içi güvenli geri dönüşlerle). `steam-auto-detect`, kendi kendini geçersiz kılan 3 katmanlı bir önbellek (`hw.env`, `audio.env`, `app-<APPID>.env`) kullanır; `SAP_NO_CACHE=1` ile istenildiğinde atlanabilir.
   - **Sürücü Düzeyinde AMD RADV Varsayılanları (`competitive-anticheat` dahil tüm sınıflarda güvenli):** RDNA 4 / Mesa 27 üzerinde varsayılan olarak `USE_TRANSFER_QUEUE=0` (RDNA 3 UE/Godot/korumalı dışı oyunlarda `1`; isteğe bağlı `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`). `USE_NATIVE_ANTILAG=1` (AMD'de `USE_MLFG=0` iken Mesa 26.3+/27.0 yerel `VK_AMD_anti_lag` ve `ENABLE_LAYER_MESA_ANTI_LAG=0`) ve `USE_VK_VIDEO_DECODE=1` (AMD'de tekilleştirilmiş `RADV_EXPERIMENTAL=video_decode`). Deneysel RDNA 4 hesaplama bayrakları (`hic,bfloat16,msrtss`), GPU takılma güvenliği için `RADV_EXP_COMPUTE=1` arkasında isteğe bağlıdır.
   - **Ultra Bleeding-Edge Varsayılanı (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Anti-cheat olmayan Proton oyunlarında varsayılan olarak etkindir; `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` genel / `200` rekabetçi), RDNA 4 üzerinde `PROTON_FSR4_UPGRADE=1` (RDNA 3 Proton-CachyOS için `PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1`), isteğe bağlı `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; `#364` uyarınca RDNA 3'te çakışan `wmma_rdna3_workaround` otomatik kaldırılır), kulaklık PipeWire çıkışlarında otomatik `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND`, AMD üzerinde `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1` (`wow64`) ve `WAYLANDDRV_RAWINPUT=1` (yalnızca `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` ve Steam Controller modu `off` iken) dışa aktarılır. `competitive-anticheat`, `AppID 594650` ve yerel Linux oyunlarında engellenir (`=0`). Eski Vulkan <1.3 GPU'lar otomatik `PROTON_DXVK_SAREK=1` (`dxvksarek`) seçer. THE FINALS (`2073850`), Proton-CachyOS `11.0-20261203`/`20261204` için sürüm duyarlı XWayland koruması (`#369`) içerir.
   - **Reflex -> Anti-Lag 2 Katmanı (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4 (`Korthos-Software/low_latency_layer#39`) üzerinde ve `PROTON_VKD3D_LOWLATENCY=1` etkinken varsayılan olarak kapalıdır (`LOW_LATENCY_LAYER=0`); güvenli eski AMD anti-cheat dışı oyunlarda otomatik açılır. `MLFG=1`, `competitive-anticheat` ve yerel Linux oyunlarında engellenir.
   - **Auto-OptiScaler (AMD RDNA 3/4 `legacy-upscaler` için `AUTO_OPTISCALER=1`):** Yerel FSR 3.1+ içermeyen DLSS/XeSS/FSR 2 DLL'li AMD RDNA 3/4 anti-cheat dışı Proton oyunlarında `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) etkinleştirilir ve `USE_AFMF=1` (`DISABLE_AFMF=1`) ile karşılıklı dışlanır. `competitive-anticheat`, `594650`, `2483190`, `548430` ve yerel Linux için kapalı kilitlidir; `OPTISCALER=0`, `USE_OPTISCALER=0` veya `CONSERVATIVE=1` ile kapatılabilir.
   - **Unreal Engine 4/5 ve RDNA 4 Hesaplama Halkası Korumaları (`AUTO_ENGINE_UE=1`):** UE4/UE5 yapılarını algılar, açıkça istenmedikçe AMD RADV'de `USE_TRANSFER_QUEUE=0` ve `USE_BLEEDING_EDGE=0` kullanır; Forza Horizon 6 (`2483190`) ve Deep Rock Galactic (`548430`) için özel RDNA 4 takılma korumaları uygular.
   - **Düşük Gecikme Öncelikli Kare Oluşturma (varsayılan `USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1`):** DX11/DX12 düşük gecikme temposu (`PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`) aktif kalsın diye hem `MLFG` hem de kullanıcı alanı `afmf-linux` (`VK_LAYER_AFMF`, `enable_environment: {"AFMF_ENABLE": "1"}`) varsayılan olarak kapalıdır. Anti-cheat ve VR dışı bir oyunda `AFMF=1` / `USE_AFMF=1` ile isteğe bağlı açıldığında `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` (Gamescope altında `AFMF_GAMESCOPE=1`) dışa aktarılır, `PROTON_VKD3D_LOWLATENCY` kapatılır ve `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` değeri `floor(VRR_CAP / 2)` (örn. 240 Hz VRR üzerinde temel `120 FPS`) yapılır. `competitive-anticheat`, `AppID 594650`, `vr` ve `vr-run` için `DISABLE_AFMF=1` kilitlidir.
   - **Açık `=0` Kapatma, `CONSERVATIVE=1` ve Profil Mirası:** Kısa anahtarlar (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) veya `.env` anahtarları (`USE_*=0`) akıllı varsayılanları geçersiz kılar; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) tüm deneysel varsayılanları tek seferde kapatır.
   - **Yerel Wayland Arayüzü ve PipeWire Oturum Yönlendirmesi:** Güvenli oturum anahtarları `$XDG_CONFIG_HOME/environment.d/*.conf` dosyasından (`Caller Env > Per-Game .env > environment.d > Smart Defaults`) yüklenir. Resmî Steam başlatıcısında yerel `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) ve dinamik `PROTON_DISCORD_BRIDGE=1` (`SAP_DISCORD_IPC=0|1`) korunur; `LD_PRELOAD` varsayılan olarak temiz tutulur (`KEEP_OVERLAY=1` korur, `NO_OVERLAY=1` kapatır).
   - **Sıfır Dokunuşlu Sessiz Başlatma ve XWayland SDL Yalıtımı:** Varsayılan `NO_GUI=1` sayesinde `kdialog`/`zenity` penceresi olmadan başlatılır (`FORCE_GUI=1` veya `steam-auto-run --configure <APPID>`). `USE_XWAYLAND=1` altında hem `SDL_VIDEODRIVER=x11` hem de `SDL_VIDEO_DRIVER=x11` dışa aktarılır.
   - **Hunt: Showdown 1896 (`AppID 594650`) Uyumluluk Koruması:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` ve `USE_NET_OPT=1` zorlanır. Yerleşik CrySpatial binaural sesi nedeniyle 3B uzamsal ses `0` kalır. `SHARPEN=1` (`vkBasalt`) isteğe bağlı açılabilir; ancak Crytek/EAC enjeksiyon ve katman kısıtlama riski göz önünde bulundurulmalıdır. `steam-auto-run --doctor` ve `steam-auto-ui`, `config/config.vdf` içindeki `CompatToolMapping` değerini denetler ve Valve'ın `Proton 11.0-2` veya `Proton Hotfix` sürümünü önerir.
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** `auto` varsayılanı Valve 2026 donanımını (`28de:{1302,1303,1304,1305,1005,1007}`) `/sys/bus/usb/devices/*` ve `/sys/class/hidraw/*` (BLE dahil) üzerinden algılar. `wayland-hdr`, yerel `winewayland.drv` + OLED HDR10'u korur (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`, `sdlinput` hariç), `steam steam://forceinputappid/<APPID>` uygular, `udevadm` ile yeniden bağlanmaları izler ve çıkışta masaüstü düzenini (`steam://forceinputappid/413080` -> `0`) geri yükler.
   - **Modern DX12 + Safe DX12:** `USE_SAFEDX12=0` iken AMD üzerinde `PROTON_NATIVE_AGS=1` ve `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` dışa aktarılır (`SAFEDX12=1` iken `VKD3D_CONFIG=dxr12` ayarlanır ve `vkd3dbindlesstb` atlanır).
6. **Compat-Token Eşleme ve Emekli Değişken Temizliği:** Yönetilen özellikler mevcut kullanıcı değerlerini ezmeden hem `PROTON_ADD_CONFIG` hem de `STEAM_COMPAT_CONFIG` değişkenlerine eklenir: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json` içindeki `retired_proton_vars` listesinde yer alan kullanımdan kaldırılmış Proton/Wine değişkenleri başlatma sırasında otomatik temizlenir ve `steam-auto-sync --sanitize` ile kaldırılır.
7. **Otomatik KDE Plasma 6 HDR (Wayland'da varsayılan `AUTO_HDR_SWITCH=1`):** Gamescope ve XWayland dışında `kscreen-doctor` mevcut ve `DXVK_HDR=1` (veya `USE_HDR=1`) olduğunda otomatik etkinleşir. `kscreen-doctor -o` ile birincil etkin çıkışı kontrol eder; HDR zaten açıksa kırpışmasız devam eder, kapalıysa açıp `EXIT`/`INT`/`TERM` tuzağı ile çıkışta SDR'ye döndürür. `AUTO_HDR_SWITCH=0` veya `DXVK_NO_HDR=1` ile kapatılabilir.
8. **Sessiz Kare Süresi Kıyaslaması (`BENCH=1`):** MangoHud'u gizli CSV modunda (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`) çalıştırır, çıkışta kare sürelerini ayrıştırır, `Avg FPS`, `1% Low FPS` ve `P99 (ms)` değerlerini `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` dosyasına ekler ve geçici CSV dosyalarını siler.
9. **3 Aşamalı Kendini Onaran Çökme Kurtarma:** `60s` altındaki sıfırdan farklı çıkışları (`SAP_CRASH_THRESHOLD_SEC` ile ayarlanabilir; UE4 `CrashReportClient.exe` gecikmelerini kapsar), çekirdek `amdgpu` takılma/zaman aşımı olaylarını (`journalctl`), Wine/Proton çökmelerini (`coredumpctl`) ve `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` imzalarını (sarmalayıcı `exit_code=0` döndürse bile) otomatik yakalayıp AppID başına yükseltir:
   - **Hata 1 -> Aşama 1 (`SAFE_LAYERS`):** Deneysel bir bayrak (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) etkinse tümünü `=0` olarak kaydeder, oyunun Steam gölgelendirici önbelleklerini (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) siler ve `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state` içine `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` yazar. Altı bayrağın tümü zaten `0` ise doğrudan Aşama 2'ye geçer.
   - **Hata 2 -> Aşama 2 (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` değerlerine geçer (`RECOVERY_STAGE=2`).
   - **Hata 3+ -> Aşama 3 (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1` kaydeder ve isteğe bağlı Proton/DXVK/VKD3D geçersiz kılmalarını asgari temiz varsayılanlara indirger (`RECOVERY_STAGE=3`).
   - Temiz bir oturumdan (`>= 120s`, `exit_code=0`, çökme sinyali yok) sonra ardışık çökme sayacı sıfırlanır; ancak oyunu çalıştıran `.env` kurtarma geçersiz kılması **korunur**. Kurtarma durum dosyaları Proton veya Mesa yükseltmesinde ya da 30 günün ardından otomatik olarak sona erip `recovery-archive/` dizinine arşivlenir. Her ikisini de silmek için `steam-auto-run --reset <APPID>` (veya `steam-auto-ui` içinde **Reset Profile**) kullanın. Steam Controller 2026 masaüstü düzeni geri yüklemesi (`413080` -> `0`) her çökmede koşulsuz çalışır.
10. **Zamanlayıcı ve Ağ Yaşam Döngüsü:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (yalnızca `ananicy-cpp.service` etkin değilse) -> doğrudan çalıştırma zincirini izler ve isteğe bağlı `PRIME=1` (`prime-run`) destekler. `USE_NET_OPT=1` ise `steam-net-boost`, statik root CAKE ile HTB + leaf CAKE hiyerarşilerini koruyarak `flock` ile başvuru sayaçlı `on`/`off` çalıştırır.

---

## Birleşik Kontrol Merkezi (`steam-auto-ui`)

`steam-auto-ui` uygulamasını masaüstü uygulama menüsünden, `steam-auto-run --ui` ile veya doğrudan başlatın:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) veya curses TUI'yi otomatik algılar
steam-auto-ui --gui           # Yerel Qt6 GUI penceresini zorlar
steam-auto-ui --tui           # Standart kütüphane curses TUI'sini zorlar (SSH üzerinden çalışır)
steam-auto-ui --lang tr       # Açık bir arayüz diliyle başlatır (27 dil desteklenir)
steam-auto-ui --check         # Başsız öz-denetim çalıştırır (JSON tanılama yazdırır)
```

`steam-auto-ui`, sistem yerel ayarını `LC_ALL` / `LC_MESSAGES` / `LANG` değişkenlerinden otomatik algılar ve yeniden başlatmaya gerek kalmadan tüm 27 dil arasında anlık geçiş için Qt6 GUI'de canlı dil açılır listesi (`curses` TUI'de `L` kısayolu) sunar.

### Beş Senkronize Görünüm

1. **Oyunlar ve Profiller:** Steam oyunları ve salt okunur Steam dışı `shortcuts.vdf` girişleri için filtrelenebilir tablo (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), Ölçekleyici SDK rozeti (`AUTO_UPSCALER_INFO`), tüm 18 profil kontrolü (`AFMF Frame Generation (afmf-linux)` otomatik kilit/ipucu, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` ve 4 modlu `Steam Controller 2026 / Puck Routing` seçicisi dahil) + `VRR_CAP` genelinde akıllı varsayılan ön doldurma ve canlı karşılıklı dışlama doğrulaması, 5 hızlı ön ayar (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), diske yazmadan `steam-auto-run --dry-run` ve `Guard:` uyarılarını gösteren canlı **Resolved Effective Env** paneli, `Dry-Run Preview`, `Benchmarks` geçiş düğmesi ve `Reset Profile`.
2. **Sistem ve Telemetri:** `steam-auto-run --doctor` için engellemesiz canlı çıktı, `scxctl get` / `sched_ext` durumu, kurulu yığın sürümleri (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), gölgelendirici önbellek kullanımı (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR sürüm düşürme uyarıları, GPU VRAM/kullanım/sıcaklık, `tc -s qdisc` LAN (`10:`) - WAN (`20:`/root) aktarımı ve `av_delay`, ayrıca `vr-mode status`.
3. **Kütüphane Senkronizasyonu:** Canlı Steam çalışma durumu koruma şeridi ve `--report`, `--sanitize --dry-run`, `--sanitize` (Steam çalışırken engellenir) ile `--migrate-cachy-run` için tek tıkla eylemler.
4. **Günlükler ve Kurtarma:** `last-launch.log` ve `last-<APPID>.log` kayıtlarına göz atın, `crash_hint` uyarılarını inceleyin ve tek tıkla Güvenli Mod (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) uygulayın.
5. **Kıyaslamalar (Benchmarks):** `BENCH=1` kare süresi koşularının filtrelenebilir yan yana karşılaştırma tablosu (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR Orkestrasyonu (`vr-run`)

VR oyunları için Steam **Özellikler > Genel > Başlatma Seçenekleri** alanını şöyle ayarlayın:

```text
vr-run %command%
```

- Miras alınan düz ekran geçersiz kılmalarını temizler (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) ve açıkça `DISABLE_AFMF=1` dışa aktarır.
- `MESA_VK_DEVICE_SELECT` ile en yüksek VRAM'e sahip harici GPU'yu otomatik seçer ve AMD GPU'larda `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` ayarlar.
- WiVRn ve xrizer OpenXR/OpenVR yollarını (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) dinamik olarak algılar ve kullanıcının açıkça belirttiği değerleri ezmeden `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` ile `LD_LIBRARY_PATH` değişkenlerini yapılandırır.
- `vr-mode` kuruluysa `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` içinde (`flock` ile) `vr-mode on` / `vr-mode off` başvuru sayımı yapar (`VR_AUTO_MODE=0` bunu kapatır).
- Aynı `ananicy-cpp` duyarlı zamanlayıcı zincirinden (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> doğrudan `exec`) geçer.
- Çözümlenen değişkenleri `vr-run --dry-run` ile önizleyin; tanılama paketi için `steam-auto-run --export-diag --vr` kullanın.

`steam-auto-run`, SteamVR (`250820`) ve `-vr`/`--vr` başlatmalarını otomatik olarak atlar; `steam-auto-sync` ise VR oyunlarına `vr-run %command%` seçeneğini otomatik atar ve korur.

---

## Steam Kütüphane Senkronizasyonu (`steam-auto-sync`)

`localconfig.vdf` dosyasına yazmadan önce Steam'i tamamen kapatın:

```bash
steam-auto-sync --report              # Salt okunur kütüphane + shortcuts.vdf denetimi
steam-auto-sync --print-library-paths # Keşfedilen tüm Steam kütüphanelerini göster
steam-auto-sync --dry-run             # Değişiklikleri önizle
steam-auto-sync                       # steam-auto-run / vr-run enjekte et
steam-auto-sync --sanitize --dry-run  # Eski bayrak temizliğini önizle
steam-auto-sync --sanitize            # Dağınık/artık bayrakları ve emekli değişkenleri temizle (diğer ad: --clean)
steam-auto-sync --migrate-cachy-run   # Eski cachy-run profillerini taşı
steam-auto-sync --remove              # steam-auto-run sarmalayıcısını kaldır
```

- Zaman damgalı `localconfig.vdf.bak.*` yedekleri `--keep-backups N` ile otomatik budanır (varsayılan `10`; `0` tümünü saklar).
- Belirli AppID'leri dışlamak için bunları `~/.config/steam-auto-profiler/ignore_appids.txt` dosyasına satır başına bir tane olacak şekilde yazın (`#` yorumları desteklenir).
- Systemd otomatik senkronizasyon izleyicisi (`./install.sh --with-auto-sync` veya `steam-auto-sync --install-systemd`), Steam manifestleri değiştiğinde `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` komutunu çalıştırır.

---

## Proton-CachyOS SLR Güncelleyicisi (`steam-auto-proton-update`)

`steam-auto-proton-update`, Proton-CachyOS SLR derlemelerini güncellemeyi ve araç zinciri kanalı seçimini otomatikleştirir:

```bash
steam-auto-proton-update --toolchain gcc          # Varsayılan GCC derlemesini güncelle
steam-auto-proton-update --toolchain llvm         # Deneysel LLVM (-llvm) derlemesini güncelle
steam-auto-proton-update --set-toolchain llvm     # proton-updater.conf içine kalıcı kaydet
steam-auto-proton-update --audit-contract         # Çalışma zamanı uyumluluk sözleşmesini denetle
```

Günlük zamanlayıcıyı (`steam-auto-proton-update.timer`) etkinleştirmek için `./install.sh --with-proton-updater` çalıştırın.

---

## CLI ve Profil Başvuru Kılavuzu

### Komutlar

| Amaç | Komut |
| --- | --- |
| Sistem hazırlık denetimi | `steam-auto-run --doctor [--clean-stale]` (diğer ad `--check-system`) |
| Tanılama paketi dışa aktarma | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input düzenini yeniden uygula | `steam-auto-run --reapply-input <APPID\|0>` |
| Kontrol Merkezini başlat (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` veya `steam-auto-run --ui` |
| Oyunu incele (okunabilir) | `steam-auto-run --inspect APPID` |
| Oyunu incele (JSON) | `steam-auto-detect --inspect --json APPID` |
| Profili etkileşimli yeniden yapılandır | `steam-auto-run --configure APPID` |
| Çözümlenen başlatma ortamını önizle | `steam-auto-run --dry-run [--json] APPID` |
| Kayıtlı profili sıfırla | `steam-auto-run --reset APPID` |
| Kayıtlı profilleri listele | `steam-auto-run --list-profiles` |
| Son başlatma günlüğünü göster | `steam-auto-run --last-log [APPID]` |
| VR başlatma ortamını önizle | `vr-run --dry-run` |
| Mesa/Steam gölgelendirici önbelleğini temizle | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS güncelle/denetle | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain MODE] [--audit-contract]` |
| Ağ yardımcısını incele (salt okunur) | `steam-net-boost status [IFACE]` |

### Kayıtlı `.env` Profil Anahtarları ve Ortam Geçersiz Kılmaları

Profil dosyaları `~/.config/steam-auto-profiler/profiles/<APPID>.env` konumunda bulunur ve izin listeli `KEY=VALUE` biçimini kabul eder (kabuk komut ikameleri ve bilinmeyen anahtarlar güvenle yok sayılır):

| `.env` Anahtarı | Ortam Geçersiz Kılma | Etki |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Yerel Wine Wayland yerine XWayland zorlar |
| `USE_FSR4=0` | `FSR4=0` | Sürücü düzeyinde FSR 4 yükseltmesini kapatır (varsayılan `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | İsteğe bağlı kare oluşturma (minimum gecikme için varsayılan `0`); `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF ve VRR sınırlarını kapatır |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | İsteğe bağlı `VK_LAYER_AFMF` kare oluşturma (varsayılan `0`); `PROTON_VKD3D_LOWLATENCY` kapatır, VRR yarı sınırı uygular; `MLFG=1` ile karşılıklı dışlanır; anti-cheat / `594650` / VR için kilitli kapalı |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler köprüsü (AMD RDNA 3/4 `legacy-upscaler` için otomatik `1`; `competitive-anticheat` için kapalı) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | vkBasalt keskinleştirmeyi açar (FSR 4/OptiScaler etkinken devre dışı; `594650` üzerinde Crytek/EAC uyarısıyla isteğe bağlı) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | vkBasalt ön ayarını seçer (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Deneysel `VKD3D_CONFIG` bayraklarını ve `vkd3dbindlesstb` belirtecini atlar |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` ile oturum ağı QoS'unu etkinleştirir |
| `USE_SDL=1` | `SDL=1` | Yerel SDL / Steam Input öykünmesini tercih eder |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam Arayüzü `LD_PRELOAD` değerini korur |
| `USE_CEF_FIX=1` | `CEF=1` | CEF başlatıcıları için `--in-process-gpu` ekler |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Eski oyunlar için NTSync'i devre dışı bırakır |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Pencere yöneticisi kenarlıklarını devre dışı bırakır |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Özel DXVK/VKD3D kare hızı sınırı (`0` sınırlamayı kapatır) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Monitör yenileme hızında `-6%` pay uygular (örn. 240 Hz'de `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland altında kısayol engellemeye izin verir (varsayılan `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` kapatır) | Başlatmada KDE Plasma 6 HDR'yi otomatik açar, çıkışta SDR'ye döner (Wayland'da varsayılan `1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA kuyruğu `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27 varsayılan `0`, RDNA 3 UE/Godot dışı `1`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 yerel RADV `VK_AMD_anti_lag` (`ENABLE_LAYER_MESA_ANTI_LAG=0`; AMD varsayılan `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` ve `PROTON_VKD3D_LOWLATENCY=1` iken varsayılan `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan video çözme (`RADV_EXPERIMENTAL=video_decode`; AMD varsayılan `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput yığını (anti-cheat dışı Proton varsayılan `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Deneysel RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` isteğe bağlı açma (GPU takılma güvenliği için varsayılan `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Yalnızca kulaklık 3B uzamsal ses (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound` belirteci). Hoparlör ve `594650` CrySpatial için `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Mevcut `ALSOFT_CONF` / `~/.alsoftrc` dosyalarını ezmeyen isteğe bağlı OpenAL Soft HRTF (varsayılan `0`, `ALSOFT_DRIVERS=pipewire` korunur) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 tempo kayması (µs; genel varsayılan `150`, rekabetçi `200`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Mevcut girdileri ezmeden `DXVK_CONFIG` içine birleştirilen isteğe bağlı işaretli µs kayması (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` içine birleştirilen isteğe bağlı `dxvk.lowLatencyAllowCpuFramesOverlap` ayarı |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Açık FSR 4 model seçici (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; RDNA 3'te çakışan `wmma_rdna3_workaround` bastırılır, `#364`) |
| — | `SAP_NO_CACHE=1` | `steam-auto-detect` / `steam-auto-run` 3 katmanlı önbelleğini atlar |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Tüm deneysel varsayılanları kapatan ana geçersiz kılma |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck yönlendirmesi (`28de:{1302,1303,1304,1305,1005,1007}`; `wayland-hdr` yerel Wayland+HDR + `forceinputappid` ve yeniden bağlanma izleyicisi) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Sessiz MangoHud CSV kıyaslaması çalıştırır ve JSON özeti kaydeder |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Sessiz başlatma varsayılandır (`NO_GUI=1`); kontrol listesi için `FORCE_GUI=1` veya `NO_GUI=0` |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD gösterge değişkenlerini dışa aktarır |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` ekler / `prime-run` ile sarar |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID'lerini çözümler |

### Yalnızca Kulaklık 3B Uzamsal Ses ve PipeWire Sanal Çıkışları

- **İlke:** `steam-auto-profiler`, Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` belirteci) özelliğini **yalnızca** kulaklık çıkışlarında açar; hoparlörler `0` kalır.
- **Sanal PEQ / Filtre Zinciri Etiketleme:** `winepipewire.drv`, `device.form-factor` bilgisini doğrudan PipeWire düğümünden okur. Sanal kulaklık çıkışınızın `capture.props` bölümüne şu standart meta verileri ekleyin ve `systemctl --user restart pipewire pipewire-pulse wireplumber` çalıştırın:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Eklenmemişse `steam-auto-detect` alt hedefleri (`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`) izler ve `steam-auto-run --doctor` bir `[INFO]` ipucu yazdırır.
- **Çift HRTF Yığmayın:** Steam Audio / Windows Sonic üstüne harici PipeWire SOFA uzamsallaştırıcıları eklemeyin ve yerleşik binaural sesli oyunlarda (örn. `594650` CrySpatial) `USE_SPATIAL_SOUND=0` tutun. Parametrik EQ (PEQ) HRTF ile çakışmaz ve etkin kalır.

---

## Lutris, Heroic, Faugus ve UMU

- **Lutris:** Gelişmiş seçenekleri etkinleştirin, `proton-cachyos-slr` (veya kendi Proton derlemenizi) seçin, Lutris çalışma zamanını devre dışı bırakın, sistem kütüphanelerini tercih edin ve komut önekini `steam-auto-run` olarak ayarlayın.
- **Heroic / Faugus:** `proton-cachyos-slr` seçin ve sarmalayıcı/komut öneki olarak `steam-auto-run` ekleyin.
- **UMU / Protonfixes:** Gerektiğinde `PROTON_VERB=waitforexitandrun` ve `GAMEID=umu-<appid>` dışa aktarın.

---

## Sorun Giderme

- **Wayland veya DX12 üzerinde hızlı çökme:** `steam-auto-ui` içinde **Günlükler ve Kurtarma** sekmesini açın (veya `steam-auto-run --last-log APPID` çalıştırın) ve Güvenli Mod (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`) uygulayın ya da `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` ile başlatın.
- **Anti-cheat oyunları başlamıyor:** `proton-cachyos-slr` (Steam Linux Runtime) kullanın ve EAC v2, `/dev/ntsync` ile `vm.max_map_count` ayarlarını doğrulamak için `steam-auto-run --doctor` çalıştırın.
- **Steam başlatma seçeneklerini geri alıyor:** `steam-auto-sync` veya `steam-auto-sync --sanitize` çalıştırmadan önce Steam'i tamamen kapatın.
- **Wayland'da Steam Arayüzü davranışı:** Varsayılan olarak `LD_PRELOAD` temiz tutulur; yerel Wayland'da arayüzü korumak için oyun başına `KEEP_OVERLAY=1` ayarlayın (`XWAYLAND=1` yalnızca manuel geri dönüştür). Overwatch 2'deki Battle.net gibi çok aşamalı başlatıcılardan gelen zarif `SIGTERM` (`exit_code=143`) çıkışları hatalı güvenli mod kilitlenmesine yol açmaz.
- **Yanlış veya eksik VRR sınırı:** Açıkça `VRR_CAP=<fps>` ayarlayın, kapatmak için `VRR_CAP=0` veya `-6%` pay için `VRR_MINUS_MARGIN=1` kullanın. Gamescope içinde yalnızca açıkça belirtilen `VRR_CAP` DXVK/VKD3D sınırlarını dışa aktarır.
- **Ağ QoS kontrolü:** `steam-net-boost status` (yetkisiz, salt okunur) çalıştırın. Otomatik oturum QoS'u istiyorsanız `./install.sh --with-net-boost` ile root yardımcısını kurun.
- **Tanılama paketi oluşturma:** Hata raporları için `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` komutunu kullanın.

---

İç tasarım ayrıntıları için [ARCHITECTURE.md](../../ARCHITECTURE.md), çözülmüş sorunlar için [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), sık sorulan sorular için [FAQ.md](../../FAQ.md), özgün İngilizce kaynak için [English User Guide](../../USER_GUIDE.md) ve tüm 27 yerelleştirilmiş kılavuz için [i18n Index](../README.md) sayfalarına bakın.
