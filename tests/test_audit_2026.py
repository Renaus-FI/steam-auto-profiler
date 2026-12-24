"""Regression tests for the 2026 comprehensive engineering audit upgrades."""

import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_JSON = ROOT / "share" / "rules.json"
RUN_BIN = str(ROOT / "bin" / "steam-auto-run")
DETECT_BIN = str(ROOT / "bin" / "steam-auto-detect")
NET_BOOST_BIN = str(ROOT / "bin" / "steam-net-boost")
INSTALL_SH = str(ROOT / "install.sh")


def _load_py_bin(name: str):
    path = ROOT / "bin" / name
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def _isolated_env(tmp: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
    drm = tmp / "drm" / "card0" / "device"
    drm.mkdir(parents=True, exist_ok=True)
    (drm / "vendor").write_text("0x1002\n", encoding="utf-8")
    (drm / "uevent").write_text("PCI_ID=1002:7550\n", encoding="utf-8")
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "HOME": str(tmp),
        "XDG_CONFIG_HOME": str(tmp / ".config"),
        "XDG_STATE_HOME": str(tmp / ".local/state"),
        "XDG_DATA_HOME": str(tmp / ".local/share"),
        "XDG_CACHE_HOME": str(tmp / ".cache"),
        "XDG_RUNTIME_DIR": str(tmp / "run"),
        "NO_GUI": "1",
        "SAP_DRM_DIR": str(tmp / "drm"),
        "SAP_IGNORE_ETC_ENV": "1",
        "SAP_IGNORE_REAL_ENVD": "1",
        "SAP_SKIP_CLIENT_RUNNING_CHECK": "1",
        "SAP_DISCORD_PROC_CHECK": "0",
        "SAP_DEFAULT_AUDIO_SINK": "virtual_speakers_sink",
        "SAP_PROTON_FLAVOR": "proton-cachyos-slr",
        "SAP_PROTON_VERSION": "1797455141 cachyos-11.0-20261204-slr",
        "SAP_NO_CACHE": "1",
    }
    (tmp / "run").mkdir(exist_ok=True)
    if extra:
        env.update(extra)
    return env


