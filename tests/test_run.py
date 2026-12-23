import json
import os
import socket
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "bin" / "steam-auto-run"
DETECT = ROOT / "bin" / "steam-auto-detect"


class RunTests(unittest.TestCase):
    def test_doctor_report(self):
        result = subprocess.run(
            [str(RUN), "--doctor"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Steam Auto-Profiler: CachyOS System Doctor", result.stdout)
        self.assertIn("Kernel:", result.stdout)
        self.assertIn("vm.max_map_count=", result.stdout)
        self.assertIn("/usr/share/steam/compatibilitytools.d", RUN.read_text(encoding="utf-8"))

    def test_configure_without_command_exits_successfully(self):
        with tempfile.TemporaryDirectory() as temp:
            env = os.environ.copy()
            env.update({
                "HOME": temp,
                "XDG_CONFIG_HOME": f"{temp}/.config",
                "NO_GUI": "1",
            })
            result = subprocess.run(
                [str(RUN), "--configure", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "Configuration completed for AppID 361420 "
                f"({temp}/.config/steam-auto-profiler/profiles/361420.env).",
                result.stdout,
            )
            self.assertNotIn("Error: No command to launch", result.stderr)
            self.assertTrue(
                (Path(temp) / ".config/steam-auto-profiler/profiles/361420.env").is_file()
            )

    def test_dry_run_without_command_exits_successfully(self):
        with tempfile.TemporaryDirectory() as temp:
            env = os.environ.copy()
            env.update({
                "HOME": temp,
                "XDG_CONFIG_HOME": f"{temp}/.config",
                "NO_GUI": "1",
            })
            result = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Steam Auto-Profiler dry run", result.stdout)
            self.assertIn("AppID: 361420", result.stdout)
            self.assertIn("Class:", result.stdout)
            self.assertIn("PROTON_", result.stdout)
            self.assertNotIn("empty launch command", result.stderr)

    def test_legacy_rcas_profile_alias(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            profile_dir = home / ".config/steam-auto-profiler/profiles"
            profile_dir.mkdir(parents=True)
            (profile_dir / "361420.env").write_text(
                "USE_RCAS=1\n"
                "AUTO_PRESET='standard'\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "GAMEID": "361420",
                "FSR4": "0",
            })
            result = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("ENABLE_VKBASALT=1", result.stdout)

    def test_gameid_resolves_to_appid(self):
        env = os.environ.copy()
        env["GAMEID"] = "umu-2357570"
        result = subprocess.run(
            [str(DETECT), "--json"],
            env=env,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn('"app_id": "2357570"', result.stdout)

    def test_no_ntsync_and_no_decoration(self):
        env = os.environ.copy()
        env.update({
            "NO_GUI": "1",
            "NO_NTSYNC": "1",
            "NO_DECORATION": "1",
            "GAMEID": "361420",
        })
        result = subprocess.run(
            [str(RUN), "/usr/bin/env"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PROTON_NO_NTSYNC=1", result.stdout)
        self.assertIn("PROTON_NO_WM_DECORATION=1", result.stdout)
        self.assertIn("WINE_NO_WM_DECORATION=1", result.stdout)

    def test_fsr_hud_exports_cross_fork_watermark(self):
        env = os.environ.copy()
        env.update({
            "NO_GUI": "1",
            "GAMEID": "361420",
            "USE_FSR_HUD": "1",
        })
        result = subprocess.run(
            [str(RUN), "/usr/bin/env"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PROTON_FSR4_INDICATOR=1", result.stdout)
        self.assertIn("FSR_WATERMARK=1", result.stdout)

    def test_fsr_hud_and_mlfg_export_frame_generation_watermark(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = os.environ.copy()
            env.update({
                "HOME": str(root),
                "XDG_CONFIG_HOME": str(root / ".config"),
                "XDG_STATE_HOME": str(root / ".local" / "state"),
                "NO_GUI": "1",
                "GAMEID": "361420",
                "USE_FSR_HUD": "1",
                "USE_MLFG": "1",
            })
            result = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("FSR_WATERMARK=1", result.stdout)
            self.assertIn("FSR_FG_WATERMARK=1", result.stdout)

    def test_competitive_profile_keeps_wayland_shortcuts_and_decorations(self):
        env = os.environ.copy()
        env.update({
            "NO_GUI": "1",
            "GAMEID": "umu-2357570",
        })
        result = subprocess.run(
            [str(RUN), "/usr/bin/env"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=0", result.stdout)
        self.assertIn("PROTON_NO_WM_DECORATION=0", result.stdout)
        self.assertIn("WINE_NO_WM_DECORATION=0", result.stdout)

    def test_partial_profile_inherits_detector_defaults(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            profile_dir = home / ".config/steam-auto-profiler/profiles"
            profile_dir.mkdir(parents=True)
            (profile_dir / "361420.env").write_text(
                "USE_VULKAN=1\nPARTIAL_PROFILE=1\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "GAMEID": "361420",
            })
            result = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("USE_SHARPEN=1", result.stdout)
            self.assertIn("USE_NET_OPT=0", result.stdout)

    def test_load_profile_safe_reads_last_key_without_trailing_newline(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            profile_dir = home / ".config/steam-auto-profiler/profiles"
            profile_dir.mkdir(parents=True)
            (profile_dir / "361420.env").write_text(
                "USE_XWAYLAND=1\nUSE_MLFG=1",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "GAMEID": "361420",
            })
            result = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", result.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=1", result.stdout)
            self.assertIn("MLFG_UPGRADE=1", result.stdout)

    def test_fsr4_and_optiscaler_disable_vkbasalt(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            base_env = os.environ.copy()
            base_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "GAMEID": "361420",
                "SHARPEN": "1",
            })
            base_env.pop("FSR4", None)
            base_env.pop("OPTISCALER", None)

            # FSR4 enabled (default) must force ENABLE_VKBASALT=0
            res_fsr4 = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "FSR4": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_fsr4.returncode, 0, res_fsr4.stderr)
            self.assertIn("ENABLE_VKBASALT=0", res_fsr4.stdout)

            # OptiScaler enabled (even with FSR4=0) must force ENABLE_VKBASALT=0
            res_opti = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "FSR4": "0", "OPTISCALER": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_opti.returncode, 0, res_opti.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=1", res_opti.stdout)
            self.assertIn("ENABLE_VKBASALT=0", res_opti.stdout)

            # Both disabled allows vkBasalt sharpening
            res_sharpen = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "FSR4": "0", "OPTISCALER": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_sharpen.returncode, 0, res_sharpen.stderr)
            self.assertIn("ENABLE_VKBASALT=1", res_sharpen.stdout)

    def test_mlfg_mutual_exclusion_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "MLFG": "1",
                "VRR_CAP": "165",
                "DXVK_FRAME_RATE": "165",
                "VKD3D_FRAME_RATE": "165",
                "DXVK_FRAME_PACE": "low-latency-vrr",
                "ENABLE_LAYER_MESA_ANTI_LAG": "1",
            })
            result = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PROTON_MLFG_UPGRADE=1", result.stdout)
            self.assertIn("MLFG_UPGRADE=1", result.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", result.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=0", result.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", result.stdout)
            self.assertNotIn("DXVK_FRAME_RATE=", result.stdout)
            self.assertNotIn("VKD3D_FRAME_RATE=", result.stdout)
            self.assertNotIn("DXVK_FRAME_PACE=", result.stdout)

    def test_vrr_active_exports_dxvk_frame_pace(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            env = os.environ.copy()
            for key in ("MLFG", "USE_MLFG", "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "DXVK_FRAME_PACE"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "VRR_CAP": "144",
            })
            res_active = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_active.returncode, 0, res_active.stderr)
            self.assertIn("DXVK_FRAME_PACE=low-latency-vrr", res_active.stdout)
            self.assertIn("DXVK_FRAME_RATE=144", res_active.stdout)
            self.assertIn("VKD3D_FRAME_RATE=144", res_active.stdout)

            res_disabled = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "VRR_CAP": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_disabled.returncode, 0, res_disabled.stderr)
            self.assertNotIn("DXVK_FRAME_PACE=", res_disabled.stdout)
            self.assertNotIn("DXVK_FRAME_RATE=", res_disabled.stdout)
            self.assertNotIn("VKD3D_FRAME_RATE=", res_disabled.stdout)

    def test_vkd3d_config_and_safedx12_bypass(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            env = os.environ.copy()
            env.pop("VKD3D_CONFIG", None)
            env.pop("SAFEDX12", None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
            })
            res_default = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_default.returncode, 0, res_default.stderr)
            self.assertIn(
                "VKD3D_CONFIG=descriptor_heap,dxr12\n",
                res_default.stdout,
            )

            res_safe = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "SAFEDX12": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_safe.returncode, 0, res_safe.stderr)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_safe.stdout)
            self.assertNotRegex(res_safe.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            self.assertNotIn("vkd3dbindlesstb", res_safe.stdout)

    def test_wayland_shortcut_inhibit_default_and_profile_override(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            cfg_dir = home / ".config/steam-auto-profiler"
            profile_dir = cfg_dir / "profiles"
            envd_dir = home / ".config/environment.d"
            profile_dir.mkdir(parents=True)
            envd_dir.mkdir(parents=True)
            env = os.environ.copy()
            env.pop("WAYLANDDRV_SHORTCUT_INHIBIT", None)
            env.pop("GAMESCOPE_WAYLAND_DISPLAY", None)
            env.pop("XDG_CURRENT_DESKTOP", None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            # Base Wayland default is 0 for both standard and competitive-anticheat titles
            for appid in ("361420", "553850", "2357570"):
                res_default = subprocess.run(
                    [str(RUN), "--dry-run", appid],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_default.returncode, 0, res_default.stderr)
                self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", res_default.stdout)

            # Regression test for f3dd666: inherited environment.d WAYLANDDRV_SHORTCUT_INHIBIT=0
            # must keep WAYLANDDRV_SHORTCUT_INHIBIT=0 on competitive-anticheat Wayland titles (553850)
            shortcuts_conf = envd_dir / "99-shortcuts.conf"
            shortcuts_conf.write_text("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", encoding="utf-8")
            env_inherited_0 = {**env, "WAYLANDDRV_SHORTCUT_INHIBIT": "0"}
            res_envd_0 = subprocess.run(
                [str(RUN), "--dry-run", "553850"],
                env=env_inherited_0,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_envd_0.returncode, 0, res_envd_0.stderr)
            self.assertIn("Class: competitive-anticheat\n", res_envd_0.stdout)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", res_envd_0.stdout)
            self.assertNotIn("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", res_envd_0.stdout)

            # Per-game profile WAYLANDDRV_SHORTCUT_INHIBIT=1 overrides inherited environment.d=0 and config.env=0
            global_cfg = cfg_dir / "config.env"
            global_cfg.write_text("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", encoding="utf-8")
            (profile_dir / "553850.env").write_text("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", encoding="utf-8")
            res_prof_1 = subprocess.run(
                [str(RUN), "--dry-run", "553850"],
                env=env_inherited_0,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_prof_1.returncode, 0, res_prof_1.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", res_prof_1.stdout)

            # Explicit inline caller WAYLANDDRV_SHORTCUT_INHIBIT=0 overrides per-game profile=1
            res_inline_0 = subprocess.run(
                [str(RUN), "--dry-run", "553850", "WAYLANDDRV_SHORTCUT_INHIBIT=0"],
                env=env_inherited_0,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_inline_0.returncode, 0, res_inline_0.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", res_inline_0.stdout)

            # Explicit caller env WAYLANDDRV_SHORTCUT_INHIBIT=1 overrides per-game profile=0 and environment.d=0
            (profile_dir / "553850.env").write_text("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", encoding="utf-8")
            res_caller_1 = subprocess.run(
                [str(RUN), "--dry-run", "553850"],
                env={**env, "WAYLANDDRV_SHORTCUT_INHIBIT": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_caller_1.returncode, 0, res_caller_1.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", res_caller_1.stdout)

            # environment.d=1 opt-in applies when profile/config.env unset, and config.env/profile override it
            (profile_dir / "553850.env").unlink()
            global_cfg.unlink()
            shortcuts_conf.write_text("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", encoding="utf-8")
            res_envd_1 = subprocess.run(
                [str(RUN), "--dry-run", "553850"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_envd_1.returncode, 0, res_envd_1.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", res_envd_1.stdout)

            global_cfg.write_text("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", encoding="utf-8")
            res_global_0 = subprocess.run(
                [str(RUN), "--dry-run", "553850"],
                env={**env, "WAYLANDDRV_SHORTCUT_INHIBIT": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_global_0.returncode, 0, res_global_0.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=0\n", res_global_0.stdout)

            # Per-profile override enables 1 on competitive-anticheat (2357570) even when global config.env=0
            (profile_dir / "2357570.env").write_text(
                "WAYLANDDRV_SHORTCUT_INHIBIT=1\n",
                encoding="utf-8",
            )
            res_profile = subprocess.run(
                [str(RUN), "--dry-run", "2357570"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_profile.returncode, 0, res_profile.stderr)
            self.assertIn("WAYLANDDRV_SHORTCUT_INHIBIT=1\n", res_profile.stdout)

    def test_doctor_detects_root_cake_and_htb_cake(self):
        cases = (
            (
                "root_cake",
                "qdisc cake 8001: root refcnt 2 bandwidth 500Mbit diffserv4 triple-isolate\n",
                "[OK] sch_cake active on eth0",
            ),
            (
                "htb_leaf_cake",
                "qdisc htb 1: root refcnt 2 r2q 10 default 0x20\n"
                "qdisc fq_codel 10: parent 1:10 limit 10240p\n"
                "qdisc cake 20: parent 1:20 bandwidth 450Mbit diffserv4\n",
                "[OK] sch_cake active on eth0 (HTB hierarchy)",
            ),
            (
                "fq_codel_only",
                "qdisc fq_codel 0: root refcnt 2 limit 10240p\n",
                "[INFO] No active sch_cake qdisc detected on eth0",
            ),
        )
        for name, tc_output, expected in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temp:
                mock_bin = Path(temp) / "bin"
                mock_bin.mkdir()
                ip_mock = mock_bin / "ip"
                ip_mock.write_text(
                    "#!/bin/sh\necho 'default via 192.0.2.1 dev eth0 proto dhcp'\n",
                    encoding="utf-8",
                )
                ip_mock.chmod(0o755)
                tc_mock = mock_bin / "tc"
                tc_mock.write_text(
                    f"#!/bin/sh\ncat <<'EOF'\n{tc_output}EOF\n",
                    encoding="utf-8",
                )
                tc_mock.chmod(0o755)
                env = os.environ.copy()
                env["PATH"] = f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}"
                res = subprocess.run(
                    [str(RUN), "--doctor"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn(expected, res.stdout)

    def test_steamvr_and_vr_flag_bypass(self):
        env = os.environ.copy()
        env["SteamAppId"] = "250820"
        res_steamvr = subprocess.run(
            [str(RUN), "/bin/echo", "steamvr-direct"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(res_steamvr.returncode, 0, res_steamvr.stderr)
        self.assertEqual(res_steamvr.stdout.strip(), "steamvr-direct")

        env.pop("SteamAppId", None)
        res_flag = subprocess.run(
            [str(RUN), "/bin/echo", "-vr", "vr-direct"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(res_flag.returncode, 0, res_flag.stderr)
        self.assertEqual(res_flag.stdout.strip(), "-vr vr-direct")

    def test_fast_crash_silent_two_stage_self_healing_and_reset(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4-crash", "0x1002", "0x7550")
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            profile_dir = home / ".config" / "steam-auto-profiler" / "profiles"
            profile_dir.mkdir(parents=True, exist_ok=True)
            (profile_dir / "361420.env").write_text("USE_SDL=1\n", encoding="utf-8")

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            kd_log = home / "kdialog.calls"
            kdialog = mock_bin / "kdialog"
            kdialog.write_text(f'#!/bin/sh\necho "$*" >> "{kd_log}"\nexit 0\n', encoding="utf-8")
            kdialog.chmod(0o755)

            notify_log = home / "notify.calls"
            notify_mock = mock_bin / "notify-send"
            notify_mock.write_text(f'#!/bin/sh\necho "$*" >> "{notify_log}"\n', encoding="utf-8")
            notify_mock.chmod(0o755)

            env = os.environ.copy()
            for key in (
                "SAFEDX12", "XWAYLAND", "NO_GUI", "FORCE_GUI", "CONSERVATIVE",
                "BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE", "OPTISCALER",
                "RADV_EXPERIMENTAL", "AFMF", "USE_AFMF", "AFMF_ENABLE", "DISABLE_AFMF",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "361420",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # Crash 1: experimental flags active -> Stage 1 silently disables experimental flags (NO kdialog popup!)
            res_stage1 = subprocess.run(
                [str(RUN), "/bin/false"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(res_stage1.returncode, 0)
            self.assertFalse(kd_log.exists(), "Fast crash recovery must be non-blocking with zero kdialog popups")
            self.assertTrue(notify_log.is_file(), "Optional non-blocking notify-send should fire")
            self.assertIn("Stage 1", notify_log.read_text(encoding="utf-8"))

            saved1 = (profile_dir / "361420.env").read_text(encoding="utf-8")
            self.assertIn("USE_AFMF=0", saved1)
            self.assertIn("USE_OPTISCALER=0", saved1)
            self.assertIn("USE_BLEEDING_EDGE=0", saved1)
            self.assertIn("USE_REFLEX_LAYER=0", saved1)
            self.assertIn("USE_TRANSFER_QUEUE=0", saved1)
            self.assertIn("USE_VK_VIDEO_DECODE=0", saved1)
            self.assertIn("USE_SDL=1", saved1)
            self.assertNotIn("USE_SAFEDX12=1", saved1)
            self.assertNotIn("USE_XWAYLAND=1", saved1)
            state1 = (state_dir / "recovery-361420.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=1", state1)
            self.assertIn("RECOVERY_MODE=SAFE_LAYERS", state1)
            log1 = (state_dir / "last-361420.log").read_text(encoding="utf-8")
            self.assertIn("crash_hint=fast_crash_detected stage=1", log1)
            self.assertIn("crash_recovery=stage1_experimental_disabled", log1)

            # Verify Stage 1 dry-run uses stable baseline (experimental off, still native Wayland + DX12)
            res_dry1 = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry1.returncode, 0, res_dry1.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_dry1.stdout)
            self.assertIn("VKD3D_CONFIG=", res_dry1.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_dry1.stdout)
            self.assertNotIn("transfer_queue", res_dry1.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=video_decode", res_dry1.stdout)

            # Crash 2: still fast-crashes after Stage 1 -> Stage 2 escalates to USE_SAFEDX12=1 & USE_XWAYLAND=1
            res_stage2 = subprocess.run(
                [str(RUN), "/bin/false"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(res_stage2.returncode, 0)
            self.assertFalse(kd_log.exists(), "Stage 2 recovery must remain silent with zero kdialog popups")
            self.assertIn("Stage 2", notify_log.read_text(encoding="utf-8"))

            saved2 = (profile_dir / "361420.env").read_text(encoding="utf-8")
            self.assertIn("USE_SAFEDX12=1", saved2)
            self.assertIn("USE_XWAYLAND=1", saved2)
            self.assertIn("USE_OPTISCALER=0", saved2)
            self.assertIn("USE_BLEEDING_EDGE=0", saved2)
            self.assertIn("USE_SDL=1", saved2)
            self.assertIn("CONSERVATIVE=1", saved2)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", saved2)
            self.assertIn("PROTON_USE_WOW64=0", saved2)
            self.assertIn("PROTON_FSR4_UPGRADE=0", saved2)
            self.assertNotIn("RADV_PERFTEST=", saved2)
            state2 = (state_dir / "recovery-361420.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=2", state2)
            self.assertIn("RECOVERY_MODE=CONSERVATIVE_XWAYLAND", state2)
            log2 = (state_dir / "last-361420.log").read_text(encoding="utf-8")
            self.assertIn("crash_hint=fast_crash_detected stage=2", log2)
            self.assertIn("crash_recovery=stage2_safe_mode_saved", log2)

            # Verify Stage 2 dry-run applies XWayland + SafeDX12 + both SDL x11 variables + WOW64=0 + FSR4=0
            res_dry2 = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "SDL_VIDEO_DRIVER": "wayland"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry2.returncode, 0, res_dry2.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_dry2.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11", res_dry2.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11", res_dry2.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_dry2.stdout)
            self.assertNotRegex(res_dry2.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_dry2.stdout)
            self.assertIn("PROTON_USE_WOW64=0", res_dry2.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=0", res_dry2.stdout)

            # Healthy run (>= threshold) resets the recovery state marker cleanly
            res_healthy = subprocess.run(
                [str(RUN), "/bin/true"],
                env={**env, "SAP_CRASH_THRESHOLD_SEC": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_healthy.returncode, 0, res_healthy.stderr)
            self.assertFalse((state_dir / "recovery-361420.state").exists())

            # --reset removes both the .env profile and any recovery state marker
            (state_dir / "recovery-361420.state").write_text("RECOVERY_STAGE=2\n", encoding="utf-8")
            res_reset = subprocess.run(
                [str(RUN), "--reset", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_reset.returncode, 0, res_reset.stderr)
            self.assertFalse((profile_dir / "361420.env").exists())
            self.assertFalse((state_dir / "recovery-361420.state").exists())

    def test_profile_use_fsr4_zero_disables_fsr4(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            profile_dir = home / ".config" / "steam-auto-profiler" / "profiles"
            profile_dir.mkdir(parents=True)
            (profile_dir / "361420.env").write_text(
                "USE_FSR4=0\nUSE_SHARPEN=1\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.pop("FSR4", None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
            })
            res = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("PROTON_FSR4_UPGRADE=0", res.stdout)
            self.assertIn("ENABLE_VKBASALT=1", res.stdout)

    def test_ui_flag_delegates_to_steam_auto_ui(self):
        import json as _json

        with tempfile.TemporaryDirectory() as temp:
            env = os.environ.copy()
            env.pop("DISPLAY", None)
            env.pop("WAYLAND_DISPLAY", None)
            env.update({
                "HOME": temp,
                "XDG_CONFIG_HOME": f"{temp}/.config",
                "XDG_STATE_HOME": f"{temp}/.local/state",
            })
            res = subprocess.run(
                [str(RUN), "--ui", "--check"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = _json.loads(res.stdout)
            self.assertEqual(payload["status"], "ok")

    def test_auto_hdr_switch_dry_run_and_trap_restore(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            ks_log = home / "kscreen.log"
            hdr_state_file = home / "hdr.state"
            hdr_state_file.write_text("disabled\n", encoding="utf-8")

            kscreen = mock_bin / "kscreen-doctor"
            kscreen.write_text(
                "#!/bin/sh\n"
                f'if [ "$1" = "-o" ]; then\n'
                f'  state="$(cat "{hdr_state_file}")"\n'
                '  printf "Output: 1 DP-1 uuid-1\\n\\tenabled\\n\\tconnected\\n\\tpriority 1\\n\\tHDR: %s\\n" "$state"\n'
                "else\n"
                f'  echo "$*" >> "{ks_log}"\n'
                "fi\n",
                encoding="utf-8",
            )
            kscreen.chmod(0o755)

            env = os.environ.copy()
            for k in ("GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XWAYLAND", "DXVK_NO_HDR"):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "GAMEID": "361420",
                "AUTO_HDR_SWITCH": "1",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # Dry-run inspects primary output without toggling HDR
            res_dry = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("HDR auto-switch: DP-1 (state=disabled)", res_dry.stdout)
            self.assertFalse(ks_log.exists())

            # Real launch enables HDR before launch and disables via trap on exit
            res_run = subprocess.run(
                [str(RUN), "/bin/true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_run.returncode, 0, res_run.stderr)
            calls = ks_log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(calls, ["output.DP-1.hdr.enable", "output.DP-1.hdr.disable"])

            # When HDR is already enabled on desktop, do not toggle or disable on exit
            ks_log.unlink()
            hdr_state_file.write_text("enabled\n", encoding="utf-8")
            res_already = subprocess.run(
                [str(RUN), "/bin/true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_already.returncode, 0, res_already.stderr)
            self.assertFalse(ks_log.exists())

    def test_bench_mode_parses_mangohud_csv_metrics(self):
        import json as _json

        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            mh = mock_bin / "mangohud"
            mh.write_text("#!/bin/sh\nexec \"$@\"\n", encoding="utf-8")
            mh.chmod(0o755)

            mock_game = home / "mock-game.py"
            mock_game.write_text(
                "#!/usr/bin/env python3\n"
                "import os, re\n"
                "from pathlib import Path\n"
                "cfg = os.environ.get('MANGOHUD_CONFIG', '')\n"
                "assert 'no_display' in cfg and 'log_duration=30' in cfg and 'permit_upload=0' in cfg, cfg\n"
                "m = re.search(r'output_folder=([^,]+)', cfg)\n"
                "assert m, cfg\n"
                "out = Path(m.group(1)) / 'run.csv'\n"
                "rows = ['os,cpu,gpu', 'Linux,AMD,RDNA4', 'fps,frametime,cpu_load']\n"
                "rows.extend(['100.0,10.0,20'] * 98)\n"
                "rows.extend(['40.0,25.0,45'] * 2)\n"
                "out.write_text('\\n'.join(rows) + '\\n', encoding='utf-8')\n",
                encoding="utf-8",
            )
            mock_game.chmod(0o755)

            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "GAMEID": "361420",
                "BENCH": "1",
                "BENCH_DURATION": "30",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })
            res = subprocess.run(
                [str(RUN), str(mock_game)],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            bench_file = home / ".config" / "steam-auto-profiler" / "benchmarks" / "361420.json"
            self.assertTrue(bench_file.is_file(), "Benchmark JSON was not created")
            records = _json.loads(bench_file.read_text(encoding="utf-8"))
            self.assertEqual(len(records), 1)
            rec = records[0]
            self.assertEqual(rec["samples"], 100)
            self.assertAlmostEqual(rec["avg_fps"], 97.09, places=1)
            self.assertAlmostEqual(rec["low_1pct_fps"], 40.0, places=1)
            self.assertAlmostEqual(rec["p99_frametime_ms"], 25.0, places=1)

    @staticmethod
    def _make_mock_drm(base: Path, vendor: str, device: str, vram_bytes: int = 17179869184) -> Path:
        drm = base / "drm"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True, exist_ok=True)
        (dev / "vendor").write_text(f"{vendor}\n", encoding="utf-8")
        (dev / "device").write_text(f"{device}\n", encoding="utf-8")
        (dev / "mem_info_vram_total").write_text(f"{vram_bytes}\n", encoding="utf-8")
        (dev / "boot_vga").write_text("0\n", encoding="utf-8")
        v_short = vendor.lower().removeprefix("0x").upper()
        d_short = device.lower().removeprefix("0x").upper()
        (dev / "uevent").write_text(f"PCI_ID={v_short}:{d_short}\n", encoding="utf-8")
        return drm

    def test_transfer_queue_rdna4_and_default_sam(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            rdna2_drm = self._make_mock_drm(home / "rdna2", "0x1002", "0x73bf")
            base_env = os.environ.copy()
            for key in ("RADV_PERFTEST", "TRANSFER_QUEUE", "USE_TRANSFER_QUEUE", "CONSERVATIVE", "USE_CONSERVATIVE"):
                base_env.pop(key, None)
            base_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
            })

            # Mesa 27 / RDNA 4 defaults transfer_queue=0 for vkd3d_queue stability and omits dead RADV_PERFTEST=sam
            res_default = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=base_env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_default.returncode, 0, res_default.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_default.stdout)
            self.assertNotIn("transfer_queue", res_default.stdout)
            self.assertNotIn("radv_enable_transfer_queue", res_default.stdout)

            # Explicit env opt-in TRANSFER_QUEUE=1 exports driconf radv_enable_transfer_queue=true (not RADV_EXPERIMENTAL=transfer_queue on Mesa 27)
            res_optin = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "TRANSFER_QUEUE": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_optin.returncode, 0, res_optin.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_optin.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=transfer_queue", res_optin.stdout)
            self.assertIn("radv_enable_transfer_queue=true\n", res_optin.stdout)

            # Explicit env opt-out TRANSFER_QUEUE=0 strips transfer_queue & unsets radv_enable_transfer_queue
            res_optout = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "TRANSFER_QUEUE": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_optout.returncode, 0, res_optout.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_optout.stdout)
            self.assertNotIn("transfer_queue", res_optout.stdout)

            # Profile USE_TRANSFER_QUEUE=0 overrides smart default on RDNA 4
            profile_dir = home / ".config/steam-auto-profiler/profiles"
            profile_dir.mkdir(parents=True, exist_ok=True)
            (profile_dir / "361420.env").write_text("USE_TRANSFER_QUEUE=0\n", encoding="utf-8")
            res_prof = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=base_env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_prof.returncode, 0, res_prof.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_prof.stdout)
            self.assertNotIn("transfer_queue", res_prof.stdout)

            # Older non-RDNA3/4 AMD GPU does not append transfer_queue or RDNA 4 lowlatencydec
            res_old = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "SAP_DRM_DIR": str(rdna2_drm), "TRANSFER_QUEUE": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_old.returncode, 0, res_old.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_old.stdout)
            self.assertNotIn("transfer_queue", res_old.stdout)

    def test_native_antilag_disables_legacy_layer_and_respects_mlfg(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            env = os.environ.copy()
            for key in ("MLFG", "USE_MLFG", "REFLEX_LAYER", "USE_REFLEX_LAYER", "NATIVE_ANTILAG", "USE_NATIVE_ANTILAG"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "ENABLE_LAYER_MESA_ANTI_LAG": "1",
            })

            res_native = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "NATIVE_ANTILAG": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_native.returncode, 0, res_native.stderr)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_native.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=1", res_native.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=1", res_native.stdout)

            # MLFG still disables low-latency pacing when USE_NATIVE_ANTILAG=1
            res_mlfg = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "USE_NATIVE_ANTILAG": "1", "USE_MLFG": "1", "VRR_CAP": "240"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_mlfg.returncode, 0, res_mlfg.stderr)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_mlfg.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=0", res_mlfg.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", res_mlfg.stdout)
            self.assertNotIn("DXVK_FRAME_RATE=", res_mlfg.stdout)

    def test_reflex_layer_exports_and_mutual_exclusion_guards(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            env = os.environ.copy()
            for key in (
                "MLFG", "USE_MLFG", "REFLEX_LAYER", "USE_REFLEX_LAYER",
                "LOW_LATENCY_LAYER", "LOW_LATENCY_LAYER_REFLEX",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "ENABLE_LAYER_MESA_ANTI_LAG": "1",
            })

            # Standard title with USE_REFLEX_LAYER=1 enables LOW_LATENCY_LAYER + REFLEX and disables Mesa Anti-Lag layer
            res_std = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "USE_REFLEX_LAYER": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_std.returncode, 0, res_std.stderr)
            self.assertIn("LOW_LATENCY_LAYER=1", res_std.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=1", res_std.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_std.stdout)
            self.assertIn("lowlatencylayer", res_std.stdout)

            # MLFG=1 disables Reflex layer and omits lowlatencylayer token
            res_mlfg = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "USE_REFLEX_LAYER": "1", "MLFG": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_mlfg.returncode, 0, res_mlfg.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0", res_mlfg.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=0", res_mlfg.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_mlfg.stdout)
            self.assertNotIn("lowlatencylayer", res_mlfg.stdout)

            # competitive-anticheat (2357570) hard-blocks LOW_LATENCY_LAYER and LOW_LATENCY_LAYER_REFLEX
            res_ac = subprocess.run(
                [str(RUN), "--dry-run", "2357570"],
                env={
                    **env,
                    "REFLEX_LAYER": "1",
                    "USE_REFLEX_LAYER": "1",
                    "LOW_LATENCY_LAYER": "1",
                    "LOW_LATENCY_LAYER_REFLEX": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_ac.returncode, 0, res_ac.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0", res_ac.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=0", res_ac.stdout)
            self.assertNotIn("lowlatencylayer", res_ac.stdout)

    def test_vk_video_decode_experimental_and_retired_proton_flag_purge(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            env = os.environ.copy()
            for key in ("RADV_PERFTEST", "RADV_EXPERIMENTAL", "VK_VIDEO_DECODE", "USE_VK_VIDEO_DECODE"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_DISCORD_IPC": "1",
                "PROTON_ENABLE_HDR": "1",
                "PROTON_VKREFLEX": "1",
                "PROTON_MEDIA_USE_GST": "1",
                "PROTON_FSR3_UPGRADE": "1",
                "PROTON_VKD3D_HEAP": "1",
                "WINEPULSE_FAST_POLLING": "1",
            })

            res_vid = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_vid.returncode, 0, res_vid.stderr)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_vid.stdout)
            self.assertNotIn("transfer_queue", res_vid.stdout)
            self.assertNotIn("bfloat16", res_vid.stdout)
            self.assertNotIn("msrtss", res_vid.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_vid.stdout)
            self.assertIn("PROTON_DISCORD_BRIDGE=1\n", res_vid.stdout)
            self.assertIn("VKD3D_LOW_LATENCY_OFFSET=150\n", res_vid.stdout)
            for retired in (
                "PROTON_ENABLE_HDR=",
                "PROTON_VKREFLEX=",
                "PROTON_MEDIA_USE_GST=",
                "PROTON_MEDIA_FORCE_GST=",
                "PROTON_FSR3_UPGRADE=",
                "PROTON_VKD3D_HEAP=",
                "WINEPULSE_FAST_POLLING=",
            ):
                self.assertNotIn(retired, res_vid.stdout)

            # Legacy RADV_PERFTEST=sam,cswave32,video_decode,transfer_queue strips cswave32 and migrates video_decode to RADV_EXPERIMENTAL
            res_mig = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "RADV_PERFTEST": "sam,cswave32,video_decode,transfer_queue"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_mig.returncode, 0, res_mig.stderr)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_mig.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_mig.stdout)
            self.assertNotIn("cswave32", res_mig.stdout)
            self.assertNotIn("transfer_queue", res_mig.stdout)

            # Explicit VK_VIDEO_DECODE=0 disables video_decode in RADV_EXPERIMENTAL
            res_off = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "VK_VIDEO_DECODE": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_off.returncode, 0, res_off.stderr)
            self.assertNotIn("video_decode", res_off.stdout)

    def test_bleeding_edge_mode_exports_and_guards(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = os.environ.copy()
            for key in (
                "RADV_PERFTEST", "RADV_EXPERIMENTAL", "VKD3D_CONFIG",
                "VKD3D_FEATURE_LEVEL", "VKD3D_SHADER_MODEL", "PROTON_USE_WOW64",
                "PROTON_MEDIA_FORCE_GST", "WAYLANDDRV_RAWINPUT", "BLEEDING_EDGE",
                "USE_BLEEDING_EDGE", "MLFG", "USE_MLFG", "XWAYLAND", "SAFEDX12",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            # Non-anticheat RDNA 4 title keeps safe RADV_EXPERIMENTAL=video_decode (no transfer_queue/hic/bfloat16/msrtss) & disables vkBasalt
            res = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "SHARPEN": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("RADV_PERFTEST=", res.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res.stdout)
            self.assertNotIn("transfer_queue", res.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res.stdout)
            self.assertIn("VKD3D_CONFIG=descriptor_heap,dxr12\n", res.stdout)
            self.assertNotIn("force_bindless_texel_buffer", res.stdout)
            self.assertIn("VKD3D_FEATURE_LEVEL=12_2", res.stdout)
            self.assertIn("VKD3D_SHADER_MODEL=6_8", res.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1", res.stdout)
            self.assertIn("PROTON_NATIVE_AGS=1", res.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res.stdout)
            self.assertNotIn("PROTON_ENABLE_MEDIACONV=", res.stdout)
            self.assertNotIn("PROTON_MEDIA_FORCE_GST=", res.stdout)
            self.assertIn("WAYLANDDRV_RAWINPUT=1", res.stdout)
            self.assertIn("ENABLE_VKBASALT=0", res.stdout)
            self.assertIn("wow64", res.stdout)
            self.assertNotIn("mediaconv", res.stdout)

            # RDNA 3 defaults to PROTON_FSR4_RDNA3_UPGRADE=1 + radv_enable_transfer_queue=true + bleeding-edge
            rdna3_drm = self._make_mock_drm(home / "rdna3", "0x1002", "0x744c")
            res_rdna3 = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "SAP_DRM_DIR": str(rdna3_drm)},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_rdna3.returncode, 0, res_rdna3.stderr)
            self.assertIn("PROTON_FSR4_RDNA3_UPGRADE=1", res_rdna3.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_rdna3.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_rdna3.stdout)
            self.assertIn("radv_enable_transfer_queue=true\n", res_rdna3.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res_rdna3.stdout)

            # With XWAYLAND=1, WAYLANDDRV_RAWINPUT is explicitly unset/omitted even if pre-set
            res_xway = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "USE_BLEEDING_EDGE": "1", "XWAYLAND": "1", "WAYLANDDRV_RAWINPUT": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_xway.returncode, 0, res_xway.stderr)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_xway.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res_xway.stdout)

            # Under Gamescope, WAYLANDDRV_RAWINPUT is also explicitly unset/omitted even if pre-set
            res_gs = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={
                    **env,
                    "USE_BLEEDING_EDGE": "1",
                    "GAMESCOPE_WAYLAND_DISPLAY": "gamescope-0",
                    "WAYLANDDRV_RAWINPUT": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_gs.returncode, 0, res_gs.stderr)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_gs.stdout)

            # Pre-set RADV_PERFTEST and RADV_EXPERIMENTAL tokens are cleanly deduplicated; risky compute tokens require RADV_EXP_COMPUTE=1
            res_dedupe = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={
                    **env,
                    "USE_BLEEDING_EDGE": "1",
                    "TRANSFER_QUEUE": "1",
                    "RADV_EXP_COMPUTE": "1",
                    "SAP_DISCORD_IPC": "1",
                    "RADV_PERFTEST": "sam,transfer_queue,sam,gpl,transfer_queue",
                    "RADV_EXPERIMENTAL": "video_decode,video_decode",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dedupe.returncode, 0, res_dedupe.stderr)
            self.assertIn("RADV_PERFTEST=gpl\n", res_dedupe.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode,hic,bfloat16,msrtss\n", res_dedupe.stdout)
            self.assertIn("radv_enable_transfer_queue=true\n", res_dedupe.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=wayland\n", res_dedupe.stdout)
            self.assertIn("PROTON_DISCORD_BRIDGE=1\n", res_dedupe.stdout)

            # With MLFG=1 also active, FPS caps and Anti-Lag remain disabled
            res_mlfg = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "USE_BLEEDING_EDGE": "1", "USE_MLFG": "1", "VRR_CAP": "240"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_mlfg.returncode, 0, res_mlfg.stderr)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_mlfg.stdout)
            self.assertNotIn("DXVK_FRAME_RATE=", res_mlfg.stdout)
            self.assertNotIn("VKD3D_FRAME_RATE=", res_mlfg.stdout)

            # competitive-anticheat (2357570) keeps driver-level RDNA 4 defaults safe while hard-blocking bleeding-edge hooks
            res_ac = subprocess.run(
                [str(RUN), "--dry-run", "2357570"],
                env={**env, "USE_BLEEDING_EDGE": "1", "BLEEDING_EDGE": "1", "MLFG": "1", "OPTISCALER": "1", "REFLEX_LAYER": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_ac.returncode, 0, res_ac.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_ac.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_ac.stdout)
            self.assertNotIn("transfer_queue", res_ac.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_ac.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res_ac.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", res_ac.stdout)
            self.assertIn("PROTON_USE_OPTISCALER=0", res_ac.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_ac.stdout)
            self.assertNotIn("PROTON_MEDIA_FORCE_GST=", res_ac.stdout)
            self.assertNotIn("PROTON_ENABLE_MEDIACONV=", res_ac.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_ac.stdout)
            self.assertNotIn("VKD3D_SHADER_MODEL=", res_ac.stdout)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_ac.stdout)
            self.assertNotIn("lowlatencylayer", res_ac.stdout)
            self.assertNotIn("wow64", res_ac.stdout)

    def test_smart_reflex_auto_activation_opt_outs_conservative_and_inheritance(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steamapps = home / ".local/share/Steam/steamapps"
            common = steamapps / "common"

            def add_game(appid: str, name: str, files: tuple[str, ...]) -> None:
                gdir = common / name.replace(" ", "_")
                gdir.mkdir(parents=True, exist_ok=True)
                for rel in files:
                    p = gdir / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.touch()
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"installdir"\t\t"{gdir.name}"\n\t"name"\t\t"{name}"\n}}\n',
                    encoding="utf-8",
                )

            add_game("4101", "Reflex AAA", ("game.exe", "sl.reflex.dll", "nvngx_dlss.dll"))
            add_game("4102", "AC Reflex", ("game.exe", "sl.reflex.dll", "EasyAntiCheat/EasyAntiCheat.exe"))
            add_game("4103", "Native Linux Game", ("game.x86_64",))

            env = os.environ.copy()
            for key in (
                "RADV_PERFTEST", "RADV_EXPERIMENTAL", "BLEEDING_EDGE", "USE_BLEEDING_EDGE",
                "TRANSFER_QUEUE", "USE_TRANSFER_QUEUE", "NATIVE_ANTILAG", "USE_NATIVE_ANTILAG",
                "REFLEX_LAYER", "USE_REFLEX_LAYER", "VK_VIDEO_DECODE", "USE_VK_VIDEO_DECODE",
                "CONSERVATIVE", "USE_CONSERVATIVE", "MLFG", "USE_MLFG", "ENABLE_LAYER_MESA_ANTI_LAG",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "WAYLAND_DISPLAY": "wayland-0",
            })

            # 1) RDNA 4 keeps Reflex -> Anti-Lag 2 layer OFF by default (low_latency_layer#39); explicit REFLEX_LAYER=1 opts in
            res_rx_default = subprocess.run([str(RUN), "--dry-run", "4101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_rx_default.returncode, 0, res_rx_default.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0", res_rx_default.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=0", res_rx_default.stdout)
            self.assertNotIn("lowlatencylayer", res_rx_default.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res_rx_default.stdout)

            res_rx = subprocess.run([str(RUN), "--dry-run", "4101"], env={**env, "REFLEX_LAYER": "1"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_rx.returncode, 0, res_rx.stderr)
            self.assertIn("LOW_LATENCY_LAYER=1", res_rx.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=1", res_rx.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_rx.stdout)
            self.assertIn("lowlatencylayer", res_rx.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res_rx.stdout)

            # 2) MLFG=1 disables auto-activated Reflex layer
            res_mlfg = subprocess.run([str(RUN), "--dry-run", "4101"], env={**env, "MLFG": "1"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_mlfg.returncode, 0, res_mlfg.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0", res_mlfg.stdout)
            self.assertNotIn("lowlatencylayer", res_mlfg.stdout)

            # 3) Anti-cheat title with sl.reflex.dll hard-blocks Reflex layer and Bleeding-Edge
            res_ac = subprocess.run([str(RUN), "--dry-run", "4102"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_ac.returncode, 0, res_ac.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0", res_ac.stdout)
            self.assertNotIn("lowlatencylayer", res_ac.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_ac.stdout)

            # 4) Explicit env =0 opt-outs override smart =1 defaults independently
            res_opt0 = subprocess.run(
                [str(RUN), "--dry-run", "4101"],
                env={
                    **env,
                    "BLEEDING_EDGE": "0",
                    "TRANSFER_QUEUE": "0",
                    "NATIVE_ANTILAG": "0",
                    "REFLEX_LAYER": "0",
                    "VK_VIDEO_DECODE": "0",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_opt0.returncode, 0, res_opt0.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_opt0.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=1", res_opt0.stdout)
            self.assertNotIn("LOW_LATENCY_LAYER=1", res_opt0.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=video_decode", res_opt0.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_opt0.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_opt0.stdout)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_opt0.stdout)

            # 5) CONSERVATIVE=1 disables all 5 experimental defaults at once
            res_cons = subprocess.run(
                [str(RUN), "--dry-run", "4101"],
                env={**env, "CONSERVATIVE": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_cons.returncode, 0, res_cons.stderr)
            self.assertIn("Conservative: enabled", res_cons.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_cons.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=1", res_cons.stdout)
            self.assertNotIn("LOW_LATENCY_LAYER=1", res_cons.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=video_decode", res_cons.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_cons.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_cons.stdout)

            # 6) Legacy .env missing v2.2 keys inherits smart defaults; explicit .env =0 overrides them
            profiles = home / ".config/steam-auto-profiler/profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            (profiles / "4101.env").write_text("USE_SDL=1\n", encoding="utf-8")
            res_inherit = subprocess.run([str(RUN), "--dry-run", "4101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_inherit.returncode, 0, res_inherit.stderr)
            self.assertIn("PROTON_USE_SDL=1", res_inherit.stdout)
            self.assertIn("PROTON_USE_WOW64=1", res_inherit.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_inherit.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_inherit.stdout)
            self.assertNotIn("transfer_queue", res_inherit.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res_inherit.stdout)

            (profiles / "4101.env").write_text(
                "USE_BLEEDING_EDGE=0\nUSE_TRANSFER_QUEUE=0\nUSE_NATIVE_ANTILAG=0\nUSE_REFLEX_LAYER=0\nUSE_VK_VIDEO_DECODE=0\n",
                encoding="utf-8",
            )
            res_env0 = subprocess.run([str(RUN), "--dry-run", "4101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_env0.returncode, 0, res_env0.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_env0.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=1", res_env0.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_env0.stdout)
            self.assertNotIn("LOW_LATENCY_LAYER=1", res_env0.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=video_decode", res_env0.stdout)

            # 7) Native Linux game hard-blocks bleeding-edge even if BLEEDING_EDGE=1
            res_nat = subprocess.run(
                [str(RUN), "--dry-run", "4103"],
                env={**env, "BLEEDING_EDGE": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_nat.returncode, 0, res_nat.stderr)
            self.assertNotIn("Bleeding-edge: enabled", res_nat.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_nat.stdout)

    def test_hunt_showdown_594650_safe_overrides_and_doctor_compat_warning(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = os.environ.copy()
            for key in ("VKD3D_CONFIG", "PROTON_NATIVE_AGS", "LOW_LATENCY_LAYER", "GAMESCOPE_WAYLAND_DISPLAY"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "BLEEDING_EDGE": "1",
                "MLFG": "1",
                "REFLEX_LAYER": "1",
                "PROTON_NATIVE_AGS": "1",
                "VKD3D_CONFIG": "descriptor_heap,dxr12",
            })

            res = subprocess.run(
                [str(RUN), "--dry-run", "594650"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Class: competitive-anticheat", res.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11", res.stdout)
            self.assertIn("PROTON_NATIVE_AGS=0", res.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", res.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res.stdout)
            self.assertNotRegex(res.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res.stdout)
            self.assertNotIn("vkd3dbindlesstb", res.stdout)
            self.assertNotIn("nativeags", res.stdout)

            # Verify --doctor CompatToolMapping checks in config/config.vdf
            cfg_vdf = home / ".local" / "share" / "Steam" / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True)

            # 1) Unset 594650 -> [WARN]
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"0"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton-cachyos-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            doc_unset = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_unset.returncode, 0, doc_unset.stderr)
            self.assertIn("[WARN] Hunt: Showdown 1896 (AppID 594650)", doc_unset.stdout)
            self.assertIn("Proton 11.0-2", doc_unset.stdout)
            self.assertIn("Proton Hotfix", doc_unset.stdout)

            # 2) Mapped to proton-cachyos-slr -> [WARN]
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"594650"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton-cachyos-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            doc_cachy = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_cachy.returncode, 0, doc_cachy.stderr)
            self.assertIn("[WARN] Hunt: Showdown 1896 (AppID 594650)", doc_cachy.stdout)
            self.assertIn("proton-cachyos-slr", doc_cachy.stdout)

            # 3) Mapped to Valve Proton 11 -> [OK]
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"594650"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton_11"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            doc_ok = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_ok.returncode, 0, doc_ok.stderr)
            self.assertIn("[OK] Hunt: Showdown 1896 (AppID 594650) CompatToolMapping: proton_11", doc_ok.stdout)

    def test_steam_controller_2026_usb_auto_detection_and_doctor(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            base_env = os.environ.copy()
            for key in (
                "XWAYLAND", "SDL", "USE_SDL", "PROTON_USE_SDL", "PROTON_PREFER_SDL",
                "PROTON_NO_STEAMINPUT", "USE_STEAM_CONTROLLER", "STEAM_CONTROLLER",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XDG_SESSION_TYPE",
                "WAYLAND_DISPLAY", "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG",
                "KEEP_OVERLAY", "USE_KEEP_OVERLAY",
            ):
                base_env.pop(key, None)
            base_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
            })

            # On Wayland, auto mode selects wayland-hdr for all 4 Valve 2026 USB PIDs
            for pid in ("1304", "1302", "1005", "1007"):
                with self.subTest(usb_pid=pid):
                    usb_dir = home / f"usb-{pid}"
                    dev_dir = usb_dir / "3-2"
                    (dev_dir / "power").mkdir(parents=True)
                    (dev_dir / "idVendor").write_text("28de\n", encoding="utf-8")
                    (dev_dir / "idProduct").write_text(f"{pid}\n", encoding="utf-8")
                    (dev_dir / "power" / "control").write_text("auto\n", encoding="utf-8")

                    res_auto = subprocess.run(
                        [str(RUN), "--dry-run", "361420"],
                        env={
                            **base_env,
                            "WAYLAND_DISPLAY": "wayland-0",
                            "SAP_USB_DIR": str(usb_dir),
                            "PROTON_ADD_CONFIG": "sdlinput",
                        },
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(res_auto.returncode, 0, res_auto.stderr)
                    self.assertIn("Steam Controller 2026: wayland-hdr", res_auto.stdout)
                    self.assertIn("steam://forceinputappid/361420", res_auto.stdout)
                    self.assertIn("steam://forceinputappid/413080 + steam://forceinputappid/0", res_auto.stdout)
                    self.assertIn("PROTON_ENABLE_WAYLAND=1", res_auto.stdout)
                    self.assertIn("DXVK_HDR=1", res_auto.stdout)
                    self.assertIn("PROTON_USE_SDL=0", res_auto.stdout)
                    self.assertIn("PROTON_PREFER_SDL=0", res_auto.stdout)
                    self.assertIn("PROTON_NO_STEAMINPUT=0", res_auto.stdout)
                    self.assertNotIn("sdlinput", res_auto.stdout)

            # On non-Wayland (X11), auto mode falls back to xwayland
            usb_1304 = home / "usb-1304"
            res_x11_auto = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**base_env, "DISPLAY": ":0", "SAP_USB_DIR": str(usb_1304)},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_x11_auto.returncode, 0, res_x11_auto.stderr)
            self.assertIn("Steam Controller 2026: xwayland", res_x11_auto.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_x11_auto.stdout)
            self.assertIn("PROTON_USE_SDL=0", res_x11_auto.stdout)
            self.assertIn("PROTON_NO_STEAMINPUT=0", res_x11_auto.stdout)
            self.assertNotIn("sdlinput", res_x11_auto.stdout)

            # Explicit xwayland mode forces XWayland + LD_PRELOAD preservation + Steam Input
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            res_xway = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env={
                    **base_env,
                    "WAYLAND_DISPLAY": "wayland-0",
                    "SAP_USB_DIR": str(empty_usb),
                    "GAMEID": "361420",
                    "USE_STEAM_CONTROLLER": "xwayland",
                    "LD_PRELOAD": "/tmp/mock_overlay.so",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_xway.returncode, 0, res_xway.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_xway.stdout)
            self.assertIn("PROTON_USE_SDL=0", res_xway.stdout)
            self.assertIn("PROTON_NO_STEAMINPUT=0", res_xway.stdout)
            self.assertIn("LD_PRELOAD=/tmp/mock_overlay.so", res_xway.stdout)
            self.assertNotIn("sdlinput", res_xway.stdout)

            # wayland-hdr does NOT force LD_PRELOAD unless KEEP_OVERLAY=1
            res_whdr_ld = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env={
                    **base_env,
                    "WAYLAND_DISPLAY": "wayland-0",
                    "SAP_USB_DIR": str(empty_usb),
                    "GAMEID": "361420",
                    "USE_STEAM_CONTROLLER": "wayland-hdr",
                    "LD_PRELOAD": "/tmp/mock_overlay.so",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_whdr_ld.returncode, 0, res_whdr_ld.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_whdr_ld.stdout)
            self.assertIn("DXVK_HDR=1", res_whdr_ld.stdout)
            self.assertIn("LD_PRELOAD=\n", res_whdr_ld.stdout)

            # USE_STEAM_CONTROLLER=off (and 0) disables all Steam Controller overrides
            for off_val in ("off", "0"):
                res_off = subprocess.run(
                    [str(RUN), "--dry-run", "361420"],
                    env={
                        **base_env,
                        "WAYLAND_DISPLAY": "wayland-0",
                        "SAP_USB_DIR": str(usb_1304),
                        "USE_STEAM_CONTROLLER": off_val,
                    },
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_off.returncode, 0, res_off.stderr)
                self.assertIn("PROTON_ENABLE_WAYLAND=1", res_off.stdout)
                self.assertNotIn("Steam Controller 2026:", res_off.stdout)
                self.assertNotIn("PROTON_USE_SDL=0", res_off.stdout)

            # Legacy USE_STEAM_CONTROLLER=1 maps to wayland-hdr on Wayland and xwayland on X11
            res_leg_wl = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={
                    **base_env,
                    "WAYLAND_DISPLAY": "wayland-0",
                    "SAP_USB_DIR": str(empty_usb),
                    "USE_STEAM_CONTROLLER": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_leg_wl.returncode, 0, res_leg_wl.stderr)
            self.assertIn("Steam Controller 2026: wayland-hdr", res_leg_wl.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_leg_wl.stdout)

            res_leg_x11 = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={
                    **base_env,
                    "DISPLAY": ":0",
                    "SAP_USB_DIR": str(empty_usb),
                    "USE_STEAM_CONTROLLER": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_leg_x11.returncode, 0, res_leg_x11.stderr)
            self.assertIn("Steam Controller 2026: xwayland", res_leg_x11.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_leg_x11.stdout)

            # AppID 594650 (Hunt: Showdown 1896) keeps CryEngine/EAC precedence over wayland-hdr
            res_hunt = subprocess.run(
                [str(RUN), "--dry-run", "594650"],
                env={
                    **base_env,
                    "WAYLAND_DISPLAY": "wayland-0",
                    "SAP_USB_DIR": str(usb_1304),
                    "USE_STEAM_CONTROLLER": "wayland-hdr",
                    "BLEEDING_EDGE": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_hunt.returncode, 0, res_hunt.stderr)
            self.assertIn("Class: competitive-anticheat", res_hunt.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_hunt.stdout)
            self.assertIn("PROTON_NATIVE_AGS=0", res_hunt.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res_hunt.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", res_hunt.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_hunt.stdout)
            self.assertNotRegex(res_hunt.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            self.assertNotIn("PROTON_USE_WOW64=", res_hunt.stdout)

            # Doctor checks udev rule presence, USB power/control, ModemManager ignore, and Vulkan RADV
            udev_dir = home / "udev"
            udev_dir.mkdir()
            doc_warn = subprocess.run(
                [str(RUN), "--doctor"],
                env={**base_env, "SAP_USB_DIR": str(usb_1304), "SAP_UDEV_RULES_DIR": str(udev_dir)},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(doc_warn.returncode, 0, doc_warn.stderr)
            self.assertIn("Steam Controller 2026 / Puck detected: 28de:1304", doc_warn.stdout)
            self.assertIn("[WARN] Steam Controller 2026 USB power/control=auto", doc_warn.stdout)
            self.assertIn("[WARN] Steam Controller 2026 udev rules", doc_warn.stdout)

            (usb_1304 / "3-2" / "power" / "control").write_text("on\n", encoding="utf-8")
            (udev_dir / "61-steam-controller-2026.rules").write_text(
                'SUBSYSTEM=="tty", ENV{ID_MM_DEVICE_IGNORE}="1", ATTR{power/control}="on"\n',
                encoding="utf-8",
            )
            mock_vk_bin = home / "vk-bin"
            mock_vk_bin.mkdir()
            vk_mock = mock_vk_bin / "vulkaninfo"
            vk_mock.write_text(
                "#!/bin/sh\necho VK_AMD_anti_lag\necho VK_EXT_descriptor_heap\necho VK_KHR_maintenance12\n",
                encoding="utf-8",
            )
            vk_mock.chmod(0o755)
            doc_ok = subprocess.run(
                [str(RUN), "--doctor"],
                env={
                    **base_env,
                    "SAP_USB_DIR": str(usb_1304),
                    "SAP_UDEV_RULES_DIR": str(udev_dir),
                    "PATH": f"{mock_vk_bin}:{base_env.get('PATH', '/usr/bin:/bin')}",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(doc_ok.returncode, 0, doc_ok.stderr)
            self.assertIn("[OK] Steam Controller 2026 USB selective suspend disabled", doc_ok.stdout)
            self.assertIn("[OK] Steam Controller 2026 udev rules installed", doc_ok.stdout)
            self.assertIn("[OK] ModemManager safely ignored for Steam Controller 2026", doc_ok.stdout)
            self.assertIn("[OK] Vulkan RADV readiness: VK_AMD_anti_lag VK_EXT_descriptor_heap VK_KHR_maintenance12", doc_ok.stdout)

            # Doctor HDR headroom check (0-nit collapsed override vs healthy) and bpftune gaming_tuner check
            hdr_warn_bin = home / "mock-hdr-warn"
            hdr_warn_bin.mkdir()
            (hdr_warn_bin / "kscreen-doctor").write_text(
                "#!/bin/sh\n"
                "cat <<'EOF'\n"
                "Output: 1 DP-1 fake-uuid\n"
                "\tHDR: enabled\n"
                "\t\tSDR brightness: 430 nits\n"
                "\t\tPeak brightness: 465 nits, overridden with: 430 nits\n"
                "EOF\n",
                encoding="utf-8",
            )
            (hdr_warn_bin / "kscreen-doctor").chmod(0o755)
            bpf_dirty = home / "bpftune-dirty.log"
            bpf_dirty.write_text(
                "bpftune[1]: Applied INTENSE profile: net.core.rmem_default=262144, net.core.netdev_max_backlog=5000\n",
                encoding="utf-8",
            )
            doc_hdr_warn = subprocess.run(
                [str(RUN), "--doctor"],
                env={
                    **base_env,
                    "SAP_BPFTUNE_JOURNAL_FILE": str(bpf_dirty),
                    "PATH": f"{hdr_warn_bin}:{base_env.get('PATH', '/usr/bin:/bin')}",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(doc_hdr_warn.returncode, 0, doc_hdr_warn.stderr)
            self.assertIn("[WARN] KDE HDR headroom collapsed on DP-1", doc_hdr_warn.stdout)
            self.assertIn("[WARN] bpftune gaming_tuner is dynamically mutating network sysctls", doc_hdr_warn.stdout)

            hdr_ok_bin = home / "mock-hdr-ok"
            hdr_ok_bin.mkdir()
            (hdr_ok_bin / "kscreen-doctor").write_text(
                "#!/bin/sh\n"
                "cat <<'EOF'\n"
                "Output: 1 DP-1 fake-uuid\n"
                "\tHDR: enabled\n"
                "\t\tSDR brightness: 220 nits\n"
                "\t\tPeak brightness: 465 nits\n"
                "EOF\n",
                encoding="utf-8",
            )
            (hdr_ok_bin / "kscreen-doctor").chmod(0o755)
            bpf_clean = home / "bpftune-clean.log"
            bpf_clean.write_text("bpftune[1]: bpftune started\n", encoding="utf-8")
            doc_hdr_ok = subprocess.run(
                [str(RUN), "--doctor"],
                env={
                    **base_env,
                    "SAP_BPFTUNE_JOURNAL_FILE": str(bpf_clean),
                    "PATH": f"{hdr_ok_bin}:{base_env.get('PATH', '/usr/bin:/bin')}",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(doc_hdr_ok.returncode, 0, doc_hdr_ok.stderr)
            self.assertIn("[OK] KDE HDR headroom on DP-1: SDR 220 nits / Peak 465 nits", doc_hdr_ok.stdout)
            self.assertNotIn("bpftune gaming_tuner", doc_hdr_ok.stdout)

    def test_steam_controller_wayland_hdr_forceinputappid_watcher_reconnect_and_reapply(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            steam_log = home / "steam.log"

            pgrep_mock = mock_bin / "pgrep"
            pgrep_mock.write_text(
                "#!/bin/sh\n"
                'if [ "$1" = "-x" ] && [ "$2" = "steam" ]; then exit 0; fi\n'
                "exit 1\n",
                encoding="utf-8",
            )
            pgrep_mock.chmod(0o755)

            steam_mock = mock_bin / "steam"
            steam_mock.write_text(
                "#!/bin/sh\n"
                f'echo "$*" >> "{steam_log}"\n',
                encoding="utf-8",
            )
            steam_mock.chmod(0o755)

            udevadm_mock = mock_bin / "udevadm"
            udevadm_mock.write_text(
                "#!/bin/sh\n"
                "sleep 0.2\n"
                "echo 'UDEV  [100.1] add      /devices/pci0000:00/usb3/3-2/0003:28DE:1304.0002/hidraw/hidraw4 (hidraw)'\n"
                "echo 'UDEV  [100.2] change   /devices/pci0000:00/usb3/3-2/0003:28DE:1304.0002/hidraw/hidraw4 (hidraw)'\n"
                "sleep 10\n",
                encoding="utf-8",
            )
            udevadm_mock.chmod(0o755)

            mock_game = home / "mock-game.sh"
            mock_game.write_text("#!/bin/sh\nsleep 0.6\n", encoding="utf-8")
            mock_game.chmod(0o755)

            env = os.environ.copy()
            for key in ("GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XWAYLAND"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "361420",
                "USE_STEAM_CONTROLLER": "wayland-hdr",
                "SAP_FORCE_INPUT_DELAY1": "0",
                "SAP_FORCE_INPUT_DELAY2": "0",
                "SAP_FORCE_INPUT_DEBOUNCE": "2",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            res = subprocess.run(
                [str(RUN), str(mock_game)],
                env=env,
                text=True,
                capture_output=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            calls = steam_log.read_text(encoding="utf-8").splitlines()
            # Expect initial launch trigger + debounced reconnect trigger + exit reset to 0
            self.assertGreaterEqual(calls.count("steam://forceinputappid/361420"), 2, calls)
            # Burst of 2 udev events within 2s debounce must NOT trigger 2 extra calls
            self.assertEqual(calls.count("steam://forceinputappid/361420"), 2, calls)
            self.assertEqual(calls[-1], "steam://forceinputappid/0", calls)

            # Test manual --reapply-input <APPID> and --reapply-input 0
            steam_log.unlink()
            res_app = subprocess.run(
                [str(RUN), "--reapply-input", "361420"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_app.returncode, 0, res_app.stderr)
            self.assertIn("steam://forceinputappid/361420", res_app.stdout)

            res_reset = subprocess.run(
                [str(RUN), "--reapply-input", "0"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_reset.returncode, 0, res_reset.stderr)
            self.assertIn("steam://forceinputappid/413080 -> 0", res_reset.stdout)
            self.assertEqual(
                steam_log.read_text(encoding="utf-8").splitlines(),
                ["steam://forceinputappid/361420", "steam://forceinputappid/413080", "steam://forceinputappid/0"],
            )

    def test_v23_silent_launch_default_vs_force_gui_and_sdl_video_driver_x11(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            kd_log = home / "kdialog.calls"
            kdialog = mock_bin / "kdialog"
            kdialog.write_text(f'#!/bin/sh\necho "$*" >> "{kd_log}"\necho "xwayland"\nexit 0\n', encoding="utf-8")
            kdialog.chmod(0o755)

            env = os.environ.copy()
            for k in ("NO_GUI", "FORCE_GUI", "XWAYLAND", "USE_XWAYLAND", "GAMESCOPE_WAYLAND_DISPLAY"):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "361420",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # 1) Default launch with no saved .env runs silently without invoking kdialog
            res_silent = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_silent.returncode, 0, res_silent.stderr)
            self.assertFalse(kd_log.exists(), "Default launch must be silent (NO_GUI=1 by default)")
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_silent.stdout)

            # 2) FORCE_GUI=1 opens interactive kdialog on demand
            res_force = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env={**env, "FORCE_GUI": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_force.returncode, 0, res_force.stderr)
            self.assertTrue(kd_log.is_file(), "FORCE_GUI=1 must open pre-launch checklist dialog")
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_force.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11", res_force.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11", res_force.stdout)

            # 3) Inherited SDL_VIDEO_DRIVER=wayland from environment.d is overridden to x11 under XWayland / Hunt 594650
            res_hunt = subprocess.run(
                [str(RUN), "--dry-run", "594650"],
                env={**env, "SDL_VIDEO_DRIVER": "wayland", "SDL_VIDEODRIVER": "wayland"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_hunt.returncode, 0, res_hunt.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_hunt.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11", res_hunt.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11", res_hunt.stdout)

    def test_v23_auto_optiscaler_and_auto_hdr_smart_defaults_and_opt_outs(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            steamapps = home / ".local/share/Steam/steamapps"
            common = steamapps / "common"

            def add_game(appid: str, name: str, files: tuple[str, ...]) -> None:
                gdir = common / name.replace(" ", "_")
                gdir.mkdir(parents=True, exist_ok=True)
                for rel in files:
                    p = gdir / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.touch()
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"installdir"\t\t"{gdir.name}"\n\t"name"\t\t"{name}"\n}}\n',
                    encoding="utf-8",
                )

            add_game("5101", "Legacy DLSS Game", ("game.exe", "nvngx_dlss.dll"))
            add_game("5102", "AC Legacy DLSS", ("game.exe", "nvngx_dlss.dll", "EasyAntiCheat/EasyAntiCheat.exe"))

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            ks_log = home / "kscreen.log"
            hdr_state = home / "hdr.state"
            hdr_state.write_text("disabled\n", encoding="utf-8")
            kscreen = mock_bin / "kscreen-doctor"
            kscreen.write_text(
                "#!/bin/sh\n"
                'if [ "$1" = "-o" ]; then\n'
                f'  state="$(cat "{hdr_state}")"\n'
                '  printf "Output: 1 DP-1 uuid-1\\n\\tenabled\\n\\tconnected\\n\\tpriority 1\\n\\tHDR: %s\\n" "$state"\n'
                "else\n"
                f'  echo "$*" >> "{ks_log}"\n'
                "fi\n",
                encoding="utf-8",
            )
            kscreen.chmod(0o755)

            env = os.environ.copy()
            for k in (
                "OPTISCALER", "USE_OPTISCALER", "CONSERVATIVE", "USE_CONSERVATIVE",
                "AUTO_HDR_SWITCH", "DXVK_NO_HDR", "XWAYLAND", "GAMESCOPE_WAYLAND_DISPLAY",
                "XDG_CURRENT_DESKTOP", "SHARPEN", "NO_GUI",
            ):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "5101",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # 1) Legacy upscaler on RDNA 4 auto-enables OptiScaler + Auto HDR Switch by default
            res_auto = subprocess.run([str(RUN), "--dry-run", "5101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_auto.returncode, 0, res_auto.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=1", res_auto.stdout)
            self.assertIn("PROTON_OPTISCALER_STREAMLINE=1", res_auto.stdout)
            self.assertIn("ENABLE_VKBASALT=0", res_auto.stdout)
            self.assertIn("HDR auto-switch: DP-1 (state=disabled)", res_auto.stdout)

            # Real launch without AUTO_HDR_SWITCH env var auto-enables HDR from SDR and restores on exit
            res_hdr_sdr = subprocess.run([str(RUN), "/bin/true"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_hdr_sdr.returncode, 0, res_hdr_sdr.stderr)
            self.assertEqual(ks_log.read_text(encoding="utf-8").splitlines(), ["output.DP-1.hdr.enable", "output.DP-1.hdr.disable"])

            # When desktop HDR is already enabled, auto-HDR is a zero-flicker no-op
            ks_log.unlink()
            hdr_state.write_text("enabled\n", encoding="utf-8")
            res_hdr_on = subprocess.run([str(RUN), "/bin/true"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_hdr_on.returncode, 0, res_hdr_on.stderr)
            self.assertFalse(ks_log.exists())

            # Explicit AUTO_HDR_SWITCH=0 and DXVK_NO_HDR=1 disable Auto HDR Switch even when desktop is SDR
            hdr_state.write_text("disabled\n", encoding="utf-8")
            for disable_env in ({"AUTO_HDR_SWITCH": "0"}, {"DXVK_NO_HDR": "1"}):
                res_off = subprocess.run([str(RUN), "/bin/true"], env={**env, **disable_env}, text=True, capture_output=True, check=False)
                self.assertEqual(res_off.returncode, 0, res_off.stderr)
                self.assertFalse(ks_log.exists(), f"HDR must not toggle with {disable_env}")

            # 2) Explicit OPTISCALER=0, CONSERVATIVE=1, and anti-cheat disable OptiScaler cleanly
            res_opt0 = subprocess.run([str(RUN), "--dry-run", "5101"], env={**env, "OPTISCALER": "0"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_opt0.returncode, 0, res_opt0.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=0", res_opt0.stdout)

            res_cons = subprocess.run([str(RUN), "--dry-run", "5101"], env={**env, "CONSERVATIVE": "1"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_cons.returncode, 0, res_cons.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=0", res_cons.stdout)

            res_ac = subprocess.run([str(RUN), "--dry-run", "5102"], env={**env, "OPTISCALER": "1"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_ac.returncode, 0, res_ac.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=0", res_ac.stdout)

    def test_doctor_reports_mesa_shader_hook_and_pending_flag(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            hooks_dir = home / "pacman-hooks"
            hooks_dir.mkdir()
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            state_dir.mkdir(parents=True)
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_PACMAN_HOOKS_DIR": str(hooks_dir),
            })

            res_missing = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_missing.returncode, 0, res_missing.stderr)
            self.assertIn("[INFO] Automatic Mesa shader-cleanup pacman hook", res_missing.stdout)
            self.assertIn("--with-mesa-hook", res_missing.stdout)

            (hooks_dir / "95-steam-auto-profiler-mesa-shaders.hook").write_text(
                "Exec = /usr/local/bin/steam-auto-clean-shaders --hook\n",
                encoding="utf-8",
            )
            (state_dir / "pending-shader-cleanup").write_text("reason=steam_running\n", encoding="utf-8")
            res_ok = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
            self.assertIn("[OK] Automatic Mesa shader-cleanup pacman hook installed", res_ok.stdout)
            self.assertIn("[WARN] Pending Steam shader cache cleanup", res_ok.stdout)

    def test_v24_smart_auto_afmf_vrr_pacing_guards_and_crash_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            steamapps = home / ".local/share/Steam/steamapps"
            common = steamapps / "common"

            def add_game(appid: str, name: str, files: tuple[str, ...]) -> None:
                gdir = common / name.replace(" ", "_")
                gdir.mkdir(parents=True, exist_ok=True)
                for rel in files:
                    p = gdir / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.touch()
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"installdir"\t\t"{gdir.name}"\n\t"name"\t\t"{name}"\n}}\n',
                    encoding="utf-8",
                )

            add_game("7101", "Cyber 3D Title", ("game.exe", "d3d12.dll"))
            add_game("7102", "Native FG Title", ("game.exe", "nvngx_dlssg.dll"))
            add_game("7103", "AC Protected", ("game.exe", "EasyAntiCheat/EasyAntiCheat.exe"))
            add_game("7104", "VR Title", ("game.exe", "openvr_api.dll"))
            add_game("594650", "Hunt Showdown 1896", ("hunt.exe",))

            layer_dir = home / "vk-layers"
            layer_dir.mkdir()
            fake_so = home / "libafmf-linux.so"
            fake_so.write_bytes(b"\x7fELF")
            (layer_dir / "afmf-linux.json").write_text(
                json.dumps({
                    "file_format_version": "1.0.0",
                    "layer": {
                        "name": "VK_LAYER_AFMF",
                        "type": "GLOBAL",
                        "library_path": str(fake_so),
                        "enable_environment": {"AFMF_ENABLE": "1"},
                        "disable_environment": {"DISABLE_AFMF": "1"},
                    },
                }),
                encoding="utf-8",
            )
            empty_layer_dir = home / "vk-layers-empty"
            empty_layer_dir.mkdir()

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            ks = mock_bin / "kscreen-doctor"
            ks.write_text(
                "#!/bin/sh\n"
                'printf "Output: 1 DP-1 uuid-1\\n\\tenabled\\n\\tModes: 1:3440x1440@239.98*\\n"\n',
                encoding="utf-8",
            )
            ks.chmod(0o755)

            env = os.environ.copy()
            for k in (
                "AFMF", "USE_AFMF", "AFMF_ENABLE", "DISABLE_AFMF", "AFMF_GAMESCOPE",
                "MLFG", "USE_MLFG", "CONSERVATIVE", "USE_CONSERVATIVE",
                "VRR_CAP", "VRR_MINUS_MARGIN", "DXVK_FRAME_RATE", "VKD3D_FRAME_RATE",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "RADV_EXPERIMENTAL",
                "NO_GUI", "FORCE_GUI",
            ):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_AFMF_LAYER_DIRS": str(layer_dir),
                "WAYLAND_DISPLAY": "wayland-0",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # 1) Low-Latency-First: default keeps AFMF off and low-latency active (240 Hz cap)
            res_default = subprocess.run([str(RUN), "--dry-run", "7101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_default.returncode, 0, res_default.stderr)
            self.assertIn("DISABLE_AFMF=1", res_default.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", res_default.stdout)
            self.assertIn("MLFG_UPGRADE=0", res_default.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=1", res_default.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=1", res_default.stdout)
            self.assertIn("DXVK_FRAME_RATE=240", res_default.stdout)

            # 2) Explicit opt-in AFMF=1 activates VRR half-cap (240 -> 120) and disables incompatible vkd3d-low-latency
            res_auto = subprocess.run([str(RUN), "--dry-run", "7101"], env={**env, "AFMF": "1"}, text=True, capture_output=True, check=False)
            self.assertEqual(res_auto.returncode, 0, res_auto.stderr)
            self.assertIn("AFMF: enabled (afmf-linux; VRR half-cap=120)", res_auto.stdout)
            self.assertIn("AFMF_ENABLE=1", res_auto.stdout)
            self.assertIn("AFMF_PACING=1", res_auto.stdout)
            self.assertIn("AFMF_PRESENT_MODE=auto", res_auto.stdout)
            self.assertNotIn("DISABLE_AFMF=1", res_auto.stdout)
            self.assertIn("DXVK_FRAME_RATE=120", res_auto.stdout)
            self.assertIn("VKD3D_FRAME_RATE=120", res_auto.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", res_auto.stdout)
            self.assertIn("MLFG_UPGRADE=0", res_auto.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0", res_auto.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=1", res_auto.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", res_auto.stdout)

            # With explicit AFMF=1 + VRR_MINUS_MARGIN=1 (225 -> half-cap 112)
            res_margin = subprocess.run(
                [str(RUN), "--dry-run", "7101"], env={**env, "AFMF": "1", "VRR_MINUS_MARGIN": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_margin.returncode, 0, res_margin.stderr)
            self.assertIn("DXVK_FRAME_RATE=112", res_margin.stdout)
            self.assertIn("VKD3D_FRAME_RATE=112", res_margin.stdout)

            # Gamescope exports AFMF_GAMESCOPE=1 and omits caps unless VRR_CAP explicit
            res_gs = subprocess.run(
                [str(RUN), "--dry-run", "7101"], env={**env, "AFMF": "1", "GAMESCOPE_WAYLAND_DISPLAY": "gamescope-0"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_gs.returncode, 0, res_gs.stderr)
            self.assertIn("AFMF_ENABLE=1", res_gs.stdout)
            self.assertIn("AFMF_GAMESCOPE=1", res_gs.stdout)
            self.assertNotIn("DXVK_FRAME_RATE=", res_gs.stdout)

            # 2) AFMF=0, USE_AFMF=0, and CONSERVATIVE=1 opt out cleanly and restore 240 Hz cap
            for opt_out in ({"AFMF": "0"}, {"USE_AFMF": "0"}, {"CONSERVATIVE": "1"}):
                res_off = subprocess.run(
                    [str(RUN), "--dry-run", "7101"], env={**env, **opt_out},
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_off.returncode, 0, res_off.stderr)
                self.assertNotIn("AFMF_ENABLE=1", res_off.stdout)
                self.assertIn("DISABLE_AFMF=1", res_off.stdout)
                self.assertIn("DXVK_FRAME_RATE=240", res_off.stdout)

            # 3) MLFG=1 mutually excludes AFMF
            res_mlfg = subprocess.run(
                [str(RUN), "--dry-run", "7101"], env={**env, "MLFG": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_mlfg.returncode, 0, res_mlfg.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_mlfg.stdout)
            self.assertIn("DISABLE_AFMF=1", res_mlfg.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=1", res_mlfg.stdout)
            self.assertIn("MLFG_UPGRADE=1", res_mlfg.stdout)

            # 4) Native FG title disables AFMF by default, but allows explicit AFMF=1 override
            res_fg = subprocess.run([str(RUN), "--dry-run", "7102"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_fg.returncode, 0, res_fg.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_fg.stdout)
            self.assertIn("AFMF: disabled (native FG detected)", res_fg.stdout)

            res_fg_force = subprocess.run(
                [str(RUN), "--dry-run", "7102"], env={**env, "AFMF": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_fg_force.returncode, 0, res_fg_force.stderr)
            self.assertIn("AFMF_ENABLE=1", res_fg_force.stdout)

            # 5) Hard locks on competitive-anticheat, AppID 594650, and VR reject AFMF=1 and scrub AFMF_ENABLE
            for locked_id in ("7103", "594650", "7104"):
                res_lock = subprocess.run(
                    [str(RUN), "--dry-run", locked_id],
                    env={**env, "AFMF": "1", "AFMF_ENABLE": "1"},
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(res_lock.returncode, 0, res_lock.stderr)
                self.assertNotIn("AFMF_ENABLE=1", res_lock.stdout, f"AFMF_ENABLE leaked on {locked_id}")
                self.assertIn("DISABLE_AFMF=1", res_lock.stdout)

            # Early SteamVR (250820) and -vr bypass also scrub inherited AFMF_ENABLE=1
            res_svr = subprocess.run(
                [str(RUN), "/usr/bin/env"],
                env={**env, "SteamAppId": "250820", "AFMF_ENABLE": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_svr.returncode, 0, res_svr.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_svr.stdout)
            self.assertIn("DISABLE_AFMF=1", res_svr.stdout)

            # 6) Stage 1 fast-crash recovery (< 20s) persists USE_AFMF=0 so next launch auto-disables AFMF
            crash_env = {**env, "GAMEID": "7101"}
            res_crash = subprocess.run(
                [str(RUN), "/bin/sh", "-c", "exit 1"],
                env=crash_env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_crash.returncode, 1)
            prof_7101 = (home / ".config/steam-auto-profiler/profiles/7101.env").read_text(encoding="utf-8")
            self.assertIn("USE_AFMF=0", prof_7101)
            res_after_crash = subprocess.run([str(RUN), "--dry-run", "7101"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_after_crash.returncode, 0, res_after_crash.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_after_crash.stdout)
            self.assertIn("DISABLE_AFMF=1", res_after_crash.stdout)

            # 7) --doctor reports [OK] when installed & env-gated, and [INFO] (never [WARN]) when absent
            res_doc_ok = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_doc_ok.returncode, 0, res_doc_ok.stderr)
            self.assertIn("[OK] afmf-linux (VK_LAYER_AFMF) installed with strict AFMF_ENABLE=1 env-gate", res_doc_ok.stdout)

            res_doc_abs = subprocess.run(
                [str(RUN), "--doctor"], env={**env, "SAP_AFMF_LAYER_DIRS": str(empty_layer_dir)},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_doc_abs.returncode, 0, res_doc_abs.stderr)
            self.assertIn("[INFO] afmf-linux (VK_LAYER_AFMF) not installed", res_doc_abs.stdout)
            self.assertNotIn("[WARN] afmf-linux", res_doc_abs.stdout)

    def test_v242_fh6_2483190_rdna4_guard_and_radv_token_scrubbing(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steamapps = home / ".local/share/Steam/steamapps"
            fh_dir = steamapps / "common/ForzaHorizon6"
            fh_dir.mkdir(parents=True)
            for dll in ("forzahorizon6.exe", "amd_fidelityfx_loader_dx12.dll", "amd_fidelityfx_upscaler_dx12.dll", "sl.reflex.dll", "sl.interposer.dll"):
                (fh_dir / dll).touch()
            (steamapps / "appmanifest_2483190.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"2483190"\n\t"installdir"\t\t"ForzaHorizon6"\n\t"name"\t\t"Forza Horizon 6"\n}\n',
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in (
                "VKD3D_CONFIG", "VKD3D_FEATURE_LEVEL", "VKD3D_SHADER_MODEL",
                "PROTON_USE_WOW64", "PROTON_MEDIA_FORCE_GST", "WAYLANDDRV_RAWINPUT",
                "LOW_LATENCY_LAYER", "LOW_LATENCY_LAYER_REFLEX", "AFMF", "USE_AFMF",
                "BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XWAYLAND",
                "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG", "PROTON_VKD3D_LOWLATENCY",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                # Simulate inherited session environment.d values that must be scrubbed when disabled
                "RADV_EXPERIMENTAL": "video_decode",
                "RADV_PERFTEST": "sam,transfer_queue",
            })

            res_fh6 = subprocess.run(
                [str(RUN), "--dry-run", "2483190"],
                env={
                    **env,
                    "VKD3D_CONFIG": "descriptor_heap,dxr12,force_bindless_texel_buffer",
                    "PROTON_ADD_CONFIG": "vkd3dbindlesstb,vkd3dlowlatency",
                    "STEAM_COMPAT_CONFIG": "vkd3dbindlesstb,vkd3dlowlatency",
                    "PROTON_VKD3D_LOWLATENCY": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_fh6.returncode, 0, res_fh6.stderr)
            self.assertIn("Class: native-fsr4", res_fh6.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_fh6.stdout)
            self.assertIn("DXVK_HDR=1", res_fh6.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1", res_fh6.stdout)
            self.assertIn("PROTON_NATIVE_AGS=1", res_fh6.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", res_fh6.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_fh6.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res_fh6.stdout)
            self.assertIn("DISABLE_AFMF=1", res_fh6.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_fh6.stdout)
            self.assertNotRegex(res_fh6.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            self.assertNotIn("vkd3dbindlesstb", res_fh6.stdout)
            self.assertNotIn("vkd3dlowlatency", res_fh6.stdout)
            self.assertNotIn("transfer_queue", res_fh6.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=", res_fh6.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_fh6.stdout)
            self.assertNotIn("VKD3D_SHADER_MODEL=", res_fh6.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_fh6.stdout)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_fh6.stdout)
            self.assertNotIn("lowlatencylayer", res_fh6.stdout)
            self.assertNotIn("wow64", res_fh6.stdout)

            # Generic title with VK_VIDEO_DECODE=0 & TRANSFER_QUEUE=0 also scrubs inherited tokens cleanly
            res_scrub = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={
                    **env,
                    "VK_VIDEO_DECODE": "0",
                    "TRANSFER_QUEUE": "0",
                    "RADV_EXPERIMENTAL": "video_decode,other_exp",
                    "RADV_PERFTEST": "sam,transfer_queue",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_scrub.returncode, 0, res_scrub.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_scrub.stdout)
            self.assertIn("RADV_EXPERIMENTAL=other_exp\n", res_scrub.stdout)
            self.assertNotIn("video_decode", res_scrub.stdout)
            self.assertNotIn("transfer_queue", res_scrub.stdout)
            self.assertNotIn("bfloat16", res_scrub.stdout)
            self.assertNotIn("msrtss", res_scrub.stdout)

    def test_v242_steam_controller_2026_right_trackpad_rawinput_and_desktop_restore(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            usb_dir = home / "usb-sc"
            dev_dir = usb_dir / "3-2"
            (dev_dir / "power").mkdir(parents=True)
            (dev_dir / "idVendor").write_text("28de\n", encoding="utf-8")
            (dev_dir / "idProduct").write_text("1304\n", encoding="utf-8")
            (dev_dir / "power" / "control").write_text("on\n", encoding="utf-8")

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            steam_log = home / "steam.log"
            (mock_bin / "pgrep").write_text(
                '#!/bin/sh\nif [ "$1" = "-x" ] && [ "$2" = "steam" ]; then exit 0; fi\nexit 1\n',
                encoding="utf-8",
            )
            (mock_bin / "pgrep").chmod(0o755)
            (mock_bin / "steam").write_text(f'#!/bin/sh\necho "$*" >> "{steam_log}"\n', encoding="utf-8")
            (mock_bin / "steam").chmod(0o755)
            (mock_bin / "udevadm").write_text("#!/bin/sh\nsleep 5\n", encoding="utf-8")
            (mock_bin / "udevadm").chmod(0o755)
            mock_game = home / "mock-game.sh"
            mock_game.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            mock_game.chmod(0o755)

            env = os.environ.copy()
            for key in (
                "WAYLANDDRV_RAWINPUT", "USE_STEAM_CONTROLLER", "STEAM_CONTROLLER",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XWAYLAND",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(usb_dir),
                "GAMEID": "361420",
                "SAP_FORCE_INPUT_DELAY1": "0",
                "SAP_FORCE_INPUT_DELAY2": "0",
                "SAP_FORCE_INPUT_RESET_DELAY": "0",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # 1) Bleeding-edge Wayland + Steam Controller 2026 must NOT export WAYLANDDRV_RAWINPUT=1
            res_dry = subprocess.run([str(RUN), "--dry-run", "361420"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("Steam Controller 2026: wayland-hdr (28de:1304)", res_dry.stdout)
            self.assertIn("Bleeding-edge: enabled", res_dry.stdout)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_dry.stdout)

            # 2) Exit cleanup must explicitly restore Desktop config (413080) BEFORE releasing force lock (0)
            res_run = subprocess.run([str(RUN), str(mock_game)], env=env, text=True, capture_output=True, timeout=10, check=False)
            self.assertEqual(res_run.returncode, 0, res_run.stderr)
            calls = steam_log.read_text(encoding="utf-8").splitlines()
            self.assertGreaterEqual(len(calls), 2, calls)
            self.assertEqual(calls[-2:], ["steam://forceinputappid/413080", "steam://forceinputappid/0"], calls)

            # 3) BLE PIDs 1303 and 1305 are also detected
            for ble_pid in ("1303", "1305"):
                (dev_dir / "idProduct").write_text(f"{ble_pid}\n", encoding="utf-8")
                res_ble = subprocess.run([str(RUN), "--dry-run", "361420"], env=env, text=True, capture_output=True, check=False)
                self.assertEqual(res_ble.returncode, 0, res_ble.stderr)
                self.assertIn(f"Steam Controller 2026: wayland-hdr (28de:{ble_pid})", res_ble.stdout)

    def test_v243_ue_rdna4_defaults_drg_548430_and_optiscaler_afmf_exclusion(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steamapps = home / ".local/share/Steam/steamapps"
            common = steamapps / "common"

            def add_game(appid: str, name: str, files: tuple[str, ...]) -> None:
                gdir = common / name.replace(" ", "_")
                gdir.mkdir(parents=True, exist_ok=True)
                for rel in files:
                    p = gdir / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.touch()
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"installdir"\t\t"{gdir.name}"\n\t"name"\t\t"{name}"\n}}\n',
                    encoding="utf-8",
                )

            add_game("8201", "Generic UE4 Title", ("Game/Binaries/Win64/Game-Win64-Shipping.exe", "Game/Content/Paks/Game-WindowsNoEditor.pak"))
            add_game(
                "548430",
                "Deep Rock Galactic",
                (
                    "FSD/Binaries/Win64/FSD-Win64-Shipping.exe",
                    "FSD/Content/Paks/FSD-WindowsNoEditor.pak",
                    "Engine/Binaries/ThirdParty/OpenVR/OpenVRv1_5_17/Win64/openvr_api.dll",
                    "nvngx_dlss.dll",
                    "sl.interposer.dll",
                ),
            )
            add_game("8202", "Legacy DLSS Opti Title", ("game.exe", "nvngx_dlss.dll"))

            layer_dir = home / "vk-layers"
            layer_dir.mkdir()
            fake_so = home / "libafmf-linux.so"
            fake_so.write_bytes(b"\x7fELF")
            (layer_dir / "afmf-linux.json").write_text(
                json.dumps({
                    "file_format_version": "1.0.0",
                    "layer": {
                        "name": "VK_LAYER_AFMF",
                        "type": "GLOBAL",
                        "library_path": str(fake_so),
                        "enable_environment": {"AFMF_ENABLE": "1"},
                        "disable_environment": {"DISABLE_AFMF": "1"},
                    },
                }),
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in (
                "VKD3D_CONFIG", "VKD3D_FEATURE_LEVEL", "VKD3D_SHADER_MODEL",
                "PROTON_USE_WOW64", "PROTON_MEDIA_FORCE_GST", "WAYLANDDRV_RAWINPUT",
                "LOW_LATENCY_LAYER", "LOW_LATENCY_LAYER_REFLEX", "AFMF", "USE_AFMF",
                "OPTISCALER", "USE_OPTISCALER", "BLEEDING_EDGE", "TRANSFER_QUEUE",
                "REFLEX_LAYER", "VK_VIDEO_DECODE", "CONSERVATIVE",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP", "XWAYLAND",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_AFMF_LAYER_DIRS": str(layer_dir),
                "RADV_PERFTEST": "sam,transfer_queue",
                "RADV_EXPERIMENTAL": "video_decode",
            })

            # 1) Generic UE4 title on RDNA 4 defaults transfer_queue=0 & bleeding_edge=0, keeping FSR4 & VKD3D_CONFIG
            res_ue = subprocess.run([str(RUN), "--dry-run", "8201"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_ue.returncode, 0, res_ue.stderr)
            self.assertIn("Unreal Engine: detected", res_ue.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_ue.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_ue.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1", res_ue.stdout)
            self.assertIn("VKD3D_CONFIG=descriptor_heap,dxr12\n", res_ue.stdout)
            self.assertNotIn("force_bindless_texel_buffer", res_ue.stdout)
            self.assertNotIn("transfer_queue", res_ue.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_ue.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_ue.stdout)

            # 2) Deep Rock Galactic (548430) enforces RDNA 4 / UE4 stability guard cleanly
            res_drg = subprocess.run([str(RUN), "--dry-run", "548430"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_drg.returncode, 0, res_drg.stderr)
            self.assertIn("Class: legacy-upscaler", res_drg.stdout)
            self.assertIn("Unreal Engine: detected", res_drg.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_drg.stdout)
            self.assertIn("DXVK_HDR=1", res_drg.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1", res_drg.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_drg.stdout)
            self.assertIn("LOW_LATENCY_LAYER=0", res_drg.stdout)
            self.assertIn("PROTON_USE_OPTISCALER=0", res_drg.stdout)
            self.assertIn("DISABLE_AFMF=1", res_drg.stdout)
            self.assertNotIn("transfer_queue", res_drg.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=", res_drg.stdout)
            self.assertNotIn("VKD3D_FEATURE_LEVEL=", res_drg.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res_drg.stdout)

            # 3) Legacy-upscaler title with OptiScaler active MUST NOT stack AFMF_ENABLE=1
            res_opti = subprocess.run([str(RUN), "--dry-run", "8202"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_opti.returncode, 0, res_opti.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=1", res_opti.stdout)
            self.assertIn("DISABLE_AFMF=1", res_opti.stdout)
            self.assertIn("AFMF: disabled (OptiScaler active)", res_opti.stdout)
            self.assertNotIn("AFMF_ENABLE=1", res_opti.stdout)

            res_both = subprocess.run(
                [str(RUN), "--dry-run", "8202"],
                env={**env, "OPTISCALER": "1", "AFMF": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_both.returncode, 0, res_both.stderr)
            self.assertIn("PROTON_USE_OPTISCALER=1", res_both.stdout)
            self.assertIn("DISABLE_AFMF=1", res_both.stdout)
            self.assertNotIn("AFMF_ENABLE=1", res_both.stdout)

    def test_v243_three_stage_self_healing_delayed_crash_gpu_hang_cache_purge_and_healthy_reset(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4-3stg", "0x1002", "0x7550")
            usb_dir = home / "usb-sc"
            dev_dir = usb_dir / "3-2"
            (dev_dir / "power").mkdir(parents=True)
            (dev_dir / "idVendor").write_text("28de\n", encoding="utf-8")
            (dev_dir / "idProduct").write_text("1304\n", encoding="utf-8")
            (dev_dir / "power" / "control").write_text("on\n", encoding="utf-8")

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            steam_log = home / "steam.log"
            (mock_bin / "pgrep").write_text(
                '#!/bin/sh\nif [ "$1" = "-x" ] && [ "$2" = "steam" ]; then exit 0; fi\nexit 1\n',
                encoding="utf-8",
            )
            (mock_bin / "pgrep").chmod(0o755)
            (mock_bin / "steam").write_text(f'#!/bin/sh\necho "$*" >> "{steam_log}"\n', encoding="utf-8")
            (mock_bin / "steam").chmod(0o755)
            (mock_bin / "udevadm").write_text("#!/bin/sh\nsleep 5\n", encoding="utf-8")
            (mock_bin / "udevadm").chmod(0o755)

            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            profile_dir = home / ".config" / "steam-auto-profiler" / "profiles"
            profile_dir.mkdir(parents=True, exist_ok=True)

            # Seed Steam shader caches for AppID 8301 to verify Stage 1 automatic purge
            steam_lib = home / ".local" / "share" / "Steam"
            sc_root = steam_lib / "steamapps" / "shadercache" / "8301"
            for sub in ("mesa_shader_cache_sf", "VKD3D_shader_cache", "DXVK_state_cache"):
                (sc_root / sub).mkdir(parents=True, exist_ok=True)
                (sc_root / sub / "stale.cache").write_text("corrupt\n", encoding="utf-8")

            journal_hang = home / "journal_hang.log"
            journal_hang.write_text(
                "amdgpu 0000:03:00.0: ring comp_1.1.0 timeout, signaled seq=552765, emitted seq=552767\n"
                "amdgpu 0000:03:00.0: Process FSD-Win64-Shipp pid 12824 thread vkd3d_queue pid 12952\n",
                encoding="utf-8",
            )
            crash_sig_log = home / "crash_sig.log"
            crash_sig_log.write_text(
                "CrashReportClient.exe: EXCEPTION_ACCESS_VIOLATION VkResult=-4 VK_ERROR_DEVICE_LOST\n",
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in (
                "SAFEDX12", "XWAYLAND", "NO_GUI", "FORCE_GUI", "CONSERVATIVE", "SAFE_BASELINE",
                "USE_SAFE_BASELINE", "BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER",
                "VK_VIDEO_DECODE", "OPTISCALER", "AFMF", "USE_AFMF", "RADV_EXPERIMENTAL",
                "USE_STEAM_CONTROLLER", "STEAM_CONTROLLER",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(usb_dir),
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "SAP_FORCE_INPUT_DELAY1": "0",
                "SAP_FORCE_INPUT_DELAY2": "0",
                "SAP_FORCE_INPUT_RESET_DELAY": "0",
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "8301",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # Failure 1: delayed UE4 crash (35s, > old 20s threshold, < new 60s threshold) -> Stage 1 (SAFE_LAYERS) + shader purge
            res1 = subprocess.run(
                [str(RUN), "/bin/false"],
                env={**env, "SAP_FORCE_LAUNCH_DURATION": "35"},
                preexec_fn=lambda: os.umask(0o077),
                text=True, capture_output=True, check=False,
            )
            self.assertNotEqual(res1.returncode, 0)
            self.assertEqual(stat.S_IMODE((profile_dir / "8301.env").stat().st_mode), 0o644)
            self.assertEqual(stat.S_IMODE((state_dir / "recovery-8301.state").stat().st_mode), 0o644)
            prof1 = (profile_dir / "8301.env").read_text(encoding="utf-8")
            for expected in (
                "USE_AFMF=0", "USE_OPTISCALER=0", "USE_BLEEDING_EDGE=0",
                "USE_TRANSFER_QUEUE=0", "USE_VK_VIDEO_DECODE=0", "USE_REFLEX_LAYER=0",
            ):
                self.assertIn(expected, prof1)
            state1 = (state_dir / "recovery-8301.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=1", state1)
            self.assertIn("RECOVERY_MODE=SAFE_LAYERS", state1)
            self.assertIn("CONSECUTIVE_CRASHES=1", state1)
            # Shader caches MUST have been automatically purged on Stage 1
            for sub in ("mesa_shader_cache_sf", "VKD3D_shader_cache", "DXVK_state_cache"):
                self.assertFalse((sc_root / sub).exists(), f"{sub} should be purged on Stage 1")
            # Steam Controller 2026 Desktop layout restoration (413080 + 0) must run unconditionally on crash
            calls = steam_log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(calls[-2:], ["steam://forceinputappid/413080", "steam://forceinputappid/0"], calls)

            # Failure 2: exit_code=0 (like Steam reaper/proton wrapper) BUT amdgpu GPU hang detected in journal -> Stage 2 (CONSERVATIVE_XWAYLAND)
            res2 = subprocess.run(
                [str(RUN), "/bin/true"],
                env={**env, "SAP_FORCE_LAUNCH_DURATION": "52", "SAP_CRASH_JOURNAL_FILE": str(journal_hang)},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res2.returncode, 0)
            prof2 = (profile_dir / "8301.env").read_text(encoding="utf-8")
            for expected in (
                "CONSERVATIVE=1", "PROTON_ENABLE_WAYLAND=0", "PROTON_USE_WOW64=0",
                "PROTON_FSR4_UPGRADE=0",
            ):
                self.assertIn(expected, prof2)
            self.assertNotIn("RADV_PERFTEST=", prof2)
            state2 = (state_dir / "recovery-8301.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=2", state2)
            self.assertIn("RECOVERY_MODE=CONSERVATIVE_XWAYLAND", state2)
            self.assertIn("CONSECUTIVE_CRASHES=2", state2)

            # Failure 3: crash signature in log (CrashReportClient / VkResult / EXCEPTION_ACCESS_VIOLATION) -> Stage 3 (SAFE_BASELINE)
            res3 = subprocess.run(
                [str(RUN), "/bin/true"],
                env={**env, "SAP_FORCE_LAUNCH_DURATION": "75", "SAP_CRASH_LOG_FILE": str(crash_sig_log)},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res3.returncode, 0)
            prof3 = (profile_dir / "8301.env").read_text(encoding="utf-8")
            self.assertIn("USE_SAFE_BASELINE=1", prof3)
            state3 = (state_dir / "recovery-8301.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=3", state3)
            self.assertIn("RECOVERY_MODE=SAFE_BASELINE", state3)
            self.assertIn("CONSECUTIVE_CRASHES=3", state3)

            # Verify Stage 3 dry-run strips optional Proton/DXVK/VKD3D overrides down to clean minimal baseline
            res_dry3 = subprocess.run([str(RUN), "--dry-run", "8301"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_dry3.returncode, 0, res_dry3.stderr)
            self.assertIn("Safe baseline: enabled (Stage 3 recovery)", res_dry3.stdout)
            self.assertIn("Recovery state: Stage 3 (SAFE_BASELINE; crashes=3)", res_dry3.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0", res_dry3.stdout)
            self.assertIn("PROTON_USE_WOW64=0", res_dry3.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=0", res_dry3.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_dry3.stdout)
            self.assertNotIn("PROTON_ADD_CONFIG=", res_dry3.stdout)
            self.assertNotIn("STEAM_COMPAT_CONFIG=", res_dry3.stdout)
            self.assertNotIn("VKD3D_CONFIG=", res_dry3.stdout)
            self.assertNotIn("DXVK_HDR=", res_dry3.stdout)

            # Healthy clean session (>= 120s, exit_code=0) resets consecutive crash counter while preserving working profile
            res_ok = subprocess.run(
                [str(RUN), "/bin/true"],
                env={**env, "SAP_FORCE_LAUNCH_DURATION": "125"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
            self.assertFalse((state_dir / "recovery-8301.state").exists(), "Consecutive crash counter must reset on healthy >=120s run")
            self.assertTrue((profile_dir / "8301.env").is_file(), "Working recovery profile must be preserved after healthy run")
            self.assertIn("USE_SAFE_BASELINE=1", (profile_dir / "8301.env").read_text(encoding="utf-8"))


    def test_official_steam_wayland_overlay_pipewire_and_ble_controller(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            hidraw_dir = root / "hidraw-ble"
            empty_usb = root / "usb-empty"
            home.mkdir(parents=True)
            empty_usb.mkdir(parents=True)
            (hidraw_dir / "hidraw0" / "device").mkdir(parents=True)
            (hidraw_dir / "hidraw0" / "device" / "uevent").write_text(
                "HID_ID=0005:000028DE:00001303\nHID_NAME=Steam Controller\nMODALIAS=hid:b0005g0001v000028DEp00001303\n",
                encoding="utf-8",
            )
            base_env = os.environ.copy()
            for key in (
                "KEEP_OVERLAY", "NO_OVERLAY", "PROTON_ENABLE_WAYLAND", "WAYLANDDRV_RAWINPUT",
                "USE_STEAM_CONTROLLER", "STEAM_CONTROLLER", "WAYLANDDRV_SHORTCUT_INHIBIT",
            ):
                base_env.pop(key, None)
            base_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_HIDRAW_DIR": str(hidraw_dir),
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "GAMEID": "999991",
            })

            # KEEP_OVERLAY=1 keeps native Wayland active while preserving LD_PRELOAD
            res_keep = subprocess.run(
                [str(RUN), "--dry-run", "999991"],
                env={
                    **base_env,
                    "KEEP_OVERLAY": "1",
                    "LD_PRELOAD": "/home/user/.local/share/Steam/ubuntu12_64/gameoverlayrenderer.so",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_keep.returncode, 0, res_keep.stderr)
            self.assertIn("Launcher client: steam", res_keep.stdout)
            self.assertIn("Overlay mode: steam-overlay", res_keep.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_keep.stdout)
            self.assertIn("PROTON_USE_PIPEWIRE=1", res_keep.stdout)
            self.assertIn("Steam Controller 2026: wayland-hdr (28de:1303)", res_keep.stdout)
            self.assertNotIn("WAYLANDDRV_RAWINPUT=", res_keep.stdout)
            self.assertIn("LD_PRELOAD=/home/user/.local/share/Steam/ubuntu12_64/gameoverlayrenderer.so", res_keep.stdout)

            # NO_OVERLAY=1 disables overlay layer and scrubs LD_PRELOAD
            res_no = subprocess.run(
                [str(RUN), "--dry-run", "999991"],
                env={
                    **base_env,
                    "KEEP_OVERLAY": "1",
                    "NO_OVERLAY": "1",
                    "LD_PRELOAD": "/home/user/.local/share/Steam/ubuntu12_64/gameoverlayrenderer.so",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_no.returncode, 0, res_no.stderr)
            self.assertIn("Overlay mode: disabled", res_no.stdout)
            self.assertIn("DISABLE_VK_LAYER_VALVE_steam_overlay_1=1", res_no.stdout)
            self.assertIn("LD_PRELOAD=\n", res_no.stdout)

    def test_sigterm_143_without_crash_signals_does_not_escalate_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            profile_dir = home / ".config" / "steam-auto-profiler" / "profiles"
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            mock_bin = root / "bin"
            mock_bin.mkdir(parents=True)
            term_cmd = mock_bin / "term143.sh"
            term_cmd.write_text("#!/usr/bin/env bash\nexit 143\n", encoding="utf-8")
            term_cmd.chmod(0o755)

            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "SAP_FORCE_LAUNCH_DURATION": "13",
                "WAYLAND_DISPLAY": "wayland-0",
                "GAMEID": "2357570",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })
            res = subprocess.run(
                [str(RUN), str(term_cmd)],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 143)
            self.assertFalse((profile_dir / "2357570.env").exists(), "SIGTERM 143 must not write Stage 1/2 lockout profile")
            self.assertFalse((state_dir / "recovery-2357570.state").exists(), "SIGTERM 143 must not create recovery state")

    def test_v245_environment_d_loading_and_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            cfg = home / ".config"
            env_d = cfg / "environment.d"
            prof_dir = cfg / "steam-auto-profiler" / "profiles"
            env_d.mkdir(parents=True)
            prof_dir.mkdir(parents=True)
            (env_d / "gaming.conf").write_text(
                "KEEP_OVERLAY=1\n"
                "PROTON_ENABLE_WAYLAND=1\n"
                "PROTON_USE_PIPEWIRE=1\n"
                "PROTON_USE_NTSYNC=1\n"
                "SDL_AUDIO_DRIVER=pipewire\n"
                "ALSOFT_DRIVERS=pipewire\n",
                encoding="utf-8",
            )
            base_env = os.environ.copy()
            for key in (
                "KEEP_OVERLAY", "NO_OVERLAY", "PROTON_ENABLE_WAYLAND",
                "PROTON_USE_PIPEWIRE", "PROTON_USE_NTSYNC", "SDL_AUDIO_DRIVER", "ALSOFT_DRIVERS",
            ):
                base_env.pop(key, None)
            base_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(cfg),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "NO_GUI": "1",
                "GAMEID": "999992",
                "LD_PRELOAD": "/tmp/mock_gameoverlayrenderer.so",
            })

            # 1) environment.d sets KEEP_OVERLAY=1 -> steam-overlay while staying on native Wayland
            res_envd = subprocess.run([str(RUN), "--dry-run", "999992"], env=base_env, text=True, capture_output=True, check=False)
            self.assertEqual(res_envd.returncode, 0, res_envd.stderr)
            self.assertIn("Overlay mode: steam-overlay", res_envd.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_envd.stdout)
            self.assertIn("PROTON_USE_PIPEWIRE=1", res_envd.stdout)
            self.assertIn("ALSOFT_DRIVERS=pipewire", res_envd.stdout)

            # 2) Per-game .env USE_KEEP_OVERLAY=0 overrides environment.d KEEP_OVERLAY=1
            (prof_dir / "999992.env").write_text("USE_KEEP_OVERLAY=0\n", encoding="utf-8")
            res_prof = subprocess.run([str(RUN), "--dry-run", "999992"], env=base_env, text=True, capture_output=True, check=False)
            self.assertEqual(res_prof.returncode, 0, res_prof.stderr)
            self.assertIn("Overlay mode: disabled", res_prof.stdout)

            # 3) Caller KEEP_OVERLAY=0 overrides both environment.d and .env USE_KEEP_OVERLAY=1
            (prof_dir / "999992.env").write_text("USE_KEEP_OVERLAY=1\n", encoding="utf-8")
            res_caller = subprocess.run(
                [str(RUN), "--dry-run", "999992"],
                env={**base_env, "KEEP_OVERLAY": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_caller.returncode, 0, res_caller.stderr)
            self.assertIn("Overlay mode: disabled", res_caller.stdout)

    def test_v245_smart_stage1_to_stage2_crash_skip_and_doctor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            cfg = home / ".config"
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            profile_dir = cfg / "steam-auto-profiler" / "profiles"
            steam_lib = home / ".local" / "share" / "Steam"
            mesa_cache = steam_lib / "steamapps" / "shadercache" / "999993" / "mesa_shader_cache_sf"
            mock_bin = root / "bin"
            mock_bin.mkdir(parents=True)
            (steam_lib / "steamapps").mkdir(parents=True)
            mesa_cache.mkdir(parents=True)
            (mesa_cache / "foz.bin").write_bytes(b"stale")

            crash_cmd = mock_bin / "crash.sh"
            crash_cmd.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
            crash_cmd.chmod(0o755)

            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(cfg),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "XDG_CACHE_HOME": str(home / ".cache"),
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "SAP_FORCE_LAUNCH_DURATION": "5",
                "SAP_STEAM_LIBRARIES": str(steam_lib),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "GAMEID": "999993",
                "AFMF": "0",
                "OPTISCALER": "0",
                "BLEEDING_EDGE": "0",
                "TRANSFER_QUEUE": "0",
                "VK_VIDEO_DECODE": "0",
                "REFLEX_LAYER": "0",
            })

            res_crash = subprocess.run([str(RUN), str(crash_cmd)], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_crash.returncode, 1)
            rec_state = (state_dir / "recovery-999993.state").read_text(encoding="utf-8")
            self.assertIn("STAGE=2", rec_state)
            self.assertIn("MODE=CONSERVATIVE_XWAYLAND", rec_state)
            prof_text = (profile_dir / "999993.env").read_text(encoding="utf-8")
            self.assertIn("USE_XWAYLAND=1", prof_text)
            self.assertIn("USE_CONSERVATIVE=1", prof_text)
            self.assertFalse((mesa_cache / "foz.bin").exists())

            mock_bin = profile_dir.parent / "mock_bin"
            mock_bin.mkdir(parents=True, exist_ok=True)
            mock_xdg = mock_bin / "xdg-mime"
            mock_xdg.write_text("#!/usr/bin/env sh\necho steam.desktop\n", encoding="utf-8")
            mock_xdg.chmod(0o755)
            doc_env = dict(env)
            doc_env["PATH"] = f"{mock_bin}:{env.get('PATH', '')}"
            res_doc = subprocess.run([str(RUN), "--doctor"], env=doc_env, text=True, capture_output=True, check=False)
            self.assertEqual(res_doc.returncode, 0, res_doc.stderr)
            self.assertIn("[OK] Official Steam launcher handler: steam.desktop", res_doc.stdout)

    def test_fh6_2483190_fhc20_gfx_ring_hang_detection_and_recovery_escalation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            cfg = home / ".config"
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            profile_dir = cfg / "steam-auto-profiler" / "profiles"
            steam_lib = home / ".local" / "share" / "Steam"
            steamapps = steam_lib / "steamapps"
            fh_dir = steamapps / "common" / "ForzaHorizon6"
            sc_root = steamapps / "shadercache" / "2483190"
            local_appdata = steamapps / "compatdata" / "2483190" / "pfx" / "drive_c" / "users" / "steamuser" / "AppData" / "Local"
            fh_appdata = local_appdata / "ForzaHorizon6"
            rdna4_drm = self._make_mock_drm(root / "rdna4", "0x1002", "0x7550")
            usb_dir = root / "usb-sc"
            dev_dir = usb_dir / "3-2"
            (dev_dir / "power").mkdir(parents=True)
            (dev_dir / "idVendor").write_text("28de\n", encoding="utf-8")
            (dev_dir / "idProduct").write_text("1304\n", encoding="utf-8")
            (dev_dir / "power" / "control").write_text("on\n", encoding="utf-8")

            fh_dir.mkdir(parents=True)
            for dll in ("forzahorizon6.exe", "amd_fidelityfx_loader_dx12.dll", "amd_fidelityfx_upscaler_dx12.dll", "sl.reflex.dll"):
                (fh_dir / dll).touch()
            (steamapps / "appmanifest_2483190.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"2483190"\n\t"installdir"\t\t"ForzaHorizon6"\n\t"name"\t\t"Forza Horizon 6"\n}\n',
                encoding="utf-8",
            )
            for sub in ("mesa_shader_cache_sf", "VKD3D_shader_cache", "DXVK_state_cache", "AMDv1"):
                (sc_root / sub).mkdir(parents=True)
                (sc_root / sub / "stale.bin").write_bytes(b"stale")
            for amd_sub in ("D3DSCache", "AMD/VkCache"):
                (local_appdata / amd_sub).mkdir(parents=True)
                (local_appdata / amd_sub / "cache.bin").write_bytes(b"stale")
            fh_appdata.mkdir(parents=True)

            mock_bin = root / "bin"
            mock_bin.mkdir(parents=True)
            steam_log = root / "steam.log"
            (mock_bin / "pgrep").write_text(
                '#!/bin/sh\nif [ "$1" = "-x" ] && [ "$2" = "steam" ]; then exit 0; fi\nexit 1\n',
                encoding="utf-8",
            )
            (mock_bin / "pgrep").chmod(0o755)
            (mock_bin / "steam").write_text(f'#!/bin/sh\necho "$*" >> "{steam_log}"\n', encoding="utf-8")
            (mock_bin / "steam").chmod(0o755)
            (mock_bin / "udevadm").write_text("#!/bin/sh\nsleep 5\n", encoding="utf-8")
            (mock_bin / "udevadm").chmod(0o755)

            crash_cmd = mock_bin / "fh6-crash.sh"
            crash_cmd.write_text(
                "#!/bin/sh\n"
                'if [ "${WRITE_CRASH_XML:-0}" = "1" ]; then\n'
                f'  cat > "{fh_appdata / "CrashReport.xml"}" <<\'XML\'\n'
                '<CrashReport>\n'
                '  <REASON Value="Video card"/>\n'
                '  <BUCKET Value="Device removed: Unknown error: 0x00000102"/>\n'
                '  <EXCEPTION Value="ACCESS_VIOLATION_WRITE"/>\n'
                '</CrashReport>\n'
                'XML\n'
                'fi\n'
                'exit 5\n',
                encoding="utf-8",
            )
            crash_cmd.chmod(0o755)

            journal_hang = root / "journal-hang.log"
            journal_hang.write_text(
                "amdgpu 0000:03:00.0: ring gfx_0.0.0 timeout, signaled seq=2291813, emitted seq=2291815\n"
                "amdgpu 0000:03:00.0:  Process forzahorizon6.e pid 6339 thread vkd3d_queue pid 6792\n"
                "amdgpu 0000:03:00.0: MODE1 reset\n"
                "amdgpu 0000:03:00.0: VRAM is lost due to GPU reset!\n",
                encoding="utf-8",
            )
            fhc20_log = root / "fhc20.log"
            fhc20_log.write_text("Forza Horizon 6 - Error Code: FHC20\n", encoding="utf-8")

            env = os.environ.copy()
            for key in (
                "SAFEDX12", "XWAYLAND", "NO_GUI", "FORCE_GUI", "CONSERVATIVE", "SAFE_BASELINE",
                "USE_SAFE_BASELINE", "BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER",
                "VK_VIDEO_DECODE", "OPTISCALER", "AFMF", "USE_AFMF", "RADV_EXPERIMENTAL",
                "USE_STEAM_CONTROLLER", "STEAM_CONTROLLER", "GAMESCOPE_WAYLAND_DISPLAY",
                "XDG_CURRENT_DESKTOP", "PROTON_VKD3D_LOWLATENCY", "VKD3D_CONFIG",
                "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(cfg),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(usb_dir),
                "SAP_STEAM_LIBRARIES": str(steam_lib),
                "SAP_FORCE_INPUT_DELAY1": "0",
                "SAP_FORCE_INPUT_DELAY2": "0",
                "SAP_FORCE_INPUT_RESET_DELAY": "0",
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "GAMEID": "2483190",
                "PATH": f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}",
            })

            # Crash 1: 902s session hitting amdgpu gfx_0.0.0 ring timeout + MODE1 reset -> Stage 2 + full cache purge + SC restore
            res1 = subprocess.run(
                [str(RUN), str(crash_cmd)],
                env={
                    **env,
                    "SAP_FORCE_LAUNCH_DURATION": "902",
                    "SAP_CRASH_JOURNAL_FILE": str(journal_hang),
                    "SAP_SKIP_COREDUMP_CHECK": "1",
                    "SAP_SKIP_COMPATDATA_CRASH_CHECK": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res1.returncode, 5)
            state1 = (state_dir / "recovery-2483190.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=2", state1)
            self.assertIn("RECOVERY_MODE=CONSERVATIVE_XWAYLAND", state1)
            self.assertIn("LAST_CRASH_REASON=gpu_hang", state1)
            log1 = (state_dir / "last-2483190.log").read_text(encoding="utf-8")
            self.assertIn("skipped_stage1=1", log1)
            self.assertIn("reason=gpu_hang", log1)
            for sub in ("mesa_shader_cache_sf", "VKD3D_shader_cache", "DXVK_state_cache", "AMDv1"):
                self.assertFalse((sc_root / sub).exists(), f"{sub} should be purged on GPU hang")
            for amd_sub in ("D3DSCache", "AMD/VkCache"):
                self.assertFalse((local_appdata / amd_sub).exists(), f"{amd_sub} should be purged on GPU hang")
            calls = steam_log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(calls[-2:], ["steam://forceinputappid/413080", "steam://forceinputappid/0"], calls)

            # Crash 2: 600s session with fresh compatdata CrashReport.xml / FHC20 and no journal access -> Stage 3 escalation
            (sc_root / "AMDv1").mkdir(parents=True)
            res2 = subprocess.run(
                [str(RUN), str(crash_cmd)],
                env={
                    **env,
                    "SAP_FORCE_LAUNCH_DURATION": "600",
                    "SAP_SKIP_JOURNAL_CHECK": "1",
                    "SAP_SKIP_COREDUMP_CHECK": "1",
                    "SAP_CRASH_LOG_FILE": str(fhc20_log),
                    "WRITE_CRASH_XML": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res2.returncode, 5)
            state2 = (state_dir / "recovery-2483190.state").read_text(encoding="utf-8")
            self.assertIn("RECOVERY_STAGE=3", state2)
            self.assertIn("RECOVERY_MODE=SAFE_BASELINE", state2)
            self.assertIn("LAST_CRASH_REASON=log_signature", state2)
            self.assertFalse((sc_root / "AMDv1").exists())

            # Also verify compatdata CrashReport.xml alone triggers log_signature without SAP_CRASH_LOG_FILE
            (state_dir / "recovery-2483190.state").unlink()
            (profile_dir / "2483190.env").unlink()
            res_xml = subprocess.run(
                [str(RUN), str(crash_cmd)],
                env={
                    **env,
                    "SAP_FORCE_LAUNCH_DURATION": "600",
                    "SAP_SKIP_JOURNAL_CHECK": "1",
                    "SAP_SKIP_COREDUMP_CHECK": "1",
                    "WRITE_CRASH_XML": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_xml.returncode, 5)
            self.assertIn("LAST_CRASH_REASON=log_signature", (state_dir / "recovery-2483190.state").read_text(encoding="utf-8"))

            # Reset restores clean Stage 0 FH6 SafeDX12 + Wayland + FSR4 launch parameters
            res_reset = subprocess.run([str(RUN), "--reset", "2483190"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_reset.returncode, 0, res_reset.stderr)
            self.assertFalse((state_dir / "recovery-2483190.state").exists())
            res_dry = subprocess.run([str(RUN), "--dry-run", "2483190"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertNotIn("Recovery state:", res_dry.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1", res_dry.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1", res_dry.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", res_dry.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_dry.stdout)
            self.assertNotRegex(res_dry.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")

    def test_rdr1_2668510_and_rdr2_1174180_launch_and_prefix_healing(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            usb_sc = home / "usb-sc" / "1-1"
            usb_sc.mkdir(parents=True)
            (usb_sc / "idVendor").write_text("28de\n", encoding="utf-8")
            (usb_sc / "idProduct").write_text("1304\n", encoding="utf-8")

            steamapps = home / ".local/share/Steam/steamapps"
            rdr1_dir = steamapps / "common/Red Dead Redemption"
            rdr1_dir.mkdir(parents=True)
            (rdr1_dir / "PlayRDR.exe").touch()
            (rdr1_dir / "nvngx_dlss.dll").touch()
            (rdr1_dir / "sl.interposer.dll").touch()
            (steamapps / "appmanifest_2668510.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"2668510"\n\t"name"\t\t"Red Dead Redemption"\n\t"installdir"\t\t"Red Dead Redemption"\n}\n',
                encoding="utf-8",
            )

            rdr2_dir = steamapps / "common/Red Dead Redemption 2"
            rdr2_dir.mkdir(parents=True)
            (rdr2_dir / "RDR2.exe").touch()
            (rdr2_dir / "nvngx_dlss.dll").touch()
            (steamapps / "appmanifest_1174180.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"1174180"\n\t"name"\t\t"Red Dead Redemption 2"\n\t"installdir"\t\t"Red Dead Redemption 2"\n}\n',
                encoding="utf-8",
            )

            profile_dir = home / ".config/steam-auto-profiler/profiles"
            profile_dir.mkdir(parents=True)
            for appid in ("2668510", "1174180"):
                (profile_dir / f"{appid}.env").write_text(
                    "USE_BLEEDING_EDGE=1\nUSE_OPTISCALER=1\nUSE_KEEP_OVERLAY=1\nUSE_XWAYLAND=0\nUSE_SAFEDX12=0\n",
                    encoding="utf-8",
                )

            env = os.environ.copy()
            for k in (
                "VKD3D_CONFIG", "VKD3D_FEATURE_LEVEL", "VKD3D_SHADER_MODEL",
                "PROTON_USE_WOW64", "PROTON_USE_OPTISCALER", "PROTON_VKD3D_LOWLATENCY",
                "PROTON_ENABLE_WAYLAND", "PROTON_USE_WAYLAND", "PROTON_FSR4_UPGRADE",
                "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG",
                "KEEP_OVERLAY", "USE_KEEP_OVERLAY", "NO_OVERLAY", "USE_NO_OVERLAY",
                "BLEEDING_EDGE", "USE_BLEEDING_EDGE", "OPTISCALER", "USE_OPTISCALER",
                "SAFEDX12", "USE_SAFEDX12", "XWAYLAND", "USE_XWAYLAND",
            ):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local/share"),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(home / "usb-sc"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "LD_PRELOAD": "/tmp/mock_steam_overlay.so",
                "ENABLE_VK_LAYER_VALVE_steam_overlay_1": "1",
            })

            for appid, expected_vkd3d, expected_exe in (
                ("2668510", "VKD3D_CONFIG=no_descriptor_heap,no_upload_hvv,dxr12\n", "RDR.exe"),
                ("1174180", "VKD3D_CONFIG=no_descriptor_heap,dxr12\n", "RDR2.exe"),
            ):
                res = subprocess.run(
                    [str(RUN), "--dry-run", appid],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn("PROTON_ENABLE_WAYLAND=0", res.stdout)
                self.assertIn("PROTON_USE_WAYLAND=0", res.stdout)
                self.assertIn("PROTON_USE_OPTISCALER=1", res.stdout)
                self.assertIn("PROTON_OPTISCALER_NAME=dbghelp.dll", res.stdout)
                self.assertIn(
                    f"PROTON_OPTISCALER_CONFIG=ProcessFilter.TargetProcessName={expected_exe};Log.LogToFile=false",
                    res.stdout,
                )
                self.assertIn("PROTON_USE_WOW64=0", res.stdout)
                self.assertIn("PROTON_VKD3D_LOWLATENCY=0", res.stdout)
                self.assertIn("PROTON_FSR4_UPGRADE=1", res.stdout)
                self.assertIn("DISABLE_VK_LAYER_VALVE_steam_overlay_1=1", res.stdout)
                self.assertIn("LD_PRELOAD=\n", res.stdout)
                self.assertIn(expected_vkd3d, res.stdout)
                self.assertIn("fsr4", res.stdout)
                self.assertNotIn("ENABLE_VK_LAYER_VALVE_steam_overlay_1=", res.stdout)
                self.assertNotRegex(res.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
                self.assertNotIn("vkd3dbindlesstb", res.stdout)
                self.assertNotIn("vkd3dlowlatency", res.stdout)

            # Live prefix self-healing with USE_OPTISCALER=1:
            # preserves OptiScaler/fakenvapi, removes stale dxgi.dll proxy, isolates OptiScaler.ini
            # from Launcher.exe/SocialClubHelper.exe, and restores missing VC++ 140 DLLs
            compat_2668510 = steamapps / "compatdata/2668510"
            sys32 = compat_2668510 / "pfx/drive_c/windows/system32"
            umu_dir = sys32 / "umu"
            umu_dir.mkdir(parents=True)
            for fname in ("OptiScaler.dll", "dxgi.dll", "fakenvapi.dll"):
                (umu_dir / fname).write_text("present", encoding="utf-8")
            (umu_dir / "OptiScaler.ini").write_text(
                "[Init]\nExecutableName=Launcher.exe\n\n"
                "[ProcessFilter]\nTargetProcessName=auto\nProcessExclusionList=crashpad_handler.exe\n\n"
                "[Log]\nLogToFile=true\nOpenConsole=true\n",
                encoding="utf-8",
            )
            (compat_2668510 / "upscaler_files").write_text(
                json.dumps({"opti_files": {"a": 1}, "nvsl_files": {"b": 2}, "dlss_files": {"c": 3}}),
                encoding="utf-8",
            )
            mock_wine64 = steamapps / "common/Proton-Mock/files/lib/wine/x86_64-windows"
            mock_wine64.mkdir(parents=True)
            for dll in ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"):
                (mock_wine64 / dll).write_bytes(b"MZ_MOCK_" + dll.encode("ascii"))

            probe = home / "probe.sh"
            probe.write_text("#!/usr/bin/env bash\nprintf 'ARGS:%s\\n' \"$*\"\n", encoding="utf-8")
            probe.chmod(0o755)
            run_env = {**env, "SteamAppId": "2668510", "SAP_CRASH_THRESHOLD_SEC": "0"}
            res_exec = subprocess.run(
                [str(RUN), str(probe)],
                env=run_env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_exec.returncode, 0, res_exec.stderr)
            self.assertIn("--in-process-gpu", res_exec.stdout)
            self.assertTrue((umu_dir / "OptiScaler.dll").exists())
            self.assertTrue((umu_dir / "fakenvapi.dll").exists())
            self.assertFalse((umu_dir / "dxgi.dll").exists())
            ini_text = (umu_dir / "OptiScaler.ini").read_text(encoding="utf-8")
            self.assertIn("TargetProcessName=RDR.exe", ini_text)
            self.assertIn("ExecutableName=RDR.exe", ini_text)
            self.assertIn("Launcher.exe", ini_text)
            self.assertIn("SocialClubHelper.exe", ini_text)
            self.assertIn("LogToFile=false", ini_text)
            self.assertIn("OpenConsole=false", ini_text)
            upscaler_data = json.loads((compat_2668510 / "upscaler_files").read_text(encoding="utf-8"))
            self.assertIn("opti_files", upscaler_data)
            self.assertIn("nvsl_files", upscaler_data)
            self.assertIn("dlss_files", upscaler_data)
            for dll in ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"):
                self.assertTrue((sys32 / dll).is_file(), f"{dll} must be restored")

            # Explicit opt-out (OPTISCALER=0) still purges stale OptiScaler/fakenvapi cleanly
            res_optout = subprocess.run(
                [str(RUN), str(probe)],
                env={**run_env, "OPTISCALER": "0"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_optout.returncode, 0, res_optout.stderr)
            self.assertFalse((umu_dir / "OptiScaler.dll").exists())
            self.assertFalse((umu_dir / "fakenvapi.dll").exists())
            upscaler_data_after = json.loads((compat_2668510 / "upscaler_files").read_text(encoding="utf-8"))
            self.assertNotIn("opti_files", upscaler_data_after)
            self.assertNotIn("nvsl_files", upscaler_data_after)
            self.assertIn("dlss_files", upscaler_data_after)

    def test_phase5_steam_stripped_path_polluted_env_spaces_inline_args_and_no_double_wrap(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            home.mkdir()
            mock_bin = root / "mock-bin"
            mock_bin.mkdir()
            gp_log = root / "gp.log"
            game_dir = root / "Game Dir With Spaces"
            game_dir.mkdir()
            target_exe = game_dir / "My Game Launcher.sh"
            target_exe.write_text(
                "#!/usr/bin/env bash\n"
                "echo \"ARGV:$*\"\n"
                "echo \"PYHOME:${PYTHONHOME:-UNSET}\"\n"
                "echo \"PYPATH:${PYTHONPATH:-UNSET}\"\n"
                "exit 42\n",
                encoding="utf-8",
            )
            target_exe.chmod(0o755)
            gp = mock_bin / "game-performance"
            gp.write_text(
                "#!/usr/bin/env bash\n"
                f"echo \"GP_CALL:$#:$1\" >> \"{gp_log}\"\n"
                "exec \"$@\"\n",
                encoding="utf-8",
            )
            gp.chmod(0o755)

            env = {
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "PATH": f"{mock_bin}:/usr/bin:/bin",
                "LD_LIBRARY_PATH": "/nonexistent/steamrt/lib:/nonexistent/steamrt/usr/lib",
                "LD_PRELOAD": "/tmp/mock_missing_overlay.so",
                "PYTHONHOME": "/tmp/broken_pythonhome",
                "PYTHONPATH": "/tmp/broken_pythonpath",
                "WAYLAND_DISPLAY": "wayland-1",
            }
            res = subprocess.run(
                [
                    str(RUN),
                    "GAMEID=361420",
                    "GAME_PERFORMANCE=1",
                    str(target_exe),
                    "--windowed",
                    "-arg with spaces",
                ],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 42)
            self.assertIn("ARGV:--windowed -arg with spaces", res.stdout)
            self.assertIn("PYHOME:UNSET", res.stdout)
            self.assertIn("PYPATH:UNSET", res.stdout)
            gp_calls = gp_log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(gp_calls), 1)
            self.assertIn(str(target_exe), gp_calls[0])

            # Ensure explicit game-performance prefix in command is NOT double-wrapped
            gp_log.unlink()
            res2 = subprocess.run(
                [str(RUN), "GAMEID=361420", str(gp), str(target_exe), "--ok"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res2.returncode, 42)
            self.assertEqual(len(gp_log.read_text(encoding="utf-8").splitlines()), 1)

    def test_phase5_native_vs_proton_flavors_and_4layer_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            cfg_dir = home / ".config" / "steam-auto-profiler"
            prof_dir = cfg_dir / "profiles"
            prof_dir.mkdir(parents=True)
            rdna4_drm = self._make_mock_drm(root / "rdna4", "0x1002", "0x7550")
            env = {
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "WAYLAND_DISPLAY": "wayland-1",
                "SAP_DRM_DIR": str(rdna4_drm),
            }

            # Native Linux binary: strips all Proton/Wine/DXVK/VKD3D/WAYLANDDRV variables
            res_native = subprocess.run(
                [str(RUN), "--dry-run", "361420", "--", "/games/native/game.x86_64"],
                env={
                    **env,
                    "WAYLANDDRV_SHORTCUT_INHIBIT": "0",
                    "WAYLANDDRV_RAWINPUT": "1",
                    "WINE_FOO": "1",
                },
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_native.returncode, 0, res_native.stderr)
            self.assertIn("Runtime target: native\n", res_native.stdout)
            self.assertIn("Proton flavor: native\n", res_native.stdout)
            self.assertNotIn("PROTON_ENABLE_WAYLAND=", res_native.stdout)
            self.assertNotIn("DXVK_HDR=", res_native.stdout)
            self.assertNotIn("VKD3D_CONFIG=", res_native.stdout)
            exported_section = res_native.stdout.split("Exported launch variables:\n", 1)[-1]
            for line in exported_section.splitlines():
                self.assertFalse(
                    line.startswith(("PROTON_", "WINE_", "WAYLANDDRV_", "DXVK_", "VKD3D_")),
                    f"Unexpected leaked native launch var: {line}",
                )

            # Proton-CachyOS-SLR vs Valve Proton Experimental
            res_slr = subprocess.run(
                [str(RUN), "--dry-run", "361420", "--", "/usr/share/steam/compatibilitytools.d/proton-cachyos-slr/proton", "waitforexitandrun", "/g/game.exe"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_slr.returncode, 0, res_slr.stderr)
            self.assertIn("Proton flavor: proton-cachyos-slr\n", res_slr.stdout)
            self.assertIn("PROTON_ADD_CONFIG=", res_slr.stdout)
            self.assertNotIn("PROTON_ENABLE_MEDIACONV=", res_slr.stdout)

            res_valve = subprocess.run(
                [str(RUN), "--dry-run", "361420", "--", "/home/.local/share/Steam/steamapps/common/Proton - Experimental/proton", "waitforexitandrun", "/g/game.exe"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_valve.returncode, 0, res_valve.stderr)
            self.assertIn("Proton flavor: valve-proton\n", res_valve.stdout)
            self.assertNotIn("PROTON_ADD_CONFIG=", res_valve.stdout)
            self.assertNotIn("PROTON_ENABLE_MEDIACONV=", res_valve.stdout)

            # 4-layer precedence: Launch Options > profile > global config.env > smart defaults
            (cfg_dir / "config.env").write_text("USE_XWAYLAND=1\nUSE_GAME_PERFORMANCE=0\n", encoding="utf-8")
            res_global = subprocess.run([str(RUN), "--dry-run", "361420"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_global.returncode, 0, res_global.stderr)
            self.assertIn("Profile source: global\n", res_global.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_global.stdout)
            self.assertIn("game-performance: 0\n", res_global.stdout)

            (prof_dir / "361420.env").write_text("USE_XWAYLAND=0\n", encoding="utf-8")
            res_prof = subprocess.run([str(RUN), "--dry-run", "361420"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_prof.returncode, 0, res_prof.stderr)
            self.assertIn("Profile source: profile\n", res_prof.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1\n", res_prof.stdout)

            res_caller = subprocess.run(
                [str(RUN), "--dry-run", "GAMEID=361420", "XWAYLAND=1", "GAME_PERFORMANCE=1"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_caller.returncode, 0, res_caller.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_caller.stdout)
            self.assertIn("game-performance: 1\n", res_caller.stdout)

    def test_phase5_anticheat_command_detection_guardrail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            home.mkdir()
            env = {
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "WAYLAND_DISPLAY": "wayland-1",
                "DXVK_ASYNC": "1",
                "PROTON_DXVK_GPLASYNC": "1",
                "BLEEDING_EDGE": "1",
                "OPTISCALER": "1",
                "MLFG": "1",
            }
            res = subprocess.run(
                [
                    str(RUN),
                    "--dry-run",
                    "998877",
                    "--",
                    "/path/proton",
                    "waitforexitandrun",
                    "/games/Unknown/EasyAntiCheat/start_protected_game.exe",
                ],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Class: competitive-anticheat\n", res.stdout)
            self.assertIn("Anti-cheat: 1\n", res.stdout)
            self.assertIn("DXVK_ASYNC=0\n", res.stdout)
            self.assertIn("PROTON_DXVK_GPLASYNC=0\n", res.stdout)
            self.assertIn("PROTON_USE_OPTISCALER=0\n", res.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0\n", res.stdout)
            self.assertNotIn("PROTON_USE_WOW64=1\n", res.stdout)
            self.assertIn("Guard: anti-cheat", res.stdout)

    def test_mediaconv_discord_cache_ffx4_and_slr_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            empty_rt = home / "rt-empty"
            empty_rt.mkdir()
            sock_rt = home / "rt-sock"
            sock_rt.mkdir()
            env = os.environ.copy()
            for key in (
                "RADV_PERFTEST", "RADV_EXPERIMENTAL", "VKD3D_CONFIG",
                "PROTON_ENABLE_MEDIACONV", "PROTON_MEDIA_FORCE_GST",
                "PROTON_DISCORD_BRIDGE", "SAP_DISCORD_IPC", "SAP_DISCORD_PROC_CHECK",
                "MESA_SHADER_CACHE_MAX_SIZE", "PROTON_FFX4_UPGRADE", "PROTON_FSR4_UPGRADE",
                "BLEEDING_EDGE", "USE_BLEEDING_EDGE", "CONSERVATIVE", "XWAYLAND", "SAFEDX12",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "XDG_RUNTIME_DIR": str(empty_rt),
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_DISCORD_PROC_CHECK": "0",
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            # Explicit PROTON_ENABLE_MEDIACONV=1 is preserved only when caller-explicit
            res_mc = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "PROTON_ENABLE_MEDIACONV": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_mc.returncode, 0, res_mc.stderr)
            self.assertIn("PROTON_ENABLE_MEDIACONV=1\n", res_mc.stdout)
            self.assertIn("mediaconv", res_mc.stdout)

            # SAP_DISCORD_IPC=0 disables PROTON_DISCORD_BRIDGE; MESA cache defaults to 16G when unset; FFX4 enabled on RDNA4
            res_default = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "SAP_DISCORD_IPC": "0"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_default.returncode, 0, res_default.stderr)
            self.assertNotIn("PROTON_DISCORD_BRIDGE=", res_default.stdout)
            self.assertIn("MESA_SHADER_CACHE_MAX_SIZE=16G\n", res_default.stdout)
            self.assertIn("PROTON_FFX4_UPGRADE=1\n", res_default.stdout)

            # Inherited 100G MESA cache is never downgraded; empty runtime dir with proc check disabled leaves Discord bridge off
            res_100g = subprocess.run(
                [str(RUN), "--dry-run", "361420"],
                env={**env, "MESA_SHADER_CACHE_MAX_SIZE": "100G"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_100g.returncode, 0, res_100g.stderr)
            self.assertIn("MESA_SHADER_CACHE_MAX_SIZE=100G\n", res_100g.stdout)
            self.assertNotIn("PROTON_DISCORD_BRIDGE=", res_100g.stdout)

            # Live UNIX socket discord-ipc-0 enables PROTON_DISCORD_BRIDGE=1 dynamically
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                srv.bind(str(sock_rt / "discord-ipc-0"))
                srv.listen(1)
                res_ipc = subprocess.run(
                    [str(RUN), "--dry-run", "361420"],
                    env={**env, "XDG_RUNTIME_DIR": str(sock_rt)},
                    text=True, capture_output=True, check=False,
                )
            finally:
                srv.close()
            self.assertEqual(res_ipc.returncode, 0, res_ipc.stderr)
            self.assertIn("PROTON_DISCORD_BRIDGE=1\n", res_ipc.stdout)
            self.assertIn("Discord bridge: enabled (Discord IPC client detected)\n", res_ipc.stdout)

            # Sibling version metadata distinguishes SLR vs native under custom folder names
            slr_dir = home / "Proton-CachyOS Latest"
            slr_dir.mkdir()
            (slr_dir / "version").write_text("1 cachyos-11.0-20261015-slr\n", encoding="utf-8")
            (slr_dir / "proton").write_text("#!/bin/sh\n", encoding="utf-8")
            res_slr_meta = subprocess.run(
                [str(RUN), "--dry-run", "361420", "--", str(slr_dir / "proton"), "waitforexitandrun", "/g/game.exe"],
                env=env,
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_slr_meta.returncode, 0, res_slr_meta.stderr)
            self.assertIn("Proton flavor: proton-cachyos-slr\n", res_slr_meta.stdout)

            nat_dir = home / "Proton-CachyOS NativeCustom"
            nat_dir.mkdir()
            (nat_dir / "version").write_text("1 cachyos-11.0-20261015-native\n", encoding="utf-8")
            (nat_dir / "proton").write_text("#!/bin/sh\n", encoding="utf-8")
            res_nat_meta = subprocess.run(
                [str(RUN), "--dry-run", "361420", "--", str(nat_dir / "proton"), "waitforexitandrun", "/g/game.exe"],
                env=env,
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_nat_meta.returncode, 0, res_nat_meta.stderr)
            self.assertIn("Proton flavor: proton-cachyos\n", res_nat_meta.stdout)

            # Known anti-cheat AppID prints explicit Guard line
            res_hunt = subprocess.run(
                [str(RUN), "--dry-run", "594650"],
                env=env,
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_hunt.returncode, 0, res_hunt.stderr)
            self.assertIn("Guard: anti-cheat", res_hunt.stdout)

    def test_hunt_594650_eac_valve_proton_guardrails_and_openvr_xrizer_isolation(self):
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            rdna4_drm = home / "drm-rdna4"
            dev = rdna4_drm / "card0" / "device"
            dev.mkdir(parents=True)
            (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dev / "device").write_text("0x7550\n", encoding="utf-8")
            (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            empty_rt = home / "rt-empty"
            empty_rt.mkdir()

            envd = home / ".config" / "environment.d"
            envd.mkdir(parents=True)
            (envd / "gaming.conf").write_text(
                "PROTON_ENABLE_WAYLAND=1\n"
                "PROTON_DISCORD_BRIDGE=1\n"
                "SDL_VIDEODRIVER=wayland,x11\n"
                "SDL_VIDEO_DRIVER=wayland,x11\n",
                encoding="utf-8",
            )

            # Simulate global OpenVR pointing to /opt/xrizer and stale prefix vrpath
            openvr_cfg = home / ".config" / "openvr"
            openvr_cfg.mkdir(parents=True)
            (openvr_cfg / "openvrpaths.vrpath").write_text(
                '{"runtime": ["/opt/xrizer"], "version": 1}\n',
                encoding="utf-8",
            )
            compat_594650 = home / ".local" / "share" / "Steam" / "steamapps" / "compatdata" / "594650"
            stale_vrpath = (
                compat_594650
                / "pfx"
                / "drive_c"
                / "users"
                / "steamuser"
                / "AppData"
                / "Local"
                / "openvr"
                / "openvrpaths.vrpath"
            )
            stale_vrpath.parent.mkdir(parents=True)
            stale_vrpath.write_text('{"runtime": ["C:\\\\vrclient"], "version": 1}\n', encoding="utf-8")

            # Fake Valve Proton Experimental
            proton_dir = home / "Proton - Experimental"
            proton_dir.mkdir()
            (proton_dir / "version").write_text("1765542000 experimental-11.0-20261212\n", encoding="utf-8")
            probe_out = home / "probe_env.json"
            proton_bin = proton_dir / "proton"
            proton_bin.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, pathlib, sys\n"
                f"pathlib.Path({str(probe_out)!r}).write_text(json.dumps(dict(os.environ)), encoding='utf-8')\n"
                "sys.exit(0)\n",
                encoding="utf-8",
            )
            proton_bin.chmod(0o755)

            env = os.environ.copy()
            for key in (
                "PROTON_ENABLE_WAYLAND", "PROTON_USE_WAYLAND", "PROTON_DISCORD_BRIDGE",
                "PROTON_ENABLE_MEDIACONV", "PROTON_DXVK_GPLASYNC", "PROTON_DXVK_LLASYNC",
                "PROTON_DXVK_SAREK", "PROTON_DXVK_LOWLATENCY", "PROTON_VKD3D_LOWLATENCY",
                "PROTON_USE_OPTISCALER", "RADV_EXPERIMENTAL", "VKD3D_CONFIG",
                "SDL_VIDEODRIVER", "SDL_VIDEO_DRIVER", "XWAYLAND", "USE_XWAYLAND",
                "XR_RUNTIME_JSON", "VR_OVERRIDE", "VR_PATHREG_OVERRIDE", "PROTON_VR_RUNTIME",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "XDG_RUNTIME_DIR": str(empty_rt),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "GAME_PERFORMANCE": "0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_DISCORD_PROC_CHECK": "0",
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "PROTON_ENABLE_WAYLAND": "1",
                "PROTON_DISCORD_BRIDGE": "1",
                "SDL_VIDEODRIVER": "wayland,x11",
                "SDL_VIDEO_DRIVER": "wayland,x11",
                "XR_RUNTIME_JSON": "/opt/wivrn/openxr.json",
                "VR_OVERRIDE": "/opt/xrizer",
                "PROTON_VR_RUNTIME": "/opt/xrizer",
                "RADV_EXPERIMENTAL": "video_decode_av1",
                "PROTON_ENABLE_MEDIACONV": "1",
                "PROTON_DXVK_GPLASYNC": "1",
                "VKD3D_CONFIG": "descriptor_heap,dxr12",
            })

            res_dry = subprocess.run(
                [str(RUN), "--dry-run", "594650", "--", str(proton_bin), "waitforexitandrun", "/games/hunt.exe"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("Proton flavor: valve-proton\n", res_dry.stdout)
            self.assertIn("Anti-cheat: 1\n", res_dry.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_dry.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11\n", res_dry.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11\n", res_dry.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_dry.stdout)
            for forbidden in (
                "PROTON_DXVK_LOWLATENCY=",
                "PROTON_VKD3D_LOWLATENCY=",
                "VKD3D_LOW_LATENCY_OFFSET=",
                "PROTON_DXVK_GPLASYNC=",
                "PROTON_DXVK_LLASYNC=",
                "PROTON_DXVK_SAREK=",
                "PROTON_USE_OPTISCALER=",
                "PROTON_DISCORD_BRIDGE=",
                "PROTON_ENABLE_MEDIACONV=",
                "PROTON_USE_WAYLAND=",
                "RADV_EXPERIMENTAL=",
                "PROTON_ADD_CONFIG=",
                "STEAM_COMPAT_CONFIG=",
                "XR_RUNTIME_JSON=",
                "VR_OVERRIDE=",
                "PROTON_VR_RUNTIME=",
            ):
                self.assertNotIn(forbidden, res_dry.stdout, f"Unexpected {forbidden} in Hunt Valve Proton dry-run")

            # Live exec probe: verifies VR_PATHREG_OVERRIDE="" isolation & stale prefix vrpath cleanup
            live_env = {
                **env,
                "SteamAppId": "594650",
                "STEAM_COMPAT_DATA_PATH": str(compat_594650),
                "NETOPT": "0",
            }
            res_live = subprocess.run(
                [str(RUN), str(proton_bin), "waitforexitandrun", "/games/hunt.exe"],
                env=live_env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_live.returncode, 0, res_live.stderr)
            self.assertTrue(probe_out.exists(), "Proton probe did not execute")
            dumped = json.loads(probe_out.read_text(encoding="utf-8"))
            self.assertNotIn("XR_RUNTIME_JSON", dumped)
            self.assertNotIn("VR_OVERRIDE", dumped)
            self.assertNotIn("PROTON_VR_RUNTIME", dumped)
            self.assertEqual(dumped.get("VR_PATHREG_OVERRIDE"), "")
            self.assertFalse(stale_vrpath.exists(), "Stale prefix openvrpaths.vrpath should be removed for non-VR launch")

    def test_ambient_envd_inherited_session_precedence_and_recovery_override(self):
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            rdna4_drm = home / "drm-rdna4"
            dev = rdna4_drm / "card0" / "device"
            dev.mkdir(parents=True)
            (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dev / "device").write_text("0x7550\n", encoding="utf-8")
            (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

            # Fake Steam Controller 2026 dongle
            usb_dir = home / "usb-sc26"
            sc_dev = usb_dir / "1-1"
            sc_dev.mkdir(parents=True)
            (sc_dev / "idVendor").write_text("28de\n", encoding="utf-8")
            (sc_dev / "idProduct").write_text("1304\n", encoding="utf-8")

            envd = home / ".config" / "environment.d"
            envd.mkdir(parents=True)
            (envd / "gaming.conf").write_text(
                "PROTON_ENABLE_WAYLAND=1\n"
                "PROTON_DISCORD_BRIDGE=1\n"
                "SDL_VIDEODRIVER=wayland,x11\n"
                "SDL_VIDEO_DRIVER=wayland,x11\n",
                encoding="utf-8",
            )

            profiles = home / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True)
            (profiles / "2073850.env").write_text("USE_XWAYLAND=1\n", encoding="utf-8")

            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            state_dir.mkdir(parents=True)
            rec_file = state_dir / "recovery-998801.state"

            env = os.environ.copy()
            for key in (
                "XWAYLAND", "USE_XWAYLAND", "SAFE_BASELINE", "USE_SAFE_BASELINE",
                "CONSERVATIVE", "USE_CONSERVATIVE", "PROTON_USE_WAYLAND",
                "PROTON_ENABLE_WAYLAND", "PROTON_DISCORD_BRIDGE",
                "SDL_VIDEODRIVER", "SDL_VIDEO_DRIVER",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(usb_dir),
                "SAP_DISCORD_PROC_CHECK": "0",
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                # Inherited ambient session values matching gaming.conf
                "PROTON_ENABLE_WAYLAND": "1",
                "PROTON_DISCORD_BRIDGE": "1",
                "SDL_VIDEODRIVER": "wayland,x11",
                "SDL_VIDEO_DRIVER": "wayland,x11",
            })

            # Per-game USE_XWAYLAND=1 must beat inherited ambient PROTON_ENABLE_WAYLAND=1
            res_prof = subprocess.run(
                [str(RUN), "--dry-run", "2073850"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_prof.returncode, 0, res_prof.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_prof.stdout)
            self.assertNotIn("PROTON_USE_WAYLAND=1\n", res_prof.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11\n", res_prof.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11\n", res_prof.stdout)
            self.assertIn("Steam Controller 2026: xwayland (28de:1304)\n", res_prof.stdout)

            # Recovery Stage 2 must beat inherited ambient PROTON_ENABLE_WAYLAND=1 even without a .env profile
            rec_file.write_text(
                "RECOVERY_STAGE=2\nRECOVERY_MODE=CONSERVATIVE_XWAYLAND\nCONSECUTIVE_CRASHES=2\n",
                encoding="utf-8",
            )
            res_stg2 = subprocess.run(
                [str(RUN), "--dry-run", "998801"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_stg2.returncode, 0, res_stg2.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_stg2.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11\n", res_stg2.stdout)

            # Recovery Stage 3 must force SAFE_BASELINE (XWayland + FSR4=0) even without a .env profile
            rec_file.write_text(
                "RECOVERY_STAGE=3\nRECOVERY_MODE=SAFE_BASELINE\nCONSECUTIVE_CRASHES=3\n",
                encoding="utf-8",
            )
            res_stg3 = subprocess.run(
                [str(RUN), "--dry-run", "998801"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_stg3.returncode, 0, res_stg3.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_stg3.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=0\n", res_stg3.stdout)

    def test_sdl_videodriver_token_deduplication(self):
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = os.environ.copy()
            for key in ("XWAYLAND", "USE_XWAYLAND", "PROTON_ENABLE_WAYLAND", "PROTON_USE_WAYLAND"):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SDL_VIDEODRIVER": "wayland,x11,x11,windows",
                "SDL_VIDEO_DRIVER": "wayland,x11,x11,windows",
            })

            res_wl = subprocess.run(
                [str(RUN), "--dry-run", "998802"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_wl.returncode, 0, res_wl.stderr)
            self.assertIn("SDL_VIDEODRIVER=wayland,x11,windows\n", res_wl.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=wayland,x11,windows\n", res_wl.stdout)

            res_xw = subprocess.run(
                [str(RUN), "--dry-run", "998802"],
                env={**env, "XWAYLAND": "1"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_xw.returncode, 0, res_xw.stderr)
            self.assertIn("SDL_VIDEODRIVER=x11\n", res_xw.stdout)
            self.assertIn("SDL_VIDEO_DRIVER=x11\n", res_xw.stdout)

    def test_fail_open_helpers_stripped_path_polluted_ld_and_unwritable_state(self):
        import json
        import shutil
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            mock_bin = home / "bin"
            mock_bin.mkdir()
            # Copy steam-auto-run beside a failing steam-auto-detect to verify fail-open detection
            local_run = mock_bin / "steam-auto-run"
            shutil.copy2(RUN, local_run)
            local_run.chmod(0o755)
            failing_detect = mock_bin / "steam-auto-detect"
            failing_detect.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            failing_detect.chmod(0o755)
            failing_ks = mock_bin / "kscreen-doctor"
            failing_ks.write_text("#!/bin/sh\nexit 134\n", encoding="utf-8")
            failing_ks.chmod(0o755)
            failing_sudo = mock_bin / "sudo"
            failing_sudo.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            failing_sudo.chmod(0o755)

            state_home = home / "readonly_state"
            state_home.mkdir()
            state_home.chmod(0o555)

            game_dir = home / "dir with spaces"
            game_dir.mkdir()
            probe_json = home / "target_probe.json"
            target_cmd = game_dir / "game script.sh"
            target_cmd.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, pathlib, sys\n"
                f"pathlib.Path({str(probe_json)!r}).write_text("
                "json.dumps({'argv': sys.argv[1:], 'ld': os.environ.get('LD_LIBRARY_PATH', '')}), encoding='utf-8')\n"
                "sys.exit(37)\n",
                encoding="utf-8",
            )
            target_cmd.chmod(0o755)

            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = {
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(state_home),
                "WAYLAND_DISPLAY": "wayland-0",
                "PATH": str(mock_bin),
                "LD_LIBRARY_PATH": "/fake/steamrt/lib",
                "LD_PRELOAD": "/nonexistent/fake_preload.so",
                "PYTHONHOME": "/nonexistent/pyhome",
                "PYTHONPATH": "/nonexistent/pypath",
                "NO_GUI": "1",
                "NETOPT": "1",
                "AUTO_HDR_SWITCH": "1",
                "GAME_PERFORMANCE": "0",
                "SteamAppId": "998803",
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SAP_DISCORD_PROC_CHECK": "0",
            }
            try:
                res = subprocess.run(
                    ["/usr/bin/bash", str(local_run), str(target_cmd), "arg one", "arg  two", "--flag=val with space"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 37, f"stderr={res.stderr}\nstdout={res.stdout}")
                self.assertTrue(probe_json.exists(), "Target command was not executed")
                data = json.loads(probe_json.read_text(encoding="utf-8"))
                self.assertEqual(data["argv"], ["arg one", "arg  two", "--flag=val with space"])
                self.assertEqual(data["ld"], "/fake/steamrt/lib")

                # Also verify completely stripped PATH="" still finds standard system tools and launches target
                env_empty_path = {**env, "PATH": ""}
                probe_json.unlink()
                res_empty = subprocess.run(
                    ["/usr/bin/bash", str(local_run), str(target_cmd), "stripped path arg"],
                    env=env_empty_path,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_empty.returncode, 37, f"stderr={res_empty.stderr}\nstdout={res_empty.stdout}")
                data2 = json.loads(probe_json.read_text(encoding="utf-8"))
                self.assertEqual(data2["argv"], ["stripped path arg"])
            finally:
                state_home.chmod(0o755)

    def test_sea_of_thieves_1172620_valve_proton_guardrails_and_doctor(self):
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            steam_dir = home / ".local" / "share" / "Steam"
            steamapps = steam_dir / "steamapps"
            game_dir = steamapps / "common" / "Sea of Thieves"
            (game_dir / "EasyAntiCheat").mkdir(parents=True)
            (game_dir / "Athena" / "Binaries" / "Win64").mkdir(parents=True)
            (game_dir / "SeaOfThieves.exe").touch()
            (game_dir / "Athena" / "Binaries" / "Win64" / "SoTGame.exe").touch()
            (game_dir / "EasyAntiCheat" / "Settings.json").write_text("{}", encoding="utf-8")
            (steamapps / "appmanifest_1172620.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"1172620"\n\t"name"\t\t"Sea of Thieves"\n\t"installdir"\t\t"Sea of Thieves"\n}\n',
                encoding="utf-8",
            )
            compat_dir = steam_dir / "compatibilitytools.d" / "Proton-CachyOS Latest"
            compat_dir.mkdir(parents=True)
            (compat_dir / "compatibilitytool.vdf").write_text(
                '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "Proton-CachyOS Latest"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            (compat_dir / "version").write_text("1792530497 cachyos-11.0-20261015-slr\n", encoding="utf-8")

            cfg_vdf = steam_dir / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True)
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                '\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"Proton-CachyOS Latest"\n\t\t\t\t\t}\n'
                '\t\t\t\t\t"594650"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton_experimental"\n\t\t\t\t\t}\n'
                '\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = os.environ.copy()
            for key in (
                "XWAYLAND", "USE_XWAYLAND", "BLEEDING_EDGE", "USE_BLEEDING_EDGE",
                "SAP_PROTON_FLAVOR", "PROTON_ENABLE_WAYLAND", "VKD3D_CONFIG",
                "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG", "PROTON_FSR4_UPGRADE",
                "PROTON_NATIVE_AGS", "PROTON_DISCORD_BRIDGE",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_USB_DIR": str(empty_usb),
                "SAP_STEAM_CONFIG_VDF": str(cfg_vdf),
                "SAP_STEAM_LIBRARIES": str(steam_dir),
                "SAP_COMPAT_TOOLS_DIRS": str(steam_dir / "compatibilitytools.d"),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SAP_DISCORD_IPC": "0",
                "SAP_DISCORD_PROC_CHECK": "0",
            })

            # 1) --doctor warns when 1172620 inherits pre-20261120 Proton-CachyOS Latest
            doc_old = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_old.returncode, 0, doc_old.stderr)
            self.assertIn("[WARN] Sea of Thieves (AppID 1172620) uses 'Proton-CachyOS Latest'", doc_old.stdout)
            self.assertIn("vkd3d-proton#3501", doc_old.stdout)

            # 2) --doctor passes [OK] when Proton-CachyOS Latest is updated >= 20261120
            (compat_dir / "version").write_text("1796000000 cachyos-11.0-20261203-slr\n", encoding="utf-8")
            doc_new_cachy = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_new_cachy.returncode, 0, doc_new_cachy.stderr)
            self.assertIn("[OK] Sea of Thieves (AppID 1172620) CompatToolMapping: Proton-CachyOS Latest", doc_new_cachy.stdout)

            # 3) Explicit proton_experimental mapping -> [OK] in --doctor and clean valve-proton --dry-run
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                '\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"Proton-CachyOS Latest"\n\t\t\t\t\t}\n'
                '\t\t\t\t\t"594650"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton_experimental"\n\t\t\t\t\t}\n'
                '\t\t\t\t\t"1172620"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton_experimental"\n\t\t\t\t\t}\n'
                '\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            doc_exp = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc_exp.returncode, 0, doc_exp.stderr)
            self.assertIn("[OK] Sea of Thieves (AppID 1172620) CompatToolMapping: proton_experimental", doc_exp.stdout)

            dry_env = {
                **env,
                "PROTON_ENABLE_WAYLAND": "1",
                "VKD3D_CONFIG": "descriptor_heap,dxr12",
                "PROTON_ADD_CONFIG": "vkd3dlowlatency,wow64",
                "XR_RUNTIME_JSON": "/tmp/fake_openxr.json",
            }
            probe_script = home / "probe_sot.py"
            probe_out = home / "probe_sot.json"
            probe_script.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, pathlib\n"
                f"pathlib.Path({str(probe_out)!r}).write_text(json.dumps(dict(os.environ)), encoding='utf-8')\n",
                encoding="utf-8",
            )
            probe_script.chmod(0o755)
            res_dry = subprocess.run(
                [str(RUN), "--dry-run", "1172620"],
                env=dry_env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("Proton flavor: valve-proton\n", res_dry.stdout)
            self.assertIn("Anti-cheat: 1\n", res_dry.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res_dry.stdout)
            self.assertIn("SDL_VIDEODRIVER=x11\n", res_dry.stdout)
            self.assertIn("VKD3D_CONFIG=no_descriptor_heap,dxr12\n", res_dry.stdout)
            self.assertNotRegex(res_dry.stdout, r"VKD3D_CONFIG=([^,\n]*,)*descriptor_heap(,|\n)")
            for dropped in (
                "PROTON_ADD_CONFIG=",
                "STEAM_COMPAT_CONFIG=",
                "PROTON_FSR4_UPGRADE=",
                "PROTON_NATIVE_AGS=",
                "PROTON_DISCORD_BRIDGE=",
            ):
                self.assertNotIn(dropped, res_dry.stdout)

            res_live = subprocess.run(
                [str(RUN), str(probe_script)],
                env={**dry_env, "SteamAppId": "1172620"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_live.returncode, 0, res_live.stderr)
            dumped = json.loads(probe_out.read_text(encoding="utf-8"))
            self.assertNotIn("XR_RUNTIME_JSON", dumped)
            self.assertEqual(dumped.get("VR_PATHREG_OVERRIDE"), "")

    def test_versioned_cachyos_slr_20261203_and_dangling_mapping_doctor_and_sot_nativeags(self):
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            steam_dir = home / ".local" / "share" / "Steam"
            steamapps = steam_dir / "steamapps"
            game_dir = steamapps / "common" / "Sea of Thieves"
            (game_dir / "EasyAntiCheat").mkdir(parents=True)
            (game_dir / "Athena" / "Binaries" / "Win64").mkdir(parents=True)
            (game_dir / "SeaOfThieves.exe").touch()
            (game_dir / "EasyAntiCheat" / "Settings.json").write_text("{}", encoding="utf-8")
            (steamapps / "appmanifest_1172620.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"1172620"\n\t"name"\t\t"Sea of Thieves"\n\t"installdir"\t\t"Sea of Thieves"\n}\n',
                encoding="utf-8",
            )
            (steamapps / "appmanifest_214490.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"214490"\n\t"name"\t\t"Alien: Isolation"\n\t"installdir"\t\t"Alien Isolation"\n}\n',
                encoding="utf-8",
            )

            compat_root = steam_dir / "compatibilitytools.d"
            slr_dir = compat_root / "proton-cachyos-11.0-20261203-slr-x86_64_v3"
            slr_dir.mkdir(parents=True)
            (slr_dir / "compatibilitytool.vdf").write_text(
                '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "proton-cachyos-11.0-20261203-slr-x86_64_v3"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            (slr_dir / "version").write_text("1797191723 cachyos-11.0-20261203-slr\n", encoding="utf-8")
            (slr_dir / "proton").write_text("#!/bin/sh\n", encoding="utf-8")

            cfg_vdf = steam_dir / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True)
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                '\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-11.0-20261203-slr-x86_64_v3"\n\t\t\t\t\t}\n'
                '\t\t\t\t\t"1172620"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-11.0-20261203-slr-x86_64_v3"\n\t\t\t\t\t}\n'
                '\t\t\t\t\t"214490"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"Proton-CachyOS Latest"\n\t\t\t\t\t}\n'
                '\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            env = os.environ.copy()
            for key in (
                "XWAYLAND", "USE_XWAYLAND", "BLEEDING_EDGE", "USE_BLEEDING_EDGE",
                "SAP_PROTON_FLAVOR", "PROTON_ENABLE_WAYLAND", "VKD3D_CONFIG",
                "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG", "PROTON_FSR4_UPGRADE",
                "PROTON_NATIVE_AGS", "PROTON_DISCORD_BRIDGE",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_USB_DIR": str(empty_usb),
                "SAP_STEAM_CONFIG_VDF": str(cfg_vdf),
                "SAP_STEAM_LIBRARIES": str(steam_dir),
                "SAP_COMPAT_TOOLS_DIRS": str(compat_root),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SAP_DISCORD_IPC": "0",
                "SAP_DISCORD_PROC_CHECK": "0",
            })

            doc = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc.returncode, 0, doc.stderr)
            self.assertIn(
                "[OK] Proton-CachyOS SLR is installed (recommended over native build for EAC/BattlEye): proton-cachyos-11.0-20261203-slr-x86_64_v3",
                doc.stdout,
            )
            self.assertIn(
                "[OK] Sea of Thieves (AppID 1172620) CompatToolMapping: proton-cachyos-11.0-20261203-slr-x86_64_v3 (1797191723 cachyos-11.0-20261203-slr)",
                doc.stdout,
            )
            self.assertIn("[WARN] Dangling Proton-CachyOS CompatToolMapping on installed app(s): 214490 (Proton-CachyOS Latest)", doc.stdout)

            dry = subprocess.run(
                [str(RUN), "--dry-run", "1172620", "--", str(slr_dir / "proton"), "waitforexitandrun", "/g/SeaOfThieves.exe"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertIn("Proton flavor: proton-cachyos-slr\n", dry.stdout)
            self.assertIn("PROTON_NATIVE_AGS=0\n", dry.stdout)
            for line in dry.stdout.splitlines():
                if line.startswith(("PROTON_ADD_CONFIG=", "STEAM_COMPAT_CONFIG=")):
                    tokens = line.split("=", 1)[1].split(",")
                    self.assertNotIn("nativeags", tokens)
                    self.assertNotIn("vkd3dlowlatency", tokens)
                    self.assertNotIn("vkd3dbindlesstb", tokens)

    def test_sigint_130_ignored_and_proton_home_log_vkd3d_crash_detected(self):
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            state_dir = home / ".local" / "state" / "steam-auto-profiler"
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SAP_SKIP_JOURNAL_CHECK": "1",
                "SAP_SKIP_COREDUMP_CHECK": "1",
                "SAP_SKIP_COMPATDATA_CRASH_CHECK": "1",
                "SAP_CRASH_THRESHOLD_SEC": "60",
                "SAP_FORCE_LAUNCH_DURATION": "4",
                "GAME_PERFORMANCE": "0",
            })

            # 1) Exit 130 (SIGINT) with no crash signature must NOT trigger recovery
            sigint_cmd = home / "sigint.sh"
            sigint_cmd.write_text("#!/bin/sh\nexit 130\n", encoding="utf-8")
            sigint_cmd.chmod(0o755)
            res_130 = subprocess.run(
                [str(RUN), str(sigint_cmd)],
                env={**env, "SteamAppId": "998810"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_130.returncode, 130)
            self.assertFalse((state_dir / "recovery-998810.state").exists())

            # 2) $HOME/steam-<appid>.log with vkd3d-proton#3501 signature triggers log_signature recovery even on exit 0
            vkd3d_cmd = home / "vkd3d_crash.sh"
            vkd3d_cmd.write_text(
                "#!/bin/sh\n"
                'printf "15663.082:0184:0214:err:vulkan:vkCreateGraphicsPipelines Exception 0xc0000005 in Unix call.\\n" > "$HOME/steam-998811.log"\n'
                "exit 0\n",
                encoding="utf-8",
            )
            vkd3d_cmd.chmod(0o755)
            res_vkd3d = subprocess.run(
                [str(RUN), str(vkd3d_cmd)],
                env={**env, "SteamAppId": "998811"},
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_vkd3d.returncode, 0)
            rec_file = state_dir / "recovery-998811.state"
            self.assertTrue(rec_file.is_file(), "Expected recovery state from steam-<appid>.log crash signature")
            self.assertIn("LAST_CRASH_REASON=log_signature", rec_file.read_text(encoding="utf-8"))

    def test_nightly_slr_toolmanifest_detection_and_20261203_features(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4-nightly", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steam_dir = home / ".local" / "share" / "Steam"
            (steam_dir / "steamapps").mkdir(parents=True)
            (steam_dir / "steamapps" / "appmanifest_1172620.acf").write_text(
                '"AppState"\n{\n  "appid" "1172620"\n  "name" "Sea of Thieves"\n  "installdir" "Sea of Thieves"\n}\n',
                encoding="utf-8",
            )
            sot_dir = steam_dir / "steamapps" / "common" / "Sea of Thieves"
            sot_dir.mkdir(parents=True)
            (sot_dir / "SeaOfThieves.exe").touch()

            compat_root = home / "compat-tools"
            nightly_dir = compat_root / "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"
            nightly_dir.mkdir(parents=True)
            (nightly_dir / "proton").write_text("#!/bin/sh\n", encoding="utf-8")
            (nightly_dir / "proton").chmod(0o755)
            (nightly_dir / "version").write_text("1797250000 cachyos-11.0-20261204-base-5-g950d9d16\n", encoding="utf-8")
            (nightly_dir / "compatibilitytool.vdf").write_text(
                '"compatibilitytools"\n{\n  "compat_tools"\n  {\n'
                '    "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n    {\n      "install_path" "."\n    }\n'
                "  }\n}\n",
                encoding="utf-8",
            )
            (nightly_dir / "toolmanifest.vdf").write_text(
                '"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n  "require_tool_appid" "4183110"\n}\n',
                encoding="utf-8",
            )

            cfg_vdf = steam_dir / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
                '        "CompatToolMapping"\n        {\n          "1172620"\n          {\n'
                '            "name" "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n'
                '          }\n        }\n      }\n    }\n  }\n}\n',
                encoding="utf-8",
            )

            profiles = home / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            (profiles / "999200.env").write_text(
                "PROTON_SPATIAL_SOUND=1\nPROTON_FSR4_UPGRADE=/tmp/amdxcffx64.dll\nPROTON_FSR4_MODEL=fp8\nFSR4_MODEL=fp8\n",
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in (
                "SAP_PROTON_FLAVOR", "PROTON_FSR4_UPGRADE", "PROTON_FSR4_MODEL",
                "FSR4_MODEL", "PROTON_SPATIAL_SOUND", "PROTON_ADD_CONFIG", "STEAM_COMPAT_CONFIG",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "WAYLAND_DISPLAY": "wayland-0",
                "NO_GUI": "1",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_STEAM_CONFIG_VDF": str(cfg_vdf),
                "SAP_STEAM_LIBRARIES": str(steam_dir),
                "SAP_COMPAT_TOOLS_DIRS": str(compat_root),
                "SAP_IGNORE_ETC_ENV": "1",
                "SAP_IGNORE_REAL_ENVD": "1",
                "SAP_DISCORD_IPC": "0",
                "SAP_DISCORD_PROC_CHECK": "0",
            })

            doc = subprocess.run([str(RUN), "--doctor"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(doc.returncode, 0, doc.stderr)
            self.assertIn(
                "[OK] Proton-CachyOS SLR is installed (recommended over native build for EAC/BattlEye): proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3",
                doc.stdout,
            )
            self.assertIn(
                "[OK] Sea of Thieves (AppID 1172620) CompatToolMapping: proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3",
                doc.stdout,
            )

            dry_nightly = subprocess.run(
                [str(RUN), "--dry-run", "999200", "--", str(nightly_dir / "proton"), "waitforexitandrun", "/g/Game.exe"],
                env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(dry_nightly.returncode, 0, dry_nightly.stderr)
            self.assertIn("Proton flavor: proton-cachyos-slr\n", dry_nightly.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=/tmp/amdxcffx64.dll\n", dry_nightly.stdout)
            self.assertIn("PROTON_FSR4_MODEL=fp8\n", dry_nightly.stdout)
            self.assertIn("FSR4_MODEL=fp8\n", dry_nightly.stdout)
            self.assertIn("PROTON_SPATIAL_SOUND=1\n", dry_nightly.stdout)
            self.assertIn("spatialsound", dry_nightly.stdout)

            # Valve Proton drops CachyOS-specific spatial sound & FSR4 model variables
            dry_valve = subprocess.run(
                [str(RUN), "--dry-run", "999200", "--", "/tmp/Proton Experimental/proton", "waitforexitandrun", "/g/Game.exe"],
                env=env, text=True, capture_output=True, check=False,
            )
            self.assertEqual(dry_valve.returncode, 0, dry_valve.stderr)
            self.assertIn("Proton flavor: valve-proton\n", dry_valve.stdout)
            self.assertNotIn("PROTON_FSR4_MODEL=", dry_valve.stdout)
            self.assertNotIn("FSR4_MODEL=", dry_valve.stdout)
            self.assertNotIn("PROTON_SPATIAL_SOUND=", dry_valve.stdout)

    def test_godot_windows_vulkan_guardrails_and_defilade_opt_in(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steamapps = home / ".local/share/Steam/steamapps"
            common = steamapps / "common"
            gdir = common / "Defilade_Demo"
            gdir.mkdir(parents=True)
            (gdir / "Defilade.exe").write_bytes(b"MZ\x90\x00Godot Engine v4.7.1.stable\x00")
            (gdir / "Defilade.pck").write_bytes(b"KI\x00\xa0" + b"\x00" * 16)
            (gdir / "libgodotsteam.windows.template_release.x86_64.dll").touch()
            (steamapps / "appmanifest_5592220.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"5592220"\n\t"installdir"\t\t"Defilade_Demo"\n\t"name"\t\t"Defilade Demo"\n}\n',
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in (
                "XWAYLAND", "USE_XWAYLAND", "PROTON_ENABLE_WAYLAND", "PROTON_USE_WAYLAND",
                "PROTON_NATIVE_AGS", "PROTON_USE_WOW64", "PROTON_FSR4_UPGRADE",
                "ENABLE_LAYER_MESA_ANTI_LAG", "RADV_EXPERIMENTAL", "DXVK_HDR",
                "WINE_DISABLE_VULKAN_OPWR", "BLEEDING_EDGE", "TRANSFER_QUEUE",
                "AFMF", "USE_AFMF", "OPTISCALER", "USE_OPTISCALER", "CONSERVATIVE",
                "GAMESCOPE_WAYLAND_DISPLAY", "XDG_CURRENT_DESKTOP",
            ):
                env.pop(key, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            for aid in ("5592220", "5246700"):
                res = subprocess.run([str(RUN), "--dry-run", aid], env=env, text=True, capture_output=True, check=False)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn("Godot Engine: detected", res.stdout)
                self.assertIn("PROTON_ENABLE_WAYLAND=0\n", res.stdout)
                self.assertIn("PROTON_USE_WAYLAND=0\n", res.stdout)
                self.assertIn("PROTON_NATIVE_AGS=0\n", res.stdout)
                self.assertIn("PROTON_USE_WOW64=0\n", res.stdout)
                self.assertIn("PROTON_FSR4_UPGRADE=0\n", res.stdout)
                self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=0\n", res.stdout)
                self.assertIn("ENABLE_VKBASALT=0\n", res.stdout)
                self.assertIn("DISABLE_AFMF=1\n", res.stdout)
                self.assertNotIn("RADV_PERFTEST=", res.stdout)
                self.assertNotIn("DXVK_HDR=", res.stdout)
                self.assertNotIn("WINE_DISABLE_VULKAN_OPWR=", res.stdout)
                self.assertNotIn("RADV_EXPERIMENTAL=", res.stdout)
                tokens_line = next(
                    (ln for ln in res.stdout.splitlines() if ln.startswith("Compat tokens: ")),
                    "",
                )
                tokens = tokens_line.split(": ", 1)[1].split(",") if ": " in tokens_line else []
                self.assertNotIn("wayland", tokens)
                self.assertNotIn("nativeags", tokens)
                self.assertNotIn("noopwr", tokens)
                self.assertNotIn("fsr4", tokens)
                self.assertNotIn("wow64", tokens)

            # Explicit XWAYLAND=0 opts back into Wayland
            res_wl = subprocess.run(
                [str(RUN), "--dry-run", "5592220"],
                env={**env, "XWAYLAND": "0"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_wl.returncode, 0, res_wl.stderr)
            self.assertIn("PROTON_ENABLE_WAYLAND=1\n", res_wl.stdout)
            self.assertIn("PROTON_USE_WAYLAND=1\n", res_wl.stdout)

    def test_rdna4_gpu_hang_defaults_and_explicit_opt_ins(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steamapps = home / ".local/share/Steam/steamapps"
            cp_dir = steamapps / "common/Cyberpunk_2077"
            cp_dir.mkdir(parents=True)
            (cp_dir / "REDprelauncher.exe").touch()
            (cp_dir / "sl.reflex.dll").touch()
            (cp_dir / "amd_fidelityfx_upscaler_dx12.dll").touch()
            (steamapps / "appmanifest_1091500.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"1091500"\n\t"installdir"\t\t"Cyberpunk_2077"\n\t"name"\t\t"Cyberpunk 2077"\n}\n',
                encoding="utf-8",
            )
            env = os.environ.copy()
            for k in (
                "RADV_PERFTEST", "RADV_EXPERIMENTAL", "TRANSFER_QUEUE", "USE_TRANSFER_QUEUE",
                "RADV_EXP_COMPUTE", "USE_RADV_EXPERIMENTAL_COMPUTE", "REFLEX_LAYER", "USE_REFLEX_LAYER",
                "LOW_LATENCY_LAYER", "LOW_LATENCY_LAYER_REFLEX", "CONSERVATIVE", "USE_CONSERVATIVE",
                "BLEEDING_EDGE", "USE_BLEEDING_EDGE", "MLFG", "USE_MLFG",
            ):
                env.pop(k, None)
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            res_def = subprocess.run([str(RUN), "--dry-run", "1091500"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_def.returncode, 0, res_def.stderr)
            self.assertIn("LOW_LATENCY_LAYER=0\n", res_def.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=0\n", res_def.stdout)
            self.assertNotIn("lowlatencylayer", res_def.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode\n", res_def.stdout)
            self.assertNotIn("transfer_queue", res_def.stdout)
            self.assertNotIn("radv_enable_transfer_queue", res_def.stdout)
            self.assertNotIn("bfloat16", res_def.stdout)
            self.assertNotIn("msrtss", res_def.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=1\n", res_def.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=1\n", res_def.stdout)
            self.assertIn("PROTON_ENABLE_WAYLAND=1\n", res_def.stdout)
            self.assertIn("DXVK_HDR=1\n", res_def.stdout)
            self.assertIn("PROTON_FSR4_UPGRADE=1\n", res_def.stdout)

            res_opt = subprocess.run(
                [str(RUN), "--dry-run", "1091500"],
                env={**env, "TRANSFER_QUEUE": "1", "RADV_EXP_COMPUTE": "1", "REFLEX_LAYER": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_opt.returncode, 0, res_opt.stderr)
            self.assertIn("LOW_LATENCY_LAYER=1\n", res_opt.stdout)
            self.assertIn("LOW_LATENCY_LAYER_REFLEX=1\n", res_opt.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode,hic,bfloat16,msrtss\n", res_opt.stdout)
            self.assertIn("radv_enable_transfer_queue=true\n", res_opt.stdout)

    def test_vkbasalt_sharp_taa_presets_and_hunt_594650_opt_in(self):
        install_sh = ROOT / "install.sh"
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            cfg_home = home / ".config"
            preset_dir = cfg_home / "vkBasalt/presets"
            preset_dir.mkdir(parents=True)
            # Legacy stock file should be upgraded; custom user files must stay untouched
            (preset_dir / "standard.conf").write_text(
                "# Balanced built-in vkBasalt preset.\neffects = cas:dls\ncasSharpness = 0.55\n",
                encoding="utf-8",
            )
            custom_shooter = "# Custom shooter\neffects = das\nreshadeIncludePath = /tmp/shaders\n"
            custom_oled = "# Custom oled\neffects = deband:dls\nreshadeIncludePath = /tmp/shaders\n"
            (preset_dir / "shooter.conf").write_text(custom_shooter, encoding="utf-8")
            (preset_dir / "oled-clean.conf").write_text(custom_oled, encoding="utf-8")

            inst_env = os.environ.copy()
            inst_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(cfg_home),
                "XDG_DATA_HOME": str(home / ".local/share"),
                "PREFIX": str(home / ".local"),
            })
            inst_res = subprocess.run([str(install_sh)], env=inst_env, text=True, capture_output=True, check=False)
            self.assertEqual(inst_res.returncode, 0, inst_res.stderr)

            for pname in ("sharp-taa.conf", "competitive.conf", "standard.conf", "vivid.conf"):
                txt = (preset_dir / pname).read_text(encoding="utf-8")
                active_lines = "\n".join(
                    line for line in txt.splitlines() if not line.lstrip().startswith("#")
                ).lower()
                self.assertIn("effects = dls:cas", txt, pname)
                self.assertIn("depthCapture = off", txt, pname)
                self.assertIn("enableOnLaunch = True", txt, pname)
                self.assertIn("toggleKey = Pause", txt, pname)
                self.assertNotIn("gamma", active_lines, pname)
                self.assertNotIn("tonemap", active_lines, pname)
            sharp_txt = (preset_dir / "sharp-taa.conf").read_text(encoding="utf-8")
            self.assertIn("dlsSharpness = 0.40", sharp_txt)
            self.assertIn("dlsDenoise = 0.25", sharp_txt)
            self.assertIn("casSharpness = 0.30", sharp_txt)
            self.assertEqual((preset_dir / "shooter.conf").read_text(encoding="utf-8"), custom_shooter)
            self.assertEqual((preset_dir / "oled-clean.conf").read_text(encoding="utf-8"), custom_oled)

            # Re-running install.sh preserves customized sharp-taa.conf untouched
            custom_sharp = "effects = dls:cas\ntoggleKey = Pause\ndlsSharpness = 0.33\n"
            (preset_dir / "sharp-taa.conf").write_text(custom_sharp, encoding="utf-8")
            inst_res2 = subprocess.run([str(install_sh)], env=inst_env, text=True, capture_output=True, check=False)
            self.assertEqual(inst_res2.returncode, 0, inst_res2.stderr)
            self.assertEqual((preset_dir / "sharp-taa.conf").read_text(encoding="utf-8"), custom_sharp)

            # VKBASALT_TOGGLE_KEY env override applies to newly installed stock presets
            alt_home = home / "alt-home"
            alt_cfg = alt_home / ".config"
            alt_res = subprocess.run(
                [str(install_sh)],
                env={
                    **inst_env,
                    "HOME": str(alt_home),
                    "XDG_CONFIG_HOME": str(alt_cfg),
                    "XDG_DATA_HOME": str(alt_home / ".local/share"),
                    "VKBASALT_TOGGLE_KEY": "Home",
                },
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(alt_res.returncode, 0, alt_res.stderr)
            self.assertIn("toggleKey = Home", (alt_cfg / "vkBasalt/presets/sharp-taa.conf").read_text(encoding="utf-8"))

            # Hunt 594650 on Valve Proton 11: default ENABLE_VKBASALT=0; explicit SHARPEN=1 enables sharp-taa.conf
            rdna4_drm = self._make_mock_drm(home / "rdna4", "0x1002", "0x7550")
            empty_usb = home / "usb-empty"
            empty_usb.mkdir()
            steam_cfg = home / ".local/share/Steam/config/config.vdf"
            steam_cfg.parent.mkdir(parents=True)
            steam_cfg.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"594650"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton_11"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            run_env = os.environ.copy()
            for k in ("SHARPEN", "USE_SHARPEN", "RCAS", "USE_RCAS", "SHARPEN_PRESET", "ENABLE_VKBASALT", "VKBASALT_CONFIG_FILE"):
                run_env.pop(k, None)
            run_env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(cfg_home),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "NO_GUI": "1",
                "WAYLAND_DISPLAY": "wayland-0",
                "SAP_DRM_DIR": str(rdna4_drm),
                "SAP_USB_DIR": str(empty_usb),
                "SAP_IGNORE_REAL_ENVD": "1",
            })

            res_hunt_def = subprocess.run([str(RUN), "--dry-run", "594650"], env=run_env, text=True, capture_output=True, check=False)
            self.assertEqual(res_hunt_def.returncode, 0, res_hunt_def.stderr)
            self.assertIn("ENABLE_VKBASALT=0\n", res_hunt_def.stdout)

            res_hunt_sharp = subprocess.run(
                [str(RUN), "--dry-run", "594650"],
                env={**run_env, "SHARPEN": "1"},
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(res_hunt_sharp.returncode, 0, res_hunt_sharp.stderr)
            self.assertIn("ENABLE_VKBASALT=1\n", res_hunt_sharp.stdout)
            self.assertIn(f"VKBASALT_CONFIG_FILE={preset_dir / 'sharp-taa.conf'}\n", res_hunt_sharp.stdout)


if __name__ == "__main__":
    unittest.main()


_SAP_TEST_STATE_DIR = None
_SAP_TEST_CONFIG_DIR = None
_SAP_TEST_USB_DIR = None
_SAP_ORIG_XDG_ENV = {}


def setUpModule():
    import os as _os
    import tempfile as _tempfile
    global _SAP_TEST_STATE_DIR, _SAP_TEST_CONFIG_DIR, _SAP_TEST_USB_DIR, _SAP_ORIG_XDG_ENV
    _scrub_keys = (
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
        "SAP_USB_DIR",
        "KEEP_OVERLAY",
        "NO_OVERLAY",
        "PROTON_ENABLE_WAYLAND",
        "PROTON_USE_PIPEWIRE",
        "PROTON_USE_NTSYNC",
        "SDL_AUDIO_DRIVER",
        "ALSOFT_DRIVERS",
        "WAYLANDDRV_SHORTCUT_INHIBIT",
    )
    _SAP_ORIG_XDG_ENV = {k: _os.environ.get(k) for k in _scrub_keys}
    for k in _scrub_keys:
        _os.environ.pop(k, None)
    _SAP_TEST_STATE_DIR = _tempfile.TemporaryDirectory(prefix="sap-test-state-")
    _SAP_TEST_CONFIG_DIR = _tempfile.TemporaryDirectory(prefix="sap-test-config-")
    _SAP_TEST_USB_DIR = _tempfile.TemporaryDirectory(prefix="sap-test-usb-")
    _os.environ["XDG_CONFIG_HOME"] = _SAP_TEST_CONFIG_DIR.name
    _os.environ["XDG_STATE_HOME"] = _SAP_TEST_STATE_DIR.name
    _os.environ["SAP_USB_DIR"] = _SAP_TEST_USB_DIR.name


def tearDownModule():
    import os as _os
    global _SAP_TEST_STATE_DIR, _SAP_TEST_CONFIG_DIR, _SAP_TEST_USB_DIR, _SAP_ORIG_XDG_ENV
    for k, val in _SAP_ORIG_XDG_ENV.items():
        if val is None:
            _os.environ.pop(k, None)
        else:
            _os.environ[k] = val
    _SAP_ORIG_XDG_ENV = {}
    if _SAP_TEST_STATE_DIR is not None:
        _SAP_TEST_STATE_DIR.cleanup()
        _SAP_TEST_STATE_DIR = None
    if _SAP_TEST_CONFIG_DIR is not None:
        _SAP_TEST_CONFIG_DIR.cleanup()
        _SAP_TEST_CONFIG_DIR = None
    if _SAP_TEST_USB_DIR is not None:
        _SAP_TEST_USB_DIR.cleanup()
        _SAP_TEST_USB_DIR = None
