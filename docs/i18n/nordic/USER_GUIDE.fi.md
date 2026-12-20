# Steam Auto-Profiler — Käyttöopas

> [English User Guide](../../USER_GUIDE.md) · [Architecture](../../ARCHITECTURE.md) · [Troubleshooting](../../TROUBLESHOOTING.md) · [FAQ](../../FAQ.md) · [i18n Index](../README.md)

Tämä opas kattaa **Steam Auto-Profiler v2.7.0**:n täydellisen asennuksen, huomaamattoman ja automaattisen tasoruutu- ja VR-käynnistysorkestroinnin virallisessa Steam-käynnistimessä, natiivin Wayland- ja PipeWire-istuntointegraation, `steam-auto-ui`-hallintakeskuksen, kirjastojen synkronoinnin (`localconfig.vdf`), suorituskykytestauksen, Steam Controller 2026 Wayland+HDR -reitityksen, matalan viiveen oletusarvot (valinnainen `MLFG=1` / `AFMF=1` -ruutujen generointi), deklaratiivisen `share/rules.json`-rekisterin, kolmikerroksisen itsensä mitätöivän välimuistin (`SAP_NO_CACHE=1`), vain kuulokkeille tarkoitetun 3D-tilaäänen, RDNA 4 -vakaus­suojaukset, viritetyt kohinanvaimennetut `dls:cas` `vkBasalt`-esiasetukset, Proton-CachyOS `-llvm`-työkaluketjun, komennot `--dry-run --json`, `--export-diag` ja `--doctor --clean-stale`, Auto-OptiScalerin, automaattisen KDE Plasma 6 HDR:n, kolmivaiheisen itseparantuvan kaatumisesta palautumisen automaattisella vanhenemisella, automaattisen Mesa-varjostinvälimuistin siivouksen, `CONSERVATIVE=1`-peruutuksen sekä vianmäärityksen.

Steam Auto-Profiler on kevyt Bash/Python-käynnistin ja hallintakeskus Linuxille, joka tunnistaa Steam AppID:n (tai muun kuin Steamin pikakuvakkeen), soveltaa tilannekohtaisen profiilin tiukoilla ajuri-, skaalain- ja huijauksenestosuojauksilla ja käynnistää pelin olemassa olevan käynnistyskomennon. Se ei koskaan sisällytä tai injektoi kolmannen osapuolen Proton-ajonaikaa.

---

## Järjestelmävaatimukset

- Linux-työpöytäistunto (KDE Plasma 6 / Wayland, GNOME, wlroots tai X11), Bash 5+, Python 3.10+, Steam ja perusjärjestelmätyökalut.
- Valinnainen natiivi hallintakeskuksen käyttöliittymä (GUI): `PyQt6` tai `PySide6` (siirtyy automaattisesti ilman ulkoisia riippuvuuksia toimivaan Pythonin standardikirjaston `curses`-TUI-käyttöliittymään).
- Valinnaiset käynnistystä edeltävät tarkistuslistadialogit: `kdialog` tai `zenity`.
- Valinnainen hiljainen ruutuaikamittaus (frametime-vertailu): `mangohud`.
- Valinnainen istuntokohtainen verkkoapuri: `tc`, `ip` ja `ethtool` (`sudo` tarvitaan vain `--with-net-boost`-asennuksen aikana).

---

## Asennus ja päivitykset

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` kopioi kaikki kahdeksan suoritettavaa ohjelmaa (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` ja `steam-auto-proton-update`) hakemistoon `~/.local/bin`, asentaa jaetun deklaratiivisen rekisterin `share/rules.json` polkuun `~/.local/share/steam-auto-profiler/rules.json`, asentaa työpöytäkuvakkeen (`~/.local/share/applications/steam-auto-profiler.desktop`), luo hakemiston `~/.config/steam-auto-profiler/profiles` ja lisää kaikki kuusi kohinanvaimennettua `dls:cas` vkBasalt -esiasetusta (`sharp-taa.conf` sekä `competitive`, `standard`, `vivid`, `shooter` ja `oled-clean`; oletuksena `depthCapture = off`, `enableOnLaunch = True` ja `VKBASALT_TOGGLE_KEY=Pause`). Varmista, että `~/.local/bin` on `PATH`-ympäristömuuttujassa.

