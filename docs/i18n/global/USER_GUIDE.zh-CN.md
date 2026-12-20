# Steam Auto-Profiler 用户指南

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

本指南涵盖 **Steam Auto-Profiler v2.7.0** 的完整安装、官方 Steam 启动器内零干预静默平面屏幕与 VR 启动编排、原生 Wayland + PipeWire 会话集成、`steam-auto-ui` 控制中心、游戏库同步（`localconfig.vdf`）、基准测试、Steam Controller 2026 Wayland+HDR 路由、低延迟优先默认值（可选 `MLFG=1` / `AFMF=1` 帧生成）、声明式规则注册表 `share/rules.json`、3 层自失效缓存（`SAP_NO_CACHE=1`）、仅限耳机 3D 空间音频、RDNA 4 稳定性护栏、调优去噪 `dls:cas` `vkBasalt` 预设、Proton-CachyOS `-llvm` 工具链通道、`--dry-run --json`、`--export-diag`、`--doctor --clean-stale`、Auto-OptiScaler、KDE Plasma 6 自动 HDR、带自动过期的 3 阶段智能崩溃自愈、Mesa 着色器缓存自动清理、`CONSERVATIVE=1` 总开关以及故障排查流程。

Steam Auto-Profiler 是一款面向 Linux 的轻量级 Bash/Python 启动器与控制中心：它会检测 Steam AppID（或非 Steam 快捷方式），应用带有严格驱动/超分辨率/反作弊保护护栏的上下文配置文件，然后启动原有游戏命令。它绝不捆绑或注入第三方 Proton 运行时。

---

## 系统要求

- Linux 桌面会话（KDE Plasma 6 / Wayland、GNOME、wlroots 或 X11）、Bash 5+、Python 3.10+、Steam 及标准核心工具。
- 可选原生控制中心 GUI：`PyQt6` 或 `PySide6`（未安装时自动回退至零依赖的 Python 标准库 `curses` TUI）。
- 可选启动前检查清单弹窗：`kdialog` 或 `zenity`。
- 可选静默帧时间（frametime）基准测试：`mangohud`。
- 可选会话级网络助手：`tc`、`ip` 与 `ethtool`（仅在执行 `--with-net-boost` 安装时需要 `sudo`）。

---

## 安装与更新

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` 会将全部八个可执行文件（`steam-auto-run`、`steam-auto-detect`、`steam-auto-sync`、`steam-net-boost`、`vr-run`、`steam-auto-ui`、`steam-auto-clean-shaders` 与 `steam-auto-proton-update`）复制到 `~/.local/bin`，将共享声明式规则文件 `share/rules.json` 安装至 `~/.local/share/steam-auto-profiler/rules.json`，安装桌面入口（`~/.local/share/applications/steam-auto-profiler.desktop`），创建 `~/.config/steam-auto-profiler/profiles`，并添加全部六款去噪 `dls:cas` vkBasalt 预设（含 `sharp-taa.conf` 在内的 `sharp-taa`、`competitive`、`standard`、`vivid`、`shooter`、`oled-clean`，默认 `depthCapture = off`、`enableOnLaunch = True`、`VKBASALT_TOGGLE_KEY=Pause`）。请确保 `~/.local/bin` 已加入 `PATH`。

安装脚本的可选参数可以组合使用：

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`：安装 `/usr/local/bin/steam-net-boost`（以及其他脚本的系统级副本）、`/usr/local/share/steam-auto-profiler/rules.json`，并为 `steam-net-boost` 配置最小权限免密 `sudoers` 规则。
- `--compat-cachy-run`：移除陈旧的 `/usr/local/bin/cachy-run.bak` 并安装转发至 `steam-auto-run` 的 `/usr/local/bin/cachy-run` 兼容垫片。
- `--with-auto-sync`（`--enable-auto-sync`）：为所有已发现的 Steam 游戏库安装并启用 systemd 用户监视器 `steam-auto-profiler-sync.path` 及对应的 oneshot 服务。
- `--with-proton-updater`：安装并启用面向 Proton-CachyOS SLR（`gcc` 或 `--toolchain llvm` 构建）的 systemd 用户每日更新定时器 `steam-auto-proton-update.timer`。
- `--with-steam-controller`：为 Steam Controller 2026（`Triton`/`Proteus`）及 Wireless Steam Puck（`28de:{1302,1303,1304,1305,1005,1007}`）安装 `/etc/udev/rules.d/61-steam-controller-2026.rules`，配置统一的 `ACTION!="remove"`、`uaccess`/`uucp` `usb` + `hidraw` + `ttyACM*` 固件权限、`ID_MM_DEVICE_IGNORE=1`（忽略 `ModemManager`）以及低延迟禁用 USB 选择性挂起（`power/control=on`、`power/autosuspend=-1`）。
- `--with-mesa-hook`：安装 `/usr/local/bin/steam-auto-clean-shaders` 及 `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`，在 `mesa`、`mesa-git`、`lib32-mesa`、`lib32-mesa-git` 升级（`Upgrade`）时自动清理过期着色器缓存。
- `--with-completions`：将全部八个命令的 `bash`、`zsh`、`fish` 补全安装到 XDG 用户补全目录（搭配 `--system` 时安装到 `/usr/share/...`）。
- `--with-man`：将全部八个命令的 `man(1)` 手册页安装到 `~/.local/share/man/man1/`（搭配 `--system` 时安装到 `/usr/share/man/man1/`）。
- `--system`：将可选补全与 man 手册安装到系统 `/usr/share/...` 目录而非用户 XDG 目录。
- `--uninstall`：移除已安装的二进制文件、`rules.json`、桌面入口、可选补全/man 页面、网络助手/sudoers 规则、Steam Controller udev 规则、Mesa pacman 钩子、兼容垫片以及 systemd 用户单元。

