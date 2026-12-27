"""Tests for v3.0 EN/RU guides, troubleshooting/FAQ docs, completions, man pages, and AUR packaging."""

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COMMANDS = (
    "steam-auto-run",
    "steam-auto-detect",
    "steam-auto-sync",
    "steam-auto-proton-update",
    "steam-auto-ui",
    "steam-auto-clean-shaders",
    "steam-auto-bench",
    "vr-run",
    "steam-net-boost",
)

RETIRED_FLAGS = (
    "PROTON_ENABLE_HDR",
    "PROTON_VKREFLEX",
    "PROTON_MEDIA_USE_GST",
    "PROTON_MEDIA_FORCE_GST",
    "PROTON_ENABLE_MEDIACONV",
    "PROTON_FSR3_UPGRADE",
    "PROTON_VKD3D_HEAP",
    "WINEPULSE_FAST_POLLING",
)

OBSOLETE_MARKERS = (
    "RADV_PERFTEST=sam,transfer_queue",
    "RADV_PERFTEST=sam",
    "Steam Auto-Profiler v2.1",
    "Steam Auto-Profiler v2.0",
    "AUTO_AFMF=1",
)

REQUIRED_V30_MARKERS = (
    "machine.db",
    "sap db",
    "sap tui",
    "share/rules.json",
    "SAP_NO_CACHE=1",
    "PROTON_SPATIAL_SOUND",
    "LOW_LATENCY_LAYER=0",
    "RADV_EXP_COMPUTE",
    "sharp-taa.conf",
    "VKBASALT_TOGGLE_KEY=Pause",
    "--dry-run --json",
    "--explain",
    "--export-diag",
    "--doctor",
    "steam-auto-proton-update",
    "steam-auto-clean-shaders",
)

PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME)\b|\{\{[^}]+\}\}")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


