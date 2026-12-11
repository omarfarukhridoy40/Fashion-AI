# Sprint 8 report: pre-launch fixes

**Branch:** `sprint-8/prelaunch`, cut from `main` after PRs #4–#8 were merged (Step 0, merge commits, as approved). PR [#9](https://github.com/omarfarukhridoy40/Fashion-AI/pull/9). **Not merged.**
**Run:** unattended, 11 December 2026, following `docs/plans/run-sprint-8.md`. Plan: `docs/plans/sprint-8.md`. That plan was **written late**, during S8-11, rather than before the first code commit: the item list and decisions were already fixed in the run file, and coding started from it.

**Goal:** the owner's 13 decisions of 11 December 2026 (brief §13), so the app can go to a soft launch.

## Totals

| Check | At Sprint 7 end | At Sprint 8 end |
|---|---|---|
| Django tests (Docker gate, split) | 1103 | **1228** (skin 492, doctor 218, other apps 518), all green |
| JS tests (node) | 26 | **36**, all green |
| End-to-end tests (Playwright) | 20 | **21** (anonymous quiz to booking added), all green |
| Skin corpus | 302/302 | **306/306** (S8-9-001…003, S8-11-001 added; E16-002 triaged in writing) |
| Fashion corpus | 88/88 | 88/88 |
| New migrations | | skin 0020–0023, doctor 0011–0013, fashion 0013 |
| Dependencies | | none |

Gate as the run file asks, split to fit the 10-minute limit: flake8 + `check` + `makemigrations --check`; `test skin`; `test doctor`; `test ai api core fashion growth metrics user`; `node --test`; the e2e run (`e2e_flows`, then `e2e_a11y` and `e2e_hd5`). The full gate ran on the final code; individual items ran their own and the touched apps' tests before each commit. **The full gate did not run after every commit**, only at the end.

## Items

### S8-1 camera pre-load: `5ab86c9`, follow-up `017955e`
- `static/skin/camera/preload.js` warms the MediaPipe files on the start page after it has rendered and the browser is idle, one file at a time. It skips on Save-Data or a 2G link, and skips files already cached.
- **Measured** (Fast 4G, 4× CPU, `perf/frontend.py`): first camera start went from **7,195 ms and 5,111 KB to 2,067 ms and 0 KB** after the start page had been open.
- typescript-reviewer: nothing above MEDIUM; the follow-up streams each body instead of buffering it.

### S8-2 account only at booking: `5506c6b`, follow-up `1abb320`
- The quiz and results stay anonymous. The booking page has the shortest sign-up (name, email, phone, password). An existing email signs in, a new one gets an account; the session's result is claimed; then the booking. No email verification (decision 2).
- e2e: anonymous quiz to booking with a new account.
- security-reviewer: no CRITICAL or HIGH; the follow-up fixed the LOWs and one MEDIUM (rate limits on booking sign-ins).

### S8-3 secret admin path, no registration enumeration: `6c1d894`
- The admin is at `DJANGO_ADMIN_URL` (validated); `/admin/` is "page not found". `OWNER_GUIDE.md` says where to find it.
- Registration answers a taken email or phone number exactly like a new one and emails the owner of the address.

### S8-4 `DJANGO_ALLOW_DEMO`: `0898d6f`
- Demo products, `seed_demo` and the demo owner need `DJANGO_ALLOW_DEMO=1` as well as a staging or development environment. Off by default, never in production.

### S8-5 Google Meet only: `1677807`
- The doctor's link must be `https://meet.google.com/<code>`, with a clear message otherwise. The generated Jitsi room is gone.

### S8-6 prescriptions for BMDC-verified doctors: `da40832`, follow-up `206dbd0`
- Only a verified doctor can mark a routine step as a prescription. It is labelled "Prescribed by Dr. <name> (BMDC <no.>)", with a "stop on burning, swelling, blisters or pregnancy; not a pharmacy document" note, and every prescription is logged (`doctor.prescriptions`).
- `skin/rx_only.py` lists the prescription-only medicines. A test proves the app never suggests one: the whole corpus, the catalogue, masks and goals.
- healthcare-reviewer (NEEDS FIXES), fixed in the follow-up: medicines harmful in pregnancy are refused for a patient who is or may be pregnant; isotretinoin never goes through the app; a longer term list and brands; the label.
- The launch checklist has "the lawyer confirms telemedicine prescribing before the market launch".

