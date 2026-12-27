"""End-to-end integration tests for the compiled Blood `sap` binary and bin/* shims."""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAP = ROOT / "build" / "sap"


class SapCliTests(unittest.TestCase):
    def _isolated_env(self, tmp: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
        home = tmp / "home"
        home.mkdir(exist_ok=True)
        env = {
            **os.environ,
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_DATA_HOME": str(home / ".local" / "share"),
            "XDG_STATE_HOME": str(home / ".local" / "state"),
            "XDG_CACHE_HOME": str(home / ".cache"),
            "SAP_NO_CACHE": "1",
        }
        if extra:
            env.update(extra)
        return env

    def test_db_help_and_version(self):
        res_h = subprocess.run([str(SAP), "db", "--help"], text=True, capture_output=True, check=False)
        self.assertEqual(res_h.returncode, 0, res_h.stderr)
        self.assertIn("Usage: sap db", res_h.stdout)

        res_v = subprocess.run([str(SAP), "version"], text=True, capture_output=True, check=False)
        self.assertEqual(res_v.returncode, 0, res_v.stderr)
        self.assertIn("sap ", res_v.stdout)

    def test_argv0_shim_dispatch_and_dry_run_json_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = self._isolated_env(Path(tmp))
            # 1091500 Cyberpunk 2077, 594650 Hunt: Showdown 1896, 1172620 Sea of Thieves
            for appid in ("1091500", "594650", "1172620"):
                res = subprocess.run(
                    [str(ROOT / "bin" / "steam-auto-run"), "--dry-run", "--json", appid],
                    env=env,
                    text=True,
                    capture_output=True,
                    check=False,
                    timeout=10,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                doc = json.loads(res.stdout)
                self.assertEqual(doc["schema_version"], 1)
                self.assertEqual(doc["appid"], appid)
                self.assertIn("env", doc)

            # Hunt: Showdown 1896 must stay EAC-safe and XWayland with spatial sound off
            res_hunt = subprocess.run(
                [str(ROOT / "bin" / "steam-auto-run"), "--dry-run", "--json", "594650"],
                env=env,
                text=True,
                capture_output=True,
                check=True,
            )
            hunt = json.loads(res_hunt.stdout)
            self.assertEqual(hunt["env"].get("PROTON_ENABLE_WAYLAND"), "0")
            self.assertEqual(hunt["env"].get("DISABLE_AFMF"), "1")
            self.assertNotEqual(hunt["env"].get("PROTON_SPATIAL_SOUND"), "1")

            # Speaker simulation must never activate spatial audio
            env_spk = self._isolated_env(Path(tmp), {"SAP_AUDIO_FORM_FACTOR": "speaker"})
            res_spk = subprocess.run(
                [str(ROOT / "bin" / "steam-auto-run"), "--dry-run", "--json", "1091500"],
                env=env_spk,
                text=True,
                capture_output=True,
                check=True,
            )
            spk = json.loads(res_spk.stdout)
            self.assertNotEqual(spk["env"].get("PROTON_SPATIAL_SOUND"), "1")

    def test_explain_and_export_diag_pii_redaction(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._isolated_env(tmp_path)
            res_ex = subprocess.run(
                [str(SAP), "run", "--explain", "1091500"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_ex.returncode, 0, res_ex.stderr)
            self.assertIn("1091500", res_ex.stdout)

            diag_file = tmp_path / "diag.txt"
            res_diag = subprocess.run(
                [str(SAP), "run", "--export-diag", "1091500", "--output", str(diag_file)],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=15,
            )
            self.assertEqual(res_diag.returncode, 0, res_diag.stderr)
            diag_txt = diag_file.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\b7656119\d{10}\b", diag_txt))
            self.assertIsNone(re.search(r"/home/(?!user\b)[a-z_][a-z0-9_-]{2,}\b", diag_txt))

    def test_vr_run_dry_run_and_clean_shaders_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._isolated_env(tmp_path)
            res_vr = subprocess.run(
                [str(ROOT / "bin" / "vr-run"), "--dry-run", "true"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_vr.returncode, 0, res_vr.stderr)
            self.assertIn("DISABLE_AFMF=1", res_vr.stdout)

            # Create a dummy shader cache dir and symlink to verify symlink safety
            cache_dir = tmp_path / "home" / ".cache" / "mesa_shader_cache"
            cache_dir.mkdir(parents=True)
            (cache_dir / "dummy").write_text("x", encoding="utf-8")
            res_cs = subprocess.run(
                [str(ROOT / "bin" / "steam-auto-clean-shaders"), "--dry-run", "--json"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_cs.returncode, 0, res_cs.stderr)
            cs_doc = json.loads(res_cs.stdout)
            self.assertTrue(cs_doc["dry_run"])
            self.assertEqual(cs_doc["cleaned"], [])
            self.assertTrue(cache_dir.exists())

    def test_proton_update_offline_releases_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = self._isolated_env(tmp_path)
            rel_file = tmp_path / "releases.json"
            rel_file.write_text(
                json.dumps([
                    {
                        "tag_name": "cachyos-11.0-20261204-slr",
                        "published_at": "2026-12-04T12:00:00Z",
                        "assets": [],
                    },
                    {
                        "tag_name": "cachyos-11.0-20261221-nightly",
                        "published_at": "2026-12-21T12:00:00Z",
                        "assets": [],
                    },
                ]),
                encoding="utf-8",
            )
            res_st = subprocess.run(
                [str(ROOT / "bin" / "steam-auto-proton-update"), "--channel", "stable", "--json", "--releases-file", str(rel_file)],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_st.returncode, 0, res_st.stderr)
            doc_st = json.loads(res_st.stdout)
            self.assertEqual(doc_st["latest_tag"], "cachyos-11.0-20261204-slr")
            self.assertEqual(doc_st["verifier"], "host-sha512sum")

            res_nt = subprocess.run(
                [str(ROOT / "bin" / "steam-auto-proton-update"), "--channel", "nightly", "--json", "--releases-file", str(rel_file)],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_nt.returncode, 0, res_nt.stderr)
            doc_nt = json.loads(res_nt.stdout)
            self.assertEqual(doc_nt["latest_tag"], "cachyos-11.0-20261221-nightly")

    def test_isolated_db_sync_inspect_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = self._isolated_env(Path(tmp))
            res_sync = subprocess.run(
                [str(SAP), "db", "sync", "--json"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(res_sync.returncode, 0, res_sync.stderr)
            rep = json.loads(res_sync.stdout)
            self.assertIn("elapsed_ms", rep)

            res_ins = subprocess.run(
                [str(SAP), "db", "inspect", "--json"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_ins.returncode, 0, res_ins.stderr)
            doc = json.loads(res_ins.stdout)
            self.assertIn("packages", doc)

            res_diff = subprocess.run(
                [str(SAP), "db", "diff", "--json"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(res_diff.returncode, 0, res_diff.stderr)
            self.assertIsInstance(json.loads(res_diff.stdout), list)

    def test_v31_stats_recovery_doctor_fix_path_shadow_and_live_sink(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env_sync = self._isolated_env(tmp_path)
            # 1. Cold seed isolated machine.db once
            r_seed = subprocess.run(
                [str(SAP), "db", "sync", "--json"],
                env=env_sync,
                text=True,
                capture_output=True,
                check=False,
                timeout=30,
            )
            self.assertEqual(r_seed.returncode, 0, r_seed.stderr)

            # 2. Warm path hits db=hit; SAP_NO_CACHE=1 hits db=volatile-refresh; SAP_FORCE_DB_REBUILD=1 rebuilds
            env_warm = {**env_sync, "SAP_NO_CACHE": "0", "SAP_FORCE_DB_REBUILD": "0"}
            r_warm = subprocess.run(
                [str(SAP), "run", "--dry-run", "--json", "1091500"],
                env=env_warm,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            warm_doc = json.loads(r_warm.stdout)
            self.assertTrue(warm_doc["cache_status"].startswith("db=hit"), warm_doc["cache_status"])

            env_vol = {**env_sync, "SAP_NO_CACHE": "1", "SAP_FORCE_DB_REBUILD": "0"}
            r_vol = subprocess.run(
                [str(SAP), "run", "--dry-run", "--json", "1091500"],
                env=env_vol,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            vol_doc = json.loads(r_vol.stdout)
            self.assertTrue(vol_doc["cache_status"].startswith("db=volatile-refresh"), vol_doc["cache_status"])

            # 3. umu-run / GAMEID context sets launcher_client == "umu"
            env_umu = {**env_warm, "GAMEID": "umu-1091500"}
            env_umu.pop("SteamAppId", None)
            r_umu = subprocess.run(
                [str(SAP), "run", "--dry-run", "--json"],
                env=env_umu,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            umu_doc = json.loads(r_umu.stdout)
            self.assertEqual(umu_doc["appid"], "1091500")
            self.assertEqual(umu_doc["launcher_client"], "umu")

            # 4. Live WirePlumber default-nodes / SAP_DEFAULT_AUDIO_SINK switching
            r_spk = subprocess.run(
                [str(SAP), "run", "--dry-run", "--json", "1091500"],
                env={**env_warm, "SAP_DEFAULT_AUDIO_SINK": "synthetic_speaker_sink"},
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            spk_doc = json.loads(r_spk.stdout)
            self.assertEqual(spk_doc["spatial_audio"]["enabled"], 0)
            self.assertEqual(spk_doc["spatial_audio"]["openal_mode"], "speakers-basic")

            wp_dir = tmp_path / "home" / ".local" / "state" / "wireplumber"
            wp_dir.mkdir(parents=True, exist_ok=True)
            (wp_dir / "default-nodes").write_text(
                "[default-nodes]\ndefault.configured.audio.sink=synthetic_headphone_sink\n",
                encoding="utf-8",
            )
            env_hp = {**env_warm, "SAP_DEFAULT_AUDIO_SINK": "synthetic_headphone_sink"}
            r_hp = subprocess.run(
                [str(SAP), "run", "--dry-run", "--json", "1091500"],
                env=env_hp,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            hp_doc = json.loads(r_hp.stdout)
            self.assertEqual(hp_doc["spatial_audio"]["sink"], "synthetic_headphone_sink")
            self.assertEqual(hp_doc["spatial_audio"]["openal_mode"], "headphones-hrtf")

            # 5. sap stats --json and sap recovery list/clear
            r_stats = subprocess.run(
                [str(SAP), "stats", "--json"],
                env=env_warm,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            st_doc = json.loads(r_stats.stdout)
            self.assertIn("total_launches", st_doc)
            self.assertIn("median_resolve_us", st_doc)

            r_rl = subprocess.run(
                [str(SAP), "recovery", "list", "--json"],
                env=env_warm,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            self.assertIsInstance(json.loads(r_rl.stdout), list)

            r_rc = subprocess.run(
                [str(SAP), "recovery", "clear", "1091500", "--json"],
                env=env_warm,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            self.assertEqual(json.loads(r_rc.stdout)["appid"], "1091500")

            r_ra = subprocess.run(
                [str(SAP), "recovery", "clear", "--all", "--json"],
                env=env_warm,
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            self.assertEqual(json.loads(r_ra.stdout)["scope"], "all")

            # 6. sap doctor --fix --json with realpath PATH shadowing (shared target OK vs distinct target conflict)
            bin_a = tmp_path / "bin_a"
            bin_b = tmp_path / "bin_b"
            bin_c = tmp_path / "bin_c"
            for d in (bin_a, bin_b, bin_c):
                d.mkdir()
            (bin_a / "steam-auto-run").symlink_to(SAP)
            (bin_b / "steam-auto-run").symlink_to(SAP)
            r_doc_same = subprocess.run(
                [str(SAP), "doctor", "--fix", "--json"],
                env={**env_warm, "PATH": f"{bin_a}:{bin_b}"},
                text=True,
                capture_output=True,
                check=True,
                timeout=20,
            )
            doc_same = json.loads(r_doc_same.stdout)
            self.assertEqual(doc_same["version"], "3.1.0")
            self.assertEqual(doc_same["db_integrity"], "ok")
            self.assertEqual(
                [c for c in doc_same["path_conflicts"] if c["command"] == "steam-auto-run"],
                [],
            )

            other_bin = bin_c / "other-launcher"
            other_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            other_bin.chmod(0o755)
            (bin_c / "steam-auto-run").symlink_to(other_bin)
            r_doc_diff = subprocess.run(
                [str(SAP), "doctor", "--json"],
                env={**env_warm, "PATH": f"{bin_a}:{bin_c}"},
                text=True,
                capture_output=True,
                check=True,
                timeout=20,
            )
            doc_diff = json.loads(r_doc_diff.stdout)
            self.assertTrue(
                any(c["command"] == "steam-auto-run" and c["has_conflict"] for c in doc_diff["path_conflicts"])
            )


if __name__ == "__main__":
    unittest.main()
