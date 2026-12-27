import json
import os
import pathlib
import subprocess
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BIN_DIR = REPO_ROOT / "bin"


class ReleaseHardeningTests(unittest.TestCase):
    def _base_env(self, tmp_path: pathlib.Path, extra_path: pathlib.Path | None = None) -> dict[str, str]:
        env = os.environ.copy()
        for key in (
            "VRR_CAP",
            "DXVK_FRAME_RATE",
            "VKD3D_FRAME_RATE",
            "GAMESCOPE_WAYLAND_DISPLAY",
            "XDG_CURRENT_DESKTOP",
            "FORCE_GUI",
            "XWAYLAND",
            "MLFG",
            "USE_MLFG",
            "AFMF",
            "USE_AFMF",
            "AFMF_ENABLE",
            "DISABLE_AFMF",
            "RADV_PERFTEST",
            "RADV_EXPERIMENTAL",
            "VRR_MINUS_MARGIN",
            "KEEP_OVERLAY",
            "NO_OVERLAY",
            "PROTON_ENABLE_WAYLAND",
            "PROTON_USE_PIPEWIRE",
            "PROTON_USE_NTSYNC",
            "SDL_AUDIO_DRIVER",
            "ALSOFT_DRIVERS",
        ):
            env.pop(key, None)
        usb_empty = tmp_path / "usb-empty"
        usb_empty.mkdir(parents=True, exist_ok=True)
        env["HOME"] = str(tmp_path)
        env["XDG_CONFIG_HOME"] = str(tmp_path / ".config")
        env["XDG_STATE_HOME"] = str(tmp_path / ".local" / "state")
        env["SAP_USB_DIR"] = str(usb_empty)
        env["WAYLAND_DISPLAY"] = "wayland-0"
        env["NO_GUI"] = "1"
        env["SAP_SKIP_CLIENT_RUNNING_CHECK"] = "1"
        if extra_path is not None:
            env["PATH"] = f"{extra_path}:{env.get('PATH', '/usr/bin:/bin')}"
        return env

    def _make_mock_kscreen(self, mock_bin: pathlib.Path, output: str) -> None:
        mock_bin.mkdir(parents=True, exist_ok=True)
        script = mock_bin / "kscreen-doctor"
        script.write_text(f"#!/bin/sh\ncat <<'EOF'\n{output}\nEOF\n", encoding="utf-8")
        script.chmod(0o755)

    def test_kscreen_doctor_plasma6_active_mode_vrr_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            mock_bin = tmp_path / "mock-bin"
            self._make_mock_kscreen(
                mock_bin,
                "Output: 1 DP-1 4fd81866-f7aa-443c-ab90-03c60ce23d7b\n"
                "        Modes:  1:3440x1440@59.97!  2:3440x1440@239.98*  3:3440x1440@164.90",
            )
            env = self._base_env(tmp_path, mock_bin)
            res = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("VRR cap: 240", res.stdout)
            self.assertIn("DXVK_FRAME_RATE=240", res.stdout)
            self.assertIn("VKD3D_FRAME_RATE=240", res.stdout)

            env["VRR_MINUS_MARGIN"] = "1"
            res_margin = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_margin.returncode, 0, res_margin.stderr)
            self.assertIn("VRR cap: 225", res_margin.stdout)
            self.assertIn("DXVK_FRAME_RATE=225", res_margin.stdout)
            self.assertIn("VKD3D_FRAME_RATE=225", res_margin.stdout)

            env["VRR_CAP"] = "165"
            res_explicit = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_explicit.returncode, 0, res_explicit.stderr)
            self.assertIn("VRR cap: 165", res_explicit.stdout)
            self.assertIn("DXVK_FRAME_RATE=165", res_explicit.stdout)
            self.assertIn("VKD3D_FRAME_RATE=165", res_explicit.stdout)

    def test_kscreen_doctor_legacy_hz_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            mock_bin = tmp_path / "mock-bin"
            self._make_mock_kscreen(mock_bin, "Output: 1 DP-1 2560x1440 165.00Hz")
            res = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=self._base_env(tmp_path, mock_bin),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("VRR cap: 165", res.stdout)

    def test_profile_vrr_settings_override_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            mock_bin = tmp_path / "mock-bin"
            profiles = tmp_path / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            self._make_mock_kscreen(
                mock_bin,
                "Output: 1 DP-1\n        Modes:  2:3440x1440@239.98*",
            )

            (profiles / "2357570.env").write_text(
                "VRR_MINUS_MARGIN=1\n",
                encoding="utf-8",
            )
            res_margin = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=self._base_env(tmp_path, mock_bin),
            )
            self.assertEqual(res_margin.returncode, 0, res_margin.stderr)
            self.assertIn("DXVK_FRAME_RATE=225", res_margin.stdout)

            (profiles / "2357570.env").write_text(
                "VRR_CAP=165\nVRR_MINUS_MARGIN=1\n",
                encoding="utf-8",
            )
            res_explicit = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=self._base_env(tmp_path, mock_bin),
            )
            self.assertEqual(res_explicit.returncode, 0, res_explicit.stderr)
            self.assertIn("DXVK_FRAME_RATE=165", res_explicit.stdout)

    def test_gamescope_skips_vrr_cap_unless_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            mock_bin = tmp_path / "mock-bin"
            self._make_mock_kscreen(
                mock_bin,
                "Output: 1 DP-1\n        Modes:  2:3440x1440@239.98*",
            )
            env = self._base_env(tmp_path, mock_bin)
            env["GAMESCOPE_WAYLAND_DISPLAY"] = "gamescope-0"

            res_auto = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_auto.returncode, 0, res_auto.stderr)
            self.assertNotIn("DXVK_FRAME_RATE=", res_auto.stdout)
            self.assertNotIn("VKD3D_FRAME_RATE=", res_auto.stdout)

            env["VRR_CAP"] = "144"
            res_explicit = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_explicit.returncode, 0, res_explicit.stderr)
            self.assertIn("DXVK_FRAME_RATE=144", res_explicit.stdout)
            self.assertIn("VKD3D_FRAME_RATE=144", res_explicit.stdout)

    def test_load_profile_safe_blocks_injection_and_reads_final_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            profiles = tmp_path / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            marker = tmp_path / "pwned.marker"
            (profiles / "999001.env").write_bytes(
                f"USE_XWAYLAND=1\r\nUSE_MLFG=$(touch {marker})\r\nUSE_SDL=1".encode("utf-8")
            )
            res = subprocess.run(
                [str(BIN_DIR / "steam-auto-detect"), "--inspect", "--json", "999001"],
                capture_output=True, text=True, env=self._base_env(tmp_path),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse(marker.exists(), "Injected shell command must not execute")
            data = json.loads(res.stdout)
            tokens = [t for t in data.get("proton_add_config", "").split(",") if t]
            self.assertIn("sdlinput", tokens)
            self.assertNotIn("wayland", tokens)
            self.assertNotIn("mlfg", tokens)

    def test_last_log_and_list_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            env = self._base_env(tmp_path)

            res_log = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--last-log"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_log.returncode, 0, res_log.stderr)
            self.assertIn("no last-launch log", res_log.stdout.lower())

            profiles = tmp_path / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            (profiles / "2357570.env").write_text("USE_XWAYLAND=1\n", encoding="utf-8")

            res_list = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--list-profiles"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_list.returncode, 0, res_list.stderr)
            self.assertIn("2357570", res_list.stdout)

    def test_sync_print_library_paths_and_keep_backups(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            steam_root = tmp_path / ".local" / "share" / "Steam"
            lib2 = tmp_path / "nvme2-steam"
            (steam_root / "steamapps").mkdir(parents=True, exist_ok=True)
            (steam_root / "config").mkdir(parents=True, exist_ok=True)
            (lib2 / "steamapps").mkdir(parents=True, exist_ok=True)

            vdf = (
                '"libraryfolders"\n{\n'
                f'\t"0"\n\t{{\n\t\t"path"\t\t"{steam_root}"\n\t}}\n'
                f'\t"1"\n\t{{\n\t\t"path"\t\t"{lib2}"\n\t}}\n'
                "}\n"
            )
            (steam_root / "steamapps" / "libraryfolders.vdf").write_text(vdf, encoding="utf-8")
            (steam_root / "config" / "libraryfolders.vdf").write_text(vdf, encoding="utf-8")

            env = self._base_env(tmp_path)
            res_paths = subprocess.run(
                [str(BIN_DIR / "steam-auto-sync"), "--print-library-paths"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_paths.returncode, 0, res_paths.stderr)
            self.assertIn(str(steam_root), res_paths.stdout)
            self.assertIn(str(lib2), res_paths.stdout)

            cfg_dir = steam_root / "userdata" / "12345" / "config"
            cfg_dir.mkdir(parents=True, exist_ok=True)
            (steam_root / "steamapps" / "appmanifest_570.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"570"\n\t"name"\t\t"Dota 2"\n}\n',
                encoding="utf-8",
            )
            (cfg_dir / "localconfig.vdf").write_text(
                '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n'
                '\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"apps"\n\t\t\t\t{\n'
                '\t\t\t\t\t"570"\n\t\t\t\t\t{\n\t\t\t\t\t\t"LaunchOptions"\t\t"cachy-run %command%"\n'
                '\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            for idx in range(1, 5):
                bak = cfg_dir / f"localconfig.vdf.bak.20260101-00000{idx}"
                bak.write_text("old", encoding="utf-8")
                os.utime(bak, (1700000000 + idx * 10, 1700000000 + idx * 10))

            res_sync = subprocess.run(
                [str(BIN_DIR / "steam-auto-sync"), "--sanitize", "--keep-backups", "2"],
                capture_output=True, text=True, env=env,
            )
            combined = (res_sync.stdout + res_sync.stderr).lower()
            if res_sync.returncode != 0 and "running" in combined:
                self.skipTest("Steam is currently running on host")
            self.assertEqual(res_sync.returncode, 0, res_sync.stdout + res_sync.stderr)
            remaining = list(cfg_dir.glob("localconfig.vdf.bak.*"))
            self.assertLessEqual(len(remaining), 2, f"Expected <= 2 backups, got {remaining}")

    def test_conservative_profile_and_env_override_hardening(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            drm = tmp_path / "drm-rdna4"
            dev = drm / "card0" / "device"
            dev.mkdir(parents=True)
            (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dev / "device").write_text("0x7550\n", encoding="utf-8")
            (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

            profiles = tmp_path / ".config" / "steam-auto-profiler" / "profiles"
            profiles.mkdir(parents=True, exist_ok=True)
            (profiles / "999002.env").write_text("USE_CONSERVATIVE=1\n", encoding="utf-8")

            env = self._base_env(tmp_path)
            env["SAP_DRM_DIR"] = str(drm)
            res = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "999002"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Conservative: enabled", res.stdout)
            self.assertNotIn("RADV_PERFTEST=", res.stdout)
            self.assertIn("ENABLE_LAYER_MESA_ANTI_LAG=1", res.stdout)
            self.assertNotIn("PROTON_USE_WOW64=", res.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=video_decode", res.stdout)

    def test_clean_shaders_dry_run_preserves_prismlauncher_and_handles_running_steam(self):
        cleaner = BIN_DIR / "steam-auto-clean-shaders"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            cache = tmp_path / ".cache"
            mesa_cache = cache / "mesa_shader_cache_sf"
            radv_cache = cache / "radv_builtin_shaders64"
            vk_cache = cache / "vulkan"
            amd_cache = cache / "AMD"
            qt_cache = cache / "qtshadercache-x86_64"
            for d in (mesa_cache, radv_cache, vk_cache, amd_cache, qt_cache):
                d.mkdir(parents=True)
                (d / "blob.bin").write_bytes(b"data")

            # PrismLauncher & shaderpacks must NEVER be touched
            prism_pack = tmp_path / ".local" / "share" / "PrismLauncher" / "instances" / "1.21" / "shaderpacks" / "Complementary.zip"
            prism_pack.parent.mkdir(parents=True)
            prism_pack.write_bytes(b"zip")
            prism_in_steam = tmp_path / ".local" / "share" / "Steam" / "steamapps" / "common" / "PrismLauncher" / "shaderpacks" / "test.dxvk-cache"
            prism_in_steam.parent.mkdir(parents=True)
            prism_in_steam.write_bytes(b"keep")

            # Steam primary + secondary library shadercache & prefix caches
            steam_root = tmp_path / ".local" / "share" / "Steam"
            lib2 = tmp_path / "nvme2-steam"
            sc1 = steam_root / "steamapps" / "shadercache" / "361420"
            sc2 = lib2 / "steamapps" / "shadercache" / "594650"
            sc1.mkdir(parents=True)
            sc2.mkdir(parents=True)
            (sc1 / "foz.bin").write_bytes(b"s1")
            (sc2 / "foz.bin").write_bytes(b"s2")

            d3d_cache = lib2 / "steamapps" / "compatdata" / "594650" / "pfx" / "drive_c" / "users" / "steamuser" / "AppData" / "Local" / "D3DSCache"
            d3d_cache.mkdir(parents=True)
            (d3d_cache / "dx.cache").write_bytes(b"dx")
            ue_cache = lib2 / "steamapps" / "common" / "UEGame" / "Game.ushaderprecache"
            ue_cache.parent.mkdir(parents=True)
            ue_cache.write_bytes(b"ue")

            vdf = (
                '"libraryfolders"\n{\n'
                f'\t"0"\n\t{{\n\t\t"path"\t\t"{steam_root}"\n\t}}\n'
                f'\t"1"\n\t{{\n\t\t"path"\t\t"{lib2}"\n\t}}\n'
                "}\n"
            )
            (steam_root / "steamapps" / "libraryfolders.vdf").write_text(vdf, encoding="utf-8")

            # Mock pgrep returning not-running first
            mock_bin_idle = tmp_path / "mock-idle"
            mock_bin_idle.mkdir()
            pgrep_idle = mock_bin_idle / "pgrep"
            pgrep_idle.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            pgrep_idle.chmod(0o755)

            env = self._base_env(tmp_path, mock_bin_idle)
            env["XDG_CACHE_HOME"] = str(cache)

            # 1) --dry-run previews all caches without deleting anything and excludes PrismLauncher
            res_dry = subprocess.run([str(cleaner), "--dry-run"], capture_output=True, text=True, env=env)
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("mesa_shader_cache_sf", res_dry.stdout)
            self.assertIn("radv_builtin_shaders64", res_dry.stdout)
            self.assertIn("shadercache/361420", res_dry.stdout)
            self.assertIn("shadercache/594650", res_dry.stdout)
            self.assertIn("D3DSCache", res_dry.stdout)
            self.assertIn("Game.ushaderprecache", res_dry.stdout)
            self.assertNotIn("PrismLauncher", res_dry.stdout)
            self.assertTrue(mesa_cache.exists())
            self.assertTrue(sc1.exists())
            self.assertTrue(prism_pack.exists())
            self.assertTrue(prism_in_steam.exists())

            # 2) When Steam IS running, cleans only safe driver/Mesa caches and sets pending flag
            mock_bin_run = tmp_path / "mock-running"
            mock_bin_run.mkdir()
            pgrep_run = mock_bin_run / "pgrep"
            pgrep_run.write_text('#!/bin/sh\nif [ "$1" = "-x" ] && [ "$2" = "steam" ]; then exit 0; fi\nexit 1\n', encoding="utf-8")
            pgrep_run.chmod(0o755)
            env_running = self._base_env(tmp_path, mock_bin_run)
            env_running["XDG_CACHE_HOME"] = str(cache)

            res_running = subprocess.run([str(cleaner), "--hook"], capture_output=True, text=True, env=env_running)
            self.assertEqual(res_running.returncode, 0, res_running.stderr)
            self.assertIn("Steam is currently running", res_running.stdout)
            self.assertFalse(mesa_cache.exists(), "Driver Mesa cache should be cleaned safely")
            self.assertFalse(radv_cache.exists())
            self.assertTrue(sc1.exists(), "Steam shadercache must be deferred while Steam is running")
            self.assertTrue(sc2.exists())
            pending_flag = tmp_path / ".local" / "state" / "steam-auto-profiler" / "pending-shader-cleanup"
            self.assertTrue(pending_flag.is_file())

            # 3) When Steam is closed, cleans Steam shadercache + prefix/UE caches, clears pending flag, preserves PrismLauncher
            res_clean = subprocess.run([str(cleaner)], capture_output=True, text=True, env=env)
            self.assertEqual(res_clean.returncode, 0, res_clean.stderr)
            self.assertFalse(sc1.exists())
            self.assertFalse(sc2.exists())
            self.assertFalse(d3d_cache.exists())
            self.assertFalse(ue_cache.exists())
            self.assertFalse(pending_flag.exists())
            self.assertTrue(prism_pack.exists(), "PrismLauncher shaderpacks must be preserved")
            self.assertTrue(prism_in_steam.exists(), "PrismLauncher inside Steam dir must be preserved")

    def test_v24_afmf_conservative_opt_out_and_doctor_no_warn_when_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            layer_dir = tmp_path / "vk-layers"
            layer_dir.mkdir()
            fake_so = tmp_path / "libafmf-linux.so"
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
            empty_dir = tmp_path / "vk-empty"
            empty_dir.mkdir()

            env = self._base_env(tmp_path)
            env["SAP_AFMF_LAYER_DIRS"] = str(layer_dir)

            # Low-Latency-First: default keeps AFMF off even when installed; explicit AFMF=1 enables it, CONSERVATIVE=1 disables it
            res_def = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "999010"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_def.returncode, 0, res_def.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_def.stdout)
            self.assertIn("DISABLE_AFMF=1", res_def.stdout)

            res_on = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "999010"],
                capture_output=True, text=True, env={**env, "AFMF": "1"},
            )
            self.assertEqual(res_on.returncode, 0, res_on.stderr)
            self.assertIn("AFMF_ENABLE=1", res_on.stdout)

            res_cons = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "999010"],
                capture_output=True, text=True, env={**env, "CONSERVATIVE": "1"},
            )
            self.assertEqual(res_cons.returncode, 0, res_cons.stderr)
            self.assertNotIn("AFMF_ENABLE=1", res_cons.stdout)
            self.assertIn("DISABLE_AFMF=1", res_cons.stdout)

            # --doctor emits [OK] when installed+gated and [INFO] (never [WARN]) when absent
            res_doc_on = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--doctor"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_doc_on.returncode, 0, res_doc_on.stderr)
            self.assertIn("[OK] afmf-linux (VK_LAYER_AFMF)", res_doc_on.stdout)

            res_doc_off = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--doctor"],
                capture_output=True, text=True, env={**env, "SAP_AFMF_LAYER_DIRS": str(empty_dir)},
            )
            self.assertEqual(res_doc_off.returncode, 0, res_doc_off.stderr)
            self.assertIn("[INFO] afmf-linux (VK_LAYER_AFMF) not installed", res_doc_off.stdout)
            self.assertNotIn("[WARN] afmf-linux", res_doc_off.stdout)

    def test_headless_missing_wayland_socket_skips_kscreen_doctor(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            env = self._base_env(tmp_path)
            env["WAYLAND_DISPLAY"] = "wayland-nonexistent"
            env.pop("DISPLAY", None)
            for cmd in ([str(BIN_DIR / "steam-auto-run"), "--doctor"], [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"]):
                res = subprocess.run(cmd, capture_output=True, text=True, env=env)
                self.assertEqual(res.returncode, 0, res.stderr)
                combined = res.stdout + res.stderr
                self.assertNotIn("Failed to create wl_display", combined)
                self.assertNotIn("could not connect to display", combined.lower())
                self.assertNotIn("xcb", combined.lower())

            # Also verify steam-auto-ui _can_invoke_kscreen_doctor rejects real binary without live display
            probe = (
                "import importlib.machinery, importlib.util, os\n"
                f"loader = importlib.machinery.SourceFileLoader('saui', {str(BIN_DIR / 'steam-auto-ui')!r})\n"
                "spec = importlib.util.spec_from_loader(loader.name, loader)\n"
                "mod = importlib.util.module_from_spec(spec)\n"
                "loader.exec_module(mod)\n"
                "assert mod.ProfilerBackend._can_invoke_kscreen_doctor('/usr/bin/kscreen-doctor') is False\n"
                "assert mod.ProfilerBackend._can_invoke_kscreen_doctor('/bin/kscreen-doctor') is False\n"
                "assert mod.ProfilerBackend._can_invoke_kscreen_doctor('/usr/sbin/kscreen-doctor') is False\n"
                "assert mod.ProfilerBackend._can_invoke_kscreen_doctor('/sbin/kscreen-doctor') is False\n"
                "assert mod.ProfilerBackend._can_invoke_kscreen_doctor('/tmp/mock/kscreen-doctor') is True\n"
            )
            res_ui = subprocess.run(["python3", "-c", probe], capture_output=True, text=True, env=env)
            self.assertEqual(res_ui.returncode, 0, res_ui.stderr)

            # Relative WAYLAND_DISPLAY without XDG_RUNTIME_DIR must also skip real kscreen-doctor
            env_no_rt = dict(env)
            env_no_rt["WAYLAND_DISPLAY"] = "wayland-1"
            env_no_rt.pop("XDG_RUNTIME_DIR", None)
            env_no_rt.pop("DISPLAY", None)
            res_no_rt = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--dry-run", "2357570"],
                capture_output=True, text=True, env=env_no_rt,
            )
            self.assertEqual(res_no_rt.returncode, 0, res_no_rt.stderr)
            self.assertNotIn("Failed to create wl_display", res_no_rt.stdout + res_no_rt.stderr)

    def test_doctor_wivrn_encoder_and_slr_parity_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            env = self._base_env(tmp_path)

            wivrn_cfg = tmp_path / "wivrn-config.json"
            slr_dir = tmp_path / "wivrn-slr"
            lib_dir = tmp_path / "usr-lib-wivrn"
            drm_dir = tmp_path / "drm"
            slr_dir.mkdir(parents=True)
            lib_dir.mkdir(parents=True)
            (drm_dir / "card1" / "device").mkdir(parents=True)
            (drm_dir / "card1" / "device" / "vendor").write_text("0x1002\n", encoding="utf-8")

            env.update({
                "SAP_WIVRN_CONFIG": str(wivrn_cfg),
                "SAP_WIVRN_SLR_DIR": str(slr_dir),
                "SAP_WIVRN_LIB_DIR": str(lib_dir),
                "SAP_DRM_DIR": str(drm_dir),
            })

            # Clean state: vulkan + h265 10-bit + synced SLR libraries
            wivrn_cfg.write_text(
                '{"bit-depth": 10, "encoder": {"encoder": "vulkan", "codec": "h265"}}\n',
                encoding="utf-8",
            )
            (lib_dir / "libopenxr_wivrn.so").write_bytes(b"ELF-wivrn-v26.11")
            (slr_dir / "libopenxr_wivrn.so").write_bytes(b"ELF-wivrn-v26.11")

            res_ok = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--doctor"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
            self.assertIn("[OK] WiVRn SLR OpenXR libraries: up-to-date", res_ok.stdout)
            self.assertIn("[OK] WiVRn encoder config: vulkan (h265, 10-bit)", res_ok.stdout)

            # Degraded state: vaapi on AMD + stale SLR libraries
            wivrn_cfg.write_text(
                '{"bit-depth": 10, "encoder": {"encoder": "vaapi", "codec": "h265"}}\n',
                encoding="utf-8",
            )
            (slr_dir / "libopenxr_wivrn.so").write_bytes(b"ELF-wivrn-stale")

            res_warn = subprocess.run(
                [str(BIN_DIR / "steam-auto-run"), "--doctor"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(res_warn.returncode, 0, res_warn.stderr)
            self.assertIn("[WARN] WiVRn SLR OpenXR libraries are stale", res_warn.stdout)
            self.assertIn("[WARN] WiVRn encoder config: vaapi (h265, 10-bit)", res_warn.stdout)
            self.assertIn("prefer vulkan + h265 10-bit", res_warn.stdout)


if __name__ == "__main__":
    unittest.main()
