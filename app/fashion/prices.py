"""
FA-13 (decision N-9): checked shop prices, shown where the Needs Planner and the Suit Studio name an item.

Pure: no models. Rows come from db_access.get_item_prices() (the active ItemPrice rows, keyed by key()).

Display rules (run-sprint-10.md, FA-13; handbook doc 10):
- "checked Dec 2026" from date_observed when it is a plain YYYY-MM-DD or YYYY-MM; any other text ("2021-2022",
  "c. 2021-11") is shown as it is. The source link is the row's first web address.
- Observed before 2025 (the earliest year written in date_observed), or confidence low or low-medium: "approximate,
  older price".
- VAT-exclusive brand prices (the CSV says "+ VAT") say "about".
- No row for the item, clothing set and tier: "price not checked yet" plus the shop search links. Never a number.
- Bangla digits in Bangla. Taka as IC-10: "Tk" in English, "৳" in the Bangla translation.
"""

import datetime
import re
from urllib.parse import urlparse

from django.utils import formats, translation
from django.utils.translation import gettext, gettext_noop

OLDER_BEFORE = 2025
LOW_CONFIDENCE = ("low", "low-medium")
VAT_PATTERN = re.compile(r"\+\s*VAT\b", re.IGNORECASE)
_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
_YEAR = re.compile(r"(?<!\d)(19|20)\d{2}(?!\d)")
_YEAR_MONTH = re.compile(r"(\d{4})-(\d{2})(?:-(\d{2}))?")

# Which clothing-set rows serve a profile's clothing set, best first. A "men (unisex)" row serves women when the item
# has no women's row (the sweater, hoodie and sneaker rows sample women's items too); a "men" row never does.
GENDER_ROWS = {"men": ("men", "men (unisex)", "men & women"), "women": ("women", "men & women", "men (unisex)")}

# Needs Planner capsule item key -> the CSV item it is priced by. Items not listed have no checked price yet.
CAPSULE_ITEMS = {
    "formal_shirt": "Shirt (formal/casual)",
    "casual_shirt": "Shirt (formal/casual)",
    "chinos": "Trousers (formal/chino/jeans)",
    "formal_trouser": "Trousers (formal/chino/jeans)",
    "jeans": "Trousers (formal/chino/jeans)",
    "sweater": "Sweater",
    "jacket_light": "Winter jacket",
    "hoodie": "Hoodie",
    "abaya": "Abaya / burqa",
    "panjabi_cotton": "Panjabi",
    "panjabi_festive": "Panjabi",
    "kurti": "Kurti",
    "three_piece_daily": "Salwar kameez 3-piece",
    "three_piece_festive": "Salwar kameez 3-piece",
    "saree_cotton": "Saree",
    "saree_festive": "Saree",
    "hijab": "Hijab",
    "formal_shoe_men": "Formal shoes",
    "loafers": "Casual shoes / sneakers",
    "sneakers": "Casual shoes / sneakers",
    "women_flats": "Flats (ballerina/pump/loafer)",
    "sandal_everyday": "Sandals",
}

# Suit Studio: (key, CSV item, label). All men's rows.
SUIT_ITEMS = (
    ("fabric", "Tailored suit (Dhaka) - fabric for 2-piece", gettext_noop("Cloth for a 2-piece suit")),
    ("stitching_two", "Tailored suit (Dhaka) - stitching 2-piece", gettext_noop("Stitching, 2-piece")),
    ("stitching_three", "Tailored suit (Dhaka) - stitching 3-piece (with waistcoat)", gettext_noop("Stitching, 3-piece (with waistcoat)")),
    ("total", "Tailored suit (Dhaka) - total fabric + stitching", gettext_noop("Cloth and stitching together")),
    ("ready_made", "Ready-made suit (comparison)", gettext_noop("Ready-made suit, to compare")),
)
# The search link for a suit item without a checked price: the planner's shop links for this pseudo item.
SUIT_SEARCH = {"category": "outer", "search": "men suit"}

TEXTS = {
    "range": gettext_noop("Tk %(low)s to %(high)s"),
    "range_about": gettext_noop("about Tk %(low)s to %(high)s"),
    "checked": gettext_noop("checked %(date)s"),
    "older": gettext_noop("approximate, older price"),
    "not_checked": gettext_noop("price not checked yet"),
    "source": gettext_noop("source"),
    "shop_prices": gettext_noop("Shop prices:"),
    "shop_price_column": gettext_noop("Shop price"),
    "suit_heading": gettext_noop("What a suit costs in Dhaka"),
    "suit_intro": gettext_noop("Prices seen in shops and in news reports, for the %(tier)s budget. Shop prices change; "
                               "older figures are likely higher today."),
    "about_note": gettext_noop("\"about\": the brand adds VAT at checkout."),
}


def key(item, gender, tier):
    return f"{item}|{gender}|{tier}"


def find(table, item, gender, tier):
    """The row for a CSV item, a profile clothing set (men/women) and a tier, or None."""
    if not item:
        return None
    for row_gender in GENDER_ROWS.get(gender, ()):
        row = table.get(key(item, row_gender, tier))
        if row is not None:
            return row
    return None


def vat_exclusive(*texts):
    """True when the CSV text says the prices are "+ VAT" (brand list prices before VAT)."""
    return any(VAT_PATTERN.search(text or "") for text in texts)


def _bangla():
    return (translation.get_language() or "").startswith("bn")


def digits(text):
    text = str(text)
    return text.translate(_BANGLA_DIGITS) if _bangla() else text


def _taka(value):
    return digits(f"{value:,}")


def checked_date(text):
    """ "Dec 2026" for a plain YYYY-MM-DD or YYYY-MM; any other text as it is (Bangla digits in Bangla)."""
    text = (text or "").strip()
    match = _YEAR_MONTH.fullmatch(text)
    if match and 1 <= int(match.group(2)) <= 12:
        return digits(formats.date_format(datetime.date(int(match.group(1)), int(match.group(2)), 1), "M Y"))
    return digits(text)


def is_older(row):
    years = [int(found.group(0)) for found in _YEAR.finditer(row.get("date_observed") or "")]
    if years and min(years) < OLDER_BEFORE:
        return True
    return (row.get("confidence") or "").strip().lower() in LOW_CONFIDENCE


def _source(urls):
    for url in urls or ():
        parsed = urlparse(url)
        if parsed.scheme in ("https", "http") and parsed.hostname:
            host = parsed.hostname
            return url, host[4:] if host.startswith("www.") else host
    return "", ""


def describe(row):
    """A checked row, in the active language."""
    older = is_older(row)
    url, label = _source(row.get("source_urls"))
    template = TEXTS["range_about"] if row.get("vat_exclusive") else TEXTS["range"]
    return {
        "checked": True,
        "tier": row.get("tier"),
        "low": row["low"],
        "high": row["high"],
        "currency": "BDT",
        "about": bool(row.get("vat_exclusive")),
        "older": older,
        "text": gettext(template) % {"low": _taka(row["low"]), "high": _taka(row["high"])},
        "checked_text": gettext(TEXTS["checked"]) % {"date": checked_date(row.get("date_observed"))},
        "date_observed": row.get("date_observed") or "",
        "older_text": gettext(TEXTS["older"]) if older else "",
        "source_url": url,
        "source_label": label,
    }


def not_checked(links):
    """No row: the words and the shop search links, never a number."""
    return {"checked": False, "text": gettext(TEXTS["not_checked"]), "links": list(links or [])}


def shop_price(table, item, gender, tier, links):
    row = find(table, item, gender, tier)
    return describe(row) if row is not None else not_checked(links)
