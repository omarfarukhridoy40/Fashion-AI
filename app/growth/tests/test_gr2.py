"""GR-2: 28-Day Glow Challenge: streak, check-ins on days 7/14/28, the dermatologist entry, photos with their own consent."""

import io
from datetime import date, timedelta
from unittest import mock

from django.core.cache import cache

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from doctor.tests.helpers import make_user
from doctor.tests.test_dr2 import STORAGES, upload
from growth import challenge
from growth.models import GlowChallenge, GlowCheckIn, GlowDay, GlowPhoto
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

D = date(2026, 12, 1)


class RulesTest(SimpleTestCase):
    def test_streak(self):
        days = [D, D + timedelta(1), D + timedelta(2), D + timedelta(4)]
        self.assertEqual(challenge.streak(days, D + timedelta(4)), 1)
        self.assertEqual(challenge.streak(days, D + timedelta(3)), 3)      # today not ticked yet: yesterday's run counts
        self.assertEqual(challenge.streak(days, D + timedelta(6)), 0)

    def test_checkpoints_open_on_their_day_for_a_week(self):
        self.assertIsNone(challenge.due_checkpoint(6, set()))
        self.assertEqual(challenge.due_checkpoint(7, set()), 7)
        self.assertEqual(challenge.due_checkpoint(13, set()), 7)
        self.assertEqual(challenge.due_checkpoint(14, {7}), 14)
        self.assertIsNone(challenge.due_checkpoint(14, {7, 14}))
        self.assertEqual(challenge.due_checkpoint(30, {7, 14}), 28)
        self.assertIsNone(challenge.due_checkpoint(35, {7, 14}))

    def test_not_improving_only_at_day_28(self):
        self.assertFalse(challenge.not_improving({7: "worse", 14: "same"}))
        self.assertTrue(challenge.not_improving({28: "same"}))
        self.assertTrue(challenge.not_improving({28: "worse"}))
        self.assertFalse(challenge.not_improving({28: "better"}))


def started(user, days_ago):
    return GlowChallenge.objects.create(user=user, started_on=timezone.localdate() - timedelta(days_ago))


class ChallengeWebTest(TestCase):
    def setUp(self):
        self.user = make_user(641)
        self.client.force_login(self.user)

    def act(self, action, **data):
        return self.client.post(reverse("challenge_action", args=[action]), data)

    def test_start_tick_and_streak(self):
        self.assertContains(self.client.get(reverse("challenge")), 'data-testid="challenge-start"')
        self.act("start")
        self.act("done")
        self.act("done")                          # twice the same day: one row
        self.assertEqual(GlowDay.objects.count(), 1)
        page = self.client.get(reverse("challenge"))
        self.assertContains(page, 'data-testid="done-today"')
        self.assertEqual(page["Cache-Control"], "no-store")

    def test_checkins_and_the_dermatologist_entry(self):
        item = started(self.user, 6)               # day 7
        self.act("checkin", checkpoint="14", change="better")
        self.assertFalse(GlowCheckIn.objects.exists())          # not open
        self.act("checkin", checkpoint="7", change="nonsense")
        self.assertFalse(GlowCheckIn.objects.exists())
        self.act("checkin", checkpoint="7", change="better")
        self.assertEqual(GlowCheckIn.objects.get().change, "better")
        item.started_on -= timedelta(21)           # day 28
        item.save()
        self.assertNotContains(self.client.get(reverse("challenge")), 'data-testid="challenge-doctor"')
        self.act("checkin", checkpoint="28", change="same")
        page = self.client.get(reverse("challenge"))
        self.assertContains(page, 'data-testid="challenge-doctor"')
        self.assertContains(page, reverse("doctor_list"))

    def test_no_ticks_after_day_28(self):
        started(self.user, 28)
        self.act("done")
        self.assertFalse(GlowDay.objects.exists())

    def test_actions_need_a_challenge_and_login(self):
        self.assertEqual(self.act("done").status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("challenge")).status_code, 302)


