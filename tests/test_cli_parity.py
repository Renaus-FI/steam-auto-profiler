"""Cross-file contracts for executable CLI, completions, man pages, and rules."""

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
        blood_fallbacks = (
            "share/rules.json",
            "${data_home}/steam-auto-profiler/rules.json",
            "/usr/local/share/steam-auto-profiler/rules.json",
            "/usr/share/steam-auto-profiler/rules.json",
        )
        sync_engine = (ROOT / "blood" / "sap_probe" / "sync_engine.blood").read_text(encoding="utf-8")
        for fallback in blood_fallbacks:
            self.assertIn(fallback, sync_engine, f"Missing rules.json fallback: {fallback}")


if __name__ == "__main__":
    unittest.main()
