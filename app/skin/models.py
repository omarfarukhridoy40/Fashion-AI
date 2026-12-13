import logging
import uuid

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex
from django.db import DatabaseError, IntegrityError, models, transaction
from django.db.models import F
from django.core.validators import RegexValidator
from django.utils import timezone

from .catalogue import SHOPS, host_fits_shop, safe_shop_url
from .ingredient_data.categories import APPLICATIONS

logger = logging.getLogger(__name__)


# =============================================================================
# TABLE 1 — Ingredient
# Replaces INGREDIENT_DB in logic.py
# =============================================================================

class Ingredient(models.Model):

    # Internal key used in code — e.g. "niacinamide"
    # unique=True means no two ingredients can share the same key
    key = models.CharField(
        max_length=100,
        unique=True,
        help_text="Internal code key — e.g. niacinamide, salicylic_acid. Must match logic.py.",
    )

    # Display name shown to the user — e.g. "Niacinamide 5%"
    label = models.CharField(
        max_length=200,
        help_text="Display name shown in the routine — e.g. Niacinamide 5%",
    )
    # I18N-2: Bangla text for `label`; blank falls back to English.
    label_bn = models.CharField(max_length=300, blank=True, default="")

    # One sentence shown in the ingredient intelligence section
    why = models.TextField(
        blank=True,
        help_text="Why this ingredient is used — shown to the user on the result page",
    )
    # I18N-2: Bangla text for `why`; blank falls back to English.
    why_bn = models.TextField(blank=True, default="")

    # Which concerns this helps — stored as comma-separated string
    # Helper method get_targets_list() converts back to Python list
    targets = models.TextField(
        blank=True,
        help_text="Comma-separated concern keys — e.g. acne,oiliness,dullness",
    )

    # Safety flags
    sensitivity_safe = models.BooleanField(
        default=False,
        help_text="True = safe for reaction=burning or redness users",
    )
    dehydrated_safe = models.BooleanField(
        default=False,
        help_text="True = safe for Dehydrated skin state users",
    )

    # Earliest phase this ingredient can be introduced
    # 1 = Phase 1 (foundation only), 2 = Phase 2 (treatment), 3 = Phase 3 (enhancement)
    phase_min = models.IntegerField(
        default=2,
        help_text="Earliest phase: 1=foundation, 2=treatment, 3=enhancement",
    )

    # What kind of product this ingredient appears in
    product_type = models.CharField(
        blank=True,
        max_length=100,
        help_text="e.g. serum, moisturizer, toner/cleanser, eye cream",
    )

    # When to apply
    time = models.CharField(
        blank=True,
        max_length=20,
        help_text="AM, PM, or AM/PM",
    )

    # Soft delete — set False to disable without removing from database
    is_active = models.BooleanField(
        default=True,
        help_text="Uncheck to disable without deleting",
    )

    pregnancy_safe = models.BooleanField(default=True)
    caution = models.TextField(blank=True, default="")
    # I18N-2: Bangla text for `caution`; blank falls back to English.
    caution_bn = models.TextField(blank=True, default="")

    # IC-1 ingredient checker (docs/design/ingredient-checker.md §1.1). The engine reads only routine rows
    # (is_routine=True); the ~800 checker rows explain what is printed on a label and never enter a routine.
    is_routine = models.BooleanField(default=True, db_index=True,
                                     help_text="A routine ingredient the engine can suggest. Checker-only rows are False.")
    inci_name = models.CharField(max_length=200, blank=True, default="", db_index=True,
                                 help_text="Canonical INCI name, e.g. Sodium Hyaluronate (EU CosIng).")
    family_key = models.CharField(max_length=100, blank=True, default="",
                                  help_text="The routine key this belongs to (Retinyl Palmitate -> retinol). Blank = none.")
    functions = models.JSONField(default=list, blank=True, help_text='CosIng functions, e.g. ["humectant", "skin_conditioning"]')
    what_it_does = models.TextField(blank=True, default="", help_text="One or two plain sentences. No claims, never 'safe'.")
    what_it_does_bn = models.TextField(blank=True, default="")
    # IC-11 (owner decision N-16): both sides for a common active, with the sources they rest on. PROVISIONAL until the
    # dermatologist review; Bangla PROVISIONAL. Seeded from skin/ingredient_data/both_sides.py (empty fields only).
    may_do = models.TextField(blank=True, default="", help_text="What it may do (both sides, N-16). Calm words, no commands (N-15).")
    may_do_bn = models.TextField(blank=True, default="")
    to_know = models.TextField(blank=True, default="", help_text="What to know: side effects, how long, who should be careful.")
    to_know_bn = models.TextField(blank=True, default="")
    pregnancy_note = models.TextField(blank=True, default="", help_text="Only where a checked source states a pregnancy point.")
    pregnancy_note_bn = models.TextField(blank=True, default="")
    both_sides_sources = models.JSONField(default=list, blank=True, help_text='[{"name", "url", "checked"}] for the texts above.')
    rinse_off_both_sides = models.JSONField(default=dict, blank=True,
                                            help_text="The same texts for a rinse-off product (salicylic acid in a dandruff shampoo).")
    cosing_ref = models.CharField(max_length=40, blank=True, default="")
    is_base = models.BooleanField(default=False, help_text="Recognised, with nothing to say (water, thickeners ...).")

    # Django fills these automatically
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.label} ({self.key})"

    def get_targets_list(self):
        """
        Return targets as a Python list.
        "acne,oiliness,dullness" becomes ["acne", "oiliness", "dullness"]
        """
        result = []
        for item in self.targets.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    class Meta:
        ordering = ["key"]
        verbose_name = "Ingredient"
        verbose_name_plural = "Ingredients"


# =============================================================================
# IC-1 — names and flags of the checker's ingredients
# =============================================================================

ALIAS_LANGS = [("en", "English"), ("bn", "Bangla"), ("banglish", "Banglish")]
ALIAS_KINDS = [("inci", "INCI"), ("common", "Common name"), ("ci", "Colour index"), ("marketing", "Marketing name"),
               ("misspelling", "Misspelling")]


class IngredientAlias(models.Model):
    """IC-1: another name for an ingredient as printed on labels. One normalised name maps to one ingredient."""

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name="aliases")
    alias = models.CharField(max_length=200)
    norm = models.CharField(max_length=200, unique=True, help_text="Normalised form (skin.ingredients.parse.norm).")
    lang = models.CharField(max_length=10, choices=ALIAS_LANGS, default="en")
    kind = models.CharField(max_length=12, choices=ALIAS_KINDS, default="common")
    is_active = models.BooleanField(default=True)

    def clean_fields(self, exclude=None):
        from .ingredients.parse import norm
        self.norm = norm(self.alias or "")[:200]
        super().clean_fields(exclude)

    def clean(self):
        """Review H2: a name another ingredient already uses is a form error, not a 500."""
        from django.core.exceptions import ValidationError
        if IngredientAlias.objects.filter(norm=self.norm).exclude(pk=self.pk).exists():
            raise ValidationError({"alias": "Another ingredient already has this name (after normalising)."})

    def save(self, *args, **kwargs):
        from .ingredients.parse import norm
        self.norm = norm(self.alias)[:200]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.alias

    class Meta:
        ordering = ["norm"]
        verbose_name_plural = "Ingredient aliases"
        # LOW (PR #10 review): the IC-6 trigram index on norm is gone; nothing read it (fuzzy matching runs in Python on
        # the cached names, an exact name uses the unique index, the admin's search is ILIKE on UPPER(norm)).


