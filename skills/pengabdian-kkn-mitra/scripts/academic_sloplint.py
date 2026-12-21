#!/usr/bin/env python3
"""writie Academic Sloplint & Deterministic OOXML Monochrome/Font Surgeon.

Hard-gate quality & formatting enforcer for scholarly manuscripts (.docx, .md, .qmd, .tex, .typ).
Runs on 100% Python 3 standard library (zero pip dependencies).

What it enforces & repairs:
1. ZERO UNAUTHORIZED COLORS (.docx): Strips Word's default blue (#2F5496) headings, themeColor
   attributes, highlights, and colored table header fills—forcing 100% #000000 black ink!
2. STRICT FONT LOCK (.docx): Forces 'Times New Roman' (or explicit --font) across docDefaults,
   all styles (Normal, Heading 1-9, Title, Caption, Bibliography, Footnote), and all runs,
   removing asciiTheme/hAnsiTheme/eastAsiaTheme/cstheme (kills Calibri/Aptos/Cambria leaks!).
3. OPEN ACADEMIC TABLES (--open-tables): Converts boxy/colored tables into crisp black-and-white
   academic open-border tables (Tabel Terbuka / booktabs: top, header-bottom, bottom rules only).
4. ANTI-AI-SLOP PROSE GATE (ID + EN): Fails manuscripts containing LLM cliché phrases, blog-style
   bullet-point walls inside academic chapters, bolded list lead-ins ('- **Poin:** ...'), em-dash
   abuse, emojis, or raw leaked Markdown syntax ('**bold**', '###') inside Word runs.
5. EVIDENCE & CITATION DENSITY GATE: Flags uncited empirical claims, unresolved placeholders,
   and shallow paragraph length.

Usage:
    python scripts/academic_sloplint.py manuscript.docx --fix-docx --open-tables
    python scripts/academic_sloplint.py paper.qmd --bib references/references.bib
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import ssl
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
ET.register_namespace("w", W_NS)


def qn(tag: str) -> str:
    return f"{{{W_NS}}}{tag}"


# --- Banned AI-Slop Phrases (Indonesian & English Academic Clichés) ---
AI_SLOP_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("ID cliché opener ('Di era ... pesat')", re.compile(r"\bdi era\s+(?:digital|globalisasi|modern|teknologi)\b[^.]{0,60}\bpesat\b", re.I)),
    ("ID cliché ('perkembangan zaman/teknologi yang begitu/semakin pesat')", re.compile(r"\bperkembangan\s+(?:zaman|teknologi|ilmu pengetahuan)\s+yang\s+(?:begitu|sangat|semakin)\s+pesat\b", re.I)),
    ("ID cliché ('Revolusi Industri 4.0 / Society 5.0' filler)", re.compile(r"\brevolusi industri 4\.0\s+dan\s+society 5\.0\b", re.I)),
    ("ID filler ('Penting untuk dicatat bahwa')", re.compile(r"\bpenting\s+(?:untuk\s+)?dicatat\s+bahwa\b", re.I)),
    ("ID filler ('Perlu digarisbawahi bahwa')", re.compile(r"\bperlu\s+digarisbawahi\s+bahwa\b", re.I)),
    ("ID filler ('Tak dapat dipungkiri bahwa')", re.compile(r"\b(?:tak|tidak)\s+dapat\s+dipungkiri\s+bahwa\b", re.I)),
    ("ID vague weasel ('Banyak penelitian menunjukkan' without citation)", re.compile(r"\bbanyak\s+penelitian\s+(?:yang\s+)?(?:menunjukkan|membuktikan|menyatakan)\b(?![^.;]{0,50}[\(\[\d])", re.I)),
    ("ID AI tricolon ('cepat, tepat, dan akurat')", re.compile(r"\bcepat,\s*tepat,\s*dan\s*akurat\b", re.I)),
    ("ID AI closer ('Secara keseluruhan, dapat disimpulkan')", re.compile(r"\bsecara\s+keseluruhan,\s+dapat\s+disimpulkan\b", re.I)),
    ("EN AI slop ('In today's rapidly evolving')", re.compile(r"\bin\s+today['’]?s\s+(?:rapidly\s+)?(?:evolving|changing|digital|fast-paced)\b", re.I)),
    ("EN AI slop ('delve / delves / delving')", re.compile(r"\bdelv(?:e|es|ed|ing)\b", re.I)),
    ("EN AI slop ('tapestry / symphony / beacon / testament to')", re.compile(r"\b(?:rich\s+tapestry|testament\s+to|beacon\s+of|symphony\s+of)\b", re.I)),
    ("EN AI slop ('pivotal / crucial / paramount role' cliché)", re.compile(r"\bplays\s+a\s+(?:pivotal|paramount|vital|crucial)\s+role\s+in\s+shaping\b", re.I)),
    ("EN AI slop ('underscores / showcasing the importance')", re.compile(r"\b(?:underscores|showcasing)\s+the\s+(?:critical\s+)?importance\s+of\b", re.I)),
    ("EN AI slop ('It is important/worth noting that')", re.compile(r"\bit\s+is\s+(?:important\s+to\s+note|worth\s+noting)\s+that\b", re.I)),
    ("EN AI slop ('comprehensive overview / holistic approach' filler)", re.compile(r"\ba\s+holistic\s+and\s+comprehensive\s+approach\b", re.I)),
    ("EN AI slop ('Moreover, ... Furthermore, ... Additionally' chain)", re.compile(r"\bmoreover,[^.]+\.\s*furthermore,\b", re.I)),
]

RAW_MARKDOWN_IN_DOCX_RE = re.compile(r"(\*\*[^*]{2,60}\*\*|^#{1,6}\s+\S|`[^`]{2,40}`)", re.M)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
PLACEHOLDER_RE = re.compile(r"\[\[[^\]]+\]\]|\[(?:TODO|TBD|DATA NEEDED|SOURCE TO VERIFY|CITATION NEEDED)[^\]]*\]", re.I)
CITATION_CUE_RE = re.compile(
    r"(\([A-Z][A-Za-zÀ-ÿ'`\-]+(?:\s+(?:et\s+al\.|dkk\.|&\s+[A-Z][A-Za-zÀ-ÿ'`\-]+))?,\s*\d{4}[a-z]?\)|\[\d+(?:\s*[-,]\s*\d+)*\]|@[a-zA-Z0-9_:\-]{4,}|\\cite[a-zA-Z]*\{)"
)
EMPIRICAL_NUMBER_CLAIM_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:%|persen|percent|responden|participants|pasien|sampel)\b", re.I)

# Strict HTTPS allowlist for optional free Pre-Turnitin scholarly & encyclopedia overlap checks
PRE_TURNITIN_ALLOWED_HOSTS = {"api.openalex.org", "id.wikipedia.org", "en.wikipedia.org"}
ID_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "adalah", "dalam",
    "ini", "itu", "atau", "juga", "tidak", "dapat", "oleh", "sebagai", "tersebut",
    "penelitian", "bahwa", "secara", "akan", "telah", "antara", "serta", "karena",
}
EN_STOPWORDS = {
    "the", "and", "of", "to", "in", "a", "is", "that", "for", "with", "as", "on",
    "by", "are", "this", "from", "or", "be", "an", "which", "was", "were", "study",
    "research", "between", "using", "their", "these", "also", "more", "than",
}

# 42 Indonesian & English textbook boilerplate phrases that notoriously trigger Turnitin/iThenticate blocks
# (Checked ONLY when --strict-originality is enabled for published/repository/grant works!)
TURNITIN_BOILERPLATE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # --- Indonesian Methodology & Statistics Textbook Clichés (Sugiyono, Ghozali, Arikunto, Moleong) ---
    ("ID Turnitin boilerplate ('Populasi adalah wilayah generalisasi')", re.compile(r"\bpopulasi\s+adalah\s+wilayah\s+generalisasi\b", re.I)),
    ("ID Turnitin boilerplate ('Sampel adalah bagian dari jumlah dan karakteristik')", re.compile(r"\bsampel\s+adalah\s+bagian\s+dari\s+jumlah\s+dan\s+karakteristik\b", re.I)),
    ("ID Turnitin boilerplate ('berlandaskan pada filsafat positivisme')", re.compile(r"\bberlandaskan\s+(?:pada\s+)?filsafat\s+positivisme\b", re.I)),
    ("ID Turnitin boilerplate ('berlandaskan pada filsafat postpositivisme')", re.compile(r"\bberlandaskan\s+(?:pada\s+)?filsafat\s+postpositivisme\b", re.I)),
    ("ID Turnitin boilerplate ('teknik pengumpulan data merupakan langkah yang paling strategis')", re.compile(r"\bteknik\s+pengumpulan\s+data\s+merupakan\s+langkah\s+yang\s+paling\s+(?:strategis|utama)\b", re.I)),
    ("ID Turnitin boilerplate ('uji validitas digunakan untuk mengukur sah atau valid tidaknya')", re.compile(r"\buji\s+validitas\s+digunakan\s+untuk\s+mengukur\s+sah\s+atau\s+valid\s+tidaknya\b", re.I)),
    ("ID Turnitin boilerplate ('uji reliabilitas adalah alat untuk mengukur suatu kuesioner')", re.compile(r"\buji\s+reliabilitas\s+(?:adalah|merupakan)\s+alat\s+untuk\s+mengukur\s+suatu\s+kuesioner\b", re.I)),
    ("ID Turnitin boilerplate ('uji normalitas bertujuan untuk menguji apakah dalam model regresi')", re.compile(r"\buji\s+normalitas\s+bertujuan\s+untuk\s+menguji\s+apakah\s+dalam\s+model\s+regresi\b", re.I)),
    ("ID Turnitin boilerplate ('uji multikolinearitas bertujuan untuk menguji apakah model regresi')", re.compile(r"\buji\s+multikolinearitas\s+bertujuan\s+untuk\s+menguji\s+apakah\s+(?:pada\s+|dalam\s+)?model\s+regresi\b", re.I)),
    ("ID Turnitin boilerplate ('uji heteroskedastisitas bertujuan untuk menguji apakah dalam model regresi')", re.compile(r"\buji\s+heteroskedastisitas\s+bertujuan\s+untuk\s+menguji\s+apakah\s+dalam\s+model\s+regresi\b", re.I)),
    ("ID Turnitin boilerplate ('uji autokorelasi bertujuan menguji apakah dalam model regresi')", re.compile(r"\buji\s+autokorelasi\s+bertujuan\s+(?:untuk\s+)?menguji\s+apakah\s+dalam\s+model\s+regresi\b", re.I)),
    ("ID Turnitin boilerplate ('definisi operasional variabel adalah suatu atribut atau sifat')", re.compile(r"\bdefinisi\s+operasional\s+variabel\s+adalah\s+suatu\s+atribut\s+atau\s+sifat\b", re.I)),
    ("ID Turnitin boilerplate ('variabel penelitian adalah segala sesuatu yang berbentuk apa saja')", re.compile(r"\bvariabel\s+penelitian\s+adalah\s+segala\s+sesuatu\s+yang\s+berbentuk\s+apa\s+saja\b", re.I)),
    ("ID Turnitin boilerplate ('hipotesis merupakan jawaban sementara terhadap rumusan masalah')", re.compile(r"\bhipotesis\s+(?:merupakan|adalah)\s+jawaban\s+sementara\s+terhadap\s+rumusan\s+masalah\b", re.I)),
    ("ID Turnitin boilerplate ('skala likert digunakan untuk mengukur sikap pendapat dan persepsi')", re.compile(r"\bskala\s+likert\s+digunakan\s+untuk\s+mengukur\s+sikap,\s*pendapat,?\s*dan\s+persepsi\b", re.I)),
    ("ID Turnitin boilerplate ('kuesioner merupakan teknik pengumpulan data yang dilakukan dengan cara memberi seperangkat')", re.compile(r"\bkuesioner\s+(?:merupakan|adalah)\s+teknik\s+pengumpulan\s+data\s+yang\s+dilakukan\s+dengan\s+cara\s+memberi\b", re.I)),
    ("ID Turnitin boilerplate ('data primer adalah sumber data yang langsung memberikan data')", re.compile(r"\bdata\s+primer\s+(?:adalah|merupakan)\s+sumber\s+data\s+yang\s+langsung\s+memberikan\s+data\b", re.I)),
    ("ID Turnitin boilerplate ('data sekunder adalah sumber yang tidak langsung memberikan data')", re.compile(r"\bdata\s+sekunder\s+(?:adalah|merupakan)\s+sumber\s+(?:data\s+)?yang\s+tidak\s+langsung\s+memberikan\s+data\b", re.I)),
    ("ID Turnitin boilerplate ('purposive sampling adalah teknik penentuan sampel dengan pertimbangan tertentu')", re.compile(r"\bpurposive\s+sampling\s+(?:adalah|merupakan)\s+teknik\s+penentuan\s+sampel\s+dengan\s+pertimbangan\s+tertentu\b", re.I)),
    ("ID Turnitin boilerplate ('koefisien determinasi pada intinya mengukur seberapa jauh kemampuan model')", re.compile(r"\bkoefisien\s+determinasi\s+(?:\([^)]+\)\s+)?pada\s+intinya\s+mengukur\s+seberapa\s+jauh\s+kemampuan\s+model\b", re.I)),
    ("ID Turnitin boilerplate ('uji statistik t pada dasarnya menunjukkan seberapa jauh pengaruh satu variabel')", re.compile(r"\buji\s+(?:statistik\s+)?t\s+pada\s+dasarnya\s+menunjukkan\s+seberapa\s+jauh\s+pengaruh\b", re.I)),
    ("ID Turnitin boilerplate ('uji statistik f pada dasarnya menunjukkan apakah semua variabel independen')", re.compile(r"\buji\s+(?:statistik\s+)?f\s+pada\s+dasarnya\s+menunjukkan\s+apakah\s+semua\s+variabel\b", re.I)),
    ("ID Turnitin boilerplate ('analisis regresi linier berganda digunakan untuk meramalkan bagaimana keadaan')", re.compile(r"\banalisis\s+regresi\s+lini?er\s+berganda\s+digunakan\s+untuk\s+(?:meramalkan|mengetahui)\s+(?:bagaimana\s+keadaan|pengaruh\s+dua\s+atau\s+lebih)\b", re.I)),
    ("ID Turnitin boilerplate ('kerangka pemikiran merupakan model konseptual tentang bagaimana teori')", re.compile(r"\bkerangka\s+(?:berpikir|pemikiran)\s+(?:merupakan|adalah)\s+model\s+konseptual\s+tentang\s+bagaimana\s+teori\b", re.I)),
    ("ID Turnitin boilerplate ('triangulasi diartikan sebagai teknik pengumpulan data yang bersifat menggabungkan')", re.compile(r"\btriangulasi\s+diartikan\s+sebagai\s+teknik\s+pengumpulan\s+data\s+yang\s+bersifat\s+menggabungkan\b", re.I)),
    ("ID Turnitin boilerplate ('reduksi data berarti merangkum memilih hal-hal yang pokok')", re.compile(r"\breduksi\s+data\s+(?:berarti|adalah)\s+merangkum,?\s*memilih\s+(?:dan\s+memilah\s+)?hal-?hal\s+yang\s+pokok\b", re.I)),
    ("ID Turnitin boilerplate ('wawancara digunakan sebagai teknik pengumpulan data apabila peneliti ingin melakukan studi pendahuluan')", re.compile(r"\bwawancara\s+digunakan\s+sebagai\s+teknik\s+pengumpulan\s+data\s+apabila\s+peneliti\s+ingin\s+melakukan\b", re.I)),
    ("ID Turnitin boilerplate ('observasi sebagai teknik pengumpulan data mempunyai ciri yang spesifik')", re.compile(r"\bobservasi\s+sebagai\s+teknik\s+pengumpulan\s+data\s+mempunyai\s+ciri\s+yang\s+spesifik\b", re.I)),
    ("ID Turnitin boilerplate ('dokumentasi merupakan catatan peristiwa yang sudah berlalu')", re.compile(r"\bdokumen(?:tasi)?\s+(?:merupakan|adalah)\s+catatan\s+peristiwa\s+yang\s+sudah\s+berlalu\b", re.I)),
    ("ID Turnitin boilerplate ('penelitian deskriptif kualitatif bertujuan untuk menggambarkan melukiskan')", re.compile(r"\bpenelitian\s+deskriptif\s+kualitatif\s+(?:bertujuan|adalah)\s+untuk\s+menggambarkan,?\s*melukiskan\b", re.I)),
    ("ID Turnitin boilerplate ('metode penelitian pada dasarnya merupakan cara ilmiah untuk mendapatkan data')", re.compile(r"\bmetode\s+penelitian\s+pada\s+dasarnya\s+merupakan\s+cara\s+ilmiah\s+untuk\s+mendapatkan\s+data\b", re.I)),
    ("ID Turnitin boilerplate ('instrumen penelitian adalah suatu alat yang digunakan mengukur fenomena alam')", re.compile(r"\binstrumen\s+penelitian\s+adalah\s+suatu\s+alat\s+yang\s+digunakan\s+(?:untuk\s+)?mengukur\s+fenomena\s+alam\b", re.I)),
    # --- English Textbook & Methodology Boilerplate Clichés ---
    ("EN Turnitin boilerplate ('Cronbach's alpha is a measure of internal consistency')", re.compile(r"\bcronbach['’]?s\s+alpha\s+is\s+a\s+measure\s+of\s+internal\s+consistency,\s+that\s+is,\s+how\s+closely\s+related\b", re.I)),
    ("EN Turnitin boilerplate ('Likert scale is a psychometric scale commonly involved')", re.compile(r"\blikert\s+scale\s+is\s+a\s+psychometric\s+scale\s+commonly\s+involved\s+in\s+research\b", re.I)),
    ("EN Turnitin boilerplate ('Purposive sampling is a non-probability sampling technique')", re.compile(r"\bpurposive\s+sampling\s+is\s+a\s+non-?probability\s+sampling\s+(?:technique|method)\s+in\s+which\s+researchers\s+rely\b", re.I)),
    ("EN Turnitin boilerplate ('Thematic analysis is a method for identifying, analyzing, and reporting patterns')", re.compile(r"\bthematic\s+analysis\s+is\s+a\s+method\s+for\s+identifying,\s+analy[sz]ing,?\s+and\s+reporting\s+patterns\b", re.I)),
    ("EN Turnitin boilerplate ('Mixed methods research combines elements of quantitative and qualitative')", re.compile(r"\bmixed\s+methods\s+research\s+combines\s+elements\s+of\s+(?:quantitative\s+and\s+qualitative|qualitative\s+and\s+quantitative)\b", re.I)),
    ("EN Turnitin boilerplate ('Convenience sampling is a type of non-probability sampling')", re.compile(r"\bconvenience\s+sampling\s+is\s+a\s+(?:type|kind)\s+of\s+non-?probability\s+sampling\s+(?:method|technique)\b", re.I)),
    ("EN Turnitin boilerplate ('Snowball sampling is a recruitment technique in which research participants')", re.compile(r"\bsnowball\s+sampling\s+is\s+a\s+(?:recruitment|non-?probability)\s+technique\s+in\s+which\b", re.I)),
    ("EN Turnitin boilerplate ('Validity refers to how accurately a method measures what it is intended')", re.compile(r"\bvalidity\s+refers\s+to\s+how\s+accurately\s+a\s+method\s+measures\s+what\s+it\s+is\s+intended\s+to\s+measure\b", re.I)),
    ("EN Turnitin boilerplate ('Reliability refers to how consistently a method measures something')", re.compile(r"\breliability\s+refers\s+to\s+how\s+consistently\s+a\s+method\s+measures\s+something\b", re.I)),
    ("EN Turnitin boilerplate ('ANOVA is a statistical formula used to compare variances across the means')", re.compile(r"\banova\s+is\s+a\s+statistical\s+(?:formula|test|method)\s+used\s+to\s+compare\s+variances\s+across\s+the\s+means\b", re.I)),
]


def _normalize_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _extract_plain_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        try:
            with zipfile.ZipFile(path, "r") as zf:
                root = ET.fromstring(zf.read("word/document.xml"))
            return "\n".join("".join(t.text or "" for t in p.findall(".//w:t", NS)) for p in root.findall(".//w:p", NS))
        except Exception:
            return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def _safe_https_json(url: str, timeout: int = 8) -> dict[str, Any] | None:
    """Fetch JSON strictly from allowlisted scholarly/encyclopedia HTTPS hosts."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in PRE_TURNITIN_ALLOWED_HOSTS:
        raise ValueError(f"Blocked non-allowlisted host: {parsed.hostname}")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "writie-pre-turnitin/4.0 (mailto:research@writie.local)", "Accept": "application/json"},
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None


