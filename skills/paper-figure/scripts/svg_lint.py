#!/usr/bin/env python3
"""L1 Deterministic SVG Geometry & Illustrator-Compatibility Linter.

Combines:
1. Static XML checks (pure Python, always runs):
   - ASCII-only filename (required by Illustrator MCP import/export)
   - Forbids <foreignObject> (unsupported by Illustrator)
   - Forbids comma-separated font-family fallback lists (avoids AI silent glyph drops)
   - Enforces minimum font size (default >= 5.5 pt)
2. Dynamic headless Chromium DOM measurement (optional, via playwright-core + Chromium):
   - Auto-discovers playwright-core via PLAYWRIGHT_CORE_PATH, `npm root -g`, or local node_modules
   - Measures rendered getBoundingClientRect() mapped into SVG viewBox coordinates
   - Detects pairwise text/math AABB collisions, `data-parent` container overflows, and canvas clipping
   - Gracefully degrades to static-only with a warning if playwright-core/node is not installed

Exit code 0 if clean, 1 if any error is found.

Usage:
    python3 svg_lint.py --svg assembled.svg
    python3 svg_lint.py --svg assembled.svg --static-only
    python3 svg_lint.py --svg assembled.svg --min-font-pt 6.0 --pad 0.5
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

MIN_FONT_PT_DEFAULT = 5.5

NODE_MEASURE_SCRIPT = r"""
const fs = require('fs');
const pwCorePath = process.argv[1];
const execPath = process.argv[2];
const svgPath = process.argv[3];
const pw = require(pwCorePath);

