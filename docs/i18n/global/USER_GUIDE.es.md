# Guía del usuario de Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Esta guía cubre la instalación completa, la orquestación silenciosa de lanzamientos en pantalla plana y VR dentro del lanzador oficial de Steam, la integración nativa de sesiones Wayland y PipeWire, el Centro de control `steam-auto-ui`, la sincronización de bibliotecas (`localconfig.vdf`), el benchmarking, el enrutamiento Wayland+HDR para el Steam Controller 2026, los valores predeterminados Low-Latency-First (generación de fotogramas opcional mediante `MLFG=1` / `AFMF=1`), el registro declarativo `share/rules.json`, la caché autoinvalidable de 3 capas (`SAP_NO_CACHE=1`), el audio espacial 3D exclusivo para auriculares, las protecciones de estabilidad para RDNA 4, los preajustes `vkBasalt` `dls:cas` ajustados sin ruido, el canal de toolchain `-llvm` de Proton-CachyOS, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, HDR automático en KDE Plasma 6, la autorrecuperación inteligente en 3 etapas frente a cierres rápidos con caducidad automática, la limpieza automática de la caché de shaders de Mesa, el opt-out `CONSERVATIVE=1` y la solución de problemas para **Steam Auto-Profiler v2.7.0**.

Steam Auto-Profiler es un lanzador ligero y centro de control en Bash/Python para Linux que inspecciona un AppID de Steam (o un acceso directo que no es de Steam), aplica un perfil adaptado al contexto con protecciones estrictas de controlador, escalador y anti-cheat, e inicia el comando del juego existente. Nunca incluye ni inyecta un runtime Proton de terceros.

---

## Requisitos

- Sesión de escritorio Linux (KDE Plasma 6 / Wayland, GNOME, wlroots o X11), Bash 5+, Python 3.10+, Steam y utilidades estándar del sistema.
- Interfaz gráfica nativa opcional para el Centro de control: `PyQt6` o `PySide6` (recurre automáticamente a la TUI en `curses` de la biblioteca estándar sin dependencias adicionales).
- Cuadros de diálogo opcionales de lista de verificación previa al lanzamiento: `kdialog` o `zenity`.
- Benchmarking silencioso opcional de tiempos de fotograma (frametime): `mangohud`.
- Ayudante opcional de red por sesión: `tc`, `ip` y `ethtool` (`sudo` solo se requiere durante la instalación con `--with-net-boost`).

---

## Instalación y actualizaciones

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` copia los ocho ejecutables (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` y `steam-auto-proton-update`) en `~/.local/bin`, instala el registro declarativo compartido `share/rules.json` en `~/.local/share/steam-auto-profiler/rules.json`, instala la entrada de escritorio (`~/.local/share/applications/steam-auto-profiler.desktop`), crea `~/.config/steam-auto-profiler/profiles` y añade los seis preajustes `vkBasalt` `dls:cas` ajustados sin ruido (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, con `depthCapture = off`, `enableOnLaunch = True` y la tecla predeterminada `VKBASALT_TOGGLE_KEY=Pause`). Asegúrate de que `~/.local/bin` esté en `PATH`.

Las opciones del instalador se pueden combinar:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: instala `/usr/local/bin/steam-net-boost` (junto con copias del sistema del resto de scripts), `/usr/local/share/steam-auto-profiler/rules.json` y una regla `sudoers` estrictamente acotada sin contraseña para `steam-net-boost`.
- `--compat-cachy-run`: elimina cualquier `/usr/local/bin/cachy-run.bak` obsoleto e instala un shim de reenvío `/usr/local/bin/cachy-run` hacia `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): instala y habilita el observador de systemd de usuario `steam-auto-profiler-sync.path` y su servicio `oneshot` correspondiente en todas las bibliotecas de Steam detectadas.
- `--with-proton-updater`: instala y habilita el temporizador diario de systemd de usuario `steam-auto-proton-update.timer` para las compilaciones Proton-CachyOS SLR (`gcc` o `--toolchain llvm`).
- `--with-steam-controller`: instala `/etc/udev/rules.d/61-steam-controller-2026.rules` para Steam Controller 2026 (`Triton`/`Proteus`) y Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) con permisos coherentes `ACTION!="remove"` de `uaccess`/`uucp` para `usb`, `hidraw` y `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` (ignorado por `ModemManager`) y suspensión selectiva USB desactivada para mínima latencia (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: instala `/usr/local/bin/steam-auto-clean-shaders` y `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, activado al ejecutar `Upgrade` de `mesa`, `mesa-git`, `lib32-mesa` o `lib32-mesa-git` para limpiar automáticamente las cachés de shaders obsoletas.
- `--with-completions`: instala autocompletados de `bash`, `zsh` y `fish` para los ocho comandos en los directorios XDG de usuario (o en `/usr/share/...` junto con `--system`).
- `--with-man`: instala páginas `man(1)` para los ocho comandos en `~/.local/share/man/man1/` (o en `/usr/share/man/man1/` junto con `--system`).
- `--system`: instala autocompletados y páginas de manual opcionales en `/usr/share/...` en lugar de los directorios XDG de usuario.
- `--uninstall`: elimina los binarios instalados, `rules.json`, la entrada de escritorio, autocompletados y páginas `man` opcionales, el ayudante de red/regla sudoers, las reglas udev de Steam Controller, el hook de pacman de Mesa, el shim de compatibilidad y las unidades de usuario de systemd.

