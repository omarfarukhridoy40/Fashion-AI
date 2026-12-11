# Sprint 5 report: Doctor booking

**Branch:** `sprint-5/doctor`, cut from `sprint-4/fashion`. It was pushed with a PR against `main` and is **not merged**. Merge it after Sprints 3 and 4.
**Run:** unattended, 10 December 2026, following `docs/plans/run-sprints-3-5.md`. Plan: `docs/plans/sprint-5.md`.

**Done when:**
- an end-to-end booking works with a test doctor account: book → pay by bKash TxID → the admin confirms → video link → doctor notes → follow-up;
- a doctor's routine change shows for the patient, on the web and via the API.

**Met.** `doctor.tests.test_sprint5_acceptance` walks the whole path with a test doctor account.
- The patient comes in from a red-flag result.
- The doctor opens a slot (API).
- The patient books with the skin result shared (API) and pays by TxID (web).
- The owner confirms in the Django admin, through the intermediate TxID check.
- A Jitsi link appears for both sides.
- The doctor sees the shared result and adds a routine step (API), then writes notes with a follow-up date (web).
- The patient reads the notes. They see the doctor's step, marked "Added by Dr. …", on My routine (web) and in `/api/v1/me/profile/` (API).
- `doctor_reminders` sends the follow-up email on the date.

## Totals

| Check | At Sprint 4 end | At Sprint 5 end |
|---|---|---|
| Django tests (Docker gate) | 701 | **867**, all green |
| JS tests (node) | 26 | 26, all green |
| Skin corpus | 299/299 | 299/299 (unchanged: no skin engine change) |
| Fashion corpus | 88/88 | 88/88 |
| New migrations | | doctor 0001–0010, skin 0016 |

Every commit passed the Docker gate first: flake8, `check`, `makemigrations --check`, the full Python suite and the node tests.

**Performance.** Dev Docker, test database, warm cache, with 10 doctors × 5 slots, 3 bookings and 2 routine changes. Query counts were measured with `CaptureQueriesContext`, not inferred. No route has an N+1.

| Route | Queries | ms |
|---|---|---|
| Doctor list | 3 | 13 |
| Doctor detail | 4 | 15 |
| My bookings | 6 | 30 |
| API bookings | 4 | 16 |
| My routine (2 doctor changes) | 6 | 29 |
| API profile | 6 | 22 |
| Doctor dashboard | 6 | 23 |
| Doctor booking page (routine card) | 10 | 45 |
| API doctor routine | 10 | 23 |

## Research
- **RS-13 doctor service:** `47baf9f`.
  - Fees are set per doctor.
  - BMDC is checked by hand on the BMDC site, which is behind a captcha.
  - Jitsi is the default video link.
  - bKash Stage A, with a manual TxID check.
  - Prescriptions are left as a legal question.

## Items

### DR-1 doctor profiles: `08e54b8`, follow-up `d3a19a7`
- **What changed:**
  - a `doctor` app, split into pure rules, db_access and services;
  - `Doctor` (one per user; BMDC number; `verified` set by the owner in the admin; fee; languages);
  - `Slot`;
  - a doctor dashboard behind the doctor role;
  - the verified-doctor list and detail pages;
  - `/api/v1/doctors/…` and `/api/v1/doctor/…` endpoints.
- **Tests:** 26 + 7.
- **django-reviewer: Block, then fixed.**
  - Fixed: H1, an impossible date gave a 500 and now gives a 400. M3, overlap with a running slot. M5, check constraints. L7, L8, L10, L11 (BMDC normalisation).
  - Accepted: M4, no exclusion constraint (overlap is enforced in the locked service). M6, no pagination (there are few doctors).

### DR-2 booking: `503ccc5`, follow-up `95f1738`
- **What changed:**
  - `Booking`, with CASCADE from the patient;
  - the shared result as a frozen snapshot, with explicit consent;
  - up to 3 photos, re-encoded and kept in private storage;
  - cancel and reschedule;
  - bilingual emails, sent on commit;
  - `doctor_reminders` for reminders;
  - SMS is a hook only (`doctor.notify.send_sms` logs and never sends).
- **Tests:** 27 + 14.
- **django-reviewer: Block, then fixed.**
  - Fixed: H1, web multi-photo upload. H2, deleting a slot that had a cancelled booking. H3, decompression bombs. M1, file deletes now happen on commit. M3, locking. M5, delete-my-data cancels bookings first.
  - Accepted: M2, emails are sent synchronously (there is no task queue). M4, the request body limit belongs at the proxy. M6, retention for photos. M9, no pagination.

