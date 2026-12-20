# Korisnički priručnik za Steam Auto-Profiler

> 🌐 [English User Guide](../../USER_GUIDE.md) | [ARCHITECTURE](../../ARCHITECTURE.md) | [TROUBLESHOOTING](../../TROUBLESHOOTING.md) | [FAQ](../../FAQ.md) | [i18n Index](../README.md)

Ovaj priručnik pokriva potpunu instalaciju, tihu orkestraciju pokretanja klasičnih i VR igara unutar službenog pokretača Steam, nativnu integraciju Wayland i PipeWire sesije, upravljački centar `steam-auto-ui`, sinkronizaciju biblioteke (`localconfig.vdf`), benchmark mjerenja, usmjeravanje uređaja Steam Controller 2026 za Wayland+HDR, zadane postavke s prioritetom niske latencije (generiranje kadrova `MLFG=1` / `AFMF=1` samo po izričitom odabiru), deklarativni registar `share/rules.json`, troslojnu predmemoriju sa samoponištavanjem (`SAP_NO_CACHE=1`), 3D prostorni zvuk samo za slušalice, zaštite stabilnosti za RDNA 4, fino podešene `dls:cas` predloške za `vkBasalt` sa smanjenjem šuma, kanal `-llvm` za Proton-CachyOS, naredbe `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, automatski HDR za KDE Plasma 6, pametni trostupanjski samooporavak od brzog rušenja s automatskim istekom, automatsko čišćenje predmemorije shadera za Mesa, glavnu opciju isključenja `CONSERVATIVE=1` te rješavanje problema za **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler je lagani Bash/Python pokretač i upravljački centar za Linux koji provjerava Steam AppID (ili prečac za igru izvan Steama), primjenjuje kontekstualni profil sa strogim zaštitnim pravilima za upravljačke programe, upscalere i anti-cheat sustave te pokreće postojeću naredbu igre. Nikada ne pakira niti ubrizgava vanjsko Proton izvodno okruženje.

---

## Zahtjevi

- Linux radna sesija (KDE Plasma 6 / Wayland, GNOME, wlroots ili X11), Bash 5+, Python 3.10+, Steam i standardni sistemski alati.
- Neobavezni nativni GUI upravljačkog centra: `PyQt6` ili `PySide6` (automatski se prebacuje na `curses` TUI iz standardne biblioteke bez dodatnih ovisnosti).
- Neobavezni dijalozi s popisom provjere prije pokretanja: `kdialog` ili `zenity`.
- Neobavezno tiho mjerenje vremena kadrova (frametime benchmarking): `mangohud`.
- Neobavezni mrežni pomoćnik za sesiju: `tc`, `ip` i `ethtool` (`sudo` je potreban samo tijekom instalacije s `--with-net-boost`).

---

## Instalacija i ažuriranja

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` kopira svih osam izvršnih datoteka (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` i `steam-auto-proton-update`) u `~/.local/bin`, instalira dijeljeni deklarativni registar `share/rules.json` u `~/.local/share/steam-auto-profiler/rules.json`, instalira prečac radne površine (`~/.local/share/applications/steam-auto-profiler.desktop`), stvara `~/.config/steam-auto-profiler/profiles` i dodaje svih šest podešenih `dls:cas` predložaka za `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, sa zadanim `VKBASALT_TOGGLE_KEY=Pause`). Provjerite nalazi li se `~/.local/bin` u varijabli `PATH`.

