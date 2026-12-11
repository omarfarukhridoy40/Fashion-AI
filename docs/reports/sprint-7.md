# Sprint 7 report: Launch hardening

**Branch:** `sprint-7/hardening`, cut from `sprint-6/growth`. It was pushed with PR #8 against `main` and is **not merged**. Merge it after Sprints 3–6.
**Run:** unattended, 10–11 December 2026, following `docs/plans/run-sprint-7.md`. Plan: `docs/plans/sprint-7.md`.

**Goal:** no new features. Make Sprints 0–6 solid enough to show to real people.

**Exit bar met:**
- There are **zero known CRITICAL or HIGH bugs.** Two security-reviewer passes (the whole app in HD-4, the whole Sprint 7 diff at the end) and a django-reviewer pass on each item found no CRITICAL. Every HIGH was fixed.
- **Every ARCHITECTURE.md §2 budget is met except one, which is explained:** the camera's first start on Fast 4G (see HD-3).

## Totals

| Check | At Sprint 6 end | At Sprint 7 end |
|---|---|---|
| Django tests (Docker gate) | 1029 | **1103** (skin 442, other apps 661), all green |
| JS tests (node) | 26 | 26, all green |
| End-to-end tests (Playwright) | 0 | **20** (10 flows, phone and desktop, English and Bangla, plus the axe sweep, keyboard and offline tests), all green |
| Skin corpus | 302/302 | 302/302 |
| Fashion corpus | 88/88 | 88/88 |
| New migrations | | none |
| Dependencies | | Pillow <12 → 13.x and DRF 3.15 → 3.18 (pip-audit HIGHs); Brotli for WhiteNoise; e2e only: playwright 1.65.3, axe-playwright-python |
| New CI jobs | | `e2e` (Playwright plus axe) and `audit` (pip-audit) |

Every commit passed the Docker gate first: flake8, `check`, `makemigrations --check`, the full Python suite and the node tests. The e2e suite was also run before each UI commit.

## Items

### HD-1 end-to-end tests: `9bdbe11`, follow-up `9225633`
- **What changed:** Playwright runs against Django's live server in a Docker Compose `e2e` profile (pinned image 1.65.3), on a phone (360×800, touch) and on desktop, in English and Bangla.
- **Flows covered:**
  - quiz to result to save, in four device and language combinations;
  - "Not sure" answers;
  - pregnancy;
  - a red flag;
  - camera mode with Chromium's fake camera and a generated synthetic face video (no real people);
  - fashion profile to Needs Planner to Suit Studio to the printed tailor sheet;
  - doctor booking to bKash TxID to admin confirm to the call link to the doctor's routine change and notes to the patient's routine;
  - share card;
  - challenge check-in;
  - delete-my-data.
- **CI:** a new `e2e` job uploads the axe report and screenshots.
- **Review follow-up:**
  - every scanned page must answer below 400, with no failed same-site request;
  - submits wait for the navigation before the database is read;
  - another patient gets 404 on someone else's booking.

