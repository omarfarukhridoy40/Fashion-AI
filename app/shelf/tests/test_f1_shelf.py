"""F1: the My Shelf pages: consent (with the shown version), items, clash notes, order, points, sharing. Written first."""

import hashlib
import re

from django.core.cache import cache
from django.urls import reverse

from doctor.tests.helpers import make_user
from shelf.models import Shelf, ShelfItem
from shelf.services import MAX_ITEMS, SHELF_CONSENT_VERSION
from skin.models import Product
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE


def make_product(**extra):
    fields = dict(brand="Testbrand", name="Testbrand Night Serum", variant="30ml", note="", ingredient_key="", is_recommendable=False,
                  category_id="serum", inci_raw="Aqua, Glycerin, Retinal", source_url="https://example.com/serum",
                  source_kind="retailer", sold_at=["Shopone"])
    fields.update(extra)
    return Product.objects.create(**fields)


class ShelfTestCase(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.user = make_user(9101)
        self.client.force_login(self.user)

    def agree(self):
        return self.client.post(reverse("shelf_consent"), {"consent": "yes", "consent_version": SHELF_CONSENT_VERSION})

    def add_list(self, name, inci, step="serum", routine="pm"):
        return self.client.post(reverse("shelf_add_list"), {"name": name, "inci": inci, "step": step, "routine": routine})


class AccessTest(ShelfTestCase):
    def test_signed_out_is_sent_to_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("shelf")).status_code, 302)
        self.assertEqual(self.client.post(reverse("shelf_consent"), {"consent": "yes"}).status_code, 302)

    def test_the_consent_box_comes_first_with_its_version(self):
        page = self.client.get(reverse("shelf"))
        self.assertContains(page, 'data-testid="shelf-consent"')
        self.assertContains(page, f'name="consent_version" value="{SHELF_CONSENT_VERSION}"')
        self.assertContains(page, "the products I say I reacted to")
        self.assertNotContains(page, 'data-testid="shelf-add-list"')
        self.assertEqual(page["Cache-Control"].count("no-store"), 1)

    def test_nothing_is_stored_before_consent(self):
        self.add_list("My serum", "Aqua, Retinal")
        self.client.post(reverse("shelf_add_product"), {"product": make_product().pk})
        self.assertFalse(ShelfItem.objects.exists())

    def test_consent_needs_the_box_and_the_current_version(self):
        for body in ({"consent_version": SHELF_CONSENT_VERSION}, {"consent": "yes"},
                     {"consent": "yes", "consent_version": "2026-12-1s"}):
            self.client.post(reverse("shelf_consent"), body)
            self.assertFalse(Shelf.objects.filter(user=self.user).exclude(consent_version="").exists(), body)
        self.agree()
        shelf = Shelf.objects.get(user=self.user)
        self.assertEqual(shelf.consent_version, SHELF_CONSENT_VERSION)
        self.assertIsNotNone(shelf.consent_given_at)
        self.assertFalse(shelf.share_on)                                  # sharing is off by default

    def test_an_old_consent_version_asks_again(self):
        self.agree()
        Shelf.objects.filter(user=self.user).update(consent_version="2026-12-1s")
        self.assertContains(self.client.get(reverse("shelf")), 'data-testid="shelf-consent"')
        self.add_list("My serum", "Aqua, Retinal")
        self.assertFalse(ShelfItem.objects.exists())


