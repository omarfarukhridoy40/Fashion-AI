"""
IC-1: the ingredient checker's knowledge (docs/design/ingredient-checker.md §1.1).

inci_1.py and inci_2.py hold one tuple per ingredient:
    (key, INCI name, functions, synonyms "a|b", flags "x y", concern targets "a|b", plain English, plain Bangla)
functions.py explains each CosIng function in plain English and Bangla. Names and functions follow the EU CosIng
inventory (https://ec.europa.eu/growth/tools-databases/cosing/, reused under Commission Decision 2011/833/EU with
attribution; see RS-20 §2.1). No comedogenic ratings (RS-20 §1.1).

load_knowledge() is the one writer: the data migration 0026 and load_initial_data both call it, so a migrated
database and a fresh one hold the same rows. It uses only the models it is given (historical models in migrations).
"""

import datetime
import re

from ..ingredients.match import _family as family_of
from ..ingredients.parse import norm

CHECKED_ON = datetime.date(2026, 12, 11)
_REPO = "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/"
EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"

# One source per flag kind (each flag row stores it). PROVISIONAL until the dermatologist review (LAUNCH_CHECKLIST §8).
FLAG_SOURCES = {
    "pregnancy_avoid": ("Fashion AI pregnancy floor (skin/logic.py PREGNANCY_UNSAFE_FLOOR, clinical decisions)",
                        _REPO + "review/clinical-decisions.md"),
    "pregnancy_ask_doctor": ("Fashion AI clinical decisions (ask a doctor in pregnancy)", _REPO + "review/clinical-decisions.md"),
    "reactive_irritant": ("Fashion AI ingredient review RS-20 (healthcare-reviewed)", _REPO + "research/RS-20-ingredient-checkers.md"),
    "eu_fragrance_allergen": ("EU Regulation 2023/1545 (labelled fragrance allergens, Annex III of 1223/2009)",
                              "https://eur-lex.europa.eu/eli/reg/2023/1545/oj"),
    "fragrance": ("EU Regulation 1223/2009 Article 19 (labelling of parfum)", EU_1223),
    "essential_oil": ("Fashion AI ingredient review RS-20", _REPO + "research/RS-20-ingredient-checkers.md"),
    "exfoliant": ("Fashion AI ingredient review RS-20", _REPO + "research/RS-20-ingredient-checkers.md"),
    "strong_active": ("Fashion AI ingredient review RS-20", _REPO + "research/RS-20-ingredient-checkers.md"),
    "drying_alcohol": ("Fashion AI ingredient review RS-20", _REPO + "research/RS-20-ingredient-checkers.md"),
    "uv_filter": ("EU Regulation 1223/2009 Annex VI (allowed UV filters)", EU_1223),
    "eu_strength_limit": ("EU Regulation 1223/2009 Annex III (substances allowed only within set limits)", EU_1223),
}
# The data files' short flag names -> model flag names.
FLAG_NAMES = {"pregnancy_ask": "pregnancy_ask_doctor", "fragrance_allergen": "eu_fragrance_allergen"}
# The engine's routine rows (load_initial_data INGREDIENT_DB). Never created here, only given checker fields,
# so a fresh `migrate` + `load_initial_data` and a migrated database end the same.
ROUTINE_KEYS = frozenset({
    "niacinamide", "salicylic_acid", "hyaluronic_acid", "ceramides", "centella", "panthenol", "vitamin_c", "alpha_arbutin",
    "azelaic_acid", "tranexamic_acid", "zinc_pca", "glycerin", "caffeine", "retinol", "peptides", "squalane", "lactic_acid",
    "spf", "barrier_damage_acne",
})
_BANGLA = re.compile(r"[ঀ-৿]")
_CI = re.compile(r"^ci \d{5}$")


