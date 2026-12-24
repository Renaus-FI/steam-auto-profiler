import hashlib
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
import urllib.error
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPDATER = ROOT / "bin" / "steam-auto-proton-update"


def _load_updater_module():
    loader = importlib.machinery.SourceFileLoader("steam_auto_proton_update", str(UPDATER))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def _build_proton_tarball(
    dest_dir: Path,
    folder_name: str,
    version_line: str,
    require_slr: bool = True,
    tar_name: str | None = None,
) -> tuple[Path, Path]:
    src_root = dest_dir / f"src-{folder_name}"
    build_dir = src_root / folder_name
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / "proton").write_text("#!/usr/bin/env python3\n", encoding="utf-8")
    (build_dir / "proton").chmod(0o755)
    (build_dir / "version").write_text(f"{version_line}\n", encoding="utf-8")
    (build_dir / "compatibilitytool.vdf").write_text(
        '"compatibilitytools"\n{\n  "compat_tools"\n  {\n'
        f'    "{folder_name}"\n    {{\n      "install_path" "."\n      "display_name" "{folder_name}"\n    }}\n'
        "  }\n}\n",
        encoding="utf-8",
    )
    if require_slr:
        (build_dir / "toolmanifest.vdf").write_text(
            '"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n  "require_tool_appid" "4183110"\n}\n',
            encoding="utf-8",
        )
    else:
        (build_dir / "toolmanifest.vdf").write_text(
            '"manifest"\n{\n  "version" "2"\n  "commandline" "/proton %verb%"\n}\n',
            encoding="utf-8",
        )

    archive_name = tar_name or f"{folder_name}.tar.xz"
    tar_path = dest_dir / archive_name
    with tarfile.open(tar_path, "w:xz") as tf:
        tf.add(build_dir, arcname=folder_name)

    digest = hashlib.sha512(tar_path.read_bytes()).hexdigest()
    sha_path = dest_dir / f"{archive_name[:-len('.tar.xz')]}.sha512sum"
    sha_path.write_text(f"{digest}  {archive_name}\n", encoding="utf-8")
    return tar_path, sha_path