INGREDIENT_FLAGS = [
    ("pregnancy_avoid", "Not suggested in pregnancy or breastfeeding"),     # IC-8c (N-15): no "never"
    ("pregnancy_ask_doctor", "Ask a doctor in pregnancy"),
    ("reactive_irritant", "Often bothers reactive skin"),
    ("eu_fragrance_allergen", "EU-labelled fragrance allergen"),
    ("fragrance", "Fragrance (undisclosed parfum)"),
    ("essential_oil", "Essential oil"),
    ("exfoliant", "Exfoliant"),
    ("strong_active", "Strong active"),
    ("drying_alcohol", "Drying alcohol"),
    ("uv_filter", "UV filter"),
    ("eu_strength_limit", "EU strength limit (Annex III)"),
]


class IngredientFlag(models.Model):
    """IC-1: one flag on an ingredient, each with its source. No comedogenic ratings (RS-20 §1.1)."""

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name="flags")
    flag = models.CharField(max_length=30, choices=INGREDIENT_FLAGS)
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(max_length=300)
    checked_on = models.DateField()
    note = models.CharField(max_length=300, blank=True, default="")
    note_bn = models.CharField(max_length=500, blank=True, default="")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.ingredient.key}: {self.flag}"

    class Meta:
        ordering = ["ingredient__key", "flag"]
        unique_together = ("ingredient", "flag")


# =============================================================================
# IC-2 — safety lists (banned, restricted / medicine-only, BSTI-named products)
# =============================================================================

SAFETY_LEVELS = [("banned", "Banned (red)"), ("restricted", "Restricted or medicine-only (orange)")]


class SafetySubstance(models.Model):
    """
    IC-2: a substance on a published list. Banned (EU Annex II, mercury under the Minamata Convention) shows red;
    restricted or medicine-only (one list with skin/rx_only.py, the code floor the database can add to) shows orange.
    """

    level = models.CharField(max_length=12, choices=SAFETY_LEVELS)
    term = models.CharField(max_length=120, help_text="Matched as a whole word on the normalised label.")
    term_bn = models.CharField(max_length=200, blank=True, default="")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.SET_NULL, null=True, blank=True, related_name="safety_entries")
    rx_only = models.BooleanField(default=False, help_text="A prescription medicine in Bangladesh (S8-6 list).")
    # OD-1 (owner decision N-18b): a finding on this substance reads "Not suggested" instead of "Caution" / "Use with care".
    not_suggested = models.BooleanField(default=False, help_text='A finding reads "Not suggested" (mercury; the dermatologist may add more).')
    pregnancy_unsafe = models.BooleanField(default=False)
    # review follow-up: the specific texts (N-16) need more than 300; IC-9 healthcare review (0045): the steroid reason ~590
    reason = models.CharField(max_length=1000)
    reason_bn = models.CharField(max_length=1200, blank=True, default="")
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(max_length=300)
    source_date = models.DateField()
    annex_ref = models.CharField(max_length=40, blank=True, default="", help_text="PROVISIONAL until checked against CosIng.")
    is_active = models.BooleanField(default=True)

    def clean_fields(self, exclude=None):
        from .ingredients.parse import norm
        self.term = norm(self.term or "")[:120]
        super().clean_fields(exclude)

    def clean(self):
        """Review H2: the same normalised term twice on one list is a form error, not a 500."""
        from django.core.exceptions import ValidationError
        if SafetySubstance.objects.filter(level=self.level, term=self.term).exclude(pk=self.pk).exists():
            raise ValidationError({"term": "This term is already on this list."})

    def save(self, *args, **kwargs):
        from .ingredients.parse import norm
        self.term = norm(self.term)[:120]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_level_display()}: {self.term}"

    class Meta:
        ordering = ["level", "term"]
        unique_together = ("level", "term")


class BannedProduct(models.Model):
    """IC-2: a product a regulator (BSTI) named. Never add a name without the regulator's notice as the source."""

    brand = models.CharField(max_length=120, blank=True, default="")
    name = models.CharField(max_length=200)
    aliases = models.JSONField(default=list, blank=True, help_text='Other spellings, e.g. ["chandni cream"]')
    norm = models.CharField(max_length=300, db_index=True, editable=False)
    regulator = models.CharField(max_length=60, default="BSTI")
    reason = models.CharField(max_length=300)
    reason_bn = models.CharField(max_length=500, blank=True, default="")
    source_url = models.URLField(max_length=300)
    source_date = models.DateField()
    # OD-3 (owner decision N-19b): the substance the notice names. A product named for a not_suggested substance (mercury)
    # reads "Not suggested"; with no substance, or another one, it reads "Caution".
    substance = models.ForeignKey(SafetySubstance, on_delete=models.SET_NULL, null=True, blank=True, related_name="named_products",
                                  help_text="The substance the regulator's notice names (check the notice's own text).")
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from .ingredients.parse import norm
        self.norm = norm(f"{self.brand} {self.name}")[:300]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.regulator}, {self.source_date})"

    class Meta:
        ordering = ["name", "source_date"]


class MedicineProduct(models.Model):
    """
    IC-9: a medicine sold in Bangladesh and applied to the skin (a steroid cream, ointment, lotion ...), as listed on a
    Bangladeshi drug database page. Facts only, each with its source and the day it was checked. A searchable entry, not a
    cosmetic: never recommended, never in a routine. Its brand is found only by the exact full name (owner rule c).
    """

    brand = models.CharField(max_length=120)
    brand_key = models.CharField(max_length=120, db_index=True, editable=False,
                                 help_text="The brand as search compares it (lower case, spaces and dashes folded).")
    generics = models.JSONField(default=list, help_text='Generic names, lower case, e.g. ["econazole nitrate", "triamcinolone acetonide"]')
    form = models.CharField(max_length=60)
    strength = models.CharField(max_length=60, blank=True, default="")
    company = models.CharField(max_length=120)
    source_url = models.URLField(max_length=300)
    checked_on = models.DateField()
    is_active = models.BooleanField(default=True)
    seed_key = models.CharField(
        max_length=500, unique=True, null=True, blank=True, editable=False,
        help_text="IC-9 fix: which seed row this is (its own MedEx brand page). load_medicines matches on it, so editing "
                  "the brand, form, strength or company never brings the seed row back. Empty for an entry added here.")

    def save(self, *args, **kwargs):
        from .ingredients.medicine import medicine_key
        self.brand_key = medicine_key(self.brand)[:120]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand} {self.form} ({self.company})"

    class Meta:
        ordering = ["brand", "form", "strength"]
        constraints = [models.UniqueConstraint(fields=["brand", "form", "strength", "company"], name="skin_medicine_once")]


# =============================================================================
# TABLE 2 — ConcernTimeline
# Replaces CONCERN_TIMELINES in logic.py
# =============================================================================