更新现有本地仓库：

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

在同步游戏前检查主机就绪状态：

```bash
steam-auto-run --doctor
```

同时清理陈旧缓存与过期恢复状态：

```bash
steam-auto-run --doctor --clean-stale
```

---

## 端到端启动流水线

1. **AppID 解析：** 依次检查 `SteamAppId`、`STEAM_COMPAT_APP_ID`，随后检查 `GAMEID`（为 Lutris/Heroic/UMU 去除 `umu-` 前缀）。
2. **游戏库与快捷方式发现：** `steam-auto-detect` 搜索 Steam 根目录及 `libraryfolders.vdf` 中的辅助库，读取 `appmanifest_<APPID>.acf`，或以只读方式回退解析二进制 `userdata/*/config/shortcuts.vdf`，随后执行单次 `find` 扫描，最深 10 层（跳过 `screenshots`、`saves`、`logs`、`shadercache`、`workshop`、`movies`、`videos`、`localization`）。
3. **五级分类优先级：**
   - **1. `competitive-anticheat`：** 已知竞技游戏 AppID 或检测到反作弊运行时（EAC、BattlEye、Ricochet、ACE、GameGuard、XIGNCODE 等）。禁用 OptiScaler、MLFG、vkBasalt 与异步 DXVK；启用低延迟与会话网络 QoS。
   - **2. `vr`：** 检测到 `openvr_api.dll`/`openvr_api.so`、`openxr_loader.dll`/`libopenxr_loader.so*`、`*.vrmanifest`，或快捷方式中的 `vr-run`/`-vr` 标志。导出 `AUTO_IS_VR=1`。
   - **3. `native-fsr4` / `native-fsr`：** 模块化 FidelityFX SDK 3.1+（`amd_fidelityfx_upscaler_*.dll`、`amd_fidelityfx_framegeneration_dx12.dll`、`amdxcffx64.dll`）。启用驱动级 FSR4 升级（`PROTON_FSR4_UPGRADE=1`，在 AMD RDNA 3 上为 `PROTON_FSR4_RDNA3_UPGRADE=1`）。
   - **4. `legacy-upscaler`：** 旧版 DLSS（`nvngx_dlss*.dll`）、XeSS（`libxess*.dll`）、Streamline（`sl.interposer.dll`）或 FSR 2/3.0 DLL。标记 `AUTO_OPTISCALER=1` 并设置 `AUTO_UPSCALER_INFO` 指引。
   - **5. `standard`：** 安全的原生 Wine Wayland + 低延迟 VRR 配置。
