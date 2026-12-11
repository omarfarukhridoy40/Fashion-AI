"""
S8-6 (owner decision 6): prescription-only skin medicines (Bangladesh; RS-2 and DGDA practice). Pure constants.

- The app and its engine never suggest any of these (skin.tests.test_s8_6_rx proves it over the whole corpus).
- A doctor's routine step that names one must be marked as a prescription, which only a BMDC-verified doctor can do.

PROVISIONAL, conservative: adapalene 0.1 % and azelaic acid 10 % are sold over the counter and are not listed; their
higher strengths are a doctor's call anyway. The dermatologist verifies this list (docs/review/clinical-decisions.md).
"""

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
    # corticosteroids (generic and common brands) and calcineurin inhibitors
    "clobetasol", "clobetasone", "halobetasol", "betamethasone", "mometasone", "fluocinolone", "fluticasone", "triamcinolone",
    "hydrocortisone", "desonide", "desoximetasone", "dexamethasone", "prednisolone", "steroid",
    "betnovate", "dermovate", "diprosone", "elocon",
    "tacrolimus", "pimecrolimus",
    # systemic and hormonal
    "spironolactone", "ivermectin", "methotrexate", "ciclosporin", "cyclosporine", "hydroxychloroquine", "cyproterone",
)
# Oral tranexamic acid is prescription-only; the 2-5 % serums are cosmetics. Matched only with an oral dose or form.
_ORAL_TRANEXAMIC = re.compile(r"tranexamic acid\W+(?:\w+\W+){0,2}?(?:\d+\s*mg|tablets?|capsules?|oral)", re.IGNORECASE)


def term_key(term):
    """One spelling per medicine: lower case, any run of spaces or hyphens as one space ("Retino-A" = "retino a")."""
    return re.sub(r"[\s-]+", " ", term.strip().lower())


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
_TERM = "|".join(re.escape(t).replace("\\ ", "[\\s-]+")
                 for t in sorted({term_key(t) for t in RX_ONLY_TERMS}, key=len, reverse=True))
_PATTERN = re.compile(r"(?<![a-z])(" + _TERM + r")(?![a-z])", re.IGNORECASE)


def rx_terms_in(text):
    """The prescription-only medicines named in `text` (lower case, in order, no repeats)."""
    found = []
    for match in _PATTERN.finditer(text or ""):
        term = term_key(match.group(1))
        if term not in found:
            found.append(term)
    if _ORAL_TRANEXAMIC.search(text or "") and "oral tranexamic acid" not in found:
        found.append("oral tranexamic acid")
    return found
