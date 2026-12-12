"""
IC-0b (owner decision, 11 December 2026): an anonymised result keeps the month the answers were given, not the
day. Stored as the first day of that month in the `day` column; switching back is one line in skin.anonymise.
"""

import importlib
from datetime import date, datetime, timezone as dt_timezone
from types import SimpleNamespace

from django.apps import apps as django_apps
from django.test import Client, SimpleTestCase
from django.urls import reverse

from skin import anonymise
from skin.models import AnonymisedSkinResult

from .helpers import SeededTestCase
from .test_s8_7 import make_profile, make_user


def _profile(created):
    return SimpleNamespace(created_at=created, questionnaire_version="2026-12", raw_input={}, skin_type="Oily",
                           skin_states="", top_concerns="", primary_concern="", conflict_detected=False,
                           is_phased=False, phased_reason="", red_flag=False, consent_version="2026-12-3")


class MonthOnlyRuleTest(SimpleTestCase):
    def test_ic0b_the_copy_keeps_the_first_day_of_the_month(self):
        fields = anonymise.anonymised_fields(_profile(datetime(2026, 12, 23, 18, 5, tzinfo=dt_timezone.utc)))
        self.assertEqual(fields["day"], date(2026, 12, 1))

    def test_ic0b_no_date_stays_empty(self):
        self.assertIsNone(anonymise.anonymised_fields(_profile(None))["day"])

    def test_ic0b_the_precision_is_month(self):
        self.assertEqual(anonymise.DATE_PRECISION, "month")
        self.assertEqual(anonymise.anonymised_date(date(2027, 3, 31)), date(2027, 3, 1))


class MonthOnlyStoredTest(SeededTestCase):
    def test_ic0b_delete_my_data_stores_the_month(self):
        user = make_user()
        profile = make_profile(user=user)
        client = Client()
        client.force_login(user)
        client.post(reverse("delete_my_data"))
        row = AnonymisedSkinResult.objects.get()
        self.assertEqual(row.day, profile.created_at.date().replace(day=1))

    def test_ic0b_the_data_migration_rounds_existing_rows_down_to_the_month(self):
        AnonymisedSkinResult.objects.create(day=date(2026, 11, 17), skin_type="Dry")
        AnonymisedSkinResult.objects.create(day=None, skin_type="Oily")
        migration = importlib.import_module("skin.migrations.0024_ic0b_anonymised_month")
        migration.round_to_month(django_apps, None)
        self.assertEqual(AnonymisedSkinResult.objects.get(skin_type="Dry").day, date(2026, 11, 1))
        self.assertIsNone(AnonymisedSkinResult.objects.get(skin_type="Oily").day)