class ConcernTimeline(models.Model):

    concern_key = models.CharField(
        max_length=100,
        unique=True,
        help_text="Concern key — e.g. acne, pigmentation, dullness",
    )

    # Shown as text — e.g. "4-6"
    weeks = models.CharField(
        max_length=20,
        help_text="Expected improvement window — e.g. 4-6 or 8-12",
    )

    # Full message shown in the timeline popup on the result page
    popup_text = models.TextField(
        help_text="Message shown in the timeline popup card on the result page",
    )
    # I18N-2: Bangla text for `popup_text`; blank falls back to English.
    popup_text_bn = models.TextField(blank=True, default="")

    # True for acne (purging) and aging (retinoid adjustment period)
    purge_warning = models.BooleanField(
        default=False,
        help_text="True if skin may temporarily worsen before improving",
    )

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.concern_key} — {self.weeks} weeks"

    class Meta:
        ordering = ["concern_key"]
        verbose_name = "Concern Timeline"
        verbose_name_plural = "Concern Timelines"


# =============================================================================
# TABLE 3 — ConflictPair
# Replaces CONFLICT_PAIRS in logic.py
# =============================================================================

class ConflictPair(models.Model):

    concern_a = models.CharField(
        max_length=100,
        help_text="First concern in the conflict pair",
    )
    concern_b = models.CharField(
        max_length=100,
        help_text="Second concern in the conflict pair",
    )

    # Admin reference — explains why they conflict
    reason = models.TextField(
        blank=True,
        help_text="Why these concerns conflict — for admin documentation only",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Uncheck to disable this conflict pair without deleting",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.concern_a}  +  {self.concern_b}"

    class Meta:
        unique_together = [["concern_a", "concern_b"]]
        ordering = ["concern_a", "concern_b"]
        verbose_name = "Conflict Pair"
        verbose_name_plural = "Conflict Pairs"


# =============================================================================
# TABLE 4 — AvoidIngredient
# Replaces AVOID_MAP in logic.py
# One row per ingredient-to-avoid per concern
# =============================================================================

class AvoidIngredient(models.Model):

    concern_key = models.CharField(
        max_length=100,
        help_text="Concern that triggers this avoidance — e.g. acne",
    )
    ingredient_name = models.CharField(
        max_length=200,
        help_text="Ingredient to avoid — shown as red tag on result page",
    )
    # I18N-2: Bangla text for `ingredient_name`; blank falls back to English.
    ingredient_name_bn = models.CharField(max_length=300, blank=True, default="")

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Avoid {self.ingredient_name}  (for {self.concern_key})"

    class Meta:
        unique_together = [["concern_key", "ingredient_name"]]
        ordering = ["concern_key", "ingredient_name"]
        verbose_name = "Avoid Ingredient"
        verbose_name_plural = "Avoid Ingredients"


# =============================================================================
# TABLE 5 — PlainTextKeyword
# Replaces PLAIN_TEXT_KEYWORDS in logic.py
# One row per keyword per concern
# =============================================================================

class PlainTextKeyword(models.Model):

    concern_key = models.CharField(
        max_length=100,
        help_text="Concern this keyword maps to — e.g. acne",
    )
    keyword = models.CharField(
        max_length=100,
        help_text="Keyword to scan for in user description — store lowercase — e.g. pimple",
    )

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'"{self.keyword}"  →  {self.concern_key}'

    class Meta:
        unique_together = [["concern_key", "keyword"]]
        ordering = ["concern_key", "keyword"]
        verbose_name = "Plain Text Keyword"
        verbose_name_plural = "Plain Text Keywords"


# =============================================================================
# TABLE 6 — NextGoal
# Replaces NEXT_GOALS in logic.py
# =============================================================================

class NextGoal(models.Model):

    concern_key = models.CharField(
        max_length=100,
        unique=True,
        help_text="Concern key this next goal applies to",
    )
    goal_text = models.TextField(
        help_text="Text shown at the bottom of the result page after the timeline",
    )
    # I18N-2: Bangla text for `goal_text`; blank falls back to English.
    goal_text_bn = models.TextField(blank=True, default="")

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Next goal after: {self.concern_key}"

    class Meta:
        ordering = ["concern_key"]
        verbose_name = "Next Goal"
        verbose_name_plural = "Next Goals"


# =============================================================================
# TABLE 7 — FaceMask
# Main mask record — replaces MASK_DB in masks.py
# Ingredient lines and steps are in separate tables linked by ForeignKey
# =============================================================================

class FaceMask(models.Model):

    name = models.CharField(
        max_length=200,
        help_text="Mask name — e.g. Multani Mitti Cooling Mask",
    )
    # I18N-2: Bangla text for `name`; blank falls back to English.
    name_bn = models.CharField(max_length=300, blank=True, default="")
    benefit = models.TextField(
        help_text="One sentence about what this mask does",
    )
    # I18N-2: Bangla text for `benefit`; blank falls back to English.
    benefit_bn = models.TextField(blank=True, default="")
    frequency = models.CharField(
        max_length=100,
        help_text="How often to use — e.g. Once per week",
    )
    # I18N-2: Bangla text for `frequency`; blank falls back to English.
    frequency_bn = models.CharField(max_length=200, blank=True, default="")
    warning = models.TextField(
        blank=True,
        help_text="Safety warning shown at bottom of card — leave blank if none",
    )
    # I18N-2: Bangla text for `warning`; blank falls back to English.
    warning_bn = models.TextField(blank=True, default="")

    # Comma-separated skin types this mask suits
    for_types = models.TextField(
        help_text="Comma-separated skin types — e.g. Oily,Combination",
    )

    # Comma-separated concern keys this mask helps
    for_concerns = models.TextField(
        help_text="Comma-separated concern keys — e.g. acne,oiliness,comedones",
    )

    # Comma-separated disqualifiers — skin types, states, or concern names
    avoid_if = models.TextField(
        blank=True,
        help_text="Comma-separated disqualifiers — e.g. Dry,Sensitized,Compromised Barrier",
    )

    SAFE_LEVEL_CHOICES = [
        ("all",         "All skin including sensitive"),
        ("normal_only", "Normal skin only — not for sensitized or compromised barrier"),
    ]
    safe_level = models.CharField(
        max_length=20,
        choices=SAFE_LEVEL_CHOICES,
        default="normal_only",
        help_text="Who can receive this mask recommendation",
    )

    # E-11: the mask shown when no mask matches the user's concerns. Replaces a
    # hard-coded mask name in masks.py. Flag one safe_level="all" mask.
    is_fallback = models.BooleanField(
        default=False,
        help_text="Shown when no mask matches the user's concerns. Flag one gentle, safe_level=all mask.",
    )

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def get_for_types_list(self):
        result = []
        for item in self.for_types.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    def get_for_concerns_list(self):
        result = []
        for item in self.for_concerns.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    def get_avoid_if_list(self):
        result = []
        if not self.avoid_if:
            return result
        for item in self.avoid_if.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    class Meta:
        ordering = ["name"]
        verbose_name = "Face Mask"
        verbose_name_plural = "Face Masks"


# =============================================================================
# TABLE 8 — FaceMaskIngredient
# One row per ingredient line in a mask recipe
# Linked to FaceMask via ForeignKey
# =============================================================================

class FaceMaskIngredient(models.Model):

    # ForeignKey creates the link — many ingredients can belong to one mask
    # on_delete=CASCADE: if the mask is deleted, its ingredients are deleted too
    # related_name="ingredients" lets us write mask.ingredients.all()
    mask = models.ForeignKey(
        FaceMask,
        on_delete=models.CASCADE,
        related_name="ingredients",
        help_text="The mask this ingredient belongs to",
    )
    text = models.CharField(
        max_length=300,
        help_text="Full ingredient line — e.g. 2 tablespoons Multani Mitti",
    )
    # I18N-2: Bangla text for `text`; blank falls back to English.
    text_bn = models.CharField(max_length=500, blank=True, default="")
    order = models.IntegerField(
        default=0,
        help_text="Display order — lower number shows first",
    )

    def __str__(self):
        return f"{self.mask.name}: {self.text}"

    class Meta:
        ordering = ["order"]
        verbose_name = "Mask Ingredient"
        verbose_name_plural = "Mask Ingredients"


# =============================================================================
# TABLE 9 — FaceMaskStep
# One row per how-to-use step per mask
# Linked to FaceMask via ForeignKey
# =============================================================================

class FaceMaskStep(models.Model):

    mask = models.ForeignKey(
        FaceMask,
        on_delete=models.CASCADE,
        related_name="steps",
        help_text="The mask this step belongs to",
    )
    text = models.CharField(
        max_length=500,
        help_text="Full instruction for this step",
    )
    # I18N-2: Bangla text for `text`; blank falls back to English.
    text_bn = models.CharField(max_length=1000, blank=True, default="")
    order = models.IntegerField(
        default=0,
        help_text="Display order — lower number shows first",
    )

    def __str__(self):
        return f"{self.mask.name}  step {self.order}"

    class Meta:
        ordering = ["order"]
        verbose_name = "Mask Step"
        verbose_name_plural = "Mask Steps"


# =============================================================================
# TABLE 10 — SkinGoal
# Main goal record — replaces GOALS_DB in goals.py
# Phase 3 ingredients are in SkinGoalIngredient linked by ForeignKey
# =============================================================================

class SkinGoal(models.Model):

    key = models.CharField(
        max_length=100,
        unique=True,
        help_text="Internal key — e.g. glow, glass_skin, pore_minimizing",
    )
    label = models.CharField(
        max_length=200,
        help_text="Checkbox label shown on the form — e.g. Natural Glow",
    )
    # I18N-2: Bangla text for `label`; blank falls back to English.
    label_bn = models.CharField(max_length=300, blank=True, default="")
    roadmap_text = models.TextField(
        help_text="Explanation shown in Phase 3 goal card on the result page",
    )
    # I18N-2: Bangla text for `roadmap_text`; blank falls back to English.
    roadmap_text_bn = models.TextField(blank=True, default="")

    # Concerns that must be resolved before this goal activates
    # Empty = no prerequisites (goal is always active)
    requires_stable = models.TextField(
        blank=True,
        help_text="Comma-separated concern keys that block this goal — leave blank if no prerequisites",
    )

    # Concerns whose treatment also moves toward this goal
    naturally_supported_by = models.TextField(
        blank=True,
        help_text="Comma-separated concern keys whose treatment also supports this goal",
    )

    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.label}  ({self.key})"

    def get_requires_stable_list(self):
        result = []
        if not self.requires_stable:
            return result
        for item in self.requires_stable.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    def get_naturally_supported_by_list(self):
        result = []
        if not self.naturally_supported_by:
            return result
        for item in self.naturally_supported_by.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    class Meta:
        ordering = ["label"]
        verbose_name = "Skin Goal"
        verbose_name_plural = "Skin Goals"