def _reconstruct_openalex_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    if not isinstance(inv_idx, dict) or not inv_idx:
        return ""
    pos_map: dict[int, str] = {}
    for word, positions in inv_idx.items():
        for p in positions:
            pos_map[p] = word
    return " ".join(pos_map[i] for i in sorted(pos_map))


def _find_ngram_overlaps(sent_tokens: list[str], ref_tokens: list[str], ngram_size: int = 6) -> list[str]:
    if len(sent_tokens) < ngram_size or len(ref_tokens) < ngram_size:
        return []
    ref_set = {tuple(ref_tokens[i : i + ngram_size]) for i in range(len(ref_tokens) - ngram_size + 1)}
    hits: list[str] = []
    for i in range(len(sent_tokens) - ngram_size + 1):
        ng = tuple(sent_tokens[i : i + ngram_size])
        if ng in ref_set:
            hits.append(" ".join(ng))
    return list(dict.fromkeys(hits))


def _run_free_web_similarity_check(
    paragraphs: list[str],
    max_samples: int = 8,
    ngram_size: int = 6,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Free Pre-Turnitin online check: samples substantive sentences against OpenAlex abstracts & Wikipedia."""
    candidates: list[tuple[int, str]] = []
    ref_heading_re = re.compile(r"^(?:#{1,4}\s*)?(?:daftar\s+pustaka|references|bibliography)\b", re.I)
    for p_idx, para in enumerate(paragraphs, start=1):
        if ref_heading_re.match(para.strip()):
            break
        for sent in re.split(r"(?<=[.!?])\s+", para.strip()):
            clean_sent = sent.strip()
            if len(clean_sent.split()) >= 14 and not clean_sent.startswith(("#", "|", "Tabel ", "Table ", "Gambar ", "Figure ")):
                candidates.append((p_idx, clean_sent))

    if not candidates:
        return [], [], {"web_check_status": "no_eligible_sentences", "web_sampled_sentences": 0, "estimated_web_similarity_pct": 0.0, "web_flagged_sentences": []}

    # Evenly sample across the manuscript
    if len(candidates) <= max_samples:
        sampled = candidates
    else:
        step = len(candidates) / max_samples
        sampled = [candidates[int(i * step)] for i in range(max_samples)]

    # Auto-detect Indonesian vs English for Wikipedia endpoint
    all_sample_tokens = _normalize_tokens(" ".join(s for _, s in sampled))
    id_score = sum(1 for t in all_sample_tokens if t in ID_STOPWORDS)
    en_score = sum(1 for t in all_sample_tokens if t in EN_STOPWORDS)
    wiki_host = "id.wikipedia.org" if id_score >= en_score else "en.wikipedia.org"

    flagged: list[dict[str, Any]] = []
    api_successes = 0

    for p_idx, sent in sampled:
        s_tokens = _normalize_tokens(sent)
        salient = [t for t in s_tokens if len(t) >= 4 and t not in ID_STOPWORDS and t not in EN_STOPWORDS][:9]
        if len(salient) < 4:
            continue
        query = " ".join(salient)

        # 1. Check OpenAlex scholarly titles + abstracts
        oa_url = (
            "https://api.openalex.org/works?"
            + urllib.parse.urlencode({
                "search": query,
                "per-page": "3",
                "select": "title,doi,publication_year,abstract_inverted_index",
            })
        )
        oa_data = _safe_https_json(oa_url)
        matched_this_sentence = False
        if isinstance(oa_data, dict) and "results" in oa_data:
            api_successes += 1
            for work in oa_data.get("results", []):
                title = str(work.get("title") or "")
                abstract = _reconstruct_openalex_abstract(work.get("abstract_inverted_index"))
                ref_tokens = _normalize_tokens(f"{title} {abstract}")
                hits = _find_ngram_overlaps(s_tokens, ref_tokens, ngram_size=ngram_size)
                if hits:
                    flagged.append({
                        "paragraph": p_idx,
                        "sentence_preview": sent[:110] + ("..." if len(sent) > 110 else ""),
                        "source_type": "OpenAlex",
                        "source_title": title[:90],
                        "source_ref": work.get("doi") or str(work.get("publication_year") or ""),
                        "matched_ngrams": hits[:3],
                    })
                    matched_this_sentence = True
                    break

        if matched_this_sentence:
            continue

        # 2. Check Wikipedia (ID or EN)
        wiki_url = (
            f"https://{wiki_host}/w/api.php?"
            + urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": "2",
                "format": "json",
            })
        )
        wiki_data = _safe_https_json(wiki_url)
        if isinstance(wiki_data, dict) and "query" in wiki_data:
            api_successes += 1
            for item in wiki_data.get("query", {}).get("search", []):
                raw_snip = html.unescape(re.sub(r"<[^>]+>", " ", str(item.get("snippet") or "")))
                ref_tokens = _normalize_tokens(f"{item.get('title', '')} {raw_snip}")
                hits = _find_ngram_overlaps(s_tokens, ref_tokens, ngram_size=ngram_size)
                if hits:
                    flagged.append({
                        "paragraph": p_idx,
                        "sentence_preview": sent[:110] + ("..." if len(sent) > 110 else ""),
                        "source_type": wiki_host,
                        "source_title": str(item.get("title") or ""),
                        "source_ref": f"https://{wiki_host}/wiki/{urllib.parse.quote(str(item.get('title') or '').replace(' ', '_'))}",
                        "matched_ngrams": hits[:3],
                    })
                    break

    fails: list[str] = []
    warnings: list[str] = []
    if api_successes == 0:
        warnings.append(
            "Pre-Turnitin --web-check could not reach OpenAlex/Wikipedia (offline or network restricted). "
            "Local boilerplate, quote-share, self-overlap, and --check-sources gates still ran."
        )
        return fails, warnings, {
            "web_check_status": "offline_or_blocked",
            "web_sampled_sentences": len(sampled),
            "estimated_web_similarity_pct": None,
            "web_flagged_sentences": [],
        }

    est_pct = round((len(flagged) / max(len(sampled), 1)) * 100.0, 1)
    if flagged:
        details = "; ".join(
            f"P{f['paragraph']} vs {f['source_type']} ('{f['matched_ngrams'][0]}')"
            for f in flagged[:4]
        )
        fails.append(
            f"PRE-TURNITIN WEB OVERLAP ({len(flagged)}/{len(sampled)} sampled sentences, est. {est_pct}%): {details}. "
            "Enter Auto-Rewrite Loop: rewrite flagged sentences structurally using multi-source synthesis and re-run!"
        )

    return fails, warnings, {
        "web_check_status": "completed",
        "web_wiki_endpoint": wiki_host,
        "web_sampled_sentences": len(sampled),
        "estimated_web_similarity_pct": est_pct,
        "web_flagged_sentences": flagged,
    }


def audit_strict_originality(
    paragraphs: list[str],
    sources_path: Path | None = None,
    ngram_size: int = 6,
    web_check: bool = False,
    web_sample: int = 8,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Checks 42 Turnitin boilerplate clichés, quote-share, internal self-overlap, local 6-gram sources, and optional free OpenAlex/Wikipedia web check."""
    fails: list[str] = []
    warnings: list[str] = []
    full_text = "\n".join(paragraphs)

    # 1. Textbook methodology boilerplate detector (42 ID + EN patterns)
    bp_hits: list[str] = []
    for p_idx, para in enumerate(paragraphs, start=1):
        for label, pat in TURNITIN_BOILERPLATE_PATTERNS:
            m = pat.search(para)
            if m:
                bp_hits.append(f"P{p_idx} [{label}]")
    if bp_hits:
        fails.append(
            f"TURNITIN BOILERPLATE RISK ({len(bp_hits)} hit(s)): " + "; ".join(bp_hits[:5]) +
            ". Rewrite operationally for your specific study instead of copying textbook definitions!"
        )

    # 2. Direct-quote word share ceiling (<= 5% for publication-tier manuscripts)
    quoted_spans = re.findall(r'["“]([^"”]{15,})["”]', full_text)
    quoted_words = sum(len(q.split()) for q in quoted_spans)
    total_words = max(len(full_text.split()), 1)
    quote_pct = round((quoted_words / total_words) * 100.0, 1)
    if total_words >= 300 and quote_pct > 5.0:
        warnings.append(
            f"Direct quotation share is {quote_pct}% (target <= 5% for low-similarity publications). "
            "Convert non-statutory quotes into original multi-source synthesis."
        )

    # 3. Internal self-overlap (exact duplicate sentences >= 12 words across chapters/Abstract/Conclusion)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", full_text) if len(s.split()) >= 12]
    seen_sent: dict[str, int] = {}
    dup_sentences: list[str] = []
    for s in sentences:
        norm = " ".join(_normalize_tokens(s))
        if len(norm.split()) < 12:
            continue
        seen_sent[norm] = seen_sent.get(norm, 0) + 1
        if seen_sent[norm] == 2:
            dup_sentences.append(s[:85] + ("..." if len(s) > 85 else ""))
    if dup_sentences:
        warnings.append(
            f"Internal self-overlap: {len(dup_sentences)} identical sentence(s) repeated verbatim across sections "
            f"(e.g., \"{dup_sentences[0]}\"). Rephrase Abstract/Discussion/Conclusion distinctly."
        )

    # 4. External 6-gram overlap check against supplied source files / prior thesis
    source_overlaps: list[dict[str, Any]] = []
    if sources_path is not None and sources_path.exists():
        ms_tokens = _normalize_tokens(full_text)
        ms_ngrams = {
            tuple(ms_tokens[i : i + ngram_size])
            for i in range(max(0, len(ms_tokens) - ngram_size + 1))
        }
        src_files = [sources_path] if sources_path.is_file() else [
            p for p in sources_path.rglob("*") if p.is_file() and p.suffix.lower() in {".txt", ".md", ".qmd", ".tex", ".docx"}
        ]
        for sf in src_files[:30]:
            s_tokens = _normalize_tokens(_extract_plain_text(sf))
            if len(s_tokens) < ngram_size:
                continue
            matched = []
            for i in range(len(s_tokens) - ngram_size + 1):
                ng = tuple(s_tokens[i : i + ngram_size])
                if ng in ms_ngrams:
                    matched.append(" ".join(ng))
            if matched:
                unique_hits = list(dict.fromkeys(matched))
                source_overlaps.append({"source": sf.name, "matched_ngrams": len(unique_hits), "samples": unique_hits[:3]})
        if source_overlaps:
            summary = "; ".join(f"{o['source']} ({o['matched_ngrams']} {ngram_size}-grams, e.g. '{o['samples'][0]}')" for o in source_overlaps[:4])
            fails.append(
                f"SOURCE {ngram_size}-GRAM OVERLAP DETECTED: {summary}. "
                "Rewrite matched spans using original structural synthesis with proper attribution."
            )

    # 5. Optional Free Pre-Turnitin Web Check (OpenAlex + Wikipedia)
    web_stats: dict[str, Any] = {}
    if web_check:
        w_fails, w_warns, web_stats = _run_free_web_similarity_check(
            paragraphs, max_samples=max(1, min(web_sample, 20)), ngram_size=ngram_size
        )
        fails.extend(w_fails)
        warnings.extend(w_warns)

    # Compute overall Pre-Turnitin risk band
    web_pct = web_stats.get("estimated_web_similarity_pct") or 0.0
    if fails or web_pct > 20.0:
        risk_band = "HIGH (>20% or blocking overlap — AUTO-REWRITE REQUIRED)"
    elif web_pct > 12.0 or quote_pct > 5.0 or len(dup_sentences) > 1:
        risk_band = "MODERATE (12-20% — polish recommended)"
    elif web_pct > 5.0 or len(dup_sentences) == 1:
        risk_band = "LOW (5-12% — safe for most venues)"
    else:
        risk_band = "VERY LOW (<5% — publication-ready)"

    out_stats: dict[str, Any] = {
        "boilerplate_hits": len(bp_hits),
        "direct_quote_pct": quote_pct,
        "internal_duplicate_sentences": len(dup_sentences),
        "source_overlap_files": len(source_overlaps),
        "pre_turnitin_risk_band": risk_band,
    }
    out_stats.update(web_stats)
    return fails, warnings, out_stats


def _force_rpr_monochrome_and_font(r_pr: ET.Element, target_font: str) -> int:
    """Forces 4-slot font and #000000 color on a w:rPr element, stripping theme overrides."""
    fixes = 0
    r_fonts = r_pr.find("w:rFonts", NS)
    if r_fonts is None:
        r_fonts = ET.SubElement(r_pr, qn("rFonts"))
        fixes += 1

    for slot in ("ascii", "hAnsi", "eastAsia", "cs"):
        if r_fonts.get(qn(slot)) != target_font:
            r_fonts.set(qn(slot), target_font)
            fixes += 1

    for theme_attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        if qn(theme_attr) in r_fonts.attrib:
            del r_fonts.attrib[qn(theme_attr)]
            fixes += 1

    color_el = r_pr.find("w:color", NS)
    if color_el is None:
        color_el = ET.SubElement(r_pr, qn("color"))
        color_el.set(qn("val"), "000000")
        fixes += 1
    else:
        val = (color_el.get(qn("val")) or "").upper()
        if val not in {"000000", "AUTO"} or qn("themeColor") in color_el.attrib:
            color_el.set(qn("val"), "000000")
            fixes += 1
        for attr in ("themeColor", "themeTint", "themeShade"):
            if qn(attr) in color_el.attrib:
                del color_el.attrib[qn(attr)]
                fixes += 1

    highlight = r_pr.find("w:highlight", NS)
    if highlight is not None:
        r_pr.remove(highlight)
        fixes += 1

    shd = r_pr.find("w:shd", NS)
    if shd is not None:
        r_pr.remove(shd)
        fixes += 1

    return fixes


def _make_border(tag: str, val: str, sz: str = "6", color: str = "000000") -> ET.Element:
    el = ET.Element(qn(tag))
    el.set(qn("val"), val)
    if val != "none":
        el.set(qn("sz"), sz)
        el.set(qn("space"), "0")
        el.set(qn("color"), color)
    return el


def _apply_open_table_borders(tbl: ET.Element) -> int:
    """Converts any Word table into a pure black-and-white open-border academic table (Tabel Terbuka)."""
    fixes = 0
    tbl_pr = tbl.find("w:tblPr", NS)
    if tbl_pr is None:
        tbl_pr = ET.Element(qn("tblPr"))
        tbl.insert(0, tbl_pr)

    # Remove table style look overrides that inject colored banding
    tbl_borders = tbl_pr.find("w:tblBorders", NS)
    if tbl_borders is not None:
        tbl_pr.remove(tbl_borders)
    tbl_borders = ET.SubElement(tbl_pr, qn("tblBorders"))
    tbl_borders.append(_make_border("top", "single", "8"))
    tbl_borders.append(_make_border("left", "none"))
    tbl_borders.append(_make_border("bottom", "single", "8"))
    tbl_borders.append(_make_border("right", "none"))
    tbl_borders.append(_make_border("insideH", "none"))
    tbl_borders.append(_make_border("insideV", "none"))
    fixes += 1

    rows = tbl.findall("w:tr", NS)
    for r_idx, tr in enumerate(rows):
        tr_pr = tr.find("w:trPr", NS)
        if tr_pr is None:
            tr_pr = ET.Element(qn("trPr"))
            tr.insert(0, tr_pr)
        if tr_pr.find("w:cantSplit", NS) is None:
            ET.SubElement(tr_pr, qn("cantSplit"))
        if r_idx == 0 and len(rows) > 1 and tr_pr.find("w:tblHeader", NS) is None:
            ET.SubElement(tr_pr, qn("tblHeader"))

        for tc in tr.findall("w:tc", NS):
            tc_pr = tc.find("w:tcPr", NS)
            if tc_pr is None:
                tc_pr = ET.Element(qn("tcPr"))
                tc.insert(0, tc_pr)
            # Strip any colored cell shading
            shd = tc_pr.find("w:shd", NS)
            if shd is not None:
                tc_pr.remove(shd)
                fixes += 1
            tc_borders = tc_pr.find("w:tcBorders", NS)
            if tc_borders is not None:
                tc_pr.remove(tc_borders)
            if r_idx == 0:
                tc_borders = ET.SubElement(tc_pr, qn("tcBorders"))
                tc_borders.append(_make_border("top", "single", "8"))
                tc_borders.append(_make_border("bottom", "single", "6"))
                tc_borders.append(_make_border("left", "none"))
                tc_borders.append(_make_border("right", "none"))
    return fixes


def sanitize_docx_to_output(
    src_path: Path,
    out_path: Path,
    target_font: str = "Times New Roman",
    open_tables: bool = True,
) -> int:
    """Safely writes a sanitized copy of .docx to out_path (never mutating src_path unless explicitly equal)."""
    total_fixes = 0
    tmp_fd, tmp_name = tempfile.mkstemp(suffix=".docx")
    import os
    os.close(tmp_fd)
    tmp_path = Path(tmp_name)

    xml_targets_re = re.compile(r"^word/(document|styles|header\d*|footer\d*|footnotes|endnotes)\.xml$")

    try:
        with zipfile.ZipFile(src_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if not xml_targets_re.match(item.filename):
                    if item.filename == "word/settings.xml":
                        s_root = ET.fromstring(raw)
                        if s_root.find("w:updateFields", NS) is None:
                            uf = ET.SubElement(s_root, qn("updateFields"))
                            uf.set(qn("val"), "true")
                            total_fixes += 1
                            raw = ET.tostring(s_root, encoding="utf-8", xml_declaration=True)
                    zout.writestr(item, raw)
                    continue

                root = ET.fromstring(raw)

                if item.filename == "word/styles.xml":
                    # 1. Fix docDefaults
                    doc_defs = root.find("w:docDefaults", NS)
                    if doc_defs is None:
                        doc_defs = ET.Element(qn("docDefaults"))
                        root.insert(0, doc_defs)
                    rpr_def = doc_defs.find("w:rPrDefault", NS)
                    if rpr_def is None:
                        rpr_def = ET.SubElement(doc_defs, qn("rPrDefault"))
                    r_pr = rpr_def.find("w:rPr", NS)
                    if r_pr is None:
                        r_pr = ET.SubElement(rpr_def, qn("rPr"))
                    total_fixes += _force_rpr_monochrome_and_font(r_pr, target_font)

                    # 2. Fix every paragraph/character/table style
                    for style in root.findall("w:style", NS):
                        st_rpr = style.find("w:rPr", NS)
                        if st_rpr is None:
                            st_rpr = ET.SubElement(style, qn("rPr"))
                        total_fixes += _force_rpr_monochrome_and_font(st_rpr, target_font)
                        # Remove paragraph background shading on styles
                        st_ppr = style.find("w:pPr", NS)
                        if st_ppr is not None:
                            p_shd = st_ppr.find("w:shd", NS)
                            if p_shd is not None:
                                st_ppr.remove(p_shd)
                                total_fixes += 1
                            # Remove colored paragraph borders (e.g. Word blue bottom border on Title/Headings)
                            p_bdr = st_ppr.find("w:pBdr", NS)
                            if p_bdr is not None:
                                for b_el in list(p_bdr):
                                    if qn("color") in b_el.attrib and b_el.get(qn("color"), "").upper() not in {"000000", "AUTO"}:
                                        b_el.set(qn("color"), "000000")
                                    if qn("themeColor") in b_el.attrib:
                                        del b_el.attrib[qn("themeColor")]
                else:
                    # Content XML: scrub every paragraph rPr, run rPr, paragraph shading, and table
                    for p in root.findall(".//w:p", NS):
                        p_pr = p.find("w:pPr", NS)
                        if p_pr is not None:
                            p_shd = p_pr.find("w:shd", NS)
                            if p_shd is not None:
                                p_pr.remove(p_shd)
                                total_fixes += 1
                            p_rpr = p_pr.find("w:rPr", NS)
                            if p_rpr is not None:
                                total_fixes += _force_rpr_monochrome_and_font(p_rpr, target_font)

                    for r in root.findall(".//w:r", NS):
                        r_pr = r.find("w:rPr", NS)
                        if r_pr is None:
                            r_pr = ET.Element(qn("rPr"))
                            r.insert(0, r_pr)
                        total_fixes += _force_rpr_monochrome_and_font(r_pr, target_font)

                    for tc_pr in root.findall(".//w:tcPr", NS):
                        shd = tc_pr.find("w:shd", NS)
                        if shd is not None:
                            fill = (shd.get(qn("fill")) or "").upper()
                            if fill not in {"", "AUTO", "FFFFFF"}:
                                tc_pr.remove(shd)
                                total_fixes += 1

                    if open_tables and item.filename == "word/document.xml":
                        for tbl in root.findall(".//w:tbl", NS):
                            total_fixes += _apply_open_table_borders(tbl)

                new_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, new_bytes)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(tmp_path), str(out_path))
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)

    return total_fixes


