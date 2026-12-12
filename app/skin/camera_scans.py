"""
DF-1: keep one camera scan's numbers (never a photo or a frame) when the user agreed to the current consent.

The phone posts its measurements to POST /api/v1/skin/camera/, which only returns bands and saves nothing. The
questionnaire carries the same payload in the hidden `camera_scan` field (capture.js) up to the confirmed result;
only there, with the consent box ticked under the current text (skin.views.CONSENT_VERSION), is it validated
again by skin.camera and kept. The API analysis takes it as `camera_scan` with save=true.
"""

import json
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .camera import CameraDataError, scan_record
from .models import CameraScan

SCAN_FIELD = "camera_scan"
MAX_SCAN_CHARS = 2000      # the real payload is about 400 characters
_PERIODS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def scan_rate():
    """(scans, seconds) an owner may keep: the camera endpoint's own throttle rate (REST_FRAMEWORK "camera")."""
    rate = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["camera"]
    count, period = rate.split("/")
    return int(count), _PERIODS[period[0]]


def record_from_post(post):
    """The validated scan in a POST (QueryDict), or None when it is missing, too long, malformed or fails the quality gate."""
    raw = post.get(SCAN_FIELD)
    if not isinstance(raw, str) or not raw or len(raw) > MAX_SCAN_CHARS:
        return None
    try:
        return scan_record(json.loads(raw))
    except (ValueError, CameraDataError):
        return None


def save_scan(post, *, consent, user=None, session_key="", consent_version):
    """
    Keep the scan in `post` for its owner (a signed-in user, else the session key). Nothing is kept unless `consent` is
    the box ticked on THIS submission ("yes"; security review S1), `consent_version` is the current consent, the numbers
    validate, the owner is under the camera rate, and it is not the same numbers as the owner's last scan (a resubmitted
    form). Returns the new CameraScan or None.

    Security review S2: for a signed-in owner the count, the repeat check and the insert run in one transaction with the
    user row locked (SELECT ... FOR UPDATE), so two requests at once cannot both pass the rate check. A session owner has
    no row to lock: two parallel requests could each keep one scan past the limit, bounded by the per-IP camera throttle
    (S-12, REST_FRAMEWORK "camera") and the anonymous save limit.
    """
    from .views import CONSENT_VERSION       # local: skin.views imports this module

    if consent != "yes" or consent_version != CONSENT_VERSION:
        return None
    owner = {"user": user} if user is not None else {"user": None, "session_key": session_key}
    if user is None and not session_key:
        return None
    record = record_from_post(post)
    if record is None:
        return None
    with transaction.atomic():
        if user is not None:
            get_user_model().objects.select_for_update().filter(pk=user.pk).values_list("pk", flat=True).first()
        limit, seconds = scan_rate()
        recent = CameraScan.objects.filter(**owner, created_at__gte=timezone.now() - timedelta(seconds=seconds))
        if recent.count() >= limit:
            return None
        last = recent.order_by("-created_at").values("numbers", "quality").first()
        if last is not None and last["numbers"] == record["numbers"] and last["quality"] == record["quality"]:
            return None
        return CameraScan.objects.create(**owner, consent_version=consent_version, **record)