class I18nDocsAndPackagingTests(unittest.TestCase):
    def test_en_and_ru_guides_synced_and_clean(self):
        translated = sorted((ROOT / "docs" / "i18n").glob("**/USER_GUIDE.*.md"))
        self.assertEqual(
            [p.relative_to(ROOT).as_posix() for p in translated],
            ["docs/i18n/cis/USER_GUIDE.ru.md"],
            f"Expected only RU translated guide, found {translated}",
        )

        guides = [ROOT / "docs" / "USER_GUIDE.md", *translated]
        for guide in guides:
            text = guide.read_text(encoding="utf-8")
            self.assertGreaterEqual(len(text.splitlines()), 100, f"Guide looks truncated: {guide}")

            for flag in RETIRED_FLAGS:
                self.assertNotIn(flag, text, f"Retired flag {flag} still present in {guide}")

            for marker in OBSOLETE_MARKERS:
                self.assertNotIn(marker, text, f"Obsolete marker {marker!r} still present in {guide}")

            for marker in REQUIRED_V30_MARKERS:
                self.assertIn(marker, text, f"Missing v3.0 marker {marker!r} in {guide}")

            self.assertIsNone(PLACEHOLDER_RE.search(text), f"Placeholder text found in {guide}")

            for target in LINK_RE.findall(text):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                resolved = (guide.parent / target.split("#", 1)[0]).resolve()
                self.assertTrue(resolved.exists(), f"Broken link {target!r} in {guide}")

    def test_troubleshooting_and_faq_docs_and_readme_links(self):
        troubleshooting = ROOT / "docs" / "TROUBLESHOOTING.md"
        faq = ROOT / "docs" / "FAQ.md"
        readme = ROOT / "README.md"

        self.assertTrue(troubleshooting.is_file())
        self.assertTrue(faq.is_file())

        readme_text = readme.read_text(encoding="utf-8")
        self.assertIn("docs/TROUBLESHOOTING.md", readme_text)
        self.assertIn("docs/FAQ.md", readme_text)

        ts_text = troubleshooting.read_text(encoding="utf-8")
        for token in (
            "low_latency_layer#39",
            "2073850",
            "#369",
            "wmma_rdna3_workaround",
            "#364",
            "594650",
            "CrySpatial",
            "sharp-taa.conf",
            "toggleKey = Pause",
            "depthCapture = off",
            "#251",
            "SDR brightness",
            "Peak brightness",
            "capture.props",
            "device.form-factor",
            "VR_PATHREG_OVERRIDE",
            "SUDO_USER",
            "visudo",
        ):
            self.assertIn(token, ts_text, f"Missing troubleshooting topic {token!r}")

        faq_text = faq.read_text(encoding="utf-8")
        for token in ("SAP_NO_CACHE=1", "USE_OPENAL_HRTF", "--toolchain", "--export-diag"):
            self.assertIn(token, faq_text, f"Missing FAQ topic {token!r}")

        for doc in (troubleshooting, faq):
            for target in LINK_RE.findall(doc.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                resolved = (doc.parent / target.split("#", 1)[0]).resolve()
                self.assertTrue(resolved.exists(), f"Broken link {target!r} in {doc}")

    def test_shell_completions_exist_and_parse(self):
        key_flags = {
            "steam-auto-run": ("--dry-run", "--json", "--explain", "--export-diag", "--doctor", "--clean-stale"),
            "steam-auto-detect": ("--inspect", "--json", "--audio-info"),
            "steam-auto-sync": ("--sanitize", "--report", "--keep-backups"),
            "steam-auto-proton-update": ("--toolchain", "--set-toolchain", "--audit-contract"),
            "steam-auto-ui": ("--gui", "--tui", "--check", "--lang"),
            "steam-auto-clean-shaders": ("--dry-run", "--report", "--json", "--user", "--hook"),
            "steam-auto-bench": ("--json", "--markdown", "--baseline-label", "--candidate-label", "--stutter-factor"),
            "vr-run": ("--dry-run",),
            "steam-net-boost": ("status", "--iface", "--pid", "-h", "--help"),
        }
        shellcheck = shutil.which("shellcheck")
        zsh = shutil.which("zsh")
        fish = shutil.which("fish")

        for cmd in COMMANDS:
            bash_f = ROOT / "completions" / "bash" / cmd
            zsh_f = ROOT / "completions" / "zsh" / f"_{cmd}"
            fish_f = ROOT / "completions" / "fish" / f"{cmd}.fish"
            for path in (bash_f, zsh_f, fish_f):
                self.assertTrue(path.is_file(), f"Missing completion: {path}")
                content = path.read_text(encoding="utf-8")
                for flag in key_flags[cmd]:
                    if path == fish_f and flag.startswith("--"):
                        expected = f"-l {flag[2:]}"
                    elif path == fish_f and len(flag) == 2 and flag.startswith("-"):
                        expected = f"-s {flag[1:]}"
                    else:
                        expected = flag
                    self.assertIn(expected, content, f"Missing {expected!r} in {path}")

            res_b = subprocess.run(["bash", "-n", str(bash_f)], text=True, capture_output=True, check=False)
            self.assertEqual(res_b.returncode, 0, res_b.stderr)
            if shellcheck:
                res_sc = subprocess.run(
                    [shellcheck, "-s", "bash", str(bash_f)],
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_sc.returncode, 0, res_sc.stdout + res_sc.stderr)
            if zsh:
                res_z = subprocess.run([zsh, "-n", str(zsh_f)], text=True, capture_output=True, check=False)
                self.assertEqual(res_z.returncode, 0, res_z.stderr)
            if fish:
                res_f = subprocess.run([fish, "-n", str(fish_f)], text=True, capture_output=True, check=False)
                self.assertEqual(res_f.returncode, 0, res_f.stderr)

    def test_man_pages_exist_and_groff_clean(self):
        groff = shutil.which("groff")
        for cmd in COMMANDS:
            man_f = ROOT / "docs" / "man" / f"{cmd}.1"
            self.assertTrue(man_f.is_file(), f"Missing man page: {man_f}")
            if groff:
                res = subprocess.run(
                    [groff, "-man", "-Tutf8", "-ww", "-z", str(man_f)],
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(res.stderr.strip(), "", f"groff warnings in {man_f}: {res.stderr}")

    def test_aur_packaging_conventions_and_syntax(self):
        shellcheck = shutil.which("shellcheck")
        makepkg = shutil.which("makepkg")
        aur_root = ROOT / "packaging" / "aur"
        self.assertTrue((aur_root / "README.md").is_file())

        for pkg in ("steam-auto-profiler", "steam-auto-profiler-git"):
            pkg_dir = aur_root / pkg
            pkgbuild = pkg_dir / "PKGBUILD"
            install_file = pkg_dir / "steam-auto-profiler.install"
            srcinfo = pkg_dir / ".SRCINFO"
            for path in (pkgbuild, install_file, srcinfo):
                self.assertTrue(path.is_file(), f"Missing AUR file: {path}")

            pb_text = pkgbuild.read_text(encoding="utf-8")
            inst_text = install_file.read_text(encoding="utf-8")
            si_text = srcinfo.read_text(encoding="utf-8")

            self.assertIn("license=('MIT')", pb_text)
            for label, txt in ((pkgbuild, pb_text), (install_file, inst_text), (srcinfo, si_text)):
                self.assertNotIn("/usr/local/", txt, f"Forbidden /usr/local/ in {label}")
            for label, txt in ((pkgbuild, pb_text), (install_file, inst_text)):
                for lineno, line in enumerate(txt.splitlines(), 1):
                    self.assertLess(len(line), 100, f"Line {lineno} >= 100 chars in {label}")

            for script in (pkgbuild, install_file):
                res = subprocess.run(["bash", "-n", str(script)], text=True, capture_output=True, check=False)
                self.assertEqual(res.returncode, 0, res.stderr)
            if shellcheck:
                res_pb = subprocess.run(
                    [shellcheck, "-s", "bash", "-e", "SC2034,SC2154,SC2164", str(pkgbuild)],
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_pb.returncode, 0, res_pb.stdout + res_pb.stderr)
                res_in = subprocess.run(
                    [shellcheck, "-s", "bash", str(install_file)],
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_in.returncode, 0, res_in.stdout + res_in.stderr)
            if makepkg:
                res_si = subprocess.run(
                    [makepkg, "--printsrcinfo"],
                    cwd=pkg_dir, text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_si.returncode, 0, res_si.stderr)
                self.assertEqual(res_si.stdout, si_text, f".SRCINFO out of sync in {pkg_dir}")


if __name__ == "__main__":
    unittest.main()
