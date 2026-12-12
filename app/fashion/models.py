"""
FA-2: Fashion content tables (edited only through data migrations, like the
skin content) and the user's style profile.
"""

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

from . import logic, suit


def _choices(keys):
    # Admin and validation only; the UI labels live in fashion/labels.py.
    return [(key, key) for key in keys]


class Palette(models.Model):
    """RS-4b §5: one row per skin depth x undertone."""

    depth = models.CharField(max_length=10, choices=_choices(logic.DEPTHS))
    undertone = models.CharField(max_length=10, choices=_choices(logic.UNDERTONES))
    contrast_tip = models.TextField()
    contrast_tip_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["depth", "undertone"]
        constraints = [models.UniqueConstraint(fields=["depth", "undertone"], name="fashion_palette_unique")]

    def __str__(self):
        return f"{self.depth} / {self.undertone}"


class PaletteColour(models.Model):
    ROLES = ("best", "neutral", "care")

    palette = models.ForeignKey(Palette, on_delete=models.CASCADE, related_name="colours")
    role = models.CharField(max_length=10, choices=_choices(ROLES))
    position = models.PositiveSmallIntegerField(default=0)
    name = models.CharField(max_length=60)
    name_bn = models.CharField(max_length=80, blank=True)
    hex = models.CharField(max_length=7, validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")])   # security review L1

    class Meta:
        ordering = ["palette", "role", "position"]

    def __str__(self):
        return f"{self.palette}: {self.role} {self.name}"


class ShapeAdvice(models.Model):
    """RS-4a §5.2: one tip per body shape and garment."""

    shape = models.CharField(max_length=30, choices=_choices(logic.SHAPES))
    garment = models.CharField(max_length=20)
    position = models.PositiveSmallIntegerField(default=0)
    advice = models.TextField()
    advice_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["shape", "position"]
        constraints = [models.UniqueConstraint(fields=["shape", "garment"], name="fashion_shape_advice_unique")]

    def __str__(self):
        return f"{self.shape}: {self.garment}"


class CapsuleItem(models.Model):
    """RS-4d §4.2: one capsule item type (never a product), with BDT price ranges per budget tier."""

    key = models.SlugField(max_length=40, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=80)
    label_bn = models.CharField(max_length=120, blank=True)
    category = models.CharField(max_length=12, choices=_choices(logic.CATEGORIES))
    gender = models.CharField(max_length=5, choices=_choices(("any",) + logic.GENDERS))
    seasons = models.JSONField(default=list)
    personas = models.JSONField(default=list)
    qty_needed = models.PositiveSmallIntegerField()
    life_years = models.FloatField()
    wears_per_year = models.PositiveSmallIntegerField()
    budget_min = models.PositiveIntegerField()
    budget_max = models.PositiveIntegerField()
    mid_min = models.PositiveIntegerField()
    mid_max = models.PositiveIntegerField()
    premium_min = models.PositiveIntegerField()
    premium_max = models.PositiveIntegerField()
    modest_friendly = models.BooleanField(default=True)
    priority = models.PositiveSmallIntegerField()
    search_terms = models.CharField(max_length=80)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class Shop(models.Model):
    """RS-4d §5.2: a shop's search-URL template. Only verified shops get links."""

    key = models.SlugField(max_length=20, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    name = models.CharField(max_length=120)
    search_url_template = models.CharField(max_length=200, blank=True, help_text="{q} is replaced by the search words")
    verified = models.BooleanField(default=False)
    tiers = models.JSONField(default=list)
    categories = models.JSONField(default=list)
    genders = models.JSONField(default=list)
    last_checked = models.DateField(null=True, blank=True, help_text="RS-4d §5.2: when the search link was last checked")
    # FA-13: from docs/data/fashion/fashion-shops.csv (merged by normalised name; sources are appended, never dropped).
    website = models.CharField(max_length=200, blank=True)
    sources = models.JSONField(default=list, blank=True, help_text="Where this shop's facts come from (web addresses or research notes)")
    research = models.JSONField(default=dict, blank=True, help_text="The shop CSV's other columns, as text")

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.name


class ItemPrice(models.Model):
    """
    FA-13 (decision N-9): a checked BDT price range for one item, clothing set and tier, from
    docs/data/fashion/fashion-item-prices.csv (load_fashion_prices). date_observed is kept as written.
    """

    item = models.CharField(max_length=120)
    gender = models.CharField(max_length=30, help_text="As in the CSV: men, women, men (unisex), men & women")
    tier = models.CharField(max_length=10, choices=_choices(logic.BUDGETS))
    position = models.PositiveSmallIntegerField(default=0)
    price_low = models.PositiveIntegerField()
    price_high = models.PositiveIntegerField()
    typical = models.PositiveIntegerField(null=True, blank=True)
    basis = models.TextField(blank=True)
    example_shops = models.TextField(blank=True)
    source_urls = models.JSONField(default=list)
    date_observed = models.CharField(max_length=40, help_text="As written in the CSV, e.g. 2026-12-11, 2022, c. 2021-11")
    confidence = models.CharField(max_length=30, blank=True)
    notes = models.TextField(blank=True)
    vat_exclusive = models.BooleanField(default=False, help_text="The CSV says these brand prices are before VAT")
    active = models.BooleanField(default=True, help_text="False once the CSV no longer lists the row")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position"]
        constraints = [models.UniqueConstraint(fields=["item", "gender", "tier"], name="fashion_itemprice_item_gender_tier")]

    def __str__(self):
        return f"{self.item} / {self.gender} / {self.tier}"


class FashionProfile(models.Model):
    """
    A signed-in user's style profile. Measurements are personal data: saved only
    with the consent box ticked, deleted with the account (CASCADE).
    """

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="fashion_profile")
    gender = models.CharField(max_length=10, choices=_choices(logic.GENDERS), help_text="Which clothing set (gender presentation)")
    persona = models.CharField(max_length=20, choices=_choices(logic.PERSONAS))
    occasions = models.JSONField(default=list, blank=True)
    budget = models.CharField(max_length=10, choices=_choices(logic.BUDGETS))
    modesty = models.CharField(max_length=10, choices=_choices(logic.MODESTY_LEVELS))
    city = models.CharField(max_length=20, choices=_choices(logic.CITIES))
    measure_unit = models.CharField(max_length=2, choices=_choices(logic.UNITS), default="in")
    measurements = models.JSONField(default=dict, blank=True, help_text="Inches, one decimal; only when the shape was measured")
    body_shape = models.CharField(max_length=30, choices=_choices(logic.SHAPES))
    shape_source = models.CharField(max_length=10, choices=_choices(("measured", "picked")))
    skin_depth = models.CharField(max_length=10, choices=_choices(logic.DEPTHS))
    depth_source = models.CharField(max_length=12, choices=_choices(("picked", "skin_result")), default="picked")
    cloth_test = models.CharField(max_length=10, choices=_choices(logic.TONE_ANSWERS))
    metal_test = models.CharField(max_length=10, choices=_choices(logic.TONE_ANSWERS))
    undertone = models.CharField(max_length=10, choices=_choices(logic.UNDERTONES))
    owned_items = models.JSONField(default=dict, blank=True, help_text="FA-9: {capsule item key: how many the user owns}")
    consent_at = models.DateTimeField(help_text="When the user ticked the consent box")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} — {self.body_shape} — {self.skin_depth}/{self.undertone}"


