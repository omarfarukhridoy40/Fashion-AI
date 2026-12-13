"""
DF-1: each camera scan's numbers are kept (never a photo or a frame) so a signed-in user can see progress (DF-2).

- Saved only with the current consent (views.CONSENT_VERSION), whose text names the keeping: on the confirmed
  questionnaire (web) or a saved API analysis, never by the camera endpoint itself.
- Only the numbers skin/camera.py validated: the measurements, the bands, the quality summary, measurement_version.
- Delete my data, the API delete and account deletion keep an anonymised copy (no user or session link, the month
  only, IC-0b) when the scan's consent named it, else delete it; the 90-day purge treats logged-out scans the same.
"""

import json
from datetime import timedelta
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import models
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from skin import anonymise, camera_scans
from skin.camera import MEASUREMENT_RANGES, MEASUREMENT_VERSION, QUALITY_RANGES, derive_signals
from skin.models import AnonymisedCameraScan, CameraScan, UserSkinProfile
from skin.views import CONSENT_VERSION

from .helpers import SeededTestCase, with_consent

ANSWERS = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
               experience="basic", age_group="adult_20_27", concerns=["acne"])
API_ANSWERS = dict(ANSWERS, consent=True)
OLD_CONSENT = "2026-12-3"       # S8-7's text: it named the answers, not the camera numbers
IMAGE = "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD"


def payload(**overrides):
    data = {
        "version": MEASUREMENT_VERSION,
        "measurements": {"tzone_shine_fraction": 0.08, "tzone_l_mean": 60.0, "tzone_a_mean": 12.0, "cheek_l_mean": 62.0,
                         "cheek_a_mean": 13.0, "cheek_l_std": 3.0, "under_eye_l_mean": 58.0},
        "quality": {"brightness": 140.0, "sharpness": 300.0, "yaw": 2.0, "pitch": -3.0, "roll": 1.0, "face_width_ratio": 0.5},
    }
    for key, value in overrides.items():
        section, _, field = key.partition("__")
        if field:
            data[section][field] = value
        else:
            data[section] = value
    return data


def scan_post(scan=None, consent=True, **extra):
    data = dict(ANSWERS, camera_oiliness="marked", camera_scan=json.dumps(scan or payload()), **extra)
    return with_consent(data) if consent else data


def make_user(email="scan@example.com"):
    return get_user_model().objects.create_user(first_name="Rahima", last_name="Akter", email=email,
                                                username=email.split("@")[0], password="pw-Long-enough-1",
                                                phone_number="01711" + str(abs(hash(email)))[:6])


def make_scan(user=None, session="sess-df1", consent=CONSENT_VERSION, days_old=0):
    scan = CameraScan.objects.create(user=user, session_key="" if user else session, measurement_version=MEASUREMENT_VERSION,
                                     numbers=payload()["measurements"], bands={"oiliness": "marked"},
                                     quality=payload()["quality"], consent_version=consent)
    if days_old:
        CameraScan.objects.filter(pk=scan.pk).update(created_at=timezone.now() - timedelta(days=days_old))
        scan.refresh_from_db()
    return scan


