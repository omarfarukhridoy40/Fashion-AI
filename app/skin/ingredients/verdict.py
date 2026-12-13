"""
IC-4: the one verdict engine (docs/design/ingredient-checker.md §3). Pure: no models, no settings.

safety_check(profile, tables)              -> the safety level for everyone (banned / restricted / good to know / none ...)
personal_verdict(profile, user, tables)    -> Not for you > Use with care > Not needed > Good fit, with reasons
check(profile, user, tables, for_baby)     -> {"safety", "personal", "ingredients", "unknown", "truncated", "count", "face_only",
                                              "under_3"}

It replaces the Sprint 6 TR-1 verdict (skin/trends.py): the TR-1 rules are kept word for word where unchanged.
Wording rule: never "safe"; a product is never said to treat, cure or fix anything.
IC-8c (owner decisions N-15, N-16, 12 Dec 2026): awareness, not alarm. The texts say what was found and what it means, and
leave the choice to the user: no commands ("don't use", "never", "hold off"), "banned" only when literally true and always
with where and since, a prescription medicine respects the doctor. Levels and verdict keys are unchanged; the labels shown
for them are in skin.ingredients.service (display_labels).
Texts are English msgids with named args; skin.ingredients.service translates them.
"""

import re
from urllib.parse import urlsplit

from django.utils.translation import gettext_noop

from .parse import norm, plain_name

GOOD, NOT_NEEDED, CARE, NOT_FOR_YOU = "good_fit", "not_needed", "use_with_care", "not_for_you"
VERDICT_ORDER = (NOT_FOR_YOU, CARE, NOT_NEEDED, GOOD)
BANNED, RESTRICTED, GOOD_TO_KNOW, NONE, PARTIAL, NO_LIST = "banned", "restricted", "good_to_know", "none", "partial", "no_list"

STRONG_FLAGS = {"exfoliant", "strong_active"}
# TR-1 review 6: strong even if the ingredient table has no row for them (phase_min falls back to 2, not 1).
STRONG_DEFAULT = {"retinol", "salicylic_acid", "lactic_acid", "vitamin_c", "azelaic_acid", "tranexamic_acid", "alpha_arbutin"}
NO_DOUBLING_NEEDED = {"glycerin", "spf", "hyaluronic_acid", "ceramides", "panthenol", "squalane", "centella"}
EXFOLIANT_FAMILIES = {"salicylic_acid", "lactic_acid"}
# IC-8 W1: "lightening" / "lightener" (Porcelana, Kozicare, Lilac Spot Lightener) are whitening words too.
WHITENING_WORDS = ("whitening", "fairness", "fair ", "beauty cream", "glow cream", "lightening", "lightener", "ফর্সা", "ফেয়ারনেস",
                   "রং ফর্সা")

LABEL_NOTE = gettext_noop("We judge only what's printed on the label.")
LEVEL_TEXT = {
    NONE: gettext_noop("We found nothing on the safety lists we check."),
    PARTIAL: gettext_noop("We found nothing on the safety lists in the names we recognised. We could not read %(count)s."),
    NO_LIST: gettext_noop("We have no ingredient list for this product, so we can't check it. Look for the list on the pack."),
}
# Review follow-up H3 (healthcare-reviewer): what BSTI found, and what mercury does (N-16: calm but specific).
NO_LIST_WHITENING = gettext_noop("We found no ingredient list for this whitening or beauty cream. BSTI has found mercury and "
                                 "hydroquinone above the legal limits in some whitening creams sold here, and these are rarely "
                                 "printed on labels. Mercury can damage the kidneys and nerves. If you use it, buy from a trusted "
                                 "seller and look for the list on the pack.")
LEAVE_ON_APP, RINSE_OFF_APP, EITHER_APP = "leave_on", "rinse_off", "either"
# OD-2 (owner decision N-19a): a medicine brand pasted alone.
BRAND_CONTAINS = gettext_noop("This looks like a medicine name. %(brand)s contains %(generics)s.")
BRAND_NO_MAPPING = gettext_noop("This looks like a medicine name: %(brand)s. It is a prescription medicine in Bangladesh: if a "
                                "doctor prescribed it, use it the way they advised.")
BRAND_ITEM = gettext_noop("A medicine name: what it contains is in the note above.")


def _pregnancy_unsafe_keys(profile, unsafe_keys):
    keys = [k for k in profile["keys"] if k in unsafe_keys]
    keys += [k for k in profile["flags"].get("pregnancy_avoid", []) if k and k not in keys]
    return keys


