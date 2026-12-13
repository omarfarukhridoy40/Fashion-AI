import json
import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import DatabaseError
from django.db.models import Q
from django.conf import settings

from core.demo import show_demo_products
from django.http import Http404, HttpResponseRedirect, QueryDict
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .logic import run_skin_engine
from .masks import get_mask_recommendations
from .goals import build_goal_roadmap, get_goal_choices
from .routine import build_three_phase_plan
from .db_access import get_ingredient_db
from .localize import localize, localize_text
from .catalogue import host_fits_shop, match_products, safe_shop_url, with_affiliate
from .product_suggestions import go_target, suggestions_for
from metrics.models import record

from .camera_scans import save_scan
from .models import CameraScan, Product, ProductClick, QuizStepCount, ShopAffiliate, UserSkinProfile
from doctor.services import delete_patient_data
from fashion.services import delete_fashion_data
from user.marketing import opt_out as marketing_opt_out
from .throttles import anonymous_save_allowed, click_counted
from django.utils.translation import gettext, gettext_lazy

logger = logging.getLogger(__name__)


# Budget tiers ordered cheapest-first — the BD audience is budget-conscious, so we
# surface the lowest tier first. Anything unexpected sorts last (via .get default).

# Skin states that mark a user as sensitivity-restricted. Mirrors masks.py exactly
# so product filtering and mask filtering use the SAME authoritative signal.
_SENSITIVITY_STATES = {"Sensitized", "Compromised Barrier"}


def _user_is_sensitivity_restricted(result):
    """
    Mirror masks.py: a user is sensitivity-restricted if a "Sensitized" or
    "Compromised Barrier" skin state is present, OR "sensitivity" is a top concern.
    Using the same signal keeps product and mask gating consistent.
    """
    state_names = {s.get("state") for s in result.get("skin_states", [])}
    if state_names & _SENSITIVITY_STATES:
        return True
    return "sensitivity" in (result.get("top_concerns") or [])


def _attach_product_matches(result):
    """
    Attach curated Product recommendations to the result, grouped by ingredient (L-4: skin/catalogue.py rules).

    Read-only. A product matches on ANY of its ingredient keys, the user's skin type, sensitivity and (decision 8)
    its own pregnancy_safe flag. Demo rows are shown only with DEBUG on. Ingredients with no surviving product are
    omitted, so the template renders nothing for them: we never fabricate a product.

    Builds result["product_matches"] = [{"ingredient_key", "ingredient_label", "products": [<Product>, ...]}, ...]
    """
    keys = (result.get("recommendation") or {}).get("ingredient_keys") or []
    if not keys:
        result["product_matches"] = []
        return result

    # ONE query: the main key, or any of the extra keys (a JSON array of strings; Postgres ?|).
    products = list(Product.objects.filter(is_active=True, is_recommendable=True).filter(Q(ingredient_key__in=keys) | Q(ingredient_keys__has_any_keys=keys)))
    groups = match_products(keys, products, result.get("skin_type", ""), sensitive=_user_is_sensitivity_restricted(result),
                            pregnant=bool(result.get("pregnancy_filter")), show_demo=show_demo_products())
    ingredient_db = get_ingredient_db()
    result["product_matches"] = [
        {"ingredient_key": key, "ingredient_label": (ingredient_db.get(key) or {}).get("label") or key, "products": groups[key]}
        for key in keys if groups.get(key)
    ]
    return result


