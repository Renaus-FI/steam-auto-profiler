# Steam Auto-Profiler ユーザーガイド

> [English User Guide](../../USER_GUIDE.md) | [i18n Index](../README.md)

このガイドでは、**Steam Auto-Profiler v2.7.0** の完全なインストール手順、公式 Steam ランチャー内でのゼロタッチ・サイレントなフラットスクリーンおよび VR 起動オーケストレーション、ネイティブ Wayland + PipeWire セッション統合、`steam-auto-ui` コントロールセンター、ライブラリ同期（`localconfig.vdf`）、ベンチマーク、Steam Controller 2026 Wayland+HDR ルーティング、低遅延優先デフォルト（オプトイン `MLFG=1` / `AFMF=1` フレーム生成）、宣言的レジストリ `share/rules.json`、3 層自己無効化キャッシュ（`SAP_NO_CACHE=1`）、ヘッドホン限定 3D 空間オーディオ、RDNA 4 安定性ガード、ノイズ除去済み `dls:cas` `vkBasalt` プリセット、Proton-CachyOS `-llvm` ツールチェーンチャネル、`--dry-run --json`、`--export-diag`、`--doctor --clean-stale`、Auto-OptiScaler、KDE Plasma 6 自動 HDR、自動失効付き 3 段階スマート・クラッシュ自己復旧、Mesa シェーダーキャッシュ自動クリーンアップ、`CONSERVATIVE=1` オプトアウト、およびトラブルシューティングについて解説します。

Steam Auto-Profiler は Linux 向けの軽量な Bash/Python 製ランチャー兼コントロールセンターです。Steam AppID（または非 Steam ショートカット）を解析し、ドライバー・アップスケーラー・アンチチートに対する厳格なガードレールを備えたコンテキスト対応プロファイルを適用したうえで、既存のゲームコマンドを起動します。サードパーティ製 Proton ランタイムを同梱・注入することはありません。

---

## 動作要件

- Linux デスクトップセッション（KDE Plasma 6 / Wayland、GNOME、wlroots、または X11）、Bash 5+、Python 3.10+、Steam、および標準コアユーティリティ。
- コントロールセンター用ネイティブ GUI（任意）：`PyQt6` または `PySide6`（未導入時は依存関係ゼロの標準ライブラリ `curses` TUI に自動フォールバック）。
- 起動前チェックリストダイアログ（任意）：`kdialog` または `zenity`。
- サイレント・フレームタイムベンチマーク（任意）：`mangohud`。
- セッションネットワークヘルパー（任意）：`tc`、`ip`、`ethtool`（`sudo` は `--with-net-boost` のインストール時のみ必要）。

---

