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
MAX_TOKENS = 300            # TR-1 review: the 5000-character cap bounds the work; a cut list is reported, never silent
MAX_TOKEN_CHARS = 100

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
# TR-1 healthcare review 1: any other spelling of a pregnancy-floor family counts as that family (retinyl propionate,
# retinoic acid, isotretinoin, capryloyl salicylic acid, beta-arbutin, cetyl tranexamate ...). The UV-filter
# salicylates are exact matches above (sun protection), and benzyl salicylate is a fragrance.
FAMILY_KEYS = (("retin", "retinol"), ("trifarotene", "retinol"), ("salicyl", "salicylic_acid"), ("arbutin", "alpha_arbutin"),
               ("tranexam", "tranexamic_acid"))
NOT_A_FAMILY = {"benzyl salicylate"}
CONTAINS_KEYS = (("peptide", "peptides"),)            # palmitoyl tripeptide-1, acetyl hexapeptide-8 ...

EXFOLIANT_NAMES = {"glycolic acid", "mandelic acid", "gluconolactone", "lactobionic acid", "malic acid", "tartaric acid"}
EXFOLIANT_KEYS = {"salicylic_acid", "lactic_acid"}
FRAGRANCE_NAMES = {"parfum", "fragrance", "perfume", "aroma", "linalool", "limonene", "citronellol", "geraniol", "eugenol",
                   "citral", "coumarin", "hexyl cinnamal", "benzyl salicylate", "benzyl benzoate", "farnesol", "isoeugenol",
                   "amyl cinnamal", "cinnamal", "hydroxycitronellal", "alpha-isomethyl ionone", "butylphenyl methylpropional"}
ESSENTIAL_OIL_WORDS = ("lavandula", "lavender", "mentha", "peppermint", "melaleuca", "tea tree", "eucalyptus", "citrus",
                       "rosmarinus", "rosemary", "cinnamomum", "lemon", "orange peel", "bergamot", "rosa damascena",
                       "rose flower", "ylang", "cananga", "pelargonium", "geranium", "eugenia caryophyllus", "clove",
                       "jasminum", "jasmine", "santalum", "sandalwood", "chamomilla", "chamomile", "anthemis")
DRYING_ALCOHOLS = {"alcohol", "alcohol denat", "alcohol denat.", "denatured alcohol", "sd alcohol", "sd alcohol 40",
                   "sd alcohol 40-b", "ethanol", "isopropyl alcohol"}
PORE_CLOGGING = {"cocos nucifera oil", "coconut oil", "isopropyl myristate", "isopropyl palmitate", "theobroma cacao seed butter",
                 "cocoa butter", "lanolin", "acetylated lanolin", "myristyl myristate", "isopropyl isostearate",
                 "algae extract", "laureth-4", "ethylhexyl palmitate"}
PREGNANCY_EXTRA_NAMES = {"hydroquinone"}        # not in the app's ingredient table, but never in pregnancy
# TR-1 healthcare review 5 (PROVISIONAL, clinician to confirm): found in fairness creams sold in Bangladesh;
# mercury is never safe on skin, and potent steroids only on a doctor's prescription. Not for anyone.
NEVER_NAMES = ("mercury", "mercurous", "mercuric", "calomel", "clobetasol", "betamethasone", "dexamethasone", "mometasone",
               "fluocinolone", "fluocinonide", "triamcinolone", "halobetasol")
STRONG_NAMES = {"benzoyl peroxide"}             # review 7: a strong active (clinician to decide its pregnancy status)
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
_STRENGTH = re.compile(r"(?<![\d.,])\d{1,4}(?:[.,]\d{1,3})? ?%")     # review M3: bounded, no quadratic backtracking
# Commas split names, except a comma between digits (1,2-hexanediol).
_SPLIT = re.compile(r"(?:,(?!\d)|(?<!\d),|[;\n•·|])+")


def _forms(token):
    """The ways one listed name can be matched: without brackets, the bracketed part, and both together."""
    text = _STRENGTH.sub("", token[:MAX_TOKEN_CHARS].lower()).strip(" .*+†")
    text = re.sub(r"^(?:ingredients?|inci|may contain)\s*[:/-]?\s*", "", text)
    inner = [part.strip() for part in _PARENS.findall(text) if part.strip()]
    outer = re.sub(r"\s+", " ", _PARENS.sub(" ", text)).strip(" .")
    return [form for form in [outer, *inner, re.sub(r"\s+", " ", text.replace("(", "").replace(")", ""))] if form]


