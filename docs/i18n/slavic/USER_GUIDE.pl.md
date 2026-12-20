# Podręcznik użytkownika Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) · [Architecture](../../ARCHITECTURE.md) · [Troubleshooting](../../TROUBLESHOOTING.md) · [FAQ](../../FAQ.md) · [i18n Index](../README.md)

Ten podręcznik opisuje kompletną instalację, cichą i bezobsługową orkiestrację uruchamiania gier płaskoekranowych oraz VR w oficjalnym launcherze Steam, natywną integrację sesji Wayland + PipeWire, centrum sterowania `steam-auto-ui`, synchronizację biblioteki (`localconfig.vdf`), testy wydajności, trasowanie Steam Controller 2026 Wayland+HDR, domyślne ustawienia Low-Latency-First (opcjonalne generowanie klatek `MLFG=1` / `AFMF=1`), deklaratywny rejestr `share/rules.json`, 3-warstwową samounieważniającą się pamięć podręczną (`SAP_NO_CACHE=1`), dźwięk przestrzenny 3D wyłącznie dla słuchawek, zabezpieczenia stabilności RDNA 4, dostrojone odszumione presety `dls:cas` `vkBasalt`, kanał kompilacji Proton-CachyOS `-llvm`, polecenia `--dry-run --json`, `--export-diag` i `--doctor --clean-stale`, Auto-OptiScaler, automatyczny HDR w KDE Plasma 6, 3-etapowe samonaprawiające odzyskiwanie po awariach z automatycznym wygasaniem, automatyczne czyszczenie cache shaderów Mesa, wyłączenie eksperymentów przez `CONSERVATIVE=1` oraz rozwiązywanie problemów w **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler to lekki launcher i centrum sterowania napisane w Bash/Python dla systemu Linux, które analizuje Steam AppID (lub skrót gry spoza Steam), stosuje profil dopasowany do kontekstu z rygorystycznymi zabezpieczeniami sterowników, upscalerów i systemów anti-cheat, a następnie uruchamia istniejące polecenie gry. Narzędzie nigdy nie dołącza ani nie wstrzykuje zewnętrznego środowiska uruchomieniowego Proton.

---

## Wymagania

- Sesja pulpitu Linux (KDE Plasma 6 / Wayland, GNOME, wlroots lub X11), Bash 5+, Python 3.10+, Steam oraz standardowe narzędzia systemowe.
- Opcjonalny natywny interfejs GUI Centrum Sterowania: `PyQt6` lub `PySide6` (w razie braku następuje automatyczne przełączenie na bezależnościowe TUI `curses` z biblioteki standardowej).
- Opcjonalne okna listy kontrolnej przed uruchomieniem: `kdialog` lub `zenity`.
- Opcjonalne ciche testowanie czasów klatek (benchmarking): `mangohud`.
- Opcjonalny pomocnik sieciowy sesji: `tc`, `ip` oraz `ethtool` (`sudo` jest wymagane wyłącznie podczas instalacji z flagą `--with-net-boost`).

---

## Instalacja i aktualizacje

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

Skrypt `./install.sh` kopiuje wszystkie osiem plików wykonywalnych (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` oraz `steam-auto-proton-update`) do `~/.local/bin`, instaluje wspólny deklaratywny rejestr `share/rules.json` w `~/.local/share/steam-auto-profiler/rules.json`, instaluje aktywator pulpitu (`~/.local/share/applications/steam-auto-profiler.desktop`), tworzy katalog `~/.config/steam-auto-profiler/profiles` oraz dodaje wszystkie sześć odszumionych presetów `dls:cas` vkBasalt (`sharp-taa.conf` oraz `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; domyślnie `depthCapture = off`, `enableOnLaunch = True` i `VKBASALT_TOGGLE_KEY=Pause`). Upewnij się, że katalog `~/.local/bin` znajduje się w zmiennej `PATH`.