Neobavezne zastavice instalatora mogu se kombinirati:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: instalira `/usr/local/bin/steam-net-boost` (uz sistemske kopije ostalih skripti), `/usr/local/share/steam-auto-profiler/rules.json` i usko ograničeno sudoers pravilo bez lozinke za `steam-net-boost`.
- `--compat-cachy-run`: uklanja eventualni zastarjeli `/usr/local/bin/cachy-run.bak` i instalira prosljeđujući shim `/usr/local/bin/cachy-run` prema `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): instalira i omogućuje korisničku systemd jedinicu `steam-auto-profiler-sync.path` te odgovarajući oneshot servis za sve otkrivene Steam biblioteke.
- `--with-proton-updater`: instalira i omogućuje dnevni korisnički systemd mjerač vremena `steam-auto-proton-update.timer` za Proton-CachyOS SLR (`gcc` ili `--toolchain llvm` izdanja).
- `--with-steam-controller`: instalira `/etc/udev/rules.d/61-steam-controller-2026.rules` za Steam Controller 2026 (`Triton`/`Proteus`) i Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) s dosljednim `ACTION!="remove"` ovlastima `uaccess`/`uucp` za `usb`, `hidraw` i `ttyACM*` (firmware), `ID_MM_DEVICE_IGNORE=1` (`ModemManager` ignoriranje) i onemogućenom selektivnom USB suspenzijom radi nulte latencije (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: instalira `/usr/local/bin/steam-auto-clean-shaders` i `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` koji se pokreću pri `Upgrade` paketa `mesa`, `mesa-git`, `lib32-mesa` i `lib32-mesa-git` kako bi ažuriranja Mesa upravljačkih programa automatski očistila zastarjele predmemorije shadera.
- `--with-completions`: instalira dopune naredbi za `bash`, `zsh` i `fish` za svih osam alata u korisničke XDG direktorije dopuna (ili u `/usr/share/...` u kombinaciji s `--system`).
- `--with-man`: instalira `man(1)` stranice za svih osam alata u `~/.local/share/man/man1/` (ili u `/usr/share/man/man1/` u kombinaciji s `--system`).
- `--system`: instalira neobavezne dopune i `man` stranice u sistemske direktorije `/usr/share/...` umjesto korisničkih XDG direktorija.
- `--uninstall`: uklanja instalirane binarne datoteke, `rules.json`, stavku radne površine, neobavezne dopune/`man` stranice, mrežni pomoćnik/sudoers pravilo, udev pravila za Steam Controller, Mesa pacman kuku, sloj kompatibilnosti i korisničke systemd jedinice.

Za ažuriranje postojeće lokalne kopije:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Provjerite spremnost sustava prije sinkronizacije igara:

```bash
steam-auto-run --doctor
```

---

## Cjeloviti lanac pokretanja (End-to-End)

1. **Razrješavanje AppID-a:** Provjerava redom `SteamAppId`, `STEAM_COMPAT_APP_ID`, zatim `GAMEID` (uklanjajući eventualni prefiks `umu-` za Lutris/Heroic/UMU).
2. **Otkrivanje biblioteka i prečaca:** `steam-auto-detect` pretražuje korijenske mape Steama i sekundarne biblioteke u `libraryfolders.vdf`, čita `appmanifest_<APPID>.acf`, ili u načinu samo za čitanje prelazi na binarni `userdata/*/config/shortcuts.vdf`, a zatim izvodi jednoprolazni `find` do 10 razina dubine (preskačući `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Petostupanjski prioritet klasifikacije:**
   - **1. `competitive-anticheat`:** Poznati natjecateljski AppID ili otkriveni anti-cheat runtime (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE itd.). Isključuje OptiScaler, MLFG, vkBasalt i asinkroni DXVK; uključuje nisku latenciju i mrežni QoS sesije.
   - **2. `vr`:** Otkriveni `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` ili zastavice prečaca `vr-run`/`-vr`. Izvozi `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modularni FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Omogućuje FSR4 nadogradnju na razini upravljačkog programa (`PROTON_FSR4_UPGRADE=1` ili `PROTON_FSR4_RDNA3_UPGRADE=1` na AMD RDNA 3).
   - **4. `legacy-upscaler`:** Starije DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) ili FSR 2/3.0 DLL biblioteke. Postavlja `AUTO_OPTISCALER=1` i smjernice u `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Siguran nativni Wine Wayland + VRR profil niske latencije.
4. **Ograničavanje sličica za VRR:** Eksplicitni `VRR_CAP=<fps>` uvijek ima prednost (`VRR_CAP=0` isključuje ograničenje). Inače se aktivna frekvencija osvježavanja zaslona očita putem `kscreen-doctor` (aktivni `*` način u KDE Plasma 6 ili stariji `Hz`), `wlr-randr` ili `xrandr` i zadano primjenjuje 1:1 (`240 FPS` na 240 Hz). Uključite `VRR_MINUS_MARGIN=1` za neobaveznu `-6%` VRR sigurnosnu marginu (`hz * 94 / 100`, npr. `225 FPS` na 240 Hz). U Gamescope sesijama ograničenja za DXVK/VKD3D se izostavljaju osim ako `VRR_CAP` nije eksplicitno postavljen.
5. **Zaštitna pravila međusobnog isključivanja:**
   - **FSR 4 / OptiScaler + vkBasalt:** Uvijek nameće `ENABLE_VKBASALT=0` kad god je aktivan `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` ili `USE_OPTISCALER=1` (sprječava dvostruko izoštravanje i HDR10 rezanje).
   - **MLFG + niska latencija / VRR ograničenja:** `MLFG=1` (`USE_MLFG=1`) izvozi `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, uklanja `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` i `DXVK_FRAME_PACE` te izvozi `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` na AMD RDNA 3. Kada je `USE_MLFG=0` i VRR ograničenje aktivno, izvozi se `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Matrica niske latencije i pametnih zadanih postavki (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, troslojna predmemorija):**
     - **Dijeljeni deklarativni registar i troslojna predmemorija:** Zajednički PCI ID-ovi grafičkih kartica, anti-cheat AppID-ovi, skupovi upravljanih i zastarjelih Proton varijabli, nazivi `vkBasalt` predložaka i zaštite po igri čuvaju se u `share/rules.json` (s ugrađenim rezervnim vrijednostima). `steam-auto-detect` održava troslojnu samonevažeću predmemoriju (`hw.env`, `audio.env`, `app-<APPID>.env`); zaobiđite je bilo kada uz `SAP_NO_CACHE=1`.
     - **Zadane postavke AMD RADV upravljačkog programa (sigurne za SVE klase uključujući `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` zadano na RDNA 4 / Mesa 27 (`1` na RDNA 3 za naslove izvan UE/Godot bez posebnih zaštita; uključivanje putem `TRANSFER_QUEUE=1` postavlja `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD, kada je `USE_MLFG=0` -> nativni `VK_AMD_anti_lag` u Mesa 26.3+/27.0 uz `ENABLE_LAYER_MESA_ANTI_LAG=0`) i `USE_VK_VIDEO_DECODE=1` (AMD -> deduplicirani `RADV_EXPERIMENTAL=video_decode`). Eksperimentalne RDNA 4 računske oznake (`hic,bfloat16,msrtss`) ostaju samo po izričitom izboru preko `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge kao zadani način (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Zadano uključen na Proton naslovima bez anti-cheata (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, izvan zaštićenih igara), izvozi `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` općenito / `200` natjecateljski), `PROTON_FSR4_UPGRADE=1` na RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` na RDNA 3 za Proton-CachyOS), neobavezni `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, automatski uklanja konfliktni `wmma_rdna3_workaround` prema `#364`), automatski `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` na PipeWire izlazima za slušalice, `PROTON_NATIVE_AGS=1` na AMD-u, `PROTON_USE_WOW64=1` (`wow64`) i `WAYLANDDRV_RAWINPUT=1` (izvozi se **samo** kada je `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` i Steam Controller način je `off`). Tvrdo blokiran (`=0`) u `competitive-anticheat`, `AppID 594650` i nativnim Linux igrama. Starije kartice s Vulkanom <1.3 bez anti-cheata automatski biraju `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) ima XWayland zaštitu svjesnu inačice za Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Sloj Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Zadano isključen (`LOW_LATENCY_LAYER=0`) na RDNA 4 (`Korthos-Software/low_latency_layer#39`) i kad god je aktivan `PROTON_VKD3D_LOWLATENCY=1`; automatski se aktivira na starijim AMD naslovima bez anti-cheata s `sl.reflex.dll`, `sl.interposer.dll` ili `nvngx_dlss*.dll` kada je sigurno. Tvrdo blokiran (`=0`) pri `MLFG=1`, u `competitive-anticheat` i u nativnim Linux igrama.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` na AMD RDNA 3/4 `legacy-upscaler`):** Automatski aktivira `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) na AMD RDNA 3/4 Proton naslovima bez anti-cheata s DLSS/XeSS/FSR 2 DLL bibliotekama bez nativnog FSR 3.1+ i međusobno isključuje `USE_AFMF=1` (`DISABLE_AFMF=1`) kako se OptiScaler i `VK_LAYER_AFMF` nikada ne bi slagali na swapchainu. Tvrdo zaključan na isključeno u `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` i nativnom Linuxu; isključenje putem `OPTISCALER=0`, `USE_OPTISCALER=0` ili `CONSERVATIVE=1`.
     - **Zaštite za Unreal Engine 4/5 i stabilnost compute ringa na RDNA 4 (`AUTO_ENGINE_UE=1`):** Prepoznaje UE4/UE5 strukturu (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), zadano postavlja `USE_TRANSFER_QUEUE=0` i `USE_BLEEDING_EDGE=0` na AMD RADV (osim uz izričiti zahtjev), zadržava `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` i sigurne `VKD3D_CONFIG` postavke te primjenjuje namjenske zaštite protiv blokiranja compute ringa na RDNA 4 za Forza Horizon 6 (`2483190`) i Deep Rock Galactic (`548430`).
     - **Generiranje kadrova s prioritetom niske latencije (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` zadano):** I `MLFG` i korisnički sloj `afmf-linux` (`VK_LAYER_AFMF`, aktiviran putem `enable_environment: {"AFMF_ENABLE": "1"}`) ostaju zadano isključeni kako bi DX11/DX12 mehanizmi niske latencije ostali aktivni. Kada se izričito uključi na naslovu bez anti-cheata i izvan VR-a (`AFMF=1` / `USE_AFMF=1`), `steam-auto-run` izvozi `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` pod Gamescopeom, isključuje `PROTON_VKD3D_LOWLATENCY`, prepolovljuje `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` na `floor(VRR_CAP / 2)` (npr. `120 FPS` osnova na 240 Hz VRR), zadržava nativni RADV Anti-Lag, međusobno isključuje `MLFG=1` i tvrdo zaključava `DISABLE_AFMF=1` na `competitive-anticheat`, `AppID 594650`, `vr` i `vr-run`.
     - **Izričito isključenje s `=0`, `CONSERVATIVE=1` i nasljeđivanje profila:** Svaka kratica (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) ili `.env` ključ (`USE_*=0`) uredno nadjačava pametne zadane postavke; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) odjednom isključuje sve eksperimentalne postavke; starije `.env` datoteke bez novih ključeva automatski nasljeđuju trenutne zadane vrijednosti.
     - **Usmjeravanje nativnog Wayland overlaya i PipeWire sesije:**
       - **Učitavanje `environment.d/*.conf` uživo:** `steam-auto-run` i `steam-auto-detect` učitavaju sigurne ključeve sesije (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) iz `$XDG_CONFIG_HOME/environment.d/*.conf` sa strogim redoslijedom prednosti (`Caller Env > Per-Game .env > environment.d > Smart Defaults`).
       - **Politika službenog Steam pokretača:** Zadržava nativni `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + dinamički `PROTON_DISCORD_BRIDGE=1` (automatski aktivan kada se otkrije IPC socket ili proces za Discord/Vesktop/Equibop; nadjačavanje putem `SAP_DISCORD_IPC=0|1`) unutar službenog Steama. Čuva naslijeđeni `MESA_SHADER_CACHE_MAX_SIZE` (zadaje `16G` samo ako nije postavljen) i održava `LD_PRELOAD` čistim (`KEEP_OVERLAY=1` čuva Valveov overlay pod nativnim Waylandom; `NO_OVERLAY=1` ga isključuje).
     - **Tiha pokretanja bez dijaloga i XWayland SDL izolacija:** `NO_GUI=1` je zadana vrijednost pa se igre bez spremljenog `.env` profila pokreću odmah bez prekidajućih `kdialog`/`zenity` prozora (uključite putem `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` ili kroz `steam-auto-ui`). Pod `USE_XWAYLAND=1` izričito se izvoze i `SDL_VIDEODRIVER=x11` i `SDL_VIDEO_DRIVER=x11` kako naslijeđeni `SDL_VIDEO_DRIVER=wayland` ne bi procurio u XWayland igre poput `AppID 594650`.
   - **Zaštita kompatibilnosti za Hunt: Showdown 1896 (`AppID 594650`):** Nameće `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` i `USE_NET_OPT=1` bez sukoba s `USE_STEAM_CONTROLLER`. Izričiti odabir `SHARPEN=1` aktivira `sharp-taa.conf` (`dls:cas` sa smanjenjem šuma, `depthCapture = off`, `enableOnLaunch = True`, bez gama/tonemapa), uz napomenu o kompatibilnosti Cryteka i EAC-a za ReShade/overlaje. I `steam-auto-run --doctor` i `steam-auto-ui` provjeravaju `CompatToolMapping` u `config/config.vdf` za `594650` i upozoravaju ako nije postavljen ili pokazuje na `proton-cachyos*` (preporučuju `Proton 11.0-2` ili `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (zadano): prepoznaje Valve hardver iz 2026. (`28de:{1302,1303,1304,1305,1005,1007}`) putem `/sys/bus/usb/devices/*` i `/sys/class/hidraw/*` (uključujući BLE) i bira `wayland-hdr` na Wayland sesijama (ili `xwayland` na X11).
     - `wayland-hdr`: zadržava nativni `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) bez prisilnog `LD_PRELOAD` opterećenja overlaya, potiskuje `WAYLANDDRV_RAWINPUT`, izvozi `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (izostavlja `sdlinput`), pokreće pozadinski nadzor koji primjenjuje `steam steam://forceinputappid/<APPID>` (~3s + potvrdni signal ~8s) te prati `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounce >= 2s) za ponovnu primjenu pri ponovnom povezivanju kontrolera, i vraća Desktop raspored (`steam://forceinputappid/413080` pa `0`) u jedinstvenoj `EXIT`/`INT`/`TERM` zamci.
     - `xwayland`: rezervni način koji prisiljava `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (bez `sdlinput`) za pogone koji zahtijevaju Steam Input pod XWaylandom.
     - `off` (`0`): isključuje sva pravila usmjeravanja za Steam Controller. Naslijeđeni `USE_STEAM_CONTROLLER=1` preslikava se u `wayland-hdr` na Waylandu ili `xwayland` na X11.
   - **Moderni DX12 + Safe DX12:** Na AMD-u izvozi `PROTON_NATIVE_AGS=1` te `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` kada je `USE_SAFEDX12=0` (postavlja `VKD3D_CONFIG=dxr12` i izostavlja `vkd3dbindlesstb` kada je `SAFEDX12=1`).
6. **Mapiranje tokena kompatibilnosti i uklanjanje zastarjelih varijabli:** Upravljane značajke dodaju se bez prepisivanja postojećih korisničkih vrijednosti u obje varijable `PROTON_ADD_CONFIG` i `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Zastarjele Proton/Wine varijable navedene u `share/rules.json` (`retired_proton_vars`) automatski se čiste pri pokretanju i uklanjaju tijekom `steam-auto-sync --sanitize`.
7. **Automatski HDR u KDE Plasma 6 (`AUTO_HDR_SWITCH=1` zadano na Waylandu):** Aktivira se automatski za pokretanja izvan XWaylanda i Gamescopea kada je dostupan `kscreen-doctor` i aktivno `DXVK_HDR=1` (ili `USE_HDR=1`). Provjerava primarni aktivni izlaz putem `kscreen-doctor -o`: ako je HDR već uključen, ne radi ništa bez treperenja; ako je isključen, uključuje ga prije pokretanja i vraća SDR u jedinstvenoj `EXIT`/`INT`/`TERM` zamci. Isključenje putem `AUTO_HDR_SWITCH=0` ili `DXVK_NO_HDR=1`.
8. **Tihi frametime benchmark (`BENCH=1`):** Pokreće MangoHud u skrivenom CSV načinu (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), pri izlasku obrađuje vremena kadrova, dodaje `Avg FPS`, `1% Low FPS` i `P99 (ms)` u `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` i uklanja privremene CSV datoteke.
9. **Tihi eskalirajući trostupanjski samooporavak od rušenja:** Automatski hvata brza i odgođena rušenja (nenulti izlaz za `< 60s`, podesivo putem `SAP_CRASH_THRESHOLD_SEC`, kako ne bi promaknule odgode procesa UE4 `CrashReportClient.exe`) KAO I jezgrena `amdgpu` GPU-hang / ring-timeout događanja (`journalctl`), Wine/Proton segfault ispise (`coredumpctl`) ili potpise `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (čak i kada Steamov `reaper`/`proton` vrati `exit_code=0`). Deterministički eskalira po AppID-u (vidljivo u `--inspect` i `steam-auto-sync --report`):
   - **Pad 1 -> Stupanj 1 (`SAFE_LAYERS`):** kada je bilo koja eksperimentalna značajka 1. stupnja (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) bila aktivna pri rušenju, sprema `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, briše Steamove predmemorije shadera za igru (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) i zapisuje `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` u `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Ako su svih šest zastavica već bile `0`, preskače suvišni 1. stupanj i prelazi izravno na 2. stupanj uz brisanje predmemorija.
   - **Pad 2 -> Stupanj 2 (`CONSERVATIVE_XWAYLAND`):** eskalira na `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Pad 3+ -> Stupanj 3 (`SAFE_BASELINE`):** sprema `USE_SAFE_BASELINE=1` i uklanja neobavezne Proton/DXVK/VKD3D postavke do minimalnih čistih Proton zadanih vrijednosti (`RECOVERY_STAGE=3`).
   - Brojač uzastopnih rušenja automatski se poništava nakon čiste sesije (`>= 120s`, `exit_code=0`, bez signala rušenja), uz **očuvanje** radnih `.env` postavki oporavka zahvaljujući kojima je igra proradila. Datoteke stanja oporavka automatski istječu i arhiviraju se u `recovery-archive/` nakon nadogradnje Protona ili Mese ili nakon >30 dana (starije datoteke bez vremenske oznake se čuvaju). Upotrijebite `steam-auto-run --reset <APPID>` (ili **Reset Profile** u `steam-auto-ui`) za brisanje `.env` profila i stanja oporavka. Vraćanje Desktop rasporeda uređaja Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) izvršava se bezuvjetno u `EXIT` zamci pri svakom padu.
10. **Životni ciklus raspoređivača i mreže:** Prolazi kroz lanac `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (samo kada je `ananicy-cpp.service` neaktivan) -> izravno pokretanje, uz neobavezni `PRIME=1` (`prime-run`). Ako je `USE_NET_OPT=1`, `steam-net-boost` pokreće referentno brojani `on`/`off` s `flock` uz očuvanje statičnih korijenskih CAKE i HTB + lisnih CAKE hijerarhija.

---

## Jedinstveni upravljački centar (`steam-auto-ui`)

Pokrenite `steam-auto-ui` iz izbornika aplikacija, naredbom `steam-auto-run --ui` ili izravno:

```bash
steam-auto-ui                 # Automatski otkriva Qt6 GUI (PyQt6/PySide6) ili curses TUI
steam-auto-ui --gui           # Prisiljava nativni Qt6 GUI prozor
steam-auto-ui --tui           # Prisiljava stdlib curses TUI (radi preko SSH-a)
steam-auto-ui --lang hr       # Pokreće s eksplicitnim jezikom sučelja (podržano 27 jezika)
steam-auto-ui --check         # Izvodi headless samoprovjeru (ispisuje JSON dijagnostiku)
```

`steam-auto-ui` automatski prepoznaje sistemski lokal iz `LC_ALL` / `LC_MESSAGES` / `LANG` te nudi padajući izbornik jezika uživo u Qt6 GUI-ju (i tipku `L` u `curses` TUI-ju) za prebacivanje između svih 27 jezika (uključujući `hr`) tijekom rada bez ponovnog pokretanja.

### Pet sinkroniziranih prikaza

1. **Igre i profili (Games & Profiles):** Filtrirajuća tablica Steam naslova i Non-Steam unosa samo za čitanje iz `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), značka Upscaler SDK (`AUTO_UPSCALER_INFO`), unaprijed popunjene pametne zadane postavke i provjera međusobnog isključivanja uživo za svih 18 kontrola profila (uključujući `AFMF Frame Generation (afmf-linux)` s automatskim zaključavanjem/opisom za `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` i četveronačinski izbornik `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 brzih predložaka (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), ploča **Resolved Effective Env** uživo s odgodom (izvršava `steam-auto-run --dry-run` s opcijama u memoriji i aktivnim `Guard:` napomenama bez pisanja na disk), `Dry-Run Preview`, gumb za prijelaz na `Benchmarks` i `Reset Profile` (odmah ponovno učitava pametne zadane postavke i Dry-Run ispis).
2. **Sustav i telemetrija (System & Telemetry):** Neblokirajući prikaz uživo za `steam-auto-run --doctor`, stanje `scxctl get` / `sched_ext`, instalirane verzije stoga (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), zauzeće predmemorije shadera (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), upozorenja na downgrade git/AUR paketa iz `/var/log/pacman.log`, VRAM/opterećenje/temperaturu GPU-a, propusnost i `av_delay` iz `tc -s qdisc` za LAN (`10:`) naspram WAN (`20:`/root) te `vr-mode status`.
3. **Sinkronizacija biblioteke (Library Sync):** Zaštitni natpis uživo dok je Steam pokrenut te radnje jednim klikom za `--report`, `--sanitize --dry-run`, `--sanitize` (odbijeno dok Steam radi) i `--migrate-cachy-run`.
4. **Dnevnici i oporavak (Logs & Recovery):** Pregled `last-launch.log` i `last-<APPID>.log`, uvid u `crash_hint` upozorenja i primjena Sigurnog načina jednim klikom (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmark mjerenja (Benchmarks):** Filtrirajuća usporedna tablica `BENCH=1` mjerenja vremena kadrova (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR orkestracija (`vr-run`)

U Steamu postavite **Properties > General > Launch Options** za VR naslove na:

```text
vr-run %command%
```

- Uklanja naslijeđene postavke za klasične zaslone (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) i izričito izvozi `DISABLE_AFMF=1`.
- Automatski odabire diskretnu grafičku karticu s najviše VRAM-a putem `MESA_VK_DEVICE_SELECT` i postavlja `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` na AMD GPU-ovima.
- Dinamički otkriva WiVRn i xrizer OpenXR/OpenVR putanje (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) i konfigurira `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` te `LD_LIBRARY_PATH` bez prepisivanja eksplicitnih korisničkih varijabli.
- Referentno broji `vr-mode on` / `vr-mode off` u `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (uz `flock`) kada je `vr-mode` instaliran (`VR_AUTO_MODE=0` isključuje ovu opciju).
- Izvodi se kroz isti lanac raspoređivača svjestan `ananicy-cpp` servisa (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> izravni `exec`).
- Izračunate varijable možete pregledati u bilo kojem trenutku pomoću `vr-run --dry-run`.

`steam-auto-run` automatski zaobilazi SteamVR (`250820`) i pokretanja s `-vr`/`--vr`, dok `steam-auto-sync` automatski dodjeljuje i čuva `vr-run %command%` za VR naslove.

---

## Sinkronizacija Steam biblioteke (`steam-auto-sync`)

Potpuno zatvorite Steam prije pisanja u `localconfig.vdf`:

```bash
steam-auto-sync --report              # Revizija biblioteke i shortcuts.vdf samo za čitanje
steam-auto-sync --print-library-paths # Prikazuje sve otkrivene Steam biblioteke
steam-auto-sync --dry-run             # Pregled izmjena
steam-auto-sync                       # Umeće steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Pregled čišćenja starih zastavica
steam-auto-sync --sanitize            # Čisti neuredne/zaostale zastavice i zastarjele Proton varijable (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migrira stare cachy-run profile
steam-auto-sync --remove              # Uklanja steam-auto-run omotač
```

- Sigurnosne kopije s vremenskom oznakom `localconfig.vdf.bak.*` automatski se čiste opcijom `--keep-backups N` (zadano `10`; `0` čuva sve).
- Pojedine AppID-ove možete isključiti upisom (jedan po retku, dopušteni su `#` komentari) u `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systemd nadzornik automatske sinkronizacije (`./install.sh --with-auto-sync` ili `steam-auto-sync --install-systemd`) pokreće `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` kad god se Steam manifesti promijene.

---

## Referenca za CLI i profile

### Naredbe

| Namjena | Naredba |
| --- | --- |
| Provjera spremnosti sustava | `steam-auto-run --doctor` (alias `--check-system`) |
| Čišćenje zastarjelih stanja/predmemorija | `steam-auto-run --doctor --clean-stale` |
| Izvoz dijagnostičkog paketa | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Ponovna primjena Steam Input profila | `steam-auto-run --reapply-input <APPID\|0>` |
| Pokretanje Upravljačkog centra (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` ili `steam-auto-run --ui` |
| Inspekcija igre (čitljivo ljudima) | `steam-auto-run --inspect APPID` |
| Inspekcija igre (JSON) | `steam-auto-detect --inspect --json APPID` |
| Interaktivna izmjena profila | `steam-auto-run --configure APPID` |
| Pregled izračunatog okruženja (tekst/JSON) | `steam-auto-run --dry-run [--json] [APPID]` |
| Poništavanje spremljenog profila | `steam-auto-run --reset APPID` |
| Popis spremljenih profila | `steam-auto-run --list-profiles` |
| Prikaz zadnjeg dnevnika pokretanja | `steam-auto-run --last-log [APPID]` |
| Pregled VR okruženja pokretanja | `vr-run --dry-run` |
| Čišćenje Mesa/Steam predmemorija shadera | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Ažuriranje Proton-CachyOS SLR (`gcc`/`llvm`) | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Provjera mrežnog pomoćnika (samo za čitanje) | `steam-net-boost status [IFACE]` |

### Ključevi spremljenih `.env` profila i varijable okruženja

Datoteke profila nalaze se u `~/.config/steam-auto-profiler/profiles/<APPID>.env` i prihvaćaju samo dopušteni popis unosa u obliku `KEY=VALUE` (supstitucije naredbi ljuske i nepoznati ključevi sigurno se ignoriraju):

| `.env` ključ | Env zamjena | Učinak |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Prisiljava XWayland umjesto nativnog Wine Waylanda |
| `USE_FSR4=0` | `FSR4=0` | Isključuje FSR 4 nadogradnju na razini upravljačkog programa (zadano `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Generiranje kadrova po izboru (zadano `0` za minimalnu latenciju); automatski isključuje `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF i VRR limite |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | `VK_LAYER_AFMF` po izboru (zadano `0` za minimalnu latenciju); isključuje `PROTON_VKD3D_LOWLATENCY`, primjenjuje polovicu VRR limita; međusobno isključuje `MLFG=1`; zaključan na isključeno za anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler most (automatski `1` na AMD RDNA 3/4 `legacy-upscaler` naslovima; blokiran za `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Uključuje vkBasalt izoštravanje (isključeno kada je aktivan FSR 4 ili OptiScaler; na `594650` samo uz izričit odabir i napomenu Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Izostavlja eksperimentalne `VKD3D_CONFIG` zastavice i token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktivira mrežni QoS sesije putem `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Preferira nativnu SDL / Steam Input emulaciju |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Čuva Steam Overlay `LD_PRELOAD` |
| `USE_CEF_FIX=1` | `CEF=1` | Dodaje `--in-process-gpu` za CEF pokretače |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Isključuje NTSync za starije naslove |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Isključuje dekoracije upravitelja prozora |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Prilagođeno DXVK/VKD3D ograničenje sličica (`0` isključuje ograničenje) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Primjenjuje `-6%` marginu u odnosu na osvježavanje monitora (npr. `225 FPS` na 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Dopušta inhibiciju prečaca pod Wine Waylandom (zadano `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` isključuje) | Automatski uključuje HDR u KDE Plasma 6 pri pokretanju i vraća SDR pri izlasku (zadano `1` na Waylandu uz `kscreen-doctor` i `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA red `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (zadano `0` na RDNA 4 / Mesa 27, `1` na RDNA 3 izvan UE/Godot/zaštićenih igara) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D prostorni zvuk samo za slušalice (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`) putem PipeWire oznaka `device.form-factor` / `device.icon-name` i praćenja nadređenih čvorova; `0` na zvučnicima i naslovima s ugrađenim binauralnim zvukom (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Neobavezni OpenAL Soft HRTF putem predmemoriranog `ALSOFT_CONF` (zadano `0`; zadržava `ALSOFT_DRIVERS=pipewire`, ne prepisuje korisnički `ALSOFT_CONF` ni `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 pomak niske latencije u µs (zadano `150` općenito, `200` za `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Neobavezni pomak u µs spojen u `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) bez prepisivanja postojećih unosa |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Neobavezna opcija spojena u `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Izričiti odabir FSR 4 modela (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); uklanja konfliktni `wmma_rdna3_workaround` na RDNA 3 (`#364`) |
| — | `steam-auto-proton-update --toolchain gcc\|llvm` | Odabir zadanog GCC ili eksperimentalnog LLVM kanala za Proton-CachyOS SLR (`--set-toolchain` sprema u `proton-updater.conf`, `--audit-contract` provjerava varijable prema `share/rules.json`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Nativni RADV `VK_AMD_anti_lag` u Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; zadano `1` na AMD-u) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` na Proton-CachyOS (zadano `0` na RDNA 4 / `#39` i pri aktivnom `PROTON_VKD3D_LOWLATENCY=1`; blokirano u anti-cheatu / MLFG-u) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan video dekodiranje putem `RADV_EXPERIMENTAL=video_decode` (zadano `1` na AMD-u; `0` isključuje) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge stek (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; zadano `1` na Proton igrama bez anti-cheata; blokirano za anti-cheat / zaštićene igre / nativni Linux) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Izričito uključivanje eksperimentalnih RDNA 4 oznaka `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (zadano `0` zbog sigurnosti od GPU rušenja) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Odabir `vkBasalt` predloška (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `dls:cas`, `depthCapture = off`, `enableOnLaunch = True`, tipka `VKBASALT_TOGGLE_KEY=Pause`) |
| — | `SAP_NO_CACHE=1` | Zaobilazi troslojnu samonevažeću predmemoriju (`hw.env`, `audio.env`, `app-<APPID>.env`) u `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Glavno isključenje koje deaktivira sve eksperimentalne zadane postavke (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Usmjeravanje za Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` čuva nativni Wayland+HDR + `forceinputappid` i nadzor ponovnog povezivanja; `xwayland` rezervni način; `off` isključuje (stari `1`/`0` podržani) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Pokreće tihi MangoHud CSV benchmark i sprema JSON sažetak |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Tiho pokretanje je zadano (`NO_GUI=1`); postavite `FORCE_GUI=1` ili `NO_GUI=0` za `kdialog`/`zenity` popis provjere prije pokretanja |
| — | `FSR_HUD=1` | Izvozi varijable HUD pokazatelja za FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Dodaje `-vulkan` / omotava s `prime-run` |
| — | `GAMEID=umu-<appid>` | Razrješava AppID za UMU / Lutris / Heroic |

### 3D prostorni zvuk samo za slušalice i virtualni PipeWire izlazi

- **Politika:** `steam-auto-profiler` uključuje Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token `spatialsound`) **samo** na izlazima za slušalice/headsetove. Na zvučnicima ostaje `0`.
- **Označavanje virtualnih PEQ / filter-chain izlaza:** `winepipewire.drv` čita `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) izravno iz PipeWire čvora. Dodajte standardne metapodatke u `capture.props` svog virtualnog izlaza za slušalice (i pokrenite `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Ako su izostavljeni, `steam-auto-detect` prati ciljne čvorove filter-chain lanca (`target.object`, `node.link-group`, `pw-dump` veze, `pw-link -l`), a `steam-auto-run --doctor` ispisuje `[INFO]` napomenu za označavanje.
- **Bez dvostrukog HRTF slaganja:** Ne stavljajte vanjske PipeWire SOFA prostorne filtere preko Steam Audio / Windows Sonic sustava i ostavite `USE_SPATIAL_SOUND=0` za naslove s ugrađenim binauralnim zvukom (npr. `594650` CrySpatial). Parametarski ekvilajzer (PEQ) **ne** ulazi u sukob s HRTF-om i ostaje aktivan.

---

## Lutris, Heroic, Faugus i UMU

- **Lutris:** Omogućite napredne opcije, odaberite `proton-cachyos-slr` (ili vlastitu Proton inačicu), isključite Lutris runtime, dajte prednost sistemskim bibliotekama i postavite prefiks naredbe na `steam-auto-run`.
- **Heroic / Faugus:** Odaberite `proton-cachyos-slr` i dodajte `steam-auto-run` kao wrapper / prefiks naredbe.
- **UMU / Protonfixes:** Po potrebi izvezite `PROTON_VERB=waitforexitandrun` i `GAMEID=umu-<appid>`.

---

## Rješavanje problema

- **Brzo rušenje na Waylandu ili DX12:** Otvorite **Logs & Recovery** u `steam-auto-ui` (ili pokrenite `steam-auto-run --last-log APPID`) i primijenite Sigurni način (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), ili pokrenite `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Anti-cheat igre se ne pokreću:** Koristite `proton-cachyos-slr` (Steam Linux Runtime) i pokrenite `steam-auto-run --doctor` za provjeru EAC v2, `/dev/ntsync` i `vm.max_map_count`.
- **Steam vraća stare opcije pokretanja:** Potpuno zatvorite Steam prije pokretanja `steam-auto-sync` ili `steam-auto-sync --sanitize`.
- **Ponašanje Steam Overlaya na Waylandu:** Zadano `steam-auto-run` drži `LD_PRELOAD` čistim pod nativnim Waylandom; postavite `KEEP_OVERLAY=1` po igri ako želite zadržati Valveov overlay (`XWAYLAND=1` samo kao ručnu rezervu po potrebi). Uredni završeci sa `SIGTERM` (`exit_code=143`) iz višefaznih pokretača (poput Battle.net za Overwatch 2) ne aktiviraju lažno zaključavanje 1./2. stupnja.
- **Pogrešno ili nedostajuće VRR ograničenje:** Postavite eksplicitno `VRR_CAP=<fps>`, `VRR_CAP=0` za isključivanje ili `VRR_MINUS_MARGIN=1` za `-6%` marginu. U Gamescopeu samo eksplicitni `VRR_CAP` izvozi DXVK/VKD3D ograničenja.
- **Provjera mrežnog QoS-a:** Pokrenite `steam-net-boost status` (bez root ovlasti, samo za čitanje). Instalirajte root pomoćnik pomoću `./install.sh --with-net-boost` ako želite automatski mrežni QoS sesije.
- **Dijagnostika i održavanje:** Upotrijebite `steam-auto-run --dry-run --json APPID`, `steam-auto-run --export-diag APPID --output diag.tar.gz` ili `steam-auto-run --doctor --clean-stale` za brzu provjeru i čišćenje zastarjelih stanja.

---

Pogledajte i [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) te [i18n Index](../README.md) sa svih 27 lokaliziranih priručnika.