4. **VRR 刷新率上限：** 显式指定的 `VRR_CAP=<fps>` 始终优先（`VRR_CAP=0` 禁用限帧）。否则通过 `kscreen-doctor`（KDE Plasma 6 活动 `*` 模式或传统 `Hz`）、`wlr-randr` 或 `xrandr` 探测当前显示器刷新率，默认 1:1 应用（240 Hz 下为 `240 FPS`）。启用 `VRR_MINUS_MARGIN=1` 可应用可选的 `-6%` VRR 安全余量（`hz * 94 / 100`，例如 240 Hz 下为 `225 FPS`）。在 Gamescope 会话中，除非显式设置了 `VRR_CAP`，否则不会导出 DXVK/VKD3D 帧率上限。
5. **互斥保护护栏与智能默认值（`v2.7.0`）：**
   - **FSR 4 / OptiScaler + vkBasalt：** 每当 `PROTON_FSR4_UPGRADE=1`、`PROTON_FSR4_RDNA3_UPGRADE=1` 或 `USE_OPTISCALER=1` 启用时，强制设置 `ENABLE_VKBASALT=0`（防止双重锐化与 HDR10 裁切）。
   - **MLFG + 低延迟 / VRR 限帧：** `MLFG=1`（`USE_MLFG=1`）会导出 `ENABLE_LAYER_MESA_ANTI_LAG=0`、`LOW_LATENCY_LAYER=0`、`LOW_LATENCY_LAYER_REFLEX=0`、`PROTON_DXVK_LOWLATENCY=0`、`PROTON_VKD3D_LOWLATENCY=0`，取消设置 `DXVK_FRAME_RATE`、`VKD3D_FRAME_RATE` 与 `DXVK_FRAME_PACE`，并在 AMD RDNA 3 上导出 `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround`。当 `USE_MLFG=0` 且启用 VRR 限帧时，导出 `DXVK_FRAME_PACE=low-latency-vrr`。
   - **共享声明式注册表与 3 层自失效缓存：** 通用 GPU PCI ID、反作弊 AppID、已废弃/受管 Proton 变量集、vkBasalt 预设名及单游戏护栏统一存放于 `share/rules.json`（含失效安全内联回退）。`steam-auto-detect` 维护 3 层自失效缓存（`hw.env`、`audio.env`、`app-<APPID>.env`），可随时通过 `SAP_NO_CACHE=1` 绕过。
   - **驱动级 AMD RADV 默认值（对包括 `competitive-anticheat` 在内的所有分类安全）：** RDNA 4 / Mesa 27 默认 `USE_TRANSFER_QUEUE=0`（RDNA 3 非 UE/非 Godot/非受保护游戏为 `1`；可选 `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`）；`USE_NATIVE_ANTILAG=1`（AMD 且 `USE_MLFG=0` 时启用 Mesa 26.3+/27.0 原生 `VK_AMD_anti_lag` 并设 `ENABLE_LAYER_MESA_ANTI_LAG=0`）；`USE_VK_VIDEO_DECODE=1`（AMD 去重 `RADV_EXPERIMENTAL=video_decode`）。实验性 RDNA 4 计算标志（`hic,bfloat16,msrtss`）为防止 GPU 挂起，默认关闭，仅通过 `RADV_EXP_COMPUTE=1` 按需开启。
   - **Ultra Bleeding-Edge 默认值（`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`）：** 在非反作弊 Proton 游戏上默认开启，导出 `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`、`VKD3D_FEATURE_LEVEL=12_2`、`VKD3D_SHADER_MODEL=6_8`、`PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1`（`VKD3D_LOW_LATENCY_OFFSET=150` 通用 / `200` 竞技）、RDNA 4 开启 `PROTON_FSR4_UPGRADE=1`（RDNA 3 Proton-CachyOS 开启 `PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1`）、可选 `PROTON_FSR4_MODEL`/`FSR4_MODEL`（`fp8`、`int8`、`int8_lite`、`int8_rdna2`，按 `#364` 自动剔除冲突的 `wmma_rdna3_workaround`）、耳机 PipeWire 输出下自动启用 `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND`、AMD 开启 `PROTON_NATIVE_AGS=1`、`PROTON_USE_WOW64=1`（`wow64`），以及仅在 `USE_XWAYLAND=0`、`GAMESCOPE_SESSION=0` 且 Steam Controller 模式为 `off` 时导出 `WAYLANDDRV_RAWINPUT=1`。在 `competitive-anticheat`、`AppID 594650` 与原生 Linux 游戏中硬性禁用（`=0`）。不支持 Vulkan 1.3 的老旧非反作弊 GPU 自动选择 `PROTON_DXVK_SAREK=1`（`dxvksarek`）。THE FINALS（`2073850`）内置针对 Proton-CachyOS `11.0-20261203`/`20261204` 的版本感知 XWayland 护栏（`#369`）。
   - **Reflex -> Anti-Lag 2 层（`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`）：** 在 RDNA 4（上游 `Korthos-Software/low_latency_layer#39`）以及 `PROTON_VKD3D_LOWLATENCY=1` 活跃时默认禁用（`LOW_LATENCY_LAYER=0`）；仅在安全的旧款 AMD 非反作弊游戏中自动启用，在 `MLFG=1`、`competitive-anticheat` 与原生 Linux 中硬性禁用。
   - **Auto-OptiScaler（AMD RDNA 3/4 `legacy-upscaler` 自动置 `AUTO_OPTISCALER=1`）：** 为含 DLSS/XeSS/FSR 2 DLL 但无原生 FSR 3.1+ 的 AMD RDNA 3/4 非反作弊 Proton 游戏自动开启 `USE_OPTISCALER=1`（`PROTON_USE_OPTISCALER=1`、`PROTON_OPTISCALER_STREAMLINE=1`、`ENABLE_VKBASALT=0`），并与 `USE_AFMF=1`（`DISABLE_AFMF=1`）互斥。在 `competitive-anticheat`、`594650`、`2483190`、`548430` 与原生 Linux 中锁定关闭；可随时通过 `OPTISCALER=0`、`USE_OPTISCALER=0` 或 `CONSERVATIVE=1` 退出。
   - **Unreal Engine 4/5 与 RDNA 4 计算环稳定性护栏（`AUTO_ENGINE_UE=1`）：** 自动识别 UE4/UE5 目录结构，默认在 AMD RADV 上保持 `USE_TRANSFER_QUEUE=0` 与 `USE_BLEEDING_EDGE=0`，并为 Forza Horizon 6（`2483190`）与 Deep Rock Galactic（`548430`）应用专用 RDNA 4 防挂起护栏。
   - **低延迟优先帧生成（默认 `USE_MLFG=0`、`USE_AFMF=0`、`DISABLE_AFMF=1`）：** 为保持 DX11/DX12 低延迟步进（`PROTON_DXVK_LOWLATENCY=1`、`PROTON_VKD3D_LOWLATENCY=1`）活跃，`MLFG` 与用户态 `afmf-linux`（`VK_LAYER_AFMF`，`enable_environment: {"AFMF_ENABLE": "1"}`）默认均关闭。在非反作弊、非 VR 游戏中显式启用 `AFMF=1` / `USE_AFMF=1` 后，将导出 `AFMF_ENABLE=1`、`AFMF_PACING=1`、`AFMF_PRESENT_MODE=auto`（Gamescope 下附加 `AFMF_GAMESCOPE=1`），禁用 `PROTON_VKD3D_LOWLATENCY`，并将 `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` 减半至 `floor(VRR_CAP / 2)`（如 240 Hz VRR 下基础 `120 FPS`）。在 `competitive-anticheat`、`AppID 594650`、`vr` 与 `vr-run` 中硬性锁定 `DISABLE_AFMF=1`。
   - **显式 `=0` 退出、`CONSERVATIVE=1` 与配置继承：** 任何简写（`AFMF=0`、`OPTISCALER=0`、`AUTO_HDR_SWITCH=0`、`BLEEDING_EDGE=0`、`TRANSFER_QUEUE=0`、`NATIVE_ANTILAG=0`、`REFLEX_LAYER=0`、`VK_VIDEO_DECODE=0`）或 `.env` 键（`USE_*=0`）均可干净覆盖智能默认值；`CONSERVATIVE=1`（`USE_CONSERVATIVE=1`）一键关闭全部实验性默认值。
   - **原生 Wayland 叠加层与 PipeWire 会话路由：** 从 `$XDG_CONFIG_HOME/environment.d/*.conf` 按优先级（`Caller Env > Per-Game .env > environment.d > Smart Defaults`）加载安全会话键，在官方 Steam 启动器内保持原生 `winewayland.drv` + PipeWire（`PROTON_ENABLE_WAYLAND=1`、`PROTON_USE_WAYLAND=1`、`SDL_VIDEO_DRIVER=wayland`、`PROTON_USE_PIPEWIRE=1`、`SDL_AUDIO_DRIVER=pipewire`、`ALSOFT_DRIVERS=pipewire`）与动态 `PROTON_DISCORD_BRIDGE=1`（`SAP_DISCORD_IPC=0|1`），并默认保持 `LD_PRELOAD` 干净（`KEEP_OVERLAY=1` 保留，`NO_OVERLAY=1` 禁用）。
   - **零干预静默启动与 XWayland SDL 隔离：** 默认 `NO_GUI=1`，不弹出 `kdialog`/`zenity` 窗口（需要时设 `FORCE_GUI=1` 或运行 `steam-auto-run --configure <APPID>`）。在 `USE_XWAYLAND=1` 下同时导出 `SDL_VIDEODRIVER=x11` 和 `SDL_VIDEO_DRIVER=x11`，防止 `wayland` 泄漏。
   - **Hunt: Showdown 1896（`AppID 594650`）兼容保护：** 强制 `competitive-anticheat`、`USE_XWAYLAND=1`、`USE_SAFEDX12=1`、`PROTON_NATIVE_AGS=0`、`LOW_LATENCY_LAYER=0`、`USE_MLFG=0`、`USE_BLEEDING_EDGE=0`、`USE_NET_OPT=1`。因其内置 CrySpatial 双耳音频，3D 空间音频注入保持 `0`。`vkBasalt` 的 `SHARPEN=1` 仅作可选启用，使用前请留意 Crytek/EAC 对注入和覆盖层的限制风险。`steam-auto-run --doctor` 与 `steam-auto-ui` 会检查 `config/config.vdf` 中的 `CompatToolMapping` 并推荐使用 Valve 的 `Proton 11.0-2` 或 `Proton Hotfix`。
   - **Steam Controller 2026 & Wireless Steam Puck（`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`）：** `auto`（默认）通过 `/sys/bus/usb/devices/*` 与 `/sys/class/hidraw/*`（含 BLE）检测 Valve 2026 硬件（`28de:{1302,1303,1304,1305,1005,1007}`）。`wayland-hdr` 保持原生 `winewayland.drv` + OLED HDR10（`USE_XWAYLAND=0`、`PROTON_ENABLE_WAYLAND=1`、`DXVK_HDR=1`、`PROTON_USE_SDL=0`、`PROTON_PREFER_SDL=0`、`PROTON_NO_STEAMINPUT=0`，省略 `sdlinput`），调用 `steam steam://forceinputappid/<APPID>` 并通过 `udevadm` 监听重连，退出时在统一 `EXIT`/`INT`/`TERM` trap 中恢复桌面布局（`steam://forceinputappid/413080` -> `0`）。
   - **现代 DX12 + Safe DX12：** 当 `USE_SAFEDX12=0` 时，在 AMD 上导出 `PROTON_NATIVE_AGS=1` 以及 `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`（当 `SAFEDX12=1` 时设为 `VKD3D_CONFIG=dxr12` 并省略 `vkd3dbindlesstb`）。