def audit_docx_visual_tokens(path: Path, target_font: str) -> tuple[list[str], dict[str, Any]]:
    """Checks .docx XML for non-black colors, theme fonts, wrong fonts, or colored table cells."""
    fails: list[str] = []
    non_black_colors: set[str] = set()
    wrong_fonts: set[str] = set()
    theme_font_leaks = 0
    colored_cells = 0
    bullet_paragraphs = 0
    bold_bullet_leadins = 0
    paragraphs_text: list[str] = []

    with zipfile.ZipFile(path, "r") as zf:
        names = set(zf.namelist())
        for part in sorted(names):
            if not re.match(r"^word/(document|styles|header\d*|footer\d*)\.xml$", part):
                continue
            root = ET.fromstring(zf.read(part))

            for c_el in root.findall(".//w:color", NS):
                val = (c_el.get(qn("val")) or "").upper()
                has_theme = qn("themeColor") in c_el.attrib
                if (val and val not in {"000000", "AUTO"}) or has_theme:
                    non_black_colors.add(f"{val or 'theme'}{'(themeColor)' if has_theme else ''} in {part}")

            for hi_el in root.findall(".//w:highlight", NS):
                non_black_colors.add(f"highlight:{hi_el.get(qn('val'))} in {part}")

            for rf in root.findall(".//w:rFonts", NS):
                for t_attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
                    if qn(t_attr) in rf.attrib:
                        theme_font_leaks += 1
                for slot in ("ascii", "hAnsi"):
                    f_val = rf.get(qn(slot))
                    if f_val and f_val.lower() != target_font.lower():
                        # Allow symbol/math fonts only if explicitly math, otherwise flag
                        if f_val.lower() not in {"symbol", "cambria math"}:
                            wrong_fonts.add(f"{f_val} ({part})")

            for shd in root.findall(".//w:shd", NS):
                fill = (shd.get(qn("fill")) or "").upper()
                if fill and fill not in {"AUTO", "FFFFFF", "000000"}:
                    colored_cells += 1

            if part == "word/document.xml":
                body = root.find("w:body", NS)
                if body is not None:
                    for p in body.findall("w:p", NS):
                        txt = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
                        if txt:
                            paragraphs_text.append(txt)
                        p_pr = p.find("w:pPr", NS)
                        is_list = p_pr is not None and p_pr.find("w:numPr", NS) is not None
                        starts_bullet = bool(re.match(r"^[•\-–\*]\s+", txt))
                        if is_list or starts_bullet:
                            bullet_paragraphs += 1
                            # Check AI-slop bold lead-in inside list item: "**Label:** explanation"
                            runs = p.findall("w:r", NS)
                            if runs:
                                r0_pr = runs[0].find("w:rPr", NS)
                                r0_txt = "".join(t.text or "" for t in runs[0].findall("w:t", NS)).strip()
                                if r0_pr is not None and r0_pr.find("w:b", NS) is not None and ":" in r0_txt:
                                    bold_bullet_leadins += 1

    if non_black_colors:
        fails.append(
            f"COLOR VIOLATION: Found non-black text/heading colors ({', '.join(sorted(non_black_colors)[:6])}). "
            "Run with --fix-docx to force 100% #000000 black."
        )
    if theme_font_leaks > 0:
        fails.append(
            f"THEME FONT LEAK: Found {theme_font_leaks} w:rFonts element(s) with Calibri/Cambria theme attributes. "
            "Run with --fix-docx to strip theme fonts."
        )
    if wrong_fonts:
        fails.append(
            f"FONT VIOLATION: Expected '{target_font}', but found: {', '.join(sorted(wrong_fonts)[:6])}. "
            "Run with --fix-docx to unify fonts."
        )
    if colored_cells > 0:
        fails.append(
            f"COLORED SHADING VIOLATION: Found {colored_cells} colored table/paragraph shading element(s). "
            "Academic manuscripts must use monochrome open-border tables (--fix-docx --open-tables)."
        )

    meta = {
        "paragraphs_text": paragraphs_text,
        "bullet_paragraphs": bullet_paragraphs,
        "bold_bullet_leadins": bold_bullet_leadins,
    }
    return fails, meta


