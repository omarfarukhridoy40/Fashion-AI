# Sprint 7 plan: launch hardening

**Status (11 December 2026):** done. All eight items are committed on `sprint-7/hardening` (PR #8, not merged). Report: `docs/reports/sprint-7.md`.

**Run file:** `docs/plans/run-sprint-7.md` (owner-approved 10 December 2026). **Branch:** `sprint-7/hardening`, cut from `sprint-6/growth`. PR against `main`, never merged.
**Goal:** no new features. Make Sprints 0–6 solid enough to show to real people. Every bug gets a failing test first; a fix to earlier code names the sprint and item in its commit.

## Items, in order (one commit each, plus review follow-ups)

### 1. HD-1 end-to-end tests (Playwright)
- **Setup:**
  - Python Playwright in its own Docker Compose service, on the official `mcr.microsoft.com/playwright/python` image, pinned to a version. It drives the `app` service over the Compose network.
  - The tests live in `e2e/` (pytest + pytest-playwright) and run against a seeded database (`seed_demo --force-staging` on a throwaway DB).
- **Viewports:**
  - phone 360×800 with touch;
  - desktop 1280×800;
  - English and Bangla.
- **Flows:**
  - quiz to result to save;
  - "Not sure" answers;
  - pregnancy;
  - a red flag;
  - camera mode with Chromium's fake camera (`--use-fake-device-for-media-stream`, `--use-file-for-fake-video-capture` with a synthetic face video drawn by script, no real people);
  - fashion profile to Needs Planner;
  - Suit Studio to the print sheet;
  - booking to TxID to admin confirm to video link to notes to the doctor's routine change;
  - share card;
  - challenge check-in;
  - delete-my-data.
- **CI:** a new `e2e` job.

### 2. HD-2 accessibility (WCAG 2.1 AA)
- An axe-core scan in each e2e flow (vendored axe.min.js, pinned), failing on serious and critical findings.
- Manual checks:
  - keyboard and focus order;
  - labels and screen-reader names;
  - touch targets of at least 44 px;
  - `lang="bn"`;
  - contrast.

### 3. HD-3 performance (ARCHITECTURE.md §2)
- **Server:** a locust load test in Docker (about 20 users on the main flows), giving p95 per route.
- **Front end:**
  - Lighthouse mobile on the start, quiz, result, fashion and booking pages;
  - page weight;
  - camera assets on Fast 4G.
- **Fixes:** the biggest offenders, with before/after numbers.

### 4. HD-4 security pass
- security-reviewer on the whole app;
- `pip-audit`;
- `check --deploy` with production values;
- the CSP, rate limits and IDOR protection, each verified by tests;
- every CRITICAL and HIGH fixed, and the MEDIUMs listed.
- **Carried over from Sprint 6:** the orphan photo-file sweep.

### 5. HD-5 error, empty and offline states
- empty states;
- an offline page (service worker);
- friendly 404, 403, 429 and 500 pages;
- consistent JSON API errors;
- a slow-network spinner and retry on the camera and the booking flow.

### 6. HD-6 demo readiness
- `seed_demo`: staging only. It refuses to run when DEBUG is off unless `--force-staging` is given, and all its data is flagged as demo.
- `docs/DEMO_SCRIPT.md`, in English and Bangla.

### 7. HD-7 owner operations
- Admin filters, bulk actions and labels for the owner's weekly jobs:
  - verifying doctors;
  - bKash payments;
  - trends;
  - Bangla and AI Suggestions;
  - metrics.
- `docs/OWNER_GUIDE.md`.

### 8. HD-8 bug bash
- **Exit bar:** zero known CRITICAL or HIGH bugs, and the budgets met or explained.
