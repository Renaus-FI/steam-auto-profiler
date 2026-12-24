#!/usr/bin/env bash

# Installer for steam-auto-profiler.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_HOME="${HOME:-}"
if [[ "$(id -u)" -eq 0 && -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]]; then
    RESOLVED_HOME="$(getent passwd "$SUDO_USER" 2>/dev/null | cut -d: -f6 || true)"
    if [[ -n "$RESOLVED_HOME" && -d "$RESOLVED_HOME" && ( -z "${TARGET_HOME:-}" || "$TARGET_HOME" == "/root" ) ]]; then
        TARGET_HOME="$RESOLVED_HOME"
    fi
fi
CONFIG_HOME="${XDG_CONFIG_HOME:-$TARGET_HOME/.config}"
DATA_HOME="${XDG_DATA_HOME:-$TARGET_HOME/.local/share}"
TARGET_DIR="${TARGET_HOME}/.local/bin"
APPLICATIONS_DIR="${DATA_HOME}/applications"
SYSTEM_BIN_DIR="${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-/usr/local/bin}"
SYSTEM_SHARE_DIR="${STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR:-/usr/local/share/steam-auto-profiler}"
SYSTEM_USR_SHARE_DIR="${STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR:-/usr/share}"
SUDOERS_DIR="${STEAM_AUTO_PROFILER_SUDOERS_DIR:-/etc/sudoers.d}"
UDEV_RULES_DIR="${STEAM_AUTO_PROFILER_UDEV_DIR:-/etc/udev/rules.d}"
PACMAN_HOOKS_DIR="${STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR:-/etc/pacman.d/hooks}"
CLI_COMMANDS=(
    steam-auto-run
    steam-auto-detect
    steam-auto-sync
    steam-auto-proton-update
    steam-auto-ui
    steam-auto-clean-shaders
    steam-auto-bench
    vr-run
    steam-net-boost
)
WITH_NET_BOOST=0
COMPAT_CACHY_RUN=0
WITH_AUTO_SYNC=0
WITH_STEAM_CONTROLLER=0
WITH_MESA_HOOK=0
WITH_PROTON_UPDATER=0
WITH_COMPLETIONS=0
WITH_MAN=0
SYSTEM_MODE=0
VKBASALT_TOGGLE_KEY="${VKBASALT_TOGGLE_KEY:-Pause}"
if [[ ! "$VKBASALT_TOGGLE_KEY" =~ ^[A-Za-z0-9_]+$ ]]; then
    VKBASALT_TOGGLE_KEY="Pause"
fi
UNINSTALL=0

for arg in "$@"; do
    case "$arg" in
        --with-net-boost)
            WITH_NET_BOOST=1
            ;;
        --compat-cachy-run)
            COMPAT_CACHY_RUN=1
            ;;
        --with-auto-sync|--enable-auto-sync)
            WITH_AUTO_SYNC=1
            ;;
        --with-steam-controller)
            WITH_STEAM_CONTROLLER=1
            ;;
        --with-mesa-hook)
            WITH_MESA_HOOK=1
            ;;
        --with-proton-updater)
            WITH_PROTON_UPDATER=1
            ;;
        --with-completions)
            WITH_COMPLETIONS=1
            ;;
        --with-man)
            WITH_MAN=1
            ;;
        --system)
            SYSTEM_MODE=1
            ;;
        --uninstall)
            UNINSTALL=1
            ;;
        --help|-h)
            echo "Usage: ./install.sh [--with-net-boost] [--compat-cachy-run] [--with-auto-sync] [--with-steam-controller] [--with-mesa-hook] [--with-proton-updater] [--with-completions] [--with-man] [--system] [--uninstall]"
            echo "Env:   VKBASALT_TOGGLE_KEY=<Key>  vkBasalt toggleKey for newly installed stock presets (default: Pause)"
            echo "       STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR=<dir>  Override /usr/share for system completions/man pages"
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            exit 2
            ;;
    esac
done

