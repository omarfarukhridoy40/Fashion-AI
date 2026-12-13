"""
SC-1: one answer card for a product checked by search or paste (the label scan, SC-2, ends here too).

Signed in with a skin profile: is it right for me (the personal verdict's label), why, what to watch for, what it shares with
My Shelf (only under the current My Shelf consent), and for a catalogue product with a price up to 3 cheaper fits that pass
every BIZ-1 rule (skin/suggestions.py). Anyone else: the safety level and a quiz link. Calm words, no commands (N-15).
The card only re-arranges what the checker already found; it adds no clinical judgement of its own.
"""

from django.urls import reverse
from django.utils.translation import gettext, gettext_noop

from . import suggestions as rules
from .ingredients import service as checker
from .ingredients.verdict import BANNED, CARE, CLASH_GROUP_KEYS, GOOD, GOOD_TO_KNOW, NO_DOUBLING_NEEDED, RESTRICTED, active_groups

TITLE = gettext_noop("Your answer")
WHY = gettext_noop("Why")
WATCH = gettext_noop("What to watch for")
SHELF = gettext_noop("On your shelf")
SHELF_SAME = gettext_noop("This product is already on your shelf.")
SHELF_OVERLAP = gettext_noop("%(names)s: also in %(product)s on your shelf.")
SHELF_STRONG = gettext_noop("%(product)s on your shelf also has a strong active. The notes on My Shelf show how the two fit together.")
FITS = gettext_noop("Cheaper fits for you")
FITS_NOTE = gettext_noop("Each passes every check we use for suggestions, and costs less than this one.")
FITS_EMPTY = gettext_noop("No cheaper product in our list passes every check yet.")
QUIZ_SIGNED_OUT = gettext_noop("Sign in and take the skin quiz to see whether this suits your skin.")
QUIZ_NO_PROFILE = gettext_noop("Take the skin quiz to see whether this suits your skin.")
QUIZ_LINK = gettext_noop("Take the skin quiz")
BABY_NOTE = gettext_noop("Checked for a baby: the children's rules apply here, not your own skin answers.")
WATCH_MORE = gettext_noop("More in the full check below.")
NOT_ADVICE = gettext_noop("Based on the ingredients we recognised and your own answers. Not medical advice.")
MAX_LINES = 3
WATCH_LEVELS = (BANNED, RESTRICTED, GOOD_TO_KNOW)
# Healthcare review H2: never cut a reason to ask a doctor first, or the user's own avoid list.
KEEP_REASONS = checker.ASK_DOCTOR_REASONS | {"my_avoid"}
FIT_VERDICTS = (GOOD, CARE)


def _actives(profile, rows):
    """The product's main ingredients for "cheaper fits": routine ingredients high in its list (the plain ones only if alone)."""
    weights = {}
    for item in profile.get("items") or []:
        for key in (item["key"], item["family"]):
            if key and (rows.get(key) or {}).get("is_routine"):
                weights[key] = max(weights.get(key, 0), item["weight"])
    high = [k for k, w in weights.items() if w >= rules.KEY_MIN_WEIGHT]
    return [k for k in high if k not in NO_DOUBLING_NEEDED] or high


def _shelf_lines(request_user, profile, product_pk, rows):
    """What this product shares with the user's own shelf; None without the current My Shelf consent."""
    from shelf.services import has_consent, item_profile        # local: shelf imports the checker
    if not getattr(request_user, "is_authenticated", False) or not has_consent(request_user):
        return None
    mine = {k for i in profile.get("items") or [] for k in (i["key"], i["family"]) if k and (rows.get(k) or {}).get("is_routine")}
    strong = set(active_groups(profile, rows)) & set(CLASH_GROUP_KEYS)
    lines, same = [], False
    for item in request_user.shelf_items.select_related("product").order_by("created_at"):
        if product_pk and item.product_id == product_pk:
            if not same:                                                  # the same product twice: one line
                lines.insert(0, gettext(SHELF_SAME))
            same = True
            continue
        theirs_profile = item_profile(item)
        theirs = {k for i in theirs_profile.get("items") or [] for k in (i["key"], i["family"]) if k}
        shared = [checker.label_for(k, rows) for k in sorted(mine & theirs)]
        if shared:
            lines.append(gettext(SHELF_OVERLAP) % {"names": ", ".join(shared), "product": item.name})
        # Healthcare review M6: a second strong active (F1's clash groups) is named; My Shelf's notes say how they fit.
        if strong and set(active_groups(theirs_profile, rows)) & set(CLASH_GROUP_KEYS):
            lines.append(gettext(SHELF_STRONG) % {"product": item.name})
    return lines


