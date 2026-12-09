"""FC-3: the optional AI read, on the AI-0 layer. Built but OFF; every test uses the fake provider (no real API is ever called)."""

import os
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest import mock

from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from ai.models import AICallLog, AITask
from ai.providers import FakeProvider
from skin import face_ai
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase

GOOD_REPLY = {
    "acne_band": {"value": "few", "confidence": 0.8},
    "dark_spots": {"value": "mild", "confidence": 0.6},
    "shine": {"value": "marked", "confidence": 0.9},
    "redness": {"value": "none", "confidence": 0.4},
    "under_eye": {"value": "mild", "confidence": 0.7},
}
FAKE_JPEG = b"\xff\xd8\xff\xe0" + b"0" * 2000
FAKE_PNG_AS_JPEG = b"\x89PNG\r\n\x1a\n" + b"0" * 2000
URL = "/api/v1/skin/face-ai/"


class FakeClient:
    """The fake provider's face_read answer for these tests. Records what it was given."""

    reply = GOOD_REPLY
    error = None
    calls = []

    @staticmethod
    def handle(inputs):
        FakeClient.calls.append((len(inputs["image"]), inputs["content_type"], inputs["prompt"]))
        if FakeClient.error:
            raise FakeClient.error
        return FakeClient.reply


ON = {"AI_ENABLED": True}


def enable_face_read(**fields):
    AITask.objects.filter(key="face_read").update(enabled=True, **fields)
    cache.clear()


class SchemaTests(SimpleTestCase):
    def test_valid_reply_is_cleaned(self):
        clean = face_ai.validate_reply(dict(GOOD_REPLY, shine={"value": "marked", "confidence": 0.876}))
        self.assertEqual(clean["shine"], {"value": "marked", "confidence": 0.88})

    def test_strict_schema_rejects_anything_else(self):
        bad = [
            None, [], "text",
            {k: v for k, v in GOOD_REPLY.items() if k != "redness"},                 # missing key
            dict(GOOD_REPLY, diagnosis={"value": "rosacea", "confidence": 1}),        # extra key
            dict(GOOD_REPLY, shine={"value": "very", "confidence": 0.5}),             # bad enum
            dict(GOOD_REPLY, shine={"value": "mild", "confidence": 1.5}),             # out of range
            dict(GOOD_REPLY, shine={"value": "mild", "confidence": True}),            # bool is not a number
            dict(GOOD_REPLY, shine={"value": "mild"}),                                # no confidence
            dict(GOOD_REPLY, shine={"value": "mild", "confidence": 0.5, "note": "x"}),  # extra field
        ]
        for reply in bad:
            with self.subTest(reply=reply), self.assertRaises(face_ai.FaceAIReplyError):
                face_ai.validate_reply(reply)

    def test_prompt_lists_every_schema_key(self):
        for key in face_ai.SCHEMA:
            self.assertIn(f'"{key}"', face_ai.PROMPT)

    def test_off_by_default(self):
        self.assertFalse(face_ai.is_enabled())
        with self.assertRaises(face_ai.FaceAIUnavailable):
            face_ai.read_face(FAKE_JPEG, "image/jpeg")


