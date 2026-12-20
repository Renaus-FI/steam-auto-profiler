# Guia do Usuário do Steam Auto-Profiler

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

Este guia cobre a instalação completa, a orquestração silenciosa sem intervenção para tela plana e VR dentro do inicializador oficial do Steam, a integração nativa com Wayland e PipeWire, o Centro de Controle `steam-auto-ui`, a sincronização da biblioteca (`localconfig.vdf`), benchmarking, o roteamento Wayland+HDR do Steam Controller 2026, os padrões Low-Latency-First (geração de quadros opcional via `MLFG=1` / `AFMF=1`), o registro declarativo `share/rules.json`, o cache autoinvalidável em 3 camadas (`SAP_NO_CACHE=1`), o áudio espacial 3D exclusivo para fones de ouvido, as proteções de estabilidade RDNA 4, os presets `vkBasalt` `dls:cas` sem ruído, o canal de toolchain `-llvm` do Proton-CachyOS, `--dry-run --json`, `--export-diag`, `--doctor --clean-stale`, Auto-OptiScaler, HDR automático no KDE Plasma 6, autorrecuperação inteligente em 3 estágios para travamentos rápidos com expiração automática, limpeza automática do cache de shaders Mesa, `CONSERVATIVE=1` e solução de problemas do **Steam Auto-Profiler v2.7.0**.

O Steam Auto-Profiler é um lançador e centro de controle leve em Bash/Python para Linux que inspeciona um AppID do Steam (ou atalho de jogo Não-Steam), aplica um perfil sensível ao contexto com proteções rigorosas de driver, upscaler e anti-cheat, e inicia o comando existente do jogo. Ele nunca empacota nem injeta um runtime Proton de terceiros.

---

## Requisitos

- Sessão de desktop Linux (KDE Plasma 6 / Wayland, GNOME, wlroots ou X11), Bash 5+, Python 3.10+, Steam e utilitários padrão do sistema.
- GUI nativa opcional para o Centro de Controle: `PyQt6` ou `PySide6` (recorre automaticamente à TUI `curses` da biblioteca padrão, sem dependências externas).
- Diálogos opcionais de lista de verificação pré-lançamento: `kdialog` ou `zenity`.
- Benchmarking silencioso opcional de frametime: `mangohud`.
- Auxiliar opcional de rede por sessão: `tc`, `ip` e `ethtool` (`sudo` é necessário apenas durante a instalação com `--with-net-boost`).

---

## Instalação e Atualizações

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` copia todos os oito executáveis (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`, `steam-net-boost`, `vr-run`, `steam-auto-ui`, `steam-auto-clean-shaders` e `steam-auto-proton-update`) para `~/.local/bin`, instala o registro declarativo compartilhado `share/rules.json` em `~/.local/share/steam-auto-profiler/rules.json`, instala o atalho de desktop (`~/.local/share/applications/steam-auto-profiler.desktop`), cria `~/.config/steam-auto-profiler/profiles` e adiciona todos os seis presets `vkBasalt` `dls:cas` sem ruído (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, com `depthCapture = off`, `enableOnLaunch = True` e tecla padrão `VKBASALT_TOGGLE_KEY=Pause`). Certifique-se de que `~/.local/bin` esteja no `PATH`.