# =============================================================================
# TABLE 11 — SkinGoalIngredient
# One row per Phase 3 ingredient per goal
# Linked to SkinGoal via ForeignKey
# =============================================================================

class SkinGoalIngredient(models.Model):

    goal = models.ForeignKey(
        SkinGoal,
        on_delete=models.CASCADE,
        related_name="phase3_ingredients",
        help_text="The goal this Phase 3 ingredient belongs to",
    )
    text = models.CharField(
        max_length=300,
        help_text="Phase 3 ingredient shown in the goal card — e.g. Vitamin C 10%",
    )
    # I18N-2: Bangla text for `text`; blank falls back to English.
    text_bn = models.CharField(max_length=500, blank=True, default="")
    order = models.IntegerField(
        default=0,
        help_text="Display order — lower number shows first",
    )

    def __str__(self):
        return f"{self.goal.label}: {self.text}"

    class Meta:
        ordering = ["order"]
        verbose_name = "Goal Ingredient"
        verbose_name_plural = "Goal Ingredients"


# =============================================================================
# TABLE 12 — Product
# Manually curated product recommendations (Phase 2 — starts empty)
#
# Admin adds products one by one.
# The engine only shows a product card if a match exists.
# If no match exists, the routine step shows ingredient only — no fabrication.
# =============================================================================

