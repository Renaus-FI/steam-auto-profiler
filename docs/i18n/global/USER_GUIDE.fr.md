# Guide de l'utilisateur Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Ce guide couvre l'installation complète, l'orchestration silencieuse sans intervention des lancements écran plat et VR dans le lanceur officiel Steam, l'intégration native Wayland et PipeWire, le centre de contrôle `steam-auto-ui`, la synchronisation de bibliothèque (`localconfig.vdf`), le benchmarking, le routage Wayland+HDR du Steam Controller 2026, les réglages par défaut Low-Latency-First (génération d'images optionnelle via `MLFG=1` / `AFMF=1`), le registre déclaratif `share/rules.json`, le cache auto-invalidant à 3 couches (`SAP_NO_CACHE=1`), l'audio spatial 3D réservé aux casques, les protections de stabilité RDNA 4, les préréglages `vkBasalt` `dls:cas` débruités, le canal d'outils `-llvm` de Proton-CachyOS, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, le HDR automatique KDE Plasma 6, l'auto-réparation en 3 étapes lors des crashs rapides avec expiration automatique, le nettoyage automatique du cache de shaders Mesa, le mode d'exclusion `CONSERVATIVE=1` et le dépannage pour **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler est un lanceur et centre de contrôle léger en Bash/Python pour Linux qui inspecte un AppID Steam (ou un raccourci non-Steam), applique un profil adapté au contexte avec des garde-fous stricts pour les pilotes, les upscalers et l'anti-triche, puis lance la commande du jeu existante. Il n'embarque ni n'injecte jamais de runtime Proton tiers.

---

## Prérequis

- Session de bureau Linux (KDE Plasma 6 / Wayland, GNOME, wlroots ou X11), Bash 5+, Python 3.10+, Steam et utilitaires système standard.
- Interface graphique native optionnelle pour le centre de contrôle : `PyQt6` ou `PySide6` (bascule automatiquement sur la TUI `curses` de la bibliothèque standard, sans dépendance).
- Boîtes de dialogue optionnelles de liste de contrôle avant lancement : `kdialog` ou `zenity`.
- Benchmarking silencieux optionnel des temps d'image (frametime) : `mangohud`.
- Assistant réseau de session optionnel : `tc`, `ip` et `ethtool` (`sudo` requis uniquement lors de l'installation avec `--with-net-boost`).

---

## Installation et mises à jour

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` copie les huit exécutables (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` et `steam-auto-proton-update`) dans `~/.local/bin`, installe le registre déclaratif partagé `share/rules.json` dans `~/.local/share/steam-auto-profiler/rules.json`, installe le lanceur de bureau (`~/.local/share/applications/steam-auto-profiler.desktop`), crée `~/.config/steam-auto-profiler/profiles` et ajoute les six préréglages `vkBasalt` `dls:cas` débruités (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, avec `depthCapture = off`, `enableOnLaunch = True` et la touche par défaut `VKBASALT_TOGGLE_KEY=Pause`). Vérifiez que `~/.local/bin` figure dans `PATH`.

