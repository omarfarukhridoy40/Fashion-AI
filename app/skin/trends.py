"""
TR-1: Trend Picks and "Is this viral product right for me?", as pure functions (no models, no settings).

parse_inci() maps an ingredient list (INCI text) to the app's ingredient keys and a few warning flags, and lists
the names it did not recognise. verdict() compares what a product contains with the user's own result and gives
Good fit / Use with care / Not for you, with reasons. item_fits() decides whether a curated trend item fits a user.

Wording rule: a product is never said to treat, cure or fix anything. Reasons say what an ingredient is "often
used for", or why it may not suit this user.
"""

import re

from django.utils.translation import gettext_noop

GOOD, CARE, NOT_FOR_YOU = "good_fit", "use_with_care", "not_for_you"
MAX_INCI_CHARS = 5000
MAX_TOKENS = 120

# Exact INCI names (lower case, after normalising) -> ingredient key. Retinoids all count as retinol and every
# salicylate that exfoliates as salicylic acid, so the pregnancy floor is never under-applied.
INCI_KEYS = {
    "niacinamide": "niacinamide", "nicotinamide": "niacinamide",
    "hyaluronic acid": "hyaluronic_acid", "sodium hyaluronate": "hyaluronic_acid", "hydrolyzed hyaluronic acid": "hyaluronic_acid",
    "sodium acetylated hyaluronate": "hyaluronic_acid", "hydrolyzed sodium hyaluronate": "hyaluronic_acid",
    "salicylic acid": "salicylic_acid", "betaine salicylate": "salicylic_acid", "bha": "salicylic_acid",
    "retinol": "retinol", "retinyl palmitate": "retinol", "retinyl acetate": "retinol", "retinal": "retinol",
    "retinaldehyde": "retinol", "hydroxypinacolone retinoate": "retinol", "retinyl retinoate": "retinol",
    "tretinoin": "retinol", "adapalene": "retinol", "tazarotene": "retinol",
    "ascorbic acid": "vitamin_c", "l-ascorbic acid": "vitamin_c", "sodium ascorbyl phosphate": "vitamin_c",
    "magnesium ascorbyl phosphate": "vitamin_c", "ascorbyl glucoside": "vitamin_c", "ethyl ascorbic acid": "vitamin_c",
    "3-o-ethyl ascorbic acid": "vitamin_c", "ascorbyl tetraisopalmitate": "vitamin_c", "tetrahexyldecyl ascorbate": "vitamin_c",
    "alpha-arbutin": "alpha_arbutin", "alpha arbutin": "alpha_arbutin", "arbutin": "alpha_arbutin",
    "tranexamic acid": "tranexamic_acid",
    "azelaic acid": "azelaic_acid", "potassium azeloyl diglycinate": "azelaic_acid",
    "lactic acid": "lactic_acid",
    "centella asiatica extract": "centella", "centella asiatica": "centella", "centella asiatica leaf extract": "centella",
    "madecassoside": "centella", "asiaticoside": "centella", "madecassic acid": "centella", "asiatic acid": "centella",
    "panthenol": "panthenol", "d-panthenol": "panthenol", "dexpanthenol": "panthenol",
    "squalane": "squalane", "glycerin": "glycerin", "glycerol": "glycerin", "caffeine": "caffeine", "zinc pca": "zinc_pca",
    # UV filters: the product gives sun protection (the routine's SPF step).
    "zinc oxide": "spf", "titanium dioxide": "spf", "ethylhexyl methoxycinnamate": "spf", "octinoxate": "spf",
    "avobenzone": "spf", "butyl methoxydibenzoylmethane": "spf", "bis-ethylhexyloxyphenol methoxyphenyl triazine": "spf",
    "methylene bis-benzotriazolyl tetramethylbutylphenol": "spf", "diethylamino hydroxybenzoyl hexyl benzoate": "spf",
    "ethylhexyl triazone": "spf", "octocrylene": "spf", "homosalate": "spf", "ethylhexyl salicylate": "spf",
    "octisalate": "spf", "drometrizole trisiloxane": "spf", "terephthalylidene dicamphor sulfonic acid": "spf",
    "phenylbenzimidazole sulfonic acid": "spf", "diethylhexyl butamido triazone": "spf", "tris-biphenyl triazine": "spf",
}
PREFIX_KEYS = (("ceramide", "ceramides"),)            # ceramide np, ceramide ap, ceramide eop ...
CONTAINS_KEYS = (("peptide", "peptides"),)            # palmitoyl tripeptide-1, acetyl hexapeptide-8 ...

