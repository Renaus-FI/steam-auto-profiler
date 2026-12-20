#!/usr/bin/env bash
# Unified local & CI verification entrypoint for steam-auto-profiler.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "=== [1/8] Tracked bytecode check ==="
python3 - <<'PY'
import subprocess, sys
files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
bad = [f for f in files if "/__pycache__/" in f"/{f}" or f.endswith((".pyc", ".pyo"))]
if bad:
    print("Tracked bytecode found:", bad, file=sys.stderr)
    sys.exit(1)
print("OK: zero tracked bytecode")
PY

echo "=== [2/8] shellcheck -x ==="
mapfile -t shell_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?(ba|da)?sh)\b' bin/* install.sh scripts/*.sh 2>/dev/null || true
)
if ((${#shell_scripts[@]} > 0)); then
    shellcheck -x "${shell_scripts[@]}"
    echo "OK: shellcheck passed (${#shell_scripts[@]} script(s))"
fi

echo "=== [3/8] py_compile (all Python executables + tests) ==="
mapfile -t py_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?python3?)\b' bin/* 2>/dev/null || true
)
python3 -B -m py_compile "${py_scripts[@]}" tests/*.py
echo "OK: py_compile passed (${#py_scripts[@]} bin + tests)"

if command -v ruff >/dev/null 2>&1; then
    echo "=== [optional] ruff check ==="
    ruff check "${py_scripts[@]}" tests/*.py
fi

echo "=== [4/8] share/rules.json schema validation ==="
python3 - <<'PY'
import json, pathlib, sys
rules_path = pathlib.Path("share/rules.json")
data = json.loads(rules_path.read_text(encoding="utf-8"))
required = {
    "schema_version", "gpu_pci", "ignored_appids", "tool_or_2d_extra_appids",
    "anticheat_appids", "retired_proton_vars", "managed_proton_vars",
    "vkbasalt_presets", "per_appid_rules",
}
missing = required - set(data.keys())
if data.get("schema_version") != 1 or missing:
    print(f"Invalid share/rules.json: missing={sorted(missing)}", file=sys.stderr)
    sys.exit(1)
print(f"OK: share/rules.json schema_version=1 ({len(data['per_appid_rules'])} per-AppID rules)")
PY

echo "=== [5/8] Privacy & hardcoded path audit (all tracked files) ==="
python3 - <<'PY'
import pathlib, re, subprocess, sys
home_re = re.compile(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b")
steam64_re = re.compile(r"\b7656119\d{10}\b")
files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
bad_home, bad_steam = [], []
for f in files:
    p = pathlib.Path(f)
    if not p.is_file() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".ico", ".gif"):
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if home_re.search(txt):
        bad_home.append(f)
    if steam64_re.search(txt):
        bad_steam.append(f)
if bad_home or bad_steam:
    print("Hardcoded /home/<user>:", bad_home, file=sys.stderr)
    print("Hardcoded Steam64 ID:", bad_steam, file=sys.stderr)
    sys.exit(1)
print(f"OK: privacy audit clean ({len(files)} tracked files)")
PY

echo "=== [6/8] Isolated install.sh + idempotency + desktop-file-validate + uninstall ==="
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

echo "=== [7/8] Unit test suite ==="
python3 -B -m unittest discover -s tests -v

echo "=== [8/8] Runtime smoke checks & i18n drift summary ==="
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
