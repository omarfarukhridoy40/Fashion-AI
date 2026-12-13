"""
SC-1: one answer card for a product checked by search or paste (no camera). Written first.
Signed in with a skin profile: right for me or not (the personal verdict), why, what to watch for, overlap with My Shelf,
and up to 3 cheaper fits under the BIZ-1 rules. Anyone else: the safety level and a quiz link. N-15 wording.
"""

import json
import re

from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from doctor.tests.helpers import make_user
from shelf.models import Shelf, ShelfItem
from shelf.services import SHELF_CONSENT_VERSION
from skin import answer_card
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_biz1 import GOOD_SERUM, SHOPS, make_product
from skin.tests.test_red_flag import BASE


@SHOPS
class AnswerCardTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.checked = make_product(name="Pricey Clear Serum", price_min_bdt=1200, price_max_bdt=1200)

    def sign_in(self, n=9401, **answers):
        user = make_user(n)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="", **answers)))
        return user

    def card(self, response):
        return response.context["answer"]

    def test_signed_out_gets_the_safety_level_and_a_quiz_link(self):
        page = self.client.get(reverse("product_check", args=[self.checked.pk]))
        card = self.card(page)
        self.assertFalse(card["personal"])
        self.assertEqual(card["label"], "Nothing flagged")
        self.assertIsNone(card["fits"])
        self.assertContains(page, 'data-testid="answer-card"')
        self.assertContains(page, reverse("skin_form"))

    def test_a_good_fit_says_why_and_lists_up_to_three_cheaper_fits(self):
        cheap = [make_product(name=f"Cheap Serum {i}", price_min_bdt=price, price_max_bdt=price) for i, price in enumerate([500, 300, 700, 400])]
        make_product(name="Dearer Serum", price_min_bdt=1500, price_max_bdt=1500)
        make_product(name="Cheap Mercury Serum", inci_raw=GOOD_SERUM + ", Mercury", price_min_bdt=200)
        make_product(name="Cheap Toner", category_id="toner", price_min_bdt=100)
        self.sign_in()
        card = self.card(self.client.get(reverse("product_check", args=[self.checked.pk])))
        self.assertTrue(card["personal"])
        self.assertEqual(card["verdict"], "good_fit")
        self.assertEqual(card["label"], "Good fit")
        self.assertTrue(card["why"])
        self.assertEqual([p["pk"] for p in card["fits"]], [cheap[1].pk, cheap[3].pk, cheap[0].pk])
        self.assertNotIn(self.checked.pk, [p["pk"] for p in card["fits"]])

    def test_ask_a_doctor_first_for_a_pregnant_user_names_the_reason(self):
        retinol = make_product(name="Night Retinol Serum", inci_raw="Aqua, Glycerin, Retinol, Panthenol")
        self.sign_in(pregnancy="yes")
        card = self.card(self.client.get(reverse("product_check", args=[retinol.pk])))
        self.assertEqual(card["label"], "Ask a doctor first")
        self.assertTrue(any("pregnancy" in line for line in card["why"]))

    def test_what_to_watch_for_lists_the_safety_findings(self):
        mercury = make_product(name="Glow Mercury Cream", category_id="moisturiser", inci_raw=GOOD_SERUM + ", Mercury")
        card = self.card(self.client.get(reverse("product_check", args=[mercury.pk])))
        self.assertEqual(card["label"], "Not suggested")
        self.assertTrue(any("ercury" in line for line in card["watch"]))

    def test_overlap_with_my_shelf(self):
        user = self.sign_in()
        Shelf.objects.create(user=user, consent_version=SHELF_CONSENT_VERSION, consent_given_at=timezone.now())
        ShelfItem.objects.create(user=user, name="My Night Serum", inci_text="Aqua, Niacinamide, Glycerin", step="serum")
        ShelfItem.objects.create(user=user, product=self.checked, name="Pricey Clear Serum", step="serum")
        card = self.card(self.client.get(reverse("product_check", args=[self.checked.pk])))
        lines = " ".join(card["shelf"])
        self.assertIn("My Night Serum", lines)
        self.assertIn("Niacinamide", lines)
        self.assertIn("already on your shelf", lines)

    def test_no_shelf_overlap_without_the_shelf_consent(self):
        user = self.sign_in()
        ShelfItem.objects.create(user=user, name="My Night Serum", inci_text="Aqua, Niacinamide, Glycerin", step="serum")
        self.assertIsNone(self.card(self.client.get(reverse("product_check", args=[self.checked.pk])))["shelf"])

    def test_a_pasted_list_gets_the_card_without_cheaper_fits(self):
        make_product(name="Cheap Serum", price_min_bdt=300)
        self.sign_in()
        page = self.client.post(reverse("ingredient_paste"), {"inci": GOOD_SERUM})
        card = self.card(page)
        self.assertTrue(card["personal"])
        self.assertIsNone(card["fits"])
        self.assertContains(page, 'data-testid="answer-card"')

    def test_the_api_answers_carry_the_card(self):
        cheap = make_product(name="Cheap Serum", price_min_bdt=300)
        self.sign_in()
        body = self.client.get(reverse("api_product_check", args=[self.checked.pk])).json()
        self.assertEqual(body["answer"]["label"], "Good fit")
        self.assertEqual([p["pk"] for p in body["answer"]["fits"]], [cheap.pk])
        pasted = self.client.post(reverse("api_ingredient_check"), json.dumps({"inci": GOOD_SERUM}), content_type="application/json").json()
        self.assertTrue(pasted["answer"]["personal"])

    def test_the_card_texts_follow_n15(self):
        for name in dir(answer_card):
            text = getattr(answer_card, name)
            if name.isupper() and isinstance(text, str):
                self.assertNotIn("!", text, name)
                self.assertIsNone(re.search(r"\b(don't|never|stop|must|danger|safe)\b", text, re.IGNORECASE), name)
