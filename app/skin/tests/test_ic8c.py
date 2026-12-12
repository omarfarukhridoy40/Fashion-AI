"""
IC-8c (owner decisions N-15 "awareness, not alarm" and N-16 "both sides, for everyone", 12 Dec 2026;
docs/plans/run-sprint-10-addendum.md). The checker informs and never blocks: no commands, "banned" only when literally
true (with where and since), a prescription medicine respects the doctor, no red. Engine levels and verdict keys are
unchanged; only the labels shown for them and the texts change.
"""

import ast
import importlib
import re
from html import unescape
from pathlib import Path

from django.apps import apps as django_apps
from django.conf import settings
from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.ingredient_data import categories as category_seed
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.models import BannedProduct, ChildSafetyRule, SafetySubstance

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_red_flag import BASE

APP = Path(settings.BASE_DIR)
# Rule 2 and rule 5 of the addendum. Case-insensitive; curly apostrophes are folded first.
FORBIDDEN = ("don't use", "do not use", "never", "dangerous", "danger", "toxic", "harmful", "banned list", "must not",
             "hold off", "warning", "!")
# Reviewed allowlist: none needed. Add an entry only for a real case, with its reason.
ALLOWED = ()


def problems(text):
    folded = (text or "").replace("’", "'").casefold()
    return [word for word in FORBIDDEN if word in folded and not any(ok in folded for ok in ALLOWED)]


def noop_msgids(path):
    """Every literal string passed to gettext_noop in a module (the checker's English msgids)."""
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "gettext_noop" and node.args:
            if isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                found.append(node.args[0].value)
    return found


def visible_text(html):
    """The page's main section as a reader sees it (no tags, scripts or link targets)."""
    match = re.search(r'<section class="dash fashion">(.*)</section>', html, re.S)
    body = match.group(1) if match else html
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)
    return unescape(re.sub(r"<[^>]+>", " ", body))


class CalmWordsInCodeTest(SimpleTestCase):
    """The scan the addendum asks for: the checker's English strings in code and seeds."""

    def test_the_engine_and_service_msgids(self):
        msgids = noop_msgids(APP / "skin/ingredients/verdict.py") + noop_msgids(APP / "skin/ingredients/service.py")
        self.assertGreater(len(msgids), 40)
        msgids += noop_msgids(APP / "skin/ingredients/medicine.py")          # IC-9: the steroid texts and the red-flag check
        sunscreen = noop_msgids(APP / "skin/ingredients/sunscreen.py")       # IC-10: the sunscreen coach
        self.assertGreater(len(sunscreen), 25)
        msgids += sunscreen
        progress = noop_msgids(APP / "skin/progress.py")                    # DF-2: "My skin progress"
        self.assertGreater(len(progress), 20)
        msgids += progress
        for text in msgids:
            self.assertEqual(problems(text), [], text)

    def test_the_safety_and_children_seed_reasons(self):
        texts = [row[2] for row in safety_seed.BANNED] + [row[1] for row in safety_seed.restricted_rows()]
        texts += [row[0] for row in safety_seed.LEAVE_ON_BANNED.values()]
        texts += [reason for _, (reason, *_rest) in safety_seed.BSTI_PRODUCTS]
        texts += [row[2] for row in category_seed.CHILD_RULES]
        for text in texts:
            self.assertEqual(problems(text), [], text)

    def test_banned_is_said_only_with_where_and_since(self):
        # Rule 3: the word "banned" does not appear in the engine's own texts; a substance is "not allowed in cosmetics
        # in <where> since <year>", and a BSTI notice is stated as a fact (who, when, why).
        for text in noop_msgids(APP / "skin/ingredients/verdict.py"):
            self.assertNotIn("banned", text.casefold(), text)
        self.assertIn("not allowed in cosmetics in %(where)s since %(since)s", " ".join(noop_msgids(APP / "skin/ingredients/verdict.py")))

    def test_the_checker_templates(self):
        for name in ("_checker_result.html", "checker_product.html", "checker_search.html", "checker_paste.html",
                     "checker_ingredient.html", "checker_medicine.html", "_sunscreen_coach.html", "checker_sunscreens.html", "_trend_verdict.html", "trend_check.html", "trends.html", "progress.html"):
            source = (APP / "templates/skin_profile" / name).read_text(encoding="utf-8")
            text = re.sub(r"\{[{%#].*?[}%#]\}", " ", source.replace("!=", " "))       # template tags are not shown
            text = re.sub(r"<[^>]+>", " ", text)
            self.assertEqual(problems(text), [], name)

    def test_no_red_in_the_checker_look(self):
        # Rule 5: amber for caution, neutral grey for information; "Nothing flagged" is not green (N-5).
        css = re.sub(r"/\*.*?\*/", " ", (APP / "static/css/checker.css").read_text(encoding="utf-8").casefold(), flags=re.S)
        for red in ("#b42318", "#c4320a", "#d92d20", "#9b1c1c", "#fde8e8"):
            self.assertNotIn(red, css, red)
        self.assertIsNone(re.search(r":\s*red\b|\bred\s*;", css))
        self.assertNotIn("#027a48", css)
        rule = [line for line in (APP / "static/css/fashion.css").read_text(encoding="utf-8").splitlines() if "not_for_you" in line]
        self.assertTrue(rule and "#9b1c1c" not in rule[0] and "#fde8e8" not in rule[0])