EXFOLIANT_NAMES = {"glycolic acid", "mandelic acid", "gluconolactone", "lactobionic acid", "malic acid", "tartaric acid"}
EXFOLIANT_KEYS = {"salicylic_acid", "lactic_acid"}
FRAGRANCE_NAMES = {"parfum", "fragrance", "perfume", "aroma", "linalool", "limonene", "citronellol", "geraniol", "eugenol",
                   "citral", "coumarin", "hexyl cinnamal", "benzyl salicylate", "benzyl benzoate", "farnesol", "isoeugenol",
                   "amyl cinnamal", "cinnamal", "hydroxycitronellal", "alpha-isomethyl ionone", "butylphenyl methylpropional"}
ESSENTIAL_OIL_WORDS = ("lavandula", "lavender", "mentha", "peppermint", "melaleuca", "tea tree", "eucalyptus", "citrus",
                       "rosmarinus", "rosemary", "cinnamomum", "lemon", "orange peel", "bergamot")
DRYING_ALCOHOLS = {"alcohol", "alcohol denat", "alcohol denat.", "denatured alcohol", "sd alcohol", "sd alcohol 40",
                   "sd alcohol 40-b", "ethanol", "isopropyl alcohol"}
PORE_CLOGGING = {"cocos nucifera oil", "coconut oil", "isopropyl myristate", "isopropyl palmitate", "theobroma cacao seed butter",
                 "cocoa butter", "lanolin", "acetylated lanolin", "myristyl myristate", "isopropyl isostearate",
                 "algae extract", "laureth-4", "ethylhexyl palmitate"}
PREGNANCY_EXTRA_NAMES = {"hydroquinone"}        # not in the app's ingredient table, but never in pregnancy
# Common base ingredients: recognised, but nothing to say about them.
BASE_NAMES = {
    "aqua", "water", "eau", "butylene glycol", "propylene glycol", "propanediol", "pentylene glycol", "1,2-hexanediol",
    "dipropylene glycol", "dimethicone", "cyclopentasiloxane", "cyclohexasiloxane", "carbomer", "xanthan gum",
    "phenoxyethanol", "ethylhexylglycerin", "disodium edta", "trisodium ethylenediamine disuccinate", "sodium hydroxide",
    "citric acid", "sodium citrate", "caprylic/capric triglyceride", "cetearyl alcohol", "cetyl alcohol", "stearyl alcohol",
    "behenyl alcohol", "glyceryl stearate", "peg-100 stearate", "tocopherol", "tocopheryl acetate", "allantoin",
    "sodium chloride", "polysorbate 20", "polysorbate 60", "polysorbate 80", "hydroxyethylcellulose", "triethanolamine",
    "tromethamine", "arginine", "betaine", "trehalose", "sodium benzoate", "potassium sorbate", "chlorphenesin",
    "caprylyl glycol", "hydroxyacetophenone", "sodium polyacrylate", "acrylates/c10-30 alkyl acrylate crosspolymer",
    "ammonium acryloyldimethyltaurate/vp copolymer", "cellulose gum", "silica", "mica", "ci 77891", "dimethiconol",
    "isododecane", "isohexadecane", "c12-15 alkyl benzoate", "cetearyl olivate", "sorbitan olivate", "sorbitan stearate",
    "steareth-21", "steareth-2", "glyceryl caprylate", "sodium lactate", "urea", "sodium pca", "beta-glucan", "squalene",
    "butyrospermum parkii butter", "shea butter", "simmondsia chinensis seed oil", "jojoba oil", "aloe barbadensis leaf juice",
    "aloe barbadensis leaf extract", "camellia sinensis leaf extract", "green tea extract", "bisabolol", "adenosine",
    "sodium hyaluronate crosspolymer", "polyglyceryl-10 laurate", "lecithin", "hydrogenated lecithin", "cholesterol",
    "phytosphingosine", "sodium lauroyl lactylate", "methylpropanediol", "glyceryl glucoside", "inulin", "maltodextrin",
}

_PARENS = re.compile(r"\(([^)]*)\)")
_STRENGTH = re.compile(r"\s*\d+(?:[.,]\d+)?\s*%")
_SPLIT = re.compile(r"[,;\n•·|]+")