def product_go(request, pk):
    """
    P-1: /go/<id>/ records one click (the product, the time and the user id if signed in; nothing else), then
    redirects to the shop with the affiliate tag added when one is set (admin first, then AFFILIATE_TAGS).
    """
    # Review L13, BIZ-1: an imported product clicks out only while it passes every user-independent suggestion rule
    # (a full checked list, nothing marked Caution, active, not hidden, a price and a shop link).
    product = Product.objects.filter(pk=pk, is_active=True).first()
    if product is None or (product.is_demo and not show_demo_products()):
        raise Http404
    link = product.buy_link if product.is_recommendable else go_target(product)
    if not safe_shop_url(link):
        raise Http404
    # Review M3/M4: count a GET once per client and product in 10 minutes; a failed log never blocks the shop.
    if request.method == "GET" and click_counted(request, product.pk):
        record("product_click")
        try:
            ProductClick.objects.create(product=product, user=request.user if request.user.is_authenticated else None)
        except DatabaseError:
            logger.exception("P-1: product click not logged")
    tag = ("", "")
    if host_fits_shop(link, product.shop):        # review M1: a shop's tag only on its own hosts
        tag = ShopAffiliate.objects.filter(shop=product.shop, active=True).values_list("param", "value").first()
        if tag is None:
            env_tag = (getattr(settings, "AFFILIATE_TAGS", {}) or {}).get(product.shop)
            env_tag = env_tag if isinstance(env_tag, dict) else {}
            tag = (str(env_tag.get("param", "")), str(env_tag.get("value", "")))
    response = HttpResponseRedirect(with_affiliate(link, *tag))
    response["Cache-Control"] = "no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def _optional_url(name):
    """
    The URL for a route name, or None if the route doesn't exist yet. E-2: the
    doctor booking route arrives in Sprint 4; never {% url %} a missing route.
    The route must take no arguments (e.g. a doctor listing page); one that needs
    arguments raises NoReverseMatch here and the button stays hidden.
    """
    try:
        return reverse(name)
    except NoReverseMatch:
        return None


def _run_full_analysis(post_data, user=None):
    """
    Run the skin engine and attach the full enrichment every template expects.

    This is the single source of orchestration shared by skin_form (POST) and
    confirm_result (POST). It replaces the identical block that was previously
    duplicated in both views.

    On engine validation failure run_skin_engine returns a dict with
    "error": True (and none of the analysis keys), so we return that dict
    untouched and let the caller re-render the form. On success we enrich the
    result with goal_roadmap, masks, three_phase_plan and selected_goals.
    """
    result = run_skin_engine(post_data)

    # Missing required fields -> the engine returns an error dict that does NOT
    # contain top_concerns / skin_type / etc. The enrichment below reads those
    # keys, so we must bail out before touching them.
    if result.get("error"):
        return result

    # getlist keeps EVERY selected goal, not just the last one (multi-select).
    selected_goals = post_data.getlist("skin_goals")

    # E-2 (D-2): a red-flag result gets no goal actives and no masks.
    red_flag = result.get("red_flag")
    goal_roadmap = [] if red_flag else build_goal_roadmap(
        selected_goals=selected_goals,
        top_concerns=result["top_concerns"],
        # E-6: any phased routine (barrier state or concern conflict) holds
        # goal actives until the skin is stable.
        phased=result["phased_reason"] is not None,
        # E-15: the question or the free text switches the pregnancy filter on.
        pregnant=bool(result.get("pregnancy_filter")),
        # E-16: redness or burning drops exfoliating acids from the roadmap.
        reactive=bool(result.get("reactive_filter")),
    )

    masks = [] if red_flag else get_mask_recommendations(
        skin_type=result["skin_type"],
        top_concerns=result["top_concerns"],
        skin_states=result["skin_states"],
    )

    # Dehydration drives phase messaging — compute it once from the states list.
    has_dehydration = any(s["state"] == "Dehydrated" for s in result["skin_states"])

    # E-2: a red-flag result has no phases (its basics routine is the whole plan).
    three_phase_plan = None if red_flag else build_three_phase_plan(
        skin_type=result["skin_type"],
        skin_states=result["skin_states"],
        top_concerns=result["top_concerns"],
        conflict_detected=result["conflict_detected"],
        recommendation=result["recommendation"],
        goal_roadmap=goal_roadmap,
        has_dehydration=has_dehydration,
    )

    # Attach the enrichment that confirm.html and result.html render.
    result["goal_roadmap"] = goal_roadmap
    result["masks"] = masks
    result["three_phase_plan"] = three_phase_plan
    result["selected_goals"] = selected_goals
    # DR-5: the dermatologist link is on every result; the reason picks the wording
    # (red flag: "Book a dermatologist"; low confidence: "Not sure? Talk to one"; else a quiet card).
    result["book_dermatologist_url"] = _optional_url("book_dermatologist")
    confidence_level = (result.get("confidence") or {}).get("level")
    result["dermatologist_reason"] = "red_flag" if red_flag else ("low_confidence" if confidence_level == "low" else "always")

    # DR-6: a doctor's changes to this user's routine go on top of the engine, every time
    # (fresh, regenerated, web and API), and before product matching so a removed step
    # loses its products and a doctor's own step never gets a made-up product.
    if user is not None and getattr(user, "is_authenticated", False):
        from doctor.services import apply_doctor_changes
        apply_doctor_changes(result, user)

    # Attach curated Product matches. Done here on the SUCCESS path so BOTH
    # confirm_result (fresh) and my_routine (regenerated) get products with no
    # extra wiring at either call site.
    _attach_product_matches(result)

    return result


