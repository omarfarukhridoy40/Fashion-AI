"""
IC-9: "Is this cream a steroid?" (run-sprint-10.md IC-9, under owner decisions N-15 and N-16; addendum "IC-9 (steroid check)").

The medicine entries (MedicineProduct, facts from a Bangladeshi drug database page) are searchable, never recommended and
never in a routine. This module is pure apart from gettext: the rows come in from skin.db_access.

- Search (owner rule c): a brand is found only by its exact full name, normalised ("Fusicort" is not "Fusicort Max",
  "Aristocort" is not "Aristocort Plus"). A generic steroid name finds every entry that contains it. A close spelling
  gives only "did you mean" brand names, never a steroid result.
- Owner rule d: brand names are never matched inside a pasted ingredient list (skin.ingredients.match reads generic
  names only).
- The texts say both sides (N-16) without commands (N-15): what the cream does fast, what long use does, and that a
  doctor's advice comes first. Never another medicine or a dose. A combination cream names its other ingredients in plain
  words, without advice. Healthcare review follow-up (12 Dec 2026): MAY_DO, RING_RASH, NOT_ROUTINE, the combination labels,
  the red-flag questions and the see-a-doctor lines were reviewed by the healthcare-reviewer; LONG_USE, PREGNANCY, STOPPING
  and RF_CLEAR stay PROVISIONAL. Every text still goes to the dermatologist after the soft launch (N-15).
- The red-flag check: four optional questions about a rash; any yes reads "It's worth showing this to a doctor" with the
  booking link (H1: the face, near the eyes, or a baby or young child is the fourth). Not the skin quiz; nothing is stored.
"""

import difflib
import re

from django.utils import translation
from django.utils.translation import gettext, gettext_noop

from ..rx_only import BRAND_GENERICS, ISOTRETINOIN_TERMS, PREGNANCY_UNSAFE_TERMS, RX_BRAND_TERMS, RX_ONLY_TERMS, RX_SOURCE, STEROID_TERMS, term_key
from .parse import norm

MEDICINE_LIMIT = 40             # rows shown for a generic name (clobetasol propionate alone has 114 entries)
DID_YOU_MEAN_CUTOFF = 0.8       # PROVISIONAL
MIN_QUERY = 4

STEROID_MEDICINE = gettext_noop("steroid medicine")
MEDICINE = gettext_noop("medicine")
MEDICINE_LABEL = gettext_noop("Caution: medicine")
# The addendum's exact sentences (IC-9 table), with the H4 detail of long use (healthcare-reviewer, 12 Dec 2026), then the IC-9
# review follow-up (H4 the effects of long use near the eyes and on the face, H5 pregnancy, L8 stopping): PROVISIONAL.
STEROID_WHAT = gettext_noop("This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised.")
MEDICINE_WHAT = gettext_noop("A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised.")
MAY_DO_TITLE = gettext_noop("What it may do")
MAY_DO = gettext_noop("It calms itch and redness, usually within days.")
TO_KNOW_TITLE = gettext_noop("What to know")
LONG_USE = gettext_noop("Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible "
                        "blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker "
                        "patches. Near the eyes, long use can raise eye pressure.")
RING_RASH = gettext_noop("On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the "
                         "rash is.")
STOPPING = gettext_noop("Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly.")
PREGNANCY = gettext_noop("Not suggested in pregnancy. If you are pregnant, could become pregnant or are breastfeeding, the doctor who "
                         "prescribed it can advise.")
OTHERS_TITLE = gettext_noop("Also in it")
NOT_ROUTINE = gettext_noop("A medicine, not a cosmetic: it is not part of the skincare routines we suggest.")

# The other ingredients of the combination creams in the list, in plain words (no advice).
GENERIC_KINDS = {
    "econazole nitrate": "antifungal", "nystatin": "antifungal", "clotrimazole": "antifungal", "miconazole nitrate": "antifungal",
    "terbinafine": "antifungal",
    "neomycin sulphate": "antibiotic", "neomycin sulfate": "antibiotic", "neomycin": "antibiotic", "fusidic acid": "antibiotic",
    "ofloxacin": "antibiotic", "gentamicin": "antibiotic", "gramicidin": "antibiotic",
    "ornidazole": "antimicrobial", "clioquinol": "antimicrobial",
    "salicylic acid": "peeling", "tretinoin": "retinoid", "tazarotene": "retinoid", "hydroquinone": "lightening",
    "calcipotriol": "vitamin_d",
}
KIND_LABELS = {
    "antifungal": gettext_noop("Antifungal (against fungal infections)"),
    "antibiotic": gettext_noop("Antibiotic (against bacteria)"),
    "antimicrobial": gettext_noop("Against germs (bacteria and others)"),
    "peeling": gettext_noop("Peeling acid (loosens thick, scaly skin)"),
    "retinoid": gettext_noop("Retinoid (a vitamin A medicine)"),
    "lightening": gettext_noop("Skin-lightening medicine"),
    "vitamin_d": gettext_noop("Vitamin D-like medicine"),      # L9
    "other": gettext_noop("Another medicine"),
}

