"""F2: "I reacted to this", my avoid list (and the checker's "On your avoid list" note) and the patch-test tracker. Written first."""

import datetime
import re

from django.core import mail
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from doctor.tests.helpers import make_user
from shelf.models import MyAvoidListEntry, PatchTest, Shelf, ShelfItem
from shelf.services import MAX_AVOID, SHELF_CONSENT_VERSION, delete_shelf_data
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

from .test_f1_shelf import make_product

AAD_TEST = "https://www.aad.org/public/everyday-care/skin-care-secrets/prevent-skin-problems/test-skin-care-products"


class F2TestCase(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.user = make_user(9401)
        self.client.force_login(self.user)
        self.client.post(reverse("shelf_consent"), {"consent": "yes", "consent_version": SHELF_CONSENT_VERSION})

    def add(self, name, inci, routine="both"):
        self.client.post(reverse("shelf_add_list"), {"name": name, "inci": inci, "step": "moisturiser", "routine": routine})
        return ShelfItem.objects.get(user=self.user, name=name)

    def avoid(self, key):
        return self.client.post(reverse("shelf_avoid_add"), {"key": key})


class ReactionTest(F2TestCase):
    def test_mark_and_unmark(self):
        item = self.add("Cream A", "Aqua, Glycerin, Parfum")
        self.client.post(reverse("shelf_item_reacted", args=[item.pk]), {"reacted": "yes"})
        item.refresh_from_db()
        self.assertTrue(item.reacted)
        self.client.post(reverse("shelf_item_reacted", args=[item.pk]), {"reacted": "no"})
        item.refresh_from_db()
        self.assertFalse(item.reacted)

    def test_shared_ingredients_as_facts_with_the_caveat(self):
        for name, inci in (("Cream A", "Aqua, Glycerin, Parfum, Retinal"), ("Cream B", "Water, Glycerin, Parfum, Niacinamide")):
            self.client.post(reverse("shelf_item_reacted", args=[self.add(name, inci).pk]), {"reacted": "yes"})
        self.add("Cream C", "Aqua, Glycerin, Panthenol")                   # not reacted: never counted
        html = self.client.get(reverse("shelf")).content.decode()
        shared = re.search(r'data-testid="reaction-shared".*?</section>', html, re.S).group(0)
        self.assertIn('data-key="glycerin"', shared)
        self.assertIn('data-key="parfum"', shared)
        for absent in ('data-key="aqua"', 'data-key="retinal"', 'data-key="niacinamide"', 'data-key="panthenol"'):
            self.assertNotIn(absent, shared)
        self.assertIn("may or may not be the cause", shared)
        self.assertIn("patch-test", shared)

    def test_one_reacted_product_lists_no_shared_ingredients(self):
        self.client.post(reverse("shelf_item_reacted", args=[self.add("Cream A", "Aqua, Glycerin").pk]), {"reacted": "yes"})
        page = self.client.get(reverse("shelf"))
        self.assertNotContains(page, 'data-testid="reaction-shared"')
        self.assertContains(page, 'data-testid="reaction-one"')

    def test_another_users_item_is_404(self):
        theirs = ShelfItem.objects.create(user=make_user(9402), name="Theirs", inci_text="Aqua")
        self.assertEqual(self.client.post(reverse("shelf_item_reacted", args=[theirs.pk]), {"reacted": "yes"}).status_code, 404)


class AvoidListTest(F2TestCase):
    def test_add_once_and_remove(self):
        self.avoid("parfum")
        self.avoid("parfum")
        entry = MyAvoidListEntry.objects.get(user=self.user)
        self.assertEqual(entry.ingredient_key, "parfum")
        self.assertContains(self.client.get(reverse("shelf")), 'data-testid="avoid-entry"')
        self.client.post(reverse("shelf_avoid_remove", args=[entry.pk]))
        self.assertFalse(MyAvoidListEntry.objects.exists())

    def test_only_known_ingredients(self):
        for key in ("zzz-not-an-ingredient", "", "a" * 200):
            self.avoid(key)
        self.assertFalse(MyAvoidListEntry.objects.exists())

    def test_needs_consent_and_a_limit(self):
        Shelf.objects.filter(user=self.user).update(consent_version="")
        self.avoid("parfum")
        self.assertFalse(MyAvoidListEntry.objects.exists())
        Shelf.objects.filter(user=self.user).update(consent_version=SHELF_CONSENT_VERSION)
        MyAvoidListEntry.objects.bulk_create([MyAvoidListEntry(user=self.user, ingredient_key=f"k{n}") for n in range(MAX_AVOID)])
        self.avoid("parfum")
        self.assertFalse(MyAvoidListEntry.objects.filter(ingredient_key="parfum").exists())

    def test_another_users_entry_is_404(self):
        theirs = MyAvoidListEntry.objects.create(user=make_user(9403), ingredient_key="parfum")
        self.assertEqual(self.client.post(reverse("shelf_avoid_remove", args=[theirs.pk])).status_code, 404)

    def test_the_ingredient_page_offers_it(self):
        self.assertContains(self.client.get(reverse("ingredient_detail", args=["parfum"])), 'data-testid="add-to-avoid"')
        self.client.logout()
        self.assertNotContains(self.client.get(reverse("ingredient_detail", args=["parfum"])), 'data-testid="add-to-avoid"')


class CheckerNoteTest(F2TestCase):
    def paste(self, inci, **extra):
        return self.client.post(reverse("ingredient_paste"), dict({"inci": inci}, **extra))

    def test_a_note_without_a_skin_profile(self):
        self.avoid("parfum")
        page = self.paste("Aqua, Glycerin, Parfum")
        self.assertContains(page, 'data-testid="my-avoid-note"')
        self.assertContains(page, "On your avoid list:")
        api = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Glycerin, Parfum"}, content_type="application/json")
        self.assertEqual(api.json()["my_avoid"]["keys"], ["parfum"])

    def test_inside_the_personal_verdict_with_a_skin_profile(self):
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        before = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Glycerin, Panthenol"},
                                  content_type="application/json").json()["personal"]
        self.assertEqual(before["verdict"], "good_fit")
        self.avoid("panthenol")
        after = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Glycerin, Panthenol"},
                                 content_type="application/json").json()["personal"]
        self.assertEqual(after["verdict"], "use_with_care")
        self.assertIn("my_avoid", [r["code"] for r in after["reasons"]])
        page = self.paste("Aqua, Glycerin, Panthenol")
        self.assertNotContains(page, 'data-testid="my-avoid-note"')             # once, inside the verdict
        # SC-1 (13 Dec 2026), written reason: the answer card on top repeats the verdict's reasons as its "Why", so the line now
        # shows twice (card + verdict details). Still never as the separate note (asserted above).
        self.assertContains(page, "On your avoid list:", count=2)

    def test_a_family_matches(self):
        self.avoid("retinol")
        self.assertContains(self.paste("Aqua, Retinal"), 'data-testid="my-avoid-note"')

    def test_the_catalogue_product_page(self):
        self.avoid("parfum")
        product = make_product(inci_raw="Aqua, Parfum")
        self.assertContains(self.client.get(reverse("product_check", args=[product.pk])), 'data-testid="my-avoid-note"')
        self.assertEqual(self.client.get(f"/api/v1/products/{product.pk}/check/").json()["my_avoid"]["keys"], ["parfum"])

    def test_not_for_others_a_stale_consent_or_a_baby_paste(self):
        self.avoid("parfum")
        # SC-3 (owner rule N-22, Sprint 13) reverses F2's "not on a baby paste": the owner's own list always shows, as
        # "(your own list)", and never changes the baby result (skin/tests/test_sc3.py BabyAvoidListTest).
        self.assertContains(self.paste("Aqua, Parfum", for_baby="yes"), "(your own list)")
        Shelf.objects.filter(user=self.user).update(consent_version="2026-12-1s")
        self.assertNotContains(self.paste("Aqua, Parfum"), 'data-testid="my-avoid-note"')
        self.client.logout()
        self.assertNotContains(self.paste("Aqua, Parfum"), 'data-testid="my-avoid-note"')
        self.client.force_login(make_user(9404))
        self.assertNotContains(self.paste("Aqua, Parfum"), 'data-testid="my-avoid-note"')


