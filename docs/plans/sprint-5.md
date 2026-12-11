# Sprint 5 plan: Doctor booking

**Branch:** `sprint-5/doctor`, cut from `sprint-4/fashion` (PR #5 green). One commit per item, with the item ID in the message. Review follow-ups are separate commits.
**Source of truth:** `docs/plans/run-sprints-3-5.md`, Sprint 5. Item text: `docs/MASTER_PLAN.md` "Sprint 5: Doctor". System design: `docs/ARCHITECTURE.md`. Media follows §6 (object storage, never the app disk in production).
**Gate before every commit (Docker):** `flake8 .`, `check`, `makemigrations --check`, the full Django suite and the node tests.
**Unattended rules:** an uncovered product or design choice takes the simplest reversible option and is marked **PROVISIONAL** in the report. Skip an item only if it needs a clinical-safety call, money beyond what the run file describes, a legal call, or a login, account, API key or paid service.

**Done when:** an end-to-end booking works with a test doctor account: book → pay by bKash TxID → admin confirms → video link → doctor notes → follow-up. A doctor's routine change shows for the patient, on the web and via the API.

## Shape
- **A new `doctor` app,** built like `skin` and `fashion`:
  - pure rules in `doctor/rules.py` (slot and status transitions, TxID format, routine overrides), which never import models;
  - reads through `doctor/db_access.py`;
  - services shared by the web views and `/api/v1/`.
- **Role.** A user is a doctor when they have a `Doctor` row. The owner sets `verified` in the admin, after checking the BMDC number by hand. Unverified doctors are never listed and can't be booked. They can open their dashboard, which says "waiting for verification".
- **Models**, all CASCADE from the patient (health data):
  - `Doctor`: user (one-to-one), display name, BMDC number (unique), `verified` (set in the admin only), fee in BDT, languages, Bangla bio, default video link.
  - `Slot`: doctor, start time, duration.
  - `Booking`, with statuses `pending_payment` → `payment_submitted` → `confirmed` → `completed`, or `cancelled`. It holds:
    - patient and slot;
    - the fee, copied at booking time;
    - the skin-result snapshot and its consent time;
    - the bKash TxID;
    - the video link;
    - reminder and follow-up timestamps.
    - At most one active booking per slot (a partial unique constraint).
  - `BookingPhoto`: kept in a **private storage alias**. In development this is a folder outside `MEDIA_ROOT`. In production it switches by env to object storage. Photos are served only through an auth-checked view, to the patient or their doctor.
  - `ConsultationNote`: notes, recommendations and a follow-up date. The patient can see it.
  - `RoutineChange` (DR-6): an append-only log of add, change, remove and revert. The active overrides are computed from it.
- **Email:**
  - in development, the console backend; elsewhere, `EMAIL_*` from env;
  - emails for: booking received (with bKash instructions), payment confirmed (with the video link), a reminder (a management command run by cron), and the follow-up;
  - **SMS is a hook only**: `notify.send_sms` logs and does nothing. Reported.
- **Payment, Stage A:**
  - `BKASH_NUMBER` comes from env;
  - the patient enters a TxID; the format check is 10 letters and digits (PROVISIONAL);
  - an admin action "Confirm payment" sets the booking to confirmed, creates a Jitsi room link unless the doctor pasted one, and sends the email.
- **Entry points (DR-5):**
  - "Book a dermatologist" on red-flag results (the `book_dermatologist` route exists from now on);
  - "Talk to a dermatologist" on low-confidence results and on every result;
  - a dashboard badge when the saved result had a red flag.
- **Doctor control (DR-6):**
  - overrides apply after the engine in `_regenerate_result`, so the web routine and `GET /api/v1/me/profile/` both carry them;
  - each changed or added step carries `changed_by`;
  - the engine is never re-run on top of an override (tests);
  - for pregnant patients, the doctor view lists the routine's ingredients with their pregnancy flags from `Ingredient`.
- **API:**
  - `/api/v1/doctors/` and `/api/v1/doctors/<id>/slots/`;
  - `/api/v1/bookings/` (mine; POST to create) and `/api/v1/bookings/<id>/` (GET, cancel, reschedule, txid, photos);
  - `/api/v1/doctor/bookings/` with notes and routine changes, for the doctor.
- **Privacy:**
  - IDOR tests: a doctor sees only their own patients; a patient sees only their own bookings;
  - delete-my-data covers bookings, notes, photos (including the files) and routine changes.
- **Languages:** every string wrapped, with Bangla drafts.
- **Design:** the main-shell design language.

## Items (one commit each)
1. **RS-13 (research, light).** Typical online dermatologist fees in Bangladesh, BMDC verification steps, Jitsi vs Meet, notes practice. Cited, PROVISIONAL where thin.
2. **DR-1:** doctor profiles, verification, slots and the doctor dashboard.
3. **DR-2:** booking, consent and snapshot, photos, cancel and reschedule, emails, SMS hook.
4. **DR-3:** bKash TxID and admin confirmation.
5. **DR-4:** video link, notes and recommendations, follow-up email.
6. **DR-5:** entry points and the dashboard badge.
7. **DR-6:** doctor routine control, the log, `changed_by`, the pregnancy ingredient list, and the no-undo tests.
8. **Sprint acceptance test** (end to end), then security-reviewer and healthcare-reviewer on the whole sprint, then the report and the PR.
