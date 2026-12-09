"""
Follow-up 5: UserSkinProfile stops overloading conflict_detected.
- is_phased / phased_reason record the plan mode (E-6 triggers).
- conflict_detected means only "a conflicting concern pair" (the engine's own key).
- questionnaire_version is "2026-12" for new rows (SA-3 / RS-11 form).
- Migration 0008 backfills is_phased from conflict_detected on old rows.
"""

from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from skin.models import UserSkinProfile
from skin.views import QUESTIONNAIRE_VERSION

from .helpers import SeededTestCase, with_consent

BASE = dict(after_wash="oily", after_hours="very_oily", pores="visible", flaky="no", reaction="fine",
            age_group="adult_20_27", experience="basic", sun_exposure="medium_sun", confirmed="true")
# Dry, burning, dryness only: Sensitized (phased) with no acne/pigmentation to pair with sensitivity.
BARRIER = dict(BASE, after_wash="tight", after_hours="dry", pores="not_visible", flaky="yes_often",
               reaction="burning", concerns=["dryness"])
PAIR = dict(BASE, concerns=["acne", "sensitivity"])                     # conflicting concern pair
STANDARD = dict(BASE, concerns=["excess_oil"])


class PersistedPhasedFieldsTest(SeededTestCase):
    def _save(self, data):
        Client().post(reverse("confirm_result"), with_consent(data))
        return UserSkinProfile.objects.latest("id")

    def test_barrier_state_is_phased_without_a_pair_conflict(self):
        profile = self._save(BARRIER)
        self.assertTrue(profile.is_phased)
        self.assertEqual(profile.phased_reason, "barrier_state")
        self.assertFalse(profile.conflict_detected)
        self.assertEqual(profile.questionnaire_version, QUESTIONNAIRE_VERSION)
        self.assertEqual(QUESTIONNAIRE_VERSION, "2026-12")

    def test_concern_pair_sets_conflict_detected(self):
        profile = self._save(PAIR)
        self.assertTrue(profile.is_phased)
        self.assertTrue(profile.conflict_detected)

    def test_standard_plan_is_not_phased(self):
        profile = self._save(STANDARD)
        self.assertFalse(profile.is_phased)
        self.assertEqual(profile.phased_reason, "")
        self.assertFalse(profile.conflict_detected)


class DashboardUsesIsPhasedTest(SeededTestCase):
    def _dashboard(self, **fields):
        user = get_user_model().objects.create_user(
            first_name="T", last_name="U", email="t@example.test", username="tu", phone_number="01700000000", password="pw-test-1")
        # S-11: a profile without consent is hidden on the dashboard, so these rows carry consent.
        UserSkinProfile.objects.create(linked_user=user, skin_type="Oily", consent_version="test", consent_given_at=timezone.now(), **fields)
        client = Client()
        client.force_login(user)
        return client.get(reverse("dashboard")).content.decode()

    def test_line_follows_is_phased(self):
        self.assertIn("phased, barrier-first approach", self._dashboard(is_phased=True, conflict_detected=False))

    def test_pair_flag_alone_no_longer_drives_the_line(self):
        self.assertNotIn("phased, barrier-first approach", self._dashboard(is_phased=False, conflict_detected=True))


class BackfillTest(TransactionTestCase):
    """Runs the real 0007 -> 0008 migration on historical models (committed rows: Postgres
    refuses ALTER TABLE while a test transaction has pending FK trigger events)."""

    def test_old_rows_take_is_phased_from_conflict_detected(self):
        executor = MigrationExecutor(connection)
        leaves = executor.loader.graph.leaf_nodes()
        before = [("skin", "0007_whole_word_keywords")]
        after = [("skin", "0008_userskinprofile_is_phased")]
        try:
            executor.migrate(before)
            old_model = executor.loader.project_state(before).apps.get_model("skin", "UserSkinProfile")
            phased_id = old_model.objects.create(skin_type="Oily", conflict_detected=True).id
            plain_id = old_model.objects.create(skin_type="Dry", conflict_detected=False).id
            executor = MigrationExecutor(connection)
            executor.migrate(after)
            new_model = executor.loader.project_state(after).apps.get_model("skin", "UserSkinProfile")
            phased, plain = new_model.objects.get(id=phased_id), new_model.objects.get(id=plain_id)
            self.assertTrue(phased.is_phased)
            self.assertFalse(plain.is_phased)
            for row in (phased, plain):
                self.assertEqual((row.phased_reason, row.questionnaire_version), ("", ""))
        finally:
            MigrationExecutor(connection).migrate(leaves)
