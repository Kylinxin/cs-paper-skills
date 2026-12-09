#!/usr/bin/env python3
"""
Prose-Table-Artifact Numeric Consistency & Bold-Best Checker for LaTeX Papers.

Detects numeric drift before submission:
1. Table bold-best validation: checks whether \\textbf{...} marks the true column
   optimum (auto-detecting lower-is-better columns such as loss, error, latency, FPR).
2. Prose-to-Table / Artifact consistency: extracts metric numbers cited in prose
   and verifies that they appear in at least one LaTeX table or JSON/CSV result file.

Pure Python standard library.

Usage:
    python3 check_numbers.py main.tex
    python3 check_numbers.py main.tex --results-dir ./results --tol 0.015 --json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

LOWER_IS_BETTER = (
    "loss", "error", "mae", "rmse", "mse", "fpr", "fnr", "asr", "latency",
    "time", "ms", "sec", "runtime", "memory", "mb", "gb", "params", "flops", "overhead", "cost",
)

METRIC_CONTEXT_RE = re.compile(
    r"(?:PR-AUC|ROC-AUC|AUROC|AUPRC|F1(?:-score)?|Recall|Precision|Accuracy|AUC|ASR|FPR|MAE|RMSE|MRR|NDCG)"
    r"[^.;\n]{0,45}?(\d+\.\d+%?)",
    re.IGNORECASE,
)
BOLD_NUM_RE = re.compile(r"\\textbf\{[^}]*?(-?\d+(?:\.\d+)?)[^}]*\}")
PLAIN_NUM_RE = re.compile(r"(-?\d+(?:\.\d+)?)")
INCLUDE_RE = re.compile(r"\\(?:input|include)\{([^}]+)\}")


def assemble_tex(entry: Path, root: Path | None = None, seen: set[Path] | None = None) -> str:
    resolved = entry.resolve()
    root_dir = (root or resolved.parent).resolve()
    visited = seen if seen is not None else set()
    if resolved in visited:
        return ""
    visited.add(resolved)
    out = []
    for raw in resolved.read_text(encoding="utf-8", errors="ignore").splitlines():
        clean = re.sub(r"(?<!\\)%.*$", "", raw)
        m = INCLUDE_RE.search(clean)
        if m:
            inc = m.group(1).strip()
            cand = root_dir / (inc if inc.endswith(".tex") else f"{inc}.tex")
            if cand.exists() and cand.resolve().is_relative_to(root_dir):
                out.append(assemble_tex(cand, root_dir, visited))
                continue
        out.append(clean)
    return "\n".join(out)


def extract_tables(content: str) -> list[dict]:
    tables: list[dict] = []
    for idx, m in enumerate(re.finditer(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", content, re.DOTALL), 1):
        block = m.group(1)
        start_line = content[: m.start()].count("\n") + 1
        label_m = re.search(r"\\label\{([^}]+)\}", block)
        tab_m = re.search(r"\\begin\{tabular\*?\}.*?\n(.*?)\\end\{tabular\*?\}", block, re.DOTALL)
        if not tab_m:
            continue
        rows: list[list[str]] = []
        for rr in re.split(r"\\\\", tab_m.group(1)):
            cleaned = re.sub(r"\\(?:toprule|midrule|bottomrule|hline|cline\{[^}]*\}|cmidrule(?:\([^)]*\))?\{[^}]*\})", "", rr).strip()
            if cleaned and "&" in cleaned:
                rows.append([c.strip() for c in cleaned.split("&")])

        nums: set[float] = set()
        for r in rows:
            for c in r:
                for nm in PLAIN_NUM_RE.finditer(re.sub(r"\\pm\s*\d+(?:\.\d+)?", "", c)):
                    val = float(nm.group(1))
                    nums.add(val)
                    if 0.0 < val <= 1.0:
                        nums.add(round(val * 100.0, 4))
                    elif 1.0 < val <= 100.0:
                        nums.add(round(val / 100.0, 6))
        tables.append({"label": label_m.group(1) if label_m else f"table_{idx}", "line": start_line, "rows": rows, "numbers": nums})
    return tables


def check_bold_best(tables: list[dict]) -> list[dict]:
    findings: list[dict] = []
    for tab in tables:
        rows = tab["rows"]
        if len(rows) < 2:
            continue
        header, data_rows = rows[0], rows[1:]
        max_cols = max(len(r) for r in data_rows)
        for col in range(1, max_cols):
            col_name = header[col] if col < len(header) else f"col_{col}"
            lower_better = any(h in col_name.lower() for h in LOWER_IS_BETTER)
            vals: list[tuple[float, bool, str]] = []
            for r in data_rows:
                if col >= len(r) or "\\multicolumn" in r[col]:
                    continue
                cell = r[col]
                is_bold = bool(BOLD_NUM_RE.search(cell))
                primary = re.sub(r"\\textbf\{|\\underline\{|\$|\{|\}|%", "", re.split(r"\\pm|\+/-", cell)[0])
                m = PLAIN_NUM_RE.search(primary)
                if m:
                    vals.append((float(m.group(1)), is_bold, r[0][:30]))
            bolded = [x for x in vals if x[1]]
            if not bolded or len(vals) < 2:
                continue
            best = min(x[0] for x in vals) if lower_better else max(x[0] for x in vals)
            for val, _, row_name in bolded:
                if abs(val - best) > 1e-6:
                    direction = "lowest" if lower_better else "highest"
                    findings.append(
                        {
                            "type": "BOLD_NOT_BEST",
                            "line": tab["line"],
                            "location": f"{tab['label']} / '{re.sub(r'\\s+', ' ', col_name)[:28]}'",
                            "message": f"Row '{row_name}' bolds {val}, but column {direction} value is {best}.",
                        }
                    )
    return findings


def load_artifacts(results_dir: Path | None) -> set[float]:
    nums: set[float] = set()
    if not results_dir or not results_dir.exists():
        return nums

    def _add(obj):
        if isinstance(obj, bool):
            return
        if isinstance(obj, (int, float)):
            v = float(obj)
            nums.add(v)
            if 0.0 < v <= 1.0:
                nums.add(round(v * 100.0, 4))
            elif 1.0 < v <= 100.0:
                nums.add(round(v / 100.0, 6))
        elif isinstance(obj, dict):
            for v in obj.values():
                _add(v)
        elif isinstance(obj, list):
            for x in obj:
                _add(x)

    for p in results_dir.rglob("*.json"):
        try:
            _add(json.loads(p.read_text(encoding="utf-8", errors="ignore")))
        except Exception:
            pass
    for p in results_dir.rglob("*.csv"):
        try:
            with p.open(encoding="utf-8", errors="ignore") as f:
                for row in csv.reader(f):
                    for cell in row:
                        try:
                            _add(float(cell))
                        except ValueError:
                            pass
        except Exception:
            pass
    return nums


def check_prose_metrics(content: str, pool: set[float], tol: float) -> list[dict]:
    if not pool:
        return []
    findings: list[dict] = []
    in_table = False
    for lineno, line in enumerate(content.splitlines(), 1):
        if re.search(r"\\begin\{table\*?\}", line):
            in_table = True
        if in_table:
            if re.search(r"\\end\{table\*?\}", line):
                in_table = False
            continue
        for m in METRIC_CONTEXT_RE.finditer(line):
            raw = m.group(1)
            is_pct = raw.endswith("%")
            val = float(raw.rstrip("%"))
            if not is_pct and val in (0.001, 0.01, 0.05, 0.1, 0.5, 1.0):
                continue
            matched = any(abs(val - r) <= tol or abs(val - round(r, 2)) <= tol or abs(val - round(r, 1)) <= tol for r in pool)
            if not matched:
                findings.append(
                    {
                        "type": "UNMATCHED_PROSE_METRIC",
                        "line": lineno,
                        "location": f"Line {lineno}",
                        "message": f"Metric '{raw}' in prose ('{m.group(0).strip()[:65]}') not found in any table or result artifact (tol={tol}).",
                    }
                )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Check prose-table-artifact numeric consistency and bold-best cells")
    parser.add_argument("file", type=Path, help="Main LaTeX file")
    parser.add_argument("--results-dir", type=Path, default=None, help="Optional JSON/CSV results directory")
    parser.add_argument("--tol", type=float, default=0.015, help="Numeric match tolerance (default: 0.015)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
        return 1

    content = assemble_tex(args.file)
    tables = extract_tables(content)
    table_nums = set().union(*(t["numbers"] for t in tables)) if tables else set()
    artifact_nums = load_artifacts(args.results_dir)
    pool = table_nums | artifact_nums

    findings = check_bold_best(tables) + check_prose_metrics(content, pool, args.tol)

    if args.json:
        print(json.dumps({"file": str(args.file), "tables": len(tables), "findings": findings}, indent=2))
    else:
        print(f"Numeric Consistency Check: {args.file} (tables={len(tables)}, ref_tokens={len(pool)})")
        print("-" * 68)
        if not findings:
            print("[PASS] No numeric drift or bold-best mismatches detected.")
        else:
            for f in findings:
                print(f"% NUMBERS (Line {f['line']}) [{f['type']}] ({f['location']}): {f['message']}")
        print("-" * 68)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
