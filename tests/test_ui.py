"""Tests for lean EN/RU bin/steam-auto-ui backed by Blood `sap`."""

import importlib.machinery
import importlib.util
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI_PATH = ROOT / "bin" / "steam-auto-ui"


def _load_ui():
    loader = importlib.machinery.SourceFileLoader("steam_auto_ui_v3", str(UI_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class UiTests(unittest.TestCase):
    def test_help_and_lang_validation(self):
        res_h = subprocess.run([str(UI_PATH), "--help"], text=True, capture_output=True, check=False)
        self.assertEqual(res_h.returncode, 0, res_h.stderr)
        self.assertIn("{en,ru}", res_h.stdout)

        res_bad = subprocess.run(
            [str(UI_PATH), "--check", "--lang", "de"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(res_bad.returncode, 0)

    def test_check_json_contract(self):
        res = subprocess.run(
            [str(UI_PATH), "--check", "--lang", "en"],
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["version"], "3.1.0")
        self.assertEqual(data["backend"], "sap-blood")
        self.assertEqual(data["locales"], ["en", "ru"])
        self.assertEqual(data["active_locale"], "en")

    def test_en_ru_i18n_key_parity(self):
        mod = _load_ui()
        self.assertEqual(sorted(mod.I18N.keys()), ["en", "ru"])
        self.assertEqual(set(mod.I18N["en"].keys()), set(mod.I18N["ru"].keys()))
        for key in ("btn_doctor_fix", "btn_clear_recovery", "btn_clear_all_recovery"):
            self.assertIn(key, mod.I18N["en"])
            self.assertIn(key, mod.I18N["ru"])
        self.assertTrue(all(v.strip() for v in mod.I18N["en"].values()))
        self.assertTrue(all(v.strip() for v in mod.I18N["ru"].values()))


if __name__ == "__main__":
    unittest.main()