@override_settings(STORAGES=STORAGES, ENVIRONMENT="development")
class ChallengePhotoTest(TestCase):
    def setUp(self):
        self.user = make_user(642)
        self.client.force_login(self.user)
        self.item = started(self.user, 0)

    def add(self, kind="before"):
        return self.client.post(reverse("challenge_action", args=["photo"]), {"kind": kind, "photo": upload()})

    def test_photos_need_their_own_consent(self):
        self.add()
        self.assertFalse(GlowPhoto.objects.exists())
        self.client.post(reverse("challenge_action", args=["photo-consent"]), {"agree": "yes"})
        self.add()
        photo = GlowPhoto.objects.get()
        image = Image.open(io.BytesIO(self.client.get(reverse("challenge_photo", args=[photo.pk])).getvalue()))
        self.assertFalse(image.getexif())          # re-encoded: GPS and camera data gone

    def test_only_the_owner_sees_a_photo(self):
        self.item.photo_consent_at = timezone.now()
        self.item.save()
        self.add()
        photo = GlowPhoto.objects.get()
        other = make_user(643)
        other.is_staff = True
        other.save()
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("challenge_photo", args=[photo.pk])).status_code, 404)
        self.client.post(reverse("challenge_photo_delete", args=[photo.pk]))
        self.assertTrue(GlowPhoto.objects.exists())

    def test_withdrawing_consent_and_delete_my_data_remove_photos_and_files(self):
        self.item.photo_consent_at = timezone.now()
        self.item.save()
        self.add()
        name = GlowPhoto.objects.get().image.name
        storage = GlowPhoto.objects.get().image.storage
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("challenge_action", args=["photo-consent"]), {"agree": "no"})
        self.assertFalse(GlowPhoto.objects.exists())
        self.assertFalse(storage.exists(name))
        self.client.post(reverse("challenge_action", args=["photo-consent"]), {"agree": "yes"})
        self.add("after")
        name = GlowPhoto.objects.get().image.name
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(GlowChallenge.objects.exists())
        self.assertFalse(GlowPhoto.objects.exists())
        self.assertFalse(storage.exists(name))

    def test_photos_off_without_object_storage(self):
        self.item.photo_consent_at = timezone.now()
        self.item.save()
        with override_settings(ENVIRONMENT="production"):
            self.add()
        self.assertFalse(GlowPhoto.objects.exists())


@override_settings(STORAGES=STORAGES, ENVIRONMENT="development")
class ChallengeApiTest(TestCase):
    def test_flow(self):
        user = make_user(644)
        self.client.force_login(user)
        self.assertIsNone(self.client.get("/api/v1/challenge/").json()["challenge"])
        self.assertEqual(self.client.post("/api/v1/challenge/", {"action": "done"}, content_type="application/json").status_code, 400)
        data = self.client.post("/api/v1/challenge/", {"action": "start"}, content_type="application/json").json()["challenge"]
        self.assertEqual((data["day"], data["streak"]), (1, 0))
        data = self.client.post("/api/v1/challenge/", {"action": "done"}, content_type="application/json").json()["challenge"]
        self.assertEqual(data["streak"], 1)
        bad = self.client.post("/api/v1/challenge/", {"action": "checkin", "checkpoint": 7, "change": "better"}, content_type="application/json")
        self.assertEqual(bad.json()["error"], "not_due")
        self.assertEqual(self.client.post("/api/v1/challenge/photos/", {"kind": "before", "photo": upload()}).json()["error"], "consent")
        self.client.post("/api/v1/challenge/", {"action": "photo_consent", "agree": True}, content_type="application/json")
        data = self.client.post("/api/v1/challenge/photos/", {"kind": "before", "photo": upload()}).json()["challenge"]
        url = data["photos"][0]["url"]
        self.assertEqual(self.client.get(url)["Content-Type"], "image/jpeg")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.client.post("/api/v1/challenge/", {"action": "start"}, content_type="application/json")
        self.assertEqual(self.client.delete("/api/v1/me/profile/").json()["growth_deleted"] > 0, True)