### DR-3 payment, bKash Stage A: `13f72d9`, follow-up `93246c9`
- **What changed:**
  - the patient sends the fee to `BKASH_NUMBER` and enters the TxID;
  - the owner confirms it in the admin, on an intermediate page where the TxID must be checked;
  - only then is the booking "confirmed";
  - unpaid bookings are released after 24 hours plus a 1-hour grace;
  - each booking gets 5 TxID attempts;
  - a TxID can't be used twice;
  - the owner gets a refund email when a paid booking is cancelled;
  - deploy checks W002 (no `ADMINS`) and W003 (no `BKASH_NUMBER`).
- **Tests:** 13 + 11.
- **django-reviewer: Block, then fixed** H1–H4, M5–M8 and the LOW items.
  - Accepted: M9, a TxID oracle; this was later closed by security L2. M10, no check constraint linking status and TxID.

### DR-4 consultation: `3b0fd55`, follow-up `2983c4e`
- **What changed:**
  - on confirmation the booking gets the doctor's own https link, or else a private Jitsi room;
  - the doctor can paste a link per booking;
  - notes and recommendations, from 15 minutes before the start until 72 hours after the end, with the patient emailed on every change (the email never contains the note text);
  - an optional follow-up date with a reminder email;
  - `/api/v1/doctor/bookings/<id>/video-link/`, `…/consultation/` and `/api/v1/me/consultations/`.
- **Tests:** 11 + 8.
- **django-reviewer: Warning, then fixed** M1–M5 and L6.
  - Accepted: a follow-up email lost to an SMTP failure is not retried. Jitsi rooms are public; the 128-bit room name is the secret.

### DR-5 entry points: `a845b10`, follow-up `26f69c9`
- **What changed:**
  - a `book_dermatologist` route, so the red-flag banner's button now shows;
  - "Not sure this fits your skin?" on low-confidence results;
  - a "Talk to a dermatologist" card on every result;
  - `UserSkinProfile.red_flag` (skin 0016) and the dashboard badge;
  - the API profile carries `red_flag` and the booking URL;
  - a `backfill_red_flag` command.
- **Tests:** 6 + 4.
- **django-reviewer: Warning, then fixed** M1, M2 and L3.
- **Ops step for the owner:** run `python manage.py backfill_red_flag` once after deploying, and again after any change to the red-flag keyword content.

### DR-6 doctor control: `224d08c`, follow-up `a9949ca`
- **What changed:**
  - The booking's doctor can add, change or remove any routine step or product, or hand a step back to the app. This works on the web and through `GET/POST /api/v1/doctor/bookings/<id>/routine/`.
  - `RoutineChange` is append-only and is both the change log and the source of truth. It is applied on top of the engine every time a routine is built, keyed on (morning or night, step type), so regeneration never silently undoes it.
  - The patient sees "Changed by / Added by Dr. X" on each step, a "Removed by your doctor" list, the change log, and `/api/v1/me/routine-changes/`.
  - A doctor's step never gets a product match.
  - Pregnant patients: the doctor sees the routine's ingredients with their pregnancy-safe flags and must confirm pregnancy safety for each product they add or change.
- **Follow-up (clinical review).** A change is **paused**, and the app's step shown with "Paused: check with your doctor", when:
  - the patient is now pregnant and the doctor didn't confirm pregnancy safety;
  - a new safety flag (red flag, reactive skin, pregnancy) appears that wasn't there when the change was made;
  - 6 months have passed since the change.
- **Follow-up, other changes:**
  - phased plans: a new step goes into the last phase only, never a repair phase;
  - every step of a type is changed or removed, not just the first;
  - change and remove need a reason;
  - the ingredient cards follow the doctor's routine;
  - a "no prescriptions" warning on the form;
  - the patient row is locked before the booking.
- **Tests:** 14 + 10. Migrations 0008 and 0010.
- **django-reviewer: Warning, then fixed** M1, M2, M4, M5 and L1.
  - Accepted: M6, the skin.views ↔ doctor.services lazy import (no logic module is touched). M7, a second doctor's change supersedes the first (both stay in the log). L2, the engine runs twice on a doctor POST. L6, the analyze idempotency cache can replay a routine from before a change. L7, Bangla localisation may touch the doctor's free text.

### Security review of the whole sprint diff, follow-up `4756b91`
- **Verdict:** not ready until H1 and H2 were fixed. There were no injection, XSS or CSRF defects, and per-view authorisation was sound.
- **Fixed:**
  - **H1:** delete-my-data could free a TxID for reuse. Now a `UsedTxid` ledger keeps a hash, the fee and the state, with no link to the patient.
  - **H2:** a doctor kept access to health data forever, even after being unverified. Now access needs a verified doctor and an active account, and ends 90 days after the consultation.
  - **M1:** write throttles, and a cap of one patient email an hour per booking for each email type.
  - **M2:** a 16 MB request cap, and at most 10 files.
  - **M3:** the patient sees which site the call link opens.
  - **M5:** deploy check W004 for a non-https `SITE_URL`.
  - **L1:** the patient's name is hidden from the doctor until confirmation.
  - **L2:** a used TxID gets the same message as a bad one.
  - **L3:** only a superuser can confirm payments.