Para actualizar un repositorio ya clonado:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Verifica el estado del sistema antes de sincronizar tus juegos:

```bash
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale   # Limpia cachés y estados de recuperación obsoletos
```

---

## Canalización de lanzamiento de extremo a extremo

1. **Resolución de AppID:** Comprueba `SteamAppId`, `STEAM_COMPAT_APP_ID` y luego `GAMEID` (eliminando cualquier prefijo `umu-` para Lutris/Heroic/UMU).
2. **Detección de bibliotecas y accesos directos:** `steam-auto-detect` busca en las rutas raíz de Steam y bibliotecas secundarias declaradas en `libraryfolders.vdf`, lee `appmanifest_<APPID>.acf` o recurre en modo solo lectura al archivo binario `userdata/*/config/shortcuts.vdf`, y después ejecuta un `find` de una sola pasada hasta 10 niveles de profundidad (excluyendo `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Prioridad de clasificación en cinco niveles:**
   - **1. `competitive-anticheat`:** AppID competitivo conocido o runtime anti-cheat detectado (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE, etc.). Desactiva OptiScaler, MLFG, vkBasalt y DXVK asíncrono; activa baja latencia y QoS de red por sesión.
   - **2. `vr`:** Detección de `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` o indicadores `vr-run`/`-vr` en el acceso directo. Exporta `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** FidelityFX SDK 3.1+ modular (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Activa la actualización FSR4 a nivel de controlador (`PROTON_FSR4_UPGRADE=1` o `PROTON_FSR4_RDNA3_UPGRADE=1` en AMD RDNA 3).
   - **4. `legacy-upscaler`:** Bibliotecas heredadas DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) o DLLs de FSR 2/3.0. Marca `AUTO_OPTISCALER=1` y establece la guía `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Perfil seguro con Wine Wayland nativo y VRR de baja latencia.
4. **Limitación de tasa de refresco VRR:** Un valor explícito `VRR_CAP=<fps>` siempre prevalece (`VRR_CAP=0` desactiva el límite). De lo contrario, se consulta la frecuencia activa de la pantalla mediante `kscreen-doctor` (modo activo `*` de KDE Plasma 6 o `Hz` clásico), `wlr-randr` o `xrandr` y se aplica 1:1 de forma predeterminada (`240 FPS` en 240 Hz). Activa `VRR_MINUS_MARGIN=1` para el margen de seguridad VRR opcional de `-6%` (`hz * 94 / 100`, p. ej., `225 FPS` en 240 Hz). En sesiones de Gamescope, se omiten los límites DXVK/VKD3D salvo que `VRR_CAP` sea explícito.
5. **Protecciones de exclusión mutua:**
   - **FSR 4 / OptiScaler + vkBasalt:** Se fuerza `ENABLE_VKBASALT=0` siempre que `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` o `USE_OPTISCALER=1` estén activos (evita doble nitidez y recorte HDR10). Los seis preajustes `dls:cas` sin ruido (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) definen `depthCapture = off`, `enableOnLaunch = True` y `VKBASALT_TOGGLE_KEY=Pause`. En `AppID 594650` es posible activar `SHARPEN=1` de forma opcional, aunque se recomienda revisar primero la política de Crytek/EAC sobre capas de posprocesado de terceros.
   - **MLFG + Baja latencia / Límites VRR:** `MLFG=1` (`USE_MLFG=1`) exporta `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, elimina `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` y `DXVK_FRAME_PACE`, y exporta `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` en AMD RDNA 3. Cuando `USE_MLFG=0` y el límite VRR está activo, se exporta `DXVK_FRAME_PACE=low-latency-vrr`.
   - **Matriz Low-Latency-First y Smart Defaults (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, caché de 3 capas):**
     - **Registro declarativo compartido y caché de 3 capas:** Los PCI ID de GPU comunes, los AppID con anti-cheat, los conjuntos de variables de Proton retiradas y gestionadas (`retired_proton_vars`), los nombres de preajustes vkBasalt y las protecciones por AppID se almacenan en `share/rules.json` (con respaldos integrados fail-open). `steam-auto-detect` mantiene una caché autoinvalidable de 3 capas (`hw.env`, `audio.env`, `app-<APPID>.env`); se puede omitir en cualquier momento con `SAP_NO_CACHE=1`.
     - **Valores de controlador AMD RADV (seguros en TODAS las clases, incluida `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` por defecto en RDNA 4 / Mesa 27 (`1` en RDNA 3 sin UE/Godot/protección; activable con `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD con `USE_MLFG=0` -> `VK_AMD_anti_lag` nativo de Mesa 26.3+/27.0 con `ENABLE_LAYER_MESA_ANTI_LAG=0`) y `USE_VK_VIDEO_DECODE=1` (AMD -> `RADV_EXPERIMENTAL=video_decode` sin duplicados). Las banderas experimentales de cómputo RDNA 4 (`hic,bfloat16,msrtss`) permanecen opcionales tras `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge predeterminado (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Activo por defecto en títulos Proton sin anti-cheat (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, fuera de títulos protegidos). Exporta `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` general / `200` competitivo; combinación no destructiva en `DXVK_CONFIG` para `DXVK_LOW_LATENCY_OFFSET` y `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` en RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` en RDNA 3 con Proton-CachyOS), selector opcional `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, eliminando automáticamente `wmma_rdna3_workaround` en conflicto según `#364`), `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` automáticos en salidas PipeWire de auriculares, `PROTON_NATIVE_AGS=1` en AMD, `PROTON_USE_WOW64=1` (`wow64`) y `WAYLANDDRV_RAWINPUT=1` (exportado **solo** cuando `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` y el modo Steam Controller es `off`). Bloqueado (`=0`) en `competitive-anticheat`, `AppID 594650` y juegos nativos de Linux. Las GPUs heredadas Vulkan <1.3 sin anti-cheat seleccionan automáticamente `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) incluye una protección XWayland consciente de la versión para Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Capa Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Desactivada por defecto (`LOW_LATENCY_LAYER=0`) en RDNA 4 (upstream `Korthos-Software/low_latency_layer#39`) y siempre que `PROTON_VKD3D_LOWLATENCY=1` esté activo; se activa automáticamente solo en títulos AMD anteriores sin anti-cheat con `sl.reflex.dll`, `sl.interposer.dll` o `nvngx_dlss*.dll` cuando es seguro. Bloqueada (`=0`) con `MLFG=1`, en `competitive-anticheat` y en juegos nativos de Linux.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` en AMD RDNA 3/4 `legacy-upscaler`):** Activa automáticamente `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) en títulos Proton AMD RDNA 3/4 sin anti-cheat que incluyen DLLs DLSS/XeSS/FSR 2 sin FSR 3.1+ nativo, y excluye mutuamente `USE_AFMF=1` (`DISABLE_AFMF=1`). Desactivado de forma fija en `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` y Linux nativo; desactivable con `OPTISCALER=0`, `USE_OPTISCALER=0` o `CONSERVATIVE=1`.
     - **Protecciones Unreal Engine 4/5 y anillo de cómputo RDNA 4 (`AUTO_ENGINE_UE=1`):** Detecta estructuras UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), establece `USE_TRANSFER_QUEUE=0` y `USE_BLEEDING_EDGE=0` por defecto en AMD RADV (manteniendo `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` y valores seguros de `VKD3D_CONFIG`), y aplica protecciones específicas contra bloqueos del anillo de cómputo RDNA 4 en Forza Horizon 6 (`2483190`) y Deep Rock Galactic (`548430`).
     - **Generación de fotogramas Low-Latency-First (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` por defecto):** Tanto `MLFG` como la capa en espacio de usuario `afmf-linux` (`VK_LAYER_AFMF`, controlada por `enable_environment: {"AFMF_ENABLE": "1"}`) permanecen desactivadas por defecto para mantener activos `PROTON_DXVK_LOWLATENCY=1` y `PROTON_VKD3D_LOWLATENCY=1`. Al activar explícitamente `AFMF=1` / `USE_AFMF=1` en un título sin anti-cheat ni VR, `steam-auto-run` exporta `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` bajo Gamescope, desactiva `PROTON_VKD3D_LOWLATENCY`, reduce a la mitad `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` a `floor(VRR_CAP / 2)` (p. ej., `120 FPS` base en 240 Hz VRR), mantiene activo RADV Anti-Lag nativo, excluye `MLFG=1` y fija `DISABLE_AFMF=1` en `competitive-anticheat`, `AppID 594650`, `vr` y `vr-run`.
     - **Opt-out explícito `=0`, `CONSERVATIVE=1` y herencia de perfil:** Cualquier atajo (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) o clave `.env` (`USE_*=0`) anula limpiamente los valores predeterminados inteligentes; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) desactiva todas las opciones experimentales a la vez; los archivos `.env` antiguos sin claves nuevas heredan automáticamente los valores actuales.
     - **Overlay nativo Wayland y enrutamiento PipeWire:**
       - **Carga en vivo de `environment.d/*.conf`:** `steam-auto-run` y `steam-auto-detect` leen claves de sesión seguras (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) desde `$XDG_CONFIG_HOME/environment.d/*.conf` con precedencia estricta (`Entorno llamador > .env del juego > environment.d > Smart Defaults`).
       - **Política del lanzador oficial de Steam:** Mantiene activos `winewayland.drv` nativo + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) y `PROTON_DISCORD_BRIDGE=1` dinámico (se activa cuando se detecta un socket IPC o proceso de Discord/Vesktop/Equibop; anulable con `SAP_DISCORD_IPC=0|1`). Conserva `MESA_SHADER_CACHE_MAX_SIZE` heredado (`16G` solo si no está definido), purga las variables retiradas listadas en `share/rules.json` (`retired_proton_vars`) y mantiene `LD_PRELOAD` limpio por defecto (`KEEP_OVERLAY=1` preserva el overlay de Valve en Wayland nativo; `NO_OVERLAY=1` lo desactiva).
     - **Lanzamientos silenciosos Zero-Touch y aislamiento SDL en XWayland:** `NO_GUI=1` es el valor predeterminado para que los juegos sin `.env` guardado arranquen de inmediato sin diálogos `kdialog`/`zenity` (activables con `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` o `steam-auto-ui`). Bajo `USE_XWAYLAND=1`, se exportan explícitamente `SDL_VIDEODRIVER=x11` y `SDL_VIDEO_DRIVER=x11` para impedir que `SDL_VIDEO_DRIVER=wayland` se filtre en juegos XWayland como `AppID 594650`.
   - **Guardia de compatibilidad de Hunt: Showdown 1896 (`AppID 594650`):** Aplica `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` y `USE_NET_OPT=1` sin entrar en conflicto con `USE_STEAM_CONTROLLER`. Tanto `steam-auto-run --doctor` como `steam-auto-ui` revisan `CompatToolMapping` en `config/config.vdf` para `594650` y avisan si no está configurado o apunta a `proton-cachyos*` (recomendando `Proton 11.0-2` o `Proton Hotfix` de Valve).
   - **Steam Controller 2026 y Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (predeterminado): detecta hardware Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) mediante `/sys/bus/usb/devices/*` y `/sys/class/hidraw/*` (incluido BLE) y elige `wayland-hdr` en sesiones Wayland (o `xwayland` en X11).
     - `wayland-hdr`: conserva `winewayland.drv` nativo + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) sin forzar sobrecarga de `LD_PRELOAD`, suprime `WAYLANDDRV_RAWINPUT`, exporta `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitiendo `sdlinput`), inicia un observador en segundo plano que aplica `steam steam://forceinputappid/<APPID>` (~3s + ~8s de confirmación), supervisa `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (con antirrebote >= 2s) para reconexiones y restaura la distribución de escritorio (`steam://forceinputappid/413080` y luego `0`) en el trap unificado `EXIT`/`INT`/`TERM`.
     - `xwayland`: respaldo que fuerza `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitiendo `sdlinput`) para motores que requieran Steam Input bajo XWayland.
     - `off` (`0`): desactiva todas las anulaciones de enrutamiento de Steam Controller. El valor heredado `USE_STEAM_CONTROLLER=1` se traduce a `wayland-hdr` en Wayland o `xwayland` en X11.
   - **DX12 moderno + Safe DX12:** Exporta `PROTON_NATIVE_AGS=1` en AMD y `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` cuando `USE_SAFEDX12=0` (fija `VKD3D_CONFIG=dxr12` y omite `vkd3dbindlesstb` cuando `SAFEDX12=1`).
6. **Asignación de tokens de compatibilidad y purga de variables retiradas:** Las funciones gestionadas se añaden sin sobrescribir los valores previos del usuario tanto en `PROTON_ADD_CONFIG` como en `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Las variables retiradas de Proton/Wine definidas en `share/rules.json` (`retired_proton_vars`) se purgan al iniciar y se eliminan durante `steam-auto-sync --sanitize`.
7. **HDR automático en KDE Plasma 6 (`AUTO_HDR_SWITCH=1` por defecto en Wayland):** Se activa automáticamente en lanzamientos sin XWayland ni Gamescope cuando `kscreen-doctor` está disponible y `DXVK_HDR=1` (o `USE_HDR=1`). Consulta la salida principal habilitada mediante `kscreen-doctor -o`: si HDR ya está activo, realiza una operación sin parpadeo; si está desactivado, lo activa antes del lanzamiento y restaura SDR en el trap unificado `EXIT`/`INT`/`TERM`. Opt-out mediante `AUTO_HDR_SWITCH=0` o `DXVK_NO_HDR=1`.
8. **Benchmarking silencioso de frametimes (`BENCH=1`):** Ejecuta MangoHud en modo CSV oculto (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), analiza los frametimes al salir, añade `Avg FPS`, `1% Low FPS` y `P99 (ms)` a `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` y borra los CSV temporales.
9. **Autorrecuperación silenciosa y escalada en 3 etapas:** Detecta tanto cierres rápidos/retrasados (`< 60s` con código distinto de cero, configurable con `SAP_CRASH_THRESHOLD_SEC` para cubrir retrasos de `CrashReportClient.exe` en UE4) COMO bloqueos de GPU `amdgpu` / timeouts de anillo (`journalctl`), volcados de segmentación de Wine/Proton (`coredumpctl`) o firmas `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (incluso cuando el wrapper `reaper`/`proton` de Steam devuelve `exit_code=0`). Escala de forma determinista por AppID (visible en `--inspect` y `steam-auto-sync --report`):
   - **Fallo 1 -> Etapa 1 (`SAFE_LAYERS`):** cuando alguna característica experimental de la etapa 1 (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) estaba activa, guarda `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, purga las cachés de shaders del juego (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) y registra `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` en `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Si las seis banderas ya estaban en `0`, salta directamente a la etapa 2.
   - **Fallo 2 -> Etapa 2 (`CONSERVATIVE_XWAYLAND`):** escala a `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` y `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Fallo 3+ -> Etapa 3 (`SAFE_BASELINE`):** guarda `USE_SAFE_BASELINE=1` y reduce las anulaciones opcionales de Proton/DXVK/VKD3D a valores mínimos limpios (`RECOVERY_STAGE=3`).
   - El contador de fallos consecutivos se reinicia automáticamente tras una sesión limpia (`>= 120s`, `exit_code=0`, sin señales de fallo) **conservando** el perfil `.env` funcional. Los archivos de estado expiran y se archivan automáticamente en `recovery-archive/` tras una actualización de Proton o Mesa o después de >30 días. Usa `steam-auto-run --reset <APPID>` (o **Reset Profile** en `steam-auto-ui`) para borrar ambos. La restauración de la distribución de escritorio de Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) se ejecuta siempre en el trap `EXIT`.
10. **Ciclo de vida del planificador y red:** Se ejecuta siguiendo la cadena `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (solo cuando `ananicy-cpp.service` está inactivo) -> ejecución directa, con soporte opcional para `PRIME=1` (`prime-run`). Si `USE_NET_OPT=1`, `steam-net-boost` ejecuta `on`/`off` con conteo de referencias y `flock`, preservando las jerarquías estáticas de root CAKE y HTB + leaf CAKE.

---

## Centro de control unificado (`steam-auto-ui`)

Inicia `steam-auto-ui` desde el menú de aplicaciones del escritorio, mediante `steam-auto-run --ui` o directamente:

```bash
steam-auto-ui                 # Detecta automáticamente la GUI Qt6 (PyQt6/PySide6) o la TUI curses
steam-auto-ui --gui           # Fuerza la ventana gráfica nativa Qt6
steam-auto-ui --tui           # Fuerza la TUI curses de stdlib (funciona por SSH)
steam-auto-ui --lang fi       # Inicia con un idioma de interfaz explícito (27 idiomas compatibles)
steam-auto-ui --check         # Ejecuta autoverificación headless (imprime diagnóstico en JSON)
```

`steam-auto-ui` detecta automáticamente la configuración regional del sistema desde `LC_ALL` / `LC_MESSAGES` / `LANG` y ofrece un menú desplegable de idioma en vivo en la GUI Qt6 (y la tecla rápida `L` en la TUI `curses`) para cambiar entre los 27 idiomas en tiempo de ejecución sin reiniciar.

### Cinco vistas sincronizadas

1. **Juegos y perfiles:** Tabla filtrable de títulos de Steam y entradas de solo lectura de accesos directos no-Steam en `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), insignia de SDK de escalado (`AUTO_UPSCALER_INFO`), precarga con valores predeterminados inteligentes y validación de exclusión mutua en vivo sobre los 18 controles de perfil (incluidos `AFMF Frame Generation (afmf-linux)` con bloqueo/tooltip automático en `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` y el selector de 4 modos `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 preajustes rápidos (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), vista previa en vivo **Resolved Effective Env** (ejecuta `steam-auto-run --dry-run` en memoria con avisos `Guard:` sin escribir en disco), `Dry-Run Preview`, botón de salto a `Benchmarks` y `Reset Profile`.
2. **Sistema y telemetría:** Lectura en vivo no bloqueante de `steam-auto-run --doctor`, estado de `scxctl get` / `sched_ext`, versiones instaladas de la pila (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), uso de caché de shaders (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), alertas de degradación git/AUR en `/var/log/pacman.log`, VRAM/uso/temperatura de la GPU, rendimiento LAN (`10:`) frente a WAN (`20:`/root) y `av_delay` de `tc -s qdisc`, y `vr-mode status`.
3. **Sincronización de biblioteca:** Banner de estado en vivo que detecta si Steam está en ejecución, más botones de un clic para `--report`, `--sanitize --dry-run`, `--sanitize` (bloqueado mientras Steam esté abierto) y `--migrate-cachy-run`.
4. **Registros y recuperación:** Explora `last-launch.log` y `last-<APPID>.log`, inspecciona alertas `crash_hint` y aplica el Modo Seguro en un clic (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Tabla comparativa filtrable lado a lado de las ejecuciones de frametime con `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orquestación VR (`vr-run`)

Configura **Propiedades > General > Parámetros de lanzamiento** en Steam para títulos VR como:

```text
vr-run %command%
```

- Limpia variables heredadas de pantalla plana (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) y exporta explícitamente `DISABLE_AFMF=1`.
- Selecciona automáticamente la GPU dedicada con mayor VRAM mediante `MESA_VK_DEVICE_SELECT` y establece `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` en GPUs AMD.
- Sondeo dinámico de rutas OpenXR/OpenVR de WiVRn y xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) y configuración de `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` y `LD_LIBRARY_PATH` sin sobrescribir ajustes explícitos del usuario.
- Gestiona `vr-mode on` / `vr-mode off` con conteo de referencias en `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (con `flock`) cuando `vr-mode` está instalado (`VR_AUTO_MODE=0` lo desactiva).
- Utiliza la misma cadena de planificadores compatible con `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> `exec` directo).
- Previsualiza las variables resueltas en cualquier momento con `vr-run --dry-run`.

`steam-auto-run` omite automáticamente SteamVR (`250820`) y los lanzamientos `-vr`/`--vr`, y `steam-auto-sync` asigna y preserva automáticamente `vr-run %command%` para juegos VR.

---

## Sincronización de biblioteca de Steam (`steam-auto-sync`)

Cierra Steam por completo antes de escribir en `localconfig.vdf`:

```bash
steam-auto-sync --report              # Auditoría de solo lectura de la biblioteca + shortcuts.vdf
steam-auto-sync --print-library-paths # Muestra todas las bibliotecas de Steam detectadas
steam-auto-sync --dry-run             # Previsualiza los cambios
steam-auto-sync                       # Inyecta steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Previsualiza la limpieza de opciones antiguas
steam-auto-sync --sanitize            # Limpia opciones obsoletas/retiradas (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migra perfiles antiguos de cachy-run
steam-auto-sync --remove              # Elimina el envoltorio steam-auto-run
```

- Las copias de seguridad con marca de tiempo `localconfig.vdf.bak.*` se purgan automáticamente con `--keep-backups N` (predeterminado `10`; `0` las conserva todas).
- Excluye AppIDs concretos listándolos (uno por línea; se permiten comentarios con `#`) en `~/.config/steam-auto-profiler/ignore_appids.txt`.
- El observador de sincronización automática de systemd (`./install.sh --with-auto-sync` o `steam-auto-sync --install-systemd`) ejecuta `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` cuando cambian los manifiestos de Steam.

---

## Referencia de CLI y perfiles

### Comandos

| Propósito | Comando |
| --- | --- |
| Auditoría de estado del sistema | `steam-auto-run --doctor` (alias `--check-system`) |
| Limpiar cachés y estados obsoletos | `steam-auto-run --doctor --clean-stale` |
| Exportar paquete de diagnóstico | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Reaplicar distribución de Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Iniciar Centro de control (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` o `steam-auto-run --ui` |
| Inspeccionar un juego (legible) | `steam-auto-run --inspect APPID` |
| Inspeccionar un juego (JSON) | `steam-auto-detect --inspect --json APPID` |
| Reconfigurar perfil interactivamente | `steam-auto-run --configure APPID` |
| Previsualizar entorno resuelto (texto / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Restablecer perfil guardado | `steam-auto-run --reset APPID` |
| Listar perfiles guardados | `steam-auto-run --list-profiles` |
| Mostrar el último registro de lanzamiento | `steam-auto-run --last-log [APPID]` |
| Previsualizar entorno de lanzamiento VR | `vr-run --dry-run` |
| Limpiar cachés de shaders Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Actualizador y toolchain Proton-CachyOS SLR | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Inspeccionar ayudante de red (solo lectura) | `steam-net-boost status [IFACE]` |

### Actualizador Proton-CachyOS SLR y toolchain `-llvm`

`steam-auto-proton-update` gestiona compilaciones de Proton-CachyOS SLR y admite tanto el canal estándar `gcc` como el canal experimental `-llvm`:

```bash
steam-auto-proton-update --toolchain gcc          # Usar puntualmente el canal GCC predeterminado
steam-auto-proton-update --toolchain llvm         # Usar puntualmente el canal experimental LLVM
steam-auto-proton-update --set-toolchain llvm     # Guardar la selección en proton-updater.conf
steam-auto-proton-update --audit-contract         # Auditar el contrato de compatibilidad de variables/runtime
```

### Claves de perfil `.env` guardadas y anulaciones por variables de entorno

Los archivos de perfil residen en `~/.config/steam-auto-profiler/profiles/<APPID>.env` y aceptan un formato de lista blanca `KEY=VALUE` (las sustituciones de comandos de shell y las claves desconocidas se ignoran de forma segura):

| Clave `.env` | Variable de entorno | Efecto |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Fuerza XWayland en lugar de Wine Wayland nativo |
| `USE_FSR4=0` | `FSR4=0` | Desactiva la actualización FSR 4 a nivel de controlador (predeterminado `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Generación de fotogramas opcional (`0` por defecto para mínima latencia); desactiva `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF y límites VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Generación de fotogramas `VK_LAYER_AFMF` opcional (`0` por defecto); desactiva `PROTON_VKD3D_LOWLATENCY`, aplica mitad del límite VRR; mutuamente excluyente con `MLFG=1`; bloqueada en anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Puente OptiScaler (automático `1` en AMD RDNA 3/4 `legacy-upscaler`; bloqueado en `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Activa el enfoque vkBasalt (desactivado si FSR 4 u OptiScaler están activos; opcional en `594650` con aviso Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Omite las banderas experimentales `VKD3D_CONFIG` y el token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Activa QoS de red por sesión mediante `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Prefiere la emulación nativa SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Conserva `LD_PRELOAD` de la interfaz superpuesta de Steam |
| `USE_CEF_FIX=1` | `CEF=1` | Añade `--in-process-gpu` para lanzadores CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Desactiva NTSync para títulos antiguos |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Desactiva las decoraciones del gestor de ventanas |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Límite personalizado de FPS para DXVK/VKD3D (`0` desactiva el límite) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Aplica un margen de `-6%` respecto a la frecuencia del monitor (p. ej. `225 FPS` en 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Permite la inhibición de atajos en Wine Wayland (predeterminado `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` desactiva) | Activa HDR en KDE Plasma 6 al iniciar y restaura SDR al salir (`1` por defecto en Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Cola SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (`0` por defecto en RDNA 4 / Mesa 27, `1` en RDNA 3 sin UE/Godot/protección) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Audio espacial 3D solo para auriculares (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`) con detección PipeWire y seguimiento de filtro; `0` en altavoces y títulos binaurales integrados (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | HRTF opcional no destructivo de OpenAL Soft vía `ALSOFT_CONF` en caché (`0` por defecto; conserva `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Compensación de pacing DX12 en µs (`150` general, `200` en `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Compensación opcional en µs combinada en `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) sin sobrescribir entradas existentes |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Opción combinada en `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Selector explícito de modelo FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); suprime `wmma_rdna3_workaround` en RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | `VK_AMD_anti_lag` nativo de RADV en Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; `1` por defecto en AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` de Proton-CachyOS (`0` por defecto en RDNA 4 / `#39` y con `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Decodificación de vídeo Vulkan de Mesa 27.0 vía `RADV_EXPERIMENTAL=video_decode` (`1` por defecto en AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Pila Ultra Bleeding-Edge (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; `1` por defecto sin anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt-in para `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` en RDNA 4 (`0` por defecto para evitar bloqueos de GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Selecciona preajuste vkBasalt (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Omite la caché autoinvalidable de hardware/audio/app en `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Anulación maestra que desactiva todas las opciones experimentales (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Enruta Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` mantiene Wayland+HDR + `forceinputappid` y monitor de reconexión |
| — | `BENCH=1`, `BENCH_DURATION=60` | Ejecuta un benchmark CSV silencioso con MangoHud y guarda el resumen JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Lanzamiento silencioso por defecto (`NO_GUI=1`); define `FORCE_GUI=1` o `NO_GUI=0` para abrir la lista `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Exporta las variables del indicador HUD para FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Añade `-vulkan` / envuelve con `prime-run` |
| — | `GAMEID=umu-<appid>` | Resuelve AppIDs de UMU / Lutris / Heroic |

### Audio espacial 3D solo para auriculares y salidas virtuales PipeWire

- **Política:** `steam-auto-profiler` activa Steam Audio de Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token de compatibilidad `spatialsound`) **únicamente** en salidas de auriculares/diadema. Los altavoces se mantienen en `0`.
- **Etiquetado de salidas virtuales PEQ / Filter-Chain:** `winepipewire.drv` lee `device.form-factor` (`PW_KEY_DEVICE_FORM_FACTOR`) directamente del nodo PipeWire. Añade estos metadatos estándar en `capture.props` de tu salida virtual de auriculares (y reinicia con `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Si faltan, `steam-auto-detect` rastrea los destinos descendentes de la cadena de filtros (`target.object`, `node.link-group`, enlaces de `pw-dump`, `pw-link -l`) y `steam-auto-run --doctor` muestra una sugerencia `[INFO]`.
- **Sin doble apilado HRTF:** No combines espacializadores SOFA externos de PipeWire encima de Steam Audio / Windows Sonic y mantén `USE_SPATIAL_SOUND=0` en títulos con audio binaural integrado (p. ej., `594650` CrySpatial). La ecualización paramétrica (PEQ) **no** entra en conflicto con HRTF y sigue activa.

---

## Lutris, Heroic, Faugus y UMU

- **Lutris:** Activa las opciones avanzadas, selecciona `proton-cachyos-slr` (o tu compilación de Proton), desactiva el runtime de Lutris, prefiere las bibliotecas del sistema y establece el prefijo de comando en `steam-auto-run`.
- **Heroic / Faugus:** Selecciona `proton-cachyos-slr` y añade `steam-auto-run` como envoltorio/prefijo de comando.
- **UMU / Protonfixes:** Exporta `PROTON_VERB=waitforexitandrun` y `GAMEID=umu-<appid>` cuando sea necesario.

---

## Solución de problemas

- **Cierre rápido en Wayland o DX12:** Abre **Registros y recuperación** en `steam-auto-ui` (o ejecuta `steam-auto-run --last-log APPID`) y aplica el Modo Seguro (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), o lanza con `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Los títulos con anti-cheat no arrancan:** Usa `proton-cachyos-slr` (Steam Linux Runtime) y ejecuta `steam-auto-run --doctor` para comprobar EAC v2, `/dev/ntsync` y `vm.max_map_count`.
- **Steam revierte los parámetros de lanzamiento:** Cierra Steam por completo antes de ejecutar `steam-auto-sync` o `steam-auto-sync --sanitize`.
- **Comportamiento de Steam Overlay en Wayland:** Por defecto `steam-auto-run` mantiene `LD_PRELOAD` limpio en Wayland nativo; define `KEEP_OVERLAY=1` por juego si deseas conservar el overlay de Valve (`XWAYLAND=1` solo como respaldo manual). Las salidas ordenadas `SIGTERM` (`exit_code=143`) de lanzadores multietapa (como Battle.net en Overwatch 2) no disparan falsos bloqueos de etapa 1/2.
- **Límite VRR incorrecto o ausente:** Define `VRR_CAP=<fps>` explícitamente, `VRR_CAP=0` para desactivarlo o `VRR_MINUS_MARGIN=1` para un margen de `-6%`. En Gamescope, solo un `VRR_CAP` explícito exporta límites DXVK/VKD3D.
- **Comprobación de QoS de red:** Ejecuta `steam-net-boost status` (solo lectura sin privilegios). Instala el ayudante con privilegios usando `./install.sh --with-net-boost` si deseas QoS automático por sesión.

---

Consulta [ARCHITECTURE.md](../../ARCHITECTURE.md) para los detalles internos de diseño, [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md) para soluciones diagnosticadas, [FAQ.md](../../FAQ.md) para preguntas frecuentes, [English User Guide](../../USER_GUIDE.md) para la versión canónica en inglés y [i18n Index](../README.md) para las 27 guías localizadas.