class LabelsTest(SimpleTestCase):
    """The display label comes from the unchanged engine key."""

    def reasons(self, *codes):
        return [{"level": engine.NOT_FOR_YOU, "code": code} for code in codes]

    def test_not_for_you_reads_ask_a_doctor_first_or_use_with_care(self):
        for code in ("pregnancy", "medicine_only", "red_flag"):
            self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, self.reasons("banned", code)), "Ask a doctor first", code)
        for code in ("banned", "reactive_strong", "phased", "no_list_whitening"):
            self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, self.reasons(code)), "Use with care", code)
        self.assertEqual(service.verdict_label(engine.CARE, []), "Use with care")
        self.assertEqual(service.verdict_label(engine.GOOD, []), "Good fit")
        self.assertEqual(service.verdict_label(engine.NOT_NEEDED, []), "Not needed")

    def test_safety_labels(self):
        self.assertEqual(service.safety_label(engine.BANNED, [{"code": "banned_substance"}]), "Caution")
        self.assertEqual(service.safety_label(engine.RESTRICTED, [{"code": "restricted"}]), "Caution")
        self.assertEqual(service.safety_label(engine.RESTRICTED, [{"code": "restricted_rx"}]), "Caution: medicine")
        self.assertEqual(service.safety_label(engine.GOOD_TO_KNOW, []), "Good to know")
        self.assertEqual(service.safety_label(engine.NONE, []), "Nothing flagged")
        self.assertEqual((service.safety_label(engine.PARTIAL, []), service.safety_label(engine.NO_LIST, [])), ("", ""))


class SeedsAndMigrationTest(SeededTestCase):
    def test_the_database_rows_read_calmly(self):
        texts = list(SafetySubstance.objects.values_list("reason", flat=True))
        texts += list(ChildSafetyRule.objects.values_list("reason", flat=True))
        texts += list(BannedProduct.objects.values_list("reason", flat=True))
        self.assertGreater(len(texts), 50)
        for text in texts:
            self.assertEqual(problems(text), [], text)

    def test_the_migration_texts_match_the_seeds(self):
        # A text 0039 wrote is either the seed now, or the old text the IC-8 review follow-up (0040) rewrites (H2, H4, M8).
        migration = importlib.import_module("skin.migrations.0039_ic8c_awareness_texts")
        follow_up = importlib.import_module("skin.migrations.0040_ic8_review_follow_up")
        superseded = {(row[2], row[3]) for row in follow_up.SAFETY}
        superseded |= {(fields["reason"][0], fields["reason_bn"][0]) for fields in follow_up.CHILD.values() if "reason" in fields}
        seeded = {(row[2], row[3]) for row in safety_seed.BANNED} | {(row[1], row[2]) for row in safety_seed.restricted_rows()}
        for _level, _old, _old_bn, new, new_bn in migration.SAFETY:
            self.assertIn((new, new_bn), seeded | superseded)
        rules = {row[0]: (row[2], row[3]) for row in category_seed.CHILD_RULES}
        for code, _old, _old_bn, new, new_bn in migration.CHILD:
            self.assertIn((new, new_bn), {rules[code]} | superseded)

    def test_the_migration_rewrites_old_texts_and_keeps_edits(self):
        migration = importlib.import_module("skin.migrations.0039_ic8c_awareness_texts")
        level, old, old_bn, new, new_bn = migration.SAFETY[1]           # the prescription-medicine reason
        SafetySubstance.objects.filter(term="hydroquinone").update(reason=old, reason_bn=old_bn)
        SafetySubstance.objects.filter(term="tretinoin").update(reason="An admin's own text.")
        code, c_old, c_old_bn, c_new, c_new_bn = migration.CHILD[1]
        ChildSafetyRule.objects.filter(code=code).update(reason=c_old, reason_bn=c_old_bn)
        migration.forwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.filter(term="hydroquinone").values_list("reason", "reason_bn").get(), (new, new_bn))
        self.assertEqual(SafetySubstance.objects.get(term="tretinoin").reason, "An admin's own text.")
        self.assertEqual(ChildSafetyRule.objects.filter(code=code).values_list("reason", "reason_bn").get(), (c_new, c_new_bn))
        migration.backwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.get(term="hydroquinone").reason, old)
        self.assertEqual(ChildSafetyRule.objects.get(code=code).reason, c_old)


