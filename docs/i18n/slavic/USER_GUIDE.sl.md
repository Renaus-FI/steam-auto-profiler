# Uporabniški priročnik za Steam Auto-Profiler

> 🌐 [English User Guide](../../USER_GUIDE.md) | [ARCHITECTURE](../../ARCHITECTURE.md) | [TROUBLESHOOTING](../../TROUBLESHOOTING.md) | [FAQ](../../FAQ.md) | [i18n Index](../README.md)

Ta priročnik pokriva celotno namestitev, tiho orkestracijo zagona klasičnih in VR iger v uradnem zaganjalniku Steam, domorodno integracijo seje Wayland in PipeWire, nadzorni center `steam-auto-ui`, sinhronizacijo knjižnice (`localconfig.vdf`), merjenje zmogljivosti, usmerjanje naprave Steam Controller 2026 za Wayland+HDR, privzete nastavitve s poudarkom na nizki zakasnitvi (generiranje sličic `MLFG=1` / `AFMF=1` samo po izrecni izbiri), deklarativni register `share/rules.json`, trislojni predpomnilnik s samodejnim razveljavljanjem (`SAP_NO_CACHE=1`), 3D prostorski zvok samo za slušalke, zaščite stabilnosti za RDNA 4, prilagojene prednastavitve `dls:cas` za `vkBasalt` z odstranjevanjem šuma, kanal `-llvm` za Proton-CachyOS, ukaze `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, samodejni HDR za KDE Plasma 6, pametno tristopenjsko samodejno obnovitev po sesutju s samodejnim potekom, samodejno čiščenje predpomnilnika senčilnikov Mesa, glavno možnost izklopa `CONSERVATIVE=1` ter odpravljanje težav za **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler je lahek zaganjalnik in nadzorni center v jeziku Bash/Python za Linux, ki preveri Steam AppID (ali bližnjico za igro zunaj Steama), uporabi kontekstno prilagojen profil s strogimi zaščitnimi pravili za gonilnike, upscalerje in sisteme proti goljufanju (anti-cheat) ter zažene obstoječi ukaz igre. Nikoli ne vključuje ali vstavlja zunanjega izvajalnega okolja Proton.

---

## Zahteve

- Namizna seja Linux (KDE Plasma 6 / Wayland, GNOME, wlroots ali X11), Bash 5+, Python 3.10+, Steam in standardna sistemska orodja.
- Izbirni domorodni GUI nadzornega centra: `PyQt6` ali `PySide6` (samodejno preklopi na `curses` TUI iz standardne knjižnice brez zunanjih odvisnosti).
- Izbirna pogovorna okna s kontrolnim seznamom pred zagonom: `kdialog` ali `zenity`.
- Izbirno tiho merjenje časov sličic (frametime benchmarking): `mangohud`.
- Izbirni omrežni pomočnik za sejo: `tc`, `ip` in `ethtool` (`sudo` je potreben samo med namestitvijo z zastavico `--with-net-boost`).

---

## Namestitev in posodobitve

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` skopira vseh osem izvedljivih datotek (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` in `steam-auto-proton-update`) v `~/.local/bin`, namesti skupni deklarativni register `share/rules.json` v `~/.local/share/steam-auto-profiler/rules.json`, namesti namizno bližnjico (`~/.local/share/applications/steam-auto-profiler.desktop`), ustvari `~/.config/steam-auto-profiler/profiles` in doda vseh šest prilagojenih prednastavitev `dls:cas` za `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, s privzeto vrednostjo `VKBASALT_TOGGLE_KEY=Pause`). Prepričajte se, da je `~/.local/bin` v spremenljivki `PATH`.

Izbirne zastavice namestitvenega programa je mogoče kombinirati:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: namesti `/usr/local/bin/steam-net-boost` (ter sistemske kopije ostalih skript), `/usr/local/share/steam-auto-profiler/rules.json` in ozko omejeno pravilo sudoers brez gesla za `steam-net-boost`.
- `--compat-cachy-run`: odstrani morebitni zastareli `/usr/local/bin/cachy-run.bak` in namesti posredovalni shim `/usr/local/bin/cachy-run` na `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): namesti in omogoči uporabniško enoto systemd `steam-auto-profiler-sync.path` ter pripadajočo storitev oneshot za vse odkrite knjižnice Steam.
- `--with-proton-updater`: namesti in omogoči dnevni uporabniški časovnik systemd `steam-auto-proton-update.timer` za posodabljanje Proton-CachyOS SLR (gradnje `gcc` ali `--toolchain llvm`).
- `--with-steam-controller`: namesti `/etc/udev/rules.d/61-steam-controller-2026.rules` za Steam Controller 2026 (`Triton`/`Proteus`) in Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) z doslednimi dovoljenji `ACTION!="remove"` `uaccess`/`uucp` za `usb`, `hidraw` in `ttyACM*` (vdelana programska oprema), `ID_MM_DEVICE_IGNORE=1` (prezre `ModemManager`) ter onemogočenim selektivnim uspavanjem USB za ničelno zakasnitev (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: namesti `/usr/local/bin/steam-auto-clean-shaders` in `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, ki se sprožita ob `Upgrade` paketov `mesa`, `mesa-git`, `lib32-mesa` in `lib32-mesa-git`, da posodobitve Mese samodejno počistijo zastarele predpomnilnike senčilnikov.
- `--with-completions`: namesti dopolnjevanja ukazov za `bash`, `zsh` in `fish` za vseh osem ukazov v uporabniške imenike XDG za dopolnjevanje (ali v `/usr/share/...` v kombinaciji z `--system`).
- `--with-man`: namesti strani `man(1)` za vseh osem ukazov v `~/.local/share/man/man1/` (ali v `/usr/share/man/man1/` v kombinaciji z `--system`).
- `--system`: namesti izbirna dopolnjevanja in strani `man` v sistemske imenike `/usr/share/...` namesto uporabniških imenikov XDG.
- `--uninstall`: odstrani nameščene izvedljive datoteke, `rules.json`, namizno bližnjico, izbirna dopolnjevanja/strani `man`, omrežni pomočnik/pravilo sudoers, pravila udev za Steam Controller, kavelj pacman za Meso, sloj združljivosti in uporabniške enote systemd.