class ItemsTest(ShelfTestCase):
    def setUp(self):
        super().setUp()
        self.agree()

    def test_add_a_catalogue_product(self):
        product = make_product()
        self.client.post(reverse("shelf_add_product"), {"product": product.pk, "routine": "pm"})
        item = ShelfItem.objects.get(user=self.user)
        self.assertEqual((item.product, item.name, item.step, item.routine, item.inci_text),
                         (product, "Testbrand Testbrand Night Serum 30ml", "serum", "pm", ""))

    def test_a_demo_inactive_or_missing_product_is_404(self):
        for product in (make_product(name="Demo", is_demo=True), make_product(name="Gone", is_active=False)):
            self.assertEqual(self.client.post(reverse("shelf_add_product"), {"product": product.pk}).status_code, 404)
        self.assertEqual(self.client.post(reverse("shelf_add_product"), {"product": 999999}).status_code, 404)
        self.assertEqual(self.client.post(reverse("shelf_add_product"), {"product": "x"}).status_code, 404)

    def test_add_a_pasted_list(self):
        self.add_list("  My toner  ", "Aqua, Glycolic Acid", step="toner", routine="both")
        item = ShelfItem.objects.get(user=self.user)
        self.assertEqual((item.name, item.inci_text, item.step, item.routine, item.product), ("My toner", "Aqua, Glycolic Acid",
                                                                                              "toner", "both", None))

    def test_a_pasted_list_needs_a_name_and_a_list_of_sensible_length(self):
        for name, inci in (("", "Aqua"), ("Name", ""), ("Name", "a" * 5001), ("n" * 121, "Aqua")):
            self.add_list(name, inci)
        self.add_list("Bad step", "Aqua", step="lotion", routine="noon")
        self.assertEqual(list(ShelfItem.objects.values_list("step", "routine")), [("other", "both")])

    def test_another_users_item_is_404(self):
        other = make_user(9102)
        theirs = ShelfItem.objects.create(user=other, name="Theirs", inci_text="Aqua")
        self.assertEqual(self.client.post(reverse("shelf_item", args=[theirs.pk]), {"routine": "am"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("shelf_item_remove", args=[theirs.pk])).status_code, 404)
        self.assertTrue(ShelfItem.objects.filter(pk=theirs.pk, routine="both").exists())

    def test_edit_and_remove(self):
        self.add_list("My serum", "Aqua, Retinal")
        item = ShelfItem.objects.get(user=self.user)
        self.client.post(reverse("shelf_item", args=[item.pk]), {"routine": "am", "step": "treatment", "opened_on": "2026-12-01"})
        item.refresh_from_db()
        self.assertEqual((item.routine, item.step, str(item.opened_on)), ("am", "treatment", "2026-12-01"))
        self.client.post(reverse("shelf_item", args=[item.pk]), {"routine": "am", "step": "treatment", "opened_on": "2999-01-01"})
        item.refresh_from_db()
        self.assertEqual(str(item.opened_on), "2026-12-01")              # no date in the future
        self.client.post(reverse("shelf_item", args=[item.pk]), {"routine": "am", "step": "treatment", "opened_on": ""})
        item.refresh_from_db()
        self.assertIsNone(item.opened_on)
        self.client.post(reverse("shelf_item_remove", args=[item.pk]))
        self.assertFalse(ShelfItem.objects.exists())

    def test_a_shelf_holds_at_most_max_items(self):
        ShelfItem.objects.bulk_create([ShelfItem(user=self.user, name=f"P{n}", inci_text="Aqua") for n in range(MAX_ITEMS)])
        self.add_list("One more", "Aqua")
        self.assertEqual(ShelfItem.objects.filter(user=self.user).count(), MAX_ITEMS)

    def test_writes_are_post_only(self):
        self.assertEqual(self.client.get(reverse("shelf_add_list")).status_code, 405)


class AnalysisTest(ShelfTestCase):
    def setUp(self):
        super().setUp()
        self.agree()
        self.add_list("Night Retinal", "Aqua, Retinal", step="treatment", routine="pm")
        self.add_list("Glow Toner", "Aqua, Glycolic Acid", step="toner", routine="both")
        self.add_list("Calm Cream", "Aqua, Glycerin, Ceramide NP", step="moisturiser", routine="both")
        self.add_list("Day Shield", "Aqua, Zinc Oxide", step="sunscreen", routine="am")

    def test_the_clash_note_with_its_source_and_provisional_mark(self):
        page = self.client.get(reverse("shelf"))
        self.assertContains(page, 'data-testid="clash-note"', count=1)
        # Written reason (F1 healthcare review M1, 13 Dec 2026): the rule now checks both routines and is titled "in the same routine".
        self.assertContains(page, "A retinoid and an exfoliating acid in the same routine")
        self.assertContains(page, "goodrx.com")
        self.assertContains(page, 'data-testid="provisional"')
        note = re.search(r'data-testid="clash-note".*?</li>', page.content.decode(), re.S).group(0)
        self.assertIn("Night Retinal", note)
        self.assertIn("Glow Toner", note)
        self.assertNotIn("Calm Cream", note)

    def test_the_suggested_order_with_its_source(self):
        html = self.client.get(reverse("shelf")).content.decode()
        morning = re.search(r'data-testid="shelf-order-morning".*?</ol>', html, re.S).group(0)
        night = re.search(r'data-testid="shelf-order-night".*?</ol>', html, re.S).group(0)
        self.assertLess(morning.index("Glow Toner"), morning.index("Calm Cream"))
        self.assertLess(morning.index("Calm Cream"), morning.index("Day Shield"))
        self.assertNotIn("Night Retinal", morning)
        self.assertLess(night.index("Glow Toner"), night.index("Night Retinal"))
        self.assertNotIn("Day Shield", night)
        self.assertIn("clevelandclinic.org", html)

    def test_fewer_actives_names_the_product_in_most_notes(self):
        self.add_list("Second Acid", "Aqua, Salicylic Acid", step="serum", routine="pm")
        page = self.client.get(reverse("shelf"))
        fewer = re.search(r'data-testid="fewer-actives".*?</p>', page.content.decode(), re.S).group(0)
        # Each acid is in three notes (retinoid + acid at night, two acids, three strong actives); the retinoid in two
        # (first draft of this test expected the retinoid: wrong count, the rule is right). Never "stop" (N-15).
        self.assertIn("Glow Toner, Second Acid", fewer)
        self.assertIn("3", fewer)
        self.assertNotIn("Night Retinal", fewer)
        self.assertNotIn("stop", fewer.lower())

    def test_bangla_titles(self):
        self.client.cookies["django_language"] = "bn"
        page = self.client.get(reverse("shelf"))
        # Written reason (F1 healthcare review M1, 13 Dec 2026): the rule now checks both routines and is titled "in the same routine".
        self.assertContains(page, "একই রুটিনে একটি রেটিনয়েড ও একটি এক্সফোলিয়েটিং অ্যাসিড")

    def test_points_need_a_skin_profile(self):
        self.assertContains(self.client.get(reverse("shelf")), 'data-testid="shelf-points-quiz"')

    def test_pregnancy_point_for_the_shelf(self):
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, pregnancy="yes", plain_text_input="")))
        page = self.client.get(reverse("shelf"))
        points = re.search(r'data-testid="shelf-points".*?</section>', page.content.decode(), re.S).group(0)
        self.assertIn("Night Retinal", points)
        self.assertIn("during pregnancy or breastfeeding", points)
        self.assertNotIn("Calm Cream", points)