# Follow-up 5: the questionnaire version stored with each new profile (SA-3 / RS-11 form).
QUESTIONNAIRE_VERSION = "2026-12"

# S-10 (D-6, decision 3): the consent text on the questionnaire. Bump the
# version whenever the wording in skin_form.html changes.
# S-12 (decision 8): "kept for 90 days" wording, 9 Dec 2026.
# S8-7 (owner decision 8): answers kept without identity, personal data deleted on request, the booked doctor, 11 Dec 2026.
# DF-1: the camera numbers kept to show progress, and kept without identity after a deletion, 12 Dec 2026.
# Healthcare review L13 (12 Dec 2026): "that copy can't be traced back to me" -> "that copy is not linked to me". The meaning
# (an anonymised copy kept after a deletion) is the same, but the wording in skin_form.html changed, so the version is bumped
# as the rule above says; 2026-12-5 names the same keeping as 2026-12-4 and is in both KEEP lists.
# skin.anonymise.KEEP_CONSENT_VERSIONS must list every version whose text names the anonymised keeping
# (and SCAN_KEEP_CONSENT_VERSIONS every version that names it for the camera numbers).
CONSENT_VERSION = "2026-12-5"
# OD-1 (owner decision N-18d, 12 Dec 2026): the dashboard box says "that copy is not linked to me" (was "can't be traced back
# to me"); the same keeping, new wording, so a new version that is in KEEP_CONSENT_VERSIONS (as DF-1's L13 change).
DASHBOARD_CONSENT_VERSION = "2026-12-5d"     # healthcare review L8: the dashboard box has its own wording
CONSENT_REQUIRED_MESSAGE = gettext_lazy(
    "Please tick the box to agree that we may use your answers to suggest a routine. "
    "We need it before we can analyse your skin."
)
# SEC-1 LOW-1 (closed in F1): each web consent form sends the version of the text it showed (a hidden consent_version).
# A page opened before a deploy that changed the wording sends the old version: nothing is stored, and the text is shown again.
CONSENT_CHANGED_MESSAGE = gettext_lazy(
    "The consent text has changed since this page was opened. Please read it again and tick the box."
)


ANON_NOT_SAVED_NOTE = gettext_lazy(
    "We showed your result but didn't save it, because many results were sent from your network recently. "
    "Sign in to keep your routine."
)


def _has_consent(post, version=CONSENT_VERSION):
    """
    S-10: the consent box was ticked (the questionnaire's re-posts through the confirm page), and (SEC-1 LOW-1) under the
    text this deploy shows: the form's hidden consent_version is the current version.
    """
    return post.get("consent") == "yes" and post.get("consent_version") == version


def consent_versions(request):
    """Context processor (SEC-1 LOW-1): the versions the consent forms send with the text they show."""
    return {"consent_versions": {"questionnaire": CONSENT_VERSION, "dashboard": DASHBOARD_CONSENT_VERSION}}


