"""
QA-2: the implicit invariants (docs/design/invariants.md), each checked by the strongest method that fits: an exhaustive
check over a stated finite space ("proved"), or a Hypothesis search for counterexamples ("tested"). IDs match the doc.
Text and parser invariants are in test_properties.py (QA-1); this module covers the engine, the checker and Trend Picks.

INVARIANTS_EXHAUSTIVE=1 also runs the large routine space (1,280,000 engine runs, about 15 minutes), once per sprint.
"""

import itertools
import os

from django.core.management import call_command
from django.http import QueryDict
from hypothesis import assume, given, settings
from hypothesis import strategies as st
from hypothesis.extra.django import TestCase as HypothesisTestCase

from core.hypothesis_profiles import db_examples
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.parse import norm
from skin.ingredients.service import ASK_DOCTOR, ASK_DOCTOR_REASONS, NOT_SUGGESTED, VERDICT_LABELS, verdict_label
from skin.ingredients.verdict import CARE, GOOD, NOT_FOR_YOU, NOT_NEEDED, VERDICT_ORDER
from skin.logic import _all_keys, pregnancy_unsafe_keys, run_skin_engine
from skin.models import ChildSafetyRule, ProductCategory
from skin.rx_only import RX_BRAND_TERMS, rx_terms_in

from .test_ic4_corpus import BASE, USERS, load_cases

CONCERNS = ("acne", "pigmentation", "dullness", "dryness", "excess_oil", "sensitivity", "aging", "comedones", "dark_circles")
CHOICES = {
    "after_wash": ("tight", "normal", "oily", "unsure"), "after_hours": ("dry", "normal", "oily_tzone", "very_oily", "unsure"),
    "pores": ("not_visible", "visible", "very_visible", "unsure"), "flaky": ("no", "seasonal", "sometimes", "yes_often", "unsure"),
    "reaction": ("fine", "slight", "redness", "burning", "unsure"), "experience": ("none", "basic", "intermediate", "advanced", "unsure"),
    "age_group": ("teen", "adult_20_27", "adult_28_35", "adult_35_plus", "unknown"), "sun_exposure": ("low_sun", "medium_sun", "high_sun", "unsure"),
    "mark_tendency": ("none", "fades", "lingers", "unsure"), "pregnancy": ("yes", "no", "prefer_not"),
}
# The answers that lead to the most actives (oily, marks, sun): the fixed part of the exhaustive space.
ACTIVE_PRONE = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", sun_exposure="high_sun",
                    mark_tendency="lingers")
NAMES = ["Aqua", "Glycerin", "Niacinamide", "Cetearyl Alcohol", "Sodium Hyaluronate", "Tocopherol", "Parfum", "Zinc Oxide",
         "Salicylic Acid", "Retinol", "Lactic Acid", "Glycolic Acid", "Ascorbic Acid", "Panthenol", "Hydroquinone", "Mercury",
         "Propylparaben", "Talc", "Methylisothiazolinone", "Alpha-Arbutin", "Tranexamic Acid", "Benzoyl Peroxide", "Ceramide NP"]
LISTS = st.lists(st.sampled_from(NAMES), min_size=1, max_size=10, unique=True).map(", ".join)
SIGNED_IN = [name for name, user in USERS.items() if user is not None]


def answers(**fields):
    data = QueryDict(mutable=True)
    for key, value in fields.items():
        if isinstance(value, (list, tuple)):
            data.setlist(key, list(value))
        else:
            data[key] = value
    data["consent"] = "yes"
    return data


def concern_sets():
    for size in range(len(CONCERNS) + 1):
        for chosen in itertools.combinations(CONCERNS, size):
            yield list(chosen) or ["none"]


def user(name):
    found = USERS[name]
    return None if found is None else dict(BASE, **found)