class ProtonUpdaterTests(unittest.TestCase):
    def test_strict_checksum_url_slot_and_asset_validation(self):
        mod = _load_updater_module()
        filename = "proton-cachyos-11.0-20261203-slr-x86_64_v3.tar.xz"
        digest = "a" * 128
        self.assertEqual(mod._parse_sha512sum(f"{digest}  {filename}\n", filename), digest)
        for content in (
            digest,
            f"{digest}  nested/{filename}\n",
            f"{digest}  other.tar.xz\n",
        ):
            with self.subTest(content=content[-30:]):
                with self.assertRaises(ValueError):
                    mod._parse_sha512sum(content, filename)

        self.assertEqual(
            mod._match_release_assets(
                [
                    {"name": f"proton-cachyos-11.0-20261203-slr/../../{filename}", "browser_download_url": "https://example.invalid/a"},
                    {"name": f"{filename[:-7]}.sha512sum", "browser_download_url": "https://example.invalid/b"},
                ],
                "x86_64_v3",
            ),
            None,
        )
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "updater.conf"
            config.write_text("SLOT_NAME=../../outside\n", encoding="utf-8")
            self.assertEqual(mod.load_config(config)["SLOT_NAME"], mod.DEFAULT_SLOT_NAME)
            with self.assertRaises(ValueError):
                mod.atomic_swap_slot_symlink(Path(tmp), "../outside", Path(tmp))
        with self.assertRaises(ValueError):
            mod._open_url("http://example.invalid/archive")
        with self.assertRaises(urllib.error.URLError):
            mod._HTTPSRedirectHandler().redirect_request(
                mod.urllib.request.Request("https://api.github.com/releases"),
                None, 302, "Found", {}, "http://example.invalid/downgrade"
            )
        request = mod.urllib.request.Request(
            "https://api.github.com/releases",
            headers={"Authorization": "Bearer test-token"},
        )
        redirected = mod._HTTPSRedirectHandler().redirect_request(
            request,
            None,
            302,
            "Found",
            {},
            "https://release-assets.example.invalid/archive",
        )
        self.assertNotIn("Authorization", redirected.headers)

    def test_download_failure_removes_partial_file(self):
        mod = _load_updater_module()

        class BrokenResponse:
            calls = 0

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self, _size):
                self.calls += 1
                if self.calls == 1:
                    return b"partial"
                raise TimeoutError("download timed out")

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "archive.tar.xz"
            with mock.patch.object(mod, "_open_url", return_value=BrokenResponse()):
                with self.assertRaises(TimeoutError):
                    mod._download_file("https://example.invalid/archive", dest)
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_version_parsing_and_ordering(self):
        mod = _load_updater_module()
        v_old = mod.parse_proton_version("1792530497 cachyos-11.0-20261015-slr")
        v_stable = mod.parse_proton_version("1797191723 cachyos-11.0-20261203-slr")
        v_nightly_5 = mod.parse_proton_version("proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3.tar.xz")
        v_nightly_9 = mod.parse_proton_version("proton-cachyos-11.0-20261204-base-9-gabcdef12-x86_64_v3.tar.xz")
        v_same_day_slr = mod.parse_proton_version("cachyos-11.0-20261204-slr")

        self.assertIsNotNone(v_old)
        self.assertIsNotNone(v_stable)
        self.assertIsNotNone(v_nightly_5)
        self.assertIsNotNone(v_nightly_9)
        self.assertIsNotNone(v_same_day_slr)

        self.assertFalse(v_stable["is_nightly"])
        self.assertTrue(v_nightly_5["is_nightly"])
        self.assertEqual(v_nightly_5["commits"], 5)
        self.assertEqual(v_nightly_5["git_hash"], "950d9d16")

        self.assertLess(v_old["order"], v_stable["order"])
        self.assertLess(v_stable["order"], v_nightly_5["order"])
        self.assertLess(v_nightly_5["order"], v_nightly_9["order"])
        self.assertLess(v_nightly_9["order"], v_same_day_slr["order"])

    def test_release_and_asset_selection_skips_llvm_arm64_draft_and_prerelease_on_stable(self):
        mod = _load_updater_module()
        releases = [
            {
                "tag_name": "cachyos-11.0-20261205-nightly",
                "prerelease": True,
                "draft": True,
                "published_at": "2026-12-15T10:00:00Z",
                "assets": [
                    {"name": "proton-cachyos-11.0-20261205-base-1-g11111111-x86_64_v3.tar.xz", "browser_download_url": "https://x/draft.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261205-base-1-g11111111-x86_64_v3.sha512sum", "browser_download_url": "https://x/draft.sha512sum"},
                ],
            },
            {
                "tag_name": "cachyos-11.0-20261204-nightly",
                "prerelease": True,
                "draft": False,
                "published_at": "2026-12-14T12:24:48Z",
                "assets": [
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-arm64.tar.xz", "browser_download_url": "https://x/arm64.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-arm64.sha512sum", "browser_download_url": "https://x/arm64.sha512sum"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3-llvm.tar.xz", "browser_download_url": "https://x/v3-llvm.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3-llvm.sha512sum", "browser_download_url": "https://x/v3-llvm.sha512sum"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64.tar.xz", "browser_download_url": "https://x/x64.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64.sha512sum", "browser_download_url": "https://x/x64.sha512sum"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3.tar.xz", "browser_download_url": "https://x/v3.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3.sha512sum", "browser_download_url": "https://x/v3.sha512sum"},
                ],
            },
            {
                "tag_name": "cachyos-11.0-20261203-slr",
                "prerelease": False,
                "draft": False,
                "published_at": "2026-12-13T20:00:07Z",
                "assets": [
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64-llvm.tar.xz", "browser_download_url": "https://x/s-llvm.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64-llvm.sha512sum", "browser_download_url": "https://x/s-llvm.sha512sum"},
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64_v3.tar.xz", "browser_download_url": "https://x/s-v3.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64_v3.sha512sum", "browser_download_url": "https://x/s-v3.sha512sum"},
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64.tar.xz", "browser_download_url": "https://x/s-x64.tar.xz"},
                    {"name": "proton-cachyos-11.0-20261203-slr-x86_64.sha512sum", "browser_download_url": "https://x/s-x64.sha512sum"},
                ],
            },
        ]

        sel_stable = mod.select_release_and_assets(releases, "stable", "x86_64_v3")
        self.assertEqual(sel_stable["tag_name"], "cachyos-11.0-20261203-slr")
        self.assertEqual(sel_stable["tar_asset"]["name"], "proton-cachyos-11.0-20261203-slr-x86_64_v3.tar.xz")

        sel_stable_x64 = mod.select_release_and_assets(releases, "stable", "x86_64")
        self.assertEqual(sel_stable_x64["tar_asset"]["name"], "proton-cachyos-11.0-20261203-slr-x86_64.tar.xz")

        sel_nightly = mod.select_release_and_assets(releases, "nightly", "x86_64_v3")
        self.assertEqual(sel_nightly["tag_name"], "cachyos-11.0-20261204-nightly")
        self.assertEqual(
            sel_nightly["tar_asset"]["name"],
            "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3.tar.xz",
        )

    def test_full_install_sha512_pgrep_guard_rollback_and_system_catchup(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            artifacts.mkdir()
            home = tmp_path / "home"
            home.mkdir()
            compat_dir = home / ".local" / "share" / "Steam" / "compatibilitytools.d"
            store_dir = home / ".local" / "share" / "Steam" / "proton-cachyos-auto-store"
            sys_compat = tmp_path / "sys-compat"
            sys_compat.mkdir()
            cfg_vdf = home / ".local" / "share" / "Steam" / "config" / "config.vdf"
            cfg_vdf.parent.mkdir(parents=True, exist_ok=True)
            cfg_vdf.write_text('"InstallConfigStore"\n{\n}\n', encoding="utf-8")
            conf_path = home / ".config" / "steam-auto-profiler" / "proton-updater.conf"

            # System has older 20261015
            sys_old = sys_compat / "proton-cachyos-slr"
            sys_old.mkdir()
            (sys_old / "version").write_text("1792530497 cachyos-11.0-20261015-slr\n", encoding="utf-8")
            (sys_old / "toolmanifest.vdf").write_text('"manifest"\n{\n  "require_tool_appid" "4183110"\n}\n', encoding="utf-8")

            tar_1203, sha_1203 = _build_proton_tarball(
                artifacts,
                "proton-cachyos-11.0-20261203-slr-x86_64_v3",
                "1797191723 cachyos-11.0-20261203-slr",
            )
            tar_1204, sha_1204 = _build_proton_tarball(
                artifacts,
                "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3",
                "1797250000 cachyos-11.0-20261204-base-5-g950d9d16",
            )
            tar_1205, sha_1205 = _build_proton_tarball(
                artifacts,
                "proton-cachyos-11.0-20261205-base-2-gaaaaaaaa-x86_64_v3",
                "1797330000 cachyos-11.0-20261205-base-2-gaaaaaaaa",
            )

            releases_1 = [
                {
                    "tag_name": "cachyos-11.0-20261203-slr",
                    "prerelease": False,
                    "draft": False,
                    "published_at": "2026-12-13T20:00:07Z",
                    "assets": [
                        {"name": tar_1203.name, "browser_download_url": tar_1203.as_uri()},
                        {"name": sha_1203.name, "browser_download_url": sha_1203.as_uri()},
                    ],
                },
                {
                    "tag_name": "cachyos-11.0-20261204-nightly",
                    "prerelease": True,
                    "draft": False,
                    "published_at": "2026-12-14T12:24:48Z",
                    "assets": [
                        {"name": tar_1204.name, "browser_download_url": tar_1204.as_uri()},
                        {"name": sha_1204.name, "browser_download_url": sha_1204.as_uri()},
                    ],
                },
            ]
            rel_file = tmp_path / "releases.json"
            rel_file.write_text(json.dumps(releases_1), encoding="utf-8")

            mock_idle = tmp_path / "mock-idle"
            mock_idle.mkdir()
            (mock_idle / "pgrep").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            (mock_idle / "pgrep").chmod(0o755)

            mock_running = tmp_path / "mock-running"
            mock_running.mkdir()
            (mock_running / "pgrep").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            (mock_running / "pgrep").chmod(0o755)

            base_env = {
                **os.environ,
                "HOME": str(home),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "PATH": f"{mock_idle}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            }
            common_args = [
                sys.executable,
                str(UPDATER),
                "--config", str(conf_path),
                "--compat-dir", str(compat_dir),
                "--store-dir", str(store_dir),
                "--system-compat-dir", str(sys_compat),
                "--steam-config-vdf", str(cfg_vdf),
                "--releases-file", str(rel_file),
                "--arch", "x86_64_v3",
                "--json",
            ]

            # 1) Install 20261203-slr on stable channel
            r1 = subprocess.run(common_args, env=base_env, capture_output=True, text=True, check=True)
            d1 = json.loads(r1.stdout)
            self.assertEqual(d1["action"], "updated")
            slot_link = compat_dir / "proton-cachyos-auto-slr"
            self.assertTrue(slot_link.is_symlink())
            self.assertEqual(slot_link.resolve().name, "proton-cachyos-11.0-20261203-slr-x86_64_v3")
            vdf_text = (slot_link / "compatibilitytool.vdf").read_text(encoding="utf-8")
            self.assertIn('"proton-cachyos-auto-slr"', vdf_text)
            self.assertIn("Proton-CachyOS Auto", vdf_text)

            # 2) Second run is idempotent up_to_date
            r2 = subprocess.run(common_args, env=base_env, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(r2.stdout)["action"], "up_to_date")

            # 3) Switch channel to nightly via --set-channel
            r_set = subprocess.run(
                [sys.executable, str(UPDATER), "--config", str(conf_path), "--set-channel", "nightly", "--json"],
                env=base_env, capture_output=True, text=True, check=True,
            )
            self.assertEqual(json.loads(r_set.stdout)["channel"], "nightly")
            self.assertIn("CHANNEL=nightly", conf_path.read_text(encoding="utf-8"))

            # 4) While game is running, 20261204-nightly is staged WITHOUT flipping active symlink
            env_run = {**base_env, "PATH": f"{mock_running}:{os.environ.get('PATH', '/usr/bin:/bin')}"}
            r_def = subprocess.run(common_args, env=env_run, capture_output=True, text=True, check=True)
            d_def = json.loads(r_def.stdout)
            self.assertEqual(d_def["status"], "deferred")
            self.assertEqual(d_def["action"], "staged_deferred_running_game")
            self.assertEqual(slot_link.resolve().name, "proton-cachyos-11.0-20261203-slr-x86_64_v3")
            self.assertTrue((store_dir / "builds" / "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3").is_dir())

            # 5) Once game exits, staged 20261204-nightly is activated without re-download & keeps 1203 fallback
            r_act = subprocess.run(common_args, env=base_env, capture_output=True, text=True, check=True)
            d_act = json.loads(r_act.stdout)
            self.assertEqual(d_act["action"], "activated_staged")
            self.assertEqual(slot_link.resolve().name, "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3")
            self.assertTrue((store_dir / "builds" / "proton-cachyos-11.0-20261203-slr-x86_64_v3").is_dir())

            # 6) Install 20261205-nightly -> prunes 1203, keeps 1204 as fallback
            releases_2 = [
                *releases_1,
                {
                    "tag_name": "cachyos-11.0-20261205-nightly",
                    "prerelease": True,
                    "draft": False,
                    "published_at": "2026-12-15T12:00:00Z",
                    "assets": [
                        {"name": tar_1205.name, "browser_download_url": tar_1205.as_uri()},
                        {"name": sha_1205.name, "browser_download_url": sha_1205.as_uri()},
                    ],
                },
            ]
            rel_file.write_text(json.dumps(releases_2), encoding="utf-8")
            r_1205 = subprocess.run(common_args, env=base_env, capture_output=True, text=True, check=True)
            d_1205 = json.loads(r_1205.stdout)
            self.assertEqual(d_1205["action"], "updated")
            self.assertIn("proton-cachyos-11.0-20261203-slr-x86_64_v3", d_1205["removed"])
            self.assertTrue((store_dir / "builds" / "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3").is_dir())

            # 7) Rollback switches back to 20261204
            r_rb = subprocess.run(
                [*common_args, "--rollback"],
                env=base_env, capture_output=True, text=True, check=True,
            )
            self.assertEqual(json.loads(r_rb.stdout)["action"], "rolled_back")
            self.assertEqual(slot_link.resolve().name, "proton-cachyos-11.0-20261204-base-5-g950d9d16-x86_64_v3")

            # 8) Switch back to stable and simulate system pacman catching up to 20261203
            subprocess.run(
                [sys.executable, str(UPDATER), "--config", str(conf_path), "--set-channel", "stable"],
                env=base_env, capture_output=True, text=True, check=True,
            )
            (sys_old / "version").write_text("1797191723 cachyos-11.0-20261203-slr\n", encoding="utf-8")
            r_sys = subprocess.run(common_args, env=base_env, capture_output=True, text=True, check=True)
            d_sys = json.loads(r_sys.stdout)
            self.assertEqual(d_sys["action"], "system_up_to_date")
            self.assertTrue(d_sys["cleaned_slot"])
            self.assertFalse(slot_link.exists())

    def test_sha512_mismatch_and_path_traversal_abort(self):
        mod = _load_updater_module()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            artifacts.mkdir()
            tar_ok, sha_ok = _build_proton_tarball(
                artifacts,
                "proton-cachyos-11.0-20261203-slr-x86_64_v3",
                "1797191723 cachyos-11.0-20261203-slr",
            )
            # Corrupt sha512sum
            sha_ok.write_text(("0" * 128) + f"  {tar_ok.name}\n", encoding="utf-8")
            releases = [
                {
                    "tag_name": "cachyos-11.0-20261203-slr",
                    "prerelease": False,
                    "draft": False,
                    "published_at": "2026-12-13T20:00:07Z",
                    "assets": [
                        {"name": tar_ok.name, "browser_download_url": tar_ok.as_uri()},
                        {"name": sha_ok.name, "browser_download_url": sha_ok.as_uri()},
                    ],
                }
            ]
            rel_file = tmp_path / "releases.json"
            rel_file.write_text(json.dumps(releases), encoding="utf-8")
            store_dir = tmp_path / "store"
            compat_dir = tmp_path / "compat"
            res_bad = subprocess.run(
                [
                    sys.executable,
                    str(UPDATER),
                    "--compat-dir", str(compat_dir),
                    "--store-dir", str(store_dir),
                    "--system-compat-dir", str(tmp_path / "empty-sys"),
                    "--steam-config-vdf", str(tmp_path / "no.vdf"),
                    "--releases-file", str(rel_file),
                    "--arch", "x86_64_v3",
                    "--ignore-running",
                    "--json",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_bad.returncode, 1)
            self.assertIn("SHA-512 mismatch", res_bad.stdout)
            self.assertFalse((store_dir / "builds").exists() and any((store_dir / "builds").iterdir()))

            # Path traversal tarball must be rejected by safe_extract_tar_xz
            evil_tar = tmp_path / "evil.tar.xz"
            payload_file = tmp_path / "evil.txt"
            payload_file.write_text("bad", encoding="utf-8")
            with tarfile.open(evil_tar, "w:xz") as tf:
                info = tarfile.TarInfo(name="../escape.txt")
                info.size = payload_file.stat().st_size
                with payload_file.open("rb") as fh:
                    tf.addfile(info, fh)
            extract_root = tmp_path / "extract-root"
            extract_root.mkdir()
            with self.assertRaises(ValueError):
                mod.safe_extract_tar_xz(evil_tar, extract_root)

    def test_audit_proton_contract_ignores_debug_only_vars(self):
        mod = _load_updater_module()
        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp) / "proton-debug-only"
            build.mkdir()
            managed = sorted(
                mod.MANAGED_PROTON_VARS
                - {"PROTON_ADD_CONFIG", "PROTON_DISCORD_BRIDGE", "PROTON_NO_NTSYNC", "PROTON_USE_NTSYNC", "PROTON_FSR4_RDNA3_UPGRADE"}
            )
            (build / "proton").write_text(
                "#!/usr/bin/env python3\n"
                + "# " + ("x" * 220) + "\n"
                + f"ENVS = {managed!r} + ['PROTON_ENABLE_MEDIACONV', 'PROTON_MEDIA_FORCE_GST']\n",
                encoding="utf-8",
            )
            audit = mod.audit_proton_contract(build)
            self.assertTrue(audit["checked"])
            self.assertFalse(audit["drift_detected"])
            self.assertEqual(audit["retired_present"], [])
            self.assertEqual(audit["missing_managed"], [])
            self.assertNotIn("PROTON_ENABLE_MEDIACONV", audit["new_upstream_vars"])
            self.assertNotIn("PROTON_MEDIA_FORCE_GST", audit["new_upstream_vars"])


if __name__ == "__main__":
    unittest.main()
