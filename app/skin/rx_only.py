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
    "tretinoin", "retin-a", "isotretinoin", "accutane", "tazarotene", "trifarotene",
    # depigmenting
    "hydroquinone",
    # antibiotics (topical and oral)
    "clindamycin", "erythromycin", "doxycycline", "minocycline", "azithromycin", "metronidazole", "dapsone",
    # corticosteroids and calcineurin inhibitors
    "clobetasol", "betamethasone", "mometasone", "fluocinolone", "triamcinolone", "hydrocortisone", "steroid",
    "tacrolimus", "pimecrolimus",
    # others
    "spironolactone", "ivermectin",
)

_PATTERN = re.compile(r"(?<![a-z])(" + "|".join(re.escape(t) for t in RX_ONLY_TERMS) + r")(?![a-z])", re.IGNORECASE)


def rx_terms_in(text):
    """The prescription-only medicines named in `text` (lower case, in order, no repeats)."""
    found = []
    for match in _PATTERN.finditer(text or ""):
        term = match.group(1).lower()
        if term not in found:
            found.append(term)
    return found