def _pregnancy_unsafe_terms(profile):
    """Safety terms unsafe in pregnancy: the ingredient hits, then (R-103) the substance a regulator named the product for."""
    terms = [h["term"] for h in profile.get("safety", []) if h["pregnancy_unsafe"]]
    banned = profile.get("banned_product") or {}
    if banned.get("pregnancy_unsafe") and banned.get("substance"):
        terms.append(banned["substance"])
    return list(dict.fromkeys(terms))


# R-105 (owner, 13 Dec 2026; N-16): beside a regulator-named product, the "what to know" text of the substance its notice
# names, as its own finding with that substance's source. The text is the substance row's reason (reason_bn in Bangla), so
# there is nothing to translate: a plain string, not a msgid (healthcare review L8).
SUBSTANCE_NOTE = "%(reason)s"

# IC-12 (owner decision N-15 wording, Sprint 11 run file): a product sold as medicated. No commands.
# Sprint 11 healthcare review: the claim is the listing's (not checked by us), and many such products need no prescription.
MEDICATED_NOTE = gettext_noop("The listing sells this as medicated (%(claim)s). Medicines follow different rules from cosmetics; the "
                              "pack, or a doctor if one prescribed it, gives the directions.")


def jurisdiction(hit):
    """
    (where, since) of a banned substance, from its source: the EU, Bangladesh (BSTI) or none known.
    Review follow-up L11: mercury is not allowed in EU cosmetics at all, and above 1 ppm under the Minamata Convention since
    2020 (its phase-out date), so "where" says both. "since" is shown only when the source date is the date that ban started:
    a source that is the 2009 cosmetics regulation itself (old Annex II bans carried over from Directive 76/768) gives no
    year, so the text doesn't suggest the ban is from 2009.
    """
    source = hit.get("source_name", "")
    since = (hit.get("source_date") or "")[:4]
    if source.startswith("EU Regulation 1223/2009"):
        since = ""
    if "BSTI" in source:
        return gettext_noop("Bangladesh"), since
    if "Minamata" in source:
        return gettext_noop("the EU, and above 1 ppm under the Minamata Convention"), since
    if source.startswith("EU "):
        return gettext_noop("the EU"), since
    return "", since


def _host(url):
    host = urlsplit(url or "").netloc.lower()
    return host[4:] if host.startswith("www.") else host


def category_row(profile, tables):
    """IC-8: the product's ProductCategory row (plain data from the tables), or None (pasted, or no category)."""
    return (tables.get("categories") or {}).get((profile.get("product") or {}).get("category") or "")


# SC-3 (N-22): words in a product's name or label that make it a baby product. Whole words, English and Bangla.
# Healthcare review M2: Bangla forms (শিশুর, শিশুদের, বেবি, বাচ্চা) and kid, toddler, newborn. Never "child" or "children": "keep out
# of reach of children" is on almost every pack.
BABY_WORDS = frozenset({"baby", "babies", "kid", "kids", "infant", "infants", "toddler", "toddlers", "newborn", "newborns",
                        "শিশু", "শিশুর", "শিশুদের", "বেবি", "বাচ্চা", "বাচ্চার", "বাচ্চাদের"})
_WORD_SPLIT = re.compile(r"[^\w\u0980-\u09ff]+")


def has_baby_words(text):
    """True when the text has one of BABY_WORDS as a whole word (Bangla vowel signs count as part of a word)."""
    return bool(BABY_WORDS & set(_WORD_SPLIT.split(str(text or "").casefold())))


def baby_reason(profile, tables, label_text=""):
    """SC-3: why a product is a baby product: "category" (ProductCategory.under_3), "name" (its name or label words) or None."""
    row = category_row(profile, tables)
    if row and row.get("under_3"):
        return "category"
    if has_baby_words((profile.get("product") or {}).get("name_norm")) or has_baby_words(label_text):
        return "name"
    return None


def scope(profile, tables, for_baby=False, me=False, label_text=""):
    """
    IC-8 -> (personal, under_3). The personal verdict is worked out for face skincare only (ProductCategory.personal_verdict;
    a product with no category, or a paste, counts as face skincare as before). Children's products (under_3) and a paste
    marked "for a baby" get the children's rules and no personal verdict (the quiz is about the user's own face).
    SC-3: a baby product is found by its category or by words in its name or label; `me` is the user's "Checking for: me".
    """
    row = category_row(profile, tables)
    reason = baby_reason(profile, tables, label_text)
    # Healthcare review M3: a baby category stays a children's check ("me" would drop its rules with no personal verdict instead).
    under_3 = True if reason == "category" else False if me else bool(for_baby or reason)
    personal = (row.get("personal_verdict", True) if row else True) and not under_3
    return personal, under_3