def _consent_message(post):
    return CONSENT_CHANGED_MESSAGE if post.get("consent") == "yes" else CONSENT_REQUIRED_MESSAGE


def _consent_error(request):
    return render(request, "skin_profile/skin_form.html", {
        "form_error":   _consent_message(request.POST),
        "goal_choices": get_goal_choices(),
    })


# Follow-up 4 (security): raw_input stores only the questionnaire's own fields
# (plus legacy `sleep` for replays), at most RAW_INPUT_MAX_VALUES values each and
# RAW_INPUT_MAX_VALUE_CHARS characters per value. Anything else in the POST is dropped.
RAW_INPUT_FIELDS = (
    "after_wash", "after_hours", "pores", "flaky", "reaction", "experience", "age_group", "sun_exposure",
    "mark_tendency", "pregnancy", "concerns", "skin_goals", "plain_text_input", "sleep",
    # FC-4: the camera bands (never the photo) so a saved routine regenerates the same way.
    "camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone",
    # FA-2: the camera's skin-depth band, kept only to prefill the Fashion palette.
    "camera_skin_depth",
)
RAW_INPUT_MAX_FIELDS = len(RAW_INPUT_FIELDS)
RAW_INPUT_MAX_VALUES = 12
RAW_INPUT_MAX_VALUE_CHARS = 1000


# SG-1 (decision 5): fields the result page re-posts with "Set your goals" (the answers, without the old goals).
GOAL_FORM_FIELDS = tuple(f for f in RAW_INPUT_FIELDS if f != "skin_goals")


def _goal_form(answers, red_flag=False, low_confidence=False):
    """
    SG-1: the "Set your goals" card on the result page. It re-posts the user's own answers (one hidden input per
    value, getlist) with the chosen goals through confirm_result, so the analysis, the save and the anonymous rate
    limit are exactly the quiz's. None for a red-flag result: goals are held back until a dermatologist has seen it.
    """
    if red_flag:
        return None
    capped = _capped_raw_input(answers)        # review L4: the same caps as the saved answers
    hidden = [(key, value) for key in GOAL_FORM_FIELDS for value in capped.get(key, [])]
    return {"answers": hidden, "selected": answers.getlist("skin_goals"), "choices": get_goal_choices(),
            "low_confidence": low_confidence}


def result_suggestions(request, result, answers):
    """BIZ-1: the checked products for each step and goal of this result (the signed-in owner's avoid list counts too)."""
    from .checker_views import my_avoid_keys            # local: checker_views reaches skin.views through trend_views
    return suggestions_for(result, answers, _user_is_sensitivity_restricted(result), my_avoid_keys(request.user))


def _result_response(request, result, answers):
    """The result page, with the goals card; never cached (it carries the user's answers: SG-1 healthcare review 4)."""
    form = _goal_form(answers, bool(result.get("red_flag")), result.get("confidence_level") == "low")
    response = render(request, "skin_profile/result.html", dict(localize(result), goal_form=form,
                                                                suggestions=result_suggestions(request, result, answers)))
    response["Cache-Control"] = "no-store"
    return response


def _capped_raw_input(post):
    """The questionnaire fields of a POST as a dict-of-lists (getlist), within the caps above."""
    return {
        key: [value[:RAW_INPUT_MAX_VALUE_CHARS] for value in post.getlist(key)[:RAW_INPUT_MAX_VALUES]]
        for key in RAW_INPUT_FIELDS
        if key in post
    }


def record_quiz_finished(post):
    """L-2: a finished questionnaire, and how many questions were answered "Not sure" (counts only)."""
    record("quiz_finished")
    record("not_sure_answer", sum(1 for _key, values in post.lists() for value in values if value == "unsure"))


