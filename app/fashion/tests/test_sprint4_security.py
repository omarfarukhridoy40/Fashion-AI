"""Sprint 4 security review follow-up: H1 (delete-my-data covers fashion data), L1 (palette hex validated), L2 (first consent time kept)."""

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from fashion.models import FashionProfile, PaletteColour, SuitDesign
from fashion.tests.test_sprint4_acceptance import PROFILE, SUIT, _user
from skin.models import UserSkinProfile


class DeleteMyDataTest(TestCase):
    def setUp(self):
        self.user, self.other = _user(201), _user(202)
        for user in (self.other, self.user):
            self.client.force_login(user)
            self.client.put(reverse("api_fashion_profile"), PROFILE, content_type="application/json")
            self.client.put(reverse("api_fashion_suit"), SUIT, content_type="application/json")
        UserSkinProfile.objects.create(skin_type="Oily", session_key="s201", linked_user=self.user)

    def assertFashionGone(self):
        self.assertFalse(FashionProfile.objects.filter(user=self.user).exists())
        self.assertFalse(SuitDesign.objects.filter(user=self.user).exists())
        self.assertTrue(FashionProfile.objects.filter(user=self.other).exists())
        self.assertTrue(SuitDesign.objects.filter(user=self.other).exists())

    def test_dashboard_delete_covers_fashion_data(self):
        self.client.post(reverse("delete_my_data"))
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=self.user).exists())
        self.assertFashionGone()

    def test_api_delete_covers_fashion_data(self):
        body = self.client.delete(reverse("api_me_profile")).json()
        self.assertEqual((body["deleted"], body["fashion_deleted"]), (1, 2))
        self.assertFashionGone()

    def test_fashion_only_delete_on_the_web(self):
        self.assertEqual(self.client.get(reverse("fashion_profile_delete")).status_code, 405)
        response = self.client.post(reverse("fashion_profile_delete"))
        self.assertRedirects(response, reverse("fashion_home"), fetch_redirect_response=False)
        self.assertFashionGone()
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=self.user).exists())   # skin data is a separate choice

    def test_fashion_only_delete_via_the_api(self):
        self.assertEqual(self.client.delete(reverse("api_fashion_profile")).json(), {"deleted": 2})
        self.assertFashionGone()
        self.assertEqual(self.client.get(reverse("api_fashion_profile")).status_code, 404)

    def test_delete_needs_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.post(reverse("fashion_profile_delete")).status_code, 302)
        self.assertIn(self.client.delete(reverse("api_fashion_profile")).status_code, (401, 403))
        self.assertTrue(FashionProfile.objects.filter(user=self.user).exists())

    def test_profile_page_offers_the_delete(self):
        self.assertContains(self.client.get(reverse("fashion_profile_result")), reverse("fashion_profile_delete"))


class ConsentAndHexTest(TestCase):
    def test_editing_keeps_the_first_consent_time(self):
        self.client.force_login(_user(203))
        self.client.put(reverse("api_fashion_profile"), PROFILE, content_type="application/json")
        first = FashionProfile.objects.get().consent_at
        self.client.put(reverse("api_fashion_profile"), dict(PROFILE, budget="premium"), content_type="application/json")
        self.assertEqual(FashionProfile.objects.get().consent_at, first)

    def test_palette_hex_is_validated(self):
        colour = PaletteColour.objects.first()
        colour.hex = '#fff" onload="x'[:7]
        with self.assertRaises(ValidationError):
            colour.full_clean()
