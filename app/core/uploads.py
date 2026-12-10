"""
Sprint 6 security review M2: a hard cap on the bytes of all files in one request, counted as they stream in.
Size checks on the Content-Length header miss chunked requests; this handler stops the upload at the cap, so a
large body never reaches temporary disk. The largest legitimate request is a booking with 3 photos of 5 MB.
"""

from django.core.files.uploadhandler import FileUploadHandler, StopUpload

MAX_REQUEST_FILE_BYTES = 16 * 1024 * 1024


class MaxSizeUploadHandler(FileUploadHandler):
    def handle_raw_input(self, input_data, META, content_length, boundary, encoding=None):
        self.total = 0

    def receive_data_chunk(self, raw_data, start):
        self.total = getattr(self, "total", 0) + len(raw_data)
        if self.total > MAX_REQUEST_FILE_BYTES:
            raise StopUpload(connection_reset=True)
        return raw_data

    def file_complete(self, file_size):
        return None