def _item_names(item, rows):
    """
    The plain names one listed item goes by: as printed (without its strength), its ingredient's INCI name, its key. A
    family match ("...salicyl..." read as salicylic acid) is not the ingredient itself, so only the printed name counts.
    """
    names = {plain_name(item.get("raw", ""))}
    key = item.get("key")
    if key and item.get("how") != "family":
        names |= {norm((rows.get(key) or {}).get("inci", "")), key.replace("_", " ")}
    return {name for name in names if name}


def application(profile, tables):
    """
    Leave-on, rinse-off or either ("either" for a paste or a category that may be both). Review follow-up M7: a word in the
    product's name from its category's rinse_off_words (e.g. "shampoo" in the leave-on baby category) makes it rinse-off.
    """
    product = profile.get("product") or {}
    category = product.get("category", "")
    row = category_row(profile, tables)
    name = f" {(product.get('name_norm') or '').casefold()} "
    if row and any(f" {word}" in name for word in row.get("rinse_off_words") or ()):
        return RINSE_OFF_APP
    if category in tables.get("rinse_off_categories", ()):
        return RINSE_OFF_APP
    if category in tables.get("leave_on_categories", ()):
        return LEAVE_ON_APP
    return EITHER_APP


def _child_rules(profile, tables):
    """
    IC-8: the EU rules for children under 3 (ChildSafetyRule rows), each with its source; PROVISIONAL wording.
    Review follow-up M7/M8: a rule about leave-on products only is skipped for a rinse-off product (a baby shampoo); a rule
    marked caution_leave_on (salicylic acid, IPBC) is a caution (level "restricted", label "Caution") in a leave-on
    product, and a note ("Good to know") otherwise, including a paste, whose application is not known.
    """
    rows, findings = tables.get("rows") or {}, []
    applies = application(profile, tables)
    category = (profile.get("product") or {}).get("category", "")
    for rule in tables.get("child_rules") or ():
        if applies == RINSE_OFF_APP and rule.get("leave_on_only"):
            continue
        if rule.get("categories") and category not in rule["categories"]:      # IC-12: talc is about baby powders only
            continue
        level = RESTRICTED if rule.get("caution_leave_on") and applies == LEAVE_ON_APP else GOOD_TO_KNOW
        terms = set(rule["terms"])
        names = [item.get("key") or item["raw"] for item in profile.get("items", []) if _item_names(item, rows) & terms]
        names = list(dict.fromkeys(names))
        if names:
            findings.append({"level": level, "code": rule["code"], "text": gettext_noop("%(names)s: %(reason)s"),
                             "args": {"names": names, "reason": rule["reason"]}, "keys": names, "reason_bn": rule.get("reason_bn", ""),
                             "source_name": rule["source_name"], "source_url": rule["source_url"],
                             "source_date": rule["source_date"], "possible": False})
    return findings


def _leave_on(profile, tables):
    """Addendum §3: MI and the MCI/MI mix are not allowed in EU leave-on products; a pasted list gets a note."""
    rules = tables.get("leave_on") or {}
    found = [k for k in dict.fromkeys(profile.get("keys", [])) if k in rules]
    if not found:
        return []
    product = profile.get("product") or {}
    applies = application(profile, tables)
    if applies == RINSE_OFF_APP:
        return []
    if applies != LEAVE_ON_APP:      # pasted, or a category that may be either
        return [{"level": GOOD_TO_KNOW, "code": "leave_on", "args": {"names": found}, "keys": found,
                 "text": gettext_noop("%(names)s: not allowed in EU leave-on products (creams, serums, sunscreens); allowed "
                                      "in rinse-off products such as face wash."),
                 "source_name": rules[found[0]][2], "source_url": rules[found[0]][3],
                 "source_date": rules[found[0]][4].isoformat(), "possible": False}]
    findings = []
    for key in found:
        reason, reason_bn, source_name, source_url, source_date = rules[key]
        text = gettext_noop("It contains %(name)s, not allowed in leave-on products in %(where)s since %(since)s. %(reason)s")
        if product.get("source_kind") == "retailer":
            text = gettext_noop("The list on %(source)s (checked %(checked)s) includes %(name)s, not allowed in leave-on "
                                "products in %(where)s since %(since)s. Check the label on your pack: newer packs may "
                                "differ. %(reason)s")
        findings.append({"level": BANNED, "code": "leave_on",
                         "args": {"name": key.replace("_", " "), "reason": reason, "where": gettext_noop("the EU"),
                                  "since": str(source_date.year), "source": _host(product.get("source_url", "")),
                                  "checked": product.get("checked_on", "")},
                         "text": text,
                         "reason_bn": reason_bn, "source_name": source_name, "source_url": source_url,
                         "source_date": source_date.isoformat(), "possible": False})
    return findings