6. **兼容令牌映射与废弃变量清理：** 受管特性会追加到 `PROTON_ADD_CONFIG` 与 `STEAM_COMPAT_CONFIG` 中而不覆盖现有用户配置：`wayland`、`sdlinput`、`nativeags`、`noopwr`、`vkd3dbindlesstb`、`dxvksarek`、`dxvklowlatency`、`vkd3dlowlatency`、`lowlatencylayer`、`localshadercache`、`pipewire`、`spatialsound`、`fsr4`、`wow64`、`mlfg`、`ffx4`、`vkreflex`、`nontsync`、`nowmdecoration`。`share/rules.json` 中 `retired_proton_vars` 列出的已废弃 Proton/Wine 变量会在启动时自动清除，并在 `steam-auto-sync --sanitize` 中被剥离。
7. **KDE Plasma 6 自动 HDR（Wayland 默认 `AUTO_HDR_SWITCH=1`）：** 在 Gamescope 与 XWayland 之外、存在 `kscreen-doctor` 且 `DXVK_HDR=1`（或 `USE_HDR=1`）时自动启用。通过 `kscreen-doctor -o` 探测主输出；若已开启 HDR 则无闪烁跳过，若关闭则启动前开启并在退出 trap 中恢复 SDR。可通过 `AUTO_HDR_SWITCH=0` 或 `DXVK_NO_HDR=1` 禁用。
8. **静默帧时间基准测试（`BENCH=1`）：** 以隐藏 CSV 模式运行 MangoHud（`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`），退出时解析帧时间，将 `Avg FPS`、`1% Low FPS` 与 `P99 (ms)` 追加写入 `~/.config/steam-auto-profiler/benchmarks/<APPID>.json`，并清理临时 CSV 文件。
9. **3 阶段递进式自愈崩溃恢复：** 自动捕获 `< 60s` 非零退出（可通过 `SAP_CRASH_THRESHOLD_SEC` 调整，覆盖 UE4 `CrashReportClient.exe` 延迟）、内核 `amdgpu` GPU 挂起/环超时（`journalctl`）、Wine/Proton 段错误（`coredumpctl`）以及 `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` 特征（即使包装器返回 `exit_code=0`）：
   - **第 1 次失败 -> 阶段 1（`SAFE_LAYERS`）：** 当任一实验特性（`AFMF`、`OptiScaler`、`BLEEDING_EDGE`、`TRANSFER_QUEUE`、`VK_VIDEO_DECODE`、`REFLEX_LAYER`）在崩溃会话中启用时，将全部六项置 `0` 保存，清除该游戏的 Steam 着色器缓存（`mesa_shader_cache_sf`、`VKD3D_shader_cache`、`DXVK_state_cache`、`radv_builtin_shaders`），并在 `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state` 中记录 `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS`。若六项本就全为 `0`，则直接跳至阶段 2。
   - **第 2 次失败 -> 阶段 2（`CONSERVATIVE_XWAYLAND`）：** 升级为 `CONSERVATIVE=1`、`USE_SAFEDX12=1`、`USE_XWAYLAND=1`、`PROTON_ENABLE_WAYLAND=0`、`PROTON_USE_WOW64=0`、`PROTON_FSR4_UPGRADE=0`、`RADV_PERFTEST=sam`（`RECOVERY_STAGE=2`）。
   - **第 3 次及以上失败 -> 阶段 3（`SAFE_BASELINE`）：** 写入 `USE_SAFE_BASELINE=1`，将可选 Proton/DXVK/VKD3D 覆盖剥离至最小干净默认值（`RECOVERY_STAGE=3`）。
   - 正常游玩（`>= 120s`、`exit_code=0`、无崩溃信号）后自动重置连续崩溃计数，但**保留**让游戏恢复正常的 `.env` 覆盖项。恢复状态文件会在 Proton 或 Mesa 升级后或超过 30 天时自动过期并归档至 `recovery-archive/`。使用 `steam-auto-run --reset <APPID>`（或 `steam-auto-ui` 中的 **Reset Profile**）可同时清空两者。每次崩溃时，Steam Controller 2026 桌面布局恢复（`413080` -> `0`）都会在 `EXIT` trap 中无条件执行。