class ReviewFollowUpTest(TestCase):
    """GR-2 review follow-up (healthcare 1-7, django H1-H3, M4, M5, L10, L12)."""

    def setUp(self):
        cache.clear()
        self.user = make_user(645)
        self.client.force_login(self.user)

    def act(self, action, **data):
        return self.client.post(reverse("challenge_action", args=[action]), data)

    def test_worse_at_day_7_shows_stop_and_doctor_advice(self):
        started(self.user, 6)
        self.act("checkin", checkpoint="7", change="worse")
        page = self.client.get(reverse("challenge"))
        self.assertContains(page, 'data-testid="challenge-worse"')
        self.assertContains(page, reverse("doctor_list"))
        self.assertContains(page, 'data-testid="challenge-irritation"')

    def test_restart_needs_confirmation(self):
        item = started(self.user, 3)
        GlowDay.objects.create(challenge=item, day=item.started_on)
        self.act("start")
        self.assertTrue(GlowDay.objects.exists())
        self.act("start", confirm="yes")
        self.assertFalse(GlowDay.objects.exists())
        api = self.client.post("/api/v1/challenge/", {"action": "start"}, content_type="application/json")
        self.assertEqual(api.json()["error"], "confirm_restart")

    def test_bad_input_is_ignored(self):
        started(self.user, 6)
        self.assertEqual(self.act("checkin", checkpoint="²", change="better").status_code, 302)      # no 500
        bool_checkpoint = self.client.post("/api/v1/challenge/", {"action": "checkin", "checkpoint": True, "change": "better"},
                                           content_type="application/json")
        self.assertEqual(bool_checkpoint.json()["error"], "not_due")
        item = GlowChallenge.objects.get()
        item.photo_consent_at = timezone.now()
        item.save()
        self.act("photo-consent")                     # no explicit answer: consent unchanged
        self.assertIsNotNone(GlowChallenge.objects.get().photo_consent_at)

    def test_oversized_upload_refused_before_parsing(self):
        item = started(self.user, 0)
        item.photo_consent_at = timezone.now()
        item.save()
        response = self.client.post("/api/v1/challenge/photos/", {"kind": "before", "photo": upload()}, CONTENT_LENGTH=7 * 1024 * 1024)
        self.assertEqual(response.status_code, 413)


@override_settings(STORAGES=STORAGES, ENVIRONMENT="development")
class PhotoLimitTest(TestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user(646)
        self.client.force_login(self.user)
        self.item = started(self.user, 0)
        self.item.photo_consent_at = timezone.now()
        self.item.save()

    def post(self):
        return self.client.post("/api/v1/challenge/photos/", {"kind": "before", "photo": upload()})

    def test_cap_rate_accept_header_and_ownership(self):
        for _ in range(4):
            self.assertEqual(self.post().status_code, 201)
        self.assertEqual(self.post().json()["error"], "photo_count")
        photo = GlowPhoto.objects.first()
        url = reverse("api_challenge_photo", args=[photo.pk])
        self.assertEqual(self.client.get(url, HTTP_ACCEPT="image/jpeg").status_code, 200)
        other = make_user(647)
        self.client.force_login(other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.client.force_login(self.user)
        GlowPhoto.objects.all().delete()
        with mock.patch("growth.challenge_services.rate_allowed", return_value=False):
            self.assertEqual(self.post().json()["error"], "photo_rate")

    def test_photos_go_90_days_after_the_challenge(self):
        self.post()
        self.item.started_on -= timedelta(28 + 90)
        self.item.save()
        self.client.get(reverse("challenge"))
        self.assertFalse(GlowPhoto.objects.exists())


class RedFlagStartTest(SeededTestCase):
    def test_a_red_flag_result_blocks_the_start(self):
        user = make_user(648)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="it is bleeding and spreading fast")))
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())
        self.assertContains(self.client.get(reverse("challenge")), 'data-testid="challenge-refused"')
        self.client.post(reverse("challenge_action", args=["start"]))
        self.assertFalse(GlowChallenge.objects.exists())
        api = self.client.post("/api/v1/challenge/", {"action": "start"}, content_type="application/json")
        self.assertEqual(api.json()["error"], "see_doctor")