Les options de l'installeur peuvent être combinées :

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost` : installe `/usr/local/bin/steam-net-boost` (ainsi que des copies système des autres scripts), `/usr/local/share/steam-auto-profiler/rules.json` et une règle `sudoers` strictement limitée sans mot de passe pour `steam-net-boost`.
- `--compat-cachy-run` : supprime tout ancien `/usr/local/bin/cachy-run.bak` et installe un shim de redirection `/usr/local/bin/cachy-run` vers `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`) : installe et active le moniteur systemd utilisateur `steam-auto-profiler-sync.path` et son service `oneshot` associé sur toutes les bibliothèques Steam détectées.
- `--with-proton-updater` : installe et active le minuteur quotidien systemd utilisateur `steam-auto-proton-update.timer` pour les versions Proton-CachyOS SLR (`gcc` ou `--toolchain llvm`).
- `--with-steam-controller` : installe `/etc/udev/rules.d/61-steam-controller-2026.rules` pour le Steam Controller 2026 (`Triton`/`Proteus`) et le Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) avec des permissions cohérentes `ACTION!="remove"` `uaccess`/`uucp` pour `usb`, `hidraw` et `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` (ignoré par `ModemManager`) et la suspension sélective USB désactivée pour une latence nulle (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook` : installe `/usr/local/bin/steam-auto-clean-shaders` et `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, déclenché lors de chaque `Upgrade` de `mesa`, `mesa-git`, `lib32-mesa` et `lib32-mesa-git` afin de purger automatiquement les caches de shaders obsolètes.
- `--with-completions` : installe les complétions `bash`, `zsh` et `fish` pour les huit commandes dans les répertoires XDG utilisateur (ou `/usr/share/...` avec `--system`).
- `--with-man` : installe les pages `man(1)` pour les huit commandes dans `~/.local/share/man/man1/` (ou `/usr/share/man/man1/` avec `--system`).
- `--system` : installe les complétions et pages de manuel optionnelles dans `/usr/share/...` au lieu des répertoires XDG utilisateur.
- `--uninstall` : supprime les binaires installés, `rules.json`, l'entrée de bureau, les complétions/pages man optionnelles, l'assistant réseau/règle sudoers, les règles udev Steam Controller, le hook pacman Mesa, le shim de compatibilité et les unités systemd utilisateur.

Pour mettre à jour un dépôt existant :

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Vérifiez l'état de l'hôte avant de synchroniser vos jeux :

```bash
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale   # Purge les caches et états de récupération obsolètes
```

---

## Pipeline de lancement de bout en bout

1. **Résolution de l'AppID :** Vérifie `SteamAppId`, `STEAM_COMPAT_APP_ID`, puis `GAMEID` (en retirant tout préfixe `umu-` pour Lutris/Heroic/UMU).
2. **Découverte des bibliothèques et raccourcis :** `steam-auto-detect` explore les racines Steam et les bibliothèques secondaires déclarées dans `libraryfolders.vdf`, lit `appmanifest_<APPID>.acf` ou se rabat en lecture seule sur le fichier binaire `userdata/*/config/shortcuts.vdf`, puis effectue un `find` en une seule passe jusqu'à 10 niveaux de profondeur (en élaguant `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Priorité de classification en cinq niveaux :**
   - **1. `competitive-anticheat` :** AppID compétitif connu ou runtime anti-triche détecté (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE, etc.). Désactive OptiScaler, MLFG, vkBasalt et DXVK asynchrone ; active la faible latence et la QoS réseau de session.
   - **2. `vr` :** Détection de `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` ou des indicateurs `vr-run`/`-vr` dans le raccourci. Exporte `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr` :** FidelityFX SDK 3.1+ modulaire (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Active la mise à niveau FSR4 côté pilote (`PROTON_FSR4_UPGRADE=1` ou `PROTON_FSR4_RDNA3_UPGRADE=1` sur AMD RDNA 3).
   - **4. `legacy-upscaler` :** Bibliothèques DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) ou DLL FSR 2/3.0 héritées. Définit `AUTO_OPTISCALER=1` et renseigne les recommandations `AUTO_UPSCALER_INFO`.
   - **5. `standard` :** Profil sûr Wine Wayland natif + VRR faible latence.
4. **Limitation de fréquence de rafraîchissement VRR :** Un `VRR_CAP=<fps>` explicite l'emporte toujours (`VRR_CAP=0` désactive le plafond). Sinon, la fréquence active de l'écran est détectée via `kscreen-doctor` (mode actif `*` de KDE Plasma 6 ou `Hz` classique), `wlr-randr` ou `xrandr` et appliquée en 1:1 par défaut (`240 FPS` sur 240 Hz). Activez `VRR_MINUS_MARGIN=1` pour appliquer la marge de sécurité VRR optionnelle de `-6%` (`hz * 94 / 100`, p. ex. `225 FPS` sur 240 Hz). Dans les sessions Gamescope, les limites DXVK/VKD3D sont omises sauf si `VRR_CAP` est défini explicitement.
5. **Garde-fous d'exclusion mutuelle :**
   - **FSR 4 / OptiScaler + vkBasalt :** `ENABLE_VKBASALT=0` est imposé dès que `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` ou `USE_OPTISCALER=1` est actif (évite le double renforcement de netteté et l'écrêtage HDR10). Les six préréglages `dls:cas` débruités (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) configurent `depthCapture = off`, `enableOnLaunch = True` et `VKBASALT_TOGGLE_KEY=Pause`. Sur `AppID 594650`, `SHARPEN=1` est disponible en option avec un avertissement Crytek/EAC : vérifiez la politique anti-triche avant d'activer un filtre tiers.
   - **MLFG + Faible latence / Limites VRR :** `MLFG=1` (`USE_MLFG=1`) exporte `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, supprime `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` et `DXVK_FRAME_PACE`, et exporte `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` sur AMD RDNA 3. Lorsque `USE_MLFG=0` et qu'une limite VRR est active, `DXVK_FRAME_PACE=low-latency-vrr` est exporté.
   - **Matrice Low-Latency-First et Smart Defaults (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, cache à 3 couches) :**
     - **Registre déclaratif partagé et cache à 3 couches :** Les PCI ID GPU communs, les AppID anti-triche, les listes de variables Proton obsolètes ou gérées (`retired_proton_vars`), les noms de préréglages vkBasalt et les protections par AppID résident dans `share/rules.json` (avec solutions de repli intégrées fail-open). `steam-auto-detect` gère un cache auto-invalidant à 3 couches (`hw.env`, `audio.env`, `app-<APPID>.env`) contournable à tout moment via `SAP_NO_CACHE=1`.
     - **Options pilote AMD RADV par défaut (sûres sur TOUTES les classes y compris `competitive-anticheat`) :** `USE_TRANSFER_QUEUE=0` par défaut sur RDNA 4 / Mesa 27 (`1` sur RDNA 3 hors UE/Godot/titres protégés ; activation via `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD quand `USE_MLFG=0` -> `VK_AMD_anti_lag` natif Mesa 26.3+/27.0 avec `ENABLE_LAYER_MESA_ANTI_LAG=0`) et `USE_VK_VIDEO_DECODE=1` (AMD -> `RADV_EXPERIMENTAL=video_decode` dédupliqué). Les options expérimentales de calcul RDNA 4 (`hic,bfloat16,msrtss`) restent en opt-in derrière `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge par défaut (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`) :** Actif par défaut sur les titres Proton sans anti-triche (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, hors titres protégés). Exporte `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` général / `200` compétitif ; fusion non destructive dans `DXVK_CONFIG` pour `DXVK_LOW_LATENCY_OFFSET` et `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` sur RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` sur RDNA 3 sous Proton-CachyOS), sélection optionnelle `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, supprimant automatiquement `wmma_rdna3_workaround` en conflit selon `#364`), `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` automatiques sur les sorties PipeWire de type casque, `PROTON_NATIVE_AGS=1` sur AMD, `PROTON_USE_WOW64=1` (`wow64`) et `WAYLANDDRV_RAWINPUT=1` (**uniquement** si `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` et le mode Steam Controller est `off`). Bloqué (`=0`) sur `competitive-anticheat`, `AppID 594650` et les jeux Linux natifs. Les anciens GPU Vulkan <1.3 sans anti-triche sélectionnent automatiquement `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) inclut une protection XWayland tenant compte de la version pour Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Couche Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`) :** Désactivée par défaut (`LOW_LATENCY_LAYER=0`) sur RDNA 4 (upstream `Korthos-Software/low_latency_layer#39`) et chaque fois que `PROTON_VKD3D_LOWLATENCY=1` est actif ; s'active automatiquement uniquement sur d'anciens titres AMD sans anti-triche incluant `sl.reflex.dll`, `sl.interposer.dll` ou `nvngx_dlss*.dll` lorsqu'elle est sûre. Bloquée (`=0`) sous `MLFG=1`, `competitive-anticheat` et Linux natif.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` sur AMD RDNA 3/4 `legacy-upscaler`) :** Active automatiquement `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) sur les titres Proton AMD RDNA 3/4 sans anti-triche embarquant des DLL DLSS/XeSS/FSR 2 sans FSR 3.1+ natif, et exclut mutuellement `USE_AFMF=1` (`DISABLE_AFMF=1`). Désactivé de force sur `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` et Linux natif ; désactivable avec `OPTISCALER=0`, `USE_OPTISCALER=0` ou `CONSERVATIVE=1`.
     - **Protections Unreal Engine 4/5 et anneau de calcul RDNA 4 (`AUTO_ENGINE_UE=1`) :** Détecte les arborescences UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), passe `USE_TRANSFER_QUEUE=0` et `USE_BLEEDING_EDGE=0` par défaut sur AMD RADV (en conservant `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` et des valeurs sûres de `VKD3D_CONFIG`), et applique des protections spécifiques contre les blocages GPU RDNA 4 sur Forza Horizon 6 (`2483190`) et Deep Rock Galactic (`548430`).
     - **Génération d'images Low-Latency-First (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` par défaut) :** `MLFG` comme la couche espace utilisateur `afmf-linux` (`VK_LAYER_AFMF`, déclenchée par `enable_environment: {"AFMF_ENABLE": "1"}`) restent désactivés par défaut afin de maintenir `PROTON_DXVK_LOWLATENCY=1` et `PROTON_VKD3D_LOWLATENCY=1` actifs. Sur activation explicite (`AFMF=1` / `USE_AFMF=1`) hors anti-triche et hors VR, `steam-auto-run` exporte `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` sous Gamescope, désactive `PROTON_VKD3D_LOWLATENCY`, divise par deux `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` à `floor(VRR_CAP / 2)` (p. ex. `120 FPS` de base sur 240 Hz VRR), conserve l'Anti-Lag RADV natif actif, exclut `MLFG=1` et verrouille `DISABLE_AFMF=1` sur `competitive-anticheat`, `AppID 594650`, `vr` et `vr-run`.
     - **Opt-out explicite `=0`, `CONSERVATIVE=1` et héritage de profil :** Tout raccourci (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) ou clé `.env` (`USE_*=0`) remplace proprement les réglages intelligents ; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) désactive toutes les fonctions expérimentales d'un seul coup ; les anciens fichiers `.env` héritent automatiquement des nouvelles valeurs par défaut.
     - **Overlay natif Wayland et routage de session PipeWire :**
       - **Chargement dynamique de `environment.d/*.conf` :** `steam-auto-run` et `steam-auto-detect` chargent les clés sûres (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) depuis `$XDG_CONFIG_HOME/environment.d/*.conf` selon une priorité stricte (`Env appelant > .env du jeu > environment.d > Smart Defaults`).
       - **Politique du lanceur officiel Steam :** Conserve `winewayland.drv` natif + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) ainsi que `PROTON_DISCORD_BRIDGE=1` dynamique (activé dès qu'un socket IPC ou processus Discord/Vesktop/Equibop est détecté ; modifiable via `SAP_DISCORD_IPC=0|1`). Préserve `MESA_SHADER_CACHE_MAX_SIZE` hérité (`16G` uniquement si non défini), purge les variables obsolètes listées dans `share/rules.json` (`retired_proton_vars`) et garde `LD_PRELOAD` propre par défaut (`KEEP_OVERLAY=1` conserve l'overlay Valve sur Wayland natif ; `NO_OVERLAY=1` le désactive).
     - **Lancements silencieux sans intervention et isolation SDL XWayland :** `NO_GUI=1` est la valeur par défaut pour lancer immédiatement les jeux sans `.env` enregistré, sans boîtes de dialogue `kdialog`/`zenity` (opt-in via `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` ou `steam-auto-ui`). Sous `USE_XWAYLAND=1`, `SDL_VIDEODRIVER=x11` et `SDL_VIDEO_DRIVER=x11` sont tous deux exportés explicitement pour éviter toute fuite de `SDL_VIDEO_DRIVER=wayland` dans des titres XWayland tels que `AppID 594650`.
   - **Protection Hunt: Showdown 1896 (`AppID 594650`) :** Impose `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` et `USE_NET_OPT=1` sans conflit avec `USE_STEAM_CONTROLLER`. `steam-auto-run --doctor` et `steam-auto-ui` inspectent `CompatToolMapping` dans `config/config.vdf` pour `594650` et avertissent si la valeur est absente ou pointe vers `proton-cachyos*` (recommandation : `Proton 11.0-2` ou `Proton Hotfix` de Valve).
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`) :**
     - `auto` (par défaut) : détecte le matériel Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) via `/sys/bus/usb/devices/*` et `/sys/class/hidraw/*` (BLE inclus) et choisit `wayland-hdr` sous Wayland (ou `xwayland` sous X11).
     - `wayland-hdr` : conserve `winewayland.drv` natif + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) sans surcharge `LD_PRELOAD` forcée, supprime `WAYLANDDRV_RAWINPUT`, exporte `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (sans `sdlinput`), lance un observateur en arrière-plan qui applique `steam steam://forceinputappid/<APPID>` (~3s + ~8s de confirmation), surveille `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (anti-rebond >= 2s) pour les reconnexions et restaure la configuration bureau (`steam://forceinputappid/413080` puis `0`) dans le trap unifié `EXIT`/`INT`/`TERM`.
     - `xwayland` : solution de repli forçant `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (sans `sdlinput`) pour les moteurs nécessitant Steam Input sous XWayland.
     - `off` (`0`) : désactive toutes les surcharges de routage Steam Controller. L'ancien `USE_STEAM_CONTROLLER=1` équivaut à `wayland-hdr` sous Wayland ou `xwayland` sous X11.
   - **DX12 moderne + Safe DX12 :** Exporte `PROTON_NATIVE_AGS=1` sur AMD et `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` lorsque `USE_SAFEDX12=0` (définit `VKD3D_CONFIG=dxr12` et omet `vkd3dbindlesstb` lorsque `SAFEDX12=1`).
6. **Mappage des jetons de compatibilité et purge des variables retirées :** Les fonctionnalités gérées sont ajoutées sans écraser les valeurs utilisateur existantes dans `PROTON_ADD_CONFIG` et `STEAM_COMPAT_CONFIG` : `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Les variables Proton/Wine retirées répertoriées dans `share/rules.json` (`retired_proton_vars`) sont purgées au lancement et supprimées lors de `steam-auto-sync --sanitize`.
7. **HDR automatique KDE Plasma 6 (`AUTO_HDR_SWITCH=1` par défaut sous Wayland) :** Activé automatiquement pour les lancements hors XWayland et hors Gamescope lorsque `kscreen-doctor` est disponible et `DXVK_HDR=1` (ou `USE_HDR=1`). Sonde la sortie principale active via `kscreen-doctor -o` : si le HDR est déjà actif, aucune action superflue n'est effectuée ; sinon, il est activé avant le lancement et le SDR est restauré dans le trap unifié `EXIT`/`INT`/`TERM`. Désactivation via `AUTO_HDR_SWITCH=0` ou `DXVK_NO_HDR=1`.
8. **Benchmarking silencieux des frametimes (`BENCH=1`) :** Lance MangoHud en mode CSV masqué (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), analyse les temps d'image à la fermeture, ajoute `Avg FPS`, `1% Low FPS` et `P99 (ms)` à `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` et supprime les CSV temporaires.
9. **Auto-réparation silencieuse à 3 étapes après crash :** Détecte automatiquement les crashs rapides/différés (`< 60s` avec code non nul, configurable via `SAP_CRASH_THRESHOLD_SEC` pour couvrir les délais de `CrashReportClient.exe` sous UE4) AINSI QUE les blocages GPU `amdgpu` / timeouts d'anneau (`journalctl`), les coredumps Wine/Proton (`coredumpctl`) et les signatures `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (même si le wrapper `reaper`/`proton` de Steam renvoie `exit_code=0`). Escalade déterministe par AppID (visible via `--inspect` et `steam-auto-sync --report`) :
   - **Échec 1 -> Étape 1 (`SAFE_LAYERS`) :** si une option expérimentale de l'étape 1 (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) était active, enregistre `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, purge les caches de shaders du jeu (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) et inscrit `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` dans `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Si les six options étaient déjà à `0`, passe directement à l'étape 2.
   - **Échec 2 -> Étape 2 (`CONSERVATIVE_XWAYLAND`) :** passe à `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` et `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Échec 3+ -> Étape 3 (`SAFE_BASELINE`) :** enregistre `USE_SAFE_BASELINE=1` et ramène les surcharges Proton/DXVK/VKD3D optionnelles à des réglages minimaux propres (`RECOVERY_STAGE=3`).
   - Le compteur d'échecs consécutifs est remis à zéro après une session propre (`>= 120s`, `exit_code=0`, aucun signal de crash) tout en **préservant** le profil `.env` qui fonctionne. Les fichiers d'état expirent et sont archivés dans `recovery-archive/` après une mise à jour Proton ou Mesa ou au-delà de 30 jours. Utilisez `steam-auto-run --reset <APPID>` (ou **Reset Profile** dans `steam-auto-ui`) pour tout effacer. La restauration de la disposition bureau Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) s'exécute systématiquement dans le trap `EXIT`.
10. **Cycle de vie de l'ordonnanceur et du réseau :** Enchaîne `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (uniquement si `ananicy-cpp.service` est inactif) -> exécution directe, avec prise en charge optionnelle de `PRIME=1` (`prime-run`). Si `USE_NET_OPT=1`, `steam-net-boost` exécute `on`/`off` avec comptage de références et `flock` tout en préservant les hiérarchies statiques root CAKE et HTB + leaf CAKE.

---

## Centre de contrôle unifié (`steam-auto-ui`)

Lancez `steam-auto-ui` depuis le menu d'applications du bureau, via `steam-auto-run --ui` ou directement :

```bash
steam-auto-ui                 # Détecte automatiquement la GUI Qt6 (PyQt6/PySide6) ou la TUI curses
steam-auto-ui --gui           # Force la fenêtre graphique native Qt6
steam-auto-ui --tui           # Force la TUI curses de stdlib (fonctionne via SSH)
steam-auto-ui --lang fi       # Lance avec une langue d'interface explicite (27 langues prises en charge)
steam-auto-ui --check         # Exécute un autodiagnostic headless (sortie JSON)
```

`steam-auto-ui` détecte automatiquement la locale du système via `LC_ALL` / `LC_MESSAGES` / `LANG` et propose un menu déroulant de langue en direct dans la GUI Qt6 (ainsi que le raccourci `L` dans la TUI `curses`) pour basculer entre les 27 langues à la volée sans redémarrer.

### Cinq vues synchronisées

1. **Jeux et profils :** Tableau filtrable des titres Steam et des entrées non-Steam `shortcuts.vdf` en lecture seule (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), badge SDK d'upscaling (`AUTO_UPSCALER_INFO`), pré-remplissage intelligent et validation en direct des exclusions mutuelles sur les 18 contrôles de profil (incluant `AFMF Frame Generation (afmf-linux)` avec verrouillage/infobulle automatique sur `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` et le sélecteur 4 modes `Steam Controller 2026 / Puck Routing` : `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 préréglages rapides (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), aperçu en direct **Resolved Effective Env** (`steam-auto-run --dry-run` sans écriture disque avec alertes `Guard:`), `Dry-Run Preview`, bouton d'accès rapide `Benchmarks` et `Reset Profile`.
2. **Système et télémétrie :** Affichage en direct non bloquant de `steam-auto-run --doctor`, état `scxctl get` / `sched_ext`, versions installées de la pile (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), espace du cache de shaders (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), alertes de rétrogradation git/AUR depuis `/var/log/pacman.log`, VRAM/utilisation/température GPU, débit LAN (`10:`) vs WAN (`20:`/root) et `av_delay` issus de `tc -s qdisc`, ainsi que `vr-mode status`.
3. **Synchronisation de bibliothèque :** Bannière en direct surveillant si Steam est en cours d'exécution, plus actions en un clic pour `--report`, `--sanitize --dry-run`, `--sanitize` (refusé tant que Steam est ouvert) et `--migrate-cachy-run`.
4. **Journaux et récupération :** Consultez `last-launch.log` et `last-<APPID>.log`, examinez les alertes `crash_hint` et appliquez le Mode Sans Échec en un clic (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks :** Tableau comparatif filtrable côte à côte des mesures frametime `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orchestration VR (`vr-run`)

Définissez dans Steam **Propriétés > Général > Options de lancement** pour les titres VR :

```text
vr-run %command%
```

- Nettoie les surcharges héritées du mode écran plat (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) et exporte explicitement `DISABLE_AFMF=1`.
- Sélectionne automatiquement le GPU dédié disposant du plus de VRAM via `MESA_VK_DEVICE_SELECT` et définit `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` sur les GPU AMD.
- Détecte dynamiquement les chemins OpenXR/OpenVR de WiVRn et xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) et configure `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` et `LD_LIBRARY_PATH` sans écraser les variables définies explicitement par l'utilisateur.
- Gère `vr-mode on` / `vr-mode off` avec comptage de références dans `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (avec `flock`) lorsque `vr-mode` est installé (`VR_AUTO_MODE=0` le désactive).
- Passe par la même chaîne d'ordonnanceurs tenant compte d'`ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> `exec` direct).
- Prévisualisez à tout moment les variables résolues avec `vr-run --dry-run`.

`steam-auto-run` contourne automatiquement SteamVR (`250820`) et les lancements `-vr`/`--vr`, et `steam-auto-sync` attribue et préserve automatiquement `vr-run %command%` pour les jeux VR.

---

## Synchronisation de la bibliothèque Steam (`steam-auto-sync`)

Fermez complètement Steam avant d'écrire dans `localconfig.vdf` :

```bash
steam-auto-sync --report              # Audit en lecture seule de la bibliothèque + shortcuts.vdf
steam-auto-sync --print-library-paths # Affiche toutes les bibliothèques Steam détectées
steam-auto-sync --dry-run             # Prévisualise les modifications
steam-auto-sync                       # Injecte steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Prévisualise le nettoyage des anciens paramètres
steam-auto-sync --sanitize            # Nettoie les paramètres obsolètes/retirés (alias : --clean)
steam-auto-sync --migrate-cachy-run   # Migre les anciens profils cachy-run
steam-auto-sync --remove              # Retire le wrapper steam-auto-run
```

- Les sauvegardes horodatées `localconfig.vdf.bak.*` sont purgées automatiquement via `--keep-backups N` (`10` par défaut ; `0` les conserve toutes).
- Excluez des AppID spécifiques en les listant (un par ligne, commentaires `#` autorisés) dans `~/.config/steam-auto-profiler/ignore_appids.txt`.
- Le moniteur d'auto-synchronisation systemd (`./install.sh --with-auto-sync` ou `steam-auto-sync --install-systemd`) exécute `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` dès que les manifestes Steam changent.

---

## Référence CLI et profils

### Commandes

| Usage | Commande |
| --- | --- |
| Audit de préparation du système | `steam-auto-run --doctor` (alias `--check-system`) |
| Nettoyer les caches/états obsolètes | `steam-auto-run --doctor --clean-stale` |
| Exporter un paquet de diagnostic | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Réappliquer la configuration Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Lancer le centre de contrôle (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` ou `steam-auto-run --ui` |
| Inspecter un jeu (lisible) | `steam-auto-run --inspect APPID` |
| Inspecter un jeu (JSON) | `steam-auto-detect --inspect --json APPID` |
| Reconfigurer un profil de manière interactive | `steam-auto-run --configure APPID` |
| Prévisualiser l'environnement résolu (texte / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Réinitialiser un profil enregistré | `steam-auto-run --reset APPID` |
| Lister les profils enregistrés | `steam-auto-run --list-profiles` |
| Afficher le dernier journal de lancement | `steam-auto-run --last-log [APPID]` |
| Prévisualiser l'environnement VR | `vr-run --dry-run` |
| Nettoyer les caches shaders Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Gestion du updater/toolchain Proton-CachyOS SLR | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Inspecter l'assistant réseau (lecture seule) | `steam-net-boost status [IFACE]` |

### Mise à jour Proton-CachyOS SLR et toolchain `-llvm`

`steam-auto-proton-update` gère les builds Proton-CachyOS SLR et prend en charge le canal `gcc` par défaut ainsi que le canal expérimental `-llvm` :

```bash
steam-auto-proton-update --toolchain gcc          # Utiliser ponctuellement le canal GCC par défaut
steam-auto-proton-update --toolchain llvm         # Utiliser ponctuellement le canal expérimental LLVM
steam-auto-proton-update --set-toolchain llvm     # Enregistrer le choix dans proton-updater.conf
steam-auto-proton-update --audit-contract         # Vérifier le contrat de compatibilité flags/runtime
```

### Clés de profil `.env` enregistrées et surcharges d'environnement

Les fichiers de profil se trouvent dans `~/.config/steam-auto-profiler/profiles/<APPID>.env` et acceptent un format `KEY=VALUE` sur liste blanche (les substitutions de commandes shell et les clés inconnues sont ignorées en toute sécurité) :

| Clé `.env` | Variable d'environnement | Effet |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Force XWayland au lieu de Wine Wayland natif |
| `USE_FSR4=0` | `FSR4=0` | Désactive la mise à niveau FSR 4 côté pilote (`1` par défaut) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Génération d'images optionnelle (`0` par défaut pour une latence minimale) ; désactive `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF et limites VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Génération d'images `VK_LAYER_AFMF` optionnelle (`0` par défaut) ; désactive `PROTON_VKD3D_LOWLATENCY`, divise le plafond VRR par deux ; exclut `MLFG=1` ; verrouillée sur anti-triche / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Passerelle OptiScaler (`1` auto sur AMD RDNA 3/4 `legacy-upscaler` ; désactivée pour `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Active la netteté vkBasalt (désactivée si FSR 4 ou OptiScaler est actif ; optionnelle sur `594650` avec avertissement Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Omet les options expérimentales `VKD3D_CONFIG` et le jeton `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Active la QoS réseau de session via `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Privilégie l'émulation native SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Conserve `LD_PRELOAD` de l'overlay Steam |
| `USE_CEF_FIX=1` | `CEF=1` | Ajoute `--in-process-gpu` pour les lanceurs CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Désactive NTSync pour les anciens jeux |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Désactive les décorations du gestionnaire de fenêtres |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Plafond d'images personnalisé DXVK/VKD3D (`0` désactive le plafond) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Applique une marge de `-6%` sous la fréquence de l'écran (ex. `225 FPS` à 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Autorise l'inhibition des raccourcis sous Wine Wayland (`0` par défaut) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` désactive) | Active le HDR KDE Plasma 6 au lancement et restaure le SDR à la sortie (`1` par défaut sous Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | File SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (`0` par défaut sur RDNA 4 / Mesa 27, `1` sur RDNA 3 hors UE/Godot/protégés) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Audio spatial 3D réservé aux casques (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, jeton `spatialsound`) via métadonnées PipeWire et suivi de chaîne de filtres ; `0` sur haut-parleurs et titres binauraux natifs (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | HRTF OpenAL Soft optionnel et non destructif via `ALSOFT_CONF` en cache (`0` par défaut ; conserve `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Décalage de pacing DX12 en µs (`150` général, `200` en `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Décalage optionnel en µs fusionné dans `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) sans écraser les entrées existantes |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Option fusionnée dans `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Sélecteur explicite de modèle FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`) ; supprime `wmma_rdna3_workaround` en conflit sur RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | `VK_AMD_anti_lag` natif RADV Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0` ; `1` par défaut sur AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (`0` par défaut sur RDNA 4 / `#39` et avec `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Décodage vidéo Vulkan Mesa 27.0 via `RADV_EXPERIMENTAL=video_decode` (`1` par défaut sur AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Pile Ultra Bleeding-Edge (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput ; `1` par défaut hors anti-triche) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt-in pour `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` sur RDNA 4 (`0` par défaut par sécurité GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Sélectionne un préréglage vkBasalt (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Ignore le cache auto-invalidant matériel/audio/app dans `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Désactivation globale de toutes les options expérimentales (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Route Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`) : `wayland-hdr` garde Wayland+HDR + `forceinputappid` et surveillance de reconnexion |
| — | `BENCH=1`, `BENCH_DURATION=60` | Exécute un benchmark CSV silencieux MangoHud et enregistre un résumé JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Lancement silencieux par défaut (`NO_GUI=1`) ; définissez `FORCE_GUI=1` ou `NO_GUI=0` pour ouvrir la liste `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Exporte les variables d'affichage HUD FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Ajoute `-vulkan` / encapsule avec `prime-run` |
| — | `GAMEID=umu-<appid>` | Résout les AppID UMU / Lutris / Heroic |

### Audio spatial 3D réservé aux casques et sorties virtuelles PipeWire

- **Politique :** `steam-auto-profiler` active Steam Audio de Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, jeton de compatibilité `spatialsound`) **uniquement** sur les sorties casque/micro-casque. Les haut-parleurs restent à `0`.
- **Étiquetage des sorties virtuelles PEQ / filter-chain :** `winepipewire.drv` lit `device.form-factor` (`PW_KEY_DEVICE_FORM_FACTOR`) directement depuis le nœud PipeWire. Ajoutez ces métadonnées standard dans `capture.props` de votre sortie casque virtuelle (puis exécutez `systemctl --user restart pipewire pipewire-pulse wireplumber`) :
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  En leur absence, `steam-auto-detect` remonte les cibles aval de la chaîne de filtres (`target.object`, `node.link-group`, liens `pw-dump`, `pw-link -l`) et `steam-auto-run --doctor` affiche une indication `[INFO]`.
- **Pas de double empilement HRTF :** Ne superposez pas de spatialisateurs SOFA PipeWire externes à Steam Audio / Windows Sonic et laissez `USE_SPATIAL_SOUND=0` sur les jeux dotés d'un moteur binaural intégré (p. ex. `594650` CrySpatial). L'égalisation paramétrique (PEQ) n'est **pas** en conflit avec le HRTF et reste active.

---

## Lutris, Heroic, Faugus et UMU

- **Lutris :** Activez les options avancées, choisissez `proton-cachyos-slr` (ou votre version de Proton), désactivez le runtime Lutris, privilégiez les bibliothèques système et définissez le préfixe de commande sur `steam-auto-run`.
- **Heroic / Faugus :** Choisissez `proton-cachyos-slr` et ajoutez `steam-auto-run` comme wrapper / préfixe de commande.
- **UMU / Protonfixes :** Exportez `PROTON_VERB=waitforexitandrun` et `GAMEID=umu-<appid>` si nécessaire.

---

## Dépannage

- **Crash rapide sous Wayland ou DX12 :** Ouvrez **Journaux et récupération** dans `steam-auto-ui` (ou exécutez `steam-auto-run --last-log APPID`) et appliquez le Mode Sans Échec (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), ou lancez `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Les jeux avec anti-triche ne démarrent pas :** Utilisez `proton-cachyos-slr` (Steam Linux Runtime) et lancez `steam-auto-run --doctor` pour vérifier EAC v2, `/dev/ntsync` et `vm.max_map_count`.
- **Steam réinitialise les options de lancement :** Fermez complètement Steam avant d'exécuter `steam-auto-sync` ou `steam-auto-sync --sanitize`.
- **Comportement de Steam Overlay sous Wayland :** Par défaut, `steam-auto-run` garde `LD_PRELOAD` propre sous Wayland natif ; définissez `KEEP_OVERLAY=1` par jeu pour conserver l'overlay Valve (`XWAYLAND=1` uniquement en recours manuel). Les sorties propres `SIGTERM` (`exit_code=143`) des lanceurs multi-étapes (comme Battle.net pour Overwatch 2) ne déclenchent pas de faux blocages étape 1/2.
- **Limite VRR incorrecte ou absente :** Définissez explicitement `VRR_CAP=<fps>`, `VRR_CAP=0` pour la désactiver ou `VRR_MINUS_MARGIN=1` pour une marge de `-6%`. Sous Gamescope, seul un `VRR_CAP` explicite exporte les limites DXVK/VKD3D.
- **Vérification QoS réseau :** Exécutez `steam-net-boost status` (lecture seule, sans privilèges). Installez l'assistant root avec `./install.sh --with-net-boost` pour bénéficier de la QoS automatique par session.

---

Consultez [ARCHITECTURE.md](../../ARCHITECTURE.md) pour les détails techniques internes, [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md) pour les correctifs diagnostiqués, [FAQ.md](../../FAQ.md) pour les questions fréquentes, le [English User Guide](../../USER_GUIDE.md) pour la référence anglaise et [i18n Index](../README.md) pour les 27 guides localisés.
