"""F1: My Shelf is health data: every delete path removes it, and it is never copied into an anonymised table. Written first."""

import re
from pathlib import Path

from django.conf import settings
from django.urls import reverse

from doctor.tests.helpers import make_user
from shelf.models import Shelf, ShelfItem
from shelf.services import SHELF_CONSENT_VERSION
from skin.tests.helpers import SeededTestCase

APP = Path(settings.BASE_DIR)


class DeleteTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user(9201)
        self.client.force_login(self.user)
        self.client.post(reverse("shelf_consent"), {"consent": "yes", "consent_version": SHELF_CONSENT_VERSION})
        self.client.post(reverse("shelf_add_list"), {"name": "My serum", "inci": "Aqua, Retinal", "step": "serum", "routine": "pm"})
        self.assertEqual(ShelfItem.objects.filter(user=self.user).count(), 1)
        self.other = make_user(9202)
        ShelfItem.objects.create(user=self.other, name="Not mine", inci_text="Aqua")

    def assert_gone(self):
        self.assertFalse(ShelfItem.objects.filter(user=self.user).exists())
        self.assertFalse(Shelf.objects.filter(user=self.user).exists())
        self.assertTrue(ShelfItem.objects.filter(user=self.other).exists())

    def test_delete_my_data_without_a_skin_profile(self):
        self.client.post(reverse("delete_my_data"))
        self.assert_gone()

    def test_the_shelf_page_delete(self):
        self.client.post(reverse("shelf_delete"))
        self.assert_gone()

    def test_the_api_delete(self):
        from rest_framework.authtoken.models import Token
        token = Token.objects.create(user=self.user)
        self.client.logout()
        answer = self.client.delete("/api/v1/me/profile/", HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(answer.status_code, 200)
        self.assertEqual(answer.json()["shelf_deleted"], 2)                  # the item and the shelf row
        self.assert_gone()

    def test_account_deletion(self):
        self.user.delete()
        self.assertFalse(ShelfItem.objects.filter(name="My serum").exists())
        self.assertEqual(Shelf.objects.count(), 0)


class NoAnonymisedCopyTest(SeededTestCase):
    def test_the_anonymiser_and_its_signals_never_name_the_shelf(self):
        self.assertNotRegex((APP / "skin" / "anonymise.py").read_text(encoding="utf-8"), re.compile(r"shelf|reacted|avoid_list", re.I))
        # skin/apps.py connects the copy-on-delete signals: no shelf model may be among their senders.
        self.assertNotRegex((APP / "skin" / "apps.py").read_text(encoding="utf-8"), r"ShelfItem|\"Shelf\"|shelf\.|MyAvoidList|PatchTest")

    def test_no_shelf_signal_handlers(self):
        for path in (APP / "shelf").rglob("*.py"):
            if "tests" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("post_delete", text, path)
            self.assertNotIn("pre_delete", text, path)
            self.assertNotRegex(text, r"Anonymised(SkinResult|CameraScan)|anonymise import|import anonymise", path)