class ProductCategory(models.Model):
    """
    IC-8 (owner decision D1): a product category, as data. A research CSV's group names map to it (research_groups), so
    a new group is a new row, not a code change. Seeded from skin/ingredient_data/categories.py (data migration and
    load_initial_data); editable here.
    """

    key = models.SlugField(max_length=30, unique=True, help_text="Stored on each product, e.g. cleanser. Don't rename a key in use.")
    name_en = models.CharField(max_length=80)
    name_bn = models.CharField(max_length=120, blank=True, default="", help_text="PROVISIONAL until the Bangla review.")
    application = models.CharField(max_length=10, choices=APPLICATIONS, default="either",
                                   help_text="Leave-on, rinse-off, or either. The leave-on rules (MI, MCI/MI) read it.")
    personal_verdict = models.BooleanField(default=False, help_text="Show the personal verdict: face skincare only.")
    under_3 = models.BooleanField(default=False, help_text="Children's products: checked against the EU rules for children under 3.")
    whitening = models.BooleanField(default=False, help_text="A whitening or beauty cream (the no-list mercury warning).")
    research_groups = models.JSONField(default=list, blank=True,
                                       help_text='Group names in a research CSV that mean this category, e.g. ["face wash", '
                                                 '"cleanser"]. End a name with * to match every group that starts with it, '
                                                 'e.g. "makeup base:*".')
    # IC-12: in a group shared with another category (talc powders), a product whose name has one of these words comes here.
    name_words = models.JSONField(default=list, blank=True,
                                  help_text='Words in a product\'s name that send it to this category when its research group also '
                                            'names another one, e.g. ["baby", "kids", "infant"] for baby powders. Whole words.')
    rinse_off_words = models.JSONField(default=list, blank=True,
                                       help_text='Words in a product\'s name that make it rinse-off whatever the application says, '
                                                 'e.g. ["shampoo", "wash"] for baby products. The leave-on rules and the '
                                                 'children\'s rule exceptions read it.')

    @staticmethod
    def group_form(group):
        """A research group as the importer compares it: ("prefix", normalised text) for "...*", else ("name", text)."""
        from .ingredients.parse import norm
        group = str(group).strip()
        return ("prefix", norm(group[:-1])) if group.endswith("*") else ("name", norm(group))

    def clean(self):
        from django.core.exceptions import ValidationError
        from .ingredients.parse import norm
        if not isinstance(self.research_groups, list) or not all(isinstance(g, str) and g.strip() for g in self.research_groups):
            raise ValidationError({"research_groups": 'A list of group names, e.g. ["face wash", "cleanser"].'})
        if not isinstance(self.rinse_off_words, list) or not all(isinstance(w, str) and w.strip() for w in self.rinse_off_words):
            raise ValidationError({"rinse_off_words": 'A list of words, e.g. ["shampoo", "wash"].'})
        errors = []
        others = ProductCategory.objects.exclude(pk=self.pk) if self.pk else ProductCategory.objects.all()
        other_keys, other_groups, worded = set(), {}, set()
        for key, groups, words in others.values_list("key", "research_groups", "name_words"):
            other_keys.add(norm(key))
            if words:
                worded.add(key)
            for group in groups or ():
                other_groups[self.group_form(group)] = key
        for group in self.research_groups:
            kind, text = self.group_form(group)
            # Review D5: a prefix ends with a separator, so "makeup*" can't swallow "makeupremover".
            if kind == "prefix" and not text.endswith(":"):
                errors.append(f'"{group}": a name ending in * must end with ":" before the *, e.g. "makeup base:*".')
            # Review D4: a group that another row's key or group already means would make the import ambiguous.
            elif kind == "name" and text in other_keys:
                errors.append(f'"{group}" is already the key of another category.')
            # IC-12 (Sprint 11 gate): two categories may share a group when one of them has name words, which decide between
            # them (a talc powder whose name says "baby" is a baby powder); the import is not ambiguous then.
            elif (kind, text) in other_groups and not (self.name_words or other_groups[(kind, text)] in worded):
                errors.append(f'"{group}" is already a research group of the "{other_groups[(kind, text)]}" category.')
        if errors:
            raise ValidationError({"research_groups": errors})

    def __str__(self):
        return f"{self.name_en} ({self.key})"

    class Meta:
        ordering = ["key"]
        verbose_name_plural = "Product categories"


class ChildSafetyRule(models.Model):
    """
    IC-8: an EU rule for products for children under 3 (ProductCategory.under_3, or a paste marked "for a baby"). The
    finding reads "<names>: <reason>". Never add a rule without its source and date; wording PROVISIONAL until reviewed.
    """

    code = models.SlugField(max_length=40, unique=True)
    terms = models.JSONField(default=list, help_text='Ingredient names it applies to, e.g. ["propylparaben", "butylparaben"].')
    reason = models.CharField(max_length=400, help_text="Shown after the names, e.g. \"in the EU it isn't allowed in ...\"")
    reason_bn = models.CharField(max_length=600, blank=True, default="")
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(max_length=300)
    source_date = models.DateField()
    annex_ref = models.CharField(max_length=60, blank=True, default="", help_text="PROVISIONAL until checked against CosIng.")
    caution_leave_on = models.BooleanField(default=False, help_text='In a leave-on children\'s product the note is a "Caution" '
                                                                    '(otherwise "Good to know").')
    leave_on_only = models.BooleanField(default=False, help_text="The rule is about leave-on products only (not shown for a "
                                                                 "rinse-off one, such as a baby shampoo).")
    # IC-12: the rule applies only to products of these categories (empty: every children's product and pasted list).
    categories = models.JSONField(default=list, blank=True,
                                  help_text='Category keys it applies to, e.g. ["baby_powder"]; empty: all children\'s products.')
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from .ingredients.parse import norm
        self.terms = [norm(t) for t in (self.terms or []) if norm(t)]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code

    class Meta:
        ordering = ["code"]


CLASH_GROUPS = [("retinoid", "Retinoid"), ("exfoliating_acid", "Exfoliating acid (AHA/BHA)"),
                ("benzoyl_peroxide", "Benzoyl peroxide"), ("strong_active", "Strong active")]
CLASH_WHEN = [("same_evening", "Same evening"), ("same_routine", "Same routine (morning or night)"),
              ("any", "Anywhere on the shelf")]
CLASH_LEVELS = [("care", "Use with care"), ("info", "Good to know")]


class ClashRule(models.Model):
    """
    F1 (My Shelf): a clash between ingredient groups, as data. A pair rule (group_a and group_b) applies when two different
    products in use bring the two groups at the same time (`when`); a count rule (group_b blank) applies when at least
    `min_products` products bring group_a. Groups: skin.ingredients.verdict.active_groups. Never add a rule without its
    source; every rule is PROVISIONAL until the dermatologist signs it (docs/review/dermatologist-package.md).
    """

    code = models.SlugField(max_length=40, unique=True)
    group_a = models.CharField(max_length=30, choices=CLASH_GROUPS)
    group_b = models.CharField(max_length=30, choices=CLASH_GROUPS, blank=True, default="",
                               help_text="Blank: a count rule (at least `min products` products with group A).")
    min_products = models.PositiveSmallIntegerField(default=2, help_text="Count rules only: 2 means more than one product.")
    when = models.CharField(max_length=20, choices=CLASH_WHEN)
    level = models.CharField(max_length=10, choices=CLASH_LEVELS, default="care")
    title = models.CharField(max_length=120, help_text='Short, e.g. "A retinoid and an exfoliating acid on the same evening".')
    title_bn = models.CharField(max_length=200, blank=True, default="")
    text = models.CharField(max_length=400, help_text="No commands (N-15): say what can happen and what people often do.")
    text_bn = models.CharField(max_length=600, blank=True, default="")
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(max_length=300)
    source_date = models.DateField(null=True, blank=True, help_text="The page's date, when it shows one.")
    provisional = models.BooleanField(default=True, help_text="True until the dermatologist signs the rule.")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code

    class Meta:
        ordering = ["code"]


SOURCE_KINDS = [("brand_site", "Brand website"), ("retailer", "Retailer"), ("label_photo", "Label photo"),
                ("user_suggestion", "User suggestion")]
CONFIDENCE_LEVELS = [("high", "High"), ("medium", "Medium"), ("low", "Low")]
BD_VERSIONS = [("bd", "Made or sold in Bangladesh"), ("import", "Imported version"), ("unknown", "Unknown")]


def product_dedupe_key(brand, name, variant):
    """IC-5: products are the same when brand + name + variant match after normalising."""
    from .ingredients.parse import norm
    return "|".join(norm(part) for part in (brand, name, variant))[:400]


