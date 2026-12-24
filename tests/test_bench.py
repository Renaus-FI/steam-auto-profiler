"""Unit tests for bin/steam-auto-bench MangoHud CSV A/B comparator."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH_BIN = str(ROOT / "bin" / "steam-auto-bench")


class SteamAutoBenchTests(unittest.TestCase):
    def test_mangohud_preamble_ab_comparison_json_markdown_and_table(self):
        base_csv = (
            "os,cpu,gpu,ram,kernel,driver,cpuscheduler\n"
            "Linux,Generic CPU,Generic GPU,32G,6.12,graphics-driver,scheduler\n"
            "fps,frametime,cpu_load,gpu_load\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "100,10.0,30,95\n"
            "40,25.0,30,95\n"
        )
        # 10 samples: 9x 10.0ms + 1x 25.0ms -> mean=11.5ms (86.96 FPS), median=10.0ms, 1 stutter (>20ms)
        cand_csv = (
            "os,cpu,gpu,ram,kernel,driver,cpuscheduler\n"
            "Linux,Generic CPU,Generic GPU,32G,6.12,graphics-driver,scheduler\n"
            "fps,frametime,cpu_load,gpu_load\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "125,8.0,30,95\n"
            "100,10.0,30,95\n"
        )
        # 10 samples: 9x 8.0ms + 1x 10.0ms -> mean=8.2ms (121.95 FPS), median=8.0ms, 0 stutters
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            b_path = t / "base.csv"
            c_path = t / "cand.csv"
            b_path.write_text(base_csv, encoding="utf-8")
            c_path.write_text(cand_csv, encoding="utf-8")

            res_json = subprocess.run(
                [BENCH_BIN, "--json", "--baseline-label", "gcc", "--candidate-label", "llvm", str(b_path), str(c_path)],
                capture_output=True, text=True, check=True,
            )
            doc = json.loads(res_json.stdout)
            self.assertEqual(doc["schema_version"], 1)
            self.assertEqual(doc["baseline"]["label"], "gcc")
            self.assertEqual(doc["candidate"]["label"], "llvm")
            self.assertEqual(doc["baseline"]["metrics"]["samples"], 10)
            self.assertAlmostEqual(doc["baseline"]["metrics"]["avg_fps"], 86.96, places=2)
            self.assertEqual(doc["baseline"]["metrics"]["stutter_spikes"], 1)
            self.assertAlmostEqual(doc["baseline"]["metrics"]["low_1pct_fps"], 40.0, places=2)
            self.assertAlmostEqual(doc["candidate"]["metrics"]["avg_fps"], 121.95, places=2)
            self.assertEqual(doc["candidate"]["metrics"]["stutter_spikes"], 0)
            self.assertGreater(doc["delta_pct"]["avg_fps"], 40.0)
            self.assertEqual(doc["delta_pct"]["stutter_spikes"], -100.0)

            res_md = subprocess.run(
                [BENCH_BIN, "--markdown", "--baseline-label", "gcc", "--candidate-label", "llvm", str(b_path), str(c_path)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("| Metric | gcc | llvm | Delta |", res_md.stdout)
            self.assertIn("| Avg FPS | 86.96 | 121.95 |", res_md.stdout)

            res_tbl = subprocess.run(
                [BENCH_BIN, str(b_path), str(c_path)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("base", res_tbl.stdout)
            self.assertIn("cand", res_tbl.stdout)
            self.assertIn("Delta", res_tbl.stdout)

    def test_header_variations_single_run_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            ft_alt = t / "alt.csv"
            ft_alt.write_text("# comment\nframe_time\n16.67\n16.67\nbad\n0\n-1\n16.67\n", encoding="utf-8")
            res_alt = subprocess.run([BENCH_BIN, "--json", str(ft_alt)], capture_output=True, text=True, check=True)
            doc_alt = json.loads(res_alt.stdout)
            self.assertNotIn("candidate", doc_alt)
            self.assertEqual(doc_alt["baseline"]["metrics"]["samples"], 3)
            self.assertAlmostEqual(doc_alt["baseline"]["metrics"]["avg_fps"], 59.99, places=1)

            fps_only = t / "fps.csv"
            fps_only.write_text("FPS\n100\n200\n", encoding="utf-8")
            res_fps = subprocess.run([BENCH_BIN, "--json", str(fps_only)], capture_output=True, text=True, check=True)
            doc_fps = json.loads(res_fps.stdout)
            self.assertEqual(doc_fps["baseline"]["metrics"]["samples"], 2)
            # 10ms + 5ms -> mean 7.5ms -> 133.33 FPS
            self.assertAlmostEqual(doc_fps["baseline"]["metrics"]["avg_fps"], 133.33, places=2)

            empty = t / "empty.csv"
            empty.write_text("# only comments\n", encoding="utf-8")
            res_err = subprocess.run([BENCH_BIN, str(empty)], capture_output=True, text=True, check=False)
            self.assertNotEqual(res_err.returncode, 0)

            res_missing = subprocess.run([BENCH_BIN, str(t / "nope.csv")], capture_output=True, text=True, check=False)
            self.assertNotEqual(res_missing.returncode, 0)

            res_bad_factor = subprocess.run([BENCH_BIN, "--stutter-factor", "1.0", str(ft_alt)], capture_output=True, text=True, check=False)
            self.assertEqual(res_bad_factor.returncode, 2)

    def test_bom_whitespace_nonfinite_malformed_and_single_sample_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base.csv"
            candidate = Path(tmp) / "candidate.csv"
            contents = "\ufeff frametime_ms , fps\nNaN,0\nInf,0\n0,0\n-1,0\n\"unterminated,0\n16.0,60\n"
            base.write_text(contents, encoding="utf-8")
            candidate.write_text(contents, encoding="utf-8")

            args = [BENCH_BIN, "--json", str(base), str(candidate)]
            first = subprocess.run(args, capture_output=True, text=True, check=True)
            second = subprocess.run(args, capture_output=True, text=True, check=True)
            self.assertEqual(first.stdout, second.stdout)
            doc = json.loads(first.stdout)
            self.assertEqual(doc["baseline"]["metrics"]["samples"], 1)
            self.assertEqual(doc["baseline"]["metrics"]["avg_fps"], 62.5)
            self.assertIsNone(doc["delta_pct"]["stutter_pct"])

            markdown = subprocess.run(
                [BENCH_BIN, "--markdown", str(base), str(candidate)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("| Stutter (%) | 0.00% | 0.00% | N/A |", markdown.stdout)


if __name__ == "__main__":
    unittest.main()
