#!/usr/bin/env python3
"""Zero-dependency Scholarly Environment Doctor.

Probes local CLI compilers, Python libraries, bibliography files, and live scholarly API
connectivity so the agent selects a realistic, verifiable authoring workflow.

Usage:
    python scripts/env_doctor.py [--cwd PATH] [--offline] [--json]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CLI_TOOLS = [
    ("pandoc", ["pandoc", "--version"]),
    ("quarto", ["quarto", "--version"]),
    ("pdflatex", ["pdflatex", "--version"]),
    ("xelatex", ["xelatex", "--version"]),
    ("lualatex", ["lualatex", "--version"]),
    ("latexmk", ["latexmk", "--version"]),
    ("bibtex", ["bibtex", "--version"]),
    ("biber", ["biber", "--version"]),
    ("typst", ["typst", "--version"]),
    ("soffice", ["soffice", "--version"]),
    ("git", ["git", "--version"]),
]

PYTHON_LIBS = [
    ("docx", "python-docx (Word .docx generation/editing)"),
    ("lxml", "lxml (fast XML/OOXML manipulation)"),
    ("matplotlib", "matplotlib (publication-grade figures)"),
    ("seaborn", "seaborn (statistical visualization)"),
    ("scipy", "scipy (statistical tests & p-values)"),
    ("statsmodels", "statsmodels (regression & econometrics)"),
    ("pandas", "pandas (tabular data & screening logs)"),
    ("pypdf", "pypdf (PDF text/page inspection)"),
    ("pypdfium2", "pypdfium2 (PDF page rasterization for visual inspection)"),
]

API_ENDPOINTS = {
    "openalex": "https://api.openalex.org/works?per-page=1",
    "crossref": "https://api.crossref.org/works?rows=1",
}


def check_cli(name: str, cmd: list[str]) -> dict[str, Any]:
    exe = shutil.which(name)
    if not exe and platform.system() == "Windows" and name == "soffice":
        for candidate in (
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ):
            if Path(candidate).exists():
                exe = candidate
                cmd = [exe, "--version"]
                break
    if not exe:
        return {"installed": False, "path": None, "version": None}
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        first_line = (proc.stdout or proc.stderr or "").strip().splitlines()
        return {
            "installed": True,
            "path": exe,
            "version": first_line[0][:100] if first_line else "detected",
        }
    except Exception as exc:
        return {"installed": True, "path": exe, "version": f"error: {exc}"}


def check_py_lib(mod_name: str) -> bool:
    try:
        return importlib.util.find_spec(mod_name) is not None
    except Exception:
        return False


def check_api(url: str) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "ProfesorKaryaIlmiahSuite/2.0 (ScholarlyEnvDoctor)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return {"reachable": 200 <= resp.status < 400, "status": resp.status}
    except urllib.error.URLError as exc:
        return {"reachable": False, "error": str(exc.reason)}
    except Exception as exc:
        return {"reachable": False, "error": str(exc)}


def recommend_workflows(cli: dict[str, Any], pylibs: dict[str, bool], apis: dict[str, Any]) -> list[str]:
    recs: list[str] = []
    if cli["quarto"]["installed"] or cli["pandoc"]["installed"]:
        engine = "Quarto" if cli["quarto"]["installed"] else "Pandoc"
        recs.append(
            f"Single-Source Markdown ({engine} + BibTeX + CSL) is AVAILABLE for automatic citation formatting to DOCX/PDF/LaTeX."
        )
    if pylibs.get("docx"):
        recs.append("Programmatic Word OOXML via python-docx is AVAILABLE.")
    else:
        recs.append(
            "python-docx is NOT installed in current Python; install it locally or use Pandoc/Quarto/Node docx when generating .docx."
        )
    if any(cli[k]["installed"] for k in ("pdflatex", "xelatex", "lualatex")):
        recs.append("Local LaTeX PDF compilation is AVAILABLE.")
    else:
        recs.append("No local TeX engine detected; generate Overleaf-ready .tex + .bib bundles if LaTeX is chosen.")
    if cli["typst"]["installed"]:
        recs.append("Typst compiler is AVAILABLE for fast PDF typesetting.")
    if cli["soffice"]["installed"]:
        recs.append("LibreOffice headless PDF conversion is AVAILABLE for visual layout verification.")
    else:
        recs.append("LibreOffice (soffice) not detected; mark visual page-render checks as NOT VERIFIED unless Word/PDF renderer is used.")
    if apis:
        if any(v.get("reachable") for v in apis.values()):
            recs.append("Live OpenAlex/Crossref API access is REACHABLE for real DOI & retraction verification.")
        else:
            recs.append(
                "Shell network to OpenAlex/Crossref is BLOCKED/OFFLINE (common in sandboxes); use offline .bib auditing, host web tools, or elevated network permission."
            )
    return recs


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe scholarly authoring & verification environment.")
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="Workspace directory to scan for .bib/.csl/.docx/.tex")
    parser.add_argument("--offline", action="store_true", help="Skip live OpenAlex/Crossref reachability probe")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    cli_res = {name: check_cli(name, cmd) for name, cmd in CLI_TOOLS}
    py_res = {mod: check_py_lib(mod) for mod, _ in PYTHON_LIBS}
    api_res = {} if args.offline else {k: check_api(u) for k, u in API_ENDPOINTS.items()}

    cwd = args.cwd.resolve()
    workspace_files = {
        "bib_files": [str(p.relative_to(cwd)) for p in list(cwd.glob("**/*.bib"))[:20]] if cwd.exists() else [],
        "csl_files": [str(p.relative_to(cwd)) for p in list(cwd.glob("**/*.csl"))[:20]] if cwd.exists() else [],
        "docx_files": [str(p.relative_to(cwd)) for p in list(cwd.glob("**/*.docx"))[:20]] if cwd.exists() else [],
        "tex_or_qmd": [
            str(p.relative_to(cwd))
            for ext in ("*.tex", "*.qmd", "*.typ")
            for p in list(cwd.glob(f"**/{ext}"))[:15]
        ]
        if cwd.exists()
        else [],
    }

    report = {
        "system": {
            "os": f"{platform.system()} {platform.release()}",
            "python": sys.version.split()[0],
        },
        "cli_tools": cli_res,
        "python_libraries": py_res,
        "scholarly_apis": api_res,
        "workspace_assets": workspace_files,
        "recommendations": recommend_workflows(cli_res, py_res, api_res),
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("# Scholarly Environment Doctor Report\n")
    print(f"- **OS:** `{report['system']['os']}` | **Python:** `{report['system']['python']}`\n")
    print("## 1. Compilers & Document Renderers")
    for name, info in cli_res.items():
        status = f"INSTALLED (`{info['version']}`)" if info["installed"] else "not found"
        print(f"- `{name}`: {status}")

    print("\n## 2. Python Scientific & Document Libraries")
    for mod, desc in PYTHON_LIBS:
        status = "INSTALLED" if py_res[mod] else "missing"
        print(f"- `{mod}` ({desc}): **{status}**")

    if not args.offline:
        print("\n## 3. Live Scholarly API Reachability")
        for name, info in api_res.items():
            st = f"REACHABLE (HTTP {info.get('status')})" if info.get("reachable") else f"UNREACHABLE ({info.get('error')})"
            print(f"- `{name}`: {st}")

    print("\n## 4. Recommended Execution Strategy")
    for r in report["recommendations"]:
        print(f"- {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
