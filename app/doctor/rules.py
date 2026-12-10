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
JITSI_BASE = "https://meet.jit.si/"
VIDEO_LINK_MAX = 300
NOTES_MAX = 5000
NOTES_FROM = timedelta(minutes=15)       # PROVISIONAL: notes can be written from 15 minutes before the start
FOLLOW_UP_MAX_DAYS = 180


def jitsi_room(token):
    """A hard-to-guess public Jitsi Meet room (no account or API; the doctor joins first as moderator)."""
    return f"{JITSI_BASE}FashionAI-{token}"


def video_link_ok(url):
    """An https link with a host, no credentials, no spaces (Jitsi, Google Meet, Zoom and the like)."""
    from urllib.parse import urlsplit

    if not url or len(url) > VIDEO_LINK_MAX or any(c.isspace() for c in url):
        return False
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme == "https" and bool(parts.hostname) and "@" not in parts.netloc and "." in parts.hostname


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


def effective_changes(changes):
    """The latest change per (part, step type), oldest first; a 'revert' hands the step back to the engine."""
    latest = {}
    for change in changes:
        latest[(change["part"], step_key(change["step_type"]))] = change
    return [c for c in latest.values() if c["action"] != "revert"]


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


def apply_routine_changes(recommendation, changes):
    """
    The engine routine with the doctor's changes applied on top. Pure: the input is not changed.
    A change is keyed on (part, step type), never on the engine's wording, so a regenerated
    routine can't silently undo it: a changed step whose type the engine no longer produces
    is added back. Doctor steps carry `changed_by`; removed steps are listed in `doctor_removed`.
    Product matching only follows engine ingredients, so a doctor's step never gets a made-up product.
    """
    if not recommendation:
        return recommendation
    rec = copy.deepcopy(recommendation)
    active = effective_changes(changes)
    if not active:
        return rec
    removed = {}
    for part, steps in _routine_lists(rec):
        for change in (c for c in active if c["part"] == part):
            key = step_key(change["step_type"])
            index = next((i for i, s in enumerate(steps) if step_key(s.get("type")) == key), None)
            if change["action"] == "remove":
                if index is not None:
                    steps.pop(index)
                    removed[(part, key)] = {"part": part, "type": change["step_type"], "changed_by": change["doctor_name"],
                                            "doctor_note": change.get("note", "")}
                continue
            step = {"type": change["step_type"], "instruction": change["instruction"], "why": change.get("note", ""), "ingredient": None,
                    "changed_by": change["doctor_name"], "doctor_action": change["action"], "doctor_note": change.get("note", "")}
            if index is not None:
                steps[index] = step
            elif steps and step_key(steps[-1].get("type")) == "spf":
                steps.insert(len(steps) - 1, step)       # keep sunscreen last
            else:
                steps.append(step)
        for number, step in enumerate(steps, start=1):
            step["step"] = number
    present = {s.get("ingredient") for _part, steps in _routine_lists(rec) for s in steps if s.get("ingredient")}
    for name in ("ingredient_keys", "morning_keys", "night_keys"):
        if isinstance(rec.get(name), list):
            rec[name] = [k for k in rec[name] if k in present]
    rec["doctor_removed"] = list(removed.values())
    rec["doctor_changed"] = True
    return rec


def routine_change_errors(part, step_type, action, instruction, note, existing_types, overridden, pregnant, pregnancy_confirmed):
    """Codes: part, step_type, action, instruction, note, not_found, nothing_to_revert, pregnancy_confirm."""
    if part not in ROUTINE_PARTS:
        return ["part"]
    if action not in CHANGE_ACTIONS:
        return ["action"]
    key = step_key(step_type)
    if not key or len(key) > STEP_TYPE_MAX:
        return ["step_type"]
    if len(note or "") > CHANGE_TEXT_MAX:
        return ["note"]
    if action in ("add", "change"):
        if not (instruction or "").strip() or len(instruction) > CHANGE_TEXT_MAX:
            return ["instruction"]
        if pregnant and not pregnancy_confirmed:
            return ["pregnancy_confirm"]
    if action in ("change", "remove") and key not in existing_types:
        return ["not_found"]
    if action == "revert" and key not in overridden:
        return ["nothing_to_revert"]
    return []


# ── Sprint 5 security review ─────────────────────────────────────────────
DOCTOR_ACCESS_AFTER = timedelta(days=90)   # PROVISIONAL (H2): the doctor sees the patient's attachments until 90 days after


def txid_hash(txid):
    """H1: the ledger keeps a hash, so a deleted patient's TxID still can't be reused but isn't stored readable."""
    import hashlib

    return hashlib.sha256(normalise_txid(txid).encode()).hexdigest()