def safety_check(profile, tables, under_3=False):
    """
    -> {"level", "findings": [{level, code, text, args, source_name, source_url, source_date, possible}], "label_note"}.
    `under_3` (IC-8): a children's product or a paste marked "for a baby" is also checked against the children's rules.
    """
    findings = []
    banned = profile.get("banned_product")
    if banned:
        findings.append({"level": BANNED, "code": "banned_product",
                         "text": gettext_noop("%(regulator)s named this product on %(date)s: %(reason)s"),
                         "args": {"regulator": banned["regulator"], "date": banned["source_date"], "reason": banned["reason"]},
                         "reason_bn": banned.get("reason_bn", ""), "source_name": banned["regulator"],
                         "source_url": banned["source_url"], "source_date": banned["source_date"], "possible": False,
                         "not_suggested": bool(banned.get("not_suggested"))})     # OD-3 (N-19b): named for mercury
        note = banned.get("substance_note")
        # Not when the list itself names the substance: its own finding already carries the text (code review L2).
        if note and banned.get("substance") not in {hit["term"] for hit in profile.get("safety", [])}:
            findings.append({"level": BANNED, "code": "banned_product_substance", "text": SUBSTANCE_NOTE,
                             "args": {"reason": note["reason"]}, "reason_bn": note["reason_bn"],
                             "source_name": note["source_name"], "source_url": note["source_url"],
                             "source_date": note["source_date"], "possible": False,
                             "not_suggested": bool(banned.get("not_suggested"))})
    brand = profile.get("medicine_brand")
    if brand:
        # OD-2 (owner decision N-19a; N-15 wording, no commands). The generics' own findings follow (prescription and
        # pregnancy notes); a brand with no sourced mapping gets the general prescription-medicine note only.
        text = BRAND_CONTAINS if brand["generics"] else BRAND_NO_MAPPING
        findings.append({"level": RESTRICTED, "code": "brand_medicine", "text": text,
                         "args": {"brand": brand["brand"], "generics": ", ".join(brand["generics"])}, "reason_bn": "",
                         "source_name": brand["source_name"], "source_url": brand["source_url"],
                         "source_date": brand["source_date"], "possible": False})
    product = profile.get("product") or {}
    retailer = product.get("source_kind") == "retailer"
    for hit in profile.get("safety", []):
        where, since = jurisdiction(hit)
        if hit.get("in_name"):
            code, text = "name_mentions", gettext_noop("The product name mentions %(name)s. %(reason)s")
        elif hit["level"] == "banned" and retailer and where == "the EU" and since:
            # Addendum §4: a retailer may have copied an old or foreign list, so say where it came from.
            code, text = "banned_substance", gettext_noop("The list on %(source)s (checked %(checked)s) includes %(name)s, "
                                                          "which is not allowed in cosmetics in %(where)s since %(since)s. "
                                                          "Check the label on your pack: newer packs may differ. %(reason)s")
        elif hit["level"] == "banned" and retailer and where == "the EU":
            code, text = "banned_substance", gettext_noop("The list on %(source)s (checked %(checked)s) includes %(name)s, "
                                                          "which is not allowed in cosmetics in %(where)s. Check the label on "
                                                          "your pack: newer packs may differ. %(reason)s")
        elif hit["level"] == "banned" and where and since:
            code, text = "banned_substance", gettext_noop("It contains %(name)s, which is not allowed in cosmetics in %(where)s "
                                                          "since %(since)s. %(reason)s")
        elif hit["level"] == "banned" and where:
            # L11: the source is the 2009 regulation itself, not the date the ban started, so no year.
            code, text = "banned_substance", gettext_noop("It contains %(name)s, which is not allowed in cosmetics in %(where)s. "
                                                          "%(reason)s")
        elif hit["level"] == "banned":
            code, text = "banned_substance", gettext_noop("It contains %(name)s, which is on a regulator's list of substances not "
                                                          "allowed in cosmetics. %(reason)s")
        elif hit["rx_only"]:
            # IC-8c rule 4: the reason itself says "a prescription medicine in Bangladesh: if a doctor prescribed it, ...".
            code, text = "restricted_rx", gettext_noop("It contains %(name)s. %(reason)s")
        else:
            code, text = "restricted", gettext_noop("It contains %(name)s, which is restricted in cosmetics. %(reason)s")
        if hit.get("possible"):
            text = gettext_noop("We think this says %(name)s (\"%(raw)s\"). Check the label.") + " " + text
        findings.append({"level": BANNED if hit["level"] == "banned" else RESTRICTED, "code": code, "text": text,
                         "args": {"name": hit["term"], "raw": hit.get("raw", ""), "reason": hit["reason"], "where": where,
                                  "since": since, "source": _host(product.get("source_url", "")),
                                  "checked": product.get("checked_on", "")},
                         "reason_bn": hit.get("reason_bn", ""), "source_name": hit["source_name"],
                         "source_url": hit["source_url"], "source_date": hit["source_date"], "possible": bool(hit.get("possible")),
                         "not_suggested": bool(hit.get("not_suggested"))})
    if product.get("medicated_claim"):
        # IC-12 (N-15 wording): a product sold as medicated. Kept beside any cosmetic finding (Zelso, Platina shampoos).
        findings.append({"level": GOOD_TO_KNOW, "code": "medicated", "text": MEDICATED_NOTE,
                         "args": {"claim": product["medicated_claim"]}, "reason_bn": "",
                         "source_name": _host(product.get("source_url", "")), "source_url": product.get("source_url", ""),
                         "source_date": product.get("checked_on", ""), "possible": False})
    findings += _leave_on(profile, tables)
    if under_3:
        findings += _child_rules(profile, tables)
    flags = profile["flags"]

    def names(keys):
        return [k for k in dict.fromkeys(keys) if k]

    pregnancy = names(_pregnancy_unsafe_keys(profile, tables["unsafe_keys"]) + _pregnancy_unsafe_terms(profile))
    if under_3:
        pregnancy = []          # L13: a product for a child under 3 is not used by a pregnant person on herself
    notes = (
        # M9 (healthcare-reviewer): the note names breastfeeding too.
        ("gtk_pregnancy", pregnancy, gettext_noop("%(names)s: this app doesn't suggest it during pregnancy or "
                                                  "breastfeeding. This matters if you are pregnant or breastfeeding.")),
        ("gtk_reactive", names(flags.get("reactive_irritant", [])),
         gettext_noop("%(names)s can sting or redden skin that reacts easily.")),
        ("gtk_allergen", names(flags.get("eu_fragrance_allergen", [])),
         gettext_noop("%(names)s can cause allergy in some people; the EU requires it to be named on the label.")),
        ("gtk_fragrance", names(flags.get("fragrance", []) + flags.get("essential_oil", [])),
         gettext_noop("It has added fragrance or essential oils (%(names)s).")),
        ("gtk_exfoliant", names(flags.get("exfoliant", []) + [k for k in profile["keys"] if k in EXFOLIANT_FAMILIES]),
         gettext_noop("%(names)s exfoliates (removes dead skin). Use sunscreen by day.")),
    )
    for code, keys, text in notes:
        if keys:
            findings.append({"level": GOOD_TO_KNOW, "code": code, "text": text, "args": {"names": keys}, "keys": keys,
                             "source_name": "", "source_url": "", "source_date": "", "possible": False})
    levels = {f["level"] for f in findings}
    if BANNED in levels or RESTRICTED in levels or GOOD_TO_KNOW in levels:
        level = BANNED if BANNED in levels else RESTRICTED if RESTRICTED in levels else GOOD_TO_KNOW
        headline = None
    elif not profile.get("has_list"):
        level, headline = NO_LIST, NO_LIST_WHITENING if _whitening(profile, tables) else LEVEL_TEXT[NO_LIST]
    elif profile.get("unknown") or profile.get("truncated"):
        level, headline = PARTIAL, LEVEL_TEXT[PARTIAL]
    else:
        level, headline = NONE, LEVEL_TEXT[NONE]
    if not profile.get("has_list") and level in (BANNED, RESTRICTED, GOOD_TO_KNOW):
        findings.append({"level": NO_LIST, "code": "no_list", "text": NO_LIST_WHITENING if _whitening(profile, tables) else LEVEL_TEXT[NO_LIST],
                         "args": {}, "source_name": "", "source_url": "", "source_date": "", "possible": False})
    return {"level": level, "headline": headline, "headline_args": {"count": len(profile.get("unknown") or [])},
            "findings": findings, "label_note": LABEL_NOTE}


