# Unattended run: Sprint 7, launch hardening (owner-approved, 10 December 2026)

Run this **after** Sprint 6 (`docs/plans/run-sprint-6.md`) has posted its final summary. **All global rules of `docs/plans/run-sprints-3-5.md` apply unchanged:** PRs, the gate, quality rules, PROVISIONAL decisions and the stop rules.

**Re-read this file at the start and after any context compaction.**

**Goal:** no new features. Make Sprints 0–6 solid enough to **show to real people**: tested end to end on a phone-sized screen, fast, accessible and secure, with demo data, a demo script and an owner guide. Fix what this turns up.

## Start
- **Only start if** Sprint 6's full Docker gate and its PR checks are green. If they aren't, stop and report.
- **Branch:** `sprint-7/hardening`, cut from `sprint-6/growth`. Open the PR against `main` with `gh`, wait for the checks, and never merge.
- Plan in `docs/plans/sprint-7.md`, report in `docs/reports/sprint-7.md`, then `/ecc:save-session` and update brief §2 and §10.
- Every bug found gets a failing test first, then the fix. Fixes to earlier sprints' code are fine on this branch: name the sprint and item in the commit.

## Items, in order
1. **HD-1 end-to-end tests (Playwright):**
   - **Phone viewport** (360×800, touch) and desktop, in English and Bangla.
   - **Flows to cover:**
     - quiz to result to save;
     - camera mode with Chromium's fake camera and a synthetic face video (no real people);
     - "Not sure" answers;
     - pregnancy;
     - a red flag;
     - fashion profile to Needs Planner;
     - Suit Studio to a printed tailor sheet;
     - doctor booking to bKash TxID to admin confirm to video link to notes to the patient seeing the doctor's routine change;
     - share card;
     - challenge check-in;
     - delete-my-data.
   - Add a CI job `e2e`.
2. **HD-2 accessibility (WCAG 2.1 AA)** on every user-facing page:
   - contrast;
   - labels;
   - keyboard use;
   - focus order;
   - screen-reader names;
   - touch targets of at least 44 px;
   - `lang` set correctly for Bangla.

   Fix them all. Add automated axe checks to the e2e run.
3. **HD-3 performance against ARCHITECTURE.md §2:**
   - **Server:** a local load test (locust, in Docker, about 20 concurrent users on the main flows) for p95 per route.
   - **Front end:** Lighthouse mobile scores for the start page, quiz, result, fashion and booking pages.
   - **Size:** page weight, and camera-asset load on a throttled "Fast 4G" profile.
   - Fix the biggest offenders, and report before/after numbers.
4. **HD-4 security pass:**
   - security-reviewer on the **whole app**;
   - `pip-audit` and `npm audit` where npm is used;
   - `check --deploy` clean with production-like env values;
   - verify the CSP, rate limits and IDOR protection (patients, doctors, bookings, photos, cards).

   Fix every CRITICAL and HIGH, and list the MEDIUMs.
5. **HD-5 error, empty and offline states,** in English and Bangla:
   - every page with no data;
   - an offline page (service worker);
   - friendly 404, 403, 429 and 500 pages;
   - API errors as consistent JSON;
   - a slow-network spinner and retry on the camera and the booking flow.
6. **HD-6 demo readiness:**
   - A `seed_demo` command, for staging only, that refuses to run when DEBUG is off unless `--force-staging` is given. It creates:
     - demo users;
     - a verified demo doctor with slots;
     - demo trend items;
     - demo products, flagged as demo;
     - a demo booking.
   - `docs/DEMO_SCRIPT.md`: a 5-minute walkthrough for showing the app to a dermatologist, an investor or friends. It covers what to click and what to say, in English and Bangla.
7. **HD-7 owner operations:**
   - Admin made easy for the owner's weekly jobs:
     - verify doctors (BMDC);
     - confirm bKash payments;
     - curate trends;
     - approve Bangla and AI Suggestions;
     - watch the metrics.

     Use filters, bulk actions and clear labels.
   - `docs/OWNER_GUIDE.md` in **simple English**, one short section per job, with steps.
8. **HD-8 bug bash:** fix everything found in HD-1 … HD-7.
   - **Exit bar:** zero known CRITICAL or HIGH bugs, and all budgets in ARCHITECTURE.md §2 met or explained.

## Final summary
Post:
- the Sprint 7 PR link and its check result;
- the before/after performance and accessibility numbers;
- the security results;
- the bugs fixed, grouped by the sprint they came from;
- every PROVISIONAL decision and open question.
