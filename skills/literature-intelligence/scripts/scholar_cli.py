#!/usr/bin/env python3
"""Zero-dependency Scholarly Literature, Real Macroeconomic/Public Data & BibTeX Engine.

Queries open academic & official empirical data APIs using ONLY Python 3 standard library:
1. OpenAlex, Crossref (+ Retraction Watch), Europe PMC/PubMed, arXiv (real peer-reviewed papers)
2. World Bank Official Empirical Data API (`worldbank` subcommand — 100% free, no API key!
   Fetches real Indonesian & global statistics: GDP, poverty, inflation, internet, education,
   health, CO2, renewable energy, R&D, unemployment — sourced from BPS/UN/IMF/World Bank!)
3. DOI Content Negotiation (`fetch-bib` -> official BibTeX / CSL-JSON)
4. 1:1 Manuscript <-> Bibliography Auditor (`audit-bib`)

Examples:
    python scripts/scholar_cli.py search "machine learning credit scoring" --year-from 2021 --limit 8
    python scripts/scholar_cli.py search "umkm digitalisasi" --indonesia --limit 8
    python scripts/scholar_cli.py worldbank --country IDN --indicator SL.UEM.TOTL.ZS --years 10
    python scripts/scholar_cli.py worldbank --list-indicators
    python scripts/scholar_cli.py verify-doi 10.1038/s41586-021-03819-2
    python scripts/scholar_cli.py fetch-bib 10.1038/s41586-021-03819-2 --out references/references.bib
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

USER_AGENT = "WritieScholarSuite/2.5 (https://github.com/qiuuuz/writie; mailto:scholar-agent@example.org)"

COMMON_WB_INDICATORS: dict[str, str] = {
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "NY.GDP.PCAP.CD": "GDP per capita (current US$)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of total labor force)",
    "SI.POV.NAHC": "Poverty headcount ratio at national poverty lines (% of population, BPS/WB)",
    "SI.POV.GINI": "Gini index (income inequality)",
    "IT.NET.USER.ZS": "Individuals using the Internet (% of population)",
    "SE.TER.ENRR": "School enrollment, tertiary (% gross)",
    "SE.ADT.LITR.ZS": "Literacy rate, adult total (% of people ages 15 and above)",
    "SH.XPD.CHEX.GD.ZS": "Current health expenditure (% of GDP)",
    "SP.DYN.LE00.IN": "Life expectancy at birth, total (years)",
    "EG.FEC.RNEW.ZS": "Renewable energy consumption (% of total final energy consumption)",
    "EN.GHG.CO2.PC.CE.AR5": "CO2 emissions per capita (t CO2e/capita)",
    "GB.XPD.RSDV.GD.ZS": "Research and development expenditure (% of GDP)",
    "NV.IND.MANF.ZS": "Manufacturing, value added (% of GDP)",
    "SP.POP.TOTL": "Population, total",
}


ALLOWED_HOSTS = {
    "api.openalex.org",
    "api.crossref.org",
    "doi.org",
    "www.ebi.ac.uk",
    "export.arxiv.org",
    "api.worldbank.org",
    "doaj.org",
}


def http_get(url: str, accept: str = "application/json", mailto: str | None = None, timeout: int = 15) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.netloc not in ALLOWED_HOSTS:
        raise ValueError(f"Blocked non-allowlisted scholarly endpoint: {url}")
    ua = f"WritieScholarSuite/3.0 (mailto:{mailto})" if mailto else USER_AGENT
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def clean_doi(raw: str) -> str:
    d = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "doi:", "DOI:"):
        if d.lower().startswith(prefix.lower()):
            d = d[len(prefix) :].strip()
    return d


def reconstruct_openalex_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    if not inv_idx:
        return ""
    pos_map: dict[int, str] = {}
    for word, positions in inv_idx.items():
        for pos in positions:
            pos_map[pos] = word
    if not pos_map:
        return ""
    words = [pos_map[i] for i in sorted(pos_map.keys())]
    text = " ".join(words)
    return text[:450] + ("..." if len(text) > 450 else "")


def search_openalex(args: argparse.Namespace) -> list[dict[str, Any]]:
    filters: list[str] = []
    if args.year_from:
        filters.append(f"from_publication_date:{args.year_from}-01-01")
    if args.indonesia:
        filters.append("authorships.countries:id")
    if args.oa_only:
        filters.append("is_oa:true")
    if args.doaj:
        filters.append("primary_location.source.is_in_doaj:true")

    params: dict[str, Any] = {"search": args.query, "per-page": args.limit}
    if filters:
        params["filter"] = ",".join(filters)
    if args.sort == "citations":
        params["sort"] = "cited_by_count:desc"
    if args.mailto:
        params["mailto"] = args.mailto

    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(http_get(url, mailto=args.mailto).decode("utf-8"))
    results: list[dict[str, Any]] = []
    for item in data.get("results", []):
        loc = item.get("primary_location") or {}
        src = loc.get("source") or {}
        authors = [(a.get("author") or {}).get("display_name", "") for a in (item.get("authorships") or [])[:6]]
        results.append(
            {
                "title": item.get("display_name") or item.get("title"),
                "year": item.get("publication_year"),
                "authors": [a for a in authors if a],
                "venue": src.get("display_name"),
                "issn": src.get("issn_l"),
                "in_doaj": bool(src.get("is_in_doaj")),
                "doi": clean_doi(item.get("doi") or "") or None,
                "cited_by_count": item.get("cited_by_count", 0),
                "is_retracted": bool(item.get("is_retracted")),
                "oa_url": (item.get("open_access") or {}).get("oa_url"),
                "abstract_snippet": reconstruct_openalex_abstract(item.get("abstract_inverted_index")),
                "source_db": "OpenAlex",
            }
        )
    return results


def search_crossref(args: argparse.Namespace) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"query": args.query, "rows": args.limit}
    if args.year_from:
        params["filter"] = f"from-pub-date:{args.year_from}-01-01"
    if args.mailto:
        params["mailto"] = args.mailto
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(http_get(url, mailto=args.mailto).decode("utf-8"))
    items = (data.get("message") or {}).get("items", [])
    results: list[dict[str, Any]] = []
    for it in items:
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in (it.get("author") or [])[:6]]
        issued = ((it.get("issued") or {}).get("date-parts") or [[None]])[0]
        updates = it.get("update-to") or []
        results.append(
            {
                "title": ((it.get("title") or [""])[0]),
                "year": issued[0] if issued else None,
                "authors": [a for a in authors if a],
                "venue": ((it.get("container-title") or [""])[0]) or None,
                "doi": it.get("DOI"),
                "cited_by_count": it.get("is-referenced-by-count", 0),
                "is_retracted": any("retract" in (u.get("type") or "").lower() for u in updates),
                "source_db": "Crossref",
            }
        )
    return results


def search_pubmed(args: argparse.Namespace) -> list[dict[str, Any]]:
    q = args.query
    if args.year_from:
        q = f"({q}) AND (FIRST_PDATE:[{args.year_from}-01-01 TO 3000-12-31])"
    params = {"query": q, "format": "json", "pageSize": args.limit, "resultType": "core"}
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(params)
    data = json.loads(http_get(url, mailto=args.mailto).decode("utf-8"))
    items = ((data.get("resultList") or {}).get("result")) or []
    results: list[dict[str, Any]] = []
    for it in items:
        abstract = (it.get("abstractText") or "")[:450]
        results.append(
            {
                "title": it.get("title"),
                "year": int(it["pubYear"]) if str(it.get("pubYear", "")).isdigit() else it.get("pubYear"),
                "authors": [a.strip() for a in (it.get("authorString") or "").split(",")[:6] if a.strip()],
                "venue": it.get("journalTitle"),
                "doi": it.get("doi"),
                "pmid": it.get("pmid"),
                "cited_by_count": it.get("citedByCount", 0),
                "is_retracted": it.get("pubType", "").lower().find("retract") >= 0,
                "abstract_snippet": abstract + ("..." if len(it.get("abstractText") or "") > 450 else ""),
                "source_db": "EuropePMC/PubMed",
            }
        )
    return results


def search_arxiv(args: argparse.Namespace) -> list[dict[str, Any]]:
    params = {"search_query": f"all:{args.query}", "start": 0, "max_results": args.limit}
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    raw_xml = http_get(url, accept="application/atom+xml", mailto=args.mailto)
    root = ET.fromstring(raw_xml)
    atom = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    results: list[dict[str, Any]] = []
    for entry in root.findall("a:entry", atom):
        title = " ".join((entry.findtext("a:title", "", atom) or "").split())
        published = (entry.findtext("a:published", "", atom) or "")[:4]
        if args.year_from and published.isdigit() and int(published) < args.year_from:
            continue
        authors = [a.findtext("a:name", "", atom) for a in entry.findall("a:author", atom)[:6]]
        summary = " ".join((entry.findtext("a:summary", "", atom) or "").split())
        doi = entry.findtext("arxiv:doi", None, atom)
        arxiv_id = (entry.findtext("a:id", "", atom) or "").rsplit("/abs/", 1)[-1]
        results.append(
            {
                "title": title,
                "year": int(published) if published.isdigit() else published,
                "authors": authors,
                "venue": f"arXiv preprint (arXiv:{arxiv_id})",
                "doi": doi,
                "oa_url": entry.findtext("a:id", None, atom),
                "is_retracted": False,
                "abstract_snippet": summary[:450] + ("..." if len(summary) > 450 else ""),
                "source_db": "arXiv",
            }
        )
    return results


def cmd_worldbank(args: argparse.Namespace) -> int:
    """Fetches real official empirical indicator time-series from the World Bank Open Data API."""
    if args.list_indicators:
        print("# Official World Bank / National Statistical Indicators (Zero API Key)\n")
        for code, desc in COMMON_WB_INDICATORS.items():
            print(f"- `{code}` : {desc}")
        print("\nSearch any custom indicator: `python scripts/scholar_cli.py worldbank --search \"renewable energy\"`")
        return 0

    if args.search:
        q_url = "https://api.worldbank.org/v2/indicator?" + urllib.parse.urlencode({"format": "json", "per_page": 1000})
        payload = json.loads(http_get(q_url).decode("utf-8"))
        rows = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
        kw = args.search.lower()
        matches = [
            {"id": r.get("id"), "name": r.get("name"), "source": (r.get("source") or {}).get("value")}
            for r in rows
            if kw in (r.get("name") or "").lower() or kw in (r.get("id") or "").lower()
        ][:15]
        if args.json:
            print(json.dumps(matches, indent=2, ensure_ascii=False))
        else:
            print(f"# World Bank Indicator Search: \"{args.search}\" ({len(matches)} matches)\n")
            for m in matches:
                print(f"- `{m['id']}` — **{m['name']}** *(Source: {m['source']})*")
        return 0

    country = args.country.upper()
    ind = args.indicator
    url = f"https://api.worldbank.org/v2/country/{urllib.parse.quote(country)}/indicator/{urllib.parse.quote(ind)}?format=json&per_page={args.years * 2}"
    payload = json.loads(http_get(url).decode("utf-8"))
    records = payload[1] if isinstance(payload, list) and len(payload) > 1 and payload[1] else []
    non_null = [
        {
            "country": (r.get("country") or {}).get("value"),
            "countryiso3code": r.get("countryiso3code"),
            "indicator_code": (r.get("indicator") or {}).get("id"),
            "indicator_name": (r.get("indicator") or {}).get("value"),
            "year": r.get("date"),
            "value": r.get("value"),
        }
        for r in records
        if r.get("value") is not None
    ][: args.years]

    result = {
        "source": "World Bank Open Data API (Official WDI / National Statistical Offices incl. BPS Indonesia)",
        "api_url": url,
        "country": country,
        "indicator": ind,
        "series": non_null,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        ind_title = non_null[0]["indicator_name"] if non_null else ind
        c_title = non_null[0]["country"] if non_null else country
        print(f"# Official Empirical Data: {c_title} — {ind_title} (`{ind}`)\n")
        print(f"- **Verified Source URL:** {url}")
        print("- **Citation Note:** Cite as *World Bank, World Development Indicators* (with exact access year & indicator code).\n")
        if not non_null:
            print("No non-null observations returned for this country/indicator pair.")
        else:
            print("| Year | Official Value |")
            print("|---|---|")
            for obs in non_null:
                val = obs["value"]
                val_str = f"{val:,.4f}".rstrip("0").rstrip(".") if isinstance(val, float) else str(val)
                print(f"| {obs['year']} | {val_str} |")
    return 0


def verify_doi_record(doi: str, mailto: str | None = None) -> dict[str, Any]:
    d = clean_doi(doi)
    url = "https://api.crossref.org/works/" + urllib.parse.quote(d, safe="")
    try:
        payload = json.loads(http_get(url, mailto=mailto).decode("utf-8"))
        msg = payload.get("message") or {}
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in (msg.get("author") or [])]
        issued = ((msg.get("issued") or {}).get("date-parts") or [[None]])[0]
        updates = msg.get("update-to") or []
        relations = msg.get("relation") or {}
        retraction_flags = [
            u for u in updates if any(k in (u.get("type") or "").lower() for k in ("retract", "concern", "withdraw"))
        ]
        if "is-retracted-by" in relations:
            retraction_flags.append({"type": "retracted-by-relation", "detail": relations["is-retracted-by"]})

        return {
            "doi": msg.get("DOI") or d,
            "verified": True,
            "type": msg.get("type"),
            "title": ((msg.get("title") or [""])[0]),
            "authors": authors,
            "year": issued[0] if issued else None,
            "venue": ((msg.get("container-title") or [""])[0]) or None,
            "volume": msg.get("volume"),
            "issue": msg.get("issue"),
            "page": msg.get("page"),
            "publisher": msg.get("publisher"),
            "issn": msg.get("ISSN"),
            "cited_by_count": msg.get("is-referenced-by-count", 0),
            "retracted_or_flagged": len(retraction_flags) > 0,
            "update_notices": retraction_flags,
        }
    except urllib.error.HTTPError as exc:
        return {"doi": d, "verified": False, "error": f"HTTP {exc.code} ({exc.reason})"}
    except Exception as exc:
        return {"doi": d, "verified": False, "error": str(exc)}


def fetch_doi_citation(doi: str, fmt: str = "bibtex", mailto: str | None = None) -> str:
    d = clean_doi(doi)
    accept = (
        "application/x-bibtex; charset=utf-8"
        if fmt == "bibtex"
        else "application/vnd.citationstyles.csl+json; charset=utf-8"
    )
    url = "https://doi.org/" + urllib.parse.quote(d, safe="/")
    raw = http_get(url, accept=accept, mailto=mailto)
    return raw.decode("utf-8", errors="replace").strip()


def parse_bib_entries(bib_text: str) -> list[dict[str, Any]]:
    entry_re = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.IGNORECASE)
    entries: list[dict[str, Any]] = []
    matches = list(entry_re.finditer(bib_text))
    for i, m in enumerate(matches):
        entry_type = m.group(1).lower()
        if entry_type in {"comment", "preamble", "string"}:
            continue
        key = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(bib_text)
        body = bib_text[start:end]
        fields: dict[str, bool] = {}
        for fname in ("author", "editor", "title", "year", "date", "journal", "booktitle", "doi", "url"):
            fields[fname] = bool(re.search(rf"\b{fname}\s*=\s*[\{{\"0-9]", body, re.IGNORECASE))
        entries.append({"type": entry_type, "key": key, "fields": fields})
    return entries


def extract_manuscript_text(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        with zipfile.ZipFile(path, "r") as zf:
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        txt = "\n".join("".join(t.text or "" for t in p.findall(".//w:t", ns)) for p in root.findall(".//w:p", ns))
        return txt, "docx"
    return path.read_text(encoding="utf-8", errors="replace"), suffix.lstrip(".")


def extract_cited_keys(text: str, fmt: str) -> set[str]:
    keys: set[str] = set()
    if fmt in {"tex", "latex"}:
        for m in re.finditer(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*)\*?(?:\[[^\]]*\])*\{([^}]+)\}", text):
            for k in m.group(1).split(","):
                if k.strip():
                    keys.add(k.strip())
    elif fmt in {"md", "qmd", "rmd", "typ"}:
        for m in re.finditer(r"(?<![a-zA-Z0-9._%+-])@([a-zA-Z0-9_][a-zA-Z0-9_:.#$%&\-+?<>~/]*)", text):
            candidate = m.group(1).rstrip(".,;:!?)")
            if candidate.lower() not in {"fig", "tbl", "sec", "eq", "thm", "lem"} and not candidate.startswith(
                ("fig-", "tbl-", "sec-", "eq-")
            ):
                keys.add(candidate)
    return keys


def cmd_audit_bib(args: argparse.Namespace) -> int:
    if not args.bib.exists():
        print(f"ERROR: Bibliography file not found: {args.bib}", file=sys.stderr)
        return 1

    bib_text = args.bib.read_text(encoding="utf-8", errors="replace")
    entries = parse_bib_entries(bib_text)
    seen_keys: set[str] = set()
    duplicates: list[str] = []
    incomplete: list[dict[str, Any]] = []

    for e in entries:
        k = e["key"]
        if k in seen_keys:
            duplicates.append(k)
        seen_keys.add(k)
        f = e["fields"]
        missing: list[str] = []
        if not (f["author"] or f["editor"]):
            missing.append("author/editor")
        if not f["title"]:
            missing.append("title")
        if not (f["year"] or f["date"]):
            missing.append("year/date")
        if not (f["doi"] or f["url"]):
            missing.append("doi/url")
        if missing:
            incomplete.append({"key": k, "missing_fields": missing})

    report: dict[str, Any] = {
        "bib_file": str(args.bib),
        "total_entries": len(entries),
        "duplicate_keys": duplicates,
        "entries_missing_recommended_fields": incomplete,
    }

    if args.manuscript and args.manuscript.exists():
        mtext, mfmt = extract_manuscript_text(args.manuscript)
        if mfmt in {"tex", "md", "qmd", "rmd", "typ"}:
            cited = extract_cited_keys(mtext, mfmt)
            report["manuscript"] = str(args.manuscript)
            report["cited_keys_count"] = len(cited)
            report["missing_in_bib"] = sorted(cited - seen_keys)
            report["uncited_in_manuscript"] = sorted(seen_keys - cited)
        else:
            report["manuscript_note"] = (
                "Word .docx detected; run academic_sloplint.py to check prose & citation cues."
            )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"# Bibliography Integrity Audit: `{args.bib.name}`\n")
        print(f"- **Total BibTeX Entries:** `{report['total_entries']}`")
        print(f"- **Duplicate Citekeys:** `{', '.join(duplicates) or 'None'}`")
        if "missing_in_bib" in report:
            print(f"- **Cited in Manuscript:** `{report['cited_keys_count']}`")
            print(f"- **[CRITICAL] Cited in Text but MISSING in .bib:** `{', '.join(report['missing_in_bib']) or 'None (PASS)'}`")
            print(f"- **Present in .bib but Uncited in Text:** `{', '.join(report['uncited_in_manuscript']) or 'None (PASS)'}`")
        if incomplete:
            print("\n## Entries Missing Recommended Metadata (Author/Year/DOI)")
            for item in incomplete[:20]:
                print(f"- `{item['key']}` -> missing: {', '.join(item['missing_fields'])}")
    return 0


ACRONYM_PROTECT_RE = re.compile(
    r"\b(AI|ML|NLP|LLM|LLMs|CNN|RNN|LSTM|GAN|IoT|DNA|RNA|COVID-19|UMKM|SINTA|OJS|BPS|DRTPM|BRIN|LPDP|Indonesia|Indonesian|ASEAN|WHO|UNESCO|IEEE|ACM|PRISMA|CONSORT|STROBE|SEM-PLS|SPSS|GDP|API|SQL|RAG)\b"
)


def protect_title_acronyms(title: str) -> str:
    return ACRONYM_PROTECT_RE.sub(lambda m: "{" + m.group(0) + "}", title)


def cmd_ris_to_bib(args: argparse.Namespace) -> int:
    """Converts Mendeley/Zotero .ris exports into clean, deduplicated BibTeX with protected acronyms."""
    if not args.ris.exists():
        print(f"ERROR: RIS file not found: {args.ris}", file=sys.stderr)
        return 1

    raw = args.ris.read_text(encoding="utf-8-sig", errors="replace")
    records: list[dict[str, Any]] = []
    cur: dict[str, Any] = {"authors": []}

    for line in raw.splitlines():
        m = re.match(r"^([A-Z0-9]{2})\s{2}-\s*(.*)$", line)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "TY":
            cur = {"type": val.upper(), "authors": []}
        elif tag in {"AU", "A1"}:
            cur["authors"].append(val)
        elif tag in {"TI", "T1"}:
            cur["title"] = val
        elif tag in {"JO", "JF", "T2"} and "journal" not in cur:
            cur["journal"] = val
        elif tag in {"PY", "Y1"}:
            ym = re.search(r"\d{4}", val)
            if ym:
                cur["year"] = ym.group(0)
        elif tag == "VL":
            cur["volume"] = val
        elif tag == "IS":
            cur["number"] = val
        elif tag == "SP":
            cur["sp"] = val
        elif tag == "EP":
            cur["ep"] = val
        elif tag == "DO":
            cur["doi"] = clean_doi(val)
        elif tag == "UR":
            cur["url"] = val
        elif tag == "PB":
            cur["publisher"] = val
        elif tag == "ER":
            if cur.get("title"):
                records.append(cur)
            cur = {"authors": []}

    type_map = {
        "JOUR": "article",
        "EJOUR": "article",
        "CONF": "inproceedings",
        "CPAPER": "inproceedings",
        "BOOK": "book",
        "CHAP": "incollection",
        "THES": "phdthesis",
        "RPRT": "techreport",
    }

    bib_blocks: list[str] = []
    seen_dois: set[str] = set()
    seen_keys: set[str] = set()
    skipped_dups = 0

    for rec in records:
        doi_norm = (rec.get("doi") or "").lower()
        if doi_norm and doi_norm in seen_dois:
            skipped_dups += 1
            continue
        if doi_norm:
            seen_dois.add(doi_norm)

        btype = type_map.get(rec.get("type", "JOUR"), "misc")
        first_author = (rec["authors"][0].split(",")[0] if rec["authors"] else "anon")
        first_author = re.sub(r"[^a-zA-Z0-9]", "", first_author).lower() or "ref"
        yr = rec.get("year") or "nd"
        kw = next((w.lower() for w in re.findall(r"[a-zA-Z]{4,}", rec.get("title", ""))), "work")
        base_key = f"{first_author}{yr}{kw}"
        key = base_key
        idx = 2
        while key in seen_keys:
            key = f"{base_key}_{idx}"
            idx += 1
        seen_keys.add(key)

        lines = [f"@{btype}{{{key},"]
        if rec["authors"]:
            lines.append(f"  author = {{{' and '.join(rec['authors'])}}},")
        lines.append(f"  title = {{{protect_title_acronyms(rec['title'])}}},")
        if rec.get("journal"):
            field = "booktitle" if btype in {"inproceedings", "incollection"} else "journal"
            lines.append(f"  {field} = {{{rec['journal']}}},")
        if rec.get("publisher"):
            lines.append(f"  publisher = {{{rec['publisher']}}},")
        if rec.get("year"):
            lines.append(f"  year = {{{rec['year']}}},")
        if rec.get("volume"):
            lines.append(f"  volume = {{{rec['volume']}}},")
        if rec.get("number"):
            lines.append(f"  number = {{{rec['number']}}},")
        if rec.get("sp"):
            pages = f"{rec['sp']}--{rec['ep']}" if rec.get("ep") else rec["sp"]
            lines.append(f"  pages = {{{pages}}},")
        if rec.get("doi"):
            lines.append(f"  doi = {{{rec['doi']}}},")
        elif rec.get("url"):
            lines.append(f"  url = {{{rec['url']}}},")
        lines[-1] = lines[-1].rstrip(",")
        lines.append("}")
        bib_blocks.append("\n".join(lines))

    output_text = "\n\n".join(bib_blocks) + ("\n" if bib_blocks else "")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output_text, encoding="utf-8")
        print(f"Converted {len(bib_blocks)} unique RIS record(s) to {args.out} (skipped {skipped_dups} duplicate DOI(s)).")
    else:
        print(output_text)
    return 0


def cmd_journal_check(args: argparse.Namespace) -> int:
    """Anti-predator & indexing check using live DOAJ API + OpenAlex Sources API (zero API key)."""
    query = args.query.strip()
    is_issn = bool(re.fullmatch(r"\d{4}-?\d{3}[\dXx]", query))
    issn_norm = f"{query[:4]}-{query[4:].upper()}" if (is_issn and "-" not in query) else query.upper()

    # 1. OpenAlex Sources lookup
    oa_params = {"search": query, "per-page": "3"} if not is_issn else {"filter": f"issn:{issn_norm}", "per-page": "3"}
    oa_url = f"https://api.openalex.org/sources?{urllib.parse.urlencode(oa_params)}"
    oa_sources: list[dict[str, Any]] = []
    try:
        oa_raw = json.loads(http_get(oa_url, mailto=args.mailto).decode("utf-8", errors="replace"))
        for src in oa_raw.get("results", []):
            stats = src.get("summary_stats") or {}
            oa_sources.append({
                "name": src.get("display_name"),
                "issn_l": src.get("issn_l"),
                "issn": src.get("issn") or [],
                "publisher": src.get("host_organization_name"),
                "country": src.get("country_code"),
                "is_in_doaj": bool(src.get("is_in_doaj")),
                "is_oa": bool(src.get("is_oa")),
                "works_count": src.get("works_count", 0),
                "cited_by_count": src.get("cited_by_count", 0),
                "h_index": stats.get("h_index"),
                "2yr_mean_citedness": round(float(stats.get("2yr_mean_citedness") or 0.0), 2),
                "homepage_url": src.get("homepage_url"),
            })
    except Exception:
        pass

    # 2. Direct DOAJ API lookup
    doaj_q = urllib.parse.quote(f"issn:{issn_norm}" if is_issn else query)
    doaj_url = f"https://doaj.org/api/search/journals/{doaj_q}?pageSize=3"
    doaj_hits: list[dict[str, Any]] = []
    try:
        doaj_raw = json.loads(http_get(doaj_url, mailto=args.mailto).decode("utf-8", errors="replace"))
        for item in doaj_raw.get("results", []):
            bib = item.get("bibjson") or {}
            apc = bib.get("apc") or {}
            apc_max = apc.get("max") or []
            apc_str = f"{apc_max[0].get('price')} {apc_max[0].get('currency')}" if (apc.get("has_apc") and apc_max) else ("No APC (Free OA)" if apc.get("has_apc") is False else "Unknown")
            doaj_hits.append({
                "title": bib.get("title"),
                "pissn": bib.get("pissn"),
                "eissn": bib.get("eissn"),
                "publisher": (bib.get("publisher") or {}).get("name"),
                "country": (bib.get("publisher") or {}).get("country"),
                "apc": apc_str,
                "doaj_seal": bool(item.get("admin", {}).get("seal")),
            })
    except Exception:
        pass

    verdict = "VERIFIED IN DOAJ & OPENALEX" if (doaj_hits and oa_sources) else (
        "INDEXED IN OPENALEX (Verify Scopus/SINTA directly)" if oa_sources else "CAUTION: NOT FOUND IN DOAJ OR OPENALEX — CHECK FOR PREDATORY RISK!"
    )
    report = {
        "query": query,
        "verdict": verdict,
        "doaj_matches": doaj_hits,
        "openalex_matches": oa_sources,
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"# Journal Credibility & Anti-Predator Check: `{query}`\n")
        print(f"- **Verdict:** **{verdict}**\n")
        if doaj_hits:
            print("## DOAJ Official Directory Matches")
            for h in doaj_hits:
                print(f"- **{h['title']}** (ISSN: `{h['pissn'] or '-'} / {h['eissn'] or '-'}`) | Publisher: {h['publisher']} ({h['country']}) | APC: `{h['apc']}`")
            print()
        if oa_sources:
            print("## OpenAlex Sources Telemetry")
            for s in oa_sources:
                print(
                    f"- **{s['name']}** (`{s['issn_l'] or 'N/A'}`) | Publisher: {s['publisher']} ({s['country']}) | "
                    f"DOAJ: `{s['is_in_doaj']}` | Works: `{s['works_count']}` | h-index: `{s['h_index']}` | 2yr-IF-proxy: `{s['2yr_mean_citedness']}`"
                )
        if not doaj_hits and not oa_sources:
            print("- [WARN] No verified records found in DOAJ or OpenAlex. Manually verify ISSN at portal.issn.org, sinta.kemdikbud.go.id, or scopus.com before paying any APC!")
    return 0 if (doaj_hits or oa_sources) else 1


def cmd_recency_check(args: argparse.Namespace) -> int:
    """Checks % of primary journal/conference references and % published within last N years (SINTA/OJS standard)."""
    if not args.bib.exists():
        print(f"ERROR: BibTeX file not found: {args.bib}", file=sys.stderr)
        return 1

    text = args.bib.read_text(encoding="utf-8", errors="replace")
    entry_re = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.I)
    matches = list(entry_re.finditer(text))
    current_year = args.ref_year or datetime.date.today().year
    cutoff_recent = current_year - args.years
    cutoff_5y = current_year - 5

    total = 0
    primary_count = 0
    recent_count = 0
    last5_count = 0
    older_keys: list[str] = []

    for i, m in enumerate(matches):
        etype = m.group(1).lower()
        if etype in {"comment", "preamble", "string"}:
            continue
        key = m.group(2).strip()
        body = text[m.end() : (matches[i + 1].start() if i + 1 < len(matches) else len(text))]
        total += 1
        if etype in {"article", "inproceedings", "proceedings"}:
            primary_count += 1
        ym = re.search(r"\b(?:year|date)\s*=\s*[\{\"']?\s*(\d{4})", body, re.I)
        if ym:
            yr = int(ym.group(1))
            if yr >= cutoff_recent:
                recent_count += 1
            else:
                older_keys.append(f"{key} ({yr})")
            if yr >= cutoff_5y:
                last5_count += 1
        else:
            older_keys.append(f"{key} (no year)")

    primary_pct = round((primary_count / total) * 100.0, 1) if total else 0.0
    recent_pct = round((recent_count / total) * 100.0, 1) if total else 0.0
    last5_pct = round((last5_count / total) * 100.0, 1) if total else 0.0

    rep = {
        "bib_file": str(args.bib),
        "total_references": total,
        "primary_journal_or_proc_count": primary_count,
        "primary_pct": primary_pct,
        "recent_window_years": args.years,
        "recent_count": recent_count,
        "recent_pct": recent_pct,
        "last_5_years_pct": last5_pct,
        "meets_primary_target": primary_pct >= args.min_journal_pct,
        "meets_recency_target": recent_pct >= args.min_recent_pct,
        "older_or_undated_entries": older_keys[:20],
    }

    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"# Reference Recency & Primary-Source Audit: `{args.bib.name}`\n")
        print(f"- **Total Entries:** `{total}`")
        print(
            f"- **Primary Journal/Proceedings Share:** `{primary_pct}%` ({primary_count}/{total}) "
            f"-> {'PASS' if rep['meets_primary_target'] else 'WARN'} (target >= {args.min_journal_pct}%)"
        )
        print(
            f"- **Published in Last {args.years} Years (>={cutoff_recent}):** `{recent_pct}%` ({recent_count}/{total}) "
            f"-> {'PASS' if rep['meets_recency_target'] else 'WARN'} (target >= {args.min_recent_pct}%)"
        )
        print(f"- **Published in Last 5 Years (>={cutoff_5y}):** `{last5_pct}%` ({last5_count}/{total})")
        if older_keys:
            print(f"- **Older / Seminal / Undated Entries:** `{', '.join(older_keys[:12])}`")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Scholarly literature, World Bank official data, & BibTeX auditor.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search OpenAlex, Crossref, PubMed, or arXiv")
    p_search.add_argument("query", help="Search keywords or Boolean string")
    p_search.add_argument("--source", choices=["openalex", "crossref", "pubmed", "arxiv"], default="openalex")
    p_search.add_argument("--limit", type=int, default=8)
    p_search.add_argument("--year-from", type=int, default=None)
    p_search.add_argument("--indonesia", action="store_true", help="Filter Indonesian institutional affiliation (OpenAlex)")
    p_search.add_argument("--oa-only", action="store_true", help="Filter Open Access works (OpenAlex)")
    p_search.add_argument("--doaj", action="store_true", help="Filter DOAJ-indexed journals (OpenAlex)")
    p_search.add_argument("--sort", choices=["relevance", "citations"], default="relevance")
    p_search.add_argument("--mailto", default=None)
    p_search.add_argument("--json", action="store_true")

    p_wb = sub.add_parser("worldbank", help="Fetch real empirical statistics from World Bank Open Data API (no key)")
    p_wb.add_argument("--country", default="IDN", help="ISO3 country code, e.g., IDN (Indonesia), USA, WLD (World)")
    p_wb.add_argument("--indicator", default="NY.GDP.MKTP.KD.ZG", help="WDI indicator code (see --list-indicators)")
    p_wb.add_argument("--years", type=int, default=8, help="Number of recent non-null annual observations")
    p_wb.add_argument("--list-indicators", action="store_true", help="List common macroeconomic/social/health/tech codes")
    p_wb.add_argument("--search", default=None, help="Search World Bank indicator catalog by keyword")
    p_wb.add_argument("--json", action="store_true")

    p_ver = sub.add_parser("verify-doi", help="Verify DOI metadata and check Retraction Watch status via Crossref")
    p_ver.add_argument("dois", nargs="+", help="One or more DOIs to verify")
    p_ver.add_argument("--mailto", default=None)
    p_ver.add_argument("--json", action="store_true")

    p_bib = sub.add_parser("fetch-bib", help="Fetch canonical BibTeX or CSL-JSON from doi.org content negotiation")
    p_bib.add_argument("dois", nargs="+", help="One or more DOIs")
    p_bib.add_argument("--format", choices=["bibtex", "csljson"], default="bibtex")
    p_bib.add_argument("--out", type=Path, default=None, help="Append deduplicated BibTeX entries to file")
    p_bib.add_argument("--mailto", default=None)

    p_aud = sub.add_parser("audit-bib", help="Audit .bib file completeness and 1:1 manuscript citekey match")
    p_aud.add_argument("--bib", type=Path, required=True, help="Path to references.bib")
    p_aud.add_argument("--manuscript", type=Path, default=None, help="Optional .qmd/.md/.tex/.typ/.docx manuscript")
    p_aud.add_argument("--json", action="store_true")

    p_ris = sub.add_parser("ris-to-bib", help="Convert Mendeley/Zotero .ris export into clean BibTeX with protected acronyms")
    p_ris.add_argument("ris", type=Path, help="Path to .ris export file")
    p_ris.add_argument("--out", type=Path, default=None, help="Write converted .bib output file")

    p_rec = sub.add_parser("recency-check", help="Check share of primary journals and references published within last N years (SINTA/OJS)")
    p_rec.add_argument("--bib", type=Path, required=True, help="Path to references.bib")
    p_rec.add_argument("--years", type=int, default=10, help="Recency window in years (default: 10)")
    p_rec.add_argument("--min-journal-pct", type=float, default=80.0, help="Target percent primary articles (default: 80)")
    p_rec.add_argument("--min-recent-pct", type=float, default=80.0, help="Target percent recent references (default: 80)")
    p_rec.add_argument("--ref-year", type=int, default=None, help="Override reference year (default: current year)")
    p_rec.add_argument("--json", action="store_true")

    p_jchk = sub.add_parser("journal-check", help="Check journal credibility & predatory risk via DOAJ + OpenAlex Sources (ISSN or title)")
    p_jchk.add_argument("query", help="Journal title or ISSN (e.g., 'Nature' or '2041-1723')")
    p_jchk.add_argument("--mailto", default=None)
    p_jchk.add_argument("--json", action="store_true")

    args = parser.parse_args()

    try:
        if args.cmd == "search":
            dispatch = {
                "openalex": search_openalex,
                "crossref": search_crossref,
                "pubmed": search_pubmed,
                "arxiv": search_arxiv,
            }
            rows = dispatch[args.source](args)
            if args.json:
                print(json.dumps(rows, indent=2, ensure_ascii=False))
            else:
                print(f"# Search Results (`{args.source}`): \"{args.query}\" ({len(rows)} found)\n")
                for idx, r in enumerate(rows, start=1):
                    flag = " [RETRACTED!]" if r.get("is_retracted") else ""
                    authors = ", ".join(r.get("authors") or []) or "Unknown"
                    print(f"{idx}. **{r.get('title')}** ({r.get('year')}){flag}")
                    print(f"   - Authors: {authors}")
                    print(f"   - Venue: {r.get('venue') or 'N/A'} | Citations: {r.get('cited_by_count', 'N/A')}")
                    print(f"   - DOI: `{r.get('doi') or 'None'}` | OA: {r.get('oa_url') or 'N/A'}")
                    if r.get("abstract_snippet"):
                        print(f"   - Abstract: {r['abstract_snippet']}")
                    print()
            return 0

        if args.cmd == "worldbank":
            return cmd_worldbank(args)

        if args.cmd == "verify-doi":
            results = [verify_doi_record(d, args.mailto) for d in args.dois]
            if args.json:
                print(json.dumps(results, indent=2, ensure_ascii=False))
            else:
                for res in results:
                    if not res["verified"]:
                        print(f"- [FAIL] `{res['doi']}` -> NOT VERIFIED ({res.get('error')})")
                    else:
                        status = "ALERT: RETRACTED / FLAGGED" if res["retracted_or_flagged"] else "VERIFIED"
                        print(f"- [{status}] `{res['doi']}` — {res['title']} ({res['year']}), *{res['venue']}*")
                        if res["update_notices"]:
                            print(f"  Notices: {json.dumps(res['update_notices'])}")
            return 0

        if args.cmd == "fetch-bib":
            fetched = [fetch_doi_citation(d, args.format, args.mailto) for d in args.dois]
            combined = "\n\n".join(fetched) + "\n"
            if args.out and args.format == "bibtex":
                args.out.parent.mkdir(parents=True, exist_ok=True)
                existing = args.out.read_text(encoding="utf-8", errors="replace") if args.out.exists() else ""
                appended = 0
                with args.out.open("a", encoding="utf-8") as fh:
                    for entry, d in zip(fetched, args.dois):
                        if clean_doi(d).lower() not in existing.lower():
                            if existing and not existing.endswith("\n"):
                                fh.write("\n")
                            fh.write(entry + "\n\n")
                            appended += 1
                print(f"Wrote {appended} new verified BibTeX entry(ies) to {args.out}")
            else:
                print(combined)
            return 0

        if args.cmd == "audit-bib":
            return cmd_audit_bib(args)

        if args.cmd == "ris-to-bib":
            return cmd_ris_to_bib(args)

        if args.cmd == "recency-check":
            return cmd_recency_check(args)

        if args.cmd == "journal-check":
            return cmd_journal_check(args)

    except urllib.error.URLError as exc:
        print(
            f"NETWORK UNAVAILABLE: Could not reach scholarly API ({exc}). "
            "Use offline `audit-bib`, user-supplied PDFs/.bib files, or available host search tools.",
            file=sys.stderr,
        )
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
