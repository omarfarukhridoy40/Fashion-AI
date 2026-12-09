# Unattended run: Sprints 3, 4 and 5 (owner-approved, 9 December 2026)

The owner is away for a long time. Run the three sprints below **back to back**, each on its own branch with its own PR. The owner and Claude review and merge them **one by one, in order**, when the owner is back.

**Re-read this file at the start of every sprint, and whenever your context was compacted.** It is the source of truth for this run.

---

## Global rules (all three sprints)

### Before Sprint 3
1. `gh auth status` must show `omarfarukhridoy40`. If it doesn't, stop and tell the owner.
2. `git checkout main && git pull`, then delete merged local branches (`git branch -d sprint-2/camera`). If `main` doesn't have `docs/reports/sprint-2.md`, stop.
3. Read `CLAUDE.md`, `docs/PROJECT_BRIEF.md`, `docs/MASTER_PLAN.md`, `docs/ARCHITECTURE.md`, `docs/plans/sprint-3-decisions.md` and `docs/reports/sprint-2.md`.

### Branches and PRs (stacked)
| Sprint | Branch | Cut from |
|---|---|---|
| 3 | `sprint-3/platform` | `main` |
| 4 | `sprint-4/fashion` | `sprint-3/platform` |
| 5 | `sprint-5/doctor` | `sprint-4/fashion` |

- One commit per item, with the item ID in the message.
- For each sprint:
  - push its branch;
  - open its PR **against `main`** with `gh`, titled "Sprint N: …";
  - wait for the checks (`gh pr checks --watch`).
- **Never merge.** The PRs get merged in order (3, then 4, then 5), so each later PR shrinks to its own commits once the earlier one is merged.

### Gate between sprints
Start the next sprint **only if** the current one's full Docker gate is green **and** its PR checks are green. If a sprint's checks stay red after 2 fix attempts, **stop the whole run** and report. Never stack new work on a red branch.

### Per sprint
1. Write the plan to `docs/plans/sprint-N.md` before coding.
2. Write the report to `docs/reports/sprint-N.md`. Per item: commit, what changed, tests, corpus count, reviewer verdicts, performance numbers where relevant, open questions.
3. Run `/ecc:save-session`.
4. Update brief §2 and §10.

### Quality rules
- **Bugs:** failing test first (`/ecc:orch-fix-defect`).
- **Clinical content:** data migration + `load_initial_data` update + healthcare-reviewer.
- **Corpus:** cases for every engine change. Never change an expectation without a reason in `docs/archive/corpus-triage.md`. Fashion gets its own corpus with the same discipline.
- **Reviewers:**
  - django-reviewer on each item;
  - typescript-reviewer (or the JS reviewer) on each JS-heavy item;
  - security-reviewer on each sprint's whole diff.
- **Before each commit, in Docker:** flake8, `check`, `makemigrations --check`, full Python + JS tests.
- **Every new feature:**
  - gets its `/api/v1/` endpoint (ARCHITECTURE.md §1);
  - has every user-facing string wrapped for translation, with Bangla drafts added to `docs/review/bangla-review.md` (from Sprint 3 on);
  - uses the main-shell design language unless the item says otherwise.
- **Never fabricate a product match.** Until the real catalogue exists (P-1), show an item type, a price range and a shop **search** link. Never a made-up product.
- **No photos of real people** in the repo. Illustrations are SVG.

### Decisions you are allowed to make (don't stop for these)
When a **product or design** choice isn't covered by the decisions file, ARCHITECTURE.md or MASTER_PLAN:
- choose the **simplest reversible option**;
- mark it **PROVISIONAL** in the report;
- carry on.

### Stop an item (skip it, report it, carry on with the next) only if it needs
- a clinical-safety call;
- money or payments beyond what's described here;
- a legal call;
- a login, an account, an API key or a paid service;
- or if it fails twice, or the classifier blocks an action.

---

## Sprint 3: Platform, Bangla and the Sprint 2 decisions
**Branch:** `sprint-3/platform`.

