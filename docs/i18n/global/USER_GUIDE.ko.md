# Steam Auto-Profiler 사용자 가이드

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

이 가이드는 **Steam Auto-Profiler v2.7.0**의 전체 설치, 공식 Steam 런처 내 무개입(zero-touch) 무음 일반 화면 및 VR 실행 오케스트레이션, 네이티브 Wayland + PipeWire 세션 통합, `steam-auto-ui` 제어 센터, 라이브러리 동기화(`localconfig.vdf`), 벤치마킹, Steam Controller 2026 Wayland+HDR 라우팅, 저지연 우선 기본값(선택형 `MLFG=1` / `AFMF=1` 프레임 생성), 선언적 레지스트리 `share/rules.json`, 3계층 자가 무효화 캐시(`SAP_NO_CACHE=1`), 헤드폰 전용 3D 공간 오디오, RDNA 4 안정성 가드, 노이즈 제거 `dls:cas` `vkBasalt` 프리셋, Proton-CachyOS `-llvm` 툴체인 채널, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, KDE Plasma 6 자동 HDR, 자동 만료가 포함된 3단계 스마트 충돌 자가 복구, Mesa 셰이더 캐시 자동 정리, `CONSERVATIVE=1` 옵트아웃 및 문제 해결 워크플로를 다룹니다.

Steam Auto-Profiler는 Steam AppID(또는 비-Steam 바로가기)를 검사하고, 드라이버/업스케일러/안티치트에 대한 엄격한 안전장치(guardrail)가 적용된 상황별 프로파일을 설정한 뒤 기존 게임 명령을 실행하는 가벼운 리눅스용 Bash/Python 런처이자 제어 센터입니다. 서드파티 Proton 런타임을 번들링하거나 주입하지 않습니다.

---

## 요구 사항

- 리눅스 데스크톱 세션(KDE Plasma 6 / Wayland, GNOME, wlroots 또는 X11), Bash 5+, Python 3.10+, Steam 및 표준 코어 유틸리티.
- 선택적 네이티브 제어 센터 GUI: `PyQt6` 또는 `PySide6` (미설치 시 의존성 없는 표준 라이브러리 `curses` TUI로 자동 폴백).
- 선택적 실행 전 체크리스트 대화 상자: `kdialog` 또는 `zenity`.
- 선택적 무음 프레임타임 벤치마킹: `mangohud`.
- 선택적 세션 네트워크 도우미: `tc`, `ip`, `ethtool` (`sudo`는 `--with-net-boost` 설치 시에만 필요).

---

## 설치 및 업데이트

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh`는 8개의 실행 파일 모두(`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders`, `steam-auto-proton-update`)를 `~/.local/bin`에 복사하고, 공유 선언적 레지스트리 `share/rules.json`을 `~/.local/share/steam-auto-profiler/rules.json`에 설치하며, 데스크톱 항목(`~/.local/share/applications/steam-auto-profiler.desktop`)을 설치하고 `~/.config/steam-auto-profiler/profiles` 디렉터리를 생성한 뒤 노이즈 제거 `dls:cas` vkBasalt 프리셋 6종(`sharp-taa.conf`를 포함한 `sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, 기본 `depthCapture = off`, `enableOnLaunch = True`, `VKBASALT_TOGGLE_KEY=Pause`)을 추가합니다. `~/.local/bin`이 `PATH`에 포함되어 있는지 확인하세요.

설치 프로그램의 선택적 플래그는 조합하여 사용할 수 있습니다:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: `/usr/local/bin/steam-net-boost`(및 기타 스크립트의 시스템 사본), `/usr/local/share/steam-auto-profiler/rules.json`, 그리고 `steam-net-boost` 전용 최소 권한 무비밀번호 `sudoers` 규칙을 설치합니다.
- `--compat-cachy-run`: 오래된 `/usr/local/bin/cachy-run.bak`을 삭제하고 `steam-auto-run`으로 전달하는 `/usr/local/bin/cachy-run` 심(shim)을 설치합니다.
- `--with-auto-sync` (`--enable-auto-sync`): 감지된 모든 Steam 라이브러리를 대상으로 systemd 사용자 감시기 `steam-auto-profiler-sync.path` 및 대응하는 oneshot 서비스를 설치하고 활성화합니다.
- `--with-proton-updater`: Proton-CachyOS SLR(`gcc` 또는 `--toolchain llvm` 빌드)용 일일 업데이터 `steam-auto-proton-update.timer` systemd 사용자 유닛을 설치하고 활성화합니다.
- `--with-steam-controller`: Steam Controller 2026(`Triton`/`Proteus`) 및 Wireless Steam Puck(`28de:{1302,1303,1304,1305,1005,1007}`)용 `/etc/udev/rules.d/61-steam-controller-2026.rules`를 설치합니다. 일관된 `ACTION!="remove"`, `uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` 펌웨어 권한, `ID_MM_DEVICE_IGNORE=1`(`ModemManager` 무시), 저지연을 위한 USB 선택적 절전 비활성화(`power/control=on`, `power/autosuspend=-1`)를 적용합니다.
- `--with-mesa-hook`: `/usr/local/bin/steam-auto-clean-shaders`와 `mesa`, `mesa-git`, `lib32-mesa`, `lib32-mesa-git`의 `Upgrade` 시 실행되는 `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`을 설치하여 Mesa 업데이트 시 오래된 셰이더 캐시를 자동 삭제합니다.
- `--with-completions`: 8개 명령어 모두에 대한 `bash`, `zsh`, `fish` 자동 완성을 XDG 사용자 완성 디렉터리(또는 `--system`과 함께 사용 시 `/usr/share/...`)에 설치합니다.
- `--with-man`: 8개 명령어 모두에 대한 `man(1)` 매뉴얼을 `~/.local/share/man/man1/`(또는 `--system`과 함께 사용 시 `/usr/share/man/man1/`)에 설치합니다.
- `--system`: 선택적 자동 완성과 man 페이지를 사용자 XDG 디렉터리 대신 시스템 `/usr/share/...` 디렉터리에 설치합니다.
- `--uninstall`: 설치된 바이너리, `rules.json`, 데스크톱 항목, 선택적 자동 완성/man 페이지, 네트워크 도우미/sudoers 규칙, Steam Controller udev 규칙, Mesa pacman 훅, 호환성 심 및 systemd 사용자 유닛을 제거합니다.

