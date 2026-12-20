# AUR Packaging (`steam-auto-profiler` / `steam-auto-profiler-git`)

Arch Linux and CachyOS packaging definitions for Steam Auto-Profiler:

- `steam-auto-profiler/` — tagged release package (`v2.7.1`)
- `steam-auto-profiler-git/` — VCS package tracking the default branch

Both packages follow Arch Linux FHS conventions (`arch=('any')`, `license=('MIT')`,
binaries in `/usr/bin/`, completions in `/usr/share/{bash-completion,zsh,fish}/`,
man pages in `/usr/share/man/man1/`, rules in `/usr/share/steam-auto-profiler/`,
docs in `/usr/share/doc/$pkgname/`, license in `/usr/share/licenses/$pkgname/`).
Nothing is installed into `/usr/local/`.

## Installation

### From AUR (once published)

Using an AUR helper such as `paru` or `yay`:

```bash
paru -S steam-auto-profiler
# or the development package:
paru -S steam-auto-profiler-git
```

### Local build with `makepkg`

```bash
cd packaging/aur/steam-auto-profiler   # or steam-auto-profiler-git
makepkg -si
```

After installation, verify your environment:

```bash
steam-auto-run --doctor
```

Optional integrations (user-space systemd units for auto-sync and Proton-CachyOS
updates, `steam-net-boost` sudoers rule, Steam Controller 2026 udev rules, and the
Mesa shader-cache pacman hook) are intentionally left unconfigured by the package
and can be enabled manually following `/usr/share/doc/$pkgname/USER_GUIDE.md`.

## Runtime Note: `rules.json` Lookup Order

Both packages install `rules.json` to `/usr/share/steam-auto-profiler/rules.json`.
All five rule-consuming tools (`steam-auto-run`, `steam-auto-detect`, `steam-auto-sync`,
`steam-auto-ui`, and `steam-auto-proton-update`) check in order:

1. `$SCRIPT_DIR/../share/rules.json` (source tree / portable layout)
2. `${XDG_DATA_HOME:-$HOME/.local/share}/steam-auto-profiler/rules.json`
3. `/usr/local/share/steam-auto-profiler/rules.json`
4. `/usr/share/steam-auto-profiler/rules.json`

When none of those paths exist, `bin/*` fails open cleanly using its built-in
inline rules. To override rules locally without modifying system paths, copy
`/usr/share/steam-auto-profiler/rules.json` into
`${XDG_DATA_HOME:-$HOME/.local/share}/steam-auto-profiler/rules.json`.

## Maintainer Release Workflow

For each tagged release (e.g. `v2.7.1`):

1. Update `pkgver` (and reset `pkgrel=1`) in `packaging/aur/steam-auto-profiler/PKGBUILD`.
   Update the baseline `pkgver` placeholder in `steam-auto-profiler-git/PKGBUILD` if needed.
2. Fetch and record the release tarball checksum (`steam-auto-profiler` only):

   ```bash
   cd packaging/aur/steam-auto-profiler
   updpkgsums
   ```

3. Regenerate `.SRCINFO` in each package directory:

   ```bash
   makepkg --printsrcinfo > .SRCINFO
   ```

4. Build and validate with `namcap` (install `namcap` if not present):

   ```bash
   makepkg -sf
   namcap PKGBUILD
   namcap steam-auto-profiler-*.pkg.tar.*
   ```

5. Run syntax and lint checks on `PKGBUILD` and `.install`:

   ```bash
   bash -n PKGBUILD steam-auto-profiler.install
   shellcheck -s bash -e SC2034,SC2154,SC2164 PKGBUILD
   shellcheck -s bash steam-auto-profiler.install
   ```

6. Commit and push the updated `PKGBUILD`, `.install` (if changed), and `.SRCINFO`
   to the corresponding AUR repository.