## インストールとアップデート

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
./install.sh
```

`./install.sh` は 8 つの実行ファイルすべて（`steam-auto-run`、`steam-auto-detect`、`steam-auto-sync`、`steam-net-boost`、`vr-run`、`steam-auto-ui`、`steam-auto-clean-shaders`、`steam-auto-proton-update`）を `~/.local/bin` にコピーし、共有の宣言的レジストリ `share/rules.json` を `~/.local/share/steam-auto-profiler/rules.json` にインストールします。さらにデスクトップエントリ（`~/.local/share/applications/steam-auto-profiler.desktop`）を配置し、`~/.config/steam-auto-profiler/profiles` を作成し、ノイズ除去済み `dls:cas` の vkBasalt プリセット全 6 種（`sharp-taa.conf` を含む `sharp-taa`、`competitive`、`standard`、`vivid`、`shooter`、`oled-clean`、デフォルト `depthCapture = off`、`enableOnLaunch = True`、`VKBASALT_TOGGLE_KEY=Pause`）を追加します。`~/.local/bin` が `PATH` に含まれていることを確認してください。

インストーラーのオプションフラグは組み合わせ可能です：

```bash
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync --with-steam-controller --with-mesa-hook --with-proton-updater --with-completions --with-man
```

- `--with-net-boost`：`/usr/local/bin/steam-net-boost`（および他スクリプトのシステムコピー）、`/usr/local/share/steam-auto-profiler/rules.json`、ならびに `steam-net-boost` 専用の最小権限パスワードなし `sudoers` ルールをインストールします。
- `--compat-cachy-run`：古い `/usr/local/bin/cachy-run.bak` を削除し、`steam-auto-run` への転送シム `/usr/local/bin/cachy-run` をインストールします。
- `--with-auto-sync`（`--enable-auto-sync`）：検出されたすべての Steam ライブラリを監視する systemd ユーザーウォッチャー `steam-auto-profiler-sync.path` と対応する oneshot サービスをインストール・有効化します。
- `--with-proton-updater`：Proton-CachyOS SLR（`gcc` または `--toolchain llvm` ビルド）向けの日次アップデーター `steam-auto-proton-update.timer`（systemd ユーザーユニット）をインストール・有効化します。
- `--with-steam-controller`：Steam Controller 2026（`Triton`/`Proteus`）および Wireless Steam Puck（`28de:{1302,1303,1304,1305,1005,1007}`）用の `/etc/udev/rules.d/61-steam-controller-2026.rules` をインストールします。`ACTION!="remove"`、`uaccess`/`uucp` の `usb` + `hidraw` + `ttyACM*` ファームウェア権限、`ID_MM_DEVICE_IGNORE=1`（`ModemManager` 無視）、および低遅延のための USB セレクティブサスペンド無効化（`power/control=on`、`power/autosuspend=-1`）を一貫して設定します。
- `--with-mesa-hook`：`/usr/local/bin/steam-auto-clean-shaders` および `mesa`、`mesa-git`、`lib32-mesa`、`lib32-mesa-git` の `Upgrade` 時に発火する `/etc/pacman.d/hooks/95-steam-auto-profiler-mesa-shaders.hook` をインストールし、Mesa 更新時に古いシェーダーキャッシュを自動消去します。
- `--with-completions`：全 8 コマンドの `bash`、`zsh`、`fish` 補完を XDG ユーザー補完ディレクトリ（`--system` 併用時は `/usr/share/...`）にインストールします。
- `--with-man`：全 8 コマンドの `man(1)` ページを `~/.local/share/man/man1/`（`--system` 併用時は `/usr/share/man/man1/`）にインストールします。
- `--system`：任意の補完および man ページをユーザー XDG ディレクトリではなくシステムの `/usr/share/...` にインストールします。
- `--uninstall`：インストール済みのバイナリ、`rules.json`、デスクトップエントリ、任意の補完/man ページ、ネットワークヘルパー/sudoers ルール、Steam Controller udev ルール、Mesa pacman フック、互換シム、および systemd ユーザーユニットを削除します。

既存のチェックアウトを更新するには：

```bash
git pull --ff-only
./install.sh --with-net-boost --compat-cachy-run --with-auto-sync
```

ゲームを同期する前にホストの準備状態を確認します：

```bash
steam-auto-run --doctor
```

古いキャッシュや失効した復旧状態を掃除しながら診断することもできます：

```bash
steam-auto-run --doctor --clean-stale
```

---

## エンドツーエンド起動パイプライン

1. **AppID 解決：** `SteamAppId`、`STEAM_COMPAT_APP_ID`、次に `GAMEID`（Lutris/Heroic/UMU 向けの `umu-` プレフィックスを除去）を確認します。
2. **ライブラリおよびショートカット検出：** `steam-auto-detect` は Steam ルートと `libraryfolders.vdf` 内のセカンダリライブラリを検索し、`appmanifest_<APPID>.acf` を読み取るか、バイナリ形式の `userdata/*/config/shortcuts.vdf` に読み取り専用でフォールバックしたのち、最大 10 階層までの単一パス `find` を実行します（`screenshots`、`saves`、`logs`、`shadercache`、`workshop`、`movies`、`videos`、`localization` は除外）。
3. **5 段階の分類優先順位：**
   - **1. `competitive-anticheat`：** 既知の競技向け AppID、またはアンチチートランタイム（EAC、BattlEye、Ricochet、ACE、GameGuard、XIGNCODE など）を検出。OptiScaler、MLFG、vkBasalt、非同期 DXVK を無効化し、低遅延とセッションネットワーク QoS を有効化します。
   - **2. `vr`：** `openvr_api.dll`/`openvr_api.so`、`openxr_loader.dll`/`libopenxr_loader.so*`、`*.vrmanifest`、またはショートカットの `vr-run`/`-vr` フラグを検出。`AUTO_IS_VR=1` をエクスポートします。
   - **3. `native-fsr4` / `native-fsr`：** モジュール型 FidelityFX SDK 3.1+（`amd_fidelityfx_upscaler_*.dll`、`amd_fidelityfx_framegeneration_dx12.dll`、`amdxcffx64.dll`）。ドライバーレベルの FSR4 アップグレードを有効化します（`PROTON_FSR4_UPGRADE=1`、AMD RDNA 3 では `PROTON_FSR4_RDNA3_UPGRADE=1`）。
   - **4. `legacy-upscaler`：** レガシー DLSS（`nvngx_dlss*.dll`）、XeSS（`libxess*.dll`）、Streamline（`sl.interposer.dll`）、または FSR 2/3.0 の DLL を検出。`AUTO_OPTISCALER=1` をマークし、`AUTO_UPSCALER_INFO` にガイダンスを設定します。
   - **5. `standard`：** 安全なネイティブ Wine Wayland + 低遅延 VRR プロファイル。
4. **VRR リフレッシュレート上限：** 明示的な `VRR_CAP=<fps>` が常に優先されます（`VRR_CAP=0` で上限無効）。未指定時は `kscreen-doctor`（KDE Plasma 6 のアクティブ `*` モードまたは従来の `Hz`）、`wlr-randr`、または `xrandr` でアクティブな表示リフレッシュレートを取得し、デフォルトで 1:1 適用します（240 Hz なら `240 FPS`）。任意の `-6%` VRR 安全マージン（`hz * 94 / 100`、例：240 Hz で `225 FPS`）を使うには `VRR_MINUS_MARGIN=1` を有効にします。Gamescope セッションでは、`VRR_CAP` を明示しない限り DXVK/VKD3D の上限は省略されます。
5. **相互排他ガードレールとスマートデフォルト（`v2.7.0`）：**
   - **FSR 4 / OptiScaler + vkBasalt：** `PROTON_FSR4_UPGRADE=1`、`PROTON_FSR4_RDNA3_UPGRADE=1`、または `USE_OPTISCALER=1` が有効な場合は常に `ENABLE_VKBASALT=0` を強制します（二重シャープニングと HDR10 クリッピングを防止）。
   - **MLFG + 低遅延 / VRR 上限：** `MLFG=1`（`USE_MLFG=1`）は `ENABLE_LAYER_MESA_ANTI_LAG=0`、`LOW_LATENCY_LAYER=0`、`LOW_LATENCY_LAYER_REFLEX=0`、`PROTON_DXVK_LOWLATENCY=0`、`PROTON_VKD3D_LOWLATENCY=0` をエクスポートし、`DXVK_FRAME_RATE`、`VKD3D_FRAME_RATE`、`DXVK_FRAME_PACE` を解除し、AMD RDNA 3 では `DXIL_SPIRV_CONFIG=wmma_rdna3_workaround` をエクスポートします。`USE_MLFG=0` かつ VRR 上限が有効な場合は `DXVK_FRAME_PACE=low-latency-vrr` をエクスポートします。
   - **共有宣言的レジストリと 3 層自己無効化キャッシュ：** 共通の GPU PCI ID、アンチチート AppID、廃止・管理対象 Proton 変数セット、vkBasalt プリセット名、AppID ごとのガードは `share/rules.json`（フェイルオープンなインラインフォールバック付き）に一元管理されます。`steam-auto-detect` は自己無効化型の 3 層キャッシュ（`hw.env`、`audio.env`、`app-<APPID>.env`）を保持し、`SAP_NO_CACHE=1` でいつでもバイパスできます。
   - **ドライバーレベルの AMD RADV デフォルト（`competitive-anticheat` を含む全クラスで安全）：** RDNA 4 / Mesa 27 ではデフォルトで `USE_TRANSFER_QUEUE=0`（RDNA 3 の非 UE・非 Godot・非ガード対象タイトルでは `1`；オプトイン `TRANSFER_QUEUE=1` で `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true` を設定）。`USE_NATIVE_ANTILAG=1`（AMD で `USE_MLFG=0` のとき Mesa 26.3+/27.0 ネイティブ `VK_AMD_anti_lag` を有効化し `ENABLE_LAYER_MESA_ANTI_LAG=0` を設定）。`USE_VK_VIDEO_DECODE=1`（AMD で重複除去済み `RADV_EXPERIMENTAL=video_decode`）。実験的な RDNA 4 コンピュートフラグ（`hic,bfloat16,msrtss`）は GPU ハング安全のため `RADV_EXP_COMPUTE=1` の背後でオプトイン化されています。
   - **Ultra Bleeding-Edge デフォルト（`USE_BLEEDING_EDGE=1` / `BLEEDING_EDGE=0|1`）：** 非アンチチートの Proton タイトル（`AUTO_CLASS != competitive-anticheat`、`AUTO_NATIVE_LINUX == 0`、ガード対象外）でデフォルト有効となり、`VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer`、`VKD3D_FEATURE_LEVEL=12_2`、`VKD3D_SHADER_MODEL=6_8`、`PROTON_DXVK_LOWLATENCY=1` + `PROTON_VKD3D_LOWLATENCY=1`（`VKD3D_LOW_LATENCY_OFFSET=150` 一般 / `200` 競技向け）、RDNA 4 で `PROTON_FSR4_UPGRADE=1`（RDNA 3 の Proton-CachyOS では `PROTON_FSR4_UPGRADE=1` + `PROTON_FSR4_RDNA3_UPGRADE=1`）、任意の `PROTON_FSR4_MODEL`/`FSR4_MODEL`（`fp8`、`int8`、`int8_lite`、`int8_rdna2`；RDNA 3 では `#364` に従い競合する `wmma_rdna3_workaround` を自動除去）、ヘッドホン PipeWire シンク時の `PROTON_SPATIAL_SOUND` + `WINE_SPATIAL_SOUND` 自動設定、AMD での `PROTON_NATIVE_AGS=1`、`PROTON_USE_WOW64=1`（`wow64`）、および `WAYLANDDRV_RAWINPUT=1`（`USE_XWAYLAND=0`、`GAMESCOPE_SESSION=0`、Steam Controller モード `off` の場合**のみ**）をエクスポートします。`competitive-anticheat`、`AppID 594650`、ネイティブ Linux ゲームでは強制無効（`=0`）。Vulkan 1.3 未満のレガシー非 AC GPU では `PROTON_DXVK_SAREK=1`（`dxvksarek`）を自動選択します。THE FINALS（`2073850`）には Proton-CachyOS `11.0-20261203`/`20261204` 向けのバージョン認識 XWayland ガード（`#369`）が組み込まれています。
   - **Reflex -> Anti-Lag 2 レイヤー（`USE_REFLEX_LAYER=0|1` / `REFLEX_LAYER=0|1`）：** RDNA 4（上流 `Korthos-Software/low_latency_layer#39`）および `PROTON_VKD3D_LOWLATENCY=1` 有効時はデフォルトで無効（`LOW_LATENCY_LAYER=0`）。安全に動作する旧世代 AMD の非アンチチートタイトル（`sl.reflex.dll`、`sl.interposer.dll`、`nvngx_dlss*.dll` 同梱）でのみ自動有効化されます。`MLFG=1`、`competitive-anticheat`、ネイティブ Linux では強制無効です。
   - **Auto-OptiScaler（AMD RDNA 3/4 の `legacy-upscaler` で `AUTO_OPTISCALER=1`）：** ネイティブ FSR 3.1+ を持たず DLSS/XeSS/FSR 2 DLL を含む AMD RDNA 3/4 の非アンチチート Proton タイトルで `USE_OPTISCALER=1`（`PROTON_USE_OPTISCALER=1`、`PROTON_OPTISCALER_STREAMLINE=1`、`ENABLE_VKBASALT=0`）を自動有効化し、`USE_AFMF=1`（`DISABLE_AFMF=1`）と相互排他にしてスワップチェーン上の重複を防ぎます。`competitive-anticheat`、`AppID 594650`、`2483190`、`548430`、ネイティブ Linux では強制オフです。`OPTISCALER=0`、`USE_OPTISCALER=0`、`CONSERVATIVE=1` でいつでもオプトアウトできます。
   - **Unreal Engine 4/5 および RDNA 4 コンピュートリング安定性ガード（`AUTO_ENGINE_UE=1`）：** UE4/UE5 構成を検出し、明示指定がない限り AMD RADV で `USE_TRANSFER_QUEUE=0`・`USE_BLEEDING_EDGE=0` をデフォルト適用します（`PROTON_FSR4_UPGRADE=1`、`RADV_PERFTEST=sam`、安全な `VKD3D_CONFIG` は維持）。Forza Horizon 6（`2483190`）と Deep Rock Galactic（`548430`）には専用の RDNA 4 ハング防止ガードを適用します。
   - **低遅延優先フレーム生成（デフォルト `USE_MLFG=0`、`USE_AFMF=0`、`DISABLE_AFMF=1`）：** DX11/DX12 の低遅延ペーシング（`PROTON_DXVK_LOWLATENCY=1`、`PROTON_VKD3D_LOWLATENCY=1`）を維持するため、`MLFG` とユーザー空間 `afmf-linux`（`VK_LAYER_AFMF`、`enable_environment: {"AFMF_ENABLE": "1"}`）はいずれもデフォルト無効です。非アンチート・非 VR タイトルで `AFMF=1` / `USE_AFMF=1` を明示オプトインすると、`AFMF_ENABLE=1`、`AFMF_PACING=1`、`AFMF_PRESENT_MODE=auto`（Gamescope 下では `AFMF_GAMESCOPE=1`）をエクスポートし、`PROTON_VKD3D_LOWLATENCY` を無効化し、`DXVK_FRAME_RATE` / `VKD3D_FRAME_RATE` を `floor(VRR_CAP / 2)`（例：240 Hz VRR でベース `120 FPS`）に半減させます。`competitive-anticheat`、`AppID 594650`、`vr`、`vr-run` では `DISABLE_AFMF=1` が強制ロックされます。
   - **明示的 `=0` オプトアウト、`CONSERVATIVE=1`、プロファイル継承：** 短縮指定（`AFMF=0`、`OPTISCALER=0`、`AUTO_HDR_SWITCH=0`、`BLEEDING_EDGE=0`、`TRANSFER_QUEUE=0`、`NATIVE_ANTILAG=0`、`REFLEX_LAYER=0`、`VK_VIDEO_DECODE=0`）または `.env` キー（`USE_*=0`）でスマートデフォルトを上書きでき、`CONSERVATIVE=1`（`USE_CONSERVATIVE=1`）ですべての実験的デフォルトを一括無効化できます。古い `.env` にない新キーは現行デフォルトを自動継承します。
   - **ネイティブ Wayland オーバーレイと PipeWire セッションルーティング：** `$XDG_CONFIG_HOME/environment.d/*.conf` から安全なセッションキーを優先順位（`Caller Env > Per-Game .env > environment.d > Smart Defaults`）に従って読み込み、公式 Steam ランチャー内でネイティブ `winewayland.drv` + PipeWire（`PROTON_ENABLE_WAYLAND=1`、`PROTON_USE_WAYLAND=1`、`SDL_VIDEO_DRIVER=wayland`、`PROTON_USE_PIPEWIRE=1`、`SDL_AUDIO_DRIVER=pipewire`、`ALSOFT_DRIVERS=pipewire`）と動的 `PROTON_DISCORD_BRIDGE=1`（Discord/Vesktop/Equibop の IPC ソケット検出時；`SAP_DISCORD_IPC=0|1` で上書き可）を維持します。継承された `MESA_SHADER_CACHE_MAX_SIZE` を尊重し（未設定時のみ `16G`）、デフォルトでは `LD_PRELOAD` をクリーンに保ちます（`KEEP_OVERLAY=1` で保持、`NO_OVERLAY=1` で無効化）。
   - **ゼロタッチ・サイレント起動と XWayland SDL 分離：** デフォルトは `NO_GUI=1` で、`kdialog`/`zenity` のダイアログなしで即座に起動します（`FORCE_GUI=1` または `steam-auto-run --configure <APPID>` で表示）。`USE_XWAYLAND=1` 時には `SDL_VIDEODRIVER=x11` と `SDL_VIDEO_DRIVER=x11` の両方を明示エクスポートし、`wayland` 設定の漏れを防ぎます。
   - **Hunt: Showdown 1896（`AppID 594650`）互換ガード：** `competitive-anticheat`、`USE_XWAYLAND=1`、`USE_SAFEDX12=1`、`PROTON_NATIVE_AGS=0`、`LOW_LATENCY_LAYER=0`、`USE_MLFG=0`、`USE_BLEEDING_EDGE=0`、`USE_NET_OPT=1` を強制します。ビルトインの CrySpatial バイノーラル音響を持つため、3D 空間オーディオ注入は `0` のままにします。また `vkBasalt` の `SHARPEN=1` はオプトインで利用できますが、Crytek / EAC によるインジェクション・オーバーレイ制限リスクに注意して自己責任で使用してください。`steam-auto-run --doctor` と `steam-auto-ui` は `config/config.vdf` の `CompatToolMapping` を点検し、`proton-cachyos*` や未設定の場合は Valve の `Proton 11.0-2` または `Proton Hotfix` を推奨します。
   - **Steam Controller 2026 & Wireless Steam Puck（`USE_STEAM_CONTROLLER=auto|wayland-hdr|xwayland|off`）：** `auto`（デフォルト）は `/sys/bus/usb/devices/*` および `/sys/class/hidraw/*`（BLE を含む）経由で Valve 2026 ハードウェア（`28de:{1302,1303,1304,1305,1005,1007}`）を検出し、Wayland では `wayland-hdr`（X11 では `xwayland`）を選択します。`wayland-hdr` はネイティブ `winewayland.drv` + OLED HDR10（`USE_XWAYLAND=0`、`PROTON_ENABLE_WAYLAND=1`、`DXVK_HDR=1`、`PROTON_USE_SDL=0`、`PROTON_PREFER_SDL=0`、`PROTON_NO_STEAMINPUT=0`、`sdlinput` 除外）を維持し、バックグラウンド監視で `steam steam://forceinputappid/<APPID>` を適用（約 3 秒後・約 8 秒後の確認）して `udevadm` でスリープ復帰・再接続時に再適用し、終了時は統一 `EXIT`/`INT`/`TERM` トラップでデスクトップレイアウト（`steam://forceinputappid/413080` -> `0`）を復元します。`xwayland` はフォールバック、`off`（`0`）は無効化（従来の `1` も互換対応）。
   - **モダン DX12 + Safe DX12：** `USE_SAFEDX12=0` のとき AMD で `PROTON_NATIVE_AGS=1` および `VKD3D_CONFIG=descriptor_heap,dxr12,force_bindless_texel_buffer` をエクスポートします（`SAFEDX12=1` では `VKD3D_CONFIG=dxr12` とし `vkd3dbindlesstb` を省略）。
6. **Compat トークンのマッピングと廃止変数のパージ：** 管理対象機能は既存のユーザー設定を上書きせず、`PROTON_ADD_CONFIG` と `STEAM_COMPAT_CONFIG` の両方に追記されます：`wayland`、`sdlinput`、`nativeags`、`noopwr`、`vkd3dbindlesstb`、`dxvksarek`、`dxvklowlatency`、`vkd3dlowlatency`、`lowlatencylayer`、`localshadercache`、`pipewire`、`spatialsound`、`fsr4`、`wow64`、`mlfg`、`ffx4`、`vkreflex`、`nontsync`、`nowmdecoration`。`share/rules.json` の `retired_proton_vars` に列挙された廃止済み Proton/Wine 環境変数は、起動時に自動的にパージされ、`steam-auto-sync --sanitize` 実行時にも削除されます。
7. **KDE Plasma 6 自動 HDR（Wayland でデフォルト `AUTO_HDR_SWITCH=1`）：** Gamescope 外かつ非 XWayland で `kscreen-doctor` が利用でき、`DXVK_HDR=1`（または `USE_HDR=1`）の場合に自動有効化されます。`kscreen-doctor -o` でプライマリ有効出力を確認し、すでに HDR ならフリッカーなしの no-op、SDR なら起動前に HDR へ切り替え、`EXIT`/`INT`/`TERM` トラップで終了時に SDR へ戻します。`AUTO_HDR_SWITCH=0` または `DXVK_NO_HDR=1` でオプトアウトできます。
8. **サイレント・フレームタイムベンチマーク（`BENCH=1`）：** MangoHud を非表示 CSV モード（`no_display,autostart_log=1,log_duration=${BENCH_DURATION:-60}`）で実行し、終了時にフレームタイムを解析して `Avg FPS`、`1% Low FPS`、`P99 (ms)` を `~/.config/steam-auto-profiler/benchmarks/<APPID>.json` に追記し、一時 CSV を削除します。
9. **3 段階エスカレーション自己復旧クラッシュリカバリー：** `60s` 未満の非ゼロ終了（`SAP_CRASH_THRESHOLD_SEC` で変更可、UE4 `CrashReportClient.exe` の遅延終了にも対応）、カーネルの `amdgpu` GPU ハング/リングタイムアウト（`journalctl`）、Wine/Proton セグフォールト（`coredumpctl`）、`CrashReportClient` / `VkResult` / `EXCEPTION_ACCESS_VIOLATION` シグネチャ（ラッパーが `exit_code=0` を返した場合も含む）を自動検知し、AppID ごとに決定論的にエスカレーションします：
   - **失敗 1 -> Stage 1（`SAFE_LAYERS`）：** 実験的フラグ（`AFMF`、`OptiScaler`、`BLEEDING_EDGE`、`TRANSFER_QUEUE`、`VK_VIDEO_DECODE`、`REFLEX_LAYER`）が有効だった場合、それらをすべて `=0` として保存し、該当ゲームの Steam シェーダーキャッシュ（`mesa_shader_cache_sf`、`VKD3D_shader_cache`、`DXVK_state_cache`、`radv_builtin_shaders`）を消去し、`$XDG_STATE_HOME/steam-auto-profiler/recovery-<APPID>.state` に `RECOVERY_STAGE=1` / `RECOVERY_MODE=SAFE_LAYERS` を記録します。6 フラグすべてが既に `0` だった場合は冗長な Stage 1 をスキップして直接 Stage 2 へ進みます。
   - **失敗 2 -> Stage 2（`CONSERVATIVE_XWAYLAND`）：** `CONSERVATIVE=1`、`USE_SAFEDX12=1`、`USE_XWAYLAND=1`、`PROTON_ENABLE_WAYLAND=0`、`PROTON_USE_WOW64=0`、`PROTON_FSR4_UPGRADE=0`、`RADV_PERFTEST=sam` にエスカレーションします（`RECOVERY_STAGE=2`）。
   - **失敗 3+ -> Stage 3（`SAFE_BASELINE`）：** `USE_SAFE_BASELINE=1` を保存し、任意の Proton/DXVK/VKD3D 上書きを最小限のクリーンな Proton デフォルトまで削ぎ落とします（`RECOVERY_STAGE=3`）。
   - 正常なセッション（`>= 120s`、`exit_code=0`、クラッシュシグナルなし）後に連続クラッシュカウンタは自動リセットされますが、復旧に成功した `.env` オーバーライドは**保持**されます。復旧状態ファイルは Proton または Mesa のバージョン更新時、あるいは 30 日経過後に自動失効して `recovery-archive/` へアーカイブされます。両方消去するには `steam-auto-run --reset <APPID>`（または `steam-auto-ui` の **Reset Profile**）を使用してください。Steam Controller 2026 のデスクトップレイアウト復元（`413080` -> `0`）はクラッシュ時も含め `EXIT` トラップで無条件に実行されます。
10. **スケジューラーとネットワークのライフサイクル：** `game-performance` -> `powerprofilesctl launch -p performance --` -> `gamemoderun`（`ananicy-cpp.service` が非アクティブな場合のみ）-> 直接実行の順で起動し、任意で `PRIME=1`（`prime-run`）にも対応します。`USE_NET_OPT=1` の場合、`steam-net-boost` は静的 root CAKE および HTB + leaf CAKE 階層を保持しながら、`flock` 付き参照カウント方式で `on`/`off` を実行します。

---

## 統合コントロールセンター（`steam-auto-ui`）

デスクトップのアプリケーションメニュー、`steam-auto-run --ui`、またはコマンドラインから `steam-auto-ui` を起動します：

```bash
steam-auto-ui                 # Qt6 GUI (PyQt6/PySide6) または curses TUI を自動検出
steam-auto-ui --gui           # ネイティブ Qt6 GUI ウィンドウを強制起動
steam-auto-ui --tui           # 標準ライブラリ curses TUI を強制起動（SSH 経由でも動作）
steam-auto-ui --lang ja       # UI 言語を明示指定して起動（27 言語対応）
steam-auto-ui --check         # ヘッドレス自己診断を実行（JSON 診断情報を出力）
```

`steam-auto-ui` は `LC_ALL` / `LC_MESSAGES` / `LANG` からシステムロケールを自動検出し、Qt6 GUI のライブ言語ドロップダウン（`curses` TUI では `L` ホットキー）から再起動なしで 27 言語すべてをリアルタイムに切り替えられます。

### 5 つの同期ビュー

1. **ゲームとプロファイル：** Steam タイトルおよび読み取り専用非 Steam `shortcuts.vdf` エントリのフィルター可能な一覧（`AppID`、`Game Name`、`Source`、`Auto Class`、`Synced`、`Profile`）、アップスケーラー SDK バッジ（`AUTO_UPSCALER_INFO`）、全 18 個のプロファイルコントロール（`AFMF Frame Generation (afmf-linux)` のロック/ツールチップ、`Transfer Queue`、`Native RADV Anti-Lag`、`Reflex -> Anti-Lag 2`、`Vulkan Video Decode`、`Ultra Bleeding-Edge`、`CachyOS game-performance Wrapper`、4 モードの `Steam Controller 2026 / Puck Routing` セレクターを含む）+ `VRR_CAP` のスマートデフォルト事前入力とリアルタイム相互排他検証、5 つのクイックプリセット（`Bleeding-Edge Experimental (Default)`、`Balanced Modern`、`Safe Anti-Cheat`、`Wayland + HDR`、`Conservative`）、ディスクへ書き込まずにインメモリで `steam-auto-run --dry-run` と `Guard:` 通知を表示する **Resolved Effective Env** プレビューパネル、`Dry-Run Preview`、`Benchmarks` ジャンプボタン、`Reset Profile`。
2. **システムとテレメトリ：** `steam-auto-run --doctor` のノンブロッキングライブ表示、`scxctl get` / `sched_ext` 状態、インストール済みスタックバージョン（`mesa-git`/`mesa`、`proton-cachyos-slr`、`wivrn-server`、`xrizer-git`/`xrizer`、`mangohud`）、シェーダーキャッシュ使用量（`~/.cache/mesa_shader_cache*`、`radv_builtin_shaders*`）、`/var/log/pacman.log` の git/AUR ダウングレード警告、GPU VRAM・使用率・温度、`tc -s qdisc` の LAN（`10:`）対 WAN（`20:`/root）スループットおよび `av_delay`、`vr-mode status`。
3. **ライブラリ同期：** Steam の稼働状態を監視するライブ保護バナーと、`--report`、`--sanitize --dry-run`、`--sanitize`（Steam 稼働中はブロック）、`--migrate-cachy-run` のワンクリック操作。
4. **ログと復旧：** `last-launch.log` および `last-<APPID>.log` の閲覧、`crash_hint` 警告の確認、ワンクリックでのセーフモード適用（`USE_XWAYLAND=1`、`USE_SAFEDX12=1`）。
5. **ベンチマーク：** `BENCH=1` フレームタイム計測結果のフィルター可能な並列比較表（`Avg FPS`、`1% Low FPS`、`P99 (ms)`、`Samples`、`FSR4`、`MLFG`、`XWayland`、`SafeDX12`、`VRR Cap`）。

---

## VR オーケストレーション（`vr-run`）

VR タイトルの Steam **プロパティ > 一般 > 起動オプション** に以下を設定します：

```text
vr-run %command%
```

- 引き継がれたフラットスクリーン向け上書き設定を除去し（`DXVK_FRAME_RATE`、`VKD3D_FRAME_RATE`、`DXVK_FRAME_PACE`、`PROTON_ENABLE_WAYLAND`、`PROTON_USE_WAYLAND`、`ENABLE_LAYER_MESA_ANTI_LAG`、`ENABLE_VKBASALT`、`PROTON_MLFG_UPGRADE`、`MLFG_UPGRADE`、`AFMF_ENABLE`、`AFMF_GAMESCOPE`、`AFMF_PACING`、`AFMF_PRESENT_MODE`）、`DISABLE_AFMF=1` を明示エクスポートします。
- `MESA_VK_DEVICE_SELECT` により最大 VRAM の専用 GPU を自動選択し、AMD GPU では `AMD_VULKAN_ICD=RADV` / `RADV_PERFTEST=sam` を設定します。
- WiVRn および xrizer の OpenXR/OpenVR パス（`~/.local/share/wivrn-slr/openxr_wivrn.json`、`/usr/share/openxr/1/openxr_wivrn.json`、`/opt/xrizer`、`~/.local/share/xrizer`、`~/.config/openvr`、`$XDG_RUNTIME_DIR/wivrn`）を動的に検出し、明示的なユーザー上書きを壊さずに `XR_RUNTIME_JSON`、`VR_OVERRIDE`、`PRESSURE_VESSEL_FILESYSTEMS_RO`、`PRESSURE_VESSEL_FILESYSTEMS_RW`、`LD_LIBRARY_PATH` を構成します。
- `vr-mode` がインストールされている場合、`${XDG_RUNTIME_DIR:-/tmp}/vr-run.sessions` で（`flock` を用いて）`vr-mode on` / `vr-mode off` を参照カウント管理します（`VR_AUTO_MODE=0` で無効化）。
- `ananicy-cpp` 対応の同一スケジューラーチェーン（`game-performance` -> `powerprofilesctl` -> `gamemoderun` -> 直接 `exec`）で起動します。
- 解決後の環境変数はいつでも `vr-run --dry-run` で確認できます。診断バンドル出力には `steam-auto-run --export-diag --vr` を使用します。

`steam-auto-run` は SteamVR（`250820`）および `-vr`/`--vr` 起動を自動的にバイパスし、`steam-auto-sync` は VR タイトルへ自動的に `vr-run %command%` を割り当てて保持します。

---

## Steam ライブラリ同期（`steam-auto-sync`）

`localconfig.vdf` へ書き込む前に Steam を完全に終了してください：

```bash
steam-auto-sync --report              # ライブラリ + shortcuts.vdf の読み取り専用監査
steam-auto-sync --print-library-paths # 検出されたすべての Steam ライブラリを表示
steam-auto-sync --dry-run             # 編集内容をプレビュー
steam-auto-sync                       # steam-auto-run / vr-run を注入
steam-auto-sync --sanitize --dry-run  # レガシーフラグ整理のプレビュー
steam-auto-sync --sanitize            # 煩雑・孤立フラグと廃止変数を整理（エイリアス：--clean）
steam-auto-sync --migrate-cachy-run   # 旧 cachy-run プロファイルを移行
steam-auto-sync --remove              # steam-auto-run ラッパーを削除
```

- タイムスタンプ付きバックアップ `localconfig.vdf.bak.*` は `--keep-backups N` で自動整理されます（デフォルト `10`、`0` ですべて保持）。
- 特定の AppID を除外するには、`~/.config/steam-auto-profiler/ignore_appids.txt` に 1 行 1 件で記載します（`#` コメント可）。
- systemd 自動同期ウォッチャー（`./install.sh --with-auto-sync` または `steam-auto-sync --install-systemd`）は、Steam マニフェスト変更時に `steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300` を実行します。

---

## Proton-CachyOS SLR アップデーター（`steam-auto-proton-update`）

`steam-auto-proton-update` は Proton-CachyOS SLR ビルドの取得・更新およびツールチェーン切り替えを自動化します：

```bash
steam-auto-proton-update --toolchain gcc          # 標準 GCC ビルドを取得・更新
steam-auto-proton-update --toolchain llvm         # 実験的 LLVM (-llvm) ビルドを取得・更新
steam-auto-proton-update --set-toolchain llvm     # proton-updater.conf に永続保存
steam-auto-proton-update --audit-contract         # ランタイム互換コントラクトを監査
```

`./install.sh --with-proton-updater` で日次タイマー（`steam-auto-proton-update.timer`）を有効化できます。

---

## CLI およびプロファイルリファレンス

### コマンド一覧

| 用途 | コマンド |
| --- | --- |
| システム準備状態の監査 | `steam-auto-run --doctor [--clean-stale]`（エイリアス `--check-system`） |
| 診断バンドルのエクスポート | `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` |
| Steam Input レイアウト再適用 | `steam-auto-run --reapply-input <APPID\|0>` |
| コントロールセンター起動（GUI/TUI） | `steam-auto-ui [--gui\|--tui\|--check] [--lang CODE]` または `steam-auto-run --ui` |
| ゲームの解析（人間向け表示） | `steam-auto-run --inspect APPID` |
| ゲームの解析（JSON） | `steam-auto-detect --inspect --json APPID` |
| プロファイルの対話的再設定 | `steam-auto-run --configure APPID` |
| 解決済み起動環境のプレビュー | `steam-auto-run --dry-run [--json] APPID` |
| 保存済みプロファイルのリセット | `steam-auto-run --reset APPID` |
| 保存済みプロファイルの一覧表示 | `steam-auto-run --list-profiles` |
| 最新の起動ログを表示 | `steam-auto-run --last-log [APPID]` |
| VR 起動環境のプレビュー | `vr-run --dry-run` |
| Mesa/Steam シェーダーキャッシュ掃除 | `steam-auto-clean-shaders [--dry-run] [--user USER]` |
| Proton-CachyOS 更新・監査 | `steam-auto-proton-update [--toolchain gcc\|llvm] [--set-toolchain MODE] [--audit-contract]` |
| ネットワークヘルパー確認（読み取り専用） | `steam-net-boost status [IFACE]` |

### 保存済み `.env` プロファイルキーと環境変数上書き

プロファイルファイルは `~/.config/steam-auto-profiler/profiles/<APPID>.env` に保存され、許可リスト方式の `KEY=VALUE` 形式のみを受け付けます（シェルコマンド置換や未知のキーは安全に無視されます）：

| `.env` キー | 環境変数上書き | 効果 |
| --- | --- | --- |
| `USE_XWAYLAND=1` | `XWAYLAND=1` | ネイティブ Wine Wayland ではなく XWayland を強制 |
| `USE_FSR4=0` | `FSR4=0` | ドライバーレベルの FSR 4 アップグレードを無効化（デフォルト `1`） |
| `USE_MLFG=0\|1` | `MLFG=0\|1` / `PROTON_MLFG_UPGRADE=1` | オプトインのフレーム生成（低遅延優先のためデフォルト `0`）。有効時は `PROTON_VKD3D_LOWLATENCY`、Anti-Lag、AFMF、VRR 上限を無効化 |
| `USE_AFMF=0\|1` | `AFMF=0\|1` | オプトインの `VK_LAYER_AFMF` フレーム生成（デフォルト `0`）。有効時は `PROTON_VKD3D_LOWLATENCY` を無効化し VRR 半減上限を適用。`MLFG=1` と相互排他。アンチチート / `594650` / VR では強制オフ |
| `USE_OPTISCALER=0\|1` | `OPTISCALER=0\|1` | OptiScaler ブリッジ（AMD RDNA 3/4 の `legacy-upscaler` で自動 `1`、`competitive-anticheat` では強制オフ） |
| `USE_SHARPEN=1` | `SHARPEN=1`（`RCAS=1`） | vkBasalt シャープニングを有効化（FSR 4 または OptiScaler 有効時は無効。`594650` では Crytek/EAC 注意事項付きオプトイン） |
| `SHARPEN_PRESET=<name>` | `SHARPEN_PRESET=<name>` | vkBasalt プリセット選択（`sharp-taa`、`competitive`、`standard`、`vivid`、`shooter`、`oled-clean`） |
| `USE_SAFEDX12=1` | `SAFEDX12=1` | 実験的な `VKD3D_CONFIG` フラグと `vkd3dbindlesstb` トークンを省略 |
| `USE_NET_OPT=1` | `NETOPT=1` | `steam-net-boost` によるセッションネットワーク QoS を有効化 |
| `USE_SDL=1` | `SDL=1` | ネイティブ SDL / Steam Input エミュレーションを優先 |
| `USE_KEEP_OVERLAY=1` | `KEEP_OVERLAY=1` | Steam オーバーレイの `LD_PRELOAD` を保持 |
| `USE_CEF_FIX=1` | `CEF=1` | CEF ランチャー向けに `--in-process-gpu` を追加 |
| `USE_NO_NTSYNC=1` / `PROTON_NO_NTSYNC=1` | `NO_NTSYNC=1` | レガシータイトル向けに NTSync を無効化 |
| `USE_NO_DECORATION=1` | `NO_DECORATION=1` | ウィンドウマネージャーの装飾を無効化 |
| `VRR_CAP=<fps>` | `VRR_CAP=<fps>` | カスタム DXVK/VKD3D フレーム上限（`0` で上限無効） |
| `VRR_MINUS_MARGIN=1` | `VRR_MINUS_MARGIN=1` | モニターリフレッシュレートに `-6%` の余裕を適用（例：240 Hz で `225 FPS`） |
| `WAYLANDDRV_SHORTCUT_INHIBIT=1` | `WAYLANDDRV_SHORTCUT_INHIBIT=1` | Wine Wayland 下でのショートカット抑止を許可（デフォルト `0`） |
| `AUTO_HDR_SWITCH=0\|1` | `AUTO_HDR_SWITCH=1`（`=0` で無効） | 起動時に KDE Plasma 6 HDR を自動有効化し、終了時に SDR へ復元（Wayland でデフォルト `1`） |
| `USE_TRANSFER_QUEUE=0\|1` | `TRANSFER_QUEUE=0\|1` | SDMA キュー `RADV_EXPERIMENTAL=transfer_queue` + `radv_enable_transfer_queue=true`（RDNA 4 / Mesa 27 ではデフォルト `0`、RDNA 3 の非 UE/非 Godot では `1`） |
| `USE_NATIVE_ANTILAG=0\|1` | `NATIVE_ANTILAG=0\|1` | Mesa 26.3+/27.0 ネイティブ RADV `VK_AMD_anti_lag`（`ENABLE_LAYER_MESA_ANTI_LAG=0`、AMD でデフォルト `1`） |
| `USE_REFLEX_LAYER=0\|1` | `REFLEX_LAYER=0\|1` | Proton-CachyOS `LOW_LATENCY_LAYER=1` + `LOW_LATENCY_LAYER_REFLEX=1`（RDNA 4 / `#39` および `PROTON_VKD3D_LOWLATENCY=1` 時はデフォルト `0`） |
| `USE_VK_VIDEO_DECODE=0\|1` | `VK_VIDEO_DECODE=0\|1` | Mesa 27.0 Vulkan ビデオデコード（`RADV_EXPERIMENTAL=video_decode`、AMD でデフォルト `1`） |
| `USE_BLEEDING_EDGE=0\|1` | `BLEEDING_EDGE=0\|1` | Ultra Bleeding-Edge Mesa 27 / VKD3D `12_2` / SM `6_8` / WoW64 / RawInput スタック（非アンチチート Proton でデフォルト `1`） |
| `RADV_EXP_COMPUTE=0\|1` | `RADV_EXP_COMPUTE=1` | 実験的 RDNA 4 `RADV_EXPERIMENTAL=hic,bfloat16,msrtss` のオプトイン（GPU ハング防止のためデフォルト `0`） |
| `USE_SPATIAL_SOUND=auto\|0\|1` | `SPATIAL_SOUND=0\|1` / `WINE_SPATIAL_SOUND=0\|1` | ヘッドホン限定の 3D 空間オーディオ（`PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1`、`spatialsound` トークン）。スピーカーと `594650` CrySpatial 等では `0` |
| `USE_OPENAL_HRTF=0\|1\|auto` | `OPENAL_HRTF=0\|1\|auto` | 既存の `ALSOFT_CONF` / `~/.alsoftrc` を上書きしないオプトイン OpenAL Soft HRTF（デフォルト `0`、`ALSOFT_DRIVERS=pipewire` 維持） |
| — | `VKD3D_LOW_LATENCY_OFFSET=` | DX12 ペーシングオフセット（µs、デフォルトは一般 `150` / 競技向け `200`） |
| — | `DXVK_LOW_LATENCY_OFFSET=` | 既存エントリを壊さず `DXVK_CONFIG` へマージされる任意の符号付き µs オフセット（`dxvk.lowLatencyOffset`） |
| — | `DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP=0\|1` | `DXVK_CONFIG` へマージされる任意の `dxvk.lowLatencyAllowCpuFramesOverlap` 設定 |
| — | `PROTON_FSR4_MODEL=` / `FSR4_MODEL=` | 明示的な FSR 4 モデル選択（`fp8`、`int8`、`int8_lite`、`int8_rdna2`；RDNA 3 の `wmma_rdna3_workaround` 競合を抑制、`#364`） |
| — | `SAP_NO_CACHE=1` | `steam-auto-detect` / `steam-auto-run` の 3 層自己無効化キャッシュをバイパス |
| `USE_CONSERVATIVE=1` | `CONSERVATIVE=1` | すべての実験的デフォルトを一括無効化するマスターオプトアウト |
| `USE_STEAM_CONTROLLER=auto\|wayland-hdr\|xwayland\|off` | `STEAM_CONTROLLER=...` | Steam Controller 2026 / Puck ルーティング（`28de:{1302,1303,1304,1305,1005,1007}`；`wayland-hdr` で Wayland+HDR + `forceinputappid` & 再接続監視） |
| — | `BENCH=1`, `BENCH_DURATION=60` | サイレント MangoHud CSV ベンチマークを実行し JSON サマリーを保存 |
| — | `NO_GUI=0\|1` / `FORCE_GUI=1` | デフォルトはサイレント起動（`NO_GUI=1`）。チェックリスト表示時は `FORCE_GUI=1` または `NO_GUI=0` |
| — | `FSR_HUD=1` | FSR/DLSS/MLFG の HUD インジケーター変数をエクスポート |
| — | `VULKAN=1` / `PRIME=1` | `-vulkan` を追加 / `prime-run` でラップ |
| — | `GAMEID=umu-<appid>` | UMU / Lutris / Heroic の AppID を解決 |

### ヘッドホン限定 3D 空間オーディオと PipeWire 仮想シンク

- **ポリシー：** `steam-auto-profiler` はヘッドホン・ヘッドセットシンクに**のみ** Proton-CachyOS Steam Audio（`PROTON_SPATIAL_SOUND=1`、`WINE_SPATIAL_SOUND=1`、`spatialsound` トークン）を有効化し、スピーカーでは `0` のままにします。
- **仮想 PEQ / フィルターチェーンのタグ付け：** `winepipewire.drv` は PipeWire ノードの `device.form-factor` を直接参照します。仮想ヘッドホンシンクの `capture.props` に標準メタデータを追加し、`systemctl --user restart pipewire pipewire-pulse wireplumber` を実行してください：
  ```ini
  device.form-factor = "headphone"
  device.icon-name   = "audio-headphones"
  ```
  未指定でも `steam-auto-detect` が下流ターゲット（`target.object`、`node.link-group`、`pw-dump`、`pw-link -l`）を自動追跡し、`steam-auto-run --doctor` が `[INFO]` ヒントを表示します。
- **二重 HRTF の禁止：** Steam Audio / Windows Sonic 上に外部 PipeWire SOFA 空間化レイヤーを重ねず、ビルトインのバイノーラル音響を持つゲーム（例：`594650` CrySpatial）では `USE_SPATIAL_SOUND=0` を維持してください。パラメトリック EQ（PEQ）は HRTF と競合しないためそのまま有効です。

---

## Lutris、Heroic、Faugus、UMU

- **Lutris：** 詳細オプションを有効にし、`proton-cachyos-slr`（または使用中の Proton ビルド）を選択、Lutris ランタイムを無効化、システムライブラリを優先し、コマンドプレフィックスに `steam-auto-run` を設定します。
- **Heroic / Faugus：** `proton-cachyos-slr` を選択し、ラッパー／コマンドプレフィックスとして `steam-auto-run` を追加します。
- **UMU / Protonfixes：** 必要に応じて `PROTON_VERB=waitforexitandrun` と `GAMEID=umu-<appid>` をエクスポートします。

---

## トラブルシューティング

- **Wayland または DX12 での高速クラッシュ：** `steam-auto-ui` の **ログと復旧** を開く（または `steam-auto-run --last-log APPID` を実行）してセーフモード（`USE_XWAYLAND=1`、`USE_SAFEDX12=1`）を適用するか、`XWAYLAND=1 SAFEDX12=1 steam-auto-run %command%` で起動してください。
- **アンチチート対応タイトルが起動しない：** `proton-cachyos-slr`（Steam Linux Runtime）を使用し、`steam-auto-run --doctor` で EAC v2、`/dev/ntsync`、`vm.max_map_count` を確認してください。
- **Steam が起動オプションを元に戻してしまう：** `steam-auto-sync` または `steam-auto-sync --sanitize` を実行する前に Steam を完全に終了してください。
- **Wayland 上での Steam オーバーレイ：** デフォルトでは `LD_PRELOAD` をクリーンに保ちます。ネイティブ Wayland でオーバーレイを維持したい場合はゲームごとに `KEEP_OVERLAY=1` を設定してください（手動フォールバックのみ `XWAYLAND=1`）。Overwatch 2 の Battle.net 等の多段ランチャーにおける正常な `SIGTERM`（`exit_code=143`）は誤検知のセーフモードロックアウトを発生させません。
- **VRR 上限が誤っている・適用されない：** `VRR_CAP=<fps>` を明示設定するか、`VRR_CAP=0` で無効化、または `-6%` の余裕を設ける場合は `VRR_MINUS_MARGIN=1` を使用します。Gamescope では、明示的な `VRR_CAP` を指定した場合のみ DXVK/VKD3D の上限がエクスポートされます。
- **ネットワーク QoS の確認：** `steam-net-boost status`（権限不要の読み取り専用）を実行します。自動セッション QoS を使う場合は `./install.sh --with-net-boost` で root ヘルパーをインストールしてください。
- **サポート用診断バンドル：** `steam-auto-run --export-diag [APPID] [--output PATH] [--vr]` で環境・ログ・バージョン情報をまとめて出力できます。

---

内部設計については [ARCHITECTURE.md](../../ARCHITECTURE.md)、診断済みの修正手順は [TROUBLESHOOTING.md](../../TROUBLESHOOTING.md)、よくある質問は [FAQ.md](../../FAQ.md)、英語の正規ガイドは [English User Guide](../../USER_GUIDE.md)、全 27 言語ガイドの一覧は [i18n Index](../README.md) を参照してください。