class PatchTestTest(F2TestCase):
    def setUp(self):
        super().setUp()
        self.item = self.add("New Serum", "Aqua, Niacinamide")

    def patch(self, action):
        return self.client.post(reverse("shelf_patch", args=[self.item.pk]), {"action": action})

    def test_start_shows_day_one_of_seven_with_the_source(self):
        self.patch("start")
        self.assertEqual(PatchTest.objects.get(item=self.item).started_on, timezone.localdate())
        page = self.client.get(reverse("shelf"))
        self.assertContains(page, "Day 1 of 7")
        self.assertContains(page, AAD_TEST)
        self.assertEqual(len(mail.outbox), 0)                                    # no reminders

    def test_days_count_and_end(self):
        self.patch("start")
        PatchTest.objects.filter(item=self.item).update(started_on=timezone.localdate() - datetime.timedelta(days=3))
        self.assertContains(self.client.get(reverse("shelf")), "Day 4 of 7")
        PatchTest.objects.filter(item=self.item).update(started_on=timezone.localdate() - datetime.timedelta(days=9))
        page = self.client.get(reverse("shelf"))
        self.assertNotContains(page, "of 7")
        self.assertContains(page, 'data-testid="patch-done"')

    def test_outcomes(self):
        self.patch("start")
        # Written reason (F1/F2 healthcare review L2): "No reaction" counts only once the 7 days are done, so the test starts 6
        # days back; before that "fine" is refused (test_review_f1f2.PatchStateTest).
        PatchTest.objects.filter(item=self.item).update(started_on=timezone.localdate() - datetime.timedelta(days=6))
        self.patch("fine")
        self.assertEqual(PatchTest.objects.get(item=self.item).outcome, "fine")
        self.patch("reacted")
        self.item.refresh_from_db()
        self.assertTrue(self.item.reacted)
        self.patch("clear")
        self.assertFalse(PatchTest.objects.exists())

    def test_a_second_start_does_not_restart(self):
        self.patch("start")
        PatchTest.objects.filter(item=self.item).update(started_on=timezone.localdate() - datetime.timedelta(days=2))
        self.patch("start")
        self.assertEqual(PatchTest.objects.get(item=self.item).started_on, timezone.localdate() - datetime.timedelta(days=2))

    def test_another_users_item_is_404(self):
        theirs = ShelfItem.objects.create(user=make_user(9405), name="Theirs", inci_text="Aqua")
        self.assertEqual(self.client.post(reverse("shelf_patch", args=[theirs.pk]), {"action": "start"}).status_code, 404)


