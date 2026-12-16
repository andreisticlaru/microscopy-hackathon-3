"""The quote check: plain code, no model. A quote passes only if it is word for word in a passage
this track was actually served. Same rules as the quote gate of Nick's literature-search skill."""

from __future__ import annotations

import re
import unicodedata

_DASHES = str.maketrans({c: "-" for c in "‐‑‒–—―−"})
_QUOTES = str.maketrans({"‘": "'", "’": "'", "‚": "'", "‛": "'",
                         "“": '"', "”": '"', "„": '"', "‟": '"'})
ELLIPSIS = re.compile(r"(\.\.\.|…|\[\s*\.\.\.\s*\]|\[\s*…\s*\])")
OWN_REASONING = "own reasoning"


def norm_text(s: str, join_hyphen: bool = True) -> str:
    """The ONLY normalisations allowed: Unicode compatibility (ligatures), soft hyphens, dash and quote
    variants, line-break hyphenation, whitespace. No case folding, no word changes."""
    s = unicodedata.normalize("NFKC", s)
    s = re.sub("­\\s*", "", s)
    s = s.translate(_DASHES).translate(_QUOTES)
    s = re.sub(r"(?<=\w)-[ \t]*\r?\n[ \t]*(?=\w)", "" if join_hyphen else "-", s)
    return " ".join(s.split())


def match_quote(quote: str, text: str) -> tuple[str | None, str | None]:
    """('exact' | 'normalized', None) if the quote is in the text, else (None, reason)."""
    if ELLIPSIS.search(quote):
        return None, "the quote contains an ellipsis; quote one continuous piece of text"
    quote = " ".join(quote.split())
    if quote in text:
        return "exact", None
    q = norm_text(quote)
    for jh in (True, False):
        if q and q in norm_text(text, jh):
            return "normalized", None
    return None, "the quote is not word for word in that passage"


def is_own_reasoning(item) -> bool:
    if isinstance(item, str):
        return item.strip().lower() == OWN_REASONING
    return isinstance(item, dict) and ("own_reasoning" in item or
                                       str(item.get("source", "")).strip().lower() == OWN_REASONING)