class Audit2026Tests(unittest.TestCase):
    def test_privileged_helpers_use_a_trusted_path(self):
        trusted_path = "/usr/sbin:/usr/bin:/sbin:/bin"
        for name in ("steam-net-boost", "steam-auto-clean-shaders"):
            with self.subTest(script=name):
                source = (ROOT / "bin" / name).read_text(encoding="utf-8")
                path_setup = source.split("export PATH", 1)[0]
                root_branch, user_branch = path_setup.split("else", 1)
                self.assertEqual(source.splitlines()[0], "#!/usr/bin/bash")
                self.assertIn("if (( EUID == 0 )); then", root_branch)
                self.assertIn(f'PATH="{trusted_path}"', root_branch)
                self.assertIn("for _", user_branch)
                self.assertIn('PATH="${PATH:+${PATH}:}', user_branch)
                self.assertNotIn("id -u", path_setup)

    def test_rules_registry_schema_and_cross_script_parity(self):
        data = json.loads(RULES_JSON.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 1)
        for key in (
            "gpu_pci", "ignored_appids", "tool_or_2d_extra_appids",
            "anticheat_appids", "retired_proton_vars", "managed_proton_vars",
            "vkbasalt_presets", "per_appid_rules",
        ):
            self.assertIn(key, data)
        sync_mod = _load_py_bin("steam-auto-sync")
        ui_mod = _load_py_bin("steam-auto-ui")
        upd_mod = _load_py_bin("steam-auto-proton-update")
        self.assertEqual(
            sync_mod.RETIRED_PROTON_VARS,
            set(data["retired_proton_vars"]) | set(data.get("debug_only_proton_vars", [])),
        )
        self.assertEqual(
            upd_mod.DEBUG_ONLY_PROTON_VARS,
            set(data.get("debug_only_proton_vars", [])),
        )
        self.assertEqual(ui_mod.IGNORED_APPIDS, set(data["ignored_appids"]))
        self.assertEqual(upd_mod.MANAGED_PROTON_VARS, set(data["managed_proton_vars"]))

    def test_dry_run_json_contract_across_classes(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            for aid, extra, expected_cls in (
                ("1091500", {}, "standard"),
                ("2073850", {}, "competitive-anticheat"),
                ("594650", {"SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"}, "competitive-anticheat"),
                ("570", {"SAP_PROTON_FLAVOR": "native"}, "competitive-anticheat"),
            ):
                res = subprocess.run(
                    [RUN_BIN, "--dry-run", "--json", aid],
                    env=_isolated_env(t, extra),
                    capture_output=True,
                    text=True,
                    check=True,
                )
                doc = json.loads(res.stdout)
                self.assertEqual(doc["schema_version"], 1)
                self.assertEqual(doc["appid"], aid)
                self.assertEqual(doc["class"], expected_cls)
                self.assertIsInstance(doc["env"], dict)
                self.assertIsInstance(doc["guards"], list)
                self.assertIn("cache_status", doc)
                if aid == "594650":
                    self.assertTrue(doc["spatial_audio"]["builtin_binaural"])
                    self.assertEqual(doc["spatial_audio"]["enabled"], 0)
                if aid == "2073850":
                    self.assertEqual(doc["env"].get("PROTON_ENABLE_WAYLAND"), "0")

    def test_recovery_expiry_on_proton_and_mesa_upgrade_and_legacy_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            state_dir = t / ".local/state/steam-auto-profiler"
            state_dir.mkdir(parents=True)
            rec = state_dir / "recovery-999100.state"

            # 1) Legacy state without recorded version/epoch must NOT expire immediately
            rec.write_text("RECOVERY_STAGE=2\nRECOVERY_MODE=CONSERVATIVE_XWAYLAND\nCONSECUTIVE_CRASHES=2\n", encoding="utf-8")
            r_legacy = subprocess.run([RUN_BIN, "--dry-run", "--json", "999100"], env=_isolated_env(t), capture_output=True, text=True, check=True)
            d_legacy = json.loads(r_legacy.stdout)
            self.assertEqual(d_legacy["recovery"]["stage"], 2)
            self.assertFalse(d_legacy["recovery"]["expired_archived"])
            self.assertTrue(rec.exists())

            # 2) Proton version upgrade expires & archives recovery state
            rec.write_text(
                "RECOVERY_STAGE=2\nRECOVERY_MODE=CONSERVATIVE_XWAYLAND\nCONSECUTIVE_CRASHES=2\n"
                "RECORDED_PROTON_VERSION=cachyos-11.0-20261005-slr\nRECORDED_EPOCH=1790000000\n",
                encoding="utf-8",
            )
            r_p = subprocess.run([RUN_BIN, "--dry-run", "--json", "999100"], env=_isolated_env(t), capture_output=True, text=True, check=True)
            d_p = json.loads(r_p.stdout)
            self.assertEqual(d_p["recovery"]["stage"], 0)
            self.assertTrue(d_p["recovery"]["expired_archived"])
            self.assertFalse(rec.exists())
            archived = list((state_dir / "recovery-archive").glob("recovery-999100-*.state"))
            self.assertEqual(len(archived), 1)

            # 3) Mesa version upgrade expires & archives recovery state
            rec.write_text(
                "RECOVERY_STAGE=1\nRECOVERY_MODE=SAFE_LAYERS\nCONSECUTIVE_CRASHES=1\n"
                "RECORDED_MESA_VERSION=26.3.0-1\n",
                encoding="utf-8",
            )
            r_m = subprocess.run(
                [RUN_BIN, "--dry-run", "--json", "999100"],
                env=_isolated_env(t, {"SAP_MESA_VERSION": "27.0.0-1"}),
                capture_output=True,
                text=True,
                check=True,
            )
            d_m = json.loads(r_m.stdout)
            self.assertEqual(d_m["recovery"]["stage"], 0)
            self.assertTrue(d_m["recovery"]["expired_archived"])

    def test_detect_cache_hit_miss_and_no_cache_bypass(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env_cached = _isolated_env(t, {"SAP_NO_CACHE": "0", "SAP_FORCE_CACHE": "1"})
            r1 = subprocess.run([DETECT_BIN, "999200"], env=env_cached, capture_output=True, text=True, check=True)
            self.assertIn("hw=miss", r1.stdout)
            self.assertIn("audio=miss", r1.stdout)
            self.assertIn("app=miss", r1.stdout)
            r2 = subprocess.run([DETECT_BIN, "999200"], env=env_cached, capture_output=True, text=True, check=True)
            self.assertIn("hw=hit", r2.stdout)
            self.assertIn("audio=hit", r2.stdout)
            self.assertIn("app=hit", r2.stdout)
            env_bypass = dict(env_cached, SAP_NO_CACHE="1", SAP_FORCE_CACHE="0")
            r3 = subprocess.run([DETECT_BIN, "999200"], env=env_bypass, capture_output=True, text=True, check=True)
            self.assertIn("hw=bypass", r3.stdout)
            self.assertIn("audio=bypass", r3.stdout)
            self.assertIn("app=bypass", r3.stdout)

    def test_proton_contract_drift_check_in_updater_and_doctor(self):
        upd = _load_py_bin("steam-auto-proton-update")
        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp) / "proton-test"
            build.mkdir()
            (build / "proton").write_text(
                "#!/usr/bin/env python3\n" + "# " + ("x" * 220) + "\n"
                "ENVS = ['PROTON_ENABLE_WAYLAND', 'PROTON_USE_PIPEWIRE', 'PROTON_ENABLE_HDR', 'PROTON_BRAND_NEW_KNOB']\n",
                encoding="utf-8",
            )
            audit = upd.audit_proton_contract(build)
            self.assertTrue(audit["checked"])
            self.assertTrue(audit["drift_detected"])
            self.assertIn("PROTON_ENABLE_HDR", audit["retired_present"])
            self.assertIn("PROTON_BRAND_NEW_KNOB", audit["new_upstream_vars"])
            self.assertIn("PROTON_SPATIAL_SOUND", audit["missing_managed"])

            # Stub script must be skipped cleanly
            stub = Path(tmp) / "proton-stub"
            stub.mkdir()
            (stub / "proton").write_text("#!/bin/sh\n", encoding="utf-8")
            self.assertFalse(upd.audit_proton_contract(stub)["checked"])

            # Doctor check passes with exit 0 on both
            comp = Path(tmp) / "compat"
            (comp / "proton-cachyos-auto-slr").mkdir(parents=True)
            (comp / "proton-cachyos-auto-slr" / "proton").write_text((build / "proton").read_text(), encoding="utf-8")
            doc = subprocess.run(
                [RUN_BIN, "--doctor"],
                env=_isolated_env(Path(tmp), {"SAP_COMPAT_TOOLS_DIRS": str(comp)}),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(doc.returncode, 0)
            self.assertIn("Proton contract drift", doc.stdout)

    def test_export_diag_redacts_personal_identifiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            out_file = t / "diag.txt"
            res = subprocess.run(
                [RUN_BIN, "--export-diag", "1091500", "--output", str(out_file)],
                env=_isolated_env(t, {"USER": "secretperson", "SAP_DEFAULT_AUDIO_SINK": "my_private_headphones_sink"}),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Sanitized diagnostic report", res.stdout)
            text = out_file.read_text(encoding="utf-8")
            self.assertIn("# Steam Auto-Profiler Diagnostic Report", text)
            self.assertIn("## steam-auto-run --doctor", text)
            self.assertIn("## steam-auto-run --dry-run 1091500", text)
            self.assertNotIn(str(t), text)
            self.assertNotIn("secretperson", text)
            self.assertNotIn("my_private_headphones_sink", text)
            self.assertIsNone(re.search(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b", text))
            self.assertIsNone(re.search(r"\b7656119\d{10}\b", text))

    def test_load_profile_safe_allows_dxvk_config_semicolon_and_blocks_injection(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            prof_dir = t / ".config/steam-auto-profiler/profiles"
            prof_dir.mkdir(parents=True)
            marker = t / "pwned"
            (prof_dir / "999300.env").write_text(
                f'DXVK_CONFIG="dxvk.enableAsync = False; dxvk.numCompilerThreads = 4"\n'
                f'USE_SHARPEN="$(touch {marker})"\n'
                f'VRR_CAP="120; touch {marker}"\n',
                encoding="utf-8",
            )
            res = subprocess.run(
                [RUN_BIN, "--dry-run", "--json", "999300"],
                env=_isolated_env(t),
                capture_output=True,
                text=True,
                check=True,
            )
            doc = json.loads(res.stdout)
            self.assertFalse(marker.exists())
            self.assertIn("dxvk.numCompilerThreads = 4", doc["env"].get("DXVK_CONFIG", ""))
            self.assertNotEqual(doc["vrr_cap"], 120)

    def test_sync_atomic_write_and_empty_xdg_runtime_lock(self):
        sync_mod = _load_py_bin("steam-auto-sync")
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            orig_rt = os.environ.get("XDG_RUNTIME_DIR")
            orig_state = os.environ.get("XDG_STATE_HOME")
            os.environ["XDG_RUNTIME_DIR"] = ""
            os.environ["XDG_STATE_HOME"] = str(t / "state")
            try:
                lock = sync_mod.acquire_sync_lock()
                lock.close()
                self.assertTrue((t / "state/steam-auto-profiler/locks/steam-auto-sync.lock").exists())
                target = t / "localconfig.vdf"
                sync_mod.locked_write(target, '"ok" "1"\n')
                self.assertEqual(target.read_text(encoding="utf-8"), '"ok" "1"\n')
            finally:
                if orig_rt is None:
                    os.environ.pop("XDG_RUNTIME_DIR", None)
                else:
                    os.environ["XDG_RUNTIME_DIR"] = orig_rt
                if orig_state is None:
                    os.environ.pop("XDG_STATE_HOME", None)
                else:
                    os.environ["XDG_STATE_HOME"] = orig_state

    def test_net_boost_rejects_dot_iface_and_survives_non_eee(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            mock_bin = t / "bin"
            mock_bin.mkdir()
            (mock_bin / "ethtool").write_text("#!/bin/sh\nexit 75\n", encoding="utf-8")
            (mock_bin / "ethtool").chmod(0o755)
            env = {"PATH": f"{mock_bin}:/usr/bin:/bin", "STEAM_NET_BOOST_STATE_DIR": str(t / "state")}
            bad = subprocess.run([NET_BOOST_BIN, "status", "--iface", "."], env=env, capture_output=True, text=True, check=False)
            self.assertEqual(bad.returncode, 2)
            lo = subprocess.run([NET_BOOST_BIN, "status", "--iface", "lo"], env=env, capture_output=True, text=True, check=False)
            self.assertEqual(lo.returncode, 0)
            self.assertIn("eee=unknown", lo.stdout)

    def test_install_rules_json_idempotency_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": str(t),
                "XDG_CONFIG_HOME": str(t / ".config"),
                "XDG_DATA_HOME": str(t / ".local/share"),
                "SAP_SKIP_GUI_VENV": "1",
                "STEAM_AUTO_PROFILER_SYSTEM_BIN_DIR": str(t / "sysbin"),
                "STEAM_AUTO_PROFILER_SYSTEM_SHARE_DIR": str(t / "sysshare"),
                "STEAM_AUTO_PROFILER_SUDOERS_DIR": str(t / "sudoers"),
                "STEAM_AUTO_PROFILER_UDEV_DIR": str(t / "udev"),
                "STEAM_AUTO_PROFILER_PACMAN_HOOKS_DIR": str(t / "hooks"),
            }
            subprocess.run([INSTALL_SH], env=env, check=True, stdout=subprocess.DEVNULL)
            subprocess.run([INSTALL_SH], env=env, check=True, stdout=subprocess.DEVNULL)
            self.assertTrue((t / ".local/share/steam-auto-profiler/rules.json").is_file())
            subprocess.run([INSTALL_SH, "--uninstall"], env=env, check=True, stdout=subprocess.DEVNULL)
            self.assertFalse((t / ".local/share/steam-auto-profiler/rules.json").exists())

    def test_rules_json_usr_share_fallback_present_in_all_tools(self):
        for tool in (
            "steam-auto-run",
            "steam-auto-detect",
            "steam-auto-sync",
            "steam-auto-ui",
            "steam-auto-proton-update",
        ):
            src = (ROOT / "bin" / tool).read_text(encoding="utf-8")
            local_pos = src.find("/usr/local/share/steam-auto-profiler/rules.json")
            usr_pos = src.find("/usr/share/steam-auto-profiler/rules.json")
            self.assertGreater(local_pos, 0, f"Missing /usr/local/share lookup in {tool}")
            self.assertGreater(usr_pos, local_pos, f"/usr/share lookup must follow /usr/local/share in {tool}")

    def test_explain_trace_for_cyberpunk_finals_and_hunt(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            r_cp = subprocess.run([RUN_BIN, "--explain", "1091500"], env=_isolated_env(t), capture_output=True, text=True, check=True)
            self.assertIn("Decision Trace: 1091500", r_cp.stdout)
            self.assertIn("[1] Target & Rules", r_cp.stdout)
            self.assertIn("Low-Latency-First", r_cp.stdout)
            self.assertIn("low_latency_layer#39", r_cp.stdout)

            r_fin = subprocess.run([RUN_BIN, "--explain", "2073850"], env=_isolated_env(t), capture_output=True, text=True, check=True)
            self.assertIn("2073850", r_fin.stdout)
            self.assertIn("proton-cachyos#369", r_fin.stdout)
            self.assertIn("XWayland", r_fin.stdout)

            r_hunt = subprocess.run(
                [RUN_BIN, "--explain", "594650"],
                env=_isolated_env(t, {"SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"}),
                capture_output=True, text=True, check=True,
            )
            self.assertIn("594650", r_hunt.stdout)
            self.assertIn("builtin_binaural=True", r_hunt.stdout)
            self.assertIn("force_xwayland", r_hunt.stdout)

    def test_clean_shaders_report_readonly_sorted_and_no_symlink_follow(self):
        cleaner = str(ROOT / "bin" / "steam-auto-clean-shaders")
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            cache = t / ".cache"
            mesa = cache / "mesa_shader_cache_sf"
            radv = cache / "radv_builtin_shaders64"
            mesa.mkdir(parents=True)
            radv.mkdir(parents=True)
            (mesa / "big.bin").write_bytes(b"a" * 4096)
            (radv / "small.bin").write_bytes(b"b" * 256)

            outside = t / "outside"
            outside.mkdir()
            (outside / "huge.bin").write_bytes(b"x" * 65536)
            (cache / "vulkan_link").symlink_to(outside)

            prism = t / ".local" / "share" / "PrismLauncher" / "shaderpacks"
            prism.mkdir(parents=True)
            (prism / "pack.zip").write_bytes(b"p" * 8192)

            steam_sc = t / ".local" / "share" / "Steam" / "steamapps" / "shadercache" / "1091500"
            steam_sc.mkdir(parents=True)
            (steam_sc / "foz.bin").write_bytes(b"s" * 2048)

            env = _isolated_env(t)
            res_json = subprocess.run([cleaner, "--report", "--json"], env=env, capture_output=True, text=True, check=True)
            doc = json.loads(res_json.stdout)
            self.assertEqual(doc["schema_version"], 1)
            sizes = [it["bytes"] for it in doc["items"]]
            self.assertEqual(sizes, sorted(sizes, reverse=True))
            paths = [it["path"] for it in doc["items"]]
            self.assertTrue(any("mesa_shader_cache_sf" in p for p in paths))
            self.assertTrue(any("1091500" in p for p in paths))
            self.assertFalse(any("PrismLauncher" in p for p in paths))
            self.assertFalse(any("vulkan_link" in p or "outside" in p for p in paths))
            self.assertEqual(doc["total_bytes"], 4096 + 2048 + 256)

            res_txt = subprocess.run([cleaner, "--report"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("Shader Cache Report", res_txt.stdout)
            self.assertTrue((mesa / "big.bin").exists())
            self.assertTrue((steam_sc / "foz.bin").exists())

    def test_prepare_release_script_dry_run_and_validation(self):
        script = str(ROOT / "scripts" / "prepare-release.sh")
        res_help = subprocess.run([script, "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(res_help.returncode, 0)
        self.assertIn("prepare-release.sh", res_help.stdout)

        res_bad = subprocess.run([script, "2.6.1"], capture_output=True, text=True, check=False)
        self.assertEqual(res_bad.returncode, 2)

        res_missing = subprocess.run([script, "--skip-checks", "v99.0.0"], capture_output=True, text=True, check=False)
        self.assertEqual(res_missing.returncode, 1)

        res_ok = subprocess.run([script, "--skip-checks", "v2.6.1"], capture_output=True, text=True, check=True)
        self.assertIn("git tag -a v2.6.1", res_ok.stdout)
        self.assertIn("gh release create v2.6.1", res_ok.stdout)
        self.assertIn("updpkgsums", res_ok.stdout)
        self.assertIn("makepkg --printsrcinfo > .SRCINFO", res_ok.stdout)

    def test_rules_spatial_metadata_and_classification(self):
        data = json.loads(RULES_JSON.read_text(encoding="utf-8"))
        par = data["per_appid_rules"]
        for bid in ("594650", "730", "546560", "414340", "2461850"):
            self.assertTrue(par[bid].get("builtin_binaural"), f"Missing builtin_binaural for {bid}")
            self.assertTrue(par[bid].get("spatial_audio_source"), f"Missing spatial_audio_source for {bid}")
        for wid in ("1091500", "2483190", "1551360", "2357570", "2054970", "668580", "581320"):
            self.assertEqual(par[wid].get("spatial_audio_api"), "windows-sonic", f"Missing windows-sonic for {wid}")
            self.assertTrue(par[wid].get("spatial_audio_source"), f"Missing spatial_audio_source for {wid}")

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env_hp = _isolated_env(t, {"SAP_DEFAULT_AUDIO_SINK": "virtual_headphones_sink"})
            r_cp = subprocess.run([RUN_BIN, "--dry-run", "--json", "1091500"], env=env_hp, capture_output=True, text=True, check=True)
            d_cp = json.loads(r_cp.stdout)
            self.assertEqual(d_cp["class"], "standard")
            self.assertEqual(d_cp["spatial_audio"]["enabled"], 1)

            r_hb = subprocess.run([RUN_BIN, "--dry-run", "--json", "414340"], env=env_hp, capture_output=True, text=True, check=True)
            d_hb = json.loads(r_hb.stdout)
            self.assertTrue(d_hb["spatial_audio"]["builtin_binaural"])
            self.assertEqual(d_hb["spatial_audio"]["enabled"], 0)

    def test_app_cache_preserves_auto_cef_fix_for_1172620(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env_cached = _isolated_env(t, {"SAP_NO_CACHE": "0", "SAP_FORCE_CACHE": "1"})
            r1 = subprocess.run([DETECT_BIN, "1172620"], env=env_cached, capture_output=True, text=True, check=True)
            self.assertIn("AUTO_CEF_FIX=1", r1.stdout)
            self.assertIn("app=miss", r1.stdout)
            r2 = subprocess.run([DETECT_BIN, "1172620"], env=env_cached, capture_output=True, text=True, check=True)
            self.assertIn("AUTO_CEF_FIX=1", r2.stdout)
            self.assertIn("app=hit", r2.stdout)

    def test_steamvr_250820_explain_not_bypassed(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env = _isolated_env(t, {"SteamAppId": "250820"})
            res = subprocess.run([RUN_BIN, "--explain", "250820"], env=env, capture_output=True, text=True, check=True)
            self.assertIn("Steam Auto-Profiler Decision Trace: 250820", res.stdout)

    def test_clean_shaders_flock_contention_skips_cleanly(self):
        import fcntl
        cleaner = str(ROOT / "bin" / "steam-auto-clean-shaders")
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            state_dir = t / ".local" / "state" / "steam-auto-profiler"
            state_dir.mkdir(parents=True)
            lock_path = state_dir / "clean-shaders.lock"
            with lock_path.open("a+", encoding="utf-8") as fh:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                res = subprocess.run(
                    [cleaner],
                    env=_isolated_env(t),
                    capture_output=True,
                    text=True,
                    check=True,
                )
            self.assertIn("already running", res.stderr)

    def test_doctor_warns_on_broken_vulkan_icd_and_missing_so(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            mock_bin = t / "mock-bin"
            mock_bin.mkdir()
            vk_fail = mock_bin / "vulkaninfo"
            vk_fail.write_text(
                "#!/bin/sh\n"
                "echo 'ERROR: [Loader Message] Code 0 : libdisplay-info.so.3: cannot open shared object file: No such file or directory' >&2\n"
                "echo 'ERROR: [Loader Message] Code 0 : loader_icd_scan: Failed loading library associated with ICD JSON /usr/lib/libvulkan_radeon.so. Ignoring this JSON' >&2\n"
                "echo 'ERROR: [Loader Message] Code 0 : vkCreateInstance: Found no drivers!' >&2\n"
                "exit 1\n",
                encoding="utf-8",
            )
            vk_fail.chmod(0o755)
            env_a = _isolated_env(t, {
                "PATH": f"{mock_bin}:/usr/bin:/bin",
                "SAP_VULKAN_LIB_DIRS": "",
            })
            res_a = subprocess.run([RUN_BIN, "--doctor"], env=env_a, capture_output=True, text=True, check=False)
            self.assertEqual(res_a.returncode, 0, res_a.stderr)
            self.assertIn("[WARN] Vulkan ICD load failed (vulkaninfo rc=1): missing shared library (libdisplay-info.so.3)", res_a.stdout)
            self.assertNotIn("[INFO] Vulkan RADV extensions", res_a.stdout)

            vk_ok = mock_bin / "vulkaninfo"
            vk_ok.write_text(
                "#!/bin/sh\n"
                "echo VK_AMD_anti_lag\n"
                "echo VK_EXT_descriptor_heap\n"
                "echo VK_KHR_maintenance12\n",
                encoding="utf-8",
            )
            vk_ok.chmod(0o755)
            fake_lib = t / "fake-lib"
            fake_lib.mkdir()
            fake_so = fake_lib / "libvulkan_radeon.so"
            fake_so.write_bytes(b"")
            ldd_mock = mock_bin / "ldd"
            ldd_mock.write_text(
                "#!/bin/sh\n"
                "echo '\tlibdisplay-info.so.3 => not found'\n",
                encoding="utf-8",
            )
            ldd_mock.chmod(0o755)
            env_b = _isolated_env(t, {
                "PATH": f"{mock_bin}:/usr/bin:/bin",
                "SAP_VULKAN_LIB_DIRS": str(fake_lib),
            })
            res_b = subprocess.run([RUN_BIN, "--doctor"], env=env_b, capture_output=True, text=True, check=False)
            self.assertEqual(res_b.returncode, 0, res_b.stderr)
            self.assertIn("[OK] Vulkan RADV readiness:", res_b.stdout)
            self.assertIn("[WARN] Broken Vulkan ICD dynamic dependencies:", res_b.stdout)
            self.assertIn("libvulkan_radeon.so (libdisplay-info.so.3)", res_b.stdout)

    def test_helldivers2_553850_rules_explain_and_cache_parity(self):
        data = json.loads(RULES_JSON.read_text(encoding="utf-8"))
        self.assertIn("553850", data["anticheat_appids"])
        rule = data["per_appid_rules"].get("553850")
        self.assertIsInstance(rule, dict)
        self.assertIn("Easy Anti-Cheat", rule.get("anticheat", ""))

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            env_nocache = _isolated_env(t, {"SAP_NO_CACHE": "1"})
            res_explain = subprocess.run([RUN_BIN, "--explain", "553850"], env=env_nocache, capture_output=True, text=True, check=True)
            self.assertIn("HELLDIVERS 2", res_explain.stdout)
            self.assertIn("competitive-anticheat", res_explain.stdout)
            self.assertIn("anticheat_appids registry", res_explain.stdout)

            r_nc = subprocess.run([RUN_BIN, "--dry-run", "--json", "553850"], env=env_nocache, capture_output=True, text=True, check=True)
            d_nc = json.loads(r_nc.stdout)

            env_cache = _isolated_env(t, {"SAP_NO_CACHE": "0", "SAP_FORCE_CACHE": "1"})
            subprocess.run([RUN_BIN, "--dry-run", "--json", "553850"], env=env_cache, capture_output=True, text=True, check=True)
            r_hit = subprocess.run([RUN_BIN, "--dry-run", "--json", "553850"], env=env_cache, capture_output=True, text=True, check=True)
            d_hit = json.loads(r_hit.stdout)

            for key in ("env", "class", "anticheat", "features"):
                self.assertEqual(d_nc[key], d_hit[key], f"Mismatch for key {key}")


if __name__ == "__main__":
    unittest.main()