(async () => {
  const svgRaw = fs.readFileSync(svgPath, 'utf8');
  const launchOpts = { headless: true };
  if (execPath && fs.existsSync(execPath)) {
    launchOpts.executablePath = execPath;
  }
  const browser = await pw.chromium.launch(launchOpts);
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 } });
  await page.setContent(`<!doctype html><html><body style="margin:0;padding:0;background:#fff;">${svgRaw}</body></html>`);
  await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());

  const result = await page.evaluate(() => {
    const svg = document.querySelector('svg');
    if (!svg) return { error: 'No <svg> root element found' };
    const svgRect = svg.getBoundingClientRect();
    const vbAttr = svg.getAttribute('viewBox');
    let vb = [0, 0, svgRect.width, svgRect.height];
    if (vbAttr) {
      vb = vbAttr.trim().split(/[\s,]+/).map(Number);
    }
    const sx = svgRect.width > 0 ? vb[2] / svgRect.width : 1;
    const sy = svgRect.height > 0 ? vb[3] / svgRect.height : 1;

    function toSvgBox(el) {
      const r = el.getBoundingClientRect();
      return {
        x: +(vb[0] + (r.left - svgRect.left) * sx).toFixed(2),
        y: +(vb[1] + (r.top - svgRect.top) * sy).toFixed(2),
        w: +(r.width * sx).toFixed(2),
        h: +(r.height * sy).toFixed(2),
      };
    }

    const texts = [];
    document.querySelectorAll('svg text').forEach((el, idx) => {
      const content = (el.textContent || '').trim();
      if (!content) return;
      const box = toSvgBox(el);
      const cs = window.getComputedStyle(el);
      texts.push({
        id: el.getAttribute('id') || `text_${idx}`,
        text: content.slice(0, 60),
        parent: el.getAttribute('data-parent') || (el.closest('[data-parent]')?.getAttribute('data-parent')) || null,
        noOverlapCheck: el.getAttribute('data-ignore-overlap') === 'true',
        fontFamily: cs.fontFamily,
        fontSizePx: parseFloat(cs.fontSize) || 0,
        box,
      });
    });

    const maths = [];
    document.querySelectorAll('svg [data-role="math"], svg .math-node').forEach((el, idx) => {
      const box = toSvgBox(el);
      if (box.w <= 0 || box.h <= 0) return;
      maths.push({
        id: el.getAttribute('id') || `math_${idx}`,
        parent: el.getAttribute('data-parent') || null,
        box,
      });
    });

    const cards = {};
    document.querySelectorAll('svg [data-role="card"], svg .card-box, svg rect[id]').forEach((el) => {
      const id = el.getAttribute('id');
      if (!id) return;
      cards[id] = toSvgBox(el);
    });

    return { viewBox: vb, texts, maths, cards };
  });

  await browser.close();
  process.stdout.write(JSON.stringify(result));
})();
"""


def discover_playwright_core() -> str:
    """Locate playwright-core across env var, local node_modules, and global npm root."""
    candidates: List[Path] = []
    env_path = os.environ.get("PLAYWRIGHT_CORE_PATH")
    if env_path:
        candidates.append(Path(env_path))

    # Local project node_modules
    cwd = Path.cwd()
    candidates.append(cwd / "node_modules" / "playwright-core")
    candidates.append(cwd / "node_modules" / "@playwright" / "cli" / "node_modules" / "playwright-core")

    # Global npm root
    if shutil.which("npm"):
        try:
            proc = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=5)
            if proc.returncode == 0:
                groot = Path(proc.stdout.strip())
                candidates.append(groot / "playwright-core")
                candidates.append(groot / "playwright" / "node_modules" / "playwright-core")
                candidates.append(groot / "@playwright" / "cli" / "node_modules" / "playwright-core")
        except (OSError, subprocess.SubprocessError):
            pass

    for cand in candidates:
        if cand.exists():
            return str(cand)
    return ""


def find_chromium_binary() -> str:
    """Locate cached Playwright Chromium headless shell across macOS, Linux, and Windows."""
    env_bin = os.environ.get("PLAYWRIGHT_CHROMIUM_PATH", "")
    if env_bin and Path(env_bin).exists():
        return env_bin

    cache_roots = [
        Path.home() / "Library" / "Caches" / "ms-playwright",  # macOS
        Path.home() / ".cache" / "ms-playwright",             # Linux
        Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright",  # Windows
    ]
    rel_patterns = [
        "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell",
        "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell.exe",
        "chromium_headless_shell-*/chrome-linux/headless_shell",
        "chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
        "chromium-*/chrome-linux/chrome",
        "chromium-*/chrome-win/chrome.exe",
    ]
    for root in cache_roots:
        if not root.exists():
            continue
        for rel in rel_patterns:
            matches = sorted(glob.glob(str(root / rel)), reverse=True)
            if matches:
                return matches[0]
    return ""


def run_static_checks(svg_path: Path, min_font_pt: float) -> Tuple[List[Dict], List[Dict]]:
    errors: List[Dict] = []
    warnings: List[Dict] = []

    try:
        svg_path.name.encode("ascii")
    except UnicodeEncodeError:
        errors.append({"rule": "ascii_filename", "msg": f"SVG filename must be pure ASCII: {svg_path.name}"})

    raw = svg_path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append({"rule": "xml_parse", "msg": f"Invalid SVG XML: {exc}"})
        return errors, warnings

    if "viewBox" not in root.attrib:
        errors.append({"rule": "viewbox_required", "msg": "Root <svg> is missing viewBox attribute"})

    for idx, elem in enumerate(root.iter()):
        tag = elem.tag.split("}")[-1]
        eid = elem.attrib.get("id", f"{tag}_{idx}")

        if tag == "foreignObject":
            errors.append({"rule": "no_foreign_object", "id": eid, "msg": "<foreignObject> is unsupported by Illustrator"})

        style = elem.attrib.get("style", "")
        ff = elem.attrib.get("font-family")
        if not ff and "font-family:" in style:
            m = re.search(r"font-family\s*:\s*([^;]+)", style)
            if m:
                ff = m.group(1).strip()
        if ff and "," in ff:
            errors.append(
                {
                    "rule": "single_font_family",
                    "id": eid,
                    "font_family": ff,
                    "msg": "Illustrator silently drops missing glyphs on font-family lists; specify a single installed font.",
                }
            )

        fs = elem.attrib.get("font-size")
        if not fs and "font-size:" in style:
            m = re.search(r"font-size\s*:\s*([0-9.]+)", style)
            if m:
                fs = m.group(1)
        if tag in {"text", "tspan"} and fs:
            m_num = re.match(r"([0-9.]+)", str(fs).strip())
            if m_num:
                val = float(m_num.group(1))
                if val < min_font_pt:
                    errors.append(
                        {
                            "rule": "min_font_size",
                            "id": eid,
                            "font_size": val,
                            "msg": f"Font size {val}pt is below publication minimum {min_font_pt}pt",
                        }
                    )

    return errors, warnings


def boxes_overlap(a: Dict, b: Dict, pad: float = 0.0) -> Tuple[bool, float, float]:
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) + pad
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) + pad
    return (ox > 0 and oy > 0), round(ox, 2), round(oy, 2)


def run_dom_checks(svg_path: Path, pad: float, margin_tol: float) -> Tuple[List[Dict], List[Dict], Dict]:
    errors: List[Dict] = []
    warnings: List[Dict] = []

    if not shutil.which("node"):
        warnings.append({"rule": "dom_skipped", "msg": "Node.js not found on PATH; ran static XML checks only."})
        return errors, warnings, {}

    pw_core = discover_playwright_core()
    if not pw_core:
        warnings.append(
            {
                "rule": "dom_skipped",
                "msg": "playwright-core not found (install via `npm i -g playwright-core` or set PLAYWRIGHT_CORE_PATH); ran static XML checks only.",
            }
        )
        return errors, warnings, {}

    exec_path = find_chromium_binary()
    proc = subprocess.run(
        ["node", "-e", NODE_MEASURE_SCRIPT, pw_core, exec_path, str(svg_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        errors.append({"rule": "dom_runner_failed", "msg": proc.stderr.strip()[:500]})
        return errors, warnings, {}

    data = json.loads(proc.stdout)
    if "error" in data:
        errors.append({"rule": "dom_error", "msg": data["error"]})
        return errors, warnings, data

    vx, vy, vw, vh = data["viewBox"]
    texts = data["texts"]
    maths = data["maths"]
    cards = data["cards"]

    fg_items = []
    for t in texts:
        if not t.get("noOverlapCheck"):
            fg_items.append({"kind": "text", "id": t["id"], "label": t["text"], "parent": t["parent"], "box": t["box"]})
    for m in maths:
        fg_items.append({"kind": "math", "id": m["id"], "label": m["id"], "parent": m["parent"], "box": m["box"]})

    for i in range(len(fg_items)):
        for j in range(i + 1, len(fg_items)):
            a, b = fg_items[i], fg_items[j]
            hit, ox, oy = boxes_overlap(a["box"], b["box"], pad=pad)
            if hit:
                errors.append(
                    {
                        "rule": "label_overlap",
                        "a": a["id"],
                        "b": b["id"],
                        "overlap_pt": [ox, oy],
                        "msg": f"Overlap between [{a['id']}] ('{a['label']}') and [{b['id']}] ('{b['label']}') by ({ox}x{oy}pt)",
                    }
                )

    for item in fg_items:
        pid = item.get("parent")
        if pid and pid in cards:
            pb = cards[pid]
            ib = item["box"]
            if (
                ib["x"] < pb["x"] - margin_tol
                or ib["y"] < pb["y"] - margin_tol
                or ib["x"] + ib["w"] > pb["x"] + pb["w"] + margin_tol
                or ib["y"] + ib["h"] > pb["y"] + pb["h"] + margin_tol
            ):
                errors.append(
                    {
                        "rule": "parent_overflow",
                        "id": item["id"],
                        "parent": pid,
                        "item_box": ib,
                        "parent_box": pb,
                        "msg": f"[{item['id']}] overflows parent card [{pid}]",
                    }
                )

    for item in fg_items:
        b = item["box"]
        if b["x"] < vx - margin_tol or b["y"] < vy - margin_tol or b["x"] + b["w"] > vx + vw + margin_tol or b["y"] + b["h"] > vy + vh + margin_tol:
            errors.append(
                {
                    "rule": "canvas_clip",
                    "id": item["id"],
                    "box": b,
                    "viewBox": data["viewBox"],
                    "msg": f"[{item['id']}] extends outside SVG viewBox",
                }
            )
    for cid, b in cards.items():
        if b["x"] < vx - margin_tol or b["y"] < vy - margin_tol or b["x"] + b["w"] > vx + vw + margin_tol or b["y"] + b["h"] > vy + vh + margin_tol:
            errors.append(
                {
                    "rule": "canvas_clip",
                    "id": cid,
                    "box": b,
                    "viewBox": data["viewBox"],
                    "msg": f"Card [{cid}] extends outside SVG viewBox",
                }
            )

    stats = {
        "viewBox": data["viewBox"],
        "text_count": len(texts),
        "math_count": len(maths),
        "card_count": len(cards),
    }
    return errors, warnings, stats


def main() -> None:
    parser = argparse.ArgumentParser(description="L1 Deterministic SVG geometry & Illustrator compatibility linter.")
    parser.add_argument("--svg", required=True, help="Path to SVG file to audit")
    parser.add_argument("--min-font-pt", type=float, default=MIN_FONT_PT_DEFAULT, help="Minimum allowed font size in pt")
    parser.add_argument("--pad", type=float, default=0.0, help="Extra padding (pt) when checking label overlaps")
    parser.add_argument("--margin-tol", type=float, default=1.0, help="Boundary overflow tolerance in pt")
    parser.add_argument("--static-only", action="store_true", help="Skip headless Chromium DOM measurement")
    args = parser.parse_args()

    svg_path = Path(args.svg).expanduser().resolve()
    s_err, s_warn = run_static_checks(svg_path, min_font_pt=args.min_font_pt)
    if args.static_only:
        d_err, d_warn, stats = [], [], {}
    else:
        d_err, d_warn, stats = run_dom_checks(svg_path, pad=args.pad, margin_tol=args.margin_tol)

    all_errors = s_err + d_err
    all_warnings = s_warn + d_warn
    report = {
        "svg": str(svg_path),
        "passed": len(all_errors) == 0,
        "error_count": len(all_errors),
        "warning_count": len(all_warnings),
        "stats": stats,
        "errors": all_errors,
        "warnings": all_warnings,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