class RoutineInvariantTest(HypothesisTestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def violations(self, data, unsafe):
        result = run_skin_engine(data)
        if result.get("error"):
            return []
        keys = _all_keys(result["recommendation"])
        found = []
        if data.get("pregnancy") == "yes" and keys & unsafe:
            found.append(f"R2 pregnancy-unsafe {sorted(keys & unsafe)}")
        rx = rx_terms_in(" , ".join(k.replace("_", " ") for k in keys))
        if rx:
            found.append(f"R1 prescription-only {rx}")
        return found

    def test_r1_r2_exhaustive_pregnant_space(self):
        """R1, R2 proved over: pregnancy yes x 512 concern sets x experience (5) x reaction (5) x age group (5) = 64,000."""
        unsafe, failures, runs = pregnancy_unsafe_keys(), [], 0
        for concerns in concern_sets():
            for experience, reaction, age in itertools.product(CHOICES["experience"], CHOICES["reaction"], CHOICES["age_group"]):
                data = answers(**ACTIVE_PRONE, experience=experience, reaction=reaction, age_group=age, pregnancy="yes", concerns=concerns)
                runs += 1
                failures += [f"{concerns} {experience} {reaction} {age}: {v}" for v in self.violations(data, unsafe)]
        self.assertEqual(runs, 512 * 125)
        self.assertEqual(failures[:5], [])

    def test_r1_r2_large_space(self):
        """R1, R2 over pregnancy yes x 512 concern sets x after_wash (4) x after_hours (5) x reaction (5) x experience (5) x age (5)."""
        if os.environ.get("INVARIANTS_EXHAUSTIVE") != "1":
            self.skipTest("set INVARIANTS_EXHAUSTIVE=1 (about 15 minutes)")
        unsafe, failures, runs = pregnancy_unsafe_keys(), [], 0
        for concerns in concern_sets():
            for wash, hours, reaction, experience, age in itertools.product(
                    CHOICES["after_wash"], CHOICES["after_hours"], CHOICES["reaction"], CHOICES["experience"], CHOICES["age_group"]):
                data = answers(after_wash=wash, after_hours=hours, pores="very_visible", flaky="no", sun_exposure="high_sun",
                               mark_tendency="lingers", reaction=reaction, experience=experience, age_group=age, pregnancy="yes",
                               concerns=concerns)
                runs += 1
                failures += self.violations(data, unsafe)
        print(f"\nQA-2 R1/R2 large space: {runs} runs, {len(failures)} violations")
        self.assertEqual(failures[:5], [])

    @settings(max_examples=db_examples() * 5)
    @given(st.fixed_dictionaries({key: st.sampled_from(values) for key, values in CHOICES.items()}),
           st.lists(st.sampled_from(CONCERNS), unique=True, max_size=9), st.sampled_from(["", "my skin breaks out and has dark spots", "itchy"]))
    def test_r1_r2_sampled_full_space(self, fields, concerns, text):
        """R1, R2 tested over the full answer space (every question, unsure included, any concerns, some free text)."""
        data = answers(**fields, concerns=concerns or ["none"], plain_text_input=text)
        self.assertEqual(self.violations(data, pregnancy_unsafe_keys()), [])


class CheckerInvariantTest(HypothesisTestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def check(self, text, who, product=None):
        return engine.check(service.profile_for_text(text, product=product), user(who), service.tables())

    @settings(max_examples=db_examples())
    @given(LISTS)
    def test_s2_the_safety_result_never_depends_on_who_is_signed_in(self, text):
        """S2 (and N-18b: "Not suggested" is a safety label, the same signed in or out)."""
        profile = service.profile_for_text(text)
        signed_out = service.check(profile, None)["safety"]
        for who in SIGNED_IN:
            self.assertEqual(service.check(profile, user(who))["safety"], signed_out, who)

    @settings(max_examples=db_examples())
    @given(LISTS)
    def test_v1_signed_out_users_never_get_a_personal_verdict(self, text):
        self.assertIsNone(self.check(text, "none")["personal"])

    def test_v2_categories_without_a_personal_verdict_never_get_one(self):
        """V2 proved over every category x every test user (one list with actives)."""
        text = "Aqua, Niacinamide, Salicylic Acid, Retinol, Parfum"
        for category in ProductCategory.objects.all():
            product = {"name_norm": norm(f"Testbrand {category.key}"), "category": category.key, "aliases": []}
            for who in SIGNED_IN:
                found = service.check(service.profile_for_text(text, product=product), user(who))
                self.assertEqual(found["personal"] is not None, category.personal_verdict, (category.key, who))

    @settings(max_examples=db_examples())
    @given(LISTS, st.sampled_from(["salicylic acid", "retinol", "alpha arbutin", "tranexamic acid", "hydroquinone"]))
    def test_v3_adding_a_pregnancy_relevant_ingredient_never_improves_the_verdict(self, text, extra):
        before = self.check(text, "pregnant")["personal"]
        after_profile = service.profile_for_text(f"{text}, {extra}")
        after = engine.check(after_profile, user("pregnant"), service.tables())["personal"]
        assume(before and after and before["verdict"] and after["verdict"])
        self.assertLessEqual(VERDICT_ORDER.index(after["verdict"]), VERDICT_ORDER.index(before["verdict"]), (text, extra))

    def test_v4_label_precedence_is_a_total_order(self):
        """V4 proved over every verdict x every set of reason codes (ask-doctor codes and one other) x not_suggested."""
        rank = {NOT_SUGGESTED: 0, ASK_DOCTOR: 1, VERDICT_LABELS[CARE]: 2, VERDICT_LABELS[NOT_NEEDED]: 3, VERDICT_LABELS[GOOD]: 4}
        codes = sorted(ASK_DOCTOR_REASONS) + ["sensitive"]
        seen = set()
        for verdict in VERDICT_ORDER:
            for size in range(len(codes) + 1):
                for chosen in itertools.combinations(codes, size):
                    reasons = [{"code": c, "level": NOT_FOR_YOU} for c in chosen]
                    plain = verdict_label(verdict, reasons)
                    flagged = verdict_label(verdict, reasons, [{"not_suggested": True}])
                    self.assertIn(plain, rank)
                    self.assertLessEqual(rank[flagged], rank[plain])           # a flag never makes the label milder
                    if verdict == NOT_FOR_YOU:
                        self.assertEqual(flagged, NOT_SUGGESTED)
                        self.assertEqual(plain == ASK_DOCTOR, bool(set(chosen) & ASK_DOCTOR_REASONS))
                    seen.add(plain)
        self.assertEqual(seen, set(rank) - {NOT_SUGGESTED})

    def test_s6_under_3_rules_fire_only_where_they_apply(self):
        """S6 proved over every category x every children's rule: one list holding every rule's first term."""
        rules = list(ChildSafetyRule.objects.filter(is_active=True))
        text = "Aqua, " + ", ".join(rule.terms[0].title() for rule in rules)
        tables = service.tables()
        for category in ProductCategory.objects.all():
            product = {"name_norm": norm(f"Testbrand {category.key}"), "category": category.key, "aliases": []}
            profile = service.profile_for_text(text, product=product)
            codes = {f["code"] for f in service.check(profile, None)["safety"]["findings"]}
            applies = engine.application(profile, tables)
            for rule in rules:
                fired = rule.code in codes
                if not category.under_3:
                    self.assertFalse(fired, (category.key, rule.code))
                    continue
                expected = not (rule.leave_on_only and applies == engine.RINSE_OFF_APP) and (not rule.categories or category.key in rule.categories)
                self.assertEqual(fired, expected, (category.key, rule.code, applies))

    @settings(max_examples=db_examples())
    @given(LISTS, st.sampled_from(sorted(RX_BRAND_TERMS)))
    def test_s7_a_pasted_list_never_matches_a_medicine_by_brand_name(self, text, brand):
        """S7 (N-18c): a brand name added to a pasted list adds no prescription finding."""
        plain = {f["code"] for f in self.check(text, "plain")["safety"]["findings"]}
        branded = {f["code"] for f in self.check(f"{text}, {brand.title()} 0.05%", "plain")["safety"]["findings"]}
        self.assertEqual({c for c in branded if c.startswith("restricted") or c == "medicine_only"},
                         {c for c in plain if c.startswith("restricted") or c == "medicine_only"})

    def test_s1_every_caution_finding_has_a_source_and_a_date(self):
        """S1 tested over the checker corpus (151 cases x their users)."""
        missing = set()
        for case in load_cases():
            for finding in self.check(case["inci"], case["user"])["safety"]["findings"]:
                if finding["level"] != engine.GOOD_TO_KNOW and not (finding["source_url"] and finding["source_date"]):
                    missing.add(finding["code"])
        self.assertEqual(missing, set())


class TrendPicksInvariantTest(HypothesisTestCase):
    """T1, T2 (owner decision N-18a): Trend Picks leaves out "not for you" and "not needed"; search still finds them."""

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    @settings(max_examples=db_examples())
    @given(st.lists(LISTS, min_size=1, max_size=4), st.sampled_from(SIGNED_IN))
    def test_t1_t2_trend_picks_never_include_not_for_you_or_not_needed(self, lists, who):
        import datetime

        from django.utils import timezone

        from skin.models import Product, TrendItem
        from skin.trend_views import picks_for
        TrendItem.objects.all().delete()
        week = timezone.localdate() - datetime.timedelta(days=1)
        for n, text in enumerate(lists):
            product = Product.objects.create(brand="Trendco", name=f"Trendco Item {n}", variant="", category_id="serum", inci_raw=text)
            TrendItem.objects.create(title=f"Trend {n}", week_of=week, active=True, inci_text=text, product=product)
        facts = dict(user(who), persona=None, budget=None, season=None)
        picks = picks_for(facts)
        self.assertFalse([p["verdict"] for p in picks if p["verdict"] in (NOT_FOR_YOU, NOT_NEEDED)])
        for n in range(len(lists)):
            self.assertTrue(service.search_products(f"Trendco Item {n}"), n)        # T2: still found by search

    def test_t1_is_not_vacuous(self):
        """A plain list is a pick; the same item with hydroquinone is "not for you" for a pregnant user, left out, still searchable."""
        import datetime

        from django.utils import timezone

        from skin.models import Product, TrendItem
        from skin.trend_views import picks_for
        week = timezone.localdate() - datetime.timedelta(days=1)
        for n, text in enumerate(["Aqua, Glycerin, Panthenol", "Aqua, Hydroquinone, Glycerin"]):
            product = Product.objects.create(brand="Trendco", name=f"Trendco Plain {n}", variant="", category_id="serum", inci_raw=text)
            TrendItem.objects.create(title=f"Plain {n}", week_of=week, active=True, inci_text=text, product=product)
        picks = picks_for(dict(user("pregnant"), persona=None, budget=None, season=None))
        self.assertEqual([p["item"].title for p in picks], ["Plain 0"])
        self.assertTrue(service.search_products("Trendco Plain 1"))
