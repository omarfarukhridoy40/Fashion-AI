"""
FC-3: optional AI read of a face photo. Built, but OFF.

- Off unless settings.FACE_AI_ENABLED is True (default False) AND a client is
  configured in settings.FACE_AI_CLIENT (a dotted path; none is configured, and
  no real provider is wired up or called anywhere in this codebase).
- Needs its own consent (face_ai_consent), separate from the questionnaire
  consent, because unlike the camera check the photo leaves the phone.
- The photo is held in memory for the one call and never stored: not on disk,
  not in the database, not in logs.
- The model's reply must match a strict JSON schema; anything else is rejected
  and nothing from it is used.

Pure module: no models, no database.
"""

import importlib

from django.conf import settings

FACE_AI_VERSION = "fc3-2026-12"
# Under FILE_UPLOAD_MAX_MEMORY_SIZE (2.5 MB): the view only allows the in-memory upload handler,
# so a bigger upload is dropped instead of spilling to a temp file.
MAX_IMAGE_BYTES = 2 * 1024 * 1024
ALLOWED_CONTENT_TYPES = ("image/jpeg", "image/png", "image/webp")

# The strict reply schema: exactly these keys, each {"value": <enum>, "confidence": 0..1}.
SCHEMA = {
    "acne_band":   ("none", "few", "moderate", "many"),
    "dark_spots":  ("none", "mild", "marked"),
    "shine":       ("none", "mild", "marked"),
    "redness":     ("none", "mild", "marked"),
    "under_eye":   ("none", "mild", "marked"),
}

# The instruction any future client sends with the photo. Kept here so the
# schema and the prompt cannot drift apart.
PROMPT = (
    "Look at this face photo and reply with JSON only, no other text. Keys: "
    + ", ".join(f'"{key}" (one of {", ".join(values)})' for key, values in SCHEMA.items())
    + '. Each key maps to {"value": <one of the options>, "confidence": <number 0 to 1>}. '
    "Describe only what is visible. Do not diagnose, do not guess age, gender or ethnicity."
)


class FaceAIUnavailable(Exception):
    """The feature is off, or no client is configured."""


class FaceAIReplyError(ValueError):
    """The model's reply did not match the schema; nothing from it may be used."""


def is_enabled():
    return bool(getattr(settings, "FACE_AI_ENABLED", False)) and bool(getattr(settings, "FACE_AI_CLIENT", ""))


def get_client():
    """The configured client instance (an object with read(image_bytes, content_type, prompt) -> dict)."""
    if not is_enabled():
        raise FaceAIUnavailable("The AI read is turned off.")
    module_path, _, attr = settings.FACE_AI_CLIENT.rpartition(".")
    return getattr(importlib.import_module(module_path), attr)()


def validate_reply(reply):
    """Return a clean copy of a schema-valid reply, or raise FaceAIReplyError."""
    if not isinstance(reply, dict):
        raise FaceAIReplyError("Reply is not an object.")
    if set(reply) != set(SCHEMA):
        raise FaceAIReplyError(f"Reply keys must be exactly {sorted(SCHEMA)}.")
    clean = {}
    for key, options in SCHEMA.items():
        item = reply[key]
        if not isinstance(item, dict) or set(item) != {"value", "confidence"}:
            raise FaceAIReplyError(f"{key} must be {{value, confidence}}.")
        value, confidence = item["value"], item["confidence"]
        if value not in options:
            raise FaceAIReplyError(f"{key}.value must be one of {options}.")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise FaceAIReplyError(f"{key}.confidence must be a number from 0 to 1.")
        clean[key] = {"value": value, "confidence": round(float(confidence), 2)}
    return clean


def read_face(image_bytes, content_type, client=None):
    """
    Send the photo to the client once and return the validated reply.
    The bytes are only passed through; this function keeps no copy.
    """
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError("Unsupported image type.")
    if not image_bytes or len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Image is empty or too large.")
    client = client or get_client()
    return {"version": FACE_AI_VERSION, "read": validate_reply(client.read(image_bytes, content_type, PROMPT))}


def template_context(request):
    """Context processor: templates show the AI-read consent only when the feature is on."""
    return {"face_ai_enabled": is_enabled()}
