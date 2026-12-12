"""F1 (My Shelf): the clash rules as data (skin.ClashRule), their seed, db_access and the ingredient groups. Written first."""

import importlib

from django.apps import apps
from django.core.management import call_command

from skin import db_access
from skin.ingredient_data.clash_rules import CLASH_RULES, FIELDS
from skin.ingredients import service
from skin.ingredients.verdict import active_groups
from skin.models import ClashRule
from skin.tests.helpers import SeededTestCase


def groups(text):
    return active_groups(service.profile_for_text(text), service.tables()["rows"])


class SeedTest(SeededTestCase):
    def test_the_four_rules_are_seeded_provisional_with_a_source(self):
        rows = {r.code: r for r in ClashRule.objects.all()}
        self.assertEqual(set(rows), {"retinoid_acid_evening", "bp_retinoid_routine", "acids_routine", "strong_actives_routine"})
        for rule in rows.values():
            self.assertTrue(rule.provisional, rule.code)
            self.assertTrue(rule.is_active, rule.code)
            self.assertTrue(rule.source_name and rule.source_url.startswith("https://"), rule.code)
            self.assertTrue(rule.title_bn and rule.text_bn, rule.code)
        self.assertEqual((rows["retinoid_acid_evening"].group_a, rows["retinoid_acid_evening"].group_b,
                          rows["retinoid_acid_evening"].when), ("retinoid", "exfoliating_acid", "same_routine"))   # healthcare review M1
        self.assertEqual((rows["bp_retinoid_routine"].when, rows["acids_routine"].group_b, rows["acids_routine"].min_products,
                          rows["strong_actives_routine"].min_products), ("same_routine", "", 2, 3))

    def test_no_text_gives_a_command(self):
        # N-15: say what can happen and what people often do; never "stop" or "don't".
        for rule in ClashRule.objects.all():
            for word in ("stop", "don't", "never", "must"):
                self.assertNotIn(word, rule.text.lower(), rule.code)

    def test_an_admin_edit_is_kept_by_a_reload(self):
        ClashRule.objects.filter(code="acids_routine").update(text="Edited by the admin.", is_active=False)
        call_command("load_initial_data", verbosity=0)
        call_command("load_initial_data", "--update", verbosity=0)
        rule = ClashRule.objects.get(code="acids_routine")
        self.assertEqual((rule.text, rule.is_active), ("Edited by the admin.", False))

    def test_db_access_reads_active_rules_and_follows_an_admin_save(self):
        self.assertEqual([r["code"] for r in db_access.get_clash_rules()],
                         ["acids_routine", "bp_retinoid_routine", "retinoid_acid_evening", "strong_actives_routine"])
        rule = ClashRule.objects.get(code="acids_routine")
        rule.is_active = False
        rule.save()                                   # a content save bumps the content version (skin.apps)
        self.assertNotIn("acids_routine", [r["code"] for r in db_access.get_clash_rules()])
        self.assertEqual(db_access.get_clash_rules()[0]["source_date"], "1998-10-01")      # bp_retinoid_routine, Martin 1998


class MigrationTest(SeededTestCase):
    def test_the_migrations_seed_what_the_seed_holds(self):
        # Written reason (healthcare review, 13 Dec 2026): 0054 is frozen, so it no longer equals the seed by itself; 0054 then
        # 0055 (the review's wording and slot) must give exactly the seed, and both are reversible.
        first = importlib.import_module("skin.migrations.0054_f1_clash_rules")
        review = importlib.import_module("skin.migrations.0055_f1_review_clash_rules")
        self.assertEqual(first.FIELDS, FIELDS)
        ClashRule.objects.all().delete()
        first.forwards(apps, None)
        self.assertEqual(ClashRule.objects.count(), 4)
        review.forwards(apps, None)
        stored = {r.code: tuple(getattr(r, f) for f in FIELDS) for r in ClashRule.objects.all()}
        self.assertEqual(stored, {rule[0]: rule for rule in CLASH_RULES})
        review.backwards(apps, None)
        stored = {r.code: tuple(getattr(r, f) for f in FIELDS) for r in ClashRule.objects.all()}
        self.assertEqual(stored, {rule[0]: rule for rule in first.RULES})
        first.backwards(apps, None)
        self.assertEqual(ClashRule.objects.count(), 0)

    def test_the_review_migration_keeps_an_admin_edit(self):
        review = importlib.import_module("skin.migrations.0055_f1_review_clash_rules")
        ClashRule.objects.filter(code="acids_routine").update(text="An admin's own wording.")
        review.backwards(apps, None)
        review.forwards(apps, None)
        self.assertEqual(ClashRule.objects.get(code="acids_routine").text, "An admin's own wording.")


class GroupsTest(SeededTestCase):
    def test_retinoids_of_every_kind(self):
        for text in ("Aqua, Retinol", "Aqua, Retinal", "Aqua, Adapalene", "Aqua, Tretinoin"):
            self.assertIn("retinoid", groups(text), text)

    def test_exfoliating_acids(self):
        for text in ("Aqua, Glycolic Acid", "Aqua, Salicylic Acid", "Aqua, Mandelic Acid", "Aqua, Lactic Acid"):
            self.assertIn("exfoliating_acid", groups(text), text)

    def test_benzoyl_peroxide_is_also_a_strong_active(self):
        self.assertEqual(groups("Aqua, Benzoyl Peroxide"), ["benzoyl_peroxide", "strong_active"])

    def test_gentle_products_belong_to_no_group(self):
        self.assertEqual(groups("Aqua, Glycerin, Niacinamide, Ceramide NP"), [])
        self.assertEqual(groups(""), [])