class ModelTest(SeededTestCase):
    def test_df1_no_field_can_hold_a_photo_or_a_frame(self):
        for model in (CameraScan, AnonymisedCameraScan):
            for field in model._meta.get_fields():
                with self.subTest(model=model.__name__, field=field.name):
                    self.assertNotIsInstance(field, (models.BinaryField, models.FileField, models.ImageField))
                    self.assertNotIn(field.name, ("photo", "image", "frame", "picture"))

    def test_df1_owner_and_date_are_indexed(self):
        indexed = [tuple(index.fields) for index in CameraScan._meta.indexes]
        self.assertIn(("user", "-created_at"), indexed)
        self.assertIn(("session_key", "-created_at"), indexed)

    def test_df1_the_anonymised_copy_holds_no_identity_and_no_time(self):
        fields = AnonymisedCameraScan._meta.get_fields()
        self.assertFalse([f.name for f in fields if f.is_relation])
        self.assertFalse([f.name for f in fields if isinstance(f, models.DateTimeField)])
        names = {f.name for f in fields}
        for banned in ("user", "session_key", "created_at"):
            self.assertNotIn(banned, names)
        self.assertIsInstance(AnonymisedCameraScan._meta.pk, models.UUIDField)

    def test_df1_a_new_consent_version_names_the_scan_numbers(self):
        self.assertNotEqual(CONSENT_VERSION, OLD_CONSENT)
        self.assertIn(CONSENT_VERSION, anonymise.KEEP_CONSENT_VERSIONS)
        self.assertIn(CONSENT_VERSION, anonymise.SCAN_KEEP_CONSENT_VERSIONS)
        self.assertNotIn(OLD_CONSENT, anonymise.SCAN_KEEP_CONSENT_VERSIONS)
        page = Client().get(reverse("skin_form")).content.decode()
        self.assertIn("the numbers it measures (not the photo) are kept so I can see my progress", page)
        self.assertIn("results and camera numbers are also kept without my name", page)
        self.assertIn("even if I delete my data or my account", page)


class SaveTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_df1_saved_with_the_current_consent(self):
        user = make_user()
        client = Client()
        client.force_login(user)
        response = client.post(reverse("confirm_result"), scan_post())
        self.assertEqual(response.status_code, 200)
        scan = CameraScan.objects.get()
        self.assertEqual(scan.user, user)
        self.assertEqual(scan.session_key, "")
        self.assertEqual(scan.measurement_version, MEASUREMENT_VERSION)
        self.assertEqual(scan.consent_version, CONSENT_VERSION)
        self.assertEqual(scan.numbers, payload()["measurements"])
        self.assertEqual(scan.quality, payload()["quality"])
        self.assertEqual(scan.bands, {name: s["band"] for name, s in derive_signals(payload()["measurements"]).items()})
        self.assertNotIn("camera_scan", UserSkinProfile.objects.get().raw_input)   # the numbers live only in the scan

    def test_df1_saved_for_a_logged_out_visitor_by_session(self):
        client = Client()
        client.post(reverse("confirm_result"), scan_post())
        scan = CameraScan.objects.get()
        self.assertIsNone(scan.user)
        self.assertEqual(scan.session_key, client.session.session_key)
        self.assertEqual(scan.session_key, UserSkinProfile.objects.get().session_key)

    def test_df1_not_saved_without_consent(self):
        client = Client()
        client.force_login(make_user())
        client.post(reverse("skin_form"), scan_post(consent=False))
        client.post(reverse("confirm_result"), scan_post(consent=False))
        self.assertFalse(CameraScan.objects.exists())

    def test_df1_not_saved_by_the_questionnaire_page_or_the_camera_endpoint(self):
        client = Client()
        client.post(reverse("skin_form"), scan_post())            # the confirm screen: nothing is saved yet
        response = APIClient().post("/api/v1/skin/camera/", payload(), format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CameraScan.objects.exists())

    def test_df1_not_saved_on_an_older_consent(self):
        # A "Set your goals" update keeps the consent the row was saved with (SG-1 review M1): no scan from it.
        user = make_user()
        UserSkinProfile.objects.create(linked_user=user, skin_type="Oily", raw_input={}, consent_version=OLD_CONSENT,
                                       consent_given_at=timezone.now())
        client = Client()
        client.force_login(user)
        client.post(reverse("confirm_result"), scan_post(goals_update="1", skin_goals=["even_tone"]))
        self.assertFalse(CameraScan.objects.exists())
        self.assertIsNone(camera_scans.save_scan(scan_post(), consent="yes", user=user, consent_version=OLD_CONSENT))
        self.assertFalse(CameraScan.objects.exists())

    def test_df1_no_image_is_accepted_or_stored(self):
        user = make_user()
        client = Client()
        client.force_login(user)
        with_image = payload()
        with_image["image"] = IMAGE
        client.post(reverse("confirm_result"), scan_post(scan=with_image))
        client.post(reverse("confirm_result"), scan_post(scan=payload(measurements__frame=IMAGE)))
        self.assertFalse(CameraScan.objects.exists())      # a payload carrying anything but the numbers is refused

        upload = SimpleUploadedFile("face.jpg", b"\xff\xd8\xff\xe0JFIF-face", content_type="image/jpeg")
        client.post(reverse("confirm_result"), dict(scan_post(photo=IMAGE), face=upload))
        scan = CameraScan.objects.get()
        stored = json.dumps([scan.numbers, scan.bands, scan.quality, scan.measurement_version])
        self.assertNotIn("base64", stored)
        self.assertNotIn("JFIF", stored)
        self.assertEqual(set(scan.numbers), set(MEASUREMENT_RANGES))
        self.assertEqual(set(scan.quality), set(QUALITY_RANGES))
        self.assertNotIn("base64", json.dumps(UserSkinProfile.objects.get().raw_input))

    def test_df1_invalid_numbers_are_ignored_and_the_result_still_shows(self):
        bad = [
            "not json", json.dumps([1, 2]), json.dumps(payload(version="old")),
            json.dumps(payload(measurements__tzone_shine_fraction=1.5)), json.dumps(payload(measurements__cheek_l_std="3")),
            json.dumps(payload(quality__brightness=10.0)),           # fails the quality gate: no bands, nothing kept
            json.dumps(payload()) + " " * camera_scans.MAX_SCAN_CHARS,
        ]
        client = Client()
        client.force_login(make_user())
        for raw in bad:
            with self.subTest(raw=raw[:40]):
                response = client.post(reverse("confirm_result"), dict(scan_post(), camera_scan=raw))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, "skin_profile/result.html")
        self.assertFalse(CameraScan.objects.exists())

    def test_df1_a_resubmitted_scan_is_kept_once(self):
        client = Client()
        client.force_login(make_user())
        client.post(reverse("confirm_result"), scan_post())
        client.post(reverse("confirm_result"), scan_post())      # the back button and "Yes" again
        self.assertEqual(CameraScan.objects.count(), 1)
        client.post(reverse("confirm_result"), scan_post(scan=payload(measurements__cheek_l_std=4.0)))
        self.assertEqual(CameraScan.objects.count(), 2)

    def test_df1_saving_is_rate_limited_like_the_camera_endpoint(self):
        self.assertEqual(camera_scans.scan_rate(), (60, 3600))       # REST_FRAMEWORK "camera": 60/hour
        user = make_user()
        client = Client()
        client.force_login(user)
        with mock.patch.object(camera_scans, "scan_rate", return_value=(2, 3600)):
            for std in (1.0, 2.0, 3.5):
                client.post(reverse("confirm_result"), scan_post(scan=payload(measurements__cheek_l_std=std)))
        self.assertEqual(CameraScan.objects.filter(user=user).count(), 2)

    def test_df1_the_api_saves_a_scan_with_a_saved_analysis(self):
        user = make_user()
        api = APIClient()
        api.force_authenticate(user)
        api.post("/api/v1/skin/analyze/", dict(API_ANSWERS, camera_scan=payload()), format="json")
        self.assertFalse(CameraScan.objects.exists())        # save=false: nothing is kept
        # SEC-1: a save names the consent version the client showed (sent without it before SEC-1).
        body = dict(API_ANSWERS, save=True, consent_version=CONSENT_VERSION, camera_scan=payload())
        response = api.post("/api/v1/skin/analyze/", body, format="json")
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(CameraScan.objects.get().user, user)


