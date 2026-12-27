import importlib.machinery
import importlib.util
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "bin" / "steam-auto-ui"


def _load_ui_module():
    loader = importlib.machinery.SourceFileLoader("steam_auto_ui", str(UI))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class UiTests(unittest.TestCase):
    def test_help_and_check_mode(self):
        res_help = subprocess.run([str(UI), "--help"], text=True, capture_output=True, check=False)
        self.assertEqual(res_help.returncode, 0, res_help.stderr)
        self.assertIn("--gui", res_help.stdout)
        self.assertIn("--tui", res_help.stdout)
        self.assertIn("--check", res_help.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env.pop("DISPLAY", None)
            env.pop("WAYLAND_DISPLAY", None)
            env["HOME"] = tmp
            env["XDG_CONFIG_HOME"] = f"{tmp}/.config"
            env["XDG_STATE_HOME"] = f"{tmp}/.local/state"
            res_check = subprocess.run(
                [str(UI), "--check"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_check.returncode, 0, res_check.stderr)
            payload = json.loads(res_check.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertTrue(payload["tc_parser_verified"])
            self.assertTrue(payload["mutual_exclusion_verified"])
            self.assertTrue(payload["curses_available"])

    def test_explicit_tui_fails_cleanly_without_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                **os.environ,
                "HOME": tmp,
                "XDG_CONFIG_HOME": f"{tmp}/.config",
                "XDG_STATE_HOME": f"{tmp}/.local/state",
            }
            env.pop("DISPLAY", None)
            env.pop("WAYLAND_DISPLAY", None)
            result = subprocess.run(
                [str(UI), "--tui"], env=env, text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("requires an interactive terminal", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_profile_validation_mutual_exclusion(self):
        ui = _load_ui_module()

        # FSR4 + vkBasalt -> disables vkBasalt
        norm, warns = ui.validate_profile({"USE_FSR4": "1", "USE_SHARPEN": "1"}, "standard")
        self.assertEqual(norm["USE_SHARPEN"], "0")
        self.assertTrue(any("vkBasalt" in w for w in warns))

        # OptiScaler + vkBasalt (even with FSR4=0) -> disables vkBasalt
        norm2, warns2 = ui.validate_profile({"USE_FSR4": "0", "USE_OPTISCALER": "1", "USE_SHARPEN": "1"}, "standard")
        self.assertEqual(norm2["USE_SHARPEN"], "0")
        self.assertTrue(warns2)

        # MLFG + VRR_CAP -> clears VRR_CAP
        norm3, warns3 = ui.validate_profile({"USE_MLFG": "1", "VRR_CAP": "165"}, "standard")
        self.assertEqual(norm3["VRR_CAP"], "")
        self.assertTrue(any("VRR_CAP" in w for w in warns3))

        # Anti-cheat disables MLFG, OptiScaler, vkBasalt, Reflex -> Anti-Lag 2 (preserves Native Anti-Lag & Transfer Queue)
        norm4, warns4 = ui.validate_profile(
            {
                "USE_FSR4": "0",
                "USE_MLFG": "1",
                "USE_OPTISCALER": "1",
                "USE_SHARPEN": "1",
                "USE_REFLEX_LAYER": "1",
                "USE_NATIVE_ANTILAG": "1",
                "USE_TRANSFER_QUEUE": "1",
            },
            "competitive-anticheat",
        )
        self.assertEqual(norm4["USE_MLFG"], "0")
        self.assertEqual(norm4["USE_OPTISCALER"], "0")
        self.assertEqual(norm4["USE_SHARPEN"], "0")
        self.assertEqual(norm4["USE_REFLEX_LAYER"], "0")
        self.assertEqual(norm4["USE_NATIVE_ANTILAG"], "1")
        self.assertEqual(norm4["USE_TRANSFER_QUEUE"], "1")
        self.assertGreaterEqual(len(warns4), 4)

        # MLFG + Reflex -> Anti-Lag 2 disables USE_REFLEX_LAYER
        norm5, warns5 = ui.validate_profile(
            {"USE_MLFG": "1", "USE_REFLEX_LAYER": "1", "USE_TRANSFER_QUEUE": "1"},
            "standard",
        )
        self.assertEqual(norm5["USE_REFLEX_LAYER"], "0")
        self.assertEqual(norm5["USE_TRANSFER_QUEUE"], "1")
        self.assertTrue(any("Reflex" in w for w in warns5))

        # Verify all Mesa 27 / Proton 11 / Bleeding-Edge / Steam Controller toggles exist in PROFILE_TOGGLES and all 27 languages
        toggle_keys = {k for k, _ in ui.PROFILE_TOGGLES}
        for new_key in (
            "USE_TRANSFER_QUEUE",
            "USE_NATIVE_ANTILAG",
            "USE_REFLEX_LAYER",
            "USE_VK_VIDEO_DECODE",
            "USE_BLEEDING_EDGE",
            "USE_STEAM_CONTROLLER",
            "USE_SPATIAL_SOUND",
            "USE_OPENAL_HRTF",
        ):
            self.assertIn(new_key, toggle_keys)
            for lang_code, _ in ui.SUPPORTED_LANGUAGES:
                label = ui.tr(lang_code, f"toggle_{new_key}")
                self.assertNotEqual(label, f"toggle_{new_key}")
                self.assertTrue(label.strip())

        # Ultra Bleeding-Edge disables vkBasalt on standard titles and is blocked on competitive-anticheat
        be_std, be_warns = ui.validate_profile(
            {"USE_BLEEDING_EDGE": "1", "USE_FSR4": "0", "USE_SHARPEN": "1", "USE_STEAM_CONTROLLER": "1"},
            "standard",
        )
        self.assertEqual(be_std["USE_BLEEDING_EDGE"], "1")
        self.assertEqual(be_std["USE_SHARPEN"], "0")
        self.assertEqual(be_std["USE_STEAM_CONTROLLER"], "wayland-hdr")
        self.assertTrue(any("vkBasalt" in w for w in be_warns))

        # 4-mode Steam Controller 2026 normalization + legacy 1/0 compatibility
        for raw_val, expected in (
            ("auto", "auto"),
            ("wayland-hdr", "wayland-hdr"),
            ("xwayland", "xwayland"),
            ("off", "off"),
            ("1", "wayland-hdr"),
            ("0", "off"),
        ):
            sc_norm, _ = ui.validate_profile({"USE_STEAM_CONTROLLER": raw_val}, "standard")
            self.assertEqual(sc_norm["USE_STEAM_CONTROLLER"], expected)

        # Verify all 4 Steam Controller mode labels exist in all 27 UI languages
        for sc_key in ("sc_mode_auto", "sc_mode_wayland_hdr", "sc_mode_xwayland", "sc_mode_off"):
            for lang_code, _ in ui.SUPPORTED_LANGUAGES:
                val = ui.tr(lang_code, sc_key)
                self.assertNotEqual(val, sc_key)
                self.assertTrue(val.strip())

        be_ac, be_ac_warns = ui.validate_profile({"USE_BLEEDING_EDGE": "1"}, "competitive-anticheat")
        self.assertEqual(be_ac["USE_BLEEDING_EDGE"], "0")
        self.assertTrue(any("Bleeding-Edge" in w for w in be_ac_warns))

        # AppID 594650 (Hunt: Showdown 1896) enforces safe CryEngine/EAC profile
        hunt_norm, hunt_warns = ui.validate_profile(
            {"USE_XWAYLAND": "0", "USE_SAFEDX12": "0", "USE_MLFG": "1", "USE_BLEEDING_EDGE": "1"},
            "standard",
            appid="594650",
        )
        self.assertEqual(hunt_norm["USE_XWAYLAND"], "1")
        self.assertEqual(hunt_norm["USE_SAFEDX12"], "1")
        self.assertEqual(hunt_norm["USE_MLFG"], "0")
        self.assertEqual(hunt_norm["USE_BLEEDING_EDGE"], "0")
        self.assertEqual(hunt_norm["USE_NET_OPT"], "1")
        self.assertTrue(any("594650" in w for w in hunt_warns))

        # Hunt 594650 explicit vkBasalt opt-in is allowed with sharp-taa & EAC caveat, while generic AC blocks it
        hunt_sharp, hunt_sharp_warns = ui.validate_profile(
            {"USE_SHARPEN": "1", "USE_FSR4": "1"},
            "competitive-anticheat",
            appid="594650",
        )
        self.assertEqual(hunt_sharp["USE_SHARPEN"], "1")
        self.assertEqual(hunt_sharp["USE_FSR4"], "0")
        self.assertEqual(hunt_sharp["SHARPEN_PRESET"], "sharp-taa")
        self.assertTrue(any("ReShade" in w or "EAC" in w for w in hunt_sharp_warns))

        generic_ac_sharp, _ = ui.validate_profile(
            {"USE_SHARPEN": "1"},
            "competitive-anticheat",
        )
        self.assertEqual(generic_ac_sharp["USE_SHARPEN"], "0")

        # v2.4.0: AFMF mutual exclusion with MLFG and hard locks on competitive-anticheat, 594650, and VR
        afmf_mlfg, afmf_mlfg_warns = ui.validate_profile({"USE_MLFG": "1", "USE_AFMF": "1"}, "standard")
        self.assertEqual(afmf_mlfg["USE_MLFG"], "1")
        self.assertEqual(afmf_mlfg["USE_AFMF"], "0")
        self.assertTrue(any("AFMF" in w for w in afmf_mlfg_warns))

        afmf_ac, afmf_ac_warns = ui.validate_profile({"USE_AFMF": "1"}, "competitive-anticheat")
        self.assertEqual(afmf_ac["USE_AFMF"], "0")
        self.assertTrue(any("AFMF" in w for w in afmf_ac_warns))

        afmf_hunt, _ = ui.validate_profile({"USE_AFMF": "1"}, "standard", appid="594650")
        self.assertEqual(afmf_hunt["USE_AFMF"], "0")

        afmf_vr, afmf_vr_warns = ui.validate_profile({"USE_AFMF": "1", "USE_MLFG": "1"}, "vr")
        self.assertEqual(afmf_vr["USE_AFMF"], "0")
        self.assertEqual(afmf_vr["USE_MLFG"], "0")
        self.assertGreaterEqual(len(afmf_vr_warns), 2)

    def test_v24_afmf_smart_defaults_reset_and_safe_mode_in_ui_backend(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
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
                    },
                }),
                encoding="utf-8",
            )
            empty_dir = home / "vk-empty"
            empty_dir.mkdir()

            steamapps = home / ".local/share/Steam/steamapps"
            gdir = steamapps / "common/AFMF_Test_Game"
            gdir.mkdir(parents=True)
            (gdir / "game.exe").touch()
            (gdir / "d3d12.dll").touch()
            (steamapps / "appmanifest_991001.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"991001"\n\t"installdir"\t\t"AFMF_Test_Game"\n\t"name"\t\t"AFMF Test Game"\n}\n',
                encoding="utf-8",
            )

            orig_env = {k: os.environ.get(k) for k in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "SAP_AFMF_LAYER_DIRS")}
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ["XDG_STATE_HOME"] = str(home / ".local" / "state")
            os.environ["SAP_AFMF_LAYER_DIRS"] = str(layer_dir)
            try:
                backend = ui.ProfilerBackend(home=home)
                # Low-Latency-First: even with afmf-linux installed, default stays USE_AFMF=0
                prof_on = backend.load_profile("991001")
                self.assertEqual(prof_on["USE_AFMF"], "0")

                # Explicit opt-in save USE_AFMF=1 wins, and Reset Profile restores USE_AFMF=0
                backend.save_profile("991001", {"USE_AFMF": "1"}, "standard")
                self.assertEqual(backend.load_profile("991001")["USE_AFMF"], "1")
                backend.reset_profile("991001")
                self.assertEqual(backend.load_profile("991001")["USE_AFMF"], "0")

                # Safe mode disables USE_AFMF
                backend.apply_safe_mode("991001")
                self.assertEqual(backend.load_profile("991001")["USE_AFMF"], "0")

                # Anti-cheat (594650 / 2357570) stays USE_AFMF=0
                self.assertEqual(backend.load_profile("594650")["USE_AFMF"], "0")
                self.assertEqual(backend.load_profile("2357570")["USE_AFMF"], "0")

                # Absent afmf-linux -> USE_AFMF=0 on reset
                backend.reset_profile("991001")
                os.environ["SAP_AFMF_LAYER_DIRS"] = str(empty_dir)
                self.assertEqual(backend.load_profile("991001")["USE_AFMF"], "0")
            finally:
                for k, v in orig_env.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v

    def test_hunt_compat_tool_diagnostic_in_ui_backend(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            cfg_vdf = home / ".local" / "share" / "Steam" / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True)
            backend = ui.ProfilerBackend(home=home)

            # Unset 594650 -> warning
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"0"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton-cachyos-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            res_unset = backend.check_hunt_compat_tool()
            self.assertTrue(res_unset["found"])
            self.assertIsNotNone(res_unset["warning"])
            self.assertIn("Proton 11.0-2", res_unset["warning"])

            # proton-cachyos-slr -> warning
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"594650"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton-cachyos-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            res_cachy = backend.check_hunt_compat_tool()
            self.assertEqual(res_cachy["tool"], "proton-cachyos-slr")
            self.assertIsNotNone(res_cachy["warning"])
            self.assertIn("Proton Hotfix", res_cachy["warning"])

            # Valve Proton 11 -> no warning
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"594650"\n\t\t\t\t\t{\n'
                '\t\t\t\t\t\t"name"\t\t"proton_11"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                '\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )
            res_ok = backend.check_hunt_compat_tool()
            self.assertEqual(res_ok["tool"], "proton_11")
            self.assertIsNone(res_ok["warning"])

    def test_sot_compat_tool_diagnostic_in_ui_backend(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            steam_dir = home / ".local" / "share" / "Steam"
            cfg_vdf = steam_dir / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True)
            compat_dir = steam_dir / "compatibilitytools.d" / "Proton-CachyOS Latest"
            compat_dir.mkdir(parents=True)
            (compat_dir / "compatibilitytool.vdf").write_text(
                '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "Proton-CachyOS Latest"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            (compat_dir / "version").write_text("1792530497 cachyos-11.0-20261015-slr\n", encoding="utf-8")

            orig_compat_env = os.environ.get("SAP_COMPAT_TOOLS_DIRS")
            os.environ["SAP_COMPAT_TOOLS_DIRS"] = str(steam_dir / "compatibilitytools.d")
            try:
                backend = ui.ProfilerBackend(home=home)

                # 1) Inheriting pre-20261120 Proton-CachyOS Latest via "0" -> warning
                cfg_vdf.write_text(
                    '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                    '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"0"\n\t\t\t\t\t{\n'
                    '\t\t\t\t\t\t"name"\t\t"Proton-CachyOS Latest"\n\t\t\t\t\t}\n\t\t\t\t}\n'
                    '\t\t\t}\n\t\t}\n\t}\n}\n',
                    encoding="utf-8",
                )
                res_old = backend.check_sot_compat_tool()
                self.assertTrue(res_old["found"])
                self.assertEqual(res_old["tool"], "Proton-CachyOS Latest")
                self.assertIsNotNone(res_old["warning"])
                self.assertIn("vkd3d-proton#3501", res_old["warning"])

                # 2) Updated Proton-CachyOS >= 20261120 -> no warning
                (compat_dir / "version").write_text("1796000000 cachyos-11.0-20261203-slr\n", encoding="utf-8")
                res_new = backend.check_sot_compat_tool()
                self.assertEqual(res_new["tool"], "Proton-CachyOS Latest")
                self.assertIsNone(res_new["warning"])

                # 3) Explicit proton_experimental -> no warning
                cfg_vdf.write_text(
                    '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                    '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                    '\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"Proton-CachyOS Latest"\n\t\t\t\t\t}\n'
                    '\t\t\t\t\t"1172620"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton_experimental"\n\t\t\t\t\t}\n'
                    '\t\t\t\t}\n'
                    '\t\t\t}\n\t\t}\n\t}\n}\n',
                    encoding="utf-8",
                )
                res_exp = backend.check_sot_compat_tool()
                self.assertEqual(res_exp["tool"], "proton_experimental")
                self.assertIsNone(res_exp["warning"])

                # 4) Versioned GitHub SLR tarball (proton-cachyos-11.0-20261203-slr-x86_64_v3)
                import shutil
                shutil.rmtree(compat_dir)
                v3_dir = steam_dir / "compatibilitytools.d" / "proton-cachyos-11.0-20261203-slr-x86_64_v3"
                v3_dir.mkdir(parents=True)
                (v3_dir / "compatibilitytool.vdf").write_text(
                    '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "proton-cachyos-11.0-20261203-slr-x86_64_v3"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                    encoding="utf-8",
                )
                (v3_dir / "version").write_text("1797191723 cachyos-11.0-20261203-slr\n", encoding="utf-8")
                cfg_vdf.write_text(
                    '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                    '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                    '\t\t\t\t\t"1172620"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-11.0-20261203-slr-x86_64_v3"\n\t\t\t\t\t}\n'
                    '\t\t\t\t}\n'
                    '\t\t\t}\n\t\t}\n\t}\n}\n',
                    encoding="utf-8",
                )
                sys_prof = backend.detect_system_profile()
                self.assertTrue(sys_prof["proton_cachyos_slr"])
                res_v3 = backend.check_sot_compat_tool()
                self.assertEqual(res_v3["tool"], "proton-cachyos-11.0-20261203-slr-x86_64_v3")
                self.assertIn("20261203", res_v3["version"])
                self.assertIsNone(res_v3["warning"])

                # 5) Nightly build without literal 'slr' in name/version is detected via toolmanifest.vdf require_tool_appid
                shutil.rmtree(v3_dir)
                nightly_dir = steam_dir / "compatibilitytools.d" / "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"
                nightly_dir.mkdir(parents=True)
                (nightly_dir / "compatibilitytool.vdf").write_text(
                    '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                    encoding="utf-8",
                )
                (nightly_dir / "version").write_text("1797250000 cachyos-11.0-20261204-base-5-g950d9d16\n", encoding="utf-8")
                (nightly_dir / "toolmanifest.vdf").write_text(
                    '"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n  "require_tool_appid" "4183110"\n}\n',
                    encoding="utf-8",
                )
                cfg_vdf.write_text(
                    '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n'
                    '\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n'
                    '\t\t\t\t\t"1172620"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n\t\t\t\t\t}\n'
                    '\t\t\t\t}\n'
                    '\t\t\t}\n\t\t}\n\t}\n}\n',
                    encoding="utf-8",
                )
                self.assertTrue(backend.detect_system_profile()["proton_cachyos_slr"])
                res_nightly = backend.check_sot_compat_tool()
                self.assertIsNone(res_nightly["warning"])

                # 6) Native build without require_tool_appid or 'slr' is NOT marked as proton_cachyos_slr
                shutil.rmtree(nightly_dir)
                nat_dir = steam_dir / "compatibilitytools.d" / "proton-cachyos-native"
                nat_dir.mkdir(parents=True)
                (nat_dir / "version").write_text("1797250000 cachyos-11.0-20261204-native\n", encoding="utf-8")
                (nat_dir / "toolmanifest.vdf").write_text('"manifest"\n{\n  "version" "2"\n}\n', encoding="utf-8")
                self.assertFalse(backend.detect_system_profile()["proton_cachyos_slr"])
            finally:
                if orig_compat_env is None:
                    os.environ.pop("SAP_COMPAT_TOOLS_DIRS", None)
                else:
                    os.environ["SAP_COMPAT_TOOLS_DIRS"] = orig_compat_env

    def test_backend_profile_safe_mode_and_log_parsing(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            orig_cfg = os.environ.get("XDG_CONFIG_HOME")
            orig_state = os.environ.get("XDG_STATE_HOME")
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ["XDG_STATE_HOME"] = str(home / ".local" / "state")
            try:
                backend = ui.ProfilerBackend(home=home)
                path, _ = backend.save_profile("361420", {"USE_FSR4": "0", "USE_SHARPEN": "1", "USE_SDL": "1"})
                self.assertTrue(path.is_file())
                loaded = backend.load_profile("361420")
                self.assertEqual(loaded["USE_FSR4"], "0")
                self.assertEqual(loaded["USE_SHARPEN"], "1")
                self.assertEqual(loaded["USE_SDL"], "1")

                # Safe mode sets XWayland + SafeDX12 and disables bleeding-edge/experimental flags while preserving USE_SDL
                backend.apply_safe_mode("361420")
                safe = backend.load_profile("361420")
                self.assertEqual(safe["USE_XWAYLAND"], "1")
                self.assertEqual(safe["USE_SAFEDX12"], "1")
                self.assertEqual(safe["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(safe["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(safe["USE_REFLEX_LAYER"], "0")
                self.assertEqual(safe["USE_VK_VIDEO_DECODE"], "0")
                self.assertEqual(safe["USE_SDL"], "1")

                # Log parsing extracts appid + crash_hint
                backend.state_dir.mkdir(parents=True, exist_ok=True)
                log_file = backend.state_dir / "last-361420.log"
                log_file.write_text(
                    "appid=361420\n"
                    "duration_sec=4\n"
                    "exit_code=1\n"
                    "crash_hint=fast_crash_detected duration=4s exit_code=1 suggested_safe_mode=USE_XWAYLAND=1,USE_SAFEDX12=1\n",
                    encoding="utf-8",
                )
                logs = backend.list_logs()
                self.assertEqual(len(logs), 1)
                parsed_log = backend.read_log(logs[0])
                self.assertEqual(parsed_log["appid"], "361420")
                self.assertIn("fast_crash_detected", parsed_log["crash_hint"])

                backend.reset_profile("361420")
                self.assertFalse(path.exists())
            finally:
                if orig_cfg is None:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                else:
                    os.environ["XDG_CONFIG_HOME"] = orig_cfg
                if orig_state is None:
                    os.environ.pop("XDG_STATE_HOME", None)
                else:
                    os.environ["XDG_STATE_HOME"] = orig_state

    def test_load_profile_smart_defaults_inheritance_and_reset(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            drm = home / "drm-rdna4"
            dev = drm / "card0" / "device"
            dev.mkdir(parents=True)
            (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dev / "device").write_text("0x7550\n", encoding="utf-8")
            (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

            steamapps = home / ".local/share/Steam/steamapps"
            fh_dir = steamapps / "common/Forza_Horizon_6"
            fh_dir.mkdir(parents=True)
            (fh_dir / "ForzaHorizon6.exe").touch()
            (fh_dir / "sl.reflex.dll").touch()
            (fh_dir / "amd_fidelityfx_upscaler_dx12.dll").touch()
            (steamapps / "appmanifest_990001.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"990001"\n\t"installdir"\t\t"Forza_Horizon_6"\n\t"name"\t\t"Forza Horizon 6"\n}\n',
                encoding="utf-8",
            )

            orig_env = {k: os.environ.get(k) for k in ("XDG_CONFIG_HOME", "SAP_DRM_DIR")}
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ["SAP_DRM_DIR"] = str(drm)
            try:
                backend = ui.ProfilerBackend(home=home)

                # Non-anticheat RDNA 4 title with Reflex DLL keeps safe defaults (low_latency_layer#39 / Mesa 27 transfer_queue off by default)
                fh_prof = backend.load_profile("990001")
                self.assertEqual(fh_prof["USE_BLEEDING_EDGE"], "1")
                self.assertEqual(fh_prof["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(fh_prof["USE_NATIVE_ANTILAG"], "1")
                self.assertEqual(fh_prof["USE_VK_VIDEO_DECODE"], "1")
                self.assertEqual(fh_prof["USE_REFLEX_LAYER"], "0")
                self.assertEqual(fh_prof["USE_MLFG"], "0")
                self.assertEqual(fh_prof["USE_OPTISCALER"], "0")

                # Competitive anti-cheat titles (Hunt 594650, Overwatch 2357570) disable BLEEDING_EDGE & REFLEX_LAYER
                # Hunt 594650 also disables experimental RADV transfer_queue & video_decode for CryEngine/EAC stability
                hunt_prof = backend.load_profile("594650")
                self.assertEqual(hunt_prof["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(hunt_prof["USE_REFLEX_LAYER"], "0")
                self.assertEqual(hunt_prof["USE_XWAYLAND"], "1")
                self.assertEqual(hunt_prof["USE_SAFEDX12"], "1")
                self.assertEqual(hunt_prof["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(hunt_prof["USE_NATIVE_ANTILAG"], "1")
                self.assertEqual(hunt_prof["USE_VK_VIDEO_DECODE"], "0")
                hunt_norm, hunt_warns = ui.validate_profile(
                    {"USE_XWAYLAND": "0", "USE_SAFEDX12": "0", "USE_TRANSFER_QUEUE": "1", "USE_VK_VIDEO_DECODE": "1"},
                    game_class="competitive-anticheat",
                    appid="594650",
                )
                self.assertEqual(hunt_norm["USE_XWAYLAND"], "1")
                self.assertEqual(hunt_norm["USE_SAFEDX12"], "1")
                self.assertEqual(hunt_norm["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(hunt_norm["USE_VK_VIDEO_DECODE"], "0")
                self.assertTrue(any("594650" in w for w in hunt_warns))

                ow_prof = backend.load_profile("2357570")
                self.assertEqual(ow_prof["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(ow_prof["USE_REFLEX_LAYER"], "0")
                self.assertEqual(ow_prof["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(ow_prof["USE_NATIVE_ANTILAG"], "1")
                self.assertEqual(ow_prof["USE_VK_VIDEO_DECODE"], "1")

                # Forza Horizon 6 (2483190) RDNA 4 stability guard keeps Wayland/FSR4/Native Anti-Lag while enforcing SafeDX12 & disabling compute/gfx-ring hang flags
                fh6_prof = backend.load_profile("2483190")
                self.assertEqual(fh6_prof["USE_SAFEDX12"], "1")
                self.assertEqual(fh6_prof["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(fh6_prof["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(fh6_prof["USE_REFLEX_LAYER"], "0")
                self.assertEqual(fh6_prof["USE_VK_VIDEO_DECODE"], "0")
                self.assertEqual(fh6_prof["USE_AFMF"], "0")
                self.assertEqual(fh6_prof["USE_OPTISCALER"], "0")
                self.assertEqual(fh6_prof["USE_NATIVE_ANTILAG"], "1")
                fh6_norm, fh6_warns = ui.validate_profile(
                    {"USE_SAFEDX12": "0", "USE_BLEEDING_EDGE": "1", "USE_TRANSFER_QUEUE": "1", "USE_REFLEX_LAYER": "1", "USE_VK_VIDEO_DECODE": "1"},
                    game_class="native-fsr4",
                    appid="2483190",
                )
                self.assertEqual(fh6_norm["USE_SAFEDX12"], "1")
                self.assertEqual(fh6_norm["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(fh6_norm["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(fh6_norm["USE_REFLEX_LAYER"], "0")
                self.assertEqual(fh6_norm["USE_VK_VIDEO_DECODE"], "0")
                self.assertTrue(any("2483190" in w for w in fh6_warns))

                # Rockstar Games titles (2668510 / 1174180) enforce XWayland, SafeDX12, CEF fix, no overlay,
                # while keeping isolated OptiScaler (dbghelp.dll) + FSR 4.1.1 enabled on RDNA 3/4
                for rdr_appid in ("2668510", "1174180"):
                    rdr_prof = backend.load_profile(rdr_appid)
                    self.assertEqual(rdr_prof["USE_XWAYLAND"], "1")
                    self.assertEqual(rdr_prof["USE_SAFEDX12"], "1")
                    self.assertEqual(rdr_prof["USE_CEF_FIX"], "1")
                    self.assertEqual(rdr_prof["USE_FSR4"], "1")
                    self.assertEqual(rdr_prof["USE_OPTISCALER"], "1")
                    self.assertEqual(rdr_prof["PROTON_OPTISCALER_NAME"], "dbghelp.dll")
                    self.assertEqual(rdr_prof["USE_KEEP_OVERLAY"], "0")
                    self.assertEqual(rdr_prof["USE_NO_OVERLAY"], "1")
                    self.assertEqual(rdr_prof["PROTON_USE_WOW64"], "0")
                    self.assertEqual(rdr_prof["USE_BLEEDING_EDGE"], "0")
                    rdr_norm, rdr_warns = ui.validate_profile(
                        {
                            "USE_XWAYLAND": "0",
                            "USE_SAFEDX12": "0",
                            "USE_OPTISCALER": "1",
                            "PROTON_OPTISCALER_NAME": "dxgi.dll",
                            "USE_BLEEDING_EDGE": "1",
                            "USE_KEEP_OVERLAY": "1",
                        },
                        game_class="legacy-upscaler",
                        appid=rdr_appid,
                    )
                    self.assertEqual(rdr_norm["USE_XWAYLAND"], "1")
                    self.assertEqual(rdr_norm["USE_SAFEDX12"], "1")
                    self.assertEqual(rdr_norm["USE_OPTISCALER"], "1")
                    self.assertEqual(rdr_norm["USE_FSR4"], "1")
                    self.assertEqual(rdr_norm["PROTON_OPTISCALER_NAME"], "dbghelp.dll")
                    self.assertEqual(rdr_norm["USE_BLEEDING_EDGE"], "0")
                    self.assertEqual(rdr_norm["USE_KEEP_OVERLAY"], "0")
                    self.assertEqual(rdr_norm["USE_NO_OVERLAY"], "1")
                    self.assertTrue(any(rdr_appid in w for w in rdr_warns))

                # Legacy .env missing new keys inherits smart defaults; explicit =0 overrides them
                backend.profile_dir.mkdir(parents=True, exist_ok=True)
                (backend.profile_dir / "990001.env").write_text("USE_SDL=1\n", encoding="utf-8")
                inherited = backend.load_profile("990001")
                self.assertEqual(inherited["USE_SDL"], "1")
                self.assertEqual(inherited["USE_BLEEDING_EDGE"], "1")
                self.assertEqual(inherited["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(inherited["USE_VK_VIDEO_DECODE"], "1")

                (backend.profile_dir / "990001.env").write_text("USE_BLEEDING_EDGE=0\nUSE_TRANSFER_QUEUE=0\n", encoding="utf-8")
                overridden = backend.load_profile("990001")
                self.assertEqual(overridden["USE_BLEEDING_EDGE"], "0")
                self.assertEqual(overridden["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(overridden["USE_NATIVE_ANTILAG"], "1")

                # Reset Profile restores smart defaults immediately
                backend.reset_profile("990001")
                reloaded = backend.load_profile("990001")
                self.assertEqual(reloaded["USE_BLEEDING_EDGE"], "1")
                self.assertEqual(reloaded["USE_TRANSFER_QUEUE"], "0")

                # discover_games() populates smart_defaults for fast zero-subprocess load_profile(appid, game=...)
                games = backend.discover_games()
                self.assertEqual(len(games), 1)
                from_game = backend.load_profile("990001", game=games[0])
                self.assertEqual(from_game["USE_BLEEDING_EDGE"], "1")
                self.assertEqual(from_game["USE_REFLEX_LAYER"], "0")
                self.assertEqual(from_game["USE_VK_VIDEO_DECODE"], "1")

                # v2.3.0: Legacy-upscaler RDNA 4 title loads USE_OPTISCALER=1 & AUTO_HDR_SWITCH=1 on Wayland+kscreen-doctor
                leg_dir = steamapps / "common/Legacy_DLSS_Game"
                leg_dir.mkdir(parents=True)
                (leg_dir / "game.exe").touch()
                (leg_dir / "nvngx_dlss.dll").touch()
                (steamapps / "appmanifest_990002.acf").write_text(
                    '"AppState"\n{\n\t"appid"\t\t"990002"\n\t"installdir"\t\t"Legacy_DLSS_Game"\n\t"name"\t\t"Legacy DLSS Game"\n}\n',
                    encoding="utf-8",
                )
                mock_ks_bin = home / "mock-ks-bin"
                mock_ks_bin.mkdir()
                ks = mock_ks_bin / "kscreen-doctor"
                ks.write_text("#!/bin/sh\necho 'Output: 1 DP-1'\n", encoding="utf-8")
                ks.chmod(0o755)
                orig_wl = os.environ.get("WAYLAND_DISPLAY")
                orig_path = os.environ.get("PATH", "")
                orig_nohdr = os.environ.get("DXVK_NO_HDR")
                os.environ["WAYLAND_DISPLAY"] = "wayland-0"
                os.environ["PATH"] = f"{mock_ks_bin}:{orig_path}"
                os.environ.pop("DXVK_NO_HDR", None)
                try:
                    leg_prof = backend.load_profile("990002")
                    self.assertEqual(leg_prof["USE_OPTISCALER"], "1")
                    self.assertEqual(leg_prof["AUTO_HDR_SWITCH"], "1")
                    # Explicit saved overrides win, and Reset Profile restores smart defaults + clears recovery state
                    backend.save_profile("990002", {"USE_OPTISCALER": "0", "AUTO_HDR_SWITCH": "0"}, "legacy-upscaler")
                    saved_leg = backend.load_profile("990002")
                    self.assertEqual(saved_leg["USE_OPTISCALER"], "0")
                    self.assertEqual(saved_leg["AUTO_HDR_SWITCH"], "0")
                    backend.state_dir.mkdir(parents=True, exist_ok=True)
                    rec_file = backend.state_dir / "recovery-990002.state"
                    rec_file.write_text("RECOVERY_STAGE=2\n", encoding="utf-8")
                    backend.reset_profile("990002")
                    self.assertFalse(rec_file.exists())
                    reset_leg = backend.load_profile("990002")
                    self.assertEqual(reset_leg["USE_OPTISCALER"], "1")
                    self.assertEqual(reset_leg["AUTO_HDR_SWITCH"], "1")
                    # Hunt 594650 keeps USE_OPTISCALER=0 and AUTO_HDR_SWITCH=0
                    hunt_v23 = backend.load_profile("594650")
                    self.assertEqual(hunt_v23["USE_OPTISCALER"], "0")
                    self.assertEqual(hunt_v23["AUTO_HDR_SWITCH"], "0")
                finally:
                    if orig_wl is None:
                        os.environ.pop("WAYLAND_DISPLAY", None)
                    else:
                        os.environ["WAYLAND_DISPLAY"] = orig_wl
                    os.environ["PATH"] = orig_path
                    if orig_nohdr is not None:
                        os.environ["DXVK_NO_HDR"] = orig_nohdr
            finally:
                for k, v in orig_env.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v

    def test_tc_qdisc_lan_wan_parser(self):
        ui = _load_ui_module()
        raw = (
            "qdisc htb 1: root refcnt 2 r2q 10 default 0x20\n"
            " Sent 2000 bytes 20 pkt (dropped 0, overlimits 0 requeues 0)\n"
            "qdisc cake 10: parent 1:10 bandwidth unlimited diffserv4\n"
            " Sent 1000 bytes 10 pkt (dropped 0, overlimits 0 requeues 0)\n"
            "  av_delay        15us        9us        3us        1us\n"
            "qdisc cake 20: parent 1:20 bandwidth 450Mbit diffserv4\n"
            " Sent 4096 bytes 40 pkt (dropped 2, overlimits 0 requeues 0)\n"
            "  av_delay       920us      310us      120us       50us\n"
        )
        parsed = ui.parse_tc_qdisc_stats(raw)
        self.assertEqual(parsed["lan"]["handle"], "10:")
        self.assertEqual(parsed["lan"]["sent_bytes"], 1000)
        self.assertEqual(parsed["lan"]["av_delay"][0], "15us")
        self.assertEqual(parsed["wan"]["handle"], "20:")
        self.assertEqual(parsed["wan"]["dropped"], 2)
        self.assertEqual(parsed["wan"]["av_delay"][0], "920us")

    def test_shortcuts_vdf_parser_and_profile_editing(self):
        import struct

        ui = _load_ui_module()

        def pack_str(k: str, v: str) -> bytes:
            return b"\x01" + k.encode() + b"\x00" + v.encode() + b"\x00"

        def pack_u32(k: str, v: int) -> bytes:
            return b"\x02" + k.encode() + b"\x00" + struct.pack("<I", v)

        vdf_bytes = (
            b"\x00shortcuts\x00"
            + b"\x000\x00"
            + pack_u32("appid", 3333333333)
            + pack_str("AppName", "Modded VR Title")
            + pack_str("Exe", '"/opt/mod/game.exe"')
            + pack_str("StartDir", '"/opt/mod"')
            + pack_str("LaunchOptions", "vr-run %command% -vr")
            + b"\x08"
            + b"\x08"
        )
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            vdf = home / ".local" / "share" / "Steam" / "userdata" / "100" / "config" / "shortcuts.vdf"
            vdf.parent.mkdir(parents=True)
            (home / ".local" / "share" / "Steam" / "steamapps").mkdir(parents=True)
            vdf.write_bytes(vdf_bytes)

            parsed = ui.parse_shortcuts_vdf(vdf)
            self.assertEqual(len(parsed), 1)
            self.assertEqual(parsed[0]["appid"], "3333333333")
            self.assertEqual(parsed[0]["name"], "Modded VR Title")
            self.assertEqual(parsed[0]["source"], "shortcut")

            # Truncated binary VDF must not crash
            broken = home / "broken.vdf"
            broken.write_bytes(b"\x00shortcuts\x00\x000\x00\x02appid\x00\x01")
            self.assertIsInstance(ui.parse_shortcuts_vdf(broken), list)

            orig_cfg = os.environ.get("XDG_CONFIG_HOME")
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            try:
                backend = ui.ProfilerBackend(home=home)
                games = backend.discover_games()
                self.assertEqual(len(games), 1)
                self.assertEqual(games[0]["source"], "shortcut")
                self.assertEqual(games[0]["synced"], "VR")
                backend.save_profile("3333333333", {"AUTO_HDR_SWITCH": "1", "USE_FSR4": "1"})
                self.assertEqual(backend.load_profile("3333333333")["AUTO_HDR_SWITCH"], "1")
                self.assertEqual(vdf.read_bytes(), vdf_bytes)
            finally:
                if orig_cfg is None:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                else:
                    os.environ["XDG_CONFIG_HOME"] = orig_cfg

    def test_benchmarks_and_stack_watchdog(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            orig_cfg = os.environ.get("XDG_CONFIG_HOME")
            orig_cache = os.environ.get("XDG_CACHE_HOME")
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ["XDG_CACHE_HOME"] = str(home / ".cache")
            try:
                backend = ui.ProfilerBackend(home=home)
                backend.benchmark_dir.mkdir(parents=True, exist_ok=True)
                (backend.benchmark_dir / "361420.json").write_text(
                    json.dumps([
                        {
                            "timestamp": "2026-11-27T10:00:00+00:00",
                            "appid": "361420",
                            "avg_fps": 142.5,
                            "low_1pct_fps": 98.2,
                            "p99_frametime_ms": 10.4,
                            "samples": 6000,
                            "fsr4": True,
                            "mlfg": False,
                            "xwayland": False,
                            "safedx12": False,
                            "vrr_cap": 240,
                        }
                    ]),
                    encoding="utf-8",
                )
                runs = backend.list_benchmarks("361420")
                self.assertEqual(len(runs), 1)
                table_txt = backend.format_benchmarks_text(runs)
                self.assertIn("142.5", table_txt)
                self.assertIn("98.2", table_txt)
                self.assertIn("10.40", table_txt)

                # Shader cache usage measurement
                sc_dir = home / ".cache" / "mesa_shader_cache_sf"
                sc_dir.mkdir(parents=True)
                (sc_dir / "foz_cache.foz").write_bytes(b"x" * 2048)
                cache_info = backend.measure_shader_cache()
                self.assertEqual(cache_info["total_bytes"], 2048)
                self.assertEqual(cache_info["file_count"], 1)

                # Pacman downgrade & git revision regression watchdog
                paclog = home / "pacman.log"
                paclog.write_text(
                    "[2026-11-26T12:00:00+0200] [ALPM] downgraded mesa-git (27.0.0_devel.235000.aaa-1 -> 27.0.0_devel.234800.bbb-1)\n"
                    "[2026-11-26T12:05:00+0200] [ALPM] upgraded xrizer-git (0.6.r12.gabc-1 -> 0.6.r8.gdef-1)\n",
                    encoding="utf-8",
                )
                warns = ui.detect_pacman_downgrades(paclog)
                self.assertEqual(len(warns), 2)
                self.assertIn("mesa-git", warns[0])
                self.assertIn("xrizer-git", warns[1])
                # Second call within 30s returns cached results cleanly
                warns_cached = ui.detect_pacman_downgrades(paclog)
                self.assertEqual(warns_cached, warns)

                # Batched pacman -Q query runs in a single subprocess invocation
                mock_bin = home / "mock-bin"
                mock_bin.mkdir()
                call_log = home / "pacman.calls"
                pacman_mock = mock_bin / "pacman"
                pacman_mock.write_text(
                    "#!/bin/sh\n"
                    f'echo "$*" >> "{call_log}"\n'
                    'echo "mesa-git 27.0.0_devel.234834-1"\n'
                    'echo "mesa-git 27.0.0_devel.234834-1"\n'
                    'echo "mangohud 0.8.4-1.1"\n'
                    'echo "error: package \'xrizer\' was not found" >&2\n'
                    "exit 1\n",
                    encoding="utf-8",
                )
                pacman_mock.chmod(0o755)
                orig_path = os.environ.get("PATH", "")
                os.environ["PATH"] = f"{mock_bin}:{orig_path}"
                try:
                    versions = backend.collect_stack_versions()
                finally:
                    os.environ["PATH"] = orig_path
                self.assertEqual(len(call_log.read_text(encoding="utf-8").splitlines()), 1)
                self.assertEqual(
                    versions,
                    [("mesa-git", "27.0.0_devel.234834-1"), ("mangohud", "0.8.4-1.1")],
                )
            finally:
                if orig_cfg is None:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                else:
                    os.environ["XDG_CONFIG_HOME"] = orig_cfg
                if orig_cache is None:
                    os.environ.pop("XDG_CACHE_HOME", None)
                else:
                    os.environ["XDG_CACHE_HOME"] = orig_cache

    def test_backend_cancellation_stops_pending_work_and_subprocesses(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            steamapps = home / ".local" / "share" / "Steam" / "steamapps"
            steamapps.mkdir(parents=True)
            for i in range(8):
                appid = 900000 + i
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"name"\t\t"Slow Game {i}"\n}}\n',
                    encoding="utf-8",
                )

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            calls_file = home / "detect.calls"
            detect_mock = mock_bin / "steam-auto-detect"
            detect_mock.write_text(
                "#!/bin/sh\n"
                f'echo "$*" >> "{calls_file}"\n'
                "sleep 20\n"
                'echo \'{"class":"standard","is_vr":false}\'\n',
                encoding="utf-8",
            )
            detect_mock.chmod(0o755)

            run_mock = mock_bin / "steam-auto-run"
            run_mock.write_text(
                "#!/bin/sh\n"
                "sleep 20\n"
                'echo "doctor ok"\n',
                encoding="utf-8",
            )
            run_mock.chmod(0o755)

            backend = ui.ProfilerBackend(home=home)
            backend.script_dir = mock_bin

            games_result: list[list[dict]] = []
            telemetry_result: list[dict] = []

            t_games = threading.Thread(
                target=lambda: games_result.append(backend.discover_games()),
                daemon=True,
            )
            t_tel = threading.Thread(
                target=lambda: telemetry_result.append(backend.collect_telemetry()),
                daemon=True,
            )
            t_games.start()
            t_tel.start()

            # Wait until slow child processes have actually spawned
            deadline = time.monotonic() + 3.0
            while time.monotonic() < deadline:
                if calls_file.is_file() and calls_file.read_text(encoding="utf-8").strip():
                    with backend._proc_lock:
                        if backend._active_procs:
                            break
                time.sleep(0.02)

            start_cancel = time.monotonic()
            backend.cancel()
            t_games.join(timeout=2.0)
            t_tel.join(timeout=2.0)
            elapsed = time.monotonic() - start_cancel

            self.assertFalse(t_games.is_alive(), "discover_games did not stop promptly after cancel()")
            self.assertFalse(t_tel.is_alive(), "collect_telemetry did not stop promptly after cancel()")
            self.assertLess(elapsed, 2.0)
            self.assertTrue(backend.is_cancelled())
            self.assertEqual(games_result, [[]])
            self.assertEqual(len(telemetry_result), 1)
            with backend._proc_lock:
                self.assertEqual(len(backend._active_procs), 0)
            invocations = calls_file.read_text(encoding="utf-8").splitlines()
            self.assertGreaterEqual(len(invocations), 1)
            self.assertLess(len(invocations), 8)

    def test_qt_gui_exits_promptly_on_window_close_and_sigint(self):
        ui = _load_ui_module()
        binding, _ = ui.detect_qt_binding()
        if binding is None:
            self.skipTest("Neither PySide6 nor PyQt6 is installed")

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            steamapps = home / ".local" / "share" / "Steam" / "steamapps"
            steamapps.mkdir(parents=True)
            for i in range(6):
                appid = 910000 + i
                (steamapps / f"appmanifest_{appid}.acf").write_text(
                    f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"name"\t\t"Slow GUI Game {i}"\n}}\n',
                    encoding="utf-8",
                )

            mock_bin = home / "mock-bin"
            mock_bin.mkdir()
            for tool in ("steam-auto-detect", "steam-auto-run"):
                script = mock_bin / tool
                script.write_text("#!/bin/sh\nsleep 30\n", encoding="utf-8")
                script.chmod(0o755)

            env = os.environ.copy()
            env["HOME"] = str(home)
            env["XDG_CONFIG_HOME"] = str(home / ".config")
            env["XDG_STATE_HOME"] = str(home / ".local" / "state")
            env["XDG_CACHE_HOME"] = str(home / ".cache")
            env["QT_QPA_PLATFORM"] = "offscreen"

            # 1) Closing the main window terminates background scans and exits promptly without hanging
            close_driver = (
                "import importlib.machinery, importlib.util, sys\n"
                "from pathlib import Path\n"
                f"loader = importlib.machinery.SourceFileLoader('steam_auto_ui', {str(UI)!r})\n"
                "spec = importlib.util.spec_from_loader(loader.name, loader)\n"
                "mod = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(mod)\n"
                "_, (QtWidgets, QtCore) = mod.detect_qt_binding()\n"
                f"backend = mod.ProfilerBackend(home=Path({str(home)!r}))\n"
                f"backend.script_dir = Path({str(mock_bin)!r})\n"
                "app = QtWidgets.QApplication(sys.argv)\n"
                "def _close_main():\n"
                "    for w in app.topLevelWidgets():\n"
                "        if isinstance(w, QtWidgets.QMainWindow):\n"
                "            w.close()\n"
                "            return\n"
                "    app.quit()\n"
                "QtCore.QTimer.singleShot(250, _close_main)\n"
                "sys.exit(mod.run_qt_gui(backend))\n"
            )
            t0 = time.monotonic()
            res = subprocess.run(
                [sys.executable, "-c", close_driver],
                env=env,
                text=True,
                capture_output=True,
                timeout=8,
                check=False,
            )
            elapsed = time.monotonic() - t0
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("Traceback", res.stderr)
            self.assertNotIn("QThread", res.stderr)
            self.assertLess(elapsed, 4.0)

            # 2) SIGINT (Ctrl+C) exits with status 0 and zero traceback
            sigint_driver = (
                "import importlib.machinery, importlib.util, sys\n"
                "from pathlib import Path\n"
                f"loader = importlib.machinery.SourceFileLoader('steam_auto_ui', {str(UI)!r})\n"
                "spec = importlib.util.spec_from_loader(loader.name, loader)\n"
                "mod = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(mod)\n"
                "_, (QtWidgets, QtCore) = mod.detect_qt_binding()\n"
                f"backend = mod.ProfilerBackend(home=Path({str(home)!r}))\n"
                f"backend.script_dir = Path({str(mock_bin)!r})\n"
                "app = QtWidgets.QApplication(sys.argv)\n"
                "QtCore.QTimer.singleShot(150, lambda: print('GUI_READY', flush=True))\n"
                "sys.exit(mod.run_qt_gui(backend))\n"
            )
            proc = subprocess.Popen(
                [sys.executable, "-c", sigint_driver],
                env=env,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            try:
                assert proc.stdout is not None
                ready_line = proc.stdout.readline().strip()
                self.assertEqual(ready_line, "GUI_READY")
                t_sig = time.monotonic()
                proc.send_signal(signal.SIGINT)
                _, stderr = proc.communicate(timeout=5)
                sig_elapsed = time.monotonic() - t_sig
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate()
            self.assertEqual(proc.returncode, 0, stderr)
            self.assertNotIn("Traceback", stderr)
            self.assertNotIn("KeyboardInterrupt", stderr)
            self.assertNotIn("QThread", stderr)
            self.assertLess(sig_elapsed, 3.0)

    def test_i18n_catalog_locale_detection_and_cli_lang_flag(self):
        ui = _load_ui_module()
        expected_langs = {
            "en", "fi",
            "ru", "uk", "be", "kk", "uz", "hy", "az", "ky", "tg",
            "pl", "cs", "sk", "bg", "sr", "hr", "sl",
            "de", "fr", "es", "pt", "it", "ja", "ko", "zh-CN", "tr",
        }
        supported_codes = {code for code, _ in ui.SUPPORTED_LANGUAGES}
        self.assertEqual(supported_codes, expected_langs)

        import re

        en_keys = set(ui.TRANSLATIONS["en"].keys())
        self.assertEqual(en_keys, set(ui._I18N_KEYS))
        placeholder_re = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
        en_placeholders = {k: set(placeholder_re.findall(v)) for k, v in ui.TRANSLATIONS["en"].items()}
        for code in expected_langs:
            self.assertIn(code, ui.TRANSLATIONS)
            self.assertEqual(set(ui.TRANSLATIONS[code].keys()), en_keys, f"Key mismatch in {code}")
            for k, val in ui.TRANSLATIONS[code].items():
                self.assertTrue(isinstance(val, str) and val.strip(), f"Empty translation {code}.{k}")
                self.assertEqual(set(placeholder_re.findall(val)), en_placeholders[k], f"Placeholder mismatch in {code}.{k}")
            # Verify fallback for unknown key gracefully returns key itself
            self.assertEqual(ui.tr(code, "__nonexistent_key__"), "__nonexistent_key__")
            # v2.4.0: Verify AFMF toggle, locked tooltip, presets and preview keys exist in all 27 languages
            for extra_key in (
                "toggle_USE_AFMF",
                "tip_afmf_locked",
                "preset_auto",
                "preset_balanced",
                "preview_label",
                "preview_placeholder",
            ):
                self.assertNotEqual(ui.tr(code, extra_key), extra_key)
                self.assertTrue(ui.tr(code, extra_key).strip())

        # Locale normalization & env precedence
        self.assertEqual(ui.normalize_lang("zh_CN.UTF-8"), "zh-CN")
        self.assertEqual(ui.normalize_lang("fi_FI.UTF-8"), "fi")
        self.assertEqual(ui.normalize_lang("uk_UA.UTF-8"), "uk")
        self.assertEqual(ui.normalize_lang("pt_BR.UTF-8"), "pt")
        self.assertEqual(ui.normalize_lang("C.UTF-8"), "en")
        self.assertEqual(ui.normalize_lang("xx_YY"), "en")
        self.assertEqual(ui.detect_system_lang({"LC_ALL": "fi_FI.UTF-8", "LANG": "ru_RU.UTF-8"}), "fi")
        self.assertEqual(ui.detect_system_lang({"LC_MESSAGES": "uk_UA.UTF-8", "LANG": "de_DE.UTF-8"}), "uk")
        self.assertEqual(ui.detect_system_lang({"LANG": "ja_JP.UTF-8"}), "ja")
        self.assertEqual(ui.detect_system_lang({"LANG": "POSIX"}), "en")

        # CLI --lang and LC_ALL check
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env.pop("DISPLAY", None)
            env.pop("WAYLAND_DISPLAY", None)
            env["HOME"] = tmp
            env["XDG_CONFIG_HOME"] = f"{tmp}/.config"
            env["XDG_STATE_HOME"] = f"{tmp}/.local/state"
            env["LC_ALL"] = "uk_UA.UTF-8"

            res_auto = subprocess.run([str(UI), "--check"], env=env, text=True, capture_output=True, check=False)
            self.assertEqual(res_auto.returncode, 0, res_auto.stderr)
            payload_auto = json.loads(res_auto.stdout)
            self.assertEqual(payload_auto["language"], "uk")
            self.assertTrue(payload_auto["i18n_verified"])
            self.assertEqual(set(payload_auto["supported_languages"]), expected_langs)

            res_explicit = subprocess.run(
                [str(UI), "--check", "--lang", "fi"], env=env, text=True, capture_output=True, check=False
            )
            self.assertEqual(res_explicit.returncode, 0, res_explicit.stderr)
            payload_fi = json.loads(res_explicit.stdout)
            self.assertEqual(payload_fi["language"], "fi")

    def test_multilingual_docs_completeness_links_and_privacy(self):
        import re

        expected_guides = [
            ROOT / "docs" / "USER_GUIDE.md",
            ROOT / "docs" / "ARCHITECTURE.md",
            ROOT / "docs" / "i18n" / "nordic" / "USER_GUIDE.fi.md",
            *[ROOT / "docs" / "i18n" / "cis" / f"USER_GUIDE.{c}.md" for c in ("ru", "uk", "be", "kk", "uz", "hy", "az", "ky", "tg")],
            *[ROOT / "docs" / "i18n" / "slavic" / f"USER_GUIDE.{c}.md" for c in ("pl", "cs", "sk", "bg", "sr", "hr", "sl")],
            *[ROOT / "docs" / "i18n" / "global" / f"USER_GUIDE.{c}.md" for c in ("es", "de", "fr", "pt", "it", "ja", "ko", "zh-CN", "tr")],
        ]
        for guide in expected_guides:
            self.assertTrue(guide.is_file(), f"Missing doc: {guide}")
            content = guide.read_text(encoding="utf-8")
            self.assertGreaterEqual(len(content.splitlines()), 100, f"Guide looks like a stub: {guide}")
            for token in (
                "steam-auto-run", "vr-run", "steam-auto-ui", "PROTON_ADD_CONFIG",
                "AUTO_HDR_SWITCH=1", "BENCH=1", "BLEEDING_EDGE=1", "USE_STEAM_CONTROLLER=",
                "594650", "forceinputappid", "--with-steam-controller",
            ):
                self.assertIn(token, content, f"Missing token {token} in {guide}")

        # Verify all relative markdown links in README and i18n index files resolve cleanly
        index_files = [
            ROOT / "README.md",
            ROOT / "docs" / "i18n" / "README.md",
            ROOT / "docs" / "i18n" / "nordic" / "README.md",
            ROOT / "docs" / "i18n" / "cis" / "README.md",
            ROOT / "docs" / "i18n" / "slavic" / "README.md",
            ROOT / "docs" / "i18n" / "global" / "README.md",
        ]
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for idx_file in index_files:
            self.assertTrue(idx_file.is_file(), f"Missing index: {idx_file}")
            text = idx_file.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target_path = (idx_file.parent / target.split("#", 1)[0]).resolve()
                self.assertTrue(target_path.exists(), f"Broken link '{target}' in {idx_file}")

        # Ensure zero hardcoded personal home paths in repo source/docs/tests
        home_re = re.compile(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b")
        for scan_root in (
            ROOT / "bin", ROOT / "docs", ROOT / "tests", ROOT / "share", ROOT / "scripts",
            ROOT / "install.sh", ROOT / "README.md", ROOT / "CHANGELOG.md",
            ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md",
        ):
            if not scan_root.exists():
                continue
            paths = [scan_root] if scan_root.is_file() else [p for p in scan_root.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
            for p in paths:
                self.assertIsNone(
                    home_re.search(p.read_text(encoding="utf-8", errors="ignore")),
                    f"Hardcoded personal path found in {p}",
                )

    def test_official_steam_stack_and_running_guard(self):
        from unittest import mock as _mock
        ui = _load_ui_module()
        self.assertNotIn("aurora-bin", ui.STACK_PACKAGES)
        self.assertNotIn("aurora", ui.STACK_PACKAGES)
        self.assertIn("mesa-git", ui.STACK_PACKAGES)

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            cfg_home = home / ".config"
            data_home = home / ".local" / "share"
            steam_lib = data_home / "Steam"
            (steam_lib / "steamapps").mkdir(parents=True)
            vdf = steam_lib / "userdata" / "12345" / "config" / "localconfig.vdf"
            vdf.parent.mkdir(parents=True)
            vdf.write_text(
                '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"apps"\n\t\t\t\t{\n\t\t\t\t\t"551234"\n\t\t\t\t\t{\n\t\t\t\t\t\t"LaunchOptions"\t\t"steam-auto-run %command%"\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
                encoding="utf-8",
            )

            orig_env = {k: os.environ.get(k) for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME")}
            os.environ["XDG_CONFIG_HOME"] = str(cfg_home)
            os.environ["XDG_DATA_HOME"] = str(data_home)
            try:
                backend = ui.ProfilerBackend(home=home)
                libs = backend.discover_steam_libraries()
                self.assertIn(steam_lib.resolve(), [p.resolve() for p in libs])
                synced = backend._read_synced_map(libs)
                self.assertEqual(synced.get("551234"), "Yes")

                with _mock.patch.object(backend, "_run_cmd", return_value=(0, "12345")):
                    self.assertTrue(backend.is_steam_running())
                with _mock.patch.object(backend, "_run_cmd", return_value=(1, "")):
                    self.assertFalse(backend.is_steam_running())
            finally:
                for k, val in orig_env.items():
                    if val is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = val

    def test_phase5_global_config_atomic_reload_and_system_profile_check(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            drm = home / "drm"
            card = drm / "card0" / "device"
            card.mkdir(parents=True)
            (card / "vendor").write_text("0x1002\n", encoding="utf-8")
            (card / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")
            ntsync = home / "ntsync"
            ntsync.write_text("", encoding="utf-8")

            orig_env = {k: os.environ.get(k) for k in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "SAP_DRM_DIR", "SAP_NTSYNC_DEV")}
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ["XDG_STATE_HOME"] = str(home / ".local" / "state")
            os.environ["SAP_DRM_DIR"] = str(drm)
            os.environ["SAP_NTSYNC_DEV"] = str(ntsync)
            try:
                backend = ui.ProfilerBackend(home=home)
                sys_prof = backend.detect_system_profile()
                self.assertEqual(sys_prof["gpu_vendor"], "amd")
                self.assertTrue(sys_prof["rdna4"])
                self.assertTrue(sys_prof["ntsync_available"])

                gpath, _warns = backend.save_global_config({"USE_XWAYLAND": "1", "USE_GAME_PERFORMANCE": "0"})
                self.assertTrue(gpath.is_file())
                self.assertEqual(gpath.stat().st_mode & 0o777, 0o644)

                loaded_default = backend.load_profile("999001", game={"appid": "999001", "class": "standard"})
                self.assertEqual(loaded_default["USE_XWAYLAND"], "1")
                self.assertEqual(loaded_default["USE_GAME_PERFORMANCE"], "0")

                ppath, _pwarns = backend.save_profile("999001", {"USE_XWAYLAND": "0", "USE_GAME_PERFORMANCE": "1"}, game_class="standard")
                self.assertEqual(ppath.stat().st_mode & 0o777, 0o644)
                loaded_override = backend.load_profile("999001", game={"appid": "999001", "class": "standard"})
                self.assertEqual(loaded_override["USE_XWAYLAND"], "0")
                self.assertEqual(loaded_override["USE_GAME_PERFORMANCE"], "1")

                log_file = home / ".local" / "state" / "steam-auto-profiler" / "last-999001.log"
                log_file.parent.mkdir(parents=True, exist_ok=True)
                log_file.write_text(
                    "appid=999001\nruntime_target=proton\nproton_flavor=proton-cachyos-slr\n"
                    "anticheat_detected=0\nprofile_source=profile\nexit_code=0\n",
                    encoding="utf-8",
                )
                parsed_log = backend.read_log(log_file)
                self.assertEqual(parsed_log["runtime_target"], "proton")
                self.assertEqual(parsed_log["proton_flavor"], "proton-cachyos-slr")
                self.assertEqual(parsed_log["profile_source"], "profile")
            finally:
                for k, val in orig_env.items():
                    if val is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = val

        chk = subprocess.run([sys.executable, str(ROOT / "bin" / "steam-auto-ui"), "--check"], text=True, capture_output=True, check=False)
        self.assertEqual(chk.returncode, 0, chk.stderr)
        data = json.loads(chk.stdout)
        self.assertEqual(data["status"], "ok")
        self.assertIn(data["qt_binding"], ("PyQt6", "PySide6", "unavailable"))
        self.assertIn("system_profile", data)

    def test_preview_env_passes_in_memory_toggles_without_writing_profile(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            mock_run_plain = home / "mock-steam-auto-run-plain"
            mock_run_plain.write_text(
                "#!/bin/sh\n"
                'printf "ARGS:%s\\n" "$*"\n'
                "env | grep -E '^(USE_[A-Z0-9_]+|VRR_CAP|NO_GUI|LD_PRELOAD)=' | sort\n",
                encoding="utf-8",
            )
            mock_run_plain.chmod(0o755)
            mock_run_json = home / "mock-steam-auto-run-json"
            mock_run_json.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "if '--json' not in sys.argv:\n"
                "    print('ARGS:' + ' '.join(sys.argv[1:]))\n"
                "    sys.exit(0)\n"
                "print(json.dumps({\n"
                "    'schema_version': 1, 'appid': '361420', 'class': 'standard',\n"
                "    'compat_tokens': ['wayland'], 'guards': ['test-guard'],\n"
                "    'env': {'USE_BLEEDING_EDGE': os.environ.get('USE_BLEEDING_EDGE', ''), 'USE_XWAYLAND': os.environ.get('USE_XWAYLAND', ''), 'NO_GUI': os.environ.get('NO_GUI', ''), 'SHARPEN_PRESET': os.environ.get('SHARPEN_PRESET', '')}\n"
                "}))\n",
                encoding="utf-8",
            )
            mock_run_json.chmod(0o755)

            orig_xdg = os.environ.get("XDG_CONFIG_HOME")
            orig_ld = os.environ.get("LD_PRELOAD")
            os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
            os.environ.pop("LD_PRELOAD", None)
            try:
                backend = ui.ProfilerBackend(home=home)
                # 1) Plain-text fallback compatibility
                backend.find_tool = lambda name: str(mock_run_plain) if name == "steam-auto-run" else None
                res_plain = backend.preview_env_structured(
                    "361420",
                    {
                        "USE_BLEEDING_EDGE": "0",
                        "USE_XWAYLAND": "1",
                        "VRR_CAP": "",
                        "LD_PRELOAD": "/tmp/evil.so",
                    },
                )
                out = res_plain["raw"]
                # 2) Structured --dry-run --json path
                backend.find_tool = lambda name: str(mock_run_json) if name == "steam-auto-run" else None
                res_json = backend.preview_env_structured(
                    "361420",
                    {
                        "USE_BLEEDING_EDGE": "0",
                        "USE_XWAYLAND": "1",
                        "SHARPEN_PRESET": "sharp-taa",
                        "LD_PRELOAD": "/tmp/evil.so",
                    },
                )
            finally:
                if orig_xdg is None:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                else:
                    os.environ["XDG_CONFIG_HOME"] = orig_xdg
                if orig_ld is not None:
                    os.environ["LD_PRELOAD"] = orig_ld

            self.assertEqual(res_plain["format"], "text")
            self.assertIn("ARGS:--dry-run 361420", out)
            self.assertIn("USE_BLEEDING_EDGE=0", out)
            self.assertIn("USE_XWAYLAND=1", out)
            self.assertIn("NO_GUI=1", out)
            self.assertNotIn("VRR_CAP=", out)
            self.assertNotIn("LD_PRELOAD=/tmp/evil.so", out)
            self.assertEqual(res_json["format"], "json")
            self.assertEqual(res_json["data"]["env"]["SHARPEN_PRESET"], "sharp-taa")
            self.assertIn("Guard: test-guard", res_json["raw"])
            self.assertFalse((home / ".config" / "steam-auto-profiler" / "profiles").exists())

    def test_godot_and_defilade_smart_defaults(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            drm = home / "drm"
            dev = drm / "card0" / "device"
            dev.mkdir(parents=True)
            (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
            (dev / "device").write_text("0x7550\n", encoding="utf-8")
            (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

            orig_drm = os.environ.get("SAP_DRM_DIR")
            os.environ["SAP_DRM_DIR"] = str(drm)
            try:
                backend = ui.ProfilerBackend(home=home)
                for aid in ("5592220", "5246700"):
                    prof = backend._compute_smart_defaults(aid)
                    self.assertEqual(prof["USE_XWAYLAND"], "1")
                    self.assertEqual(prof["USE_BLEEDING_EDGE"], "0")
                    self.assertEqual(prof["USE_TRANSFER_QUEUE"], "0")
                    self.assertEqual(prof["USE_VK_VIDEO_DECODE"], "0")
                    self.assertEqual(prof["USE_REFLEX_LAYER"], "0")
                    self.assertEqual(prof["USE_AFMF"], "0")
                    self.assertEqual(prof["USE_OPTISCALER"], "0")
                    self.assertEqual(prof["USE_SHARPEN"], "0")
                    self.assertEqual(prof["USE_FSR4"], "0")
                    self.assertEqual(prof["AUTO_HDR_SWITCH"], "0")

                godot_game_prof = backend._compute_smart_defaults(
                    "999888",
                    game={"appid": "999888", "class": "standard", "runtime": "proton", "engine_godot": True},
                )
                self.assertEqual(godot_game_prof["USE_XWAYLAND"], "1")
                self.assertEqual(godot_game_prof["USE_FSR4"], "0")
                self.assertEqual(godot_game_prof["USE_BLEEDING_EDGE"], "0")
            finally:
                if orig_drm is None:
                    os.environ.pop("SAP_DRM_DIR", None)
                else:
                    os.environ["SAP_DRM_DIR"] = orig_drm

    def test_compute_smart_defaults_use_openal_hrtf_auto(self):
        ui = _load_ui_module()
        with tempfile.TemporaryDirectory() as tmp:
            backend = ui.ProfilerBackend(home=Path(tmp))
            prof = backend._compute_smart_defaults(
                "999001",
                game={"appid": "999001", "class": "standard", "runtime": "proton"},
            )
            self.assertEqual(prof["USE_OPENAL_HRTF"], "auto")
            self.assertEqual(prof["USE_SPATIAL_SOUND"], "auto")
            self.assertEqual(prof["USE_STEAM_CONTROLLER"], "auto")
            self.assertEqual(ui.validate_profile({}, "standard")[0]["USE_OPENAL_HRTF"], "auto")


if __name__ == "__main__":
    unittest.main()
