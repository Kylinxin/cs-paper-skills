#!/usr/bin/env python3
"""
Deterministic De-AI & Academic Prose Hygiene Checker for LaTeX Manuscripts.

Scans .tex files (recursively resolving local \\input / \\include within the project root)
without touching math environments, comments, \\cite{}, \\ref{}, or \\label{} anchors.

Checks six orthogonal dimensions (D1-D6):
  D1: Sentence-length uniformity (low burstiness)
  D2: Template openers, repeated paragraph openings, Unicode/excess em-dashes
  D3: Vague quantifiers & boilerplate filler
  D4: Connector overuse (furthermore, moreover, notably, ...)
  D5: Overclaiming & overconfident wording
  D6: Structural AI tells (negative parallelism "not X, but Y", participial tails,
      promotional puffery, forced generic triads)

Usage:
    python3 deai_check.py main.tex
    python3 deai_check.py main.tex --strict --json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

INCLUDE_RE = re.compile(r"\\(?:input|include)\{([^}]+)\}")
SECTION_RE = re.compile(r"\\(?:section|subsection)\*?\{([^}]+)\}")

RULES: list[tuple[str, str, str, str, bool]] = [
    # (dim, category, regex, advice, strict_only)
    (
        "D6",
        "negative_parallelism",
        r"\bnot\s+(?:just|only|merely|simply)\b[^.;\n]{1,100}?\bbut\b",
        "Eliminate 'not just/only X, but Y' framing; state the mechanism or claim directly.",
        False,
    ),
    (
        "D6",
        "negative_parallelism",
        r"\b(?:is|are|was|were|does|do|did)\s+not\b[^.;\n]{2,90}?,\s*but\b",
        "Eliminate 'is not X, but Y' contrast framing; state the positive design choice directly.",
        False,
    ),
    (
        "D6",
        "negative_parallelism",
        r"\bnot\s+[A-Za-z0-9\-]+(?:\s+[A-Za-z0-9\-]+){0,6},\s*(?:but|rather)\b",
        "Remove negative-parallel framing; replace with a direct technical statement.",
        True,
    ),
    (
        "D6",
        "negative_parallelism",
        r"\bnot\s+[^.;\n]{2,80}?;\s*rather,\b",
        "Remove 'not X; rather, Y' framing; lead with the actual contribution.",
        False,
    ),
    (
        "D6",
        "participial_tail",
        r"(?:,|---|—)\s*(?:thereby|thus|consequently|ultimately)?\s*(?:highlighting|underscoring|demonstrating|ensuring|enabling|showcasing|fostering|bridging|paving|reflecting|illustrating)\b",
        "Cut the trailing participial clause or split it into an evidence-backed sentence.",
        False,
    ),
    (
        "D6",
        "ai_puffery",
        r"\b(?:pivotal|testament|tapestry|delve|delves|delving|underscore|underscores|showcase|showcases|foster|fosters|intricate|realm|nuanced|holistic|seamless|seamlessly|groundbreaking|cutting-edge|paramount|indispensable|burgeoning|myriad|game-chang(?:er|ing))\b",
        "Replace promotional AI puffery with plain, precise CS/engineering terminology.",
        False,
    ),
    (
        "D6",
        "empty_triad",
        r"\b(?:accuracy|efficiency|scalability|robustness|interpretability|generalizability|flexibility|reliability|usability|security|effectiveness|adaptability),\s+(?:accuracy|efficiency|scalability|robustness|interpretability|generalizability|flexibility|reliability|usability|security|effectiveness|adaptability),?\s+and\s+(?:accuracy|efficiency|scalability|robustness|interpretability|generalizability|flexibility|reliability|usability|security|effectiveness|adaptability)\b",
        "Replace the generic three-noun triad with the exact measured properties and results.",
        False,
    ),
    (
        "D5",
        "overclaim",
        r"\b(?:for the first time|unprecedented|universally|in all cases|in every case|will revolutionize|obviously|undoubtedly|certainly|always|never)\b",
        "Calibrate claim strength to the evidence rung; replace absolute wording with scoped conditions.",
        False,
    ),
    (
        "D3",
        "vague_quantifier",
        r"\b(?:many studies|numerous experiments?|various methods?|several approaches?|a large number of|significant improvement|comprehensive analysis)\b",
        "Replace vague quantifiers with concrete counts, citations, or measured deltas.",
        False,
    ),
    (
        "D2",
        "throat_clearing",
        r"^(?:In order to better|It is worth (?:noting|mentioning) that|It should be noted that|With the rapid development of|In recent years,)",
        "Cut leading boilerplate and start directly with the technical problem or claim.",
        False,
    ),
    (
        "D2",
        "unicode_dash",
        r"[—–]",
        "Replace raw Unicode em/en-dash with ASCII '---'/'--' or parentheses for pdflatex safety.",
        False,
    ),
]

CONNECTORS = ("furthermore", "moreover", "notably", "additionally", "consequently", "nonetheless")


def load_tex_lines(entry_file: Path, root: Path | None = None, seen: set[Path] | None = None) -> list[tuple[str, int, str]]:
    """Load LaTeX file and resolve local \\input/\\include within project root."""
    resolved = entry_file.resolve()
    root_dir = (root or resolved.parent).resolve()
    visited = seen if seen is not None else set()
    if resolved in visited:
        return []
    visited.add(resolved)

    rows: list[tuple[str, int, str]] = []
    rel_name = str(resolved.relative_to(root_dir)) if resolved.is_relative_to(root_dir) else resolved.name
    for idx, raw in enumerate(resolved.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        clean = re.sub(r"(?<!\\)%.*$", "", raw)
        m = INCLUDE_RE.search(clean)
        if m:
            inc = m.group(1).strip()
            cand = root_dir / (inc if inc.endswith(".tex") else f"{inc}.tex")
            if cand.exists() and cand.resolve().is_relative_to(root_dir):
                rows.extend(load_tex_lines(cand, root_dir, visited))
                continue
        rows.append((rel_name, idx, clean))
    return rows


def strip_latex_markup(line: str) -> str:
    """Remove math spans and commands while preserving readable prose."""
    s = re.sub(r"\$\$.*?\$\$", " ", line)
    s = re.sub(r"\$[^$]*\$", " ", s)
    s = re.sub(r"\\(?:cite|ref|eqref|label|url|href|includegraphics|usepackage|documentclass|bibliographystyle|bibliography)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", s)
    s = re.sub(r"\\IEEEPARstart\{([^}]*)\}\{([^}]*)\}", r"\1\2", s)
    s = re.sub(r"\\(?:textbf|emph|textit|texttt|underline)\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    s = re.sub(r"[{}~]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def analyze_file(tex_file: Path, strict: bool = False) -> dict:
    rows = load_tex_lines(tex_file)
    findings: list[dict] = []

    in_skip_env = False
    skip_envs = ("equation", "align", "gather", "multline", "verbatim", "lstlisting", "tabular", "tikzpicture")
    current_section = "preamble"
    prose_words: list[str] = []
    sentences: list[int] = []
    em_dash_count = 0

    for fname, lineno, raw in rows:
        sec_m = SECTION_RE.search(raw)
        if sec_m:
            current_section = sec_m.group(1).strip()
        if any(f"\\begin{{{e}" in raw for e in skip_envs):
            in_skip_env = True
            continue
        if any(f"\\end{{{e}" in raw for e in skip_envs):
            in_skip_env = False
            continue
        if in_skip_env or not raw.strip():
            continue
        if re.match(r"^\s*\\(?:documentclass|usepackage|title|author|maketitle|begin|end|bibliographystyle|bibliography|caption|label)", raw):
            continue

        em_dash_count += raw.count("---")
        visible = strip_latex_markup(raw)
        if not visible:
            continue

        prose_words.extend(re.findall(r"\b[A-Za-z]+\b", visible.lower()))
        for sent in re.split(r"(?<=[.!?])\s+", visible):
            wc = len(re.findall(r"\b[A-Za-z0-9\-]+\b", sent))
            if wc >= 4:
                sentences.append(wc)

        for dim, cat, pat, advice, strict_only in RULES:
            if strict_only and not strict:
                continue
            target = raw if cat == "unicode_dash" else visible
            for m in re.finditer(pat, target, re.IGNORECASE):
                findings.append(
                    {
                        "file": fname,
                        "line": lineno,
                        "section": current_section,
                        "dimension": dim,
                        "category": cat,
                        "match": m.group(0)[:80],
                        "advice": advice,
                    }
                )

    # D1: Sentence-length variance check (only when >= 6 sentences)
    if len(sentences) >= 6:
        mean_len = sum(sentences) / len(sentences)
        std_len = math.sqrt(sum((x - mean_len) ** 2 for x in sentences) / len(sentences))
        cv = std_len / max(mean_len, 1.0)
        min_cv = 0.28 if strict else 0.22
        if cv < min_cv:
            findings.append(
                {
                    "file": tex_file.name,
                    "line": 1,
                    "section": "document",
                    "dimension": "D1",
                    "category": "sentence_length_uniformity",
                    "match": f"CV={cv:.2f} (mean={mean_len:.1f}w, n={len(sentences)})",
                    "advice": "Sentence lengths are unusually uniform; mix concise and complex sentences.",
                }
            )

    # D2: Em-dash overuse
    max_em = 3 if strict else 5
    if em_dash_count > max_em:
        findings.append(
            {
                "file": tex_file.name,
                "line": 1,
                "section": "document",
                "dimension": "D2",
                "category": "em_dash_overuse",
                "match": f"{em_dash_count} occurrences of '---' (cap={max_em})",
                "advice": "Reduce em-dash frequency; use commas, colons, or separate sentences.",
            }
        )

    # D4: Connector frequency check (per 1k words)
    total_words = max(len(prose_words), 1)
    conn_hits = sum(1 for w in prose_words if w in CONNECTORS)
    conn_rate = (conn_hits / total_words) * 1000.0
    max_rate = 6.0 if strict else 10.0
    if total_words >= 150 and conn_rate > max_rate:
        findings.append(
            {
                "file": tex_file.name,
                "line": 1,
                "section": "document",
                "dimension": "D4",
                "category": "connector_overuse",
                "match": f"{conn_hits} connectors / {total_words} words ({conn_rate:.1f} per 1k)",
                "advice": "Trim additive connectors (furthermore/moreover/notably); connect ideas via logical entailment.",
            }
        )

    return {
        "file": str(tex_file),
        "strict": strict,
        "word_count": len(prose_words),
        "sentence_count": len(sentences),
        "finding_count": len(findings),
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic D1-D6 De-AI prose checker for LaTeX papers")
    parser.add_argument("file", type=Path, help="Main LaTeX file")
    parser.add_argument("--strict", action="store_true", help="Enable strict review thresholds")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
        return 1

    report = analyze_file(args.file, strict=args.strict)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"De-AI Check: {args.file} (words={report['word_count']}, strict={args.strict})")
        print("-" * 68)
        if not report["findings"]:
            print("[PASS] No D1-D6 AI-writing traces detected.")
        else:
            for f in report["findings"]:
                print(
                    f"% DEAI ({f['file']}:{f['line']}) [{f['dimension']}:{f['category']}] "
                    f"({f['section']}): '{f['match']}'"
                )
                print(f"  -> {f['advice']}")
        print("-" * 68)
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
