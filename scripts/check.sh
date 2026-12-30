#!/usr/bin/env bash
# Unified local & CI verification entrypoint for SAP v4.4.0 (100% Pure Blood, Zero Python).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
export PATH="${HOME:-}/.blood/bin:$PATH"

echo "=== [1/8] Zero-Python & tracked bytecode check ==="
PY_FILES="$(find . -name '*.py' -not -path './.git/*' | sort)"
if [[ -n "$PY_FILES" ]]; then
    echo "FAIL: Python files found in repository:" >&2
    echo "$PY_FILES" >&2
    exit 1
fi
BAD_BYTECODE="$(git ls-files | grep -E '(^|/)__pycache__/|\.py[co]$' || true)"
if [[ -n "$BAD_BYTECODE" ]]; then
    echo "FAIL: Tracked Python bytecode found:" >&2
    echo "$BAD_BYTECODE" >&2
    exit 1
fi
echo "OK: zero Python files and zero tracked bytecode"

echo "=== [2/8] Blood check, lint, release builds, ldd isolation, and test suite ==="
if ! command -v blood >/dev/null 2>&1; then
    echo "FAIL: blood compiler not found in PATH" >&2
    exit 1
fi
(cd blood && blood check && blood lint)
mkdir -p build
if [[ ! -x build/sap ]] || [[ -n "$(find blood -name '*.blood' -newer build/sap -print -quit 2>/dev/null)" ]]; then
    (cd blood && blood build sap.main --release -o ../build/sap)
fi
if [[ ! -x build/sap-net-boost ]] || [[ -n "$(find blood -name '*.blood' -newer build/sap-net-boost -print -quit 2>/dev/null)" ]]; then
    (cd blood && blood build sap_net_helper.main --release -o ../build/sap-net-boost)
fi
if [[ ! -x build/sap-gui ]] || [[ -n "$(find blood -name '*.blood' -newer build/sap-gui -print -quit 2>/dev/null)" ]]; then
    (cd blood && blood build sap_gui.main --release -o ../build/sap-gui)
fi
SAP_NON_CORE_LIBS="$(ldd build/sap | awk '
    /linux-vdso\.so\.1/ { next }
    /ld-linux-/ { next }
    /[[:space:]]libc\.so\./ { next }
    /[[:space:]]libm\.so\./ { next }
    NF { print }
')"
if [[ -n "$SAP_NON_CORE_LIBS" ]]; then
    echo "FAIL: build/sap links unexpected libraries beyond libc/libm:" >&2
    echo "$SAP_NON_CORE_LIBS" >&2
    exit 1
fi
NET_NON_CORE_LIBS="$(ldd build/sap-net-boost | awk '
    /linux-vdso\.so\.1/ { next }
    /ld-linux-/ { next }
    /[[:space:]]libc\.so\./ { next }
    NF { print }
')"
if [[ -n "$NET_NON_CORE_LIBS" ]]; then
    echo "FAIL: build/sap-net-boost links unexpected libraries beyond libc:" >&2
    echo "$NET_NON_CORE_LIBS" >&2
    exit 1
fi
echo "OK: build/sap links libc + libm only; build/sap-net-boost links libc only; build/sap-gui links native wgpu/Vulkan"
(cd blood && blood test)
echo "OK: Blood check, lint, proofs, unit/E2E/parity tests, and release builds passed"

