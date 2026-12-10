"""GR-2: the 28-Day Glow Challenge rules, as pure functions (dates in, facts out)."""

from datetime import timedelta

LENGTH = 28
CHECKPOINTS = (7, 14, 28)
CHANGES = ("better", "same", "worse")
GRACE_DAYS = 7          # a check-in stays open a week after its day (PROVISIONAL)
PHOTO_KEEP_DAYS = 90    # GR-2 healthcare review 7: photos are deleted 90 days after day 28 (PROVISIONAL, owner/clinician)


def day_number(started_on, today):
    """1 on the start day; past LENGTH means the challenge is over."""
    return (today - started_on).days + 1


def streak(done_days, today):
    """Days in a row with the routine done, ending today (or yesterday, if today is not ticked yet)."""
    days, count = set(done_days), 0
    current = today if today in days else today - timedelta(days=1)
    while current in days:
        count += 1
        current -= timedelta(days=1)
    return count


def due_checkpoint(day, done):
    """The check-in to ask for now (7, 14 or 28), or None. Each opens on its day and stays open GRACE_DAYS more."""
    for checkpoint in CHECKPOINTS:
        if checkpoint not in done and checkpoint <= day < checkpoint + GRACE_DAYS:
            return checkpoint
    return None


def not_improving(checkins):
    """Day 28 reported the same or worse: offer the Talk-to-a-dermatologist entry (DR-5)."""
    return checkins.get(28) in ("same", "worse")


def worsening(checkins):
    """Healthcare review 1: any check-in reported 'worse': stop-and-see-a-doctor advice, from day 7 on."""
    return "worse" in checkins.values()


def photos_expired(started_on, today):
    return day_number(started_on, today) > LENGTH + PHOTO_KEEP_DAYS


def state(started_on, today, done_days, checkins):
    day = day_number(started_on, today)
    return {"day": min(day, LENGTH), "over": day > LENGTH, "done_today": today in set(done_days),
            "days_done": len([d for d in done_days if started_on <= d]), "streak": streak(done_days, today),
            "due_checkpoint": None if day < 1 else due_checkpoint(day, set(checkins)),
            "checkins": dict(checkins), "not_improving": not_improving(checkins), "worsening": worsening(checkins)}