RF_TITLE = gettext_noop("Using it on a rash?")
RF_INTRO = gettext_noop("Four quick questions about the rash. Your answers are not saved.")
RF_QUESTIONS = (
    ("ring", gettext_noop("Is it an itchy patch shaped like a ring or a circle?")),
    ("spreading", gettext_noop("Is it getting bigger or spreading?")),
    ("came_back", gettext_noop("Did it come back, or get worse, after using a cream?")),
    ("face_or_child", gettext_noop("Is it on the face or near the eyes, or on a baby or young child?")),     # H1
)
RF_YES_LABEL, RF_NO_LABEL = gettext_noop("Yes"), gettext_noop("No")
RF_SUBMIT = gettext_noop("See what it means")
RF_SEE_DOCTOR = gettext_noop("It's worth showing this to a doctor.")
RF_SEE_DOCTOR_MORE = gettext_noop("A doctor can check what the rash is.")
# H1: says what the answers do not show (PROVISIONAL).
RF_CLEAR = gettext_noop("None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If the "
                        "rash spreads, changes, or hasn't settled within a week or two, a doctor can check it.")
RF_INCOMPLETE = gettext_noop("Answer all four questions to see what it means.")
RF_BOOK = gettext_noop("Book a dermatologist")
SEE_DOCTOR, CLEAR = "see_doctor", "clear"

_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
_FOLD = re.compile(r"[\s\-.]+")


def medicine_key(name):
    """The brand as search compares it: norm() plus spaces, dashes and dots folded ("Bet-A" = "bet a")."""
    return _FOLD.sub(" ", norm(name)).strip()


# OD-2 (owner decision N-19a): what a paste may carry around a brand name. A strength is a number with an optional unit
# (20 mg, 0.05%, 15 gm, 0.01%+4%+0.05%); the form words are the plan's list plus their short and Bangla forms.
MAX_BRAND_PASTE = 120
_STRENGTH = re.compile(r"\d+(?:[.,]\d+)?\s*(?:mcg|µg|μg|mg|gm|g|ml|iu|%)?(?![a-z])", re.IGNORECASE)
_W_W = re.compile(r"(?<![a-z])w\s*/\s*[wv](?![a-z])")
_SYMBOLS = re.compile(r"[®™©*,;:()\[\]{}\"'/+|]")
FORM_WORDS = frozenset({"gel", "cream", "creams", "ointment", "oint", "lotion", "tablet", "tablets", "tab", "tabs", "capsule",
                        "capsules", "cap", "caps", "solution", "topical", "ক্রিম", "জেল", "মলম", "লোশন", "ট্যাবলেট", "ক্যাপসুল"})


def brand_index(index):
    """
    {brand key: {"brand", "generics", "source_name", "source_url", "source_date"}} for OD-2. Each MedicineProduct brand
    (generics and source from its entry), then each brand of skin/rx_only.py that has no entry (generics from its notes,
    or none: the general prescription-medicine note).
    """
    brands = {}
    for row in index:
        entry = brands.setdefault(row["brand_key"], {"brand": row["brand"], "generics": [], "source_name": "MedEx",
                                                     "source_url": row.get("source_url", ""), "source_date": row.get("checked_on", "")})
        entry["generics"] += [g for g in row["generics"] if g not in entry["generics"]]
    for term in RX_ONLY_TERMS:
        key = term_key(term)
        if key in RX_BRAND_TERMS and key not in brands:
            name, url, date = RX_SOURCE
            brands[key] = {"brand": "-".join(part.capitalize() for part in term.split("-")),
                           "generics": list(BRAND_GENERICS.get(key, ())), "source_name": name, "source_url": url,
                           "source_date": date.isoformat()}
    return brands


def brand_alone(text, brands):
    """
    OD-2: the medicine brand a whole paste names, or None. The paste, normalised, without strengths, form words and
    symbols, must be exactly one brand key: "Accutane 20 mg" is Accutane; "Aqua, Retin-A" or "my Accutane" is no brand.
    """
    text = str(text or "")
    if not brands or len(text) > MAX_BRAND_PASTE:
        return None
    rest = _SYMBOLS.sub(" ", _W_W.sub(" ", _STRENGTH.sub(" ", norm(text))))
    key = medicine_key(" ".join(word for word in rest.split() if word not in FORM_WORDS))
    entry = brands.get(key) if key else None
    return {"key": key, **entry} if entry else None