**First commit (docs only):**
- Commit `docs/ARCHITECTURE.md` and this run file.
- Copy `sprint-3-decisions.md` into brief §13, dated 9 Dec 2026.
- Add E-16, CAM-1, S-11, S-12, OPS-1, ARC-1/2/3, AI-0, I18N-1/2 and SA-1b to brief §10.
- In MASTER_PLAN:
  - Sprint 3 = this sprint, Fashion = Sprint 4, Doctor = Sprint 5, and trends/growth/soft launch = Sprint 6;
  - AND-1 is an attended session once staging is live;
  - add "Sign in with Google" to Sprint 6.
- Add to CLAUDE.md: "System design: docs/ARCHITECTURE.md wins."
- Move `sprint-3-decisions.md` to `docs/archive/`.

**Items, in order:**
1. **C-1 (part, decision 14):** delete `app/face_photos/` and `app/body_photos/` and git-ignore both.
2. **E-16 (decision 3):** no salicylic acid cleanser when the reaction answer is `redness` or `burning`; use a gentle non-active cleanser instead. Healthcare-reviewer, with corpus triage in writing.
3. **CAM-1 (decisions 1 and 2):**
   - The camera is **cautious-only**. It may make a routine gentler and it drives the Keep-or-change prompts, but on its own it never adds an active or raises a score that adds one.
   - No shine → ask the `after_hours` question instead of assuming normal.
   - Add a **"Not sure"** option to every quiz question. It counts as skipped (confidence drops, and the camera is suggested).
   - Add privacy-safe step drop-off counts (aggregate only).
   - Corpus cases.
4. **S-11 + S-12 (decisions 5 and 8):**
   - Profiles saved before consent ask for consent on the next visit, and aren't used until then.
   - Per-IP rate limit on anonymous web confirmations.
   - The privacy text says anonymous results are kept for 90 days.
5. **OPS-1 (decision 9):**
   - Add Render's `RENDER_EXTERNAL_HOSTNAME` to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` automatically.
   - An HSTS flag with a short max-age option.
   - API docs on staging only.
6. **ARC-1**, 7. **ARC-2**, 8. **ARC-3:** as in ARCHITECTURE.md (the work-items table plus §2–§4 and §8–§9). Sentry only via `SENTRY_DSN`. No paid services.
9. **AI-0:** the `ai/` app per ARCHITECTURE.md §5, with the **fake provider only**. Move FC-3 onto it. No real provider, no keys.
10. **I18N-1**, 11. **I18N-2:** per ARCHITECTURE.md §7.
    - Full Bangla for the questionnaire, results, routines and notes.
    - Bangla and Banglish keywords, including the pregnancy words in the decisions file.
    - Every Bangla string that needs the owner's review goes in `docs/review/bangla-review.md`. Clinical strings also go through healthcare-reviewer.
    - English fallback, never empty.
12. **SA-1b (decisions 13 and 15):**
    - Regenerate `docs/review/engine_matrix.*`.
    - Add an `ai_prereview` column filled by healthcare-reviewer: OK or CHECK, plus a one-line reason.
    - Never touch `doctors_verdict`.

---

## Sprint 4: Fashion v1
**Branch:** `sprint-4/fashion`. See MASTER_PLAN "Fashion" for the full item text.

**Research first (one commit per research doc, in `docs/research/`, sources cited, PROVISIONAL where evidence is thin):**
- **RS-4 body shape:** formulas from measurements, plus a visual picker.
- **Colour palettes from skin tone,** including how to reuse the Skin result, with a South Asian / brown-skin focus.
- **Suit rules:**
  - British vs Italian;
  - single vs double-breasted;
  - 2 vs 3 buttons;
  - lapels and vents;
  - cut by body shape;
  - colour by skin tone;
  - fabric for the Bangladeshi climate by budget (tropical wool, wool-linen, poly-viscose);
  - shoe pairing.
