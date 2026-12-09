#!/usr/bin/env python3
"""
Unified One-Command Self-Check Runner for paper-check.

Runs up to four deterministic LaTeX checks in sequence and prints a concise summary:
  1. deai_check.py        (D1-D6 AI prose & Unicode dash lint)
  2. check_numbers.py     (Prose <-> table <-> results JSON/CSV consistency & bold-best)
  3. bib_verify.py        (Local + optional online DBLP/OpenAlex/CrossRef audit)
  4. check_figures_vlm.py (Column geometry & optional 200 DPI PNG preview render)

Usage:
    python3 check_all.py main.tex
    python3 check_all.py main.tex --bib references.bib --results-dir ./results --strict --online --render-preview /tmp/figs
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run_step(name: str, cmd: list[str]) -> tuple[str, int]:
    print(f"\n==================== {name} ====================")
    r = subprocess.run(cmd, text=True)
    return name, r.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all deterministic paper-check gates in one command")
    parser.add_argument("tex", type=Path, help="Main LaTeX file (e.g., main.tex)")
    parser.add_argument("--bib", type=Path, default=None, help="Optional BibTeX file (auto-detects references.bib if present)")
    parser.add_argument("--results-dir", type=Path, default=None, help="Optional JSON/CSV experiment results directory")
    parser.add_argument("--venue", choices=["ieee", "acm", "neurips"], default="ieee", help="Target venue column widths")
    parser.add_argument("--strict", action="store_true", help="Enable strict D1-D6 de-AI thresholds")
    parser.add_argument("--online", action="store_true", help="Enable online DBLP/OpenAlex/CrossRef BibTeX verification")
    parser.add_argument("--email", default=None, help="Optional polite-pool email for online bib verification")
    parser.add_argument("--render-preview", type=Path, default=None, help="Optional output dir for 200 DPI figure PNG previews")
    args = parser.parse_args()

    if not args.tex.exists():
        print(f"[ERROR] File not found: {args.tex}", file=sys.stderr)
        return 1

    bib_path = args.bib
    if bib_path is None:
        default_bib = args.tex.parent / "references.bib"
        if default_bib.exists():
            bib_path = default_bib

    results: list[tuple[str, int]] = []

    # 1. deai_check
    cmd_deai = [sys.executable, "-B", str(SCRIPTS_DIR / "deai_check.py"), str(args.tex)]
    if args.strict:
        cmd_deai.append("--strict")
    results.append(run_step("1. De-AI & Hygiene (deai_check.py)", cmd_deai))

    # 2. check_numbers
    cmd_num = [sys.executable, "-B", str(SCRIPTS_DIR / "check_numbers.py"), str(args.tex)]
    if args.results_dir:
        cmd_num.extend(["--results-dir", str(args.results_dir)])
    results.append(run_step("2. Numeric Consistency (check_numbers.py)", cmd_num))

    # 3. bib_verify
    if bib_path and bib_path.exists():
        cmd_bib = [sys.executable, "-B", str(SCRIPTS_DIR / "bib_verify.py"), str(bib_path), "--tex", str(args.tex)]
        if args.online:
            cmd_bib.append("--online")
        if args.email:
            cmd_bib.extend(["--email", args.email])
        results.append(run_step("3. Bibliography Audit (bib_verify.py)", cmd_bib))

    # 4. check_figures_vlm
    cmd_fig = [sys.executable, "-B", str(SCRIPTS_DIR / "check_figures_vlm.py"), str(args.tex), "--venue", args.venue]
    if args.render_preview:
        cmd_fig.extend(["--render-preview", str(args.render_preview)])
    results.append(run_step("4. Figure Geometry & Preview (check_figures_vlm.py)", cmd_fig))

    print("\n==================== SUMMARY ====================")
    failed = 0
    for name, rc in results:
        status = "PASS" if rc == 0 else f"FAIL (rc={rc})"
        if rc != 0:
            failed += 1
        print(f"  [{status:12s}] {name}")
    print("=================================================")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