10. **调度器与网络生命周期：** 依次通过 `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun`（仅当 `ananicy-cpp.service` 未运行时）-> 直接执行，并支持可选的 `PRIME=1`（`prime-run`）。当 `USE_NET_OPT=1` 时，`steam-net-boost` 使用带 `flock` 的引用计数执行 `on`/`off`，同时保留静态 root CAKE 与 HTB + leaf CAKE 队列层次结构。

---

## 统一控制中心（`steam-auto-ui`）

可通过桌面应用菜单、`steam-auto-run --ui` 或直接命令启动 `steam-auto-ui`：

```bash
steam-auto-ui                 # 自动检测 Qt6 GUI (PyQt6/PySide6) 或 curses TUI
steam-auto-ui --gui           # 强制启动原生 Qt6 GUI 窗口
steam-auto-ui --tui           # 强制启动标准库 curses TUI（支持 SSH）
steam-auto-ui --lang zh-CN    # 指定界面语言启动（支持 27 种语言）
steam-auto-ui --check         # 运行无头自检（输出 JSON 诊断信息）
```

`steam-auto-ui` 会从 `LC_ALL` / `LC_MESSAGES` / `LANG` 自动检测系统区域设置，并在 Qt6 GUI 中提供实时语言下拉框（在 `curses` TUI 中按 `L` 快捷键），无需重启即可在全部 27 种语言间即时切换。

### 五个同步视图

