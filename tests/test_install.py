"""Isolated user-space installer tests for Steam Auto-Profiler v3.0 (Blood)."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MULTICALL_LINKS = (
    "steam-auto-run",
    "vr-run",
    "steam-auto-detect",
    "steam-auto-bench",
    "steam-auto-clean-shaders",
    "steam-auto-sync",
    "steam-auto-proton-update",
)
ALL_COMMANDS = (*MULTICALL_LINKS, "steam-auto-ui", "steam-net-boost")


class InstallTests(unittest.TestCase):
    def _env(self, tmp_path: Path) -> dict[str, str]:
        home = tmp_path / "home"
        home.mkdir(exist_ok=True)
        return {
            **os.environ,
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_DATA_HOME": str(home / ".local" / "share"),
            "XDG_STATE_HOME": str(home / ".local" / "state"),
            "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(tmp_path / "sys-bin"),
            "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
        }

    def test_help_is_available_in_isolated_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [str(ROOT / "install.sh"), "--help"],
                env=self._env(Path(tmp)),
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("--with-auto-sync", res.stdout)
        self.assertIn("--with-proton-updater", res.stdout)
        self.assertIn("--with-completions", res.stdout)
        self.assertIn("--with-man", res.stdout)

    def test_install_idempotent_optional_units_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._env(tmp_path)
            home = tmp_path / "home"
            flags = [
                "--with-auto-sync",
                "--with-proton-updater",
                "--with-completions",
                "--with-man",
            ]
            for _ in range(2):
                res = subprocess.run(
                    [str(ROOT / "install.sh"), *flags],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, res.stderr)

            bin_dir = home / ".local" / "bin"
            self.assertTrue((bin_dir / "sap").is_file())
            self.assertTrue(os.access(bin_dir / "sap", os.X_OK))
            for link in MULTICALL_LINKS:
                p = bin_dir / link
                self.assertTrue(p.is_symlink(), f"Expected symlink: {p}")
                self.assertEqual(os.readlink(p), "sap")
            for extra in ("steam-auto-ui", "steam-net-boost"):
                p = bin_dir / extra
                self.assertTrue(p.is_file() and os.access(p, os.X_OK))

            self.assertTrue((home / ".local" / "share" / "steam-auto-profiler" / "rules.json").is_file())
            desktop = home / ".local" / "share" / "applications" / "steam-auto-profiler.desktop"
            self.assertTrue(desktop.is_file())
            self.assertIn("steam-auto-ui --gui", desktop.read_text(encoding="utf-8"))
            dfv = shutil.which("desktop-file-validate")
            if dfv:
                res_dfv = subprocess.run([dfv, str(desktop)], text=True, capture_output=True, check=False)
                self.assertEqual(res_dfv.returncode, 0, res_dfv.stdout + res_dfv.stderr)

            units = home / ".config" / "systemd" / "user"
            for unit in (
                "sap-db-sync.service",
                "sap-db-sync.path",
                "sap-db-sync.timer",
                "steam-auto-profiler-sync.service",
                "steam-auto-profiler-sync.path",
                "steam-auto-proton-update.service",
                "steam-auto-proton-update.timer",
            ):
                self.assertTrue((units / unit).is_file(), f"Missing systemd unit: {unit}")

            for cmd in ALL_COMMANDS:
                self.assertTrue((home / ".local" / "share" / "bash-completion" / "completions" / cmd).is_file())
                self.assertTrue((home / ".local" / "share" / "zsh" / "site-functions" / f"_{cmd}").is_file())
                self.assertTrue((home / ".config" / "fish" / "completions" / f"{cmd}.fish").is_file())
                self.assertTrue((home / ".local" / "share" / "man" / "man1" / f"{cmd}.1").is_file())

            res_un = subprocess.run(
                [str(ROOT / "install.sh"), "--uninstall"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            self.assertFalse((bin_dir / "sap").exists())
            for cmd in ALL_COMMANDS:
                self.assertFalse((bin_dir / cmd).exists())
            self.assertFalse(desktop.exists())
            self.assertFalse((units / "sap-db-sync.path").exists())


if __name__ == "__main__":
    unittest.main()
