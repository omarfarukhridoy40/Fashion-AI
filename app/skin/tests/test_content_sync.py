"""
E-1: content reaches existing databases.

A DB seeded from the PRE-September seed (recovered from commit e487762, stored in
fixtures/content_pre_2026_09.json), after every content data migration has run,
must hold exactly the content a fresh `load_initial_data` produces, and must give
identical engine output for every corpus input.
"""

import importlib
import json
import os
from io import StringIO

from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase

from skin import models as skin_models
from skin.content_sync import sync_content
from skin.db_access import clear_all_caches
from skin.views import _run_full_analysis

from .test_engine_corpus import CORPUS_PATH, build_query_dict

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")

# Every data migration that changes content, in order. Append new ones here.
CONTENT_MIGRATIONS = [
    "skin.migrations.0004_apply_september_2026_content_review",
    "skin.migrations.0006_flag_fallback_mask",
    "skin.migrations.0007_whole_word_keywords",
    "skin.migrations.0009_pregnancy_keywords",
    "skin.migrations.0014_bangla_content",
    "skin.migrations.0015_bangla_review_fixes",
    "skin.migrations.0021_s8_9_mole_sore_red_flags",
    "skin.migrations.0022_s8_9_review_red_flags",
    "skin.migrations.0023_s8_11_clinical_decisions",
    "skin.migrations.0026_ic1_ingredient_content",
    "skin.migrations.0028_ic2_safety_content",
    "skin.migrations.0030_ic_healthcare_review",
    "skin.migrations.0032_ic_addendum_safety_seeds",
    "skin.migrations.0034_ic_review_reason_texts",
    "skin.migrations.0039_ic8c_awareness_texts",     # IC-8c (owner decision N-15): the calm reason texts
    "skin.migrations.0040_ic8_review_follow_up",     # IC-8 review follow-up: the specific reason texts (H2, H4, M10, L12)
    "skin.migrations.0042_ic9_steroid_content",      # IC-9: medicine entries, no brand rows, the steroid reason (N-16)
    "skin.migrations.0044_ic9_medicine_seed_key",    # IC-9 fix: each medicine entry's seed key (its MedEx brand page)
    "skin.migrations.0045_ic9_healthcare_review",    # IC-9 healthcare review: the steroid reason (H4, L8), eight more steroids (H7)
    "skin.migrations.0046_od1_not_suggested_generic_names",   # OD-1: mercury "Not suggested" (N-18b), brand rows out (N-18c)
    "skin.migrations.0047_ic12_personal_care_batch_2",        # IC-12: ten categories, talc under-3 rule, IPBC leave-on only
    "skin.migrations.0048_ic11_both_sides",                   # IC-11: both sides for the common actives (N-16)
    "skin.migrations.0050_s11_healthcare_review",             # Sprint 11 healthcare review: zinc pyrithione, tranexamic acid, AAD wording
    "skin.migrations.0051_ic13_new_ingredients",              # IC-13: retinal, adapalene, arbutin, ketoconazole, permethrin, coal tar
    "skin.migrations.0052_od3_banned_product_substance",      # OD-3: BSTI notices linked to mercury (N-19b)
    "skin.migrations.0053_od3_bsti_2022_reasons",             # OD-3 follow-up: 2022 reasons name hydroquinone for two only
    "skin.migrations.0054_f1_clash_rules",                    # F1: the My Shelf clash rules (PROVISIONAL)
    "skin.migrations.0055_f1_review_clash_rules",             # F1 healthcare review: both routines, sourced wording only
]

CONTENT_MODELS = [
    "Ingredient", "ConcernTimeline", "ConflictPair", "AvoidIngredient",
    "PlainTextKeyword", "NextGoal", "FaceMask", "SkinGoal", "IngredientAlias", "IngredientFlag",
    "SafetySubstance", "BannedProduct", "MedicineProduct",
]


def real_model(name):
    return getattr(skin_models, name)


def seed_pre_september():
    with open(os.path.join(FIXTURES, "content_pre_2026_09.json"), encoding="utf-8") as fh:
        old = json.load(fh)
    sync_content(real_model, old)


def apply_content_migrations():
    for path in CONTENT_MIGRATIONS:
        importlib.import_module(path).forwards(apps, None)


def wipe_content():
    for name in CONTENT_MODELS:
        real_model(name).objects.all().delete()


