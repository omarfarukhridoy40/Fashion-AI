"""GR-2 services shared by the web pages and the API."""

from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from doctor.checks import photos_enabled
from doctor.services import process_photo

from . import challenge
from .models import GlowChallenge, GlowCheckIn, GlowDay, GlowPhoto

MAX_PHOTOS = 4


def get(user):
    return GlowChallenge.objects.filter(user=user).first()


def start(user):
    """A new challenge from today (a restart deletes the old one, with its photos)."""
    with transaction.atomic():
        GlowChallenge.objects.filter(user=user).delete()
        return GlowChallenge.objects.create(user=user, started_on=timezone.localdate())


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


def state(item):
    days = list(item.days.values_list("day", flat=True))
    checkins = dict(item.checkins.values_list("checkpoint", "change"))
    data = challenge.state(item.started_on, timezone.localdate(), days, checkins)
    data.update(started_on=item.started_on, photo_consent=item.photo_consent_at is not None, photos_enabled=photos_enabled(),
                photos=[{"id": p.pk, "kind": p.kind, "url": reverse("challenge_photo", args=[p.pk])} for p in item.photos.all()],
                doctor_url=reverse("doctor_list") if data["not_improving"] else "")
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
    content, error = process_photo(upload)
    if error:
        return error
    GlowPhoto.objects.create(challenge=item, kind=kind, image=content)
    return None


def delete_growth_data(user):
    """Delete-my-data: the Glow Challenge with its days, check-ins and photos (files go after the commit)."""
    deleted, _ = GlowChallenge.objects.filter(user=user).delete()
    return deleted