def all_rows():
    """Every data row, parts 1 and 2, as dicts. A key or name listed twice keeps its first entry."""
    from . import inci_1, inci_2

    rows, seen = [], set()
    for entry in tuple(inci_1.INGREDIENTS) + tuple(inci_2.INGREDIENTS):
        key, inci, functions, synonyms, flags, targets, text_en, text_bn = entry
        if key in seen:
            continue
        seen.add(key)
        rows.append({
            "key": key, "inci_name": inci, "functions": functions.split(), "flags": [FLAG_NAMES.get(f, f) for f in flags.split()],
            "synonyms": [s.strip() for s in synonyms.split("|") if s.strip()], "targets": [t for t in targets.split("|") if t],
            "what_it_does": text_en, "what_it_does_bn": text_bn,
        })
    return rows


def _alias_rows(row):
    names = [row["inci_name"], row["key"].replace("_", " ")] + row["synonyms"]
    out = []
    for position, name in enumerate(names):
        lang = "bn" if _BANGLA.search(name) else "en"
        kind = "inci" if position == 0 else "ci" if _CI.match(norm(name)) else "common"
        out.append((name, norm(name)[:200], lang, kind))
    return out


def load_knowledge(Ingredient, IngredientAlias, IngredientFlag):
    """Create or update every checker ingredient with its aliases and flags. Returns (created, updated)."""
    rows = all_rows()
    existing = {i.key: i for i in Ingredient.objects.filter(key__in=[r["key"] for r in rows])}
    # Review H1: a reload only fills what is missing. Text an admin wrote, aliases they added and flag notes they
    # changed stay; derived fields (family, base) are recomputed. Deleted seed aliases and flags come back.
    text_fields = ("inci_name", "functions", "what_it_does", "what_it_does_bn")
    derived_fields = ("family_key", "is_base")
    to_create, to_update = [], []
    for row in rows:
        key = row["key"]
        uv = "uv_filter" in row["flags"]
        fields = {
            "inci_name": row["inci_name"][:200], "functions": row["functions"], "what_it_does": row["what_it_does"],
            "what_it_does_bn": row["what_it_does_bn"],
            "family_key": key if key in ROUTINE_KEYS else "spf" if uv else (family_of(norm(row["inci_name"])) or ""),
            "is_base": not (row["flags"] or row["targets"] or row["what_it_does"]),
        }
        if key in existing:
            obj = existing[key]
            for name in text_fields:
                if not getattr(obj, name):
                    setattr(obj, name, fields[name])
            for name in derived_fields:
                setattr(obj, name, fields[name])
            to_update.append(obj)
        elif key not in ROUTINE_KEYS:
            to_create.append(Ingredient(key=key, label=row["inci_name"][:200], is_routine=False, targets=",".join(row["targets"]),
                                        why="", product_type="", time="", sensitivity_safe=True, dehydrated_safe=True,
                                        phase_min=1, pregnancy_safe="pregnancy_avoid" not in row["flags"], **fields))
    Ingredient.objects.bulk_create(to_create, batch_size=500)
    Ingredient.objects.bulk_update(to_update, list(text_fields + derived_fields), batch_size=500)

    by_key = {i.key: i for i in Ingredient.objects.filter(key__in=[r["key"] for r in rows])}
    taken = set(IngredientAlias.objects.values_list("norm", flat=True))
    have_flags = set(IngredientFlag.objects.values_list("ingredient_id", "flag"))
    aliases, flags = [], []
    for row in rows:
        obj = by_key.get(row["key"])
        if obj is None:
            continue
        for alias, alias_norm, lang, kind in _alias_rows(row):
            if alias_norm and alias_norm not in taken:
                taken.add(alias_norm)
                aliases.append(IngredientAlias(ingredient=obj, alias=alias[:200], norm=alias_norm, lang=lang, kind=kind))
        for flag in dict.fromkeys(row["flags"]):
            if (obj.pk, flag) in have_flags:
                continue
            have_flags.add((obj.pk, flag))
            source_name, source_url = FLAG_SOURCES[flag]
            flags.append(IngredientFlag(ingredient=obj, flag=flag, source_name=source_name, source_url=source_url,
                                        checked_on=CHECKED_ON))
    IngredientAlias.objects.bulk_create(aliases, batch_size=1000)
    IngredientFlag.objects.bulk_create(flags, batch_size=1000)
    return len(to_create), len(to_update)