def _forms(token):
    """The ways one listed name can be matched: without brackets, the bracketed part, and both together."""
    text = _STRENGTH.sub("", token.lower()).strip(" .*+†")
    text = re.sub(r"^(?:ingredients?|inci|may contain)\s*[:/-]?\s*", "", text)
    inner = [part.strip() for part in _PARENS.findall(text) if part.strip()]
    outer = re.sub(r"\s+", " ", _PARENS.sub(" ", text)).strip(" .")
    return [form for form in [outer, *inner, re.sub(r"\s+", " ", text.replace("(", "").replace(")", ""))] if form]


def parse_inci(text):
    """
    -> {"keys": [ingredient keys, in list order], "flags": sorted warning flags, "unknown": [names not recognised],
        "pregnancy_names": [names never used in pregnancy that have no key], "count": names read}.
    Flags: exfoliant, fragrance, essential_oil, drying_alcohol, pore_clogging.
    """
    keys, flags, unknown, pregnancy_names = [], set(), [], []
    tokens = [t.strip() for t in _SPLIT.split((text or "")[:MAX_INCI_CHARS]) if t.strip()][:MAX_TOKENS]
    for token in tokens:
        forms = _forms(token)
        found = False
        for form in forms:
            key = INCI_KEYS.get(form)
            if key is None:
                key = next((k for prefix, k in PREFIX_KEYS if form.startswith(prefix)), None)
            if key is None:
                key = next((k for part, k in CONTAINS_KEYS if part in form), None)
            if key:
                if key not in keys:
                    keys.append(key)
                found = True
                break
        for form in forms:
            if form in EXFOLIANT_NAMES:
                flags.add("exfoliant")
            elif form in FRAGRANCE_NAMES:
                flags.add("fragrance")
            elif form in DRYING_ALCOHOLS:
                flags.add("drying_alcohol")
            elif form in PORE_CLOGGING:
                flags.add("pore_clogging")
            elif form in PREGNANCY_EXTRA_NAMES:
                if token not in pregnancy_names:
                    pregnancy_names.append(token)
            elif form.endswith("oil") and any(word in form for word in ESSENTIAL_OIL_WORDS):
                flags.add("essential_oil")
            else:
                continue
            found = True
        if not found and not any(form in BASE_NAMES for form in forms):
            unknown.append(token[:80])
    if EXFOLIANT_KEYS & set(keys):
        flags.add("exfoliant")
    return {"keys": keys, "flags": sorted(flags), "unknown": unknown, "pregnancy_names": pregnancy_names, "count": len(tokens)}


# Actives that should not be layered in the same routine (morning or night) as each other.
CLASHES = {
    frozenset({"retinol", "salicylic_acid"}), frozenset({"retinol", "lactic_acid"}), frozenset({"retinol", "vitamin_c"}),
    frozenset({"vitamin_c", "salicylic_acid"}), frozenset({"vitamin_c", "lactic_acid"}),
}
STRONG_FLAGS = {"exfoliant"}
NO_DOUBLING_NEEDED = {"glycerin", "spf", "hyaluronic_acid", "ceramides", "panthenol", "squalane", "centella"}


def _label(key, ingredient_db):
    return (ingredient_db.get(key) or {}).get("label") or key.replace("_", " ").title()


