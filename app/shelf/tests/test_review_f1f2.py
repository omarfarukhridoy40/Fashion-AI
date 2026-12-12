"""
F1 + F2 review findings (security, Django and healthcare reviews, 13 Dec 2026). Written before the fixes; each test names the
finding it pins.
"""

import datetime
import re
from unittest import mock

from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from doctor.tests.helpers import make_user
from shelf import rules
from shelf.models import PatchTest, Shelf, ShelfItem
from shelf.services import CATEGORY_STEPS, SHELF_CONSENT_VERSION
from skin.tests.helpers import SeededTestCase

RULES = [
    {"code": "retinoid_acid_evening", "group_a": "retinoid", "group_b": "exfoliating_acid", "min_products": 2, "when": "same_routine"},
    {"code": "acids_routine", "group_a": "exfoliating_acid", "group_b": "", "min_products": 2, "when": "same_routine"},
]


class ReviewTestCase(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.user = make_user(9501)
        self.client.force_login(self.user)
        self.client.post(reverse("shelf_consent"), {"consent": "yes", "consent_version": SHELF_CONSENT_VERSION})

    def add(self, name, inci, routine="both", step="moisturiser"):
        self.client.post(reverse("shelf_add_list"), {"name": name, "inci": inci, "step": step, "routine": routine})
        return ShelfItem.objects.get(user=self.user, name=name)

    def page(self):
        return self.client.get(reverse("shelf")).content.decode()

    def share(self):
        html = self.client.post(reverse("shelf_share"), {"action": "on"}).content.decode()
        return re.search(r"/shelf/s/([A-Za-z0-9_-]+)/", html).group(1)


class SharedLinkLifetimeTest(ReviewTestCase):
    """Security L3, Django M2 and L7: a share link stops with the consent it was made under, and with the account."""

    def test_link_stops_when_the_consent_text_changes(self):
        self.add("Cream A", "Aqua, Glycerin")
        token = self.share()
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[token])).status_code, 200)
        Shelf.objects.filter(user=self.user).update(consent_version="2000-01-01s")
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[token])).status_code, 404)
        self.assertEqual(self.client.get(reverse("shelf_shared_card", args=[token])).status_code, 404)

    def test_link_stops_for_an_inactive_account(self):
        token = self.share()
        type(self.user).objects.filter(pk=self.user.pk).update(is_active=False)
        self.assertEqual(self.client.get(reverse("shelf_shared", args=[token])).status_code, 404)

    def test_too_many_views_answer_429_with_retry_after(self):
        token = self.share()
        with mock.patch("shelf.views.SHARED_VIEWS_PER_HOUR", 1):
            self.assertEqual(self.client.get(reverse("shelf_shared", args=[token])).status_code, 200)
            limited = self.client.get(reverse("shelf_shared", args=[token]))
        self.assertEqual(limited.status_code, 429)
        self.assertEqual(limited["Retry-After"], "3600")

    def test_a_hostile_name_is_escaped_on_the_shared_page(self):
        self.add("<script>alert(1)</script>", "Aqua, Glycerin")
        html = self.client.get(reverse("shelf_shared", args=[self.share()])).content.decode()
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)


class InputTest(ReviewTestCase):
    def test_a_nul_in_a_name_or_list_is_not_a_server_error(self):
        """Security L1: Postgres refuses NUL in text; the shelf strips control characters first."""
        response = self.client.post(reverse("shelf_add_list"), {"name": "Cream\x00 A", "inci": "Aqua,\x00 Glycerin", "step": "serum",
                                                                "routine": "both"})
        self.assertEqual(response.status_code, 302)
        item = ShelfItem.objects.get(user=self.user)
        self.assertEqual(item.name, "Cream A")
        self.assertNotIn("\x00", item.inci_text)

    def test_next_off_site_goes_back_to_the_shelf(self):
        response = self.client.post(reverse("shelf_avoid_add"), {"key": "parfum", "next": "//evil.example/x"})
        self.assertEqual(response["Location"], reverse("shelf"))

    def test_soap_is_a_cleanser(self):
        """Healthcare M7: a soap is washed off first, never placed after the moisturiser."""
        self.assertEqual(CATEGORY_STEPS.get("soap"), "cleanser")


class PatchStateTest(ReviewTestCase):
    def test_reacted_without_a_patch_test_changes_nothing(self):
        """Security I1."""
        item = self.add("Cream A", "Aqua, Glycerin")
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "reacted"})
        item.refresh_from_db()
        self.assertFalse(item.reacted)

    def test_no_reaction_only_from_the_last_day(self):
        """Healthcare L2: "No reaction" means the whole test was done."""
        item = self.add("Cream A", "Aqua, Glycerin")
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "start"})
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "fine"})
        self.assertEqual(PatchTest.objects.get(item=item).outcome, "")
        self.assertNotIn('value="fine"', self.page())
        PatchTest.objects.filter(item=item).update(started_on=timezone.localdate() - datetime.timedelta(days=6))
        self.assertIn('value="fine"', self.page())
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "fine"})
        self.assertEqual(PatchTest.objects.get(item=item).outcome, "fine")

    def test_how_to_shows_before_a_test_starts_and_does_not_command(self):
        self.add("Cream A", "Aqua, Glycerin")
        html = self.page()
        self.assertIn('data-testid="patch-howto"', html)
        self.assertNotIn("don&#x27;t use the product again", html)
        self.assertIn("the AAD advises not using the product again", html)