Za posodobitev obstoječe lokalne kopije:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Pred sinhronizacijo iger preverite pripravljenost gostitelja:

```bash
steam-auto-run --doctor
```

---

## Celoten cevovod zagona (End-to-End)

1. **Določanje AppID:** Preveri zaporedno `SteamAppId`, `STEAM_COMPAT_APP_ID`, nato `GAMEID` (pri čemer odstrani predpono `umu-` za Lutris/Heroic/UMU).
2. **Odkrivanje knjižnic in bližnjic:** `steam-auto-detect` preišče korenske mape Steama in sekundarne knjižnice v `libraryfolders.vdf`, prebere `appmanifest_<APPID>.acf` ali v načinu samo za branje prebere binarni `userdata/*/config/shortcuts.vdf`, nato pa izvede enoprehodno iskanje `find` do 10 ravni globoko (brez map `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Petstopenjska prednostna klasifikacija:**
   - **1. `competitive-anticheat`:** Znan tekmovalni AppID ali zaznano okolje anti-cheat (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE itd.). Onemogoči OptiScaler, MLFG, vkBasalt in asinhroni DXVK; vklopi nizko zakasnitev in omrežni QoS za sejo.
   - **2. `vr`:** Zaznane datoteke `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` ali zastavice bližnjice `vr-run`/`-vr`. Izvozi `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** Modularni FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Omogoči nadgradnjo FSR4 na ravni gonilnika (`PROTON_FSR4_UPGRADE=1` ali `PROTON_FSR4_RDNA3_UPGRADE=1` na AMD RDNA 3).
   - **4. `legacy-upscaler`:** Starejše knjižnice DLL za DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) ali FSR 2/3.0. Nastavi `AUTO_OPTISCALER=1` in smernice v `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Varen domorodni profil Wine Wayland + VRR z nizko zakasnitvijo.
4. **Omejitev sličic za VRR:** Izrecni `VRR_CAP=<fps>` ima vedno prednost (`VRR_CAP=0` onemogoči omejitev). Sicer se aktivna frekvenca osveževanja zaslona pridobi preko `kscreen-doctor` (aktivni način `*` v KDE Plasma 6 ali starejši `Hz`), `wlr-randr` ali `xrandr` in se privzeto uporabi 1:1 (`240 FPS` pri 240 Hz). Omogočite `VRR_MINUS_MARGIN=1` za izbirno `-6%` varnostno rezervo VRR (`hz * 94 / 100`, npr. `225 FPS` pri 240 Hz). V sejah Gamescope so omejitve DXVK/VKD3D izpuščene, razen če je `VRR_CAP` nastavljen izrecno.
5. **Zaščitna pravila medsebojnega izključevanja:**
   - **FSR 4 / OptiScaler + vkBasalt:** Vedno uveljavi `ENABLE_VKBASALT=0`, kadar je aktiven `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` ali `USE_OPTISCALER=1` (preprečuje dvojno ostrenje in prirezovanje HDR10).
   - **MLFG + nizka zakasnitev / omejitve VRR:** `MLFG=1` (`USE_MLFG=1`) izvozi `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, počisti `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` in `DXVK_FRAME_PACE` ter izvozi `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` na AMD RDNA 3. Ko je `USE_MLFG=0` in je omejitev VRR aktivna, se izvozi `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Matrika nizke zakasnitve in pametnih privzetih nastavitev (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, trislojni predpomnilnik):**
     - **Skupni deklarativni register in trislojni predpomnilnik:** Skupni PCI ID-ji grafičnih kartic, anti-cheat AppID-ji, nabori upravljanih in opuščenih spremenljivk Proton, imena prednastavitev `vkBasalt` ter zaščite po igrah so shranjeni v `share/rules.json` (z vgrajenimi rezervnimi vrednostmi). `steam-auto-detect` vzdržuje trislojni samoveljavni predpomnilnik (`hw.env`, `audio.env`, `app-<APPID>.env`); kadarkoli ga lahko obidete z `SAP_NO_CACHE=1`.
     - **Privzete nastavitve gonilnika AMD RADV (varne za VSE razrede vključno s `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` privzeto na RDNA 4 / Mesa 27 (`1` na RDNA 3 za naslove zunaj UE/Godot in brez posebnih zaščit; vklop z `TRANSFER_QUEUE=1` nastavi `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD, ko je `USE_MLFG=0` -> nativni `VK_AMD_anti_lag` v Mesa 26.3+/27.0 z `ENABLE_LAYER_MESA_ANTI_LAG=0`) in `USE_VK_VIDEO_DECODE=1` (AMD -> deduplicirani `RADV_EXPERIMENTAL=video_decode`). Eksperimentalne računske zastavice RDNA 4 (`hic,bfloat16,msrtss`) ostanejo izbirne prek `RADV_EXP_COMPUTE=1`.
     - **Privzeti način Ultra Bleeding-Edge (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Privzeto omogočen pri naslovih Proton brez anti-cheata (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, zunaj zaščitenih iger); izvozi `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` splošno / `200` tekmovalno), `PROTON_FSR4_UPGRADE=1` na RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` na RDNA 3 za Proton-CachyOS), izbirni `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, ki samodejno odstrani konfliktni `wmma_rdna3_workaround` skladno s `#364`), samodejna `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` na izhodih PipeWire za slušalke, `PROTON_NATIVE_AGS=1` na AMD, `PROTON_USE_WOW64=1` (`wow64`) in `WAYLANDDRV_RAWINPUT=1` (izvožen **samo** pri `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` in izklopljenem načinu Steam Controller). Strogo blokiran (`=0`) v `competitive-anticheat`, `AppID 594650` in domorodnih igrah Linux. Starejše grafične kartice z Vulkanom <1.3 brez anti-cheata samodejno izberejo `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) vključuje zaščito XWayland, ki upošteva različico Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Sloj Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Privzeto izklopljen (`LOW_LATENCY_LAYER=0`) na RDNA 4 (`Korthos-Software/low_latency_layer#39`) in kadarkoli je aktiven `PROTON_VKD3D_LOWLATENCY=1`; samodejno se aktivira na starejših konfiguracijah AMD brez anti-cheata z datotekami `sl.reflex.dll`, `sl.interposer.dll` ali `nvngx_dlss*.dll`, kadar je to varno. Strogo blokiran (`=0`) pri `MLFG=1`, v `competitive-anticheat` in domorodnih igrah Linux.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` na AMD RDNA 3/4 `legacy-upscaler`):** Samodejno vklopi `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) na AMD RDNA 3/4 naslovih Proton brez anti-cheata z DLL-ji DLSS/XeSS/FSR 2 brez domorodnega FSR 3.1+ in medsebojno izključi `USE_AFMF=1` (`DISABLE_AFMF=1`), da se OptiScaler in `VK_LAYER_AFMF` nikoli ne nalagata skupaj na swapchain. Strogo zaklenjen na izklopljeno pri `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` in domorodnem Linuxu; izklop z `OPTISCALER=0`, `USE_OPTISCALER=0` ali `CONSERVATIVE=1`.
     - **Zaščite za Unreal Engine 4/5 in stabilnost računskega obroča na RDNA 4 (`AUTO_ENGINE_UE=1`):** Zazna strukture UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), privzeto nastavi `USE_TRANSFER_QUEUE=0` in `USE_BLEEDING_EDGE=0` na AMD RADV (razen ob izrecni zahtevi), ohrani `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` in varne privzete vrednosti `VKD3D_CONFIG` ter doda namenske zaščite pred obešanjem računskega obroča na RDNA 4 za Forza Horizon 6 (`2483190`) in Deep Rock Galactic (`548430`).
     - **Generiranje sličic s prednostjo nizke zakasnitve (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` privzeto):** Tako `MLFG` kot uporabniški sloj `afmf-linux` (`VK_LAYER_AFMF`, prek `enable_environment: {"AFMF_ENABLE": "1"}`) ostaneta privzeto izklopljena, da ostanejo aktivni mehanizmi nizke zakasnitve DX11/DX12. Ob izrecnem vklopu za naslov brez anti-cheata in zunaj VR (`AFMF=1` / `USE_AFMF=1`) `steam-auto-run` izvozi `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` pod Gamescope, izklopi `PROTON_VKD3D_LOWLATENCY`, razpolovi `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` na `floor(VRR_CAP / 2)` (npr. `120 FPS` osnove pri 240 Hz VRR), ohrani domorodni RADV Anti-Lag, medsebojno izključi `MLFG=1` in strogo zaklene `DISABLE_AFMF=1` pri `competitive-anticheat`, `AppID 594650`, `vr` in `vr-run`.
     - **Izrecni izklop z `=0`, `CONSERVATIVE=1` in dedovanje profilov:** Vsaka okrajšava (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) ali ključ `.env` (`USE_*=0`) čisto preglasi pametne privzete nastavitve; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) hkrati izklopi vse eksperimentalne nastavitve; starejše datoteke `.env` brez novih ključev samodejno podedujejo trenutne privzete vrednosti.
     - **Usmerjanje domorodnega prekrivanja Wayland in seje PipeWire:**
       - **Sprotni uvoz `environment.d/*.conf`:** `steam-auto-run` in `steam-auto-detect` prebereta varne ključe seje (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) iz `$XDG_CONFIG_HOME/environment.d/*.conf` s strogim vrstnim redom prednosti (`Caller Env > Per-Game .env > environment.d > Smart Defaults`).
       - **Politika uradnega zaganjalnika Steam:** Ohrani domorodni `winewayland.drv` + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) + dinamični `PROTON_DISCORD_BRIDGE=1` (samodejno omogočen ob zaznavi IPC vtičnika ali procesa Discord/Vesktop/Equibop; preglasitev z `SAP_DISCORD_IPC=0|1`) v uradnem Steamu. Ohrani podedovani `MESA_SHADER_CACHE_MAX_SIZE` (privzeto `16G` le če ni nastavljen) in drži `LD_PRELOAD` čist (`KEEP_OVERLAY=1` ohrani Valveovo prekrivanje pod domorodnim Waylandom; `NO_OVERLAY=1` ga izklopi).
     - **Tihi zagoni brez pogovornih oken in izolacija SDL pod XWayland:** `NO_GUI=1` je privzeto vklopljen, tako da se igre brez shranjenega `.env` zaženejo takoj brez motečih oken `kdialog`/`zenity` (omogočite z `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` ali prek `steam-auto-ui`). Pri `USE_XWAYLAND=1` sta izrecno izvoženi obe spremenljivki `SDL_VIDEODRIVER=x11` in `SDL_VIDEO_DRIVER=x11`, da podedovani `SDL_VIDEO_DRIVER=wayland` ne uhaja v igre XWayland, kot je `AppID 594650`.
   - **Zaščita združljivosti Hunt: Showdown 1896 (`AppID 594650`):** Uveljavi `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` in `USE_NET_OPT=1` brez spora z `USE_STEAM_CONTROLLER`. Izrecni vklop `SHARPEN=1` izbere `sharp-taa.conf` (`dls:cas` z odstranjevanjem šuma, `depthCapture = off`, `enableOnLaunch = True`, brez game/tonemapa), pri čemer velja opozorilo Crytek/EAC glede združljivosti z ReShade in prekrivanji. Tako `steam-auto-run --doctor` kot `steam-auto-ui` preverjata `CompatToolMapping` v `config/config.vdf` za `594650` in opozorita, če ni nastavljen ali kaže na `proton-cachyos*` (priporočata `Proton 11.0-2` ali `Proton Hotfix`).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (privzeto): zazna strojno opremo Valve iz leta 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) prek `/sys/bus/usb/devices/*` in `/sys/class/hidraw/*` (vključno z BLE) ter izbere `wayland-hdr` v sejah Wayland (ali `xwayland` v X11).
     - `wayland-hdr`: ohrani domorodni `winewayland.drv` + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) brez vsiljenega `LD_PRELOAD` bremena prekrivanja, zavre `WAYLANDDRV_RAWINPUT`, izvozi `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (brez `sdlinput`), zažene nadzornik v ozadju, ki uporabi `steam steam://forceinputappid/<APPID>` (~3s + potrditveni signal ~8s) in spremlja `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounce >= 2s) za ponovno uporabo ob spanju/ponovni povezavi krmilnika, ter ob izhodu obnovi namizno postavitev (`steam://forceinputappid/413080` in nato `0`) v skupni pasti `EXIT`/`INT`/`TERM`.
     - `xwayland`: rezervni način, ki vsili `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (brez `sdlinput`) za pogone, ki potrebujejo Steam Input pod XWayland.
     - `off` (`0`): izklopi vse preglasitve usmerjanja za Steam Controller. Starejši `USE_STEAM_CONTROLLER=1` se preslika v `wayland-hdr` v Waylandu ali `xwayland` v X11.
   - **Sodobni DX12 + Safe DX12:** Na AMD izvozi `PROTON_NATIVE_AGS=1` in `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, kadar je `USE_SAFEDX12=0` (nastavi `VKD3D_CONFIG=dxr12` in izpusti `vkd3dbindlesstb` pri `SAFEDX12=1`).
6. **Preslikava žetonov združljivosti in čiščenje opuščenih spremenljivk:** Upravljane funkcije se brez prepisovanja obstoječih uporabniških vrednosti pripnejo v obe spremenljivki `PROTON_ADD_CONFIG` in `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Opuščene spremenljivke Proton/Wine, navedene v `share/rules.json` (`retired_proton_vars`), se ob zagonu samodejno odstranijo in počistijo med izvajanjem `steam-auto-sync --sanitize`.
7. **Samodejni HDR v KDE Plasma 6 (`AUTO_HDR_SWITCH=1` privzeto na Waylandu):** Samodejno omogočen za zagone zunaj XWayland in Gamescope, kadar je na voljo `kscreen-doctor` in je aktiven `DXVK_HDR=1` (ali `USE_HDR=1`). Preveri primarni omogočeni izhod prek `kscreen-doctor -o`: če je HDR že vklopljen, ne naredi ničesar brez utripanja; če je izklopljen, ga vklopi pred zagonom in ob izhodu v skupni pasti `EXIT`/`INT`/`TERM` obnovi SDR. Izklop z `AUTO_HDR_SWITCH=0` ali `DXVK_NO_HDR=1`.
8. **Tiho merjenje časov sličic (`BENCH=1`):** Zažene MangoHud v skritem načinu CSV (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), ob izhodu obdela čase sličic, doda `Avg FPS`, `1% Low FPS` in `P99 (ms)` v `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` ter odstrani začasne datoteke CSV.
9. **Tiho stopnjevano tristopenjsko samodejno obnavljanje po sesutju:** Samodejno zazna hitra in zakasnjena sesutja (neničelna izhodna koda v `< 60s`, nastavljivo z `SAP_CRASH_THRESHOLD_SEC`, da ne zamudi zakasnitev procesa UE4 `CrashReportClient.exe`) TER jedrne dogodke `amdgpu` GPU-hang / ring-timeout (`journalctl`), izpise sesutij Wine/Proton (`coredumpctl`) ali podpise `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (tudi ko ovoj `reaper`/`proton` vrne `exit_code=0`). Deterministično stopnjuje glede na AppID (vidno v `--inspect` in `steam-auto-sync --report`):
   - **Napaka 1 -> Stopnja 1 (`SAFE_LAYERS`):** ko je bila ob sesutju aktivna vsaj ena eksperimentalna funkcija 1. stopnje (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`), zapiše `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, počisti predpomnilnike senčilnikov igre (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) in zabeleži `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` v `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Če je bilo vseh šest zastavic že `0`, preskoči nepotrebno 1. stopnjo in preide naravnost na 2. stopnjo ob čiščenju predpomnilnikov.
   - **Napaka 2 -> Stopnja 2 (`CONSERVATIVE_XWAYLAND`):** stopnjuje na `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Napaka 3+ -> Stopnja 3 (`SAFE_BASELINE`):** zapiše `USE_SAFE_BASELINE=1` in odstrani izbirne preglasitve Proton/DXVK/VKD3D do minimalnih čistih privzetih nastavitev Proton (`RECOVERY_STAGE=3`).
   - Števec zaporednih sesutij se samodejno ponastavi po čisti seji (`>= 120s`, `exit_code=0`, brez signalov sesutja), pri čemer **ohrani** delujoče obnovitvene nastavitve `.env`, s katerimi se je igra uspešno zagnala. Datoteke stanja obnovitve samodejno potečejo in se arhivirajo v `recovery-archive/` po nadgradnji Protona ali Mese ali po več kot 30 dneh (starejše datoteke brez časovnega žiga se ohranijo). Uporabite `steam-auto-run --reset <APPID>` (ali **Reset Profile** v `steam-auto-ui`), da počistite profil `.env` in stanje obnovitve. Obnovitev namizne postavitve Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) se brezpogojno izvede v pasti `EXIT` ob vsakem sesutju.
10. **Življenjski cikel razporejevalnika in omrežja:** Teče skozi verigo `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (le kadar `ananicy-cpp.service` ni aktiven) -> neposredni zagon, z izbirnim `PRIME=1` (`prime-run`). Če je `USE_NET_OPT=1`, `steam-net-boost` izvede referenčno šteti `on`/`off` s `flock`, pri čemer ohrani statične korenske CAKE in HTB + listne CAKE hierarhije.

---

## Enotni nadzorni center (`steam-auto-ui`)

Zaženite `steam-auto-ui` iz menija aplikacij, z ukazom `steam-auto-run --ui` ali neposredno:

```bash
steam-auto-ui                 # Samodejno zazna Qt6 GUI (PyQt6/PySide6) ali curses TUI
steam-auto-ui --gui           # Vsili domorodno okno Qt6 GUI
steam-auto-ui --tui           # Vsili stdlib curses TUI (deluje prek SSH)
steam-auto-ui --lang sl       # Zažene z izrecnim jezikom vmesnika (podprtih 27 jezikov)
steam-auto-ui --check         # Izvede samopreverjanje brez zaslona (izpiše JSON diagnostiko)
```

`steam-auto-ui` samodejno zazna sistemsko območno nastavitev iz `LC_ALL` / `LC_MESSAGES` / `LANG` in nudi spustni meni za izbiro jezika v živo v Qt6 GUI (ter bližnjico `L` v `curses` TUI) za preklapljanje med vsemi 27 jeziki (vključno s `sl`) med delovanjem brez ponovnega zagona.

### Pet sinhroniziranih pogledov

1. **Igre in profili (Games & Profiles):** Filtrirna tabela naslovov Steam in vnosov zunaj Steama samo za branje iz `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), značka Upscaler SDK (`AUTO_UPSCALER_INFO`), vnaprej izpolnjene pametne privzete nastavitve in sprotni nadzor medsebojnega izključevanja za vseh 18 kontrol profila (vključno z `AFMF Frame Generation (afmf-linux)` s samodejnim zaklepom/namigom za `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` in štirinačinskim izbirnikom `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 hitrih prednastavitev (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), sprotna plošča **Resolved Effective Env** z zakasnitvijo (izvaja `steam-auto-run --dry-run` z nastavitvami v pomnilniku in aktivnimi opombami `Guard:` brez pisanja na disk), `Dry-Run Preview`, gumb za skok v `Benchmarks` in `Reset Profile` (takoj ponovno naloži pametne privzete nastavitve in izpis Dry-Run).
2. **Sistem in telemetrija (System & Telemetry):** Neblokirajoči sprotni izpis `steam-auto-run --doctor`, stanje `scxctl get` / `sched_ext`, nameščene različice sklada (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), poraba predpomnilnika senčilnikov (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), opozorila o nižanju različic paketov git/AUR iz `/var/log/pacman.log`, VRAM/zasedenost/temperatura GPU, prepustnost in `av_delay` iz `tc -s qdisc` za LAN (`10:`) proti WAN (`20:`/root) ter `vr-mode status`.
3. **Sinhronizacija knjižnice (Library Sync):** Sprotni zaščitni pas ob delujočem Steamu ter enoklikovni ukazi `--report`, `--sanitize --dry-run`, `--sanitize` (zavrnjen, dokler Steam teče) in `--migrate-cachy-run`.
4. **Dnevniki in obnovitev (Logs & Recovery):** Brskanje po `last-launch.log` in `last-<APPID>.log`, pregled opozoril `crash_hint` in vklop Varnega načina z enim klikom (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Primerjalni testi (Benchmarks):** Filtrirna primerjalna tabela meritev `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR orkestracija (`vr-run`)

V Steamu nastavite **Properties > General > Launch Options** za VR naslove na:

```text
vr-run %command%
```

- Odstrani podedovane nastavitve za ploske zaslone (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) in izrecno izvozi `DISABLE_AFMF=1`.
- Samodejno izbere namensko grafično kartico z največ VRAM prek `MESA_VK_DEVICE_SELECT` in nastavi `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` na AMD GPU.
- Dinamično poišče poti WiVRn in xrizer za OpenXR/OpenVR (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) ter nastavi `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` in `LD_LIBRARY_PATH`, ne da bi prepisal izrecne uporabniške nastavitve.
- Referenčno šteje `vr-mode on` / `vr-mode off` v `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (s `flock`), kadar je `vr-mode` nameščen (`VR_AUTO_MODE=0` to onemogoči).
- Deluje prek iste verige razporejevalnika, ki upošteva `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> neposredni `exec`).
- Razrešene spremenljivke si lahko kadarkoli ogledate z `vr-run --dry-run`.

`steam-auto-run` samodejno preskoči SteamVR (`250820`) in zagone z `-vr`/`--vr`, medtem ko `steam-auto-sync` za VR naslove samodejno dodeli in ohrani `vr-run %command%`.

---

## Sinhronizacija knjižnice Steam (`steam-auto-sync`)

Pred pisanjem v `localconfig.vdf` popolnoma zaprite Steam:

```bash
steam-auto-sync --report              # Pregled knjižnice in shortcuts.vdf samo za branje
steam-auto-sync --print-library-paths # Prikaže vse odkrite knjižnice Steam
steam-auto-sync --dry-run             # Predogled sprememb
steam-auto-sync                       # Vstavi steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Predogled čiščenja starih zastavic
steam-auto-sync --sanitize            # Počisti neurejene/osirotele zastavice in opuščene spremenljivke Proton (vzdevek: --clean)
steam-auto-sync --migrate-cachy-run   # Preseli stare profile cachy-run
steam-auto-sync --remove              # Odstrani ovoj steam-auto-run
```

- Varnostne kopije s časovnim žigom `localconfig.vdf.bak.*` se samodejno obrezujejo z `--keep-backups N` (privzeto `10`; `0` ohrani vse).
- Določene AppID lahko izključite tako, da jih zapišete (po enega na vrstico, dovoljeni so komentarji `#`) v `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Nadzornik systemd za samodejno sinhronizacijo (`./install.sh --with-auto-sync` ali `steam-auto-sync --install-systemd`) ob spremembi Steamovih manifestov zažene `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`.

---

## Referenca za CLI in profile

### Ukazi

| Namen | Ukaz |
| --- | --- |
| Pregled pripravljenosti sistema | `steam-auto-run --doctor` (vzdevek `--check-system`) |
| Čiščenje zastarelih stanj/predpomnilnikov | `steam-auto-run --doctor --clean-stale` |
| Izvoz diagnostičnega paketa | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Ponovna uporaba profila Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Zagon Nadzornega centra (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` ali `steam-auto-run --ui` |
| Pregled igre (berljivo za ljudi) | `steam-auto-run --inspect APPID` |
| Pregled igre (JSON) | `steam-auto-detect --inspect --json APPID` |
| Interaktivna ponastavitev profila | `steam-auto-run --configure APPID` |
| Predogled razrešenega okolja (besedilo/JSON) | `steam-auto-run --dry-run [--json] [APPID]` |
| Ponastavitev shranjenega profila | `steam-auto-run --reset APPID` |
| Seznam shranjenih profilov | `steam-auto-run --list-profiles` |
| Prikaz zadnjega dnevnika zagona | `steam-auto-run --last-log [APPID]` |
| Predogled zagonskega okolja VR | `vr-run --dry-run` |
| Čiščenje predpomnilnikov senčilnikov Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Posodobitev Proton-CachyOS SLR (`gcc`/`llvm`) | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Pregled omrežnega pomočnika (samo za branje) | `steam-net-boost status [IFACE]` |

### Ključi shranjenih `.env` profilov in okoljske spremenljivke

Datoteke profilov se nahajajo v `~/.config/steam-auto-profiler/profiles/<APPID>.env` in sprejemajo le dovoljeni seznam zapisov v obliki `KEY=VALUE` (ukazne zamenjave lupine in neznani ključi se varno prezrejo):

| Ključ `.env` | Okoljska preglasitev | Učinek |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Vsili XWayland namesto domorodnega Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | Onemogoči nadgradnjo FSR 4 na ravni gonilnika (privzeto `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Generiranje sličic po izbiri (privzeto `0` za najnižjo zakasnitev); samodejno onemogoči `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF in omejitve VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | `VK_LAYER_AFMF` po izbiri (privzeto `0` za najnižjo zakasnitev); onemogoči `PROTON_VKD3D_LOWLATENCY`, uporabi polovično omejitev VRR; medsebojno izključi `MLFG=1`; zaklenjeno na izklopljeno za anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Most OptiScaler (samodejno `1` na AMD RDNA 3/4 `legacy-upscaler` naslovih; blokiran za `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Omogoči ostrenje vkBasalt (onemogočeno, ko je aktiven FSR 4 ali OptiScaler; pri `594650` le z izrecnim vklopom in opozorilom Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Izpusti eksperimentalne zastavice `VKD3D_CONFIG` in žeton `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Aktivira omrežni QoS seje prek `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Daje prednost domorodni emulaciji SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Ohrani `LD_PRELOAD` za Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Doda `--in-process-gpu` za zaganjalnike CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Onemogoči NTSync za starejše naslove |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Onemogoči okraske upravitelja oken |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Po meri nastavljena omejitev sličic DXVK/VKD3D (`0` onemogoči omejitev) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Uporabi `-6%` rezervo glede na osveževanje zaslona (npr. `225 FPS` pri 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Dovoli prestrezanje bližnjic v Wine Wayland (privzeto `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` izklopi) | Samodejno vklopi HDR v KDE Plasma 6 ob zagonu in obnovi SDR ob izhodu (privzeto `1` na Waylandu ob `kscreen-doctor` in `DXVK_HDR=1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Čakalna vrsta SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (privzeto `0` na RDNA 4 / Mesa 27, `1` na RDNA 3 zunaj UE/Godot/zaščitenih iger) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 3D prostorski zvok samo za slušalke (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, žeton `spatialsound`) prek PipeWire metapodatkov `device.form-factor` / `device.icon-name` in sledenja nadrejenim vozliščem; `0` na zvočnikih in igrah z vgrajenim binauralnim zvokom (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | Izbirni OpenAL Soft HRTF prek predpomnjenega `ALSOFT_CONF` (privzeto `0`; ohrani `ALSOFT_DRIVERS=pipewire`, ne prepiše uporabniškega `ALSOFT_CONF` ali `~/.alsoftrc`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Odmik nizke zakasnitve DX12 v µs (privzeto `150` splošno, `200` za `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Izbirni odmik v µs, združen v `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) brez prepisovanja obstoječih vnosov |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Izbirna nastavitev, združena v `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Izrecna izbira modela FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); odstrani konfliktni `wmma_rdna3_workaround` na RDNA 3 (`#364`) |
| — | `steam-auto-proton-update --toolchain gcc\|llvm` | Izbira privzetega kanala GCC ali eksperimentalnega kanala LLVM za Proton-CachyOS SLR (`--set-toolchain` shrani v `proton-updater.conf`, `--audit-contract` preveri spremenljivke glede na `share/rules.json`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Domorodni RADV `VK_AMD_anti_lag` v Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; privzeto `1` na AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` v Proton-CachyOS (privzeto `0` na RDNA 4 / `#39` in pri aktivnem `PROTON_VKD3D_LOWLATENCY=1`; blokirano pri anti-cheatu / MLFG) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Dekodiranje videa Vulkan v Mesa 27.0 prek `RADV_EXPERIMENTAL=video_decode` (privzeto `1` na AMD; `0` izklopi) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Sklad Ultra Bleeding-Edge (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; privzeto `1` za Proton igre brez anti-cheata; blokirano pri anti-cheatu / zaščitenih igrah / domorodnem Linuxu) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Izrecni vklop eksperimentalnih zastavic RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` (privzeto `0` zaradi varnosti pred obešanjem GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Izbira prednastavitve `vkBasalt` (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`; `dls:cas`, `depthCapture = off`, `enableOnLaunch = True`, tipka `VKBASALT_TOGGLE_KEY=Pause`) |
| — | `SAP_NO_CACHE=1` | Obide trislojni samoveljavni predpomnilnik (`hw.env`, `audio.env`, `app-<APPID>.env`) v `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Glavni izklop, ki deaktivira vse eksperimentalne privzete nastavitve (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Usmerjanje za Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` ohrani domorodni Wayland+HDR + `forceinputappid` in nadzor ponovne povezave; `xwayland` rezervni način; `off` izklopi (starejša `1`/`0` sta podprta) |
| — | `BENCH=1`, `BENCH_DURATION=60` | Izvede tihi CSV benchmark z MangoHud in shrani JSON povzetek |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Tihi zagon je privzet (`NO_GUI=1`); nastavite `FORCE_GUI=1` ali `NO_GUI=0` za kontrolni seznam `kdialog`/`zenity` pred zagonom |
| — | `FSR_HUD=1` | Izvozi spremenljivke kazalnika HUD za FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Doda `-vulkan` / ovije s `prime-run` |
| — | `GAMEID=umu-<appid>` | Razreši AppID za UMU / Lutris / Heroic |

### 3D prostorski zvok samo za slušalke in virtualni izhodi PipeWire

- **Politika:** `steam-auto-profiler` omogoči Proton-CachyOS Steam Audio (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, žeton `spatialsound`) **samo** na izhodih za slušalke/naglavne slušalke. Na zvočnikih ostane `0`.
- **Označevanje virtualnih izhodov PEQ / filter-chain:** `winepipewire.drv` bere `PW_KEY_DEVICE_FORM_FACTOR` (`device.form-factor`) neposredno iz vozlišča PipeWire. Dodajte standardne metapodatke v `capture.props` vašega virtualnega izhoda za slušalke (in zaženite `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Če manjkajo, `steam-auto-detect` sledi ciljnim vozliščem verige filter-chain (`target.object`, `node.link-group`, povezave `pw-dump`, `pw-link -l`), `steam-auto-run --doctor` pa izpiše namig `[INFO]` za označevanje.
- **Brez dvojnega nalaganja HRTF:** Ne nalagajte zunanjih prostorskih filtrov PipeWire SOFA čez Steam Audio / Windows Sonic in pustite `USE_SPATIAL_SOUND=0` za naslove z vgrajenim binauralnim zvokom (npr. `594650` CrySpatial). Parametrični izenačevalnik (PEQ) **ni** v sporu s HRTF in ostane aktiven.

---

## Lutris, Heroic, Faugus in UMU

- **Lutris:** Omogočite napredne možnosti, izberite `proton-cachyos-slr` (ali svojo različico Proton), onemogočite Lutris runtime, dajte prednost sistemskim knjižnicam in nastavite predpono ukaza na `steam-auto-run`.
- **Heroic / Faugus:** Izberite `proton-cachyos-slr` in dodajte `steam-auto-run` kot ovoj / predpono ukaza.
- **UMU / Protonfixes:** Po potrebi izvozite `PROTON_VERB=waitforexitandrun` in `GAMEID=umu-<appid>`.

---

## Odpravljanje težav

- **Hitro sesutje v Waylandu ali DX12:** Odprite **Logs & Recovery** v `steam-auto-ui` (ali zaženite `steam-auto-run --last-log APPID`) in uveljavite Varni način (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), ali pa zaženite `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Igre s sistemom anti-cheat se ne zaženejo:** Uporabite `proton-cachyos-slr` (Steam Linux Runtime) in zaženite `steam-auto-run --doctor`, da preverite EAC v2, `/dev/ntsync` in `vm.max_map_count`.
- **Steam povrne stare možnosti zagona:** Pred zagonom `steam-auto-sync` ali `steam-auto-sync --sanitize` popolnoma zaprite Steam.
- **Vedenje Steam Overlaya v Waylandu:** Privzeto `steam-auto-run` ohranja `LD_PRELOAD` čist v domorodnem Waylandu; nastavite `KEEP_OVERLAY=1` za posamezno igro, če želite ohraniti Valveovo prekrivanje (`XWAYLAND=1` le kot ročno rezervo po potrebi). Uredni zaključki s `SIGTERM` (`exit_code=143`) iz večstopenjskih zaganjalnikov (kot je Battle.net za Overwatch 2) ne sprožijo lažnega zaklepanja v 1./2. stopnji.
- **Napačna ali manjkajoča omejitev VRR:** Izrecno nastavite `VRR_CAP=<fps>`, `VRR_CAP=0` za izklop ali `VRR_MINUS_MARGIN=1` za `-6%` rezervo. V Gamescope le izrecni `VRR_CAP` izvozi omejitve DXVK/VKD3D.
- **Preverjanje omrežnega QoS:** Zaženite `steam-net-boost status` (brez skrbniških pravic, samo za branje). Za samodejni omrežni QoS seje namestite root pomočnik z `./install.sh --with-net-boost`.
- **Diagnostika in vzdrževanje:** Uporabite `steam-auto-run --dry-run --json APPID`, `steam-auto-run --export-diag APPID --output diag.tar.gz` ali `steam-auto-run --doctor --clean-stale` za hiter pregled in čiščenje zastarelih stanj.

---

Oglejte si tudi [English User Guide](../../USER_GUIDE.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), [FAQ.md](../../FAQ.md) in [i18n Index](../README.md) z vsemi 27 lokaliziranimi priročniki.
