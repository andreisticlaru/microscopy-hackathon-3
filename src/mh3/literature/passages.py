"""Cut a paper into passages (paragraphs with section and page) and rank them against a question.

Ranking is BM25: plain word statistics, free, fast and the same answer every time. No model is involved,
so the passages the agent sees do not depend on which LLM runs (fair between B2 and B3).
"""

from __future__ import annotations

import io
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass

from .settings import Settings

TEI = "{http://www.tei-c.org/ns/1.0}"


@dataclass
class Passage:
    pid: str            # "<paper key>/P<n>", unique per track, e.g. "W4392600809/P12"
    section: str
    page: int | None    # known only when the text came from a PDF
    text: str
    kind: str = "body"  # body | caption | abstract


# ------------------------------------------------------------------ parsing


def _clean(s: str) -> str:
    return " ".join((s or "").split())


def _text_of(el) -> str:
    """Text of an element, with a space between sentences (GROBID wraps each sentence in <s>)."""
    sentences = [el2 for el2 in el if el2.tag in (TEI + "s", "s")]
    if sentences:
        return _clean(" ".join("".join(s.itertext()) for s in sentences))
    return _clean("".join(el.itertext()))


def from_tei(xml: bytes) -> tuple[list[tuple[str, str, str]], list[str]]:
    """GROBID TEI (OpenAlex structured copy) -> [(section, text, kind)], section names in order."""
    root = ET.fromstring(xml)
    out, sections = [], []
    abstract = root.find(f".//{TEI}profileDesc/{TEI}abstract")
    if abstract is not None:
        for p in abstract.iter(TEI + "p"):
            if _text_of(p):
                out.append(("Abstract", _text_of(p), "abstract"))
    body = root.find(f".//{TEI}text/{TEI}body")
    if body is not None:
        for div in body.iter(TEI + "div"):
            head = div.find(TEI + "head")
            name = _clean(((head.get("n") or "") + " " + "".join(head.itertext())) if head is not None else "") or "Text"
            paras = [_text_of(p) for p in div.findall(TEI + "p")]
            paras = [p for p in paras if p]
            if name not in sections:
                sections.append(name)
            out += [(name, p, "body") for p in paras]
        for fig in body.iter(TEI + "figure"):
            head = fig.find(TEI + "head")
            desc = fig.find(TEI + "figDesc")
            if desc is not None and _text_of(desc):
                label = _clean("".join(head.itertext())).rstrip(" .,") if head is not None else "Figure"
                out.append((f"{label} caption", _text_of(desc), "caption"))
    return out, sections


def from_jats(xml: bytes) -> tuple[list[tuple[str, str, str]], list[str]]:
    """JATS XML (Springer Nature open access) -> [(section, text, kind)], section names."""
    root = ET.fromstring(xml)
    article = root if root.tag == "article" else root.find(".//article")
    if article is None:
        raise ValueError("no article in the JATS reply")
    out, sections = [], []
    for ab in article.findall(".//front//abstract"):
        for p in ab.iter("p"):
            if _clean("".join(p.itertext())):
                out.append(("Abstract", _clean("".join(p.itertext())), "abstract"))

    def walk(sec, prefix):
        title = sec.find("title")
        label = sec.find("label")
        name = _clean(" ".join(x for x in [(label.text if label is not None else ""),
                                            ("".join(title.itertext()) if title is not None else "")] if x)) or prefix
        if name not in sections:
            sections.append(name)
        for child in sec:
            if child.tag == "p" and _clean("".join(child.itertext())):
                out.append((name, _clean("".join(child.itertext())), "body"))
            elif child.tag == "sec":
                walk(child, name)
            elif child.tag in ("fig", "table-wrap"):
                cap = child.find("caption")
                lab = child.find("label")
                if cap is not None and _clean("".join(cap.itertext())):
                    out.append(((_clean(lab.text) if lab is not None and lab.text else "Figure") + " caption",
                                _clean("".join(cap.itertext())), "caption"))

    body = article.find("body")
    if body is not None:
        for sec in body.findall("sec"):
            walk(sec, "Text")
        loose = [p for p in body.findall("p") if _clean("".join(p.itertext()))]
        out += [("Text", _clean("".join(p.itertext())), "body") for p in loose]
    return out, sections


_HEADING = re.compile(r"^(?:\d{1,2}(?:\.\d{1,2}){0,3}\.?|[IVX]{1,4}\.)\s+[A-Z][A-Za-z0-9 ,\-:&/()]{2,70}$")
_REFERENCES = re.compile(r"^(?:\d{1,2}\.?\s+)?(References|Bibliography|REFERENCES|Acknowledg(e)?ments?)\s*$")


