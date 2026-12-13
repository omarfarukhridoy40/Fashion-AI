"""
F1 + F2 (Sprint 12): My Shelf. Personal data, signed-in only, stored only with the My Shelf consent
(shelf.services.SHELF_CONSENT_VERSION). Deleted by "Delete my data", the API delete and account deletion (CASCADE);
never copied into an anonymised table (shelf.tests.test_f1_privacy.NoAnonymisedCopyTest).
"""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

STEPS = [("cleanser", _("Cleanser")), ("toner", _("Toner")), ("serum", _("Serum")), ("treatment", _("Treatment (for example a retinoid)")),
         ("oil", _("Face oil")), ("moisturiser", _("Moisturiser")), ("sunscreen", _("Sunscreen")), ("other", _("Other"))]
ROUTINES = [("am", _("Morning")), ("pm", _("Night")), ("both", _("Morning and night")), ("none", _("Not in use"))]


class Shelf(models.Model):
    """One per user: the My Shelf consent and the share link (only the link's SHA-256 is stored)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shelf")
    consent_version = models.CharField(max_length=20, blank=True, default="")
    consent_given_at = models.DateTimeField(null=True, blank=True)
    share_on = models.BooleanField(default=False)
    share_token_hash = models.CharField(max_length=64, blank=True, default="", db_index=True)
    share_created_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Shelf {self.pk}"


class ShelfItem(models.Model):
    """A product the user owns: a catalogue product, or a pasted ingredient list with the name the user typed."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shelf_items")
    product = models.ForeignKey("skin.Product", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    name = models.CharField(max_length=200, help_text="The catalogue name when added, or the name the user typed.")
    inci_text = models.TextField(blank=True, default="", help_text="A pasted ingredient list (empty for a catalogue product).")
    step = models.CharField(max_length=20, choices=STEPS, default="other")
    routine = models.CharField(max_length=10, choices=ROUTINES, default="both")
    opened_on = models.DateField(null=True, blank=True, help_text="Stored only; no reminders.")
    reacted = models.BooleanField(default=False, help_text="F2: the user said they reacted to this product.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Shelf item {self.pk}"

    class Meta:
        ordering = ["created_at", "pk"]


class MyAvoidListEntry(models.Model):
    """
    F2: an ingredient the user chose to avoid. The user's own list, apart from the engine's content table
    skin.AvoidIngredient; the checker shows "On your avoid list: X" as "Use with care" (owner choice D2).
    """

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="avoid_list")
    ingredient_key = models.CharField(max_length=120, help_text="A skin.Ingredient key (its family matches too).")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Avoid-list entry {self.pk}"

    class Meta:
        ordering = ["created_at", "pk"]
        constraints = [models.UniqueConstraint(fields=["user", "ingredient_key"], name="shelf_avoid_once_per_user")]


PATCH_OUTCOMES = [("", "Under way"), ("fine", "No reaction"), ("reacted", "Reacted")]


class PatchTest(models.Model):
    """F2: a patch test of one shelf product ("day N of 7"; the AAD says 7 to 10 days). No reminders are sent."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="patch_tests")
    item = models.OneToOneField(ShelfItem, on_delete=models.CASCADE, related_name="patch_test")
    started_on = models.DateField()
    outcome = models.CharField(max_length=10, choices=PATCH_OUTCOMES, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Patch test {self.pk}"
