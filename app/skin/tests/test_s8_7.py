"""
S8-7 (owner decisions 7 and 8): anonymise instead of delete.

When a skin profile goes (delete-my-data, account deletion, the 90-day purge of
logged-out answers), a copy of its structured answers and results stays, with
no identity: no user or session link, no name, email or phone, no free text, no
photo, and the date only. Only rows whose consent named this keeping are copied:
earlier consent said "deleted", so those rows are still deleted.
"""

from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import models
from django.test import Client, SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from skin import anonymise
from skin.models import AnonymisedSkinResult, UserSkinProfile
from skin.views import CONSENT_VERSION

from .helpers import SeededTestCase

FREE_TEXT = "My name is Rahima Akter, 01711223344, my mole near the lip bleeds"
RAW = {
    "concerns": ["acne", "dark_spots"], "age_group": ["25_34"], "pregnancy": ["no"], "after_hours": ["oily"],
    "plain_text_input": [FREE_TEXT], "csrfmiddlewaretoken": ["abc123secret"], "email": ["rahima@example.com"],
    "skin_goals": ["even_tone"], "camera_oiliness": ["mild"], "reaction": ["sometimes <b>sting</b>"],
}


def make_user(email="rahima@example.com"):
    return get_user_model().objects.create_user(first_name="Rahima", last_name="Akter", email=email,
                                                username=email.split("@")[0], password="pw-Long-enough-1",
                                                phone_number="01711223344")


def make_profile(user=None, session="sess-key-123", consent=CONSENT_VERSION, days_old=0):
    profile = UserSkinProfile.objects.create(
        linked_user=user, session_key=session, skin_type="Oily", skin_states="Reactive", top_concerns="acne,dark_spots",
        primary_concern="acne", raw_input=RAW, questionnaire_version="2026-12", red_flag=True,
        consent_version=consent, consent_given_at=timezone.now() if consent else None)
    if days_old:
        UserSkinProfile.objects.filter(pk=profile.pk).update(updated_at=timezone.now() - timedelta(days=days_old),
                                                             created_at=timezone.now() - timedelta(days=days_old))
    return profile


class AnonymiseRulesTest(SimpleTestCase):
    def test_s8_7_only_known_structured_answers_are_kept(self):
        kept = anonymise.structured_answers(RAW)
        self.assertEqual(kept["concerns"], ["acne", "dark_spots"])
        self.assertEqual(kept["camera_oiliness"], ["mild"])
        for gone in ("plain_text_input", "csrfmiddlewaretoken", "email"):
            self.assertNotIn(gone, kept)
        self.assertNotIn("reaction", kept)      # a value that isn't a plain answer key is dropped, not cleaned

    def test_s8_7_free_text_in_a_choice_field_is_not_kept(self):
        # Security review M1: a crafted post can put a name or phone number into a choice field.
        allowed = anonymise.allowed_choices({"age_group": ("teen", "adult_20_27")}, ("acne",), ("even_tone",), ("mild",), ("tan",))
        kept = anonymise.structured_answers({"concerns": ["acne", "rahim_01712345678"], "age_group": ["teen"],
                                             "skin_goals": ["even_tone", "even_tone"], "pores": ["visible"]}, allowed)
        self.assertEqual(kept, {"concerns": ["acne"], "age_group": ["teen"], "skin_goals": ["even_tone"]})

    def test_s8_7_the_model_holds_no_identity_and_no_time(self):
        fields = AnonymisedSkinResult._meta.get_fields()
        self.assertFalse([f.name for f in fields if f.is_relation])
        self.assertFalse([f.name for f in fields if isinstance(f, models.DateTimeField)])
        names = {f.name for f in fields}
        for banned in ("session_key", "linked_user", "email", "name", "phone", "plain_text_input", "photo", "created_at"):
            self.assertNotIn(banned, names)
        self.assertIsInstance(AnonymisedSkinResult._meta.pk, models.UUIDField)    # no running number to line up with deletions

    def test_s8_7_the_consent_text_names_the_keeping(self):
        self.assertIn(CONSENT_VERSION, anonymise.KEEP_CONSENT_VERSIONS)


class AnonymiseFlowTest(SeededTestCase):
    def assert_cannot_link(self, row, user=None):
        values = " ".join(str(getattr(row, f.attname)) for f in row._meta.concrete_fields)
        for secret in ("Rahima", "Akter", "rahima", "01711223344", "sess-key-123", "abc123secret", "bleeds"):
            self.assertNotIn(secret, values)
        if user is not None:
            self.assertNotIn(f"'{user.pk}'", values)

    def test_s8_7_delete_my_data_keeps_an_anonymised_copy(self):
        user = make_user()
        profile = make_profile(user=user)
        client = Client()
        client.force_login(user)
        client.post(reverse("delete_my_data"))
        self.assertFalse(UserSkinProfile.objects.filter(pk=profile.pk).exists())
        row = AnonymisedSkinResult.objects.get()
        self.assertEqual(row.skin_type, "Oily")
        self.assertEqual(row.top_concerns, "acne,dark_spots")
        self.assertTrue(row.red_flag)
        self.assertEqual(row.day, profile.created_at.date().replace(day=1))     # IC-0b: month only
        self.assertEqual(row.answers["concerns"], ["acne"])      # dark_spots isn't a questionnaire choice: dropped
        self.assertEqual(row.answers["camera_oiliness"], ["mild"])
        self.assert_cannot_link(row, user)

    def test_s8_7_the_api_delete_keeps_an_anonymised_copy(self):
        user = make_user()
        make_profile(user=user)
        client = Client()
        client.force_login(user)
        response = client.delete("/api/v1/me/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(AnonymisedSkinResult.objects.count(), 1)

    def test_s8_7_account_deletion_keeps_an_anonymised_copy(self):
        user = make_user()
        make_profile(user=user)
        user.delete()
        self.assertFalse(UserSkinProfile.objects.exists())
        self.assert_cannot_link(AnonymisedSkinResult.objects.get())

    def test_s8_7_old_consent_is_still_deleted_without_a_copy(self):
        user = make_user()
        make_profile(user=user, consent="2026-12-2")
        make_profile(user=user, consent="")
        user.delete()
        self.assertFalse(AnonymisedSkinResult.objects.exists())

    def test_s8_7_the_90_day_purge_anonymises(self):
        kept = make_profile(days_old=91)
        no_consent = make_profile(session="other", consent="2026-12-2", days_old=91)
        fresh = make_profile(session="fresh", days_old=10)
        out = StringIO()
        call_command("purge_anonymous_profiles", stdout=out)
        self.assertFalse(UserSkinProfile.objects.filter(pk__in=[kept.pk, no_consent.pk]).exists())
        self.assertTrue(UserSkinProfile.objects.filter(pk=fresh.pk).exists())
        self.assertEqual(AnonymisedSkinResult.objects.count(), 1)
        self.assertIn("1 kept as anonymised answers", out.getvalue())
        self.assert_cannot_link(AnonymisedSkinResult.objects.get())

    def test_s8_7_the_payment_record_keeps_dates_only(self):
        from doctor.models import UsedTxid

        for name in ("submitted_at", "confirmed_at", "recorded_at"):
            field = UsedTxid._meta.get_field(name)
            self.assertIsInstance(field, models.DateField)
            self.assertNotIsInstance(field, models.DateTimeField)

    def test_s8_7_the_questionnaire_shows_the_new_consent(self):
        response = Client().get(reverse("skin_form"))
        self.assertContains(response, "including pregnancy and age group")
