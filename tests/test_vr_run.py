import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VR_RUN = ROOT / "bin" / "vr-run"


def _write_exe(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)


class VrRunTests(unittest.TestCase):
    def _clean_env(self, tmp_path: Path) -> dict[str, str]:
        env = os.environ.copy()
        for key in (
            "DXVK_FRAME_RATE",
            "VKD3D_FRAME_RATE",
            "DXVK_FRAME_PACE",
            "PROTON_ENABLE_WAYLAND",
            "PROTON_USE_WAYLAND",
            "PROTON_DXVK_LOWLATENCY",
            "PROTON_VKD3D_LOWLATENCY",
            "DXVK_HDR",
            "ENABLE_HDR_WSI",
            "LOW_LATENCY_LAYER",
            "LOW_LATENCY_LAYER_REFLEX",
            "ENABLE_LAYER_MESA_ANTI_LAG",
            "ENABLE_VKBASALT",
            "PROTON_MLFG_UPGRADE",
            "MLFG_UPGRADE",
            "AMD_VULKAN_ICD",
            "RADV_PERFTEST",
            "RADV_EXPERIMENTAL",
            "VR_KEEP_RADV_VIDEO_FLAGS",
            "VR_AMD_POWER_PROFILE",
            "MESA_VK_DEVICE_SELECT",
            "XR_RUNTIME_JSON",
            "VR_OVERRIDE",
            "PRESSURE_VESSEL_FILESYSTEMS_RO",
            "PRESSURE_VESSEL_FILESYSTEMS_RW",
            "LD_LIBRARY_PATH",
            "VR_BACKEND",
            "VR_READY_TIMEOUT",
            "VR_FORCE_LAUNCH",
            "VR_NO_DIALOG",
            "VR_RUN_WIVRN_BIN",
            "DISPLAY",
            "WAYLAND_DISPLAY",
        ):
            env.pop(key, None)
        env["HOME"] = str(tmp_path)
        env["XDG_DATA_HOME"] = str(tmp_path / ".local" / "share")
        env["XDG_CONFIG_HOME"] = str(tmp_path / ".config")
        env["XDG_STATE_HOME"] = str(tmp_path / ".local" / "state")
        env["XDG_RUNTIME_DIR"] = str(tmp_path / "run")
        env["VR_RUN_XRIZER_DIR"] = str(tmp_path / "opt" / "xrizer")
        env["VR_RUN_SYSTEM_OPENXR_JSON"] = str(tmp_path / "usr" / "share" / "openxr" / "1" / "openxr_wivrn.json")
        env["VR_RUN_WIVRN_LIB_DIR"] = str(tmp_path / "usr" / "lib" / "wivrn")
        env["VR_RUN_WIVRN_BIN"] = str(tmp_path / "usr" / "bin" / "wivrn-server")
        env["VR_RUN_STEAM_DIR"] = str(tmp_path / ".local" / "share" / "Steam")
        env["VR_RUN_DRM_DIR"] = str(tmp_path / "drm")
        env["VR_READY_TIMEOUT"] = "0"
        return env

    def test_help_and_missing_command(self):
        res_help = subprocess.run([str(VR_RUN), "--help"], text=True, capture_output=True, check=False)
        self.assertEqual(res_help.returncode, 0, res_help.stderr)
        self.assertIn("vr-run %command%", res_help.stdout)
        self.assertIn("--dry-run", res_help.stdout)

        res_empty = subprocess.run([str(VR_RUN)], text=True, capture_output=True, check=False)
        self.assertEqual(res_empty.returncode, 2)

    def test_dry_run_scrubs_flatscreen_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            scrubbed = {
                "DXVK_FRAME_RATE": "144",
                "VKD3D_FRAME_RATE": "144",
                "DXVK_FRAME_PACE": "low-latency-vrr",
                "PROTON_ENABLE_WAYLAND": "1",
                "PROTON_USE_WAYLAND": "1",
                "PROTON_DXVK_LOWLATENCY": "1",
                "PROTON_VKD3D_LOWLATENCY": "1",
                "DXVK_HDR": "1",
                "ENABLE_HDR_WSI": "1",
                "LOW_LATENCY_LAYER": "1",
                "LOW_LATENCY_LAYER_REFLEX": "1",
                "ENABLE_LAYER_MESA_ANTI_LAG": "1",
                "ENABLE_VKBASALT": "1",
                "PROTON_MLFG_UPGRADE": "1",
                "MLFG_UPGRADE": "1",
                "AFMF_ENABLE": "1",
                "AFMF_GAMESCOPE": "1",
                "AFMF_PACING": "1",
                "AFMF_PRESENT_MODE": "auto",
            }
            env.update(scrubbed)

            res = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Steam Auto-Profiler VR dry run", res.stdout)
            self.assertIn("DISABLE_AFMF=1", res.stdout)
            for var in scrubbed:
                self.assertNotIn(f"{var}=", res.stdout)

            # Verify actual command execution also sees scrubbed environment
            res_exec = subprocess.run(
                [str(VR_RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_exec.returncode, 0, res_exec.stderr)
            self.assertIn("DISABLE_AFMF=1", res_exec.stdout)
            for var in scrubbed:
                self.assertNotIn(f"{var}=", res_exec.stdout)

    def test_dynamic_wivrn_and_xrizer_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            wivrn_slr = tmp_path / ".local" / "share" / "wivrn-slr"
            wivrn_slr.mkdir(parents=True)
            openxr_json = wivrn_slr / "openxr_wivrn.json"
            openxr_json.write_text('{"runtime": {}}\n', encoding="utf-8")

            xrizer = tmp_path / "opt" / "xrizer"
            xrizer.mkdir(parents=True)

            openvr_cfg = tmp_path / ".config" / "openvr"
            openvr_cfg.mkdir(parents=True)

            wivrn_run = tmp_path / "run" / "wivrn"
            wivrn_run.mkdir(parents=True)

            res = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn(f"XR_RUNTIME_JSON={openxr_json}", res.stdout)
            self.assertIn(f"VR_OVERRIDE={xrizer}", res.stdout)
            self.assertIn(
                f"PRESSURE_VESSEL_FILESYSTEMS_RO={wivrn_slr}:{xrizer}:{openvr_cfg}",
                res.stdout,
            )
            self.assertIn(f"PRESSURE_VESSEL_FILESYSTEMS_RW={wivrn_run}", res.stdout)
            self.assertIn(f"LD_LIBRARY_PATH={wivrn_slr}", res.stdout)

    def test_system_openxr_fallback_and_preserves_user_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            sys_json = tmp_path / "usr" / "share" / "openxr" / "1" / "openxr_wivrn.json"
            sys_json.parent.mkdir(parents=True)
            sys_json.write_text('{"runtime": {}}\n', encoding="utf-8")

            res_fallback = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_fallback.returncode, 0, res_fallback.stderr)
            self.assertIn(f"XR_RUNTIME_JSON={sys_json}", res_fallback.stdout)

            # User overrides must never be clobbered
            xrizer = tmp_path / "opt" / "xrizer"
            xrizer.mkdir(parents=True)
            env.update({
                "XR_RUNTIME_JSON": "/custom/openxr.json",
                "VR_OVERRIDE": "/custom/openvr",
                "MESA_VK_DEVICE_SELECT": "1002:9999!",
                "PRESSURE_VESSEL_FILESYSTEMS_RO": "/existing/ro",
                "LD_LIBRARY_PATH": "/existing/lib",
            })
            res_override = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_override.returncode, 0, res_override.stderr)
            self.assertIn("XR_RUNTIME_JSON=/custom/openxr.json", res_override.stdout)
            self.assertIn("VR_OVERRIDE=/custom/openvr", res_override.stdout)
            self.assertIn("MESA_VK_DEVICE_SELECT=1002:9999!", res_override.stdout)
            self.assertIn(f"PRESSURE_VESSEL_FILESYSTEMS_RO=/existing/ro:{xrizer}", res_override.stdout)
            self.assertIn("LD_LIBRARY_PATH=/existing/lib", res_override.stdout)

    def test_dynamic_gpu_detection_amd_and_nvidia(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            drm = tmp_path / "drm"

            # Intel iGPU + AMD dGPU -> picks AMD dGPU + RADV
            igpu = drm / "card0" / "device"
            igpu.mkdir(parents=True)
            (igpu / "vendor").write_text("0x8086\n", encoding="utf-8")
            (igpu / "device").write_text("0x46a6\n", encoding="utf-8")
            (igpu / "boot_vga").write_text("1\n", encoding="utf-8")

            dgpu = drm / "card1" / "device"
            dgpu.mkdir(parents=True)
            (dgpu / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dgpu / "device").write_text("0x7550\n", encoding="utf-8")
            (dgpu / "mem_info_vram_total").write_text("17179869184\n", encoding="utf-8")
            (dgpu / "boot_vga").write_text("0\n", encoding="utf-8")

            res_amd = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_amd.returncode, 0, res_amd.stderr)
            self.assertIn("GPU: amd", res_amd.stdout)
            self.assertIn("MESA_VK_DEVICE_SELECT=1002:7550!", res_amd.stdout)
            self.assertIn("AMD_VULKAN_ICD=RADV", res_amd.stdout)
            self.assertNotIn("RADV_PERFTEST=", res_amd.stdout)

            # Switch dGPU to NVIDIA -> picks NVIDIA dGPU without AMD_VULKAN_ICD
            (dgpu / "vendor").write_text("0x10de\n", encoding="utf-8")
            (dgpu / "device").write_text("0x2684\n", encoding="utf-8")
            res_nv = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_nv.returncode, 0, res_nv.stderr)
            self.assertIn("GPU: nvidia", res_nv.stdout)
            self.assertIn("MESA_VK_DEVICE_SELECT=10de:2684!", res_nv.stdout)
            self.assertNotIn("AMD_VULKAN_ICD=", res_nv.stdout)

            # Higher-VRAM primary dGPU (card0, 16 GiB) must not be overwritten by smaller secondary GPU (card1, 4 GiB)
            (igpu / "vendor").write_text("0x1002\n", encoding="utf-8")
            (igpu / "device").write_text("0x7550\n", encoding="utf-8")
            (igpu / "mem_info_vram_total").write_text("17179869184\n", encoding="utf-8")
            (dgpu / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dgpu / "device").write_text("0x744c\n", encoding="utf-8")
            (dgpu / "mem_info_vram_total").write_text("4294967296\n", encoding="utf-8")
            res_multi = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_multi.returncode, 0, res_multi.stderr)
            self.assertIn("MESA_VK_DEVICE_SELECT=1002:7550!", res_multi.stdout)

    def test_scheduler_chain_uses_game_performance_when_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            _write_exe(mock_bin / "game-performance", '#!/bin/sh\necho "gp:$*"\n')
            env["PATH"] = f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}"

            res = subprocess.run(
                [str(VR_RUN), "echo", "hello"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.strip(), "gp:echo hello")

    def test_vr_mode_ref_counted_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            log_file = tmp_path / "vr-mode.log"
            _write_exe(
                mock_bin / "vr-mode",
                f'#!/bin/sh\necho "$1" >> "{log_file}"\n',
            )
            env["PATH"] = f"{mock_bin}:/usr/bin:/bin"
            env["VR_AUTO_MODE"] = "1"

            # Start two overlapping VR sessions: session 1 stays alive while session 2 starts & exits
            p1 = subprocess.Popen(
                [str(VR_RUN), "/bin/sleep", "0.8"],
                env=env,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            # Wait briefly until session 1 records itself
            sessions_file = Path(env["XDG_RUNTIME_DIR"]) / "vr-run.sessions"
            for _ in range(40):
                if sessions_file.is_file() and sessions_file.read_text(encoding="utf-8").strip():
                    break
                import time
                time.sleep(0.05)

            res2 = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res2.returncode, 0, res2.stderr)

            # While session 1 is still active, vr-mode off MUST NOT have been called yet
            mid_calls = log_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(mid_calls, ["on"])

            _, p1_err = p1.communicate(timeout=10)
            self.assertEqual(p1.returncode, 0, p1_err)

            final_calls = log_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(final_calls, ["on", "off"])
            self.assertFalse(sessions_file.exists())

    def test_vr_auto_mode_disabled_skips_vr_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            log_file = tmp_path / "vr-mode.log"
            _write_exe(
                mock_bin / "vr-mode",
                f'#!/bin/sh\necho "$1" >> "{log_file}"\n',
            )
            env["PATH"] = f"{mock_bin}:/usr/bin:/bin"
            env["VR_AUTO_MODE"] = "0"

            res = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse(log_file.exists())

    def test_openvrpaths_self_healing_missing_malformed_and_mismatched(self):
        import json
        import socket

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"

            xrizer = tmp_path / "opt" / "xrizer"
            (xrizer / "bin" / "linux64").mkdir(parents=True)
            (xrizer / "bin" / "linux64" / "vrclient.so").write_bytes(b"\x7fELF")

            steam_cfg = tmp_path / ".local" / "share" / "Steam" / "config"
            steam_logs = tmp_path / ".local" / "share" / "Steam" / "logs"
            steam_cfg.mkdir(parents=True)
            steam_logs.mkdir(parents=True)

            wivrn_run = tmp_path / "run" / "wivrn"
            wivrn_run.mkdir(parents=True)
            sock_path = wivrn_run / "comp_ipc"
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                srv.bind(str(sock_path))
                srv.listen(1)

                openvr_file = tmp_path / ".config" / "openvr" / "openvrpaths.vrpath"
                # 1) --dry-run reports needs-repair without creating/mutating the file
                res_dry = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
                self.assertIn("VR backend: wivrn", res_dry.stdout)
                self.assertIn("OpenVR config: needs-repair", res_dry.stdout)
                self.assertFalse(openvr_file.exists())

                # 2) Missing openvrpaths.vrpath is automatically created on launch
                res_create = subprocess.run(
                    [str(VR_RUN), "/usr/bin/env"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_create.returncode, 0, res_create.stderr)
                self.assertTrue(openvr_file.is_file())
                data = json.loads(openvr_file.read_text(encoding="utf-8"))
                self.assertEqual(data["version"], 1)
                self.assertEqual(data["jsonid"], "vrpathreg")
                self.assertEqual(data["runtime"], [str(xrizer)])
                self.assertEqual(data["config"], [str(steam_cfg)])
                self.assertEqual(data["log"], [str(steam_logs)])
                self.assertIn(f"VR_OVERRIDE={xrizer}", res_create.stdout)
                self.assertIn(str(openvr_file.parent), res_create.stdout)

                # 3) Malformed JSON is backed up to .bak and repaired
                openvr_file.write_text("{broken json", encoding="utf-8")
                res_malformed = subprocess.run(
                    [str(VR_RUN), "/bin/true"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_malformed.returncode, 0, res_malformed.stderr)
                bak_file = openvr_file.with_name("openvrpaths.vrpath.bak")
                self.assertTrue(bak_file.is_file())
                self.assertEqual(bak_file.read_text(encoding="utf-8"), "{broken json")
                repaired = json.loads(openvr_file.read_text(encoding="utf-8"))
                self.assertEqual(repaired["runtime"], [str(xrizer)])

                # 4) Broken/missing runtime path is backed up and repaired
                broken_payload = json.dumps({"runtime": ["/nonexistent/SteamVR"], "version": 1})
                openvr_file.write_text(broken_payload, encoding="utf-8")
                res_missing_rt = subprocess.run(
                    [str(VR_RUN), "/bin/true"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_missing_rt.returncode, 0, res_missing_rt.stderr)
                self.assertEqual(bak_file.read_text(encoding="utf-8"), broken_payload)
                repaired2 = json.loads(openvr_file.read_text(encoding="utf-8"))
                self.assertEqual(repaired2["runtime"], [str(xrizer)])
            finally:
                srv.close()

    def test_wivrn_slr_auto_sync_heals_stale_libraries(self):
        import json
        import socket

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"

            sys_wivrn = tmp_path / "usr" / "lib" / "wivrn"
            sys_wivrn.mkdir(parents=True)
            (sys_wivrn / "libopenxr_wivrn.so").write_bytes(b"ELF-wivrn-v26.11-openxr")
            (sys_wivrn / "libmonado_wivrn.so.0.0.0").write_bytes(b"ELF-wivrn-v26.11-monado")
            (sys_wivrn / "libmonado_wivrn.so").symlink_to("libmonado_wivrn.so.0.0.0")

            wivrn_slr = tmp_path / ".local" / "share" / "wivrn-slr"
            wivrn_slr.mkdir(parents=True)
            (wivrn_slr / "libopenxr_wivrn.so").write_bytes(b"ELF-wivrn-v26.9-stale")
            (wivrn_slr / "libmonado_wivrn.so").write_bytes(b"ELF-wivrn-v26.9-stale")

            xrizer = tmp_path / "opt" / "xrizer"
            xrizer.mkdir(parents=True)

            wivrn_run = tmp_path / "run" / "wivrn"
            wivrn_run.mkdir(parents=True)
            sock_path = wivrn_run / "comp_ipc"
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                srv.bind(str(sock_path))
                srv.listen(1)

                # --dry-run detects staleness without mutating files
                res_dry = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
                self.assertIn("WiVRn SLR sync: stale", res_dry.stdout)
                self.assertEqual((wivrn_slr / "libopenxr_wivrn.so").read_bytes(), b"ELF-wivrn-v26.9-stale")

                # Real launch syncs libraries, writes openxr_wivrn.json, and injects pressure-vessel mounts
                res_run = subprocess.run(
                    [str(VR_RUN), "/usr/bin/env"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_run.returncode, 0, res_run.stderr)
                self.assertEqual((wivrn_slr / "libopenxr_wivrn.so").read_bytes(), b"ELF-wivrn-v26.11-openxr")
                self.assertEqual((wivrn_slr / "libmonado_wivrn.so").read_bytes(), b"ELF-wivrn-v26.11-monado")

                manifest = json.loads((wivrn_slr / "openxr_wivrn.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["runtime"]["library_path"], str(wivrn_slr / "libopenxr_wivrn.so"))
                self.assertEqual(manifest["runtime"]["MND_libmonado_path"], str(wivrn_slr / "libmonado_wivrn.so"))

                self.assertIn(f"XR_RUNTIME_JSON={wivrn_slr / 'openxr_wivrn.json'}", res_run.stdout)
                self.assertIn(f"VR_OVERRIDE={xrizer}", res_run.stdout)
                self.assertIn(f"PRESSURE_VESSEL_FILESYSTEMS_RW={wivrn_run}", res_run.stdout)
                self.assertIn(str(wivrn_slr), res_run.stdout)
                self.assertIn(str(xrizer), res_run.stdout)
            finally:
                srv.close()

    def test_vr_readiness_warning_dialog_and_cold_boot_vr_mode_socket_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"
            env["DISPLAY"] = ":0"

            xrizer = tmp_path / "opt" / "xrizer"
            xrizer.mkdir(parents=True)

            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            dialog_log = tmp_path / "kdialog.log"
            _write_exe(
                mock_bin / "kdialog",
                f'#!/bin/sh\necho "$*" >> "{dialog_log}"\n',
            )
            env["PATH"] = f"{mock_bin}:/usr/bin:/bin"

            # Without WiVRn IPC socket, vr-run warns via kdialog and aborts before Error 105
            res_fail = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_fail.returncode, 1)
            self.assertIn("105", res_fail.stderr)
            self.assertIn("wivrn", res_fail.stderr.lower())
            self.assertTrue(dialog_log.is_file())
            self.assertIn("VR Runtime Not Ready", dialog_log.read_text(encoding="utf-8"))

            # VR_FORCE_LAUNCH=1 bypasses the abort escape hatch
            env_force = {**env, "VR_FORCE_LAUNCH": "1", "VR_NO_DIALOG": "1"}
            res_force = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_force,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_force.returncode, 0, res_force.stderr)

            # Cold-boot race fix: vr-mode creates $XDG_RUNTIME_DIR/wivrn/comp_ipc on 'on'
            # and vr-run must detect readiness AND mount it in PRESSURE_VESSEL_FILESYSTEMS_RW
            wivrn_run = tmp_path / "run" / "wivrn"
            _write_exe(
                mock_bin / "vr-mode",
                f'''#!/usr/bin/env python3
import os, socket, sys
sock_dir = {str(wivrn_run)!r}
sock_path = os.path.join(sock_dir, "comp_ipc")
if len(sys.argv) > 1 and sys.argv[1] == "on":
    os.makedirs(sock_dir, exist_ok=True)
    if not os.path.exists(sock_path):
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(sock_path)
''',
            )
            env_cold = {**env, "VR_AUTO_MODE": "1", "VR_READY_TIMEOUT": "2", "VR_NO_DIALOG": "1"}
            res_cold = subprocess.run(
                [str(VR_RUN), "/usr/bin/env"],
                env=env_cold,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_cold.returncode, 0, res_cold.stderr)
            self.assertIn(f"PRESSURE_VESSEL_FILESYSTEMS_RW={wivrn_run}", res_cold.stdout)

    def test_steamvr_backend_resolution_without_xrizer_override(self):
        import json

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"

            steamvr = tmp_path / ".local" / "share" / "Steam" / "steamapps" / "common" / "SteamVR"
            (steamvr / "bin" / "linux64").mkdir(parents=True)
            (steamvr / "bin" / "linux64" / "vrclient.so").write_bytes(b"\x7fELF")
            steamxr_json = steamvr / "steamxr_linux64.json"
            steamxr_json.write_text('{"runtime": {}}\n', encoding="utf-8")

            res = subprocess.run(
                [str(VR_RUN), "/usr/bin/env"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn(f"XR_RUNTIME_JSON={steamxr_json}", res.stdout)
            self.assertNotIn("VR_OVERRIDE=", res.stdout)
            openvr_file = tmp_path / ".config" / "openvr" / "openvrpaths.vrpath"
            data = json.loads(openvr_file.read_text(encoding="utf-8"))
            self.assertEqual(data["runtime"], [str(steamvr)])

    def test_amd_radv_perftest_scrubs_lowlatency_video_flags_and_preserves_custom_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            dgpu = tmp_path / "drm" / "card1" / "device"
            dgpu.mkdir(parents=True)
            (dgpu / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dgpu / "device").write_text("0x7550\n", encoding="utf-8")
            (dgpu / "mem_info_vram_total").write_text("17179869184\n", encoding="utf-8")
            (dgpu / "boot_vga").write_text("0\n", encoding="utf-8")

            # Global lowlatencydec,lowlatencyenc + RADV_EXPERIMENTAL must be scrubbed cleanly (dead sam is not injected)
            env_ll = {
                **env,
                "RADV_PERFTEST": "lowlatencydec,lowlatencyenc,sam",
                "RADV_EXPERIMENTAL": "video_decode,video_encode",
            }
            res_ll = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_ll,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_ll.returncode, 0, res_ll.stderr)
            self.assertNotIn("RADV_PERFTEST=", res_ll.stdout)
            self.assertNotIn("lowlatency", res_ll.stdout)
            self.assertNotIn("RADV_EXPERIMENTAL=", res_ll.stdout)

            # Non-video custom tokens are preserved while lowlatencyenc and dead sam are stripped
            env_custom = {
                **env,
                "RADV_PERFTEST": "gpl,lowlatencyenc,sam,nggc",
            }
            res_custom = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_custom,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_custom.returncode, 0, res_custom.stderr)
            self.assertIn("RADV_PERFTEST=gpl,nggc\n", res_custom.stdout)

            # Opt-out escape hatch preserves inherited video flags verbatim
            env_keep = {**env_ll, "VR_KEEP_RADV_VIDEO_FLAGS": "1"}
            res_keep = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_keep,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_keep.returncode, 0, res_keep.stderr)
            self.assertIn("RADV_PERFTEST=lowlatencydec,lowlatencyenc,sam", res_keep.stdout)
            self.assertIn("RADV_EXPERIMENTAL=video_decode,video_encode", res_keep.stdout)

    def test_amd_vr_power_profile_lifecycle_via_lact_and_sysfs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"

            dgpu = tmp_path / "drm" / "card1" / "device"
            dgpu.mkdir(parents=True)
            (dgpu / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dgpu / "device").write_text("0x7550\n", encoding="utf-8")
            (dgpu / "mem_info_vram_total").write_text("17179869184\n", encoding="utf-8")
            (dgpu / "boot_vga").write_text("0\n", encoding="utf-8")
            (dgpu / "power_dpm_force_performance_level").write_text("auto\n", encoding="utf-8")
            (dgpu / "pp_power_profile_mode").write_text(
                "PROFILE_INDEX(NAME) CLOCK_TYPE(NAME)\n"
                " 0 BOOTUP_DEFAULT*:\n"
                " 4 VR :\n",
                encoding="utf-8",
            )

            # 1) Direct writable sysfs mode (no usable LACT 'VR' profile): switches to manual + 4,
            # restores on exit. A stub 'lact' that lists no profiles shadows any host-installed LACT
            # (/usr/bin/lact) so this branch is deterministic on machines that have a real VR profile.
            stub_bin = tmp_path / "no-vr-profile-bin"
            stub_bin.mkdir()
            _write_exe(
                stub_bin / "lact",
                '''#!/bin/sh
case "$1 $2 $3" in
  "cli profile list")
    printf "Default\\n"
    ;;
  *)
    exit 1
    ;;
esac
''',
            )
            env_sysfs = {**env, "PATH": f"{stub_bin}:/usr/bin:/bin"}
            res_dry_sysfs = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_sysfs,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_sysfs.returncode, 0, res_dry_sysfs.stderr)
            self.assertIn("AMD VR power profile: enabled (sysfs VR index 4)", res_dry_sysfs.stdout)

            # Verify mid-run sysfs state is 'manual' + '4', and restored to 'auto' + '0' on exit
            check_script = (
                f"cat {dgpu / 'power_dpm_force_performance_level'}; "
                f"cat {dgpu / 'pp_power_profile_mode'}"
            )
            res_sysfs = subprocess.run(
                [str(VR_RUN), "/bin/sh", "-c", check_script],
                env=env_sysfs,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_sysfs.returncode, 0, res_sysfs.stderr)
            self.assertEqual(res_sysfs.stdout.splitlines(), ["manual", "4"])
            self.assertEqual((dgpu / "power_dpm_force_performance_level").read_text(encoding="utf-8").strip(), "auto")
            self.assertEqual((dgpu / "pp_power_profile_mode").read_text(encoding="utf-8").strip(), "0")

            # 2) Mock LACT with a 'VR' profile takes precedence and restores previous profile on exit
            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            lact_log = tmp_path / "lact.log"
            _write_exe(
                mock_bin / "lact",
                f'''#!/bin/sh
case "$1 $2 $3" in
  "cli profile list")
    printf "Default\\nVR\\n"
    ;;
  "cli profile get")
    printf "Default\\n"
    ;;
  "cli profile set")
    printf "set:%s\\n" "$4" >> "{lact_log}"
    ;;
esac
''',
            )
            env_lact = {**env, "PATH": f"{mock_bin}:/usr/bin:/bin"}
            res_dry_lact = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_lact,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_lact.returncode, 0, res_dry_lact.stderr)
            self.assertIn("AMD VR power profile: enabled (lact VR profile)", res_dry_lact.stdout)

            res_lact = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_lact,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_lact.returncode, 0, res_lact.stderr)
            self.assertEqual(lact_log.read_text(encoding="utf-8").splitlines(), ["set:VR", "set:Default"])

    def test_wivrn_diagnostics(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"
            env["VR_NO_DIALOG"] = "1"

            xrizer = tmp_path / "opt" / "xrizer"
            xrizer.mkdir(parents=True)

            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()
            env_mock = {**env, "PATH": f"{mock_bin}:/usr/bin:/bin"}

            # 1) Failed service with missing shared library
            _write_exe(
                mock_bin / "systemctl",
                '''#!/bin/sh
case "$*" in
  *"show -p LoadState"*)
    printf "loaded\\n"
    exit 0
    ;;
  *"is-active"*"wivrn.service"*)
    printf "failed\\n"
    exit 3
    ;;
  *"show -p ExecMainStatus"*)
    printf "127\\n"
    exit 0
    ;;
  *)
    exit 1
    ;;
esac
''',
            )
            _write_exe(
                mock_bin / "journalctl",
                '''#!/bin/sh
printf "/usr/bin/wivrn-server: error while loading shared libraries: libboost_iostreams.so.1.92.0: cannot open shared object file: No such file or directory\\n"
''',
            )
            _write_exe(mock_bin / "pgrep", "#!/bin/sh\nexit 1\n")

            res_dry_failed = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_failed.returncode, 0, res_dry_failed.stderr)
            self.assertIn(
                "not-ready (wivrn.service failed: missing libboost_iostreams.so.1.92.0; rebuild wivrn-server)",
                res_dry_failed.stdout,
            )

            res_run_failed = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_run_failed.returncode, 1)
            self.assertIn("libboost_iostreams.so.1.92.0", res_run_failed.stderr)
            self.assertIn("rebuild", res_run_failed.stderr.lower())
            self.assertIn("105", res_run_failed.stderr)

            # 2) Active service waiting for headset connection
            _write_exe(
                mock_bin / "systemctl",
                '''#!/bin/sh
case "$*" in
  *"show -p LoadState"*)
    printf "loaded\\n"
    exit 0
    ;;
  *"is-active"*"wivrn.service"*)
    printf "active\\n"
    exit 0
    ;;
  *)
    exit 1
    ;;
esac
''',
            )
            _write_exe(mock_bin / "pgrep", "#!/bin/sh\nexit 0\n")

            res_dry_active = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_active.returncode, 0, res_dry_active.stderr)
            self.assertIn("waiting for headset connection", res_dry_active.stdout)

            res_run_active = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_run_active.returncode, 1)
            self.assertIn("no headset is connected", res_run_active.stderr)
            self.assertIn("105", res_run_active.stderr)

            # 3) Inactive service
            _write_exe(
                mock_bin / "systemctl",
                '''#!/bin/sh
case "$*" in
  *"show -p LoadState"*)
    printf "loaded\\n"
    exit 0
    ;;
  *"is-active"*"wivrn.service"*)
    printf "inactive\\n"
    exit 3
    ;;
  *)
    exit 1
    ;;
esac
''',
            )
            _write_exe(mock_bin / "pgrep", "#!/bin/sh\nexit 1\n")

            res_dry_inactive = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_inactive.returncode, 0, res_dry_inactive.stderr)
            self.assertIn("not-ready (wivrn.service inactive)", res_dry_inactive.stdout)

            res_run_inactive = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_run_inactive.returncode, 1)
            self.assertIn("systemctl --user start wivrn.service", res_run_inactive.stderr)
            self.assertIn("105", res_run_inactive.stderr)

            # 4) Stale missing-lib log followed by Address already in use (exit 1)
            _write_exe(
                mock_bin / "systemctl",
                '''#!/bin/sh
case "$*" in
  *"show -p LoadState"*)
    printf "loaded\\n"
    exit 0
    ;;
  *"is-active"*"wivrn.service"*)
    printf "failed\\n"
    exit 3
    ;;
  *"show -p ExecMainStatus"*)
    printf "1\\n"
    exit 0
    ;;
  *)
    exit 1
    ;;
esac
''',
            )
            _write_exe(
                mock_bin / "journalctl",
                '''#!/bin/sh
printf "/usr/bin/wivrn-server: error while loading shared libraries: libboost_iostreams.so.1.92.0: cannot open shared object file: No such file or directory\\n"
printf "ERROR [ipc_server_main] Failed to bind socket: Address already in use\\n"
''',
            )
            _write_exe(mock_bin / "pgrep", "#!/bin/sh\nexit 1\n")

            res_dry_stale = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry_stale.returncode, 0, res_dry_stale.stderr)
            self.assertIn("not-ready (wivrn.service failed: exit 1)", res_dry_stale.stdout)
            self.assertNotIn("libboost_iostreams", res_dry_stale.stdout)
            self.assertNotIn("rebuild wivrn-server", res_dry_stale.stdout)

            res_run_stale = subprocess.run(
                [str(VR_RUN), "/bin/true"],
                env=env_mock,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_run_stale.returncode, 1)
            self.assertIn("Address already in use", res_run_stale.stderr)
            self.assertIn("exit 1", res_run_stale.stderr)
            self.assertNotIn("libboost_iostreams", res_run_stale.stderr)
            self.assertNotIn("Missing shared library", res_run_stale.stderr)
            self.assertIn("105", res_run_stale.stderr)

    def test_scrubs_mako_and_spatial_sound_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = {
                **self._clean_env(tmp_path),
                "VR_AUTO_MODE": "0",
                "VR_AMD_POWER_PROFILE": "0",
                "ENABLE_MAKO": "1",
                "ENABLE_MAKO_SPATIAL_SCALING": "1",
                "PROTON_SPATIAL_SOUND": "1",
                "WINE_SPATIAL_SOUND": "1",
            }
            res_dry = subprocess.run(
                [str(VR_RUN), "--dry-run"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_dry.returncode, 0, res_dry.stderr)
            self.assertIn("DISABLE_MAKO=1", res_dry.stdout)
            self.assertNotIn("ENABLE_MAKO=", res_dry.stdout)
            self.assertNotIn("ENABLE_MAKO_SPATIAL_SCALING=", res_dry.stdout)
            self.assertNotIn("PROTON_SPATIAL_SOUND=", res_dry.stdout)
            self.assertNotIn("WINE_SPATIAL_SOUND=", res_dry.stdout)

            # Verify real execution path also scrubs them
            res_exec = subprocess.run(
                [
                    str(VR_RUN),
                    "/bin/sh",
                    "-c",
                    'printf "MAKO=%s SCALING=%s DMAKO=%s PS=%s WS=%s\\n" '
                    '"${ENABLE_MAKO:-unset}" "${ENABLE_MAKO_SPATIAL_SCALING:-unset}" '
                    '"${DISABLE_MAKO:-unset}" "${PROTON_SPATIAL_SOUND:-unset}" '
                    '"${WINE_SPATIAL_SOUND:-unset}"',
                ],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_exec.returncode, 0, res_exec.stderr)
            self.assertIn("MAKO=unset SCALING=unset DMAKO=1 PS=unset WS=unset", res_exec.stdout)

    def test_wivrn_encoder_config_inspection_and_amd_vaapi_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._clean_env(tmp_path)
            env["VR_AUTO_MODE"] = "0"
            env["VR_AMD_POWER_PROFILE"] = "0"

            # Fake AMD GPU sysfs + ready WiVRn socket
            drm_dir = tmp_path / "drm" / "card1" / "device"
            drm_dir.mkdir(parents=True)
            (drm_dir / "vendor").write_text("0x1002\n", encoding="utf-8")
            (drm_dir / "device").write_text("0x7550\n", encoding="utf-8")
            (drm_dir / "mem_info_vram_total").write_text("17179869184\n", encoding="utf-8")
            (drm_dir / "boot_vga").write_text("0\n", encoding="utf-8")
            env["VR_RUN_DRM_DIR"] = str(tmp_path / "drm")
            env["VR_BACKEND"] = "wivrn"

            rt_wivrn = Path(env["XDG_RUNTIME_DIR"]) / "wivrn"
            rt_wivrn.mkdir(parents=True)
            sock_path = rt_wivrn / "comp_ipc"
            import socket
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            srv.bind(str(sock_path))
            try:
                cfg = tmp_path / "wivrn-config.json"
                env["VR_RUN_WIVRN_CONFIG"] = str(cfg)

                # (a) Clean vulkan + h265 10-bit
                cfg.write_text(
                    '{"bit-depth": 10, "encoder": {"encoder": "vulkan", "codec": "h265"}}\n',
                    encoding="utf-8",
                )
                res_ok = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
                self.assertIn("WiVRn encoder: vulkan (h265, 10-bit)", res_ok.stdout)
                self.assertNotIn("[WARN:", res_ok.stdout)

                # (b) vaapi on AMD GPU warns in both --dry-run and real launch stderr
                cfg.write_text(
                    '{"bit-depth": 10, "encoder": {"encoder": "vaapi", "codec": "h265"}}\n',
                    encoding="utf-8",
                )
                res_va = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_va.returncode, 0, res_va.stderr)
                self.assertIn("WiVRn encoder: vaapi (h265, 10-bit)", res_va.stdout)
                self.assertIn("[WARN:", res_va.stdout)
                self.assertIn("prefer vulkan + h265 10-bit", res_va.stdout)

                res_va_exec = subprocess.run(
                    [str(VR_RUN), "/bin/true"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_va_exec.returncode, 0, res_va_exec.stderr)
                self.assertIn("[vr-run] WARN:", res_va_exec.stderr)
                self.assertIn("prefer vulkan + h265 10-bit", res_va_exec.stderr)

                # (c) list encoder config containing vaapi
                cfg.write_text(
                    '{"bit-depth": 10, "encoder": [{"encoder": "vulkan", "codec": "h265"}, {"encoder": "vaapi", "codec": "h265"}]}\n',
                    encoding="utf-8",
                )
                res_list = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_list.returncode, 0, res_list.stderr)
                self.assertIn("vaapi (h265, 10-bit)", res_list.stdout)
                self.assertIn("prefer vulkan + h265 10-bit", res_list.stdout)

                # (d) malformed JSON warns cleanly
                cfg.write_text("{not-json\n", encoding="utf-8")
                res_bad = subprocess.run(
                    [str(VR_RUN), "--dry-run"],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(res_bad.returncode, 0, res_bad.stderr)
                self.assertIn("invalid config.json", res_bad.stdout)
                self.assertIn("[WARN:", res_bad.stdout)
            finally:
                srv.close()


if __name__ == "__main__":
    unittest.main()
