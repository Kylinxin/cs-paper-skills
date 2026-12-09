#!/usr/bin/env python3
"""Automated regression tests for cs-paper-skills deterministic scripts, installer, and hygiene."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills" / "paper-check" / "scripts"
FIG_SCRIPTS = REPO / "skills" / "paper-figure" / "scripts"
FIG_EXAMPLES = REPO / "skills" / "paper-figure" / "examples"
FIXTURES = REPO / "tests" / "fixtures"
SKILLS = ("paper-survey", "paper-write", "paper-figure", "paper-check", "paper-review", "paper-rebuttal")


class TestCSPaperSkills(unittest.TestCase):
    def test_deai_check_catches_d6_and_unicode_dash(self):
        r = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "deai_check.py"), str(FIXTURES / "sample_paper.tex"), "--strict", "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        cats = {f["category"] for f in data["findings"]}
        self.assertIn("negative_parallelism", cats)
        self.assertIn("participial_tail", cats)
        self.assertIn("ai_puffery", cats)
        self.assertIn("empty_triad", cats)
        self.assertIn("unicode_dash", cats)

    def test_deai_check_clean_tex_passes(self):
        with tempfile.TemporaryDirectory() as td:
            clean = Path(td) / "clean.tex"
            clean.write_text(
                "\\documentclass[journal]{IEEEtran}\n\\begin{document}\n"
                "\\section{Introduction}\n"
                "Tool-augmented agents invoke external APIs. Because retrieved documents share a token context with user commands, "
                "adversarial instructions can redirect tool calls. Our runtime monitor isolates untrusted payloads inside labeled handles.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            r = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "deai_check.py"), str(clean), "--strict"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_check_numbers_detects_bold_and_prose_drift(self):
        r = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "check_numbers.py"), str(FIXTURES / "sample_paper.tex"), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        types = {f["type"] for f in data["findings"]}
        self.assertIn("BOLD_NOT_BEST", types)
        self.assertIn("UNMATCHED_PROSE_METRIC", types)
        unmatched_msgs = " ".join(f["message"] for f in data["findings"] if f["type"] == "UNMATCHED_PROSE_METRIC")
        self.assertIn("0.991", unmatched_msgs)
        self.assertNotIn("0.854", unmatched_msgs)

    def test_bib_verify_local_checks(self):
        r = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPTS / "bib_verify.py"),
                str(FIXTURES / "sample_refs.bib"),
                "--tex", str(FIXTURES / "sample_paper.tex"),
                "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 0)
        data = json.loads(r.stdout)
        issues = " ".join(data["local_issues"])
        self.assertIn("Unused in .tex", issues)
        self.assertIn("unprotected uppercase", issues)

    def test_check_all_unified_runner(self):
        r = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPTS / "check_all.py"),
                str(FIXTURES / "sample_paper.tex"),
                "--bib", str(FIXTURES / "sample_refs.bib"),
                "--strict",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("SUMMARY", r.stdout)
        self.assertIn("deai_check.py", r.stdout)
        self.assertIn("check_numbers.py", r.stdout)
        self.assertIn("bib_verify.py", r.stdout)
        self.assertIn("check_figures_vlm.py", r.stdout)

    def test_install_and_uninstall_custom_dir(self):
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "harness_skills"
            r1 = subprocess.run(
                ["bash", str(REPO / "install.sh"), "--target", "dir", "--dir", str(dest)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            for s in SKILLS:
                self.assertTrue((dest / s / "SKILL.md").is_file(), f"Missing installed skill {s}")

            r2 = subprocess.run(
                ["bash", str(REPO / "install.sh"), "--target", "dir", "--dir", str(dest), "--uninstall"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertEqual(list(dest.iterdir()), [])

    def test_paper_figure_doctor_runs(self):
        r = subprocess.run(
            [sys.executable, "-B", str(FIG_SCRIPTS / "doctor_figure_env.py"), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertIn("route_a_ready", data)
        self.assertIn("route_b_ready", data)
        self.assertGreaterEqual(len(data["checks"]), 8)

    def test_paper_figure_demo_and_static_lint(self):
        with tempfile.TemporaryDirectory() as td:
            r1 = subprocess.run(
                [sys.executable, "-B", str(FIG_EXAMPLES / "build_demo_architecture.py"), "--out-dir", td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            combined = Path(td) / "demo_architecture_combined.svg"
            self.assertTrue(combined.is_file())
            for layer in ("01_bg.svg", "02_containers.svg", "03_connectors.svg", "04_components.svg", "05_text_math.svg"):
                self.assertTrue((Path(td) / "layers" / layer).is_file())

            r2 = subprocess.run(
                [sys.executable, "-B", str(FIG_SCRIPTS / "svg_lint.py"), "--svg", str(combined), "--static-only"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            report = json.loads(r2.stdout)
            self.assertTrue(report["passed"])
            self.assertEqual(report["error_count"], 0)

    def test_paper_figure_ref_probe_and_visual_diff(self):
        try:
            from PIL import Image  # noqa: F401
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("pillow/numpy not installed in current test Python")
        from PIL import Image

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            img1 = tdp / "ref.png"
            img2 = tdp / "ren.png"
            im = Image.new("RGB", (200, 120), (255, 255, 255))
            for x in range(40, 160):
                for y in range(30, 90):
                    im.putpixel((x, y), (30, 80, 160))
            im.save(img1)
            im.save(img2)

            r1 = subprocess.run(
                [sys.executable, "-B", str(FIG_SCRIPTS / "ref_probe.py"), "--input", str(img1), "--out-dir", str(tdp / "probe")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertTrue((tdp / "probe" / "ref_grid.png").is_file())

            r2 = subprocess.run(
                [sys.executable, "-B", str(FIG_SCRIPTS / "visual_diff.py"), "--ref", str(img1), "--rendered", str(img2), "--out-dir", str(tdp / "diff")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertTrue((tdp / "diff" / "compare_side_by_side.png").is_file())
            self.assertTrue((tdp / "diff" / "compare_overlay_50.png").is_file())

    def test_no_personal_or_private_leaks(self):
        patterns = [
            re.compile(r"/Users/|/home/|/Volumes/"),
            re.compile(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b"),
            re.compile(r"(?:sk-[A-Za-z0-9]{12,}|gh[opsu]_[A-Za-z0-9]{12,}|AIza[A-Za-z0-9_\-]{20,})"),
            re.compile(r"RoleBridge|AMLworld|Hydro-TGT|CAMO-TGT"),
        ]
        for p in REPO.rglob("*"):
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and p.name != "test_gates.py":
                txt = p.read_text(encoding="utf-8", errors="ignore")
                for pat in patterns:
                    self.assertIsNone(pat.search(txt), f"Found private pattern '{pat.pattern}' in {p}")


if __name__ == "__main__":
    unittest.main()