# --- FA-10: Suit Studio (RS-4c) --------------------------------------------

class SuitOption(models.Model):
    """RS-4c §3 cut_options and extra_options: one choice in one option group."""

    group = models.CharField(max_length=20, choices=_choices(suit.GROUPS))
    key = models.SlugField(max_length=20)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=60)
    label_bn = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    description_bn = models.TextField(blank=True)
    best_for = models.TextField()
    best_for_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["group", "position"]
        constraints = [models.UniqueConstraint(fields=["group", "key"], name="fashion_suitoption_group_key")]

    def __str__(self):
        return f"{self.group}:{self.key}"


class SuitColour(models.Model):
    """RS-4c §5 and §7: a suit colour, its swatch, and the shoe colours and styles that go with it."""

    key = models.SlugField(max_length=20, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=40)
    label_bn = models.CharField(max_length=80, blank=True)
    hex = models.CharField(max_length=7, validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")])   # review M3
    shoes = models.JSONField(default=list)
    shoe_styles = models.JSONField(default=list)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class SuitFabric(models.Model):
    """RS-4c §6 fabric_by_budget. BDT per metre are estimates (PROVISIONAL)."""

    key = models.SlugField(max_length=20, unique=True)
    tier = models.CharField(max_length=10, choices=_choices(logic.BUDGETS))
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=60)
    label_bn = models.CharField(max_length=120, blank=True)
    weight = models.CharField(max_length=20)
    price_min = models.PositiveIntegerField()
    price_max = models.PositiveIntegerField()
    pros = models.TextField()
    pros_bn = models.TextField(blank=True)
    cons = models.TextField()
    cons_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class SuitRule(models.Model):
    """RS-4c §4-5: colour (depth:undertone), shape, height and occasion rows: what to suggest, avoid, and why."""

    kind = models.CharField(max_length=10, choices=_choices(suit.RULE_KINDS))
    key = models.CharField(max_length=30)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=60, blank=True)
    label_bn = models.CharField(max_length=120, blank=True)
    suggest = models.JSONField(default=dict, blank=True)
    avoid = models.JSONField(default=dict, blank=True)
    colours = models.JSONField(default=list, blank=True)
    note = models.TextField()
    note_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["kind", "position"]
        constraints = [models.UniqueConstraint(fields=["kind", "key"], name="fashion_suitrule_kind_key")]

    def __str__(self):
        return f"{self.kind}:{self.key}"


