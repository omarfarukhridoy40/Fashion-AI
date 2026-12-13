from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.template.response import TemplateResponse
from django.utils import timezone

from .anonymise import MIN_GROUP_SIZE, group_counts
from .models import (
    AnonymisedSkinResult,
    Ingredient, IngredientAlias, IngredientFlag, SafetySubstance, BannedProduct, ConcernTimeline, ConflictPair, AvoidIngredient,
    PlainTextKeyword, NextGoal,
    FaceMask, FaceMaskIngredient, FaceMaskStep,
    SkinGoal, SkinGoalIngredient,
    Product, ProductClick, ProductSuggestion, QuizStepCount, ShopAffiliate, TrendItem, UserSkinProfile,
    ProductCategory, ChildSafetyRule, MedicineProduct, ClashRule,
)


# =============================================================================
# INLINE CLASSES
# These show related records as rows inside the parent record's edit page.
# =============================================================================

class FaceMaskIngredientInline(admin.TabularInline):
    model = FaceMaskIngredient
    extra = 1
    ordering = ["order"]
    fields = ["order", "text", "text_bn"]


class FaceMaskStepInline(admin.TabularInline):
    model = FaceMaskStep
    extra = 1
    ordering = ["order"]
    fields = ["order", "text", "text_bn"]


class SkinGoalIngredientInline(admin.TabularInline):
    model = SkinGoalIngredient
    extra = 1
    ordering = ["order"]
    fields = ["order", "text", "text_bn"]


# =============================================================================
# INGREDIENT
# =============================================================================

class IngredientAliasInline(admin.TabularInline):
    model = IngredientAlias
    extra = 0
    fields = ["alias", "lang", "kind", "is_active"]


class IngredientFlagInline(admin.TabularInline):
    model = IngredientFlag
    extra = 0
    fields = ["flag", "source_name", "source_url", "checked_on", "note", "note_bn", "is_active"]


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ["label", "key", "inci_name", "is_routine", "phase_min", "sensitivity_safe", "time", "is_active"]
    list_filter = ["is_routine", "flags__flag", "is_base", "sensitivity_safe", "dehydrated_safe", "phase_min", "is_active"]
    search_fields = ["key", "label", "inci_name", "targets", "aliases__norm"]
    list_editable = ["is_active"]
    inlines = [IngredientAliasInline, IngredientFlagInline]
    fieldsets = [
        ("Identity",           {"fields": ["key", "label", "label_bn", "is_active", "is_routine"]}),
        ("Clinical Info",      {"fields": ["why", "why_bn", "targets", "product_type", "time"]}),
        ("Safety and Phase",   {"fields": ["sensitivity_safe", "dehydrated_safe", "phase_min", "caution", "caution_bn"]}),
        ("Ingredient checker (IC-1)", {"fields": ["inci_name", "family_key", "functions", "what_it_does", "what_it_does_bn",
                                                  "cosing_ref", "is_base"]}),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).distinct()


# =============================================================================
# CONCERN TIMELINE
# =============================================================================