class PagesTest(SeededTestCase):
    """Representative products, rendered: calm words, the labels, nothing hidden."""

    def setUp(self):
        cache.clear()
        self.products = {
            "mercury": make_product(name="Testbrand Glow Cream", inci_raw="Aqua, Mercury, Glycerin", source_kind="manufacturer"),
            "medicine": make_product(name="Testbrand Spot Cream", inci_raw="Aqua, Hydroquinone, Glycerin"),
            "steroid": make_product(name="Testbrand Itch Cream", inci_raw="Aqua, Clobetasol Propionate, Glycerin"),
            "leave_on": make_product(name="Testbrand Day Lotion", inci_raw="Aqua, Glycerin, Methylisothiazolinone"),
            "whitening": make_product(name="Testbrand Whitening Cream", inci_raw="", category_id="whitening_cream"),
            "baby": make_product(name="Testbrand Baby Lotion", category_id="baby",
                                 inci_raw="Aqua, Propylparaben, Salicylic Acid, Iodopropynyl Butylcarbamate"),
            "plain": make_product(name="Testbrand Plain Gel", inci_raw="Aqua, Glycerin"),
        }

    def page(self, key):
        return self.client.get(reverse("product_check", args=[self.products[key].pk]))

    def test_product_pages_read_calmly_with_the_new_labels(self):
        self.client.force_login(make_user(791))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        # Healthcare-reviewer M8 (12 Dec 2026): salicylic acid and IPBC in a leave-on baby product are a caution (was "Good to know").
        # OD-1 (owner decision N-18b, 12 Dec 2026): a mercury finding reads "Not suggested" (was "Caution").
        expected = {"mercury": "Not suggested", "medicine": "Caution: medicine", "steroid": "Caution: medicine",
                    "leave_on": "Caution", "baby": "Caution", "plain": "Nothing flagged"}
        for key in self.products:
            page = self.page(key)
            self.assertEqual(page.status_code, 200, key)       # rule 1: every product stays viewable
            html = page.content.decode()
            self.assertEqual(problems(visible_text(html)), [], key)
            self.assertNotIn("Not for you", html, key)
            if key in expected:
                self.assertIn(f'data-testid="ic-level">{expected[key]}<', html, key)
        # Healthcare-reviewer H2 (12 Dec 2026): the mercury reason is more specific (was "Mercury can damage the kidneys and nerves.").
        self.assertContains(self.page("mercury"), "It can damage the kidneys and nerves, cause rashes")
        # Healthcare-reviewer L11 (12 Dec 2026): mercury's "where" is the EU, and above 1 ppm under the Minamata Convention.
        self.assertContains(self.page("mercury"), "not allowed in cosmetics in the EU, and above 1 ppm under the Minamata Convention since 2020")
        self.assertContains(self.page("medicine"), "Ask a doctor first")
        self.assertContains(self.page("medicine"), "if a doctor prescribed it, use it the way they advised")
        # OD-1 (N-18b): the personal label for mercury is "Not suggested" too (was "Use with care").
        self.assertContains(self.page("mercury"), '<span class="chip">Not suggested</span>', html=True)
        self.assertContains(self.page("whitening"), "If you use it, buy from a trusted seller and look for the list on the pack.")

    def test_the_api_payload_reads_calmly(self):
        for key in ("mercury", "medicine", "baby", "whitening"):
            body = self.client.get(f"/api/v1/products/{self.products[key].pk}/check/").json()
            texts = [body["safety"]["headline"], body["safety"]["level_label"]] + [f["text"] for f in body["safety"]["findings"]]
            for text in texts:
                self.assertEqual(problems(text), [], text)
        self.assertEqual(self.client.get(f"/api/v1/products/{self.products['medicine'].pk}/check/").json()["safety"]["level_label"],
                         "Caution: medicine")

    def test_search_results_carry_no_badges(self):
        page = self.client.get(reverse("ingredient_search"), {"q": "chandni whitening"})
        html = page.content.decode()
        self.assertIn('data-testid="ic-banned-product"', html)          # the BSTI notice, stated as a fact
        self.assertIn("named this product on", html)
        self.assertNotIn("ic-safety--banned", html)
        self.assertEqual(problems(visible_text(html)), [])
        found = self.client.get(reverse("ingredient_search"), {"q": "testbrand glow"}).content.decode()
        self.assertIn("Testbrand Glow Cream", found)                     # a product with a finding is still found
        self.assertNotIn("ic-level", found)
        self.assertNotIn("Caution", found)
