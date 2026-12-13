# =============================================================================
# db_access.py  —  Database Access Layer
#
# This file is the bridge between the database and logic.py / masks.py / goals.py.
#
# Every function:
#   1. Checks the Django cache first
#   2. If cache empty — loads from database
#   3. Stores result in cache for 1 hour
#   4. Returns data in the SAME FORMAT as the original Python dicts
#
# ARC-1: every key includes the shared content version. Any content save or
# delete (signals in apps.py) or bulk load (clear_all_caches) bumps it, so
# every worker reads fresh data on its next request.
#
# Cache keys:
#   ingredient_db, concern_timelines, conflict_pairs, avoid_map,
#   plain_text_keywords, next_goals, mask_db, goals_db, product_db, bn_content_map
# =============================================================================

import re

from django.db import connection, transaction
from django.db.models import F, Q

from .content_cache import bump_content_version, clear_local_content, content_get, content_set, versioned_key

from . import models as skin_models
from .content_sync import BANGLA_FIELDS
from .ingredients.parse import norm
from .models import (
    Ingredient, ConcernTimeline, ConflictPair, AvoidIngredient,
    PlainTextKeyword, NextGoal, FaceMask, SkinGoal, Product,
    BannedProduct, IngredientAlias, IngredientFlag, SafetySubstance, ProductCategory, ChildSafetyRule, MedicineProduct, ClashRule,
)


# E-3: bumped when the cached row shape changed (pregnancy_safe, caution), so a
# stale pre-deploy entry can't make every ingredient look pregnancy-safe.
INGREDIENT_DB_CACHE_KEY = "ingredient_db_v2"