class TailorMeasurement(models.Model):
    """RS-4c §8: one line of the tailor sheet and how to measure it at home."""

    key = models.SlugField(max_length=20, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    garment = models.CharField(max_length=10, choices=_choices(("all", "jacket", "trousers", "waistcoat")))
    label = models.CharField(max_length=60)
    label_bn = models.CharField(max_length=120, blank=True)
    how_to = models.TextField()
    how_to_bn = models.TextField(blank=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class SuitDesign(models.Model):
    """The user's saved suit (one per user; PROVISIONAL). Option keys point at content keys, never row ids."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="suit_design")
    cut = models.CharField(max_length=20)
    breasting = models.CharField(max_length=20)
    buttons = models.CharField(max_length=20)
    lapel = models.CharField(max_length=20)
    lapel_width = models.CharField(max_length=20)
    vents = models.CharField(max_length=20)
    pockets = models.CharField(max_length=20)
    trouser_break = models.CharField(max_length=20)
    trouser_rise = models.CharField(max_length=20)
    pieces = models.CharField(max_length=20)
    colour = models.CharField(max_length=20)
    fabric = models.CharField(max_length=20)
    occasion = models.CharField(max_length=30, blank=True)
    measure_unit = models.CharField(max_length=2, choices=_choices(logic.UNITS), default="in")
    measurements = models.JSONField(default=dict, blank=True, help_text="Centimetres (weight in kg)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Suit design of user {self.user_id}"

    def choices(self):
        return {group: getattr(self, group) for group in suit.GROUPS + ("colour", "fabric", "occasion")}


# FA-11 shoes guide content (RS-4e §6). Loaded by data migration 0011 and load_fashion_data.
GENDER_ROW = [("men", "Men"), ("women", "Women"), ("any", "Any")]


class ShoeType(models.Model):
    key = models.SlugField(max_length=30, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=80)
    label_bn = models.CharField(max_length=120, blank=True)
    gender = models.CharField(max_length=6, choices=GENDER_ROW)
    formality = models.PositiveSmallIntegerField(help_text="1 (most casual) to 5 (most formal)")
    monsoon_ok = models.BooleanField(default=False)
    life_years = models.FloatField()
    budget_min = models.PositiveIntegerField()
    budget_max = models.PositiveIntegerField()
    mid_min = models.PositiveIntegerField()
    mid_max = models.PositiveIntegerField()
    premium_min = models.PositiveIntegerField()
    premium_max = models.PositiveIntegerField()
    search_terms = models.CharField(max_length=80)
    note = models.CharField(max_length=200, blank=True)
    note_bn = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class ShoePairing(models.Model):
    key = models.SlugField(max_length=30, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=80)
    label_bn = models.CharField(max_length=120, blank=True)
    gender = models.CharField(max_length=6, choices=GENDER_ROW)
    kind = models.CharField(max_length=6, choices=[("formal", "Formal"), ("casual", "Casual")])
    shoes = models.JSONField(default=list, help_text="ShoeType keys, best first")
    colours = models.JSONField(default=list)
    avoid_shoes = models.JSONField(default=list)
    avoid_colours = models.JSONField(default=list)
    note = models.CharField(max_length=200, blank=True)
    note_bn = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class ShoeRule(models.Model):
    key = models.SlugField(max_length=30, unique=True)
    position = models.PositiveSmallIntegerField(default=0)
    applies = models.CharField(max_length=6, choices=GENDER_ROW)
    text = models.CharField(max_length=200)
    text_bn = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.key


class ShoeFirstBuy(models.Model):
    tier = models.CharField(max_length=8, choices=[(key, key) for key in logic.BUDGETS])
    gender = models.CharField(max_length=6, choices=GENDER_ROW[:2])
    position = models.PositiveSmallIntegerField(default=0)
    shoes = models.JSONField(default=list)
    why = models.CharField(max_length=200)
    why_bn = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["position"]
        constraints = [models.UniqueConstraint(fields=["tier", "gender"], name="fashion_shoefirstbuy_tier_gender")]

    def __str__(self):
        return f"{self.tier}:{self.gender}"