def _whitening(profile, tables):
    """A whitening or beauty cream: its category says so (ProductCategory.whitening, IC-8) or its name does."""
    product = profile.get("product") or {}
    name = (product.get("name_norm") or "").casefold()
    return product.get("category") in tables.get("whitening_categories", ()) or any(word in f" {name} " for word in WHITENING_WORDS)


def _label(key, rows):
    row = rows.get(key) or {}
    return row.get("label") or row.get("inci") or key.replace("_", " ").title()


def _phase_min(key, rows):
    return (rows.get(key) or {}).get("phase_min") if (rows.get(key) or {}).get("is_routine") else (2 if key in STRONG_DEFAULT else 1)


# F1 (My Shelf): the ingredient groups the clash rules (skin.models.ClashRule) are written in. The same sets as the checker's
# own clashes: every retinoid (retinal, adapalene, tretinoin ...) is read as the "retinol" family (IC-13).
CLASH_GROUP_KEYS = ("retinoid", "exfoliating_acid", "benzoyl_peroxide", "strong_active")


def active_groups(profile, rows=None):
    """F1: the clash-rule groups a product belongs to, from its checker profile (keys and flags)."""
    keys, flags = set(profile.get("keys") or []), profile.get("flags") or {}
    groups = set()
    if "retinol" in keys:
        groups.add("retinoid")
    if keys & EXFOLIANT_FAMILIES or flags.get("exfoliant"):
        groups.add("exfoliating_acid")
    if "benzoyl_peroxide" in keys or any("benzoyl" in k for k in flags.get("strong_active", [])):
        groups.add("benzoyl_peroxide")
    # The checker's strong set and flags only: a routine ingredient's later phase (niacinamide, phase 2) is about pacing a
    # routine, not about irritation, so it does not make a product a strong active here.
    if keys & STRONG_DEFAULT or set(flags) & STRONG_FLAGS:
        groups.add("strong_active")
    return sorted(groups)


