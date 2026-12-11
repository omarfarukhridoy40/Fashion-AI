"""
Sprint 5 (DR-*): pure booking rules. No models, no database: the services and
views call these with plain values, so the rules are unit-testable on their own.
"""

import copy
import re
from datetime import timedelta
from zoneinfo import ZoneInfo

# Slots are stored in UTC and shown, entered and emailed in Bangladesh time.
DHAKA = ZoneInfo("Asia/Dhaka")

# RS-13 §3 PROVISIONAL: loose on purpose; the owner's manual BMDC check is the real control.
BMDC_PATTERN = r"^(A-)?\d{1,6}$"
# RS-13 §2 PROVISIONAL: the fee is set per doctor, whole taka.
FEE_MIN, FEE_MAX = 100, 10000
SLOT_MINUTES = (15, 20, 30, 45, 60)
MAX_DAYS_AHEAD = 60          # PROVISIONAL: a doctor can open slots up to 60 days ahead
MAX_OPEN_SLOTS = 200         # PROVISIONAL: a cap per doctor on future slots


def bmdc_ok(number):
    return bool(re.fullmatch(BMDC_PATTERN, (number or "").strip()))


def normalise_bmdc(number):
    """Trim, upper-case the 'A-' prefix and drop leading zeros: ' a-00123 ' -> 'A-123'."""
    text = (number or "").strip().upper()
    prefix = "A-" if text.startswith("A-") else ""
    digits = text[len(prefix):]
    return prefix + (digits.lstrip("0") or "0") if digits.isdigit() else text


def overlaps(start_a, minutes_a, start_b, minutes_b):
    """True when two slots share any time (touching end-to-start is fine)."""
    return start_a < start_b + timedelta(minutes=minutes_b) and start_b < start_a + timedelta(minutes=minutes_a)


def slot_errors(starts_at, minutes, now, existing=(), open_count=0):
    """
    Error codes for a new slot. `existing` is the doctor's other slots as
    (starts_at, minutes) pairs; `open_count` is how many future slots they have.
    """
    errors = []
    if minutes not in SLOT_MINUTES:
        errors.append("minutes")
    if starts_at <= now:
        errors.append("past")
    elif starts_at > now + timedelta(days=MAX_DAYS_AHEAD):
        errors.append("too_far")
    if minutes in SLOT_MINUTES and any(overlaps(starts_at, minutes, start, length) for start, length in existing):
        errors.append("overlap")
    if open_count >= MAX_OPEN_SLOTS:
        errors.append("too_many")
    return errors


# DR-2 booking rules.
PENDING, PAID, CONFIRMED, COMPLETED, CANCELLED = "pending_payment", "payment_submitted", "confirmed", "completed", "cancelled"
STATUSES = (PENDING, PAID, CONFIRMED, COMPLETED, CANCELLED)
ACTIVE = (PENDING, PAID, CONFIRMED)          # holds its slot
BOOK_LEAD = timedelta(hours=2)               # PROVISIONAL: book at least 2 hours ahead (time to pay)
MAX_ACTIVE_PER_PATIENT = 3                   # PROVISIONAL
MAX_PHOTOS = 3
MAX_PHOTO_BYTES = 5 * 1024 * 1024
MAX_PHOTO_PIXELS = 25_000_000                # DR-2 review H3: refuse images above 25 megapixels before decoding
PHOTO_MAX_SIDE = 2000                        # photos are re-encoded (drops EXIF, incl. GPS) and shrunk to this
REASON_MAX = 1000


def booking_errors(slot_start, now, slot_taken, active_count, consent):
    """Error codes for a new booking of one slot."""
    errors = []
    if not consent:
        errors.append("consent")
    if slot_taken:
        errors.append("taken")
    elif slot_start < now + BOOK_LEAD:
        errors.append("too_soon")
    if active_count >= MAX_ACTIVE_PER_PATIENT:
        errors.append("too_many")
    return errors


def can_cancel(status, slot_start, now):
    return status in ACTIVE and slot_start > now


