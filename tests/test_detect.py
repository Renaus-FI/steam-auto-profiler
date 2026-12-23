import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DETECT = ROOT / "bin" / "steam-auto-detect"


class DetectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.steam = self.home / ".local/share/Steam"
        self.apps = self.steam / "steamapps"
        self.common = self.apps / "common"
        self.common.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def create_game(self, appid, name, files=(), dirs=()):
        game_dir = self.common / name.replace(" ", "_")
        game_dir.mkdir()
        for relative in files:
            path = game_dir / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        for relative in dirs:
            (game_dir / relative).mkdir(parents=True, exist_ok=True)
        acf = self.apps / f"appmanifest_{appid}.acf"
        acf.write_text(
            f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"installdir"\t\t"{game_dir.name}"\n\t"name"\t\t"{name}"\n}}\n',
            encoding="utf-8",
        )
        return game_dir

    def classify(self, appid):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        result = subprocess.run(
            [str(DETECT), "--json", str(appid)],
            env=env,
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(result.stdout)

    def test_tier1_eac_or_battleye(self):
        self.create_game("1001", "Anti Cheat", files=("EasyAntiCheat/EasyAntiCheat.exe",))
        report = self.classify("1001")
        self.assertEqual(report["class"], "competitive-anticheat")
        self.assertFalse(report["sharpen_layer"])
        self.assertIn("proton_add_config", report)

    def test_tier2_native_fsr(self):
        self.create_game("1002", "Native FSR", files=("amdxcffx64.dll",))
        report = self.classify("1002")
        self.assertEqual(report["class"], "native-fsr")
        self.assertTrue(report["has_fsr"])
        self.assertIn("fsr4", report["proton_add_config"].split(","))

    def test_modular_fidelityfx_wins_over_streamline_dlls(self):
        cases = (
            ("1006", "Modular Upscaler", "amd_fidelityfx_upscaler_dx12.dll"),
            ("1007", "Modular Loader", "amd_fidelityfx_loader_dx12.dll"),
        )
        for appid, name, fidelityfx_dll in cases:
            with self.subTest(fidelityfx_dll=fidelityfx_dll):
                self.create_game(
                    appid,
                    name,
                    files=(fidelityfx_dll, "nvngx_dlssd.dll", "sl.interposer.dll"),
                )
                report = self.classify(appid)
                self.assertEqual(report["class"], "native-fsr4")
                self.assertFalse(report["optiscaler"])

    def test_tier3_dlss_xess_cef(self):
        self.create_game(
            "1003",
            "Legacy",
            files=("nvngx_dlss.dll", "libxess.dll", "launcher/EADesktop.exe"),
        )
        report = self.classify("1003")
        self.assertEqual(report["class"], "legacy-upscaler")
        self.assertTrue(report["has_dlss"])
        self.assertTrue(report["has_xess"])

    def test_tier4_standard(self):
        self.create_game("1004", "Classic", files=("Game.exe",))
        report = self.classify("1004")
        self.assertEqual(report["class"], "standard")
        self.assertFalse(report["has_dlss"])
        self.assertFalse(report["has_xess"])
        self.assertFalse(report["has_fsr"])
        self.assertFalse(report["has_reflex"])
        # v2.2.0: non-anticheat Proton titles default to bleeding_edge=True (wow64 + fsr4)
        self.assertTrue(report["bleeding_edge"])
        tokens = report["proton_add_config"].split(",")
        self.assertIn("wow64", tokens)
        self.assertIn("fsr4", tokens)

        # Opting out via CONSERVATIVE=1 or BLEEDING_EDGE=0 restores baseline tokens
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["CONSERVATIVE"] = "1"
        cons_raw = subprocess.run(
            [str(DETECT), "--json", "1004"],
            env=env,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        cons = json.loads(cons_raw)
        self.assertFalse(cons["bleeding_edge"])
        self.assertNotIn("wow64", cons["proton_add_config"].split(","))
        self.assertNotIn("fsr4", cons["proton_add_config"].split(","))

    def test_saved_profile_overrides_compat_tokens(self):
        self.create_game("1005", "Profiled", files=("Game.exe",))
        profile_dir = self.home / ".config/steam-auto-profiler/profiles"
        profile_dir.mkdir(parents=True)
        (profile_dir / "1005.env").write_text(
            "USE_XWAYLAND=1\n"
            "USE_MLFG=1\n"
            "USE_SDL=1\n"
            "USE_SAFEDX12=1\n"
            "PROTON_NO_NTSYNC=1\n",
            encoding="utf-8",
        )
        report = self.classify("1005")
        tokens = report["proton_add_config"].split(",")
        self.assertIn("mlfg", tokens)
        self.assertIn("sdlinput", tokens)
        self.assertIn("nontsync", tokens)
        self.assertNotIn("vkd3dbindlesstb", tokens)
        self.assertNotIn("dxvklowlatency", tokens)

    def test_vr_detection_openvr_openxr_and_vrmanifest(self):
        cases = (
            ("2001", "Half Life VR", ("bin/openvr_api.dll", "game.exe")),
            ("2002", "OpenXR Flight", ("openxr_loader.dll", "sim.exe")),
            ("2003", "Manifest VR", ("actions/game.vrmanifest", "app.exe")),
        )
        for appid, name, files in cases:
            with self.subTest(appid=appid):
                self.create_game(appid, name, files=files)
                report = self.classify(appid)
                self.assertTrue(report["is_vr"])
                self.assertEqual(report["class"], "vr")
                env = os.environ.copy()
                env["HOME"] = str(self.home)
                raw = subprocess.run(
                    [str(DETECT), appid],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=True,
                ).stdout
                self.assertIn("AUTO_IS_VR=1", raw)

    def test_upscaler_sdk_info_fsr31_vs_legacy(self):
        self.create_game("2010", "Modern FSR4", files=("amd_fidelityfx_upscaler_dx12.dll", "game.exe"))
        modern = self.classify("2010")
        self.assertIn("FidelityFX 3.1+", modern["upscaler_info"])
        self.assertIn("PROTON_FSR4_UPGRADE=1", modern["upscaler_info"])
        self.assertNotIn("will not hook", modern["upscaler_info"])

        self.create_game("2011", "Legacy Upscaler", files=("ffx_fsr2_api_x64.dll", "nvngx_dlss.dll", "game.exe"))
        legacy = self.classify("2011")
        self.assertIn("Legacy upscaler", legacy["upscaler_info"])
        self.assertIn("will not hook", legacy["upscaler_info"])
        self.assertIn("USE_OPTISCALER=1", legacy["upscaler_info"])

    def test_non_steam_shortcut_binary_vdf_detection(self):
        import struct

        sc_dir = self.common / "NonSteam_Game"
        sc_dir.mkdir(parents=True)
        (sc_dir / "nvngx_dlss.dll").touch()
        (sc_dir / "game.exe").touch()

        def pack_str(k: str, v: str) -> bytes:
            return b"\x01" + k.encode() + b"\x00" + v.encode() + b"\x00"

        def pack_u32(k: str, v: int) -> bytes:
            return b"\x02" + k.encode() + b"\x00" + struct.pack("<I", v)

        vdf_bytes = (
            b"\x00shortcuts\x00"
            + b"\x000\x00"
            + pack_u32("appid", 3123456789)
            + pack_str("AppName", "Cyber Shortcut")
            + pack_str("Exe", f'"{sc_dir / "game.exe"}"')
            + pack_str("StartDir", f'"{sc_dir}"')
            + pack_str("LaunchOptions", "steam-auto-run %command%")
            + b"\x08"
            + b"\x001\x00"
            + pack_u32("appid", 3987654321)
            + pack_str("AppName", "VR Shortcut")
            + pack_str("Exe", '"/opt/vr/app.exe"')
            + pack_str("StartDir", '"/opt/vr"')
            + pack_str("LaunchOptions", "vr-run %command% -vr")
            + b"\x08"
            + b"\x08"
        )
        vdf_path = self.steam / "userdata" / "100" / "config" / "shortcuts.vdf"
        vdf_path.parent.mkdir(parents=True, exist_ok=True)
        vdf_path.write_bytes(vdf_bytes)

        rep1 = self.classify("3123456789")
        self.assertEqual(rep1["source"], "shortcut")
        self.assertEqual(rep1["game"], "Cyber Shortcut")
        self.assertTrue(rep1["has_dlss"])
        self.assertIn("USE_OPTISCALER=1", rep1["upscaler_info"])

        rep2 = self.classify("3987654321")
        self.assertEqual(rep2["source"], "shortcut")
        self.assertEqual(rep2["game"], "VR Shortcut")
        self.assertTrue(rep2["is_vr"])
        self.assertEqual(rep2["class"], "vr")

    def test_hunt_showdown_594650_safe_defaults_and_bleeding_edge_guard(self):
        self.create_game("594650", "Hunt: Showdown 1896", files=("hunt.exe",))
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["WAYLAND_DISPLAY"] = "wayland-0"
        env["BLEEDING_EDGE"] = "1"
        raw = subprocess.run(
            [str(DETECT), "--json", "594650"],
            env=env,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        report = json.loads(raw)
        self.assertEqual(report["class"], "competitive-anticheat")
        self.assertTrue(report["xwayland"])
        self.assertTrue(report["safedx12"])
        self.assertFalse(report["native_ags"])
        self.assertTrue(report["net_qos_hook"])
        self.assertFalse(report["bleeding_edge"])
        self.assertFalse(report["transfer_queue"])
        self.assertFalse(report["vk_video_decode"])
        tokens = report["proton_add_config"].split(",")
        self.assertNotIn("wayland", tokens)
        self.assertNotIn("vkd3dbindlesstb", tokens)
        self.assertNotIn("vkd3dlowlatency", tokens)
        self.assertNotIn("nativeags", tokens)
        self.assertNotIn("wow64", tokens)

        # Standard title defaults to bleeding_edge + wow64 + fsr4 tokens
        self.create_game("2099", "Standard Experimental", files=("game.exe",))
        raw_std = subprocess.run(
            [str(DETECT), "--json", "2099"],
            env=env,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        std_report = json.loads(raw_std)
        self.assertTrue(std_report["bleeding_edge"])
        std_tokens = std_report["proton_add_config"].split(",")
        self.assertIn("wow64", std_tokens)
        self.assertIn("fsr4", std_tokens)

    def test_smart_experimental_defaults_rdna4_reflex_and_guards(self):
        drm = self.home / "drm-rdna4"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        base_env = os.environ.copy()
        for k in ("BLEEDING_EDGE", "TRANSFER_QUEUE", "NATIVE_ANTILAG", "REFLEX_LAYER", "VK_VIDEO_DECODE", "CONSERVATIVE", "MLFG"):
            base_env.pop(k, None)
        base_env["HOME"] = str(self.home)
        base_env["SAP_DRM_DIR"] = str(drm)

        # 1) Non-anticheat RDNA 4 title with sl.reflex.dll keeps transfer_queue=False & reflex_layer=False by default (low_latency_layer#39 / Mesa 27 safety)
        self.create_game("3101", "Forza Horizon 6", files=("ForzaHorizon6.exe", "sl.reflex.dll", "amd_fidelityfx_upscaler_dx12.dll"))
        rep_fh = json.loads(subprocess.run(
            [str(DETECT), "--json", "3101"], env=base_env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep_fh["has_reflex"])
        self.assertFalse(rep_fh["reflex_layer"])
        self.assertFalse(rep_fh["transfer_queue"])
        self.assertTrue(rep_fh["native_antilag"])
        self.assertTrue(rep_fh["vk_video_decode"])
        self.assertTrue(rep_fh["bleeding_edge"])
        self.assertEqual(rep_fh["smart_defaults"]["USE_BLEEDING_EDGE"], "1")
        self.assertEqual(rep_fh["smart_defaults"]["USE_REFLEX_LAYER"], "0")
        self.assertEqual(rep_fh["smart_defaults"]["USE_TRANSFER_QUEUE"], "0")
        self.assertEqual(rep_fh["smart_defaults"]["USE_NATIVE_ANTILAG"], "1")
        self.assertEqual(rep_fh["smart_defaults"]["USE_VK_VIDEO_DECODE"], "1")
        self.assertNotIn("lowlatencylayer", rep_fh["proton_add_config"].split(","))
        self.assertIn("wow64", rep_fh["proton_add_config"].split(","))

        # 1b) RDNA 3 still auto-enables transfer_queue & reflex_layer
        drm_rdna3 = self.home / "drm-rdna3-reflex"
        dev3 = drm_rdna3 / "card0" / "device"
        dev3.mkdir(parents=True)
        (dev3 / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev3 / "device").write_text("0x744c\n", encoding="utf-8")
        (dev3 / "uevent").write_text("PCI_ID=1002:744c\n", encoding="utf-8")
        rep_rdna3 = json.loads(subprocess.run(
            [str(DETECT), "--json", "3101"], env={**base_env, "SAP_DRM_DIR": str(drm_rdna3)}, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep_rdna3["reflex_layer"])
        self.assertTrue(rep_rdna3["transfer_queue"])
        self.assertIn("lowlatencylayer", rep_rdna3["proton_add_config"].split(","))

        # 2) MLFG=1 disables native_antilag and reflex_layer
        rep_mlfg = json.loads(subprocess.run(
            [str(DETECT), "--json", "3101"], env={**base_env, "SAP_DRM_DIR": str(drm_rdna3), "MLFG": "1"}, text=True, capture_output=True, check=True
        ).stdout)
        self.assertFalse(rep_mlfg["native_antilag"])
        self.assertFalse(rep_mlfg["reflex_layer"])
        self.assertNotIn("lowlatencylayer", rep_mlfg["proton_add_config"].split(","))

        # 3) competitive-anticheat with sl.reflex.dll keeps driver-level RDNA 4 defaults safe and blocks bleeding_edge & reflex_layer
        self.create_game("3102", "AC Reflex Shooter", files=("game.exe", "sl.reflex.dll", "EasyAntiCheat/EasyAntiCheat.exe"))
        rep_ac = json.loads(subprocess.run(
            [str(DETECT), "--json", "3102"], env=base_env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_ac["class"], "competitive-anticheat")
        self.assertTrue(rep_ac["has_reflex"])
        self.assertFalse(rep_ac["transfer_queue"])
        self.assertTrue(rep_ac["native_antilag"])
        self.assertTrue(rep_ac["vk_video_decode"])
        self.assertFalse(rep_ac["reflex_layer"])
        self.assertFalse(rep_ac["bleeding_edge"])
        self.assertNotIn("lowlatencylayer", rep_ac["proton_add_config"].split(","))
        self.assertNotIn("wow64", rep_ac["proton_add_config"].split(","))

        # 4) Native Linux game hard-forces bleeding_edge=False and reflex_layer=False
        self.create_game("3103", "Native Linux Title", files=("game.x86_64",))
        rep_nat = json.loads(subprocess.run(
            [str(DETECT), "--json", "3103"], env={**base_env, "BLEEDING_EDGE": "1"}, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_nat["runtime"], "native_linux")
        self.assertFalse(rep_nat["bleeding_edge"])
        self.assertFalse(rep_nat["reflex_layer"])

    def test_v23_auto_optiscaler_legacy_upscaler_and_auto_hdr_defaults(self):
        drm_rdna4 = self.home / "drm-rdna4-v23"
        dev4 = drm_rdna4 / "card0" / "device"
        dev4.mkdir(parents=True)
        (dev4 / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev4 / "device").write_text("0x7550\n", encoding="utf-8")
        (dev4 / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        drm_rdna2 = self.home / "drm-rdna2-v23"
        dev2 = drm_rdna2 / "card0" / "device"
        dev2.mkdir(parents=True)
        (dev2 / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev2 / "device").write_text("0x73bf\n", encoding="utf-8")
        (dev2 / "uevent").write_text("PCI_ID=1002:73BF\n", encoding="utf-8")

        mock_bin = self.home / "mock-bin-v23"
        mock_bin.mkdir()
        ks = mock_bin / "kscreen-doctor"
        ks.write_text("#!/bin/sh\necho 'Output: 1 DP-1'\n", encoding="utf-8")
        ks.chmod(0o755)

        base_env = os.environ.copy()
        for k in (
            "OPTISCALER", "USE_OPTISCALER", "CONSERVATIVE", "USE_CONSERVATIVE",
            "AUTO_HDR_SWITCH", "DXVK_NO_HDR", "XWAYLAND", "USE_XWAYLAND",
        ):
            base_env.pop(k, None)
        base_env.update({
            "HOME": str(self.home),
            "SAP_DRM_DIR": str(drm_rdna4),
            "WAYLAND_DISPLAY": "wayland-0",
            "PATH": f"{mock_bin}:{base_env.get('PATH', '/usr/bin:/bin')}",
        })

        # 1) Legacy upscaler on AMD RDNA 4 auto-enables optiscaler + auto_hdr_switch
        self.create_game("4201", "DLSS Legacy Title", files=("game.exe", "nvngx_dlss.dll"))
        rep_leg = json.loads(subprocess.run(
            [str(DETECT), "--json", "4201"], env=base_env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_leg["class"], "legacy-upscaler")
        self.assertTrue(rep_leg["optiscaler"])
        self.assertTrue(rep_leg["auto_hdr_switch"])
        self.assertEqual(rep_leg["smart_defaults"]["USE_OPTISCALER"], "1")
        self.assertEqual(rep_leg["smart_defaults"]["AUTO_HDR_SWITCH"], "1")

        # 2) Explicit OPTISCALER=0, CONSERVATIVE=1, and DXVK_NO_HDR=1 opt out cleanly
        rep_opt0 = json.loads(subprocess.run(
            [str(DETECT), "--json", "4201"],
            env={**base_env, "OPTISCALER": "0", "AUTO_HDR_SWITCH": "0"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_opt0["optiscaler"])
        self.assertFalse(rep_opt0["auto_hdr_switch"])

        rep_cons = json.loads(subprocess.run(
            [str(DETECT), "--json", "4201"],
            env={**base_env, "CONSERVATIVE": "1"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_cons["optiscaler"])

        rep_nohdr = json.loads(subprocess.run(
            [str(DETECT), "--json", "4201"],
            env={**base_env, "DXVK_NO_HDR": "1"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_nohdr["auto_hdr_switch"])
        self.assertEqual(rep_nohdr["smart_defaults"]["AUTO_HDR_SWITCH"], "0")

        # 3) Non-RDNA3/4 (RDNA 2) keeps optiscaler=False by default
        rep_r2 = json.loads(subprocess.run(
            [str(DETECT), "--json", "4201"],
            env={**base_env, "SAP_DRM_DIR": str(drm_rdna2)},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_r2["optiscaler"])
        self.assertEqual(rep_r2["smart_defaults"]["USE_OPTISCALER"], "0")

        # 4) Native FSR 4, Standard, Anti-Cheat, and Native Linux keep optiscaler=False
        self.create_game("4202", "Native FSR4 Title", files=("game.exe", "amd_fidelityfx_upscaler_dx12.dll", "nvngx_dlss.dll"))
        self.create_game("4203", "AC DLSS Title", files=("game.exe", "nvngx_dlss.dll", "EasyAntiCheat/EasyAntiCheat.exe"))
        self.create_game("4204", "Standard Title", files=("game.exe",))
        self.create_game("4205", "Native Linux DLSS", files=("game.x86_64", "nvngx_dlss.dll"))
        for aid in ("4202", "4203", "4204", "4205"):
            rep = json.loads(subprocess.run(
                [str(DETECT), "--json", aid], env=base_env, text=True, capture_output=True, check=True
            ).stdout)
            self.assertFalse(rep["optiscaler"], f"Expected optiscaler=False for {aid} ({rep['class']})")
            self.assertEqual(rep["smart_defaults"]["USE_OPTISCALER"], "0")

    def test_v24_smart_auto_afmf_heuristics_and_guards(self):
        layer_dir = self.home / "vk-layers"
        layer_dir.mkdir()
        fake_so = self.home / "libafmf-linux.so"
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
        empty_layer_dir = self.home / "vk-layers-empty"
        empty_layer_dir.mkdir()

        base_env = os.environ.copy()
        for k in ("AFMF", "USE_AFMF", "MLFG", "USE_MLFG", "CONSERVATIVE", "USE_CONSERVATIVE"):
            base_env.pop(k, None)
        base_env["HOME"] = str(self.home)
        base_env["SAP_AFMF_LAYER_DIRS"] = str(layer_dir)

        def run_json(appid, extra_env=None):
            env = {**base_env, **(extra_env or {})}
            out = subprocess.run(
                [str(DETECT), "--inspect", "--json", str(appid)],
                env=env, text=True, capture_output=True, check=True,
            ).stdout
            return json.loads(out)

        # 1) Low-Latency-First: standard 3D game keeps AUTO_AFMF=0 even when afmf-linux is installed
        self.create_game("6101", "Standard 3D Game", files=("game.exe", "d3d12.dll"))
        rep_on = run_json("6101")
        self.assertTrue(rep_on["afmf_installed"])
        self.assertFalse(rep_on["afmf"])
        self.assertEqual(rep_on["AUTO_AFMF"], 0)
        self.assertEqual(rep_on["AUTO_HAS_NATIVE_FG"], 0)
        self.assertEqual(rep_on["AUTO_IS_TOOL_OR_2D"], 0)
        self.assertEqual(rep_on["smart_defaults"]["USE_AFMF"], "0")

        # Verify default shell eval output exposes AUTO_HAS_NATIVE_FG, AUTO_IS_TOOL_OR_2D, AUTO_AFMF
        raw_eval = subprocess.run(
            [str(DETECT), "6101"], env=base_env, text=True, capture_output=True, check=True
        ).stdout
        self.assertIn("AUTO_AFMF=0", raw_eval)
        self.assertIn("AUTO_HAS_NATIVE_FG=0", raw_eval)
        self.assertIn("AUTO_IS_TOOL_OR_2D=0", raw_eval)

        rep_absent = run_json("6101", {"SAP_AFMF_LAYER_DIRS": str(empty_layer_dir)})
        self.assertFalse(rep_absent["afmf_installed"])
        self.assertFalse(rep_absent["afmf"])
        self.assertEqual(rep_absent["AUTO_AFMF"], 0)
        self.assertEqual(rep_absent["smart_defaults"]["USE_AFMF"], "0")

        # 2) Native FG libraries set AUTO_HAS_NATIVE_FG=1 and AUTO_AFMF=0
        fg_cases = (
            ("6110", "FSR31 FG Game", ("game.exe", "amd_fidelityfx_framegeneration_dx12.dll")),
            ("6111", "FSR3 FG Game", ("game.exe", "ffx_fsr3fg_x64.dll")),
            ("6112", "FFX Interp Game", ("game.exe", "ffx_frameinterpolation_x64.dll")),
            ("6113", "DLSSG Game", ("game.exe", "nvngx_dlssg.dll")),
            ("6114", "Streamline DLSSG", ("game.exe", "sl.dlss_g.dll")),
            ("6115", "XeFG Lib Game", ("game.exe", "libxefg.dll")),
            ("6116", "XeFG Game", ("game.exe", "xefg.dll")),
            ("6117", "OptiScaler FG Game", ("game.exe", "OptiScaler.ini")),
        )
        for aid, gname, files in fg_cases:
            with self.subTest(fg_game=gname):
                self.create_game(aid, gname, files=files)
                rep = run_json(aid)
                self.assertTrue(rep["has_native_fg"])
                self.assertEqual(rep["AUTO_HAS_NATIVE_FG"], 1)
                self.assertFalse(rep["afmf"])
                self.assertEqual(rep["AUTO_AFMF"], 0)

        # 3) Steam tools/runtimes, pure 2D/text, and Electron/CEF-only apps set AUTO_IS_TOOL_OR_2D=1 and AUTO_AFMF=0
        tool_2d_cases = (
            ("480", "Spacewar", ("spacewar.exe",)),
            ("4690330", "Steam Tool App", ("tool.exe",)),
            ("6120", "Legacy Steam Runtime", ("run.sh",)),
            ("6121", "Proton 11.0", ("proton",)),
            ("6122", "Steamworks Common Redistributables", ("vcredist.exe",)),
            ("6123", "GeoGuessr", ("GeoGuessr.exe",)),
            ("6124", "Dwarf Fortress", ("Dwarf Fortress.exe",)),
            ("6125", "Electron Only App", ("electron.exe", "resources/app.asar", "chrome_elf.dll")),
        )
        for aid, gname, files in tool_2d_cases:
            with self.subTest(tool_or_2d=gname):
                self.create_game(aid, gname, files=files)
                rep = run_json(aid)
                self.assertTrue(rep["is_tool_or_2d"])
                self.assertEqual(rep["AUTO_IS_TOOL_OR_2D"], 1)
                self.assertFalse(rep["afmf"])
                self.assertEqual(rep["AUTO_AFMF"], 0)

        # 3D game with embedded CEF + DX12 DLL is NOT classified as Electron/CEF-only 2D
        self.create_game("6126", "3D Game With CEF", files=("game.exe", "libcef.dll", "d3d12.dll"))
        rep_cef_3d = run_json("6126")
        self.assertFalse(rep_cef_3d["is_tool_or_2d"])
        self.assertFalse(rep_cef_3d["afmf"])

        # 4) Hard locks on competitive-anticheat, AppID 594650, and VR ignore AFMF=1
        self.create_game("6130", "AC Locked", files=("game.exe", "EasyAntiCheat/EasyAntiCheat.exe"))
        self.create_game("594650", "Hunt Showdown 1896", files=("hunt.exe",))
        self.create_game("6131", "VR Locked", files=("game.exe", "openvr_api.dll"))
        for locked_id in ("6130", "594650", "6131"):
            rep_lock = run_json(locked_id, {"AFMF": "1"})
            self.assertFalse(rep_lock["afmf"], f"AFMF must remain locked off for {locked_id}")
            self.assertEqual(rep_lock["AUTO_AFMF"], 0)

        # 5) AFMF=0, CONSERVATIVE=1, and MLFG=1 opt out cleanly; explicit AFMF=1 works on non-locked native-FG title
        self.assertFalse(run_json("6101", {"AFMF": "0"})["afmf"])
        self.assertFalse(run_json("6101", {"CONSERVATIVE": "1"})["afmf"])
        self.assertFalse(run_json("6101", {"MLFG": "1"})["afmf"])
        self.assertTrue(run_json("6113", {"AFMF": "1"})["afmf"])

    def test_v241_no_hang_on_unsafe_shortcut_dirs_empty_installdir_symlinks_or_open_stdin(self):
        import struct
        import time

        # Seed an unrelated game with anti-cheat + DLSS inside $HOME/.local/share/Steam
        self.create_game(
            "7101",
            "Other AC Game",
            files=("game.exe", "EasyAntiCheat/EasyAntiCheat.exe", "nvngx_dlss.dll"),
        )

        # 1) App manifest with empty installdir and another with non-existent installdir
        (self.apps / "appmanifest_7102.acf").write_text(
            '"AppState"\n{\n\t"appid"\t\t"7102"\n\t"installdir"\t\t""\n\t"name"\t\t"Empty Install Dir"\n}\n',
            encoding="utf-8",
        )
        (self.apps / "appmanifest_7103.acf").write_text(
            '"AppState"\n{\n\t"appid"\t\t"7103"\n\t"installdir"\t\t"DoesNotExist"\n\t"name"\t\t"Missing Dir"\n}\n',
            encoding="utf-8",
        )

        # 2) Game with symlink loop back to its own directory
        loop_dir = self.create_game("7104", "Symlink Loop Game", files=("game.exe", "nvngx_dlss.dll"))
        (loop_dir / "self_loop").symlink_to(loop_dir)

        # 3) Heroic-style non-Steam shortcuts with StartDir=$HOME and StartDir=/
        def pack_str(k: str, v: str) -> bytes:
            return b"\x01" + k.encode() + b"\x00" + v.encode() + b"\x00"

        def pack_u32(k: str, v: int) -> bytes:
            return b"\x02" + k.encode() + b"\x00" + struct.pack("<I", v)

        vdf_bytes = (
            b"\x00shortcuts\x00"
            + b"\x000\x00"
            + pack_u32("appid", 2795151330)
            + pack_str("AppName", "MORDHAU")
            + pack_str("Exe", '"/opt/Heroic/heroic"')
            + pack_str("StartDir", f'"{self.home}"')
            + pack_str("LaunchOptions", '--no-gui "heroic://launch?appName=test"')
            + b"\x08"
            + b"\x001\x00"
            + pack_u32("appid", 2386697165)
            + pack_str("AppName", "Root StartDir Game")
            + pack_str("Exe", '"/usr/bin/flatpak"')
            + pack_str("StartDir", '"/"')
            + pack_str("LaunchOptions", "vr-run %command%")
            + b"\x08"
            + b"\x08"
        )
        vdf_path = self.steam / "userdata" / "100" / "config" / "shortcuts.vdf"
        vdf_path.parent.mkdir(parents=True, exist_ok=True)
        vdf_path.write_bytes(vdf_bytes)

        env = os.environ.copy()
        env["HOME"] = str(self.home)

        for aid in ("7102", "7103", "7104", "2795151330", "2386697165"):
            t0 = time.monotonic()
            res = subprocess.run(
                [str(DETECT), "--json", aid],
                env=env,
                stdin=subprocess.DEVNULL,
                text=True,
                capture_output=True,
                timeout=5,
                check=True,
            )
            self.assertLess(time.monotonic() - t0, 3.0, f"Detector too slow on {aid}")
            rep = json.loads(res.stdout)
            if aid in ("7102", "7103", "2795151330", "2386697165"):
                self.assertIsNone(rep["install_dir"], f"Unsafe/missing install_dir should not be scanned for {aid}")
            if aid == "2795151330":
                # Must NOT falsely inherit EAC/DLSS from sibling Steam game in $HOME
                self.assertEqual(rep["source"], "shortcut")
                self.assertEqual(rep["game"], "MORDHAU")
                self.assertEqual(rep["class"], "standard")
                self.assertFalse(rep["has_dlss"])
            if aid == "2386697165":
                # Empty/rejected StartDir must still preserve LaunchOptions (vr-run)
                self.assertTrue(rep["is_vr"])
                self.assertEqual(rep["class"], "vr")
            if aid == "7104":
                self.assertEqual(rep["class"], "legacy-upscaler")
                self.assertTrue(rep["has_dlss"])

        # 4) Never hangs even when stdin is an open pipe that never sends EOF
        proc = subprocess.Popen(
            [str(DETECT), "--json", "7102"],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            proc.wait(timeout=5)
            self.assertEqual(proc.returncode, 0)
            stdout_data = proc.stdout.read()
            self.assertEqual(json.loads(stdout_data)["app_id"], "7102")
        finally:
            if proc.stdin:
                proc.stdin.close()
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_v242_fh6_2483190_rdna4_stability_guard(self):
        drm = self.home / "drm-rdna4-fh6"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        self.create_game(
            "2483190",
            "Forza Horizon 6",
            files=("forzahorizon6.exe", "amd_fidelityfx_loader_dx12.dll", "amd_fidelityfx_upscaler_dx12.dll", "sl.reflex.dll"),
        )
        env = os.environ.copy()
        for k in ("BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE", "AFMF", "CONSERVATIVE"):
            env.pop(k, None)
        env["HOME"] = str(self.home)
        env["SAP_DRM_DIR"] = str(drm)
        env["SAP_IGNORE_REAL_ENVD"] = "1"
        env["WAYLAND_DISPLAY"] = "wayland-0"

        rep = json.loads(subprocess.run(
            [str(DETECT), "--json", "2483190"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep["class"], "native-fsr4")
        self.assertTrue(rep["safedx12"])
        self.assertEqual(rep["smart_defaults"]["USE_SAFEDX12"], "1")
        self.assertFalse(rep["bleeding_edge"])
        self.assertFalse(rep["transfer_queue"])
        self.assertFalse(rep["reflex_layer"])
        self.assertFalse(rep["vk_video_decode"])
        self.assertFalse(rep["afmf"])
        self.assertFalse(rep["optiscaler"])
        self.assertTrue(rep["native_antilag"])
        self.assertFalse(rep["xwayland"])
        tokens = rep["proton_add_config"].split(",")
        self.assertIn("wayland", tokens)
        self.assertIn("fsr4", tokens)
        self.assertIn("dxvklowlatency", tokens)
        self.assertNotIn("vkd3dbindlesstb", tokens)
        self.assertNotIn("vkd3dlowlatency", tokens)
        self.assertNotIn("wow64", tokens)
        self.assertNotIn("lowlatencylayer", tokens)

    def test_v243_unreal_engine_detection_and_safe_rdna4_defaults(self):
        drm = self.home / "drm-rdna4-ue"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        env = os.environ.copy()
        for k in ("BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE", "AFMF", "OPTISCALER", "CONSERVATIVE"):
            env.pop(k, None)
        env["HOME"] = str(self.home)
        env["SAP_DRM_DIR"] = str(drm)
        env["SAP_IGNORE_REAL_ENVD"] = "1"
        env["WAYLAND_DISPLAY"] = "wayland-0"

        ue_cases = (
            ("8101", "UE Shipping Game", ("FSD/Binaries/Win64/FSD-Win64-Shipping.exe",)),
            ("8102", "UE Engine Dir Game", ("Engine/Binaries/Win64/UnrealCEFSubProcess.exe", "game.exe")),
            ("8103", "UE Pak Game", ("game.exe", "Content/Paks/pakchunk0-WindowsNoEditor.pak")),
            ("8104", "UE IoStore Game", ("game.exe", "Content/Paks/global.ucas", "Content/Paks/global.utoc")),
        )
        for aid, name, files in ue_cases:
            with self.subTest(ue_game=name):
                self.create_game(aid, name, files=files)
                rep = json.loads(subprocess.run(
                    [str(DETECT), "--json", aid], env=env, text=True, capture_output=True, check=True
                ).stdout)
                self.assertTrue(rep["engine_ue"])
                self.assertEqual(rep["AUTO_ENGINE_UE"], 1)
                # AMD RADV UE defaults disable transfer_queue & bleeding_edge while keeping safe FSR4/Wayland
                self.assertFalse(rep["transfer_queue"])
                self.assertFalse(rep["bleeding_edge"])
                self.assertEqual(rep["smart_defaults"]["USE_TRANSFER_QUEUE"], "0")
                self.assertEqual(rep["smart_defaults"]["USE_BLEEDING_EDGE"], "0")
                tokens = rep["proton_add_config"].split(",")
                self.assertIn("fsr4", tokens)
                self.assertNotIn("wow64", tokens)

        # Explicit user override still enables bleeding_edge & transfer_queue on generic UE titles
        rep_ovr = json.loads(subprocess.run(
            [str(DETECT), "--json", "8101"],
            env={**env, "BLEEDING_EDGE": "1", "TRANSFER_QUEUE": "1"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertTrue(rep_ovr["bleeding_edge"])
        self.assertTrue(rep_ovr["transfer_queue"])

        # Deep Rock Galactic (548430) with unused openvr_api.dll is UE4 flatscreen, NOT VR, with RDNA 4 stability guard
        self.create_game(
            "548430",
            "Deep Rock Galactic",
            files=(
                "FSD/Binaries/Win64/FSD-Win64-Shipping.exe",
                "FSD/Content/Paks/FSD-WindowsNoEditor.pak",
                "Engine/Binaries/ThirdParty/OpenVR/OpenVRv1_5_17/Win64/openvr_api.dll",
                "nvngx_dlss.dll",
                "sl.interposer.dll",
            ),
        )
        rep_drg = json.loads(subprocess.run(
            [str(DETECT), "--json", "548430"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep_drg["engine_ue"])
        self.assertFalse(rep_drg["is_vr"])
        self.assertEqual(rep_drg["class"], "legacy-upscaler")
        self.assertFalse(rep_drg["bleeding_edge"])
        self.assertFalse(rep_drg["transfer_queue"])
        self.assertFalse(rep_drg["reflex_layer"])
        self.assertFalse(rep_drg["vk_video_decode"])
        self.assertFalse(rep_drg["optiscaler"])
        self.assertFalse(rep_drg["afmf"])
        self.assertIn("fsr4", rep_drg["proton_add_config"].split(","))
        self.assertNotIn("wow64", rep_drg["proton_add_config"].split(","))
        self.assertNotIn("lowlatencylayer", rep_drg["proton_add_config"].split(","))

    def test_not_vr_rules_black_mesa_hitman_and_explicit_vr_override(self):
        self.create_game("362890", "Black Mesa", files=("bms.exe", "bin/openvr_api.dll"))
        rep_bm = self.classify("362890")
        self.assertFalse(rep_bm["is_vr"])
        self.assertEqual(rep_bm["class"], "standard")

        self.create_game(
            "1659040",
            "HITMAN 3",
            files=("Launcher.exe", "Retail/openvr_api.dll", "Retail/nvngx_dlss.dll"),
        )
        rep_hm = self.classify("1659040")
        self.assertFalse(rep_hm["is_vr"])
        self.assertEqual(rep_hm["class"], "legacy-upscaler")

        lc = self.steam / "userdata" / "12345" / "config" / "localconfig.vdf"
        lc.parent.mkdir(parents=True, exist_ok=True)
        lc.write_text(
            '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"apps"\n\t\t\t\t{\n\t\t\t\t\t"1659040"\n\t\t\t\t\t{\n\t\t\t\t\t\t"LaunchOptions"\t\t"vr-run %command%"\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
            encoding="utf-8",
        )
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["SAP_NO_CACHE"] = "1"
        rep_hm_vr = json.loads(subprocess.run(
            [str(DETECT), "--json", "1659040"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep_hm_vr["is_vr"])
        self.assertEqual(rep_hm_vr["class"], "vr")

    def test_active_matter_native_linux_multi_depot_and_explicit_proton_pin(self):
        self.create_game(
            "2887580",
            "Active Matter",
            files=(
                "BattlEye/BEService_x64.exe",
                "launcher.exe",
                "bpreport.exe",
                "linux64/libsteam_api.so",
                "linux64/BEClient_x64.so",
            ),
        )
        acf = self.apps / "appmanifest_2887580.acf"
        acf.write_text(
            '"AppState"\n{\n\t"appid"\t\t"2887580"\n\t"installdir"\t\t"Active_Matter"\n\t"name"\t\t"Active Matter"\n\t"InstallScripts"\n\t{\n\t\t"2887583"\t\t"active_matter_firewall_linux.vdf"\n\t}\n}\n',
            encoding="utf-8",
        )
        cfg_vdf = self.steam / "config" / "config.vdf"
        cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-auto-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
            encoding="utf-8",
        )
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["SAP_NO_CACHE"] = "1"
        rep_nat = json.loads(subprocess.run(
            [str(DETECT), "--json", "2887580"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_nat["runtime"], "native_linux")
        self.assertEqual(rep_nat["proton_flavor"], "native")

        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"CompatToolMapping"\n\t\t\t\t{\n\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-auto-slr"\n\t\t\t\t\t}\n\t\t\t\t\t"2887580"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton-cachyos-auto-slr"\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
            encoding="utf-8",
        )
        rep_pin = json.loads(subprocess.run(
            [str(DETECT), "--json", "2887580"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_pin["runtime"], "proton")

    def test_v243_optiscaler_afmf_mutual_exclusion_and_recovery_visibility(self):
        drm = self.home / "drm-rdna4-excl"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        layer_dir = self.home / "vk-layers-excl"
        layer_dir.mkdir()
        fake_so = self.home / "libafmf-excl.so"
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

        self.create_game("8150", "Legacy DLSS NoFG", files=("game.exe", "nvngx_dlss.dll"))
        env = os.environ.copy()
        for k in ("AFMF", "USE_AFMF", "OPTISCALER", "USE_OPTISCALER", "CONSERVATIVE"):
            env.pop(k, None)
        env.update({
            "HOME": str(self.home),
            "XDG_STATE_HOME": str(self.home / ".local/state"),
            "SAP_DRM_DIR": str(drm),
            "SAP_AFMF_LAYER_DIRS": str(layer_dir),
        })

        # Legacy upscaler on RDNA 4 auto-enables OptiScaler and MUST suppress AUTO_AFMF
        rep_auto = json.loads(subprocess.run(
            [str(DETECT), "--json", "8150"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_auto["class"], "legacy-upscaler")
        self.assertTrue(rep_auto["optiscaler"])
        self.assertFalse(rep_auto["afmf"])
        self.assertEqual(rep_auto["AUTO_AFMF"], 0)
        self.assertEqual(rep_auto["smart_defaults"]["USE_OPTISCALER"], "1")
        self.assertEqual(rep_auto["smart_defaults"]["USE_AFMF"], "0")

        # Explicitly forcing both OPTISCALER=1 and AFMF=1 must never stack them
        rep_both = json.loads(subprocess.run(
            [str(DETECT), "--json", "8150"],
            env={**env, "OPTISCALER": "1", "AFMF": "1"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertTrue(rep_both["optiscaler"])
        self.assertFalse(rep_both["afmf"])

        # Recovery state is surfaced in both --json and --inspect
        state_dir = self.home / ".local/state/steam-auto-profiler"
        state_dir.mkdir(parents=True, exist_ok=True)
        (state_dir / "recovery-8150.state").write_text(
            "RECOVERY_STAGE=2\nRECOVERY_MODE=CONSERVATIVE_XWAYLAND\nCONSECUTIVE_CRASHES=2\n",
            encoding="utf-8",
        )
        rep_rec = json.loads(subprocess.run(
            [str(DETECT), "--json", "8150"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_rec["recovery_stage"], 2)
        self.assertEqual(rep_rec["recovery_mode"], "CONSERVATIVE_XWAYLAND")
        self.assertEqual(rep_rec["consecutive_crashes"], 2)

        insp = subprocess.run(
            [str(DETECT), "--inspect", "8150"], env=env, text=True, capture_output=True, check=True
        ).stdout
        self.assertIn("Unreal Engine:", insp)
        self.assertIn("Stage 2 (CONSERVATIVE_XWAYLAND; crashes=2)", insp)

    def test_vr_detection_shortcut_openvr_flag_localconfig_vr_and_extra_dlls(self):
        import struct

        def pack_str(k: str, v: str) -> bytes:
            return b"\x01" + k.encode() + b"\x00" + v.encode() + b"\x00"

        def pack_u32(k: str, v: int) -> bytes:
            return b"\x02" + k.encode() + b"\x00" + struct.pack("<I", v)

        # 1) Non-Steam shortcut marked OpenVR=1 with empty LaunchOptions
        vdf_bytes = (
            b"\x00shortcuts\x00"
            + b"\x000\x00"
            + pack_u32("appid", 3777777777)
            + pack_str("AppName", "OpenVR Flag Shortcut")
            + pack_str("Exe", '"/opt/vr/game.exe"')
            + pack_str("StartDir", '"/opt/vr"')
            + pack_str("LaunchOptions", "")
            + pack_u32("OpenVR", 1)
            + b"\x08"
            + b"\x08"
        )
        cfg_dir = self.steam / "userdata" / "100" / "config"
        cfg_dir.mkdir(parents=True, exist_ok=True)
        (cfg_dir / "shortcuts.vdf").write_bytes(vdf_bytes)

        rep_sc = self.classify("3777777777")
        self.assertTrue(rep_sc["is_vr"])
        self.assertEqual(rep_sc["class"], "vr")

        # 2) Steam title with -vr in localconfig.vdf after nested cloud block
        self.create_game("8201", "Hybrid VR Sim", files=("sim.exe",))
        (cfg_dir / "localconfig.vdf").write_text(
            '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n'
            '\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"apps"\n\t\t\t\t{\n'
            '\t\t\t\t\t"8201"\n\t\t\t\t\t{\n'
            '\t\t\t\t\t\t"cloud"\n\t\t\t\t\t\t{\n\t\t\t\t\t\t\t"last_sync_state"\t\t"synchronized"\n\t\t\t\t\t\t}\n'
            '\t\t\t\t\t\t"LaunchOptions"\t\t"%command% -vr -vulkan"\n'
            '\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
            encoding="utf-8",
        )
        rep_lc = self.classify("8201")
        self.assertTrue(rep_lc["is_vr"])
        self.assertEqual(rep_lc["class"], "vr")

        # 3) Additional VR client DLLs (vrclient_x64.dll, openvr_api64.dll)
        for aid, name, dll in (
            ("8202", "VRClient Title", "bin/vrclient_x64.dll"),
            ("8203", "OpenVR64 Title", "openvr_api64.dll"),
        ):
            self.create_game(aid, name, files=("game.exe", dll))
            rep_dll = self.classify(aid)
            self.assertTrue(rep_dll["is_vr"], f"Expected is_vr=True for {dll}")
            self.assertEqual(rep_dll["class"], "vr")

    def test_official_steam_wayland_overlay_pipewire_and_ble_hidraw(self):
        self.create_game("551234", "Native Wayland Game", files=("game.exe",))
        hidraw_dir = self.home / "hidraw-ble"
        (hidraw_dir / "hidraw0" / "device").mkdir(parents=True)
        (hidraw_dir / "hidraw0" / "device" / "uevent").write_text(
            "HID_ID=0005:000028DE:00001305\nHID_NAME=Steam Controller\nHID_UNIQ=AA:BB:CC:DD:EE:FF\nMODALIAS=hid:b0005g0001v000028DEp00001305\n",
            encoding="utf-8",
        )
        empty_usb = self.home / "usb-empty"
        empty_usb.mkdir(parents=True)

        env = os.environ.copy()
        for key in (
            "KEEP_OVERLAY", "NO_OVERLAY", "PROTON_ENABLE_WAYLAND", "PROTON_USE_PIPEWIRE",
        ):
            env.pop(key, None)
        env.update({
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_DATA_HOME": str(self.home / ".local" / "share"),
            "WAYLAND_DISPLAY": "wayland-0",
            "SAP_USB_DIR": str(empty_usb),
            "SAP_HIDRAW_DIR": str(hidraw_dir),
            "KEEP_OVERLAY": "1",
        })

        res = subprocess.run([str(DETECT), "--json", "551234"], env=env, text=True, capture_output=True, check=True)
        rep = json.loads(res.stdout)
        self.assertEqual(rep["launcher_client"], "steam")
        self.assertEqual(rep["overlay_mode"], "steam-overlay")
        self.assertTrue(rep["pipewire_audio"])
        self.assertEqual(rep["steam_controller_mode"], "wayland-hdr")
        self.assertIn("pipewire", rep["proton_add_config"].split(","))
        self.assertIn("wayland", rep["proton_add_config"].split(","))

        # Explicit PROTON_USE_PIPEWIRE=0 disables pipewire token
        res_nopw = subprocess.run(
            [str(DETECT), "--json", "551234"],
            env={**env, "PROTON_USE_PIPEWIRE": "0"},
            text=True,
            capture_output=True,
            check=True,
        )
        rep_nopw = json.loads(res_nopw.stdout)
        self.assertFalse(rep_nopw["pipewire_audio"])
        self.assertNotIn("pipewire", rep_nopw["proton_add_config"].split(","))

    def test_sea_of_thieves_1172620_eac_xbox_radv_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            steamapps = home / ".local/share/Steam/steamapps"
            game_dir = steamapps / "common/Sea of Thieves"
            (game_dir / "EasyAntiCheat").mkdir(parents=True)
            (game_dir / "Engine/Binaries/Win64").mkdir(parents=True)
            (steamapps / "appmanifest_1172620.acf").write_text(
                '"AppState"\n{\n\t"appid"\t\t"1172620"\n\t"name"\t\t"Sea of Thieves"\n\t"installdir"\t\t"Sea of Thieves"\n}\n',
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.update({
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local/share"),
                "WAYLAND_DISPLAY": "wayland-0",
            })
            res = subprocess.run(
                [str(DETECT), "--inspect", "--json", "1172620"],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(res.stdout)
            self.assertEqual(data["class"], "competitive-anticheat")
            self.assertTrue(data["safedx12"])
            self.assertTrue(data["xwayland"])
            self.assertTrue(data["cef_fix"])
            self.assertFalse(data["vk_video_decode"])
            tokens = data["proton_add_config"].split(",")
            self.assertNotIn("vkd3dbindlesstb", tokens)
            self.assertNotIn("vkd3dlowlatency", tokens)
            self.assertNotIn("nativeags", tokens)

            (game_dir / "SeaOfThieves.exe").touch()
            (game_dir / "Athena" / "Binaries" / "Win64").mkdir(parents=True)
            (game_dir / "Athena" / "Binaries" / "Win64" / "SoTGame.exe").touch()
            compat_root = home / "compat-tools"
            slr_dir = compat_root / "proton-cachyos-11.0-20261203-slr-x86_64_v3"
            slr_dir.mkdir(parents=True)
            (slr_dir / "version").write_text("1797191723 cachyos-11.0-20261203-slr\n", encoding="utf-8")
            (slr_dir / "compatibilitytool.vdf").write_text(
                '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "proton-cachyos-11.0-20261203-slr-x86_64_v3"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            cfg_vdf = home / ".local/share/Steam/config/config.vdf"
            cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
            cfg_vdf.write_text(
                '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
                '        "CompatToolMapping"\n        {\n          "1172620"\n          {\n'
                '            "name" "proton-cachyos-11.0-20261203-slr-x86_64_v3"\n'
                '          }\n        }\n      }\n    }\n  }\n}\n',
                encoding="utf-8",
            )
            env_cachy = {
                **env,
                "SAP_STEAM_CONFIG_VDF": str(cfg_vdf),
                "SAP_COMPAT_TOOLS_DIRS": str(compat_root),
            }
            env_cachy.pop("SAP_PROTON_FLAVOR", None)
            res_cachy = subprocess.run(
                [str(DETECT), "--inspect", "--json", "1172620"],
                env=env_cachy,
                capture_output=True,
                text=True,
                check=True,
            )
            data_cachy = json.loads(res_cachy.stdout)
            self.assertEqual(data_cachy["proton_flavor"], "proton-cachyos-slr")
            self.assertNotIn("nativeags", data_cachy["proton_add_config"].split(","))
            res_sh = subprocess.run(
                [str(DETECT), "1172620"],
                env=env_cachy,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("AUTO_NATIVE_AGS=0\n", res_sh.stdout)
            self.assertIn("AUTO_PROTON_FLAVOR=proton-cachyos-slr\n", res_sh.stdout)

    def test_rockstar_rdr1_2668510_and_rdr2_1174180_guards(self):
        drm = self.home / "drm-rdna4-rdr"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        self.create_game(
            "2668510",
            "Red Dead Redemption",
            files=("PlayRDR.exe", "RDR.exe", "nvngx_dlss.dll", "sl.interposer.dll"),
        )
        self.create_game(
            "1174180",
            "Red Dead Redemption 2",
            files=("RDR2.exe", "nvngx_dlss.dll", "sl.interposer.dll"),
        )
        env = os.environ.copy()
        for k in ("BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE", "AFMF", "OPTISCALER", "CONSERVATIVE"):
            env.pop(k, None)
        env.update({
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_DATA_HOME": str(self.home / ".local/share"),
            "SAP_DRM_DIR": str(drm),
            "WAYLAND_DISPLAY": "wayland-0",
        })

        for appid in ("2668510", "1174180"):
            rep = json.loads(
                subprocess.run(
                    [str(DETECT), "--json", appid],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=True,
                ).stdout
            )
            self.assertTrue(rep["safedx12"])
            self.assertTrue(rep["xwayland"])
            self.assertTrue(rep["cef_fix"])
            self.assertTrue(rep["optiscaler"])
            self.assertFalse(rep["bleeding_edge"])
            self.assertFalse(rep["transfer_queue"])
            self.assertFalse(rep["reflex_layer"])
            self.assertFalse(rep["vk_video_decode"])
            self.assertFalse(rep["afmf"])
            self.assertEqual(rep["overlay_mode"], "disabled")
            self.assertEqual(rep["smart_defaults"]["USE_FSR4"], "1")
            self.assertEqual(rep["smart_defaults"]["USE_OPTISCALER"], "1")
            self.assertEqual(rep["smart_defaults"]["USE_SAFEDX12"], "1")
            self.assertEqual(rep["smart_defaults"]["USE_XWAYLAND"], "1")
            tokens = rep["proton_add_config"].split(",")
            self.assertIn("fsr4", tokens)
            for blocked in ("wayland", "noopwr", "vkd3dbindlesstb", "vkd3dlowlatency", "lowlatencylayer", "wow64"):
                self.assertNotIn(blocked, tokens)


    def test_proton_cachyos_slr_metadata_and_stale_fallback(self):
        self.create_game("1001", "SLR Metadata Test", files=("Game.exe",))
        compat_root = self.home / "compat-tools"
        latest_dir = compat_root / "Proton-CachyOS Latest"
        latest_dir.mkdir(parents=True)
        (latest_dir / "version").write_text("1792530497 cachyos-11.0-20261015-slr\n", encoding="utf-8")
        (latest_dir / "compatibilitytool.vdf").write_text(
            '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "Proton-CachyOS Latest"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
            encoding="utf-8",
        )
        cfg_vdf = self.steam / "config" / "config.vdf"
        cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n        "CompatToolMapping"\n        {\n          "1001"\n          {\n            "name" "Proton-CachyOS Latest"\n          }\n        }\n      }\n    }\n  }\n}\n',
            encoding="utf-8",
        )

        def run_detect():
            env = os.environ.copy()
            env["HOME"] = str(self.home)
            env["SAP_STEAM_CONFIG_VDF"] = str(cfg_vdf)
            env["SAP_COMPAT_TOOLS_DIRS"] = str(compat_root)
            env.pop("SAP_PROTON_FLAVOR", None)
            res = subprocess.run([str(DETECT), "--json", "1001"], env=env, text=True, capture_output=True, check=True)
            return json.loads(res.stdout)

        self.assertEqual(run_detect()["proton_flavor"], "proton-cachyos-slr")

        # Stale uninstalled "proton-cachyos" falls back to default "0" ("Proton-CachyOS Latest") -> SLR
        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n        "CompatToolMapping"\n        {\n          "0"\n          {\n            "name" "Proton-CachyOS Latest"\n          }\n          "1001"\n          {\n            "name" "proton-cachyos"\n          }\n        }\n      }\n    }\n  }\n}\n',
            encoding="utf-8",
        )
        self.assertEqual(run_detect()["proton_flavor"], "proton-cachyos-slr")

        # Non-SLR native version metadata classifies cleanly as proton-cachyos
        (latest_dir / "version").write_text("1792545198 cachyos-11.0-20261015-native\n", encoding="utf-8")
        self.assertEqual(run_detect()["proton_flavor"], "proton-cachyos")

    def test_generic_anticheat_directory_and_script_heuristics(self):
        # 1) EasyAntiCheat/Settings.json (filename itself has no *easyanticheat*)
        self.create_game("991001", "Generic EAC Settings", files=("EasyAntiCheat/Settings.json", "Game.exe"))
        self.assertEqual(self.classify("991001")["class"], "competitive-anticheat")

        # 2) start_protected_game.exe in UE subdirectory
        self.create_game("991002", "Generic Protected Launcher", files=("Athena/Binaries/Win64/start_protected_game.exe",))
        self.assertEqual(self.classify("991002")["class"], "competitive-anticheat")

        # 3) BattlEye/BEClient_x64.dll
        self.create_game("991003", "Generic BattlEye DLL", files=("BattlEye/BEClient_x64.dll", "Game.exe"))
        self.assertEqual(self.classify("991003")["class"], "competitive-anticheat")

        # 4) installScript.vdf referencing EasyAntiCheat
        g4 = self.create_game("991004", "Generic InstallScript EAC", files=("installScript.vdf", "Game.exe"))
        (g4 / "installScript.vdf").write_text(
            '"InstallScript"\n{\n\t"Run Process"\n\t{\n\t\t"EasyAntiCheat"\n\t\t{\n\t\t\t"process 1"\t\t"setup.exe"\n\t\t}\n\t}\n}\n',
            encoding="utf-8",
        )
        self.assertEqual(self.classify("991004")["class"], "competitive-anticheat")

        # 5) Steam Linux Runtime / Proton compatibility tools are never misclassified as VR or anti-cheat
        self.create_game("4183110", "Steam Linux Runtime 4.0", files=("vrclient.dll",))
        rep_slr = self.classify("4183110")
        self.assertTrue(rep_slr["is_tool_or_2d"])
        self.assertFalse(rep_slr["is_vr"])
        self.assertNotEqual(rep_slr["class"], "vr")
        self.assertNotEqual(rep_slr["class"], "competitive-anticheat")

    def test_nightly_cachyos_build_without_slr_in_name_detected_via_toolmanifest_and_20261203_profile_keys(self):
        self.create_game("991050", "Nightly SLR Test", files=("Game.exe",))
        compat_root = self.home / "compat-nightly"
        nightly_dir = compat_root / "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"
        nightly_dir.mkdir(parents=True)
        (nightly_dir / "version").write_text("1797250000 cachyos-11.0-20261204-base-5-g950d9d16\n", encoding="utf-8")
        (nightly_dir / "compatibilitytool.vdf").write_text(
            '"compatibilitytools"\n{\n  "compat_tools"\n  {\n    "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n    {\n      "install_path" "."\n    }\n  }\n}\n',
            encoding="utf-8",
        )
        (nightly_dir / "toolmanifest.vdf").write_text(
            '"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n  "require_tool_appid" "4183110"\n}\n',
            encoding="utf-8",
        )
        native_dir = compat_root / "proton-cachyos-native"
        native_dir.mkdir(parents=True)
        (native_dir / "version").write_text("1797250000 cachyos-11.0-20261204-native\n", encoding="utf-8")
        (native_dir / "toolmanifest.vdf").write_text('"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n}\n', encoding="utf-8")

        cfg_vdf = self.home / ".local/share/Steam/config/config.vdf"
        cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
            '        "CompatToolMapping"\n        {\n          "991050"\n          {\n'
            '            "name" "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3"\n'
            '          }\n        }\n      }\n    }\n  }\n}\n',
            encoding="utf-8",
        )
        profiles = self.home / ".config" / "steam-auto-profiler" / "profiles"
        profiles.mkdir(parents=True, exist_ok=True)
        (profiles / "991050.env").write_text(
            "PROTON_SPATIAL_SOUND=1\nPROTON_FSR4_UPGRADE=/tmp/amdxcffx64.dll\n",
            encoding="utf-8",
        )
        env = os.environ.copy()
        env.pop("SAP_PROTON_FLAVOR", None)
        env.pop("PROTON_FSR4_UPGRADE", None)
        env.pop("PROTON_SPATIAL_SOUND", None)
        env.update({
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "SAP_STEAM_CONFIG_VDF": str(cfg_vdf),
            "SAP_COMPAT_TOOLS_DIRS": str(compat_root),
            "WAYLAND_DISPLAY": "wayland-0",
        })
        res = subprocess.run([str(DETECT), "--inspect", "--json", "991050"], env=env, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        self.assertEqual(data["proton_flavor"], "proton-cachyos-slr")
        self.assertIn("spatialsound", data["proton_add_config"].split(","))
        self.assertIn("fsr4", data["proton_add_config"].split(","))

        # Native build without require_tool_appid must still be classified as non-SLR proton-cachyos
        cfg_vdf.write_text(
            '"InstallConfigStore"\n{\n  "Software"\n  {\n    "Valve"\n    {\n      "Steam"\n      {\n'
            '        "CompatToolMapping"\n        {\n          "991050"\n          {\n'
            '            "name" "proton-cachyos-native"\n'
            '          }\n        }\n      }\n    }\n  }\n}\n',
            encoding="utf-8",
        )
        res_nat = subprocess.run([str(DETECT), "--inspect", "--json", "991050"], env=env, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(res_nat.stdout)["proton_flavor"], "proton-cachyos")

    def test_godot_engine_detection_and_windows_vulkan_guardrails(self):
        drm = self.home / "drm-rdna4-godot"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")

        env = os.environ.copy()
        for k in (
            "BLEEDING_EDGE", "TRANSFER_QUEUE", "REFLEX_LAYER", "VK_VIDEO_DECODE",
            "AFMF", "OPTISCALER", "CONSERVATIVE", "XWAYLAND", "USE_XWAYLAND",
            "PROTON_ENABLE_WAYLAND", "AUTO_HDR_SWITCH",
        ):
            env.pop(k, None)
        env["HOME"] = str(self.home)
        env["SAP_DRM_DIR"] = str(drm)
        env["SAP_IGNORE_REAL_ENVD"] = "1"
        env["WAYLAND_DISPLAY"] = "wayland-0"

        # 1) Standard Godot GDPC .pck detection
        g1 = self.create_game("8301", "Godot GDPC Title", files=("Game.exe",))
        (g1 / "Game.pck").write_bytes(b"GDPC\x02\x00\x00\x00")
        rep1 = json.loads(subprocess.run(
            [str(DETECT), "--json", "8301"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep1["engine_godot"])
        self.assertEqual(rep1["AUTO_ENGINE_GODOT"], 1)
        self.assertTrue(rep1["xwayland"])
        self.assertFalse(rep1["native_ags"])
        self.assertFalse(rep1["bleeding_edge"])
        self.assertFalse(rep1["transfer_queue"])
        self.assertFalse(rep1["vk_video_decode"])
        self.assertFalse(rep1["auto_hdr_switch"])
        self.assertEqual(rep1["smart_defaults"]["USE_XWAYLAND"], "1")
        self.assertEqual(rep1["smart_defaults"]["USE_FSR4"], "0")
        tokens1 = rep1["proton_add_config"].split(",")
        self.assertNotIn("wayland", tokens1)
        self.assertNotIn("nativeags", tokens1)
        self.assertNotIn("noopwr", tokens1)
        self.assertNotIn("fsr4", tokens1)
        self.assertNotIn("wow64", tokens1)

        # 2) Encrypted/custom Godot .pck + sibling .exe with Godot Engine signature (Defilade layout)
        g2 = self.create_game("8302", "Encrypted Godot Title", files=("libgodotsteam.windows.template_release.x86_64.dll",))
        (g2 / "CustomGame.pck").write_bytes(b"KI\x00\xa0" + b"\x00" * 16)
        (g2 / "CustomGame.exe").write_bytes(b"MZ\x90\x00Godot Engine v4.7.1.stable\x00")
        rep2 = json.loads(subprocess.run(
            [str(DETECT), "--json", "8302"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep2["engine_godot"])
        self.assertTrue(rep2["xwayland"])
        self.assertFalse(rep2["native_ags"])

        # 3) Negative check: non-Godot Wwise .pck (e.g. For Honor SoundPackages) must NOT trigger Godot guard
        g3 = self.create_game("8303", "Non Godot Wwise Title", files=("Game.exe",))
        (g3 / "SoundPackages").mkdir(parents=True, exist_ok=True)
        (g3 / "SoundPackages" / "soundpc_00.pck").write_bytes(b"AKPK\x10\x00\x00\x00")
        rep3 = json.loads(subprocess.run(
            [str(DETECT), "--json", "8303"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertFalse(rep3["engine_godot"])
        self.assertEqual(rep3["AUTO_ENGINE_GODOT"], 0)
        self.assertFalse(rep3["xwayland"])

        # 4) Known Defilade AppIDs (5592220 / 5246700) even without local files
        for defilade_id in ("5592220", "5246700"):
            rep_d = json.loads(subprocess.run(
                [str(DETECT), "--json", defilade_id], env=env, text=True, capture_output=True, check=True
            ).stdout)
            self.assertTrue(rep_d["engine_godot"])
            self.assertTrue(rep_d["xwayland"])
            self.assertFalse(rep_d["native_ags"])
            self.assertEqual(rep_d["smart_defaults"]["USE_FSR4"], "0")

        # 5) Explicit opt-in XWAYLAND=0 / PROTON_ENABLE_WAYLAND=1 restores Wayland
        rep_opt = json.loads(subprocess.run(
            [str(DETECT), "--json", "8301"],
            env={**env, "XWAYLAND": "0"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_opt["xwayland"])
        self.assertIn("wayland", rep_opt["proton_add_config"].split(","))

        rep_opt2 = json.loads(subprocess.run(
            [str(DETECT), "--json", "8301"],
            env={**env, "PROTON_ENABLE_WAYLAND": "1"},
            text=True, capture_output=True, check=True,
        ).stdout)
        self.assertFalse(rep_opt2["xwayland"])
        self.assertIn("wayland", rep_opt2["proton_add_config"].split(","))

    def test_v271_bare_pak_fsr4_parity_and_vulkan_api_minor(self):
        drm = self.home / "drm-rdna4-v271"
        dev = drm / "card0" / "device"
        dev.mkdir(parents=True, exist_ok=True)
        (dev / "vendor").write_text("0x1002\n", encoding="utf-8")
        (dev / "device").write_text("0x7550\n", encoding="utf-8")
        (dev / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")
        mock_bin = self.home / "mock-vk-14"
        mock_bin.mkdir(parents=True, exist_ok=True)
        vk_info = mock_bin / "vulkaninfo"
        vk_info.write_text(
            "#!/bin/sh\n"
            "echo 'Vulkan Instance Version: 1.4.370'\n"
            "echo 'GPU0:'\n"
            "echo '\tapiVersion         = 1.4.370'\n",
            encoding="utf-8",
        )
        vk_info.chmod(0o755)
        env = os.environ.copy()
        for k in ("SAP_VULKAN_API_VERSION", "CONSERVATIVE", "USE_CONSERVATIVE", "FSR4", "USE_FSR4", "PROTON_FSR4_UPGRADE"):
            env.pop(k, None)
        env["HOME"] = str(self.home)
        env["SAP_DRM_DIR"] = str(drm)
        env["SAP_IGNORE_REAL_ENVD"] = "1"
        env["PATH"] = f"{mock_bin}:{env.get('PATH', '/usr/bin:/bin')}"

        # 1) Non-UE bare *.pak files must NOT trigger AUTO_ENGINE_UE=1
        self.create_game("8401", "RE Engine Bare Pak", files=("Game.exe", "re_chunk_000.pak", "data.pak", "resources.pak"))
        rep_bare = json.loads(subprocess.run(
            [str(DETECT), "--json", "8401"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertFalse(rep_bare["engine_ue"])
        self.assertEqual(rep_bare["AUTO_ENGINE_UE"], 0)
        # 3) RDNA 4 vulkaninfo apiVersion 1.4.370 is reported accurately instead of hardcoded 3
        self.assertEqual(rep_bare["vulkan_api_minor"], 4)

        # Real *-WindowsClient.pak still triggers AUTO_ENGINE_UE=1
        self.create_game("8402", "UE Client Pak", files=("Game.exe", "Content/Paks/Base-WindowsClient.pak"))
        rep_ue = json.loads(subprocess.run(
            [str(DETECT), "--json", "8402"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertTrue(rep_ue["engine_ue"])
        self.assertEqual(rep_ue["AUTO_ENGINE_UE"], 1)

        # 2) competitive-anticheat title with FSR DLL includes fsr4 token (CONSERVATIVE=1 / FSR4=0 exclude it)
        self.create_game(
            "553850",
            "HD2 Test",
            files=("bin/helldivers2.exe", "bin/amd_fidelityfx_upscaler_dx12.dll", "EasyAntiCheat/Settings.json"),
        )
        rep_fsr = json.loads(subprocess.run(
            [str(DETECT), "--json", "553850"], env=env, text=True, capture_output=True, check=True
        ).stdout)
        self.assertEqual(rep_fsr["class"], "competitive-anticheat")
        self.assertIn("fsr4", rep_fsr["proton_add_config"].split(","))
        rep_cons = json.loads(subprocess.run(
            [str(DETECT), "--json", "553850"], env={**env, "CONSERVATIVE": "1"}, text=True, capture_output=True, check=True
        ).stdout)
        self.assertNotIn("fsr4", rep_cons["proton_add_config"].split(","))
        rep_no_fsr = json.loads(subprocess.run(
            [str(DETECT), "--json", "553850"], env={**env, "FSR4": "0"}, text=True, capture_output=True, check=True
        ).stdout)
        self.assertNotIn("fsr4", rep_no_fsr["proton_add_config"].split(","))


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