def _clashes(keys, flags, user, rows):
    """Well-evidenced pairs only (design §3.5): retinoid x exfoliating acid; benzoyl peroxide x retinoid; vitamin C (PROVISIONAL)."""
    product = set(keys)
    exfoliant = bool(set(flags.get("exfoliant", [])) or product & EXFOLIANT_FAMILIES)
    bp = any("benzoyl" in k for k in flags.get("strong_active", []))
    out = []
    for slot, slot_keys in (("night", set(user.get("pm") or [])), ("morning", set(user.get("am") or []))):
        other_slot = "morning" if slot == "night" else "night"
        if exfoliant and "retinol" in slot_keys and "retinol" not in product:
            out.append(("retinol", slot, other_slot))
        if "retinol" in product and slot_keys & EXFOLIANT_FAMILIES:
            out.append((sorted(slot_keys & EXFOLIANT_FAMILIES)[0], slot, other_slot))
        if bp and "retinol" in slot_keys:
            out.append(("retinol", slot, other_slot))
        if "vitamin_c" in product and slot_keys & ({"retinol"} | EXFOLIANT_FAMILIES):
            out.append((sorted(slot_keys & ({"retinol"} | EXFOLIANT_FAMILIES))[0], slot, other_slot))
        if (product & ({"retinol"} | EXFOLIANT_FAMILIES) or exfoliant) and "vitamin_c" in slot_keys:
            out.append(("vitamin_c", slot, other_slot))
    seen, unique = set(), []
    for other, slot, other_slot in out:
        if other not in seen:
            seen.add(other)
            unique.append({"other": _label(other, rows), "slot": slot, "other_slot": other_slot})
    return unique


