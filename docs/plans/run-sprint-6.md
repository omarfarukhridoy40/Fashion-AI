# Unattended run: Sprint 6, growth features without accounts (owner-approved, 10 December 2026)

Run this **after** the Sprints 3–5 run (`docs/plans/run-sprints-3-5.md`) has posted its final summary. **All of that file's global rules apply here unchanged:** PRs, the gate, quality rules, PROVISIONAL decisions and the stop rules.

**Re-read this file at the start and after any context compaction.**

## Start
- **Only start if** Sprint 5's full Docker gate and its PR checks are green. If they aren't, stop and report.
- **Branch:** `sprint-6/growth`, cut from `sprint-5/doctor`. Open the PR against `main` with `gh`, wait for the checks, and never merge.
- Plan in `docs/plans/sprint-6.md`, report in `docs/reports/sprint-6.md`, then `/ecc:save-session` and update brief §2 and §10.

## Not in this run (they need the owner's accounts or presence)
- Render production and the domain (OPS);
- the Android app (AND-1);
- real affiliate IDs;
- real products;
- Google OAuth keys;
- the Sentry DSN.

Build everything so that each one is **switched on by an environment variable or an admin entry later**, and is hidden or harmless until then.

## Items, in order
1. **Docs commit:** commit this file, add the Sprint 6 IDs below to brief §10, and mark in MASTER_PLAN which Sprint 6 parts this run covers.
2. **Skin goals on the result page** (decision 5): move the skin-goals question out of the quiz and onto the result page ("Set your goals"). Saved answers still work. Corpus and tests.
3. **L-4 + P-1, catalogue structure, no real data:**
   - **Product model:**
     - shop (Daraz, brand site, verified Facebook shop);
     - URL, price in BDT;
     - **several** ingredient keys, not one;
     - its own `pregnancy_safe` flag (decision 8);
     - compatible skin types (including Normal);
     - an `active` flag.
   - Admin, plus a CSV import command with validation.
   - **Matching:** uses all of a product's ingredient keys. Pregnant users only see `pregnancy_safe` products.
   - **A logged redirect** `/go/<id>/` records a click (product, time, user id if logged in, nothing else), then redirects. The affiliate tag is added from admin or env when it exists.
   - Demo products are clearly flagged as demo and are **never shown when DEBUG is off**.
4. **TR-1 Trend Picks + "Is this viral product right for me?":**
   - **Curation:** a `TrendItem` admin where the owner adds items weekly, with fit-conditions (concern, skin type, persona, season, budget) and its ingredient keys. An item is shown **only when it fits the user**, with the reason.
   - **The "right for me?" check:** the user picks a trend item, or pastes a product's ingredient list (INCI text). The parsing and verdict are pure functions with tests.
     - The ingredient-list parser maps names to ingredient keys and lists the words it didn't recognise.
     - The verdict is **Good fit / Use with care / Not for you**, with reasons from the user's profile: pregnancy (uses the floor), reactive skin, skin type, concerns and clashes with their current routine.
   - healthcare-reviewer. **Never** claim a product treats or cures anything.
5. **GR-1 shareable cards:**
   - Server-side PNG cards (Pillow): Skin Type, Suit design, Season Capsule.
   - Sizes: 1200×630 and 1080×1080.
   - English and Bangla, with a vendored **OFL-licensed** Bangla font (e.g. Noto Sans Bengali, with its licence file).
   - A referral link with a code.
   - **Privacy:** a card shows only what the user ticks to include. Never pregnancy, red flags or doctor data.
6. **GR-2 28-Day Glow Challenge:**
   - routine streak;
   - check-ins on days 7, 14 and 28 (self-reported change);
   - "not improving" at day 28 → the Talk-to-a-dermatologist entry point (DR-5);
   - an optional before/after photo **only with its own consent**, storage-ready per ARCHITECTURE.md §6, deletable, and removed by delete-my-data.
7. **GR-3 occasion planners:**
   - SEO landing pages in English and Bangla: Eid look, wedding guest, winter capsule.
   - Each links into the Skin, Fashion and Suit tools.
   - Add `sitemap.xml`, `robots.txt`, hreflang en/bn, Open Graph tags and schema.org markup.
   - **Owner's SEO rules:**
     - meta titles put the target keyword first and are attention-grabbing but not spammy;
     - meta descriptions are 120–140 characters (150 max), encouraging, without the brand name;
     - never use the words discover, navigate, understanding, learn, explore, uncover or unlock.
8. **GR-4 "Sign in with Google":**
   - django-allauth, configured only from env (`GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET`);
   - the button is hidden when not configured;
   - tests use mocks;
   - the existing email login keeps working.
9. **L-2 events and metrics:**
   - **Privacy-safe events,** no third-party analytics: quiz started and finished, camera used, "Not sure" counts, result saved, booking made, share card made, product click, trend check.
   - A **staff-only** page with daily counts and the main funnel.
   - No personal content in events.
10. **Launch checklist:** `docs/LAUNCH_CHECKLIST.md`, the owner's to-do list before the soft launch:
    - Render paid plan and the domain;
    - backups;
    - the Sentry DSN;
    - Google OAuth keys;
    - affiliate accounts and the real catalogue (RS-1);
    - the bKash number;
    - the dermatologist's sign-off on the review sheet;
    - the lawyer review (PDPO, age, telemedicine);
    - SMS provider;
    - the Bangla review (`docs/review/bangla-review.md`).

    Also a clean `check --deploy` with production env values.

**Done when:** each item works on the web and through `/api/v1/` where it applies, in English and Bangla, with tests. Everything that needs an account is hidden until its env variable or admin entry exists.

## Final summary
Post the Sprint 6 PR link and its check result, the totals, and every PROVISIONAL decision and open question.