class F2PrivacyTest(F2TestCase):
    def test_every_delete_path_removes_it(self):
        item = self.add("Cream A", "Aqua, Parfum")
        self.client.post(reverse("shelf_item_reacted", args=[item.pk]), {"reacted": "yes"})
        self.avoid("parfum")
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "start"})
        self.assertEqual(delete_shelf_data(self.user), 4)                      # item, avoid entry, patch test, shelf row
        self.assertFalse(MyAvoidListEntry.objects.exists() or PatchTest.objects.exists())

    def test_account_deletion_cascades(self):
        self.avoid("parfum")
        self.client.post(reverse("shelf_patch", args=[self.add("Cream A", "Aqua").pk]), {"action": "start"})
        self.user.delete()
        self.assertFalse(MyAvoidListEntry.objects.exists() or PatchTest.objects.exists())

    def test_the_shared_page_shows_none_of_it(self):
        item = self.add("Cream A", "Aqua, Glycerin, Parfum")
        self.client.post(reverse("shelf_item_reacted", args=[item.pk]), {"reacted": "yes"})
        self.avoid("parfum")
        self.client.post(reverse("shelf_patch", args=[item.pk]), {"action": "start"})
        page = self.client.post(reverse("shelf_share"), {"action": "on"})
        token = re.search(r"/shelf/s/([A-Za-z0-9_-]+)/", page.content.decode()).group(1)
        html = self.client.get(reverse("shelf_shared", args=[token])).content.decode()
        for hidden in ("reacted", "avoid", "Day 1", "patch", "On your avoid list"):
            self.assertNotIn(hidden, html)
