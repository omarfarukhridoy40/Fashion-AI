"""
S8-6 (owner decision 6): prescription-only skin medicines (Bangladesh; RS-2 and DGDA practice). Pure constants.

- The app and its engine never suggest any of these (skin.tests.test_s8_6_rx proves it over the whole corpus).
- A doctor's routine step that names one must be marked as a prescription, which only a BMDC-verified doctor can do.

PROVISIONAL, conservative: adapalene 0.1 % and azelaic acid 10 % are sold over the counter and are not listed; their
higher strengths are a doctor's call anyway. The dermatologist verifies this list (docs/review/clinical-decisions.md).
"""

import datetime
import re

RX_ONLY_TERMS = (
    # retinoids by prescription
    "tretinoin", "retin-a", "retin a", "retino-a", "isotretinoin", "accutane", "roaccutane", "tazarotene", "trifarotene",
    # depigmenting (alone and in triple creams)
    "hydroquinone", "melacare", "tri-luma",
    # antibiotics (topical and oral)
    "clindamycin", "erythromycin", "doxycycline", "minocycline", "tetracycline", "lymecycline", "azithromycin", "metronidazole",
    "dapsone", "fusidic acid", "mupirocin", "nadifloxacin", "neomycin", "gentamicin",
    # oral antifungals
    "terbinafine", "itraconazole", "fluconazole", "griseofulvin",
    # corticosteroids (generic and common brands) and calcineurin inhibitors. IC-9 (owner rule e): "Elocon" in Bangladesh is
    # econazole nitrate + triamcinolone acetonide cream (Amico Laboratories; MedEx generic 403), not mometasone (the
    # international Elocon). It still contains a steroid, so a doctor's step naming it is a prescription.
    "clobetasol", "clobetasone", "halobetasol", "betamethasone", "mometasone", "fluocinolone", "fluticasone", "triamcinolone",
    "hydrocortisone", "desonide", "desoximetasone", "dexamethasone", "prednisolone", "steroid",
    # IC-9 healthcare review H7 (12 Dec 2026): more topical steroids by generic name, both spellings where two are in use.
    "beclometasone", "beclomethasone", "diflucortolone", "alclometasone", "fluocinonide", "prednicarbate", "flumetasone",
    "flumethasone",
    "betnovate", "dermovate", "diprosone", "elocon",
    "tacrolimus", "pimecrolimus",
    # systemic and hormonal
    "spironolactone", "ivermectin", "methotrexate", "ciclosporin", "cyclosporine", "hydroxychloroquine", "cyproterone",
)
# IC-9 (owner rule d, 12 Dec 2026), widened to every prescription-medicine brand by owner decision N-18c (12 Dec 2026):
# brand names count only for a doctor's routine step (doctor/rules.py) and, as whole names, for the medicine entries
# (MedicineProduct). The checker never matches a brand inside a pasted list or a product name: generic names only there
# (rx_terms_in(text, brands=False)). Each brand's generics stay in the scan: Retin-A and Retino-A = tretinoin; Accutane and
# Roaccutane = isotretinoin; Melacare and Tri-Luma = hydroquinone + tretinoin + fluocinolone acetonide (as on the packs).
# This is the one place a term is marked as a brand; every other RX_ONLY_TERMS entry is a generic name.
STEROID_BRAND_TERMS = frozenset({"betnovate", "dermovate", "diprosone", "elocon"})
RX_BRAND_TERMS = frozenset({"retin a", "retino a", "accutane", "roaccutane", "melacare", "tri luma"}) | STEROID_BRAND_TERMS
# OD-2 (owner decision N-19a, 12 Dec 2026): a brand pasted alone shows the medicine it contains. The mapping comes only from a
# source: the notes above (as printed on the packs) or the brand's MedicineProduct entry (its MedEx page), which wins when
# both exist. A brand with neither (Betnovate, Diprosone today) shows the general prescription-medicine note only.
BRAND_GENERICS = {"retin a": ("tretinoin",), "retino a": ("tretinoin",), "accutane": ("isotretinoin",),
                  "roaccutane": ("isotretinoin",), "melacare": ("hydroquinone", "tretinoin", "fluocinolone acetonide"),
                  "tri luma": ("hydroquinone", "tretinoin", "fluocinolone acetonide")}
