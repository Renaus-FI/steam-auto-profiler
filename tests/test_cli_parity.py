"""Cross-file contracts for executable CLI, completions, man pages, and AUR."""

import json
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMMANDS = (
    "steam-auto-bench",
    "steam-auto-clean-shaders",
    "steam-auto-detect",
    "steam-auto-proton-update",
    "steam-auto-run",
    "steam-auto-sync",
    "steam-auto-ui",
    "steam-net-boost",
    "vr-run",
)


class CliParityTests(unittest.TestCase):
    def test_help_options_are_present_in_completions_and_man_pages(self):
        option_re = re.compile(
            r"(?<![A-Za-z0-9-])(?:--[a-z][a-z0-9-]*|-[A-Za-z])(?![A-Za-z0-9-])"
        )
        for command in COMMANDS:
            with self.subTest(command=command):
                result = subprocess.run(
                    [str(ROOT / "bin" / command), "--help"],
                    text=True,
                    capture_output=True,
                    check=False,
                    timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                help_options = set()
                for line in (result.stdout + result.stderr).splitlines():
                    stripped = line.strip()
                    if stripped.startswith("--") or re.match(r"^-[A-Za-z](?:,\s+--|\s|$)", stripped):
                        option_part = re.split(r"\s{2,}", stripped, maxsplit=1)[0]
                        help_options.update(option_re.findall(option_part))

                completion_paths = (
                    ROOT / "completions" / "bash" / command,
                    ROOT / "completions" / "zsh" / f"_{command}",
                    ROOT / "completions" / "fish" / f"{command}.fish",
                )
                completion_text = "\n".join(
                    path.read_text(encoding="utf-8") for path in completion_paths
                )
                man_text = (ROOT / "docs" / "man" / f"{command}.1").read_text(
                    encoding="utf-8"
                )
                man_text = re.sub(r"\\f[BRI]", "", man_text).replace(r"\-", "-")

                for option in help_options:
                    self.assertIn(option, completion_text, f"{command}: missing {option} completion")
                    self.assertIn(option, man_text, f"{command}: missing {option} man entry")

    def test_aur_packages_install_all_commands_and_rules(self):
        for package_dir in (
            ROOT / "packaging" / "aur" / "steam-auto-profiler",
            ROOT / "packaging" / "aur" / "steam-auto-profiler-git",
        ):
            with self.subTest(package=package_dir.name):
                recipe = (package_dir / "PKGBUILD").read_text(encoding="utf-8")
                match = re.search(r"local _cmds=\((.*?)\)", recipe, re.S)
                self.assertIsNotNone(match)
                packaged_commands = re.findall(r"^\s*([a-z0-9-]+)\s*$", match.group(1), re.M)
                self.assertEqual(len(packaged_commands), len(COMMANDS))
                self.assertEqual(set(packaged_commands), set(COMMANDS))
                self.assertIn('install -Dm644 share/rules.json', recipe)
                self.assertIn('"$pkgdir/usr/share/steam-auto-profiler/rules.json"', recipe)
                for source in (
                    '"completions/bash/$_cmd"',
                    '"completions/zsh/_$_cmd"',
                    '"completions/fish/$_cmd.fish"',
                    '"docs/man/$_cmd.1"',
                ):
                    self.assertIn(source, recipe)

    def test_rules_registry_has_unique_appids_and_safe_version_contracts(self):
        duplicates = []

        def no_duplicate_keys(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    duplicates.append(key)
                result[key] = value
            return result

        rules = json.loads(
            (ROOT / "share" / "rules.json").read_text(encoding="utf-8"),
            object_pairs_hook=no_duplicate_keys,
        )
        self.assertFalse(duplicates)
        self.assertEqual(rules["schema_version"], 1)
        self.assertTrue(all(appid.isdigit() for appid in rules["per_appid_rules"]))
        self.assertFalse(
            set(rules["managed_proton_vars"]) & set(rules["retired_proton_vars"])
        )
        for appid, rule in rules["per_appid_rules"].items():
            with self.subTest(appid=appid):
                if rule.get("affected_version_regex"):
                    re.compile(rule["affected_version_regex"])
                    self.assertTrue(rule.get("issue") or rule.get("spatial_audio_source"))
                if rule.get("spatial_audio_api") or rule.get("builtin_binaural"):
                    self.assertTrue(rule.get("spatial_audio_source"))

    def test_every_rules_consumer_keeps_all_lookup_fallbacks(self):
        bash_fallbacks = (
            "$SCRIPT_DIR/../share/rules.json",
            "${XDG_DATA_HOME:-$HOME/.local/share}/steam-auto-profiler/rules.json",
            "/usr/local/share/steam-auto-profiler/rules.json",
            "/usr/share/steam-auto-profiler/rules.json",
        )
        python_fallbacks = (
            'script_dir.parent / "share" / "rules.json"',
            'data_base / "steam-auto-profiler" / "rules.json"',
            'Path("/usr/local/share/steam-auto-profiler/rules.json")',
            'Path("/usr/share/steam-auto-profiler/rules.json")',
        )
        for command in ("steam-auto-run", "steam-auto-detect"):
            text = (ROOT / "bin" / command).read_text(encoding="utf-8")
            self.assertTrue(all(fallback in text for fallback in bash_fallbacks), command)
        for command in (
            "steam-auto-proton-update",
            "steam-auto-sync",
            "steam-auto-ui",
        ):
            text = (ROOT / "bin" / command).read_text(encoding="utf-8")
            self.assertTrue(all(fallback in text for fallback in python_fallbacks), command)


if __name__ == "__main__":
    unittest.main()