- **Accepted or open:** no allow-list of video hosts; slot hoarding by throwaway accounts (needs email verification for booking, an account decision); the web views have no per-view throttle; no cleanup job for orphaned photo files.

### Healthcare review of the whole sprint: BLOCK on DR-6, then fixed in `a9949ca`
- **Fixed:** 1, 2 (by security H2), 4, 5, 7, 8 and 10.
- **Partly fixed:** 6, with a warning only; 12, with the confirmation text and the ledger.
- **The rest need the owner or a clinician** (see the open questions).

### CI fix: `6acdaf4`
- **The bug:** the first PR run failed the `django` job.
  - The two doctor signal receivers (booking photo file delete, TxID ledger) were local functions inside `ready()`, connected with the default weak reference.
  - Outside development nothing else held them, so they were garbage-collected and **never ran**.
  - In production that would have left photo files behind and never written the TxID ledger.
- **The fix:** both receivers are connected with `weak=False`, with a failing test first.
- **Also:** the photo tests now state `ENVIRONMENT=development` (photos are off outside development by design), and the local gate now runs the Django tests with CI's environment (DEBUG off).

## PROVISIONAL decisions (simplest reversible option; the owner may change any)

**Doctors and slots**
- Doctors are created by the owner in the admin; there is no self-signup.
- The BMDC format check is loose.
- Fee BDT 100–10,000 per doctor.
- Slots are 15–60 minutes, at most 60 days ahead, at most 200 open.
- Languages are booleans (Bangla, English).

**Booking**
- Booking at least 2 hours ahead; at most 3 open bookings per patient.
- The doctor sees the note, result and photos only once the booking is confirmed, and only until 90 days after the consultation.
- Emails are bilingual (English and Bangla in one message).
- Photos: JPEG/PNG/WebP, at most 5 MB and 25 MP each, 3 per booking, re-encoded. Uploads are off outside development until object storage is set up (W001).
- The patient can cancel any time before the slot; refunds are handled by hand.

**Payment**
- TxID is 10 characters, A–Z and 0–9.
- Unpaid bookings are released after 24 hours plus a 1-hour grace.
- 5 TxID attempts per booking.
- A cancelled booking's TxID stays used.
- bKash "Send Money" to a business number.

**Consultation**
- Jitsi public room by default; the doctor signs in as moderator.
- Notes from 15 minutes before the start until 72 hours after the end.
- Follow-up within 6 months.
- No prescriptions.

**Entry points and routine changes**
- `book_dermatologist` goes to the doctor list.
- A "Talk to a dermatologist" card on every result that has no red flag.
- DR-6: the doctor can edit the routine until 30 days after the consultation.
- A change pauses on a new safety flag, on pregnancy without a confirmation, and after 6 months.
- Change and remove need a reason.
- Phased plans: new steps go into the last phase only.

**Limits and emails**
- Throttles: booking 20 a day; payment 10 an hour; photos 10 an hour; doctor writes 60 an hour.
- At most 1 routine-changed, notes-updated or call-link email an hour per booking.

## Open questions for the owner
1. **Prescriptions (legal).**
   - Can doctors prescribe on the platform?
   - Should routine steps block prescription-only medicines? For now there is a warning only.
2. **How long a doctor sees a patient's health data.** PROVISIONAL: 90 days. Also: retention for notes, photos and snapshots, and whether to keep the booking row as an anonymised payment record on delete. The ledger keeps only the hash, fee and state.
3. **Consent text (clinical review 3).** It should say that the doctor sees the patient's live result, not only the snapshot, and can change the routine. This needs the owner's wording.
4. **Doctor changes.**
   - How long before a change expires (PROVISIONAL 6 months)?
   - Should the patient get a "Return to the app's routine" button (not built)?
5. **Pregnancy "prefer not to say"** doesn't trigger the doctor's pregnancy check. Should it? This is a clinician decision.
6. **Red-flag badge** wording after a consultation. Also: run `backfill_red_flag` from future keyword data migrations.
7. **Ops.**
   - A Render cron job for `doctor_reminders`, about every 15 minutes.
   - `ADMINS`, `BKASH_NUMBER`, SMTP settings and an https `SITE_URL` in production.
   - Object storage before photos can be switched on.
   - A request-body cap at the proxy.
   - Run `backfill_red_flag` once after deploy.
8. **SMS** is a hook only. It needs a paid provider.
9. **Slot hoarding:** require email verification before booking?
10. **Video links:** restrict pasted links to known hosts (Meet, Zoom, Teams, Whereby)?

All new Bangla is a draft in `docs/review/bangla-review.md` (the Sprint 5 sections).