# The source of this list (a finding needs a source and a date): the clinical decisions it rests on.
RX_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
             "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md", datetime.date(2026, 12, 11))
# The generic topical steroids (and the word itself): the S8-6 steroid reason, the medicine entries' steroid texts.
STEROID_TERMS = frozenset({"clobetasol", "clobetasone", "halobetasol", "betamethasone", "mometasone", "fluocinolone", "fluticasone",
                           "triamcinolone", "hydrocortisone", "desonide", "desoximetasone", "dexamethasone", "prednisolone", "steroid",
                           # H7 (healthcare-reviewer, 12 Dec 2026)
                           "beclometasone", "beclomethasone", "diflucortolone", "alclometasone", "fluocinonide", "prednicarbate",
                           "flumetasone", "flumethasone"})
# Oral tranexamic acid is prescription-only; the 2-5 % serums are cosmetics. Matched only with an oral dose or form.
_ORAL_TRANEXAMIC = re.compile(r"tranexamic acid\W+(?:\w+\W+){0,2}?(?:\d+\s*mg|tablets?|capsules?|oral)", re.IGNORECASE)


def term_key(term):
    """One spelling per medicine: lower case, any run of spaces or hyphens as one space ("Retino-A" = "retino a")."""
    # QA-1 (property test): strip after joining, so a leading or trailing hyphen leaves no space ("-" -> "").
    return re.sub(r"[\s-]+", " ", term.lower()).strip()


# Healthcare review H1: harmful to an unborn baby; refused for a patient who is or may be pregnant, even when the
# doctor confirms (the general pregnancy confirmation is for everything else).
PREGNANCY_UNSAFE_TERMS = frozenset(term_key(t) for t in {
    "tretinoin", "retin-a", "retin a", "retino-a", "tazarotene", "trifarotene", "hydroquinone", "melacare", "tri-luma",
    "doxycycline", "minocycline", "tetracycline", "lymecycline", "spironolactone", "methotrexate", "cyproterone",
    "fluconazole", "itraconazole", "griseofulvin",
})
# Oral isotretinoin needs pregnancy prevention and blood tests: never prescribed through the app (PROVISIONAL, safe option).
ISOTRETINOIN_TERMS = frozenset({"isotretinoin", "accutane", "roaccutane"})


# Django review M3: every separator between words matches ("retino a", "retino-a", "Tri Luma"), and finds one key.
def _pattern(terms):
    alternatives = "|".join(re.escape(t).replace("\\ ", "[\\s-]+") for t in sorted(terms, key=len, reverse=True))
    return re.compile(r"(?<![a-z])(" + alternatives + r")(?![a-z])", re.IGNORECASE)


_PATTERN = _pattern({term_key(t) for t in RX_ONLY_TERMS})
RX_GENERIC_TERMS = frozenset(term_key(t) for t in RX_ONLY_TERMS) - RX_BRAND_TERMS
_GENERIC_PATTERN = _pattern(RX_GENERIC_TERMS)


def rx_terms_in(text, brands=True):
    """
    The prescription-only medicines named in `text` (lower case, in order, no repeats). brands=False (the ingredient
    checker, IC-9 rule d and N-18c) leaves out every brand name: a pasted list or a product name is read for generic names only.
    """
    found = []
    for match in (_PATTERN if brands else _GENERIC_PATTERN).finditer(text or ""):
        term = term_key(match.group(1))
        if term not in found:
            found.append(term)
    if _ORAL_TRANEXAMIC.search(text or "") and "oral tranexamic acid" not in found:
        found.append("oral tranexamic acid")
    return found