class ShareTest(ShelfTestCase):
    def setUp(self):
        super().setUp()
        self.agree()
        self.add_list("Night Retinal", "Aqua, Retinal", step="treatment", routine="pm")
        self.add_list("Glow Toner", "Aqua, Glycolic Acid", step="toner", routine="both")

    def turn_on(self):
        page = self.client.post(reverse("shelf_share"), {"action": "on"})
        return re.search(r"/shelf/s/([A-Za-z0-9_-]+)/", page.content.decode()).group(1)

    def test_off_by_default_and_a_guess_is_404(self):
        self.assertNotContains(self.client.get(reverse("shelf")), 'data-testid="share-link"')
        self.assertEqual(self.client.get(reverse("shelf_shared", args=["A" * 24])).status_code, 404)

    def test_the_shared_page_shows_names_order_and_clash_notes_only(self):
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, pregnancy="yes", plain_text_input="")))
        ShelfItem.objects.filter(name="Night Retinal").update(opened_on="2026-11-02")
        token = self.turn_on()
        self.client.logout()
        page = self.client.get(reverse("shelf_shared", args=[token]))
        self.assertEqual(page.status_code, 200)
        html = page.content.decode()
        for shown in ("Night Retinal", "Glow Toner", "A retinoid and an exfoliating acid in the same routine",
                      'data-testid="shelf-order-night"'):
            self.assertIn(shown, html)
        for hidden in ("pregnan", "breastfeeding", "2026-11-02", "2 Nov", self.user.email, "U9101", "acne", "Oily",
                       'data-testid="shelf-points"', "consent"):
            self.assertNotIn(hidden, html)
        self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
        self.assertEqual(page["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("no-store", page["Cache-Control"])
        self.assertEqual(page["Referrer-Policy"], "no-referrer")

    def test_only_a_hash_of_the_link_is_stored(self):
        token = self.turn_on()
        shelf = Shelf.objects.get(user=self.user)
        self.assertTrue(shelf.share_on)
        self.assertEqual(shelf.share_token_hash, hashlib.sha256(token.encode()).hexdigest())
        self.assertGreaterEqual(len(token), 22)

    def test_a_new_link_or_turning_off_revokes(self):
        first = self.turn_on()
        second = self.turn_on()
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[first])).status_code, 404)
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[second])).status_code, 200)
        self.client.post(reverse("shelf_share"), {"action": "off"})
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[second])).status_code, 404)
        self.assertEqual(self.client.get(reverse("shelf_shared_card", args=[second])).status_code, 404)

    def test_the_card(self):
        token = self.turn_on()
        card = self.client.get(reverse("shelf_shared_card", args=[token]))
        self.assertEqual((card.status_code, card["Content-Type"]), (200, "image/png"))
        self.assertTrue(card.content.startswith(b"\x89PNG"))
        self.assertIn("no-store", card["Cache-Control"])

    def test_sharing_needs_consent(self):
        Shelf.objects.filter(user=self.user).update(consent_version="")
        self.client.post(reverse("shelf_share"), {"action": "on"})
        self.assertFalse(Shelf.objects.get(user=self.user).share_on)


class EntryPointsTest(ShelfTestCase):
    def test_the_dashboard_links_to_the_shelf(self):
        self.assertContains(self.client.get(reverse("dashboard")), f'href="{reverse("shelf")}"')

    def test_the_product_page_adds_to_the_shelf(self):
        product = make_product()
        page = self.client.get(reverse("product_check", args=[product.pk]))
        self.assertContains(page, 'data-testid="add-to-shelf"')
        self.assertContains(page, f'name="product" value="{product.pk}"')
        self.client.logout()
        self.assertNotContains(self.client.get(reverse("product_check", args=[product.pk])), 'data-testid="add-to-shelf"')
