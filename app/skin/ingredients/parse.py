"""IC-1 / IC-3: reading a printed ingredient label. Pure functions."""

import re
import unicodedata

_DASHES = str.maketrans({"–": "-", "—": "-", "‐": "-", "‑": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
                         "০": "0", "১": "1", "২": "2", "৩": "3", "৪": "4", "৫": "5", "৬": "6", "৭": "7", "৮": "8", "৯": "9"})
_SPACES = re.compile(r"\s+")


def norm(name):
    """The comparable form of a name: NFKC, casefold, plain dashes and quotes, ASCII digits, single spaces."""
    text = unicodedata.normalize("NFKC", str(name or "")).casefold().translate(_DASHES)
    return _SPACES.sub(" ", text).strip(" .*†‡")


MAX_INCI_CHARS = 5000
MAX_TOKENS = 300            # TR-1 limits: a cut list is reported, never silent
MAX_TOKEN_CHARS = 100

_LEAD = re.compile(r"^\s*(?:ingredients?|inci|composition|contains|উপাদান(?:সমূহ)?|উপকরণ)\s*[:/\-]\s*", re.IGNORECASE)
_MAY_CONTAIN = re.compile(r"\[\s*\+/-|\(\s*\+/-\s*\)|\+/-|±|\bmay contain\b\s*:?", re.IGNORECASE)
# Commas split names, except a comma between digits (1,2-hexanediol).
_SPLIT = re.compile(r"(?:,(?!\d)|(?<!\d),|[;\n•·|，।])+")
_STRENGTH = re.compile(r"(?<![\d.,])\d{1,4}(?:[.,]\d{1,3})? ?%")     # bounded: no quadratic backtracking
_BRACKETS = re.compile(r"[(\[]([^()\[\]]*)[)\]]")
_CI = re.compile(r"\bc\.?\s?i\.?\s?(\d{5})\b")
_FOOTNOTE = re.compile(r"^\s*[*†‡]")


def _forms(raw):
    """The ways one listed name can be matched: whole, without brackets, each bracketed part, slash parts, CI number."""
    text = norm(_STRENGTH.sub("", raw[:MAX_TOKEN_CHARS]))
    text = text.replace("(", " (").replace("[", " [")
    inner = [norm(part) for part in _BRACKETS.findall(text) if norm(part)]
    outer = norm(_BRACKETS.sub(" ", text).replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " "))
    both = norm(re.sub(r"[()\[\]]", " ", text))
    forms = [outer, *inner, both]
    for form in list(forms):
        if "/" in form:
            forms += [norm(part) for part in form.split("/") if norm(part)]
        ci = _CI.search(form)
        if ci:
            forms.append(f"ci {ci.group(1)}")
    return [f for f in dict.fromkeys(forms) if f]


def split_label(text):
    """
    A printed ingredient label -> {"items": [{"raw", "forms", "position", "strength", "may_contain"}], "truncated", "count"}.
    Order is kept; position counts from 1. "May contain" (+/-) colours and what follows are marked may_contain.
    """
    text = str(text or "")
    truncated = len(text) > MAX_INCI_CHARS
    text = text[:MAX_INCI_CHARS]
    lines = [line for line in text.splitlines() if not _FOOTNOTE.match(line)]
    text = _LEAD.sub("", "\n".join(lines), count=1)
    parts = _MAY_CONTAIN.split(text, maxsplit=1)
    items = []
    for may_contain, chunk in enumerate(parts):
        for token in _SPLIT.split(chunk):
            raw = token.strip(" .\t\r")
            if not raw or not re.search(r"\w", raw):
                continue
            if len(items) >= MAX_TOKENS:
                truncated = True
                break
            strength = _STRENGTH.search(raw)
            forms = _forms(raw)
            if forms:
                items.append({"raw": raw[:MAX_TOKEN_CHARS], "forms": forms, "position": len(items) + 1,
                              "strength": strength.group(0).replace(" ", "") if strength else "", "may_contain": bool(may_contain)})
    return {"items": items, "truncated": truncated, "count": len(items)}