기존 저장소를 업데이트하려면:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

게임을 동기화하기 전에 호스트 준비 상태를 확인하세요:

```bash
steam-auto-run --doctor
```

오래된 캐시나 만료된 복구 상태를 함께 정리하려면:

```bash
steam-auto-run --doctor --clean-stale
```

---

## 엔드투엔드 실행 파이프라인

1. **AppID 확인:** `SteamAppId`, `STEAM_COMPAT_APP_ID`, 그리고 `GAMEID`(Lutris/Heroic/UMU의 `umu-` 접두사 제거) 순서로 확인합니다.
2. **라이브러리 및 바로가기 검색:** `steam-auto-detect`는 Steam 루트와 `libraryfolders.vdf`의 보조 라이브러리를 검색하여 `appmanifest_<APPID>.acf`를 읽거나, 바이너리 `userdata/*/config/shortcuts.vdf`를 읽기 전용으로 폴백 조회한 뒤 최대 10단계 깊이의 단일 패스 `find`를 수행합니다(`screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization` 제외).
3. **5단계 분류 우선순위:**
   - **1. `competitive-anticheat`:** 알려진 경쟁 게임 AppID 또는 감지된 안티치트 런타임(EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE 등). OptiScaler, MLFG, vkBasalt 및 비동기 DXVK를 비활성화하고 저지연과 세션 네트워크 QoS를 활성화합니다.
   - **2. `vr`:** `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` 또는 바로가기의 `vr-run`/`-vr` 플래그 감지. `AUTO_IS_VR=1`을 내보냅니다.
   - **3. `native-fsr4` / `native-fsr`:** 모듈식 FidelityFX SDK 3.1+ (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). 드라이버 수준 FSR4 업그레이드를 활성화합니다(`PROTON_FSR4_UPGRADE=1` 또는 AMD RDNA 3에서는 `PROTON_FSR4_RDNA3_UPGRADE=1`).
   - **4. `legacy-upscaler`:** 레거시 DLSS(`nvngx_dlss*.dll`), XeSS(`libxess*.dll`), Streamline(`sl.interposer.dll`) 또는 FSR 2/3.0 DLL 감지. `AUTO_OPTISCALER=1`을 표시하고 `AUTO_UPSCALER_INFO` 안내를 설정합니다.
   - **5. `standard`:** 안전한 네이티브 Wine Wayland + 저지연 VRR 프로파일.