def personal_verdict(profile, user, tables, safety):
    """-> {"verdict", "reasons": [{level, code, text, args}], "good": [{code, text, args}]}."""
    rows, unsafe = tables["rows"], tables["unsafe_keys"]
    keys, flags = profile["keys"], profile["flags"]
    weights = {}
    for item in profile["items"]:
        for k in (item["key"], item["family"]):
            if k:
                weights[k] = max(weights.get(k, 0), item["weight"])
    reasons = []

    def add(level, code, text, args=None):
        reasons.append({"level": level, "code": code, "text": text, "args": args or {}})

    def labels(ks):
        return ", ".join(_label(k, rows) for k in dict.fromkeys(ks))

    levels = {f["level"] for f in safety["findings"]}
    banned = [f for f in safety["findings"] if f["level"] == BANNED]
    eu_only = banned and all((f.get("args") or {}).get("where") == "the EU" for f in banned)
    if eu_only and (profile.get("product") or {}).get("source_kind") == "retailer":
        # Addendum §4 (healthcare-reviewer): an EU-only ban on a retailer's list that may be old or foreign.
        add(NOT_FOR_YOU, "banned", gettext_noop("Its list includes something not allowed in EU cosmetics (see the safety notes). "
                                                "If your pack lists it too, you may prefer another product."))
    elif eu_only:
        add(NOT_FOR_YOU, "banned", gettext_noop("It contains something not allowed in EU cosmetics (see the safety notes). You "
                                                "may prefer another product."))
    elif banned:
        # H1 (healthcare-reviewer): name the substance when it is known (mercury, a regulator's list); a BSTI-named product
        # keeps the general text (since OD-3 every seeded one links to mercury, which the pregnancy reason names, R-103; naming
        # it here too is an open wording question in docs/reports/sprint-12.md). The key and its label are unchanged.
        found = [(f.get("args") or {}).get("name") for f in banned if f["code"] in ("banned_substance", "name_mentions")]
        found = [name for name in dict.fromkeys(found) if name]
        if found:
            add(NOT_FOR_YOU, "banned", gettext_noop("It contains %(name)s (see the safety notes). You may prefer another product."),
                {"name": found})        # a list, so each name is shown in the reader's language (R-104)
        else:
            add(NOT_FOR_YOU, "banned", gettext_noop("It includes something on a regulator's list (see the safety notes)."))
    if RESTRICTED in levels:
        add(NOT_FOR_YOU, "medicine_only", gettext_noop("It contains a prescription medicine. If a doctor prescribed it, use it the "
                                                       "way they advised; if not, ask a doctor first."))
    if user.get("red_flag"):
        add(NOT_FOR_YOU, "red_flag", gettext_noop("Your answers suggest seeing a dermatologist. It's worth asking them before you "
                                                  "add new products."))
    if user.get("pregnant"):
        pregnancy = _pregnancy_unsafe_keys(profile, unsafe)
        rx = _pregnancy_unsafe_terms(profile)
        if pregnancy or rx:
            add(NOT_FOR_YOU, "pregnancy", gettext_noop("It has %(names)s, which this app doesn't suggest during pregnancy or "
                                                       "breastfeeding. Ask your doctor before using it."),
                {"names": [labels(pregnancy)] * bool(pregnancy) + rx})      # a list: see R-104 above
    strong = [k for k in keys if _phase_min(k, rows) > 1 or k in STRONG_DEFAULT]
    has_strong_flag = bool(set(flags) & STRONG_FLAGS)
    # S8-11 C15 (owner decision 13): a retinoid on reactive skin is "Not for you", like an exfoliating acid.
    if user.get("reactive") and (has_strong_flag or "retinol" in keys or set(keys) & EXFOLIANT_FAMILIES):
        add(NOT_FOR_YOU, "reactive_strong", gettext_noop("It has an exfoliating acid or another strong active. Your skin reacts "
                                                         "easily, and these can sting and redden it."))
    if user.get("phased") and (strong or has_strong_flag):
        names = {"names": labels(strong) or gettext_noop("exfoliating acids")}
        if user.get("phased") == "barrier_state":
            add(NOT_FOR_YOU, "phased", gettext_noop("Not yet: your plan repairs your skin barrier first. Strong actives like "
                                                    "%(names)s come later, when your plan says so."), names)
        else:
            add(NOT_FOR_YOU, "phased", gettext_noop("Not yet: your plan adds strong actives like %(names)s one phase at a time, "
                                                    "when your plan says so."), names)

    if user.get("pregnant") and (flags.get("pregnancy_ask_doctor") or flags.get("essential_oil")):
        add(CARE, "pregnancy_ask", gettext_noop("It has %(names)s. Some are best avoided in pregnancy; ask your doctor."),
            {"names": labels(flags.get("pregnancy_ask_doctor", []) + flags.get("essential_oil", []))})
    if user.get("sensitive") or user.get("reactive"):
        irritants = [k for f in ("fragrance", "eu_fragrance_allergen", "essential_oil", "reactive_irritant") for k in flags.get(f, [])]
        if irritants:
            add(CARE, "fragrance_sensitive", gettext_noop("It has %(names)s, which often bother sensitive skin. Patch test first."),
                {"names": labels(irritants)})
        strong_for_sensitive = [k for k in keys if (rows.get(k) or {}).get("is_routine") and (rows.get(k) or {}).get("sensitivity_safe") is False]
        if strong_for_sensitive:
            add(CARE, "strong_for_sensitive", gettext_noop("%(names)s can be strong for sensitive skin. Start slowly, every other day."),
                {"names": labels(strong_for_sensitive)})
    drying = [k for k in flags.get("drying_alcohol", []) if weights.get(k, 0) >= 0.7]
    if drying and (user.get("skin_type") == "Dry" or user.get("sensitive")):
        add(CARE, "drying_alcohol", gettext_noop("It has drying alcohol high in the list, which can leave dry or sensitive skin tight."))
    for clash in _clashes(keys, flags, user, rows):
        add(CARE, "clash", gettext_noop("Your routine has %(other)s in the %(slot)s. Use this one in the %(other_slot)s, or on "
                                        "different days."), clash)
    routine = set(user.get("am") or []) | set(user.get("pm") or []) | set(user.get("routine_keys") or [])
    doubled_strong = [k for k in keys if k in routine and k in STRONG_DEFAULT]
    if doubled_strong:
        add(CARE, "double_strong", gettext_noop("Your routine already has %(names)s. Using one or the other is usually enough."),
            {"names": labels(doubled_strong)})
    if not profile.get("has_list") and _whitening(profile, tables):
        # Healthcare review 1: a whitening cream that hides its list is how mercury reaches people here.
        # IC-8c: the same text as the safety note (NO_LIST_WHITENING); shown as "Use with care" (service.display_labels).
        add(NOT_FOR_YOU, "no_list_whitening", NO_LIST_WHITENING)
    elif not profile.get("has_list"):
        add(CARE, "no_list", gettext_noop("It has no ingredient list we can check, so we can't say whether it suits you."))
    elif not keys and not flags and not profile.get("safety"):
        add(CARE, "unchecked", gettext_noop("We did not recognise its main ingredients, so we cannot say whether it suits you."))
    elif profile.get("unknown"):
        add(CARE, "unchecked", gettext_noop("We could not check every ingredient (%(count)s not recognised), so we cannot call it "
                                            "a good fit."), {"count": len(profile["unknown"])})
    if profile.get("truncated"):
        add(CARE, "truncated", gettext_noop("The list was too long to read in full; only the first %(count)s names were checked."),
            {"count": profile.get("count", 0)})
    if user.get("pregnant") and (profile.get("unknown") or profile.get("truncated")) and not any(r["level"] == NOT_FOR_YOU for r in reasons):
        add(CARE, "pregnant_unchecked", gettext_noop("You are pregnant or breastfeeding: ask your doctor about the ingredients we "
                                                     "could not check."))

    concerns = set(user.get("concerns") or [])
    good, new_targets = [], set()
    for key in keys:
        weight = weights.get(key, 0)
        hit = sorted(set((rows.get(key) or {}).get("targets") or []) & concerns)
        if hit and weight >= 0.2:
            low = weight < 0.4
            good.append({"code": "targets", "text": gettext_noop("It has %(name)s, an ingredient often used for %(concerns)s.")
                         + (" " + gettext_noop("(low in the list)") if low else ""),
                         "args": {"name": _label(key, rows), "concerns": hit}})
            if key not in routine and not low:
                new_targets.update(hit)
    if "spf" in keys:
        good.append({"code": "spf", "text": gettext_noop("It contains a UV filter. Check the pack for SPF 30 or more and PA+++."), "args": {}})
    actives = [k for k in keys if weights.get(k, 0) >= 0.4 and (rows.get(k) or {}).get("is_routine") and k not in NO_DOUBLING_NEEDED]
    if actives and not reasons and all(k in routine for k in actives) and not new_targets:
        add(NOT_NEEDED, "duplicate", gettext_noop("You already have %(names)s in your routine. You don't need another."),
            {"names": labels(actives)})
    if not good:
        good.append({"code": "nothing_targeted", "text": gettext_noop("It doesn't have an ingredient aimed at your top concerns."),
                     "args": {}})
    verdict = next((level for level in VERDICT_ORDER if any(r["level"] == level for r in reasons)), GOOD)
    order = {level: i for i, level in enumerate(VERDICT_ORDER)}
    return {"verdict": verdict, "reasons": sorted(reasons, key=lambda r: order[r["level"]]), "good": good}