- **Bangladeshi seasonal capsule wardrobes** (winter, summer, monsoon) for the middle class, "buy less, buy right":
  - typical item life;
  - BDT price ranges by budget tier;
  - modest-wear and hijab-friendly options.

**Items, in order:**
1. **FA-1 scaffold:** the `fashion` app. Connect the home and dashboard buttons. Main-shell design. `/api/v1/fashion/…` endpoints.
2. **FA-2 fashion profile:**
   - gender presentation, style personas, occasions, budget, modesty level, city;
   - body shape from measurements or the visual picker;
   - colour palette from skin tone, reusing the Skin result when there is one.

   Layering rule: fashion rules are pure functions, like the skin engine. Content lives in DB tables, with data migrations.
3. **FA-9 Needs Planner:**
   - a persona × season capsule list;
   - the user ticks what they own;
   - "next most useful item", with a cost-per-wear explanation and a price range;
   - shop search links (no fabricated products).
4. **FA-10 Suit Studio:**
   - guided rules;
   - an interactive **2D SVG configurator**: British vs Italian, single vs double-breasted, 2 vs 3 buttons, notch vs peak lapel, vents and fabric colour. Clicking changes the picture.
   - a printable **tailor sheet**: the choices plus measurements, laid out for a local tailor, in Bangla and English.
5. **FA-11 shoes guide:** formal and casual pairing rules by budget.
6. **FA-12 fashion corpus:** test cases for the planner, suit and shoe rules.

**Done when:** a user can build a fashion profile, get the next 3 things to buy this season, design a suit and print the tailor sheet, in English and Bangla, on the web and via the API.

---

## Sprint 5: Doctor booking
**Branch:** `sprint-5/doctor`. See MASTER_PLAN "Doctor" for the full item text.

1. **DR-1 doctor profiles:**
   - name;
   - BMDC registration number (a `verified` flag set **manually by the owner** in admin; unverified doctors are never shown);
   - fee in BDT, languages, availability slots;
   - a simple doctor dashboard behind a doctor role.
2. **DR-2 booking:**
   - pick a slot;
   - attach the skin result with explicit consent, plus optional photos (object-storage-ready per ARCHITECTURE.md §6; local storage in development only);
   - cancel and reschedule;
   - **email** confirmation and reminders (console backend in development, SMTP from env).

   SMS is **not** built (paid provider): leave a hook and report it.
3. **DR-3 payment, Stage A only:**
   - the user pays the fee to the business bKash number (from env, `BKASH_NUMBER`) and enters the transaction ID;
   - the owner confirms it in admin, and the booking is "confirmed" only after that.

   No payment API.
4. **DR-4 consultation:**
   - a video link: a generated Jitsi Meet room link by default, or one the doctor pastes (e.g. Google Meet). No API or account.
   - the doctor writes notes and recommendations, saved to the patient's profile;
   - a follow-up reminder by email.
5. **DR-5 entry points:**
   - "Book a dermatologist" on red-flag results (the route now exists, so the button appears), on low-confidence results and on every result ("Talk to a dermatologist");
   - the dashboard badge for users whose result had a red flag.
6. **DR-6 doctor control:**
   - the doctor can add, change or remove any product or step in the patient's routine;
   - the patient sees "changed by Dr. X";
   - every change is logged;
   - for pregnant patients, the doctor's view lists the ingredients to confirm;
   - a doctor's change overrides the engine for that patient. Tests prove the engine never silently undoes it on regeneration.

**Privacy:**
- A doctor sees only their own patients' attached data. Prove it with IDOR tests.
- Doctor notes are health data: CASCADE and delete-my-data apply.
- security-reviewer and healthcare-reviewer on the whole sprint.

**Done when:** an end-to-end booking works with a test doctor account: book → pay by bKash TxID → admin confirms → video link → doctor notes → follow-up. Also: a doctor's routine change shows for the patient, on the web and via the API.

---

## When all three are done
Post one final summary:
- the 3 PR links and their check results;
- the totals (tests, corpus counts);
- every PROVISIONAL decision and open question, grouped by sprint.