As opções do instalador podem ser combinadas:

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`: instala `/usr/local/bin/steam-net-boost` (além de cópias no sistema dos outros scripts), `/usr/local/share/steam-auto-profiler/rules.json` e uma regra `sudoers` estritamente limitada sem senha para `steam-net-boost`.
- `--compat-cachy-run`: remove qualquer `/usr/local/bin/cachy-run.bak` obsoleto e instala um shim de redirecionamento `/usr/local/bin/cachy-run` para `steam-auto-run`.
- `--with-auto-sync` (`--enable-auto-sync`): instala e habilita o monitor systemd de usuário `steam-auto-profiler-sync.path` e seu serviço `oneshot` correspondente em todas as bibliotecas Steam descobertas.
- `--with-proton-updater`: instala e habilita o timer diário systemd de usuário `steam-auto-proton-update.timer` para compilações Proton-CachyOS SLR (`gcc` ou `--toolchain llvm`).
- `--with-steam-controller`: instala `/etc/udev/rules.d/61-steam-controller-2026.rules` para Steam Controller 2026 (`Triton`/`Proteus`) e Wireless Steam Puck (`28de:{1302,1303,1304,1305,1005,1007}`) com permissões consistentes `ACTION!="remove"` de `uaccess`/`uucp` para `usb`, `hidraw` e `ttyACM*`, `ID_MM_DEVICE_IGNORE=1` (ignorado pelo `ModemManager`) e suspensão seletiva USB desativada para menor latência (`power/control=on`, `power/autosuspend=-1`).
- `--with-mesa-hook`: instala `/usr/local/bin/steam-auto-clean-shaders` e `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook`, acionado em cada `Upgrade` de `mesa`, `mesa-git`, `lib32-mesa` e `lib32-mesa-git` para limpar automaticamente caches de shaders antigos.
- `--with-completions`: instala autocompletes `bash`, `zsh` e `fish` para todos os oito comandos nos diretórios XDG do usuário (ou em `/usr/share/...` com `--system`).
- `--with-man`: instala páginas `man(1)` para todos os oito comandos em `~/.local/share/man/man1/` (ou em `/usr/share/man/man1/` com `--system`).
- `--system`: instala autocompletes e páginas de manual opcionais em `/usr/share/...` em vez dos diretórios XDG do usuário.
- `--uninstall`: remove os binários instalados, `rules.json`, o atalho de desktop, autocompletes/páginas man opcionais, o auxiliar de rede/regra sudoers, regras udev do Steam Controller, hook pacman do Mesa, shim de compatibilidade e unidades systemd de usuário.

Para atualizar um repositório já clonado:

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

Verifique se o sistema está pronto antes de sincronizar os jogos:

```bash
steam-auto-run --doctor
steam-auto-run --doctor --clean-stale   # Limpa caches e arquivos de recuperação obsoletos
```

---

## Pipeline de Lançamento Ponta a Ponta

1. **Resolução de AppID:** Verifica `SteamAppId`, `STEAM_COMPAT_APP_ID` e depois `GAMEID` (removendo qualquer prefixo `umu-` para Lutris/Heroic/UMU).
2. **Descoberta de Bibliotecas e Atalhos:** `steam-auto-detect` pesquisa raízes do Steam e bibliotecas secundárias em `libraryfolders.vdf`, lê `appmanifest_<APPID>.acf` ou recorre em modo somente leitura ao arquivo binário `userdata/*/config/shortcuts.vdf`, executando então um `find` de passagem única de até 10 níveis de profundidade (ignorando `screenshots`, `saves`, `logs`, `shadercache`, `workshop`, `movies`, `videos`, `localization`).
3. **Precedência de Classificação em Cinco Níveis:**
   - **1. `competitive-anticheat`:** AppID competitivo conhecido ou runtime anti-cheat detectado (EAC, BattlEye, Ricochet, ACE, GameGuard, XIGNCODE, etc.). Desativa OptiScaler, MLFG, vkBasalt e DXVK assíncrono; ativa baixa latência e QoS de rede da sessão.
   - **2. `vr`:** Detecta `openvr_api.dll`/`openvr_api.so`, `openxr_loader.dll`/`libopenxr_loader.so*`, `*.vrmanifest` ou flags de atalho `vr-run`/`-vr`. Exporta `AUTO_IS_VR=1`.
   - **3. `native-fsr4` / `native-fsr`:** FidelityFX SDK 3.1+ modular (`amd_fidelityfx_upscaler_*.dll`, `amd_fidelityfx_framegeneration_dx12.dll`, `amdxcffx64.dll`). Ativa o upgrade FSR4 em nível de driver (`PROTON_FSR4_UPGRADE=1` ou `PROTON_FSR4_RDNA3_UPGRADE=1` em AMD RDNA 3).
   - **4. `legacy-upscaler`:** DLLs legadas de DLSS (`nvngx_dlss*.dll`), XeSS (`libxess*.dll`), Streamline (`sl.interposer.dll`) ou FSR 2/3.0. Marca `AUTO_OPTISCALER=1` e define orientações em `AUTO_UPSCALER_INFO`.
   - **5. `standard`:** Perfil seguro de Wine Wayland nativo + VRR de baixa latência.
4. **Limitação de Taxa de Atualização VRR:** Um `VRR_CAP=<fps>` explícito sempre prevalece (`VRR_CAP=0` desativa o limite). Caso contrário, a taxa de atualização ativa da tela é consultada via `kscreen-doctor` (modo ativo `*` do KDE Plasma 6 ou `Hz` legado), `wlr-randr` ou `xrandr` e aplicada 1:1 por padrão (`240 FPS` em 240 Hz). Ative `VRR_MINUS_MARGIN=1` para a margem de segurança VRR opcional de `-6%` (`hz * 94 / 100`, ex.: `225 FPS` em 240 Hz). Em sessões Gamescope, os limites DXVK/VKD3D são omitidos salvo quando `VRR_CAP` for explícito.
5. **Proteções de Exclusão Mútua:**
   - **FSR 4 / OptiScaler + vkBasalt:** `ENABLE_VKBASALT=0` é imposto sempre que `PROTON_FSR4_UPGRADE=1`, `PROTON_FSR4_RDNA3_UPGRADE=1` ou `USE_OPTISCALER=1` estiver ativo (evita nitidez dupla e clipping HDR10). Os seis presets `dls:cas` sem ruído (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) definem `depthCapture = off`, `enableOnLaunch = True` e `VKBASALT_TOGGLE_KEY=Pause`. No `AppID 594650`, `SHARPEN=1` está disponível opcionalmente, com a ressalva Crytek/EAC de verificar a política anti-cheat antes de usar camadas de pós-processamento de terceiros.
   - **MLFG + Baixa Latência / Limites VRR:** `MLFG=1` (`USE_MLFG=1`) exporta `ENABLE_LAYER_MESA_ANTI_LAG=0`, `LOW_LATENCY_LAYER=0`, `LOW_LATENCY_LAYER_REFLEX=0`, `PROTON_DXVK_LOWLATENCY=0`, `PROTON_VKD3D_LOWLATENCY=0`, remove `DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE` e `DXVK_FRAME_PACE`, e exporta `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` em AMD RDNA 3. Quando `USE_MLFG=0` e o limite VRR está ativo, `DXVK_FRAME_PACE=low-latency-vrr` é exportado.
   - **Matriz Low-Latency-First e Smart Defaults (`v2.7.0` — Mesa 27.0 / RDNA 4, `share/rules.json`, cache de 3 camadas):**
     - **Registro declarativo compartilhado e cache de 3 camadas:** PCI IDs comuns de GPU, AppIDs anti-cheat, conjuntos de variáveis Proton aposentadas/gerenciadas (`retired_proton_vars`), nomes de presets vkBasalt e proteções por AppID ficam em `share/rules.json` (com fallbacks fail-open integrados). `steam-auto-detect` mantém um cache autoinvalidável de 3 camadas (`hw.env`, `audio.env`, `app-<APPID>.env`), ignorável a qualquer momento com `SAP_NO_CACHE=1`.
     - **Padrões de driver AMD RADV (seguros em TODAS as classes, incluindo `competitive-anticheat`):** `USE_TRANSFER_QUEUE=0` por padrão em RDNA 4 / Mesa 27 (`1` em RDNA 3 fora de UE/Godot/protegidos; ativável via `TRANSFER_QUEUE=1` -> `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`), `USE_NATIVE_ANTILAG=1` (AMD com `USE_MLFG=0` -> `VK_AMD_anti_lag` nativo no Mesa 26.3+/27.0 com `ENABLE_LAYER_MESA_ANTI_LAG=0`) e `USE_VK_VIDEO_DECODE=1` (AMD -> `RADV_EXPERIMENTAL=video_decode` deduplicado). Flags experimentais de computação RDNA 4 (`hic,bfloat16,msrtss`) permanecem opcionais atrás de `RADV_EXP_COMPUTE=1`.
     - **Ultra Bleeding-Edge padrão (`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`):** Ativo por padrão em títulos Proton sem anti-cheat (`AUTO_CLASS != competitive-anticheat`, `AUTO_NATIVE_LINUX == 0`, fora de títulos protegidos). Exporta `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`, `VKD3D_FEATURE_LEVEL=12_2`, `VKD3D_SHADER_MODEL=6_8`, `PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` geral / `200` competitivo; mesclagem não destrutiva em `DXVK_CONFIG` para `DXVK_LOW_LATENCY_OFFSET` e `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP`), `PROTON_FSR4_UPGRADE=1` em RDNA 4 (`PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1` em RDNA 3 no Proton-CachyOS), seletor opcional `PROTON_FSR4_MODEL`/`FSR4_MODEL` (`fp8`, `int8`, `int8_lite`, `int8_rdna2`, removendo automaticamente `wmma_rdna3_workaround` conflitante conforme `#364`), `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` automáticos em saídas PipeWire de fone de ouvido, `PROTON_NATIVE_AGS=1` em AMD, `PROTON_USE_WOW64=1` (`wow64`) e `WAYLANDDRV_RAWINPUT=1` (exportado **apenas** quando `USE_XWAYLAND=0`, `GAMESCOPE_SESSION=0` e o modo Steam Controller é `off`). Bloqueado (`=0`) em `competitive-anticheat`, `AppID 594650` e jogos Linux nativos. GPUs legadas Vulkan <1.3 sem anti-cheat selecionam automaticamente `PROTON_DXVK_SAREK=1` (`dxvksarek`). `2073850` (THE FINALS) inclui proteção XWayland ciente da versão para Proton-CachyOS `11.0-20261203`/`20261204` (`#369`).
     - **Camada Reflex -> Anti-Lag 2 (`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`):** Desativada por padrão (`LOW_LATENCY_LAYER=0`) em RDNA 4 (upstream `Korthos-Software/low_latency_layer#39`) e sempre que `PROTON_VKD3D_LOWLATENCY=1` estiver ativo; ativa automaticamente apenas em títulos AMD mais antigos sem anti-cheat com `sl.reflex.dll`, `sl.interposer.dll` ou `nvngx_dlss*.dll` quando seguro. Bloqueada (`=0`) com `MLFG=1`, em `competitive-anticheat` e no Linux nativo.
     - **Auto-OptiScaler (`AUTO_OPTISCALER=1` em AMD RDNA 3/4 `legacy-upscaler`):** Ativa automaticamente `USE_OPTISCALER=1` (`PROTON_USE_OPTISCALER=1`, `PROTON_OPTISCALER_STREAMLINE=1`, `ENABLE_VKBASALT=0`) em títulos Proton AMD RDNA 3/4 sem anti-cheat com DLLs DLSS/XeSS/FSR 2 sem FSR 3.1+ nativo, excluindo mutuamente `USE_AFMF=1` (`DISABLE_AFMF=1`). Desativado permanentemente em `competitive-anticheat`, `AppID 594650`, `AppID 2483190`, `AppID 548430` e Linux nativo; desative via `OPTISCALER=0`, `USE_OPTISCALER=0` ou `CONSERVATIVE=1`.
     - **Proteções Unreal Engine 4/5 e anel de computação RDNA 4 (`AUTO_ENGINE_UE=1`):** Detecta estruturas UE4/UE5 (`*-Win64-Shipping.exe`, `Engine/Binaries/Win64`, `*.pak` / `*.ucas` / `*.utoc`), define `USE_TRANSFER_QUEUE=0` e `USE_BLEEDING_EDGE=0` por padrão em AMD RADV (mantendo `PROTON_FSR4_UPGRADE=1`, `RADV_PERFTEST=sam` e padrões seguros de `VKD3D_CONFIG`), e aplica proteções dedicadas contra travamentos do anel de computação RDNA 4 em Forza Horizon 6 (`2483190`) e Deep Rock Galactic (`548430`).
     - **Geração de Quadros Low-Latency-First (`USE_MLFG=0`, `USE_AFMF=0`, `DISABLE_AFMF=1` por padrão):** Tanto `MLFG` quanto a camada em espaço de usuário `afmf-linux` (`VK_LAYER_AFMF`, controlada por `enable_environment: {"AFMF_ENABLE": "1"}`) ficam desativadas por padrão para manter `PROTON_DXVK_LOWLATENCY=1` e `PROTON_VKD3D_LOWLATENCY=1` ativos. Quando `AFMF=1` / `USE_AFMF=1` é ativado explicitamente fora de anti-cheat e VR, `steam-auto-run` exporta `AFMF_ENABLE=1`, `AFMF_PACING=1`, `AFMF_PRESENT_MODE=auto`, `AFMF_GAMESCOPE=1` sob Gamescope, desativa `PROTON_VKD3D_LOWLATENCY`, reduz pela metade `DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` para `floor(VRR_CAP / 2)` (ex.: `120 FPS` base em 240 Hz VRR), mantém o RADV Anti-Lag nativo ativo, exclui `MLFG=1` e fixa `DISABLE_AFMF=1` em `competitive-anticheat`, `AppID 594650`, `vr` e `vr-run`.
     - **Opt-out explícito `=0`, `CONSERVATIVE=1` e herança de perfil:** Qualquer atalho (`AFMF=0`, `OPTISCALER=0`, `AUTO_HDR_SWITCH=0`, `BLEEDING_EDGE=0`, `TRANSFER_QUEUE=0`, `NATIVE_ANTILAG=0`, `REFLEX_LAYER=0`, `VK_VIDEO_DECODE=0`) ou chave `.env` (`USE_*=0`) substitui os padrões inteligentes de forma limpa; `CONSERVATIVE=1` (`USE_CONSERVATIVE=1`) desativa todas as opções experimentais de uma só vez; arquivos `.env` antigos sem novas chaves herdam automaticamente os padrões atuais.
     - **Overlay nativo Wayland e roteamento de sessão PipeWire:**
       - **Carregamento dinâmico de `environment.d/*.conf`:** `steam-auto-run` e `steam-auto-detect` carregam chaves seguras de sessão (`KEEP_OVERLAY`, `NO_OVERLAY`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_PIPEWIRE`, `PROTON_USE_NTSYNC`, `PROTON_DISCORD_BRIDGE`, `SDL_AUDIO_DRIVER`, `ALSOFT_DRIVERS`, `VRR_MINUS_MARGIN`, `VRR_CAP`, `WAYLANDDRV_SHORTCUT_INHIBIT`) de `$XDG_CONFIG_HOME/environment.d/*.conf` com precedência estrita (`Env chamador > .env do jogo > environment.d > Smart Defaults`).
       - **Política do inicializador oficial Steam:** Mantém ativos `winewayland.drv` nativo + PipeWire (`PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`) e `PROTON_DISCORD_BRIDGE=1` dinâmico (ativado ao detectar socket IPC ou processo Discord/Vesktop/Equibop; substituível com `SAP_DISCORD_IPC=0|1`). Preserva `MESA_SHADER_CACHE_MAX_SIZE` herdado (`16G` apenas se indefinido), remove as variáveis aposentadas listadas em `share/rules.json` (`retired_proton_vars`) e mantém `LD_PRELOAD` limpo por padrão (`KEEP_OVERLAY=1` preserva o overlay da Valve em Wayland nativo; `NO_OVERLAY=1` o desativa).
     - **Lançamentos silenciosos Zero-Touch e isolamento SDL XWayland:** `NO_GUI=1` é o padrão para que jogos sem `.env` salvo iniciem imediatamente sem diálogos `kdialog`/`zenity` (opt-in via `FORCE_GUI=1`, `steam-auto-run --configure <APPID>` ou `steam-auto-ui`). Com `USE_XWAYLAND=1`, tanto `SDL_VIDEODRIVER=x11` quanto `SDL_VIDEO_DRIVER=x11` são exportados explicitamente para evitar que `SDL_VIDEO_DRIVER=wayland` vaze para jogos XWayland como `AppID 594650`.
   - **Proteção de Compatibilidade Hunt: Showdown 1896 (`AppID 594650`):** Aplica `competitive-anticheat`, `USE_XWAYLAND=1`, `USE_SAFEDX12=1`, `PROTON_NATIVE_AGS=0`, `LOW_LATENCY_LAYER=0`, `USE_MLFG=0`, `USE_BLEEDING_EDGE=0` e `USE_NET_OPT=1` sem conflitar com `USE_STEAM_CONTROLLER`. Tanto `steam-auto-run --doctor` quanto `steam-auto-ui` inspecionam `CompatToolMapping` em `config/config.vdf` para `594650` e alertam se estiver vazio ou apontando para `proton-cachyos*` (recomendando `Proton 11.0-2` ou `Proton Hotfix` da Valve).
   - **Steam Controller 2026 e Wireless Steam Puck (`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`):**
     - `auto` (padrão): detecta hardware Valve 2026 (`28de:{1302,1303,1304,1305,1005,1007}`) via `/sys/bus/usb/devices/*` e `/sys/class/hidraw/*` (incluindo BLE) e seleciona `wayland-hdr` em sessões Wayland (ou `xwayland` em X11).
     - `wayland-hdr`: preserva `winewayland.drv` nativo + OLED HDR10 (`USE_XWAYLAND=0`, `PROTON_ENABLE_WAYLAND=1`, `DXVK_HDR=1`) sem forçar sobrecarga de `LD_PRELOAD`, suprime `WAYLANDDRV_RAWINPUT`, exporta `PROTON_USE_SDL=0`, `PROTON_PREFER_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitindo `sdlinput`), inicia um monitor em segundo plano que aplica `steam steam://forceinputappid/<APPID>` (~3s + ~8s de confirmação), acompanha `udevadm monitor --udev --subsystem-match=hidraw --subsystem-match=usb` (debounce >= 2s) para reconexões e restaura o layout da área de trabalho (`steam://forceinputappid/413080` e depois `0`) no trap unificado `EXIT`/`INT`/`TERM`.
     - `xwayland`: fallback forçando `USE_XWAYLAND=1`, `USE_KEEP_OVERLAY=1`, `PROTON_USE_SDL=0`, `PROTON_NO_STEAMINPUT=0` (omitindo `sdlinput`) para motores que exigem Steam Input em XWayland.
     - `off` (`0`): desativa todas as substituições de roteamento do Steam Controller. O legado `USE_STEAM_CONTROLLER=1` mapeia para `wayland-hdr` no Wayland ou `xwayland` no X11.
   - **DX12 Moderno + Safe DX12:** Exporta `PROTON_NATIVE_AGS=1` em AMD e `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` quando `USE_SAFEDX12=0` (define `VKD3D_CONFIG=dxr12` e omite `vkd3dbindlesstb` quando `SAFEDX12=1`).
6. **Mapeamento de Tokens de Compatibilidade e Remoção de Variáveis Aposentadas:** Recursos gerenciados são anexados sem sobrescrever os valores do usuário tanto em `PROTON_ADD_CONFIG` quanto em `STEAM_COMPAT_CONFIG`: `wayland`, `sdlinput`, `nativeags`, `noopwr`, `vkd3dbindlesstb`, `dxvksarek`, `dxvklowlatency`, `vkd3dlowlatency`, `lowlatencylayer`, `localshadercache`, `pipewire`, `spatialsound`, `fsr4`, `wow64`, `mlfg`, `ffx4`, `vkreflex`, `nontsync`, `nowmdecoration`. Variáveis aposentadas do Proton/Wine listadas em `share/rules.json` (`retired_proton_vars`) são removidas na inicialização e limpas por `steam-auto-sync --sanitize`.
7. **HDR Automático no KDE Plasma 6 (`AUTO_HDR_SWITCH=1` padrão no Wayland):** Ativado automaticamente em lançamentos sem XWayland e sem Gamescope quando `kscreen-doctor` está disponível e `DXVK_HDR=1` (ou `USE_HDR=1`). Consulta a saída principal habilitada via `kscreen-doctor -o`: se o HDR já estiver ativo, evita qualquer cintilação; se desativado, ativa-o antes do lançamento e restaura SDR no trap unificado `EXIT`/`INT`/`TERM`. Opt-out via `AUTO_HDR_SWITCH=0` ou `DXVK_NO_HDR=1`.
8. **Benchmarking Silencioso de Frametime (`BENCH=1`):** Executa o MangoHud em modo CSV oculto (`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`), analisa os frametimes ao encerrar, anexa `Avg FPS`, `1% Low FPS` e `P99 (ms)` em `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` e remove os CSVs temporários.
9. **Autorrecuperação Silenciosa Escalonada em 3 Estágios:** Detecta travamentos rápidos/atrasados (`< 60s` com saída diferente de zero, configurável via `SAP_CRASH_THRESHOLD_SEC` para cobrir atrasos do `CrashReportClient.exe` na UE4) E eventos de travamento GPU `amdgpu` / timeout de anel (`journalctl`), coredumps Wine/Proton (`coredumpctl`) ou assinaturas `CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` (mesmo quando o wrapper `reaper`/`proton` retorna `exit_code=0`). Escala de forma determinista por AppID (visível em `--inspect` e `steam-auto-sync --report`):
   - **Falha 1 -> Estágio 1 (`SAFE_LAYERS`):** se algum recurso experimental do estágio 1 (`AFMF`, `OptiScaler`, `BLEEDING_EDGE`, `TRANSFER_QUEUE`, `VK_VIDEO_DECODE`, `REFLEX_LAYER`) estava ativo, grava `USE_AFMF=0`, `USE_OPTISCALER=0`, `USE_BLEEDING_EDGE=0`, `USE_REFLEX_LAYER=0`, `USE_TRANSFER_QUEUE=0`, `USE_VK_VIDEO_DECODE=0`, limpa os caches de shaders do jogo (`mesa_shader_cache_sf`, `VKD3D_shader_cache`, `DXVK_state_cache`, `radv_builtin_shaders`) e registra `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` em `$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state`. Se as seis flags já estavam em `0`, pula direto para o estágio 2.
   - **Falha 2 -> Estágio 2 (`CONSERVATIVE_XWAYLAND`):** escala para `CONSERVATIVE=1`, `USE_SAFEDX12=1`, `USE_XWAYLAND=1`, `PROTON_ENABLE_WAYLAND=0`, `PROTON_USE_WOW64=0`, `PROTON_FSR4_UPGRADE=0` e `RADV_PERFTEST=sam` (`RECOVERY_STAGE=2`).
   - **Falha 3+ -> Estágio 3 (`SAFE_BASELINE`):** grava `USE_SAFE_BASELINE=1` e reduz overrides opcionais de Proton/DXVK/VKD3D para padrões mínimos limpos (`RECOVERY_STAGE=3`).
   - O contador de travamentos consecutivos é zerado automaticamente após uma sessão limpa (`>= 120s`, `exit_code=0`, sem sinais de falha) **preservando** o perfil `.env` funcional. Os arquivos de estado expiram e são arquivados automaticamente em `recovery-archive/` após atualização de Proton ou Mesa ou após >30 dias. Use `steam-auto-run --reset <APPID>` (ou **Reset Profile** em `steam-auto-ui`) para limpar ambos. A restauração do layout desktop do Steam Controller 2026 (`steam://forceinputappid/413080` + `0`) roda incondicionalmente no trap `EXIT`.
10. **Ciclo de Vida do Agendador e Rede:** Executa via `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun` (somente quando `ananicy-cpp.service` está inativo) -> execução direta, com `PRIME=1` (`prime-run`) opcional. Se `USE_NET_OPT=1`, `steam-net-boost` executa `on`/`off` com contagem de referências e `flock`, preservando hierarquias estáticas root CAKE e HTB + leaf CAKE.

---

## Centro de Controle Unificado (`steam-auto-ui`)

Abra o `steam-auto-ui` pelo menu de aplicativos, via `steam-auto-run --ui` ou diretamente:

```bash
steam-auto-ui                 # Detecta automaticamente a GUI Qt6 (PyQt6/PySide6) ou TUI curses
steam-auto-ui --gui           # Força a janela gráfica nativa Qt6
steam-auto-ui --tui           # Força a TUI curses da stdlib (funciona via SSH)
steam-auto-ui --lang fi       # Inicia com idioma de interface explícito (27 idiomas suportados)
steam-auto-ui --check         # Executa autoverificação headless (imprime diagnóstico em JSON)
```

O `steam-auto-ui` detecta automaticamente a localidade do sistema via `LC_ALL` / `LC_MESSAGES` / `LANG` e disponibiliza um seletor de idioma ao vivo na GUI Qt6 (e o atalho `L` na TUI `curses`) para alternar entre todos os 27 idiomas em tempo de execução sem reiniciar.

### Cinco Visualizações Sincronizadas

1. **Jogos e Perfis:** Tabela filtrável de títulos Steam e entradas Não-Steam somente leitura de `shortcuts.vdf` (`AppID`, `Game Name`, `Source`, `Auto Class`, `Synced`, `Profile`), selo de SDK de upscaling (`AUTO_UPSCALER_INFO`), pré-preenchimento com padrões inteligentes e validação em tempo de execução de exclusão mútua nos 18 controles de perfil (incluindo `AFMF Frame Generation (afmf-linux)` com bloqueio/tooltip automático em `competitive-anticheat`/`vr`, `Transfer Queue`, `Native RADV Anti-Lag`, `Reflex -> Anti-Lag 2`, `Vulkan Video Decode`, `Ultra Bleeding-Edge`, `CachyOS game-performance Wrapper` e o seletor de 4 modos `Steam Controller 2026 / Puck Routing`: `Auto`, `Wayland + HDR`, `XWayland`, `Off`) + `VRR_CAP`, 5 presets rápidos (`Bleeding-Edge Experimental (Default)`, `Balanced Modern`, `Safe Anti-Cheat`, `Wayland + HDR`, `Conservative`), prévia ao vivo **Resolved Effective Env** (executa `steam-auto-run --dry-run` em memória com avisos `Guard:` sem gravar em disco), `Dry-Run Preview`, botão de acesso direto a `Benchmarks` e `Reset Profile`.
2. **Sistema e Telemetria:** Leitura ao vivo não bloqueante de `steam-auto-run --doctor`, estado de `scxctl get` / `sched_ext`, versões instaladas da pilha (`mesa-git`/`mesa`, `proton-cachyos-slr`, `wivrn-server`, `xrizer-git`/`xrizer`, `mangohud`), uso de cache de shaders (`~/.cache/mesa_shader_cache*`, `radv_builtin_shaders*`), alertas de downgrade git/AUR em `/var/log/pacman.log`, VRAM/uso/temperatura da GPU, vazão LAN (`10:`) vs WAN (`20:`/root) e `av_delay` via `tc -s qdisc`, e `vr-mode status`.
3. **Sincronização da Biblioteca:** Banner ao vivo de proteção contra o Steam em execução mais ações de um clique para `--report`, `--sanitize --dry-run`, `--sanitize` (recusado enquanto o Steam estiver aberto) e `--migrate-cachy-run`.
4. **Logs e Recuperação:** Navegue por `last-launch.log` e `last-<APPID>.log`, inspecione alertas `crash_hint` e aplique o Modo Seguro com um clique (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`).
5. **Benchmarks:** Tabela comparativa filtrável lado a lado das execuções de frametime com `BENCH=1` (`Avg FPS`, `1% Low FPS`, `P99 (ms)`, `Samples`, `FSR4`, `MLFG`, `XWayland`, `SafeDX12`, `VRR Cap`).

---

## Orquestração de VR (`vr-run`)

No Steam, defina **Propriedades > Geral > Opções de inicialização** para títulos VR como:

```text
vr-run %command%
```

- Remove sobreposições herdadas de tela plana (`DXVK_FRAME_RATE`, `VKD3D_FRAME_RATE`, `DXVK_FRAME_PACE`, `PROTON_ENABLE_WAYLAND`, `PROTON_USE_WAYLAND`, `ENABLE_LAYER_MESA_ANTI_LAG`, `ENABLE_VKBASALT`, `PROTON_MLFG_UPGRADE`, `MLFG_UPGRADE`, `AFMF_ENABLE`, `AFMF_GAMESCOPE`, `AFMF_PACING`, `AFMF_PRESENT_MODE`) e exporta explicitamente `DISABLE_AFMF=1`.
- Seleciona automaticamente a GPU dedicada com maior VRAM via `MESA_VK_DEVICE_SELECT` e define `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` em GPUs AMD.
- Sondagem dinâmica de caminhos OpenXR/OpenVR do WiVRn e xrizer (`~/.local/share/wivrn-slr/openxr_wivrn.json`, `/usr/share/openxr/1/openxr_wivrn.json`, `/opt/xrizer`, `~/.local/share/xrizer`, `~/.config/openvr`, `$XDG_RUNTIME_DIR/wivrn`) e configuração de `XR_RUNTIME_JSON`, `VR_OVERRIDE`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `PRESSURE_VESSEL_FILESYSTEMS_RW` e `LD_LIBRARY_PATH` sem sobrescrever configurações explícitas do usuário.
- Controla `vr-mode on` / `vr-mode off` com contagem de referências em `${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` (com `flock`) quando `vr-mode` está instalado (`VR_AUTO_MODE=0` desativa).
- Executa pela mesma cadeia de agendadores ciente de `ananicy-cpp` (`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> `exec` direto).
- Pré-visualize as variáveis resolvidas a qualquer momento com `vr-run --dry-run`.

`steam-auto-run` ignora automaticamente o SteamVR (`250820`) e lançamentos `-vr`/`--vr`, e `steam-auto-sync` atribui e preserva automaticamente `vr-run %command%` para títulos VR.

---

## Sincronização da Biblioteca Steam (`steam-auto-sync`)

Feche o Steam completamente antes de gravar em `localconfig.vdf`:

```bash
steam-auto-sync --report              # Auditoria somente leitura da biblioteca + shortcuts.vdf
steam-auto-sync --print-library-paths # Exibe todas as bibliotecas Steam descobertas
steam-auto-sync --dry-run             # Pré-visualiza alterações
steam-auto-sync                       # Injeta steam-auto-run / vr-run
steam-auto-sync --sanitize --dry-run  # Pré-visualiza limpeza de flags antigas
steam-auto-sync --sanitize            # Limpa flags obsoletas/aposentadas (alias: --clean)
steam-auto-sync --migrate-cachy-run   # Migra perfis antigos do cachy-run
steam-auto-sync --remove              # Remove o wrapper steam-auto-run
```

- Backups com carimbo de data/hora `localconfig.vdf.bak.*` são limpos automaticamente com `--keep-backups N` (padrão `10`; `0` mantém todos).
- Exclua AppIDs específicos listando-os (um por linha, comentários `#` permitidos) em `~/.config/steam-auto-profiler/ignore_appids.txt`.
- O monitor systemd de auto-sincronização (`./install.sh --with-auto-sync` ou `steam-auto-sync --install-systemd`) executa `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` quando os manifestos do Steam mudam.

---

## Referência de CLI e Perfis

### Comandos

| Finalidade | Comando |
| --- | --- |
| Auditoria de prontidão do sistema | `steam-auto-run --doctor` (alias `--check-system`) |
| Limpar caches e estados obsoletos | `steam-auto-run --doctor --clean-stale` |
| Exportar pacote de diagnóstico | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Reaplicar layout Steam Input | `steam-auto-run --reapply-input <APPID\|0>` |
| Abrir Centro de Controle (GUI/TUI) | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` ou `steam-auto-run --ui` |
| Inspecionar um jogo (legível) | `steam-auto-run --inspect APPID` |
| Inspecionar um jogo (JSON) | `steam-auto-detect --inspect --json APPID` |
| Reconfigurar perfil interativamente | `steam-auto-run --configure APPID` |
| Pré-visualizar ambiente de lançamento (texto / JSON) | `steam-auto-run --dry-run [--json] APPID` |
| Redefinir perfil salvo | `steam-auto-run --reset APPID` |
| Listar perfis salvos | `steam-auto-run --list-profiles` |
| Exibir último log de lançamento | `steam-auto-run --last-log [APPID]` |
| Pré-visualizar ambiente VR | `vr-run --dry-run` |
| Limpar caches de shaders Mesa/Steam | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Atualizador e toolchain Proton-CachyOS SLR | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain gcc\|llvm] [--audit-contract]` |
| Inspecionar auxiliar de rede (somente leitura) | `steam-net-boost status [IFACE]` |

### Atualizador Proton-CachyOS SLR e toolchain `-llvm`

`steam-auto-proton-update` gerencia instalações Proton-CachyOS SLR e oferece suporte tanto ao canal padrão `gcc` quanto ao canal experimental `-llvm`:

```bash
steam-auto-proton-update --toolchain gcc          # Usar pontualmente o canal GCC padrão
steam-auto-proton-update --toolchain llvm         # Usar pontualmente o canal experimental LLVM
steam-auto-proton-update --set-toolchain llvm     # Persistir a escolha em proton-updater.conf
steam-auto-proton-update --audit-contract         # Auditar o contrato de compatibilidade flags/runtime
```

### Chaves `.env` de Perfil Salvas e Sobreposições de Ambiente

Os arquivos de perfil ficam em `~/.config/steam-auto-profiler/profiles/<APPID>.env` e aceitam um formato `KEY=VALUE` baseado em lista permitida (substituições de comando de shell e chaves desconhecidas são ignoradas com segurança):

| Chave `.env` | Variável de Ambiente | Efeito |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | Força XWayland em vez de Wine Wayland nativo |
| `USE_FSR4=0` | `FSR4=0` | Desativa o upgrade FSR 4 em nível de driver (padrão `1`) |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | Geração de quadros opcional (`0` por padrão para menor latência); desativa `PROTON_VKD3D_LOWLATENCY`, Anti-Lag, AFMF e limites VRR |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | Geração de quadros `VK_LAYER_AFMF` opcional (`0` por padrão); desativa `PROTON_VKD3D_LOWLATENCY`, divide o limite VRR pela metade; exclui `MLFG=1`; bloqueada em anti-cheat / `594650` / VR |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | Ponte OptiScaler (`1` auto em AMD RDNA 3/4 `legacy-upscaler`; bloqueada em `competitive-anticheat`) |
| `USE_SHARPEN=1` | `SHARPEN=1` (`RCAS=1`) | Ativa nitidez vkBasalt (desativada quando FSR 4 ou OptiScaler está ativo; opcional em `594650` com ressalva Crytek/EAC) |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | Omite flags experimentais de `VKD3D_CONFIG` e o token `vkd3dbindlesstb` |
| `USE_NET_OPT=1` | `NETOPT=1` | Ativa QoS de rede por sessão via `steam-net-boost` |
| `USE_SDL=1` | `SDL=1` | Prefere emulação nativa SDL / Steam Input |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Preserva o `LD_PRELOAD` do Steam Overlay |
| `USE_CEF_FIX=1` | `CEF=1` | Anexa `--in-process-gpu` para launchers CEF |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | Desativa NTSync para títulos legados |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | Desativa decorações do gerenciador de janelas |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | Limite personalizado de quadros DXVK/VKD3D (`0` desativa o limite) |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | Aplica margem de `-6%` na taxa de atualização do monitor (ex.: `225 FPS` em 240 Hz) |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Permite inibição de atalhos sob Wine Wayland (padrão `0`) |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1` (`=0` desativa) | Ativa HDR do KDE Plasma 6 ao iniciar e restaura SDR ao sair (`1` por padrão no Wayland) |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | Fila SDMA `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` (`0` por padrão em RDNA 4 / Mesa 27, `1` em RDNA 3 fora de UE/Godot/protegidos) |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | Áudio espacial 3D apenas para fones (`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`, token `spatialsound`) via metadados PipeWire e rastreamento de filter-chain; `0` em caixas de som e títulos binaurais integrados (`594650` CrySpatial) |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | HRTF OpenAL Soft opcional e não destrutivo via `ALSOFT_CONF` em cache (`0` por padrão; mantém `ALSOFT_DRIVERS=pipewire`) |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | Deslocamento de pacing DX12 em µs (`150` geral, `200` em `competitive` / `competitive-anticheat`) |
| — | `DXVK_LOW_LATENCY_OFFSET=` | Deslocamento opcional em µs mesclado em `DXVK_CONFIG` (`dxvk.lowLatencyOffset`) sem sobrescrever entradas existentes |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | Opção mesclada em `DXVK_CONFIG` (`dxvk.lowLatencyAllowCpuFramesOverlap = False\|True`) |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | Seletor explícito de modelo FSR 4 (`fp8`, `int8`, `int8_lite`, `int8_rdna2`); remove `wmma_rdna3_workaround` conflitante em RDNA 3 (`#364`) |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | `VK_AMD_anti_lag` nativo do RADV no Mesa 26.3+/27.0 (`ENABLE_LAYER_MESA_ANTI_LAG=0`; `1` por padrão em AMD) |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1` do Proton-CachyOS (`0` por padrão em RDNA 4 / `#39` e com `PROTON_VKD3D_LOWLATENCY=1`) |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Decodificação de vídeo Vulkan do Mesa 27.0 via `RADV_EXPERIMENTAL=video_decode` (`1` por padrão em AMD) |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Pilha Ultra Bleeding-Edge (Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput; `1` por padrão sem anti-cheat) |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | Opt-in para `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` em RDNA 4 (`0` por padrão para segurança da GPU) |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | Seleciona preset vkBasalt (`sharp-taa`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`) |
| — | `SAP_NO_CACHE=1` | Ignora o cache autoinvalidável de hardware/áudio/app em `steam-auto-detect` / `steam-auto-run` |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | Desativação global de todos os padrões experimentais (`USE_AFMF`, `USE_OPTISCALER`, `USE_BLEEDING_EDGE`, `USE_TRANSFER_QUEUE`, `USE_NATIVE_ANTILAG`, `USE_REFLEX_LAYER`, `USE_VK_VIDEO_DECODE`) |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Roteia Steam Controller 2026 / Puck (`28de:{1302,1303,1304,1305,1005,1007}`): `wayland-hdr` mantém Wayland+HDR + `forceinputappid` e monitor de reconexão |
| — | `BENCH=1`, `BENCH_DURATION=60` | Executa benchmark CSV silencioso do MangoHud e salva resumo JSON |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | Lançamento silencioso padrão (`NO_GUI=1`); defina `FORCE_GUI=1` ou `NO_GUI=0` para abrir a lista `kdialog`/`zenity` |
| — | `FSR_HUD=1` | Exporta variáveis indicadoras de HUD para FSR/DLSS/MLFG |
| — | `VULKAN=1` / `PRIME=1` | Anexa `-vulkan` / encapsula com `prime-run` |
| — | `GAMEID=umu-<appid>` | Resolve AppIDs do UMU / Lutris / Heroic |

### Áudio espacial 3D apenas para fones de ouvido e sinks virtuais PipeWire

- **Política:** `steam-auto-profiler` ativa o Steam Audio do Proton-CachyOS (`PROTON_SPATIAL_SOUND=1`, `WINE_SPATIAL_SOUND=1`, token de compatibilidade `spatialsound`) **somente** em saídas de fone de ouvido/headset. Alto-falantes permanecem em `0`.
- **Marcação de sinks virtuais PEQ / filter-chain:** `winepipewire.drv` lê `device.form-factor` (`PW_KEY_DEVICE_FORM_FACTOR`) diretamente do nó PipeWire. Adicione os metadados padrão em `capture.props` do seu sink virtual de fones (e execute `systemctl --user restart pipewire pipewire-pulse wireplumber`):
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  Se omitidos, `steam-auto-detect` rastreia os alvos filter-chain a jusante (`target.object`, `node.link-group`, links `pw-dump`, `pw-link -l`) e `steam-auto-run --doctor` exibe uma dica `[INFO]`.
- **Sem empilhamento duplo de HRTF:** Não sobreponha espacializadores SOFA externos do PipeWire ao Steam Audio / Windows Sonic e mantenha `USE_SPATIAL_SOUND=0` em títulos com áudio binaural integrado (ex.: `594650` CrySpatial). Equalização paramétrica (PEQ) **não** entra em conflito com HRTF e permanece ativa.

---

## Lutris, Heroic, Faugus e UMU

- **Lutris:** Habilite opções avançadas, selecione `proton-cachyos-slr` (ou sua build do Proton), desative o runtime do Lutris, prefira bibliotecas do sistema e defina o prefixo de comando como `steam-auto-run`.
- **Heroic / Faugus:** Escolha `proton-cachyos-slr` e adicione `steam-auto-run` como wrapper/prefixo de comando.
- **UMU / Protonfixes:** Exporte `PROTON_VERB=waitforexitandrun` e `GAMEID=umu-<appid>` quando necessário.

---

## Solução de Problemas

- **Travamento rápido no Wayland ou DX12:** Abra **Logs e Recuperação** no `steam-auto-ui` (ou execute `steam-auto-run --last-log APPID`) e aplique o Modo Seguro (`USE_XWAYLAND=1`, `USE_SAFEDX12=1`), ou inicie com `XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%`.
- **Títulos anti-cheat não iniciam:** Use `proton-cachyos-slr` (Steam Linux Runtime) e execute `steam-auto-run --doctor` para verificar EAC v2, `/dev/ntsync` e `vm.max_map_count`.
- **O Steam reverte opções de inicialização:** Feche o Steam completamente antes de executar `steam-auto-sync` ou `steam-auto-sync --sanitize`.
- **Comportamento do Steam Overlay no Wayland:** Por padrão, `steam-auto-run` mantém `LD_PRELOAD` limpo no Wayland nativo; defina `KEEP_OVERLAY=1` por jogo se quiser preservar o overlay da Valve (`XWAYLAND=1` apenas como fallback manual). Saídas normais `SIGTERM` (`exit_code=143`) de launchers multiestágio (como Battle.net para Overwatch 2) não acionam bloqueios falsos de estágio 1/2.
- **Limite VRR incorreto ou ausente:** Defina `VRR_CAP=<fps>` explicitamente, `VRR_CAP=0` para desativar ou `VRR_MINUS_MARGIN=1` para margem de `-6%`. No Gamescope, apenas um `VRR_CAP` explícito exporta limites DXVK/VKD3D.
- **Verificação de QoS de rede:** Execute `steam-net-boost status` (somente leitura, sem privilégios). Instale o auxiliar root com `./install.sh --with-net-boost` se desejar QoS automático por sessão.

---

Consulte [ARCHITECTURE.md](../../ARCHITECTURE.md) para detalhes internos de arquitetura, [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md) para correções diagnosticadas, [FAQ.md](../../FAQ.md) para perguntas frequentes, [English User Guide](../../USER_GUIDE.md) para o guia canônico em inglês e [i18n Index](../README.md) para todos os 27 guias localizados.