def can_reschedule(status, slot_start, now):
    return status in ACTIVE and slot_start > now


def snapshot(result, taken_at):
    """
    The part of a skin result a doctor sees, frozen at booking time. `result`
    is the engine's dict; only plain values are kept.
    """
    if not isinstance(result, dict):
        return {}
    routine = result.get("recommendation") or {}
    steps = {part: [{"step": s.get("step"), "type": s.get("type"), "instruction": s.get("instruction"), "ingredient": s.get("ingredient")}
                    for s in routine.get(part, []) if isinstance(s, dict)]
             for part in ("morning", "night") if isinstance(routine.get(part), list)}
    confidence = result.get("confidence") or {}
    return {
        "taken_at": taken_at.isoformat(),
        "skin_type": result.get("skin_type", ""),
        "top_concerns": list(result.get("top_concerns") or []),
        "skin_states": [s.get("state") for s in result.get("skin_states") or [] if isinstance(s, dict)],
        "red_flag": bool(result.get("red_flag")),
        "pregnant": bool(result.get("pregnancy_filter")),
        "confidence": confidence.get("level", "") if isinstance(confidence, dict) else "",
        "routine": steps,
    }


# DR-3 payment, Stage A (manual): the patient sends the fee by bKash to the business
# number and enters the transaction ID; the owner checks it and confirms in the admin.
TXID_PATTERN = r"^[A-Z0-9]{10}$"        # PROVISIONAL: bKash TrxIDs are 10 letters and digits
PAY_WITHIN = timedelta(hours=24)        # PROVISIONAL: an unpaid booking is released after 24 hours
RELEASE_GRACE = timedelta(hours=1)      # DR-3 review H3: a late payer still has an hour before the release runs
MAX_TXID_ATTEMPTS = 5                   # DR-3 review M7: TxID entries per booking


def normalise_txid(text):
    """Spaces removed; ASCII letters and digits only, upper-cased (DR-3 review: no Unicode look-alikes such as 'ı')."""
    text = re.sub(r"\s+", "", text or "")
    return text.upper() if re.fullmatch(r"[A-Za-z0-9]*", text) else text


def txid_ok(text):
    return bool(re.fullmatch(TXID_PATTERN, normalise_txid(text)))


def can_submit_payment(status, slot_start, now):
    """A TxID can be entered while waiting for payment, or corrected before the owner confirms."""
    return status in (PENDING, PAID) and slot_start > now


def unpaid_expired(status, window_from, slot_start, now):
    """An unpaid booking is released after PAY_WITHIN plus the grace hour, or once its time has come."""
    return status == PENDING and (now - window_from >= PAY_WITHIN + RELEASE_GRACE or slot_start <= now)


# ── DR-4 consultation ─────────────────────────────────────────────────────
# S8-5 (owner decision 5): Google Meet only. The doctor pastes a Meet link; nothing else is accepted or generated.
MEET_HOST = "meet.google.com"
MEET_CODE = re.compile(r"/[a-z]{3}-[a-z]{4}-[a-z]{3}")      # a Meet room, e.g. /abc-defg-hij
VIDEO_LINK_MAX = 300
NOTES_MAX = 5000
NOTES_FROM = timedelta(minutes=15)       # PROVISIONAL: notes can be written from 15 minutes before the start
FOLLOW_UP_MAX_DAYS = 180


def video_link_ok(url):
    """S8-5: only https://meet.google.com/<abc-defg-hij> (a query such as ?authuser=1 is fine; no port, credentials or fragment)."""
    from urllib.parse import urlsplit

    if not url or len(url) > VIDEO_LINK_MAX or any(c.isspace() for c in url):
        return False
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    return (parts.scheme == "https" and parts.netloc == MEET_HOST and parts.hostname == MEET_HOST and port is None
            and not parts.fragment and bool(MEET_CODE.fullmatch(parts.path)))


NOTES_EDIT_WINDOW = timedelta(hours=72)   # PROVISIONAL (DR-4 review M2): notes can be changed up to 72 hours after the end


