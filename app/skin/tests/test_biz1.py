"""
BIZ-1 (owner decision N-21): checked catalogue products under a routine step or a goal. Written first.
Invariant R3 (docs/design/invariants.md): no suggestion ever breaks a rule (property tests over any candidates), and the
result page, the API and the shop click-out follow the same rules.
"""

import json

from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from hypothesis import given, settings
from hypothesis import strategies as st

from doctor.tests.helpers import make_user
from skin import suggestions as rules
from skin.models import Product, ProductClick
from skin.tests.helpers import SeededTestCase, qd, with_consent
from skin.tests.test_red_flag import BASE

KEYS = ("niacinamide", "salicylic_acid", "spf", "retinol")
CATS = ("serum", "moisturiser", "toner", "cleanser", "soap", "sunscreen", "mask", "baby", "")

candidate = st.fixed_dictionaries({
    "pk": st.integers(min_value=1, max_value=60),
    "has_list": st.booleans(), "unknown": st.integers(min_value=0, max_value=2), "truncated": st.booleans(),
    "weights": st.dictionaries(st.sampled_from(KEYS), st.sampled_from([0.1, 0.2, 0.4, 0.7, 1.0]), max_size=3),
    "category": st.sampled_from(CATS),
    "safety_level": st.sampled_from(["banned", "restricted", "good_to_know", "none", "partial", "no_list"]),
    "not_suggested": st.booleans(), "verdict": st.sampled_from(["good_fit", "not_needed", "use_with_care", "not_for_you", None]),
    "avoid_hit": st.booleans(), "pregnancy_flag": st.booleans(), "pregnancy_safe": st.booleans(),
    "active": st.booleans(), "hidden": st.booleans(), "price": st.one_of(st.none(), st.integers(min_value=0, max_value=5000)),
    "shop_url": st.sampled_from(["https://shop.example.com/p/1", "http://shop.example.com/p", "", "https://u:p@x.com/a"]),
    "strong": st.lists(st.sampled_from(KEYS + ("lactic_acid",)), max_size=2, unique=True),
    "commission": st.booleans(),
})
step = st.tuples(st.lists(st.sampled_from(KEYS), min_size=1, max_size=2, unique=True),
                 st.sampled_from(["serum", "serum/cream", "toner/cleanser", "sunscreen", "eye cream", "all"]))


class RulesPropertyTest(SimpleTestCase):
    """R3: whatever the candidates and the user, no picked product breaks a rule; at most 3; fit, then price; never commission."""

    @given(st.lists(candidate, max_size=25), step, st.booleans())
    @settings(deadline=None)
    def test_no_suggestion_ever_breaks_a_rule(self, candidates, step_, pregnant):
        keys, product_type = step_
        cats = rules.categories_for(product_type)
        picked = rules.pick(candidates, keys, cats, pregnant)
        self.assertLessEqual(len(picked), rules.MAX_PER_GROUP)
        self.assertEqual(len({c["pk"] for c in picked}), len(picked))
        for c in picked:
            self.assertEqual(rules.failed_rules(c, keys, cats, pregnant), [])
            # Each rule, spelled out once more against the raw fields:
            self.assertTrue(c["has_list"] and not c["unknown"] and not c["truncated"])
            self.assertGreaterEqual(max(c["weights"].get(k, 0) for k in keys), rules.KEY_MIN_WEIGHT)
            self.assertIn(c["category"], cats)
            self.assertNotIn(c["safety_level"], ("banned", "restricted"))
            self.assertFalse(c["not_suggested"])
            self.assertEqual(c["verdict"], "good_fit")
            self.assertFalse(c["avoid_hit"])
            if pregnant:
                self.assertFalse(c["pregnancy_flag"])
                self.assertTrue(c["pregnancy_safe"])
            self.assertTrue(set(c["strong"]) <= set(keys))          # healthcare review M2: no strong active from outside the step
            self.assertTrue(c["active"] and not c["hidden"] and c["price"] and c["shop_url"].startswith("https://"))
            self.assertNotIn("@", c["shop_url"])
        order = [rules.order_key(c, keys) for c in picked]
        self.assertEqual(order, sorted(order))

    @given(st.lists(candidate, max_size=25), step, st.booleans())
    @settings(deadline=None)
    def test_the_best_eligible_are_picked_and_commission_never_counts(self, candidates, step_, pregnant):
        keys, product_type = step_
        cats = rules.categories_for(product_type)
        picked = rules.pick(candidates, keys, cats, pregnant)
        eligible = {}
        for c in candidates:
            if c["pk"] not in eligible and not rules.failed_rules(c, keys, cats, pregnant):
                eligible[c["pk"]] = c
        best = sorted(eligible.values(), key=lambda c: rules.order_key(c, keys))[:3]
        self.assertEqual([c["pk"] for c in picked], [c["pk"] for c in best])
        flipped = [dict(c, commission=not c["commission"]) for c in candidates]
        self.assertEqual([c["pk"] for c in rules.pick(flipped, keys, cats, pregnant)], [c["pk"] for c in picked])

    def test_an_unknown_product_type_fills_no_step(self):
        self.assertEqual(rules.categories_for("eye cream"), frozenset())
        self.assertEqual(rules.categories_for("toner/cleanser"), frozenset({"toner", "cleanser", "soap"}))

    def test_shop_link_is_the_buy_link_or_a_retailer_page(self):
        self.assertEqual(rules.shop_link("", "https://shop.example.com/p", "retailer"), "https://shop.example.com/p")
        self.assertEqual(rules.shop_link("", "https://brand.example.com/p", "brand_site"), "")
        self.assertEqual(rules.shop_link("https://www.daraz.com.bd/x", "", ""), "https://www.daraz.com.bd/x")
        self.assertEqual(rules.shop_link("http://x.com", "javascript:alert(1)", "retailer"), "")


