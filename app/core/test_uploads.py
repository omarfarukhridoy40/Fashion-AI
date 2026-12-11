"""Sprint 6 security review M2: the streaming upload cap."""

from django.core.files.uploadhandler import StopUpload
from django.test import SimpleTestCase

from core.uploads import MAX_REQUEST_FILE_BYTES, MaxSizeUploadHandler


class UploadCapTest(SimpleTestCase):
    def test_stops_past_the_cap_without_a_content_length(self):
        handler = MaxSizeUploadHandler()
        handler.handle_raw_input(None, {}, None, b"x")        # chunked: no Content-Length at all
        chunk = b"x" * (1024 * 1024)
        for _ in range(MAX_REQUEST_FILE_BYTES // len(chunk)):
            self.assertEqual(handler.receive_data_chunk(chunk, 0), chunk)
        with self.assertRaises(StopUpload):
            handler.receive_data_chunk(b"x", 0)

    def test_a_normal_photo_passes(self):
        handler = MaxSizeUploadHandler()
        handler.handle_raw_input(None, {}, 5 * 1024 * 1024, b"x")
        self.assertEqual(handler.receive_data_chunk(b"y" * (5 * 1024 * 1024), 0)[:1], b"y")