Valinnaisia asennuslippuja voidaan yhdistellä:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: asentaa `/usr/local/bin/steam-net-boost`-työkalun (sekä järjestelmätason kopiot muista skripteistä), tiedoston `/usr/local/share/steam-auto-profiler/rules.json` ja kapeasti rajatun salasanattoman sudoers-säännön komennolle `steam-net-boost`.
- `--compat-cachy-run`: poistaa vanhentuneen `/usr/local/bin/cachy-run.bak`-tiedoston ja asentaa `/usr/local/bin/cachy-run`-sovittimen, joka ohjaa kutsut kohteeseen `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): asentaa ja ottaa käyttöön käyttäjäkohtaisen systemd-yksikön `steam-auto-profiler-sync.path` sekä vastaavan kertaluonteisen palvelun kaikille löydetyille Steam-kirjastoille.
- `--with-proton-updater`: asentaa ja ottaa käyttöön päivittäisen käyttäjäkohtaisen systemd-ajastimen `steam-auto-proton-update.timer` Proton-CachyOS SLR -versioiden (`gcc` tai `--toolchain llvm`) päivittämiseksi.
- `--with-steam-controller`: asentaa tiedoston `/etc/udev/rules.d/61-steam-controller-2026.rules` ohjaimille Steam Controller 2026 (`Triton`/`Proteus`) ja Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`), mukaan lukien yhdenmukaiset `ACTION!="remove"` `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` -laiteoikeudet, `ID_MM_DEVICE_IGNORE=1` (`ModemManager`-esto) ja viiveettömästi poistetun USB-valikoivan virransäästön (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: asentaa `/usr/local/bin/steam-auto-clean-shaders`-skriptin ja pacman-koukun `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, joka käynnistyy pakettien `mesa`, `mesa-git`, `lib32-mesa` ja `lib32-mesa-git` päivityksen (`Upgrade`) yhteydessä ja tyhjentää vanhentuneet varjostinvälimuistit automaattisesti.
- `--with-completions`: asentaa `bash`-, `zsh`- ja `fish`-täydennykset kaikille kahdeksalle komennolle käyttäjän XDG-täydennyshakemistoihin (tai `/usr/share/...`-polkuihin yhdessä `--system`-lipun kanssa).
- `--with-man`: asentaa `man(1)`-sivut kaikille kahdeksalle komennolle hakemistoon `~/.local/share/man/man1/` (tai `/usr/share/man/man1/` yhdessä `--system`-lipun kanssa).
- `--system`: asentaa valinnaiset komentorivitäydennykset ja man-sivut järjestelmän `/usr/share/...`-hakemistoihin käyttäjän XDG-hakemistojen sijaan.
- `--uninstall`: poistaa asennetut binäärit, tiedoston `rules.json`, työpöytäkuvakkeen, valinnaiset täydennykset ja man-sivut, verkkoapurin ja sudoers-säännön, Steam Controller -udev-säännöt, Mesa-pacman-koukun, yhteensopivuussovittimen sekä käyttäjän systemd-yksiköt.

Olemassa olevan asennuksen päivittäminen:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Tarkista järjestelmän valmius ennen pelien synkronointia:

```bash
steam-auto-run --doctor
```

---

## Päästä päähän -käynnistysputki

1. **AppID:n selvitys:** Tarkistaa järjestyksessä muuttujat `SteamAppId`, `STEAM_COMPAT_APP_ID` ja sitten `GAMEID` (poistaen mahdollisen `umu-`-etuliitteen Lutris/Heroic/UMU-käynnistyksissä).
2. **Kirjastojen ja pikakuvakkeiden tunnistus:** `steam-auto-detect` hakee Steamin juurihakemistot ja toissijaiset kirjastot tiedostosta `libraryfolders.vdf`, lukee manifestin `appmanifest_<APPID>.acf` tai turvautuu vain luku -tilassa binääriseen tiedostoon `userdata/*/config/shortcuts.vdf`. Tämän jälkeen se suorittaa yhden läpikäynnin `find`-haun enintään 10 tason syvyyteen (ohittaen hakemistot `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Viisitasoinen luokittelujärjestys:**
   - **1. `competitive-anticheat`:** Tunnettu kilpailullinen AppID tai havaittu huijaukseneston ajonaika (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE jne.). Poistaa käytöstä OptiScalerin, MLFG:n, vkBasaltin ja asynkronisen DXVK:n; ottaa käyttöön matalan viiveen tilan ja istunnon verkko-QoS:n.
   - **2. `vr`:** Havaittu `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` tai `vr-run`/`-vr`-pikakuvakeliput. Asettaa muuttujan `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modulaarinen FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Ottaa käyttöön ajuritason FSR 4 -päivityksen (`PROTON_FSR4_UPGRADE=1` tai `PROTON_FSR4_RDNA3_UPGRADE=1` AMD RDNA 3 -näytönohjaimilla).
   - **4. `legacy-upscaler`:** Vanhemmat DLSS- (`nvngx_dlss*.dll`), XeSS- (`libxess*.dll`), Streamline- (`sl.interposer.dll`) tai FSR 2/3.0 -kirjastot. Merkitsee `AUTO_OPTISCALER=1` ja asettaa ohjaustiedon `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Turvallinen natiivi Wine Wayland + matalan viiveen VRR-profiili.
4. **VRR-virkistystaajuuden rajoitus:** Erikseen asetettu `VRR_CAP=<fps>` voittaa aina (`VRR_CAP=0` poistaa rajoituksen käytöstä). Muutoin aktiivisen näytön virkistystaajuus luetaan työkaluilla `kscreen-doctor` (KDE Plasma 6:n aktiivinen `*`-tila tai perinteinen `Hz`), `wlr-randr` tai `xrandr` ja asetetaan oletuksena 1:1-suhteessa (`240 FPS` 240 Hz:n näytöllä). Aseta `VRR_MINUS_MARGIN=1`, jos haluat valinnaisen `-6%` VRR-turvamarginaalin (`hz * 94 / 100`, esim. `225 FPS` 240 Hz:n näytöllä). Gamescope-istunnoissa DXVK/VKD3D-rajoitukset jätetään asettamatta, ellei `VRR_CAP` ole erikseen määritetty.
5. **Keskinäisen poissulkemisen suojaukset ja älykkäät oletukset (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` pakotetaan aina, kun `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` tai `USE_OPTISCALER=1` on aktiivinen (estää kaksinkertaisen terävöinnin ja HDR10-leikkautumisen).
   - **MLFG + matala viive / VRR-rajoitukset:** `MLFG=1` (`USE_MLFG=1`) asettaa muuttujat `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, poistaa muuttujat `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` ja `DXVK_FRAME_PACE` sekä asettaa muuttujan `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` AMD RDNA 3:lla. Kun `USE_MLFG=0` ja VRR-rajoitus on käytössä, asetetaan `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Jaettu deklaratiivinen rekisteri ja kolmikerroksinen välimuisti:** Yleiset GPU PCI -tunnukset, anti-cheat AppID:t, hallitut ja käytöstä poistetut Proton-muuttujat (`retired_proton_vars`), vkBasalt-esiasetusten nimet ja pelikohtaiset suojaukset sijaitsevat tiedostossa `share/rules.json` (fail-open-varamekanismilla). `steam-auto-detect` ylläpitää kolmikerroksista itsensä mitätöivää välimuistia (`hw.env`, `audio.env`, `app-<APPID>.env`); välimuistin voi ohittaa milloin tahansa muuttujalla `SAP_NO_CACHE=1`.
   - **Ajuritason AMD RADV -oletukset (Mesa 27.0 / RDNA 4, turvalliset kaikissa luokissa):** `USE_TRANSFER_QUEUE=0` oletuksena RDNA 4:llä ja Mesa 27:llä (`1` muilla kuin UE/Godot/suojatuilla RDNA 3 -peleillä; valinnainen käyttöönotto `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD, kun `USE_MLFG=0` -> natiivi Mesa 26.3+/27.0 `VK_AMD_anti_lag` ja `ENABLE_LAYER_MESA_ANTI_LAG=0`) sekä `USE_VK_VIDEO_DECODE=1` (AMD -> deduplikoitu `RADV_EXPERIMENTAL=video_decode`). Kokeelliset RDNA 4 -laskentaliput (`hic,bfloat16,msrtss`) ovat erikseen valittavissa muuttujalla `RADV_EXP_COMPUTE=1`.
   - **Ultra Bleeding-Edge -oletus (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Käytössä oletuksena huijauksenestottomissa Proton-peleissä (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, suojattujen pelien ulkopuolella). Vie muuttujat `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` yleinen / `200` kilpailullinen, sekä `DXVK_CONFIG`-yhdistäminen muuttujille `DXVK_LOW_LATENCY_OFFSET` ja `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP` muita asetuksia ylikirjoittamatta), `PROTON_FSR4_UPGRADE=1` RDNA 4:llä (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` RDNA 3:lla Proton-CachyOS:ssä), valinnainen `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, joka poistaa ristiriitaisen `wmma_rdna3_workaround`-asetuksen RDNA 3:lla ongelman `#364` mukaisesti), automaattinen `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` kuuloke-PipeWire-ulostuloissa, `PROTON_NATIVE_AGS=1` AMD:llä, `PROTON_USE_WOW64=1` (`wow64`) ja `WAYLANDDRV_RAWINPUT=1` (**vain** kun `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` ja Steam Controller -tila on `off`). Estetty kovasti (`=0`) luokassa `competitive-anticheat`, pelissä `AppID 594650` ja natiiveissa Linux-peleissä. Vanhemmat Vulkan <1.3 -näytönohjaimet valitsevat automaattisesti `PROTON_DXVK_SAREK=1` (`dxvksarek`). Pelillä `2073850` (THE FINALS) on versiotietoinen XWayland-suojaus Proton-CachyOS `11.0-20261203`/`20261204` -versioille (`#369`).
   - **Reflex -> Anti-Lag 2 -kerros (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Pois päältä oletuksena (`LOW_LATENCY_LAYER=0`) RDNA 4:llä (ylävirran ongelma `Korthos-Software/low_latency_layer#39`) ja aina, kun `PROTON_VKD3D_LOWLATENCY=1` on aktiivinen. Aktivoituu vain turvallisesti vanhemmissa AMD-peleissä tai käyttäjän valinnalla; estetty kovasti, kun `MLFG=1`, luokassa `competitive-anticheat` ja natiiveissa Linux-peleissä.
   - **Auto-OptiScaler (`AUTO_OPTISCALER=1`):** Aktivoi automaattisesti `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) AMD RDNA 3/4 -näytönohjaimilla huijauksenestottomissa `legacy-upscaler`-peleissä ilman natiivia FSR 3.1+ -tukea, ja sulkee pois `USE_AFMF=1`:n (`DISABLE_AFMF=1`). Estetty peleissä `competitive-anticheat`, `594650`, `2483190`, `548430` ja natiiveissa Linux-peleissä; poistettavissa muuttujilla `OPTISCALER=0`, `USE_OPTISCALER=0` tai `CONSERVATIVE=1`.
   - **Unreal Engine 4/5 & RDNA 4 -laskentarenkaan vakaus­suojaukset (`AUTO_ENGINE_UE=1`):** Tunnistaa UE4/UE5-rakenteen, asettaa AMD RADV:llä oletuksiksi `USE_TRANSFER_QUEUE=0` ja `USE_BLEEDING_EDGE=0` ja lisää erityissuojaukset peleille Forza Horizon 6 (`2483190`) ja Deep Rock Galactic (`548430`).
   - **Matalan viiveen ensisijaisuus ja valinnainen ruutujen generointi (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` oletuksena):** Sekä `MLFG` että käyttäjätilan `afmf-linux` (`VK_LAYER_AFMF`) pysyvät oletuksena poissa käytöstä, jotta `PROTON_DXVK_LOWLATENCY=1` ja `PROTON_VKD3D_LOWLATENCY=1` pysyvät aktiivisina. Kun käyttäjä ottaa käyttöön `AFMF=1` (`USE_AFMF=1`) huijauksenestottomassa ja ei-VR-pelissä, `steam-auto-run` vie muuttujat `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto` ja `AFMF_GAMESCOPE=1` (Gamescopessa), poistaa käytöstä `PROTON_VKD3D_LOWLATENCY`:n, puolittaa `DXVK_FRAME_RATE`- ja `VKD3D_FRAME_RATE`-arvot arvoon `floor(VRR_CAP / 2)` (esim. `120 FPS` 240 Hz:n VRR:llä), pitää natiivin RADV Anti-Lagin päällä, sulkee pois `MLFG=1`:n ja lukitsee `DISABLE_AFMF=1` luokissa `competitive-anticheat`, `AppID 594650`, `vr` ja `vr-run`.
   - **Suora `=0`-ohitus, `CONSERVATIVE=1` ja profiilien periytyminen:** Kaikki lyhenneohitukset (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) sekä `.env`-avaimet (`USE_*=0`) ohittavat älykkäät oletukset siististi. `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) poistaa kaikki kokeelliset oletukset kerralla. Vanhemmat `.env`-tiedostot perivät uudet oletukset automaattisesti.
   - **Natiivi Wayland- ja PipeWire-reititys:** `steam-auto-run` ja `steam-auto-detect` lukevat turvalliset istuntoavaimet hakemistosta `$XDG_CONFIG_HOME/environment.d/*.conf` prioriteettijärjestyksessä (`Kutsujan ympäristö > Pelikohtainen .env > environment.d > Älykkäät oletukset`). Oletuksena käytetään natiivia `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) sekä dynaamista `PROTON_DISCORD_BRIDGE=1`-siltaa (ohitus `SAP_DISCORD_IPC=0|1`). `LD_PRELOAD` pidetään puhtaana oletuksena (`KEEP_OVERLAY=1` säilyttää Steam Overlayn natiivissa Waylandissa; `NO_OVERLAY=1` poistaa sen).
   - **Hiljaiset käynnistykset ja XWayland SDL -eristys:** `NO_GUI=1` on oletus, joten tallentamattomat pelit käynnistyvät suoraan ilman `kdialog`/`zenity`-dialogeja (`FORCE_GUI=1` tai `steam-auto-run --configure <APPID>` avaa dialogin). `USE_XWAYLAND=1`-tilassa asetetaan sekä `SDL_VIDEODRIVER=x11` että `SDL_VIDEO_DRIVER=x11`.
   - **Hunt: Showdown 1896 (`AppID 594650`) -yhteensopivuussuoja:** Pakottaa tilan `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` ja `USE_NET_OPT=1` ilman ristiriitaa `USE_STEAM_CONTROLLER`-asetuksen kanssa. `steam-auto-run --doctor` ja `steam-auto-ui` tarkistavat tiedoston `config/config.vdf` `CompatToolMapping`-merkinnän pelille `594650` (suositus: Valven `Proton 11.0-2` tai `Proton Hotfix`). Valinnainen `SHARPEN=1` toimii `594650`-pelissä `vkBasalt`-terävöinnillä, mutta huomioi Crytekin/EAC:n käyttöehtorajoitus (ulkoinen Vulkan-jälkikäsittelykerros on käyttäjän omalla vastuulla).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (oletus): tunnistaa Valve 2026 -laitteiston (`28de:{1302,1303,1304,1305,1005,1007}`) poluista `/sys/bus/usb/devices/*` ja `/sys/class/hidraw/*` (mukaan lukien BLE) ja valitsee Waylandissa `wayland-hdr` (X11:ssä `xwayland`).
     - `wayland-hdr`: säilyttää natiivin `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) ilman turhaa `LD_PRELOAD`-kuormaa, estää `WAYLANDDRV_RAWINPUT`:n, vie `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (ilman `sdlinput`-tunnistetta), käynnistää taustavalvojan joka kutsuu `steam steam://forceinputappid/<APPID>` ja seuraa `udevadm monitor`-tapahtumia (≥ 2 s vaimennus) uudelleenyhdistysten varalta sekä palauttaa työpöytäasettelun (`steam://forceinputappid/413080` ja sitten `0`) `EXIT`/`INT`/`TERM`-siepparissa.
     - `xwayland`: varatila (`USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0`, ilman `sdlinput`).
     - `off` (`0`): poistaa kaikki Steam Controller -reititysohitukset. Vanha `USE_STEAM_CONTROLLER=1` kartoittuu tilaan `wayland-hdr` Waylandissa tai `xwayland` X11:ssä.
   - **Moderni DX12 + Safe DX12:** Asettaa `PROTON_NATIVE_AGS=1` AMD-näytönohjaimilla sekä `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, kun `USE_SAFEDX12=0` (asettaa `VKD3D_CONFIG=dxr12` ja jättää `vkd3dbindlesstb`:n pois, kun `SAFEDX12=1`).
6. **Compat-tunnisteiden kartoitus ja vanhentuneiden muuttujien siivous:** Hallitut ominaisuudet lisätään käyttäjän aiempia arvoja ylikirjoittamatta sekä muuttujaan `PROTON_ADD_CONFIG` että `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Vanhentuneet Proton/Wine-muuttujat, jotka on lueteltu tiedostossa `share/rules.json` (`retired_proton_vars`), poistetaan automaattisesti käynnistyksen yhteydessä ja siivotaan komennolla `steam-auto-sync --sanitize`.
7. **Automaattinen KDE Plasma 6 HDR (`AUTO_HDR_SWITCH=1` oletuksena Waylandissa):** Käytössä automaattisesti ei-XWayland- ja ei-Gamescope-käynnistyksissä, kun `kscreen-doctor` on saatavilla ja `DXVK_HDR=1` (tai `USE_HDR=1`). Tarkistaa ensisijaisen näytön komennolla `kscreen-doctor -o`: jos HDR on jo päällä, mitään ei tehdä (ei välkkymistä); jos HDR on pois päältä, ottaa sen käyttöön ennen käynnistystä ja palauttaa SDR-tilan `EXIT`/`INT`/`TERM`-siepparissa. Poista käytöstä asetuksella `AUTO_HDR_SWITCH=0` tai `DXVK_NO_HDR=1`.
8. **Hiljainen ruutuaikamittaus (`BENCH=1`):** Käyttää MangoHudia piilotetussa CSV-tilassa (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), jäsentää ruutuajat pelin päätyttyä, lisää arvot `Avg FPS`, `1% Low FPS` ja `P99 (ms)` tiedostoon `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` ja poistaa väliaikaiset CSV-tiedostot.
9. **Kolmivaiheinen itseparantuva kaatumisesta palautuminen:** Havaitsee automaattisesti sekä nopeat/viivästyneet kaatumiset (`< 60s` virhepoistuminen, säädettävissä muuttujalla `SAP_CRASH_THRESHOLD_SEC`) että ytimen `amdgpu`-GPU-jumiutumis- / ring-timeout-tapahtumat (`journalctl`), Wine/Proton-kaatumisvedokset (`coredumpctl`) ja `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` -tunnisteet (myös silloin kun Steamin `reaper`/`proton`-kääre palauttaa `exit_code=0`). Etenee deterministisesti pelikohtaisesti:
   - **Kaatuminen 1 -> Vaihe 1 (`SAFE_LAYERS`):** jos jokin kokeellinen Vaihe 1 -ominaisuus (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) oli aktiivinen, tallentaa arvot `=0` näille kaikille, tyhjentää pelin Steam-varjostinvälimuistit (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) ja kirjaa tilan `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` polkuun `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Jos kaikki kuusi olivat jo `0`, siirrytään suoraan Vaiheeseen 2.
   - **Kaatuminen 2 -> Vaihe 2 (`CONSERVATIVE_XWAYLAND`):** tallentaa `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Kaatuminen 3+ -> Vaihe 3 (`SAFE_BASELINE`):** tallentaa `USE_SAFE_BASELINE=1` ja riisuu valinnaiset Proton/DXVK/VKD3D-ohitukset puhtaisiin Proton-oletuksiin (`RECOVERY_STAGE=3`).
   - Peräkkäisten kaatumisten laskuri nollautuu automaattisesti onnistuneen istunnon jälkeen (`>= 120s`, `exit_code=0`, ei kaatumissignaaleja), samalla kun toimiva `.env`-palautusprofiili säilytetään. Palautustilatiedostot vanhenevat ja arkistoituvat automaattisesti hakemistoon `recovery-archive/` Proton- tai Mesa-päivityksen jälkeen tai kun ikä ylittää 30 päivää. Komento `steam-auto-run --reset <APPID>` (tai `steam-auto-ui`:n **Reset Profile**) tyhjentää sekä `.env`-profiilin että palautustilan. Steam Controller 2026:n työpöytäasettelun palautus (`steam://forceinputappid/413080` + `0`) ajetaan aina `EXIT`-siepparissa.
10. **Skeduleri- ja verkkoelinkaari:** Suorittaa ketjun `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (vain kun `ananicy-cpp.service` ei ole aktiivinen) -> suora suoritus, valinnaisesti yhdessä `PRIME=1` (`prime-run`) -asetuksen kanssa. Jos `USE_NET_OPT=1`, `steam-net-boost` ajaa viitelasketun `on`/`off`-tilan `flock`-lukituksella säilyttäen staattiset root CAKE- ja HTB + leaf CAKE -jonohierarkiat.

---

## Yhtenäinen hallintakeskus (`steam-auto-ui`)

Käynnistä `steam-auto-ui` työpöydän sovellusvalikosta, komennolla `steam-auto-run --ui` tai suoraan:

```bash
steam-auto-ui                 # Tunnistaa automaattisesti Qt6-GUI:n (PyQt6/PySide6) tai curses-TUI:n
steam-auto-ui --gui           # Pakota natiivi Qt6-GUI-ikkuna
steam-auto-ui --tui           # Pakota standardikirjaston curses-TUI (toimii SSH:n yli)
steam-auto-ui --lang fi       # Käynnistä valitulla käyttöliittymäkielellä (27 tuettua kieltä)
steam-auto-ui --check         # Suorita päätön itsetarkistus (tulostaa JSON-diagnostiikan)
```

`steam-auto-ui` tunnistaa järjestelmän kieliasetuksen automaattisesti muuttujista `LC_ALL` / `LC_MESSAGES` / `LANG` ja tarjoaa reaaliaikaisen kielivalikon Qt6-GUI:ssa (sekä pikanäppäimen `L` `curses`-TUI:ssa) kaikkien 27 kielen vaihtamiseen lennossa ilman uudelleenkäynnistystä.

### Viisi synkronoitua näkymää

1. **Games & Profiles:** Suodatettava taulukko Steam-peleistä ja vain luku -tilaisista muista kuin Steamin `shortcuts.vdf`-merkinnöistä (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), skaalain-SDK-tunniste (`AUTO_UPSCALER_INFO`), älyoletusten esitäyttö ja reaaliaikainen keskinäisen poissulkemisen validointi kaikille 18 profiilikontrollille (mukaan lukien `AFMF Frame Generation (afmf-linux)` lukituksella luokissa `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` sekä 4-tilainen `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 pikaesiasetusta (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), reaaliaikainen **Resolved Effective Env** -esikatselu, `Dry-Run Preview`, pikapainike `Benchmarks`-näkymään ja `Reset Profile`.
2. **System & Telemetry:** Ei-estoinen reaaliaikainen näkymä kohteista `steam-auto-run --doctor`, `scxctl get` / `sched_ext` -tila, asennetut pakettiversiot (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), varjostinvälimuistin käyttö (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR-versioalennushälytykset, GPU:n VRAM/käyttöaste/lämpötila, `tc -s qdisc` LAN (`10:`) vs. WAN (`20:`/root) -siirtonopeus ja `av_delay` sekä `vr-mode status`.
3. **Library Sync:** Reaaliaikainen Steamin käynnissäolotilan suojausbanneri sekä yhden napsautuksen komennot `--report`, `--sanitize --dry-run`, `--sanitize` (estetään Steamin ollessa käynnissä) ja `--migrate-cachy-run`.
4. **Logs & Recovery:** Selaa tiedostoja `last-launch.log` ja `last-<APPID>.log`, tutki `crash_hint`-hälytyksiä ja ota yhdellä napsautuksella käyttöön Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Suodatettava rinnakkaisvertailutaulukko `BENCH=1`-ruutuaika-ajoista (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR-orkestrointi (`vr-run`)

Aseta VR-peleille Steamissa kohdassa **Ominaisuudet > Yleiset > Käynnistysasetukset**:

```text
vr-run %command%
```

- Poistaa periytyvät tasoruutujen ohitukset (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) ja vie eksplisiittisesti muuttujan `DISABLE_AFMF=1`.
- Valitsee automaattisesti suurimmalla VRAM-muistilla varustetun erillisnäytönohjaimen muuttujalla `MESA_VK_DEVICE_SELECT` ja asettaa AMD-näytönohjaimilla `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`.
- Etsii dynaamisesti WiVRn- ja xrizer OpenXR/OpenVR -polut (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) ja konfiguroi muuttujat `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` ja `LD_LIBRARY_PATH` ylikirjoittamatta käyttäjän omia asetuksia.
- Viitelaskee tilat `vr-mode on` / `vr-mode off` tiedostossa `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (`flock`-lukituksella), kun `vr-mode` on asennettu (`VR_AUTO_MODE=0` poistaa toiminnon käytöstä).
- Suorittaa saman `ananicy-cpp`-tietoisen skeduleriketjun (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> suora `exec`).
- Esikatsele lopulliset ympäristömuuttujat milloin tahansa komennolla `vr-run --dry-run`.

`steam-auto-run` ohittaa automaattisesti SteamVR:n (`250820`) ja `-vr`/`--vr`-käynnistykset, ja `steam-auto-sync` määrittää sekä säilyttää automaattisesti komennon `vr-run %command%` VR-peleille.

---

## Steam-kirjaston synkronointi (`steam-auto-sync`)

Sulje Steam kokonaan ennen tiedostoon `localconfig.vdf` kirjoittamista:

```bash
steam-auto-sync --report              # Vain luku -tilainen kirjaston ja shortcuts.vdf:n tarkastus
steam-auto-sync --print-library-paths # Näytä kaikki löydetyt Steam-kirjastot
steam-auto-sync --dry-run             # Esikatsele muutokset
steam-auto-sync                       # Lisää steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Esikatsele vanhojen lippujen siivous
steam-auto-sync --sanitize            # Siivoa sotkuiset/orvot liput (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Siirrä vanhat cachy-run-profiilit
steam-auto-sync --remove              # Poista steam-auto-run-kääre
```

- Aikaleimatut `localconfig.vdf.bak.*`-varmuuskopiot siivotaan automaattisesti lipulla `--keep-backups N` (oletus `10`; `0` säilyttää kaikki).
- Voit jättää tiettyjä AppID-tunnuksia synkronoinnin ulkopuolelle listaamalla ne (yksi per rivi, `#`-kommentit sallittu) tiedostoon `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Systemd auto-sync -valvoja (`./install.sh --with-auto-sync` tai `steam-auto-sync --install-systemd`) suorittaa komennon `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`, kun Steamin manifestit muuttuvat.

---

## Komentorivi- ja profiiliviite

### Komennot

| Tarkoitus | Komento |
| --- | --- |
| Järjestelmän valmiustarkastus | `steam-auto-run --doctor` (alias `--check-system`) |
| Vanhentuneiden tila- ja välimuistitiedostojen siivous | `steam-auto-run --doctor --clean-stale` |
| Diagnostiikkapaketin vienti | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Käynnistysympäristön esikatselu (JSON) | `steam-auto-run --dry-run --json APPID` |
| Steam Input -asettelun uudelleenaktivointi | `steam-auto-run --reapply-input <APPID\|0>` |
| Käynnistä hallintakeskus (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` tai `steam-auto-run --ui` |
| Tarkastele peliä (ihmisluettava) | `steam-auto-run --inspect APPID` |
| Tarkastele peliä (JSON) | `steam-auto-detect --inspect --json APPID` |
| Muokkaa profiilia vuorovaikutteisesti | `steam-auto-run --configure APPID` |
| Esikatsele käynnistysympäristö | `steam-auto-run --dry-run APPID` |
| Palauta tallennettu profiili | `steam-auto-run --reset APPID` |
| Listaa tallennetut profiilit | `steam-auto-run --list-profiles` |
| Näytä viimeisin käynnistysloki | `steam-auto-run --last-log [APPID]` |
| Esikatsele VR-käynnistysympäristö | `vr-run --dry-run` |
| Tyhjennä Mesa/Steam-varjostinvälimuistit | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS SLR -päivitys ja työkaluketju | `steam-auto-proton-update --toolchain gcc\|llvm [--set-toolchain] [--audit-contract]` |
| Tarkastele verkkoapuria (vain luku) | `steam-net-boost status [IFACE]` |

### Tallennetut `.env`-profiiliavaimet ja ympäristöohitukset

Profiilitiedostot sijaitsevat polussa `~/.config/steam-auto-profiler/profiles/<APPID>.env` ja hyväksyvät sallittujen avainten listan mukaisen `KEY=VALUE`-muodon (komentokorvaukset ja tuntemattomat avaimet ohitetaan turvallisesti):

| `.env`-avain | Ympäristöohitus | Vaikutus |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Pakota XWayland natiivin Wine Waylandin sijaan |
| `USE_FSR4=0` | `FSR4=0` | Poista ajuritason FSR 4 -päivitys käytöstä (oletus `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Valinnainen ruutujen generointi (oletus `0` minimiviiveelle); poistaa käytöstä `PROTON_VKD3D_LOWLATENCY`:n, Anti-Lagin, AFMF:n ja VRR-rajoitukset |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Valinnainen `VK_LAYER_AFMF`-ruutujen generointi (oletus `0` minimiviiveelle); poistaa `PROTON_VKD3D_LOWLATENCY`:n, puolittaa VRR-rajan; estetty anti-cheat / `594650` / VR -tiloissa |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler-silta (automaattisesti `1` AMD RDNA 3/4 `legacy-upscaler`-peleissä; estetty `competitive-anticheat`-luokassa) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Ota `dls:cas` `vkBasalt`-terävöinti käyttöön (pois päältä FSR 4:n tai OptiScalerin kanssa; `594650`:ssa Crytek/EAC-varauksella) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Valitse vkBasalt-esiasetus (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `VKBASALT_TOGGLE_KEY=Pause`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Jätä kokeelliset `VKD3D_CONFIG`-liput ja `vkd3dbindlesstb`-tunniste pois |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktivoi istunnon verkko-QoS työkalulla `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Suosi natiivia SDL- / Steam Input -emulointia |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Säilytä Steam Overlayn `LD_PRELOAD` |
| `USE_CEF_FIX=1` | `CEF=1` | Lisää `--in-process-gpu` CEF-käynnistimille |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Poista NTSync käytöstä vanhoilla peleillä |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Poista ikkunanhallinnan kehykset käytöstä |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Mukautettu DXVK/VKD3D-ruutunopeusraja (`0` poistaa rajoituksen) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Sovella `-6%` marginaali näytön virkistystaajuuteen (esim. `225 FPS` 240 Hz:llä) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Salli pikanäppäinten esto Wine Waylandissa (oletus `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` ohitus) | Ota KDE Plasma 6 HDR automaattisesti käyttöön käynnistyksessä ja palauta SDR lopetuksessa (oletus `1` Waylandissa) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA-jono `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (oletus `0` RDNA 4 / Mesa 27, `1` sopivilla RDNA 3 -peleillä) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Vain kuulokkeiden 3D-tilaääni (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound`-tunniste); `0` kaiuttimilla ja sisäisellä binauraalisella äänellä (esim. `594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Valinnainen OpenAL Soft HRTF välimuistitetun `ALSOFT_CONF`-tiedoston kautta (oletus `0`; ei ylikirjoita käyttäjän `ALSOFT_CONF`- tai `~/.alsoftrc`-asetuksia) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12-viivepoikkeama mikrosekunteina (oletus `150` yleinen, `200` kilpailullinen) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Valinnainen etumerkillinen µs-poikkeama yhdistettynä `DXVK_CONFIG`-muuttujaan (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Valinnainen lisäys `DXVK_CONFIG`-muuttujaan (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | FSR 4 -mallin valinta (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; poistaa ristiriitaisen `wmma_rdna3_workaround`:n `#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 natiivi RADV `VK_AMD_anti_lag` (`ENABLE_LAYER_MESA_ANTI_LAG=0`; oletus `1` AMD:llä) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (oletus `0` RDNA 4 / `#39` ja kun `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan-videonpurku (`RADV_EXPERIMENTAL=video_decode`; oletus `1` AMD:llä) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput -pino (oletus `1` huijauksenestottomilla Proton-peleillä) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Valinnainen kokeellinen RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (oletus `0` GPU-jumiutumisten estämiseksi) |
| — | `SAP_NO_CACHE=1` | Ohita kolmikerroksinen laitteisto-/ääni-/pelivälimuisti (`hw.env`, `audio.env`, `app-<APPID>.env`) |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Pääkytkin, joka poistaa kaikki kokeelliset oletukset kerralla |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` säilyttää natiivin Wayland+HDR:n ja `forceinputappid`-valvojan |
| — | `BENCH=1`, `BENCH_DURATION=60` | Suorita hiljainen MangoHud CSV -suorituskykytesti ja tallenna JSON-yhteenveto |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Hiljainen käynnistys on oletus (`NO_GUI=1`); `FORCE_GUI=1` tai `NO_GUI=0` avaa `kdialog`/`zenity`-tarkistuslistan |
| — | `FSR_HUD=1` | Vie FSR/DLSS/MLFG HUD -ilmaisinmuuttujat |
| — | `VULKAN=1` / `PRIME=1` | Lisää `-vulkan` / kääri komennolla `prime-run` |
| — | `GAMEID=umu-<appid>` | Selvitä UMU / Lutris / Heroic AppID:t |

### Vain kuulokkeiden 3D-tilaääni ja PipeWire-virtuaalinielut

- **Käytäntö:** Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound`-tunniste) otetaan käyttöön **vain** kuuloke-/headset-ulostuloissa. Kaiuttimet pysyvät arvossa `0`.
- **Virtuaalisen PEQ:n / suodatinketjun merkitseminen:** `winepipewire.drv` lukee PipeWire-solmun `device.form-factor`-kentän suoraan. Lisää virtuaalisen kuulokeulostulon `capture.props`-osioon metadatatiedot (ja suorita `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Jos merkintä puuttuu, `steam-auto-detect` jäljittää alavirran kohdesolmun (`target.object`, `node.link-group`, `pw-dump`-linkit, `pw-link -l`) ja `steam-auto-run --doctor` näyttää `[INFO]`-merkintävihjeen.
- **Ei kaksinkertaista HRTF:ää:** Älä pinoa ulkoisia PipeWire SOFA -tilaäänisuodattimia Steam Audion / Windows Sonicin päälle ja pidä `USE_SPATIAL_SOUND=0` peleissä, joissa on sisäinen binauraalinen ääni (esim. `594650` CrySpatial). Parametrinen EQ (PEQ) ei ole ristiriidassa HRTF:n kanssa.

### Proton-CachyOS SLR -päivitys ja `-llvm`-työkaluketju

`steam-auto-proton-update` pitää Proton-CachyOS SLR -asennukset ajan tasalla ja tukee sekä oletusarvoista `gcc`- että kokeellista `llvm`-työkaluketjua:

```bash
steam-auto-proton-update --toolchain gcc
steam-auto-proton-update --toolchain llvm --set-toolchain
steam-auto-proton-update --audit-contract
```

`--set-toolchain` tallentaa valinnan tiedostoon `proton-updater.conf`, ja `--audit-contract` tarkistaa Proton-CachyOS-rajapintasopimuksen (käytetyt ympäristömuuttujat ja compat-tunnisteet).

---

## Lutris, Heroic, Faugus ja UMU

- **Lutris:** Ota lisäasetukset käyttöön, valitse `proton-cachyos-slr` (tai oma Proton-versiosi), poista Lutris-ajonaika käytöstä, suosi järjestelmän kirjastoja ja aseta komennon etuliitteeksi `steam-auto-run`.
- **Heroic / Faugus:** Valitse `proton-cachyos-slr` ja lisää `steam-auto-run` kääreeksi tai komennon etuliitteeksi.
- **UMU / Protonfixes:** Vie tarvittaessa muuttujat `PROTON_VERB=waitforexitandrun` ja `GAMEID=umu-<appid>`.

---

## Vianmääritys

- **Nopea kaatuminen Waylandissa tai DX12:ssa:** Avaa **Logs & Recovery** työkalussa `steam-auto-ui` (tai aja `steam-auto-run --last-log APPID`) ja ota käyttöön Safe Mode (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), tai käynnistä komennolla `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Huijauksenestoa käyttävät pelit eivät käynnisty:** Käytä `proton-cachyos-slr`-ajonaikaa (Steam Linux Runtime) ja tarkista komennolla `steam-auto-run --doctor`, että EAC v2, `/dev/ntsync` ja `vm.max_map_count` ovat kunnossa.
- **Diagnostiikkaraportin kerääminen:** Aja `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` tai siivoa vanhentuneet tilatiedostot komennolla `steam-auto-run --doctor --clean-stale`.
- **Steam palauttaa vanhat käynnistysasetukset:** Sulje Steam kokonaan ennen komentojen `steam-auto-sync` tai `steam-auto-sync --sanitize` ajamista.
- **Steam Overlayn toiminta Waylandissa:** Oletuksena `LD_PRELOAD` pidetään puhtaana natiivissa Waylandissa; aseta `KEEP_OVERLAY=1` pelikohtaisesti, jos haluat säilyttää Valven päällekkäiskerroksen (`XWAYLAND=1` vain manuaalisena varatilana). Siisti `SIGTERM` (`exit_code=143`) monivaiheisissa käynnistimissä ei laukaise virheellisiä palautustasoja.
- **Väärä tai puuttuva VRR-rajoitus:** Aseta `VRR_CAP=<fps>` suoraan, `VRR_CAP=0` rajoituksen poistamiseksi tai `VRR_MINUS_MARGIN=1` `-6%` marginaalille. Gamescopessa vain erikseen asetettu `VRR_CAP` vie DXVK/VKD3D-rajoitukset.
- **Verkko-QoS:n tarkistus:** Aja `steam-net-boost status` (etuoikeudeton vain luku -tila). Asenna pääkäyttäjän apuri komennolla `./install.sh --with-net-boost`, jos haluat automaattisen istuntokohtaisen QoS:n.

Katso suunnittelun yksityiskohdat tiedostosta [ARCHITECTURE.md](../../ARCHITECTURE.md), diagnosoidut korjaukset tiedostosta [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), usein kysytyt kysymykset tiedostosta [FAQ.md](../../FAQ.md), englanninkielinen pääopas osoitteesta [English User Guide](../../USER_GUIDE.md) ja kaikki 27 kieliversiota hakemistosta [i18n Index](../README.md).
