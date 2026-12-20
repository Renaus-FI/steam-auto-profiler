#!/usr/bin/env bash
# Dry-run release readiness helper for steam-auto-profiler.
# Never tags, pushes, or runs sudo.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

usage() {
    cat <<'EOF'
Usage: scripts/prepare-release.sh [--skip-checks] <vX.Y.Z>

Dry-run release preparation checklist:
  1. Validates semver tag format (e.g. v2.7.0).
  2. Verifies CHANGELOG.md contains a heading for the release version.
  3. Runs ./scripts/check.sh (unless --skip-checks is passed).
  4. Checks AUR PKGBUILD pkgver parity.
  5. Prints exact manual commands to tag, push, publish via gh, and update AUR.

This script never creates git tags, pushes commits, or runs sudo.
EOF
}

SKIP_CHECKS=0
TAG=""

while (($#)); do
    case "$1" in
        -h|--help)
            usage
            exit 0
            ;;
        --skip-checks)
            SKIP_CHECKS=1
            shift
            ;;
        -*)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
        *)
            if [[ -n "$TAG" ]]; then
                echo "Error: unexpected extra argument: $1" >&2
                usage >&2
                exit 2
            fi
            TAG="$1"
            shift
            ;;
    esac
done

if [[ -z "$TAG" ]]; then
    echo "Error: missing release tag argument (expected vX.Y.Z)." >&2
    usage >&2
    exit 2
fi

if [[ ! "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]]; then
    echo "Error: invalid tag format '$TAG' (expected vX.Y.Z)." >&2
    exit 2
fi

VER="${TAG#v}"
VER_ESC="${VER//./\\.}"

echo "=== [1/3] Checking CHANGELOG.md for [$VER] ==="
if [[ ! -f CHANGELOG.md ]]; then
    echo "Error: CHANGELOG.md not found." >&2
    exit 1
fi
if ! grep -Eq "^## \\[${VER_ESC}\\]" CHANGELOG.md; then
    echo "Error: CHANGELOG.md does not contain a '## [$VER]' release heading." >&2
    exit 1
fi
echo "OK: found '## [$VER]' in CHANGELOG.md"

echo "=== [2/3] Checking repository verification suite ==="
if [[ "$SKIP_CHECKS" -eq 1 ]]; then
    echo "SKIP: ./scripts/check.sh skipped (--skip-checks)"
else
    ./scripts/check.sh
fi

echo "=== [3/3] Checking AUR PKGBUILD pkgver parity ==="
AUR_PKGBUILD="packaging/aur/steam-auto-profiler/PKGBUILD"
if [[ -f "$AUR_PKGBUILD" ]]; then
    PKGVER="$(sed -n 's/^pkgver=//p' "$AUR_PKGBUILD" | head -n1 || true)"
    if [[ "$PKGVER" == "$VER" ]]; then
        echo "OK: $AUR_PKGBUILD pkgver=$PKGVER matches $TAG"
    else
        echo "WARN: $AUR_PKGBUILD has pkgver=${PKGVER:-<unset>} (expected $VER)"
    fi
else
    echo "WARN: $AUR_PKGBUILD not found"
fi

cat <<EOF

=== Dry-Run Release Commands for ${TAG} (not executed) ===

# 1. Tag the release on main after merging
git tag -a ${TAG} -m "Release ${TAG}"

# 2. Push main and the tag
git push origin main && git push origin ${TAG}

# 3. Publish the GitHub release via gh CLI
gh release create ${TAG} --title "${TAG}" --generate-notes

# 4. Update AUR PKGBUILD checksums and .SRCINFO
cd packaging/aur/steam-auto-profiler
updpkgsums
makepkg --printsrcinfo > .SRCINFO
namcap PKGBUILD
EOF
