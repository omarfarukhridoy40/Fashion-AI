# =============================================================================
# logic.py  —  Skin Analysis Engine
#
# This file does one job: take a user's form answers and produce a
# personalized skincare recommendation.
#
# It runs in 13 steps, called in order by run_skin_engine() at the bottom.
# Every function is documented. Every decision has a comment explaining why.
# =============================================================================

import re
import unicodedata

from .red_flag_words import MOLE_OR_SORE_WORDS, mole_or_sore_signs
from .db_access import (
    get_ingredient_db,
    get_concern_timelines,
    get_conflict_pairs,
    get_avoid_map,
    get_plain_text_keywords,
    get_next_goals,
)


# =============================================================================
# SECTION 1 — SIGNAL WEIGHTS
#
# Not all questions are equally reliable.
# These numbers control how much weight each answer carries.
# Higher number = stronger signal = more influence on the result.
# =============================================================================

SIGNAL_WEIGHTS = {
    "after_hours": 3,   # How skin behaves 3 hours after washing — strongest signal
    "after_wash":  2,   # How skin feels immediately after washing — medium signal
    "pores":       2,   # Pore visibility — medium signal
    "flaky":       2,   # Dry patches — medium signal (only trusted when oil is low)
    "reaction":    3,   # How skin reacts to new products — strongest signal
    "sleep":       1,   # Hours of sleep — weakest signal, lifestyle only
    "user_select": 3,   # Concern the user explicitly selected — strong signal
    "plain_text":  2,   # Keyword found in the user's written description — medium
    "age_signal":  2,   # Age-based concern boost — medium
}

# FC-4: the camera check is its own signal source. The phone measures the face
# and the server turns the numbers into bands (skin/camera.py); the bands arrive
# here as plain form fields. Weights stay below the user's own answers because
# the thresholds are provisional until FC-5 validates them, and redness in
# particular is harder to measure on brown skin.
CAMERA_FIELDS = {
    "oiliness":     "camera_oiliness",
    "redness":      "camera_redness",
    "dark_circles": "camera_dark_circles",
    "uneven_tone":  "camera_uneven_tone",
}
CAMERA_BANDS = ("none", "mild", "marked")
CAMERA_WEIGHTS = {"none": 0, "mild": 1, "marked": 2}
# The concern score each camera signal adds to.
CAMERA_SCORE_KEYS = {
    "oiliness":     "oiliness",
    "redness":      "sensitivity",
    "dark_circles": "dark_circles",
    "uneven_tone":  "pigmentation",
}
# Camera + 3 questions mode has no "after a few hours" answer: the photo's shine
# stands in for it.
# Capped at "oily_tzone" (healthcare review): one photo has no time anchor, and
# shine from moisturiser, sunscreen, sweat or a lamp must not stand in for the
# strongest oil answer.
CAMERA_AFTER_HOURS = {"none": "normal", "mild": "oily_tzone", "marked": "oily_tzone"}
# CAM-1 (Sprint 3 decision 2): no shine in the photo is not evidence of normal
# skin (a camera can't see dryness), so only shine stands in; with no shine the
# after-hours question is asked. "none" above is only the confirm-screen
# suggestion when the user described very oily skin.
CAMERA_STAND_IN_BANDS = ("mild", "marked")
# CAM-1 (Sprint 3 decision 1): the camera is cautious-only until FC-5 validates
# it. Only redness (which makes a routine gentler through the sensitivity
# score) adds to a score; shine, under-eye darkness and uneven tone are shown
# and drive the "Keep or change?" prompts, but never raise a score that adds an
# active ingredient.
CAMERA_SCORING_SIGNALS = ("redness",)
# Ingredients that never count as "an active" for the cautious-only guarantee:
# hydrators, barrier repair and sunscreen.
CAMERA_GENTLE_KEYS = frozenset({"hyaluronic_acid", "glycerin", "ceramides", "centella", "panthenol", "spf"})
CAMERA_CAUTIOUS_NOTE = (
    "Your photo's readings are shown, but on their own they don't add active ingredients "
    "until the camera check has been tested on more skin tones."
)
# CAM-1 healthcare re-review (issue 1): when the photo shows redness and the
# guard falls back to the camera-free routine, say how to start it gently. The
# choice between this and a barrier-first plan is open for the owner and the
# dermatologist.
CAMERA_REDNESS_FALLBACK_NOTE = (
    "Your photo shows some redness. Patch-test each new product on a small area for a few days, "
    "start any active ingredient two or three nights a week, and stop it if your skin stings or turns red."
)

# CAM-1 (owner's note on decision 1): every quiz question offers "Not sure".
# It counts as skipped: lower confidence and a face-scan suggestion. For the two
# required questions the answer is kept and scored as neutral (PROVISIONAL).
UNSURE = "unsure"
UNSURE_FIELDS = ("after_wash", "after_hours", "pores", "flaky", "reaction", "experience", "sun_exposure")
_AFTER_HOURS_OIL_LEVEL = {"dry": 0, "normal": 0, "oily_tzone": 1, "very_oily": 2}


# =============================================================================
# SECTION 2 — DATA STORES (loaded lazily from database via db_access.py)
#
# These used to be hardcoded Python dictionaries.
# They are now loaded from PostgreSQL via the db_access layer on first use.
# The format returned by each function is identical to the old dictionaries —
# so all engine functions below work without any changes.
#
# IMPORTANT: db_access functions are called INSIDE each function that needs
# them — NOT at module level. This prevents errors during Django startup
# before migrations have run. db_access.py caches results for 1 hour so
# calling these functions multiple times per request is free after the
# first call.
#
# SIGNAL_WEIGHTS stays hardcoded — it is a tuning parameter for developers,
# not content that a non-developer would edit through the admin panel.
# =============================================================================


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def _normalize_input(data):
    """
    Flatten form data into a plain dict the engine can read uniformly.

    QueryDict and plain dict are both supported. Single-value fields become
    SCALARS (so data.get('after_wash') == 'tight', never ['tight']). Multi-value
    fields ('concerns', 'skin_goals') are preserved as LISTS via getlist.

    WHY THIS EXISTS: in production the engine is always handed a Django QueryDict
    (skin/views.py calls run_skin_engine(request.POST); my_routine rebuilds a
    QueryDict). The old code did `dict(querydict)`, which yields {key: [value]} —
    EVERY value becomes a single-element list. Downstream scalar reads like
    data.get('after_wash') then returned ['tight'] instead of 'tight', so every
    string comparison (after_wash == 'tight', after_hours == 'very_oily', ...)
    failed and the engine misclassified real users to "Combination" with no skin
    states. Normalizing here fixes scalar reads while keeping multi-value fields
    intact, for both QueryDicts (production) and plain dicts (unit tests).
    """
    # Fields the engine reads as multi-select; everything else is single-value.
    multi = {"concerns", "skin_goals"}
    out = {}

    if hasattr(data, "getlist"):
        # QueryDict: getlist for multi fields (keeps every selected value),
        # get() for the rest (a scalar string, not a one-element list).
        for key in data.keys():
            if key in multi:
                out[key] = data.getlist(key)
            else:
                out[key] = data.get(key)
    else:
        # Plain dict: copy through; ensure multi fields are lists so _get_list and
        # downstream membership checks behave the same as for a QueryDict.
        for key, value in data.items():
            if key in multi and not isinstance(value, list):
                out[key] = [value] if value not in (None, "") else []
            else:
                out[key] = value

    return out


def _get_list(data, key):
    """
    Safely get a list of values from form data.

    Django form data uses QueryDict which has a getlist() method for
    multi-select fields (like checkboxes). Plain Python dicts do not.
    This function handles both cases so the engine works in tests too.
    """
    if hasattr(data, "getlist"):
        # Django QueryDict — use getlist to get all selected values
        return data.getlist(key)

    # Plain Python dict (used in unit tests)
    value = data.get(key, [])

    if isinstance(value, list):
        return value

    if value:
        return [value]

    return []


def _add_serum(serum_list, instruction, ingredient_key):
    """
    Add a serum step to the morning or night serum list.

    Looks up the ingredient in the database to get the 'why' text.
    If the ingredient is not found, uses an empty string for why.
    """
    ingredient_db = get_ingredient_db()
    ingredient_data = ingredient_db.get(ingredient_key, {})
    why_text = ingredient_data.get("why", "")

    serum_list.append({
        "instruction": instruction,
        "ingredient":  ingredient_key,
        "why":         why_text,
    })


def _has_serum(serum_list, ingredient_key):
    """True if a serum with this ingredient key is already in the list."""
    return any(serum["ingredient"] == ingredient_key for serum in serum_list)


def _unique(items):
    """De-duplicate, keeping first-seen order."""
    seen = []
    for item in items:
        if item not in seen:
            seen.append(item)
    return seen


def _step_keys(steps):
    """Ingredient keys of a step list, in step order, without blanks or repeats."""
    return _unique([step["ingredient"] for step in steps if step.get("ingredient")])


def _build_avoid_list(top_concerns):
    """
    Build the list of ingredients the user should avoid.

    Goes through each of the user's top concerns and collects
    all the things to avoid from AVOID_MAP.
    Uses a set to make sure nothing appears twice.
    """
    avoid_map = get_avoid_map()
    avoid_items = []
    already_added = set()

    for concern in top_concerns:
        items_for_this_concern = avoid_map.get(concern, [])

        for item in items_for_this_concern:
            if item not in already_added:
                avoid_items.append(item)
                already_added.add(item)

    return avoid_items


# =============================================================================
# STEP 0 — INPUT VALIDATION
#
# Before running anything, check that the minimum required fields exist.
# If optional fields are missing, fill them with safe defaults.
# =============================================================================

# E-8: the quiz's age options. "unknown" is the default for a skipped question;
# it gets no age boosts and keeps the aging gate closed.
VALID_AGE_GROUPS = ("teen", "adult_20_27", "adult_28_35", "adult_35_plus")

# SA-3 (RS-11 Q6): dark-mark (PIH) tendency. "unsure" and anything else act as "fades".
VALID_MARK_TENDENCIES = ("none", "fades", "lingers", "unsure")

MARK_TENDENCY_NOTE = (
    "You said dark marks tend to stay for months after a spot heals. Daily sunscreen keeps marks from getting "
    "darker and helps them fade sooner, and gentle actives at low strength are less likely to leave new marks than strong ones."
)

# E-3 (D-3): optional pregnancy/breastfeeding answer. Only "yes" filters.
VALID_PREGNANCY_ANSWERS = ("yes", "no", "prefer_not")

# Follow-up 4 (security): free text is analysed only up to this many characters.
PLAIN_TEXT_MAX_CHARS = 1000
AGING_ELIGIBLE_AGE_GROUPS = ("adult_28_35", "adult_35_plus")


def validate_minimum_data(data):
    """
    Check that the two required fields are present.
    Fill in safe defaults for any missing optional fields.

    Returns a tuple of four values:
      is_valid          — True if the required fields are present
      missing_required  — list of required field names that are missing
      filled_data       — the data dictionary with defaults filled in
      confidence_penalty — how many optional fields were missing (used for display)
    """

    required_fields = ["after_wash", "after_hours"]

    # FC-4: in camera mode the photo's shine stands in for the after-hours answer.
    camera_after_hours = None
    if not data.get("after_hours") and data.get("camera_oiliness") in CAMERA_STAND_IN_BANDS:
        camera_after_hours = CAMERA_AFTER_HOURS[data.get("camera_oiliness")]
    # SA-3 (RS-11): sleep left the quiz, so it is no longer recommended (no
    # confidence penalty); the engine still reads it when present (legacy rows).
    # mark_tendency and pregnancy are optional and never recommended.
    recommended_fields = ["pores", "flaky", "reaction", "experience", "age_group"]

    # Check which required fields are missing
    missing_required = []
    for field in required_fields:
        if not data.get(field) and not (field == "after_hours" and camera_after_hours):
            missing_required.append(field)

    # If any required field is missing, stop here
    if missing_required:
        return False, missing_required, None, 0

    # CAM-1: "Not sure" counts as skipped. A required question answered "Not
    # sure" stays answered (neutral in scoring) but costs the same confidence.
    unsure = [field for field in UNSURE_FIELDS if data.get(field) == UNSURE]

    # Check which recommended fields are missing
    # sun_exposure is optional (no penalty when skipped), but "Not sure" is said
    # to cost confidence, so it does (CAM-1 healthcare review L4).
    missing_recommended = [field for field in required_fields + ["sun_exposure"] if data.get(field) == UNSURE]
    for field in recommended_fields:
        if not data.get(field) or data.get(field) == UNSURE:
            missing_recommended.append(field)

    # Safe defaults for missing recommended fields
    defaults = {
        "pores":        "visible",
        "flaky":        "sometimes",
        "reaction":     "slight",
        "experience":   "basic",
        "age_group":    "unknown",   # E-8: was "adult_25_35", which is not a quiz option
        "concerns":     [],
        "sun_exposure": "medium_sun",
    }

    # Normalize FIRST: turn a QueryDict (or plain dict) into a plain dict whose
    # single-value fields are scalars and whose multi-value fields are lists.
    # This replaces the old `filled = dict(data)`, which flattened a QueryDict to
    # {key: [value]} and broke every downstream scalar comparison. The rest of the
    # engine reads filled_data exactly as before — it just now reads correct types.
    filled = _normalize_input(data)
    # after_hours_source is internal: a posted value is never trusted.
    filled.pop("after_hours_source", None)
    filled.pop("unsure_fields", None)
    filled["unsure_fields"] = unsure
    # S8-11 C5: internal, like after_hours_source; a posted value is never trusted.
    filled["reaction_unknown"] = "reaction" in missing_recommended
    for field in ("pores", "flaky", "reaction", "experience", "sun_exposure"):
        if filled.get(field) == UNSURE:
            filled[field] = ""
    if camera_after_hours:
        filled["after_hours"] = camera_after_hours
        filled["after_hours_source"] = "camera"
        # Camera mode never asks about pores: a "visible" default plus the photo's
        # shine would invent a Congested state.
        if not data.get("pores"):
            defaults["pores"] = "not_visible"

    for field in missing_recommended:
        if not filled.get(field):
            filled[field] = defaults.get(field, "")

    # E-8: any age the quiz does not offer (a stale "adult_25_35", a tampered
    # POST) is treated as unknown, so no age branch can misfire on it.
    if filled.get("age_group") not in VALID_AGE_GROUPS:
        filled["age_group"] = "unknown"

    # SA-3: optional dark-mark tendency; unanswered or unknown values are "unsure".
    if filled.get("mark_tendency") not in VALID_MARK_TENDENCIES:
        filled["mark_tendency"] = "unsure"

    # E-3: optional and never required; anything else counts as unanswered.
    if filled.get("pregnancy") not in VALID_PREGNANCY_ANSWERS:
        filled["pregnancy"] = ""

    # Each missing field reduces confidence slightly
    confidence_penalty = len(missing_recommended) * 5

    return True, missing_recommended, filled, confidence_penalty