def _bangla():
    return translation.get_language() == "bn"


def digits(text):
    """Bangla digits when the language is Bangla (strengths, dates, counts)."""
    text = str(text or "")
    return text.translate(_BANGLA_DIGITS) if _bangla() else text


def is_steroid_name(name):
    """True when a (generic) name contains a steroid's name as a whole word; the word "steroid" alone does not count."""
    return bool(set(re.findall(r"[a-z]+", norm(name))) & (STEROID_TERMS - {"steroid"}))


def split_generics(generics):
    """(steroid generics, other generics) of an entry."""
    steroids = [g for g in generics if is_steroid_name(g)]
    return steroids, [g for g in generics if g not in steroids]


def _phrase_in(phrase, text):
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text) is not None


def match_medicines(q, index):
    """
    {"medicines": [rows], "medicine_total": n, "did_you_mean": [brand names]} for a query, over the entry rows
    ({"pk", "brand", "brand_key", "generics", "form", "strength", "company"}).
    Exact brand first (owner rule c); otherwise a steroid generic name; otherwise "did you mean" brands only.
    """
    key = medicine_key(q)
    empty = {"medicines": [], "medicine_total": 0, "did_you_mean": []}
    if len(key) < 2:
        return empty
    found = [row for row in index if row["brand_key"] == key]
    if not found and len(key) >= MIN_QUERY and is_steroid_name(key):
        found = [row for row in index
                 if any(is_steroid_name(g) and (_phrase_in(key, g) or _phrase_in(g, key)) for g in row["generics"])]
    if found:
        found = sorted(found, key=lambda r: (r["brand_key"], r["form"], r["strength"], r["company"]))
        return {"medicines": found[:MEDICINE_LIMIT], "medicine_total": len(found), "did_you_mean": []}
    if len(key) < MIN_QUERY:
        return empty
    brands = {}
    for row in index:
        brands.setdefault(row["brand_key"], row["brand"])
    close = difflib.get_close_matches(key, list(brands), n=3, cutoff=DID_YOU_MEAN_CUTOFF)
    return {**empty, "did_you_mean": [brands[c] for c in close]}


def describe(generics):
    """What the medicine page and its API twin say about an entry, in the active language."""
    steroids, others = split_generics(generics)
    steroid = bool(steroids)
    pregnancy = any(g in PREGNANCY_UNSAFE_TERMS | ISOTRETINOIN_TERMS for g in generics)     # healthcare review L3
    return {
        "level": "restricted", "level_label": gettext(MEDICINE_LABEL), "is_steroid": steroid,
        "kind_label": gettext(STEROID_MEDICINE if steroid else MEDICINE),
        "headline": gettext(STEROID_WHAT if steroid else MEDICINE_WHAT),
        "may_do_title": gettext(MAY_DO_TITLE) if steroid else "", "may_do": gettext(MAY_DO) if steroid else "",
        "to_know_title": gettext(TO_KNOW_TITLE) if steroid else "",
        "to_know": [gettext(t) for t in (LONG_USE, RING_RASH, STOPPING)] if steroid else [],
        "pregnancy_note": gettext(PREGNANCY) if pregnancy else "",
        "others_title": gettext(OTHERS_TITLE) if others else "",
        "others": [{"kind": GENERIC_KINDS.get(g, "other"), "label": gettext(KIND_LABELS[GENERIC_KINDS.get(g, "other")]), "name": g}
                   for g in others],
        "not_routine": gettext(NOT_ROUTINE),
    }


def red_flag_questions():
    return {"title": gettext(RF_TITLE), "intro": gettext(RF_INTRO),
            "questions": [{"key": key, "text": gettext(text)} for key, text in RF_QUESTIONS]}


def red_flag_outcome(answers):
    """answers: {key: True / False / None}. Any yes -> SEE_DOCTOR; all four no -> CLEAR; otherwise None (not answered)."""
    values = [answers.get(key) for key, _text in RF_QUESTIONS]
    if any(v is True for v in values):
        return SEE_DOCTOR
    if all(v is False for v in values):
        return CLEAR
    return None


def red_flag_text(outcome):
    """The answer's lines, in the active language."""
    if outcome == SEE_DOCTOR:
        return [gettext(RF_SEE_DOCTOR), gettext(RF_SEE_DOCTOR_MORE)]
    if outcome == CLEAR:
        return [gettext(RF_CLEAR)]
    return [gettext(RF_INCOMPLETE)]
