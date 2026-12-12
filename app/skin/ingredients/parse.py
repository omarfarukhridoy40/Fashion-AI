"""IC-1 / IC-3: reading a printed ingredient label. Pure functions."""

import re
import unicodedata

_DASHES = str.maketrans({"–": "-", "—": "-", "‐": "-", "‑": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
                         "০": "0", "১": "1", "২": "2", "৩": "3", "৪": "4", "৫": "5", "৬": "6", "৭": "7", "৮": "8", "৯": "9"})
_SPACES = re.compile(r"\s+")


def norm(name):
    """The comparable form of a name: NFKC, casefold, plain dashes and quotes, ASCII digits, single spaces."""
    text = unicodedata.normalize("NFKC", str(name or "")).casefold().translate(_DASHES)
    # Addendum B3: zero-width and other format characters (category Cf) are dropped; real lists contain them.
    if any(unicodedata.category(ch) == "Cf" for ch in text):
        text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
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
# Addendum B5: blends printed as one name. "(and)", "[and]" and "&" always join two names; a plain " and " only when
# the whole name is not known (the matcher tries the whole first).
_BLEND = re.compile(r"\s*(?:\(\s*and\s*\)|\[\s*and\s*\]|&)\s*|\s+and\s+", re.IGNORECASE)
# Formula and batch codes printed in the list ("[PR-017060]", "FIL B162919/3", "(Code F.I.L. D213768/2)"): not names.
_CODE = re.compile(r"(?:code\s+)?(?:f\.?\s?i\.?\s?l\.?\s*)?[a-z]{0,3}-?\s?[a-z]?\d{5,}(?:/\d+)?")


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


def _is_code(raw):
    text = norm(raw).strip("[]() ")
    return bool(_CODE.fullmatch(text)) and not _CI.search(text)


def blend_part(raw, position, may_contain):
    """One name of a blend, as an item of its own at the blend's position."""
    strength = _STRENGTH.search(raw)
    return {"raw": raw, "forms": _forms(raw), "position": position, "may_contain": may_contain, "parts": [],
            "strength": strength.group(0).replace(" ", "") if strength else ""}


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
            if _is_code(raw):
                continue
            strength = _STRENGTH.search(raw)
            forms = _forms(raw)
            if forms:
                parts = [p.strip(" .") for p in _BLEND.split(raw[:MAX_TOKEN_CHARS]) if p.strip(" .")]
                items.append({"raw": raw[:MAX_TOKEN_CHARS], "forms": forms, "position": len(items) + 1,
                              "strength": strength.group(0).replace(" ", "") if strength else "", "may_contain": bool(may_contain),
                              "parts": parts if len(parts) > 1 else []})
    return {"items": items, "truncated": truncated, "count": len(items)}