# =============================================================================
# STEP 1 — PLAIN TEXT EXTRACTION
#
# Scan the user's free-text description for known skin concern keywords.
# =============================================================================

# Word characters, plus the whole Bengali block: Python's \w excludes combining
# marks, so without it a Bengali word like "দাগ" would split at its vowel sign.
_WORD_RE = re.compile(r"(?:[^\W_]|[ঀ-৿])+")
# Keyword phrases never span a sentence or clause break: "I'm 19 years old. Acne
# on my chin" must not read as the phrase "old acne".
_CLAUSE_RE = re.compile(r"[.!?;:,()\n]+")
# "old" right after an age ("19 years old acne", "19 yo") is the user's age, not
# "old acne" (healthcare review of Q1). Words are plural-folded: years -> year.
_AGE_WORDS = {"year", "yr", "yo", "y"}

PITTED_SCAR_NOTE = (
    "Some acne scars are small dips or holes in the skin. Creams and serums can't fill these in, "
    "so this routine won't make them go away. A skin doctor (dermatologist) has treatments that can help. "
    "Please don't try needles or derma-rollers at home. Your routine can still fade dark marks and help stop new scars."
)


def _fold_plural(word):
    """Fold a simple English plural to its singular ("pimples" -> "pimple", "patches" -> "patch")."""
    if len(word) > 4 and word.endswith(("ches", "shes", "sses", "xes")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def _nfc(text):
    return unicodedata.normalize("NFC", text)


# I18N-2 (healthcare review M2): Bangla adds case endings straight onto the word
# ("গর্ভাবস্থায়" = in pregnancy, "ব্রণের" = of acne). Like English plurals, they are
# folded on both sides of the match. Longest ending first; at least 2 letters stay.
_BANGLA_ENDINGS = tuple(sorted({_nfc(e) for e in ("গুলো", "গুলি", "দের", "এর", "ের", "য়", "র", "তে", "কে", "টা", "টি")}, key=len, reverse=True))
_BANGLA_WORD = re.compile(r"^[ঀ-৿]+$")


def _fold_bangla(word):
    if _BANGLA_WORD.match(word):
        for ending in _BANGLA_ENDINGS:
            if word.endswith(ending) and len(word) - len(ending) >= 2:
                return word[: -len(ending)]
    return word


def _words(text):
    # I18N-2: NFC so Bangla typed with decomposed vowel signs or nukta matches.
    return [_fold_bangla(_fold_plural(word)) for word in _WORD_RE.findall(_nfc(text).lower())]


def match_keywords(text, keywords_by_concern):
    """
    E-13: whole-word keyword matching with plural folding.

    Keywords and text are split into words and plurals folded, so "tired" never
    matches "red" and "dark spot" / "dark spots" are one keyword. The text is
    scanned left to right taking the LONGEST keyword phrase at each position and
    consuming its words, so "acne scars" counts as the pigmentation phrase, not
    also as bare "acne"; "tired eyes" counts once, as dark circles.

    Returns (detected, matched): {concern: distinct keywords matched} and
    [{keyword, maps_to}] with each keyword once, in order of first appearance.
    """
    index = {}
    for concern, keywords in keywords_by_concern.items():
        for keyword in keywords:
            phrase = tuple(_words(keyword))
            if phrase and phrase not in index:
                index[phrase] = (concern, keyword)
    if not text or not index:
        return {}, []

    longest = max(len(phrase) for phrase in index)
    detected = {}
    matched = []
    seen = set()
    for clause in _CLAUSE_RE.split(text):
        words = _words(clause)
        i = 0
        while i < len(words):
            for size in range(min(longest, len(words) - i), 0, -1):
                phrase = tuple(words[i:i + size])
                hit = index.get(phrase)
                if hit and phrase[0] == "old" and i > 0 and (words[i - 1] in _AGE_WORDS or words[i - 1].isdigit()):
                    hit = None
                if hit:
                    if hit not in seen:
                        seen.add(hit)
                        concern, keyword = hit
                        detected[concern] = detected.get(concern, 0) + 1
                        matched.append({"keyword": keyword, "maps_to": concern})
                    i += size
                    break
            else:
                i += 1
    return detected, matched


def extract_plain_text_signals(plain_text):
    """
    Look for skin concern keywords in the user's written description.

    Returns:
      detected  — dictionary of {concern: number_of_matches}
      matched   — list of {keyword, maps_to} for the confirmation screen
    """

    if not plain_text:
        return {}, []
    return match_keywords(plain_text, get_plain_text_keywords())


# =============================================================================
# STEP 2 — SKIN STATE DETECTION
#
# Detect overlay conditions — these sit on top of skin type.
# Any skin type can have any state.
# States affect which ingredients are safe and how the routine is built.
# =============================================================================

def detect_skin_states(data, oil_score, dry_score):
    """
    Detect overlay skin states from the user's answers.

    Four states are detected:
      Dehydrated           — skin lacks water (can happen to any skin type)
      Mild Dehydration Tendency — skin loses water after washing but self-regulates
      Sensitized           — skin is reactive (either genetic or acquired)
      Congested            — pores are blocked and not clearing properly
      Compromised Barrier  — the skin's moisture barrier is damaged

    Returns a list of state dictionaries. Each has:
      state    — the state name
      reason   — plain English explanation shown to the user
      priority — 1 = highest (treat first), 2 = medium
    """

    states = []
    after_wash = data.get("after_wash", "")
    after_hours = data.get("after_hours", "")
    reaction = data.get("reaction", "")
    experience = data.get("experience", "")
    pores = data.get("pores", "")
    flaky = data.get("flaky", "")

    # --- DEHYDRATED OILY ---
    if after_wash == "tight" and after_hours in ["very_oily", "oily_tzone"]:
        states.append({
            "state":    "Dehydrated",
            "reason":   "Tight right after washing but oily within hours — classic dehydrated oily skin. Your skin lacks water and overproduces oil to compensate. These are two separate systems.",
            "priority": 1,
        })

    # --- DEHYDRATED DRY ---
    elif after_wash == "tight" and after_hours == "dry" and oil_score == 0:
        states.append({
            "state":    "Dehydrated",
            "reason":   "Persistently tight and dry — water content is low across the board. Humectants come first.",
            "priority": 1,
        })

    # --- MILD DEHYDRATION TENDENCY ---
    elif after_wash == "tight" and after_hours == "normal":
        states.append({
            "state":    "Mild Dehydration Tendency",
            "reason":   "Tight right after washing but normalizes within hours — your skin loses surface water immediately after cleansing but self-regulates. Apply a humectant serum to damp skin within 60 seconds of washing.",
            "priority": 2,
        })

    # --- SENSITIZED (ACQUIRED) ---
    if reaction == "burning" and experience in ["intermediate", "advanced"]:
        states.append({
            "state":    "Sensitized",
            "reason":   "Strong reactions combined with an existing product routine suggests acquired sensitivity — likely from over-exfoliation or product overload. This usually improves with a consistent, gentle routine.",
            "priority": 1,
        })

    # --- SENSITIZED (BARRIER DAMAGE) ---
    elif reaction == "burning":
        states.append({
            "state":    "Sensitized",
            "reason":   "Burning and stinging indicate a compromised barrier. Barrier repair is the first priority before anything else.",
            "priority": 1,
        })

    # --- CONGESTED ---
    if pores in ["visible", "very_visible"] and after_hours in ["oily_tzone", "very_oily"]:
        states.append({
            "state":    "Congested",
            "reason":   "Visible pores combined with persistent oiliness indicates active congestion — sebum is not clearing efficiently from pores.",
            "priority": 2,
        })

    # --- COMPROMISED BARRIER ---
    if flaky == "yes_often" and reaction in ["redness", "burning", "slight"]:
        states.append({
            "state":    "Compromised Barrier",
            "reason":   "Flaking combined with reactive skin strongly indicates a damaged moisture barrier — the root cause of many secondary concerns.",
            "priority": 1,
        })

    return states


# =============================================================================
# STEP 3 — SKIN TYPE CALCULATION
# =============================================================================

def calculate_skin_type(data):
    """
    Determine skin type from behavioral signals.

    Returns a tuple: (skin_type_string, oil_score, dry_score)
    The oil and dry scores are passed to later functions for concern scoring.
    """

    oil = 0
    dry = 0

    after_wash = data.get("after_wash", "")
    after_hours = data.get("after_hours", "")
    pores = data.get("pores", "")
    flaky = data.get("flaky", "")

    # --- AFTER WASH signal ---
    if after_wash == "tight":
        dry += SIGNAL_WEIGHTS["after_wash"]
    elif after_wash == "oily":
        oil += SIGNAL_WEIGHTS["after_wash"]

    # --- AFTER HOURS signal ---
    if after_hours == "dry":
        dry += SIGNAL_WEIGHTS["after_hours"]
    elif after_hours == "oily_tzone":
        oil += 2
        dry += 1
    elif after_hours == "very_oily":
        oil += SIGNAL_WEIGHTS["after_hours"]
    elif after_hours == "normal":
        pass

    # --- PORES signal ---
    if pores == "very_visible":
        oil += SIGNAL_WEIGHTS["pores"]
    elif pores == "visible":
        oil += 1

    # FC-4: the camera never adds to oil here. oil_score drives safety gates
    # (barrier-damage acne, the flaky gate, acne-without-signals), and those
    # stay on the user's own answers (healthcare review).

    # --- FLAKY signal ---
    if flaky != "seasonal" and oil < 3:
        if flaky == "yes_often":
            dry += SIGNAL_WEIGHTS["flaky"]
        elif flaky == "sometimes":
            dry += 1

    # --- SPECIAL CASE OVERRIDES ---

    # OVERRIDE 1: Dehydrated Oily
    if after_wash == "tight" and after_hours in ["very_oily", "oily_tzone"]:
        return "Oily", oil, dry

    # OVERRIDE 2: Normal after hours — apply balance floor
    if after_hours == "normal":
        oil = max(oil, 2)
        dry = max(dry, 2)

    # E-9 (D-4, decided 9 Dec 2026): fully balanced answers are Normal skin.
    # Scores keep the balance floor above, so concern scoring is unchanged;
    # only the type label (and the Combination type boost) differ.
    if after_wash == "normal" and after_hours == "normal" and pores == "not_visible" and flaky == "no":
        return "Normal", oil, dry

    # OVERRIDE 3: T-zone oily + non-tight wash = always Combination
    if after_hours == "oily_tzone" and after_wash in ["normal", "oily"]:
        return "Combination", oil, dry

    # OVERRIDE 4: Dominant dry with high pore visibility
    if after_hours == "dry" and after_wash in ["tight", "normal"] and dry >= 5:
        return "Dry", oil, dry

    # --- MAIN CLASSIFICATION RULES ---
    if oil >= 5 and dry <= 2:
        skin_type = "Oily"
    elif oil >= 4 and dry <= 1:
        skin_type = "Oily"
    elif dry >= 4 and oil <= 1:
        skin_type = "Dry"
    elif oil >= 2 and dry >= 2:
        skin_type = "Combination"
    elif oil >= 3:
        skin_type = "Oily"
    elif dry >= 3:
        skin_type = "Dry"
    else:
        skin_type = "Combination"

    return skin_type, oil, dry


# =============================================================================
# STEP 4 — CONCERN SCORING
# =============================================================================

def calculate_concerns(data, skin_type, skin_states, oil_score, dry_score, plain_text_signals, age_group):
    """
    Build a score for every possible concern.
    """

    scores = {
        "acne":               0,
        "dullness":           0,
        "oiliness":           0,
        "dryness":            0,
        "sensitivity":        0,
        "pigmentation":       0,
        "dark_circles":       0,
        "comedones":          0,
        "aging":              0,
        "dehydration":        0,
        "barrier_damage_acne": 0,
    }

    state_names = [state["state"] for state in skin_states]

    # --- SOURCE 1: Skin type auto-boost ---
    if skin_type == "Oily":
        scores["oiliness"] += 2
        scores["acne"] += 1
        scores["comedones"] += 1
    elif skin_type == "Dry":
        scores["dryness"] += 2
    elif skin_type == "Combination":
        scores["oiliness"] += 1
        scores["dryness"] += 1

    # --- SOURCE 2: Skin state auto-boost ---
    if "Dehydrated" in state_names:
        scores["dehydration"] += 3
        scores["dullness"] += 1
    if "Sensitized" in state_names or "Compromised Barrier" in state_names:
        scores["sensitivity"] += 3
    if "Congested" in state_names:
        scores["comedones"] += 2
        scores["acne"] += 1

    # --- SOURCE 3: User-selected concerns ---
    selected_concerns = [c for c in _get_list(data, "concerns") if c != "none"]

    for concern_value in selected_concerns:
        internal_key = CONCERN_FORM_TO_SCORE_KEY.get(concern_value)
        if internal_key:
            scores[internal_key] += SIGNAL_WEIGHTS["user_select"]

    # --- SOURCE 4: Behavioral signals ---
    pores = data.get("pores", "")
    if pores in ["visible", "very_visible"]:
        scores["comedones"] += 1
        scores["acne"] += 1

    reaction = data.get("reaction", "")
    if reaction == "burning":
        scores["sensitivity"] += SIGNAL_WEIGHTS["reaction"]
    elif reaction == "redness":
        scores["sensitivity"] += 2
    elif reaction == "slight":
        scores["sensitivity"] += 1

    sleep = data.get("sleep", "")
    if sleep == "<5":
        scores["dullness"] += 2
        scores["dark_circles"] += 1
    elif sleep == "5-6":
        scores["dullness"] += 1
        scores["dark_circles"] += 1

    flaky = data.get("flaky", "")
    if flaky == "yes_often":
        scores["dryness"] += SIGNAL_WEIGHTS["flaky"]
    elif flaky == "sometimes":
        scores["dryness"] += 1

    sun = data.get("sun_exposure", "")
    if sun == "high_sun":
        scores["pigmentation"] += 2
        scores["dullness"] += 1
    elif sun == "medium_sun":
        scores["pigmentation"] += 1

    # --- SOURCE 5: Plain text keyword signals ---
    for concern_key, match_count in plain_text_signals.items():
        if concern_key in scores:
            capped_count = min(match_count, 2)
            scores[concern_key] += capped_count * SIGNAL_WEIGHTS["plain_text"]

    # --- SOURCE 5b: Camera check (FC-4) ---
    # A shine reading that clearly disagrees with the answers scores nothing
    # until the user picks the photo's reading on the confirm screen. Redness
    # errs the cautious way: a disagreeing reading still adds the mild weight.
    # When the photo already stood in for the after-hours answer, its shine is
    # not counted a second time.
    disagreeing = {d["signal"] for d in camera_disagreements(data)}
    for signal, band in camera_bands(data).items():
        if signal not in CAMERA_SCORING_SIGNALS:
            continue  # CAM-1: display and "Keep or change?" only
        if signal == "oiliness" and data.get("after_hours_source") == "camera":
            continue
        weight = CAMERA_WEIGHTS[band]
        if signal in disagreeing:
            weight = min(weight, CAMERA_WEIGHTS["mild"]) if signal == "redness" else 0
        scores[CAMERA_SCORE_KEYS[signal]] += weight

    # --- SOURCE 6: Age-gated boosts ---
    if age_group == "adult_28_35":
        scores["aging"] += SIGNAL_WEIGHTS["age_signal"]
        scores["pigmentation"] += 1
    elif age_group == "adult_35_plus":
        scores["aging"] += SIGNAL_WEIGHTS["age_signal"] + 2
        scores["pigmentation"] += 2
        scores["dullness"] += 1

    # --- SOURCE 6b: Dark-mark tendency (SA-3, RS-11 Q6) ---
    # "Inform rather than forbid": marks that linger add +1 to pigmentation only
    # when acne or pigmentation is already selected or detected.
    if data.get("mark_tendency") == "lingers":
        selected = _get_list(data, "concerns")
        if {"acne", "pigmentation"} & set(selected) or scores["acne"] >= 2 or scores["pigmentation"] >= 2:
            scores["pigmentation"] += 1

    # --- SOURCE 7: Barrier damage acne detection ---
    if scores["acne"] >= 2 and oil_score <= 1 and dry_score >= 2:
        scores["barrier_damage_acne"] += 3
        scores["acne"] = max(0, scores["acne"] - 2)

    return scores


# =============================================================================
# STEP 5 — CONCERN VALIDATION
# =============================================================================

# SA-2: answers that contradict each other. Each lowers the confidence score.
NOTE_DRYNESS_WITH_OILY_SKIN = (
    "You selected dry patches — your skin's oily behavior suggests this is dehydration rather than true dryness. Niacinamide in your routine strengthens the skin barrier and addresses both conditions. Glycerin provides gentle hydration safe for oily skin."
)
NOTE_ACNE_WITHOUT_SIGNALS = (
    "Acne was selected but behavioral signals show minimal breakout frequency and low oil. Priority slightly reduced."
)
NOTE_OIL_WITH_DRY_SKIN = (
    "You selected oily skin but answers indicate dry skin. The shine may be from a damaged barrier rather than true oil production."
)
ISSUE_OILY_SIGNALS_ON_DRY = (
    "Some oily signals detected despite dry classification — you may be experiencing barrier-related shine rather than true oil production."
)
ISSUE_OILY_WASH_DRY_LATER = (
    "Your answers show an unusual pattern — oily right after washing but dry or tight within hours. This may indicate dehydrated combination skin, or the oily sensation right after washing may be from your cleanser rather than genuine sebum. Try switching to a gentler cleanser and observe whether the pattern changes."
)
# Each contradiction text maps to its cause and a short label. Two texts with
# one root cause (oily answers on a Dry type) count once.
CONTRADICTIONS = {
    NOTE_DRYNESS_WITH_OILY_SKIN: ("dry_vs_oily", "you chose dry patches, but your answers point to oily skin"),
    NOTE_ACNE_WITHOUT_SIGNALS:   ("acne_vs_oil", "you chose pimples, but your answers show little oil"),
    NOTE_OIL_WITH_DRY_SKIN:      ("oily_vs_dry", "your answers mix oily and dry signs"),
    ISSUE_OILY_SIGNALS_ON_DRY:   ("oily_vs_dry", "your answers mix oily and dry signs"),
    ISSUE_OILY_WASH_DRY_LATER:   ("wash_vs_later", "oily right after washing but dry a few hours later"),
}


def camera_bands(data):
    """FC-4: the valid camera bands in the form data, {signal: band}. Anything else is ignored."""
    bands = {}
    for signal, field in CAMERA_FIELDS.items():
        value = data.get(field)
        if value in CAMERA_BANDS:
            bands[signal] = value
    return bands


def _protect_sensitivity(data, scores, top_concerns):
    """FC-4: when the camera was used, keep sensitivity in the top three if the user reports reactions or the photo shows redness."""
    bands = camera_bands(data)
    if not bands or "sensitivity" in top_concerns or scores.get("sensitivity", 0) <= 0:
        return top_concerns
    if data.get("reaction") in ("redness", "burning") or bands.get("redness") in ("mild", "marked"):
        return list(top_concerns[:2]) + ["sensitivity"]
    return top_concerns


def _camera_shine_gap(data):
    """Photo shine level minus the after-hours answer's oil level (-2..2), or None if either is missing."""
    oil = camera_bands(data).get("oiliness")
    after_hours = data.get("after_hours", "")
    if not oil or after_hours not in _AFTER_HOURS_OIL_LEVEL:
        return None
    return CAMERA_WEIGHTS[oil] - _AFTER_HOURS_OIL_LEVEL[after_hours]


CAMERA_MORE_SHINE = "Your photo shows more shine than you described."
CAMERA_LESS_SHINE = ("Your photo shows less shine than you described. A photo can't show oil that builds up over a few hours, "
                     "so check your after-hours answer.")
CAMERA_MORE_REDNESS = "Your photo shows more redness than you described."


def camera_disagreements(data):
    """
    FC-4: where the photo and the answers clearly disagree. Each item says what
    the photo saw and, when one answer maps to it, the answer the photo suggests
    ({"signal", "message", "field", "suggested"}). The confirm screen asks
    "Keep or change?"; each disagreement also lowers the SA-2 confidence.
    """
    bands = camera_bands(data)
    out = []
    oil = bands.get("oiliness")
    gap = _camera_shine_gap(data)
    if data.get("after_hours_source") != "camera" and gap is not None:
        if abs(gap) >= 2:
            # CAM-1 healthcare review L6: less shine in a photo is not evidence of
            # normal skin (oil builds up over hours), so nothing is offered to swap.
            out.append({
                "signal": "oiliness",
                "message": CAMERA_MORE_SHINE if gap > 0 else CAMERA_LESS_SHINE,
                "field": "after_hours" if gap > 0 else "",
                "suggested": CAMERA_AFTER_HOURS[oil] if gap > 0 else "",
            })
    selected = _get_list(data, "concerns")
    if bands.get("redness") == "marked" and data.get("reaction") == "fine" and "sensitivity" not in selected:
        # No single answer means "my skin looks red", so there is nothing to swap in.
        out.append({"signal": "redness", "message": CAMERA_MORE_REDNESS, "field": "", "suggested": ""})
    return out


# SA-2: confidence score 0-100. Documented in brief §7.2.
CONFIDENCE_MISSING_PENALTY = 10        # per recommended answer left blank
CONFIDENCE_CONTRADICTION_PENALTY = 15  # per pair of answers that disagree
CONFIDENCE_HIGH, CONFIDENCE_LOW = 80, 60
# The two questions that decide the skin type (CAM-1 healthcare review M2).
SKIN_TYPE_FIELDS = ("after_wash", "after_hours")
SKIN_TYPE_UNSURE_REASON = "Your skin type is a best guess, because you weren't sure how your skin feels after washing or later in the day."


def compute_confidence(missing_recommended, issues, camera_disagreements=(), unsure=()):
    """
    SA-2: how far the answers can be trusted, 0-100.

    Starts at 100; each skipped recommended answer costs 10 and each
    contradiction between answers costs 15. Level: high (80+), moderate
    (60-79) or low (under 60). Low results suggest a face scan (no link: that
    route doesn't exist yet).
    """
    causes = {}
    for issue in issues:
        if issue in CONTRADICTIONS:
            cause, label = CONTRADICTIONS[issue]
            causes.setdefault(cause, label)
    contradictions = list(causes.values())
    camera_messages = [d["message"] for d in camera_disagreements]
    score = (100 - CONFIDENCE_MISSING_PENALTY * len(missing_recommended)
             - CONFIDENCE_CONTRADICTION_PENALTY * (len(contradictions) + len(camera_messages)))
    score = max(0, min(100, score))
    level = "high" if score >= CONFIDENCE_HIGH else "moderate" if score >= CONFIDENCE_LOW else "low"
    # CAM-1 healthcare review M2: "Not sure" on either skin-type question means
    # the skin type itself is a guess, so the level is never "high".
    type_unsure = [field for field in SKIN_TYPE_FIELDS if field in unsure]
    if type_unsure and level == "high":
        level = "moderate"
    skipped = [field for field in missing_recommended if field not in unsure]
    reasons = [f"You skipped: {', '.join(field.replace('_', ' ') for field in skipped)}."] if skipped else []
    reasons += [f"You weren't sure about: {', '.join(field.replace('_', ' ') for field in unsure)}."] if unsure else []
    reasons += [SKIN_TYPE_UNSURE_REASON] if type_unsure else []
    reasons += [f"Some answers disagree: {'; '.join(contradictions)}."] if contradictions else []
    reasons += camera_messages  # FC-4: the photo and the answers disagree
    # CAM-1: "Not sure" suggests the camera, whatever the score.
    return {"score": score, "level": level, "reasons": reasons, "suggest_face_scan": level == "low" or bool(unsure)}


def validate_concerns(data, scores, skin_type, oil_score, dry_score):
    """
    Cross-check user-selected concerns against behavioral evidence.
    """

    notes = []
    adjusted = dict(scores)
    selected = [c for c in _get_list(data, "concerns") if c != "none"]
    reaction = data.get("reaction", "")
    age_group = data.get("age_group", "")

    # Server-side age gate for aging concern (E-8): an allowlist, so an
    # unknown or invalid age keeps the gate closed.
    if age_group not in AGING_ELIGIBLE_AGE_GROUPS:
        selected = [c for c in selected if c != "aging"]
        adjusted["aging"] = 0

    dryness_selected_with_oily_skin = (
        "dryness" in selected and
        oil_score >= 4 and
        dry_score <= 1
    )
    if dryness_selected_with_oily_skin:
        adjusted["dryness"] = max(0, adjusted["dryness"] - 2)
        notes.append(NOTE_DRYNESS_WITH_OILY_SKIN)

    acne_selected_without_strong_signals = (
        "acne" in selected and
        oil_score <= 1
    )
    if acne_selected_without_strong_signals:
        adjusted["acne"] = max(0, adjusted["acne"] - 1)
        notes.append(NOTE_ACNE_WITHOUT_SIGNALS)

    if "excess_oil" in selected and skin_type == "Dry":
        adjusted["oiliness"] = max(0, adjusted["oiliness"] - 2)
        notes.append(NOTE_OIL_WITH_DRY_SKIN)

    if "excess_oil" in selected and reaction in ["burning", "redness"]:
        notes.append("You selected excess oil — your skin's current reactivity means oil-control actives could cause a flare right now. Niacinamide (introduced in Phase 2) regulates sebum while being gentle enough for reactive skin. You will see oil improvement from week 6-8.")

    return adjusted, notes


# =============================================================================
# STEP 6 — TOP CONCERNS
# =============================================================================

# E-2 (D-2, decided 9 Dec 2026): red-flag keyword families, in display order.
# A keyword the content adds later without a family here reports as "other".
# I18N-2 (healthcare review M1): the Bangla and Banglish words are in the same
# families, so a Bangla user gets the same family advice (PROVISIONAL wording).
RED_FLAG_FAMILIES = {
    "severe_acne":    ("cystic", "nodule", "nodular", "boil", "ফোড়া", "ফোঁড়া", "সিস্টিক", "সিস্ট", "fora"),
    "infection":      ("bleeding", "pus", "oozing", "swollen face", "পুঁজ", "পুজ", "রক্ত পড়ে", "রক্ত বের", "রস বের", "রস পড়ে", "ঘা",
                       "মুখ ফুলে", "মুখ ফোলা", "ঠোঁট ফুলে", "শ্বাসকষ্ট", "puj"),
    "prescription":   ("accutane", "isotretinoin", "tretinoin", "prescribed by doctor", "steroid cream", "স্টেরয়েড ক্রিম",
                       "স্টেরয়েড মলম", "অ্যাকুটেন", "আইসোট্রেটিনোইন", "ট্রেটিনোইন", "প্রেসক্রিপশন", "steroid krim"),
    "skin_condition": ("eczema", "psoriasis", "rosacea", "একজিমা", "এগজিমা", "একজেমা", "সোরিয়াসিস", "সোরিওসিস", "রোসেশিয়া", "রোজেশিয়া"),
    "fungal":         ("fungal", "ringworm", "antifungal", "ছত্রাক", "দাদ", "দাউদ", "ফাঙ্গাস", "ফাঙ্গাল", "ছুলি", "chuli"),
    # S8-9 (owner decision 11): possible skin cancer signs (NICE NG12). The words are the content's (migration 0021).
    "mole_or_sore":   MOLE_OR_SORE_WORDS,
}
# Words that get the emergency line about swelling (lips, throat, breathing).
SWOLLEN_FACE_KEYWORDS = ("swollen face", "মুখ ফুলে", "মুখ ফোলা", "ঠোঁট ফুলে", "শ্বাসকষ্ট")

RED_FLAG_INTRO = (
    "Something you described should be checked by a dermatologist. Until then, keep to the gentle basics "
    "below: a mild cleanser, a moisturiser and sunscreen, with no actives."
)

# Family-specific advice shown in the banner (healthcare-reviewer, E-2). Owner decision N-15 (12 Dec 2026, IC-8 review
# follow-up): no commands; what can happen and who can help, with the first-aid specifics kept.
RED_FLAG_ADVICE = {
    "severe_acne":    "Deep, painful or cystic spots can scar; a dermatologist can prescribe treatment that creams can't replace.",
    "infection":      "It's worth seeing a doctor soon. Products put on open, bleeding or oozing skin can sting and slow healing.",
    # S8-11 C10 (owner decision 13): a self-bought steroid cream is not stopped suddenly (rebound, steroid withdrawal).
    "prescription":   "If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, stopping it "
                      "suddenly can cause a flare; a doctor can tell you how to come off it safely.",
    "skin_condition": "Conditions like eczema, psoriasis and rosacea need a diagnosis and a plan from a dermatologist.",
    "fungal":         "Steroid or mixed steroid-antifungal creams can make a fungal infection worse and spread it. A doctor can check "
                      "what the rash is.",
    "mole_or_sore":   "A mole that is new, itching, bleeding or changing in size, shape or colour, or has uneven edges, or a sore that "
                      "hasn't healed in 3 to 4 weeks, should be checked by a doctor soon (sooner if it bleeds or grows fast). Most are "
                      "harmless, but only a doctor can tell. Creams, acids, home remedies or cutting, burning or tying it off at home can "
                      "cause infection and scars, and can make it harder for a doctor to judge.",
    "other":          "A dermatologist can tell you what it is and how to treat it.",
}

# The emergency line stays a direct instruction (N-15 review: swelling of the lips or throat needs care now). It has none
# of the words the IC-8c scan looks for, so it needs no allowlist entry (skin.tests.test_ic8_review).
SWOLLEN_FACE_ADVICE = (
    "If your face is swollen, see a doctor today, and get emergency care if your lips or throat swell or breathing is hard."
)

RED_FLAG_NEXT_GOAL = (
    "It's worth seeing a dermatologist first. After that, redo the analysis to get steps that fit their advice."
)


def get_red_flag(matched_keywords):
    """
    E-2: the red-flag families the free text matched, or None.

    Returns {"families": [...], "keywords": [...]}, families in RED_FLAG_FAMILIES
    order, each listed once.
    """
    keywords = _unique([m["keyword"] for m in matched_keywords if m["maps_to"] == "red_flag"])
    if not keywords:
        return None
    # Compared in NFC, so a Bangla keyword saved in another Unicode form still finds its family.
    found = {_nfc(k) for k in keywords}
    families = [family for family, words in RED_FLAG_FAMILIES.items() if found & {_nfc(w) for w in words}]
    known = {_nfc(w) for words in RED_FLAG_FAMILIES.values() for w in words}
    if found - known:
        families.append("other")
    advice = [RED_FLAG_ADVICE[family] for family in families]
    if found & {_nfc(w) for w in SWOLLEN_FACE_KEYWORDS}:
        advice.insert(0, SWOLLEN_FACE_ADVICE)
    return {"families": families, "keywords": keywords, "intro": RED_FLAG_INTRO, "advice": advice}


def _build_basics_routine(data, skin_type, skin_states, top_concerns, families=()):
    """
    E-2 (D-2): cleanser, moisturiser and SPF only, for a red-flag result.

    No actives in any step: the cleanser is plain whatever the skin type. The
    moisturiser is a ceramide barrier cream, except for a fungal flag (rich creams
    can feed Malassezia) where it is a light oil-free gel. Reactive skin gets a
    fragrance-free mineral sunscreen.
    """
    state_names = [s["state"] for s in skin_states]
    reactive = ("Sensitized" in state_names or "Compromised Barrier" in state_names
                or "skin_condition" in families)
    if "fungal" in families:
        moisturizer, moisturizer_key = "Light, oil-free gel moisturizer", "glycerin"
    elif "severe_acne" in families:
        moisturizer, moisturizer_key = "Non-comedogenic, fragrance-free ceramide moisturizer", "ceramides"
    else:
        moisturizer, moisturizer_key = "Fragrance-free ceramide moisturizer", "ceramides"
    spf_kind = "Fragrance-free mineral (zinc oxide) SPF" if reactive else "SPF"
    if "Sensitized" in state_names or "Compromised Barrier" in state_names:
        cleanser = "Fragrance-free gentle milk cleanser — no actives, no foaming agents"
    elif skin_type == "Dry":
        cleanser = "Cream or milk cleanser — no SLS, no foaming agents"
    else:
        cleanser = "Gentle gel cleanser — no actives, no SLS"

    def basics(moisturizer_text, include_spf):
        steps = [
            {"step": 1, "type": "Cleanser", "instruction": cleanser,
             "why": "Removes residue without disrupting barrier", "ingredient": None},
            {"step": 2, "type": "Moisturizer", "instruction": moisturizer_text,
             "why": "Keeps the barrier calm and hydrated while you wait to see a dermatologist", "ingredient": moisturizer_key},
        ]
        if include_spf:
            spf = (f"{spf_kind} 50 PA++++ — reapply every 2 hours outdoors." if data.get("sun_exposure") == "high_sun"
                   else f"{spf_kind} 30-50 — last step every morning.")
            steps.append({"step": 3, "type": "SPF", "instruction": spf,
                          "why": "Protects skin while it is being assessed", "ingredient": "spf"})
        return steps

    morning = basics(moisturizer, include_spf=True)
    night = basics(moisturizer + " (a little more at night)", include_spf=False)
    morning_keys, night_keys = _step_keys(morning), _step_keys(night)
    return {
        "mode":             "standard",
        "basics_only":      True,
        "morning":          morning,
        "night":            night,
        "avoid":            _build_avoid_list(top_concerns),
        "notes":            [],
        "ingredients_used": [],
        "morning_keys":     morning_keys,
        "night_keys":       night_keys,
        "ingredient_keys":  _unique(morning_keys + night_keys),
    }


def _set_phase_heroes(phases):
    """
    E-5: a phase's heroes come from the steps it actually contains (its
    hero_step_types, without SPF), labelled from the Ingredient table, so a hero
    is never promised that the routine lacks. Returns every hero label in order.
    """
    ingredient_db = get_ingredient_db()
    all_hero_ingredients = []
    for phase in phases:
        hero_types = phase.get("hero_step_types", ("Serum",))
        phase["hero_keys"] = _unique([
            step["ingredient"] for step in phase["morning"] + phase["night"]
            if step["type"] in hero_types and step.get("ingredient") and step["ingredient"] != "spf"
        ])
        phase["hero_ingredients"] = [
            ingredient_db[key]["label"] if key in ingredient_db else key.replace("_", " ").title()
            for key in phase["hero_keys"]
        ]
        # E-3 (D-3): caution text next to each ingredient, for everyone.
        phase["hero_cautions"] = [
            {"label": ingredient_db[key]["label"], "caution": ingredient_db[key].get("caution", "")}
            for key in phase["hero_keys"] if key in ingredient_db and ingredient_db[key].get("caution")
        ]
        all_hero_ingredients = _unique(all_hero_ingredients + phase["hero_ingredients"])
    return all_hero_ingredients


# E-3 (D-3): the next safe alternative for each pregnancy-unsafe ingredient.
# Followed as a chain until an ingredient is pregnancy_safe in the Ingredient
# table; a step with no safe alternative (or one already in that routine slot)
# is dropped. Reviewed by healthcare-reviewer.
PREGNANCY_ALTERNATIVES = {
    "salicylic_acid":  "azelaic_acid",   # acne / pores: azelaic acid is the pregnancy-safe acne active
    "alpha_arbutin":   "azelaic_acid",   # dark spots
    "tranexamic_acid": "niacinamide",    # melasma / pigmentation
    "retinol":         "peptides",       # aging
}

PREGNANCY_CLEANSER = "Gentle gel cleanser (no actives)"

PREGNANCY_NOTE = (
    "Because you are pregnant or breastfeeding, this plan leaves out {removed} and uses alternatives "
    "generally considered safe in pregnancy instead. Check any new product with your doctor."
)

# E-15 (owner decision 6, 9 Dec 2026): pregnancy is not a red flag. Typed
# pregnancy words (the information-only "pregnancy" keyword group) switch on the
# same filter as answering "yes", even after "no" or a skip, and the user sees
# this one line instead of the longer note above. The question and the text get
# the same treatment.
PREGNANCY_KEYWORD_GROUP = "pregnancy"
PREGNANCY_AWARENESS = (
    "Because you mentioned pregnancy, we chose ingredients generally considered safe in pregnancy. "
    "Please check any new product with your doctor."
)

PREGNANCY_NEXT_GOAL = (
    "Keep going with your current routine. Azelaic acid and niacinamide are generally considered safe options "
    "in pregnancy for breakouts and dark marks; check with your doctor before adding anything new."
)


# Other names for the unsafe ingredients that the copy uses (healthcare/django review, E-3).
PREGNANCY_UNSAFE_ALIASES = {"bha", "retinoid", "retinoids", "retinal", "hydroquinone"}

# Follow-up 1: a code floor so the filter never fails open. A deactivated or
# edited Ingredient row (is_active=False, or pregnancy_safe flipped to True)
# must not let these back in for pregnancy=yes. The DB can add keys, never remove these.
PREGNANCY_UNSAFE_FLOOR = frozenset({"retinol", "salicylic_acid", "alpha_arbutin", "tranexamic_acid"})
PREGNANCY_UNSAFE_FLOOR_WORDS = frozenset({
    "retinol", "retinoid", "retinoids", "retinyl", "retinaldehyde", "tretinoin", "adapalene", "tazarotene",
    "salicylic", "arbutin", "tranexamic",
})
# Readable names for floor keys whose Ingredient row is missing or inactive.
PREGNANCY_FLOOR_NAMES = {
    "retinol": "Retinol", "salicylic_acid": "Salicylic Acid", "alpha_arbutin": "Alpha Arbutin", "tranexamic_acid": "Tranexamic Acid",
}


def unsafe_word_pattern(ingredient_db=None):
    """
    A regex matching any word that names a pregnancy-unsafe ingredient: each
    unsafe label minus strengths and generic words ("acid", "alpha"), e.g.
    salicylic, arbutin, tranexamic, retinol, plus PREGNANCY_UNSAFE_ALIASES.
    """
    ingredient_db = get_ingredient_db() if ingredient_db is None else ingredient_db
    generic = {"acid", "alpha"}
    words = set(PREGNANCY_UNSAFE_ALIASES) | PREGNANCY_UNSAFE_FLOOR_WORDS
    for key in pregnancy_unsafe_keys():
        label = ingredient_db.get(key, {}).get("label", key.replace("_", " "))
        words |= {w.lower() for w in label.split() if w.isalpha() and w.lower() not in generic}
    return re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, words))) + r")\b", re.IGNORECASE)


