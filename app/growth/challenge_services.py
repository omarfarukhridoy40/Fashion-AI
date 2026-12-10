"""GR-2 services shared by the web pages and the API."""

from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from doctor.checks import photos_enabled
from doctor.services import process_photo

from skin.throttles import rate_allowed

from . import challenge
from .models import GlowChallenge, GlowCheckIn, GlowDay, GlowPhoto

MAX_PHOTOS = 4
PHOTOS_PER_HOUR = 20


class StartRefused(Exception):
    """Healthcare review 3: a red-flag result: see a doctor before a new routine challenge."""


def skin_flags(user):
    """(red_flag, pregnant) from the user's saved skin result; (False, False) without one."""
    from skin.models import UserSkinProfile
    from skin.views import _regenerate_result       # local: skin.views imports this module lazily too

    result = _regenerate_result(UserSkinProfile.objects.filter(linked_user=user).first()) or {}
    return bool(result.get("red_flag")), bool(result.get("pregnancy_filter"))


def get(user):
    return GlowChallenge.objects.filter(user=user).first()


def start(user):
    """A new challenge from today (a restart deletes the old one, with its photos). Not after a red-flag result."""
    if skin_flags(user)[0]:
        raise StartRefused
    try:
        with transaction.atomic():
            GlowChallenge.objects.filter(user=user).delete()
            return GlowChallenge.objects.create(user=user, started_on=timezone.localdate())
    except IntegrityError:          # django review M5: two starts at once; keep the one that won
        return get(user)


def mark_done(item):
    today = timezone.localdate()
    if challenge.day_number(item.started_on, today) > challenge.LENGTH:
        return False
    try:
        with transaction.atomic():
            GlowDay.objects.get_or_create(challenge=item, day=today)
    except IntegrityError:          # the same tick twice at once
        pass
    return True


def check_in(item, checkpoint, change):
    """Record the self-reported change for the open check-in. -> error code or None."""
    data = state(item)
    if change not in challenge.CHANGES:
        return "change"
    if checkpoint != data["due_checkpoint"]:
        return "not_due"
    GlowCheckIn.objects.get_or_create(challenge=item, checkpoint=checkpoint, defaults={"change": change})
    return None


def state(item, user=None):
    today = timezone.localdate()
    if challenge.photos_expired(item.started_on, today) and item.photos.exists():
        item.photos.all().delete()                  # healthcare review 7: kept 90 days after day 28 at most
    days = list(item.days.values_list("day", flat=True))
    checkins = dict(item.checkins.values_list("checkpoint", "change"))
    data = challenge.state(item.started_on, today, days, checkins)
    red_flag, pregnant = skin_flags(user or item.user)
    data.update(started_on=item.started_on, photo_consent=item.photo_consent_at is not None, photos_enabled=photos_enabled(),
                photos=[{"id": p.pk, "kind": p.kind, "url": reverse("challenge_photo", args=[p.pk])} for p in item.photos.all()],
                doctor_url=reverse("doctor_list"), see_doctor=data["not_improving"] or data["worsening"] or red_flag,
                red_flag=red_flag, pregnant=pregnant)
    return data


def set_photo_consent(item, agreed):
    """Withdrawing the photo consent deletes every photo."""
    with transaction.atomic():
        if agreed:
            item.photo_consent_at = item.photo_consent_at or timezone.now()
        else:
            item.photo_consent_at = None
            item.photos.all().delete()
        item.save(update_fields=["photo_consent_at"])


def add_photo(item, kind, upload):
    """-> error code or None."""
    if item.photo_consent_at is None:
        return "consent"
    if not photos_enabled():
        return "photos_off"
    if kind not in ("before", "after"):
        return "kind"
    if item.photos.count() >= MAX_PHOTOS:
        return "photo_count"
    if not rate_allowed(f"gr2-photo:{item.user_id}", PHOTOS_PER_HOUR, 3600):
        return "photo_rate"
    content, error = process_photo(upload)          # the slow part, before the lock
    if error:
        return error
    with transaction.atomic():                      # django review H2: the cap holds under parallel uploads
        GlowChallenge.objects.select_for_update().filter(pk=item.pk).first()
        if item.photos.count() >= MAX_PHOTOS:
            return "photo_count"
        GlowPhoto.objects.create(challenge=item, kind=kind, image=content)
    return None


MAX_UPLOAD_BYTES = 6 * 1024 * 1024        # one 5 MB photo plus the form


def too_large(request):
    """Django review H3: refuse an oversized body before its parts are parsed."""
    try:
        return int(request.META.get("CONTENT_LENGTH") or 0) > MAX_UPLOAD_BYTES
    except ValueError:
        return True


def delete_growth_data(user):
    """Delete-my-data: the Glow Challenge with its days, check-ins and photos (files go after the commit)."""
    deleted, _ = GlowChallenge.objects.filter(user=user).delete()
    return deleted