### S8-7 anonymise instead of delete, and the consent wording: `1a91ce4`
- Deleting a skin profile, however it happens (delete-my-data, the API, account deletion, the 90-day purge), keeps an `AnonymisedSkinResult`: only known choice values, the result fields and the date. No user, session, name, contact, free text, photo or time. Tests prove a row can't be linked back.
- The payment ledger keeps dates only (amount, date, hashed TxID).
- The new consent text, in English and Bangla, says what is kept, what is deleted and that a booked doctor sees the result.
- security-reviewer and healthcare-reviewer: no HIGH left; see "For the owner".

### S8-8 the doctor-change check-up, and "prefer not to say": `263e1ab`
- A doctor's change expires after 6 months; then "Time for a check-up" with "Book a check-up with Dr. <name>", and the app's routine returns.
- "Prefer not to say" counts as "no" for the doctor's pregnancy check too (it already did; a test proves it).

### S8-9 red flags for a changing mole or a sore that doesn't heal: `e389c30`, follow-ups `b90b884`, `bb2e57c`
- A new `mole_or_sore` red-flag family in English, Bangla and Banglish (content migrations 0021 and 0022, `load_initial_data`), with its own advice (see a doctor soon; ABCDE in short; nothing on it at home; NICE NG12).
- healthcare-reviewer (NEEDS FIXES), fixed: a mole word and a change word anywhere in one sentence (or a sore word and a not-healing phrase) is also the red flag, so "the mole on my arm is getting bigger" and "তিলটা দিন দিন বড় হচ্ছে" are caught; more phrases. A bare "mole", or তিল as in sesame oil, stays ordinary.
- Corpus cases S8-9-001…003 added; no expectation changed.

### S8-10 fashion: `4551daa`
- Prices use Bangla digits when the language is Bangla (web and API). The Apex link was re-checked in a browser on 11 December 2026: it works, and is marked verified again (migration 0013). Rain advice stays on the calendar season.

### S8-11 clinical decisions: `2b9a1e1`
- Every clinical open question from Sprints 1–8 (the reports and `runs-3-7-summary.md`) is in `docs/review/clinical-decisions.md`: 6 decided by you, 13 kept as they are because they already are the safe option, 15 changed. Each has its source (RS-2 and what it cites) and is **pending dermatologist verification**. No new user questions.
- The changes: phased plans follow skin type (gel textures for oily and combination skin); no BHA toner on dehydrated skin; "see a dermatologist" notes for acne that doesn't improve or is painful; the salicylic acid cleanser at night only; an unsure or skipped "how does your skin react" answer counts as reactive for every acid and active; a correct purge text (6–8 weeks); clearer, less absolute wording (niacinamide, azelaic acid, tranexamic acid, sunscreen, "this usually improves"); tranexamic acid moves to the night when vitamin C is in the morning; steroid advice for creams bought without a prescription; acid cleansers and steroid "fairness" creams on the avoid lists; the Glow Challenge's emergency line; the dashboard badge after a consultation; retinoids are "Not for you" in Trend Picks for reactive skin.
- Content migration 0023 and `load_initial_data`; corpus case S8-11-001; E16-002 triaged in writing (`docs/archive/corpus-triage.md`).
- healthcare-reviewer (NEEDS FIXES), fixed before the commit: "not sure" now reaches the next goal, roadmap, doctor view and Trend Picks too; the badge only counts a consultation after the result that raised the red flag; the lactic acid texts agree. Its LOWs are in the decisions file for the dermatologist.
- `docs/review/dermatologist-package.md`: a short guide for the dermatologist. The engine matrix was regenerated: 2,468 routines, phased share 45.7 %.

### S8-12 proxies and the MediaPipe hash: `141dbd4`
- `render.yaml` keeps `DJANGO_NUM_PROXIES=1` and says it becomes 2 in the deploy that adds Cloudflare. `MEDIAPIPE_MODEL_SHA256` is set in the Render dashboard from the first strict build's `face model sha256` log line (launch checklist, `OWNER_GUIDE.md`, `.env.example`).

### Sprint review follow-up: `283980d`
- django-reviewer over the whole sprint: no CRITICAL. Fixed:
  - the booking phone number must look like one;
  - deleting a profile never fails because of its anonymised copy;
  - prescription names match with any separator ("Retino A", "Tri Luma"), also in the pregnancy check;
  - demo emails are refused where demo is off.

