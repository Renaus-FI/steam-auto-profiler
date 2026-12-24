import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def test_help_is_available_in_isolated_home(self):
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                [str(ROOT / "install.sh"), "--help"],
                env={**os.environ, "HOME": home},
                text=True, capture_output=True,
            )
        self.assertEqual(result.returncode, 0)
        self.assertIn("--with-auto-sync", result.stdout)

    def test_install_and_uninstall_includes_vr_run_ui_and_desktop_entry(self):
        expected = (
            "steam-auto-run",
            "steam-auto-detect",
            "steam-auto-sync",
            "steam-net-boost",
            "vr-run",
            "steam-auto-ui",
            "steam-auto-clean-shaders",
            "steam-auto-proton-update",
            "steam-auto-bench",
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            home.mkdir()
            data_home = home / ".local" / "share"
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(data_home),
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(tmp_path / "sys-bin"),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(tmp_path / "udev.d"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(tmp_path / "pacman-hooks"),
            }
            res_install = subprocess.run(
                [str(ROOT / "install.sh")],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_install.returncode, 0, res_install.stderr)
            bin_dir = home / ".local" / "bin"
            for name in expected:
                target = bin_dir / name
                self.assertTrue(target.is_file(), f"Missing installed script: {name}")
                self.assertTrue(os.access(target, os.X_OK), f"Not executable: {name}")

            desktop = data_home / "applications" / "steam-auto-profiler.desktop"
            self.assertTrue(desktop.is_file(), "Missing desktop entry")
            desktop_text = desktop.read_text(encoding="utf-8")
            self.assertIn("steam-auto-ui --gui", desktop_text)
            self.assertIn("Categories=Game;\n", desktop_text)
            dfv = shutil.which("desktop-file-validate")
            if dfv:
                res_dfv = subprocess.run([dfv, str(desktop)], text=True, capture_output=True, check=False)
                self.assertEqual(res_dfv.returncode, 0, res_dfv.stdout + res_dfv.stderr)
                self.assertEqual((res_dfv.stdout + res_dfv.stderr).strip(), "")

            res_uninstall = subprocess.run(
                [str(ROOT / "install.sh"), "--uninstall"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_uninstall.returncode, 0, res_uninstall.stderr)
            for name in expected:
                self.assertFalse((bin_dir / name).exists(), f"Failed to uninstall: {name}")
            self.assertFalse(desktop.exists(), "Failed to uninstall desktop entry")

    def test_preset_install_replaces_legacy_symlink_without_following_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            preset_dir = home / ".config" / "vkBasalt" / "presets"
            preset_dir.mkdir(parents=True)
            applications_dir = home / ".local" / "share" / "applications"
            applications_dir.mkdir(parents=True)
            protected = tmp_path / "outside.conf"
            protected.write_text(
                "# Safe competitive preset: low-cost contrast sharpening only.\nold\n",
                encoding="utf-8",
            )
            desktop_protected = tmp_path / "outside.desktop"
            desktop_protected.write_text("preserve\n", encoding="utf-8")
            (preset_dir / "competitive.conf").symlink_to(protected)
            (applications_dir / "steam-auto-profiler.desktop").symlink_to(desktop_protected)
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "SAP_SKIP_GUI_VENV": "1",
            }

            result = subprocess.run(
                [str(ROOT / "install.sh")], env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            installed_preset = preset_dir / "competitive.conf"
            self.assertFalse(installed_preset.is_symlink())
            self.assertIn("depthCapture = off", installed_preset.read_text(encoding="utf-8"))
            desktop = applications_dir / "steam-auto-profiler.desktop"
            self.assertFalse(desktop.is_symlink())
            self.assertEqual(desktop.stat().st_mode & 0o777, 0o644)
            self.assertEqual(
                protected.read_text(encoding="utf-8"),
                "# Safe competitive preset: low-cost contrast sharpening only.\nold\n",
            )
            self.assertEqual(desktop_protected.read_text(encoding="utf-8"), "preserve\n")

    def test_with_steam_controller_installs_and_uninstalls_udev_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            home.mkdir()
            udev_dir = tmp_path / "udev-rules"
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(tmp_path / "sys-bin"),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(udev_dir),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(tmp_path / "pacman-hooks"),
            }
            res_help = subprocess.run([str(ROOT / "install.sh"), "--help"], env=env, text=True, capture_output=True)
            self.assertEqual(res_help.returncode, 0)
            self.assertIn("--with-steam-controller", res_help.stdout)

            res = subprocess.run(
                [str(ROOT / "install.sh"), "--with-steam-controller"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            rule_file = udev_dir / "61-steam-controller-2026.rules"
            self.assertTrue(rule_file.is_file(), "Missing 61-steam-controller-2026.rules")
            text = rule_file.read_text(encoding="utf-8")
            for expected_token in (
                'ACTION!="remove", SUBSYSTEM=="usb"',
                'ACTION!="remove", SUBSYSTEM=="hidraw"',
                'ACTION!="remove", SUBSYSTEM=="tty"',
                'idVendor}=="28de"',
                '1302|1303|1304|1305|1005|1007',
                'KERNEL=="hidraw*"',
                'SUBSYSTEM=="tty"',
                'KERNEL=="ttyACM*"',
                'TAG+="uaccess"',
                'GROUP="uucp"',
                'MODE="0660"',
                'ENV{ID_MM_DEVICE_IGNORE}="1"',
                'ATTR{power/control}="on"',
                'ATTR{power/autosuspend}="-1"',
            ):
                self.assertIn(expected_token, text)
            self.assertNotIn('ACTION=="add|change"', text)

            res_un = subprocess.run(
                [str(ROOT / "install.sh"), "--uninstall"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            self.assertFalse(rule_file.exists(), "Failed to uninstall 61-steam-controller-2026.rules")

    def test_with_mesa_hook_installs_and_uninstalls_pacman_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            home.mkdir()
            sys_bin = tmp_path / "sys-bin"
            hooks_dir = tmp_path / "pacman-hooks"
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(sys_bin),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(tmp_path / "udev.d"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(hooks_dir),
            }
            res_help = subprocess.run([str(ROOT / "install.sh"), "--help"], env=env, text=True, capture_output=True)
            self.assertEqual(res_help.returncode, 0)
            self.assertIn("--with-mesa-hook", res_help.stdout)

            res = subprocess.run(
                [str(ROOT / "install.sh"), "--with-mesa-hook"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            hook_file = hooks_dir / "95-steam-auto-profiler-mesa-shaders.hook"
            self.assertTrue(hook_file.is_file(), "Missing Mesa shader cleanup pacman hook")
            self.assertTrue((sys_bin / "steam-auto-clean-shaders").is_file())
            self.assertTrue(os.access(sys_bin / "steam-auto-clean-shaders", os.X_OK))
            text = hook_file.read_text(encoding="utf-8")
            for expected_token in (
                "Operation = Upgrade",
                "Target = mesa",
                "Target = mesa-git",
                "Target = lib32-mesa",
                "Target = lib32-mesa-git",
                "When = PostTransaction",
                "steam-auto-clean-shaders --hook",
            ):
                self.assertIn(expected_token, text)

            res_un = subprocess.run(
                [str(ROOT / "install.sh"), "--uninstall"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            self.assertFalse(hook_file.exists(), "Failed to uninstall Mesa pacman hook")
            self.assertFalse((sys_bin / "steam-auto-clean-shaders").exists())

    def test_compat_cachy_run_cleanup_and_rejects_removed_aurora_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            sys_bin = tmp_path / "sys-bin"
            home.mkdir()
            sys_bin.mkdir()
            orig_cachy = sys_bin / "cachy-run"
            orig_cachy.write_text("#!/bin/sh\necho orig-cachy\n", encoding="utf-8")
            orig_cachy.chmod(0o755)

            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(sys_bin),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(tmp_path / "udev.d"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(tmp_path / "pacman-hooks"),
            }
            res_removed = subprocess.run([str(ROOT / "install.sh"), "--with-aurora-wayland"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_removed.returncode, 2)

            res = subprocess.run([str(ROOT / "install.sh"), "--compat-cachy-run"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse((sys_bin / "cachy-run.bak").exists())
            self.assertIn("steam-auto-run", orig_cachy.read_text(encoding="utf-8"))

            (sys_bin / "cachy-run.bak").write_text("#!/bin/sh\n", encoding="utf-8")
            res_un = subprocess.run([str(ROOT / "install.sh"), "--uninstall"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            self.assertFalse((sys_bin / "cachy-run.bak").exists())
            self.assertFalse(orig_cachy.exists())

    def test_with_proton_updater_installs_and_uninstalls_systemd_user_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            home.mkdir()
            unit_dir = home / ".config" / "systemd" / "user"
            unit_dir.mkdir(parents=True)
            protected_service = tmp_path / "service-target"
            protected_service.write_text("preserve\n", encoding="utf-8")
            (unit_dir / "steam-auto-proton-update.service").symlink_to(protected_service)
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(tmp_path / "sys-bin"),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(tmp_path / "usr-share"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(tmp_path / "udev.d"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(tmp_path / "pacman-hooks"),
            }
            res = subprocess.run([str(ROOT / "install.sh"), "--with-proton-updater"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)
            unit_dir = home / ".config" / "systemd" / "user"
            svc = unit_dir / "steam-auto-proton-update.service"
            tmr = unit_dir / "steam-auto-proton-update.timer"
            self.assertTrue(svc.is_file(), "Missing steam-auto-proton-update.service")
            self.assertFalse(svc.is_symlink())
            self.assertEqual(protected_service.read_text(encoding="utf-8"), "preserve\n")
            self.assertTrue(tmr.is_file(), "Missing steam-auto-proton-update.timer")
            self.assertIn("steam-auto-proton-update", svc.read_text(encoding="utf-8"))
            self.assertIn("Persistent=true", tmr.read_text(encoding="utf-8"))

            res_un = subprocess.run([str(ROOT / "install.sh"), "--uninstall"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            self.assertFalse(svc.exists())
            self.assertFalse(tmr.exists())

    def test_with_completions_and_man_user_and_system_modes(self):
        cmds = (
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
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "home"
            home.mkdir()
            config_home = home / ".config"
            data_home = home / ".local" / "share"
            usr_share = tmp_path / "usr-share"
            env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(config_home),
                "XDG_DATA_HOME": str(data_home),
                "SAP_SKIP_GUI_VENV": "1",
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(tmp_path / "sys-bin"),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(tmp_path / "sys-share"),
                "STEAM_AUTO_PROFILER_SYSTEM_USR_SHARE_DIR": str(usr_share),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(tmp_path / "sudoers.d"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(tmp_path / "udev.d"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(tmp_path / "pacman-hooks"),
            }

            res_user = subprocess.run(
                [str(ROOT / "install.sh"), "--with-completions", "--with-man"],
                env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_user.returncode, 0, res_user.stderr)
            user_files = [
                p
                for cmd in cmds
                for p in (
                    data_home / "bash-completion" / "completions" / cmd,
                    data_home / "zsh" / "site-functions" / f"_{cmd}",
                    config_home / "fish" / "completions" / f"{cmd}.fish",
                    data_home / "man" / "man1" / f"{cmd}.1",
                )
            ]
            for path in user_files:
                self.assertTrue(path.is_file(), f"Missing user file: {path}")

            res_sys = subprocess.run(
                [str(ROOT / "install.sh"), "--with-completions", "--with-man", "--system"],
                env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_sys.returncode, 0, res_sys.stderr)
            sys_files = [
                p
                for cmd in cmds
                for p in (
                    usr_share / "bash-completion" / "completions" / cmd,
                    usr_share / "zsh" / "site-functions" / f"_{cmd}",
                    usr_share / "fish" / "vendor_completions.d" / f"{cmd}.fish",
                    usr_share / "man" / "man1" / f"{cmd}.1",
                )
            ]
            for path in sys_files:
                self.assertTrue(path.is_file(), f"Missing system file: {path}")

            res_un = subprocess.run(
                [str(ROOT / "install.sh"), "--uninstall"],
                env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_un.returncode, 0, res_un.stderr)
            for path in user_files + sys_files:
                self.assertFalse(path.exists(), f"Failed to uninstall: {path}")


if __name__ == "__main__":
    unittest.main()