def _persist_skin_profile(request, result, post=None):
    """
    Persist a confirmed, successful analysis to UserSkinProfile.

    Called ONLY from confirm_result on the success path — never on the
    confirm.html render path and never when the engine returned an error.

    Field mapping uses the keys verified in skin/logic.py run_skin_engine():
      skin_type          -> result["skin_type"] (str)
      skin_states        -> json.dumps(result["skin_states"]) (list of dicts)
      top_concerns       -> comma-joined result["top_concerns"] (concern keys)
      primary_concern    -> first / highest-priority concern key
      conflict_detected  -> result["conflict_detected"] (a conflicting concern pair)
      is_phased          -> result["phased_reason"] is not None (E-6 triggers)
      phased_reason      -> result["phased_reason"] or ""
      questionnaire_version -> QUESTIONNAIRE_VERSION
      raw_input          -> verbatim questionnaire submission as a dict-of-lists

    `post` is the QueryDict the analysis ran on; it defaults to request.POST.
    API-1 passes the QueryDict it built from the JSON body.
    """
    post = request.POST if post is None else post
    # Defensive guard: never write a failed analysis, even if mis-called, and
    # never store answers without the S-10 consent.
    if result.get("error") or not _has_consent(post):
        return False

    # top_concerns is already ordered highest-priority-first by the engine.
    top_concerns = result.get("top_concerns", []) or []
    primary_concern = top_concerns[0] if top_concerns else ""

    # Lossless snapshot of the raw questionnaire submission, kept so a later
    # "View full routine" brief can rebuild a QueryDict from it and re-run the
    # engine to regenerate the full routine on demand (we store INPUT, not output).
    #
    # getlist() keeps every value of multi-value fields (concerns, skin_goals).
    # Never use request.POST.dict() / dict(request.POST): those keep one value per
    # key (the Brief 01 bug). Only questionnaire fields are kept, within the caps
    # (follow-up 4), so csrfmiddlewaretoken, confirmed and unknown keys are dropped.
    raw_input = _capped_raw_input(post)

    defaults = {
        "skin_type":         result.get("skin_type", ""),
        # JSON keeps the full {state, reason, priority} dicts for the dashboard.
        "skin_states":       json.dumps(result.get("skin_states", [])),
        # Comma-separated concern keys — a consistent, parseable label list.
        "top_concerns":      ",".join(top_concerns),
        "primary_concern":   primary_concern,
        # Follow-up 5: conflict_detected is the concern-pair flag again; the plan
        # mode is stored separately (the dashboard line reads is_phased).
        "conflict_detected": bool(result.get("conflict_detected")),
        # DR-5: the dashboard badge for a result with a red flag.
        "red_flag":          bool(result.get("red_flag")),
        "is_phased":         result.get("phased_reason") is not None,
        "phased_reason":     result.get("phased_reason") or "",
        "questionnaire_version": QUESTIONNAIRE_VERSION,
        # S-10: the consent ticked on this submission, and when it was saved.
        "consent_version":   CONSENT_VERSION,
        "consent_given_at":  timezone.now(),
        # Lossless raw input; on re-analysis it is overwritten with the latest
        # submission, which is the correct behaviour.
        "raw_input":         raw_input,
        # routine_start_date is intentionally NOT set here — it is owned by the
        # start_routine action. Omitting it leaves new rows null and preserves any
        # existing value when a returning user re-analyses.
    }

    # SG-1 review M1: a "Set your goals" update keeps the consent record of the row it updates (the version the
    # user actually agreed to, and when); only a new row takes this submission's consent.
    create_defaults = dict(defaults)
    if post.get("goals_update") == "1":
        defaults = {k: v for k, v in defaults.items() if k not in ("consent_version", "consent_given_at")}

    if request.user.is_authenticated:
        # Authenticated users key on the account so re-analysis updates the same
        # row instead of stacking new ones. Preferring linked_user means we never
        # write a second anonymous row for someone who is logged in.
        UserSkinProfile.objects.update_or_create(
            linked_user=request.user,
            defaults=defaults,
            create_defaults=create_defaults,
        )
        owner = {"user": request.user}
    else:
        # session_key can be None until the session is saved — force a save so we
        # have a stable key to attach the anonymous profile to.
        if not request.session.session_key:
            request.session.save()

        UserSkinProfile.objects.update_or_create(
            linked_user=None,
            session_key=request.session.session_key,
            defaults=defaults,
            create_defaults=create_defaults,
        )
        owner = {"session_key": request.session.session_key}
    # DF-1: the camera scan's numbers, under the consent ticked on this submission only (a goals update keeps an
    # older consent, so it never keeps a scan). Security review S1: the box itself is passed, and save_scan checks it.
    if post.get("goals_update") != "1":
        save_scan(post, consent=post.get("consent"), consent_version=CONSENT_VERSION, **owner)
    record("result_saved")
    return True