1. **游戏与配置：** 可筛选的 Steam 游戏与只读非 Steam `shortcuts.vdf` 条目列表（`AppID`、`Game Name`、`Source`、`Auto Class`、`Synced`、`Profile`）、超分辨率 SDK 徽章（`AUTO_UPSCALER_INFO`）、全部 18 项配置控件（含带自动锁定/提示的 `AFMF Frame Generation (afmf-linux)`、`Transfer Queue`、`Native RADV Anti-Lag`、`Reflex -> Anti-Lag 2`、`Vulkan Video Decode`、`Ultra Bleeding-Edge`、`CachyOS game-performance Wrapper` 与 4 模式 `Steam Controller 2026 / Puck Routing` 选择器）+ `VRR_CAP` 的智能默认值预填与实时互斥校验、5 个快捷预设（`Bleeding-Edge Experimental (Default)`、`Balanced Modern`、`Safe Anti-Cheat`、`Wayland + HDR`、`Conservative`）、不写入磁盘即可展示 `steam-auto-run --dry-run` 与 `Guard:` 提示的 **Resolved Effective Env** 预览面板、`Dry-Run Preview`、`Benchmarks` 跳转按钮以及 `Reset Profile`。
2. **系统与遥测：** 非阻塞实时读取 `steam-auto-run --doctor`、`scxctl get` / `sched_ext` 状态、已安装组件栈版本（`mesa-git`/`mesa`、`proton-cachyos-slr`、`wivrn-server`、`xrizer-git`/`xrizer`、`mangohud`）、着色器缓存占用（`~/.cache/mesa_shader_cache*`、`radv_builtin_shaders*`）、`/var/log/pacman.log` 中的 git/AUR 降级告警、GPU 显存/利用率/温度、`tc -s qdisc` 的 LAN（`10:`）与 WAN（`20:`/root）吞吐及 `av_delay`，以及 `vr-mode status`。
3. **游戏库同步：** 实时 Steam 运行状态保护横幅，以及一键执行 `--report`、`--sanitize --dry-run`、`--sanitize`（Steam 运行时拒绝执行）与 `--migrate-cachy-run`。
4. **日志与恢复：** 浏览 `last-launch.log` 与 `last-<APPID>.log`，查看 `crash_hint` 告警，并一键应用安全模式（`USE_XWAYLAND=1`、`USE_SAFEDX12=1`）。
5. **基准测试：** 可筛选的 `BENCH=1` 帧时间测试并排对比表（`Avg FPS`、`1% Low FPS`、`P99 (ms)`、`Samples`、`FSR4`、`MLFG`、`XWayland`、`SafeDX12`、`VRR Cap`）。

---

## VR 编排（`vr-run`）

在 Steam 中将 VR 游戏的 **属性 > 通用 > 启动选项** 设为：

```text
vr-run %command%
```

- 清理继承自平面屏幕的环境变量覆盖（`DXVK_FRAME_RATE`、`VKD3D_FRAME_RATE`、`DXVK_FRAME_PACE`、`PROTON_ENABLE_WAYLAND`、`PROTON_USE_WAYLAND`、`ENABLE_LAYER_MESA_ANTI_LAG`、`ENABLE_VKBASALT`、`PROTON_MLFG_UPGRADE`、`MLFG_UPGRADE`、`AFMF_ENABLE`、`AFMF_GAMESCOPE`、`AFMF_PACING`、`AFMF_PRESENT_MODE`）并显式导出 `DISABLE_AFMF=1`。
- 通过 `MESA_VK_DEVICE_SELECT` 自动选择显存最大的独立 GPU，并在 AMD GPU 上设置 `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam`。
- 动态探测 WiVRn 与 xrizer 的 OpenXR/OpenVR 路径（`~/.local/share/wivrn-slr/openxr_wivrn.json`、`/usr/share/openxr/1/openxr_wivrn.json`、`/opt/xrizer`、`~/.local/share/xrizer`、`~/.config/openvr`、`$XDG_RUNTIME_DIR/wivrn`），在不覆盖用户显式配置的前提下设置 `XR_RUNTIME_JSON`、`VR_OVERRIDE`、`PRESSURE_VESSEL_FILESYSTEMS_RO`、`PRESSURE_VESSEL_FILESYSTEMS_RW` 与 `LD_LIBRARY_PATH`。
- 当安装了 `vr-mode` 时，在 `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` 中通过引用计数（配 `flock`）管理 `vr-mode on` / `vr-mode off`（设置 `VR_AUTO_MODE=0` 可禁用）。
- 沿用相同的 `ananicy-cpp` 感知调度器链（`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> 直接 `exec`）。
- 随时运行 `vr-run --dry-run` 预览解析后的环境变量；导出 VR 诊断包可运行 `steam-auto-run --export-diag --vr`。

`steam-auto-run` 会自动绕过 SteamVR（`250820`）和 `-vr`/`--vr` 启动，`steam-auto-sync` 也会自动为 VR 游戏分配并保留 `vr-run %command%`。

---

## Steam 游戏库同步（`steam-auto-sync`）

写入 `localconfig.vdf` 前请彻底关闭 Steam：

```bash
steam-auto-sync --report              # 只读审计游戏库 + shortcuts.vdf
steam-auto-sync --print-library-paths # 显示所有已发现的 Steam 游戏库路径
steam-auto-sync --dry-run             # 预览修改内容
steam-auto-sync                       # 注入 steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # 预览旧版参数清理
steam-auto-sync --sanitize            # 清理杂乱/孤立参数与已废弃变量（别名：--clean）
steam-auto-sync --migrate-cachy-run   # 迁移旧版 cachy-run 配置
steam-auto-sync --remove              # 移除 steam-auto-run 包装器
```

- 带时间戳的备份 `localconfig.vdf.bak.*` 会根据 `--keep-backups N` 自动清理（默认保留 `10` 份；`0` 表示全部保留）。
- 如需排除特定 AppID，请将其按行写入 `~/.config/steam-auto-profiler/ignore_appids.txt`（支持 `#` 注释）。
- systemd 自动同步监视器（`./install.sh --with-auto-sync` 或 `steam-auto-sync --install-systemd`）会在 Steam 清单变动时执行 `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300`。

---

## Proton-CachyOS SLR 更新器（`steam-auto-proton-update`）

`steam-auto-proton-update` 用于自动更新 Proton-CachyOS SLR 构建并切换工具链通道：

```bash
steam-auto-proton-update --toolchain gcc          # 更新默认 GCC 构建
steam-auto-proton-update --toolchain llvm         # 更新实验性 LLVM (-llvm) 构建
steam-auto-proton-update --set-toolchain llvm     # 持久化写入 proton-updater.conf
steam-auto-proton-update --audit-contract         # 审计运行时兼容契约
```

