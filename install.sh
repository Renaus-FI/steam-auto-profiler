#!/usr/bin/env bash
# User-space-first installer for SAP v4.5.0 — Steam Auto-Profiler (100% Pure Blood).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_HOME="${HOME:-}"
CONFIG_HOME="${XDG_CONFIG_HOME:-$TARGET_HOME/.config}"
DATA_HOME="${XDG_DATA_HOME:-$TARGET_HOME/.local/share}"
STATE_HOME="${XDG_STATE_HOME:-$TARGET_HOME/.local/state}"
TARGET_DIR="${TARGET_HOME}/.local/bin"
APPLICATIONS_DIR="${DATA_HOME}/applications"
SYSTEMD_USER_DIR="${CONFIG_HOME}/systemd/user"
SYSTEM_USR_SHARE_DIR="${STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR:-/usr/share}"

MULTICALL_LINKS=(
    steam-auto-run
    vr-run
    steam-auto-detect
    steam-auto-bench
    steam-auto-clean-shaders
    steam-auto-sync
    steam-auto-proton-update
    steam-auto-ui
)
CLI_COMMANDS=(
    sap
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

WITH_AUTO_SYNC=0
WITH_PROTON_UPDATER=0
WITH_DB_SYNC=1
WITH_ONLINE_DB_SYNC=0
WITH_NET_PROBE_TIMER=0
WITH_COMPLETIONS=0
WITH_MAN=0
SYSTEM_MODE=0
UNINSTALL=0
ISOLATED_TEST=0

if [[ -n "${STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR:-}" ]]; then
    ISOLATED_TEST=1
fi

for arg in "$@"; do
    case "$arg" in
        --with-auto-sync|--enable-auto-sync) WITH_AUTO_SYNC=1 ;;
        --with-proton-updater) WITH_PROTON_UPDATER=1 ;;
        --with-db-sync) WITH_DB_SYNC=1 ;;
        --no-db-sync) WITH_DB_SYNC=0 ;;
        --with-online-db-sync) WITH_ONLINE_DB_SYNC=1 ;;
        --with-net-probe-timer) WITH_NET_PROBE_TIMER=1 ;;
        --with-completions) WITH_COMPLETIONS=1 ;;
        --with-man) WITH_MAN=1 ;;
        --system) SYSTEM_MODE=1 ;;
        --uninstall) UNINSTALL=1 ;;
        --help|-h)
            echo "Usage: ./install.sh [--with-auto-sync] [--with-proton-updater] [--with-db-sync|--no-db-sync] [--with-online-db-sync] [--with-net-probe-timer] [--with-completions] [--with-man] [--system] [--uninstall]"
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            exit 2
            ;;
    esac
done