class Product(models.Model):

    # Must match a key in Ingredient table
    ingredient_key = models.CharField(
        max_length=100,
        blank=True,
        help_text="Ingredient key this product is recommended for — must match Ingredient.key",
    )

    name = models.CharField(
        max_length=300,
        help_text="Full product name as shown on the result page",
    )

    # Short note about why this specific product
    note = models.CharField(
        max_length=300,
        help_text="Short reason this product was chosen — e.g. Affordable and widely available in BD",
    )
    # I18N-2: Bangla text for `note`; blank falls back to English.
    note_bn = models.CharField(max_length=500, blank=True, default="")

    # Optional affiliate or purchase link
    buy_link = models.URLField(
        blank=True,
        help_text="Purchase or affiliate link — leave blank if not available",
    )

    # Comma-separated compatible skin types — empty means all types
    compatible_skin_types = models.TextField(
        blank=True,
        help_text="Comma-separated skin types — leave blank for all types",
    )

    sensitivity_safe = models.BooleanField(
        default=False,
        help_text="True = safe to recommend to reactive skin users",
    )

    BUDGET_CHOICES = [
        ("low",    "Low — under 500 BDT"),
        ("medium", "Medium — 500 to 1500 BDT"),
        ("high",   "High — over 1500 BDT"),
    ]
    budget_tier = models.CharField(
        max_length=20,
        choices=BUDGET_CHOICES,
        default="medium",
    )

    # L-4 + P-1 (Sprint 6): the catalogue structure. No real rows yet (RS-1); demo rows are flagged.
    shop = models.CharField(max_length=30, blank=True, default="", choices=SHOPS)
    price_bdt = models.PositiveIntegerField(null=True, blank=True, help_text="Price in BDT when checked")
    ingredient_keys = models.JSONField(default=list, blank=True,
                                       help_text="Every ingredient key the product carries (the main one is ingredient_key); matching uses all")
    pregnancy_safe = models.BooleanField(default=False, help_text="Decision 8: the product's own flag. Pregnant users only see products marked safe.")
    is_demo = models.BooleanField(default=False, help_text="Demo rows are never shown when DEBUG is off")

    # IC-5 ingredient checker (docs/design/ingredient-checker.md §1.3). Imported products are checked, never suggested.
    brand = models.CharField(max_length=120, blank=True, default="")
    variant = models.CharField(max_length=120, blank=True, default="")
    aliases = models.JSONField(default=list, blank=True, help_text='Other names incl. Banglish/Bangla, e.g. ["ponds white beauty"]')
    # IC-8: a ProductCategory row by its key (product.category_id is the key, e.g. "cleanser").
    category = models.ForeignKey(ProductCategory, to_field="key", on_delete=models.PROTECT, null=True, blank=True,
                                 related_name="products")
    inci_raw = models.TextField(blank=True, default="", max_length=5000, help_text="The ingredient list as printed.")
    inci_list = models.JSONField(default=list, blank=True, help_text="The listed names in order (filled on save).")
    has_inci = models.BooleanField(default=False, editable=False)
    source_url = models.URLField(max_length=500, blank=True, default="")
    source_kind = models.CharField(max_length=20, choices=SOURCE_KINDS, blank=True, default="")
    confidence = models.CharField(max_length=6, choices=CONFIDENCE_LEVELS, blank=True, default="")
    bd_version = models.CharField(max_length=8, choices=BD_VERSIONS, default="unknown")
    checked_on = models.DateField(null=True, blank=True)
    dedupe_key = models.CharField(max_length=400, unique=True, null=True, blank=True, editable=False)
    search_text = models.TextField(blank=True, default="", editable=False)
    is_recommendable = models.BooleanField(default=True, help_text="Shown as a routine suggestion. Imported products are False.")
    # BIZ-1 (owner decision N-21): an imported product that passes every check may be suggested under a step or a goal.
    suggest_hidden = models.BooleanField(default=False, help_text="Never suggest this product under a routine step or goal (it "
                                                                  "stays in search and on its own page).")
    # Addendum §1: from the research CSV (docs/data/SOURCES.md). Facts only; shown on the product page.
    made_in = models.CharField(max_length=80, blank=True, default="")
    sold_at = models.JSONField(default=list, blank=True, help_text='Shops where it was seen, e.g. ["Shajgoj", "Arogga"].')
    price_min_bdt = models.PositiveIntegerField(null=True, blank=True)
    price_max_bdt = models.PositiveIntegerField(null=True, blank=True)
    popularity_signal = models.CharField(max_length=300, blank=True, default="")
    weekly_sales = models.PositiveIntegerField(null=True, blank=True, help_text="Shajgoj weekly sales when collected (search tie-break).")
    import_notes = models.TextField(blank=True, default="", help_text="Research notes (admin only).")
    # IC-12: "medicated claim: anti-dandruff" in the research notes; the checker adds a good-to-know note.
    medicated_claim = models.CharField(max_length=120, blank=True, default="",
                                       help_text="Sold as a medicated product, as the listing says (e.g. anti-dandruff).")

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}  ({self.ingredient_key})"

    def clean(self):
        """L-4 review M2: admin saves get the same checks as the CSV import."""
        from django.core.exceptions import ValidationError

        errors = {}
        if self.buy_link and not safe_shop_url(self.buy_link):
            errors["buy_link"] = "Use an https link with a host."
        elif self.buy_link and self.shop and not host_fits_shop(self.buy_link, self.shop):
            errors["buy_link"] = f"This link is not on a {self.get_shop_display()} address."
        if not isinstance(self.ingredient_keys, list) or not all(isinstance(k, str) and k for k in self.ingredient_keys):
            errors["ingredient_keys"] = 'A list of ingredient keys, e.g. ["niacinamide", "zinc_pca"].'
        if self.brand:
            key = product_dedupe_key(self.brand, self.name, self.variant)
            if Product.objects.filter(dedupe_key=key).exclude(pk=self.pk).exists():
                errors["name"] = "This brand already has a product with this name and variant."
        if errors:
            raise ValidationError(errors)

    DERIVED_FIELDS = ("inci_list", "has_inci", "search_text", "dedupe_key")

    def save(self, *args, **kwargs):
        from .ingredients.parse import norm, split_label
        # Review M6: a partial save still writes the fields derived from the ones it changes.
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = list(dict.fromkeys([*kwargs["update_fields"], *self.DERIVED_FIELDS]))
        self.inci_list = [item["raw"] for item in split_label(self.inci_raw)["items"]] if self.inci_raw else []
        self.has_inci = bool(self.inci_list)
        self.search_text = norm(" ".join([self.brand, self.name, self.variant, *[str(a) for a in (self.aliases or [])]]))
        if self.brand or self.dedupe_key:
            self.dedupe_key = product_dedupe_key(self.brand, self.name, self.variant)
        super().save(*args, **kwargs)

    def get_compatible_types_list(self):
        """Return compatible_skin_types as a list. Empty list = all types allowed."""
        if not self.compatible_skin_types.strip():
            return []
        result = []
        for item in self.compatible_skin_types.split(","):
            cleaned = item.strip()
            if cleaned:
                result.append(cleaned)
        return result

    class Meta:
        ordering = ["ingredient_key", "name"]
        verbose_name = "Product"
        verbose_name_plural = "Products"
        indexes = [GinIndex(fields=["search_text"], name="product_search_trgm", opclasses=["gin_trgm_ops"])]     # IC-6


