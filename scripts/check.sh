#!/usr/bin/env bash
# Unified local & CI verification entrypoint for steam-auto-profiler v3.0 (Blood).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
export PATH="${HOME:-}/.blood/bin:$PATH"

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

echo "=== [2/9] Blood workspace check, lint, formal verification & unit tests ==="
if command -v blood >/dev/null 2>&1; then
    (cd blood && blood check && blood lint && blood test)
    if [[ ! -x build/sap ]] || [[ -n "$(find blood -name '*.blood' -newer build/sap -print -quit 2>/dev/null)" ]]; then
        mkdir -p build
        (cd blood && blood build sap.main --release -o ../build/sap)
    fi
    echo "OK: Blood check, lint, tests, pkg/verify proofs, and release build passed"
else
    echo "FAIL: blood compiler not found in PATH" >&2
    exit 1
fi

echo "=== [3/9] shellcheck -x ==="
mapfile -t shell_scripts < <(
    grep -lE '^#!(/(usr/)?bin/(env[[:space:]]+)?(ba|da)?sh)\b' bin/* install.sh scripts/*.sh 2>/dev/null || true
)
if ((${#shell_scripts[@]} > 0)); then
    shellcheck -x "${shell_scripts[@]}"
    echo "OK: shellcheck passed (${#shell_scripts[@]} script(s))"
fi
shellcheck -x packaging/aur/*/PKGBUILD packaging/aur/*/*.install
echo "OK: shellcheck passed (AUR package scripts)"

echo "=== [4/9] py_compile (Python UI + tests) ==="
python3 -B -m py_compile bin/steam-auto-ui tests/*.py
echo "OK: py_compile passed"

echo "=== [5/9] share/rules.json schema validation ==="
python3 - <<'PY'
import json, pathlib, sys
rules_path = pathlib.Path("share/rules.json")
schema_path = pathlib.Path("schemas/rules.schema.json")
dupes = []
def no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            dupes.append(key)
        obj[key] = value
    return obj
data = json.loads(rules_path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)
schema = json.loads(schema_path.read_text(encoding="utf-8"))
required = set(schema["required"])
missing = required - set(data.keys())
retired = set(data.get("retired_proton_vars", []))
bad_appids = sorted(str(key) for key in data.get("per_appid_rules", {}) if not str(key).isdigit())
managed = set(data.get("managed_proton_vars", []))
if data.get("schema_version") != 1 or missing or dupes or bad_appids or managed & retired:
    print(f"Invalid share/rules.json: missing={sorted(missing)} duplicates={dupes} bad_appids={bad_appids} retired_in_managed={sorted(managed & retired)}", file=sys.stderr)
    sys.exit(1)
print(f"OK: share/rules.json valid against schemas/rules.schema.json ({len(data['per_appid_rules'])} rules)")
PY

echo "=== [6/9] Privacy & hardcoded path/machine-constant audit ==="
python3 - <<'PY'
import pathlib, re, subprocess, sys
home_re = re.compile(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b")
steam64_re = re.compile(r"\b7656119\d{10}\b")
email_re = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
mac_re = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
private_ip_re = re.compile(r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b")
static_hw_re = re.compile(r"\b(?:dt990_prox_eq_sink|adam_d3v_eq_sink|9800X3D|9070 XT)\b")
tracked = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], text=True).splitlines()
files = sorted(set(tracked) | set(untracked))
bad_home, bad_steam, bad_email, bad_mac, bad_ip, bad_hw = [], [], [], [], [], []
for f in files:
    p = pathlib.Path(f)
    if not p.is_file() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".ico", ".gif"):
        continue
    if f in ("scripts/check.sh",):
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if home_re.search(txt): bad_home.append(f)
    if steam64_re.search(txt): bad_steam.append(f)
    if email_re.search(txt): bad_email.append(f)
    macs = mac_re.findall(txt)
    if any(mac not in {"AA:BB:CC:DD:EE:FF", "00:11:22:33:44:55"} for mac in macs):
        bad_mac.append(f)
    if private_ip_re.search(txt): bad_ip.append(f)
    if f.startswith(("blood/", "bin/", "install.sh")) and static_hw_re.search(txt):
        bad_hw.append(f)
if bad_home or bad_steam or bad_email or bad_mac or bad_ip or bad_hw:
    print("Hardcoded /home/<user>:", bad_home, file=sys.stderr)
    print("Hardcoded Steam64 ID:", bad_steam, file=sys.stderr)
    print("Personal email:", bad_email, file=sys.stderr)
    print("Personal MAC:", bad_mac, file=sys.stderr)
    print("Private IP:", bad_ip, file=sys.stderr)
    print("Static hardware/sink constants:", bad_hw, file=sys.stderr)
    sys.exit(1)
print(f"OK: privacy & machine-constant audit clean ({len(files)} files)")
PY

echo "=== [7/9] Isolated install.sh + symlink + idempotency + uninstall ==="
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh >/dev/null
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh >/dev/null
test -x "$TMP_HOME/.local/bin/sap"
test -L "$TMP_HOME/.local/bin/steam-auto-run"
test -L "$TMP_HOME/.local/bin/vr-run"
test -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
test -f "$TMP_HOME/.config/systemd/user/sap-db-sync.path"
if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$TMP_HOME/.local/share/applications/steam-auto-profiler.desktop"
fi
env HOME="$TMP_HOME" XDG_CONFIG_HOME="$TMP_HOME/.config" XDG_DATA_HOME="$TMP_HOME/.local/share" \
    XDG_STATE_HOME="$TMP_HOME/.local/state" STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR="$TMP_HOME/sysbin" \
    ./install.sh --uninstall >/dev/null
test ! -e "$TMP_HOME/.local/bin/sap"
test ! -e "$TMP_HOME/.local/bin/steam-auto-run"
test ! -f "$TMP_HOME/.local/share/steam-auto-profiler/rules.json"
echo "OK: isolated install.sh idempotency & uninstall passed"

echo "=== [8/9] CLI/completion/man parity & EN/RU docs ==="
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
    if not (root / "bin" / cmd).is_file(): missing.append(f"bin/{cmd}")
    if not (root / "completions" / "bash" / cmd).is_file(): missing.append(f"completions/bash/{cmd}")
    if not (root / "completions" / "fish" / f"{cmd}.fish").is_file(): missing.append(f"completions/fish/{cmd}.fish")
    if not (root / "completions" / "zsh" / f"_{cmd}").is_file(): missing.append(f"completions/zsh/_{cmd}")
    if not (root / "docs" / "man" / f"{cmd}.1").is_file(): missing.append(f"docs/man/{cmd}.1")
guides = sorted(str(p) for p in (root / "docs" / "i18n").glob("**/USER_GUIDE.*.md"))
if missing or guides != ["docs/i18n/cis/USER_GUIDE.ru.md"]:
    print(f"Parity error: missing={missing} guides={guides}", file=sys.stderr)
    sys.exit(1)
print("OK: all 9 commands have completions/man pages; docs/i18n contains EN + RU only")
PY

echo "=== [9/9] Python unit/integration tests & runtime smoke checks ==="
python3 -B -m unittest discover -s tests -v
./bin/steam-auto-ui --check >/dev/null
./build/sap run --doctor >/dev/null
./build/sap db inspect >/dev/null
echo "ALL CHECKS PASSED"