@admin.register(ConcernTimeline)
class ConcernTimelineAdmin(admin.ModelAdmin):
    list_display = ["concern_key", "weeks", "purge_warning", "is_active"]
    list_filter = ["purge_warning", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["concern_key", "popup_text"]


# =============================================================================
# CONFLICT PAIR
# =============================================================================

@admin.register(ConflictPair)
class ConflictPairAdmin(admin.ModelAdmin):
    list_display = ["concern_a", "concern_b", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["concern_a", "concern_b"]


# =============================================================================
# AVOID INGREDIENT
# =============================================================================

@admin.register(AvoidIngredient)
class AvoidIngredientAdmin(admin.ModelAdmin):
    list_display = ["concern_key", "ingredient_name", "is_active"]
    list_filter = ["concern_key", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["concern_key", "ingredient_name"]


# =============================================================================
# PLAIN TEXT KEYWORD
# =============================================================================

@admin.register(PlainTextKeyword)
class PlainTextKeywordAdmin(admin.ModelAdmin):
    list_display = ["keyword", "concern_key", "is_active"]
    list_filter = ["concern_key", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["keyword", "concern_key"]


# =============================================================================
# NEXT GOAL
# =============================================================================

@admin.register(NextGoal)
class NextGoalAdmin(admin.ModelAdmin):
    list_display = ["concern_key", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["concern_key", "goal_text"]


# =============================================================================
# FACE MASK
# =============================================================================

@admin.register(FaceMask)
class FaceMaskAdmin(admin.ModelAdmin):
    list_display = ["name", "safe_level", "frequency", "is_fallback", "is_active"]
    list_filter = ["safe_level", "is_fallback", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["name", "benefit"]
    inlines = [FaceMaskIngredientInline, FaceMaskStepInline]
    fieldsets = [
        ("Identity",  {"fields": ["name", "name_bn", "benefit", "benefit_bn", "frequency", "frequency_bn", "warning", "warning_bn", "is_active"]}),
        ("Targeting", {"fields": ["for_types", "for_concerns", "avoid_if", "safe_level"],
                       "description": "Controls which users receive this mask."}),
    ]


# =============================================================================
# SKIN GOAL
# =============================================================================

@admin.register(SkinGoal)
class SkinGoalAdmin(admin.ModelAdmin):
    list_display = ["label", "key", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["key", "label", "roadmap_text"]
    inlines = [SkinGoalIngredientInline]
    fieldsets = [
        ("Identity", {"fields": ["key", "label", "label_bn", "is_active"]}),
        ("Content",  {"fields": ["roadmap_text", "roadmap_text_bn"]}),
        ("Logic",    {"fields": ["requires_stable", "naturally_supported_by"],
                      "description": "requires_stable: comma-separated concerns that block this goal. naturally_supported_by: concerns whose treatment also moves toward this goal."}),
    ]


# =============================================================================
# PRODUCT
# =============================================================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "shop", "price_bdt", "ingredient_key", "budget_tier", "pregnancy_safe", "sensitivity_safe", "is_demo", "is_active",
                    "suggest_hidden"]
    list_filter = ["shop", "budget_tier", "pregnancy_safe", "sensitivity_safe", "is_demo", "is_active", "suggest_hidden"]
    list_editable = ["is_active", "suggest_hidden"]           # BIZ-1: an admin can hide a product from the suggestions
    search_fields = ["name", "ingredient_key", "note"]
    fieldsets = [
        ("Product",  {"fields": ["name", "shop", "buy_link", "price_bdt", "note", "note_bn", "is_active", "is_demo", "suggest_hidden"]}),
        ("Matching", {"fields": ["ingredient_key", "ingredient_keys", "compatible_skin_types", "pregnancy_safe", "sensitivity_safe",
                                 "budget_tier"],
                      "description": "Controls which users receive this product card. Bulk upload: manage.py import_products file.csv"}),
    ]


@admin.register(TrendItem)
class TrendItemAdmin(admin.ModelAdmin):
    list_display = ["title", "week_of", "active", "product", "fits"]
    list_filter = ["active", "week_of"]
    list_editable = ["active"]
    search_fields = ["title", "title_bn"]
    autocomplete_fields = ["product"]
    list_select_related = ["product"]
    actions = ["show_this_week", "hide"]       # HD-7: the weekly trend pick in two clicks

    @admin.display(description="Shown to")
    def fits(self, item):
        words = [*item.fit_concerns, *item.fit_skin_types, *item.fit_personas, *item.fit_seasons, *item.fit_budgets]
        return ", ".join(words) if words else "everyone"

    @admin.action(description="Show this week (active, dated this week)", permissions=["change"])
    def show_this_week(self, request, queryset):
        count = queryset.update(active=True, week_of=timezone.localdate())
        self.message_user(request, f"{count} trend item(s) shown this week.", messages.SUCCESS)

    @admin.action(description="Hide from users", permissions=["change"])
    def hide(self, request, queryset):
        count = queryset.update(active=False)
        self.message_user(request, f"{count} trend item(s) hidden.", messages.SUCCESS)
    fieldsets = [
        ("Trend", {"fields": ["title", "title_bn", "why_trending", "why_trending_bn", "week_of", "active", "product"]}),
        ("Ingredients", {"fields": ["ingredient_keys", "inci_text"]}),
        ("Shown only to users who fit", {"fields": ["fit_concerns", "fit_skin_types", "fit_personas", "fit_seasons", "fit_budgets"],
                                         "description": "Leave a list empty ([]) to match everyone. Users the check finds it is "
                                                        "not for (pregnancy, reactive skin, barrier repair) never see it."}),
    ]


@admin.register(ShopAffiliate)
class ShopAffiliateAdmin(admin.ModelAdmin):
    list_display = ["shop", "param", "active"]


@admin.register(ProductClick)
class ProductClickAdmin(admin.ModelAdmin):
    list_display = ["product", "clicked_at"]
    list_filter = ["clicked_at"]
    readonly_fields = ["product", "user", "clicked_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


# =============================================================================
# USER SKIN PROFILE
# =============================================================================

@admin.register(UserSkinProfile)
class UserSkinProfileAdmin(admin.ModelAdmin):
    list_display = ["__str__", "skin_type", "is_phased", "phased_reason", "conflict_detected", "primary_concern", "created_at"]
    list_filter = ["skin_type", "is_phased", "phased_reason", "conflict_detected", "questionnaire_version", "consent_version"]
    search_fields = ["skin_type", "primary_concern", "session_key"]
    readonly_fields = ["created_at", "updated_at", "consent_version", "consent_given_at"]
    fieldsets = [
        ("Profile",           {"fields": ["linked_user", "session_key", "skin_type", "skin_states", "top_concerns"]}),
        ("Consent (S-10)",    {"fields": ["consent_version", "consent_given_at"]}),
        ("Analysis Result",   {"fields": ["is_phased", "phased_reason", "conflict_detected", "primary_concern", "questionnaire_version", "routine_start_date"]}),
        ("Timestamps",        {"fields": ["created_at", "updated_at"]}),
    ]


@admin.register(QuizStepCount)
class QuizStepCountAdmin(admin.ModelAdmin):
    """CAM-1: questionnaire drop-off counts, read-only (aggregate, no personal data)."""

    list_display = ["day", "step", "count"]
    list_filter = ["step"]
    date_hierarchy = "day"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(AnonymisedSkinResult)
class AnonymisedSkinResultAdmin(admin.ModelAdmin):
    """
    S8-7: read-only. SEC-1 (OD-1 security review, N-7): counts only, never a row. The page shows how many people share
    each value of one field at a time, for groups of at least anonymise.MIN_GROUP_SIZE (group_counts); no list of rows,
    no filters or search, and a single row cannot be opened (403), changed or deleted.
    """

    GROUPS = (("day", "Month"), ("skin_type", "Skin type"), ("primary_concern", "Main concern"), ("red_flag", "Red flag"),
              ("questionnaire_version", "Questionnaire version"))

    def changelist_view(self, request, extra_context=None):
        if not self.has_view_permission(request):
            raise PermissionDenied
        groups = [(label, field, group_counts(self.get_queryset(request), field)) for field, label in self.GROUPS]
        return TemplateResponse(request, "admin/skin/anonymisedskinresult/counts.html", {
            **self.admin_site.each_context(request), "title": "Anonymised skin results: counts", "opts": self.model._meta,
            "groups": groups, "min_group": MIN_GROUP_SIZE})

    def has_view_permission(self, request, obj=None):
        return obj is None and super().has_view_permission(request)     # SEC-1: never one row

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False     # security review L5: kept for research; the consent says so


# =============================================================================
# IC-2 SAFETY LISTS
# =============================================================================

@admin.register(SafetySubstance)
class SafetySubstanceAdmin(admin.ModelAdmin):
    list_display = ["term", "level", "rx_only", "pregnancy_unsafe", "not_suggested", "source_name", "source_date", "is_active"]
    list_filter = ["level", "rx_only", "pregnancy_unsafe", "not_suggested", "source_date", "is_active"]
    search_fields = ["term", "term_bn", "reason", "source_name"]
    autocomplete_fields = ["ingredient"]


@admin.register(BannedProduct)
class BannedProductAdmin(admin.ModelAdmin):
    list_display = ["name", "brand", "regulator", "source_date", "substance", "is_active"]
    list_filter = ["regulator", "source_date", ("substance", admin.RelatedOnlyFieldListFilter), "is_active"]
    search_fields = ["name", "brand", "norm"]
    autocomplete_fields = ["substance"]     # OD-3: the substance the notice names


@admin.register(MedicineProduct)
class MedicineProductAdmin(admin.ModelAdmin):
    """IC-9: medicine entries (facts from a Bangladeshi drug database page). Never add one without its source page and date."""

    list_display = ["brand", "form", "strength", "company", "checked_on", "is_active"]
    list_filter = ["form", "checked_on", "is_active"]
    search_fields = ["brand", "brand_key", "company"]
    readonly_fields = ["brand_key", "seed_key"]


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    """IC-8: a new research group is a new row here, or one more name in a row's research groups."""

    list_display = ["key", "name_en", "name_bn", "application", "personal_verdict", "under_3", "whitening"]
    list_filter = ["application", "personal_verdict", "under_3", "whitening"]
    search_fields = ["key", "name_en", "name_bn"]
    KEEP = "other"          # the importer's fallback for a row with no category

    def get_readonly_fields(self, request, obj=None):
        # Review D1: products store the key, so it is set once, when the row is added.
        readonly = list(super().get_readonly_fields(request, obj))
        return readonly + ["key"] if obj is not None else readonly

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.key == self.KEEP:
            return False
        return super().has_delete_permission(request, obj)

    def delete_queryset(self, request, queryset):
        """The bulk "delete selected" action keeps "other" too."""
        if queryset.filter(key=self.KEEP).exists():
            self.message_user(request, f'The "{self.KEEP}" category is kept: imports fall back to it.', level="warning",
                              fail_silently=True)
        super().delete_queryset(request, queryset.exclude(key=self.KEEP))


@admin.register(ChildSafetyRule)
class ChildSafetyRuleAdmin(admin.ModelAdmin):
    """IC-8: the EU rules for products for children under 3. Each needs its source and date."""

    list_display = ["code", "source_name", "source_date", "annex_ref", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["code", "reason", "source_name"]


@admin.register(ClashRule)
class ClashRuleAdmin(admin.ModelAdmin):
    """F1 (My Shelf): the clash rules, as data. Each needs its source; PROVISIONAL until the dermatologist signs it."""

    list_display = ["code", "group_a", "group_b", "min_products", "when", "level", "provisional", "is_active"]
    list_filter = ["is_active", "provisional", "when"]
    search_fields = ["code", "title", "text", "source_name"]


@admin.register(ProductSuggestion)
class ProductSuggestionAdmin(admin.ModelAdmin):
    """IC-6: the review queue. Check the label, then add or fix the Product by hand and mark the suggestion."""

    list_display = ["name", "brand", "kind", "product", "status", "created_at"]
    list_filter = ["status", "kind"]
    search_fields = ["name", "brand"]
    readonly_fields = ["kind", "product", "brand", "name", "inci_text", "note", "user", "created_at"]
    fields = readonly_fields + ["status", "reviewed_at"]
    actions = ["mark_added", "mark_rejected"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Mark as added / fixed")
    def mark_added(self, request, queryset):
        from django.utils import timezone
        for kind, status in (("new", "added"), ("correction", "fixed")):
            queryset.filter(kind=kind).update(status=status, reviewed_at=timezone.now())

    @admin.action(description="Mark as rejected")
    def mark_rejected(self, request, queryset):
        from django.utils import timezone
        queryset.update(status="rejected", reviewed_at=timezone.now())