class ShopAffiliate(models.Model):
    """P-1: the affiliate tag added to a shop's product links (overrides AFFILIATE_TAGS from the environment)."""

    shop = models.CharField(max_length=30, unique=True, choices=SHOPS)
    param = models.CharField(max_length=40, help_text="Query parameter name, e.g. aff_id",
                             validators=[RegexValidator(r"^[A-Za-z0-9_.-]{1,40}$", "Letters, digits, _ . - only")])
    value = models.CharField(max_length=200)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_shop_display()} affiliate tag"


class ProductClick(models.Model):
    """P-1: one click through /go/<id>/. Only the product, the time and (if signed in) the user id; nothing else."""

    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name="clicks")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    clicked_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-clicked_at"]


class TrendItem(models.Model):
    """
    TR-1: a trending product the owner adds each week. It is shown only to users it fits (every condition set here
    must match), with the reason, and never when the "right for me?" check says it is not for them.
    """

    title = models.CharField(max_length=200)
    title_bn = models.CharField(max_length=300, blank=True, default="")
    why_trending = models.CharField(max_length=300, help_text="One line: why people are talking about it. No claims that it treats anything.")
    why_trending_bn = models.CharField(max_length=500, blank=True, default="")
    ingredient_keys = models.JSONField(default=list, blank=True, help_text='Its main ingredient keys, e.g. ["niacinamide"]')
    inci_text = models.TextField(blank=True, default="", max_length=5000,
                                 help_text="Optional: the full ingredient list from the pack; it is read for fragrance, acids and pregnancy")
    fit_concerns = models.JSONField(default=list, blank=True, help_text='Shown to users with any of these concerns, e.g. ["acne"]; [] = any')
    fit_skin_types = models.JSONField(default=list, blank=True, help_text='e.g. ["Oily", "Combination"]; [] = any')
    fit_personas = models.JSONField(default=list, blank=True, help_text='Fashion personas, e.g. ["student"]; [] = any')
    fit_seasons = models.JSONField(default=list, blank=True, help_text='e.g. ["summer", "monsoon"]; [] = any')
    fit_budgets = models.JSONField(default=list, blank=True, help_text='Fashion budgets: budget, mid, premium; [] = any')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name="trend_items",
                                help_text="Optional catalogue row, for the shop link")
    week_of = models.DateField(default=timezone.localdate)
    active = models.BooleanField(default=True)

    LIST_FIELDS = ("ingredient_keys", "fit_concerns", "fit_skin_types", "fit_personas", "fit_seasons", "fit_budgets")

    class Meta:
        ordering = ["-week_of", "title"]

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError

        errors = {name: "A list of words, e.g. [\"acne\"]" for name in self.LIST_FIELDS
                  if not isinstance(getattr(self, name), list) or not all(isinstance(v, str) and v for v in getattr(self, name))}
        # TR-1 review M4: a typo ("oily", "Acne") would silently never match.
        known = {"fit_skin_types": ("Oily", "Dry", "Combination", "Normal"), "fit_seasons": ("winter", "summer", "monsoon"),
                 "fit_budgets": ("budget", "mid", "premium"),
                 "fit_personas": ("student", "office_men", "office_women", "creative", "modest", "homemaker", "traveller")}
        for name, allowed in known.items():
            if name not in errors and any(v not in allowed for v in getattr(self, name)):
                errors[name] = "Use only: " + ", ".join(allowed)
        if errors:
            raise ValidationError(errors)

    def as_dict(self):
        """The plain form skin/trends.py reads (bad JSON saved around clean() reads as empty)."""
        def words(name):
            value = getattr(self, name)
            return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []
        return {"concerns": words("fit_concerns"), "skin_types": words("fit_skin_types"), "personas": words("fit_personas"),
                "seasons": words("fit_seasons"), "budgets": words("fit_budgets"), "keys": words("ingredient_keys")}


# =============================================================================
# TABLE 13 — UserSkinProfile
# Saves a user's analysis result (Phase 2 stub — partial implementation)
#
# In Phase 1: session_key tracks anonymous users
# In Phase 2: linked_user links to Django auth.User
# =============================================================================

class UserSkinProfile(models.Model):

    # Linked account; null for anonymous (session) profiles. S-5 (D-6): CASCADE,
    # so deleting an account deletes its skin data (answers include health data).
    linked_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="skin_profiles",
        help_text="Linked user account; null for anonymous profiles. Deleting the account deletes this profile.",
    )

    # Anonymous session tracking before user accounts
    session_key = models.CharField(
        max_length=100,
        blank=True,
        help_text="Django session key for anonymous tracking",
    )

    skin_type = models.CharField(max_length=50)
    skin_states = models.TextField(blank=True, help_text="Comma-separated detected state names")
    top_concerns = models.TextField(blank=True, help_text="Comma-separated top concern keys")

    # Raw questionnaire submission, stored losslessly as a dict-of-lists
    # ({field: [values]}). This is the verbatim user input (NOT computed output),
    # so a later "View full routine" brief can rebuild a QueryDict from it and
    # re-run the engine to regenerate the full routine on demand.
    # default=dict (a callable, not a shared mutable) so rows created before this
    # field migrate cleanly to an empty {} with no data migration; blank=True for
    # admin/forms. On PostgreSQL this maps to native JSONB.
    raw_input = models.JSONField(default=dict, blank=True)

    # Follow-up 5: conflict_detected means only "the top concerns contain a
    # conflicting pair" (the engine's own key). Whether the plan is phased, and
    # why, lives in is_phased / phased_reason (E-6 triggers). Caveat: rows saved
    # before migration 0008 during Sprint 1 stored "is phased" here, so the flag
    # is not a reliable pair marker for rows with a blank questionnaire_version.
    conflict_detected = models.BooleanField(default=False)
    is_phased = models.BooleanField(default=False)
    # DR-5: the saved result had a red flag (dashboard badge). Rows saved before DR-5 stay False until the next analysis.
    red_flag = models.BooleanField(default=False)
    phased_reason = models.CharField(
        max_length=30,
        blank=True,
        choices=[("barrier_state", "Barrier state"), ("concern_conflict", "Conflicting concerns")],
        help_text="Why the plan is phased; blank for standard plans and rows saved before follow-up 5",
    )
    questionnaire_version = models.CharField(
        max_length=20,
        blank=True,
        help_text="Questionnaire the answers came from (2026-12 = RS-11 form); blank for older rows",
    )
    primary_concern = models.CharField(max_length=100, blank=True)

    # S-10 (D-6): the consent the user ticked on the questionnaire, and when.
    consent_version = models.CharField(max_length=20, blank=True, help_text="Consent text version the user agreed to; blank for rows saved before S-10")
    consent_given_at = models.DateTimeField(null=True, blank=True, help_text="When the user ticked the consent box")

    @property
    def has_consent(self):
        """S-11 (decision 5): rows saved before S-10 have no consent; their answers are not used until the user agrees."""
        return bool(self.consent_version and self.consent_given_at)

    # Set when the user taps the Start Routine button
    routine_start_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When user started their routine — set when Start button is tapped",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.linked_user:
            return f"{self.linked_user.username} — {self.skin_type} — {self.created_at.date()}"
        return f"Anonymous — {self.skin_type} — {self.created_at.date()}"

    class Meta:
        ordering = ["-created_at"]
        # ARC-2: an index for every per-request lookup. linked_user already has
        # one (ForeignKey); anonymous rows are found by session key, listed by
        # date, and purged by age (linked_user IS NULL AND updated_at < cutoff).
        indexes = [
            models.Index(fields=["session_key"], name="profile_session_key_idx"),
            models.Index(fields=["-created_at"], name="profile_created_idx"),
            models.Index(fields=["updated_at"], name="profile_anon_updated_idx", condition=models.Q(linked_user__isnull=True)),
        ]
        verbose_name = "User Skin Profile"
        verbose_name_plural = "User Skin Profiles"