运行 `./install.sh --with-proton-updater` 可启用每日定时任务（`steam-auto-proton-update.timer`）。

---

## CLI 与配置参考

### 命令列表

| 用途 | 命令 |
| --- | --- |
| 系统就绪度检查 | `steam-auto-run --doctor [--clean-stale]`（别名 `--check-system`） |
| 导出诊断信息包 | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| 重新应用 Steam Input 布局 | `steam-auto-run --reapply-input <APPID\|0>` |
| 启动控制中心（GUI/TUI） | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` 或 `steam-auto-run --ui` |
| 检查游戏信息（人类可读） | `steam-auto-run --inspect APPID` |
| 检查游戏信息（JSON） | `steam-auto-detect --inspect --json APPID` |
| 交互式重新配置游戏 | `steam-auto-run --configure APPID` |
| 预览解析后的启动环境 | `steam-auto-run --dry-run [--json] APPID` |
| 重置已保存的配置 | `steam-auto-run --reset APPID` |
| 列出已保存的配置 | `steam-auto-run --list-profiles` |
| 查看最近一次启动日志 | `steam-auto-run --last-log [APPID]` |
| 预览 VR 启动环境 | `vr-run --dry-run` |
| 清理 Mesa/Steam 着色器缓存 | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| 更新/审计 Proton-CachyOS | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain MODE] [--audit-contract]` |
| 检查网络助手状态（只读） | `steam-net-boost status [IFACE]` |

### 已保存的 `.env` 配置键与环境变量覆盖

配置文件位于 `~/.config/steam-auto-profiler/profiles/<APPID>.env`，仅接受白名单内的 `KEY=VALUE` 格式（Shell 命令替换与未知键会被安全忽略）：

| `.env` 键 | 环境变量覆盖 | 作用 |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | 强制使用 XWayland 而非原生 Wine Wayland |
| `USE_FSR4=0` | `FSR4=0` | 禁用驱动级 FSR 4 升级（默认 `1`） |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | 按需启用帧生成（最低延迟默认 `0`）；开启时禁用 `PROTON_VKD3D_LOWLATENCY`、Anti-Lag、AFMF 与 VRR 限帧 |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | 按需启用 `VK_LAYER_AFMF` 帧生成（默认 `0`）；禁用 `PROTON_VKD3D_LOWLATENCY` 并应用 VRR 半帧上限；与 `MLFG=1` 互斥；反作弊 / `594650` / VR 下锁定关闭 |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler 桥接（AMD RDNA 3/4 `legacy-upscaler` 自动为 `1`；`competitive-anticheat` 下禁用） |
| `USE_SHARPEN=1` | `SHARPEN=1`（`RCAS=1`） | 启用 vkBasalt 锐化（FSR 4 或 OptiScaler 启用时自动禁用；`594650` 中需留意 Crytek/EAC 风险） |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | 选择 vkBasalt 预设（`sharp-taa`、`competitive`、`standard`、`vivid`、`shooter`、`oled-clean`） |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | 省略实验性 `VKD3D_CONFIG` 标志与 `vkd3dbindlesstb` 令牌 |
| `USE_NET_OPT=1` | `NETOPT=1` | 通过 `steam-net-boost` 启用会话级网络 QoS |
| `USE_SDL=1` | `SDL=1` | 优先使用原生 SDL / Steam Input 模拟 |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | 保留 Steam 叠加层的 `LD_PRELOAD` |
| `USE_CEF_FIX=1` | `CEF=1` | 为 CEF 启动器追加 `--in-process-gpu` |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | 为老旧游戏禁用 NTSync |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | 禁用窗口管理器边框装饰 |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | 自定义 DXVK/VKD3D 帧率上限（`0` 禁用限帧） |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | 在显示器刷新率基础上保留 `-6%` 余量（如 240 Hz 下为 `225 FPS`） |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | 允许在 Wine Wayland 下抑制系统快捷键（默认 `0`） |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1`（`=0` 关闭） | 启动时自动开启 KDE Plasma 6 HDR，退出时恢复 SDR（Wayland 默认 `1`） |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA 队列 `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`（RDNA 4 / Mesa 27 默认 `0`，RDNA 3 非 UE/非 Godot 为 `1`） |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 原生 RADV `VK_AMD_anti_lag`（`ENABLE_LAYER_MESA_ANTI_LAG=0`，AMD 默认 `1`） |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1`（RDNA 4 / `#39` 及 `PROTON_VKD3D_LOWLATENCY=1` 时默认 `0`） |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan 视频解码（`RADV_EXPERIMENTAL=video_decode`，AMD 默认 `1`） |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput 栈（非反作弊 Proton 默认 `1`） |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | 按需开启实验性 RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss`（防挂起默认 `0`） |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | 仅限耳机 3D 空间音频（`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`，`spatialsound` 令牌）；扬声器与 `594650` CrySpatial 为 `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | 不覆盖现有 `ALSOFT_CONF` / `~/.alsoftrc` 的可选 OpenAL Soft HRTF（默认 `0`，保留 `ALSOFT_DRIVERS=pipewire`） |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 步进偏移（µs；通用默认 `150`，竞技默认 `200`） |
| — | `DXVK_LOW_LATENCY_OFFSET=` | 不覆盖现有项合并至 `DXVK_CONFIG` 的可选有符号 µs 偏移（`dxvk.lowLatencyOffset`） |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | 合并至 `DXVK_CONFIG` 的可选 `dxvk.lowLatencyAllowCpuFramesOverlap` 设置 |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | 显式选择 FSR 4 模型（`fp8`、`int8`、`int8_lite`、`int8_rdna2`；RDNA 3 上自动抑制冲突的 `wmma_rdna3_workaround`，`#364`） |
| — | `SAP_NO_CACHE=1` | 绕过 `steam-auto-detect` / `steam-auto-run` 的 3 层自失效缓存 |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | 一键关闭所有实验性默认值的总开关 |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck 路由（`28de:{1302,1303,1304,1305,1005,1007}`；`wayland-hdr` 保持 Wayland+HDR + `forceinputappid` 与重连监听） |
| — | `BENCH=1`, `BENCH_DURATION=60` | 运行静默 MangoHud CSV 基准测试并保存 JSON 摘要 |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | 默认静默启动（`NO_GUI=1`）；如需弹出检查清单请设 `FORCE_GUI=1` 或 `NO_GUI=0` |
| — | `FSR_HUD=1` | 导出 FSR/DLSS/MLFG HUD 指示器变量 |
| — | `VULKAN=1` / `PRIME=1` | 追加 `-vulkan` / 使用 `prime-run` 包装启动 |
| — | `GAMEID=umu-<appid>` | 解析 UMU / Lutris / Heroic 的 AppID |

