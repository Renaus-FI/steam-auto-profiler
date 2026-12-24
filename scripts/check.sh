#!/usr/bin/env bash
# Unified local & CI verification entrypoint for steam-auto-profiler.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "=== [1/9] Tracked bytecode check ==="
python3 - <<'PY'
import subprocess, sys
files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
bad = [f for f in files if "/__pycache__/" in f"/{f}" or f.endswith((".pyc", ".pyo"))]
if bad:
    print("Tracked bytecode found:", bad, file=sys.stderr)
    sys.exit(1)
print("OK: zero tracked bytecode")
PY

echo "=== [2/9] shellcheck -x ==="
mapfile -t shell_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?(ba|da)?sh)\b' bin/* install.sh scripts/*.sh 2>/dev/null || true
)
if ((${#shell_scripts[@]} > 0)); then
    shellcheck -x "${shell_scripts[@]}"
    echo "OK: shellcheck passed (${#shell_scripts[@]} script(s))"
fi
shellcheck -x packaging/aur/*/PKGBUILD packaging/aur/*/*.install
echo "OK: shellcheck passed (AUR package scripts)"

echo "=== [3/9] py_compile (all Python executables + tests) ==="
mapfile -t py_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?python3?)\b' bin/* 2>/dev/null || true
)
python3 -B -m py_compile "${py_scripts[@]}" tests/*.py
echo "OK: py_compile passed (${#py_scripts[@]} bin + tests)"

if command -v ruff >/dev/null 2>&1; then
    echo "=== [optional] ruff check ==="
    ruff check "${py_scripts[@]}" tests/*.py
fi

echo "=== [4/9] share/rules.json schema validation ==="
python3 - <<'PY'
import json, pathlib, sys
rules_path = pathlib.Path("share/rules.json")
dupes = []
def no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            dupes.append(key)
        obj[key] = value
    return obj
data = json.loads(rules_path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)
required = {
    "schema_version", "gpu_pci", "ignored_appids", "tool_or_2d_extra_appids",
    "anticheat_appids", "retired_proton_vars", "managed_proton_vars",
    "vkbasalt_presets", "per_appid_rules",
}
missing = required - set(data.keys())
retired = set(data.get("retired_proton_vars", []))
bad_appids = sorted(str(key) for key in data.get("per_appid_rules", {}) if not str(key).isdigit())
managed = set(data.get("managed_proton_vars", []))
if data.get("schema_version") != 1 or missing or dupes or bad_appids or managed & retired:
    print(f"Invalid share/rules.json: missing={sorted(missing)} duplicates={dupes} bad_appids={bad_appids} retired_in_managed={sorted(managed & retired)}", file=sys.stderr)
    sys.exit(1)
print(f"OK: share/rules.json schema_version=1 ({len(data['per_appid_rules'])} per-AppID rules)")
PY

echo "=== [5/9] Privacy & hardcoded path audit (all tracked files) ==="
python3 - <<'PY'
import pathlib, re, subprocess, sys
home_re = re.compile(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b")
steam64_re = re.compile(r"\b7656119\d{10}\b")
email_re = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
mac_re = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
private_ip_re = re.compile(r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b")
files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
bad_home, bad_steam, bad_email, bad_mac, bad_ip = [], [], [], [], []
for f in files:
    p = pathlib.Path(f)
    if not p.is_file() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".ico", ".gif"):
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if home_re.search(txt):
        bad_home.append(f)
    if steam64_re.search(txt):
        bad_steam.append(f)
    if email_re.search(txt):
        bad_email.append(f)
    macs = mac_re.findall(txt)
    if any(mac not in {"AA:BB:CC:DD:EE:FF", "00:11:22:33:44:55"} for mac in macs):
        bad_mac.append(f)
    if private_ip_re.search(txt):
        bad_ip.append(f)
if bad_home or bad_steam or bad_email or bad_mac or bad_ip:
    print("Hardcoded /home/<user>:", bad_home, file=sys.stderr)
    print("Hardcoded Steam64 ID:", bad_steam, file=sys.stderr)
    print("Personal email:", bad_email, file=sys.stderr)
    print("Personal MAC:", bad_mac, file=sys.stderr)
    print("Private IP:", bad_ip, file=sys.stderr)
    sys.exit(1)
print(f"OK: privacy audit clean ({len(files)} tracked files)")
PY

echo "=== [6/9] Isolated install.sh + idempotency + desktop-file-validate + uninstall ==="
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    SAP_SKIP_GUI_VENV=1 ./install.sh >/dev/null
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    SAP_SKIP_GUI_VENV=1 ./install.sh >/dev/null
test -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$TMP_HOME/.local/share/applications/steam-auto-profiler.desktop"
    echo "OK: desktop-file-validate passed"
else
    echo "SKIP: desktop-file-validate not installed"
fi
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR="$TMP_HOME/sysshare" \
    STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR="$TMP_HOME/usrshare" \
    STEAM_AUTO_PROFILER_SUDOERS_DIR="$TMP_HOME/sudoers" \
    STEAM_AUTO_PROFILER_UDEV_DIR="$TMP_HOME/udev" \
    STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR="$TMP_HOME/hooks" \
    ./install.sh --uninstall >/dev/null
test ! -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
echo "OK: install.sh idempotency & uninstall passed"

echo "=== [7/9] CLI/completion/man/AUR parity ==="
python3 - <<'PY'
import pathlib, sys
root = pathlib.Path(".")
commands = [
    "steam-auto-bench", "steam-auto-clean-shaders", "steam-auto-detect",
    "steam-auto-proton-update", "steam-auto-run", "steam-auto-sync",
    "steam-auto-ui", "steam-net-boost", "vr-run",
]
missing = []
for cmd in commands:
    if not (root / "bin" / cmd).is_file():
        missing.append(f"bin/{cmd}")
    if not (root / "completions" / "bash" / cmd).is_file():
        missing.append(f"completions/bash/{cmd}")
    fish_name = f"{cmd}.fish"
    if not (root / "completions" / "fish" / fish_name).is_file():
        missing.append(f"completions/fish/{fish_name}")
    if not (root / "completions" / "zsh" / f"_{cmd}").is_file():
        missing.append(f"completions/zsh/_{cmd}")
    if not (root / "docs" / "man" / f"{cmd}.1").is_file():
        missing.append(f"docs/man/{cmd}.1")
if missing:
    print("Missing CLI parity assets:", *missing, sep="\n", file=sys.stderr)
    sys.exit(1)
print("OK: all 9 binaries have Bash/Zsh/Fish completions and man pages")
PY

for aur_file in packaging/aur/*/PKGBUILD packaging/aur/*/*.install; do
    bash -n "$aur_file"
done
echo "OK: AUR PKGBUILD and .install syntax passed"

if command -v groff >/dev/null 2>&1; then
    for man_page in docs/man/*.1; do
        groff -man -Tutf8 -ww -z "$man_page"
    done
    echo "OK: groff validated all man pages"
else
    echo "SKIP: groff not installed"
fi

echo "=== [8/9] Unit test suite ==="
python3 -B -m unittest discover -s tests -v

echo "=== [9/9] Runtime smoke checks & i18n drift summary ==="
./bin/steam-auto-ui --check >/dev/null
./bin/steam-auto-run --doctor >/dev/null
python3 - <<'PY'
import glob, pathlib
retired = ("PROTON_ENABLE_HDR", "PROTON_VKREFLEX", "PROTON_MEDIA_USE_GST", "PROTON_MEDIA_FORCE_GST", "PROTON_ENABLE_MEDIACONV", "PROTON_FSR3_UPGRADE", "PROTON_VKD3D_HEAP", "WINEPULSE_FAST_POLLING")
drifted = 0
for f in sorted(glob.glob("docs/i18n/**/USER_GUIDE.*.md", recursive=True)):
    txt = pathlib.Path(f).read_text(encoding="utf-8", errors="ignore")
    if any(flag in txt for flag in retired):
        drifted += 1
if drifted:
    print(f"INFO: {drifted} translated docs/i18n/ guide(s) still reference retired flags (non-fatal drift notice)")
else:
    print("OK: zero retired flags in docs/i18n/")
PY
echo "ALL CHECKS PASSED"