if [[ "$UNINSTALL" -eq 1 ]]; then
    SYSTEMD_USER_DIR="$CONFIG_HOME/systemd/user"
    if [[ -z "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user disable --now steam-auto-profiler-sync.path 2>/dev/null || true
        systemctl --user disable --now steam-auto-proton-update.timer 2>/dev/null || true
    fi
    rm -f "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.path" \
        "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.service" \
        "$SYSTEMD_USER_DIR/steam-auto-proton-update.timer" \
        "$SYSTEMD_USER_DIR/steam-auto-proton-update.service"
    if [[ -z "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user daemon-reload 2>/dev/null || true
    fi
    for script in steam-auto-run steam-auto-detect steam-auto-sync steam-net-boost vr-run steam-auto-ui steam-auto-clean-shaders steam-auto-proton-update steam-auto-bench; do
        rm -f "$TARGET_DIR/$script"
        echo "Removed $TARGET_DIR/$script"
    done
    if [[ -e "$APPLICATIONS_DIR/steam-auto-profiler.desktop" ]]; then
        rm -f "$APPLICATIONS_DIR/steam-auto-profiler.desktop"
        echo "Removed $APPLICATIONS_DIR/steam-auto-profiler.desktop"
        if command -v update-desktop-database >/dev/null 2>&1; then
            update-desktop-database "$APPLICATIONS_DIR" 2>/dev/null || true
        fi
    fi
    GUI_VENV_DIR="$DATA_HOME/steam-auto-profiler/venv"
    if [[ -d "$GUI_VENV_DIR" ]]; then
        rm -rf "$GUI_VENV_DIR"
        echo "Removed $GUI_VENV_DIR"
    fi
    if [[ -f "$DATA_HOME/steam-auto-profiler/rules.json" ]]; then
        rm -f "$DATA_HOME/steam-auto-profiler/rules.json"
        echo "Removed $DATA_HOME/steam-auto-profiler/rules.json"
    fi
    rmdir "$DATA_HOME/steam-auto-profiler" 2>/dev/null || true
    if [[ -f "$SYSTEM_SHARE_DIR/rules.json" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR:-}" || -w "$SYSTEM_SHARE_DIR" || "$(id -u)" -eq 0 ]]; then
            rm -f "$SYSTEM_SHARE_DIR/rules.json"
        else
            sudo rm -f "$SYSTEM_SHARE_DIR/rules.json"
        fi
        echo "Removed $SYSTEM_SHARE_DIR/rules.json"
        rmdir "$SYSTEM_SHARE_DIR" 2>/dev/null || true
    fi
    if [[ -e "$SYSTEM_BIN_DIR/cachy-run" || -L "$SYSTEM_BIN_DIR/cachy-run" ]]; then
        if grep -Fq 'steam-auto-run' "$SYSTEM_BIN_DIR/cachy-run" 2>/dev/null; then
            if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
                rm -f "$SYSTEM_BIN_DIR/cachy-run"
            else
                sudo rm -f "$SYSTEM_BIN_DIR/cachy-run"
            fi
            echo "Removed $SYSTEM_BIN_DIR/cachy-run"
        fi
    fi
    if [[ -e "$SYSTEM_BIN_DIR/cachy-run.bak" || -L "$SYSTEM_BIN_DIR/cachy-run.bak" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
            rm -f "$SYSTEM_BIN_DIR/cachy-run.bak"
        else
            sudo rm -f "$SYSTEM_BIN_DIR/cachy-run.bak"
        fi
        echo "Removed $SYSTEM_BIN_DIR/cachy-run.bak"
    fi
    if [[ -e "$SYSTEM_BIN_DIR/steam-net-boost" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
            rm -f "$SYSTEM_BIN_DIR/steam-net-boost"
        else
            sudo rm -f "$SYSTEM_BIN_DIR/steam-net-boost"
        fi
        echo "Removed $SYSTEM_BIN_DIR/steam-net-boost"
    fi
    if [[ -e "$SUDOERS_DIR/steam-net-boost" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_SUDOERS_DIR:-}" ]]; then
            rm -f "$SUDOERS_DIR/steam-net-boost"
        else
            sudo rm -f "$SUDOERS_DIR/steam-net-boost"
        fi
        echo "Removed $SUDOERS_DIR/steam-net-boost"
    fi
    if [[ -e "$UDEV_RULES_DIR/61-steam-controller-2026.rules" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_UDEV_DIR:-}" ]]; then
            rm -f "$UDEV_RULES_DIR/61-steam-controller-2026.rules"
        else
            sudo rm -f "$UDEV_RULES_DIR/61-steam-controller-2026.rules"
            if command -v udevadm >/dev/null 2>&1; then
                sudo udevadm control --reload-rules 2>/dev/null || true
            fi
        fi
        echo "Removed $UDEV_RULES_DIR/61-steam-controller-2026.rules"
    fi
    if [[ -e "$PACMAN_HOOKS_DIR/95-steam-auto-profiler-mesa-shaders.hook" ]]; then
        if [[ -n "${STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR:-}" ]]; then
            rm -f "$PACMAN_HOOKS_DIR/95-steam-auto-profiler-mesa-shaders.hook"
        else
            sudo rm -f "$PACMAN_HOOKS_DIR/95-steam-auto-profiler-mesa-shaders.hook"
        fi
        echo "Removed $PACMAN_HOOKS_DIR/95-steam-auto-profiler-mesa-shaders.hook"
    fi
    for script in steam-auto-run steam-auto-detect steam-auto-sync vr-run steam-auto-ui steam-auto-clean-shaders steam-auto-proton-update steam-auto-bench; do
        if [[ -e "$SYSTEM_BIN_DIR/$script" || -L "$SYSTEM_BIN_DIR/$script" ]]; then
            if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
                rm -f "$SYSTEM_BIN_DIR/$script"
            else
                sudo rm -f "$SYSTEM_BIN_DIR/$script"
            fi
            echo "Removed $SYSTEM_BIN_DIR/$script"
        fi
    done
    # Remove user shell completions and man pages
    for cmd in "${CLI_COMMANDS[@]}"; do
        for target in \
            "$DATA_HOME/bash-completion/completions/$cmd" \
            "$DATA_HOME/zsh/site-functions/_$cmd" \
            "$CONFIG_HOME/fish/completions/$cmd.fish" \
            "$DATA_HOME/man/man1/$cmd.1"; do
            if [[ -e "$target" || -L "$target" ]]; then
                rm -f "$target"
                echo "Removed $target"
            fi
        done
    done
    # Remove system shell completions and man pages if present
    for cmd in "${CLI_COMMANDS[@]}"; do
        for target in \
            "$SYSTEM_USR_SHARE_DIR/bash-completion/completions/$cmd" \
            "$SYSTEM_USR_SHARE_DIR/zsh/site-functions/_$cmd" \
            "$SYSTEM_USR_SHARE_DIR/fish/vendor_completions.d/$cmd.fish" \
            "$SYSTEM_USR_SHARE_DIR/man/man1/$cmd.1"; do
            if [[ -e "$target" || -L "$target" ]]; then
                if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR:-}" || "$(id -u)" -eq 0 ]]; then
                    rm -f "$target"
                else
                    sudo rm -f "$target"
                fi
                echo "Removed $target"
            fi
        done
    done
    echo "Steam Auto-Profiler uninstalled."
    exit 0
fi

mkdir -p "$TARGET_DIR" "$CONFIG_HOME/steam-auto-profiler/profiles"
VK_BASALT_PRESET_DIR="$CONFIG_HOME/vkBasalt/presets"
mkdir -p "$VK_BASALT_PRESET_DIR"

fix_user_owner() {
    if [[ "$(id -u)" -eq 0 && -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]]; then
        local _grp=""
        _grp="$(id -gn "$SUDO_USER" 2>/dev/null || echo "$SUDO_USER")"
        chown -R "${SUDO_USER}:${_grp}" "$@" 2>/dev/null || true
    fi
}

atomic_write_file() {
    local target="$1" mode="$2" tmp_path
    tmp_path="$(mktemp "${target}.XXXXXX")"
    if ! cat >"$tmp_path"; then
        rm -f -- "$tmp_path"
        return 1
    fi
    if ! chmod "$mode" "$tmp_path" || ! mv -fT -- "$tmp_path" "$target"; then
        rm -f -- "$tmp_path"
        return 1
    fi
}

install_vkbasalt_preset() {
    local target="$1" legacy_marker="$2" content="$3" alt_marker="${4:-}"
    local should_write=0
    if [[ ! -e "$target" ]]; then
        should_write=1
    elif [[ -f "$target" ]] && ! grep -q 'reshadeIncludePath' "$target" 2>/dev/null; then
        local first_line=""
        IFS= read -r first_line <"$target" || true
        if [[ -n "$legacy_marker" && "$first_line" == "$legacy_marker" ]]; then
            should_write=1
        elif [[ -n "$alt_marker" && "$first_line" == "$alt_marker" ]] && grep -q '^toggleKey = Home$' "$target" 2>/dev/null; then
            should_write=1
        fi
    fi
    if [[ "$should_write" -eq 1 ]]; then
        printf '%s\n' "$content" | atomic_write_file "$target" 644
    fi
}

install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/sharp-taa.conf" "" \
"# High-clarity denoised sharpening preset for soft TAA / FSR 3.1 titles (no gamma/tonemap/depth filters).
effects = dls:cas
dlsSharpness = 0.40
dlsDenoise = 0.25
casSharpness = 0.30
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}"

install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/competitive.conf" "# Safe competitive preset: low-cost contrast sharpening only." \
"# Clean denoised competitive sharpening preset (no gamma/tonemap/depth filters).
effects = dls:cas
dlsSharpness = 0.60
dlsDenoise = 0.25
casSharpness = 0.55
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}" \
"# Clean denoised competitive sharpening preset (no gamma/tonemap/depth filters)."

install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/standard.conf" "# Balanced built-in vkBasalt preset." \
"# Balanced denoised sharpening preset (DLS denoise + FidelityFX CAS).
effects = dls:cas
dlsSharpness = 0.55
dlsDenoise = 0.22
casSharpness = 0.50
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}" \
"# Balanced denoised sharpening preset (DLS denoise + FidelityFX CAS)."

install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/vivid.conf" "# Vivid built-in vkBasalt preset." \
"# High-clarity denoised sharpening + light deband preset (no gamma/tonemap/depth filters).
effects = dls:cas:deband
dlsSharpness = 0.70
dlsDenoise = 0.28
casSharpness = 0.65
debandIterations = 2
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}" \
"# High-clarity denoised sharpening + light deband preset (no gamma/tonemap/depth filters)."

if [[ ! -e "$VK_BASALT_PRESET_DIR/shooter.conf" ]]; then
    install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/shooter.conf" "" \
"# Clean denoised shooter sharpening preset (no gamma/tonemap/depth filters).
effects = dls:cas
dlsSharpness = 0.65
dlsDenoise = 0.25
casSharpness = 0.55
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}"
fi
if [[ ! -e "$VK_BASALT_PRESET_DIR/oled-clean.conf" ]]; then
    install_vkbasalt_preset "$VK_BASALT_PRESET_DIR/oled-clean.conf" "" \
"# OLED-clean denoised sharpening preset (no gamma/tonemap/depth filters).
effects = dls:cas
dlsSharpness = 0.50
dlsDenoise = 0.20
casSharpness = 0.45
depthCapture = off
enableOnLaunch = True
toggleKey = ${VKBASALT_TOGGLE_KEY}"
fi

for script in steam-auto-run steam-auto-detect steam-auto-sync steam-net-boost vr-run steam-auto-ui steam-auto-clean-shaders steam-auto-proton-update steam-auto-bench; do
    install -m 755 "$REPO_DIR/bin/$script" "$TARGET_DIR/$script"
    echo "Installed $TARGET_DIR/$script"
done

if [[ -f "$REPO_DIR/share/rules.json" ]]; then
    mkdir -p "$DATA_HOME/steam-auto-profiler"
    install -m 644 "$REPO_DIR/share/rules.json" "$DATA_HOME/steam-auto-profiler/rules.json"
    echo "Installed $DATA_HOME/steam-auto-profiler/rules.json"
fi

mkdir -p "$APPLICATIONS_DIR"
atomic_write_file "$APPLICATIONS_DIR/steam-auto-profiler.desktop" 644 <<EOF
[Desktop Entry]
Type=Application
Name=Steam Auto-Profiler
GenericName=Steam Gaming Control Center
Comment=Manage Steam Auto-Profiler per-game profiles, VR mode, network QoS, and crash recovery
Exec=$TARGET_DIR/steam-auto-ui --gui
TryExec=$TARGET_DIR/steam-auto-ui
Icon=steam
Terminal=false
Categories=Game;
Keywords=Steam;Proton;FSR4;Wayland;PipeWire;VR;Gaming;
StartupNotify=true
StartupWMClass=steam-auto-profiler
EOF
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" 2>/dev/null || true
fi
echo "Installed $APPLICATIONS_DIR/steam-auto-profiler.desktop"

if [[ -z "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" && "${SAP_SKIP_GUI_VENV:-0}" != "1" ]] && command -v python3 >/dev/null 2>&1; then
    GUI_VENV_DIR="$DATA_HOME/steam-auto-profiler/venv"
    if ! python3 -c "import PySide6" 2>/dev/null && ! python3 -c "import PyQt6" 2>/dev/null; then
        if ! "$GUI_VENV_DIR/bin/python" -c "import PyQt6" 2>/dev/null; then
            echo "Provisioning PyQt6 GUI runtime in $GUI_VENV_DIR..."
            if python3 -m venv --system-site-packages "$GUI_VENV_DIR" 2>/dev/null &&
               "$GUI_VENV_DIR/bin/pip" install --quiet --upgrade PyQt6 2>/dev/null; then
                echo "Installed PyQt6 GUI runtime in $GUI_VENV_DIR"
            else
                rm -rf "$GUI_VENV_DIR"
                echo "Warning: Could not install PyQt6 into $GUI_VENV_DIR; --tui remains available." >&2
            fi
        fi
    fi
fi

if [[ "$WITH_NET_BOOST" -eq 1 ]]; then
    USER_NAME="${SUDO_USER:-$(id -un)}"
    if [[ -z "$USER_NAME" || "$USER_NAME" == "root" ]]; then
        echo "Error: Refusing to generate $SUDOERS_DIR/steam-net-boost for root; run ./install.sh --with-net-boost as your regular user (without sudo)." >&2
        exit 1
    fi
    if [[ ! "$USER_NAME" =~ ^[A-Za-z0-9._-]+$ ]]; then
        echo "Error: Invalid username '$USER_NAME' for sudoers rule." >&2
        exit 1
    fi
    _sudoers_tmp="$(mktemp)"
    printf '%s ALL=(root) NOPASSWD: %s/steam-net-boost\n' "$USER_NAME" "$SYSTEM_BIN_DIR" >"$_sudoers_tmp"
    chmod 440 "$_sudoers_tmp"
    if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" && -n "${STEAM_AUTO_PROFILER_SUDOERS_DIR:-}" ]]; then
        if command -v visudo >/dev/null 2>&1; then
            if ! visudo -cf "$_sudoers_tmp"; then
                rm -f "$_sudoers_tmp"
                exit 1
            fi
        fi
        mkdir -p "$SYSTEM_BIN_DIR" "$SUDOERS_DIR" "$SYSTEM_SHARE_DIR"
        rm -f "$SUDOERS_DIR/cachy-net-boost" "$SYSTEM_BIN_DIR/cachy-net-boost"
        for script in steam-auto-run steam-auto-detect steam-auto-sync vr-run steam-auto-ui steam-auto-clean-shaders steam-auto-proton-update steam-auto-bench; do
            install -m 755 "$REPO_DIR/bin/$script" "$SYSTEM_BIN_DIR/$script"
            echo "Installed $SYSTEM_BIN_DIR/$script"
        done
        if [[ -f "$REPO_DIR/share/rules.json" ]]; then
            install -m 644 "$REPO_DIR/share/rules.json" "$SYSTEM_SHARE_DIR/rules.json"
            echo "Installed $SYSTEM_SHARE_DIR/rules.json"
        fi
        install -m 755 "$REPO_DIR/bin/steam-net-boost" "$SYSTEM_BIN_DIR/steam-net-boost"
        install -m 440 "$_sudoers_tmp" "$SUDOERS_DIR/steam-net-boost"
        rm -f "$_sudoers_tmp"
    else
        if command -v visudo >/dev/null 2>&1; then
            if ! sudo visudo -cf "$_sudoers_tmp"; then
                rm -f "$_sudoers_tmp"
                exit 1
            fi
        fi
        sudo rm -f "$SUDOERS_DIR/cachy-net-boost" "$SYSTEM_BIN_DIR/cachy-net-boost"
        sudo mkdir -p "$SYSTEM_BIN_DIR" "$SUDOERS_DIR" "$SYSTEM_SHARE_DIR"
        for script in steam-auto-run steam-auto-detect steam-auto-sync vr-run steam-auto-ui steam-auto-clean-shaders steam-auto-proton-update steam-auto-bench; do
            sudo install -m 755 "$REPO_DIR/bin/$script" "$SYSTEM_BIN_DIR/$script"
            echo "Installed $SYSTEM_BIN_DIR/$script"
        done
        if [[ -f "$REPO_DIR/share/rules.json" ]]; then
            sudo install -m 644 "$REPO_DIR/share/rules.json" "$SYSTEM_SHARE_DIR/rules.json"
            echo "Installed $SYSTEM_SHARE_DIR/rules.json"
        fi
        sudo install -m 755 "$REPO_DIR/bin/steam-net-boost" "$SYSTEM_BIN_DIR/steam-net-boost"
        sudo install -o root -g root -m 440 "$_sudoers_tmp" "$SUDOERS_DIR/steam-net-boost"
        rm -f "$_sudoers_tmp"
    fi
    echo "Installed optional network helper and sudoers rule"
fi

if [[ "$COMPAT_CACHY_RUN" -eq 1 ]]; then
    if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
        mkdir -p "$SYSTEM_BIN_DIR"
        rm -f "$SYSTEM_BIN_DIR/cachy-run.bak"
        atomic_write_file "$SYSTEM_BIN_DIR/cachy-run" 755 <<'EOF'
#!/usr/bin/env bash
exec steam-auto-run "$@"
EOF
    else
        sudo mkdir -p "$SYSTEM_BIN_DIR"
        sudo rm -f "$SYSTEM_BIN_DIR/cachy-run.bak"
        sudo tee "$SYSTEM_BIN_DIR/cachy-run" >/dev/null <<'EOF'
#!/usr/bin/env bash
exec steam-auto-run "$@"
EOF
        sudo chmod 755 "$SYSTEM_BIN_DIR/cachy-run"
    fi
    echo "Installed $SYSTEM_BIN_DIR/cachy-run compatibility shim"
fi

if [[ "$WITH_AUTO_SYNC" -eq 1 ]]; then
    SYSTEMD_USER_DIR="$CONFIG_HOME/systemd/user"
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.service" 644 <<EOF
[Unit]
Description=Synchronize Steam launch options with Steam Auto-Profiler

[Service]
Type=oneshot
ExecStart=$TARGET_DIR/steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300
EOF
    LIBRARY_PATHS=()
    while IFS= read -r library; do
        [[ -n "$library" ]] && LIBRARY_PATHS+=("$library")
    done < <(HOME="$TARGET_HOME" python3 "$REPO_DIR/bin/steam-auto-sync" --print-library-paths 2>/dev/null || true)
    if ((${#LIBRARY_PATHS[@]} == 0)); then
        LIBRARY_PATHS+=("$TARGET_HOME/.local/share/Steam")
    fi
    {
        cat <<'EOF'
[Unit]
Description=Watch Steam app manifests for new games

[Path]
EOF
        for library in "${LIBRARY_PATHS[@]}"; do
            printf 'PathChanged=%s/steamapps\n' "$library"
        done
        cat <<'EOF'
Unit=steam-auto-profiler-sync.service

[Install]
WantedBy=default.target
EOF
    } | atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.path" 644
    if [[ -z "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]] &&
       command -v systemctl >/dev/null 2>&1 &&
       systemctl --user daemon-reload 2>/dev/null &&
       systemctl --user enable --now steam-auto-profiler-sync.path 2>/dev/null; then
        echo "Enabled systemd user auto-sync watcher"
    else
        echo "Installed systemd user auto-sync units (user session unavailable; enable manually)."
    fi
fi

if [[ "$WITH_STEAM_CONTROLLER" -eq 1 ]]; then
    UDEV_RULE_FILE="$UDEV_RULES_DIR/61-steam-controller-2026.rules"
    UDEV_CONTENT='# Steam Controller (2026, Triton/Proteus) & Wireless Steam Puck (28de:{1302,1303,1304,1305,1005,1007})
# Installed by steam-auto-profiler (--with-steam-controller)

# USB permissions, ModemManager ignore, and disable USB selective suspend for zero wireless wake-up latency
ACTION!="remove", SUBSYSTEM=="usb", ATTR{idVendor}=="28de", ATTR{idProduct}=="1302|1303|1304|1305|1005|1007", MODE="0660", GROUP="uucp", TAG+="uaccess", ENV{ID_MM_DEVICE_IGNORE}="1", TEST=="power/control", ATTR{power/control}="on", TEST=="power/autosuspend", ATTR{power/autosuspend}="-1"

# HIDRAW access for Steam Input (USB, 2.4 GHz Steam Puck, and BLE)
ACTION!="remove", SUBSYSTEM=="hidraw", KERNEL=="hidraw*", ATTRS{idVendor}=="28de", ATTRS{idProduct}=="1302|1303|1304|1305|1005|1007", MODE="0660", GROUP="uucp", TAG+="uaccess", ENV{ID_MM_DEVICE_IGNORE}="1"
ACTION!="remove", SUBSYSTEM=="hidraw", KERNEL=="hidraw*", KERNELS=="*28DE:1302*|*28DE:1303*|*28DE:1304*|*28DE:1305*|*28DE:1005*|*28DE:1007*", MODE="0660", GROUP="uucp", TAG+="uaccess", ENV{ID_MM_DEVICE_IGNORE}="1"

# Serial bootloader / firmware update ports (ttyACM*): grant uucp/uaccess and block ModemManager probing
ACTION!="remove", SUBSYSTEM=="tty", KERNEL=="ttyACM*", ATTRS{idVendor}=="28de", ATTRS{idProduct}=="1302|1303|1304|1305|1005|1007", MODE="0660", GROUP="uucp", TAG+="uaccess", ENV{ID_MM_DEVICE_IGNORE}="1"'
    if [[ -n "${STEAM_AUTO_PROFILER_UDEV_DIR:-}" ]]; then
        mkdir -p "$UDEV_RULES_DIR"
        printf '%s\n' "$UDEV_CONTENT" | atomic_write_file "$UDEV_RULE_FILE" 644
    else
        sudo mkdir -p "$UDEV_RULES_DIR"
        printf '%s\n' "$UDEV_CONTENT" | sudo tee "$UDEV_RULE_FILE" >/dev/null
        sudo chmod 644 "$UDEV_RULE_FILE"
        if command -v udevadm >/dev/null 2>&1; then
            sudo udevadm control --reload-rules 2>/dev/null || true
            sudo udevadm trigger --subsystem-match=usb --subsystem-match=hidraw --subsystem-match=tty 2>/dev/null || true
        fi
    fi
    echo "Installed Steam Controller 2026 udev rules at $UDEV_RULE_FILE"
fi

if [[ "$WITH_MESA_HOOK" -eq 1 ]]; then
    MESA_HOOK_FILE="$PACMAN_HOOKS_DIR/95-steam-auto-profiler-mesa-shaders.hook"
    MESA_HOOK_CONTENT="[Trigger]
Operation = Upgrade
Type = Package
Target = mesa
Target = mesa-git
Target = lib32-mesa
Target = lib32-mesa-git

[Action]
Description = Cleaning Mesa/RADV shader caches via steam-auto-clean-shaders...
When = PostTransaction
Exec = ${SYSTEM_BIN_DIR}/steam-auto-clean-shaders --hook"
    if [[ -n "${STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR:-}" ]]; then
        mkdir -p "$SYSTEM_BIN_DIR" "$PACMAN_HOOKS_DIR"
        install -m 755 "$REPO_DIR/bin/steam-auto-clean-shaders" "$SYSTEM_BIN_DIR/steam-auto-clean-shaders"
        printf '%s\n' "$MESA_HOOK_CONTENT" | atomic_write_file "$MESA_HOOK_FILE" 644
    else
        sudo mkdir -p "$SYSTEM_BIN_DIR" "$PACMAN_HOOKS_DIR"
        sudo install -m 755 "$REPO_DIR/bin/steam-auto-clean-shaders" "$SYSTEM_BIN_DIR/steam-auto-clean-shaders"
        printf '%s\n' "$MESA_HOOK_CONTENT" | sudo tee "$MESA_HOOK_FILE" >/dev/null
        sudo chmod 644 "$MESA_HOOK_FILE"
    fi
    echo "Installed Mesa shader-cleanup helper at $SYSTEM_BIN_DIR/steam-auto-clean-shaders"
    echo "Installed Mesa shader-cleanup pacman hook at $MESA_HOOK_FILE"
fi

if [[ "$WITH_PROTON_UPDATER" -eq 1 ]]; then
    SYSTEMD_USER_DIR="$CONFIG_HOME/systemd/user"
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-proton-update.service" 644 <<EOF
[Unit]
Description=Auto-update Proton-CachyOS SLR compatibility tool (user-space)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=$TARGET_DIR/steam-auto-proton-update
Nice=10
IOSchedulingClass=idle
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-proton-update.timer" 644 <<'EOF'
[Unit]
Description=Daily check for Proton-CachyOS SLR updates

[Timer]
OnCalendar=daily
RandomizedDelaySec=30min
Persistent=true

[Install]
WantedBy=timers.target
EOF
    if [[ -z "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]] &&
       command -v systemctl >/dev/null 2>&1 &&
       systemctl --user daemon-reload 2>/dev/null &&
       systemctl --user enable --now steam-auto-proton-update.timer 2>/dev/null; then
        echo "Enabled systemd user Proton-CachyOS updater timer"
    else
        echo "Installed systemd user Proton-CachyOS updater units (user session unavailable; enable manually)."
    fi
fi

if [[ "$WITH_COMPLETIONS" -eq 1 ]]; then
    if [[ "$SYSTEM_MODE" -eq 1 ]]; then
        BASH_COMP_DIR="$SYSTEM_USR_SHARE_DIR/bash-completion/completions"
        ZSH_COMP_DIR="$SYSTEM_USR_SHARE_DIR/zsh/site-functions"
        FISH_COMP_DIR="$SYSTEM_USR_SHARE_DIR/fish/vendor_completions.d"
        if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR:-}" || "$(id -u)" -eq 0 ]]; then
            mkdir -p "$BASH_COMP_DIR" "$ZSH_COMP_DIR" "$FISH_COMP_DIR"
            for cmd in "${CLI_COMMANDS[@]}"; do
                [[ -f "$REPO_DIR/completions/bash/$cmd" ]] && install -m 644 "$REPO_DIR/completions/bash/$cmd" "$BASH_COMP_DIR/$cmd"
                [[ -f "$REPO_DIR/completions/zsh/_$cmd" ]] && install -m 644 "$REPO_DIR/completions/zsh/_$cmd" "$ZSH_COMP_DIR/_$cmd"
                [[ -f "$REPO_DIR/completions/fish/$cmd.fish" ]] && install -m 644 "$REPO_DIR/completions/fish/$cmd.fish" "$FISH_COMP_DIR/$cmd.fish"
            done
        else
            sudo mkdir -p "$BASH_COMP_DIR" "$ZSH_COMP_DIR" "$FISH_COMP_DIR"
            for cmd in "${CLI_COMMANDS[@]}"; do
                [[ -f "$REPO_DIR/completions/bash/$cmd" ]] && sudo install -m 644 "$REPO_DIR/completions/bash/$cmd" "$BASH_COMP_DIR/$cmd"
                [[ -f "$REPO_DIR/completions/zsh/_$cmd" ]] && sudo install -m 644 "$REPO_DIR/completions/zsh/_$cmd" "$ZSH_COMP_DIR/_$cmd"
                [[ -f "$REPO_DIR/completions/fish/$cmd.fish" ]] && sudo install -m 644 "$REPO_DIR/completions/fish/$cmd.fish" "$FISH_COMP_DIR/$cmd.fish"
            done
        fi
    else
        BASH_COMP_DIR="$DATA_HOME/bash-completion/completions"
        ZSH_COMP_DIR="$DATA_HOME/zsh/site-functions"
        FISH_COMP_DIR="$CONFIG_HOME/fish/completions"
        mkdir -p "$BASH_COMP_DIR" "$ZSH_COMP_DIR" "$FISH_COMP_DIR"
        for cmd in "${CLI_COMMANDS[@]}"; do
            [[ -f "$REPO_DIR/completions/bash/$cmd" ]] && install -m 644 "$REPO_DIR/completions/bash/$cmd" "$BASH_COMP_DIR/$cmd"
            [[ -f "$REPO_DIR/completions/zsh/_$cmd" ]] && install -m 644 "$REPO_DIR/completions/zsh/_$cmd" "$ZSH_COMP_DIR/_$cmd"
            [[ -f "$REPO_DIR/completions/fish/$cmd.fish" ]] && install -m 644 "$REPO_DIR/completions/fish/$cmd.fish" "$FISH_COMP_DIR/$cmd.fish"
        done
    fi
    echo "Installed shell completions ($BASH_COMP_DIR, $ZSH_COMP_DIR, $FISH_COMP_DIR)"
    if [[ "$SYSTEM_MODE" -eq 0 ]]; then
        fix_user_owner "$BASH_COMP_DIR" "$ZSH_COMP_DIR" "$FISH_COMP_DIR"
    fi
fi

if [[ "$WITH_MAN" -eq 1 ]]; then
    if [[ "$SYSTEM_MODE" -eq 1 ]]; then
        MAN1_DIR="$SYSTEM_USR_SHARE_DIR/man/man1"
        if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR:-}" || "$(id -u)" -eq 0 ]]; then
            mkdir -p "$MAN1_DIR"
            for manpage in "$REPO_DIR"/docs/man/*.1; do
                [[ -f "$manpage" ]] && install -m 644 "$manpage" "$MAN1_DIR/$(basename "$manpage")"
            done
        else
            sudo mkdir -p "$MAN1_DIR"
            for manpage in "$REPO_DIR"/docs/man/*.1; do
                [[ -f "$manpage" ]] && sudo install -m 644 "$manpage" "$MAN1_DIR/$(basename "$manpage")"
            done
        fi
    else
        MAN1_DIR="$DATA_HOME/man/man1"
        mkdir -p "$MAN1_DIR"
        for manpage in "$REPO_DIR"/docs/man/*.1; do
            [[ -f "$manpage" ]] && install -m 644 "$manpage" "$MAN1_DIR/$(basename "$manpage")"
        done
    fi
    echo "Installed man pages to $MAN1_DIR"
    if [[ "$SYSTEM_MODE" -eq 0 ]]; then
        fix_user_owner "$MAN1_DIR"
    fi
fi

fix_user_owner "$TARGET_DIR" "$CONFIG_HOME/steam-auto-profiler" "$VK_BASALT_PRESET_DIR" "$DATA_HOME/steam-auto-profiler" "$APPLICATIONS_DIR/steam-auto-profiler.desktop"
echo "Done! Test with: $TARGET_DIR/steam-auto-run --help"
