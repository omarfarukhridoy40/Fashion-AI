"""
IC-13 (owner decision N-19c): ingredient entries for retinal, adapalene, ketoconazole, permethrin and coal tar, and plain
"Arbutin" (beta-arbutin) apart from alpha-arbutin, each with its IC-11 both-sides text (docs/research/ic11-actives-part-b.md).

Retinal and adapalene were folded into the retinol family (match.py FAMILIES; "retinal" was a synonym on the retinol row).
RetinoidBehaviourPinnedTest was written first, against the old data, and pins what the checker did for both names: the
retinol family key, the pregnancy and reactive-skin flags, and the verdicts for a pregnant user, a reactive user and a user
whose night routine has an exfoliating acid (the clash rule). After the split the same tests pass: only the entry named and
its text are new. The same holds for arbutin in the alpha-arbutin family.
"""

from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation

from skin.ingredient_data import all_rows
from skin.ingredient_data.both_sides import BOTH_SIDES, PROPOSED
from skin.ingredients import service
from skin.models import Ingredient, IngredientAlias, IngredientFlag

from .helpers import SeededTestCase
from .test_ic8c import problems

NEW_KEYS = ("retinal", "adapalene", "ketoconazole", "permethrin", "coal_tar", "arbutin")
USERS = {"pregnant": {"pregnant": True, "concerns": []}, "reactive": {"reactive": True, "sensitive": True, "concerns": []},
         "routine": {"concerns": [], "am": [], "pm": ["salicylic_acid"], "routine_keys": ["salicylic_acid"]}}
RETINOID = {"pregnant": ("not_for_you", ["pregnancy"]),
            "reactive": ("not_for_you", ["fragrance_sensitive", "reactive_strong", "strong_for_sensitive"]),
            "routine": ("use_with_care", ["clash"])}
ARBUTIN = {"pregnant": ("not_for_you", ["pregnancy"]), "reactive": ("good_fit", []), "routine": ("good_fit", [])}
# (paste, family, the entry each name now resolves to, the verdicts before and after)
CASES = (
    ("Retinal", "retinol", "retinal", RETINOID),
    ("Retinaldehyde", "retinol", "retinal", RETINOID),
    ("Adapalene", "retinol", "adapalene", RETINOID),
    ("Aqua, Retinal, Glycerin", "retinol", "retinal", RETINOID),
    ("Aqua, Adapalene 0.1%, Glycerin", "retinol", "adapalene", RETINOID),
    ("পানি, রেটিনাল", "retinol", "retinal", RETINOID),
    ("Arbutin", "alpha_arbutin", "arbutin", ARBUTIN),
    ("Beta-Arbutin", "alpha_arbutin", "arbutin", ARBUTIN),
    ("Aqua, Arbutin, Glycerin", "alpha_arbutin", "arbutin", ARBUTIN),
    ("Alpha-Arbutin", "alpha_arbutin", "alpha_arbutin", ARBUTIN),
)


def _check(text, user):
    with translation.override("en"):
        return service.check(service.profile_for_text(text), user)


class RetinoidBehaviourPinnedTest(SeededTestCase):
    """Written first, on the old data (where every name below resolved to retinol or alpha_arbutin); it passes before and after."""

    def setUp(self):
        super().setUp()
        cache.clear()

    def test_the_family_key_and_the_safety_flags_stay(self):
        for text, family, _entry, _verdicts in CASES:
            profile = service.profile_for_text(text)
            self.assertIn(family, profile["keys"], text)
            self.assertIn(family, profile["flags"]["pregnancy_avoid"], text)
            if family == "retinol":
                self.assertIn(family, profile["flags"]["reactive_irritant"], text)
                self.assertEqual(set(profile["flags"]), {"pregnancy_avoid", "reactive_irritant"}, text)
            else:
                self.assertEqual(set(profile["flags"]), {"pregnancy_avoid"}, text)

    def test_the_verdicts_stay(self):
        for text, _family, _entry, verdicts in CASES:
            for name, user in USERS.items():
                result = _check(text, user)
                got = (result["personal"]["verdict"], sorted(r["code"] for r in result["personal"]["reasons"]))
                self.assertEqual(got, verdicts[name], (text, name))
                self.assertEqual(result["safety"]["level_label"], "Good to know", (text, name))


class NewEntriesTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_each_name_resolves_to_its_own_entry(self):
        for text, family, entry, _verdicts in CASES:
            items = [i for i in service.profile_for_text(text)["items"] if i["family"] == family]
            self.assertEqual([i["key"] for i in items], [entry], text)

    def test_each_entry_shows_its_own_both_sides(self):
        for text, _family, entry, _verdicts in CASES:
            item = next(i for i in _check(text, None)["ingredients"] if i["key"] == entry)
            self.assertEqual(item["both_sides"]["may_do"], BOTH_SIDES[entry]["may_do"], text)
            if entry != "alpha_arbutin":         # a routine row keeps its routine label ("Alpha Arbutin 2%")
                self.assertEqual(item["label"], Ingredient.objects.get(key=entry).inci_name, text)

    def test_the_flags_name_the_entry_next_to_its_family(self):
        # As for betaine salicylate in the salicylic acid family: the member is listed with its family.
        profile = service.profile_for_text("Aqua, Adapalene 0.1%, Glycerin")
        self.assertEqual(profile["flags"], {"pregnancy_avoid": ["adapalene", "retinol"], "reactive_irritant": ["adapalene", "retinol"]})
        result = _check("Aqua, Adapalene 0.1%, Glycerin", USERS["pregnant"])
        self.assertIn("Adapalene", result["personal"]["reasons"][0]["text"])

    def test_the_arbutin_limits_are_told_apart(self):
        self.assertIn("7%", BOTH_SIDES["arbutin"]["to_know"])
        self.assertNotIn("7%", BOTH_SIDES["alpha_arbutin"]["to_know"])
        self.assertIn("2%", BOTH_SIDES["alpha_arbutin"]["to_know"])
        self.assertIn("0.5%", BOTH_SIDES["alpha_arbutin"]["to_know"])

    def test_the_medicated_actives_are_recognised_with_no_new_finding(self):
        for text, key in (("Ketoconazole 2%", "ketoconazole"), ("Aqua, Permethrin", "permethrin"), ("Coal Tar Solution 4%", "coal_tar"),
                          ("Aqua, Coal Tar", "coal_tar"), ("Liquor Carbonis Detergens", "coal_tar")):
            result = _check(text, None)
            self.assertIn(key, [i["key"] for i in result["ingredients"]], text)
            self.assertEqual(result["safety"]["findings"], [], text)
            self.assertEqual(result["unknown"], [], text)

    def test_the_ingredient_page_shows_its_own_flags_and_text(self):
        for key, flags in (("retinal", {"pregnancy_avoid", "reactive_irritant"}), ("adapalene", {"pregnancy_avoid", "reactive_irritant"}),
                           ("arbutin", {"pregnancy_avoid"}), ("ketoconazole", set()), ("permethrin", set()), ("coal_tar", set())):
            self.assertEqual(set(IngredientFlag.objects.filter(ingredient__key=key).values_list("flag", flat=True)), flags, key)
            page = self.client.get(reverse("ingredient_detail", args=[key]))
            self.assertContains(page, BOTH_SIDES[key]["may_do"][:40])
        self.assertFalse(Ingredient.objects.get(key="retinal").pregnancy_safe)
        self.assertTrue(Ingredient.objects.get(key="ketoconazole").pregnancy_safe)

    def test_the_aliases_moved_to_the_new_rows(self):
        owner = dict(IngredientAlias.objects.filter(norm__in=["retinal", "retinaldehyde", "arbutin", "beta arbutin", "adapalene"])
                     .values_list("norm", "ingredient__key"))
        self.assertEqual(owner, {"retinal": "retinal", "retinaldehyde": "retinal", "arbutin": "arbutin", "beta arbutin": "arbutin",
                                 "adapalene": "adapalene"})

    def test_a_reload_keeps_an_admin_edit_and_adds_no_duplicate(self):
        Ingredient.objects.filter(key="retinal").update(to_know="Edited by the dermatologist.")
        before = IngredientAlias.objects.count()
        call_command("load_initial_data", verbosity=0)
        self.assertEqual(Ingredient.objects.get(key="retinal").to_know, "Edited by the dermatologist.")
        self.assertEqual(IngredientAlias.objects.count(), before)
        self.assertEqual(IngredientAlias.objects.get(norm="retinal").ingredient.key, "retinal")


class DataTest(SimpleTestCase):
    def test_the_new_keys_are_seeded_and_nothing_is_left_proposed(self):
        self.assertEqual(PROPOSED, {})
        self.assertTrue(set(NEW_KEYS) <= set(BOTH_SIDES))
        keys = {r["key"] for r in all_rows()}
        self.assertTrue(set(NEW_KEYS) <= keys)

    def test_no_name_is_listed_on_two_rows(self):
        owners = {}
        for row in all_rows():
            for name in [row["inci_name"], *row["synonyms"]]:
                self.assertEqual(owners.setdefault(name.lower(), row["key"]), row["key"], name)

    def test_the_texts_use_calm_words(self):
        for key in NEW_KEYS:
            for field in ("may_do", "to_know", "pregnancy"):
                self.assertEqual(problems(BOTH_SIDES[key][field]), [], (key, field))