echo "=== [3/8] shellcheck -x ==="
mapfile -t shell_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?(ba|da)?sh)\b' bin/* install.sh scripts/*.sh 2>/dev/null || true
)
if ((${#shell_scripts[@]} > 0)); then
    shellcheck -x "${shell_scripts[@]}"
    echo "OK: shellcheck passed (${#shell_scripts[@]} script(s))"
fi

echo "=== [4/8] Pure Blood share/rules.json schema validation ==="
./build/sap --validate-rules share/rules.json schemas/rules.schema.json

echo "=== [5/8] Privacy & hardcoded path/machine-constant audit ==="
HOME_BAD_RE='/home/[a-z_][a-z0-9_-]{2,}\b'
STEAM64_RE='\b7656119[0-9]{10}\b'
EMAIL_RE='\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
MAC_RE='\b([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b'
PRIV_IP_RE='\b(10(\.[0-9]{1,3}){3}|192\.168(\.[0-9]{1,3}){2}|172\.(1[6-9]|2[0-9]|3[01])(\.[0-9]{1,3}){2})\b'
STATIC_HW_RE='\b(dt990_prox_eq_sink|adam_d3v_eq_sink|9800X3D|9070 XT)\b'

mapfile -t audit_files < <(
    { git ls-files; git ls-files --others --exclude-standard; } | sort -u
)
bad_home=()
bad_steam=()
bad_email=()
bad_mac=()
bad_ip=()
bad_hw=()
for f in "${audit_files[@]}"; do
    [[ -f "$f" ]] || continue
    [[ "$f" == "scripts/check.sh" ]] && continue
    case "${f,,}" in
        *.png|*.jpg|*.jpeg|*.webp|*.ico|*.gif) continue ;;
    esac
    # Strip mock /home/user occurrences before checking personal /home/<user> paths.
    if grep -Eq "$HOME_BAD_RE" < <(sed -E 's|/home/user\b|/home/MOCK|g' "$f"); then
        bad_home+=("$f")
    fi
    if grep -Eq "$STEAM64_RE" "$f"; then bad_steam+=("$f"); fi
    if grep -Eq "$EMAIL_RE" "$f"; then bad_email+=("$f"); fi
    mac_hits="$(grep -Eo "$MAC_RE" "$f" | grep -Ev '^(AA:BB:CC:DD:EE:FF|00:11:22:33:44:55)$' || true)"
    if [[ -n "$mac_hits" ]]; then bad_mac+=("$f"); fi
    if grep -Eq "$PRIV_IP_RE" "$f"; then bad_ip+=("$f"); fi
    if [[ "$f" == blood/* || "$f" == bin/* || "$f" == "install.sh" ]]; then
        if grep -Eq "$STATIC_HW_RE" "$f"; then bad_hw+=("$f"); fi
    fi
done
if ((${#bad_home[@]} + ${#bad_steam[@]} + ${#bad_email[@]} + ${#bad_mac[@]} + ${#bad_ip[@]} + ${#bad_hw[@]} > 0)); then
    echo "Hardcoded /home/<user>: ${bad_home[*]}" >&2
    echo "Hardcoded Steam64 ID: ${bad_steam[*]}" >&2
    echo "Personal email: ${bad_email[*]}" >&2
    echo "Personal MAC: ${bad_mac[*]}" >&2
    echo "Private IP: ${bad_ip[*]}" >&2
    echo "Static hardware/sink constants: ${bad_hw[*]}" >&2
    exit 1
fi
echo "OK: privacy & machine-constant audit clean (${#audit_files[@]} files)"

echo "=== [6/8] Isolated install.sh + sap-gui + idempotency + uninstall ==="
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh --with-online-db-sync >/dev/null
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh --with-online-db-sync >/dev/null
test -x "$TMP_HOME/.local/bin/sap"
test -x "$TMP_HOME/.local/bin/sap-net-boost"
test -L "$TMP_HOME/.local/bin/steam-net-boost"
test -x "$TMP_HOME/.local/bin/sap-gui"
test -L "$TMP_HOME/.local/bin/steam-auto-run"
test -L "$TMP_HOME/.local/bin/steam-auto-ui"
test -L "$TMP_HOME/.local/bin/vr-run"
test -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
test -f "$TMP_HOME/.config/systemd/user/sap-db-sync.path"
test -f "$TMP_HOME/.config/systemd/user/sap-db-online-sync.timer"
if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$TMP_HOME/.local/share/applications/steam-auto-profiler.desktop"
fi
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh --uninstall >/dev/null
test ! -e "$TMP_HOME/.local/bin/sap"
test ! -e "$TMP_HOME/.local/bin/sap-net-boost"
test ! -e "$TMP_HOME/.local/bin/steam-net-boost"
test ! -e "$TMP_HOME/.local/bin/sap-gui"
test ! -e "$TMP_HOME/.local/bin/steam-auto-run"
test ! -e "$TMP_HOME/.local/bin/steam-auto-ui"
test ! -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
echo "OK: isolated install.sh idempotency & uninstall passed"

echo "=== [7/8] CLI/completion/man parity & EN/RU docs ==="
commands=(
    sap steam-auto-bench steam-auto-clean-shaders steam-auto-detect
    steam-auto-proton-update steam-auto-run steam-auto-sync
    steam-auto-ui steam-net-boost vr-run
)
missing=()
for cmd in "${commands[@]}"; do
    [[ -f "bin/$cmd" ]] || missing+=("bin/$cmd")
    [[ -f "completions/bash/$cmd" ]] || missing+=("completions/bash/$cmd")
    [[ -f "completions/fish/$cmd.fish" ]] || missing+=("completions/fish/$cmd.fish")
    [[ -f "completions/zsh/_$cmd" ]] || missing+=("completions/zsh/_$cmd")
    [[ -f "docs/man/$cmd.1" ]] || missing+=("docs/man/$cmd.1")
done
guides="$(find docs/i18n -name 'USER_GUIDE.*.md' | sort)"
if ((${#missing[@]} > 0)) || [[ "$guides" != "docs/i18n/cis/USER_GUIDE.ru.md" ]]; then
    echo "FAIL: parity error missing=(${missing[*]}) guides=($guides)" >&2
    exit 1
fi
if command -v groff >/dev/null 2>&1; then
    for manpage in docs/man/*.1; do
        groff -ww -man -Tutf8 "$manpage" >/dev/null
    done
    echo "OK: groff -ww clean for all man pages"
fi
echo "OK: all 10 commands have completions/man pages; docs/i18n contains EN + RU only"

echo "=== [8/8] Runtime smoke checks ==="
./bin/sap ui --check >/dev/null
./bin/steam-auto-ui --check >/dev/null
./build/sap-net-boost --help >/dev/null
./build/sap-gui --check >/dev/null
./build/sap-gui --headless-test >/dev/null
./build/sap doctor >/dev/null
./build/sap db inspect >/dev/null
./build/sap clean-prefixes --report >/dev/null
echo "ALL CHECKS PASSED"