Opcjonalne flagi instalatora można ze sobą łączyć:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: instaluje `/usr/local/bin/steam-net-boost` (oraz systemowe kopie pozostałych skryptów), `/usr/local/share/steam-auto-profiler/rules.json` i wąsko ograniczoną regułę sudoers bez hasła dla `steam-net-boost`.
- `--compat-cachy-run`: usuwa przestarzały plik `/usr/local/bin/cachy-run.bak` i instaluje warstwę przekierowującą `/usr/local/bin/cachy-run` do `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): instaluje i włącza jednostkę użytkownika systemd `steam-auto-profiler-sync.path` wraz z powiązaną usługą oneshot monitorującą wszystkie wykryte biblioteki Steam.
- `--with-proton-updater`: instaluje i włącza codzienny timer użytkownika systemd `steam-auto-proton-update.timer` do aktualizacji Proton-CachyOS SLR (`gcc` lub `--toolchain llvm`).
- `--with-steam-controller`: instaluje `/etc/udev/rules.d/61-steam-controller-2026.rules` dla Steam Controller 2026 (`Triton`/`Proteus`) i Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) ze spójnymi uprawnieniami `ACTION!="remove"` `uaccess`/`uucp` dla `usb` + `hidraw` + `ttyACM*`, flagą `ID_MM_DEVICE_IGNORE=1` (ignorowanie przez `ModemManager`) oraz wyłączonym selektywnym usypianiem USB (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: instaluje `/usr/local/bin/steam-auto-clean-shaders` i hook pacman `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` uruchamiany podczas aktualizacji (`Upgrade`) pakietów `mesa`, `mesa-git`, `lib32-mesa` i `lib32-mesa-git`, aby automatycznie usuwać nieaktualną pamięć podręczną shaderów.
- `--with-completions`: instaluje uzupełnienia powłoki dla `bash`, `zsh` i `fish` dla wszystkich ośmiu poleceń w katalogach XDG użytkownika (lub `/usr/share/...` przy użyciu `--system`).
- `--with-man`: instaluje strony `man(1)` dla wszystkich ośmiu poleceń w `~/.local/share/man/man1/` (lub `/usr/share/man/man1/` przy użyciu `--system`).
- `--system`: instaluje opcjonalne uzupełnienia i strony `man` w katalogach systemowych `/usr/share/...` zamiast katalogów XDG użytkownika.
- `--uninstall`: usuwa zainstalowane pliki wykonywalne, `rules.json`, wpis pulpitu, opcjonalne uzupełnienia/strony `man`, pomocnik sieciowy i regułę sudoers, reguły udev Steam Controller, hook pacman Mesa, warstwę zgodności oraz jednostki systemd użytkownika.

Aby zaktualizować istniejącą kopię repozytorium:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Przed synchronizacją gier sprawdź gotowość hosta:

```bash
steam-auto-run --doctor
```

---

## Kompletny potok uruchamiania (End-to-End)

1. **Rozpoznawanie AppID:** Sprawdza kolejno `SteamAppId`, `STEAM_COMPAT_APP_ID`, a następnie `GAMEID` (usuwając prefiks `umu-` dla Lutris/Heroic/UMU).
2. **Wykrywanie bibliotek i skrótów:** `steam-auto-detect` przeszukuje katalogi główne Steam oraz dodatkowe biblioteki z `libraryfolders.vdf`, odczytuje `appmanifest_<APPID>.acf` lub w trybie tylko do odczytu sprawdza binarny plik `userdata/*/config/shortcuts.vdf`, a następnie wykonuje jednoprzebiegowe wyszukiwanie `find` do głębokości 10 poziomów (pomijając katalogi `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Pięciopoziomowa hierarchia klasyfikacji:**
   - **1. `competitive-anticheat`:** Znany turniejowy AppID lub wykryte środowisko anti-cheat (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE itp.). Wyłącza OptiScaler, MLFG, vkBasalt oraz asynchroniczny DXVK; włącza niskie opóźnienia oraz sesyjny QoS sieciowy.
   - **2. `vr`:** Wykryte biblioteki `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, pliki `*.vrmanifest` lub flagi skrótu `vr-run`/`-vr`. Eksportuje `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modularny FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Włącza aktualizację FSR4 na poziomie sterownika (`PROTON_FSR4_UPGRADE=1` lub `PROTON_FSR4_RDNA3_UPGRADE=1` na kartach AMD RDNA 3).
   - **4. `legacy-upscaler`:** Starsze biblioteki DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) lub FSR 2/3.0 DLL. Ustawia `AUTO_OPTISCALER=1` oraz wskazówki w `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Bezpieczny profil natywnego Wine Wayland + VRR o niskim opóźnieniu.
4. **Limit klatek pod VRR:** Jawnie podane `VRR_CAP=<fps>` ma zawsze najwyższy priorytet (`VRR_CAP=0` wyłącza limitowanie). W przeciwnym razie aktywna częstotliwość odświeżania ekranu jest wykrywana przez `kscreen-doctor` (aktywny tryb `*` w KDE Plasma 6 lub starszy `Hz`), `wlr-randr` albo `xrandr` i domyślnie stosowana w skali 1:1 (`240 FPS` przy 240 Hz). Włącz `VRR_MINUS_MARGIN=1`, aby aktywować opcjonalny zapas bezpieczeństwa VRR `-6%` (`hz * 94 / 100`, np. `225 FPS` przy 240 Hz). W sesjach Gamescope limity DXVK/VKD3D są pomijane, chyba że `VRR_CAP` zostało ustawione jawnie.
5. **Zabezpieczenia wzajemnego wykluczania i macierz domyślna (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** Wymusza `ENABLE_VKBASALT=0` zawsze, gdy aktywne jest `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` lub `USE_OPTISCALER=1` (zapobiega podwójnemu wyostrzaniu i obcinaniu zakresu HDR10).
   - **MLFG + niskie opóźnienia / limity VRR:** `MLFG=1` (`USE_MLFG=1`) eksportuje `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, usuwa zmienne `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` i `DXVK_FRAME_PACE` oraz eksportuje `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` na AMD RDNA 3. Gdy `USE_MLFG=0` i limitowanie VRR jest aktywne, eksportowana jest zmienna `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Wspólny rejestr deklaratywny i 3-warstwowy cache:** Identyfikatory PCI GPU, AppID anti-cheat, zarządzane i wycofane zmienne Proton (`retired_proton_vars`), nazwy presetów vkBasalt oraz reguły dla konkretnych gier przechowywane są w `share/rules.json`. `steam-auto-detect` utrzymuje samounieważniający się 3-warstwowy cache (`hw.env`, `audio.env`, `app-<APPID>.env`); można go ominąć zmienną `SAP_NO_CACHE=1`.
   - **Domyślne flagi AMD RADV (Mesa 27.0 / RDNA 4, bezpieczne dla wszystkich klas):** `USE_TRANSFER_QUEUE=0` domyślnie na RDNA 4 i Mesa 27 (`1` na kompatybilnych tytułach RDNA 3 poza UE/Godot; ręczne włączenie przez `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD przy `USE_MLFG=0` -> natywne Mesa 26.3+/27.0 `VK_AMD_anti_lag` z `ENABLE_LAYER_MESA_ANTI_LAG=0`) oraz `USE_VK_VIDEO_DECODE=1` (AMD -> zdeduplikowane `RADV_EXPERIMENTAL=video_decode`). Eksperymentalne flagi obliczeniowe RDNA 4 (`hic,bfloat16,msrtss`) wymagają jawnego `RADV_EXP_COMPUTE=1`.
   - **Domyślny profil Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Włączany domyślnie dla tytułów Proton bez anti-cheat (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`). Eksportuje `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` ogólnie / `200` w grach rywalizacyjnych oraz bezkolizyjne scalanie `DXVK_CONFIG` dla `DXVK_LOW_LATENCY_OFFSET` i `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` na RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` na RDNA 3 dla Proton-CachyOS), opcjonalny selektor `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, usuwający konfliktowe `wmma_rdna3_workaround` zgodnie z `#364`), automatyczny `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` na słuchawkowych wyjściach PipeWire, `PROTON_NATIVE_AGS=1` na AMD, `PROTON_USE_WOW64=1` (`wow64`) oraz `WAYLANDDRV_RAWINPUT=1` (wyłącznie przy `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` i wyłączonym trybie Steam Controller). Twardo blokowany w `competitive-anticheat`, `AppID 594650` oraz grach natywnych Linux. Starsze GPU Vulkan <1.3 wybierają `PROTON_DXVK_SAREK=1` (`dxvksarek`). Gra `2073850` (THE FINALS) zawiera ochronę XWayland zależną od wersji Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
   - **Warstwa Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Domyślnie wyłączona (`LOW_LATENCY_LAYER=0`) na RDNA 4 (`Korthos-Software/low_latency_layer#39`) oraz zawsze przy aktywnym `PROTON_VKD3D_LOWLATENCY=1`; może aktywować się bezpiecznie na starszych konfiguracjach AMD lub ręcznie. Twardo blokowana przy `MLFG=1`, w `competitive-anticheat` i w grach natywnych Linux.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** Automatycznie włącza `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) na AMD RDNA 3/4 w tytułach `legacy-upscaler` bez anti-cheat i bez natywnego FSR 3.1+, wzajemnie wykluczając `USE_AFMF=1` (`DISABLE_AFMF=1`). Zablokowany w `competitive-anticheat`, `594650`, `2483190`, `548430` i grach natywnych Linux; wyłączenie przez `OPTISCALER=0`, `USE_OPTISCALER=0` lub `CONSERVATIVE=1`.
   - **Ochrona Unreal Engine 4/5 i pierścienia obliczeniowego RDNA 4 (`AUTO_ENGINE_UE=1`):** Wykrywa strukturę UE4/UE5, domyślnie ustawia `USE_TRANSFER_QUEUE=0` i `USE_BLEEDING_EDGE=0` na AMD RADV oraz nakłada dedykowane zabezpieczenia dla Forza Horizon 6 (`2483190`) i Deep Rock Galactic (`548430`).
   - **Low-Latency-First i opcjonalne generowanie klatek (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` domyślnie):** Zarówno `MLFG`, jak i `afmf-linux` (`VK_LAYER_AFMF`) są domyślnie wyłączone, aby `PROTON_DXVK_LOWLATENCY=1` i `PROTON_VKD3D_LOWLATENCY=1` pozostały aktywne. Przy jawnym `AFMF=1` (`USE_AFMF=1`) w grze bez anti-cheat i poza VR skrypt eksportuje `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` oraz `AFMF_GAMESCOPE=1` (pod Gamescope), wyłącza `PROTON_VKD3D_LOWLATENCY`, ogranicza `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` do `floor(VRR_CAP / 2)` (np. `120 FPS` na 240 Hz VRR), utrzymuje natywny RADV Anti-Lag, wyklucza `MLFG=1` oraz blokuje `DISABLE_AFMF=1` w `competitive-anticheat`, `594650`, `vr` i `vr-run`.
   - **Jawne wyłączanie `=0`, `CONSERVATIVE=1` i dziedziczenie profili:** Dowolny skrót (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) lub klucz `.env` (`USE_*=0`) nadpisuje inteligentne domyślne wartości. `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) wyłącza wszystkie eksperymentalne opcje jednocześnie. Starsze pliki `.env` automatycznie dziedziczą nowe wartości domyślne.
   - **Natywna integracja Wayland i PipeWire:** Ładuje bezpieczne klucze sesji z `$XDG_CONFIG_HOME/environment.d/*.conf` z priorytetem `Env wywołania > .env gry > environment.d > Inteligentne domyślne`. Utrzymuje natywne `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) oraz dynamiczny mostek `PROTON_DISCORD_BRIDGE=1` (nadpisanie `SAP_DISCORD_IPC=0|1`). `LD_PRELOAD` domyślnie pozostaje czysty (`KEEP_OVERLAY=1` zachowuje Steam Overlay; `NO_OVERLAY=1` wyłącza go).
   - **Ciche uruchamianie i izolacja SDL w XWayland:** `NO_GUI=1` jest ustawieniem domyślnym (`FORCE_GUI=1` lub `steam-auto-run --configure <APPID>` otwiera okno dialogowe). W trybie `USE_XWAYLAND=1` eksportowane są obie zmienne `SDL_VIDEODRIVER=x11` i `SDL_VIDEO_DRIVER=x11`.
   - **Ochrona Hunt: Showdown 1896 (`AppID 594650`):** Wymusza `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` oraz `USE_NET_OPT=1` bez konfliktu z `USE_STEAM_CONTROLLER`. Polecenie `steam-auto-run --doctor` oraz `steam-auto-ui` sprawdzają `CompatToolMapping` w `config/config.vdf` (zalecany `Proton 11.0-2` lub `Proton Hotfix`). Opcjonalne `SHARPEN=1` na `594650` działa z ostrożnością ze względu na zasady Crytek/EAC dotyczące warstw post-processingu Vulkan.
   - **Steam Controller 2026 i Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (domyślnie): wykrywa sprzęt Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) w `/sys/bus/usb/devices/*` i `/sys/class/hidraw/*` (w tym BLE) i wybiera `wayland-hdr` na Waylandzie (lub `xwayland` na X11).
     - `wayland-hdr`: zachowuje natywny `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) bez narzutu `LD_PRELOAD`, wyłącza `WAYLANDDRV_RAWINPUT`, eksportuje `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (bez tokenu `sdlinput`), wywołuje `steam steam://forceinputappid/<APPID>` z obserwatorem `udevadm monitor` (debounce >= 2 s) i przywraca układ pulpitu (`steam://forceinputappid/413080`, następnie `0`) w pułapce `EXIT`/`INT`/`TERM`.
     - `xwayland`: tryb awaryjny (`USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0`, bez `sdlinput`).
     - `off` (`0`): wyłącza wszystkie nadpisania trasowania. Starsze `USE_STEAM_CONTROLLER=1` mapuje się do `wayland-hdr` lub `xwayland`.
   - **Nowoczesny DX12 + Safe DX12:** Eksportuje `PROTON_NATIVE_AGS=1` na kartach AMD oraz `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, gdy `USE_SAFEDX12=0` (ustawia `VKD3D_CONFIG=dxr12` i pomija `vkd3dbindlesstb` przy `SAFEDX12=1`).
6. **Mapowanie tokenów kompatybilności i czyszczenie wycofanych flag:** Zarządzane funkcje są dopisywane bez nadpisywania istniejących wartości użytkownika do obu zmiennych `PROTON_ADD_CONFIG` oraz `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Wycofane zmienne Proton/Wine zdefiniowane w `share/rules.json` (`retired_proton_vars`) są automatycznie usuwane podczas uruchamiania i czyszczone poleceniem `steam-auto-sync --sanitize`.
7. **Automatyczny HDR w KDE Plasma 6 (`AUTO_HDR_SWITCH=1` domyślnie na Wayland):** Włączany automatycznie dla uruchomień bez XWayland i bez Gamescope, gdy dostępny jest `kscreen-doctor` i aktywne `DXVK_HDR=1` (lub `USE_HDR=1`). Jeśli HDR jest już aktywny, nie powoduje migotania; w przeciwnym razie włącza HDR przed startem i przywraca SDR w pułapce `EXIT`/`INT`/`TERM`. Wyłączenie: `AUTO_HDR_SWITCH=0` lub `DXVK_NO_HDR=1`.
8. **Cichy pomiar czasów klatek (`BENCH=1`):** Uruchamia MangoHud w ukrytym trybie zapisu CSV (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), po zakończeniu gry analizuje czasy klatek, dopisuje `Avg FPS`, `1% Low FPS` oraz `P99 (ms)` do `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` i usuwa tymczasowe pliki CSV.
9. **3-etapowe samonaprawiające odzyskiwanie po awariach:** Automatycznie wykrywa zarówno szybkie/opóźnione awarie (`< 60s` z kodem błędu, konfigurowalne przez `SAP_CRASH_THRESHOLD_SEC`), jak i zawieszenia GPU `amdgpu` / ring-timeout (`journalctl`), zrzuty pamięci Wine/Proton (`coredumpctl`) oraz sygnatury `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (nawet gdy wrapper Steam zwraca `exit_code=0`). Eskaluje deterministycznie dla danego AppID:
   - **Awaria 1 -> Etap 1 (`SAFE_LAYERS`):** jeśli aktywna była którakolwiek eksperymentalna funkcja (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), zapisuje dla nich `=0`, czyści pamięć podręczną shaderów Steam (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) i zapisuje `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` w `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Gdy wszystkie sześć było już `0`, od razu przechodzi do Etapu 2.
   - **Awaria 2 -> Etap 2 (`CONSERVATIVE_XWAYLAND`):** zapisuje `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Awaria 3+ -> Etap 3 (`SAFE_BASELINE`):** zapisuje `USE_SAFE_BASELINE=1` i ogranicza nadpisania Proton/DXVK/VKD3D do minimalnych bezpiecznych wartości domyślnych (`RECOVERY_STAGE=3`).
   - Licznik awarii zeruje się automatycznie po udanej sesji (`>= 120s`, `exit_code=0`, brak sygnałów awarii), zachowując działający profil naprawczy `.env`. Pliki stanu automatycznie wygasają i są archiwizowane w `recovery-archive/` po aktualizacji Proton/Mesa lub po >30 dniach. Polecenie `steam-auto-run --reset <APPID>` (lub **Reset Profile** w `steam-auto-ui`) czyści zarówno profil `.env`, jak i stan odzyskiwania. Przywracanie układu pulpitu Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) wykonuje się zawsze w pułapce `EXIT`.
10. **Cykl życia planisty i sieci:** Uruchamia grę przez łańcuch `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (tylko gdy usługa `ananicy-cpp.service` jest nieaktywna) -> bezpośrednie uruchomienie, z opcjonalnym `PRIME=1` (`prime-run`). Gdy `USE_NET_OPT=1`, `steam-net-boost` wykonuje zliczane referencyjnie wywołania `on`/`off` chronione przez `flock`, zachowując statyczne hierarchie głównego CAKE oraz HTB + liści CAKE.

---

## Zunifikowane Centrum Sterowania (`steam-auto-ui`)

Uruchom `steam-auto-ui` z menu aplikacji pulpitu, poleceniem `steam-auto-run --ui` lub bezpośrednio z terminala:

```bash
steam-auto-ui                 # Automatycznie wykrywa Qt6 GUI (PyQt6/PySide6) lub curses TUI
steam-auto-ui --gui           # Wymusza natywne okno Qt6 GUI
steam-auto-ui --tui           # Wymusza curses TUI ze stdlib (działa przez SSH)
steam-auto-ui --lang pl       # Uruchamia z jawnym językiem interfejsu (obsługiwanych 27 języków)
steam-auto-ui --check         # Wykonuje bezgłowy autotest (wypisuje diagnostykę JSON)
```

`steam-auto-ui` automatycznie wykrywa ustawienia regionalne z `LC_ALL` / `LC_MESSAGES` / `LANG` oraz oferuje rozwijaną listę wyboru języka na żywo w Qt6 GUI (oraz skrót klawiszowy `L` w `curses` TUI), pozwalając przełączać się między wszystkimi 27 językami (w tym `pl`) w trakcie działania bez ponownego uruchamiania.

### Pięć zsynchronizowanych widoków

1. **Gry i profile (Games & Profiles):** Filtrowana tabela tytułów Steam oraz wpisów spoza Steam z `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), etykieta SDK upscalera (`AUTO_UPSCALER_INFO`), wstępne wypełnianie inteligentnymi wartościami domyślnymi i walidacja wzajemnego wykluczania dla wszystkich 18 kontrolek profilu (w tym `AFMF Frame Generation (afmf-linux)` z blokadą dla `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` oraz 4-trybowego selektora `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 szybkich presetów (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), panel podglądu **Resolved Effective Env** na żywo, `Dry-Run Preview`, przycisk przejścia do `Benchmarks` oraz `Reset Profile`.
2. **System i telemetria (System & Telemetry):** Nieblokujący odczyt na żywo wyników `steam-auto-run --doctor`, stanu `scxctl get` / `sched_ext`, wersji zainstalowanego stosu (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), rozmiaru pamięci podręcznej shaderów (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), alertów obniżenia wersji git/AUR z `/var/log/pacman.log`, użycia VRAM/GPU/temperatury, przepustowości i `av_delay` z `tc -s qdisc` dla LAN (`10:`) vs WAN (`20:`/root) oraz stanu `vr-mode status`.
3. **Synchronizacja biblioteki (Library Sync):** Baner na żywo chroniący przed zapisem przy uruchomionym Steam oraz przyciski jednego kliknięcia: `--report`, `--sanitize --dry-run`, `--sanitize` (blokowane, gdy Steam działa) oraz `--migrate-cachy-run`.
4. **Logi i odzyskiwanie (Logs & Recovery):** Przeglądanie `last-launch.log` oraz `last-<APPID>.log`, inspekcja alertów `crash_hint` oraz włączanie trybu bezpiecznego jednym kliknięciem (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarki (Benchmarks):** Filtrowana tabela porównawcza pomiarów czasów klatek z `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orkiestracja VR (`vr-run`)

W Steam ustaw **Właściwości > Ogólne > Opcje uruchamiania** dla tytułów VR na:

```text
vr-run %command%
```

- Czyści odziedziczone nadpisania płaskoekranowe (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) i jawnie eksportuje `DISABLE_AFMF=1`.
- Automatycznie wybiera dyskretną kartę graficzną z największą ilością VRAM poprzez `MESA_VK_DEVICE_SELECT`, a na GPU AMD ustawia `AMD_VULKAN_ICD=RADV` i `RADV_PERFTEST=sam`.
- Dynamicznie wykrywa ścieżki OpenXR/OpenVR dla WiVRn i xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) i konfiguruje `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` oraz `LD_LIBRARY_PATH` bez nadpisywania jawnych ustawień użytkownika.
- Zlicza referencyjnie sesje `vr-mode on` / `vr-mode off` w `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (z blokadą `flock`), gdy zainstalowane jest `vr-mode` (`VR_AUTO_MODE=0` wyłącza tę funkcję).
- Korzysta z tego samego łańcucha planisty świadomego `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> bezpośrednie `exec`).
- W dowolnym momencie możesz podejrzeć wyliczone zmienne poleceniem `vr-run --dry-run`.

`steam-auto-run` automatycznie pomija SteamVR (`250820`) oraz uruchomienia z `-vr`/`--vr`, a `steam-auto-sync` samoczynnie przypisuje i zachowuje `vr-run %command%` dla tytułów VR.

---

## Synchronizacja biblioteki Steam (`steam-auto-sync`)

Przed zapisem do `localconfig.vdf` całkowicie zamknij Steam:

```bash
steam-auto-sync --report              # Audyt biblioteki i shortcuts.vdf tylko do odczytu
steam-auto-sync --print-library-paths # Wyświetla wszystkie wykryte biblioteki Steam
steam-auto-sync --dry-run             # Podgląd planowanych zmian
steam-auto-sync                       # Wstawia steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Podgląd czyszczenia starych flag
steam-auto-sync --sanitize            # Czyści niepoprawne/osierocone flagi (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migruje stare profile cachy-run
steam-auto-sync --remove              # Usuwa wrapper steam-auto-run
```

- Kopie zapasowe z sygnaturą czasu `localconfig.vdf.bak.*` są automatycznie przycinane flagą `--keep-backups N` (domyślnie `10`; `0` zachowuje wszystkie).
- Możesz wykluczyć wybrane AppID, dopisując je (po jednym na wiersz, dozwolone komentarze `#`) w pliku `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Obserwator auto-synchronizacji systemd (`./install.sh --with-auto-sync` lub `steam-auto-sync --install-systemd`) uruchamia `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` przy zmianie manifestów Steam.

---

## Referencja CLI i profili

### Polecenia

| Zastosowanie | Polecenie |
| --- | --- |
| Audyt gotowości systemu | `steam-auto-run --doctor` (alias `--check-system`) |
| Czyszczenie nieaktualnych plików stanu i cache | `steam-auto-run --doctor --clean-stale` |
| Eksport paczki diagnostycznej | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Podgląd środowiska uruchomieniowego (JSON) | `steam-auto-run --dry-run --json APPID` |
| Ponowne zastosowanie układu Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Uruchomienie Centrum Sterowania (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` lub `steam-auto-run --ui` |
| Inspekcja gry (czytelna dla człowieka) | `steam-auto-run --inspect APPID` |
| Inspekcja gry (JSON) | `steam-auto-detect --inspect --json APPID` |
| Interaktywna zmiana profilu | `steam-auto-run --configure APPID` |
| Podgląd wyliczonego środowiska uruchomieniowego | `steam-auto-run --dry-run APPID` |
| Reset zapisanego profilu | `steam-auto-run --reset APPID` |
| Lista zapisanych profili | `steam-auto-run --list-profiles` |
| Pokaż ostatni log uruchomienia | `steam-auto-run --last-log [APPID]` |
| Podgląd środowiska uruchomieniowego VR | `vr-run --dry-run` |
| Czyszczenie cache shaderów Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Aktualizacja Proton-CachyOS SLR i toolchain | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Podgląd pomocnika sieciowego (tylko do odczytu) | `steam-net-boost status [IFACE]` |

### Klucze zapisanych profili `.env` i nadpisania środowiskowe

Pliki profili znajdują się w `~/.config/steam-auto-profiler/profiles/<APPID>.env` i akceptują wyłącznie dozwoloną listę wpisów w formacie `KEY=VALUE` (podstawienia poleceń powłoki i nieznane klucze są bezpiecznie ignorowane):

| Klucz `.env` | Nadpisanie Env | Efekt |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Wymusza XWayland zamiast natywnego Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Wyłącza aktualizację FSR 4 na poziomie sterownika (domyślnie `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Opcjonalne generowanie klatek (domyślnie `0` dla najniższych opóźnień); wyłącza `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF i limity VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Opcjonalne `VK_LAYER_AFMF` (domyślnie `0`); wyłącza `PROTON_VKD3D_LOWLATENCY`, stosuje połowę limitu VRR; zablokowane dla anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Mostek OptiScaler (auto `1` na AMD RDNA 3/4 `legacy-upscaler`; blokowany dla `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Włącza wyostrzanie `dls:cas` `vkBasalt` (wyłączane przy FSR 4/OptiScaler; na `594650` z zastrzeżeniem Crytek/EAC) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Preset vkBasalt (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `VKBASALT_TOGGLE_KEY=Pause`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Pomija eksperymentalne flagi `VKD3D_CONFIG` oraz token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktywuje sesyjny QoS sieciowy przez `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Preferuje natywną emulację SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Zachowuje `LD_PRELOAD` nakładki Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Dopisuje `--in-process-gpu` dla launcherów opartych na CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Wyłącza NTSync dla starszych tytułów |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Wyłącza dekoracje menedżera okien |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Własny limit klatek DXVK/VKD3D (`0` wyłącza limitowanie) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Stosuje zapas `-6%` względem odświeżania monitora (np. `225 FPS` przy 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Zezwala na przechwytywanie skrótów pod Wine Wayland (domyślnie `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` wyłącza) | Automatycznie włącza HDR w KDE Plasma 6 przy starcie i przywraca SDR po wyjściu (domyślnie `1` na Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Kolejka SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (domyślnie `0` na RDNA 4 / Mesa 27) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Dźwięk 3D wyłącznie na słuchawkach (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`); `0` na głośnikach i grach z własnym binauralnym audio (np. `594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Opcjonalny OpenAL Soft HRTF przez buforowany `ALSOFT_CONF` (domyślnie `0`; nie nadpisuje `ALSOFT_CONF` ani `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Przesunięcie DX12 w µs (domyślnie `150` ogólne, `200` rywalizacyjne) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Opcjonalne przesunięcie w µs scalane z `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Opcjonalny wpis scalany z `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Wybór modelu FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; usuwa konfliktowe `wmma_rdna3_workaround` `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Natywne RADV `VK_AMD_anti_lag` w Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; domyślnie `1` na AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (domyślnie `0` na RDNA 4 / `#39` i przy `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Dekodowanie wideo Vulkan w Mesa 27.0 (`RADV_EXPERIMENTAL=video_decode`; domyślnie `1` na AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=1` | Stos Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput (domyślnie `1` poza anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opcjonalne eksperymentalne flagi RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (domyślnie `0`) |
| — | `SAP_NO_CACHE=1` | Pomija 3-warstwowy cache sprzętu/audio/gry (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Główny przełącznik wyłączający wszystkie eksperymentalne wartości domyślne |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Trasowanie Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` zachowuje Wayland+HDR i `forceinputappid` |
| — | `BENCH=1`, `BENCH_DURATION=60` | Uruchamia cichy benchmark CSV MangoHud i zapisuje podsumowanie JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Ciche uruchamianie jest domyślne (`NO_GUI=1`); `FORCE_GUI=1` lub `NO_GUI=0` otwiera listę `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Eksportuje zmienne wskaźnika HUD dla FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Dopisuje `-vulkan` / uruchamia przez `prime-run` |
| — | `GAMEID=umu-<appid>` | Rozpoznaje AppID dla UMU / Lutris / Heroic |

### Dźwięk przestrzenny 3D wyłącznie na słuchawkach i wirtualne węzły PipeWire

- **Polityka:** Steam Audio w Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token `spatialsound`) włącza się **wyłącznie** dla wyjść słuchawkowych/zestawów słuchawkowych. Głośniki pozostają na `0`.
- **Tagowanie wirtualnego PEQ / łańcucha filtrów:** `winepipewire.drv` odczytuje `device.form-factor` bezpośrednio z węzła PipeWire. Dodaj standardowe metadane do sekcji `capture.props` wirtualnego wyjścia słuchawkowego (i wykonaj `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Jeśli metadane zostaną pominięte, `steam-auto-detect` prześledzi węzeł docelowy łańcucha (`target.object`, `node.link-group`, linki `pw-dump`, `pw-link -l`), a `steam-auto-run --doctor` wypisze podpowiedź `[INFO]`.
- **Brak podwójnego HRTF:** Nie nakładaj zewnętrznych przestrzennych filtrów SOFA w PipeWire na Steam Audio / Windows Sonic i utrzymuj `USE_SPATIAL_SOUND=0` dla gier z własnym dźwiękiem binauralnym (np. `594650` CrySpatial). Korektor parametryczny (PEQ) nie koliduje z HRTF.

### Aktualizator Proton-CachyOS SLR i kanał `-llvm`

`steam-auto-proton-update` utrzymuje aktualne wydania Proton-CachyOS SLR i wspiera wybór domyślnego toolchaina `gcc` lub eksperymentalnego `llvm`:

```bash
steam-auto-proton-update --toolchain gcc
steam-auto-proton-update --toolchain llvm --set-toolchain
steam-auto-proton-update --audit-contract
```

Flaga `--set-toolchain` zapisuje wybór w `proton-updater.conf`, a `--audit-contract` weryfikuje zgodność kontraktu zmiennych i tokenów kompatybilności Proton-CachyOS.

---

## Lutris, Heroic, Faugus i UMU

- **Lutris:** Włącz opcje zaawansowane, wybierz `proton-cachyos-slr` (lub swoją wersję Proton), wyłącz środowisko uruchomieniowe Lutris (Lutris runtime), włącz preferowanie bibliotek systemowych i ustaw prefiks polecenia na `steam-auto-run`.
- **Heroic / Faugus:** Wybierz `proton-cachyos-slr` i dodaj `steam-auto-run` jako wrapper / prefiks polecenia.
- **UMU / Protonfixes:** W razie potrzeby wyeksportuj `PROTON_VERB=waitforexitandrun` oraz `GAMEID=umu-<appid>`.

---

## Rozwiązywanie problemów

- **Szybka awaria na Wayland lub DX12:** Otwórz zakładkę **Logs & Recovery** w `steam-auto-ui` (lub uruchom `steam-auto-run --last-log APPID`) i włącz tryb bezpieczny (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), albo uruchom grę z `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Gry z anti-cheat nie uruchamiają się:** Użyj `proton-cachyos-slr` (Steam Linux Runtime) i uruchom `steam-auto-run --doctor`, aby zweryfikować EAC v2, `/dev/ntsync` oraz `vm.max_map_count`.
- **Eksport diagnostyki i czyszczenie:** Użyj `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` lub `steam-auto-run --doctor --clean-stale`.
- **Steam przywraca stare opcje uruchamiania:** Całkowicie zamknij Steam przed wywołaniem `steam-auto-sync` lub `steam-auto-sync --sanitize`.
- **Nakładka Steam Overlay na Wayland:** Domyślnie `LD_PRELOAD` pozostaje czysty w natywnym Waylandzie; ustaw `KEEP_OVERLAY=1` dla konkretnej gry, aby zachować nakładkę Valve (`XWAYLAND=1` tylko jako ręczne obejście). Łagodne `SIGTERM` (`exit_code=143`) z wieloetapowych launcherów nie uruchamia fałszywego trybu bezpiecznego.
- **Błędny lub brakujący limit VRR:** Ustaw jawnie `VRR_CAP=<fps>`, wpisz `VRR_CAP=0`, aby go wyłączyć, lub użyj `VRR_MINUS_MARGIN=1` dla zapasu `-6%`. W sesji Gamescope tylko jawnie ustawione `VRR_CAP` eksportuje limity DXVK/VKD3D.
- **Weryfikacja QoS sieciowego:** Uruchom `steam-net-boost status` (bez uprawnień roota, tylko do odczytu). Jeśli chcesz korzystać z automatycznego sesyjnego QoS, zainstaluj pomocnik root poleceniem `./install.sh --with-net-boost`.

Zobacz także [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) oraz [i18n Index](../README.md) ze wszystkimi 27 wersjami językowymi.
