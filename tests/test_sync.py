import importlib.machinery
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file.resolve()) if False else Path(__file__).resolve().parents[1]
SYNC = ROOT / "bin" / "steam-auto-sync"

SAMPLE_VDF = '''"UserLocalConfigStore"
{
    "software"
    {
        "Valve"
        {
            "Steam"
            {
                "apps"
                {
                    "730"
                    {
                        "LaunchOptions"        "%command%"
                        "OtherSetting"         "preserved"
                    }
                }
            }
        }
    }
}
'''


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.steam = self.home / ".local/share/Steam"
        steamapps = self.steam / "steamapps"
        (steamapps / "common" / "Counter_Strike").mkdir(parents=True)
        (steamapps / "appmanifest_730.acf").write_text(
            '"AppState"\n{\n\t"appid"\t\t"730"\n\t"installdir"\t\t"Counter_Strike"\n\t"name"\t\t"Counter-Strike 2"\n}\n',
            encoding="utf-8",
        )
        config = self.steam / "userdata/100/config/localconfig.vdf"
        config.parent.mkdir(parents=True)
        config.write_text(SAMPLE_VDF, encoding="utf-8")
        self.config = config

    def tearDown(self):
        self.tmp.cleanup()

    def run_sync(self, *args):
        import os
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["SAP_SKIP_CLIENT_RUNNING_CHECK"] = "1"
        return subprocess.run(
            [str(SYNC), *args],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_dry_run_span_editing(self):
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        app_launch, app_close, apps_close = module.find_launch_options(SAMPLE_VDF)
        current, start, end = app_launch["730"]
        replacement = current.replace("%command%", "steam-auto-run %command%", 1)
        escaped = replacement.replace("\\", "\\\\").replace('"', '\\"')
        output = SAMPLE_VDF[:start] + f'"{escaped}"' + SAMPLE_VDF[end:]
        self.assertIn("steam-auto-run %command%", output)
        self.assertIn('"OtherSetting"         "preserved"', output)

    def test_dry_run_cli(self):
        result = self.run_sync("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[DRY-RUN]", result.stdout)
        self.assertIn("730", result.stdout)

    def test_remove_dry_run(self):
        self.config.write_text(SAMPLE_VDF.replace("%command%", "steam-auto-run %command%"), encoding="utf-8")
        result = self.run_sync("--dry-run", "--remove")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Removed", result.stdout)

    def test_report_is_read_only(self):
        result = self.run_sync("--report")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AppID", result.stdout)
        self.assertIn("Compat Tokens", result.stdout)
        self.assertIn("Profile", result.stdout)
        self.assertIn("Synced", result.stdout)

    def test_report_shows_saved_profile_and_overrides(self):
        profile_dir = self.home / ".config/steam-auto-profiler/profiles"
        profile_dir.mkdir(parents=True)
        (profile_dir / "730.env").write_text(
            "USE_XWAYLAND=1\n"
            "USE_MLFG=1\n"
            "USE_SDL=1\n"
            "USE_SAFEDX12=1\n"
            "PROTON_NO_NTSYNC=1\n",
            encoding="utf-8",
        )
        result = self.run_sync("--report")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Profile", result.stdout)
        self.assertIn("Saved", result.stdout)
        self.assertIn("mlfg", result.stdout)
        self.assertIn("sdlinput", result.stdout)
        self.assertIn("nontsync", result.stdout)
        self.assertNotIn("vkd3dbindlesstb", result.stdout)

    def test_sanitize_dry_run_migrates_messy_flags(self):
        messy = (
            "PROTON_FSR4_RDNA3_UPGRADE=1 PROTON_ENABLE_WAYLAND=0 "
            "ENABLE_LAYER_MESA_ANTI_LAG=1 "
            "cachy-run game-performance steam-auto-run "
            "%command% -dx12"
        )
        self.config.write_text(
            SAMPLE_VDF.replace("%command%", messy),
            encoding="utf-8",
        )
        result = self.run_sync("--sanitize", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("730", result.stdout)

        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_sanitize", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        replacement, profile = module.sanitize_launch_option(
            "730", messy, self.home / ".config/steam-auto-profiler/profiles", dry_run=True
        )
        self.assertEqual(replacement, "steam-auto-run %command% -dx12")
        self.assertEqual(profile["USE_XWAYLAND"], "1")

    def test_migrate_cachy_run_profiles(self):
        legacy = self.home / ".config/cachy-run/profiles"
        legacy.mkdir(parents=True)
        (legacy / "730.env").write_text(
            "USE_RCAS=1\n"
            "AUTO_PRESET='shooter'\n",
            encoding="utf-8",
        )
        target = self.home / ".config/steam-auto-profiler/profiles"
        target.mkdir(parents=True)
        (target / "730.env").write_text(
            "USE_NET_OPT=1\nUSE_NET_OPT=1\n",
            encoding="utf-8",
        )
        result = self.run_sync("--migrate-cachy-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("730.env", result.stdout)
        migrated = self.home / ".config/steam-auto-profiler/profiles/730.env"
        self.assertTrue(migrated.exists())
        content = migrated.read_text(encoding="utf-8")
        self.assertIn("USE_SHARPEN=1", content)
        self.assertIn("AUTO_PRESET='competitive'", content)
        self.assertIn("USE_NET_OPT=1", content)
        keys = [
            line.split("=", 1)[0]
            for line in content.splitlines()
            if "=" in line
        ]
        self.assertEqual(len(keys), len(set(keys)))

    def test_sanitize_cleans_orphan_app_launch_entries(self):
        orphan_vdf = '''"UserLocalConfigStore"
{
    "software"
    {
        "Valve"
        {
            "Steam"
            {
                "apps"
                {
                    "730"
                    {
                        "LaunchOptions"        "%command%"
                    }
                    "999999"
                    {
                        "LaunchOptions"        "cachy-run game-performance PROTON_FSR4_RDNA3_UPGRADE=1 %command%"
                    }
                }
            }
        }
    }
}
'''
        self.config.write_text(orphan_vdf, encoding="utf-8")
        result = self.run_sync("--sanitize")
        self.assertEqual(result.returncode, 0, result.stderr)
        updated = self.config.read_text(encoding="utf-8")
        self.assertIn("steam-auto-run %command%", updated)
        self.assertNotIn("cachy-run", updated)
        self.assertNotIn("PROTON_FSR4_RDNA3_UPGRADE=1", updated)
        orphan_profile = (
            self.home / ".config/steam-auto-profiler/profiles/999999.env"
        )
        self.assertFalse(orphan_profile.exists())

    def test_sanitize_wayland_fsr4_installed_has_no_redundant_profile(self):
        launch = (
            "PROTON_ENABLE_WAYLAND=1 "
            "PROTON_FSR4_RDNA3_UPGRADE=1 game-performance %command%"
        )
        loader = importlib.machinery.SourceFileLoader(
            "steam_auto_sync_wayland", str(SYNC)
        )
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        profile_dir = self.home / ".config/steam-auto-profiler/profiles"
        replacement, profile = module.sanitize_launch_option(
            "730", launch, profile_dir
        )
        self.assertIn("steam-auto-run %command%", replacement)
        self.assertNotIn("USE_XWAYLAND", profile)
        self.assertFalse((profile_dir / "730.env").exists())

    def test_preserves_vr_run_in_sync_sanitize_and_orphans(self):
        vr_vdf = '''"UserLocalConfigStore"
{
    "software"
    {
        "Valve"
        {
            "Steam"
            {
                "apps"
                {
                    "730"
                    {
                        "LaunchOptions"        "vr-run %command% -vr"
                    }
                    "546560"
                    {
                        "LaunchOptions"        "PROTON_LOG=1 /usr/local/bin/vr-run %command%"
                    }
                }
            }
        }
    }
}
'''
        self.config.write_text(vr_vdf, encoding="utf-8")

        # Normal sync dry-run must not rewrite vr-run %command%
        res_sync = self.run_sync("--dry-run")
        self.assertEqual(res_sync.returncode, 0, res_sync.stderr)
        self.assertNotIn("[730]", res_sync.stdout)

        # Sanitize dry-run must not rewrite vr-run (installed OR orphan with PROTON_LOG=1)
        res_san = self.run_sync("--sanitize", "--dry-run")
        self.assertEqual(res_san.returncode, 0, res_san.stderr)
        self.assertNotIn("[730]", res_san.stdout)
        self.assertNotIn("[546560]", res_san.stdout)

        # Report marks vr-run titles cleanly as VR
        res_rep = self.run_sync("--report")
        self.assertEqual(res_rep.returncode, 0, res_rep.stderr)
        self.assertIn("VR", res_rep.stdout)

        # Direct sanitize_launch_option call leaves vr-run intact
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_vr", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        replacement, profile = module.sanitize_launch_option(
            "546560",
            "PROTON_LOG=1 vr-run %command% -vr",
            self.home / ".config/steam-auto-profiler/profiles",
            dry_run=True,
        )
        self.assertEqual(replacement, "PROTON_LOG=1 vr-run %command% -vr")
        self.assertEqual(profile, {})

    def test_auto_assigns_vr_run_to_newly_installed_vr_title(self):
        vr_dir = self.steam / "steamapps" / "common" / "Alyx_VR"
        vr_dir.mkdir(parents=True)
        (vr_dir / "openvr_api.dll").touch()
        (vr_dir / "hlvr.exe").touch()
        (self.steam / "steamapps" / "appmanifest_546560.acf").write_text(
            '"AppState"\n{\n\t"appid"\t\t"546560"\n\t"installdir"\t\t"Alyx_VR"\n\t"name"\t\t"Half-Life: Alyx"\n}\n',
            encoding="utf-8",
        )
        res = self.run_sync()
        combined = (res.stdout + res.stderr).lower()
        if res.returncode != 0 and "running" in combined:
            self.skipTest("Steam is currently running on host")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        updated = self.config.read_text(encoding="utf-8")
        self.assertIn('"546560"', updated)
        self.assertIn('"LaunchOptions"\t\t"vr-run %command%"', updated)
        self.assertIn("steam-auto-run %command%", updated)

    def test_report_includes_non_steam_shortcuts_read_only(self):
        import struct

        def pack_str(k: str, v: str) -> bytes:
            return b"\x01" + k.encode() + b"\x00" + v.encode() + b"\x00"

        def pack_u32(k: str, v: int) -> bytes:
            return b"\x02" + k.encode() + b"\x00" + struct.pack("<I", v)

        vdf_bytes = (
            b"\x00shortcuts\x00"
            + b"\x000\x00"
            + pack_u32("appid", 3456789012)
            + pack_str("AppName", "Custom VR Mod")
            + pack_str("Exe", '"/opt/vrmod/start.sh"')
            + pack_str("StartDir", '"/opt/vrmod"')
            + pack_str("LaunchOptions", "vr-run %command% -vr")
            + b"\x08"
            + b"\x08"
        )
        vdf_path = self.steam / "userdata" / "100" / "config" / "shortcuts.vdf"
        vdf_path.write_bytes(vdf_bytes)

        res = self.run_sync("--report")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Source", res.stdout)
        self.assertIn("Custom VR Mod", res.stdout)
        self.assertIn("shortcut", res.stdout)
        self.assertIn("VR", res.stdout)
        # Binary shortcuts.vdf must remain byte-for-byte untouched
        self.assertEqual(vdf_path.read_bytes(), vdf_bytes)

    def test_sanitize_strips_retired_proton_flags_and_migrates_mesa27_flags(self):
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_mesa27", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        profile_dir = self.home / ".config/steam-auto-profiler/profiles"
        profile_dir.mkdir(parents=True, exist_ok=True)
        # Seed existing profile with retired vars to verify they get purged
        (profile_dir / "730.env").write_text(
            "PROTON_ENABLE_HDR=1\n"
            "PROTON_VKD3D_HEAP=1\n"
            "WINEPULSE_FAST_POLLING=1\n"
            "USE_SDL=1\n",
            encoding="utf-8",
        )

        messy = (
            "PROTON_ENABLE_HDR=1 PROTON_VKREFLEX=1 PROTON_MEDIA_USE_GST=1 "
            "PROTON_FSR3_UPGRADE=1 PROTON_VKD3D_HEAP=1 WINEPULSE_FAST_POLLING=1 "
            "RADV_PERFTEST=sam,video_decode,transfer_queue "
            "LOW_LATENCY_LAYER=1 LOW_LATENCY_LAYER_REFLEX=1 "
            "NATIVE_ANTILAG=1 %command% -dx12"
        )
        replacement, profile = module.sanitize_launch_option("730", messy, profile_dir)
        self.assertEqual(replacement, "steam-auto-run %command% -dx12")
        self.assertEqual(profile.get("USE_TRANSFER_QUEUE"), "1")
        self.assertEqual(profile.get("USE_VK_VIDEO_DECODE"), "1")
        self.assertEqual(profile.get("USE_REFLEX_LAYER"), "1")
        self.assertEqual(profile.get("USE_NATIVE_ANTILAG"), "1")
        for retired in module.RETIRED_PROTON_VARS:
            self.assertNotIn(retired, profile)

        written = (profile_dir / "730.env").read_text(encoding="utf-8")
        self.assertIn("USE_TRANSFER_QUEUE=1", written)
        self.assertIn("USE_VK_VIDEO_DECODE=1", written)
        self.assertIn("USE_REFLEX_LAYER=1", written)
        self.assertIn("USE_NATIVE_ANTILAG=1", written)
        self.assertIn("USE_SDL=1", written)
        for retired in module.RETIRED_PROTON_VARS:
            self.assertNotIn(retired, written)

        # Retired-only launch string strips cleanly without creating a redundant profile
        clean_rep, clean_prof = module.sanitize_launch_option(
            "999002",
            "PROTON_ENABLE_HDR=1 PROTON_VKREFLEX=1 PROTON_FSR3_UPGRADE=1 WINEPULSE_FAST_POLLING=1 %command%",
            profile_dir,
        )
        self.assertEqual(clean_rep, "steam-auto-run %command%")
        self.assertEqual(clean_prof, {})
        self.assertFalse((profile_dir / "999002.env").exists())

    def test_sanitize_migrates_bleeding_edge_and_steam_controller_flags(self):
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_bleeding", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        profile_dir = self.home / ".config/steam-auto-profiler/profiles"
        messy = "BLEEDING_EDGE=1 USE_STEAM_CONTROLLER=1 WAYLANDDRV_RAWINPUT=1 %command% -dx12"
        replacement, profile = module.sanitize_launch_option("361420", messy, profile_dir)
        self.assertEqual(replacement, "steam-auto-run %command% -dx12")
        self.assertEqual(profile.get("USE_BLEEDING_EDGE"), "1")
        self.assertEqual(profile.get("USE_STEAM_CONTROLLER"), "wayland-hdr")
        written = (profile_dir / "361420.env").read_text(encoding="utf-8")
        self.assertIn("USE_BLEEDING_EDGE=1", written)
        self.assertIn("USE_STEAM_CONTROLLER=wayland-hdr", written)

        for raw_val, expected in (
            ("auto", "auto"),
            ("wayland-hdr", "wayland-hdr"),
            ("xwayland", "xwayland"),
            ("off", "off"),
            ("0", "off"),
        ):
            _, prof_case = module.sanitize_launch_option(
                "361421", f"USE_STEAM_CONTROLLER={raw_val} %command%", profile_dir, dry_run=True
            )
            self.assertEqual(prof_case.get("USE_STEAM_CONTROLLER"), expected)

        # v2.2.0 explicit =0 opt-outs and CONSERVATIVE=1 migrate cleanly
        rep_opt0, prof_opt0 = module.sanitize_launch_option(
            "361422",
            "CONSERVATIVE=1 BLEEDING_EDGE=0 TRANSFER_QUEUE=0 NATIVE_ANTILAG=0 REFLEX_LAYER=0 VK_VIDEO_DECODE=0 %command%",
            profile_dir,
            dry_run=True,
        )
        self.assertEqual(rep_opt0, "steam-auto-run %command%")
        self.assertEqual(prof_opt0.get("USE_CONSERVATIVE"), "1")
        self.assertEqual(prof_opt0.get("USE_BLEEDING_EDGE"), "0")
        self.assertEqual(prof_opt0.get("USE_TRANSFER_QUEUE"), "0")
        self.assertEqual(prof_opt0.get("USE_NATIVE_ANTILAG"), "0")
        self.assertEqual(prof_opt0.get("USE_REFLEX_LAYER"), "0")
        self.assertEqual(prof_opt0.get("USE_VK_VIDEO_DECODE"), "0")

        # v2.4.0 AFMF flags migrate cleanly and --report includes AFMF column
        rep_afmf, prof_afmf = module.sanitize_launch_option(
            "361423",
            "AFMF_ENABLE=1 AFMF_PACING=1 AFMF_PRESENT_MODE=auto %command%",
            profile_dir,
            dry_run=True,
        )
        self.assertEqual(rep_afmf, "steam-auto-run %command%")
        self.assertEqual(prof_afmf.get("USE_AFMF"), "1")

        rep_noafmf, prof_noafmf = module.sanitize_launch_option(
            "361424",
            "DISABLE_AFMF=1 %command%",
            profile_dir,
            dry_run=True,
        )
        self.assertEqual(rep_noafmf, "steam-auto-run %command%")
        self.assertEqual(prof_noafmf.get("USE_AFMF"), "0")

        report_res = self.run_sync("--report")
        self.assertEqual(report_res.returncode, 0, report_res.stderr)
        self.assertIn("AFMF", report_res.stdout)
        self.assertIn("Locked", report_res.stdout)

    def test_v241_report_handles_timeout_and_parallel_deterministic_sorting(self):
        import io
        import time
        from contextlib import redirect_stderr

        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_parallel", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        mock_detector = self.home / "mock-detector"
        mock_detector.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys, time\n"
            "appid = sys.argv[-1]\n"
            "if appid == '9002':\n"
            "    time.sleep(5)\n"
            "elif appid == '9001':\n"
            "    time.sleep(0.25)\n"
            "elif appid == '9003':\n"
            "    time.sleep(0.05)\n"
            "else:\n"
            "    time.sleep(0.15)\n"
            "print(json.dumps({'class': 'standard', 'afmf': False, 'proton_add_config': 'wayland'}))\n",
            encoding="utf-8",
        )
        mock_detector.chmod(0o755)

        entries = [
            ("9004", "Zeta Game", "steam", ""),
            ("9001", "Alpha Game", "steam", ""),
            ("9002", "Hanging Shortcut", "shortcut", ""),
            ("9003", "Beta Game", "steam", ""),
        ]

        stderr_buf = io.StringIO()
        t0 = time.monotonic()
        with redirect_stderr(stderr_buf):
            rows = module.build_report_rows(
                mock_detector,
                self.home / ".config",
                "steam-auto-run",
                set(),
                {"9001"},
                entries,
                timeout=0.4,
                max_workers=4,
            )
        elapsed = time.monotonic() - t0

        # Parallel execution must complete right around the 0.4s timeout, well under serial 5s+
        self.assertLess(elapsed, 2.0, f"Parallel report took too long: {elapsed:.2f}s")
        # Deterministic alphabetical sort despite out-of-order completion times
        self.assertEqual(
            [r["name"] for r in rows],
            ["Alpha Game", "Beta Game", "Hanging Shortcut", "Zeta Game"],
        )
        by_id = {r["appid"]: r for r in rows}
        self.assertEqual(by_id["9001"]["class"], "standard")
        self.assertEqual(by_id["9001"]["synced"], "Yes")
        self.assertEqual(by_id["9002"]["class"], "timeout")
        self.assertEqual(by_id["9002"]["compat"], "-")
        self.assertIn("timed out", stderr_buf.getvalue().lower())
        self.assertIn("9002", stderr_buf.getvalue())

        # is_vr_appid must also enforce timeout cleanly and never hang
        vr_cache = {}
        t_vr = time.monotonic()
        self.assertFalse(module.is_vr_appid(mock_detector, "9002", vr_cache, timeout=0.3))
        self.assertLess(time.monotonic() - t_vr, 1.5)
        self.assertFalse(vr_cache["9002"])

    def test_v243_report_displays_recovery_stage(self):
        import os
        state_dir = self.home / ".local" / "state" / "steam-auto-profiler"
        state_dir.mkdir(parents=True, exist_ok=True)
        (state_dir / "recovery-730.state").write_text(
            "RECOVERY_STAGE=2\nRECOVERY_MODE=CONSERVATIVE_XWAYLAND\nCONSECUTIVE_CRASHES=2\n",
            encoding="utf-8",
        )
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["XDG_STATE_HOME"] = str(self.home / ".local" / "state")
        res = subprocess.run(
            [str(SYNC), "--report"],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Recovery", res.stdout)
        self.assertIn("Stage 2 (CONSERVATIVE_XWAYLAND)", res.stdout)

    def test_sanitize_vr_preserves_command_and_game_args(self):
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_vr_args", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        profile_dir = self.home / ".config/steam-auto-profiler/profiles"

        # Args without %command% containing -vr must be promoted to vr-run %command% without losing args
        rep1, prof1 = module.sanitize_launch_option(
            "546560",
            "-vr -vulkan +vr_msaa 4",
            profile_dir,
            dry_run=True,
        )
        self.assertEqual(rep1, "vr-run %command% -vr -vulkan +vr_msaa 4")
        self.assertEqual(prof1, {})

        # Flatscreen wrapper + env vars on a VR title upgrade cleanly to vr-run %command% keeping game args
        rep2, prof2 = module.sanitize_launch_option(
            "546560",
            "PROTON_ENABLE_WAYLAND=1 steam-auto-run %command% -vr -vulkan +vr_fidelity_level 3",
            profile_dir,
            dry_run=False,
            wrapper="vr-run",
        )
        self.assertEqual(rep2, "vr-run %command% -vr -vulkan +vr_fidelity_level 3")
        self.assertEqual(prof2, {})
        self.assertFalse((profile_dir / "546560.env").exists())

        # Legacy cachy-run on a detected VR title without -vr flag upgrades to vr-run keeping args
        rep3, prof3 = module.sanitize_launch_option(
            "546560",
            "cachy-run %command% +vr_fidelity_level_auto 0",
            profile_dir,
            dry_run=True,
            wrapper="vr-run",
        )
        self.assertEqual(rep3, "vr-run %command% +vr_fidelity_level_auto 0")
        self.assertEqual(prof3, {})

    def _make_sample_aurora_app_ron(self, lib_dict):
        import json as _json
        import importlib.machinery as _mach
        import importlib.util as _util
        loader = _mach.SourceFileLoader("steam_auto_sync_ron", str(SYNC))
        spec = _util.spec_from_loader(loader.name, loader)
        mod = _util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        prefs = _json.dumps({
            "library": _json.dumps(lib_dict, separators=(",", ":")),
            "unrelated_key": {"keep": True, "count": 42},
        }, separators=(",", ":"))
        return (
            "(\n"
            '  storage: {\n'
            '    "theme": "dark",\n'
            f'    "prefs": {mod.encode_ron_string(prefs)},\n'
            '    "window_pos": "(100,200)",\n'
            '  },\n'
            ")\n"
        ), mod

    def test_v245_aurora_libraries_and_app_ron_roundtrip(self):
        import json as _json
        aurora_lib = self.home / "aurora-games"
        (aurora_lib / "steamapps" / "common" / "Aurora_VR").mkdir(parents=True)
        (aurora_lib / "steamapps" / "common" / "Aurora_VR" / "openvr_api.dll").touch()
        (aurora_lib / "steamapps" / "appmanifest_661001.acf").write_text(
            '"AppState"\n{\n\t"appid"\t\t"661001"\n\t"installdir"\t\t"Aurora_VR"\n\t"name"\t\t"Aurora VR Game"\n}\n',
            encoding="utf-8",
        )
        cfg_dir = self.home / ".config" / "steaminrust"
        data_dir = self.home / ".local" / "share" / "steaminrust"
        cfg_dir.mkdir(parents=True)
        data_dir.mkdir(parents=True)
        (cfg_dir / "libraries.txt").write_text(f"{aurora_lib}\n", encoding="utf-8")

        app_ron = data_dir / "app.ron"
        ron_text, mod = self._make_sample_aurora_app_ron({
            "games": {
                "730": {"args": "DXVK_HDR=1 %command% -novid", "notes": "preserve-me"},
                "999888": {"args": "steam-auto-run %command%", "notes": "orphan"},
            }
        })
        app_ron.write_text(ron_text, encoding="utf-8")
        # Create old backups to verify pruning
        for idx in (1, 2):
            (data_dir / f"app.ron.bak.{idx}").write_text("old", encoding="utf-8")

        # 1) --report lists both 730 and Aurora library VR title 661001
        res_rep = self.run_sync("--report")
        self.assertEqual(res_rep.returncode, 0, res_rep.stderr)
        self.assertIn("661001", res_rep.stdout)

        # 2) --sanitize updates app.ron cleanly, preserves notes & unrelated RON/JSON keys, assigns vr-run to 661001
        res_san = self.run_sync("--sanitize", "--keep-backups", "1")
        self.assertEqual(res_san.returncode, 0, res_san.stderr)
        parsed = mod.extract_aurora_library(app_ron.read_text(encoding="utf-8"))
        self.assertIsNotNone(parsed)
        games = parsed["lib_data"]["games"]
        self.assertEqual(games["730"]["args"], "steam-auto-run %command% -novid")
        self.assertEqual(games["730"]["notes"], "preserve-me")
        self.assertEqual(games["661001"]["args"], "vr-run %command%")
        self.assertEqual(games["999888"]["args"], "steam-auto-run %command%")
        self.assertEqual(games["999888"]["notes"], "orphan")
        self.assertIn('"window_pos": "(100,200)"', app_ron.read_text(encoding="utf-8"))
        prefs_obj = _json.loads(parsed["prefs_val"])
        self.assertEqual(prefs_obj["unrelated_key"], {"keep": True, "count": 42})
        self.assertEqual(len(list(data_dir.glob("app.ron.bak.*"))), 1)

        # 3) --remove strips steam-auto-run from app.ron
        res_rem = self.run_sync("--remove")
        self.assertEqual(res_rem.returncode, 0, res_rem.stderr)
        parsed_rem = mod.extract_aurora_library(app_ron.read_text(encoding="utf-8"))
        self.assertEqual(parsed_rem["lib_data"]["games"]["730"]["args"], "%command% -novid")

    def test_v245_aurora_running_guard(self):
        import os as _os
        import sys as _sys
        from unittest import mock as _mock
        loader = importlib.machinery.SourceFileLoader("steam_auto_sync_guard", str(SYNC))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        data_dir = self.home / ".local" / "share" / "steaminrust"
        data_dir.mkdir(parents=True)
        ron_text, _ = self._make_sample_aurora_app_ron({"games": {}})
        (data_dir / "app.ron").write_text(ron_text, encoding="utf-8")

        with _mock.patch.dict(_os.environ, {"HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home / ".config"), "XDG_DATA_HOME": str(self.home / ".local" / "share")}):
            with _mock.patch.object(mod, "client_process_running", side_effect=lambda name: name == "aurora"):
                with _mock.patch.object(_sys, "argv", ["steam-auto-sync"]):
                    rc = mod.main()
                    self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()


_SAP_TEST_STATE_DIR = None
_SAP_TEST_USB_DIR = None
_SAP_ORIG_XDG_ENV = {}


def setUpModule():
    import os as _os
    import tempfile as _tempfile
    global _SAP_TEST_STATE_DIR, _SAP_TEST_USB_DIR, _SAP_ORIG_XDG_ENV
    _scrub_keys = (
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
        "SAP_USB_DIR",
        "KEEP_OVERLAY",
        "NO_OVERLAY",
        "FORCE_WAYLAND_OVERLAY",
        "AURORA_VK_OVERLAY",
        "DISABLE_AURORA_OVERLAY",
        "STEAMINRUST_VK_OVERLAY_LIB",
        "SAP_LAUNCHER_CLIENT",
        "SAP_AURORA_BIN",
        "SAP_AURORA_LAYER_DIRS",
        "PROTON_ENABLE_WAYLAND",
        "PROTON_USE_PIPEWIRE",
        "PROTON_USE_NTSYNC",
        "SDL_AUDIO_DRIVER",
        "ALSOFT_DRIVERS",
    )
    _SAP_ORIG_XDG_ENV = {k: _os.environ.get(k) for k in _scrub_keys}
    for k in _scrub_keys:
        _os.environ.pop(k, None)
    _SAP_TEST_STATE_DIR = _tempfile.TemporaryDirectory(prefix="sap-test-state-")
    _SAP_TEST_USB_DIR = _tempfile.TemporaryDirectory(prefix="sap-test-usb-")
    _os.environ["XDG_STATE_HOME"] = _SAP_TEST_STATE_DIR.name
    _os.environ["SAP_USB_DIR"] = _SAP_TEST_USB_DIR.name


def tearDownModule():
    import os as _os
    global _SAP_TEST_STATE_DIR, _SAP_TEST_USB_DIR, _SAP_ORIG_XDG_ENV
    for k, val in _SAP_ORIG_XDG_ENV.items():
        if val is None:
            _os.environ.pop(k, None)
        else:
            _os.environ[k] = val
    _SAP_ORIG_XDG_ENV = {}
    if _SAP_TEST_STATE_DIR is not None:
        _SAP_TEST_STATE_DIR.cleanup()
        _SAP_TEST_STATE_DIR = None
    if _SAP_TEST_USB_DIR is not None:
        _SAP_TEST_USB_DIR.cleanup()
        _SAP_TEST_USB_DIR = None
