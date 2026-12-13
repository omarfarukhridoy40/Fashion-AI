"""
SC-3 (N-22): baby products and the user's own avoid list. Written first.
- A product is a baby product by its catalogue category (under_3) or by words in its name or label (baby, kids, infant, শিশু).
- Baby products get the children's check automatically, with a "Checking for: me / a baby" switch.
- The signed-in owner's avoid-list note always shows; on a baby check it reads "On your avoid list: X (your own list)" and never
  changes the baby result.
"""

import json
from urllib.parse import urlencode

from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from doctor.tests.helpers import make_user
from shelf.models import MyAvoidListEntry, Shelf
from shelf.services import SHELF_CONSENT_VERSION
from skin.checker_views import for_baby_choice
from skin.ingredients.verdict import has_baby_words
from skin.models import Product
from skin.tests.helpers import SeededTestCase

PARABEN_LIST = "Aqua, Glycerin, Parfum, Propylparaben, Methylparaben"


def make(name, category, inci=PARABEN_LIST, **extra):
    return Product.objects.create(brand="Testbrand", name=name, variant="100ml", note="", ingredient_key="", is_recommendable=False,
                                  category_id=category, inci_raw=inci, source_url="https://shop.example.com/" + name.replace(" ", "-"),
                                  source_kind="retailer", **extra)


def codes(result):
    return [f["code"] for f in result["safety"]["findings"]]


class BabyWordsTest(SimpleTestCase):
    def test_whole_words_in_english_and_bangla(self):
        for text in ("Testbrand Baby Lotion", "KIDS toothpaste", "infant cream 50ml", "Baby-soft wash", "শিশু লোশন", "for babies",
                     "শিশুর লোশন", "শিশুদের তেল", "বেবি অয়েল", "বাচ্চাদের ক্রিম", "toddler wash", "newborn balm", "Kid's Sun Cream"):
            self.assertTrue(has_baby_words(text), text)
        for text in ("Babylon Serum", "Skids Gel", "Infantry Balm", "Niacinamide 10%", "", "Keep out of reach of children"):
            self.assertFalse(has_baby_words(text), text)

    def test_the_switch_value(self):
        self.assertEqual([for_baby_choice(v) for v in ("1", "baby", "true", "0", "me", "false", "", None, "maybe")],
                         [True, True, True, False, False, False, None, None, None])


class BabyProductTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def page(self, product, **query):
        url = reverse("product_check", args=[product.pk])
        return self.client.get(url + ("?" + urlencode(query) if query else ""))

    def test_a_baby_category_always_gets_the_childrens_check(self):
        # Healthcare review M3 (Sprint 13): a baby category has no personal verdict, so "me" would only drop the children's
        # rules with nothing in their place. The children's check stays and no switch is offered.
        lotion = make("Gentle Lotion", "baby")
        for query in ({}, {"for": "me"}):
            page = self.page(lotion, **query)
            result = page.context["result"]
            self.assertTrue(result["for_baby"])
            self.assertIn("under3_parabens", codes(result))
            self.assertNotContains(page, 'data-testid="checking-for"')
        self.assertEqual(self.page(lotion).context["result"]["baby_auto"], "category")

    def test_a_baby_word_in_the_name_gets_the_childrens_check(self):
        cream = make("Baby Soft Cream", "moisturiser")
        result = self.page(cream).context["result"]
        self.assertTrue(result["for_baby"])
        self.assertEqual(result["baby_auto"], "name")
        self.assertIn("under3_parabens", codes(result))
        self.assertIsNone(result["personal"])
        self.assertContains(self.page(cream), 'data-testid="ic-baby-auto"')

    def test_the_switch_checks_it_for_me_instead(self):
        cream = make("Baby Soft Cream", "moisturiser")
        page = self.page(cream, **{"for": "me"})
        result = page.context["result"]
        self.assertFalse(result["for_baby"])
        self.assertNotIn("under3_parabens", codes(result))
        self.assertContains(page, 'data-testid="checking-for"')          # the switch stays, to switch back
        self.assertContains(page, "?for=baby")
        self.assertContains(page, 'data-testid="ic-baby-off"')           # healthcare review M4: said, not silent

    def test_a_grown_up_product_has_no_switch_until_asked(self):
        serum = make("Clear Serum", "serum")
        page = self.page(serum)
        self.assertFalse(page.context["result"]["for_baby"])
        self.assertNotContains(page, 'data-testid="checking-for"')
        asked = self.page(serum, **{"for": "baby"})
        self.assertTrue(asked.context["result"]["for_baby"])
        self.assertContains(asked, 'data-testid="checking-for"')

    def test_a_pasted_or_scanned_label_with_baby_words(self):
        text = "Baby lotion. Ingredients: " + PARABEN_LIST + ", Panthenol"     # 5 known after the heading (the scan's minimum)
        for name in ("ingredient_paste", "label_scan"):
            with self.subTest(page=name):
                post = self.client.post(reverse(name), urlencode({"inci": text}), content_type="application/x-www-form-urlencoded")
                self.assertTrue(post.context["result"]["for_baby"])
                self.assertEqual(post.context["result"]["baby_auto"], "name")
                chosen = self.client.post(reverse(name), urlencode({"inci": text, "for_baby": "0"}),
                                          content_type="application/x-www-form-urlencoded")
                self.assertFalse(chosen.context["result"]["for_baby"])
                self.assertContains(chosen, 'value="0" data-testid')

    def test_the_last_answer_never_pre_ticks_me_for_the_next_label(self):
        # Healthcare review H1 (Sprint 13): a grown-up paste must not leave "me" ticked, or the next baby label skips the check.
        for name in ("ingredient_paste", "label_scan"):
            with self.subTest(page=name):
                first = self.client.post(reverse(name), urlencode({"inci": PARABEN_LIST + ", Panthenol"}),
                                         content_type="application/x-www-form-urlencoded")
                self.assertFalse(first.context["result"]["for_baby"])
                self.assertNotRegex(first.content.decode(), r'value="0"[^>]*checked')
                self.assertNotRegex(first.content.decode(), r'value="1"[^>]*checked')

    def test_the_api_detects_unless_told(self):
        text = "Baby lotion. Ingredients: " + PARABEN_LIST
        body = self.client.post(reverse("api_ingredient_check"), json.dumps({"inci": text}), content_type="application/json").json()
        self.assertTrue(body["for_baby"])
        body = self.client.post(reverse("api_ingredient_check"), json.dumps({"inci": text, "for_baby": None}),
                                content_type="application/json").json()
        self.assertTrue(body["for_baby"])
        body = self.client.post(reverse("api_ingredient_check"), json.dumps({"inci": text, "for_baby": False}),
                                content_type="application/json").json()
        self.assertFalse(body["for_baby"])

    def test_the_api_says_how_it_was_checked(self):
        lotion = make("Gentle Lotion", "baby")
        body = self.client.get(reverse("api_product_check", args=[lotion.pk])).json()
        self.assertTrue(body["for_baby"])
        self.assertEqual(body["baby_auto"], "category")


class BabyAvoidListTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.user = make_user(9501)
        Shelf.objects.create(user=self.user, consent_version=SHELF_CONSENT_VERSION, consent_given_at=timezone.now())
        MyAvoidListEntry.objects.create(user=self.user, ingredient_key="parfum")
        self.lotion = make("Gentle Lotion", "baby")

    def test_the_owner_sees_their_own_list_on_a_baby_product_and_the_result_is_unchanged(self):
        anon = self.client.get(reverse("product_check", args=[self.lotion.pk])).context["result"]
        self.client.force_login(self.user)
        page = self.client.get(reverse("product_check", args=[self.lotion.pk]))
        mine = page.context["result"]
        self.assertEqual(mine["my_avoid"]["text"], "On your avoid list: Parfum (your own list)")
        self.assertFalse(mine["my_avoid"]["in_verdict"])
        self.assertEqual(mine["safety"], anon["safety"])
        self.assertIsNone(mine["personal"])
        self.assertContains(page, "(your own list)")
        watch = page.context["answer"]["watch"]
        self.assertTrue(any("(your own list)" in line for line in watch))

    def test_on_a_baby_check_the_avoid_note_comes_after_serious_findings(self):
        # Healthcare review L6: the adult's own list never sits above the children's banned or restricted findings.
        from skin import answer_card
        found = {"safety": {"level": "banned", "level_label": "", "headline": "x",
                            "findings": [{"level": "banned", "text": "banned thing"}, {"level": "good_to_know", "text": "note"}]},
                 "personal": None, "for_baby": True,
                 "my_avoid": {"keys": ["parfum"], "text": "On your avoid list: Parfum (your own list)", "in_verdict": False}}
        watch = answer_card.answer_card(found, {"items": []}, None)["watch"]
        self.assertEqual(watch[0], "banned thing")
        self.assertEqual(watch[1], "On your avoid list: Parfum (your own list)")

    def test_a_baby_paste_shows_the_owners_list_too(self):
        self.client.force_login(self.user)
        post = self.client.post(reverse("ingredient_paste"), {"inci": PARABEN_LIST, "for_baby": "1"})
        self.assertTrue(post.context["result"]["for_baby"])
        self.assertIn("(your own list)", post.context["result"]["my_avoid"]["text"])

    def test_never_for_anyone_else(self):
        self.client.force_login(make_user(9502))
        self.assertIsNone(self.client.get(reverse("product_check", args=[self.lotion.pk])).context["result"]["my_avoid"])
        self.client.logout()
        body = self.client.post(reverse("api_ingredient_check"), json.dumps({"inci": PARABEN_LIST, "for_baby": True}),
                                content_type="application/json").json()
        self.assertIsNone(body["my_avoid"])