def can_write_notes(status, slot_start, now, minutes=60):
    """From 15 minutes before the start until 72 hours after the end, on a confirmed or completed booking."""
    ends = slot_start + timedelta(minutes=minutes)
    return status in (CONFIRMED, COMPLETED) and slot_start - NOTES_FROM <= now <= ends + NOTES_EDIT_WINDOW


def slot_ended(slot_start, minutes, now):
    return slot_start + timedelta(minutes=minutes) <= now


def follow_up_errors(follow_up_on, today):
    if follow_up_on is None:
        return []
    if follow_up_on <= today or (follow_up_on - today).days > FOLLOW_UP_MAX_DAYS:
        return ["follow_up"]
    return []


# ── DR-6 doctor control of the routine ────────────────────────────────────
ROUTINE_PARTS = ("morning", "night")
CHANGE_ACTIONS = ("add", "change", "remove", "revert")
STEP_TYPE_MAX = 40
CHANGE_TEXT_MAX = 300
ROUTINE_EDIT_AFTER = timedelta(days=30)      # PROVISIONAL: the doctor can change the routine until 30 days after the consultation


def step_key(step_type):
    return " ".join((step_type or "").split()).lower()


ROUTINE_CHANGE_EXPIRES = timedelta(days=180)   # PROVISIONAL (clinical review 4): a doctor's change pauses 6 months after it was made
SAFETY_FLAGS = ("pregnant", "red_flag", "reactive")


def safety_context(result):
    """The result's safety flags; stored with each change so a later change in the patient's skin pauses it (clinical review 1, 4)."""
    return {"pregnant": bool(result.get("pregnancy_filter")), "red_flag": bool(result.get("red_flag")),
            "reactive": bool(result.get("reactive_filter"))}


def effective_changes(changes):
    """The latest change per (part, step type), in the order of the latest changes; a 'revert' hands the step back to the engine."""
    latest = {}
    for change in changes:
        key = (change["part"], step_key(change["step_type"]))
        latest.pop(key, None)
        latest[key] = change
    return [c for c in latest.values() if c["action"] != "revert"]


def pause_reason(change, context, now):
    """
    Clinical review 1 and 4: why a doctor's change is held back, or "".
    - pregnancy: the patient is (or may be) pregnant now and the doctor didn't confirm the product is safe in pregnancy;
    - changed: the patient's answers now raise a safety flag (red flag, reactive skin, pregnancy) that wasn't there when the doctor made it;
    - expired: the change is older than ROUTINE_CHANGE_EXPIRES.
    While paused, the app's own step is shown and the patient is told to check with their doctor.
    """
    context = context or {}
    if context.get("pregnant") and change["action"] in ("add", "change") and not change.get("pregnancy_confirmed"):
        return "pregnancy"
    made = change.get("context") or {}
    if any(context.get(flag) and not made.get(flag) for flag in SAFETY_FLAGS):
        return "changed"
    created = change.get("created_at")
    if now and created:
        from datetime import datetime

        if isinstance(created, str):
            created = datetime.fromisoformat(created)
        if now - created > ROUTINE_CHANGE_EXPIRES:
            return "expired"
    return ""


def _routine_lists(recommendation):
    if recommendation.get("mode") == "phased":
        for phase in recommendation.get("phases") or []:
            for part in ROUTINE_PARTS:
                yield part, phase.setdefault(part, [])
    else:
        for part in ROUTINE_PARTS:
            yield part, recommendation.setdefault(part, [])


def routine_step_types(recommendation, part):
    """The step types the routine has for `part` (any phase), lower-cased."""
    return {step_key(s.get("type")) for p, steps in _routine_lists(copy.deepcopy(recommendation or {})) if p == part for s in steps}


def _unique(items):
    out = []
    for item in items:
        if item and item not in out:
            out.append(item)
    return out