def parse_inci(text):
    """
    -> {"keys": [ingredient keys, in list order], "flags": sorted warning flags, "unknown": [names not recognised],
        "pregnancy_names": [names never used in pregnancy that have no key], "never_names": [names never suggested
        to anyone], "count": names read, "truncated": whether the list was longer than we read}.
    Flags: exfoliant, strong_active, fragrance, essential_oil, drying_alcohol, pore_clogging.
    """
    keys, flags, unknown, pregnancy_names, never_names = [], set(), [], [], []
    text = text or ""
    tokens = [t.strip() for t in _SPLIT.split(text[:MAX_INCI_CHARS]) if t.strip()]
    truncated = len(text) > MAX_INCI_CHARS or len(tokens) > MAX_TOKENS
    tokens = tokens[:MAX_TOKENS]
    for token in tokens:
        forms = _forms(token)
        found = False
        for form in forms:
            key = INCI_KEYS.get(form)
            if key is None:
                key = next((k for prefix, k in PREFIX_KEYS if form.startswith(prefix)), None)
            if key is None:
                key = next((k for part, k in CONTAINS_KEYS if part in form), None)
            if key is None and form not in NOT_A_FAMILY:
                key = next((k for part, k in FAMILY_KEYS if part in form), None)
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
            elif any(word in form for word in NEVER_NAMES):
                if token not in never_names:
                    never_names.append(token[:80])
            elif form in STRONG_NAMES:
                flags.add("strong_active")
            elif "oil" in form and any(word in form for word in ESSENTIAL_OIL_WORDS):
                flags.add("essential_oil")
            else:
                continue
            found = True
        if not found and not any(form in BASE_NAMES for form in forms):
            unknown.append(token[:80])
    if EXFOLIANT_KEYS & set(keys):
        flags.add("exfoliant")
    return {"keys": keys, "flags": sorted(flags), "unknown": unknown, "pregnancy_names": pregnancy_names,
            "never_names": never_names, "count": len(tokens), "truncated": truncated}


# Actives that should not be layered in the same routine (morning or night) as each other.
CLASHES = {
    frozenset({"retinol", "salicylic_acid"}), frozenset({"retinol", "lactic_acid"}), frozenset({"retinol", "vitamin_c"}),
    frozenset({"vitamin_c", "salicylic_acid"}), frozenset({"vitamin_c", "lactic_acid"}),
}
STRONG_FLAGS = {"exfoliant", "strong_active"}
# Review 6: strong even if the ingredient table has no row for them (phase_min falls back to 2, not 1).
STRONG_DEFAULT = {"retinol", "salicylic_acid", "lactic_acid", "vitamin_c", "azelaic_acid", "tranexamic_acid", "alpha_arbutin"}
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

    unknown, never = list(parsed.get("unknown") or []), list(parsed.get("never_names") or [])
    if never:
        stop.append((gettext_noop("It has %(names)s, which should never be in skincare you buy yourself (mercury, or a steroid "
                                  "that needs a doctor's prescription)."), {"names": ", ".join(never)}))
    if user.get("red_flag"):
        stop.append((gettext_noop("Your result needs a dermatologist first. Hold off new products until one has seen your skin."), {}))
    if user.get("pregnant"):
        names = [_label(k, ingredient_db) for k in keys if k in unsafe_keys] + list(parsed.get("pregnancy_names") or [])
        if names:
            stop.append((gettext_noop("It has %(names)s, which this app never suggests during pregnancy or breastfeeding. "
                                      "Ask your doctor before using it."), {"names": ", ".join(names)}))
    elif parsed.get("pregnancy_names"):
        care.append((gettext_noop("It has %(names)s, which should only be used with a doctor's guidance."),
                     {"names": ", ".join(parsed["pregnancy_names"])}))
    # S8-11 C15 (owner decision 13): a retinoid on reactive skin is "Not for you", like an exfoliating acid.
    if user.get("reactive") and (flags & STRONG_FLAGS or "retinol" in keys):
        stop.append((gettext_noop("It has an exfoliating acid or another strong active. Your skin reacts easily, and these can "
                                  "sting and redden it."), {}))
    if user.get("phased"):
        strong = [k for k in keys if ((ingredient_db.get(k) or {}).get("phase_min") or (2 if k in STRONG_DEFAULT else 1)) > 1]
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
            care.append((gettext_noop("%(names)s can be strong for sensitive skin. Start slowly, every other day."),
                         {"names": labels(strong_for_sensitive)}))
    if user.get("pregnant") and "essential_oil" in flags:
        care.append((gettext_noop("It has essential oils. Some are best avoided in pregnancy; ask your doctor."), {}))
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
    # Review H1 / healthcare 2-3: a list we only partly read is never "Good fit".
    if not keys and not flags and not parsed.get("pregnancy_names") and not never:
        care.append((gettext_noop("We did not recognise its main ingredients, so we cannot say whether it suits you."), {}))
    elif unknown:
        care.append((gettext_noop("We could not check every ingredient (%(count)s not recognised), so we cannot call it a good fit."),
                     {"count": len(unknown)}))
    if parsed.get("truncated"):
        care.append((gettext_noop("The list was too long to read in full; only the first %(count)s names were checked."),
                     {"count": parsed.get("count", 0)}))
    if user.get("pregnant") and (unknown or parsed.get("truncated")) and not stop:
        care.append((gettext_noop("You are pregnant or breastfeeding: ask your doctor about the ingredients we could not check."), {}))

    concerns = set(user.get("concerns") or [])
    for key in keys:
        hit = sorted(set((ingredient_db.get(key) or {}).get("targets") or []) & concerns)
        if hit:
            good.append((gettext_noop("It has %(name)s, an ingredient often used for %(concerns)s."),
                         {"name": _label(key, ingredient_db), "concerns": hit}))
    if "spf" in keys:
        good.append((gettext_noop("It contains a UV filter. Check the pack for SPF 30 or more and PA+++."), {}))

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