def get_ingredient_db():
    """
    Returns INGREDIENT_DB format dict from database.
    {
        "niacinamide": {
            "label": "Niacinamide 5%",
            "targets": ["acne", "oiliness", ...],
            "why": "...",
            "sensitivity_safe": True,
            "dehydrated_safe": True,
            "phase_min": 2,
            "product_type": "serum",
            "time": "AM/PM",
        },
        ...
    }
    """
    cache_key = versioned_key(INGREDIENT_DB_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    for ingredient in Ingredient.objects.filter(is_active=True, is_routine=True):     # IC-1: never the checker rows
        result[ingredient.key] = {
            "label":            ingredient.label,
            "why":              ingredient.why,
            "targets":          ingredient.get_targets_list(),
            "sensitivity_safe": ingredient.sensitivity_safe,
            "dehydrated_safe":  ingredient.dehydrated_safe,
            "phase_min":        ingredient.phase_min,
            "product_type":     ingredient.product_type,
            "time":             ingredient.time,
            "pregnancy_safe":   ingredient.pregnancy_safe,
            "caution":          ingredient.caution,
        }

    content_set(cache_key, result)
    return result


def get_concern_timelines():
    """
    Returns CONCERN_TIMELINES format dict from database.
    {
        "acne": {"weeks": "4-6", "popup": "...", "purge_warning": True},
        ...
    }
    """
    cache_key = versioned_key("concern_timelines")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    for timeline in ConcernTimeline.objects.filter(is_active=True):
        result[timeline.concern_key] = {
            "weeks":         timeline.weeks,
            "popup":         timeline.popup_text,
            "purge_warning": timeline.purge_warning,
        }

    content_set(cache_key, result)
    return result


def get_conflict_pairs():
    """
    Returns CONFLICT_PAIRS format list from database.
    [("acne", "dryness"), ("acne", "sensitivity"), ...]
    """
    cache_key = versioned_key("conflict_pairs")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = []

    for pair in ConflictPair.objects.filter(is_active=True):
        result.append((pair.concern_a, pair.concern_b))

    content_set(cache_key, result)
    return result


def get_avoid_map():
    """
    Returns AVOID_MAP format dict from database.
    {
        "acne": ["Coconut oil", "Heavy cream moisturizers", ...],
        "sensitivity": ["Alcohol denat", ...],
        ...
    }
    """
    cache_key = versioned_key("avoid_map")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    for item in AvoidIngredient.objects.filter(is_active=True):
        if item.concern_key not in result:
            result[item.concern_key] = []
        result[item.concern_key].append(item.ingredient_name)

    content_set(cache_key, result)
    return result


def get_plain_text_keywords():
    """
    Returns PLAIN_TEXT_KEYWORDS format dict from database.
    {
        "acne": ["pimple", "pimples", "breakout", ...],
        "pigmentation": ["dark spot", ...],
        ...
    }
    """
    # E-15: key bumped to _v2 so a worker that missed the migration's cache clear
    # (LocMemCache is per process) cannot serve the old red_flag pregnancy words.
    cache_key = versioned_key("plain_text_keywords_v2")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    # Ordered, so keyword matching (which keeps the first of two keywords that
    # fold to the same phrase) is deterministic across cache refreshes (E-13).
    for item in PlainTextKeyword.objects.filter(is_active=True).order_by("concern_key", "keyword"):
        if item.concern_key not in result:
            result[item.concern_key] = []
        result[item.concern_key].append(item.keyword)

    content_set(cache_key, result)
    return result


def get_next_goals():
    """
    Returns NEXT_GOALS format dict from database.
    {
        "acne": "Once breakouts are controlled...",
        ...
    }
    """
    cache_key = versioned_key("next_goals")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    for item in NextGoal.objects.filter(is_active=True):
        result[item.concern_key] = item.goal_text

    content_set(cache_key, result)
    return result


def get_mask_db():
    """
    Returns MASK_DB format list from database.
    Includes nested ingredients and steps lists.
    Uses prefetch_related to load everything efficiently.

    [
        {
            "name": "Multani Mitti Cooling Mask",
            "benefit": "...",
            "frequency": "Once per week",
            "warning": "...",
            "for_types": ["Oily", "Combination"],
            "for_concerns": ["acne", "oiliness", ...],
            "avoid_if": ["Dry", "Sensitized", ...],
            "safe_level": "normal_only",
            "ingredients": ["2 tablespoons Multani Mitti", ...],
            "how_to_use": ["Mix all ingredients...", ...],
        },
        ...
    ]
    """
    cache_key = versioned_key("mask_db")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = []

    masks = FaceMask.objects.filter(
        is_active=True
    ).prefetch_related("ingredients", "steps")

    for mask in masks:
        ingredient_list = []
        for ing in mask.ingredients.all():
            ingredient_list.append(ing.text)

        step_list = []
        for step in mask.steps.all():
            step_list.append(step.text)

        result.append({
            "name":         mask.name,
            "benefit":      mask.benefit,
            "frequency":    mask.frequency,
            "warning":      mask.warning,
            "for_types":    mask.get_for_types_list(),
            "for_concerns": mask.get_for_concerns_list(),
            "avoid_if":     mask.get_avoid_if_list(),
            "safe_level":   mask.safe_level,
            "is_fallback":  mask.is_fallback,
            "ingredients":  ingredient_list,
            "how_to_use":   step_list,
        })

    content_set(cache_key, result)
    return result


def get_goals_db():
    """
    Returns GOALS_DB format dict from database.
    Includes nested phase3_ingredients list.

    {
        "glow": {
            "label": "Natural Glow",
            "key": "glow",
            "requires_stable": ["sensitivity", ...],
            "phase3_ingredients": ["Vitamin C 10%", ...],
            "roadmap_text": "...",
            "naturally_supported_by": ["dullness", ...],
        },
        ...
    }
    """
    cache_key = versioned_key("goals_db")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    goals = SkinGoal.objects.filter(
        is_active=True
    ).prefetch_related("phase3_ingredients")

    for goal in goals:
        ingredient_list = []
        for ing in goal.phase3_ingredients.all():
            ingredient_list.append(ing.text)

        result[goal.key] = {
            "label":                  goal.label,
            "key":                    goal.key,
            "requires_stable":        goal.get_requires_stable_list(),
            "phase3_ingredients":     ingredient_list,
            "roadmap_text":           goal.roadmap_text,
            "naturally_supported_by": goal.get_naturally_supported_by_list(),
        }

    content_set(cache_key, result)
    return result


def get_product_db():
    """
    Returns product recommendations grouped by ingredient_key.

    {
        "niacinamide": [
            {
                "name": "The Ordinary Niacinamide 10% + Zinc 1%",
                "note": "Affordable and widely available in BD",
                "buy_link": "https://...",
                "compatible_skin_types": [],
                "sensitivity_safe": True,
                "budget_tier": "low",
            },
        ],
        ...
    }
    """
    cache_key = versioned_key("product_db")
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}

    for product in Product.objects.filter(is_active=True, is_recommendable=True):     # IC-5: imported products are never suggested
        key = product.ingredient_key
        if key not in result:
            result[key] = []
        result[key].append({
            "name":                  product.name,
            "note":                  product.note,
            "buy_link":              product.buy_link,
            "compatible_skin_types": product.get_compatible_types_list(),
            "sensitivity_safe":      product.sensitivity_safe,
            "budget_tier":           product.budget_tier,
        })

    content_set(cache_key, result)
    return result