def _apply_one(steps, change, removed, may_add):
    """Apply one change to one step list. Every step of that type is affected (a doctor's step replaces all of them)."""
    key = step_key(change["step_type"])
    matches = [i for i, s in enumerate(steps) if step_key(s.get("type")) == key]
    if change["action"] == "remove":
        for i in reversed(matches):
            steps.pop(i)
        if matches:
            removed[(change["part"], key)] = {
                "part": change["part"], "type": change["step_type"], "changed_by": change["doctor_name"],
                "doctor_note": change.get("note", ""), "created_at": change.get("created_at", "")}
        return
    step = {"type": change["step_type"], "instruction": change["instruction"], "why": change.get("note", ""), "ingredient": None,
            "changed_by": change["doctor_name"], "doctor_action": change["action"], "doctor_note": change.get("note", ""),
            "changed_at": change.get("created_at", "")}
    if change.get("prescription"):
        # S8-6: the patient sees who prescribed it and their BMDC number; it is the doctor's responsibility.
        step["prescribed_by"] = f"{change['doctor_name']} (BMDC {change.get('bmdc', '')})"
    if matches:
        steps[matches[0]] = step
        for i in reversed(matches[1:]):
            steps.pop(i)
    elif not may_add:
        return
    elif steps and step_key(steps[-1].get("type")) == "spf":
        steps.insert(len(steps) - 1, step)       # keep sunscreen last
    else:
        steps.append(step)


def apply_routine_changes(recommendation, changes, context=None, now=None):
    """
    The engine routine with the doctor's changes applied on top. Pure: the input is not changed.
    A change is keyed on (part, step type), never on the engine's wording, so a regenerated
    routine can't silently undo it: a changed step whose type the engine no longer produces
    is added back. Doctor steps carry `changed_by`; removed steps are listed in `doctor_removed`,
    held-back changes in `doctor_paused` (see pause_reason). Product matching only follows engine
    ingredients, so a doctor's step never gets a made-up product.
    Phased plans (clinical review 5): a change or removal touches only the phases that have that
    step type; a new step (or one the engine no longer has) goes into the last phase only, never
    into the earlier barrier-repair phases.
    """
    if not recommendation:
        return recommendation
    rec = copy.deepcopy(recommendation)
    paused, active = [], []
    for change in effective_changes(changes):
        reason = pause_reason(change, context, now)
        if reason:
            paused.append({"part": change["part"], "type": change["step_type"], "action": change["action"],
                           "changed_by": change["doctor_name"], "reason": reason, "doctor_id": change.get("doctor_id")})
        else:
            active.append(change)
    rec["doctor_paused"] = paused
    # S8-8 (owner decision 9): a change that ran out after 6 months asks for a check-up with the doctor who made it
    # (one entry per doctor); a change held back for safety keeps the "check with your doctor" notice.
    rec["doctor_paused_safety"] = [p for p in paused if p["reason"] != "expired"]
    checkup = []
    for item in paused:
        entry = {"doctor_id": item["doctor_id"], "doctor_name": item["changed_by"]}
        if item["reason"] == "expired" and entry not in checkup:
            checkup.append(entry)
    rec["doctor_checkup"] = checkup
    if not active:
        return rec
    before = {s.get("ingredient") for _part, steps in _routine_lists(copy.deepcopy(rec)) for s in steps if s.get("ingredient")}
    removed = {}
    phases = rec.get("phases") or [] if rec.get("mode") == "phased" else [rec]
    for change in active:
        part, key = change["part"], step_key(change["step_type"])
        has = [p for p in phases if any(step_key(s.get("type")) == key for s in p.setdefault(part, []))]
        if has:
            for p in has:
                _apply_one(p[part], change, removed, may_add=False)
        elif phases and change["action"] != "remove":
            _apply_one(phases[-1].setdefault(part, []), change, removed, may_add=True)
    for part, steps in _routine_lists(rec):
        for number, step in enumerate(steps, start=1):
            step["step"] = number
    present = {s.get("ingredient") for _part, steps in _routine_lists(rec) for s in steps if s.get("ingredient")}
    for name in ("ingredient_keys", "morning_keys", "night_keys"):
        if isinstance(rec.get(name), list):
            rec[name] = [k for k in rec[name] if k in present]
    if rec.get("mode") == "phased":          # django review M1: per-phase keys follow the steps too
        for phase in phases:
            phase["morning_keys"] = _unique(s.get("ingredient") for s in phase.get("morning", []))
            phase["night_keys"] = _unique(s.get("ingredient") for s in phase.get("night", []))
            phase["ingredient_keys"] = _unique(phase["morning_keys"] + phase["night_keys"])
            if isinstance(phase.get("hero_keys"), list):
                kept = [i for i, k in enumerate(phase["hero_keys"]) if k in present]
                labels = phase.get("hero_ingredients") or []
                phase["hero_ingredients"] = [labels[i] for i in kept if i < len(labels)]
                phase["hero_keys"] = [phase["hero_keys"][i] for i in kept]
    rec["doctor_dropped_keys"] = sorted(before - present)
    rec["doctor_removed"] = list(removed.values())
    rec["doctor_changed"] = True
    return rec