class AnonymisedSkinResult(models.Model):
    """
    S8-7 (owner decision 7): the structured answers and results of a deleted skin profile, kept without identity
    for research and improving the app. No user or session link, no name, email or phone, no free text, no photo,
    the month only (IC-0b: stored as the month's first day in `day`), and a random id (no running number to line up with deletions). Written by skin.anonymise.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    day = models.DateField(null=True, help_text="The month the answers were given, stored as its first day (IC-0b).")
    questionnaire_version = models.CharField(max_length=20, blank=True)
    answers = models.JSONField(default=dict, blank=True, help_text="Structured answers only: no free text.")
    skin_type = models.CharField(max_length=50, blank=True)
    skin_states = models.TextField(blank=True)
    top_concerns = models.TextField(blank=True)
    primary_concern = models.CharField(max_length=100, blank=True)
    conflict_detected = models.BooleanField(default=False)
    is_phased = models.BooleanField(default=False)
    phased_reason = models.CharField(max_length=30, blank=True)
    red_flag = models.BooleanField(default=False)
    consent_version = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ["day", "id"]     # security review L3: never in deletion order
        verbose_name = "Anonymised skin result"
        verbose_name_plural = "Anonymised skin results"

    def __str__(self):
        return f"Anonymised result ({self.skin_type}, {self.day})"


class CameraScan(models.Model):
    """
    DF-1: the numbers of one camera scan, kept to show progress (DF-2). Never a photo or a frame: the phone sends
    only numbers and skin.camera.scan_record keeps the validated ones. Saved only under the current consent
    (skin.camera_scans). Owner as UserSkinProfile: the account, or the session key of a logged-out visitor.
    Deleting it (delete-my-data, account deletion, the 90-day purge) keeps an AnonymisedCameraScan if its consent
    named that (skin.anonymise.SCAN_KEEP_CONSENT_VERSIONS).
    """

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True,
                             related_name="camera_scans", help_text="Null for a logged-out visitor's scan.")
    session_key = models.CharField(max_length=100, blank=True, help_text="Session of a logged-out visitor; blank when signed in.")
    measurement_version = models.CharField(max_length=20, help_text="skin.camera.MEASUREMENT_VERSION the numbers were measured with.")
    numbers = models.JSONField(default=dict, help_text="The validated measurements (skin.camera.MEASUREMENT_RANGES).")
    bands = models.JSONField(default=dict, help_text="Each signal's band (none / mild / marked).")
    quality = models.JSONField(default=dict, help_text="The validated capture-quality numbers (skin.camera.QUALITY_RANGES).")
    consent_version = models.CharField(max_length=20, help_text="The consent the scan was saved under.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="camerascan_user_created_idx"),
            models.Index(fields=["session_key", "-created_at"], name="camerascan_session_created_idx"),
            # The 90-day purge: logged-out scans by age.
            models.Index(fields=["created_at"], name="camerascan_anon_created_idx", condition=models.Q(user__isnull=True)),
        ]

    def __str__(self):
        return f"Camera scan ({self.measurement_version}, {self.created_at:%Y-%m-%d})"


class AnonymisedCameraScan(models.Model):
    """
    DF-1: the numbers of a deleted camera scan, kept without identity for research (the same rule as
    AnonymisedSkinResult, S8-7): no user or session link, the month only (IC-0b), a random id. Written by skin.anonymise.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    day = models.DateField(null=True, help_text="The month of the scan, stored as its first day (IC-0b).")
    measurement_version = models.CharField(max_length=20, blank=True)
    numbers = models.JSONField(default=dict, blank=True)
    bands = models.JSONField(default=dict, blank=True)
    quality = models.JSONField(default=dict, blank=True)
    consent_version = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ["day", "id"]     # never in deletion order (S8-7 security review L3)

    def __str__(self):
        return f"Anonymised camera scan ({self.measurement_version}, {self.day})"


class QuizStepCount(models.Model):
    """
    CAM-1: privacy-safe questionnaire drop-off counts. One row per step per day
    with a running total. No user, session, IP or answer is stored: only how
    many times each step was shown.
    """

    step = models.CharField(max_length=20)
    day = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["step", "day"], name="uniq_quiz_step_day")]
        ordering = ["-day", "step"]

    def __str__(self):
        return f"{self.day} {self.step}: {self.count}"

    # Steps the questionnaire can report ("camera" and 1-12), plus the two the
    # server counts itself: the confirm screen and a saved result.
    # The counts are indicative only: anyone can post a step, within the throttle.
    CLIENT_STEPS = ("camera",) + tuple(str(n) for n in range(1, 13))
    STEPS = CLIENT_STEPS + ("confirm", "result")

    @classmethod
    def bump(cls, step):
        """
        Add one to today's count for `step` (ignored unless it is a known step).

        Never raises: a count is never worth failing a user's request over, so a
        database error is logged and False returned.
        """
        if step not in cls.STEPS:
            return False
        today = timezone.localdate()
        try:
            if not cls.objects.filter(step=step, day=today).update(count=F("count") + 1):
                try:
                    with transaction.atomic():
                        cls.objects.create(step=step, day=today, count=1)
                except IntegrityError:  # another request created today's row first
                    cls.objects.filter(step=step, day=today).update(count=F("count") + 1)
        except DatabaseError:
            logger.exception("QuizStepCount.bump(%s) failed", step)
            return False
        return True


SUGGESTION_KINDS = [("new", "A product we don't have"), ("correction", "A correction to a product")]
SUGGESTION_STATUSES = [("new", "New"), ("added", "Added"), ("fixed", "Fixed"), ("rejected", "Rejected")]


class ProductSuggestion(models.Model):
    """
    IC-6: a signed-in user's "suggest this product" (or "this is wrong") form. Nothing here is shown to anyone until an
    admin checks it against the label and adds or fixes the Product by hand: a suggestion is never imported as is.
    """

    kind = models.CharField(max_length=12, choices=SUGGESTION_KINDS, default="new")
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL, related_name="suggestions")
    brand = models.CharField(max_length=120, blank=True, default="")
    name = models.CharField(max_length=200)
    inci_text = models.TextField(blank=True, default="", help_text="The ingredient list as the user typed it (unchecked).")
    note = models.CharField(max_length=500, blank=True, default="")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="product_suggestions")
    status = models.CharField(max_length=10, choices=SUGGESTION_STATUSES, default="new", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.get_kind_display()}: {self.brand} {self.name}".strip()

    class Meta:
        ordering = ["status", "-created_at"]
