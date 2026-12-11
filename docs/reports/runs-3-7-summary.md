# Sprints 3–7: combined summary for the owner

Written 11 December 2026, at the end of the unattended runs (`docs/plans/run-sprints-3-5.md`, `run-sprint-6.md` and `run-sprint-7.md`). Each sprint has its own branch and PR against `main`. **None is merged.** Each branch is cut from the one before, so merge them in order: #4, #5, #6, #7, then #8.

## The five pull requests

| PR | Sprint | Branch | Head | Latest checks |
|---|---|---|---|---|
| [#4](https://github.com/omarfarukhridoy40/Fashion-AI/pull/4) | 3: Platform, Bangla and the Sprint 2 decisions | `sprint-3/platform` | `a3de15b` | django, docker, js: all pass |
| [#5](https://github.com/omarfarukhridoy40/Fashion-AI/pull/5) | 4: Fashion v1 | `sprint-4/fashion` | `2689645` | django, docker, js: all pass |
| [#6](https://github.com/omarfarukhridoy40/Fashion-AI/pull/6) | 5: Doctor booking | `sprint-5/doctor` | `b593d00` | django, docker, js: all pass |
| [#7](https://github.com/omarfarukhridoy40/Fashion-AI/pull/7) | 6: Growth and launch readiness | `sprint-6/growth` | `36c24a8` | django, docker, js: all pass |
| [#8](https://github.com/omarfarukhridoy40/Fashion-AI/pull/8) | 7: Launch hardening | `sprint-7/hardening` | see the PR | audit, django, docker, e2e, js: all pass on `0eab9f1`; this summary's commit is checked after its push |

## Totals

| Check | End of Sprint 3 | Sprint 4 | Sprint 5 | Sprint 6 | Sprint 7 |
|---|---|---|---|---|---|
| Python tests (Docker gate) | 530 | 701 | 867 | 1029 | **1103** |
| JS tests (node) | 21 | 26 | 26 | 26 | **26** |
| End-to-end tests (Playwright, phone and desktop, English and Bangla) | | | | | **20** (10 flows) |
| Skin corpus | 299/299 | 299/299 | 299/299 | 302/302 | **302/302** |
| Fashion corpus | | 88/88 | 88/88 | 88/88 | **88/88** |

Every commit passed the Docker gate before it was made: flake8, `check`, `makemigrations --check`, the Python tests and the node tests. Sprint 7 also ran the e2e suite. At the end of Sprint 7 there are **zero known CRITICAL or HIGH bugs.**

## PROVISIONAL decisions, by sprint

Each was the simplest reversible option, and you may change any of them. The full reasoning is in the referenced report.

### Sprint 3 (`docs/reports/sprint-3.md`)
- **Photo redness (CAM-1):**
  - redness from the camera is the only camera signal that changes the score;
  - when the photo would add a non-gentle active, the plan falls back to the camera-free routine plus a caution note (item 3).
- **"Not sure" answers (CAM-1):** they cost 10 confidence points. Required questions answered "Not sure" are scored neutral (item 3).
- **Anonymous saves (S-12):** the limit is 60 an hour per address, chosen because of CGNAT (item 4).
- **Styles in the security policy (ARC-3):** `style-src 'unsafe-inline'` stays, because about 100 inline `style=""` attributes remain. The other ARC-3 item, "no offline page", was resolved in Sprint 7 HD-5 (item 8).
- **AI suggestions (AI-0):**
  - approving a Suggestion records the decision only, and appliers come with the first real content task;
  - there is no new `/api/v1/` endpoint (item 9).
- **Bangla (I18N-1):**
  - all Bangla is machine drafts;
  - the 4-week safety line in the purge warning needs a clinician;
  - digits in JS-built text stay Latin;
  - the legacy `body_profile` templates are untranslated (item 10).
- **Content (I18N-2):** the three English content fixes in migration 0015 and the Bangla red-flag word lists (item 11).
- **Engine pre-review (SA-1b):** the pre-review is an AI reading, not a clinical verdict. Findings 1–3 are engine changes waiting for you and a clinician (item 12).

### Sprint 4 (`docs/reports/sprint-4.md`, "PROVISIONAL decisions")
- **Profile:**
  - signed-in users only, one persona per user;
  - modesty levels are regular, modest and hijab;
  - the 8 divisions plus "other";
  - neutral shape names;
  - the high-hip question is not asked;
  - the camera skin-depth band is used for prefill only.
- **Planner:**
  - November counts as winter;
  - the RS-4d score weights;
  - the next tier is mentioned at 20% cheaper per wear;
  - owned counts run 0–20;
  - the shop to tier, category and clothing-set mapping.
- **Suit:**
  - a Roman cut by default;
  - height bands of under 163 cm and from 180 cm;
  - the lapel rules;
  - one design per user;
  - men's suit only;
  - cloth lengths of 3.5 m / 4.5 m, plus 0.5 m;
  - the swatch colours and cloth price ranges.
- **Shoes:**
  - the rain row follows the calendar season (June–October);
  - rain-safe shoes only in that row;
  - undertone is a tie-breaker only;
  - 180 wears a year;
  - the RS-4e prices and life years.
- **Apex shop:** its search link is marked unverified.

### Sprint 5 (`docs/reports/sprint-5.md`, "PROVISIONAL decisions")
- **Doctors:**
  - created by you in admin, with no self-signup;
  - a loose BMDC format check;
  - fees of BDT 100–10,000;
  - slots of 15–60 min, up to 60 days ahead and 200 open.
- **Booking:**
  - at least 2 hours ahead, with 3 open bookings per patient;
  - the doctor sees the patient's details only once the booking is confirmed, until 90 days after;
  - bilingual emails;
  - photos: 3 per booking, 5 MB and 25 MP each, re-encoded;
  - the patient can cancel any time, with refunds by hand.
- **Payment:**
  - the TxID is 10 characters;
  - unpaid bookings are released after 24 h plus 1 h;
  - 5 TxID attempts;
  - a cancelled booking's TxID stays used;
  - bKash Send Money.
- **Consultation:**
  - a Jitsi room by default;
  - notes from 15 min before until 72 h after;
  - follow-up within 6 months;
  - no prescriptions.
- **Routine changes:**
  - the doctor can edit until 30 days after;
  - a change pauses on a safety flag or pregnancy, and after 6 months;
  - change and remove need a reason;
  - new steps go into the last phase.
- **Limits:**
  - booking 20 a day, payment 10 an hour, photos 10 an hour, doctor writes 60 an hour;
  - 1 update email an hour per booking.

### Sprint 6 (`docs/reports/sprint-6.md`, "PROVISIONAL decisions")
- **Goals:**
  - no goals card on red-flag results;
  - a low-confidence line instead of hiding goals;
  - anonymous goal updates count toward the save limit.
- **Catalogue:**
  - `pregnancy_safe` defaults to False;
  - the CSV import matches rows by URL;
  - only https shop links are redirected;
  - the host allowlist.
- **Trend Picks:**
  - sign-in and a saved profile are required;
  - the ingredient aliases (retinoids, betaine salicylate, UV-filter salicylate);
  - 60 checks an hour.
- **Share cards:**
  - a fixed list of fields, with concerns opt-in;
  - no card for a red-flag result;
  - referrals count visits only;
  - 60 renders an hour.
- **Glow Challenge:**
  - a check-in stays open 7 days;
  - 4 photos at most;
  - a restart deletes the old challenge;
  - the doctor entry on day 28;
  - photos kept 90 days after day 28.
- **Occasion pages:** no Open Graph image yet.
- **Google sign-in:** a Google email is never joined to an existing account.
- **Metrics:** `quiz_started` is reported by the browser; counts are kept indefinitely.
- **Launch:** photos go to any S3-compatible bucket; HSTS subdomains and preload are off.

### Sprint 7 (`docs/reports/sprint-7.md`, "PROVISIONAL decisions")
- **Camera e2e test:** it checks the stream and the fallback to questions, not face detection.
- **Colours:** the palette was darkened for contrast. A designer pass may be wanted.
- **Touch targets:** the 44 px bar covers the main controls only.
- **Fonts:** Google Fonts are not self-hosted.
- **Limits:**
  - login: 5 per email per 15 min and 30 per address per hour, shared with admin;
  - sign-up: 10 an hour;
  - web booking: 20 a day;
  - payment: 10 an hour.
- **Waits:**
  - Retry-After values;
  - camera hint after 8 s;
  - slow message after 10 s;
  - busy buttons freed after 90 s.
- **Demo:**
  - demo products show in development and staging;
  - the demo owner is a superuser.
- **Trends:** "Show this week" dates the item today.
- **Orphan photo sweep:** it skips files younger than 1 h and runs on every start.

## Open questions, by sprint

### Sprint 3 (`docs/reports/sprint-3.md`)
- **Photo redness (CAM-1):** for photo redness, use the full camera-free routine, or a barrier-first plan with the later actives removed? (Owner and dermatologist; item 3.)
- **"Not sure" and reactions:** the reaction default for "Not sure" (healthcare #7; item 3).
- **Reactive users (E-16):** confirm that the goal roadmap drops acids for reactive users (item 2).
- **Pregnancy (I18N-1):** ask "trying to conceive" in step 12?
- **Consent text:** should it say that answers kept by signing in are not deleted after 90 days? (item 10)
- **Red flags (I18N-2):** add a changing mole and a sore that doesn't heal?
- **English claims for the clinician:** tranexamic acid, azelaic acid "the only", "This is reversible", niacinamide "safe across all states", and the 2–3 h SPF reapply interval (item 11).
- **Engine changes (SA-1b):** findings 1–3 need your go-ahead and a clinician (item 12).
- **Proxies:** is Render's proxy the only hop (`NUM_PROXIES=1`)? Pin `MEDIAPIPE_MODEL_SHA256` once the first strict build prints it (item 13).

### Sprint 4 (`docs/reports/sprint-4.md`, "Open questions")
1. The Apex search link: re-check it.
2. Rain day: the calendar season, or a weather check (new scope, may need a key)?
3. Women's suits?
4. Bangla drafts, the tailor terms, and Bangla digits in prices.
5. The RS-4e gaps: women's jeans, an "ethnic" flag, Nagra prices.
6. Privacy copy: mention the skin-depth band used for the palette?
7. A limit on fashion writes once Redis arrives?

### Sprint 5 (`docs/reports/sprint-5.md`, "Open questions")
1. **Prescriptions (legal):** can doctors prescribe on the platform? Should routine steps block prescription-only medicines?
2. **Health data retention:** how long a doctor sees a patient's data (90 days today); retention for notes, photos and snapshots; an anonymised payment record on delete?
3. **Consent wording:** the doctor sees the live result and can change the routine.
4. **Doctor changes:** how long before a change expires (6 months)? A "Return to the app's routine" button?
5. **Pregnancy "prefer not to say":** should it trigger the doctor's pregnancy check? (clinician)
6. **Red-flag badge:** its wording after a consultation; run `backfill_red_flag` from future keyword migrations.
7. **Ops:**
   - the `doctor_reminders` cron (**still not set up; reminders don't go out without it**);
   - `ADMINS`, `BKASH_NUMBER`, SMTP and `SITE_URL`;
   - object storage;
   - a proxy body cap;
   - run `backfill_red_flag` once.
8. **SMS provider.**
9. **Slot hoarding:** require email verification before booking?
10. **Video links:** restrict pasted links to known hosts? Today any https link is accepted.

### Sprint 6 (`docs/reports/sprint-6.md`, "Open questions" and "Clinician decisions waiting")
- **Email verification:** verify email addresses at password registration?
- **Google sign-in:** join a password account with the same email (after verification)?
- **SMS provider:** which one?
- **Affiliate shops:** the final shop list and tags.
- **Launch checklist:** every box in `docs/LAUNCH_CHECKLIST.md`.
- **Clinician (Trend Picks):**
  - mercury and steroids "Not for you";
  - hydroquinone care note;
  - benzoyl peroxide in pregnancy;
  - a reactive skin with a retinoid;
  - essential oils in pregnancy;
  - the "Good fit" label.
- **Clinician (Glow Challenge):** the "worse" advice, a red flag blocking the start, and the "4–12 weeks" claim.
- **Clinician (goals):** gating goals on low confidence.

### Sprint 7 (`docs/reports/sprint-7.md`, "Open questions")
1. **Camera speed:** accept the camera's first start at 6.8 s on Fast 4G (6 s budget)?
2. **Unfixed security MEDIUMs:** which must be fixed before launch?
   - email verification;
   - admin 2FA and a non-default admin URL;
   - registration enumeration;
   - HSTS.
3. **Demo safety:** a separate `DJANGO_ALLOW_DEMO` switch on top of `DJANGO_ENVIRONMENT=staging`?
4. **Reminders:** the `doctor_reminders` cron (also Sprint 5).
5. **Bangla review** of the new drafts.
6. **Design:** a designer pass on the palette.

## What needs you

**Accounts and keys** (all on `docs/LAUNCH_CHECKLIST.md`):
- **Hosting:** a Render paid plan, a domain with HTTPS, then `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` and `SITE_URL`.
- **Security settings:** HSTS (short, then full), `DJANGO_NUM_PROXIES`, and a shared cache (`REDIS_URL` or the database cache).
- **Monitoring and email:**
  - Sentry (`SENTRY_DSN`);
  - `DJANGO_ADMINS`;
  - an SMTP provider with SPF and DKIM;
  - an SMS provider.
- **Google sign-in:** a Google OAuth client (`GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`) and a published consent screen.
- **Payments and shops:**
  - a private S3-compatible bucket for photos;
  - `BKASH_NUMBER`;
  - affiliate accounts and tags.
- **Backups:** daily database backups and one test restore, plus a decision on photo backups.
- **Scheduled jobs:** a cron job for `doctor_reminders` (about every 15 minutes).

**Content and review:**
- **Dermatologist:** sign-off on the clinical rules, the red-flag list, the pregnancy floor, the Trend Picks checks, and every clinical item above.
- **Lawyer:** review the privacy text, consent, prescriptions and the doctor terms.
- **Bangla:** a native speaker reviews `docs/review/bangla-review.md` (all Bangla is a draft).
- **Catalogue (RS-1):** the real product catalogue with checked ingredient lists, prices and the pregnancy-safe flag.
- **Doctors:** add each real doctor in admin and check their BMDC registration before verifying (`docs/OWNER_GUIDE.md`).

**Showing the app:** run `seed_demo` on staging only and follow `docs/DEMO_SCRIPT.md`.
