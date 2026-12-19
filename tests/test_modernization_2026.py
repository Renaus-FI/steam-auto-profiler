"""Regression tests for December 2026 modernization, guards, and updater fixes."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
BIN_DIR = REPO_ROOT / "bin"
DETECT_BIN = str(BIN_DIR / "steam-auto-detect")
RUN_BIN = str(BIN_DIR / "steam-auto-run")
UPDATER_BIN = str(BIN_DIR / "steam-auto-proton-update")
UI_BIN = str(BIN_DIR / "steam-auto-ui")


def _base_env(tmp_path: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "HOME": str(tmp_path),
            "XDG_CONFIG_HOME": str(tmp_path / "cfg"),
            "XDG_STATE_HOME": str(tmp_path / "state"),
            "XDG_DATA_HOME": str(tmp_path / "data"),
            "WAYLAND_DISPLAY": "wayland-0",
            "XDG_SESSION_TYPE": "wayland",
            "NO_GUI": "1",
            "SAP_USB_DIR": str(tmp_path / "empty-usb"),
            "SAP_DRM_DIR": str(tmp_path / "drm"),
            "SAP_DEFAULT_AUDIO_SINK": "virtual_speakers_sink",
        }
    )
    for k in (
        "PROTON_ENABLE_WAYLAND", "PROTON_USE_WAYLAND", "PROTON_FSR4_MODEL", "FSR4_MODEL",
        "PROTON_SPATIAL_SOUND", "SPATIAL_SOUND", "USE_SPATIAL_SOUND", "PROTON_DXVK_SAREK",
        "DXVK_NO_HDR", "DXVK_HDR", "DXIL_SPIRV_CONFIG", "SAP_PROTON_VERSION",
        "SAP_PROTON_FLAVOR", "SAP_VULKAN_API_VERSION", "XWAYLAND", "USE_XWAYLAND",
    ):
        env.pop(k, None)
    if extra:
        env.update(extra)
    return env


def _write_fake_gpu(drm_dir: Path, vendor: str, pci_id: str) -> None:
    dev = drm_dir / "card0" / "device"
    dev.mkdir(parents=True, exist_ok=True)
    (dev / "vendor").write_text(f"{vendor}\n", encoding="utf-8")
    (dev / "uevent").write_text(f"PCI_ID={pci_id}\n", encoding="utf-8")


class TestProtonUpdaterToolchainAndCatchup(unittest.TestCase):
    def test_toolchain_selection_gcc_default_vs_llvm(self):
        import importlib.machinery
        import importlib.util

        loader = importlib.machinery.SourceFileLoader("sap_updater_mod", UPDATER_BIN)
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)

        releases = [
            {
                "tag_name": "cachyos-11.0-20261204-slr",
                "prerelease": False,
                "draft": False,
                "published_at": "2026-12-16T20:00:00Z",
                "assets": [
                    {
                        "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3.tar.xz",
                        "browser_download_url": "https://example.invalid/gcc.tar.xz",
                    },
                    {
                        "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3.sha512sum",
                        "browser_download_url": "https://example.invalid/gcc.sha512sum",
                    },
                    {
                        "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3-llvm.tar.xz",
                        "browser_download_url": "https://example.invalid/llvm.tar.xz",
                    },
                    {
                        "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3-llvm.sha512sum",
                        "browser_download_url": "https://example.invalid/llvm.sha512sum",
                    },
                ],
            }
        ]
        sel_gcc = mod.select_release_and_assets(releases, "stable", "x86_64_v3")
        self.assertIsNotNone(sel_gcc)
        self.assertEqual(sel_gcc["toolchain"], "gcc")
        self.assertFalse(sel_gcc["tar_asset"]["name"].endswith("-llvm.tar.xz"))

        sel_llvm = mod.select_release_and_assets(releases, "stable", "x86_64_v3", toolchain="llvm")
        self.assertIsNotNone(sel_llvm)
        self.assertEqual(sel_llvm["toolchain"], "llvm")
        self.assertTrue(sel_llvm["tar_asset"]["name"].endswith("-llvm.tar.xz"))

    def test_referenced_lagging_slot_activates_staged_build_even_when_system_caught_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            compat = t / "compat"
            store = t / "store"
            builds = store / "builds"
            sys_dir = t / "sys"
            old_b = builds / "proton-cachyos-11.0-20261203-slr-x86_64_v3"
            new_b = builds / "proton-cachyos-11.0-20261204-slr-x86_64_v3"
            sys_b = sys_dir / "proton-cachyos-slr"
            for d, ver in (
                (old_b, "1797191723 cachyos-11.0-20261203-slr\n"),
                (new_b, "1797400000 cachyos-11.0-20261204-slr\n"),
                (sys_b, "1797400000 cachyos-11.0-20261204-slr\n"),
            ):
                d.mkdir(parents=True)
                (d / "version").write_text(ver, encoding="utf-8")
                (d / "toolmanifest.vdf").write_text('"manifest"\n{\n  "require_tool_appid" "1628350"\n}\n', encoding="utf-8")
                (d / "proton").write_text("#!/bin/sh\n", encoding="utf-8")
                (d / "compatibilitytool.vdf").write_text('"compatibilitytools" {}\n', encoding="utf-8")
            compat.mkdir(parents=True)
            slot = compat / "proton-cachyos-auto-slr"
            slot.symlink_to(os.path.relpath(old_b, compat))

            cfg_vdf = t / "config.vdf"
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
                '        "CompatToolMapping"\n        {\n          "0"\n          {\n'
                '            "name" "proton-cachyos-auto-slr"\n          }\n        }\n'
                '      }\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            releases = [
                {
                    "tag_name": "cachyos-11.0-20261204-slr",
                    "prerelease": False,
                    "draft": False,
                    "published_at": "2026-12-16T20:00:00Z",
                    "assets": [
                        {
                            "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3.tar.xz",
                            "browser_download_url": "https://example.invalid/new.tar.xz",
                        },
                        {
                            "name": "proton-cachyos-11.0-20261204-slr-x86_64_v3.sha512sum",
                            "browser_download_url": "https://example.invalid/new.sha512sum",
                        },
                    ],
                }
            ]
            rel_file = t / "releases.json"
            rel_file.write_text(json.dumps(releases), encoding="utf-8")
            res = subprocess.run(
                [
                    sys.executable, UPDATER_BIN,
                    "--config", str(t / "updater.conf"),
                    "--compat-dir", str(compat),
                    "--store-dir", str(store),
                    "--system-compat-dir", str(sys_dir),
                    "--steam-config-vdf", str(cfg_vdf),
                    "--releases-file", str(rel_file),
                    "--arch", "x86_64_v3",
                    "--ignore-running",
                    "--json",
                ],
                capture_output=True, text=True, check=True,
            )
            payload = json.loads(res.stdout)
            self.assertEqual(payload["action"], "activated_staged")
            self.assertEqual(slot.resolve(), new_b.resolve())


class TestModernization2026Rules(unittest.TestCase):
    def test_finals_369_version_aware_xwayland_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            r_hit = subprocess.run(
                [DETECT_BIN, "--inspect", "--json", "2073850"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_PROTON_VERSION": "1797400000 cachyos-11.0-20261204-slr"}),
                capture_output=True, text=True, check=True,
            )
            self.assertTrue(json.loads(r_hit.stdout)["xwayland"])

            r_fixed = subprocess.run(
                [DETECT_BIN, "--inspect", "--json", "2073850"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_PROTON_VERSION": "1798000000 cachyos-11.0-20261210-slr"}),
                capture_output=True, text=True, check=True,
            )
            self.assertFalse(json.loads(r_fixed.stdout)["xwayland"])

            r_override = subprocess.run(
                [RUN_BIN, "--dry-run", "2073850"],
                env=_base_env(t, {
                    "SAP_PROTON_FLAVOR": "proton-cachyos-slr",
                    "SAP_PROTON_VERSION": "1797400000 cachyos-11.0-20261204-slr",
                    "XWAYLAND": "0",
                }),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_ENABLE_WAYLAND=1", r_override.stdout)

    def test_spatial_sound_headphone_auto_and_dxvk_sarek_gating(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            r_hp = subprocess.run(
                [RUN_BIN, "--dry-run", "999001"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_SPATIAL_SOUND=1", r_hp.stdout)

            r_spk = subprocess.run(
                [RUN_BIN, "--dry-run", "999001"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_speakers_sink"}),
                capture_output=True, text=True, check=True,
            )
            self.assertNotIn("PROTON_SPATIAL_SOUND=1", r_spk.stdout)

            r_sarek = subprocess.run(
                [RUN_BIN, "--dry-run", "999001"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_VULKAN_API_VERSION": "1.2"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_DXVK_SAREK=1", r_sarek.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=0", r_sarek.stdout)

            r_sarek_ac = subprocess.run(
                [RUN_BIN, "--dry-run", "730"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_VULKAN_API_VERSION": "1.2"}),
                capture_output=True, text=True, check=True,
            )
            self.assertNotIn("PROTON_DXVK_SAREK=1", r_sarek_ac.stdout)

    def test_rdna3_fsr4_model_strips_wmma_workaround_and_intel_disables_vkd3d_lowlatency(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:744C")
            r_r3 = subprocess.run(
                [RUN_BIN, "--dry-run", "999002"],
                env=_base_env(t, {
                    "SAP_PROTON_FLAVOR": "proton-cachyos-slr",
                    "PROTON_FSR4_MODEL": "int8",
                    "DXIL_SPIRV_CONFIG": "wmma_rdna3_workaround",
                }),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_FSR4_UPGRADE=1", r_r3.stdout)
            self.assertIn("PROTON_FSR4_RDNA3_UPGRADE=1", r_r3.stdout)
            self.assertIn("PROTON_FSR4_MODEL=int8", r_r3.stdout)
            self.assertIn("FSR4_MODEL=int8", r_r3.stdout)
            self.assertNotIn("wmma_rdna3_workaround", r_r3.stdout)

            _write_fake_gpu(t / "drm", "0x8086", "8086:56A0")
            r_intel = subprocess.run(
                [RUN_BIN, "--dry-run", "999003"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", r_intel.stdout)

    def test_dxvk_no_hdr_hygiene(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            r = subprocess.run(
                [RUN_BIN, "--dry-run", "999004"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "DXVK_NO_HDR": "1"}),
                capture_output=True, text=True, check=True,
            )
            self.assertNotIn("\nDXVK_HDR=1\n", f"\n{r.stdout}\n")

    def test_native_linux_clears_compat_tokens_and_ui_finals_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            r_nat = subprocess.run(
                [DETECT_BIN, "--inspect", "--json", "570"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "native"}),
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(json.loads(r_nat.stdout)["proton_add_config"], "")

            import importlib.machinery
            import importlib.util

            loader = importlib.machinery.SourceFileLoader("sap_ui_mod", UI_BIN)
            spec = importlib.util.spec_from_loader(loader.name, loader)
            ui = importlib.util.module_from_spec(spec)
            loader.exec_module(ui)
            self.assertIn("4690330", ui.IGNORED_APPIDS)
            backend = ui.ProfilerBackend()
            cfg = t / "config.vdf"
            cfg.write_text(
                '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
                '        "CompatToolMapping"\n        {\n          "2073850"\n          {\n'
                '            "name" "proton-cachyos-slr"\n          }\n        }\n'
                '      }\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            with patch.object(backend, "_resolve_compat_tool_version", return_value="1797400000 cachyos-11.0-20261204-slr"):
                warn = backend.check_title_compat_warning("2073850", config_vdf=cfg)
            self.assertIsNotNone(warn)
            self.assertIn("#369", warn)

    def test_low_latency_first_defaults_and_opt_in_mlfg(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            # (a) Default/auto mode keeps FSR4 upscaling on, FG off, and low-latency active
            r_def = subprocess.run(
                [RUN_BIN, "--dry-run", "999010"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_FSR4_UPGRADE=1", r_def.stdout)
            self.assertIn("PROTON_MLFG_UPGRADE=0", r_def.stdout)
            self.assertIn("MLFG_UPGRADE=0", r_def.stdout)
            self.assertIn("DISABLE_AFMF=1", r_def.stdout)
            self.assertIn("PROTON_DXVK_LOWLATENCY=1", r_def.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=1", r_def.stdout)
            self.assertIn("VKD3D_LOW_LATENCY_OFFSET=150", r_def.stdout)
            self.assertNotIn("mlfg", r_def.stdout.split("Compat tokens:")[1].splitlines()[0])

            # (b) Explicit opt-in PROTON_MLFG_UPGRADE=1 works on non-AC and disables vkd3d-low-latency
            r_mlfg = subprocess.run(
                [RUN_BIN, "--dry-run", "999010"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "PROTON_MLFG_UPGRADE": "1"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_MLFG_UPGRADE=1", r_mlfg.stdout)
            self.assertIn("MLFG_UPGRADE=1", r_mlfg.stdout)
            self.assertIn("PROTON_VKD3D_LOWLATENCY=0", r_mlfg.stdout)

            # Anti-cheat title still blocks explicit PROTON_MLFG_UPGRADE=1
            r_ac = subprocess.run(
                [RUN_BIN, "--dry-run", "730"],
                env=_base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "PROTON_MLFG_UPGRADE": "1"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("PROTON_MLFG_UPGRADE=0", r_ac.stdout)
            self.assertIn("VKD3D_LOW_LATENCY_OFFSET=200", r_ac.stdout)

    def test_dxvk_config_non_clobbering_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            r = subprocess.run(
                [RUN_BIN, "--dry-run", "999011"],
                env=_base_env(t, {
                    "SAP_PROTON_FLAVOR": "proton-cachyos-slr",
                    "DXVK_CONFIG": "dxgi.maxDeviceMemory = 16384",
                    "DXVK_LOW_LATENCY_OFFSET": "120",
                    "DXVK_LOW_LATENCY_ALLOW_CPU_OVERLAP": "0",
                }),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("DXVK_CONFIG=dxgi.maxDeviceMemory = 16384; dxvk.lowLatencyOffset = 120; dxvk.lowLatencyAllowCpuFramesOverlap = False", r.stdout)

    def test_sync_sanitize_strips_ignored_runtime_4690330(self):
        sync_bin = str(BIN_DIR / "steam-auto-sync")
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            steam_root = t / ".local/share/Steam"
            (steam_root / "steamapps").mkdir(parents=True)
            (steam_root / "steamapps/appmanifest_4690330.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"4690330"\n\t"name"\t\t"Legacy Steam Runtime"\n}\n',
                encoding="utf-8",
            )
            udir = steam_root / "userdata/12345/config"
            udir.mkdir(parents=True)
            vdf = udir / "localconfig.vdf"
            vdf.write_text(
                '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"apps"\n\t\t\t\t{\n\t\t\t\t\t"4690330"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"LaunchOptions"\t\t"steam-auto-run %command%"\n'
                '\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            mock_bin = t / "mock-bin"
            mock_bin.mkdir()
            fake_pgrep = mock_bin / "pgrep"
            fake_pgrep.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            fake_pgrep.chmod(0o755)
            env = _base_env(t)
            env["PATH"] = f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}"
            res = subprocess.run(
                [sys.executable, sync_bin, "--sanitize"],
                env=env,
                capture_output=True, text=True, check=True,
            )
            self.assertIn("4690330", res.stdout)
            updated = vdf.read_text(encoding="utf-8")
            self.assertIn('"LaunchOptions"\t\t""', updated)
            self.assertNotIn("steam-auto-run", updated)


if __name__ == "__main__":
    unittest.main()