def skin_form(request):
    """
    Main skin analysis form.

    GET  -> render the empty questionnaire.
    POST -> run the full analysis and ALWAYS show the confirmation screen.
            On engine error, re-render the form with the error message.

    The old "confirmed" branch is gone: confirm_result is now the single path
    that renders result.html and writes to the database.
    """
    goal_choices = get_goal_choices()

    if request.method == "POST":
        # S-10: the analysis processes health data, so it needs the consent box.
        if not _has_consent(request.POST):
            return _consent_error(request)

        result = _run_full_analysis(request.POST, user=request.user)

        # Missing required answers — show the form again with the engine message.
        if result.get("error"):
            return render(request, "skin_profile/skin_form.html", {
                "form_error":   localize_text(result["message"]),
                "goal_choices": goal_choices,
            })

        # CAM-1: aggregate drop-off count (no personal data).
        QuizStepCount.bump("confirm")
        record_quiz_finished(request.POST)
        # Success always goes to the confirmation screen first.
        return render(request, "skin_profile/confirm.html", localize(result))

    return render(request, "skin_profile/skin_form.html", {
        "goal_choices": goal_choices,
    })


def confirm_result(request):
    """
    Confirmation handler — the user clicked "Yes, show my routine".

    Re-runs the full analysis from the re-posted fields, persists the confirmed
    profile, then renders the final result page. This view is the single source
    of truth for both the confirmed render and the DB write.
    """
    if request.method == "POST":
        if not _has_consent(request.POST):
            return _consent_error(request)

        result = _run_full_analysis(request.POST, user=request.user)

        # If the re-posted data somehow fails validation, fall back to the form.
        if result.get("error"):
            return render(request, "skin_profile/skin_form.html", {
                "form_error":   localize_text(result["message"]),
                "goal_choices": get_goal_choices(),
            })

        # Persist only on the confirmed success path. S-12: anonymous saves are
        # limited per IP; over the limit the result is shown but not kept.
        if request.user.is_authenticated or anonymous_save_allowed(request):
            _persist_skin_profile(request, result)
        else:
            result = dict(result, not_saved_note=ANON_NOT_SAVED_NOTE)
        QuizStepCount.bump("result")

        return _result_response(request, result, request.POST)

    return render(request, "skin_profile/skin_form.html", {
        "goal_choices": get_goal_choices(),
    })


@login_required
def my_routine(request):
    """
    Regenerate the user's saved routine WITHOUT re-running the quiz.

    Rebuilds the original QueryDict from the profile's stored raw_input and
    reuses _run_full_analysis, so the regenerated result is identical to the
    original analysis. This is read-only: it does NOT persist (re-writing would
    be redundant and could clobber routine_start_date semantics).
    """
    profile = UserSkinProfile.objects.filter(linked_user=request.user).first()
    # S-11: answers saved before consent existed are not used until the user agrees.
    if profile is not None and not profile.has_consent:
        messages.info(request, gettext("Please agree to the use of your saved answers first."))
        return redirect("dashboard")

    result = _regenerate_result(profile)
    # No profile, an empty raw_input (a pre-Brief-01.5 row that never
    # re-analysed) or one that fails validation -> send them to the quiz.
    if result is None:
        return redirect("skin_form")

    return _result_response(request, result, profile_answers(profile))