def check(profile, user, tables, for_baby=False, me=False, label_text=""):
    """
    The whole result for one product: the safety check, the personal verdict (None without a skin profile, and IC-8: None
    outside face skincare, "face_only"), and the list. "under_3": the children's rules were checked against a list.
    SC-3: "for_baby": checked as a baby product; "baby_detected": "category" / "name" / None, whatever was chosen;
    "baby_auto": the reason when it was checked as a baby product without being asked.
    """
    personal_scope, under_3 = scope(profile, tables, for_baby, me, label_text)
    detected = baby_reason(profile, tables, label_text)
    safety = safety_check(profile, tables, under_3)
    rows = tables["rows"]
    ingredients = []
    for item in profile["items"]:
        row = rows.get(item["key"]) or {}
        ingredients.append({"raw": item["raw"], "key": item["key"], "family": item["family"], "how": item["how"],
                            "position": item["position"], "weight": item["weight"], "may_contain": item["may_contain"],
                            "strength": item.get("strength", ""), "flags": row.get("flags", [])})
    return {"safety": safety, "personal": personal_verdict(profile, user, tables, safety) if user and personal_scope else None,
            "ingredients": ingredients, "unknown": list(profile.get("unknown") or [])[:30],
            "truncated": bool(profile.get("truncated")), "count": profile.get("count", 0),
            # D2 (django-reviewer): the children's line only when there are active children's rules to check against.
            "face_only": not personal_scope, "under_3": under_3 and bool(profile.get("has_list")) and bool(tables.get("child_rules")),
            "for_baby": under_3, "baby_detected": detected, "baby_auto": detected if under_3 and not for_baby and (not me or detected == "category") else None}