def pdf_pages(data: bytes) -> list[str]:
    """Text of each page. Needs pypdf (pip install pypdf); raises ValueError without it."""
    if not data.startswith(b"%PDF"):
        raise ValueError("not a PDF")
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("pypdf is not installed, so PDFs cannot be read (pip install pypdf)") from None
    try:
        return [(p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages]
    except Exception as e:  # broken or encrypted PDF
        raise ValueError(f"PDF could not be read: {type(e).__name__}") from None


def from_pdf_pages(pages: list[str]) -> tuple[list[tuple[str, str, str, int]], list[str]]:
    """PDF pages -> [(section, text, kind, page)], section names. Headings are found by their numbering."""
    out, sections, section = [], [], "Text"
    para: list[str] = []
    para_page = 1

    def flush():
        if para:
            out.append((section, _clean(" ".join(para)), "body", para_page))
            para.clear()

    for page_no, page in enumerate(pages, 1):
        for raw in page.splitlines():
            line = raw.strip()
            if _REFERENCES.match(line):
                flush()
                return _merge_short(out), sections
            if _HEADING.match(line) and len(line.split()) <= 10:
                flush()
                section = line
                sections.append(section)
                continue
            if not line:
                flush()
                continue
            if not para:
                para_page = page_no
            # join line-break hyphens, as in the skill's norm_text
            if para and para[-1].endswith("-") and line[:1].islower():
                para[-1] = para[-1][:-1] + line
            else:
                para.append(line)
            if line.endswith((".", ":", "?")) and sum(len(p.split()) for p in para) > 120:
                flush()
        flush()
    return _merge_short(out), sections


def _merge_short(items):
    """PDF text often breaks every line: merge pieces under 40 words with the next one of the same section."""
    merged = []
    for it in items:
        if merged and merged[-1][0] == it[0] and len(merged[-1][1].split()) < 40:
            prev = merged.pop()
            merged.append((prev[0], prev[1] + " " + it[1], prev[2], prev[3]))
        else:
            merged.append(it)
    return merged


def build(paper_key: str, items, settings: Settings) -> list[Passage]:
    """Number the pieces, drop skipped sections, split very long ones (verbatim, at sentence ends)."""
    passages, n, seen = [], 0, set()
    for it in items:
        section, text, kind = it[0], it[1], it[2]
        page = it[3] if len(it) > 3 else None
        if any(s in section.lower() for s in settings.skip_sections):
            continue
        key = " ".join(tokens(text))
        if key in seen:  # GROBID sometimes repeats a figure caption as body text
            continue
        seen.add(key)
        for chunk in _split_long(text, 250):
            n += 1
            passages.append(Passage(f"{paper_key}/P{n}", section, page, chunk, kind))
    return passages


def _split_long(text: str, max_words: int) -> list[str]:
    if len(text.split()) <= max_words:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text)
    chunks, cur = [], []
    for s in sentences:
        if cur and len(" ".join(cur + [s]).split()) > max_words:
            chunks.append(" ".join(cur))
            cur = []
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


# ------------------------------------------------------------------ ranking

_STOP = set("""a an and are as at be been by can could did do does for from had has have how i if in into is it its
of on or our over should so such than that the their them then there these they this those to under up was we were
what when where which while who whom why will with would you your use used using paper study work""".split())


def tokens(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in _STOP or len(w) < 2:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]  # light plural folding: "losses" -> "losse", "images" -> "image"
        out.append(w)
    return out


def section_list(sections: list[str], max_chars: int = 70) -> list[str]:
    """Section names for the model: no placeholders, no tables, overlong names cut."""
    out = []
    for name in sections:
        if name in ("Text", "Abstract") or re.match(r"^(Table|Figure|Fig\.)\s*\d", name):
            continue
        out.append(name if len(name) <= max_chars else name[: max_chars - 3].rstrip() + " [cut]")
    return out


def rank(passages: list[Passage], question: str, settings: Settings, section: str | None = None,
         k1: float = 1.5, b: float = 0.75) -> tuple[list[Passage], str]:
    """Best passages for the question (BM25 x section bonus). Returns (passages, note for the model)."""
    note = ""
    pool = passages
    if section:
        wanted = section.lower().strip()
        pool = [p for p in passages if wanted in p.section.lower()]
        if not pool:
            pool, note = passages, f'No section matches "{section}", so the whole paper was searched.'
    q = tokens(question or "")
    docs = [tokens(p.section + " " + p.text) for p in pool]
    if not pool:
        return [], note
    if not q:
        return pool[: settings.passages_per_read], note or "No question given: passages are in reading order."
    avg = sum(len(d) for d in docs) / len(docs) or 1.0
    df = Counter(w for d in docs for w in set(d))
    n = len(docs)
    scored = []
    for p, d in zip(pool, docs):
        tf = Counter(d)
        score = 0.0
        for w in set(q):
            if w in tf:
                idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
                score += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(d) / avg))
        bonus = max([v for k, v in settings.section_bonus.items() if k in p.section.lower()] or [1.0])
        scored.append((score * bonus, p))
    order = sorted(range(len(scored)), key=lambda i: (-scored[i][0], i))
    best = [scored[i][1] for i in order if scored[i][0] > 0][: settings.passages_per_read]
    if not best:
        return pool[: settings.passages_per_read], note or "No passage shares a word with the question: passages are in reading order."
    return best, note


def fit_words(passages: list[Passage], max_words: int) -> list[Passage]:
    """Keep whole passages, best first, until the word budget is used. Text is never cut or changed."""
    kept, used = [], 0
    for p in passages:
        w = len(p.text.split())
        if kept and used + w > max_words:
            continue
        kept.append(p)
        used += w
    return kept