def profile_answers(profile):
    """
    The exact QueryDict the engine originally consumed, rebuilt from raw_input. setlist preserves multi-value
    fields, so .getlist("skin_goals"/"concerns") returns every value and a regenerated routine matches the original.
    """
    qd = QueryDict("", mutable=True)
    for key, values in (profile.raw_input or {}).items():
        qd.setlist(key, values if isinstance(values, list) else [values])
    return qd


def _regenerate_result(profile):
    """
    Re-run the full analysis from a saved profile's raw_input (shared by
    my_routine and the API-1 profile endpoint). None when there is nothing to
    regenerate from or the stored answers no longer validate.
    """
    if profile is None or not isinstance(profile.raw_input, dict) or not profile.raw_input:
        return None
    # S-11: never regenerate from answers saved without consent.
    if not profile.has_consent:
        return None

    result = _run_full_analysis(profile_answers(profile), user=profile.linked_user)
    return None if result.get("error") else result


@login_required
def start_routine(request):
    """
    Stamp routine_start_date = now() on the user's profile.

    Used by both the "Start Routine" and "Restart" buttons on the dashboard.
    POST-only: it mutates state, so a GET simply falls through to the dashboard
    redirect without writing anything.
    """
    if request.method == "POST":
        profile = UserSkinProfile.objects.filter(linked_user=request.user).first()
        # S-11: a profile saved without consent is not used, so it is not started either.
        if profile is not None and profile.has_consent:
            profile.routine_start_date = timezone.now()
            # Narrow write — only the two columns we touch. "updated_at" must be
            # listed explicitly: auto_now only fires for fields named in
            # update_fields on a partial save.
            profile.save(update_fields=["routine_start_date", "updated_at"])

    return redirect("dashboard")


def stamp_consent(user):
    """S-11: record consent (current version, now) on the user's profiles that lack it. Returns how many."""
    return UserSkinProfile.objects.filter(linked_user=user).filter(
        Q(consent_version="") | Q(consent_given_at__isnull=True),
    ).update(consent_version=DASHBOARD_CONSENT_VERSION, consent_given_at=timezone.now())


@login_required
@require_POST
def give_consent(request):
    """S-11 (decision 5): the user agrees that their earlier answers may be used."""
    if _has_consent(request.POST, DASHBOARD_CONSENT_VERSION):
        stamp_consent(request.user)
        return redirect("my_routine")
    messages.error(request, _consent_message(request.POST))
    return redirect("dashboard")


def _delete_shelf_data(user):
    from shelf.services import delete_shelf_data      # local: shelf imports the checker, which imports these views
    return delete_shelf_data(user)


def _delete_growth_data(user):
    from growth.challenge_services import delete_growth_data   # local: growth imports skin views
    return delete_growth_data(user)


@login_required
@require_POST
def delete_my_data(request):
    """
    S-10 (D-6): delete every skin profile of the logged-in user (answers, free
    text, pregnancy answer, routine start). The account itself stays. POST only,
    CSRF-protected; the dashboard asks for confirmation first.
    """
    deleted, _ = UserSkinProfile.objects.filter(linked_user=request.user).delete()
    deleted += CameraScan.objects.filter(user=request.user).delete()[0]     # DF-1: anonymised or deleted (skin.apps)
    deleted += delete_fashion_data(request.user)   # Sprint 4 security review H1: body measurements go too
    deleted += delete_patient_data(request.user)   # DR-2: consultation bookings, shared results and photos
    deleted += _delete_growth_data(request.user)   # GR-2: the Glow Challenge, its check-ins and photos
    deleted += _delete_shelf_data(request.user)    # F1 + F2: My Shelf (items, reactions, avoid list, patch tests); no copy kept
    ProductClick.objects.filter(user=request.user).update(user=None)   # P-1: clicks stay as counts, unlinked
    marketing_opt_out(request.user)                # DF-4 (N-7): no email is kept for marketing after deletion
    if deleted:
        messages.success(request, gettext("Your saved data has been deleted."))
    else:
        messages.info(request, gettext("There was no saved data to delete."))
    return redirect("dashboard")