### HD-2 accessibility (WCAG 2.1 AA): `17dab50`, follow-up `75a2b74`
- **Checks:** axe-core fails any flow on a serious or critical violation. A sweep also scans the 10 pages no flow reaches, in both languages.
- **Fixes:**
  - text contrast is now 4.5:1 or more;
  - reduced motion is honoured;
  - a visible keyboard focus ring and a skip link on every page;
  - the nav has a label, and flash messages have `role=status`;
  - 44 px touch targets on the main controls;
  - the quiz, confirm and result pages (which don't extend base.html) get the skip link and a `<main>` landmark.

### HD-3 performance: `57e82e7`
- **Setup:** a `perf` compose profile runs the app as on Render: DEBUG off, gunicorn, database cache, hashed and compressed static, 1 CPU and 512 MB. It uses a throwaway Postgres and includes locust, Lighthouse and a Fast 4G timer (`perf/`).
- **Fixes:**
  - WhiteNoise serves Brotli files;
  - the face model downloads in parallel with the wasm;
  - the quiz's `?mode=` is drawn on the server;
  - quiz scripts are deferred and font hosts preconnected;
  - result-page link buttons are 44 px.

### HD-4 security pass: `268b82d`, follow-up `eb5c1c0`
See "Security results" below.

### HD-5 error, empty and offline states: `eebd844`, follow-up `2ee8984`
- **Error pages:** friendly 400, 403, 404, 429 and 500 pages, and a "form has expired" page for a CSRF failure. They are standalone pages; the 500 page needs no database.
- **API errors:** anything under `/api/` answers JSON with a stable `code`, also for an unknown address and a crash.
- **Offline:** the service worker keeps an offline page in its own cache. Pages themselves are never stored.
- **Camera:** a "still loading" hint after 8 s, and a Try again button when the face check fails to load.
- **Booking, payment and reschedule forms:**
  - offline, they send nothing and say so;
  - otherwise the button shows a spinner and "Sending…";
  - a form can't be sent twice, and the button is freed after 90 s.
- **Empty states:** an empty-state message on staff metrics. Every page answers a new user in both languages.
- **Review follow-up:**
  - a refused camera is no longer replaced by "still loading";
  - 429 responses carry Retry-After;
  - the error page falls back to plain HTML if its own template fails.

### HD-6 demo readiness: `ca42963`, CI fix `55ad8d3`
- **`seed_demo`** creates:
  - four demo accounts on `@demo.example.com`: a patient with a saved, consented result, a new user, a verified "Dr. Demo (demo account)" with 14 slots, and an owner;
  - "[DEMO]" trend items and products;
  - a booking paid with a demo TxID, waiting for the owner.
- **Guards:**
  - it refuses to run when DEBUG is off unless `--force-staging` is given, and never runs in production;
  - re-running it refreshes the same rows;
  - `--clear` removes only its own rows.
- **`docs/DEMO_SCRIPT.md`:** a 5-minute walkthrough, in English with a Bangla draft.
- **CI fix:** the tests pin a development site. CI runs with DEBUG off, where the environment defaults to production and the command rightly refused.

### HD-7 owner operations: `fc45251`, review follow-up `c80519d`
- **Admin home:** admin opens on **Your weekly jobs**: doctors to verify, payments to check, suggestions to review, trends shown now and usage counts. Each shows its count and links straight to the filtered list.
- **Doctors:**
  - a "BMDC check" filter;
  - a Verify action worded as the check itself;
  - an "Open the BMDC site" link;
  - unchecked doctors listed first.
- **Bookings:** a "Needs you: payment to check" filter, oldest payment first.
- **Trends:** "Show this week" and "Hide from users" actions, and a "Shown to" column.
- **Suggestions:** the proposed text is readable in the list.
- **`docs/OWNER_GUIDE.md`:** simple English, one short section per job, with steps.
- **Review follow-up:**
  - staff see only the jobs they may open;
  - "Remove verification" needs the change permission.

### HD-8 bug bash: `fd1c618`, `b2acc9d`, `36e5d1d`, review follow-up `c80519d`
- **Logout:** logging out is a POST (security pass L1).
- **Doctors:** a doctor whose verification was removed can't write notes or set call links (L2).
- **Admin login:**
  - it shares the web login's limit on wrong passwords (M6);
  - review follow-up: a failure is judged by the login's answer, so a signed-in staff member guessing another account's password is counted too.
- **Orphan photos:** `sweep_orphan_photos` removes booking and glow photo files that no row points to. It was carried over from Sprint 6. It runs on every start on Render.

## Performance (ARCHITECTURE.md §2)

Measured on the `perf` stack: Render-like, 1 CPU and 512 MB.

| Measure | Budget | Before | After |
|---|---|---|---|
| Server p95 per route (locust, 20 users, 120 s, 1580 requests) | 200 ms (pages) / 300 ms (API) | 5–46 ms (worst: planner 46, trends 25, challenge 24, bookings 23, analyze API 18) | same, no server change needed |
| Cold page load, Fast 4G (9/1.5 Mbps, 165 ms, CPU 4×): start / quiz / result / fashion / booking | 2.5 s | | 0.87–1.66 / 0.82 / 0.80–1.35 / 0.78 / 0.83 s |
| Repeat page load, same profile | 1 s | | 0.22–0.27 s |
| Page weight, cold / repeat | | | 88–136 KB / 6–29 KB |
| Camera first start, Fast 4G | 6 s | 7.9 s, 6.17 MB | **6.8 s, 5.15 MB: not met** |
| Camera repeat start | 2 s | | 1.3–1.5 s, 0 KB (service worker) |
| Lighthouse mobile performance: start / quiz / result / fashion / booking | | 100 / 87 / 94 / 100 / 100 | 99 / **94** / 94 / 100 / 100 |
| Quiz layout shift (CLS) | 0.1 | 0.147 | **0.04** |

**Why the camera budget is not met:** the face model alone is 3.07 MB and can't be compressed. That is about 4.6 s of transfer at 9 Mbps; the rest is compiling the wasm on a CPU slowed 4×. On a real mid-range phone (no 4× slowdown), or from the second visit on, it is within budget.

Lighthouse's own throttle (1.6 Mbps) puts quiz and result LCP at 2.9 s. Self-hosting Google Fonts would save about 0.9 s of render-blocking; it is PROVISIONAL and left as is (below).

## Accessibility

| Measure | Before | After |
|---|---|---|
| axe serious or critical violations | color-contrast on every page: 299 nodes | **0** on every flow and every page in the sweep, enforced in CI |
| Lighthouse accessibility | result page 96, others 100 | **100** everywhere |
| Keyboard | no skip link; invisible focus on quiz options | skip link, visible 2 px+ focus ring, keyboard-only quiz tested |
| Phone nav under 480 px | Dashboard, Login and Logout hidden | reachable (a scrollable second row) |
| Touch targets | language switch 28 px; result buttons 23 px | 44 px on the main controls |
| `lang` | | Bangla sections marked `lang=bn`, checked in e2e |

## Security results

**HD-4: security-reviewer on the whole app.** No CRITICAL.
- **Access checks (IDOR):** bookings, photos, notes, routine changes, cards and staff metrics were verified, and all answer 404 for other users.
- **Audits:**
  - pip-audit found HIGHs in Pillow and DRF, fixed by upgrading. A CI `audit` job now runs on every push.
  - npm audit (MediaPipe tasks-vision): 0 vulnerabilities.
- **`check --deploy`:** clean with production-like values.

**Fixed:**
- **H1:** the web login had no rate limit. It is now 5 failures per email per 15 minutes and 30 per address per hour, checked before the password.
- **M1:** registration enforces the password validators, with 10 sign-ups an hour per address.
- **M4:** server-error emails and logs carry no POST values, cookies or local variables.
- **M5:** web booking is limited to 20 a day and payment to 10 an hour, per user.
- **L7:** signed-in HTML pages are no-store.
- **HD-8:**
  - L1: logout is a POST.
  - L2: de-verified doctors can't write.
  - M6: the admin login is limited.
  - Sprint 6 M8: the orphan photo sweep.

**End of sprint: security-reviewer on the whole Sprint 7 diff.** No CRITICAL or HIGH.
- **M2 fixed:** the admin-login bypass by a signed-in staff member (`c80519d`).
- **Checked safe:**
  - logout CSRF;
  - open redirects;
  - the Verify permission;
  - admin columns (escaped);
  - the service worker (stores only `/offline/` and static files);
  - error pages (constant text, escaped fallback);
  - the 413 handler.

**MEDIUMs not fixed (the owner decides):**
- **Registration account enumeration** (HD-4 M2).
- **Email addresses are not verified** (HD-4 M3; also Sprint 6 M3).
- **Admin is at the default URL with no 2FA** (HD-4 M6). The admin login is now rate-limited.
- **HSTS is off unless the env sets it** (HD-4 M7). It is on the launch checklist.
- **The staging guard is the only thing standing between demo data and production** (end-of-sprint M1). `DJANGO_ENVIRONMENT=staging` is the only gate on demo products and `seed_demo --force-staging`, and the demo owner is a superuser.
  - If a production service is cloned from the Render staging block without changing that value, demo products show to real users, and the demo owner can be created.
  - Suggested: require a separate `DJANGO_ALLOW_DEMO=1`; never share a database between staging and production.
- **Anyone can lock an email's login for 15 minutes,** now including the owner's admin login (django review M2). This is the same trade-off as the API. It is explained in the owner guide.

**LOWs accepted:**
- **routine_card** shows every doctor's notes to the booking's doctor.
- **Video-link phishing:** a doctor can paste any https link (no host allowlist; Sprint 5 question 10).
- **style-src** includes `'unsafe-inline'`, and the CDN fallback remains.
- **API tokens** never expire.
- **Error reports** still carry the request path and the exception message.
- **Signed-in API JSON** is not marked no-store.
- **Per-address limits** depend on `DJANGO_NUM_PROXIES` matching the real proxies (on the checklist).
- **Shared cache:** limits need a cache shared across workers (never locmem in production).
- **Counting** is not atomic.
- **The payment limit** counts invalid TxIDs.
- **The production image** includes `app/e2e/`. There are no routes, and it isn't in INSTALLED_APPS.
- **Trend bulk actions** write no admin log entry.
- **The admin login wrapper** is installed when `metrics/admin.py` is imported; a test guards it.
- **Stale help text:** the `Product.is_demo` help text still says "never shown when DEBUG is off". Changing it needs a migration, so it was left.

## Bugs fixed, by the sprint they came from

All were fixed with a failing test first.

- **Sprint 1 (accounts and base layout):**
  - on phones under 480 px, the nav hid Dashboard, Login and Logout (HD-2);
  - the web login had no rate limit (HD-4 H1);
  - registration skipped the password validators and had no limit (HD-4 M1);
  - logging out was a GET (HD-8);
  - text contrast below 4.5:1, with no skip link or visible focus (HD-2).
- **Sprint 2 (camera and quiz):**
  - a face-model download that failed before the camera opened left unhandled promise rejections (HD-5);
  - the camera's retry button never hid, because button styles overrode `[hidden]` (HD-5);
  - the quiz's mode was set in the browser, which shifted the layout (HD-3).
- **Sprint 5 (doctor booking):**
  - web booking and payment had no per-user limits, as the API has (DR-2, DR-3, HD-4 M5);
  - a doctor whose verification was removed could still write notes and set call links (DR-4, HD-8).
- **Sprint 6 (growth):**
  - orphaned photo files were never removed (GR-2 review M8, HD-8);
  - two L-4 tests now set `SHOW_DEMO_PRODUCTS` instead of relying on DEBUG off. This is a written reason, not a bug (HD-6).
- **Platform (several sprints):**
  - server-error reports carried POST values, cookies and frame locals (HD-4 M4);
  - DRF 3.18 hit Django's body limit before our parser and answered 400 instead of 413 (HD-4);
  - Pillow and DRF had known vulnerabilities (HD-4).
- **Found in Sprint 7's own work:**
  - the seed_demo tests failed in CI with DEBUG off;
  - the admin-login bypass by signed-in staff;
  - the admin home showed counts to staff without permission;
  - "Remove verification" lacked the change permission.

## PROVISIONAL decisions (simplest reversible option; the owner may change any)

1. **Camera e2e:** the camera e2e flow checks the stream and the fallback to questions, not face detection. MediaPipe doesn't detect the generated face (HD-1).
2. **Palette:** the palette was darkened for contrast (rose `#96503D`, gold text `#7A6140`, amber `#976207`, sage `#557157`). A designer may want a pass (HD-2).
3. **Touch targets:** the 44 px bar applies to the main controls, not to inline text links (HD-2).
4. **Fonts:** Google Fonts are still loaded from Google, not self-hosted. That costs about 0.9 s of render-blocking, and visitors' addresses go to Google (HD-3).
5. **Limit values:**
   - login: 5 per email per 15 min and 30 per address per hour, shared with the admin login;
   - registration: 10 sign-ups per address per hour;
   - web booking: 20 per day;
   - payment: 10 per hour (HD-4, HD-8).
6. **Retry-After values:** login 900 s, sign-up 3600 s, booking 3600 s, payment 600 s (HD-5).
7. **Waiting times:** camera "still loading" after 8 s; "slow connection" after 10 s; busy buttons freed after 90 s (HD-5).
8. **Demo products:** shown wherever `SHOW_DEMO_PRODUCTS` is on, which defaults to development and staging. Production is never included (HD-6).
9. **Demo owner:** a superuser, because only a superuser can confirm payments (HD-6).
10. **Trend action:** "Show this week" dates the item today (HD-7).
11. **Orphan sweep:** files younger than an hour are left alone. It runs on every start, and daily on a paid plan with a cron job (HD-8).

## Open questions for the owner

1. **Camera budget:** accept the camera's first start at 6.8 s on Fast 4G, or should a later sprint try a smaller face model or load it in the background on the start page?
2. **Unfixed MEDIUMs:** email verification, admin 2FA and a non-default admin URL, registration enumeration, and HSTS. Which should come before launch?
3. **Demo safety:** add a separate `DJANGO_ALLOW_DEMO` switch on top of `DJANGO_ENVIRONMENT=staging` (end-of-sprint security M1)?
4. **Reminders:** a cron job for `doctor_reminders` (from the Sprint 5 report) is still not set up. Reminders and follow-up emails don't go out without it.
5. **Bangla review:** a Bangla speaker should review the new drafts in `docs/review/bangla-review.md`: error pages, the offline page, busy messages, the logout page, and the DEMO_SCRIPT Bangla.
6. **Design:** a designer pass on the darker palette?