class DeleteTest(SeededTestCase):
    def assert_cannot_link(self, row, user=None):
        values = " ".join(str(getattr(row, f.attname)) for f in row._meta.concrete_fields)
        for secret in ("Rahima", "Akter", "scan@example.com", "sess-df1"):
            self.assertNotIn(secret, values)
        if user is not None:
            self.assertNotIn(f"'{user.pk}'", values)

    def test_df1_delete_my_data_keeps_an_anonymised_copy(self):
        user = make_user()
        scan = make_scan(user=user)
        client = Client()
        client.force_login(user)
        client.post(reverse("delete_my_data"))
        self.assertFalse(CameraScan.objects.exists())
        copy = AnonymisedCameraScan.objects.get()
        self.assertEqual(copy.day, scan.created_at.date().replace(day=1))       # IC-0b: the month only
        self.assertEqual(copy.measurement_version, MEASUREMENT_VERSION)
        self.assertEqual(copy.numbers, payload()["measurements"])
        self.assertEqual(copy.bands, {"oiliness": "marked"})
        self.assertEqual(copy.quality, payload()["quality"])
        self.assertEqual(copy.consent_version, CONSENT_VERSION)
        self.assert_cannot_link(copy, user)

    def test_df1_an_older_consent_is_deleted_without_a_copy(self):
        user = make_user()
        make_scan(user=user, consent=OLD_CONSENT)
        make_scan(user=user, consent="")
        client = Client()
        client.force_login(user)
        client.post(reverse("delete_my_data"))
        self.assertFalse(CameraScan.objects.exists())
        self.assertFalse(AnonymisedCameraScan.objects.exists())

    def test_df1_the_api_delete_and_account_deletion(self):
        user = make_user()
        make_scan(user=user)
        api = APIClient()
        api.force_authenticate(user)
        body = api.delete("/api/v1/me/profile/").json()
        self.assertEqual(body["camera_scans_deleted"], 1)
        self.assertEqual(AnonymisedCameraScan.objects.count(), 1)
        other = make_user("other@example.com")
        make_scan(user=other)
        other.delete()
        self.assertFalse(CameraScan.objects.exists())
        self.assertEqual(AnonymisedCameraScan.objects.count(), 2)
        for copy in AnonymisedCameraScan.objects.all():
            self.assert_cannot_link(copy)

    def test_df1_only_bare_numbers_reach_the_copy(self):
        user = make_user()
        scan = make_scan(user=user)
        CameraScan.objects.filter(pk=scan.pk).update(
            numbers=dict(payload()["measurements"], note="Rahima 01711223344", tzone_l_mean="60"),
            bands={"oiliness": "marked", "redness": "Rahima"}, quality=dict(payload()["quality"], photo=IMAGE))
        user.delete()
        copy = AnonymisedCameraScan.objects.get()
        self.assertEqual(set(copy.numbers), set(MEASUREMENT_RANGES) - {"tzone_l_mean"})
        self.assertEqual(copy.bands, {"oiliness": "marked"})
        self.assertEqual(set(copy.quality), set(QUALITY_RANGES))

    def test_df1_the_90_day_purge_treats_scans_like_results(self):
        kept = make_scan(days_old=91)
        old_consent = make_scan(session="other", consent=OLD_CONSENT, days_old=91)
        fresh = make_scan(session="fresh", days_old=10)
        signed_in = make_scan(user=make_user(), days_old=400)
        out = StringIO()
        call_command("purge_anonymous_profiles", "--dry-run", stdout=out)
        self.assertEqual(CameraScan.objects.count(), 4)
        self.assertIn("2 anonymous camera scan(s)", out.getvalue())
        out = StringIO()
        call_command("purge_anonymous_profiles", stdout=out)
        remaining = set(CameraScan.objects.values_list("pk", flat=True))
        self.assertEqual(remaining, {fresh.pk, signed_in.pk})
        self.assertNotIn(kept.pk, remaining)
        self.assertNotIn(old_consent.pk, remaining)
        self.assertEqual(AnonymisedCameraScan.objects.count(), 1)
        self.assertIn("Deleted 2 anonymous camera scan(s)", out.getvalue())
        self.assertIn("1 kept as anonymised numbers", out.getvalue())
        self.assert_cannot_link(AnonymisedCameraScan.objects.get())