class EndpointTests(SeededTestCase):
    def setUp(self):
        cache.clear()
        FakeClient.calls = []
        FakeClient.reply = GOOD_REPLY
        FakeClient.error = None
        enable_face_read()
        patcher = mock.patch.dict(FakeProvider.handlers, {"face_read": FakeClient.handle})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.user = get_user_model().objects.create_user(
            first_name="F", last_name="A", email="fa@example.com", username="fa", phone_number="01700000011", password="x-Pass-12345")

    def _post(self, consent="true", photo=None, content_type="image/jpeg"):
        data = {"face_ai_consent": consent}
        data["photo"] = photo or SimpleUploadedFile("face.jpg", FAKE_JPEG, content_type=content_type)
        return self._client().post(URL, data, format="multipart")

    def _client(self, signed_in=True):
        client = APIClient()
        if signed_in:
            client.force_authenticate(self.user)
        return client

    @override_settings(**ON)
    def test_signed_in_users_only(self):
        photo = SimpleUploadedFile("face.jpg", FAKE_JPEG, content_type="image/jpeg")
        response = self._client(signed_in=False).post(URL, {"face_ai_consent": "true", "photo": photo}, format="multipart")
        self.assertIn(response.status_code, (401, 403))
        self.assertEqual(FakeClient.calls, [])

    def test_off_is_a_404_and_the_client_is_never_called(self):
        self.assertEqual(self._post().status_code, 404)
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_read_with_consent(self):
        before = UserSkinProfile.objects.count()
        tmp_before = set(os.listdir(tempfile.gettempdir()))
        response = self._post()
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()["read"]["acne_band"], {"value": "few", "confidence": 0.8})
        self.assertEqual(FakeClient.calls[0][:2], (len(FAKE_JPEG), "image/jpeg"))
        # Nothing stored: no profile row, no new temp file.
        self.assertEqual(UserSkinProfile.objects.count(), before)
        self.assertEqual(set(os.listdir(tempfile.gettempdir())) - tmp_before, set())

    @override_settings(**ON)
    def test_needs_its_own_consent(self):
        for consent in ("", "false", "no"):
            with self.subTest(consent=consent):
                response = self._post(consent=consent)
                self.assertEqual(response.status_code, 400)
                self.assertIn("face_ai_consent", response.json())
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_questionnaire_consent_is_not_enough(self):
        response = self._client().post(URL, {"consent": "true", "photo": SimpleUploadedFile("f.jpg", FAKE_JPEG, content_type="image/jpeg")},
                                       format="multipart")
        self.assertEqual(response.status_code, 400)

    @override_settings(**ON)
    def test_unsupported_type_and_too_large(self):
        self.assertEqual(self._post(content_type="image/gif").status_code, 400)
        big = SimpleUploadedFile("big.jpg", b"0" * (face_ai.MAX_IMAGE_BYTES + 10), content_type="image/jpeg")
        self.assertEqual(self._post(photo=big).status_code, 400)
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_body_over_the_cap_is_refused_before_parsing(self):
        big = SimpleUploadedFile("big.jpg", b"\xff\xd8\xff" + b"0" * (3 * 1024 * 1024), content_type="image/jpeg")
        response = self._post(photo=big)
        self.assertEqual(response.status_code, 400)
        self.assertIn("2 MB", response.json()["photo"][0])
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_declared_type_must_match_the_bytes(self):
        fake = SimpleUploadedFile("x.jpg", FAKE_PNG_AS_JPEG, content_type="image/jpeg")
        self.assertEqual(self._post(photo=fake).status_code, 400)
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_client_errors_never_leak(self):
        FakeClient.error = ValueError("provider says: secret internal detail")
        with self.assertLogs("api.views", level="WARNING") as logs:
            response = self._post()
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("secret", response.content.decode())
        self.assertNotIn("secret", "".join(logs.output))

    @override_settings(**ON)
    def test_provider_not_built_is_a_503(self):
        enable_face_read(provider="anthropic")
        with self.assertLogs("api.views", level="ERROR"):
            self.assertEqual(self._post().status_code, 503)
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_task_switch_alone_or_global_switch_alone_is_off(self):
        AITask.objects.filter(key="face_read").update(enabled=False)
        cache.clear()
        self.assertEqual(self._post().status_code, 404)
        enable_face_read()
        with override_settings(AI_ENABLED=False):
            self.assertEqual(self._post().status_code, 404)
        self.assertEqual(FakeClient.calls, [])

    @override_settings(**ON)
    def test_daily_limit_per_user(self):
        enable_face_read(daily_limit_per_user=2)
        self.assertEqual([self._post().status_code for _ in range(3)], [200, 200, 429])
        self.assertEqual(len(FakeClient.calls), 2)

    @override_settings(**ON)
    def test_every_call_is_logged_without_personal_content(self):
        self._post()
        log = AICallLog.objects.get()
        self.assertEqual((log.outcome, log.provider, log.schema_ok), ("ok", "fake", True))
        # The subject is a salted hash of the user id, never the id or the email. A substring check on the
        # hex digest was flaky: user pk 164 appeared by chance inside '446aa0dd6633bb2164...' on CI.
        from ai.service import subject_for
        self.assertEqual(log.subject, subject_for(self.user))
        self.assertRegex(log.subject, r"^[0-9a-f]{32}$")
        self.assertNotEqual(log.subject, str(self.user.pk))
        self.assertNotIn(self.user.email, log.subject)

    @override_settings(**ON)
    def test_photo_is_held_in_memory(self):
        from django.core.files.uploadedfile import InMemoryUploadedFile

        from api.views import FaceAIView
        seen = {}
        original = FaceAIView.post

        def spy(view, request):
            seen["type"] = type(request.FILES["photo"])
            return original(view, request)

        FaceAIView.post = spy
        try:
            self._post()
        finally:
            FaceAIView.post = original
        self.assertIs(seen["type"], InMemoryUploadedFile)

    @override_settings(**ON)
    def test_bad_reply_is_a_502_and_nothing_is_used(self):
        FakeClient.reply = dict(GOOD_REPLY, diagnosis={"value": "x", "confidence": 1})
        response = self._post()
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("diagnosis", response.content.decode())

    @override_settings(**ON)
    def test_only_the_memory_upload_handler(self):
        from api.views import FaceAIView
        captured = {}
        original = FaceAIView.post

        def spy(view, request):
            captured["handlers"] = [type(h).__name__ for h in request._request.upload_handlers]
            return original(view, request)

        FaceAIView.post = spy
        try:
            self._post()
        finally:
            FaceAIView.post = original
        self.assertEqual(captured["handlers"], ["MemoryFileUploadHandler"])


class ConsentBoxTests(SeededTestCase):
    def setUp(self):
        enable_face_read()

    def test_hidden_when_off(self):
        self.assertNotContains(Client().get(reverse("skin_form")), 'data-testid="face-ai-consent"')

    @override_settings(**ON)
    def test_own_unticked_unnamed_checkbox_when_on(self):
        html = Client().get(reverse("skin_form")).content.decode()
        block = html[html.index('data-testid="face-ai-consent"'):]
        box = block[:block.index(">", block.index("<input"))]
        self.assertNotIn("checked", box)
        self.assertNotIn("name=", box)
        self.assertIn("the photo leaves your phone", block)
