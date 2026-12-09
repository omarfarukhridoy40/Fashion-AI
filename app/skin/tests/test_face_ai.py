"""FC-3: the optional AI read. Built but OFF; every test uses a fake client (no real API is ever called)."""

import os
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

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
    """Stands in for a provider. Records what it was given; never touches the network."""

    reply = GOOD_REPLY
    error = None
    calls = []

    def read(self, image_bytes, content_type, prompt):
        FakeClient.calls.append((len(image_bytes), content_type, prompt))
        if FakeClient.error:
            raise FakeClient.error
        return FakeClient.reply


ON = {"FACE_AI_ENABLED": True, "FACE_AI_CLIENT": "skin.tests.test_face_ai.FakeClient"}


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
            face_ai.get_client()

    @override_settings(FACE_AI_ENABLED=True, FACE_AI_CLIENT="")
    def test_flag_alone_does_not_turn_it_on(self):
        self.assertFalse(face_ai.is_enabled())


class EndpointTests(SeededTestCase):
    def setUp(self):
        cache.clear()
        FakeClient.calls = []
        FakeClient.reply = GOOD_REPLY
        FakeClient.error = None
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

    @override_settings(FACE_AI_ENABLED=True, FACE_AI_CLIENT="skin.tests.nope.Missing")
    def test_misconfigured_client_is_a_503(self):
        with self.assertLogs("api.views", level="ERROR"):
            self.assertEqual(self._post().status_code, 503)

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
