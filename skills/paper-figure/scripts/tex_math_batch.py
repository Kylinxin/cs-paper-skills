#!/usr/bin/env python3
"""Batch-compile LaTeX math expressions to pure-vector SVG path fragments via TeX Live + dvisvgm.

Supports both native local TeX Live (`latex` + `dvisvgm`) and Docker (`texlive/texlive:latest`)
via `--engine auto|local|docker`, producing font-independent pure-vector paths with globally
namespaced `<defs>` IDs for zero-collision embedding into Adobe Illustrator SVGs.

Usage:
    python3 tex_math_batch.py --spec formulas.json --out math_cache.json --engine auto
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

DEFAULT_DOCKER_IMAGE = "texlive/texlive:latest"
SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"

ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)


def _formula_hash(tex: str, color: str, font_style: str) -> str:
    raw = f"{font_style}|{color}|{tex}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def _build_tex_source(items: List[Tuple[str, str, str]], font_style: str) -> str:
    """Build a multi-page standalone TeX document (1 formula per page)."""
    font_pkg = ""
    if font_style == "times":
        font_pkg = "\\usepackage{newtxtext,newtxmath}\n"
    elif font_style == "stix":
        font_pkg = "\\usepackage{stix2}\n"

    header = (
        "\\documentclass[10pt,dvisvgm]{standalone}\n"
        "\\usepackage{amsmath,amssymb,amsfonts,bm,mathtools}\n"
        "\\usepackage{xcolor}\n"
        f"{font_pkg}"
        "\\newenvironment{formulabox}{}{}\n"
        "\\standaloneenv{formulabox}\n"
        "\\begin{document}\n"
    )
    pages = []
    for _fid, tex, color in items:
        hex_clean = color.lstrip("#").upper()
        if not re.fullmatch(r"[0-9A-F]{6}", hex_clean):
            hex_clean = "111827"
        expr = tex.strip()
        if not (expr.startswith("$") and expr.endswith("$")):
            expr = f"$\\displaystyle {expr}$"
        pages.append(
            f"\\begin{{formulabox}}\\textcolor[HTML]{{{hex_clean}}}{{{expr}}}\\end{{formulabox}}\n"
        )
    return header + "".join(pages) + "\\end{document}\n"


def _namespace_svg_fragment(svg_path: Path, prefix: str) -> Dict:
    """Extract viewBox, defs, and body `<g>` with globally unique IDs."""
    raw = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw)

    vb_str = root.attrib.get("viewBox", "0 0 10 10")
    vb = [float(x) for x in vb_str.strip().split()]
    vx, vy, vw, vh = vb

    id_map: Dict[str, str] = {}
    for elem in root.iter():
        old_id = elem.attrib.get("id")
        if old_id:
            new_id = f"{prefix}_{old_id}"
            id_map[old_id] = new_id
            elem.attrib["id"] = new_id

    for elem in root.iter():
        for attr in ("href", f"{{{XLINK_NS}}}href"):
            val = elem.attrib.get(attr)
            if val and val.startswith("#") and val[1:] in id_map:
                elem.attrib[attr] = f"#{id_map[val[1:]]}"
        for attr in ("clip-path", "fill", "stroke"):
            val = elem.attrib.get(attr)
            if val and "url(#" in val:
                for old_id, new_id in id_map.items():
                    val = val.replace(f"url(#{old_id})", f"url(#{new_id})")
                elem.attrib[attr] = val

    defs_parts: List[str] = []
    body_parts: List[str] = []
    for child in list(root):
        tag_local = child.tag.split("}")[-1]
        xml_str = ET.tostring(child, encoding="unicode")
        xml_str = re.sub(r'\s+xmlns(?::\w+)?="[^"]+"', "", xml_str)
        if tag_local == "defs":
            inner = "".join(
                re.sub(r'\s+xmlns(?::\w+)?="[^"]+"', "", ET.tostring(dc, encoding="unicode"))
                for dc in list(child)
            )
            if inner.strip():
                defs_parts.append(inner)
        else:
            body_parts.append(xml_str)

    return {
        "viewBox": [vx, vy, vw, vh],
        "width_pt": round(vw, 3),
        "height_pt": round(vh, 3),
        "defs": "\n".join(defs_parts),
        "body": "\n".join(body_parts),
    }


def _resolve_engine(engine: str) -> str:
    if engine in ("local", "docker"):
        return engine
    if shutil.which("latex") and shutil.which("dvisvgm"):
        return "local"
    if shutil.which("docker"):
        return "docker"
    raise RuntimeError(
        "Neither local `latex` + `dvisvgm` nor `docker` was found on PATH. "
        "Install TeX Live (e.g. `brew install --cask mactex-no-gui`) or Docker (`texlive/texlive:latest`)."
    )


def compile_formulas(
    spec: Dict[str, object],
    cache_path: Path | None = None,
    default_color: str = "#111827",
    font_style: str = "cm",
    engine: str = "auto",
    docker_image: str = DEFAULT_DOCKER_IMAGE,
) -> Dict[str, Dict]:
    """Compile formulas to namespaced SVG fragments with hash-based caching."""
    existing: Dict[str, Dict] = {}
    if cache_path and cache_path.exists():
        try:
            existing = json.loads(cache_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}

    to_compile: List[Tuple[str, str, str]] = []
    normalized: List[Tuple[str, str, str, str]] = []
    for fid, entry in spec.items():
        if isinstance(entry, str):
            tex, color = entry, default_color
        else:
            tex = entry["tex"]
            color = entry.get("color", default_color)
        h = _formula_hash(tex, color, font_style)
        normalized.append((fid, tex, color, h))
        cached = existing.get(fid)
        if not (cached and cached.get("hash") == h and cached.get("body")):
            to_compile.append((fid, tex, color))

    out: Dict[str, Dict] = {}
    for fid, tex, color, h in normalized:
        if fid in existing and existing[fid].get("hash") == h:
            out[fid] = existing[fid]

    if to_compile:
        chosen = _resolve_engine(engine)
        with tempfile.TemporaryDirectory(prefix="tex_math_") as tmp:
            tmp_dir = Path(tmp)
            tex_file = tmp_dir / "formulas.tex"
            tex_file.write_text(_build_tex_source(to_compile, font_style=font_style), encoding="utf-8")

            shell_cmd = (
                "latex -interaction=nonstopmode -halt-on-error formulas.tex >/dev/null 2>&1 "
                "&& dvisvgm --no-fonts --exact-bbox --verbosity=0 --page=1- formulas.dvi -o math_%p.svg"
            )
            if chosen == "local":
                proc = subprocess.run(["sh", "-c", shell_cmd], cwd=str(tmp_dir), capture_output=True, text=True)
            else:
                cmd = [
                    "docker", "run", "--rm",
                    "-v", f"{tmp_dir}:/work",
                    "-w", "/work",
                    docker_image,
                    "sh", "-c", shell_cmd,
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True)

            if proc.returncode != 0:
                log_path = tmp_dir / "formulas.log"
                tail = log_path.read_text(encoding="utf-8", errors="ignore")[-1500:] if log_path.exists() else ""
                raise RuntimeError(
                    f"TeX compilation ({chosen}) failed (exit {proc.returncode}):\n"
                    f"STDERR: {proc.stderr}\nTEX LOG TAIL:\n{tail}"
                )

            svg_files = sorted(tmp_dir.glob("math_*.svg"), key=lambda p: int(re.findall(r"\d+", p.stem)[-1]))
            if len(svg_files) != len(to_compile):
                raise RuntimeError(f"Expected {len(to_compile)} formula SVGs, got {len(svg_files)}")

            for (fid, tex, color), svg_p in zip(to_compile, svg_files):
                h = _formula_hash(tex, color, font_style)
                prefix = f"m_{re.sub(r'[^a-zA-Z0-9_]', '_', fid)}"
                frag = _namespace_svg_fragment(svg_p, prefix=prefix)
                out[fid] = {
                    "id": fid,
                    "tex": tex,
                    "color": color,
                    "font_style": font_style,
                    "hash": h,
                    **frag,
                }

    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


def embed_math_group(
    entry: Dict,
    x: float,
    y: float,
    scale: float = 1.0,
    anchor: str = "center",
    group_id: str | None = None,
    parent_card_id: str | None = None,
) -> Tuple[str, str]:
    """Return (defs_str, <g> placement string) placing a compiled formula cleanly at (x, y)."""
    vx, vy, vw, vh = entry["viewBox"]
    sw, sh = vw * scale, vh * scale
    if anchor == "center":
        tx = x - sw / 2.0 - vx * scale
        ty = y - sh / 2.0 - vy * scale
    elif anchor == "left-center":
        tx = x - vx * scale
        ty = y - sh / 2.0 - vy * scale
    elif anchor == "right-center":
        tx = x - sw - vx * scale
        ty = y - sh / 2.0 - vy * scale
    else:
        tx = x - vx * scale
        ty = y - vy * scale

    gid = group_id or f"math_{entry['id']}"
    parent_attr = f' data-parent="{parent_card_id}"' if parent_card_id else ""
    group_xml = (
        f'<g id="{gid}" class="math-node" data-role="math"{parent_attr} '
        f'transform="translate({tx:.3f},{ty:.3f}) scale({scale:.4f})">\n'
        f'{entry["body"]}\n'
        f"</g>"
    )
    return entry["defs"], group_xml


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch-compile LaTeX formulas into pure-vector SVG fragments.")
    parser.add_argument("--spec", required=True, help="JSON file mapping {id: tex_str or {tex, color}}")
    parser.add_argument("--out", required=True, help="Output math cache JSON path")
    parser.add_argument("--color", default="#111827", help="Default hex color (default: #111827)")
    parser.add_argument("--font-style", choices=["cm", "times", "stix"], default="cm", help="Math font family")
    parser.add_argument("--engine", choices=["auto", "local", "docker"], default="auto", help="Compilation engine")
    parser.add_argument("--docker-image", default=DEFAULT_DOCKER_IMAGE, help="Docker image when engine=docker")
    args = parser.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out = compile_formulas(
        spec,
        cache_path=Path(args.out),
        default_color=args.color,
        font_style=args.font_style,
        engine=args.engine,
        docker_image=args.docker_image,
    )
    summary = {k: {"width_pt": v["width_pt"], "height_pt": v["height_pt"]} for k, v in out.items()}
    print(json.dumps({"compiled_count": len(out), "formulas": summary}, indent=2))


if __name__ == "__main__":
    main()