### 仅限耳机 3D 空间音频与 PipeWire 虚拟输出

- **策略：** `steam-auto-profiler` **仅**在耳机/耳麦输出设备上启用 Proton-CachyOS Steam Audio（`PROTON_SPATIAL_SOUND=1`、`WINE_SPATIAL_SOUND=1`、`spatialsound` 令牌），扬声器设备保持为 `0`。
- **虚拟 PEQ / 滤波链标注：** `winepipewire.drv` 会直接读取 PipeWire 节点的 `device.form-factor`。请在虚拟耳机输出的 `capture.props` 中添加标准元数据，并执行 `systemctl --user restart pipewire pipewire-pulse wireplumber`：
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  即便省略，`steam-auto-detect` 也会追踪下游滤波链目标（`target.object`、`node.link-group`、`pw-dump`、`pw-link -l`），`steam-auto-run --doctor` 会打印 `[INFO]` 标注提示。
- **避免双重 HRTF 叠加：** 切勿在 Steam Audio / Windows Sonic 之上再叠加外部 PipeWire SOFA 空间化器；内置双耳音频的游戏（如 `594650` CrySpatial）请保持 `USE_SPATIAL_SOUND=0`。参数均衡器（PEQ）与 HRTF 互不冲突，可放心保持开启。

---

## Lutris、Heroic、Faugus 与 UMU

- **Lutris：** 开启高级选项，选择 `proton-cachyos-slr`（或你使用的 Proton 版本），关闭 Lutris 运行时，勾选优先使用系统库，并将命令前缀设为 `steam-auto-run`。
- **Heroic / Faugus：** 选择 `proton-cachyos-slr`，并将 `steam-auto-run` 添加为包装器/命令前缀。
- **UMU / Protonfixes：** 按需导出 `PROTON_VERB=waitforexitandrun` 与 `GAMEID=umu-<appid>`。

---

## 故障排查

- **在 Wayland 或 DX12 下快速崩溃：** 打开 `steam-auto-ui` 中的 **日志与恢复**（或运行 `steam-auto-run --last-log APPID`）并一键应用安全模式（`USE_XWAYLAND=1`、`USE_SAFEDX12=1`），或使用 `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` 启动。
- **反作弊游戏无法启动：** 请使用 `proton-cachyos-slr`（Steam Linux Runtime），并运行 `steam-auto-run --doctor` 检查 EAC v2、`/dev/ntsync` 与 `vm.max_map_count`。
- **Steam 还原了启动选项：** 在运行 `steam-auto-sync` 或 `steam-auto-sync --sanitize` 之前，务必彻底关闭 Steam。
- **Wayland 下 Steam 叠加层行为：** 默认保持 `LD_PRELOAD` 干净；如需在原生 Wayland 保留叠加层，请为对应游戏设置 `KEEP_OVERLAY=1`（`XWAYLAND=1` 仅作手动回退）。Overwatch 2 的 Battle.net 等多阶段启动器产生的正常 `SIGTERM`（`exit_code=143`）不会误触发阶段 1/2 安全模式锁定。
- **VRR 限帧不正确或缺失：** 显式设置 `VRR_CAP=<fps>`、设为 `VRR_CAP=0` 禁用，或使用 `VRR_MINUS_MARGIN=1` 保留 `-6%` 余量。在 Gamescope 中，仅显式设置的 `VRR_CAP` 会导出 DXVK/VKD3D 上限。
- **检查网络 QoS：** 运行 `steam-net-boost status`（无需权限，只读）。如需自动会话级 QoS，请运行 `./install.sh --with-net-boost` 安装 root 助手。
- **导出诊断信息包：** 提交反馈时可运行 `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` 打包环境与日志。

---

内部架构详情请参阅 [ARCHITECTURE.md](../../ARCHITECTURE.md)，已诊断的修复方案见 [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md)，常见问题见 [FAQ.md](../../FAQ.md)，英文原版请查阅 [English User Guide](../../USER_GUIDE.md)，全部 27 种语言指南请参阅 [i18n Index](../README.md)。
