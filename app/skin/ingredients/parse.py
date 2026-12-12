"""IC-1 / IC-3: reading a printed ingredient label. Pure functions."""

import re
import unicodedata

_DASHES = str.maketrans({"–": "-", "—": "-", "‐": "-", "‑": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
                         "০": "0", "১": "1", "২": "2", "৩": "3", "৪": "4", "৫": "5", "৬": "6", "৭": "7", "৮": "8", "৯": "9"})
_SPACES = re.compile(r"\s+")


def norm(name):
    """The comparable form of a name: NFKC, casefold, plain dashes and quotes, ASCII digits, single spaces."""
    # QA-2 (CrossHair): NFKC again after casefold; casefold can leave a sequence that is not NFKC ("ῢ".upper()), and then
    # norm was not idempotent. Latin and Bangla text is unchanged.
    text = unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", str(name or "")).casefold()).translate(_DASHES)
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
_LIST_SEPARATOR = re.compile(r"[,;•·|，।]")
# IC-8 B7: the US drug-facts layout ("Active Ingredient(s) ... Purpose ... Inactive Ingredients: ...").
_ACTIVE_HEADING = re.compile(r"\bactive\s+ingredients?\b\s*:?", re.IGNORECASE)
_INACTIVE_HEADING = re.compile(r"\binactive\s+ingredients?\b\s*:?", re.IGNORECASE)
_PURPOSE = re.compile(r"\(\s*(?:sunscreen|sun\s+screen)\s*\)|\b(?:purposes?|skin\s+lighteners?|skin\s+protectants?|sun\s*screens?)\b"
                      r"|\bu\.?\s?s\.?\s?p\.?(?![\w])|\.{2,}|…", re.IGNORECASE)
_ACTIVE_STRENGTH = re.compile(r"(?<![\d.,])\d{1,3}(?:\.\d{1,3})? ?%")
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


def plain_name(raw):
    """One listed name without its strength, normalised ("Salicylic Acid 2%" -> "salicylic acid")."""
    return norm(_STRENGTH.sub("", str(raw or "")[:MAX_TOKEN_CHARS]))


def _is_code(raw):
    text = norm(raw).strip("[]() ")
    return bool(_CODE.fullmatch(text)) and not _CI.search(text)


def blend_part(raw, position, may_contain):
    """One name of a blend, as an item of its own at the blend's position."""
    strength = _STRENGTH.search(raw)
    return {"raw": raw, "forms": _forms(raw), "position": position, "may_contain": may_contain, "parts": [],
            "strength": strength.group(0).replace(" ", "") if strength else ""}


def _without_footnotes(text):
    """
    Footnote lines ("*organic", "† certified") are not names. IC-8 B6: a marked line is a footnote only if it is not
    the first non-empty line and has no list separator, so a list whose first name carries a marker is still read.
    """
    lines, first = [], True
    for line in text.splitlines():
        if line.strip():
            if not first and _FOOTNOTE.match(line) and not _LIST_SEPARATOR.search(line):
                continue
            first = False
        lines.append(line)
    return "\n".join(lines)


def _drug_facts(text):
    """
    IC-8 B7: the US drug-facts layout. "Active Ingredients ... Purpose. Name U.S.P. 2% ... Skin Lightener. Inactive
    Ingredients: Water, ..." -> "Name 2%, Water, ...": each active is a name with its strength, the purpose words are
    dropped, and the inactive list follows. Any other text (no "Inactive" heading, no strengths) is returned as it is.
    """
    active = _ACTIVE_HEADING.search(text)
    if not active:
        inactive = _INACTIVE_HEADING.match(text.lstrip())
        return text.lstrip()[inactive.end():] if inactive else text
    inactive = _INACTIVE_HEADING.search(text, active.end())
    if not inactive:            # without the second heading we can't tell where the actives end: read it as printed
        return text
    part = text[active.end():inactive.start()]
    names, start = [], 0
    for strength in _ACTIVE_STRENGTH.finditer(part):
        name = _PURPOSE.sub(" ", part[start:strength.start()]).strip(" .:;,-\t\r\n")
        start = strength.end()
        if re.search(r"[^\W\d_]", name):
            names.append(f"{_SPACES.sub(' ', name)} {strength.group(0).replace(' ', '')}")
    if not names:
        return text
    before = text[:active.start()].strip(" .,;:\t\r\n")
    return ", ".join([before] * bool(before) + names + [text[inactive.end():]])


def split_label(text):
    """
    A printed ingredient label -> {"items": [{"raw", "forms", "position", "strength", "may_contain"}], "truncated", "count"}.
    Order is kept; position counts from 1. "May contain" (+/-) colours and what follows are marked may_contain.
    """
    text = str(text or "")
    truncated = len(text) > MAX_INCI_CHARS
    text = text[:MAX_INCI_CHARS]
    text = _LEAD.sub("", _drug_facts(_without_footnotes(text)), count=1)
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