GOOD_SERUM = "Aqua, Glycerin, Niacinamide, Zinc PCA, Panthenol"


def make_product(**extra):
    fields = dict(brand="Testbrand", name="Testbrand Clear Serum", variant="30ml", note="", ingredient_key="", is_recommendable=False,
                  category_id="serum", inci_raw=GOOD_SERUM, source_url="https://shop.example.com/clear-serum",
                  source_kind="retailer", sold_at=["Shopone"], price_min_bdt=650, price_max_bdt=700)
    fields.update(extra)
    return Product.objects.create(**fields)


SHOPS = override_settings(SUGGEST_SHOP_HOSTS=("example.com", "daraz.com.bd"))


@SHOPS
class ResultPageTest(SeededTestCase):
    """The result page shows only products that pass every rule, each with its shop click-out; the empty state is honest."""

    def setUp(self):
        super().setUp()
        cache.clear()

    def result(self, **overrides):
        return self.client.post(reverse("confirm_result"), with_consent(qd(**dict(BASE, **overrides))))

    def suggestions(self, response):
        return response.context["suggestions"]

    def test_a_good_fit_serum_is_suggested_under_its_step_with_the_commission_line(self):
        serum = make_product()
        response = self.result()
        groups = self.suggestions(response)["groups"]
        step = next(g for g in groups if g["key"] == "niacinamide")
        self.assertEqual([p["pk"] for p in step["products"]], [serum.pk])
        self.assertContains(response, reverse("product_go", args=[serum.pk]))
        self.assertContains(response, "We may earn a commission")
        self.assertContains(response, "the label on your pack is the one that counts")       # a retailer-copied list

    def test_each_broken_rule_keeps_a_product_out(self):
        bad = [
            make_product(name="No list serum", inci_raw=""),                                               # list
            make_product(name="Unknown name serum", inci_raw=GOOD_SERUM + ", Zorblax Essence"),             # list (partial)
            make_product(name="Low key serum", inci_raw="Aqua, Glycerin, Panthenol, Allantoin, Butylene Glycol, Squalane, "
                         "Ceramide NP, Sodium Hyaluronate, Tocopherol, Xanthan Gum, Carbomer, Niacinamide"),      # key low in list
            make_product(name="Wrong kind wash", category_id="body_wash"),                                    # category
            make_product(name="Mercury serum", inci_raw=GOOD_SERUM + ", Mercury"),                              # safety
            make_product(name="Hidden serum", suggest_hidden=True),                                           # listed (admin)
            make_product(name="No price serum", price_min_bdt=None, price_max_bdt=None),                      # listed
            make_product(name="Brand page serum", source_kind="brand_site", source_url="https://brand.example.com/s"),  # listed
            make_product(name="Inactive serum", is_active=False),                                             # listed
            make_product(name="Fragrant serum", inci_raw=GOOD_SERUM + ", Parfum, Limonene"),                   # verdict (sensitive)
        ]
        response = self.result(reaction="redness")
        shown = {p["pk"] for g in self.suggestions(response)["groups"] for p in g["products"]}
        self.assertFalse(shown & {p.pk for p in bad})

    def test_best_fit_then_cheapest_at_most_three(self):
        made = [make_product(name=f"Serum {i}", price_min_bdt=price) for i, price in enumerate([900, 300, 500, 400])]
        low = make_product(name="Serum low", inci_raw="Aqua, Glycerin, Panthenol, Allantoin, Butylene Glycol, Squalane, "
                           "Niacinamide, Zinc PCA", price_min_bdt=100)         # niacinamide 7th: fit 0.7
        response = self.result()
        step = next(g for g in self.suggestions(response)["groups"] if g["key"] == "niacinamide")
        self.assertEqual([p["pk"] for p in step["products"]], [made[1].pk, made[3].pk, made[2].pk])
        self.assertNotIn(low.pk, [p["pk"] for p in step["products"]])

    def test_a_pregnant_user_sees_only_products_an_admin_marked_pregnancy_safe(self):
        unmarked = make_product(name="Unmarked serum")
        marked = make_product(name="Marked serum", pregnancy_safe=True)
        response = self.result(pregnancy="yes")
        shown = [p["pk"] for g in self.suggestions(response)["groups"] for p in g["products"]]
        self.assertIn(marked.pk, shown)
        self.assertNotIn(unmarked.pk, shown)

    def test_a_product_on_my_avoid_list_is_not_suggested(self):
        from shelf.models import MyAvoidListEntry, Shelf
        from shelf.services import SHELF_CONSENT_VERSION
        from django.utils import timezone
        serum = make_product()
        user = make_user(9301)
        Shelf.objects.create(user=user, consent_version=SHELF_CONSENT_VERSION, consent_given_at=timezone.now())
        MyAvoidListEntry.objects.create(user=user, ingredient_key="zinc_pca")
        self.client.force_login(user)
        shown = [p["pk"] for g in self.suggestions(self.result())["groups"] for p in g["products"]]
        self.assertNotIn(serum.pk, shown)

    def test_a_goal_gets_its_own_group(self):
        serum = make_product(name="Plump Hyaluronic Serum", inci_raw="Aqua, Sodium Hyaluronate, Glycerin, Panthenol")
        groups = self.suggestions(self.result(skin_goals=["hydration_plump"]))["groups"]
        goal = next(g for g in groups if g["kind"] == "goal")
        self.assertEqual(goal["key"], "hydration_plump")
        self.assertIn(serum.pk, [p["pk"] for p in goal["products"]])

    def test_a_goal_product_that_clashes_with_the_routine_is_not_suggested(self):
        # Vitamin C reads "Use with care" here: the user's night routine has salicylic acid (the checker's clash reason).
        serum = make_product(name="Glow Vitamin C Serum", inci_raw="Aqua, Ascorbic Acid, Glycerin, Panthenol")
        groups = self.suggestions(self.result())["groups"]
        glow = next(g for g in groups if g["kind"] == "goal")
        self.assertNotIn(serum.pk, [p["pk"] for p in glow["products"]])

    def test_a_goal_product_is_checked_against_the_whole_routine(self):
        # Healthcare review H1: a goal product is used on top of the routine, so "your routine already has X" still counts.
        # The routine has tranexamic acid (a step); three serums fill that step and the fourth must not reach the goal.
        made = [make_product(name=f"Tone Serum {i}", inci_raw="Aqua, Glycerin, Tranexamic Acid, Panthenol", price_min_bdt=300 + i)
                for i in range(4)]
        groups = self.suggestions(self.result(skin_goals=["even_tone"]))["groups"]
        step = next(g for g in groups if g["key"] == "tranexamic_acid")
        self.assertEqual(len(step["products"]), 3)
        goal = next(g for g in groups if g["key"] == "even_tone")
        self.assertNotIn(made[3].pk, [p["pk"] for p in goal["products"]])

    def test_a_step_product_with_a_strong_active_from_outside_the_step_is_not_suggested(self):
        # Healthcare review M2: a "niacinamide" serum with lactic acid high in its list would add an acid the plan didn't choose.
        acid = make_product(name="Acid Niacinamide Serum", inci_raw="Aqua, Niacinamide, Lactic Acid, Glycerin, Panthenol")
        step = next(g for g in self.suggestions(self.result())["groups"] if g["key"] == "niacinamide")
        self.assertNotIn(acid.pk, [p["pk"] for p in step["products"]])

    def test_a_shop_outside_the_allowed_hosts_is_not_suggested(self):
        # Django review M3: the click-out goes only to shops on SUGGEST_SHOP_HOSTS.
        other = make_product(name="Elsewhere Serum", source_url="https://elsewhere.test/serum")
        shown = [p["pk"] for g in self.suggestions(self.result())["groups"] for p in g["products"]]
        self.assertNotIn(other.pk, shown)
        self.assertEqual(self.client.get(reverse("product_go", args=[other.pk])).status_code, 404)

    def test_the_empty_state_is_honest(self):
        response = self.result()
        self.assertTrue(self.suggestions(response)["groups"])
        self.assertTrue(all(not g["products"] for g in self.suggestions(response)["groups"]))
        self.assertContains(response, "No product in our list passes every check for this yet.")
        self.assertNotContains(response, "We may earn a commission")

    def test_a_red_flag_result_has_no_suggestions(self):
        make_product()
        response = self.result(plain_text_input="I have painful cystic acne on my jaw")
        self.assertIsNone(response.context.get("suggestions"))

    def test_the_api_answer_carries_the_same_suggestions(self):
        serum = make_product()
        response = self.client.post(reverse("api_skin_analyze"), json.dumps(dict(BASE, consent=True)), content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content[:300])
        groups = response.json()["suggestions"]["groups"]
        step = next(g for g in groups if g["key"] == "niacinamide")
        self.assertEqual([p["pk"] for p in step["products"]], [serum.pk])
        self.assertTrue(step["products"][0]["go_url"].endswith(reverse("product_go", args=[serum.pk])))