def _cheaper_fits(product, profile, user, rows, request_user):
    """Up to 3 products cheaper than this one, same category, sharing its main ingredients, passing every BIZ-1 rule."""
    from .checker_views import my_avoid_keys                            # local: checker_views imports this module
    from .product_suggestions import candidate_index, evaluate          # local: product_suggestions imports models
    price = product.price_min_bdt or product.price_bdt
    keys = _actives(profile, rows)
    if not price or not keys or product.category_id not in rules.SUGGEST_CATEGORIES:
        return None
    pool = [c for c in candidate_index().values() if c["pk"] != product.pk and c["category"] == product.category_id
            and (c["price"] or 0) < price]
    return evaluate(pool, keys, frozenset({product.category_id}), user, my_avoid_keys(request_user))


def answer_card(found, profile, user, request_user=None, product=None):
    """
    The card for one check (`found`: service.check's result). `user`: the checker facts (None: signed out or no profile).
    `product`: the catalogue product, or None for a pasted (or scanned) list.
    """
    rows = checker.tables()["rows"]
    safety, personal = found["safety"], found["personal"]
    # Healthcare review H1: the most serious first; every banned or restricted finding stays, notes fill up to MAX_LINES.
    ranked = sorted((f for f in safety["findings"] if f["level"] in WATCH_LEVELS), key=lambda f: WATCH_LEVELS.index(f["level"]))
    serious = [f["text"] for f in ranked if f["level"] != GOOD_TO_KNOW]
    notes = [f["text"] for f in ranked if f["level"] == GOOD_TO_KNOW]
    watch = serious + notes[:max(0, MAX_LINES - len(serious))]
    watch_more = len(ranked) - len(watch)
    if found.get("my_avoid") and not found["my_avoid"]["in_verdict"]:
        # SC-3 review L6: on a baby check the adult's own list comes after the children's serious findings.
        watch.insert(len(serious) if found.get("for_baby") else 0, found["my_avoid"]["text"])
    card = {"title": gettext(TITLE), "why_title": gettext(WHY), "watch_title": gettext(WATCH), "level": safety["level"],
            "watch": watch, "watch_more": watch_more, "watch_more_text": gettext(WATCH_MORE), "personal": bool(personal), "verdict": None, "why": [], "shelf": None, "fits": None,
            "shelf_title": gettext(SHELF), "fits_title": gettext(FITS), "fits_note": gettext(FITS_NOTE),
            "fits_empty": gettext(FITS_EMPTY), "not_advice": gettext(NOT_ADVICE), "quiz_url": "", "quiz_text": "", "quiz_link": ""}
    if personal:
        if personal["verdict"] == GOOD:
            why = personal["good"][:MAX_LINES]
        else:
            kept = [r for r in personal["reasons"] if r.get("code") in KEEP_REASONS]
            rest = [r for r in personal["reasons"] if r.get("code") not in KEEP_REASONS]
            chosen = kept + rest[:max(0, MAX_LINES - len(kept))]
            why = [r["text"] for r in personal["reasons"] if r in chosen]
        card.update(verdict=personal["verdict"], label=personal["verdict_label"], why=why)
        card["shelf"] = _shelf_lines(request_user, profile, product.pk if product else None, rows)
        # Healthcare review H3, M4, M5: no cheaper "fit" for a medicine or a banned product, for a red-flag user, or when the
        # verdict is not a fit (a cheaper swap for a prescribed medicine, or "You don't need another", would mislead).
        fits_allowed = (personal["verdict"] in FIT_VERDICTS and safety["level"] not in (BANNED, RESTRICTED)
                        and not (user or {}).get("red_flag"))
        if product is not None and fits_allowed:
            card["fits"] = _cheaper_fits(product, profile, user, rows, request_user)
        return card
    card["label"] = safety["level_label"] or safety["headline"]
    card["headline"] = safety["headline"] if safety["level_label"] else ""
    if found.get("for_baby"):
        card["note"] = gettext(BABY_NOTE)
    elif found.get("face_only"):
        card["note"] = found["face_only_note"]
    elif user is None:
        signed_in = getattr(request_user, "is_authenticated", False)
        card.update(quiz_url=reverse("skin_form"), quiz_text=gettext(QUIZ_NO_PROFILE if signed_in else QUIZ_SIGNED_OUT),
                    quiz_link=gettext(QUIZ_LINK))
    return card
