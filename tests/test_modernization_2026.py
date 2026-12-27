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

    def _write_mock_audio_tools(self, mock_bin: Path, default_sink: str, pactl_sinks: str, pw_dump_json: str, pw_link_out: str = "") -> None:
        mock_bin.mkdir(parents=True, exist_ok=True)
        pactl = mock_bin / "pactl"
        pactl.write_text(
            "#!/bin/sh\n"
            "if [ \"$1\" = \"get-default-sink\" ]; then\n"
            f"  printf '%s\\n' '{default_sink}'\n"
            "  exit 0\n"
            "fi\n"
            "if [ \"$1\" = \"list\" ] && [ \"$2\" = \"sinks\" ]; then\n"
            f"  cat <<'EOF'\n{pactl_sinks}\nEOF\n"
            "  exit 0\n"
            "fi\n"
            "exit 1\n",
            encoding="utf-8",
        )
        pactl.chmod(0o755)
        pwdump = mock_bin / "pw-dump"
        pwdump.write_text(f"#!/bin/sh\ncat <<'EOF'\n{pw_dump_json}\nEOF\n", encoding="utf-8")
        pwdump.chmod(0o755)
        pwlink = mock_bin / "pw-link"
        pwlink.write_text(f"#!/bin/sh\ncat <<'EOF'\n{pw_link_out}\nEOF\n", encoding="utf-8")
        pwlink.chmod(0o755)

    def test_spatial_audio_metadata_reasons_and_virtual_parent_tracing(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            mock_bin = t / "mock-bin"

            # 1. Direct device.form-factor = "headphone"
            self._write_mock_audio_tools(
                mock_bin,
                "generic_eq_sink",
                "Sink #10\n\tName: generic_eq_sink\n\tDescription: Generic EQ\n\tProperties:\n\t\tdevice.form_factor = \"headphone\"\n\t\tnode.virtual = \"true\"\n",
                json.dumps([{
                    "id": 10,
                    "type": "PipeWire:Interface:Node",
                    "info": {"props": {"media.class": "Audio/Sink", "node.name": "generic_eq_sink", "device.form-factor": "headphone", "node.virtual": True}},
                }]),
            )
            env = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr"})
            env.pop("SAP_DEFAULT_AUDIO_SINK", None)
            env["PATH"] = f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}"
            r_ff = subprocess.run([RUN_BIN, "--dry-run", "999010"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=1", r_ff.stdout)
            self.assertIn("WINE_SPATIAL_SOUND=1", r_ff.stdout)
            self.assertIn("spatialsound", r_ff.stdout)
            self.assertIn("reason=form-factor", r_ff.stdout)

            # 2. Direct device.icon-name = "audio-headphones"
            self._write_mock_audio_tools(
                mock_bin,
                "generic_out_sink",
                "Sink #11\n\tName: generic_out_sink\n\tDescription: Generic Output\n\tProperties:\n\t\tdevice.icon_name = \"audio-headphones\"\n",
                "[]",
            )
            r_icon = subprocess.run([DETECT_BIN, "--json", "999010"], env=env, capture_output=True, text=True, check=True)
            d_icon = json.loads(r_icon.stdout)
            self.assertTrue(d_icon["headphone_sink"])
            self.assertEqual(d_icon["spatial_reason"], "icon")

            # 3. Active Port: analog-output-headphones
            self._write_mock_audio_tools(
                mock_bin,
                "generic_port_sink",
                "Sink #12\n\tName: generic_port_sink\n\tDescription: Analog Out\n\tActive Port: analog-output-headphones\n",
                "[]",
            )
            r_port = subprocess.run([DETECT_BIN, "--json", "999010"], env=env, capture_output=True, text=True, check=True)
            d_port = json.loads(r_port.stdout)
            self.assertTrue(d_port["headphone_sink"])
            self.assertEqual(d_port["spatial_reason"], "port")

            # 4. Speaker sink / missing metadata -> strictly 0
            self._write_mock_audio_tools(
                mock_bin,
                "generic_dac_sink",
                "Sink #13\n\tName: generic_dac_sink\n\tDescription: USB DAC\n\tProperties:\n\t\tdevice.form_factor = \"speaker\"\n",
                "[]",
            )
            r_spk = subprocess.run([RUN_BIN, "--dry-run", "999010"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=0", r_spk.stdout)
            self.assertIn("WINE_SPATIAL_SOUND=0", r_spk.stdout)
            self.assertNotIn("spatialsound", r_spk.stdout)

            # 5. Virtual filter-chain sink inheriting headphone vs speaker from downstream parent
            pw_hp_parent = json.dumps([
                {"id": 20, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Audio/Sink", "node.name": "virt_peq_sink", "node.virtual": True, "node.link-group": "filter-chain-1"}}},
                {"id": 21, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Stream/Output/Audio", "node.name": "output.virt_peq", "node.link-group": "filter-chain-1", "target.object": "phys_hp_sink"}}},
                {"id": 22, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Audio/Sink", "node.name": "phys_hp_sink", "device.form-factor": "headphone"}}},
            ])
            self._write_mock_audio_tools(
                mock_bin,
                "virt_peq_sink",
                "Sink #20\n\tName: virt_peq_sink\n\tDescription: Virtual PEQ\n\tProperties:\n\t\tnode.virtual = \"true\"\n\n"
                "Sink #22\n\tName: phys_hp_sink\n\tDescription: USB Headset\n\tProperties:\n\t\tdevice.form_factor = \"headphone\"\n",
                pw_hp_parent,
            )
            r_parent_hp = subprocess.run([RUN_BIN, "--dry-run", "999010"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=1", r_parent_hp.stdout)
            self.assertIn("reason=parent-target", r_parent_hp.stdout)
            self.assertIn("parent=phys_hp_sink", r_parent_hp.stdout)

            # --doctor emits actionable capture.props hint for untagged virtual sink
            r_doc = subprocess.run([RUN_BIN, "--doctor"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("device.form-factor = \"headphone\"", r_doc.stdout)
            self.assertIn("capture.props", r_doc.stdout)

            # Virtual sink inheriting speaker via pw-link -l fallback
            pw_spk_parent = json.dumps([
                {"id": 30, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Audio/Sink", "node.name": "virt_spk_sink", "node.virtual": True, "node.link-group": "filter-chain-2"}}},
                {"id": 31, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Stream/Output/Audio", "node.name": "output.virt_spk", "node.link-group": "filter-chain-2"}}},
                {"id": 32, "type": "PipeWire:Interface:Node", "info": {"props": {"media.class": "Audio/Sink", "node.name": "phys_spk_sink", "device.form-factor": "speaker"}}},
            ])
            self._write_mock_audio_tools(
                mock_bin,
                "virt_spk_sink",
                "Sink #30\n\tName: virt_spk_sink\n\tDescription: Virtual EQ\n\nSink #32\n\tName: phys_spk_sink\n\tDescription: Studio Monitors\n",
                pw_spk_parent,
                "output.virt_spk:output_FL\n  |-> phys_spk_sink:playback_FL\n",
            )
            r_parent_spk = subprocess.run([RUN_BIN, "--dry-run", "999010"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=0", r_parent_spk.stdout)
            self.assertIn("reason=speaker", r_parent_spk.stdout)
            self.assertIn("parent=phys_spk_sink", r_parent_spk.stdout)

    def test_spatial_precedence_binaural_594650_and_proton_stripping(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            cfg_dir = t / ".config/steam-auto-profiler"
            prof_dir = cfg_dir / "profiles"
            prof_dir.mkdir(parents=True)
            (cfg_dir / "config.env").write_text("USE_SPATIAL_SOUND=0\n", encoding="utf-8")
            (prof_dir / "999020.env").write_text("USE_SPATIAL_SOUND=1\n", encoding="utf-8")

            env_base = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})
            # Profile overrides global config.env
            r_prof = subprocess.run([RUN_BIN, "--dry-run", "999020"], env=env_base, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=1", r_prof.stdout)
            self.assertIn("WINE_SPATIAL_SOUND=1", r_prof.stdout)

            # Explicit launch env overrides profile
            env_off = dict(env_base)
            env_off["USE_SPATIAL_SOUND"] = "0"
            r_off = subprocess.run([RUN_BIN, "--dry-run", "999020"], env=env_off, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=0", r_off.stdout)
            self.assertIn("WINE_SPATIAL_SOUND=0", r_off.stdout)

            # Built-in binaural title (594650 CrySpatial) stays 0 in auto mode on Proton-CachyOS
            env_hunt = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})
            env_hunt["USE_SPATIAL_SOUND"] = "auto"
            r_hunt = subprocess.run([RUN_BIN, "--dry-run", "594650"], env=env_hunt, capture_output=True, text=True, check=True)
            self.assertIn("PROTON_SPATIAL_SOUND=0", r_hunt.stdout)
            self.assertIn("builtin-binaural", r_hunt.stdout)

            # Valve Proton strips both PROTON_SPATIAL_SOUND and WINE_SPATIAL_SOUND
            env_valve = _base_env(t, {"SAP_PROTON_FLAVOR": "valve-proton", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})
            r_valve = subprocess.run([RUN_BIN, "--dry-run", "999020"], env=env_valve, capture_output=True, text=True, check=True)
            self.assertNotIn("PROTON_SPATIAL_SOUND=", r_valve.stdout)
            self.assertNotIn("WINE_SPATIAL_SOUND=", r_valve.stdout)

    def test_openal_hrtf_opt_in_and_non_clobbering(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            env_hp = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})
            env_hp.pop("ALSOFT_CONF", None)
            env_hp.pop("USE_OPENAL_HRTF", None)

            # Default (auto) on headphones with no existing user config -> writes cache alsoft-headphones.conf (OpenAL 1.25 enums)
            r_def_hp = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_hp, capture_output=True, text=True, check=True)
            d_def_hp = json.loads(r_def_hp.stdout)
            self.assertEqual(d_def_hp["env"].get("ALSOFT_DRIVERS"), "pipewire")
            self.assertEqual(d_def_hp["spatial_audio"]["openal_mode"], "headphones-hrtf")
            hp_conf = t / ".cache/steam-auto-profiler/alsoft-headphones.conf"
            self.assertTrue(hp_conf.is_file())
            hp_text = hp_conf.read_text(encoding="utf-8")
            self.assertIn("stereo-mode = headphones", hp_text)
            self.assertIn("stereo-encoding = hrtf", hp_text)
            self.assertNotIn("hrtf = true", hp_text)

            # Default (auto) on speakers with no existing user config -> writes speaker-safe alsoft-speakers.conf
            env_spk = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_speakers_sink"})
            env_spk.pop("ALSOFT_CONF", None)
            env_spk.pop("USE_OPENAL_HRTF", None)
            r_def_spk = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_spk, capture_output=True, text=True, check=True)
            d_def_spk = json.loads(r_def_spk.stdout)
            self.assertEqual(d_def_spk["spatial_audio"]["openal_mode"], "speakers-basic")
            spk_conf = t / ".cache/steam-auto-profiler/alsoft-speakers.conf"
            self.assertTrue(spk_conf.is_file())
            spk_text = spk_conf.read_text(encoding="utf-8")
            self.assertIn("stereo-mode = speakers", spk_text)
            self.assertIn("stereo-encoding = basic", spk_text)

            # Default (auto) on built-in binaural title (594650 / 730 / 414340) on headphones -> stereo-safe OpenAL + PROTON_SPATIAL_SOUND=0
            for bin_id in ("594650", "730", "414340"):
                r_bin = subprocess.run([RUN_BIN, "--dry-run", "--json", bin_id], env=env_hp, capture_output=True, text=True, check=True)
                d_bin = json.loads(r_bin.stdout)
                self.assertEqual(d_bin["spatial_audio"]["enabled"], 0)
                self.assertTrue(d_bin["spatial_audio"]["builtin_binaural"])
                self.assertEqual(d_bin["spatial_audio"]["openal_mode"], "speakers-basic")

            # Explicit USE_OPENAL_HRTF=0 -> does NOT export ALSOFT_CONF
            env_off = dict(env_hp, USE_OPENAL_HRTF="0")
            r_off = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_off, capture_output=True, text=True, check=True)
            d_off = json.loads(r_off.stdout)
            self.assertEqual(d_off["spatial_audio"]["openal_mode"], "off")
            self.assertNotIn("ALSOFT_CONF", d_off["env"])

            # Existing caller ALSOFT_CONF is never clobbered even under USE_OPENAL_HRTF=1
            env_caller = dict(env_hp, USE_OPENAL_HRTF="1", ALSOFT_CONF="/tmp/custom-user-alsoft.conf")
            r_caller = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_caller, capture_output=True, text=True, check=True)
            d_caller = json.loads(r_caller.stdout)
            self.assertEqual(d_caller["env"].get("ALSOFT_CONF"), "/tmp/custom-user-alsoft.conf")
            self.assertEqual(d_caller["spatial_audio"]["openal_mode"], "caller-conf")

            # Existing ~/.alsoftrc is never clobbered: preserved on headphone sink, overridden via cached ALSOFT_CONF on speakers / binaural
            user_rc = t / ".alsoftrc"
            user_rc.write_text("[general]\nhrtf = true\n", encoding="utf-8")
            r_rc = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_hp, capture_output=True, text=True, check=True)
            d_rc = json.loads(r_rc.stdout)
            self.assertEqual(d_rc["spatial_audio"]["openal_mode"], "user-config")
            self.assertNotIn("ALSOFT_CONF", d_rc["env"])
            self.assertIn("hrtf = true", user_rc.read_text(encoding="utf-8"))

            r_rc_spk = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_spk, capture_output=True, text=True, check=True)
            d_rc_spk = json.loads(r_rc_spk.stdout)
            self.assertEqual(d_rc_spk["spatial_audio"]["openal_mode"], "speakers-basic")
            self.assertTrue(d_rc_spk["env"].get("ALSOFT_CONF", "").endswith("alsoft-speakers.conf"))
            self.assertIn("hrtf = true", user_rc.read_text(encoding="utf-8"))

            r_rc_bin = subprocess.run([RUN_BIN, "--dry-run", "--json", "594650"], env=env_hp, capture_output=True, text=True, check=True)
            d_rc_bin = json.loads(r_rc_bin.stdout)
            self.assertEqual(d_rc_bin["spatial_audio"]["openal_mode"], "speakers-basic")
            self.assertTrue(d_rc_bin["env"].get("ALSOFT_CONF", "").endswith("alsoft-speakers.conf"))

            # Caller ALSOFT_CONF is still respected on speakers even with ~/.alsoftrc present
            env_caller_spk = dict(env_spk, ALSOFT_CONF="/tmp/custom-spk-alsoft.conf")
            r_caller_spk = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_caller_spk, capture_output=True, text=True, check=True)
            d_caller_spk = json.loads(r_caller_spk.stdout)
            self.assertEqual(d_caller_spk["env"].get("ALSOFT_CONF"), "/tmp/custom-spk-alsoft.conf")
            self.assertEqual(d_caller_spk["spatial_audio"]["openal_mode"], "caller-conf")

            # --doctor warns on deprecated unconditional hrtf = true
            r_doc_warn = subprocess.run([RUN_BIN, "--doctor"], env=env_hp, capture_output=True, text=True, check=True)
            self.assertIn("deprecated unconditional 'hrtf = true'", r_doc_warn.stdout)

            # --doctor warns on unconditional stereo-encoding = hrtf
            user_rc.write_text("[general]\nstereo-mode = auto\nstereo-encoding = hrtf\n", encoding="utf-8")
            r_doc_hrtf = subprocess.run([RUN_BIN, "--doctor"], env=env_hp, capture_output=True, text=True, check=True)
            self.assertIn("unconditional 'stereo-encoding = hrtf'", r_doc_hrtf.stdout)

            # Explicit USE_OPENAL_HRTF=1 overrides via cached ALSOFT_CONF without editing ~/.alsoftrc
            env_force = dict(env_hp, USE_OPENAL_HRTF="1")
            r_force = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_force, capture_output=True, text=True, check=True)
            d_force = json.loads(r_force.stdout)
            self.assertEqual(d_force["spatial_audio"]["openal_mode"], "headphones-hrtf")
            self.assertTrue(d_force["env"].get("ALSOFT_CONF", "").endswith("alsoft-headphones.conf"))
            self.assertIn("stereo-encoding = hrtf", user_rc.read_text(encoding="utf-8"))

            # Safe ~/.alsoftrc with stereo-encoding = basic reports [OK] in --doctor
            user_rc.write_text("[general]\nstereo-mode = auto\nstereo-encoding = basic\n", encoding="utf-8")
            r_doc_ok = subprocess.run([RUN_BIN, "--doctor"], env=env_hp, capture_output=True, text=True, check=True)
            self.assertIn("[OK] OpenAL Soft user config detected", r_doc_ok.stdout)
            self.assertNotIn("deprecated unconditional", r_doc_ok.stdout)
            self.assertNotIn("unconditional 'stereo-encoding = hrtf'", r_doc_ok.stdout)

            # Auto mode on headphones overrides speaker-safe basic ~/.alsoftrc via cached ALSOFT_CONF without editing ~/.alsoftrc
            r_basic_hp = subprocess.run([RUN_BIN, "--dry-run", "--json", "999030"], env=env_hp, capture_output=True, text=True, check=True)
            d_basic_hp = json.loads(r_basic_hp.stdout)
            self.assertEqual(d_basic_hp["spatial_audio"]["openal_mode"], "headphones-hrtf")
            self.assertTrue(d_basic_hp["env"].get("ALSOFT_CONF", "").endswith("alsoft-headphones.conf"))
            self.assertIn("stereo-encoding = basic", user_rc.read_text(encoding="utf-8"))

    def test_winealsa_spatial_gating(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _write_fake_gpu(t / "drm", "0x1002", "1002:7550")
            base = _base_env(t, {"SAP_PROTON_FLAVOR": "proton-cachyos-slr", "SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})

            # Default PipeWire launch never injects WINEALSA_SPATIAL
            r_pw = subprocess.run([RUN_BIN, "--dry-run", "--json", "999040"], env=base, capture_output=True, text=True, check=True)
            self.assertNotIn("WINEALSA_SPATIAL", json.loads(r_pw.stdout)["env"])

            # Explicit WINE_AUDIO_DRIVER=alsa + WINEALSA_CHANNELS=6 enables WINEALSA_SPATIAL=1
            env_alsa = dict(base, WINE_AUDIO_DRIVER="alsa", WINEALSA_CHANNELS="6")
            r_alsa = subprocess.run([RUN_BIN, "--dry-run", "--json", "999040"], env=env_alsa, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(r_alsa.stdout)["env"].get("WINEALSA_SPATIAL"), "1")

            # Explicit WINEALSA_SPATIAL=0 is respected
            env_alsa_off = dict(env_alsa, WINEALSA_SPATIAL="0")
            r_alsa_off = subprocess.run([RUN_BIN, "--dry-run", "--json", "999040"], env=env_alsa_off, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(r_alsa_off.stdout)["env"].get("WINEALSA_SPATIAL"), "0")

            # Native Linux strips WINEALSA_*
            env_nat = dict(env_alsa, SAP_PROTON_FLAVOR="native")
            r_nat = subprocess.run([RUN_BIN, "--dry-run", "--json", "570"], env=env_nat, capture_output=True, text=True, check=True)
            nat_env = json.loads(r_nat.stdout)["env"]
            self.assertNotIn("WINEALSA_SPATIAL", nat_env)
            self.assertNotIn("WINEALSA_CHANNELS", nat_env)


if __name__ == "__main__":
    unittest.main()