class SafetyLineTest(ReviewTestCase):
    """Healthcare H1: a banned or medicine-level product on the shelf shows its safety label, and no patch test is offered."""

    def test_a_mercury_list_shows_its_safety_label(self):
        item = self.add("Night cream", "Aqua, Mercury")
        html = self.page()
        block = re.search(r'data-testid="shelf-item".*?Night cream.*?</li>', html, re.S).group(0)
        self.assertIn('data-testid="item-safety"', block)
        self.assertNotIn('value="start"', block)
        self.assertEqual(self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "start"}).status_code, 302)
        self.assertFalse(PatchTest.objects.filter(item=item).exists())

    def test_a_plain_cream_has_no_safety_line(self):
        self.add("Cream A", "Aqua, Glycerin")
        self.assertNotIn('data-testid="item-safety"', self.page())


class UncheckedTest(ReviewTestCase):
    """Healthcare M10: products we could not check are named; "No clashes" says it covers only the checked ones."""

    def test_unrecognised_list_is_named(self):
        self.add("Mystery cream", "Zzqx Foo, Blorp Bar")
        html = self.page()
        self.assertIn('data-testid="unchecked"', html)
        self.assertIn("Mystery cream", re.search(r'data-testid="unchecked".*?</p>', html, re.S).group(0))
        self.assertIn("No clashes found among the products we could check.", html)

    def test_shared_page_says_the_same(self):
        self.add("Mystery cream", "Zzqx Foo, Blorp Bar")
        html = self.client.get(reverse("shelf_shared", args=[self.share()])).content.decode()
        self.assertIn("No clashes found among the products we could check.", html)


class AvoidOnShelfTest(ReviewTestCase):
    def test_a_shelf_product_with_an_avoided_ingredient_is_marked(self):
        """Healthcare M11."""
        self.add("Cream A", "Aqua, Glycerin, Parfum")
        self.client.post(reverse("shelf_avoid_add"), {"key": "parfum"})
        block = re.search(r'data-testid="shelf-item".*?</li>', self.page(), re.S).group(0)
        self.assertIn('data-testid="item-avoid"', block)


class RulesReviewTest(SeededTestCase):
    def test_retinoid_and_acid_in_the_morning_is_a_note(self):
        """Healthcare M1: the checker checks morning and night; so does the shelf."""
        items = [{"id": 1, "routine": "am", "groups": ["retinoid"]}, {"id": 2, "routine": "am", "groups": ["exfoliating_acid"]}]
        notes = rules.clash_notes(items, RULES)
        self.assertEqual([(n["code"], n["slots"]) for n in notes], [("retinoid_acid_evening", ["morning"])])

    def test_the_seeded_rule_checks_both_routines(self):
        """Healthcare M1: the seeded retinoid + acid rule is a same-routine rule."""
        from skin.db_access import get_clash_rules
        rule = next(r for r in get_clash_rules() if r["code"] == "retinoid_acid_evening")
        self.assertEqual(rule["when"], "same_routine")
        self.assertNotIn("Many dermatologists", rule["text"])

    def test_fewer_actives_counts_rules_not_slots(self):
        """Healthcare L6: one rule met in the morning and at night with different partners is one rule for the product."""
        notes = [{"code": "acids_routine", "slots": ["morning"], "item_ids": [1, 2]},
                 {"code": "acids_routine", "slots": ["night"], "item_ids": [1, 3]}]
        self.assertIsNone(rules.fewer_actives(notes))

    def test_a_retinoid_is_left_out_of_the_morning_order(self):
        """Healthcare M8: the cited order puts the retinoid at night."""
        items = [{"id": 1, "routine": "both", "step": "serum", "groups": ["retinoid"]},
                 {"id": 2, "routine": "both", "step": "moisturiser", "groups": []}]
        order = rules.suggested_order(items)
        self.assertEqual(order["morning"], [2])
        self.assertEqual(order["night"], [1, 2])
        self.assertEqual(order["retinoid_moved"], [1])

    def test_other_is_not_placed(self):
        """Healthcare M7: "other" has no sourced place; it is listed apart."""
        items = [{"id": 1, "routine": "both", "step": "other", "groups": []},
                 {"id": 2, "routine": "both", "step": "moisturiser", "groups": []}]
        order = rules.suggested_order(items)
        self.assertEqual(order["morning"], [2])
        self.assertEqual(order["unplaced"], [1])
