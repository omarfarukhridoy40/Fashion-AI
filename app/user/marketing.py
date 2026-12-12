"""
DF-4 (decision N-7): the separate marketing opt-in. Only the consent record, the opt-out link and the staff CSV:
nothing is sent from here.

- The box is never ticked for anyone and never required; only a tick the person makes opts them in.
- marketing_opt_in_at is when they turned it on (kept if they tick it again under the same text);
  marketing_text_version names the checkbox text they agreed to. Opting out clears all three fields.
- The opt-out link for later emails is /account/unsubscribe/<token>/: the account's id signed with django.core.signing
  (HMAC-SHA256 with SECRET_KEY and the salt below). No expiry: an email can be opened years later. It can only turn
  marketing off, so a leaked link does no harm. Rotating SECRET_KEY breaks old links unless the old key stays in
  SECRET_KEY_FALLBACKS; changing the salt version retires every link.
"""

import logging

from django.conf import settings
from django.core import signing
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger("user.marketing")

# The checkbox text, versioned: a new wording gets a new version (and opted-in users keep the version they agreed to).
MARKETING_TEXT_VERSION = "2026-12-1"
MARKETING_LABEL = _("Send me skin tips and offers")
MARKETING_HELP = _("Optional. You can turn this off at any time in your account settings, or with the link in any of these emails.")

UNSUBSCRIBE_SALT = "user.marketing.unsubscribe.v1"
FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


def opt_in(user):
    """Turn marketing on for a tick the person made. Ticking again under the same text keeps the first time."""
    if user.marketing_opt_in and user.marketing_text_version == MARKETING_TEXT_VERSION:
        return False
    user.marketing_opt_in = True
    user.marketing_opt_in_at = timezone.now()
    user.marketing_text_version = MARKETING_TEXT_VERSION
    user.save(update_fields=["marketing_opt_in", "marketing_opt_in_at", "marketing_text_version"])
    return True


def opt_out_pk(pk):
    """Turn marketing off for one account id (one UPDATE; nothing is read, so the answer can't depend on it)."""
    from .models import User

    User.objects.filter(pk=pk).update(marketing_opt_in=False, marketing_opt_in_at=None, marketing_text_version="")


def opt_out(user):
    opt_out_pk(user.pk)
    user.marketing_opt_in, user.marketing_opt_in_at, user.marketing_text_version = False, None, ""


def unsubscribe_token(user):
    return signing.dumps(user.pk, salt=UNSUBSCRIBE_SALT)


def pk_from_token(token):
    """The account id in a valid token, else None (tampered, foreign salt or malformed)."""
    try:
        value = signing.loads(token, salt=UNSUBSCRIBE_SALT)
    except (signing.BadSignature, ValueError, TypeError):
        return None
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def unsubscribe_url(user):
    """The absolute opt-out link to put in every future marketing email."""
    return settings.SITE_URL.rstrip("/") + reverse("marketing_unsubscribe", args=[unsubscribe_token(user)])


def opted_in_queryset():
    """(email, opted in at, text version) of every active, opted-in, non-demo account, oldest account first; no names."""
    from core.demo import DEMO_EMAIL_DOMAIN

    from .models import User

    return (User.objects.filter(marketing_opt_in=True, is_active=True).exclude(email__iendswith=DEMO_EMAIL_DOMAIN)
            .order_by("pk").values_list("email", "marketing_opt_in_at", "marketing_text_version"))


def opted_in_rows():
    return list(opted_in_queryset())


def csv_cell(value):
    """CSV formula injection: a cell a spreadsheet would read as a formula gets a leading apostrophe."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(FORMULA_STARTS) else text