def remove_unsafe_sentences(text, pattern):
    """Drop the sentences of `text` that name a pregnancy-unsafe ingredient."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(sentence for sentence in sentences if not pattern.search(sentence))


def pregnancy_unsafe_keys():
    """
    Pregnancy-unsafe ingredient keys: the code floor (PREGNANCY_UNSAFE_FLOOR)
    plus every active Ingredient row marked pregnancy_safe=False.
    """
    return set(PREGNANCY_UNSAFE_FLOOR) | {key for key, row in get_ingredient_db().items() if not row.get("pregnancy_safe", True)}


def _pregnancy_alternative(key, ingredient_db, unsafe, phase_number=None):
    seen = set()
    while key in unsafe and key not in seen:
        seen.add(key)
        key = PREGNANCY_ALTERNATIVES.get(key)
    if key not in ingredient_db or key in unsafe:
        return None
    # Healthcare review: never pull an active into an earlier phase than it allows
    # (e.g. azelaic acid, phase_min 3, must not replace arbutin in Phase 2).
    if phase_number is not None and (ingredient_db[key].get("phase_min") or 1) > phase_number:
        return None
    return key


def _make_steps_pregnancy_safe(steps, ingredient_db, unsafe, removed, pattern, phase_number=None):
    safe_steps = []
    for step in steps:
        key = step.get("ingredient")
        if key not in unsafe and pattern.search(step["instruction"]):
            # A safe step whose text points at an unsafe one, e.g. "Peptide serum —
            # pairs well with your salicylic acid toner": restate it plainly.
            if step["type"] == "Cleanser" or key not in ingredient_db:
                step = dict(step, instruction=PREGNANCY_CLEANSER if step["type"] == "Cleanser" else step["type"])
            else:
                step = dict(step, instruction=f"{ingredient_db[key]['label']} — generally considered safe in pregnancy")
        elif key in unsafe:
            removed.append(key)
            if step["type"] == "Cleanser":
                step = dict(step, instruction=PREGNANCY_CLEANSER, ingredient=None)
            else:
                alt = _pregnancy_alternative(key, ingredient_db, unsafe, phase_number)
                if alt is None or alt in {s.get("ingredient") for s in safe_steps + steps}:
                    continue
                step = dict(step, instruction=f"{ingredient_db[alt]['label']} — generally considered safe in pregnancy",
                            why=ingredient_db[alt]["why"], ingredient=alt)
        safe_steps.append(dict(step, step=len(safe_steps) + 1))
    return safe_steps


def make_recommendation_pregnancy_safe(recommendation, removed_note=True):
    """
    E-3 (D-3): replace every pregnancy_safe=False ingredient in a routine (both
    modes), including the salicylic acid cleanser, with its next safe
    alternative. Returns a new recommendation dict. With removed_note, a note
    lists what was left out; the engine passes False since E-15 (decision 6),
    which shows the one-line PREGNANCY_AWARENESS instead.
    """
    ingredient_db = get_ingredient_db()
    unsafe = pregnancy_unsafe_keys()
    pattern = unsafe_word_pattern(ingredient_db)
    removed = []
    rec = dict(recommendation)
    if rec["mode"] == "phased":
        rec["phases"] = []
        for phase in recommendation["phases"]:
            phase = dict(phase)
            number = phase.get("number")
            phase["morning"] = _make_steps_pregnancy_safe(phase["morning"], ingredient_db, unsafe, removed, pattern, number)
            phase["night"] = _make_steps_pregnancy_safe(phase["night"], ingredient_db, unsafe, removed, pattern, number)
            phase["morning_keys"], phase["night_keys"] = _step_keys(phase["morning"]), _step_keys(phase["night"])
            rec["phases"].append(phase)
        rec["ingredients_used"] = _set_phase_heroes(rec["phases"])
        rec["ingredient_keys"] = _unique([k for p in rec["phases"] for k in p["morning_keys"] + p["night_keys"]])
    else:
        rec["morning"] = _make_steps_pregnancy_safe(recommendation["morning"], ingredient_db, unsafe, removed, pattern)
        rec["night"] = _make_steps_pregnancy_safe(recommendation["night"], ingredient_db, unsafe, removed, pattern)
        rec["morning_keys"], rec["night_keys"] = _step_keys(rec["morning"]), _step_keys(rec["night"])
        rec["ingredient_keys"] = _unique(rec["morning_keys"] + rec["night_keys"])
        # Follow-up 1: match by word pattern, not DB labels, so an inactive row can't keep an unsafe entry.
        used = [i for i in recommendation.get("ingredients_used", []) if not pattern.search(i["label"])]
        used_labels = {i["label"] for i in used}
        for key in rec["ingredient_keys"]:
            row = ingredient_db.get(key)
            if row and key not in ("spf", "ceramides", "glycerin") and row["label"] not in used_labels:
                used.append({"label": row["label"], "why": row["why"], "time": row["time"], "caution": row.get("caution", "")})
                used_labels.add(row["label"])
        rec["ingredients_used"] = used
    # Notes that name an unsafe ingredient (e.g. the retinol/BHA pairing note) no longer apply.
    rec["notes"] = [n for n in recommendation.get("notes", []) if not pattern.search(n)]
    if removed and removed_note:
        names = _unique([ingredient_db[k]["label"] if k in ingredient_db else PREGNANCY_FLOOR_NAMES.get(k, k.replace("_", " "))
                         for k in removed])
        rec["notes"].append(PREGNANCY_NOTE.format(removed=", ".join(names)))
    return rec


# Form `concerns` values -> internal score keys (the form says excess_oil).
CONCERN_FORM_TO_SCORE_KEY = {
    "acne":         "acne",
    "pigmentation": "pigmentation",
    "dullness":     "dullness",
    "dryness":      "dryness",
    "excess_oil":   "oiliness",
    "sensitivity":  "sensitivity",
    "dark_circles": "dark_circles",
    "comedones":    "comedones",
    "aging":        "aging",
}

# Q3 (decided 9 Dec 2026): the fixed last-resort tie-break order, safety first:
# barrier and hydration problems, then active disease, then cosmetic concerns.
# Also written in brief §7.2. Changing it changes results: triage the corpus.
CONCERN_TIE_ORDER = (
    "sensitivity", "barrier_damage_acne", "dehydration", "acne", "dryness", "pigmentation",
    "comedones", "oiliness", "dullness", "aging", "dark_circles",
)

# D-5 never displaces these from the top 3 (they drive the phased safety plan).
D5_PROTECTED_CONCERNS = ("sensitivity", "barrier_damage_acne")

# Concerns linked to each detected skin state (Q3's second tie-break tier).
STATE_CONCERNS = {
    "Dehydrated":                "dehydration",
    "Mild Dehydration Tendency": "dehydration",
    "Sensitized":                "sensitivity",
    "Compromised Barrier":       "sensitivity",
    "Congested":                 "comedones",
}


def get_top_concerns(scores, selected=(), state_names=()):
    """
    Return the top 3 concerns with a score of 2 or higher (E-7).

    Higher score first. Ties (Q3) go to concerns the user selected, then concerns
    linked to a detected state, then CONCERN_TIE_ORDER, so the result never
    depends on dict order. D-5: a Dehydrated state always keeps `dehydration` in
    the top 3; it takes the third slot if it didn't earn one.
    """
    selected = set(selected)
    state_linked = {STATE_CONCERNS[name] for name in state_names if name in STATE_CONCERNS}

    def rank(item):
        name, score = item
        order = CONCERN_TIE_ORDER.index(name) if name in CONCERN_TIE_ORDER else len(CONCERN_TIE_ORDER)
        return (-score, name not in selected, name not in state_linked, order, name)

    ranked = sorted(scores.items(), key=rank)
    top_3_names = [name for name, score in ranked if score >= 2][:3]

    # D-5: Dehydrated keeps dehydration in the top 3 (a detected state is
    # evidence, even when selected or text-boosted concerns outscore it). It
    # displaces the lowest-ranked concern that is not safety-relevant, so the
    # guarantee can never push out sensitivity and silently cancel phased mode.
    if "Dehydrated" in state_names and "dehydration" not in top_3_names:
        if len(top_3_names) == 3:
            # Only two names are protected, so a full top 3 always has one to drop.
            removable = [name for name in top_3_names if name not in D5_PROTECTED_CONCERNS]
            top_3_names.remove(removable[-1])
        top_3_names.append("dehydration")

    return top_3_names


# =============================================================================
# STEP 7 — CONFLICT DETECTION
# =============================================================================

# D-1 (decided 9 Dec 2026): these states trigger phased mode on their own.
PHASED_TRIGGER_STATES = ("Sensitized", "Compromised Barrier")


def get_phased_reason(skin_states, conflict_detected):
    """
    E-6 (D-1): why the routine is phased, or None for a standard routine.

    A Sensitized or Compromised Barrier state is the primary trigger: actives go
    on hold until the barrier is repaired. A conflicting concern pair (e.g. acne
    + sensitivity) stays as a backup trigger.
    """
    if any(state["state"] in PHASED_TRIGGER_STATES for state in skin_states):
        return "barrier_state"
    if conflict_detected:
        return "concern_conflict"
    return None


def detect_conflict(top_concerns):
    """
    Check the top concerns against CONFLICT_PAIRS.
    """

    conflict_pairs = get_conflict_pairs()

    for pair in conflict_pairs:
        concern_a = pair[0]
        concern_b = pair[1]
        both_present = (concern_a in top_concerns) and (concern_b in top_concerns)

        if both_present:
            return True, pair

    return False, None


# =============================================================================
# STEP 8 — DULLNESS CAUSE ATTRIBUTION
# =============================================================================

def attribute_dullness_cause(data, scores, skin_states):
    """
    Figure out WHY the user has dullness.
    """

    if scores.get("dullness", 0) < 2:
        return []

    sleep = data.get("sleep", "")
    sun = data.get("sun_exposure", "medium_sun")
    state_names = [s["state"] for s in skin_states]
    causes = []

    if sleep in ["<5", "5-6"]:
        causes.append({
            "cause":       "sleep_deprivation",
            "label":       "Sleep-related",
            "ingredients": ["niacinamide", "glycerin"],
        })

    if sun in ["medium_sun", "high_sun"] and scores.get("pigmentation", 0) >= 1:
        causes.append({
            "cause":       "sun_damage",
            "label":       "Sun damage",
            "ingredients": ["vitamin_c", "tranexamic_acid"],
        })

    if "Dehydrated" in state_names:
        causes.append({
            "cause":       "dehydration",
            "label":       "Dehydration",
            "ingredients": ["hyaluronic_acid", "glycerin"],
        })

    # SA-3: sleep left the quiz, so "" (not asked) is treated like adequate
    # sleep, exactly as the old "6-7" default did; only a reported short night
    # makes sleep a dullness cause.
    sleep_is_adequate = sleep in ["7-8", "6-7", ""]
    dullness_is_high = scores.get("dullness", 0) >= 3

    if sleep_is_adequate and dullness_is_high:
        causes = [c for c in causes if c["cause"] != "sleep_deprivation"]

        dehydration_already_listed = any(c["cause"] == "dehydration" for c in causes)
        if not dehydration_already_listed:
            causes.append({
                "cause":       "dehydration",
                "label":       "Possible dehydration (not sleep)",
                "ingredients": ["hyaluronic_acid", "glycerin"],
            })

    return causes


# =============================================================================
# STEP 9 — RECOMMENDATION ENGINE
# =============================================================================

def get_recommendation(data, skin_type, skin_states, top_concerns, use_phased, dullness_causes, age_group,
                       phased_reason=None):
    """
    Route to the phased builder when get_phased_reason() says so (E-6), else standard.
    """

    experience = data.get("experience", "basic")
    is_beginner = experience in ["none", "basic"]
    has_sensitivity = "sensitivity" in top_concerns
    has_barrier_dmg = "barrier_damage_acne" in top_concerns

    has_dehydration = False
    for state in skin_states:
        if state["state"] == "Dehydrated":
            has_dehydration = True

    if use_phased:
        return _build_phased_routine(top_concerns, has_sensitivity, has_dehydration, phased_reason, skin_type)

    return _build_standard_routine(
        data, skin_type, skin_states, top_concerns,
        is_beginner, has_sensitivity, has_dehydration,
        has_barrier_dmg, dullness_causes, age_group
    )


# Sprint 2 copy fix: the phased plan's first note gives the reason it is phased.
# A barrier state (E-6, the primary trigger) is not a conflict between concerns.
PHASED_REASON_NOTES = {
    "barrier_state": "Your skin barrier needs repair first — actives on irritated skin make things worse, not better.",
    "concern_conflict": "Your skin has conflicting concerns — rushing actives will make things worse.",
}
# Used if a caller passes no reason: true for every phased plan.
PHASED_NEUTRAL_NOTE = "Your plan starts gently and adds stronger ingredients one phase at a time."
# S8-11 C1: the moisturizer for oily and combination skin in every phase.
PHASED_LIGHT_MOISTURIZER = "Light ceramide gel moisturizer"
# S8-11 C3 (owner decision 13).
PHASED_ACNE_NOTE = "If your spots are painful, inflamed or leaving dark marks, don't wait for Phase 3: book a dermatologist."
PHASED_HERO_NOTES = {
    "barrier_state": "Niacinamide and Azelaic Acid come in later phases, once your skin has calmed down.",
    "concern_conflict": "Niacinamide and Azelaic Acid are your hero ingredients — they treat multiple concerns at the intersection.",
}


def _build_phased_routine(top_concerns, has_sensitivity, has_dehydration, phased_reason=None, skin_type=None):
    """
    Build a 3-phase treatment routine: barrier repair first, then actives. Used
    for a Sensitized or Compromised Barrier state or a conflicting concern pair
    (`phased_reason`, E-6); the first note says which.
    """

    # S8-11 C1 (owner decision 13; RS-2 §3.4 lighter textures in humid months): oily and
    # combination skin gets a non-foaming gel cleanser and a light ceramide gel; dry
    # (and any other) skin keeps the milk cleanser and the richer ceramide cream.
    light_textures = skin_type in ("Oily", "Combination")
    if light_textures:
        cleanser_first, cleanser_same = "Gentle fragrance-free gel cleanser (non-foaming)", "Same gentle gel cleanser"
        moisturizer_phase1, moisturizer_phase1_night = PHASED_LIGHT_MOISTURIZER, PHASED_LIGHT_MOISTURIZER
        moisturizer_light, moisturizer_plain = PHASED_LIGHT_MOISTURIZER, PHASED_LIGHT_MOISTURIZER
    else:
        cleanser_first, cleanser_same = "Fragrance-free gentle milk cleanser", "Same gentle milk cleanser"
        moisturizer_phase1, moisturizer_phase1_night = "Ceramide-rich moisturizer", "Ceramide moisturizer — richer at night"
        moisturizer_light, moisturizer_plain = "Light ceramide moisturizer", "Ceramide moisturizer"

    if has_dehydration:
        phase1_serum = "Hyaluronic Acid serum — apply to damp skin, dehydration is your first priority"
        phase1_serum_key = "hyaluronic_acid"
    else:
        phase1_serum = "Panthenol (B5) serum — barrier repair focus"
        phase1_serum_key = "panthenol"

    has_dark_circles = "dark_circles" in top_concerns

    def build_morning_steps_with_caffeine(base_steps):
        if not has_dark_circles:
            return base_steps

        spf_position = len(base_steps)
        for i, step in enumerate(base_steps):
            if step["type"] == "SPF":
                spf_position = i
                break

        caffeine_step = {
            "step":        99,
            "type":        "Eye Cream",
            "instruction": "Caffeine eye cream — apply cold, morning only. Safe during all phases.",
            "why":         "Sensitivity-safe; no conflict with barrier repair ingredients",
            "ingredient":  "caffeine",
        }

        new_steps = base_steps[: spf_position] + [caffeine_step] + base_steps[spf_position:]
        return new_steps

    # Every step names its ingredient key (None = no keyed ingredient), so the
    # engine can expose per-phase ingredient_keys for product matching (E-4).
    phase1_morning = [
        {"step": 1, "type": "Cleanser",    "instruction": cleanser_first,                          "why": "No actives, no SLS, no fragrance", "ingredient": None},
        {"step": 2, "type": "Serum",       "instruction": phase1_serum,                            "why": "Core barrier or hydration repair", "ingredient": phase1_serum_key},
        {"step": 3, "type": "Moisturizer", "instruction": moisturizer_phase1,                      "why": "Rebuild lipid barrier",            "ingredient": "ceramides"},
        {"step": 4, "type": "SPF",         "instruction": "SPF 30-50 — every morning",            "why": "Prevents further damage",          "ingredient": "spf"},
    ]
    phase1_morning = build_morning_steps_with_caffeine(phase1_morning)

    oiliness_or_comedones = any(c in top_concerns for c in ["comedones", "oiliness"])

    if oiliness_or_comedones:
        phase2_focus = "Introduce Niacinamide — regulates sebum, clears pore congestion, addresses comedones and oiliness, and bridges barrier repair."
    else:
        phase2_focus = "Introduce Niacinamide — addresses acne, pigmentation, oiliness, dullness and barrier simultaneously."

    phase2_morning = [
        {"step": 1, "type": "Cleanser",    "instruction": "Gentle fragrance-free cleanser",        "why": "Still fragrance-free", "ingredient": None},
        {"step": 2, "type": "Serum",       "instruction": "Niacinamide 5%",                        "why": "Multi-target: oil control, acne, pigmentation, barrier, and dullness", "ingredient": "niacinamide"},
        {"step": 3, "type": "Moisturizer", "instruction": moisturizer_light,                       "why": "Lock in active", "ingredient": "ceramides"},
        {"step": 4, "type": "SPF",         "instruction": "SPF 30-50",                             "why": "Mandatory", "ingredient": "spf"},
    ]
    phase2_morning = build_morning_steps_with_caffeine(phase2_morning)

    phase3_morning = [
        {"step": 1, "type": "Cleanser",    "instruction": "Gentle cleanser",      "why": "", "ingredient": None},
        {"step": 2, "type": "Serum",       "instruction": "Niacinamide 5%",       "why": "Maintain previous gains", "ingredient": "niacinamide"},
        {"step": 3, "type": "Moisturizer", "instruction": moisturizer_plain,      "why": "", "ingredient": "ceramides"},
        {"step": 4, "type": "SPF",         "instruction": "SPF 30-50",            "why": "", "ingredient": "spf"},
    ]
    phase3_morning = build_morning_steps_with_caffeine(phase3_morning)

    deferred_notes = []

    if "excess_oil" in top_concerns or "oiliness" in top_concerns:
        deferred_notes.append(
            "You selected excess oil — Niacinamide in Phase 2 directly regulates sebum production "
            "and is a gentle option. "
            "Sebum improvement is expected from week 6 to 8."
        )

    if has_dark_circles:
        deferred_notes.append(
            "Dark circles: Caffeine eye cream is included from Phase 1 — it is safe at all stages."
        )

    if "comedones" in top_concerns:
        deferred_notes.append(
            "Comedones and oiliness: Niacinamide in Phase 2 directly regulates sebum production "
            "and reduces pore congestion. "
            "Steadying oil production first helps stop pores from clogging again."
        )

    # S8-11 C3 (owner decision 13): painful, inflamed or marking acne should not wait for Phase 3.
    if "acne" in top_concerns or "barrier_damage_acne" in top_concerns:
        deferred_notes.append(PHASED_ACNE_NOTE)

    known_concerns = [
        "acne", "pigmentation", "dullness", "dryness", "sensitivity",
        "oiliness", "dark_circles", "comedones", "aging",
    ]
    user_has_no_known_concern = not any(c in top_concerns for c in known_concerns)

    if user_has_no_known_concern:
        deferred_notes.append(
            "You indicated no specific concerns — however, your skin's reactivity required a phased "
            "approach for medical reasons. Azelaic Acid in Phase 3 is included for skin stability, "
            "not because of a concern you selected."
        )

    phases = [
        {
            "number":          1,
            "label":           "Phase 1 - Barrier Repair",
            "duration":        "Weeks 1-6",
            "focus":           "Stabilize your skin barrier before introducing any actives. No exceptions.",
            "morning":         phase1_morning,
            "night": [
                {"step": 1, "type": "Cleanser",    "instruction": cleanser_same,                        "why": "Consistency", "ingredient": None},
                {"step": 2, "type": "Serum",       "instruction": "Centella Asiatica serum",            "why": "Anti-inflammatory barrier repair", "ingredient": "centella"},
                {"step": 3, "type": "Serum",       "instruction": "Panthenol (B5) serum",              "why": "Deep hydration overnight", "ingredient": "panthenol"},
                {"step": 4, "type": "Moisturizer", "instruction": moisturizer_phase1_night,           "why": "Night repair mode", "ingredient": "ceramides"},
            ],
            "hero_step_types":  ("Serum", "Moisturizer"),
            "hero_why":         "Phase 1 barrier repair stack — no actives, all barrier-safe. These rebuild your skin's foundation before anything else is introduced.",
        },
        {
            "number":          2,
            "label":           "Phase 2 - First Active",
            "duration":        "Weeks 6-12",
            "focus":           phase2_focus,
            "morning":         phase2_morning,
            "night": [
                {"step": 1, "type": "Cleanser",    "instruction": "Gentle cleanser",          "why": "", "ingredient": None},
                {"step": 2, "type": "Serum",       "instruction": "Niacinamide 5%",           "why": "Evening application — sebum regulation, pore clearing, and barrier support", "ingredient": "niacinamide"},
                {"step": 3, "type": "Moisturizer", "instruction": moisturizer_plain,         "why": "", "ingredient": "ceramides"},
            ],
            "hero_step_types":  ("Serum",),
            "hero_why":         "The bridge ingredient — simultaneously treats acne, pigmentation, and barrier without conflicting with either concern. Introduced only after Phase 1 is complete.",
        },
        {
            "number":          3,
            "label":           "Phase 3 - Target Remaining Concerns",
            "duration":        "Weeks 12+",
            "focus":           "Add Azelaic Acid — treats acne and pigmentation without aggravating any conflict.",
            "morning":         phase3_morning,
            "night": [
                {"step": 1, "type": "Cleanser",    "instruction": "Gentle cleanser",          "why": "", "ingredient": None},
                {"step": 2, "type": "Serum",       "instruction": "Azelaic Acid 10%",         "why": "Treats acne and pigmentation; it may sting a little at first", "ingredient": "azelaic_acid"},
                {"step": 3, "type": "Moisturizer", "instruction": moisturizer_plain,         "why": "", "ingredient": "ceramides"},
            ],
            "hero_step_types":  ("Serum",),
            "hero_why":         "Azelaic Acid treats acne and fades marks; it may sting a little at first. Added only when barrier is fully stable.",
        },
    ]

    base_notes = [
        PHASED_REASON_NOTES.get(phased_reason, PHASED_NEUTRAL_NOTE),
        PHASED_HERO_NOTES.get(phased_reason, PHASED_HERO_NOTES["barrier_state"]),
        "Do not skip phases. Stability first, treatment second.",
    ]

    all_keys = []
    for phase in phases:
        phase["morning_keys"] = _step_keys(phase["morning"])
        phase["night_keys"] = _step_keys(phase["night"])
        phase["ingredient_keys"] = _unique(phase["morning_keys"] + phase["night_keys"])
        all_keys = _unique(all_keys + phase["ingredient_keys"])

    # E-5: heroes come from the steps each phase actually contains (Serum steps,
    # plus the moisturizer in barrier-repair Phase 1), labelled from the
    # Ingredient table, so a hero is never promised that the routine lacks.
    all_hero_ingredients = _set_phase_heroes(phases)

    return {
        "mode":             "phased",
        "phases":           phases,
        "current_phase":    1,
        "avoid":            _build_avoid_list(top_concerns),
        "notes":            base_notes + deferred_notes,
        # Phased ingredients_used is a flat list of hero labels (standard mode
        # uses dicts with label/why/time); only standard mode renders it.
        "ingredients_used": all_hero_ingredients,
        "ingredient_keys":  all_keys,
    }


# E-16 (Sprint 3 decision 3, 9 Dec 2026): the salicylic acid cleanser is left
# out when the user reports "Often, with redness" or "Very easily; many products
# burn". "Sometimes, mildly" keeps it. A doctor can add it back (DR-6).
REACTIVE_REACTIONS = ("redness", "burning")
REACTIVE_CLEANSER = "Gentle gel cleanser — no actives, no SLS"
REACTIVE_CLEANSER_NOTE = (
    "Because your skin reacts easily, your cleanser has no exfoliating acid. "
    "Acid cleansers can sting and redden reactive skin. A doctor can add one back later if it suits you."
)
# E-16 healthcare follow-up: the next goal and the goal roadmap must not send a
# reactive user to an exfoliating acid either.
REACTIVE_ACID_PATTERN = re.compile(
    r"\b(salicylic|bha|aha|glycolic|lactic|mandelic|exfoliating acids?)\b", re.IGNORECASE)
# S8-11 C5 (owner decision 13): a "Not sure" or missing reaction answer counts as
# reactive for the acid and active gates only (scoring keeps the "slight" default).
UNSURE_REACTION_NOTE = (
    "You weren't sure how your skin reacts to new products, so this routine leaves out exfoliating acids and "
    "strong actives for now. Patch-test anything new; once you know how your skin copes, you can redo the analysis."
)
# S8-11 C2(b) (owner decision 13).
ACNE_DERMATOLOGIST_NOTE = "If your spots aren't better after 8 to 12 weeks, or keep leaving dark marks, see a dermatologist."
REACTIVE_NEXT_GOAL = (
    "Keep your routine gentle and consistent. Because your skin reacts easily, skip exfoliating acids; "
    "if you want stronger treatment later, ask a dermatologist what suits your skin."
)


def _build_standard_routine(data, skin_type, skin_states, top_concerns, is_beginner,
                            has_sensitivity, has_dehydration, has_barrier_dmg,
                            dullness_causes, age_group):
    """
    Build a single morning and night routine for users with no conflicts.
    """

    state_names = [s["state"] for s in skin_states]
    skin_is_sensitive = has_sensitivity or "Compromised Barrier" in state_names

    # cleanser_key names the active in the cleanser, if any. E-14(a): the
    # salicylic acid cleanser used to be plain text outside used_keys, so
    # pregnancy routing and product matching could not see it.
    cleanser_key = None
    reactive_cleanser_swap = False
    # S8-11 C5: an unsure or missing reaction answer is treated as reactive here.
    reaction_unknown = bool(data.get("reaction_unknown"))
    reactive_for_safety = data.get("reaction") in REACTIVE_REACTIONS or reaction_unknown
    if skin_is_sensitive:
        cleanser = "Fragrance-free gentle milk cleanser — no actives, no foaming agents"
    elif skin_type == "Oily" and not has_dehydration and reactive_for_safety:
        # E-16 (Sprint 3 decision 3): exfoliating acids irritate reactive skin.
        cleanser = REACTIVE_CLEANSER
        reactive_cleanser_swap = True
    elif skin_type == "Oily" and not has_dehydration:
        cleanser = "Gel cleanser with Salicylic Acid 0.5-1% — controls oil and clears pores"
        cleanser_key = "salicylic_acid"
    elif skin_type == "Oily" and has_dehydration:
        cleanser = "Gentle gel cleanser (no SLS, no actives) — avoid stripping, skin is dehydrated despite oiliness"
    elif skin_type == "Dry":
        cleanser = "Cream or milk cleanser — no SLS, no foaming agents"
    else:
        cleanser = "Gentle balanced gel cleanser"

    # Moisturizer keys name the ingredient the moisturizer text promises (E-4).
    moisturizer_morning_key = moisturizer_night_key = None
    if skin_type == "Dry" or has_sensitivity:
        moisturizer_morning = "Ceramide-rich moisturizer (medium weight)"
        moisturizer_night = "Ceramide-rich moisturizer (richer at night)"
        moisturizer_morning_key = moisturizer_night_key = "ceramides"
    elif has_dehydration:
        moisturizer_morning = "Water-based gel moisturizer with Glycerin"
        moisturizer_night = "Slightly richer water-gel moisturizer with Ceramides"
        moisturizer_morning_key, moisturizer_night_key = "glycerin", "ceramides"
    elif skin_type == "Oily":
        moisturizer_morning = "Oil-free gel moisturizer — don't skip it; oily skin still needs water"
        moisturizer_night = "Lightweight water-gel moisturizer"
    else:
        moisturizer_morning = "Light moisturizer"
        moisturizer_night = "Slightly richer moisturizer at night"

    reaction_safe = not reactive_for_safety
    none_selected = "none" in _get_list(data, "concerns")
    selected_raw = [c for c in _get_list(data, "concerns") if c != "none"]

    morning_serums = []
    night_serums = []
    used_keys = []
    if cleanser_key:
        used_keys.append(cleanser_key)
    routine_notes = []
    if reaction_unknown:
        routine_notes.append(UNSURE_REACTION_NOTE)
    elif reactive_cleanser_swap:
        routine_notes.append(REACTIVE_CLEANSER_NOTE)

    # --- Dehydration — always the first serum if present ---
    if has_dehydration:
        _add_serum(morning_serums, "Hyaluronic Acid serum — apply to damp skin, hydration foundation", "hyaluronic_acid")
        _add_serum(night_serums,   "Hyaluronic Acid serum — damp skin before moisturizer",             "hyaluronic_acid")
        used_keys.append("hyaluronic_acid")

    # --- Glycerin for oily users who selected dryness ---
    oily_user_selected_dryness = (
        "dryness" in selected_raw and
        skin_type == "Oily" and
        "hyaluronic_acid" not in used_keys
    )
    if oily_user_selected_dryness:
        _add_serum(morning_serums, "Glycerin serum or toner — lightweight hydration safe for oily skin", "glycerin")
        _add_serum(night_serums,   "Glycerin — locks in moisture without heaviness",                      "glycerin")
        used_keys.append("glycerin")

    # --- Route based on sensitivity ---
    if has_sensitivity or has_barrier_dmg:
        _add_serum(morning_serums, "Centella Asiatica serum — calms and strengthens barrier", "centella")
        _add_serum(night_serums,   "Panthenol (B5) serum — deep barrier repair overnight",   "panthenol")
        used_keys += ["centella", "panthenol"]

    else:
        # Active treatment route

        # Acne
        if "acne" in top_concerns:
            _add_serum(night_serums, "Niacinamide 5% serum — oil control, anti-inflammatory, and brightening", "niacinamide")
            used_keys.append("niacinamide")
            # S8-11 C2(a): no BHA toner on dehydrated skin (the seed marks it dehydrated_safe=False).
            if not is_beginner and reaction_safe and not none_selected and not has_dehydration:
                # SA-3: users whose marks linger start at the low strength (PIH risk).
                low = data.get("experience") == "intermediate" or data.get("mark_tendency") == "lingers"
                strength = "0.5-1%" if low else "1-2%"
                _add_serum(night_serums, f"Salicylic Acid {strength} toner — pore clearing, alternate nights if sensitive", "salicylic_acid")
                used_keys.append("salicylic_acid")

        # E-14(c): an `if has_barrier_dmg:` -> Azelaic Acid branch used to sit
        # here. It could never run, because this `else` only executes when
        # has_barrier_dmg is False. It was removed rather than made reachable:
        # barrier-damage acne takes the barrier-repair route above (Centella +
        # Panthenol), which matches its timeline ("focus on barrier repair
        # first") and next goal ("after barrier repair, reassess"), and adding a
        # stinging-prone active to a damaged barrier is the opposite of that.

        # Comedones
        if "comedones" in top_concerns and "niacinamide" not in used_keys:
            _add_serum(night_serums, "Niacinamide 5% serum — pore regulation and sebum control (helps with comedones)", "niacinamide")
            used_keys.append("niacinamide")
            # S8-11 C2(a): no BHA toner on dehydrated skin (the seed marks it dehydrated_safe=False).
            if not is_beginner and reaction_safe and not none_selected and not has_dehydration:
                # SA-3: users whose marks linger start at the low strength (PIH risk).
                low = data.get("experience") == "intermediate" or data.get("mark_tendency") == "lingers"
                strength = "0.5-1%" if low else "1-2%"
                _add_serum(night_serums, f"Salicylic Acid {strength} toner — dissolves sebum plugs in pores", "salicylic_acid")
                used_keys.append("salicylic_acid")

        # Oiliness (only if acne and comedones are not already handling it)
        oiliness_not_already_covered = (
            "oiliness" in top_concerns and
            "acne" not in top_concerns and
            "comedones" not in top_concerns
        )
        if oiliness_not_already_covered:
            _add_serum(morning_serums, "Zinc PCA serum — regulates sebum without drying", "zinc_pca")
            used_keys.append("zinc_pca")

        # Dullness
        if "dullness" in top_concerns:
            primary_cause = dullness_causes[0]["cause"] if dullness_causes else "general"
            vitamin_c_safe = reaction_safe

            if primary_cause == "sun_damage" and not is_beginner and vitamin_c_safe:
                _add_serum(morning_serums, "Vitamin C 10% serum — antioxidant brightening (morning + SPF always)", "vitamin_c")
                used_keys.append("vitamin_c")
            elif "niacinamide" not in used_keys:
                _add_serum(morning_serums, "Niacinamide 5% — brightening, sebum regulation, and barrier support", "niacinamide")
                used_keys.append("niacinamide")

        # Pigmentation
        if "pigmentation" in top_concerns:
            if not is_beginner:
                # S8-11 C9 (owner decision 13): with vitamin C in the morning, tranexamic acid
                # moves to the night (the seed allows AM/PM), so the morning has fewer actives.
                tranexamic_slot = night_serums if _has_serum(morning_serums, "vitamin_c") else morning_serums
                _add_serum(tranexamic_slot, "Tranexamic Acid 3-5% — can help fade stubborn pigmentation", "tranexamic_acid")
                used_keys.append("tranexamic_acid")
            else:
                _add_serum(night_serums, "Alpha Arbutin 2% — gentle dark spot reduction for beginners", "alpha_arbutin")
                used_keys.append("alpha_arbutin")
            if "niacinamide" not in used_keys:
                _add_serum(morning_serums, "Niacinamide 5% — fades pigmentation and regulates sebum simultaneously", "niacinamide")
                used_keys.append("niacinamide")

        # Aging
        user_is_old_enough_for_aging = age_group in AGING_ELIGIBLE_AGE_GROUPS
        if "aging" in top_concerns and user_is_old_enough_for_aging:
            if is_beginner:
                _add_serum(night_serums, "Peptide serum — gentle collagen support", "peptides")
                used_keys.append("peptides")
            elif reaction_safe and not none_selected and _has_serum(night_serums, "salicylic_acid"):
                # E-14(b): never stack retinol on the same night as a salicylic
                # acid toner. Stacked irritants raise irritation, and on darker
                # skin irritation is the main route to dark marks (RS-2 #2).
                _add_serum(night_serums, "Peptide serum — a gentle option that pairs well with your salicylic acid toner", "peptides")
                used_keys.append("peptides")
                routine_notes.append(
                    "Retinol is not in this routine because your night routine already has a salicylic acid toner, "
                    "and using both on the same night raises the risk of irritation and dark marks. "
                    "If you want retinol, use it on nights you skip the salicylic acid toner."
                )
            elif reaction_safe and not none_selected:
                _add_serum(night_serums, "Retinol 0.025% — start 2x/week, increase gradually. Never daytime.", "retinol")
                used_keys.append("retinol")
            else:
                _add_serum(night_serums, "Peptide serum — collagen support, a gentle option", "peptides")
                used_keys.append("peptides")

    # --- Dark circles — always runs ---
    if "dark_circles" in top_concerns:
        _add_serum(morning_serums, "Caffeine eye cream — apply cold, morning only", "caffeine")
        morning_serums[-1]["type"] = "Eye Cream"     # S8-11 C8: an eye cream, as in phased mode
        used_keys.append("caffeine")

    # S8-11 C2(b) (owner decision 13).
    if "acne" in top_concerns:
        routine_notes.append(ACNE_DERMATOLOGIST_NOTE)

    # --- E-14(b): no salicylic acid cleanser on a night that already has
    # retinol or a salicylic acid toner (the seed's own caution: never on the
    # same night as another exfoliating acid).
    # S8-11 C4 (owner decision 13; RS-2 #1): the salicylic acid cleanser is a night
    # product (seed time "PM"); the morning gets an active-free gel cleanser.
    morning_cleanser, morning_cleanser_key = cleanser, cleanser_key
    if cleanser_key == "salicylic_acid":
        morning_cleanser, morning_cleanser_key = REACTIVE_CLEANSER, None
    night_cleanser, night_cleanser_key = cleanser, cleanser_key
    if cleanser_key == "salicylic_acid" and _has_serum(night_serums, "retinol"):
        night_cleanser = "Gentle balanced gel cleanser — no actives on the nights you use retinol"
        night_cleanser_key = None
    elif cleanser_key == "salicylic_acid" and _has_serum(night_serums, "salicylic_acid"):
        night_cleanser = "Gentle balanced gel cleanser — your salicylic acid toner already does this job at night"
        night_cleanser_key = None

    # --- Build the final step-by-step routines ---
    def build_routine_steps(serum_list, cleanser_text, cleanser_ingredient, moisturizer_text, moisturizer_ingredient, include_spf):
        steps = []

        steps.append({
            "step":        1,
            "type":        "Cleanser",
            "instruction": cleanser_text,
            "why":         "Removes residue without disrupting barrier",
            "ingredient":  cleanser_ingredient,
        })

        for serum in serum_list:
            next_step_number = len(steps) + 1
            steps.append({
                "step":        next_step_number,
                "type":        serum.get("type", "Serum"),
                "instruction": serum["instruction"],
                "why":         serum["why"],
                "ingredient":  serum["ingredient"],
            })

        steps.append({
            "step":        len(steps) + 1,
            "type":        "Moisturizer",
            "instruction": moisturizer_text,
            "why":         "Seals in actives and maintains barrier hydration",
            "ingredient":  moisturizer_ingredient,
        })

        if include_spf:
            sun = data.get("sun_exposure", "")
            if sun == "high_sun":
                spf_instruction = "SPF 50 PA++++ — mandatory for your sun exposure level. Reapply every 2 hours outdoors."
            else:
                spf_instruction = "SPF 30-50 — last step every morning, most important anti-aging and anti-pigmentation product"

            steps.append({
                "step":        len(steps) + 1,
                "type":        "SPF",
                "instruction": spf_instruction,
                "why":         "Prevents UV-induced melanin overproduction and collagen breakdown",
                "ingredient":  "spf",
            })

        return steps

    morning_steps = build_routine_steps(morning_serums, morning_cleanser, morning_cleanser_key, moisturizer_morning, moisturizer_morning_key, include_spf=True)
    night_steps = build_routine_steps(night_serums, night_cleanser, night_cleanser_key, moisturizer_night, moisturizer_night_key, include_spf=False)

    # --- Build note for when routine is based on behavioral signals only ---
    explicitly_none = "none" in _get_list(data, "concerns")
    selected_by_user = [c for c in _get_list(data, "concerns") if c != "none"]

    if not selected_by_user and top_concerns:
        if explicitly_none:
            routine_notes.append("You didn't pick a concern, so this routine is based on your other answers.")
        else:
            routine_notes.append("These recommendations are based on your behavioral answers and age profile, not your selected concerns.")

    # --- Build ingredient intelligence list ---
    # The cleanser's active is keyed (for product matching and pregnancy
    # routing) but not listed here: its seed row describes the leave-on toner
    # (strength, PM timing), which would contradict the AM/PM wash-off cleanser.
    serum_keys = {serum["ingredient"] for serum in morning_serums + night_serums}
    ingredient_db = get_ingredient_db()
    ingredients_used = []
    for key in used_keys:
        if key == cleanser_key and key not in serum_keys:
            continue
        if key in ingredient_db:
            ingredient_data = ingredient_db[key]
            ingredients_used.append({
                "label":   ingredient_data["label"],
                "why":     ingredient_data["why"],
                "time":    ingredient_data["time"],
                "caution": ingredient_data.get("caution", ""),   # E-3: shown for everyone
            })

    morning_keys = _step_keys(morning_steps)
    night_keys = _step_keys(night_steps)

    return {
        "mode":             "standard",
        "morning":          morning_steps,
        "night":            night_steps,
        "avoid":            _build_avoid_list(top_concerns),
        "notes":            routine_notes,
        "ingredients_used": ingredients_used,
        "morning_keys":     morning_keys,
        "night_keys":       night_keys,
        "ingredient_keys":  _unique(morning_keys + night_keys),
    }


# =============================================================================
# STEP 10 — SKIN STORY
# =============================================================================

def build_skin_story(skin_type, skin_states, top_concerns, oil_score, dry_score, data):
    """
    Generate a natural language summary of the user's skin.
    """

    sentence_parts = []
    state_names = [s["state"] for s in skin_states]

    if skin_type == "Oily" and "Dehydrated" in state_names:
        sentence_parts.append("Your skin produces excess oil throughout the day but shows clear signs of water dehydration underneath — a very common condition called dehydrated oily skin.")
        sentence_parts.append("The tightness after washing is NOT dryness — it is your skin lacking water while still overproducing oil. These are two separate systems that need separate treatment.")
    elif skin_type == "Oily":
        sentence_parts.append("Your skin consistently produces excess sebum throughout the day. This is a structural characteristic of your skin type, not caused by diet or habits alone.")
    elif skin_type == "Dry":
        sentence_parts.append("Your skin produces less natural oil than average and shows signs of moisture barrier weakness. Hydration and barrier repair are your non-negotiable foundation.")
    elif skin_type == "Combination":
        sentence_parts.append("Your skin behaves differently across zones — oilier in the T-zone and drier or balanced on the cheeks. This is the most common skin type in Bangladesh's climate.")
    elif skin_type == "Normal":
        sentence_parts.append("Your skin appears balanced: comfortable after washing, no midday shine and no flaking. That is less common in Bangladesh's humid, high-UV environment, so protection is your main job.")
    else:
        sentence_parts.append("Your skin appears relatively balanced — less common in Bangladesh's humid, high-UV environment.")

    if "Sensitized" in state_names:
        sentence_parts.append("Your barrier appears sensitized — likely from product overload or over-exfoliation rather than genetic sensitivity. This usually improves with a consistent, gentle routine.")

    if "Compromised Barrier" in state_names:
        sentence_parts.append("Flaking combined with reactive skin strongly indicates a compromised barrier. This is the root cause of several of your other concerns and must be addressed first.")

    if "Congested" in state_names:
        sentence_parts.append("Your pores show active congestion — sebum is not clearing efficiently, which contributes to both blackheads and breakout risk.")

    primary_concern = top_concerns[0] if top_concerns else None

    if primary_concern == "acne":
        sentence_parts.append("Acne is your dominant concern. The routine prioritizes sebum regulation and anti-inflammatory ingredients.")
    elif primary_concern == "barrier_damage_acne":
        sentence_parts.append("Your breakouts appear barrier-damage driven rather than sebum-driven — an important distinction. Standard acne treatments would make this worse. Barrier repair comes first.")
    elif primary_concern == "pigmentation":
        sentence_parts.append("Pigmentation is your primary concern. Bangladesh's UV Index reaches 9-11 from March-October — daily SPF is as important as any brightening ingredient you apply.")
    elif primary_concern == "dehydration":
        sentence_parts.append("Dehydration is your most urgent and fastest-to-fix concern. Most people feel a significant difference within 1-2 weeks of consistent hydration layering.")
    elif primary_concern == "sensitivity":
        sentence_parts.append("Your skin's reactivity is the main limiting factor right now. Every recommendation is filtered through this — nothing that your barrier cannot currently handle.")

    if data.get("sleep") == "<5":
        sentence_parts.append("Sleep deprivation is actively affecting your skin — it reduces collagen repair, increases inflammation, and worsens dark circles. The routine alone cannot fully compensate.")

    return " ".join(sentence_parts)


# =============================================================================
# STEP 11 — CONSISTENCY CHECK
# =============================================================================

def check_consistency(data, skin_type, scores, skin_states, validation_notes):
    """
    Identify unusual patterns in the data and generate explanatory notes.
    """

    issues = list(validation_notes)
    state_names = [s["state"] for s in skin_states]
    after_wash = data.get("after_wash", "")
    after_hours = data.get("after_hours", "")

    if skin_type == "Dry" and scores.get("oiliness", 0) >= 2:
        issues.append(ISSUE_OILY_SIGNALS_ON_DRY)

    if data.get("sleep") in ["7-8"] and scores.get("dullness", 0) >= 3:
        issues.append("You report adequate sleep but dullness is high — the cause is likely dehydration or sun damage, not lifestyle. The routine addresses this directly.")

    if "Dehydrated" in state_names and skin_type == "Oily":
        issues.append("Your tight-after-washing + oily-later pattern is NOT a contradiction — it is dehydrated oily skin. Your routine is adjusted accordingly.")

    if after_wash == "oily" and after_hours == "dry":
        issues.append(ISSUE_OILY_WASH_DRY_LATER)

    selected = [c for c in _get_list(data, "concerns") if c != "none"]
    if not selected and sum(scores.values()) >= 6:
        issues.append("You did not select any concerns but behavioral answers point to several. Results are based on your behavioral signals — review carefully.")

    return issues


# =============================================================================
# STEP 12 — TIMELINE AND NEXT GOAL
# =============================================================================

def get_timeline(top_concerns, use_phased):
    """
    Return the expected improvement timeline for the primary concern.
    """

    if use_phased:
        return {
            "weeks":         "12-16",
            "popup":         "Your routine has 3 phases over 12+ weeks. Each phase has a specific purpose — do not rush ahead.",
            "purge_warning": False,
        }

    if not top_concerns:
        return None

    concern_timelines = get_concern_timelines()
    primary_concern = top_concerns[0]
    return concern_timelines.get(primary_concern)


def get_next_goal(top_concerns, use_phased):
    """
    Return the next thing the user should focus on after their first milestone.
    """

    if use_phased:
        return "Complete Phase 1 (barrier repair) fully before thinking ahead. Your only goal for the next 6 weeks is stability."

    if not top_concerns:
        return None

    next_goals = get_next_goals()
    primary_concern = top_concerns[0]
    return next_goals.get(primary_concern)


# =============================================================================
# STEP 13 — REASONING TRACE
# =============================================================================

def _build_reasoning_trace(data, skin_type, skin_states, scores, top_concerns, matched_keywords):
    """
    Build a transparency log showing how each conclusion was reached.
    """

    reasons = []
    after_hours = data.get("after_hours", "")
    after_wash = data.get("after_wash", "")
    pores = data.get("pores", "")
    sleep = data.get("sleep", "")
    reaction = data.get("reaction", "")

    if after_hours == "very_oily":
        reasons.append("Skin is very oily 3 hours after washing — strong oily signal (weight: 3)")
    elif after_hours == "oily_tzone":
        reasons.append("T-zone oiliness detected at 3 hours — combination or dehydrated oily indicator")
    elif after_hours == "dry":
        reasons.append("Skin stays dry hours after washing — dry skin confirmed (weight: 3)")

    if after_wash == "tight" and after_hours in ["very_oily", "oily_tzone"]:
        reasons.append("Tight after wash + oily after hours = dehydrated oily skin pattern detected")

    if pores in ["visible", "very_visible"]:
        reasons.append(f"Pores are {pores.replace('_', ' ')} — sebum activity confirmed, acne and comedone risk elevated")

    if reaction in ["burning", "redness"]:
        reasons.append(f"Skin reaction level: {reaction} — sensitivity flagged as priority concern")

    if sleep == "<5":
        reasons.append("Less than 5 hours sleep — dullness and dark circles scores boosted")

    for state in skin_states:
        reasons.append(f"{state['state']} detected: {state['reason'][: 70]}...")

    if matched_keywords:
        # pitted_scars and pregnancy (E-15) are information-only, not concern signals.
        unique_concerns = set(k["maps_to"] for k in matched_keywords[: 5] if k["maps_to"] not in ("pitted_scars", "pregnancy"))
        if unique_concerns:
            reasons.append(f"Plain text analysis found signals for: {', '.join(sorted(unique_concerns))}")

    # FC-4: the camera check.
    bands = camera_bands(data)
    if bands:
        labels = {"oiliness": "shine", "redness": "redness", "dark_circles": "under-eye darkness", "uneven_tone": "uneven tone"}
        reasons.append("Camera check: " + ", ".join(f"{labels[k]} {v}" for k, v in bands.items()) + " (provisional readings)")
    if data.get("after_hours_source") == "camera":
        reasons.append("No after-hours answer: the shine in your photo was used instead")

    for concern in top_concerns:
        reasons.append(f"'{concern}' in top concerns — score: {scores.get(concern, 0)}")

    return reasons


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def _all_keys(recommendation):
    """
    CAM-1: every ingredient a routine will ever use, in every phase. Healthcare
    review H1: comparing only Phase 1 let photo redness bring in a phased plan's
    later actives (niacinamide, azelaic acid), so all phases count.
    """
    keys = set(recommendation.get("ingredient_keys", []))
    for phase in recommendation.get("phases") or []:
        keys |= set(phase.get("ingredient_keys", []))
    return keys


def run_skin_engine(data):
    """
    Run the engine, then enforce CAM-1's cautious-only guarantee.

    When the camera was used, the same answers are also run without it (and, if
    the photo's shine stood in for the after-hours answer, with a neutral
    "normal" in its place). If the camera run has any active ingredient the
    camera-free run doesn't, the camera-free routine is used and the photo's
    readings stay on show. So the camera alone never adds an active.
    """
    result = _run_skin_engine_core(data)
    if result.get("error") or not result.get("camera", {}).get("used"):
        return result
    plain = {key: value for key, value in _normalize_input(data).items() if not key.startswith("camera_")}
    if result["camera"]["after_hours_from_camera"]:
        plain["after_hours"] = "normal"
    baseline = _run_skin_engine_core(plain)
    if baseline.get("error"):
        # Fail closed (healthcare review L5): never fall back to the unchecked camera routine.
        return baseline
    added = _all_keys(result["recommendation"]) - _all_keys(baseline["recommendation"]) - CAMERA_GENTLE_KEYS
    if not added:
        return result
    baseline["camera"] = dict(result["camera"], cautious_fallback=True)
    baseline["confidence"] = result["confidence"]
    notes = [CAMERA_CAUTIOUS_NOTE]
    if result["camera"].get("bands", {}).get("redness") in ("mild", "marked"):
        notes.append(CAMERA_REDNESS_FALLBACK_NOTE)
    baseline["recommendation"]["notes"] = list(baseline["recommendation"].get("notes", [])) + notes
    return baseline


def _run_skin_engine_core(data):
    """
    Run the complete skin analysis engine.

    Takes the form data (request.POST from Django) and returns
    a complete result dictionary containing everything the templates need.

    If required fields are missing, returns an error dictionary instead.
    """

    # --- Step 0: Validate input ---
    is_valid, missing, filled_data, confidence_penalty = validate_minimum_data(data)

    if not is_valid:
        return {
            "error":          True,
            "missing_fields": missing,
            "message":        "Not enough information to generate a result. Please answer at minimum: how your skin feels after washing and after a few hours.",
        }

    data = filled_data

    # --- Step 1: Extract plain text signals ---
    plain_text = data.get("plain_text_input", "") if hasattr(data, "get") else ""
    if not isinstance(plain_text, str):
        plain_text = ""
    plain_text = plain_text[:PLAIN_TEXT_MAX_CHARS]
    plain_text_signals, matched_keywords = extract_plain_text_signals(plain_text)
    # S8-9 healthcare review H1: a mole and a change (or a sore and not healing) anywhere in one sentence.
    if not any(m["keyword"] in MOLE_OR_SORE_WORDS for m in matched_keywords):
        matched_keywords = matched_keywords + [{"keyword": word, "maps_to": "red_flag"} for word in mole_or_sore_signs(plain_text)]

    # --- Step 2: Detect skin type ---
    skin_type, oil_score, dry_score = calculate_skin_type(data)

    # --- Step 3: Detect skin states ---
    skin_states = detect_skin_states(data, oil_score, dry_score)

    # --- Step 4: Get age group ---
    age_group = data.get("age_group") or "unknown"   # already normalized by validate_minimum_data (E-8)

    # --- Step 5: Score all concerns ---
    scores = calculate_concerns(data, skin_type, skin_states, oil_score, dry_score, plain_text_signals, age_group)

    # --- Step 6: Validate concern selections ---
    scores, validation_notes = validate_concerns(data, scores, skin_type, oil_score, dry_score)

    # --- Step 7: Get top 3 concerns ---
    top_concerns = get_top_concerns(
        scores,
        selected=[CONCERN_FORM_TO_SCORE_KEY[c] for c in _get_list(data, "concerns") if c in CONCERN_FORM_TO_SCORE_KEY],
        state_names=[state["state"] for state in skin_states],
    )

    # FC-4: photo readings must never crowd the user's own reported reactivity
    # (or a red photo) out of the top three; that would unlock stronger actives.
    top_concerns = _protect_sensitivity(data, scores, top_concerns)

    # --- Step 8: Detect conflicts ---
    conflict_detected, conflict_pair = detect_conflict(top_concerns)
    # E-2 (D-2): a red flag replaces the routine with the gentle basics, so it
    # also overrides phased mode (no phases, no banner for them).
    red_flag = get_red_flag(matched_keywords)
    phased_reason = None if red_flag else get_phased_reason(skin_states, conflict_detected)
    use_phased = phased_reason is not None

    # --- Step 9: Attribute dullness cause ---
    dullness_causes = attribute_dullness_cause(data, scores, skin_states)

    # --- Step 10: Build recommendation ---
    if red_flag:
        recommendation = _build_basics_routine(data, skin_type, skin_states, top_concerns, red_flag["families"])
    else:
        recommendation = get_recommendation(
            data, skin_type, skin_states, top_concerns,
            use_phased, dullness_causes, age_group, phased_reason,
        )

    # E-3 (D-3): "yes" to pregnant or breastfeeding swaps out every
    # pregnancy_safe=False ingredient. "no" and "prefer not to say" don't filter.
    # E-15 (decision 6): typed pregnancy words switch the same filter on, even
    # when the question was answered "no" or skipped.
    pregnancy_sources = []
    if data.get("pregnancy") == "yes":
        pregnancy_sources.append("question")
    if PREGNANCY_KEYWORD_GROUP in plain_text_signals:
        pregnancy_sources.append("text")
    pregnant = bool(pregnancy_sources)
    if pregnant:
        recommendation = make_recommendation_pregnancy_safe(recommendation, removed_note=False)
        unsafe = pregnancy_unsafe_keys()
        dullness_causes = [
            dict(cause, ingredients=[k for k in cause["ingredients"] if k not in unsafe]) for cause in dullness_causes
        ]

    # --- Step 11: Build skin story ---
    skin_story = build_skin_story(skin_type, skin_states, top_concerns, oil_score, dry_score, data)

    # SA-3 (RS-11 Q6): marks that linger get a sunscreen/low-strength note.
    if data.get("mark_tendency") == "lingers" and not red_flag:
        recommendation["notes"] = list(recommendation.get("notes", [])) + [MARK_TENDENCY_NOTE]

    # Pitted or textured scars (E-13, decided by healthcare review of Q1): an
    # information-only signal. It scores nothing and changes no step; it adds a
    # note that creams can't fill these in and a dermatologist can help.
    if "pitted_scars" in plain_text_signals:
        recommendation["notes"] = list(recommendation.get("notes", [])) + [PITTED_SCAR_NOTE]

    # --- Step 12: Get timeline and next goal ---
    # E-2: no "weeks to results" promise for a red-flag result.
    timeline = None if red_flag else get_timeline(top_concerns, use_phased)
    next_goal = RED_FLAG_NEXT_GOAL if red_flag else get_next_goal(top_concerns, use_phased)
    if pregnant and not red_flag and next_goal and unsafe_word_pattern().search(next_goal):
        next_goal = PREGNANCY_NEXT_GOAL
    # S8-11 review H1: an unsure or skipped reaction answer counts as reactive for every acid gate, not only the routine's.
    reactive = data.get("reaction") in REACTIVE_REACTIONS or bool(data.get("reaction_unknown"))
    if reactive and not red_flag and next_goal and REACTIVE_ACID_PATTERN.search(next_goal):
        next_goal = REACTIVE_NEXT_GOAL

    # --- Step 13: Consistency check and reasoning trace ---
    issues = check_consistency(data, skin_type, scores, skin_states, validation_notes)
    disagreements = camera_disagreements(data)
    confidence = compute_confidence(missing, issues, disagreements, data.get("unsure_fields") or ())
    reasoning = _build_reasoning_trace(data, skin_type, skin_states, scores, top_concerns, matched_keywords)

    return {
        "error":              False,
        "skin_type":          skin_type,
        "skin_states":        skin_states,
        "skin_story":         skin_story,
        "top_concerns":       top_concerns,
        "scores":             scores,
        "conflict_detected":  conflict_detected,
        # E-16: the user reports redness or burning; no exfoliating acids anywhere.
        "reactive_filter":    reactive,
        "conflict_pair":      conflict_pair,
        "phased_reason":      phased_reason,
        "red_flag":           red_flag,
        "pregnancy":          data.get("pregnancy", ""),
        # E-15: True when the question said "yes" or the text mentioned pregnancy.
        "pregnancy_filter":   pregnant,
        "pregnancy_sources":  pregnancy_sources,
        "pregnancy_awareness": PREGNANCY_AWARENESS if pregnant else "",
        "mark_tendency":      data.get("mark_tendency", "unsure"),
        "recommendation":     recommendation,
        "dullness_causes":    dullness_causes,
        "timeline":           timeline,
        "next_goal":          next_goal,
        "issues":             issues,
        "reasoning":          reasoning,
        "plain_text_signals": plain_text_signals,
        "matched_keywords":   matched_keywords,
        "confidence":         confidence,
        "confidence_penalty": confidence_penalty,
        # SA-2: one source of truth. The warning shows whenever the confidence
        # card is below "high" (3+ skipped answers or any contradiction).
        "show_confidence_warning": confidence["level"] != "high",
        "age_group":          age_group,
        # FC-4: what the camera check contributed, and where it disagrees.
        "camera": {
            "used": bool(camera_bands(data)),
            "bands": camera_bands(data),
            "after_hours_from_camera": data.get("after_hours_source") == "camera",
            "disagreements": disagreements,
        },
    }