def audit_prose_and_evidence(
    paragraphs: list[str],
    is_docx: bool,
    bullet_count: int,
    bold_leadin_count: int,
    bib_path: Path | None,
    min_words: int,
) -> tuple[list[str], list[str], dict[str, Any]]:
    fails: list[str] = []
    warnings: list[str] = []

    full_text = "\n".join(paragraphs)
    words = full_text.split()
    word_count = len(words)

    # 1. AI-Slop Phrase Detection
    slop_hits: list[str] = []
    for p_idx, para in enumerate(paragraphs, start=1):
        for label, pattern in AI_SLOP_PATTERNS:
            m = pattern.search(para)
            if m:
                slop_hits.append(f"P{p_idx} [{label}]: \"{m.group(0)}\"")
        if is_docx:
            md_m = RAW_MARKDOWN_IN_DOCX_RE.search(para)
            if md_m:
                fails.append(f"RAW MARKDOWN LEAK IN DOCX (Paragraph {p_idx}): '{md_m.group(0)}' — format via Word runs/styles, never raw ** or ##!")
        em_m = EMOJI_RE.search(para)
        if em_m:
            fails.append(f"EMOJI IN ACADEMIC PROSE (Paragraph {p_idx}): '{em_m.group(0)}' is forbidden.")

    if slop_hits:
        fails.append(
            f"AI-SLOP CLICHÉ PHRASES DETECTED ({len(slop_hits)} hit(s)): " + " | ".join(slop_hits[:5])
        )

    # 2. Blog-Style Bullet Spam & Bold Lead-Ins
    total_p = max(len(paragraphs), 1)
    if not is_docx:
        bullet_count = sum(1 for p in paragraphs if re.match(r"^(?:[-*+]\s+|\d+\.\s+)", p))
        bold_leadin_count = sum(1 for p in paragraphs if re.match(r"^(?:[-*+]\s+|\d+\.\s+)\*\*[^*]+:\*\*", p))

    if bold_leadin_count >= 3:
        fails.append(
            f"AI-SLOP BLOG BULLETS: Found {bold_leadin_count} bullet items with '**Bold Title:** explanation' pattern. "
            "Rewrite into continuous, cohesive academic paragraphs!"
        )
    if total_p >= 12 and (bullet_count / total_p) > 0.28:
        fails.append(
            f"EXCESSIVE BULLET LISTS: {bullet_count} of {total_p} paragraphs ({bullet_count*100//total_p}%) are list items. "
            "Scholarly manuscripts require analytical paragraphs, not slide-deck bullet lists."
        )

    # 3. Em-Dash Overuse
    em_dashes = full_text.count("—")
    if word_count > 200 and (em_dashes / (word_count / 1000.0)) > 4.0:
        warnings.append(
            f"High em-dash ('—') frequency ({em_dashes} in {word_count} words). Replace AI-style em-dashes with commas, parentheses, or clauses."
        )

    # 4. Citations & Real Evidence Check
    citation_matches = CITATION_CUE_RE.findall(full_text)
    empirical_claims = EMPIRICAL_NUMBER_CLAIM_RE.findall(full_text)
    placeholders = PLACEHOLDER_RE.findall(full_text)

    if word_count >= 400 and len(citation_matches) == 0:
        fails.append(
            "ZERO CITATIONS DETECTED in manuscript >= 400 words. Every academic work must cite real verified sources (via scholar_cli.py)!"
        )
    if empirical_claims and len(citation_matches) == 0 and not placeholders:
        fails.append(
            f"UNVERIFIED DATA CLAIM RISK: Found {len(empirical_claims)} quantitative/sample claim(s) ({', '.join(empirical_claims[:3])}) "
            "with ZERO citations or [[DATA NEEDED]] markers. Never invent statistics!"
        )

    if bib_path is not None:
        if not bib_path.exists():
            fails.append(f"Bibliography file '{bib_path}' does not exist—run scholar_cli.py fetch-bib first!")
        else:
            bib_txt = bib_path.read_text(encoding="utf-8", errors="replace")
            bib_entries = len(re.findall(r"@\w+\s*\{", bib_txt))
            if bib_entries == 0:
                fails.append(f"Bibliography '{bib_path}' has 0 verified BibTeX entries!")

    if min_words > 0 and word_count < min_words:
        fails.append(
            f"SHALLOW DEPTH: Manuscript has only {word_count} words (minimum expected: {min_words}). Develop full theoretical & analytical depth."
        )

    if placeholders:
        warnings.append(
            f"Contains {len(placeholders)} explicit placeholder(s) ({', '.join(placeholders[:4])}) — keep labeled as DRAFT, not final."
        )

    stats = {
        "words": word_count,
        "paragraphs": len(paragraphs),
        "citation_cues_found": len(citation_matches),
        "bullet_paragraphs": bullet_count,
        "bold_bullet_leadins": bold_leadin_count,
        "em_dashes": em_dashes,
        "placeholders": len(placeholders),
    }
    return fails, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Hard-gate Academic Anti-Slop, Monochrome & Font Enforcer.")
    parser.add_argument("manuscript", type=Path, help="Path to .docx, .md, .qmd, .tex, or .typ manuscript")
    parser.add_argument("--font", default="Times New Roman", help="Required typeface (default: 'Times New Roman')")
    parser.add_argument("--fix-docx", action="store_true", help="Write a sanitized .docx copy forcing #000000 black & target font (preserves original file)")
    parser.add_argument("--output", type=Path, default=None, help="Output path for --fix-docx (default: <stem>_clean.docx)")
    parser.add_argument("--open-tables", action="store_true", help="With --fix-docx, convert all tables to monochrome Tabel Terbuka")
    parser.add_argument("--allow-color", action="store_true", help="Waive strict #000000 text check if target journal explicitly requires color")
    parser.add_argument("--strict-originality", action="store_true", help="Enable publication-tier 42-pattern Turnitin boilerplate, quote-share, and self-overlap checks (for theses, journals, grants, ISBN books)")
    parser.add_argument("--check-sources", type=Path, default=None, help="With --strict-originality, scan for 6-gram overlap against a reference source file or directory (e.g., prior thesis)")
    parser.add_argument("--web-check", action="store_true", help="Free Pre-Turnitin online check: sample sentences against OpenAlex scholarly abstracts and Wikipedia (zero API key)")
    parser.add_argument("--web-sample", type=int, default=8, help="Number of substantive sentences to sample for --web-check (default: 8, max: 20)")
    parser.add_argument("--bib", type=Path, default=None, help="Require verified references.bib file")
    parser.add_argument("--min-words", type=int, default=0, help="Enforce minimum word count threshold")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.manuscript.exists():
        print(f"ERROR: File not found: {args.manuscript}", file=sys.stderr)
        return 1

    is_docx = args.manuscript.suffix.lower() == ".docx"
    fixes_applied = 0
    audit_target = args.manuscript

    if is_docx and args.fix_docx:
        out_path = args.output or args.manuscript.with_name(f"{args.manuscript.stem}_clean.docx")
        if out_path.resolve() == args.manuscript.resolve():
            print(
                "ERROR: Refusing to overwrite original .docx in place. Omit --output (uses _clean.docx) or pass a distinct output path.",
                file=sys.stderr,
            )
            return 2
        fixes_applied = sanitize_docx_to_output(
            args.manuscript, out_path, target_font=args.font, open_tables=args.open_tables
        )
        audit_target = out_path

    all_fails: list[str] = []
    if is_docx:
        v_fails, meta = audit_docx_visual_tokens(audit_target, target_font=args.font)
        if args.allow_color:
            v_fails = [f for f in v_fails if not f.startswith(("COLOR VIOLATION", "COLORED SHADING"))]
        all_fails.extend(v_fails)
        paragraphs = meta["paragraphs_text"]
        b_cnt, bl_cnt = meta["bullet_paragraphs"], meta["bold_bullet_leadins"]
    else:
        raw_txt = args.manuscript.read_text(encoding="utf-8", errors="replace")
        raw_body = re.sub(r"\A---\r?\n.*?\r?\n---\r?\n", "", raw_txt, flags=re.S)
        paragraphs = [ln.strip() for ln in raw_body.splitlines() if ln.strip() and not ln.strip().startswith(("%", "//"))]
        b_cnt, bl_cnt = 0, 0

    p_fails, warnings, stats = audit_prose_and_evidence(
        paragraphs=paragraphs,
        is_docx=is_docx,
        bullet_count=b_cnt,
        bold_leadin_count=bl_cnt,
        bib_path=args.bib,
        min_words=args.min_words,
    )
    all_fails.extend(p_fails)

    if args.strict_originality or args.check_sources is not None or args.web_check:
        o_fails, o_warns, o_stats = audit_strict_originality(
            paragraphs,
            sources_path=args.check_sources,
            web_check=args.web_check,
            web_sample=args.web_sample,
        )
        all_fails.extend(o_fails)
        warnings.extend(o_warns)
        stats.update(o_stats)

    passed = len(all_fails) == 0
    report = {
        "source_file": str(args.manuscript),
        "audited_file": str(audit_target),
        "status": "PASS" if passed else "FAIL",
        "xml_fixes_applied": fixes_applied,
        "required_font": args.font,
        "stats": stats,
        "failures": all_fails,
        "warnings": warnings,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"# writie Academic Sloplint: `{audit_target.name}` -> **{'PASS' if passed else 'FAIL'}**\n")
        if fixes_applied:
            print(
                f"- **Safe Sanitized Copy Written:** `{audit_target}` (original preserved; "
                f"`{fixes_applied}` XML fixes applied for `#000000` black & `{args.font}`)"
            )
        print(
            f"- **Words:** `{stats['words']}` | **Paragraphs:** `{stats['paragraphs']}` | "
            f"**Citations:** `{stats['citation_cues_found']}` | **Bullets:** `{stats['bullet_paragraphs']}`"
        )
        if "pre_turnitin_risk_band" in stats:
            web_info = ""
            if stats.get("web_check_status") == "completed":
                web_info = f" | **Web Overlap:** `{stats['estimated_web_similarity_pct']}%` ({len(stats.get('web_flagged_sentences', []))}/{stats['web_sampled_sentences']} sampled)"
            print(
                f"- **Pre-Turnitin Risk:** `{stats['pre_turnitin_risk_band']}` | "
                f"**Boilerplate Hits:** `{stats['boilerplate_hits']}` | **Direct Quotes:** `{stats['direct_quote_pct']}%`{web_info}"
            )
        if all_fails:
            print("\n## BLOCKING FAILURES (Must Fix Before Delivery!)")
            for idx, f in enumerate(all_fails, 1):
                print(f"{idx}. [FAIL] {f}")
        if warnings:
            print("\n## Warnings")
            for w in warnings:
                print(f"- [WARN] {w}")
        if passed:
            print("\n- [PASS] Zero unauthorized colors, strict font compliance, zero AI-slop clichés, and citation presence verified.")

    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