def dump_active_content():
    """Every active content row (and its ordered children) as comparable data."""
    skip = {"id", "created_at", "updated_at"}
    dump = {}
    for name in CONTENT_MODELS:
        model = real_model(name)
        rows = []
        for obj in model.objects.filter(is_active=True):
            row = {f.name: getattr(obj, f.name) for f in model._meta.concrete_fields if f.name not in skip}
            if name == "FaceMask":
                row["ingredients"] = list(obj.ingredients.order_by("order").values_list("text", flat=True))
                row["steps"] = list(obj.steps.order_by("order").values_list("text", flat=True))
            if name == "SkinGoal":
                row["phase3"] = list(obj.phase3_ingredients.order_by("order").values_list("text", flat=True))
            rows.append(json.dumps(row, sort_keys=True, default=str))
        dump[name] = sorted(rows)
    return dump


def corpus_outputs():
    with open(CORPUS_PATH, encoding="utf-8") as fh:
        cases = json.load(fh)
    clear_all_caches()
    outputs = {}
    for case in cases:
        result = _run_full_analysis(build_query_dict(case.get("input", {})))
        result.pop("product_matches", None)
        outputs[case["id"]] = json.dumps(result, sort_keys=True, default=str)
    return outputs


class PreSeptemberDatabaseTest(TestCase):
    def test_migrated_old_db_equals_fresh_db(self):
        seed_pre_september()
        # Sanity: the fixture really is the old content.
        self.assertTrue(skin_models.ConflictPair.objects.filter(concern_a="acne", concern_b="dryness", is_active=True).exists())
        self.assertFalse(skin_models.Ingredient.objects.filter(key="spf").exists())
        old_outputs = corpus_outputs()

        apply_content_migrations()
        migrated_content = dump_active_content()
        migrated_outputs = corpus_outputs()

        wipe_content()
        call_command("load_initial_data", verbosity=0)
        fresh_content = dump_active_content()
        fresh_outputs = corpus_outputs()

        for name in CONTENT_MODELS:
            self.assertEqual(migrated_content[name], fresh_content[name], f"{name} differs after migration")
        differing = [cid for cid in fresh_outputs if migrated_outputs[cid] != fresh_outputs[cid]]
        self.assertEqual(differing, [], f"engine output differs for {differing[:10]}")
        # And the migration actually changed something users see.
        self.assertNotEqual(old_outputs, migrated_outputs)

    def test_update_command_brings_old_db_to_current_content(self):
        seed_pre_september()
        call_command("load_initial_data", "--update", stdout=StringIO())
        updated = dump_active_content()
        wipe_content()
        call_command("load_initial_data", verbosity=0)
        self.assertEqual(updated, dump_active_content())

    def test_dry_run_reports_but_writes_nothing(self):
        seed_pre_september()
        before = dump_active_content()
        out = StringIO()
        call_command("load_initial_data", "--update", "--dry-run", stdout=out)
        self.assertIn("retired conflict pair (acne, dryness)", out.getvalue())
        self.assertIn("created ingredient spf", out.getvalue())
        self.assertIn("Dry run", out.getvalue())
        self.assertEqual(before, dump_active_content())

    def test_update_on_current_db_changes_nothing(self):
        call_command("load_initial_data", verbosity=0)
        out = StringIO()
        call_command("load_initial_data", "--update", stdout=out)
        self.assertIn("0 change(s)", out.getvalue())

    def test_clear_content_cache_makes_db_access_reread(self):
        # ARC-1: the fixed key list is gone; clearing bumps the shared content version.
        from skin.content_cache import content_version
        from skin.content_sync import clear_content_cache
        before = content_version()
        clear_content_cache()
        self.assertGreater(content_version(), before)
        before = content_version()
        clear_all_caches()
        self.assertGreater(content_version(), before)

    def test_migration_runs_on_historical_models(self):
        """Migrate back to 0003, seed old content through the HISTORICAL models,
        migrate forward again: the content must equal a fresh seed."""
        # `migrate` gives each migration its own transaction; this test runs them all in
        # one, so check foreign keys at once: Postgres refuses to ALTER a table (0013's
        # Bangla columns) while deferred checks from the data migrations are pending.
        with connection.cursor() as cursor:
            cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
        executor = MigrationExecutor(connection)
        leaves = executor.loader.graph.leaf_nodes()
        target = [("skin", "0003_ingredient_caution_ingredient_pregnancy_safe")]
        try:
            executor.migrate(target)
            old_apps = executor.loader.project_state(target).apps
            with open(os.path.join(FIXTURES, "content_pre_2026_09.json"), encoding="utf-8") as fh:
                sync_content(lambda name: old_apps.get_model("skin", name), json.load(fh))
            executor = MigrationExecutor(connection)
            executor.migrate(leaves)
            migrated = dump_active_content()
            wipe_content()
            call_command("load_initial_data", verbosity=0)
            self.assertEqual(migrated, dump_active_content())
        finally:
            MigrationExecutor(connection).migrate(leaves)

    def test_migration_is_a_noop_on_an_empty_db(self):
        apply_content_migrations()
        self.assertFalse(skin_models.Ingredient.objects.exists())