# v2 (R-103): banned products carry their substance and its pregnancy flag; v3 (R-105): and its "what to know" note.
INGREDIENT_KB_CACHE_KEY = "ingredient_kb_v3"


def get_ingredient_kb():
    """
    IC-3: the ingredient checker's knowledge, plain data (no compiled regex; skin.ingredients.service adds that).
    {"names": {norm: key}, "rows": {key: {...}}, "buckets": {(first letter, len // 4): [names]},
     "safety": {term: row}, "banned_products": {norm: row}}
    """
    cache_key = versioned_key(INGREDIENT_KB_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached
    flags = {}
    for ingredient_id, flag in IngredientFlag.objects.filter(is_active=True).values_list("ingredient_id", "flag"):
        flags.setdefault(ingredient_id, []).append(flag)
    rows, ids = {}, {}
    fields = ("id", "key", "label", "label_bn", "inci_name", "family_key", "functions", "what_it_does", "what_it_does_bn",
              "targets", "is_base", "is_routine", "sensitivity_safe", "phase_min", "time", "pregnancy_safe",
              "may_do", "may_do_bn", "to_know", "to_know_bn", "pregnancy_note", "pregnancy_note_bn", "both_sides_sources",
              "rinse_off_both_sides")
    for row in Ingredient.objects.filter(is_active=True).values(*fields):
        ids[row["id"]] = row["key"]
        rows[row["key"]] = {
            "label": row["label"], "label_bn": row["label_bn"], "inci": row["inci_name"] or row["label"],
            "family": row["family_key"], "functions": list(row["functions"] or []), "what": row["what_it_does"],
            "what_bn": row["what_it_does_bn"], "targets": [t.strip() for t in (row["targets"] or "").split(",") if t.strip()],
            "is_base": row["is_base"], "is_routine": row["is_routine"], "sensitivity_safe": row["sensitivity_safe"],
            "phase_min": row["phase_min"], "time": row["time"], "flags": sorted(flags.get(row["id"], [])),
        }
        if row["may_do"] or row["to_know"]:        # IC-11: both sides, only on the rows that have them
            rows[row["key"]]["both_sides"] = {
                "may_do": row["may_do"], "may_do_bn": row["may_do_bn"], "to_know": row["to_know"], "to_know_bn": row["to_know_bn"],
                "pregnancy": row["pregnancy_note"], "pregnancy_bn": row["pregnancy_note_bn"],
                "sources": list(row["both_sides_sources"] or []), "rinse_off": dict(row["rinse_off_both_sides"] or {})}
    names = {}
    for ingredient_id, alias_norm in IngredientAlias.objects.filter(is_active=True).values_list("ingredient_id", "norm"):
        if ingredient_id in ids:
            names[alias_norm] = ids[ingredient_id]
    buckets = {}
    for name in names:
        buckets.setdefault((name[:1], len(name) // 4), []).append(name)
    safety = {}
    other_names = []
    for row in SafetySubstance.objects.filter(is_active=True).order_by("level").values(
            "level", "term", "term_bn", "rx_only", "pregnancy_unsafe", "not_suggested", "reason", "reason_bn", "source_name", "source_url",
            "source_date", "ingredient_id"):
        row["source_date"] = row["source_date"].isoformat()
        ingredient_id = row.pop("ingredient_id")
        safety.setdefault(row["term"], row)      # banned sorts first, so it wins over restricted
        # Healthcare review 2: a banned substance is caught by its Bangla name and by every name of its ingredient
        # ("Lilial", "Pyrithione Zinc", "ZPT", পারদ), not only by the term itself.
        if row["level"] == "banned":
            if row["term_bn"]:
                other_names.append((norm(row["term_bn"]), row))
            key = ids.get(ingredient_id)
            if key and not rows[key]["is_routine"]:
                other_names += [(alias, row) for alias, alias_key in names.items() if alias_key == key]
    for name, row in other_names:
        if name:
            safety.setdefault(name, row)
    banned = {}
    for row in BannedProduct.objects.filter(is_active=True).order_by("-source_date").values(
            "name", "norm", "aliases", "regulator", "reason", "reason_bn", "source_url", "source_date",
            "substance__not_suggested", "substance__is_active", "substance__term", "substance__pregnancy_unsafe",
            "substance__reason", "substance__reason_bn", "substance__source_name", "substance__source_url", "substance__source_date",
            "substance__level", "substance__rx_only"):
        row["source_date"] = row["source_date"].isoformat()
        # OD-3 (N-19b): named for a not_suggested substance (mercury) -> the finding reads "Not suggested".
        flagged, active = row.pop("substance__not_suggested"), row.pop("substance__is_active")
        row["not_suggested"] = bool(flagged and active)
        # R-103: the substance it was named for counts in the pregnancy checks, like an ingredient hit, when active.
        term, unsafe = row.pop("substance__term"), row.pop("substance__pregnancy_unsafe")
        row["substance"] = term if active else ""
        row["pregnancy_unsafe"] = bool(unsafe and active)
        # R-105 (N-16): the substance's own "what to know" text and source, shown beside the regulator's line. Only a banned
        # substance's text (healthcare review M1): a prescription medicine's or a steroid's text ("if a doctor prescribed it",
        # "it calms itch") next to a product a regulator named would read as an endorsement.
        note = {k: row.pop(f"substance__{k}") for k in ("reason", "reason_bn", "source_name", "source_url", "source_date")}
        level, rx_only = row.pop("substance__level"), row.pop("substance__rx_only")
        banned_text = level == "banned" and not rx_only
        row["substance_note"] = ({**note, "source_date": note["source_date"].isoformat() if note["source_date"] else ""}
                                 if active and banned_text and note["reason"] else None)
        for name in [row["norm"], *(row["aliases"] or [])]:
            banned.setdefault(norm(name), row)
    result = {"names": names, "rows": rows, "buckets": buckets, "safety": safety, "banned_products": banned}
    content_set(cache_key, result)
    return result


PRODUCT_CATEGORIES_CACHE_KEY = "product_categories_v2"     # v2: rinse-off words and the rule levels


def get_product_categories():
    """
    IC-8: the product categories and the children's (under 3) rules, plain data.
    {"categories": {key: {"key", "name_en", "name_bn", "application", "personal_verdict", "under_3", "whitening",
                          "research_groups", "rinse_off_words"}},
     "child_rules": [{"code", "terms", "reason", "reason_bn", "source_name", "source_url", "source_date", "caution_leave_on",
                      "leave_on_only"}]}
    """
    cache_key = versioned_key(PRODUCT_CATEGORIES_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached
    categories = {}
    for row in ProductCategory.objects.order_by("key").values(
            "key", "name_en", "name_bn", "application", "personal_verdict", "under_3", "whitening", "research_groups",
            "rinse_off_words", "name_words"):
        row["rinse_off_words"] = [norm(w) for w in (row["rinse_off_words"] or []) if isinstance(w, str) and norm(w)]
        categories[row["key"]] = row
    rules = []
    for row in ChildSafetyRule.objects.filter(is_active=True).order_by("code").values(
            "code", "terms", "reason", "reason_bn", "source_name", "source_url", "source_date", "caution_leave_on", "leave_on_only",
            "categories"):
        row["source_date"] = row["source_date"].isoformat()
        row["terms"] = [norm(t) for t in (row["terms"] or []) if isinstance(t, str) and norm(t)]
        rules.append(row)
    result = {"categories": categories, "child_rules": rules}
    content_set(cache_key, result)
    return result


CLASH_RULES_CACHE_KEY = "clash_rules_v1"


def get_clash_rules():
    """
    F1 (My Shelf): the active clash rules, plain data, in code order:
    [{"code", "group_a", "group_b", "min_products", "when", "level", "title", "title_bn", "text", "text_bn", "source_name",
      "source_url", "source_date", "provisional"}]
    """
    cache_key = versioned_key(CLASH_RULES_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached
    rules = []
    for row in ClashRule.objects.filter(is_active=True).order_by("code").values(
            "code", "group_a", "group_b", "min_products", "when", "level", "title", "title_bn", "text", "text_bn", "source_name",
            "source_url", "source_date", "provisional"):
        row["source_date"] = row["source_date"].isoformat() if row["source_date"] else ""
        rules.append(row)
    content_set(cache_key, rules)
    return rules


MEDICINE_INDEX_CACHE_KEY = "medicine_index_v2"     # OD-2: rows carry their source


def get_medicine_index():
    """
    IC-9: the active medicine entries for search, plain data (about 380 rows), cached per content version.
    [{"pk", "brand", "brand_key", "generics", "form", "strength", "company", "source_url", "checked_on"}]
    """
    cache_key = versioned_key(MEDICINE_INDEX_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached
    result = []
    for row in MedicineProduct.objects.filter(is_active=True).order_by("brand_key", "form").values(
            "pk", "brand", "brand_key", "generics", "form", "strength", "company", "source_url", "checked_on"):
        row["generics"] = [norm(g) for g in (row["generics"] or []) if isinstance(g, str) and norm(g)]
        row["checked_on"] = row["checked_on"].isoformat() if row["checked_on"] else ""
        result.append(row)
    content_set(cache_key, result)
    return result


def clear_all_caches():
    """
    ARC-1: make every db_access entry stale in every worker (bumps the shared
    content version). Call this after bulk data loads (queryset updates and
    bulk_create send no signals).
    """
    bump_content_version()
    clear_local_content()


# I18N-2: the Bangla text kept next to each English content field. Only the
# view/API layer reads this (skin/localize.py); the engine stays English.
BANGLA_CONTENT_CACHE_KEY = "bn_content_map"


def get_bn_content_map():
    """
    {English content text: Bangla text} for every content field that has a
    Bangla version. A blank Bangla field is left out, so that text stays English.
    """
    cache_key = versioned_key(BANGLA_CONTENT_CACHE_KEY)
    cached = content_get(cache_key)
    if cached is not None:
        return cached

    result = {}
    for model_name, fields in BANGLA_FIELDS:
        model = getattr(skin_models, model_name)
        names = [name for field in fields for name in (field, f"{field}_bn")]
        rows = model.objects.all()
        if any(field.name == "is_active" for field in model._meta.fields):
            rows = rows.filter(is_active=True)
        for row in rows.values_list(*names):
            for english, bangla in zip(row[::2], row[1::2]):
                if english and english.strip() and bangla and bangla.strip():
                    result.setdefault(english.strip(), bangla.strip())

    content_set(cache_key, result)
    return result


SEARCH_LIMIT = 20
_BENGALI = re.compile(r"[ঀ-৿]")


def _product_row(product):
    return {"kind": "product", "pk": product.pk, "brand": product.brand, "name": product.name, "variant": product.variant,
            "category": product.category_id or "", "has_inci": product.has_inci, "price_min_bdt": product.price_min_bdt,
            "price_max_bdt": product.price_max_bdt}


SEARCH_WORD_SIMILARITY = 0.3


def product_search_queryset(q):
    """
    LOW (PR #10 review): the filter is the word-similarity operator (search_text %> q, i.e. word_similarity(q, search_text)
    >= pg_trgm.word_similarity_threshold) or LIKE, both served by the product_search_trgm GIN index; the old filter on the
    similarity annotation, and ILIKE on UPPER(search_text), could not use it. search_text and q are both normalised
    (case-folded), so LIKE finds what ILIKE did. The caller sets the threshold to SEARCH_WORD_SIMILARITY. PostgreSQL only.
    """
    assert connection.vendor == "postgresql", "product_search_queryset uses pg_trgm operators"
    from django.contrib.postgres.search import TrigramWordSimilarity
    from django.db.models.functions import Round

    return (Product.objects.filter(is_active=True, is_demo=False)
            .filter(Q(search_text__trigram_word_similar=q) | Q(search_text__contains=q))
            .annotate(sim=TrigramWordSimilarity(q, "search_text"))
            .annotate(band=Round("sim", precision=1))
            .order_by("-band", F("weekly_sales").desc(nulls_last=True), "-sim", "brand", "name"))


def search_product_rows(q):
    """
    IC-6 (design §5): catalogue products and BSTI-named products for an already normalised query. Trigram word
    similarity on Postgres (popular products first when the scores are close, addendum §1); Bangla and other databases
    use icontains. Demo rows are never shown: they are not real products.
    """
    products = Product.objects.filter(is_active=True, is_demo=False)
    bangla = bool(_BENGALI.search(q))
    if connection.vendor == "postgresql" and not bangla:
        from django.contrib.postgres.search import TrigramSimilarity

        with transaction.atomic(), connection.cursor() as cursor:
            # The %> operator reads this threshold (default 0.6); 0.3 is the cut the search has always used. Review: set
            # with set_config (works with server-side binding too) and put back afterwards, because inside an outer
            # transaction this atomic() is only a savepoint and a local setting would last to the end of that transaction.
            cursor.execute("SELECT word_similarity('', '')")       # loads pg_trgm, so its setting exists in this session
            cursor.execute("SELECT current_setting('pg_trgm.word_similarity_threshold')")
            before = cursor.fetchone()[0]
            cursor.execute("SELECT set_config('pg_trgm.word_similarity_threshold', %s, true)", [str(SEARCH_WORD_SIMILARITY)])
            try:
                found = list(product_search_queryset(q)[:SEARCH_LIMIT])
            finally:
                cursor.execute("SELECT set_config('pg_trgm.word_similarity_threshold', %s, true)", [before])
        banned = (BannedProduct.objects.filter(is_active=True).annotate(sim=TrigramSimilarity("norm", q))
                  .filter(Q(sim__gte=0.5) | Q(norm__icontains=q)).order_by("-sim", "name")[:5])
    else:
        import difflib
        found = list(products.filter(search_text__icontains=q)[:200])
        found.sort(key=lambda p: (-round(difflib.SequenceMatcher(None, q, p.search_text).ratio(), 1),
                                  -(p.weekly_sales or 0), p.brand, p.name))
        found = found[:SEARCH_LIMIT]
        banned = BannedProduct.objects.filter(is_active=True, norm__icontains=q).order_by("name")[:5]
    return {"products": [_product_row(p) for p in found],
            "banned": [{"kind": "banned", "pk": b.pk, "name": b.name, "regulator": b.regulator, "reason": b.reason,
                        "reason_bn": b.reason_bn, "source_url": b.source_url, "source_date": b.source_date.isoformat()}
                       for b in banned]}


def get_sunscreen_products():
    """
    IC-10: the visible sunscreens with a price (the cost-per-day list reads their size from the variant). Product rows,
    not cached here: skin.ingredients.service caches the built list per content version (a Product save bumps it).
    """
    return list(Product.objects.filter(is_active=True, is_demo=False, category_id="sunscreen", price_min_bdt__gt=0)
                .exclude(variant="").order_by("pk"))
