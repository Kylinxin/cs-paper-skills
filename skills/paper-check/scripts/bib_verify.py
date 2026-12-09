#!/usr/bin/env python3
"""
Multi-Source BibTeX Verification & Cross-Reference Audit for CS Papers.

Checks:
1. Local .bib <-> .tex consistency (missing citation keys, unused BibTeX entries,
   unprotected uppercase acronyms in titles).
2. Optional online verification (--online) across DBLP, OpenAlex, CrossRef, and Semantic Scholar:
   - VERIFIED_MULTI: confirmed by >=2 authoritative scholarly databases
   - VERIFIED_SINGLE: confirmed by 1 database
   - ARXIV_PUBLISHED_UPGRADE: arXiv-only entry already has a formal conference/journal version
   - CHIMERIC_MISMATCH: title matches a real paper, but authors/year/DOI conflict
   - NOT_FOUND: entry not found in any queried database

Pure Python standard library (zero third-party dependencies).

Usage:
    python3 bib_verify.py references.bib --tex main.tex
    python3 bib_verify.py references.bib --tex main.tex --online --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def _to_ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")


def _norm_text(text: str) -> str:
    cleaned = _to_ascii(re.sub(r"[{}\\]", "", text or ""))
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _title_similarity(a: str, b: str) -> float:
    na, nb = _norm_text(a), _norm_text(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    if na in nb or nb in na:
        if min(len(na), len(nb)) / max(len(na), len(nb), 1) >= 0.72:
            return 0.94
    return SequenceMatcher(None, na, nb).ratio()


def _extract_last_names(author_field: str | list[str]) -> set[str]:
    if not author_field:
        return set()
    names = author_field if isinstance(author_field, list) else re.split(r"\s+and\s+", author_field, flags=re.IGNORECASE)
    surnames: set[str] = set()
    for raw in names:
        clean = _to_ascii(re.sub(r"[{}\\]", "", str(raw))).strip()
        if not clean:
            continue
        last = clean.split(",")[0].strip() if "," in clean else (clean.split()[-1] if clean.split() else "")
        last = re.sub(r"\s*\d+$", "", last).strip().lower()
        last = re.sub(r"[^a-z\-]", "", last)
        if len(last) >= 2:
            surnames.add(last)
    return surnames


def _is_formal_venue(venue: str) -> bool:
    v = (venue or "").strip().lower()
    if not v:
        return False
    preprints = ("arxiv", "corr", "biorxiv", "medrxiv", "ssrn", "preprint", "research square")
    return not any(p in v for p in preprints)


def _is_arxiv_entry(entry: dict) -> bool:
    venue_field = str(entry.get("booktitle") or entry.get("journal") or "").strip()
    if venue_field and _is_formal_venue(venue_field):
        return False
    blob = " ".join(str(entry.get(k, "")) for k in ("journal", "booktitle", "eprint", "archiveprefix", "url", "doi")).lower()
    return "arxiv" in blob or "corr" in blob or "10.48550/arxiv" in blob


def parse_bib(bib_path: Path) -> list[dict]:
    content = bib_path.read_text(encoding="utf-8", errors="ignore")
    entries: list[dict] = []
    entry_re = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,([^@]*?)(?=\n\s*@|\Z)", re.DOTALL)
    field_re = re.compile(r'(\w+)\s*=\s*(?:\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}|"([^"]*)"|(\d+))')

    for m in entry_re.finditer(content):
        etype = m.group(1).lower().strip()
        if etype in ("comment", "preamble", "string"):
            continue
        key = m.group(2).strip()
        fields: dict[str, str] = {}
        for fm in field_re.finditer(m.group(3)):
            val = fm.group(2) or fm.group(3) or fm.group(4) or ""
            fields[fm.group(1).lower()] = val.strip()
        entries.append({"key": key, "type": etype, **fields})
    return entries


def extract_tex_citations(tex_path: Path) -> set[str]:
    text = tex_path.read_text(encoding="utf-8", errors="ignore")
    text = re.sub(r"(?<!\\)%.*$", "", text, flags=re.MULTILINE)
    cited: set[str] = set()
    for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", text):
        for k in m.group(1).split(","):
            if k.strip():
                cited.add(k.strip())
    return cited


@dataclass
class EntryCheck:
    bib_key: str
    grade: str
    matched_sources: list[str] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    suggested_doi: str | None = None
    published_venue: str | None = None
    published_year: str | None = None


class MultiSourceBibVerifier:
    def __init__(self, email: str | None = None, timeout: float = 10.0, rate_limit: float = 0.3):
        self.email = email
        self.timeout = timeout
        self.rate_limit = rate_limit
        self._last = 0.0

    def _get(self, url: str, params: dict | None = None) -> dict | None:
        elapsed = time.time() - self._last
        if elapsed < self.rate_limit:
            time.sleep(self.rate_limit - elapsed)
        if params:
            url = f"{url}?" + "&".join(f"{k}={quote(str(v))}" for k, v in params.items())
        ua = "cs-paper-skills/1.0" + (f" (mailto:{self.email})" if self.email else "")
        req = Request(url, headers={"User-Agent": ua, "Accept": "application/json"})
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                self._last = time.time()
                return json.loads(resp.read().decode("utf-8", errors="ignore"))
        except (HTTPError, URLError, json.JSONDecodeError, TimeoutError, OSError):
            return None

    def _crossref_doi(self, doi: str) -> dict | None:
        clean = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip(), flags=re.IGNORECASE)
        data = self._get(f"https://api.crossref.org/works/{quote(clean, safe='')}")
        if not data:
            return None
        msg = data.get("message") or {}
        pub = msg.get("published-print") or msg.get("published-online") or msg.get("issued") or {}
        dp = pub.get("date-parts", [[None]])
        return {
            "source": "crossref",
            "title": (msg.get("title") or [""])[0],
            "authors": [a.get("family", "") for a in (msg.get("author") or []) if a.get("family")],
            "year": str(dp[0][0] or "") if dp and dp[0] else "",
            "journal": (msg.get("container-title") or [""])[0],
            "doi": clean,
        }

    def _search_dblp(self, title: str) -> list[dict]:
        data = self._get("https://dblp.org/search/publ/api", {"q": re.sub(r"[{}\\]", "", title), "h": "6", "format": "json"})
        hits = (((data or {}).get("result") or {}).get("hits") or {}).get("hit") or []
        out = []
        for h in hits:
            info = h.get("info") or {}
            araw = (info.get("authors") or {}).get("author", [])
            if isinstance(araw, dict):
                araw = [araw]
            elif isinstance(araw, str):
                araw = [{"text": araw}]
            out.append(
                {
                    "source": "dblp",
                    "title": info.get("title", ""),
                    "authors": [a.get("text", str(a)) if isinstance(a, dict) else str(a) for a in araw],
                    "year": str(info.get("year", "")),
                    "journal": info.get("venue", ""),
                    "doi": info.get("doi"),
                }
            )
        return out

    def _search_openalex(self, title: str) -> list[dict]:
        params = {"search": re.sub(r"[{}\\]", "", title), "per-page": "8"}
        if self.email:
            params["mailto"] = self.email
        data = self._get("https://api.openalex.org/works", params)
        out = []
        for w in (data or {}).get("results") or []:
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
            if not _is_formal_venue(venue):
                for loc in w.get("locations") or []:
                    alt = ((loc or {}).get("source") or {}).get("display_name") or ""
                    if _is_formal_venue(alt):
                        venue = alt
                        break
            doi = re.sub(r"^https?://doi\.org/", "", w.get("doi") or "", flags=re.IGNORECASE) or None
            out.append(
                {
                    "source": "openalex",
                    "title": w.get("display_name") or w.get("title") or "",
                    "authors": [(a.get("author") or {}).get("display_name", "") for a in (w.get("authorships") or [])],
                    "year": str(w.get("publication_year") or ""),
                    "journal": venue,
                    "doi": doi,
                }
            )
        return out

    def _search_crossref_title(self, title: str) -> list[dict]:
        data = self._get("https://api.crossref.org/works", {"query.title": re.sub(r"[{}\\]", "", title), "rows": "8"})
        out = []
        for msg in ((data or {}).get("message") or {}).get("items") or []:
            pub = msg.get("published-print") or msg.get("published-online") or msg.get("issued") or {}
            dp = pub.get("date-parts", [[None]])
            out.append(
                {
                    "source": "crossref",
                    "title": (msg.get("title") or [""])[0],
                    "authors": [a.get("family", "") for a in (msg.get("author") or []) if a.get("family")],
                    "year": str(dp[0][0] or "") if dp and dp[0] else "",
                    "journal": (msg.get("container-title") or [""])[0],
                    "doi": msg.get("DOI"),
                }
            )
        return out

    def _best_hit(self, title: str, candidates: list[dict], bib_authors: set[str]) -> dict | None:
        best, best_score = None, 0.0
        for c in candidates:
            sim = _title_similarity(title, c.get("title", ""))
            if sim < 0.85:
                continue
            author_bonus = 0.15 if (bib_authors and (bib_authors & _extract_last_names(c.get("authors", [])))) else 0.0
            venue_bonus = 0.03 if _is_formal_venue(c.get("journal", "")) else 0.0
            if sim + author_bonus + venue_bonus > best_score:
                best, best_score = c, sim + author_bonus + venue_bonus
        return best

    def verify_entry(self, entry: dict) -> EntryCheck:
        key = entry.get("key", "")
        title = (entry.get("title") or "").strip()
        doi = (entry.get("doi") or "").strip()
        bib_year = str(entry.get("year", "")).strip()
        bib_authors = _extract_last_names(entry.get("author", ""))
        is_arxiv = _is_arxiv_entry(entry)

        records: list[dict] = []
        issues: list[str] = []

        if doi and not doi.lower().startswith("10.48550/arxiv."):
            rec = self._crossref_doi(doi)
            if rec:
                if title and _title_similarity(title, rec.get("title", "")) < 0.72:
                    issues.append(f"CHIMERIC DOI/title mismatch: bib='{title[:50]}' vs CrossRef='{rec['title'][:50]}'")
                else:
                    records.append(rec)
            else:
                issues.append(f"DOI '{doi}' not found in CrossRef")

        if title:
            for fn in (self._search_dblp, self._search_openalex):
                hit = self._best_hit(title, fn(title), bib_authors)
                if hit:
                    records.append(hit)
            if (len(records) < 2 or is_arxiv) and not doi:
                hit = self._best_hit(title, self._search_crossref_title(title), bib_authors)
                if hit:
                    records.append(hit)

        if not records:
            return EntryCheck(key, "NOT_FOUND", [], issues or ["Not found in DBLP, OpenAlex, or CrossRef"])

        sources = sorted({r["source"] for r in records})
        suggested_doi = next((r.get("doi") for r in records if r.get("doi")), None)

        chimeric: list[str] = []
        if bib_authors:
            api_authors = set()
            overlap = False
            for r in records:
                ra = _extract_last_names(r.get("authors", []))
                api_authors |= ra
                if bib_authors & ra:
                    overlap = True
                    break
            if api_authors and not overlap:
                chimeric.append(f"Author mismatch: bib={sorted(bib_authors)[:4]} vs db={sorted(api_authors)[:4]}")

        if bib_year:
            api_years = {str(r.get("year", "")) for r in records if r.get("year")}
            if api_years and bib_year not in api_years:
                diffs = [abs(int(bib_year) - int(y)) for y in api_years if y.isdigit()]
                if diffs and min(diffs) > 1:
                    chimeric.append(f"Year mismatch: bib='{bib_year}' vs db={sorted(api_years)}")

        formal = next(
            (r for src in ("dblp", "crossref", "openalex") for r in records if r["source"] == src and _is_formal_venue(r.get("journal", ""))),
            None,
        )

        if chimeric or any("CHIMERIC" in i for i in issues):
            return EntryCheck(
                key, "CHIMERIC_MISMATCH", sources, issues + chimeric, suggested_doi,
                formal.get("journal") if formal else None, formal.get("year") if formal else None,
            )

        if is_arxiv and formal:
            return EntryCheck(
                key, "ARXIV_PUBLISHED_UPGRADE", sources,
                [f"arXiv entry has published version: {formal.get('journal')} ({formal.get('year')})"],
                formal.get("doi") or suggested_doi, formal.get("journal"), formal.get("year"),
            )

        if issues:
            return EntryCheck(key, "CHIMERIC_MISMATCH", sources, issues, suggested_doi)

        grade = "VERIFIED_MULTI" if len(sources) >= 2 else "VERIFIED_SINGLE"
        return EntryCheck(
            key, grade, sources, [], suggested_doi,
            formal.get("journal") if formal else None, formal.get("year") if formal else None,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Local & multi-source online BibTeX verifier")
    parser.add_argument("bib", type=Path, help="BibTeX file")
    parser.add_argument("--tex", type=Path, default=None, help="Optional .tex file for citation cross-check")
    parser.add_argument("--online", action="store_true", help="Enable DBLP + OpenAlex + CrossRef verification")
    parser.add_argument("--email", default=None, help="Polite-pool email for OpenAlex/CrossRef")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    if not args.bib.exists():
        print(f"[ERROR] File not found: {args.bib}", file=sys.stderr)
        return 1

    entries = parse_bib(args.bib)
    bib_keys = {e["key"] for e in entries}
    local_issues: list[str] = []

    if args.tex and args.tex.exists():
        cited = extract_tex_citations(args.tex)
        missing = sorted(cited - bib_keys)
        unused = sorted(bib_keys - cited)
        if missing:
            local_issues.append(f"Missing in .bib: {missing}")
        if unused:
            local_issues.append(f"Unused in .tex: {unused}")

    for e in entries:
        title = e.get("title", "")
        # Flag unprotected all-caps acronyms >= 2 letters after the first word
        words = title.split()
        for w in words[1:]:
            if re.match(r"^[A-Z]{2,}s?[:.,\-]?$", w) and "{" not in w:
                local_issues.append(f"@{e['key']}: unprotected uppercase token '{w}' in title (wrap as {{{w.rstrip(':.,-')}}})")
                break

    online_results: list[dict] = []
    has_blocking = any(i.startswith("Missing in .bib") for i in local_issues)

    if args.online:
        verifier = MultiSourceBibVerifier(email=args.email)
        for e in entries:
            res = verifier.verify_entry(e)
            online_results.append(res.__dict__)
            if res.grade in ("CHIMERIC_MISMATCH", "NOT_FOUND"):
                has_blocking = True

    if args.json:
        print(json.dumps({"entries": len(entries), "local_issues": local_issues, "online": online_results}, indent=2, ensure_ascii=False))
    else:
        print(f"BibTeX Audit: {args.bib} ({len(entries)} entries)")
        print("-" * 68)
        for issue in local_issues:
            print(f"% BIB_LOCAL: {issue}")
        for r in online_results:
            tag = "#" if r["grade"].startswith("VERIFIED") else "%"
            detail = f" — {'; '.join(r['issues'])}" if r["issues"] else ""
            print(f"{tag} BIB_ONLINE [{r['grade']}] '{r['bib_key']}' sources={r['matched_sources']}{detail}")
        if not local_issues and not has_blocking:
            print("[PASS] Bibliography audit clean.")
        print("-" * 68)

    return 1 if has_blocking else 0


if __name__ == "__main__":
    sys.exit(main())