def routine_change_errors(part, step_type, action, instruction, note, existing_types, overridden, pregnant, pregnancy_confirmed,
                          is_prescription=False, doctor_verified=False):
    """
    Codes: part, step_type, action, instruction, note, note_required, not_found, exists, nothing_to_revert, pregnancy_confirm,
    rx_not_allowed (S8-6: only a BMDC-verified doctor prescribes), rx_flag_required (a prescription-only medicine named
    without marking it a prescription), rx_needs_a_step (only an added or changed step can be a prescription),
    rx_pregnancy_unsafe (harmful in pregnancy, refused for a patient who is or may be pregnant), rx_isotretinoin (never
    through the app).
    """
    from skin.rx_only import ISOTRETINOIN_TERMS, PREGNANCY_UNSAFE_TERMS, rx_terms_in

    if part not in ROUTINE_PARTS:
        return ["part"]
    if action not in CHANGE_ACTIONS:
        return ["action"]
    key = step_key(step_type)
    if not key or len(key) > STEP_TYPE_MAX:
        return ["step_type"]
    if len(note or "") > CHANGE_TEXT_MAX:
        return ["note"]
    if action in ("change", "remove") and not (note or "").strip():
        return ["note_required"]          # clinical review 7: a doctor overriding the app says why
    if is_prescription and action not in ("add", "change"):
        return ["rx_needs_a_step"]
    if is_prescription and not doctor_verified:
        return ["rx_not_allowed"]
    if action in ("add", "change"):
        if not (instruction or "").strip() or len(instruction) > CHANGE_TEXT_MAX:
            return ["instruction"]
        named = set(rx_terms_in(f"{step_type} {instruction}"))
        if named & ISOTRETINOIN_TERMS:
            return ["rx_isotretinoin"]        # healthcare review H1: needs pregnancy prevention and blood tests, outside the app
        if named and not is_prescription:
            return ["rx_flag_required"]
        if pregnant and named & PREGNANCY_UNSAFE_TERMS:
            return ["rx_pregnancy_unsafe"]    # healthcare review H1: harmful in pregnancy; a tick doesn't unlock it
        if pregnant and not pregnancy_confirmed:
            return ["pregnancy_confirm"]
    if action in ("change", "remove") and key not in existing_types:
        return ["not_found"]
    if action == "add" and key in existing_types:
        return ["exists"]                 # django review M2: use 'change' for a step the routine already has
    if action == "revert" and key not in overridden:
        return ["nothing_to_revert"]
    return []


# ── Sprint 5 security review ─────────────────────────────────────────────
DOCTOR_ACCESS_AFTER = timedelta(days=90)   # PROVISIONAL (H2): the doctor sees the patient's attachments until 90 days after


def txid_hash(txid):
    """H1: the ledger keeps a hash, so a deleted patient's TxID still can't be reused but isn't stored readable."""
    import hashlib

    return hashlib.sha256(normalise_txid(txid).encode()).hexdigest()