### Security review follow-up: `7aac6f3`
- security-reviewer over the whole sprint diff: **no CRITICAL or HIGH**. Fixed: a production deploy on Render refuses to start without a secret admin path of 12+ characters; one "someone tried to sign up" email per address a day; a failed anonymised copy logs only the error type.
- Not fixed (LOW, noted): usernames can still be checked at registration (they are public handles); the sign-up notice is sent during the request, so its timing differs slightly; the prescription list is a word list (misspellings pass); the pre-loaded CDN files have no integrity hash (same as the camera loader).

## Reviews at a glance
| Reviewer | Scope | Verdict |
|---|---|---|
| typescript-reviewer | S8-1 | nothing above MEDIUM; fixed |
| security-reviewer | S8-2; S8-7; whole sprint | no CRITICAL or HIGH; MEDIUMs fixed except those listed for you |
| healthcare-reviewer | S8-6/S8-7; S8-9; S8-11 | NEEDS FIXES each time; every HIGH fixed |
| django-reviewer | whole sprint | no CRITICAL; the one HIGH is your decision 2 (below); MEDIUMs fixed or listed |

## PROVISIONAL decisions (simplest reversible option)
- **S8-2:** the phone number is not saved when it already belongs to another account; the booking still goes through.
- **S8-6:** adapalene 0.1 % and azelaic acid 10 % are treated as over the counter; isotretinoin is blocked in the app.
- **S8-9:** the Bangla and Banglish phrases and the same-sentence rule are drafts until a native reader and the dermatologist confirm.
- **S8-11:** every clinical decision is pending dermatologist verification (`docs/review/clinical-decisions.md`).

## For the owner
### Decisions only you (or your lawyer) can make
1. **Sign-up at booking (django-reviewer HIGH, security-reviewer MEDIUM).** With no email verification (your decision 2), the booking form shows whether an email already has an account (a wrong password gives "couldn't sign you in", a new email gets an account), and someone could register another person's email first. Both are limited by the rate limits, and nobody gets into an existing account. The fix is a verification email (the password is set from a link). It is on the waiting list with admin 2FA. Decide whether it should come before the market launch.
2. **Anonymised research copy (S8-7).** Both reviewers suggest the **month** instead of the exact date, and a **separate, optional** research consent instead of keeping everyone's answers. You chose "keep everyone's, date only". A lawyer should confirm this before the market launch (it is on the launch checklist with the prescribing check).
3. **Older data.** Profiles saved under the old consent (before 11 December 2026) are still deleted completely, with no anonymised copy, because that consent promised deletion.
4. **Account deletion** is still done by you in admin; there is no self-serve "delete my account" button.

### Things to do (ops)
- Set `DJANGO_ADMIN_URL` in Render and bookmark it (S8-3).
- After the first deploy: pin `MEDIAPIPE_MODEL_SHA256` from the build log (S8-12; `OWNER_GUIDE.md` says how), and run `python manage.py backfill_red_flag` once so saved results get the new red flags.
- Development and staging need `DJANGO_ALLOW_DEMO=1` to see demo data (S8-4).
- Doctors whose saved default link is not a Google Meet link must paste a Meet link the next time their record is saved in admin; bookings confirmed before this sprint keep their old Jitsi links (S8-5).
- Still waiting from before: the `doctor_reminders` cron (on the waiting list by your decision 4), SMTP, `ADMINS`, `BKASH_NUMBER`, `SITE_URL`.

### For the dermatologist
- Send them `docs/review/dermatologist-package.md`. It explains the engine matrix (`docs/review/engine_matrix.html`, CHECK rows first) and the clinical decisions list.
- Open medical questions there: prescription strengths and Bangla medicine names (S8-6), how long a prescription lasts and whether it pauses when a doctor loses verification, and the steroid advice (C-10).

### For the Bangla reader
- New Bangla drafts are in `docs/review/bangla-review.md` (consent text, prescription label, check-up card, red-flag advice, clinical wording) and the red-flag phrases in `app/skin/red_flag_words.py`.

### Known and accepted
- The payment record's TxID hash is unsalted SHA-256 (a TxID has enough digits that this only matters if the ledger leaks; noted by security-reviewer).
- Two anonymised rows from the same person can't be linked by any field, but one person who deletes and re-takes the quiz gives two rows.
- `doctor` migration 0013 converted payment times to dates in UTC; the site's `TIME_ZONE` is UTC, so new rows match. If `TIME_ZONE` ever becomes Asia/Dhaka, rows from midnight to 6 am could differ by a day.