4. **VRR 주사율 상한(Cap):** 명시적인 `VRR_CAP=<fps>`가 항상 우선합니다(`VRR_CAP=0`은 상한 비활성화). 지정되지 않으면 `kscreen-doctor`(KDE Plasma 6 활성 `*` 모드 또는 구형 `Hz`), `wlr-randr` 또는 `xrandr`로 활성 디스플레이 주사율을 조회하여 기본 1:1로 적용합니다(240 Hz에서 `240 FPS`). 선택적 `-6%` VRR 안전 여유(`hz * 94 / 100`, 예: 240 Hz에서 `225 FPS`)를 원하면 `VRR_MINUS_MARGIN=1`을 활성화하세요. Gamescope 세션에서는 `VRR_CAP`이 명시되지 않는 한 DXVK/VKD3D 상한을 생략합니다.
5. **상호 배제 안전장치 및 스마트 기본값 (`v2.7.0`):**
   - **FSR 4 / OptiScaler + vkBasalt:** `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` 또는 `USE_OPTISCALER=1`이 활성화될 때마다 `ENABLE_VKBASALT=0`을 강제합니다(이중 선명화 및 HDR10 클리핑 방지).
   - **MLFG + 저지연 / VRR 상한:** `MLFG=1` (`USE_MLFG=1`)은 `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`을 내보내고 `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`를 해제하며 AMD RDNA 3에서 `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`를 내보냅니다. `USE_MLFG=0`이고 VRR 상한이 활성화되어 있으면 `DXVK_FRAME_PACE=low-latency-vrr`를 내보냅니다.
   - **공유 선언적 레지스트리 및 3계층 자가 무효화 캐시:** 공통 GPU PCI ID, 안티치트 AppID, 폐기/관리 대상 Proton 변수 목록, vkBasalt 프리셋 이름 및 AppID별 가드는 `share/rules.json`(실패 개방 인라인 폴백 포함)에 저장됩니다. `steam-auto-detect`는 3계층 자가 무효화 캐시(`hw.env`, `audio.env`, `app-<APPID>.env`)를 유지하며 `SAP_NO_CACHE=1`로 언제든 우회할 수 있습니다.
   - **드라이버 수준 AMD RADV 기본값 (`competitive-anticheat` 포함 모든 클래스에 안전):** RDNA 4 / Mesa 27에서 기본값은 `USE_TRANSFER_QUEUE=0`입니다(RDNA 3 비-UE·비-Godot·비가드 타이틀은 `1`; `TRANSFER_QUEUE=1`로 옵트인하면 `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` 적용). `USE_NATIVE_ANTILAG=1`(AMD에서 `USE_MLFG=0`일 때 Mesa 26.3+/27.0 네이티브 `VK_AMD_anti_lag` 및 `ENABLE_LAYER_MESA_ANTI_LAG=0`), `USE_VK_VIDEO_DECODE=1`(AMD에서 중복 제거된 `RADV_EXPERIMENTAL=video_decode`). 실험적 RDNA 4 컴퓨트 플래그(`hic,bfloat16,msrtss`)는 GPU 행(hang) 방지를 위해 `RADV_EXP_COMPUTE=1`로 옵트인할 때만 켜집니다.
   - **Ultra Bleeding-Edge 기본값 (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** 비안티치트 Proton 타이틀(`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, 가드 대상 제외)에서 기본 활성화되어 `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1`(`VKD3D_LOW_LATENCY_OFFSET=150` 일반 / `200` 경쟁 게임), RDNA 4에서 `PROTON_FSR4_UPGRADE=1`(RDNA 3 Proton-CachyOS에서는 `PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1`), 선택적 `PROTON_FSR4_MODEL`/`FSR4_MODEL`(`fp8`, `int8`, `int8_lite`, `int8_rdna2`, `#364`에 따라 RDNA 3에서 충돌하는 `wmma_rdna3_workaround` 자동 제거), 헤드폰 PipeWire 싱크에서 `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` 자동 적용, AMD에서 `PROTON_NATIVE_AGS=1`, `PROTON_USE_WOW64=1`(`wow64`), 그리고 `WAYLANDDRV_RAWINPUT=1`(`USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0`, Steam Controller 모드 `off`일 때**만**)을 내보냅니다. `competitive-anticheat`, `AppID 594650`, 네이티브 Linux 게임에서는 강제 차단(`=0`)됩니다. Vulkan 1.3 미만 구형 비-AC GPU에서는 `PROTON_DXVK_SAREK=1`(`dxvksarek`)을 자동 선택합니다. THE FINALS(`2073850`)에는 Proton-CachyOS `11.0-20261203`/`20261204`용 버전 인식 XWayland 가드(`#369`)가 포함됩니다.
   - **Reflex -> Anti-Lag 2 레이어 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** RDNA 4(업스트림 `Korthos-Software/low_latency_layer#39`) 및 `PROTON_VKD3D_LOWLATENCY=1` 활성 시 기본 비활성화(`LOW_LATENCY_LAYER=0`)됩니다. 안전하게 동작하는 구형 AMD 비안티치트 타이틀(`sl.reflex.dll`, `sl.interposer.dll`, `nvngx_dlss*.dll` 포함)에서만 자동 활성화되며, `MLFG=1`, `competitive-anticheat`, 네이티브 Linux에서는 강제 차단됩니다.
   - **Auto-OptiScaler (AMD RDNA 3/4 `legacy-upscaler`에서 `AUTO_OPTISCALER=1`):** 네이티브 FSR 3.1+ 없이 DLSS/XeSS/FSR 2 DLL을 포함한 AMD RDNA 3/4 비안티치트 Proton 타이틀에서 `USE_OPTISCALER=1`(`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`)을 자동 활성화하고, 스왑체인 충돌을 막기 위해 `USE_AFMF=1`(`DISABLE_AFMF=1`)을 상호 배제합니다. `competitive-anticheat`, `AppID 594650`, `2483190`, `548430`, 네이티브 Linux에서는 잠금 해제 불가로 꺼지며 `OPTISCALER=0`, `USE_OPTISCALER=0`, `CONSERVATIVE=1`로 언제든 옵트아웃할 수 있습니다.
   - **Unreal Engine 4/5 및 RDNA 4 컴퓨트 링 안정성 가드 (`AUTO_ENGINE_UE=1`):** UE4/UE5 구조를 감지해 명시적 요청이 없는 한 AMD RADV에서 `USE_TRANSFER_QUEUE=0`과 `USE_BLEEDING_EDGE=0`을 기본 적용합니다(`PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam`, 안전한 `VKD3D_CONFIG` 유지). Forza Horizon 6(`2483190`)와 Deep Rock Galactic(`548430`)에는 전용 RDNA 4 행 방지 가드를 적용합니다.
   - **저지연 우선 프레임 생성 (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` 기본):** DX11/DX12 저지연 페이싱(`PROTON_DXVK_LOWLATENCY=1`, `PROTON_VKD3D_LOWLATENCY=1`)을 유지하기 위해 `MLFG`와 사용자 공간 `afmf-linux`(`VK_LAYER_AFMF`, `enable_environment: {"AFMF_ENABLE": "1"}`)는 기본 비활성 상태입니다. 비안티치트·비-VR 타이틀에서 `AFMF=1`/`USE_AFMF=1`을 명시적으로 옵트인하면 `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`(Gamescope에서는 `AFMF_GAMESCOPE=1`)를 내보내고 `PROTON_VKD3D_LOWLATENCY`를 비활성화하며 `DXVK_FRAME_RATE`/`VKD3D_FRAME_RATE`를 `floor(VRR_CAP / 2)`(예: 240 Hz VRR에서 기본 `120 FPS`)로 절반 제한합니다. `competitive-anticheat`, `AppID 594650`, `vr`, `vr-run`에서는 `DISABLE_AFMF=1`이 강제 잠금됩니다.
   - **명시적 `=0` 옵트아웃, `CONSERVATIVE=1` 및 프로파일 상속:** 단축키(`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) 또는 `.env` 키(`USE_*=0`)로 스마트 기본값을 덮어쓸 수 있으며, `CONSERVATIVE=1`(`USE_CONSERVATIVE=1`)로 모든 실험적 기본값을 한 번에 끕니다. 구형 `.env`에 없는 새 키는 현재 기본값을 자동 상속합니다.
   - **네이티브 Wayland 오버레이 및 PipeWire 세션 라우팅:** `$XDG_CONFIG_HOME/environment.d/*.conf`에서 안전한 세션 키를 우선순위(`Caller Env > Per-Game .env > environment.d > Smart Defaults`)에 따라 로드하며, 공식 Steam 런처 안에서 네이티브 `winewayland.drv` + PipeWire(`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) 및 동적 `PROTON_DISCORD_BRIDGE=1`(Discord/Vesktop/Equibop IPC 소켓 감지 시; `SAP_DISCORD_IPC=0|1`로 제어)을 유지합니다. 상속된 `MESA_SHADER_CACHE_MAX_SIZE`를 보존하고(미설정 시에만 `16G`), 기본으로 `LD_PRELOAD`를 깨끗하게 유지합니다(`KEEP_OVERLAY=1` 유지, `NO_OVERLAY=1` 비활성화).
   - **무개입 무음 실행 및 XWayland SDL 격리:** 기본값은 `NO_GUI=1`로 `kdialog`/`zenity` 창 없이 즉시 실행합니다(`FORCE_GUI=1` 또는 `steam-auto-run --configure <APPID>`로 표시). `USE_XWAYLAND=1` 시 `SDL_VIDEODRIVER=x11`과 `SDL_VIDEO_DRIVER=x11`을 모두 명시적으로 내보내 Wayland 누수를 차단합니다.
   - **Hunt: Showdown 1896 (`AppID 594650`) 호환성 가드:** `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0`, `USE_NET_OPT=1`을 강제합니다. 자체 CrySpatial 바이노럴 오디오를 제공하므로 3D 공간 오디오 주입은 `0`을 유지합니다. `vkBasalt` `SHARPEN=1`은 옵트인으로 사용할 수 있으나 Crytek/EAC 인젝션 오버레이 제한 주의사항을 숙지해야 합니다. `steam-auto-run --doctor`와 `steam-auto-ui`는 `config/config.vdf`의 `CompatToolMapping`을 확인하여 미설정 또는 `proton-cachyos*`일 경우 Valve `Proton 11.0-2`나 `Proton Hotfix`를 권장합니다.
   - **Steam Controller 2026 & Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):** `auto`(기본값)는 `/sys/bus/usb/devices/*` 및 `/sys/class/hidraw/*`(BLE 포함)에서 Valve 2026 하드웨어(`28de:{1302,1303,1304,1305,1005,1007}`)를 감지해 Wayland에서는 `wayland-hdr`(X11에서는 `xwayland`)를 선택합니다. `wayland-hdr`는 네이티브 `winewayland.drv` + OLED HDR10(`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`, `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0`, `sdlinput` 제외)을 유지하고 백그라운드 감시자가 `steam steam://forceinputappid/<APPID>` 적용 및 `udevadm` 절전/재연결 재적용을 수행하며 종료 시 통합 `EXIT`/`INT`/`TERM` 트랩에서 데스크톱 레이아웃(`steam://forceinputappid/413080` -> `0`)을 복원합니다.
   - **모던 DX12 + Safe DX12:** `USE_SAFEDX12=0`일 때 AMD에서 `PROTON_NATIVE_AGS=1`과 `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`를 내보냅니다(`SAFEDX12=1`일 때는 `VKD3D_CONFIG=dxr12`만 설정하고 `vkd3dbindlesstb` 생략).
6. **Compat 토큰 매핑 및 폐기 변수 정리:** 관리 대상 기능은 기존 사용자 값을 덮어쓰지 않고 `PROTON_ADD_CONFIG`와 `STEAM_COMPAT_CONFIG` 양쪽에 추가됩니다: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. `share/rules.json`의 `retired_proton_vars`에 등재된 폐기된 Proton/Wine 환경 변수는 실행 시 자동 제거되며 `steam-auto-sync --sanitize`에서도 정리됩니다.
7. **자동 KDE Plasma 6 HDR (Wayland 기본 `AUTO_HDR_SWITCH=1`):** Gamescope 및 XWayland 외부에서 `kscreen-doctor`를 사용할 수 있고 `DXVK_HDR=1`(또는 `USE_HDR=1`)이면 자동 활성화됩니다. `kscreen-doctor -o`로 기본 출력을 확인해 이미 HDR이면 무깜빡임 no-op을 수행하고, 꺼져 있으면 실행 전 HDR을 켠 뒤 종료 시 `EXIT`/`INT`/`TERM` 트랩으로 SDR을 복원합니다. `AUTO_HDR_SWITCH=0` 또는 `DXVK_NO_HDR=1`로 끌 수 있습니다.
8. **무음 프레임타임 벤치마킹 (`BENCH=1`):** MangoHud를 숨김 CSV 모드(`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`)로 실행하고 종료 시 프레임타임을 파싱하여 `Avg FPS`, `1% Low FPS`, `P99 (ms)`를 `~/.config/steam-auto-profiler/benchmarks/<APPID>.json`에 기록한 뒤 임시 CSV를 삭제합니다.
9. **3단계 에스컬레이션 자가 복구 충돌 복구:** `60s` 미만의 0이 아닌 종료(`SAP_CRASH_THRESHOLD_SEC`로 변경 가능, UE4 `CrashReportClient.exe` 지연 포함), 커널 `amdgpu` GPU 행/링 타임아웃(`journalctl`), Wine/Proton 세그폴트(`coredumpctl`), `CrashReportClient`/`VkResult`/`EXCEPTION_ACCESS_VIOLATION` 시그니처(래퍼가 `exit_code=0`을 반환해도 감지)를 자동으로 포착하고 AppID별로 단계적 복구를 수행합니다:
   - **실패 1 -> Stage 1 (`SAFE_LAYERS`):** 실험적 기능(`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`)이 켜져 있었다면 모두 `=0`으로 저장하고, 해당 게임의 Steam 셰이더 캐시(`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`)를 삭제한 뒤 `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`에 `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS`를 기록합니다. 6개 플래그가 이미 모두 `0`이면 Stage 1을 건너뛰고 즉시 Stage 2로 이동합니다.
   - **실패 2 -> Stage 2 (`CONSERVATIVE_XWAYLAND`):** `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0`, `RADV_PERFTEST=sam`으로 에스컬레이션합니다(`RECOVERY_STAGE=2`).
   - **실패 3+ -> Stage 3 (`SAFE_BASELINE`):** `USE_SAFE_BASELINE=1`을 저장하고 선택적 Proton/DXVK/VKD3D 오버라이드를 최소한의 깨끗한 Proton 기본값으로 축소합니다(`RECOVERY_STAGE=3`).
   - 정상 세션(`>= 120s`, `exit_code=0`, 충돌 시그널 없음) 이후 연속 충돌 카운터는 자동 초기화되지만 성공을 만든 `.env` 복구 오버라이드는 **유지**됩니다. 복구 상태 파일은 Proton 또는 Mesa 업그레이드 시 혹은 30일 경과 시 자동 만료되어 `recovery-archive/`로 보관됩니다. 둘 다 지우려면 `steam-auto-run --reset <APPID>`(또는 `steam-auto-ui`의 **Reset Profile**)를 사용하세요. Steam Controller 2026 데스크톱 레이아웃 복원(`413080` -> `0`)은 충돌 시에도 `EXIT` 트랩에서 무조건 실행됩니다.
10. **스케줄러 및 네트워크 수명 주기:** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun`(`ananicy-cpp.service`가 비활성일 때만) -> 직접 실행 순으로 실행하며 선택적으로 `PRIME=1` (`prime-run`)을 지원합니다. `USE_NET_OPT=1`이면 `steam-net-boost`가 정적 root CAKE 및 HTB + leaf CAKE 계층을 유지하면서 `flock` 기반 참조 카운트 `on`/`off`를 수행합니다.

---

## 통합 제어 센터 (`steam-auto-ui`)

데스크톱 앱 메뉴, `steam-auto-run --ui` 또는 터미널에서 직접 `steam-auto-ui`를 실행하세요:

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) 또는 curses TUI 자동 감지
steam-auto-ui --gui           # 네이티브 Qt6 GUI 창 강제 실행
steam-auto-ui --tui           # 표준 라이브러리 curses TUI 강제 실행 (SSH에서 동작)
steam-auto-ui --lang ko       # 명시적 UI 언어로 실행 (27개 언어 지원)
steam-auto-ui --check         # 헤드리스 자가 점검 실행 (JSON 진단 출력)
```

`steam-auto-ui`는 `LC_ALL` / `LC_MESSAGES` / `LANG`에서 시스템 로케일을 자동 감지하며, Qt6 GUI의 실시간 언어 선택 드롭다운(`curses` TUI에서는 `L` 단축키)을 통해 재시작 없이 27개 모든 언어 간에 즉시 전환할 수 있습니다.

### 5개의 동기화된 보기

1. **게임 및 프로파일:** Steam 타이틀 및 읽기 전용 비-Steam `shortcuts.vdf` 항목의 필터링 가능한 테이블(`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), 업스케일러 SDK 배지(`AUTO_UPSCALER_INFO`), 18개 프로파일 컨트롤 전체(`AFMF Frame Generation (afmf-linux)` 잠금/툴팁, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper`, 4모드 `Steam Controller 2026 / Puck Routing` 선택기 포함) + `VRR_CAP`의 스마트 기본값 사전 채움과 실시간 상호 배제 검증, 5개 빠른 프리셋(`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), 디스크 기록 없이 메모리 상 `steam-auto-run --dry-run` 결과와 `Guard:` 알림을 보여 주는 **Resolved Effective Env** 미리 보기 패널, `Dry-Run Preview`, `Benchmarks` 바로가기 및 `Reset Profile`.
2. **시스템 및 텔레메트리:** `steam-auto-run --doctor` 논블로킹 실시간 출력, `scxctl get` / `sched_ext` 상태, 설치된 스택 버전(`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), 셰이더 캐시 사용량(`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), `/var/log/pacman.log` git/AUR 다운그레이드 경고, GPU VRAM/사용률/온도, `tc -s qdisc` LAN(`10:`) 대 WAN(`20:`/root) 처리량 및 `av_delay`, `vr-mode status`.
3. **라이브러리 동기화:** 실시간 Steam 실행 상태 보호 배너와 `--report`, `--sanitize --dry-run`, `--sanitize`(Steam 실행 중 차단), `--migrate-cachy-run` 원클릭 실행.
4. **로그 및 복구:** `last-launch.log` 및 `last-<APPID>.log` 탐색, `crash_hint` 경고 확인, 원클릭 안전 모드 적용(`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **벤치마크:** `BENCH=1` 프레임타임 측정 결과의 필터링 가능한 나란히 비교 테이블(`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## VR 오케스트레이션 (`vr-run`)

VR 타이틀의 Steam **속성 > 일반 > 시작 옵션**을 다음으로 설정하세요:

```text
vr-run %command%
```

- 상속된 평면 화면용 오버라이드(`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`)를 제거하고 `DISABLE_AFMF=1`을 명시적으로 내보냅니다.
- `MESA_VK_DEVICE_SELECT`로 VRAM이 가장 큰 외장 GPU를 자동 선택하며 AMD GPU에서는 `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`을 설정합니다.
- WiVRn 및 xrizer OpenXR/OpenVR 경로(`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`)를 동적으로 탐색하고, 명시적인 사용자 설정을 덮어쓰지 않고 `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW`, `LD_LIBRARY_PATH`를 구성합니다.
- `vr-mode`가 설치된 경우 `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions`에서(`flock` 사용) `vr-mode on` / `vr-mode off`를 참조 카운트 관리합니다(`VR_AUTO_MODE=0`으로 비활성화).
- 동일한 `ananicy-cpp` 인식 스케줄러 체인(`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> 직접 `exec`)을 통해 실행합니다.
- 언제든 `vr-run --dry-run`으로 해석된 환경 변수를 미리 확인할 수 있으며, 진단 번들은 `steam-auto-run --export-diag --vr`로 생성합니다.

`steam-auto-run`은 SteamVR(`250820`) 및 `-vr`/`--vr` 실행을 자동으로 우회하며, `steam-auto-sync`는 VR 타이틀에 `vr-run %command%`를 자동 할당하고 유지합니다.

---

## Steam 라이브러리 동기화 (`steam-auto-sync`)

`localconfig.vdf`에 기록하기 전에 Steam을 완전히 종료하세요:

```bash
steam-auto-sync --report              # 라이브러리 + shortcuts.vdf 읽기 전용 감사
steam-auto-sync --print-library-paths # 감지된 모든 Steam 라이브러리 경로 표시
steam-auto-sync --dry-run             # 변경 사항 미리 보기
steam-auto-sync                       # steam-auto-run / vr-run 주입
steam-auto-sync --sanitize --dry-run  # 구형 플래그 정리 미리 보기
steam-auto-sync --sanitize            # 지저분한/고아 플래그 및 폐기 변수 정리 (별칭: --clean)
steam-auto-sync --migrate-cachy-run   # 구형 cachy-run 프로파일 마이그레이션
steam-auto-sync --remove              # steam-auto-run 래퍼 제거
```

- 타임스탬프 백업 `localconfig.vdf.bak.*`는 `--keep-backups N`으로 자동 정리됩니다(기본값 `10`, `0`은 모두 유지).
- 특정 AppID를 제외하려면 `~/.config/steam-auto-profiler/ignore_appids.txt`에 한 줄씩 나열하세요(`#` 주석 허용).
- systemd 자동 동기화 감시기(`./install.sh --with-auto-sync` 또는 `steam-auto-sync --install-systemd`)는 Steam 매니페스트 변경 시 `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`을 실행합니다.

---

## Proton-CachyOS SLR 업데이터 (`steam-auto-proton-update`)

`steam-auto-proton-update`는 Proton-CachyOS SLR 빌드 업데이트와 툴체인 채널 전환을 자동화합니다:

```bash
steam-auto-proton-update --toolchain gcc          # 기본 GCC 빌드 업데이트
steam-auto-proton-update --toolchain llvm         # 실험적 LLVM (-llvm) 빌드 업데이트
steam-auto-proton-update --set-toolchain llvm     # proton-updater.conf에 영구 저장
steam-auto-proton-update --audit-contract         # 런타임 호환성 계약 점검
```

`./install.sh --with-proton-updater`로 일일 타이머(`steam-auto-proton-update.timer`)를 활성화할 수 있습니다.

---

## CLI 및 프로파일 레퍼런스

### 명령어

| 용도 | 명령어 |
| --- | --- |
| 시스템 준비 상태 감사 | `steam-auto-run --doctor [--clean-stale]` (별칭 `--check-system`) |
| 진단 번들 내보내기 | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input 레이아웃 재적용 | `steam-auto-run --reapply-input <APPID\|0>` |
| 제어 센터 실행 (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` 또는 `steam-auto-run --ui` |
| 게임 검사 (사람이 읽기 쉬운 형식) | `steam-auto-run --inspect APPID` |
| 게임 검사 (JSON) | `steam-auto-detect --inspect --json APPID` |
| 프로파일 대화형 재구성 | `steam-auto-run --configure APPID` |
| 해석된 실행 환경 미리 보기 | `steam-auto-run --dry-run [--json] APPID` |
| 저장된 프로파일 초기화 | `steam-auto-run --reset APPID` |
| 저장된 프로파일 목록 표시 | `steam-auto-run --list-profiles` |
| 최근 실행 로그 보기 | `steam-auto-run --last-log [APPID]` |
| VR 실행 환경 미리 보기 | `vr-run --dry-run` |
| Mesa/Steam 셰이더 캐시 정리 | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS 업데이트/점검 | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain MODE] [--audit-contract]` |
| 네트워크 도우미 확인 (읽기 전용) | `steam-net-boost status [IFACE]` |

### 저장된 `.env` 프로파일 키 및 환경 변수 오버라이드

프로파일 파일은 `~/.config/steam-auto-profiler/profiles/<APPID>.env`에 위치하며 허용 목록 기반 `KEY=VALUE` 형식만 수락합니다(셸 명령 치환 및 알 수 없는 키는 안전하게 무시됩니다):

| `.env` 키 | 환경 변수 오버라이드 | 효과 |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | 네이티브 Wine Wayland 대신 XWayland 강제 |
| `USE_FSR4=0` | `FSR4=0` | 드라이버 수준 FSR 4 업그레이드 비활성화 (기본값 `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | 선택형 프레임 생성 (최저 지연 기본값 `0`). 활성 시 `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF 및 VRR 상한 비활성화 |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | 선택형 `VK_LAYER_AFMF` 프레임 생성 (기본값 `0`). 활성 시 `PROTON_VKD3D_LOWLATENCY` 비활성화 및 VRR 절반 상한 적용; `MLFG=1`과 상호 배제; 안티치트 / `594650` / VR에서 강제 차단 |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler 브리지 (AMD RDNA 3/4 `legacy-upscaler` 자동 `1`, `competitive-anticheat` 차단) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | vkBasalt 선명화 활성화 (FSR 4/OptiScaler 활성 시 비활성화; `594650`에서는 Crytek/EAC 주의사항과 함께 옵트인 가능) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | vkBasalt 프리셋 선택 (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | 실험적 `VKD3D_CONFIG` 플래그와 `vkd3dbindlesstb` 토큰 생략 |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost`를 통한 세션 네트워크 QoS 활성화 |
| `USE_SDL=1` | `SDL=1` | 네이티브 SDL / Steam Input 에뮬레이션 선호 |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam 오버레이 `LD_PRELOAD` 유지 |
| `USE_CEF_FIX=1` | `CEF=1` | CEF 런처용 `--in-process-gpu` 추가 |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | 레거시 타이틀용 NTSync 비활성화 |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | 창 관리자 장식 비활성화 |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | 사용자 지정 DXVK/VKD3D 프레임 상한 (`0`은 상한 비활성화) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | 모니터 주사율 대비 `-6%` 여유 적용 (예: 240 Hz에서 `225 FPS`) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland에서 단축키 억제 허용 (기본값 `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` 옵트아웃) | 실행 시 KDE Plasma 6 HDR 자동 활성화 및 종료 시 SDR 복원 (Wayland 기본값 `1`) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA 큐 `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (RDNA 4 / Mesa 27 기본 `0`, RDNA 3 비-UE/비-Godot `1`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 네이티브 RADV `VK_AMD_anti_lag` (`ENABLE_LAYER_MESA_ANTI_LAG=0`, AMD 기본 `1`) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` (RDNA 4 / `#39` 및 `PROTON_VKD3D_LOWLATENCY=1` 시 기본 `0`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan 비디오 디코드 (`RADV_EXPERIMENTAL=video_decode`, AMD 기본 `1`) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput 스택 (비안티치트 Proton 기본 `1`) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | 실험적 RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` 옵트인 (GPU 행 방지 기본 `0`) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 헤드폰 전용 3D 공간 오디오 (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, `spatialsound` 토큰). 스피커 및 `594650` CrySpatial은 `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | 기존 `ALSOFT_CONF`/`~/.alsoftrc`를 덮어쓰지 않는 선택형 OpenAL Soft HRTF (기본 `0`, `ALSOFT_DRIVERS=pipewire` 유지) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 페이싱 오프셋 (µs, 기본 일반 `150` / 경쟁 게임 `200`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | 기존 항목을 보존하며 `DXVK_CONFIG`에 병합되는 선택적 부호 있는 µs 오프셋 (`dxvk.lowLatencyOffset`) |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG`에 병합되는 선택적 `dxvk.lowLatencyAllowCpuFramesOverlap` 설정 |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | 명시적 FSR 4 모델 선택 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`; RDNA 3 `wmma_rdna3_workaround` 충돌 억제, `#364`) |
| — | `SAP_NO_CACHE=1` | `steam-auto-detect` / `steam-auto-run` 3계층 자가 무효화 캐시 우회 |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | 모든 실험적 기본값을 비활성화하는 마스터 옵트아웃 |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck 라우팅 (`28de:{1302,1303,1304,1305,1005,1007}`; `wayland-hdr`는 Wayland+HDR + `forceinputappid` & 재연결 감시 유지) |
| — | `BENCH=1`, `BENCH_DURATION=60` | 무음 MangoHud CSV 벤치마크 실행 및 JSON 요약 저장 |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | 기본값 무음 실행 (`NO_GUI=1`); 체크리스트는 `FORCE_GUI=1` 또는 `NO_GUI=0` |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG HUD 표시 변수 내보내기 |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` 추가 / `prime-run`으로 래핑 |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic AppID 확인 |

### 헤드폰 전용 3D 공간 오디오 및 PipeWire 가상 싱크

- **정책:** `steam-auto-profiler`는 헤드폰/헤드셋 싱크에**만** Proton-CachyOS Steam Audio(`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, `spatialsound` 토큰)를 활성화하며 스피커 싱크는 `0`으로 유지합니다.
- **가상 PEQ / 필터 체인 태깅:** `winepipewire.drv`는 PipeWire 노드에서 `device.form-factor`를 직접 읽습니다. 가상 헤드폰 싱크의 `capture.props`에 다음 표준 메타데이터를 추가하고 `systemctl --user restart pipewire pipewire-pulse wireplumber`를 실행하세요:
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  생략하더라도 `steam-auto-detect`가 하위 대상(`target.object`, `node.link-group`, `pw-dump`, `pw-link -l`)을 추적하고 `steam-auto-run --doctor`가 `[INFO]` 힌트를 표시합니다.
- **이중 HRTF 방지:** Steam Audio / Windows Sonic 위에 외부 PipeWire SOFA 공간화기를 겹치지 마시고, 자체 바이노럴 오디오 게임(예: `594650` CrySpatial)에서는 `USE_SPATIAL_SOUND=0`을 유지하세요. 파라메트릭 EQ(PEQ)는 HRTF와 충돌하지 않으므로 계속 활성 상태를 유지합니다.

---

## Lutris, Heroic, Faugus 및 UMU

- **Lutris:** 고급 옵션을 켜고 `proton-cachyos-slr`(또는 사용 중인 Proton 빌드)를 선택한 뒤 Lutris 런타임을 끄고 시스템 라이브러리를 우선 사용하도록 설정하며 명령 접두사를 `steam-auto-run`으로 지정하세요.
- **Heroic / Faugus:** `proton-cachyos-slr`를 선택하고 래퍼/명령 접두사로 `steam-auto-run`을 추가하세요.
- **UMU / Protonfixes:** 필요 시 `PROTON_VERB=waitforexitandrun` 및 `GAMEID=umu-<appid>`를 내보내세요.

---

## 문제 해결

- **Wayland 또는 DX12에서 빠른 충돌 발생:** `steam-auto-ui`의 **로그 및 복구**를 열거나(`steam-auto-run --last-log APPID` 실행) 안전 모드(`USE_XWAYLAND=1`, `USE_SAFEDX12=1`)를 적용하거나 `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`로 실행하세요.
- **안티치트 타이틀 실행 실패:** `proton-cachyos-slr`(Steam Linux Runtime)를 사용하고 `steam-auto-run --doctor`로 EAC v2, `/dev/ntsync`, `vm.max_map_count`를 점검하세요.
- **Steam이 시작 옵션을 되돌림:** `steam-auto-sync` 또는 `steam-auto-sync --sanitize`를 실행하기 전에 Steam을 완전히 종료하세요.
- **Wayland에서의 Steam 오버레이:** 기본으로 `LD_PRELOAD`를 깨끗하게 유지합니다. 네이티브 Wayland에서 오버레이를 유지하려면 게임별로 `KEEP_OVERLAY=1`을 설정하세요(`XWAYLAND=1`은 수동 폴백 전용). Overwatch 2의 Battle.net 같은 다단계 런처에서 정상 `SIGTERM`(`exit_code=143`) 종료는 잘못된 안전 모드 잠금을 유발하지 않습니다.
- **잘못되었거나 누락된 VRR 상한:** `VRR_CAP=<fps>`를 명시적으로 지정하거나 `VRR_CAP=0`으로 비활성화하고, `-6%` 여유가 필요하면 `VRR_MINUS_MARGIN=1`을 설정하세요. Gamescope에서는 명시적 `VRR_CAP`만 DXVK/VKD3D 상한을 내보냅니다.
- **네트워크 QoS 점검:** `steam-net-boost status`(비권한 읽기 전용)를 실행하세요. 자동 세션 QoS를 원하면 `./install.sh --with-net-boost`로 root 도우미를 설치하세요.
- **진단 번들 수집:** 문제 보고 시 `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]`로 환경과 로그를 한 번에 묶어 내보낼 수 있습니다.

---

내부 설계는 [ARCHITECTURE.md](../../ARCHITECTURE.md), 진단된 해결책은 [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md), 자주 묻는 질문은 [FAQ.md](../../FAQ.md), 공식 영문 가이드는 [English User Guide](../../USER_GUIDE.md), 27개 언어 가이드 목록은 [i18n Index](../README.md)를 참고하세요.