atomic_write_file() {
    local target="$1" mode="$2" tmp_path
    mkdir -p "$(dirname "$target")"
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

if [[ "$UNINSTALL" -eq 1 ]]; then
    if [[ "$ISOLATED_TEST" -eq 0 ]] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user disable --now sap-db-sync.path sap-db-sync.timer 2>/dev/null || true
        systemctl --user disable --now sap-db-online-sync.timer 2>/dev/null || true
        systemctl --user disable --now sap-net-probe.timer 2>/dev/null || true
        systemctl --user disable --now steam-auto-profiler-sync.path 2>/dev/null || true
        systemctl --user disable --now steam-auto-proton-update.timer 2>/dev/null || true
    fi
    rm -f "$SYSTEMD_USER_DIR/sap-db-sync.path" \
        "$SYSTEMD_USER_DIR/sap-db-sync.service" \
        "$SYSTEMD_USER_DIR/sap-db-sync.timer" \
        "$SYSTEMD_USER_DIR/sap-db-online-sync.service" \
        "$SYSTEMD_USER_DIR/sap-db-online-sync.timer" \
        "$SYSTEMD_USER_DIR/sap-net-probe.service" \
        "$SYSTEMD_USER_DIR/sap-net-probe.timer" \
        "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.path" \
        "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.service" \
        "$SYSTEMD_USER_DIR/steam-auto-proton-update.timer" \
        "$SYSTEMD_USER_DIR/steam-auto-proton-update.service"
    if [[ "$ISOLATED_TEST" -eq 0 ]] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user daemon-reload 2>/dev/null || true
    fi
    for cmd in "${CLI_COMMANDS[@]}" sap-gui sap-net-boost; do
        rm -f "$TARGET_DIR/$cmd"
        echo "Removed $TARGET_DIR/$cmd"
    done
    rm -f "$APPLICATIONS_DIR/steam-auto-profiler.desktop"
    rm -f "$DATA_HOME/steam-auto-profiler/rules.json"
    rmdir "$DATA_HOME/steam-auto-profiler" 2>/dev/null || true
    for cmd in "${CLI_COMMANDS[@]}"; do
        rm -f "$DATA_HOME/bash-completion/completions/$cmd" \
            "$DATA_HOME/zsh/site-functions/_$cmd" \
            "$CONFIG_HOME/fish/completions/$cmd.fish" \
            "$DATA_HOME/man/man1/$cmd.1"
    done
    echo "SAP v4.5.0 — Steam Auto-Profiler (user-space) uninstalled."
    exit 0
fi

SAP_SRC="$REPO_DIR/build/sap"
SAP_NET_SRC="$REPO_DIR/build/sap-net-boost"
SAP_GUI_SRC="$REPO_DIR/build/sap-gui"
BLOOD_BIN="$(command -v blood || echo "$TARGET_HOME/.blood/bin/blood")"
if [[ ! -x "$SAP_SRC" ]]; then
    if [[ -x "$BLOOD_BIN" ]]; then
        echo "Building native Blood binary sap..."
        mkdir -p "$REPO_DIR/build"
        (cd "$REPO_DIR/blood" && "$BLOOD_BIN" build sap.main --release -o "$SAP_SRC")
    else
        echo "Error: build/sap missing and 'blood' compiler not found." >&2
        exit 1
    fi
fi
if [[ ! -x "$SAP_NET_SRC" ]]; then
    if [[ -x "$BLOOD_BIN" ]]; then
        echo "Building native Blood binary sap-net-boost..."
        mkdir -p "$REPO_DIR/build"
        (cd "$REPO_DIR/blood" && "$BLOOD_BIN" build sap_net_helper.main --release -o "$SAP_NET_SRC")
    else
        echo "Error: build/sap-net-boost missing and 'blood' compiler not found." >&2
        exit 1
    fi
fi
if [[ ! -x "$SAP_GUI_SRC" ]]; then
    if [[ -x "$BLOOD_BIN" ]]; then
        echo "Building native Vulkan GUI binary sap-gui..."
        mkdir -p "$REPO_DIR/build"
        (cd "$REPO_DIR/blood" && "$BLOOD_BIN" build sap_gui.main --release -o "$SAP_GUI_SRC")
    else
        echo "Warning: build/sap-gui missing and 'blood' compiler not found; skipping sap-gui install." >&2
    fi
fi

mkdir -p "$TARGET_DIR" "$CONFIG_HOME/steam-auto-profiler/profiles" "$STATE_HOME/steam-auto-profiler" "$DATA_HOME/steam-auto-profiler"

install -m 755 "$SAP_SRC" "$TARGET_DIR/sap"
echo "Installed $TARGET_DIR/sap"

if [[ -x "$SAP_GUI_SRC" ]]; then
    install -m 755 "$SAP_GUI_SRC" "$TARGET_DIR/sap-gui"
    echo "Installed $TARGET_DIR/sap-gui"
fi

for link in "${MULTICALL_LINKS[@]}"; do
    ln -sfn "sap" "$TARGET_DIR/$link"
    echo "Linked $TARGET_DIR/$link -> sap"
done

install -m 755 "$SAP_NET_SRC" "$TARGET_DIR/sap-net-boost"
echo "Installed $TARGET_DIR/sap-net-boost"

ln -sfn "sap-net-boost" "$TARGET_DIR/steam-net-boost"
echo "Linked $TARGET_DIR/steam-net-boost -> sap-net-boost"

if [[ -f "$REPO_DIR/share/rules.json" ]]; then
    install -m 644 "$REPO_DIR/share/rules.json" "$DATA_HOME/steam-auto-profiler/rules.json"
    echo "Installed $DATA_HOME/steam-auto-profiler/rules.json"
fi

atomic_write_file "$APPLICATIONS_DIR/steam-auto-profiler.desktop" 644 <<EOF
[Desktop Entry]
Type=Application
Name=SAP — Steam Auto-Profiler
GenericName=Steam Gaming Control Center
Comment=Manage SAP v4.5.0 (Pure Blood) profiles, machine.db v2, Vulkan GUI, VR, and recovery
Exec=$TARGET_DIR/sap ui --gui
TryExec=$TARGET_DIR/sap
Icon=steam
Terminal=false
Categories=Game;
Keywords=Steam;Proton;FSR4;Wayland;PipeWire;VR;Gaming;Blood;Vulkan;SAP;
StartupNotify=true
StartupWMClass=steam-auto-profiler
EOF
if [[ "$ISOLATED_TEST" -eq 0 ]] && command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" 2>/dev/null || true
fi
echo "Installed $APPLICATIONS_DIR/steam-auto-profiler.desktop"

if [[ "$WITH_DB_SYNC" -eq 1 ]]; then
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/sap-db-sync.service" 644 <<EOF
[Unit]
Description=Refresh SAP machine.db v2 (incremental local fingerprint sync)

[Service]
Type=oneshot
ExecStart=$TARGET_DIR/sap db sync
Nice=10
IOSchedulingClass=idle
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/sap-db-sync.path" 644 <<EOF
[Unit]
Description=Watch packages, PipeWire, and Proton dirs to refresh machine.db

[Path]
PathChanged=/var/lib/pacman/local
PathChanged=%h/.config/pipewire
PathChanged=%h/.local/state/wireplumber/default-nodes
PathChanged=%h/.local/share/Steam/compatibilitytools.d
Unit=sap-db-sync.service

[Install]
WantedBy=default.target
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/sap-db-sync.timer" 644 <<EOF
[Unit]
Description=Periodic incremental refresh of SAP machine.db v2

[Timer]
OnBootSec=2min
OnUnitActiveSec=6h
Persistent=true

[Install]
WantedBy=timers.target
EOF
    echo "Installed sap-db-sync.{service,path,timer} in $SYSTEMD_USER_DIR"
fi

if [[ "$WITH_ONLINE_DB_SYNC" -eq 1 ]]; then
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/sap-db-online-sync.service" 644 <<EOF
[Unit]
Description=Refresh SAP external game intelligence catalogs (ETag-cached via curl)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecCondition=/bin/sh -c '! pgrep -x "wineserver|reaper|gamescope" >/dev/null'
ExecStart=$TARGET_DIR/sap db sync --online
Nice=10
IOSchedulingClass=idle
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/sap-db-online-sync.timer" 644 <<EOF
[Unit]
Description=Daily ETag-cached refresh of AWACY, UMU, ProtonDB, and Ludusavi catalogs

[Timer]
OnCalendar=daily
RandomizedDelaySec=45min
Persistent=true

[Install]
WantedBy=timers.target
EOF
    echo "Installed sap-db-online-sync.{service,timer} in $SYSTEMD_USER_DIR"
fi

if [[ "$WITH_NET_PROBE_TIMER" -eq 1 ]]; then
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/sap-net-probe.service" 644 <<EOF
[Unit]
Description=Refresh SAP Net Engine bufferbloat calibration (skipped while gaming)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecCondition=/bin/sh -c '! pgrep -x "wineserver|reaper|gamescope" >/dev/null'
ExecStart=$TARGET_DIR/sap net probe --quick --skip-if-gaming
Nice=10
IOSchedulingClass=idle
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/sap-net-probe.timer" 644 <<EOF
[Unit]
Description=Weekly SAP Net Engine bufferbloat & link calibration

[Timer]
OnCalendar=weekly
RandomizedDelaySec=2h
Persistent=true

[Install]
WantedBy=timers.target
EOF
    echo "Installed sap-net-probe.{service,timer} in $SYSTEMD_USER_DIR"
fi

if [[ "$WITH_AUTO_SYNC" -eq 1 ]]; then
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.service" 644 <<EOF
[Unit]
Description=Synchronize Steam launch options with SAP — Steam Auto-Profiler

[Service]
Type=oneshot
ExecStart=$TARGET_DIR/steam-auto-sync --sanitize --wait-for-steam-exit --steam-exit-timeout 300
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-profiler-sync.path" 644 <<EOF
[Unit]
Description=Watch Steam app manifests for new games

[Path]
PathChanged=%h/.local/share/Steam/steamapps
Unit=steam-auto-profiler-sync.service

[Install]
WantedBy=default.target
EOF
    echo "Installed steam-auto-profiler-sync.{service,path} in $SYSTEMD_USER_DIR"
fi

if [[ "$WITH_PROTON_UPDATER" -eq 1 ]]; then
    mkdir -p "$SYSTEMD_USER_DIR"
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-proton-update.service" 644 <<EOF
[Unit]
Description=Check Proton-CachyOS SLR compatibility tool updates (user-space)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecCondition=/bin/sh -c '! pgrep -x "wineserver|reaper|gamescope" >/dev/null'
ExecStart=$TARGET_DIR/steam-auto-proton-update --check
Nice=10
IOSchedulingClass=idle
EOF
    atomic_write_file "$SYSTEMD_USER_DIR/steam-auto-proton-update.timer" 644 <<EOF
[Unit]
Description=Daily check for Proton-CachyOS SLR updates

[Timer]
OnCalendar=daily
RandomizedDelaySec=30min
Persistent=true

[Install]
WantedBy=timers.target
EOF
    echo "Installed steam-auto-proton-update.{service,timer} in $SYSTEMD_USER_DIR"
fi

if [[ "$WITH_COMPLETIONS" -eq 1 ]]; then
    if [[ "$SYSTEM_MODE" -eq 1 ]]; then
        B_DIR="$SYSTEM_USR_SHARE_DIR/bash-completion/completions"
        Z_DIR="$SYSTEM_USR_SHARE_DIR/zsh/site-functions"
        F_DIR="$SYSTEM_USR_SHARE_DIR/fish/vendor_completions.d"
    else
        B_DIR="$DATA_HOME/bash-completion/completions"
        Z_DIR="$DATA_HOME/zsh/site-functions"
        F_DIR="$CONFIG_HOME/fish/completions"
    fi
    mkdir -p "$B_DIR" "$Z_DIR" "$F_DIR"
    for cmd in "${CLI_COMMANDS[@]}"; do
        [[ -f "$REPO_DIR/completions/bash/$cmd" ]] && install -m 644 "$REPO_DIR/completions/bash/$cmd" "$B_DIR/$cmd"
        [[ -f "$REPO_DIR/completions/zsh/_$cmd" ]] && install -m 644 "$REPO_DIR/completions/zsh/_$cmd" "$Z_DIR/_$cmd"
        [[ -f "$REPO_DIR/completions/fish/$cmd.fish" ]] && install -m 644 "$REPO_DIR/completions/fish/$cmd.fish" "$F_DIR/$cmd.fish"
    done
    echo "Installed shell completions"
fi

if [[ "$WITH_MAN" -eq 1 ]]; then
    M_DIR="$([[ "$SYSTEM_MODE" -eq 1 ]] && echo "$SYSTEM_USR_SHARE_DIR/man/man1" || echo "$DATA_HOME/man/man1")"
    mkdir -p "$M_DIR"
    for cmd in "${CLI_COMMANDS[@]}"; do
        [[ -f "$REPO_DIR/docs/man/$cmd.1" ]] && install -m 644 "$REPO_DIR/docs/man/$cmd.1" "$M_DIR/$cmd.1"
    done
    echo "Installed man pages"
fi

if [[ "$ISOLATED_TEST" -eq 0 ]] && command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload 2>/dev/null || true
    if [[ "$WITH_DB_SYNC" -eq 1 ]]; then
        systemctl --user enable --now sap-db-sync.path sap-db-sync.timer 2>/dev/null || true
    fi
    if [[ "$WITH_ONLINE_DB_SYNC" -eq 1 ]]; then
        systemctl --user enable --now sap-db-online-sync.timer 2>/dev/null || true
    fi
    if [[ "$WITH_NET_PROBE_TIMER" -eq 1 ]]; then
        systemctl --user enable --now sap-net-probe.timer 2>/dev/null || true
    fi
    if [[ "$WITH_PROTON_UPDATER" -eq 1 ]]; then
        systemctl --user enable --now steam-auto-proton-update.timer 2>/dev/null || true
    fi
fi

echo "SAP v4.5.0 — Steam Auto-Profiler (100% Pure Blood) installed into $TARGET_DIR"