@SHOPS
class ClickOutTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_a_suggestable_product_clicks_out_to_its_shop_and_is_counted(self):
        serum = make_product()
        response = self.client.get(reverse("product_go", args=[serum.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://shop.example.com/clear-serum")
        self.assertEqual(ProductClick.objects.filter(product=serum).count(), 1)

    def test_a_product_breaking_a_listing_rule_has_no_click_out(self):
        for extra in ({"suggest_hidden": True}, {"price_min_bdt": None}, {"inci_raw": GOOD_SERUM + ", Mercury"},
                      {"inci_raw": ""}, {"source_kind": "brand_site"}):
            product = make_product(name=f"Serum {sorted(extra)[0]} {len(str(extra))}", **extra)
            self.assertEqual(self.client.get(reverse("product_go", args=[product.pk])).status_code, 404, extra)

    def test_staff_metrics_show_clicks_per_product_and_shop(self):
        serum = make_product()
        ProductClick.objects.create(product=serum)
        ProductClick.objects.create(product=serum)
        staff = make_user(9302)
        staff.is_staff = True
        staff.save()
        self.client.force_login(staff)
        response = self.client.get(reverse("staff_metrics"))
        self.assertContains(response, 'data-testid="clicks-by-product"')
        clicks = response.context["clicks"]
        self.assertEqual(clicks["products"][0]["count"], 2)
        self.assertIn("Testbrand Clear Serum", clicks["products"][0]["label"])
        self.assertEqual(clicks["shops"], [{"label": "shop.example.com", "count": 2}])