def verdict(parsed, user, ingredient_db, unsafe_keys):
    """
    parsed: parse_inci() output, or {"keys": [...], "flags": [...]} for a curated item.
    user: {"skin_type", "concerns": [...], "pregnant", "reactive", "sensitive", "red_flag", "routine_keys": [...],
           "phased": the plan's phased_reason ("barrier_state", "concern_conflict") or None}
    -> {"verdict": GOOD | CARE | NOT_FOR_YOU, "reasons": [{"level", "text", "args"}], "good": [{"text", "args"}]}
    Each text is an English message id with named args, so the caller can translate it (a list arg holds concern keys).
    """
    keys, flags = list(parsed.get("keys") or []), set(parsed.get("flags") or [])
    stop, care, good = [], [], []

    def labels(ks):
        return ", ".join(_label(k, ingredient_db) for k in ks)

    if user.get("red_flag"):
        stop.append((gettext_noop("Your result needs a dermatologist first. Hold off new products until one has seen your skin."), {}))
    if user.get("pregnant"):
        names = [_label(k, ingredient_db) for k in keys if k in unsafe_keys] + list(parsed.get("pregnancy_names") or [])
        if names:
            stop.append((gettext_noop("It has %(names)s, which this app never suggests during pregnancy or breastfeeding."), {"names": ", ".join(names)}))
    if user.get("reactive") and "exfoliant" in flags:
        stop.append((gettext_noop("It has an exfoliating acid. Your skin reacts easily, and these acids can sting and redden it."), {}))
    if user.get("phased"):
        strong = [k for k in keys if ((ingredient_db.get(k) or {}).get("phase_min") or 1) > 1]
        if strong or (flags & STRONG_FLAGS):
            names = {"names": labels(strong) or gettext_noop("exfoliating acids")}
            if user.get("phased") == "barrier_state":
                stop.append((gettext_noop("Not yet: your plan repairs your skin barrier first. Strong actives like %(names)s come later, "
                                          "when your plan says so."), names))
            else:
                stop.append((gettext_noop("Not yet: your plan adds strong actives like %(names)s one phase at a time, "
                                          "when your plan says so."), names))

    if user.get("sensitive") or user.get("reactive"):
        if flags & {"fragrance", "essential_oil"}:
            care.append((gettext_noop("It has fragrance or essential oils, which often bother sensitive skin. Patch test first."), {}))
        strong_for_sensitive = [k for k in keys if (ingredient_db.get(k) or {}).get("sensitivity_safe") is False]
        if strong_for_sensitive:
            care.append((gettext_noop("%(names)s can be strong for sensitive skin. Start slowly, every other day."), {"names": labels(strong_for_sensitive)}))
    if "drying_alcohol" in flags and (user.get("skin_type") == "Dry" or user.get("sensitive")):
        care.append((gettext_noop("It has drying alcohol, which can leave dry or sensitive skin tight."), {}))
    if "pore_clogging" in flags and (set(user.get("concerns") or []) & {"acne", "comedones"} or user.get("skin_type") == "Oily"):
        care.append((gettext_noop("It has an oil or butter that can clog pores, which matters for acne-prone or oily skin."), {}))
    routine = set(user.get("routine_keys") or [])
    clashes = sorted({tuple(sorted(pair)) for pair in CLASHES for k in keys for r in routine if k != r and {k, r} == pair})
    for first, second in clashes:
        care.append((gettext_noop("%(first)s and %(second)s should not go on in the same routine. Use them at different times of day."),
                     {"first": _label(first, ingredient_db), "second": _label(second, ingredient_db)}))
    doubled = [k for k in keys if k in routine and k not in NO_DOUBLING_NEEDED]
    if doubled:
        care.append((gettext_noop("Your routine already has %(names)s. Don't double up; use one or the other."), {"names": labels(doubled)}))
    if not keys and not flags and not parsed.get("pregnancy_names"):
        care.append((gettext_noop("We did not recognise its main ingredients, so we cannot say whether it suits you."), {}))

    concerns = set(user.get("concerns") or [])
    for key in keys:
        hit = sorted(set((ingredient_db.get(key) or {}).get("targets") or []) & concerns)
        if hit:
            good.append((gettext_noop("It has %(name)s, an ingredient often used for %(concerns)s."),
                         {"name": _label(key, ingredient_db), "concerns": hit}))
    if "spf" in keys:
        good.append((gettext_noop("It gives sun protection, which every routine needs in the morning."), {}))

    level = NOT_FOR_YOU if stop else CARE if care else GOOD
    reasons = [{"level": NOT_FOR_YOU, "text": t, "args": a} for t, a in stop] + [{"level": CARE, "text": t, "args": a} for t, a in care]
    return {"verdict": level, "reasons": reasons, "good": [{"text": t, "args": a} for t, a in good]}


def item_fits(item, user):
    """
    Whether a curated trend item fits this user: every condition the owner set must match (an empty condition
    matches everyone). -> (fits, [(condition, matched value), ...] for the reason line)
    item: {"concerns", "skin_types", "personas", "seasons", "budgets"} lists; user: "concerns", "skin_type",
    "persona", "season", "budget".
    """
    matched = []
    concerns = set(item.get("concerns") or [])
    if concerns:
        hit = sorted(concerns & set(user.get("concerns") or []))
        if not hit:
            return False, []
        matched.append(("concerns", hit))
    for field, value_key in (("skin_types", "skin_type"), ("personas", "persona"), ("seasons", "season"), ("budgets", "budget")):
        wanted = item.get(field) or []
        if wanted:
            if user.get(value_key) not in wanted:
                return False, []
            matched.append((value_key, user.get(value_key)))
    return True, matched
