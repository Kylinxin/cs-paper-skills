#!/usr/bin/env python3
"""Environment readiness doctor for the `paper-figure` skill (pure Python stdlib).

Checks required and optional tools for:
  - Route A: Adobe Illustrator + illustrator-mcp-server + Python 5-layer SVG pipeline
  - Route B: Publication Matplotlib data plots

Usage:
    python3 doctor_figure_env.py
    python3 doctor_figure_env.py --json
"""

from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def _cmd_version(cmd: List[str]) -> Tuple[bool, str]:
    exe = shutil.which(cmd[0])
    if not exe:
        return False, "not found on PATH"
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return proc.returncode == 0, (out[0] if out else exe)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)


def _check_illustrator_app() -> Tuple[bool, str]:
    sys_name = platform.system()
    if sys_name == "Darwin":
        apps = sorted(glob.glob("/Applications/Adobe Illustrator*/*.app"), reverse=True)
        if apps:
            return True, Path(apps[0]).name
        return False, "Adobe Illustrator.app not found under /Applications"
    if sys_name == "Windows":
        pf = os.environ.get("ProgramFiles", r"C:\Program Files")
        exes = sorted(glob.glob(str(Path(pf) / "Adobe" / "Adobe Illustrator*" / "Support Files" / "Contents" / "Windows" / "Illustrator.exe")), reverse=True)
        if exes:
            return True, Path(exes[0]).parent.parent.parent.parent.name
        return False, "Illustrator.exe not found under Program Files\\Adobe"
    return False, f"Adobe Illustrator desktop is not available on {sys_name} (SVG fallback supported)"


def _check_python_pkg(mod_name: str) -> Tuple[bool, str]:
    spec = importlib.util.find_spec(mod_name)
    if spec is None:
        return False, f"not installed (`pip install {mod_name}`)"
    return True, "installed"


def _check_node_version() -> Tuple[bool, str]:
    ok, detail = _cmd_version(["node", "-v"])
    if not ok:
        return False, detail
    m = re.match(r"v?(\d+)", detail)
    major = int(m.group(1)) if m else 0
    if major < 20:
        return False, f"{detail} (requires Node.js >= 20 for illustrator-mcp-server)"
    return True, detail


def _check_playwright_core() -> Tuple[bool, str]:
    if os.environ.get("PLAYWRIGHT_CORE_PATH") and Path(os.environ["PLAYWRIGHT_CORE_PATH"]).exists():
        return True, "found via PLAYWRIGHT_CORE_PATH"
    if shutil.which("npm"):
        try:
            proc = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=5)
            if proc.returncode == 0:
                groot = Path(proc.stdout.strip())
                for rel in ("playwright-core", "playwright/node_modules/playwright-core", "@playwright/cli/node_modules/playwright-core"):
                    if (groot / rel).exists():
                        return True, f"found ({rel})"
        except (OSError, subprocess.SubprocessError):
            pass
    return False, "optional (svg_lint.py auto-falls back to --static-only)"


def run_checks() -> Dict:
    checks: List[Dict] = []

    def add(name: str, tier: str, ok: bool, detail: str, install_hint: str) -> None:
        checks.append(
            {
                "name": name,
                "tier": tier,
                "ok": ok,
                "detail": detail,
                "install_hint": install_hint,
            }
        )

    py_ok = sys.version_info >= (3, 9)
    add("Python >= 3.9", "required", py_ok, f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", "Install Python 3.9+")

    ok, detail = _check_python_pkg("PIL")
    add("Python: pillow", "required", ok, detail, "pip install pillow")

    ok, detail = _check_python_pkg("numpy")
    add("Python: numpy", "required", ok, detail, "pip install numpy")

    ok, detail = _check_illustrator_app()
    add("Adobe Illustrator Desktop", "required_route_a", ok, detail, "Install Adobe Illustrator 2024/2025 (macOS/Windows)")

    ok, detail = _check_node_version()
    add("Node.js >= 20", "required_route_a", ok, detail, "Install Node.js >= 20 (`brew install node`)")

    ok, detail = _cmd_version(["npx", "--version"])
    add("npx (for illustrator-mcp-server)", "required_route_a", ok, detail, "Comes with Node.js; configure `npx -y illustrator-mcp-server`")

    ok, detail = _check_python_pkg("matplotlib")
    add("Python: matplotlib", "required_route_b", ok, detail, "pip install matplotlib")

    ok, detail = _check_playwright_core()
    add("playwright-core (DOM overlap lint)", "optional", ok, detail, "npm i -g playwright-core && npx playwright-core install chromium-headless-shell")

    local_tex = bool(shutil.which("latex") and shutil.which("dvisvgm"))
    docker_ok, docker_detail = _cmd_version(["docker", "--version"])
    if local_tex:
        add("TeX Math Engine (local or Docker)", "optional", True, "local latex + dvisvgm", "")
    elif docker_ok:
        add("TeX Math Engine (local or Docker)", "optional", True, f"docker ({docker_detail})", "docker pull texlive/texlive:latest")
    else:
        add("TeX Math Engine (local or Docker)", "optional", False, "neither latex+dvisvgm nor docker found", "Install TeX Live or Docker (`texlive/texlive:latest`)")

    ok, detail = _cmd_version(["pdftoppm", "-v"])
    add("poppler (pdftoppm)", "optional", ok, detail, "brew install poppler / sudo apt install poppler-utils")

    route_a_ready = all(c["ok"] for c in checks if c["tier"] in ("required", "required_route_a"))
    route_b_ready = all(c["ok"] for c in checks if c["tier"] in ("required", "required_route_b"))
    return {
        "platform": platform.system(),
        "route_a_ready": route_a_ready,
        "route_b_ready": route_b_ready,
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Check environment readiness for `paper-figure`.")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of formatted table")
    args = parser.parse_args()

    report = run_checks()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print("paper-figure Environment Doctor")
    print("=" * 68)
    for c in report["checks"]:
        badge = "[OK]  " if c["ok"] else ("[MISS]" if c["tier"].startswith("required") else "[OPT] ")
        print(f"{badge} {c['name']:<36} ({c['tier']}) — {c['detail']}")
        if not c["ok"] and c["install_hint"]:
            print(f"       -> {c['install_hint']}")
    print("-" * 68)
    print(f"Route A (Illustrator Vector Pipeline): {'READY' if report['route_a_ready'] else 'INCOMPLETE'}")
    print(f"Route B (Matplotlib Data Plots):       {'READY' if report['route_b_ready'] else 'INCOMPLETE'}")


if __name__ == "__main__":
    main()
