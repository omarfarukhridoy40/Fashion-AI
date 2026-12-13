# Fashion AI — Project Brief for ECC

> **Status:** restart brief, written 9 December 2026.
> **Audience:** Claude Code running the ECC plugin, plus the project owner.
> **Supersedes:** every older planning doc (listed in §14). When this file and an older doc disagree, this file wins. When this file and the **code** disagree, the code wins — then fix this file.

---

## 0. How to use this brief

**For the agent.** Read this whole file once at the start of the first session. After that, read §2 (repo state), §10 (backlog) and §12 (rules) at the start of every session. Work one backlog item per session, on its own branch, in the order of §11.

**Paste this to start the first session:**

```
Read CLAUDE.md and docs/PROJECT_BRIEF.md in full. Then do Phase 0 (§11) only:
verify the repo state described in §2 against the actual files, run the
baseline commands in §3, and report what matches and what doesn't.
Do not change any code yet.
```

**Paste this to start every later session:**

```
/ecc:resume-session
Read docs/PROJECT_BRIEF.md §2, §10, §11, §12. Next item: <ID from §10>.
/ecc:plan <ID>
```

**End every session with** `/ecc:save-session`, then update §2 and §10 of this file if anything changed (`/ecc:update-docs` can help).

**The whole picture** (product direction, **sprint order**, research tasks, testing, hosting, review loop) is in `docs/MASTER_PLAN.md` (v2, 9 December 2026). **Its sprint order overrides the phase order in §11 below.** This brief stays the backlog and the rulebook. Item IDs starting SA-, FC-, FA-, TR-, DR-, GR-, BZ-, OPS- and RS- are specified in the master plan.

---

## 1. The product

**Fashion AI** is a personalised **skincare and fashion** web app built specifically for **Bangladeshi users** aged roughly 18–35, starting in Dhaka and Chattogram. It's mobile-first (about 78% of Bangladeshi web traffic is mobile), with an English UI; Bengali comes later.

The app has two pillars:

| Pillar | State | What it does |
|---|---|---|
| **Skin** | Built, pre-launch | 10-question behavioural questionnaire → rule-based engine → skin type, skin states, ranked concerns, morning/night routine, phased plan when concerns conflict, masks, goals, avoid list, timeline, explained reasoning, matched products |
| **Fashion** | Built in Sprint 4 (`sprint-4/fashion`, not merged): style profile, Needs Planner, Suit Studio, shoes guide | Style profile, Needs Planner (buy less, buy right), Suit Studio, trend picks. Closet photos and outfit engine in v1.1, then a free 3D mannequin. |
| **Doctor** | Not built (Sprint 5) | Paid video consultation booking with a dermatologist, with the skin result attached |

**Why it exists:** existing skincare advice ignores the humid, high-UV climate here (UV index 9–11 from March to October). It also names products nobody can buy locally and assumes the user knows skincare vocabulary. This engine asks about *behaviour* ("how does your skin feel 3 hours after washing?") rather than asking people to self-diagnose. It explains every conclusion, and it tells people to do *less* when their concerns conflict.

**"AI" in the name:** there is no machine learning today, and that's a deliberate choice. The engine is a deterministic, explainable weighted-rules system. Every assessment produces labelled data a model could later learn from.

**Business model, in order:**
1. Affiliate commission on matched products (from launch).
2. Premium subscription (AI advisor, history).
3. Paid placement from local brands.
4. An own-brand product line informed by assessment data.

**Strategy (owner, 9 December 2026):** ship all three pillars in v1 through back-to-back sprints, deploying each sprint to fashionai.bond. Legal review happens before market launch, not before the soft launch. See `docs/MASTER_PLAN.md`.

---

## 2. Repository state — READ FIRST

**Repo:** `github.com/omarfarukhridoy40/Fashion-AI` (public). `main` HEAD `4807392` (R-2 merge, 9 December 2026). Branch `sprint-0/green-build` (pushed, **not merged**) holds T-1 … T-5 and O-4 plus the Sprint 0 docs.
**Local working copy:** `F:\Backend Project\Fashion-AI` (Windows; note the space in the path).

> ✅ **Reconciled (R-2, 9 December 2026).** The local work listed below is committed and pushed to `main`. `REPORT.md` and `test_output.txt` now live in `docs/archive/`. `db.sqlite3` and `__pycache__` stay untracked.
> ⚠️ **GitHub CI on `main` is red until `sprint-0/green-build` is merged**: the R-2 push ran the old workflow, which fails at flake8 (W292). The branch fixes it.

The work that was uncommitted until R-2:

| Path | What it is | Why it matters |
|---|---|---|
| `app/skin/logic.py` (modified) | Adds `_normalize_input()`, used by `validate_minimum_data()` | **Fixes the most serious bug in the project** (see below) |
| `app/skin/tests/` (new) | `__init__.py`, `test_engine_corpus.py`, `fixtures/engine_corpus.json` (206 cases) | The engine's regression suite |
| `app/skin/models.py` + `migrations/0003_ingredient_caution_ingredient_pregnancy_safe.py` | `Ingredient.pregnancy_safe`, `Ingredient.caution` | Safety-content fields. **Not used anywhere yet** |
| `app/skin/management/commands/load_initial_data.py` (modified) | September 2026 content review; each change is marked `[REVIEW]` | Changes clinical content (details in §7.6) |
| `REPORT.md` (new) | Independent code review, 8 September 2026 | Its findings are folded into §10 |
| `test_output.txt` (new) | Corpus run from 1 June 2026, before the expectation rewrite | Evidence for triage item T-5 |

**The bug the local fix solves.** `validate_minimum_data()` on GitHub does `filled = dict(data)`. A Django `QueryDict` turned into a dict wraps every value in a list, so `data.get("after_wash")` returns `['tight']` instead of `'tight'`. Every string comparison in the engine then fails. Verified on 9 December 2026:

```
Same answers, GitHub engine:
  QueryDict (real web request) -> Combination, states [], concerns ['acne']
  plain dict (what tests used) -> Oily, states [Dehydrated, Sensitized, Congested],
                                  concerns ['acne', 'sensitivity', 'comedones']
Corpus on GitHub code: 56/206 pass.
```

So the live GitHub version gives **every real user a wrong analysis**. The free-text keyword feature was also dead because of the same bug.

### 2.1 Verified baseline (9 December 2026, local copy, clean env, Django 5.2.20, SQLite)

| Check | Result |
|---|---|
| `python manage.py check` | ✅ no issues |
| `python manage.py makemigrations --check` | ✅ no changes |
| `python manage.py test` (what CI runs) | ❌ **ImportError**: `app/skin/tests.py` (empty stub) and `app/skin/tests/` (package) clash |
| `python manage.py test skin.tests.test_engine_corpus` | ⚠️ **204/206**: C-003 and F-099 fail (caused by the September content review; see T-5) |
| `flake8 .` (from `app/`) | ❌ 4 × W292 (no newline at end of file): `skin/logic.py`, `skin/management/commands/load_initial_data.py`, `skin/tests/__init__.py`, `skin/tests/test_engine_corpus.py` |
| GitHub Actions CI | ❌ would fail: lint above, test ImportError, and no Postgres service |

**R-1 re-run (9 December 2026, Docker Compose, Postgres 16, Django 5.2.20, Python 3.10.16):** identical to the table above on every line: `check` OK, `makemigrations --check` no changes, the same 4 × W292, the same test ImportError, corpus 204/206 (C-003, F-099). The only difference: the Docker image ran Python 3.10.16 while CI uses 3.11 (O-4). The GitHub CI run for the R-2 push to `main` (`4807392`) failed at the flake8 step, as predicted.

**Sprint 1 (9 December 2026):** `sprint-0/green-build` is merged to `main` (PR #1, `a5ed9f1`). Branch `sprint-1/skin-accuracy` is cut from it and pushed, **not merged**. It holds CI (Q4), E-1 … E-14 and SA-1 … SA-3. The Docker gate is green on every commit: flake8, `check`, `makemigrations --check`, 162 tests and a corpus of 258/258 after the follow-ups (FU-1 … FU-5). New migrations: 0004 (content sync), 0005 and 0006 (`FaceMask.is_fallback`), 0007 (keyword content), and 0008 (`UserSkinProfile.is_phased`, `phased_reason`, `questionnaire_version`). See `docs/reports/sprint-1.md`.

**Sprint 2 (9 December 2026):** branch `sprint-2/camera` is cut from `main` and pushed, **not merged**. It holds:
- the phased-plan copy fix;
- E-15;
- S-5 + S-10;
- OPS-0 prep;
- API-1 (`/api/v1/`);
- FC-1 (camera capture), FC-2 (on-device measurements) and FC-4 (camera fusion);
- FC-3, built but off (`FACE_AI_ENABLED=False`, no client);
- the FC-5 plan (`docs/research/FC-5-validation-plan.md`).

The Docker gate is green on every commit: flake8, `check`, `makemigrations --check`, 314 tests, corpus 282/282, and 21 node tests for `measure.js` (new CI `js` job). New migrations: 0009 (E-15 keywords) and 0010 (consent fields, CASCADE). The camera thresholds are **provisional** (FC-5); redness is harder to see on brown skin. See `docs/reports/sprint-2.md`, including 15 open owner and clinical questions.

**Sprint 3 (9 December 2026, unattended run):** branch `sprint-3/platform` is cut from `main` and pushed, **not merged**. It holds:
- C-1 (part), E-16, CAM-1, S-11 + S-12, OPS-1;
- ARC-1, ARC-2 and ARC-3: shared cache, gunicorn, indexes, timing log, Sentry via env, outbound wrapper, Idempotency-Key, CSP, PWA, self-hosted MediaPipe;
- AI-0: the `ai/` app, fake provider only;
- I18N-1 and I18N-2: English and Bangla everywhere, with Bangla/Banglish keywords;
- SA-1b: the regenerated matrix with an AI pre-review column;
- a security follow-up.

The Docker gate is green on every commit: flake8, `check`, `makemigrations --check`, 530 tests, corpus 299/299, and 21 JS tests. New migrations: skin 0011–0015 and ai 0001–0002. All Bangla is a draft awaiting a native review (`docs/review/bangla-review.md`). Three English content fixes in 0015 are PROVISIONAL until a clinician confirms them. The SA-1b pre-review found two engine issues for the dermatologist: the phased template ignores skin type, and acne is often treated with niacinamide alone. See `docs/reports/sprint-3.md`.

**Sprint 4 (9–10 December 2026, unattended run):** branch `sprint-4/fashion` is cut from `sprint-3/platform` and pushed, **not merged**. Merge it after Sprint 3. It holds:
- the research docs RS-4a, RS-4b, RS-4c and RS-4d, plus the new RS-4e (shoes);
- FA-1 scaffold, FA-2 style profile, FA-9 Needs Planner, FA-10 Suit Studio with the tailor sheet, FA-11 shoes guide and FA-12 fashion corpus;
- a security follow-up: delete-my-data now covers fashion data, and there is a fashion-only delete.

The Docker gate is green on every commit: flake8, `check`, `makemigrations --check`, 701 tests, skin corpus 299/299, fashion corpus 88/88 and 26 JS tests. New migrations: fashion 0001–0012. All Bangla is a draft. Report, PROVISIONAL list and open questions: `docs/reports/sprint-4.md`.

**Sprint 5 (10 December 2026, unattended run):** branch `sprint-5/doctor` is cut from `sprint-4/fashion` and pushed, **not merged**. Merge it after Sprints 3 and 4. It holds:
- RS-13 (doctor service research);
- DR-1 doctor profiles, DR-2 booking, DR-3 bKash Stage A (manual TxID, the owner confirms in the admin), DR-4 consultation (Jitsi or a pasted link, notes, follow-up), DR-5 entry points and the red-flag badge, DR-6 doctor control of the routine;
- a review follow-up for each item, a security follow-up (TxID ledger, doctor access ends, throttles) and a clinical-safety follow-up (doctor changes pause on new safety flags, pregnancy or after 6 months; phased plans scoped).

The Docker gate is green on every commit: 867 tests, skin corpus 299/299, fashion corpus 88/88, 26 JS tests. New migrations: doctor 0001–0010, skin 0016. SMS is a hook only. Ops steps: a cron job for `doctor_reminders`, `backfill_red_flag` once after deploy, `ADMINS`/`BKASH_NUMBER`/SMTP/https `SITE_URL`. Open legal and clinical questions (prescriptions, data retention, consent wording, "prefer not to say"): `docs/reports/sprint-5.md`.

**Sprint 6 (10 December 2026, unattended run):** branch `sprint-6/growth` is cut from `sprint-5/doctor` and pushed, **not merged**. Merge it after Sprints 3, 4 and 5. It holds:
- SG-1 skin goals on the result page; L-4 + P-1 catalogue structure and the logged `/go/` redirect (no real data); TR-1 Trend Picks and the ingredient-list check;
- GR-1 share cards and referral links, GR-2 the 28-Day Glow Challenge, GR-3 occasion pages with sitemap and robots, GR-4 Google sign-in (off until configured);
- L-2 privacy-safe daily counts with a staff page; LC-1 `docs/LAUNCH_CHECKLIST.md` with a clean `check --deploy`;
- a review follow-up for each item, and a security follow-up (a streaming 16 MB upload cap).

The Docker gate is green on every commit: 1029 tests, skin corpus 302/302, fashion corpus 88/88, 26 JS tests. New migrations: skin 0017–0019, growth 0001–0002, metrics 0001, user 0002. New dependencies: django-allauth 65, django-storages. Everything that needs an owner account (Google keys, affiliate tags, bucket, bKash, SMS, Sentry) is on the launch checklist. PROVISIONAL decisions, clinician decisions and owner questions: `docs/reports/sprint-6.md`.

**Sprint 7 (10–11 December 2026, unattended run):** branch `sprint-7/hardening` is cut from `sprint-6/growth` and pushed with PR #8, **not merged**. Merge it after Sprints 3–6. It adds no features. It holds:
- HD-1 Playwright end-to-end tests (10 flows, phone and desktop, English and Bangla, CI job `e2e`); HD-2 WCAG 2.1 AA (axe in every flow, 0 serious or critical); HD-3 performance (a `perf` profile; every §2 budget met except the camera's first start on Fast 4G, 6.8 s, explained);
- HD-4 security pass (web login, sign-up, booking and payment limits; error reports without health data; Pillow 13 and DRF 3.18; CI job `audit`); HD-5 error, empty and offline states;
- HD-6 `seed_demo` and `docs/DEMO_SCRIPT.md`; HD-7 the owner's weekly jobs in admin and `docs/OWNER_GUIDE.md`; HD-8 bug bash (logout POST, de-verified doctors can't write, admin login limit, `sweep_orphan_photos`).

The Docker gate is green: 1103 tests, skin corpus 302/302, fashion corpus 88/88, 26 JS tests, 20 e2e tests. No new migrations. Zero known CRITICAL or HIGH bugs. Unfixed MEDIUMs (email verification, admin 2FA, registration enumeration, HSTS, the staging guard on demo data), PROVISIONAL decisions and owner questions: `docs/reports/sprint-7.md`.

**Step 0 (11 December 2026):** PRs #4–#8 (Sprints 3–7) were merged into `main` in order, with merge commits, as the owner approved.

**Sprint 8 (11 December 2026, unattended run):** branch `sprint-8/prelaunch`, PR #9, **merged into `main` on 11 December 2026** (Sprint 9 Step 0, as the owner approved). It holds the owner's 13 decisions (§13): S8-1 camera pre-load (first start 7.2 s → 2.1 s); S8-2 account only at booking; S8-3 secret admin path and no registration enumeration; S8-4 `DJANGO_ALLOW_DEMO`; S8-5 Google Meet only; S8-6 prescriptions for verified doctors; S8-7 anonymise instead of delete; S8-8 the check-up prompt; S8-9 mole and sore red flags; S8-10 Bangla digits and Apex; S8-11 clinical decisions (`docs/review/clinical-decisions.md`, `docs/review/dermatologist-package.md`); S8-12 proxies and the MediaPipe hash.

The Docker gate is green: 1228 tests (skin 492, doctor 218, other apps 518), skin corpus 306/306, fashion corpus 88/88, 36 JS tests, 21 e2e tests. New migrations: skin 0020–0023, doctor 0011–0013, fashion 0013. No known CRITICAL; the one open HIGH (booking sign-up enumeration and email squatting without verification) follows owner decision 2 and is the owner's call. PROVISIONAL decisions, the dermatologist's list and owner questions: `docs/reports/sprint-8.md`.

**Sprint 9 (11–12 December 2026, unattended run):** branch `sprint-9/ingredient-checker`, PR #10, **merged into `main` on 12 December 2026** (Sprint 10 Step 0, after the offline-page e2e race was fixed). The ingredient checker by product name: IC-0a research and design, IC-0b month-only anonymised dates, IC-1 … IC-4 knowledge (902 ingredients), safety lists with sources, parser and one verdict engine (TR-1 uses it), IC-5 product import, the addendum (371 real products imported from `docs/data/skincare-products-2026-12-11.csv`, 85 % of listed names recognised, 21 with a banned finding), IC-6 trigram search and the suggestion queue, IC-7 pages and `/api/v1/` in English and Bangla. Report: `docs/reports/sprint-9.md` (open questions for the owner and the dermatologist are listed there).

**Sprint 11 (12 December 2026):** branch `sprint-11/speed-proof-data`, pushed, **not merged** (PR: see GitHub). SP-1 fast tests (Django 300 s parallel vs 866 s serial; e2e 125–231 s vs 487 s), OD-1 (N-18b "Not suggested" for mercury, N-18c generic names only, N-18d consent `2026-12-5d`), IC-12 personal-care batch 2 (574 products, 1,578 in all; 9 "not allowed in EU cosmetics" findings), QA-1 bug ledger (149 bugs) and Hypothesis property tests, QA-2 invariants (`docs/design/invariants.md`: exhaustive, CrossHair, Hypothesis; two counterexamples found and fixed), IC-11 both sides for 25 actives, LOW (search index, BSTI paste). F1+F2 and DF-3 left out (Sprint 12). Migrations skin 0046 … 0050. Report with open questions: `docs/reports/sprint-11.md`.

**Sprint 12 (12–13 December 2026):** branch `sprint-12/decisions-and-shelf`, PR #13, **merged into `main`** (`80a4865`, before Sprint 13). IC-13 (retinal, adapalene, ketoconazole, permethrin, coal tar, plain Arbutin; N-19c), OD-2 (a medicine brand pasted alone; N-19a), OD-3 (BSTI-named mercury products read "Not suggested"; N-19b) with fixes R-103 … R-105, QA-3 (property tests; e2e 489 s → 140 s), SEC-1 (consent API version check; no group under 30), F1 + F2 My Shelf (new app `shelf`: clash rules as data `skin.ClashRule`, suggested order, sharing with a PNG card, reactions, my avoid list on the checker, patch-test tracker; consent `2026-12-13s`; web only, the shelf API waits for Sprint 13), the security, Django and healthcare reviews applied, the phone e2e (EN and BN, axe). DF-3 not built. Gate: 1,885 tests OK (skipped=3), 27 e2e tests. Migrations skin 0051 … 0055, shelf 0001 … 0002. Report with the owner's and the dermatologist's lists: `docs/reports/sprint-12.md`.

**Sprint 13 (13 December 2026):** branch `sprint-13/scan-and-suggestions`, PR #14, **merged into `main` on 13 December 2026** (`61b35c8`, the owner's go-ahead after CI passed). BIZ-1 product suggestions (N-21: every rule pure in `skin/suggestions.py`, invariant R3 with property tests, admin hide, click counts on staff metrics), SC-1 answer card (search and paste), SC-2 label scan read in the browser (Tesseract.js, photo never leaves the device, `fetch_tesseract --strict` at build), SC-3 baby products and the avoid list (N-22), the stray planner msgid and T6. Healthcare, Django, security and privacy reviews applied. 47 PROVISIONAL Bangla drafts. Gate: 1,972 tests OK (skipped=3), 28 e2e tests. Migration skin 0056. Report with the owner's and the dermatologist's lists: `docs/reports/sprint-13.md`.

**Sprint 10 (12 December 2026):** branch `sprint-10/data-and-checker`, PR #11, **merged into `main`** (before Sprint 11). IC-8 product data refresh (1,005 products, categories as data, children's rules), IC-8c awareness-not-alarm wording (N-15, N-16), IC-8b checker counts and `no-store`, IC-9 steroid check (379 MedEx-verified medicine entries, rash check), IC-10 sunscreen coach, DF-1 saved camera scans (consent `2026-12-5`), DF-2 "My skin progress", DF-4 marketing opt-in, FA-13 fashion prices and shops. Report with open questions: `docs/reports/sprint-10.md`.

The Docker gate is green: 1331 tests (skin 595, other apps 736), checker corpus 130 cases, skin corpus 306/306, 36 JS tests, 22 e2e tests. New migrations: skin 0024–0034 (needs the `pg_trgm` extension). No known CRITICAL or open HIGH: the security review's regex DoS and the Django review's import overwrite were fixed in `6ce8d95`.

**After Sprint 0 (branch `sprint-0/green-build`, `f82a8e9`):**

| Check | Docker (Python 3.11.18, Postgres 16) | Local CI simulation (`python:3.11` + `postgres:16` service, same steps as `ci.yml`) |
|---|---|---|
| `python manage.py check` | ✅ | ✅ |
| `makemigrations --check` | ✅ no changes | — (not a CI step) |
| `flake8 .` (from `app/`) | ✅ exit 0 | ✅ exit 0 |
| `python manage.py test` | ✅ 206/206 | ✅ 206/206 |
| GitHub Actions | not run yet: CI only triggers on pushes to `main` and PRs into `main`. **Open a PR from `sprint-0/green-build` to get the real run.** | |

---

## 3. Environment and commands

**Stack:** Django 5.2 (`>=5.2,<5.3`) · PostgreSQL 16 · Docker Compose · Django REST Framework (installed, unused) · python-dotenv · Pillow · flake8 (max line 150) · GitHub Actions.
**Python:** 3.11 in both Docker (`python:3.11-alpine`) and CI since O-4 (branch `sprint-0/green-build`; `main` still has 3.10 until it is merged).
**Owner's machine:** Windows, PowerShell. Always run through Docker; the local interpreter has had a mismatched Django (6.0.x) installed.

```powershell
# from F:\Backend Project\Fashion-AI
docker compose up                                                     # app on http://localhost:8000
docker compose run --rm app sh -c "python manage.py migrate"
docker compose run --rm app sh -c "python manage.py load_initial_data"   # seed engine content
docker compose run --rm app sh -c "python manage.py seed_demo_products"  # optional demo products ([DEMO] prefix)
docker compose run --rm app sh -c "python manage.py createsuperuser"
docker compose run --rm app sh -c "flake8 ."
docker compose run --rm app sh -c "python manage.py check"
docker compose run --rm app sh -c "python manage.py test skin.tests.test_engine_corpus -v 2"
docker compose run --rm app sh -c "python manage.py test"              # only works after T-1
```

**Layout:** `docker-compose.yml` mounts `./app` to `/app`, builds with `DEV=True` (installs flake8), and runs `migrate && runserver 0.0.0.0:8000`. The `db` service is `postgres:16-alpine` with volume `dev-db-data`. DB settings come from env vars `DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`, with defaults in `settings.py`. `.env` is loaded from the repo root if present.

---

## 4. Architecture

```
app/
├── core/        settings, root urls, home view, wsgi/asgi
├── user/        custom email-login User, register/login/logout, dashboard
├── skin/        THE PRODUCT: engine, content models, views, admin, seed commands, tests
│   ├── logic.py       13-step analysis engine  (pure: no ORM, no side effects)
│   ├── routine.py     three-phase plan builder
│   ├── goals.py       goal roadmap (Phase 3 goals)
│   ├── masks.py       DIY face-mask selection
│   ├── db_access.py   cached adapter: DB rows -> the plain dicts the engine expects
│   ├── views.py       orchestration (_run_full_analysis), persistence, product matching
│   ├── admin.py       content admin; every save_model() clears its cache key
│   └── management/commands/  load_initial_data, seed_demo_products
└── templates/   base.html shell + skin_profile/ standalone pages
```

**The layering contract:**
- `logic.py`, `routine.py`, `goals.py` and `masks.py` never import models. They read content only through `db_access.py`.
- `db_access.py` returns plain dicts and lists in a fixed shape and caches each blob for 1 hour (`LocMemCache`). `clear_all_caches()` resets all 9 keys.
- `views.py` orchestrates and holds no clinical rules.
- Clinical **content** lives in DB tables (editable in `/admin/`). Clinical **rules** live in code. Keep it that way.

The `body_profile` app was removed. Its one good idea, undertone and palette from vein colour, gets rebuilt inside the future `fashion` app.

---

## 5. Data model

**`user.User`** (`AUTH_USER_MODEL = "user.User"`): `AbstractBaseUser + PermissionsMixin`, `USERNAME_FIELD = "email"`. `username` and `phone_number` are also unique and required. Flags: `is_admin`, `is_staff`, `is_active`, `is_superadmin`.

**`skin` content tables**, linked by string key with **no foreign keys between them**:

| Model | Key | Notes |
|---|---|---|
| `Ingredient` | `key` unique | label, why, targets (CSV), sensitivity_safe, dehydrated_safe, phase_min, product_type, time, **pregnancy_safe, caution (local only, unused)** |
| `ConcernTimeline` | `concern_key` unique | weeks, popup_text, purge_warning |
| `ConflictPair` | `(concern_a, concern_b)` | **drives phased mode** |
| `AvoidIngredient` | `(concern_key, ingredient_name)` | |
| `PlainTextKeyword` | `(concern_key, keyword)` | free-text scanning; includes `red_flag` group (unused) |
| `NextGoal` | `concern_key` unique | |
| `FaceMask` (+ `FaceMaskIngredient`, `FaceMaskStep`) | | for_types / for_concerns / avoid_if as CSV, safe_level `all` or `normal_only` |
| `SkinGoal` (+ `SkinGoalIngredient`) | `key` unique | requires_stable, naturally_supported_by |
| `Product` | `ingredient_key` → `Ingredient.key` (string) | name, note, buy_link, compatible_skin_types (blank = all), sensitivity_safe, budget_tier low/medium/high |

All content tables have `is_active` (soft delete). Multi-value fields are CSV `TextField`s with `get_*_list()` helpers.

**`UserSkinProfile`**: the only user-output table.
- `linked_user` FK, `SET_NULL`, nullable, `related_name="skin_profiles"`.
- `session_key` (for anonymous users).
- `skin_type`, `skin_states` (JSON **string** in a TextField), `top_concerns` (CSV), `primary_concern`, `conflict_detected`.
- `raw_input` (real `JSONField`, dict-of-lists of the questionnaire, with csrf/confirmed stripped).
- `routine_start_date`, timestamps.
- Intended invariant: one row per user, or one per anonymous session. **There's no DB constraint for this** (item S-1).

---

## 6. Request flows and URLs

| URL | Name | View | Auth |
|---|---|---|---|
| `/` | `home` | `core.views.home` | public |
| `/users/register/` | `register` | `user.views.register` | public |
| `/users/login/` | `login` | `user.views.login_view` | public |
| `/users/logout/` | `logout` | `user.views.logout_view` | any method (S-2) |
| `/users/dashboard/` | `dashboard` | `user.views.dashboard` | login |
| `/skin/` | `skin_form` | `skin.views.skin_form` | public |
| `/skin/confirm/` | `confirm_result` | `skin.views.confirm_result` | public |
| `/skin/my-routine/` | `my_routine` | `skin.views.my_routine` | login |
| `/skin/start-routine/` | `start_routine` | `skin.views.start_routine` | login, POST |
| `/admin/` | | Django admin | staff |

Media is served only while `DEBUG` is on.

**Analysis:**
1. `GET /skin/` shows the questionnaire.
2. `POST /skin/` runs `_run_full_analysis(request.POST)` and renders `confirm.html`. Nothing is saved at this step.
3. The confirm form re-posts every value as hidden inputs, using `request.POST.lists`.
4. `POST /skin/confirm/` re-runs `_run_full_analysis`, calls `_persist_skin_profile()` (`update_or_create`, keyed on the user or on the session), then renders `result.html`.

**`_run_full_analysis`** = `run_skin_engine` → `build_goal_roadmap` → `get_mask_recommendations` → `build_three_phase_plan` → `_attach_product_matches`. It's the single orchestration point; don't duplicate it.

**Regenerate a routine without retaking the quiz:** `my_routine` rebuilds a `QueryDict` from `raw_input` with `setlist`, then runs `_run_full_analysis`. It's read-only and never saves.

**Anonymous → account:** on register, `_claim_anonymous_skin_profile()` re-keys the anonymous row to the new user, but only if the user has no profile yet. Login does *not* claim a profile.

**Dashboard:** a snapshot from `UserSkinProfile` (type, primary concern, states, concerns, conflict flag), the routine card, and "Day N" from `routine_start_date`. The Fashion cards are inert "Coming Soon" placeholders.

---

## 7. Skin engine contract (`skin/logic.py` → `run_skin_engine(data)`)

### 7.1 Inputs (form field → values)

| Field | Values | Required |
|---|---|---|
| `after_wash` | tight, normal, oily | **yes** |
| `after_hours` | dry, normal, oily_tzone, very_oily | **yes** |
| `pores` | not_visible, visible, very_visible | recommended |
| `flaky` | no, seasonal, sometimes, yes_often | recommended |
| `reaction` | fine, slight, redness, burning | recommended |
| `experience` | none, basic, intermediate, advanced | recommended |
| `sleep` | <5, 5-6, 6-7, 7-8 | **legacy only** (SA-3 removed it from the form; still scored when present) |
| `age_group` | teen, adult_20_27, adult_28_35, adult_35_plus, unknown ("prefer not to say"; also any skipped or invalid value, E-8) | recommended |
| `mark_tendency` | none, fades, lingers, unsure (anything else → unsure) | optional (SA-3) |
| `pregnancy` | yes, no, prefer_not (anything else → "") | optional (E-3) |
| `sun_exposure` | low_sun, medium_sun, high_sun | optional |
| `concerns` (multi, max 3) | acne, pigmentation, dullness, dryness, excess_oil, sensitivity, dark_circles, comedones, aging, none | optional |
| `plain_text_input` | free text | optional |
| `skin_goals` (multi) | keys from `SkinGoal` | optional |

Each missing recommended field adds 5 to `confidence_penalty` (kept for the corpus). **SA-2:** `confidence` is a score from 0 to 100. Each skipped recommended answer costs 10, and each contradiction costs 15, counted once per root cause. The levels are high (80 or more), moderate (60–79) and low (under 60). The score is shown on the confirm and result pages. A low score shows "Improve accuracy: add a face scan." as text only. `show_confidence_warning` is now `level != "high"`. Since E-8, a missing or invalid `age_group` becomes `unknown`, which never unlocks the aging concern.

### 7.2 Pipeline

0. Validate and normalise input (`_normalize_input`: scalars for single-value fields, lists for `concerns` and `skin_goals`).
   SA-3 (RS-11 questionnaire):
   - Recommended fields are pores, flaky, reaction, experience and age_group. `sleep` left the quiz and costs no confidence; it is still scored when present on legacy rows, and "" counts as adequate for dullness causes.
   - Optional `mark_tendency` (none / fades / lingers / unsure; anything else becomes unsure).
   - Optional `pregnancy` (E-3).
1. Plain-text keyword extraction (E-13): whole words, plurals folded, longest phrase first. Phrases never cross a clause break, and "old" right after an age is not "old acne". The `pitted_scars` keywords add a dermatologist note and score nothing.
2. Skin type from oil and dry scores, plus 4 overrides:
   - tight + oily later → Oily
   - after_hours normal → floor of 2/2 for both scores
   - T-zone + non-tight wash → Combination
   - dominant dry → Dry

   It returns Oily, Dry, Combination or **Normal** (E-9, D-4). Normal requires all four balanced answers: normal after wash, normal later, pores not visible, no flaking. It is checked after override 2, so it keeps the 2/2 balance floor; only the type boost differs from Combination.
3. Skin states: Dehydrated, Mild Dehydration Tendency, Sensitized, Congested, Compromised Barrier.
4. Score 11 concerns from 7 sources:
   - type boost
   - state boost
   - user selection (+3)
   - behavioural signals (pores, reaction, sleep, flaky, sun)
   - plain text (max +4 per concern)
   - age
   - the barrier-damage-acne rule
   - dark-mark tendency (SA-3): "lingers" adds +1 to pigmentation only if acne or pigmentation is selected or scores at least 2. It also starts the BHA toner at 0.5–1% and adds a sunscreen note.
5. `validate_concerns` down-weights selections the behaviour contradicts, and applies the server-side aging age-gate. That gate is an allowlist: 28–35 and 35+ only. A skipped or invalid age becomes `unknown` (E-8).
6. Top 3 concerns, keeping only those scoring 2 or more (E-7):
   - Higher score wins.
   - **Ties (Q3):** a concern the user selected, then one linked to a detected state (Dehydrated/Mild Dehydration Tendency → dehydration, Sensitized/Compromised Barrier → sensitivity, Congested → comedones), then the fixed order `CONCERN_TIE_ORDER`: **sensitivity, barrier_damage_acne, dehydration, acne, dryness, pigmentation, comedones, oiliness, dullness, aging, dark_circles**. Safety first: barrier and hydration problems, then active disease, then cosmetic concerns.
   - **D-5:** a Dehydrated state always keeps `dehydration` in the top 3. It displaces the lowest-ranked concern that isn't sensitivity or barrier-damage acne.
7. Phased mode (E-6, D-1): a Sensitized or Compromised Barrier state triggers it (`phased_reason: barrier_state`). A conflicting `ConflictPair` in the top 3 is the backup trigger (`concern_conflict`). `conflict_detected` still means "a pair conflicts".
8. Dullness cause attribution.
9. **Red flag first (E-2, D-2):** a `red_flag` keyword produces `result["red_flag"]` with families, an intro and advice per family. It also forces the basics routine (`_build_basics_routine`: cleanser, moisturiser and SPF; `basics_only: True`). In that case there is no phased mode, timeline, masks, goal roadmap or three-phase plan, and the next goal says to see a dermatologist. The "Book a dermatologist" button shows only if the `book_dermatologist` URL name resolves.
   Otherwise, build the routine: `_build_phased_routine` (3 phases: barrier repair → niacinamide → azelaic acid) or `_build_standard_routine`.
   **Pregnancy (E-3, D-3):** `pregnancy` is the optional quiz step 12 (yes / no / prefer_not; anything else becomes ""). "yes" runs `make_recommendation_pregnancy_safe` in both modes.
   - Every `pregnancy_safe=False` ingredient is swapped through `PREGNANCY_ALTERNATIVES`: salicylic → azelaic, arbutin → azelaic, tranexamic → niacinamide, retinol → peptides. An alternative never goes into a phase below its `phase_min`. The salicylic cleanser becomes a plain cleanser.
   - Text naming an unsafe ingredient (or an alias such as BHA or retinoid) is removed from steps, notes, goal roadmap text and the next goal, and a note lists what was left out.
   - Goals drop unsafe Phase 3 ingredients. `caution` text shows next to ingredients for everyone. The cache key is now `ingredient_db_v2`.
10. Skin story text.
11. Consistency notes.
12. Timeline and next goal.
13. Reasoning trace.

### 7.3 Output keys

`error`, `skin_type`, `skin_states[{state,reason,priority}]`, `skin_story`, `top_concerns`, `scores`, `conflict_detected`, `conflict_pair`, `recommendation{mode, morning/night | phases, avoid, notes, ingredients_used}`, `dullness_causes`, `timeline`, `next_goal`, `issues`, `reasoning`, `plain_text_signals`, `matched_keywords`, `confidence_penalty`, `show_confidence_warning`, `age_group`.

On error: `{error: True, missing_fields, message}`.

### 7.4 Known structural weakness

The engine returns ingredient **labels**, not keys. In standard mode, `ingredients_used` holds `{label, why, time}` items. In phased mode, it holds hard-coded hero strings. `views._ingredient_keys_from_result()` maps labels back to keys by reversing the ingredient table. Verified consequences:
- In phased mode, "Centella Asiatica" and "Panthenol" don't match their labels ("Centella Asiatica (Cica)", "Panthenol (Vitamin B5)"), so they **never get product cards**.
- SPF is in every routine but is never in `used_keys`, so the new `spf` ingredient row **never gets product cards** either.

Fix: E-4.

### 7.5 Multi-value rule (the cause of about half of all past bugs)

`concerns` and `skin_goals` must survive every hop: form → confirm re-post → storage → rebuild. Always use `getlist`, `lists` and `setlist`. **Never** use `dict(QueryDict)`, `.dict()` or `.items()` on form data.

### 7.6 September 2026 content review (local only, in `load_initial_data.py`)

Standing rule: **inform rather than forbid**. The one exception is pregnancy routing.
- **ConflictPairs cut from 4 to 2.** The review dropped (acne, dryness) and (dryness, pigmentation) and kept (acne, sensitivity) and (sensitivity, pigmentation). The stated long-term direction is to trigger phased mode from Sensitized or Compromised Barrier *states* (D-1).
- New `spf` ingredient row.
- New `pregnancy_safe` and `caution` on every ingredient.
- New `red_flag` keyword group (cystic, nodule, pus, bleeding, accutane, isotretinoin, tretinoin, "prescribed by doctor", steroid cream, pregnant, pregnancy, breastfeeding, eczema, psoriasis, rosacea, fungal, ringworm and more). It's seeded but ignored by scoring.
- Bare "spot" and "pore" removed from the keywords. Banglish keywords added: brono, dag, kalo dag, nistej, shukno, telte, jala.
- Avoid lists added for dullness, dark_circles and comedones.
- Safer next-goal and timeline text (dark circles, aging, sensitivity). Lemon juice removed from masks. Patch-test step added.

> ⚠️ `load_initial_data` uses `get_or_create`. It **never updates or deactivates existing rows**. Any database seeded before September still has the old content, including the two dropped conflict pairs (E-1).

---

## 8. Templates and design

There are two deliberate visual languages. **Every UI task must say which one it uses.**

- **Main shell:** `base.html`, `home.html`, `dashboards/`, `accounts/`. Fonts Cormorant Garamond + DM Sans; CSS variables `--cream --sand --stone --ink --muted --accent(gold) --accent2 --white --radius`; pill buttons, rounded cards. Templates `{% extends 'base.html' %}` with blocks `title`, `extra_css`, `content`, `extra_js`.
- **Skin pages:** `skin_profile/skin_form.html`, `confirm.html`, `result.html`. These are standalone documents (no site nav) with Playfair Display + Jost and a rose/cream palette.

All CSS and JS is inline per template, and `app/static/` is empty. Never link to a URL name that doesn't exist yet (it raises `NoReverseMatch`). That's why the Fashion buttons are disabled.

---

## 9. Tests and QA

- **Corpus:** `app/skin/tests/fixtures/engine_corpus.json`, 206 cases: 100 fuzzed, 20 state triggers, 19 concern coverage, 16 adversarial, 12 type boundaries, 10 incomplete, 8 conflict, 8 contradictory, 8 personas, 5 canonical. Each case has `{id, category, intent, input, expected}`.
- **Harness:** `test_engine_corpus.py` (Django `TestCase`). It seeds its own DB with `load_initial_data`, builds a `QueryDict` per case, and asserts only the keys present in `expected`.
- **Triage discipline:** a failure means the engine and the corpus *disagree*. Decide which one is wrong against the intended behaviour, write the reason down, then change one of them. **Never edit an expectation just to make a test pass.**
- **History:** the first run had 149 failures, mostly from the QueryDict bug. After the fix, 17 remained, and those 17 expectations were rewritten to match the engine in June: C-003, C-084, F-094, F-099, F-102, F-104, F-105, F-107, F-110, F-114, F-120, F-140, F-145, F-147, F-179, F-187, F-189. `REPORT.md` argues at least C-003 and C-084 were real defects, not bad predictions. They get re-triaged in T-5.
- **No other tests exist**, for views, auth, persistence, the anonymous claim, product filters or dashboard. That's T-6.

**Launch metrics to build toward**, from the MVP overview:
- questionnaire completion rate (goal: 60% or more)
- day-7 return rate
- affiliate click-through rate
- confirm-screen correction rate (how often users go back and change an answer)
- day-42 outcome (better / same / worse)

---

## 10. Backlog

Every item lists **what**, **where**, **done when**. Items marked 🟨 need an owner decision first (§13); ask before building them.

### Phase 0: Reconcile (no code changes)

- **R-1: Verify this brief.** Compare §2 to the real files, run §3 inside Docker, and record any difference in §2.1. *Done when:* §2.1 reflects the Docker/Postgres run.
- **R-2: Push the local work.**
  1. Create the branch `chore/reconcile-local-work`.
  2. Commit `logic.py`, `models.py`, migration `0003`, `load_initial_data.py` and `skin/tests/`.
  3. Move `REPORT.md` and `test_output.txt` into `docs/archive/`, and add this brief and `CLAUDE.md`.
  4. Make sure `db.sqlite3` and `__pycache__` stay untracked.
  5. Push, open a PR, and merge to `main`.

  *Done when:* GitHub `main` contains the local work.

> **Phase 0 status (9 December 2026):** R-1 ✅ (§2.1). R-2 ✅: merged locally with `--no-ff` and pushed to `main` (`4807392`), as the owner instructed for this session, so no PR. Report: `docs/reports/sprint-0.md`.

### Phase 1: Green build (do first, in this order)

> **Phase 1 status (9 December 2026):** all six items done on branch `sprint-0/green-build` (pushed, not merged), one commit each. Docker and a local CI simulation are green (§2.1). **Still open:** the real GitHub Actions run, which needs a PR from that branch (T-3's "done when").

- **T-1:** ✅ `adc891a`. Delete `app/skin/tests.py`. It's an empty stub that clashes with the `skin/tests/` package. *Done when:* `python manage.py test` discovers and runs the corpus.
- **T-2:** ✅ `8a46ea2`. Fix the 4 × W292 errors. *Done when:* `flake8 .` exits 0.
- **T-3:** 🟡 `5502393`, verified locally; awaiting a PR for the GitHub run. CI: add a `postgres:16` service plus `DB_*` env vars to the `django` job. *Done when:* GitHub Actions is green on a PR.
- **O-4:** ✅ `0b238eb`. Use the same Python in Docker and CI: **3.11** in both (`python:3.11-alpine`). *Done when:* both build and test on 3.11.
- **T-4:** ✅ `a154a72`, **kept** `app/.flake8`. CI would be fine without it (flake8 7 finds the root config from `app/`), but `docker compose` mounts only `./app`, so inside the container flake8 would report about 695 errors. A comment in the file explains this. Delete the duplicate `app/.flake8` and keep the root one, if CI still runs flake8 correctly from `app/`. Otherwise keep it and note why.
- **T-5: Corpus triage.**
  - **C-003:** restore the expectation to `standard`. That was the original intent, and the review removed the (acne, dryness) pair on purpose.
  - **F-099:** update the ranking to `['pigmentation','acne','sensitivity']`. The review removed bare "spot", so "dark spots from old acne" now reads as pigmentation, which is the intended effect.
  - Re-check the other 15 rewritten cases against current content and record a one-line verdict for each in `docs/archive/corpus-triage.md`.
  - **C-084** (dehydration crowded out of the top 3) waits for D-5.

  *Done when:* 206/206 pass with written reasons for every changed expectation.

  ✅ `f82a8e9`: 206/206. C-003 and F-099 changed as prescribed; the other 15 were confirmed, with verdicts in `docs/archive/corpus-triage.md`. That file raises three new questions (Q1 "old acne" keyword, Q2 substring matching, Q3 tie-breaking).

### Phase 2: Engine correctness and safety (the "old bugs")

> **Phase 2 + SA status (9 December 2026, Sprint 1):** E-1 … E-14 and SA-1 … SA-3 are all done on branch `sprint-1/skin-accuracy` (pushed, **not merged**), one commit per item. The corpus grew from 206 to 258 cases, all passing; there are 162 tests after the follow-ups. Report: `docs/reports/sprint-1.md`. Open owner and clinical questions are listed at the end of that report. The dermatologist review sheet is `docs/review/engine_matrix.html` (SA-1).

- **E-1: Content reaches existing databases.** Add a data migration that applies the September review to an existing DB: deactivate the 2 dropped conflict pairs, add `spf`, and update the changed texts and keywords. Also add `load_initial_data --update`, which updates existing rows by key, plus a dry-run summary. *Done when:* a pre-September DB and a fresh DB produce identical engine output.
- **E-2 ✅ decided (D-2, 9 Dec 2026). Red-flag routing.** Wire the `red_flag` keywords. On a match, the result shows a clear "see a doctor" notice and the routine is limited to gentle basics (cleanser, moisturiser, SPF) with no actives. *Done when:* corpus cases cover each red-flag keyword family.
- **E-3 ✅ decided (D-3, 9 Dec 2026). Pregnancy.** Add a questionnaire item (pregnant or breastfeeding: yes / no / prefer not to say). If yes, never recommend `pregnancy_safe=False` ingredients and use the next safe alternative. Show `caution` text next to each ingredient on the result page. Requires E-4. *Done when:* tests prove no unsafe ingredient appears for "yes" in either mode.
- **E-4: Engine exposes ingredient keys.** Each routine (and each phase) returns `ingredient_keys`. SPF counts as `spf`. Product matching uses keys, and `_ingredient_keys_from_result` is deleted. *Done when:* phased mode shows products for Centella and Panthenol, every routine can show SPF products, and the corpus stays green.
- **E-5: Phased hero card per user.** Build "hero ingredients" from the E-4 keys instead of the fixed list. *Done when:* two phased users with different concerns see different heroes where their routines differ.
- **E-6 ✅ decided (D-1, 9 Dec 2026). Phased trigger.** Trigger on a Sensitized or Compromised Barrier state, keep the two sensitivity pairs as a backup, then update the corpus E-category cases.
- **E-7 ✅ decided (D-5 + Q3, 9 Dec 2026). Detected states keep a top-3 slot.** If Dehydrated is detected, `dehydration` must appear in the top 3, or the skin story must stop calling it "most urgent". *Done when:* C-084 passes with the intended expectation.
- **E-8:** Replace the invalid `adult_25_35` default with a real value or an explicit `unknown`. Make sure no age branch silently misfires.
- **E-9 ✅ decided (D-4, 9 Dec 2026). Normal skin type.** Add a Normal branch for genuinely balanced answers (normal wash, normal later, pores not visible, no flaking).
- **E-10:** `routine.build_phase1_routine` puts the *same* dict objects into both the morning and night lists, then renumbers them in place. Copy them first. *Done when:* a test reorders one list without changing the other.
- **E-11:** `masks.py` falls back by a hard-coded mask name. Replace that with a data flag (for example `FaceMask.is_fallback`) or "first `safe_level=all` mask".
- **E-12:** `seed_demo_products` help text names `initial_db_load`; the real command is `load_initial_data`.
- **E-13 ✅ decided (Q1 + Q2, 9 Dec 2026):** free-text keyword matching is a plain substring test (`skin/logic.py`, `extract_plain_text_signals`). "tired" matches `red`, and singular and plural forms ("dark spot" / "dark spots") both count. Switch to word-boundary matching with plural folding, and decide whether phrases like "old acne" / "acne marks" map to pigmentation rather than acne (that part changes clinical content, so it needs healthcare review). *Done when:* corpus cases cover each fix and the existing corpus stays green or each change is triaged in writing.
- **E-14 ✅ decided (Q5, 9 Dec 2026; safety, first engine item of Sprint 1):** three problems in `_build_standard_routine` (`skin/logic.py`):
  (a) the oily-skin cleanser "Gel cleanser with Salicylic Acid 0.5–1%" is plain text outside `used_keys`, so pregnancy filtering (E-3) and product matching can't see it;
  (b) salicylic acid toner and retinol can land in the same night routine (acne + aging, non-beginner);
  (c) the `has_barrier_dmg` → azelaic acid branch is dead code (it sits inside the `else` of `if has_sensitivity or has_barrier_dmg`).
  Needs healthcare review. Pairs naturally with E-4. *Done when:* tests prove (a) is keyed, (b) can't co-occur on one night, and (c) is either reachable or removed with a written reason.

- **E-15 ✅ done (Sprint 2, `f022b37`; decision 6, 9 Dec 2026). Pregnancy in free text.** "pregnant", "pregnancy", "breastfeeding" and "melasma pregnancy" in the free text are no longer red flags: the user gets the full routine with no "see a doctor" block. A match switches on the same pregnancy filter as answering "yes" (even if the question was answered "no" or skipped) and shows one awareness line: "Because you mentioned pregnancy, we chose ingredients generally considered safe in pregnancy. Please check any new product with your doctor." Clinical content: data migration plus `load_initial_data`, `healthcare-reviewer`. *Done when:* corpus cases cover text alone, text against a "no" answer and text with another red flag.

### Phase 3: Data integrity, security and privacy

- **S-1:** Add uniqueness constraints on `UserSkinProfile`: one row per `linked_user` (when not null) and one per `session_key` when `linked_user` is null. Add a migration that merges duplicates first.
- **S-2:** Logout should be POST-only (`require_POST`). Change the `base.html` link to a small form with a CSRF token.
- **S-3:** Registration never runs `AUTH_PASSWORD_VALIDATORS`. Call `validate_password()` in `UserRegistrationForm.clean()`.
- **S-4:** Production settings from the environment: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, secure cookies, HSTS and SSL redirect behind a flag. Move the compose credentials into `.env`. Keep `.env.example` with placeholders only.
- **S-5 ✅ decided (D-6 + decision 3, Sprint 2). Health-data handling.** Free-text skin descriptions are sensitive.
  - Make `on_delete` CASCADE so a deleted account takes its skin data with it.
  - Add a retention job that deletes anonymous profiles older than N days.
  - Add a short privacy notice on the questionnaire.
  - Make sure admins see only what they need.
- **S-6:** Replace `LocMemCache` with a shared cache (Redis, or Django's DB cache) before running more than one worker, so admin edits invalidate every worker.
- **S-7:** Put `MEDIA_ROOT` inside a writable volume in the container. This is a prerequisite for Fashion uploads.
- **S-8: PDPO compliance pack** (Bangladesh Personal Data Protection Ordinance 2025, amended February 2026). Covers the data map, an explicit stored consent for health-related answers (`ConsentRecord`), privacy and terms pages, download-my-data and delete-my-account, the anonymous retention job, and a breach procedure. Research in RS-3. **Deferred by the owner to the lawyer review before market launch.** The three cheap trust items (consent checkbox, "not medical advice" text, delete-my-data) ship in **Sprint 2** as S-10 (decision 3, 9 December 2026).
- **S-9 Age gate (D-7, deferred).** Decide with the lawyer before market launch. PDPO restricts profiling and targeted advertising aimed at children, and the questionnaire currently has a `teen` band.
- **S-10 ✅ done (Sprint 2, `0f6c222`): Trust basics (decision 3).** A consent checkbox on the questionnaire (stored with a version and timestamp), "suggestions, not medical advice" text, and delete-my-data for logged-in users.

### Phase 4: Cleanup and consistency

- **C-1:** Delete orphans: `templates/body_profile/`, `app/body_photos/`, `app/face_photos/`, the unused 20-byte `accounts/logout.html` (it holds a RAR file header, not a template), the unused `drf-spectacular` requirement, and the empty `static/` (or wire it in C-5).
- **C-2:** Rewrite the 2-line `README.md` with setup, commands and a pointer to this brief.
- **C-3:** Move `UserSkinProfile.skin_states` and `top_concerns` into `JSONField`s, with a data migration and updated readers (dashboard).
- **C-4:** Make the result page's "Download PDF" button real, or hide it. Don't leave an alert.
- **C-5:** Move repeated inline CSS and JS into `static/`, with `STATICFILES_DIRS` and WhiteNoise for production.
- **C-6:** Base the `User` admin on `django.contrib.auth.admin.UserAdmin` so password changes work properly.
- **T-6:** Tests beyond the engine: register/login/logout, the anonymous-claim guards, `_persist_skin_profile` (anonymous and logged in), `my_routine` regeneration, `start_routine` and Day-N, product filters (sensitivity, skin type, budget order) and the dashboard's handling of bad data.

### Phase 5: Launch readiness

- **L-1:** Deploy: gunicorn, managed Postgres, WhiteNoise and env config on Railway or Render. Add a health-check URL.
- **L-2:** Measurement for §9: completion events, return visits, an outbound product-click redirect view that logs clicks, a confirm-screen correction flag, and a day-42 outcome check-in (with a `RoutineLog` or `OutcomeCheckin` model).
- **L-3:** Prepare clinical review. Export all clinical content (ingredients, rules, texts) into one review document for a dermatologist.
- **L-4:** Product catalogue: real products for every recommended ingredient at all three BDT tiers. Never fabricate a match.
- **L-5:** Run `production-audit` and a `security-reviewer` pass before going public.

### Phase 6: Fashion pillar (now Sprint 4: see `docs/MASTER_PLAN.md`; the items below are the long-term scope)

- **F-1:** Scaffold a `fashion/` app and wire the Fashion buttons on home and dashboard to real routes.
- **F-2:** Fashion profile: undertone and palette from vein colour, body shape from measurements, style persona (Traditional / Fusion / Western / Minimal / Streetwear / Formal / Bohemian), occasions, budget, gender, age group.
- **F-3:** Virtual closet: a `ClothingItem` model (category incl. traditional/ethnic, colour, pattern, occasion and season as JSON, image, times_worn, favourite) with an upload UI. Needs S-7.
- **F-4:** Outfit combinations from owned items, wardrobe-gap detection, and purchase suggestions (gap + trend + persona) as affiliate cards. Local brands: Aarong, Yellow, Sailor, Cats Eye, Westecs, Daraz.
- **F-5:** An AI advisor using the Claude API with the user's skin and fashion profile in context (`ChatSession`/`ChatMessage`, streaming). This is the premium-tier candidate.
- **Later:** SVG avatar (5 body shapes × 6 skin tones), try-on, trend engine, DRF API for mobile, Bengali UI.

### API

- **API-1 ✅ done (Sprint 2, `b0ef816`; decision 9). Versioned REST API at `/api/v1/`.** DRF with token auth and an OpenAPI schema (drf-spectacular). Endpoints: skin analyze (answers in, full result JSON out), my profile and routine, and the camera measurements endpoint FC-4 uses. The web form keeps server rendering. Every new feature from now on ships with its endpoint. *Done when:* each endpoint has API tests and `security-reviewer` has checked the auth.

### Items defined in `docs/MASTER_PLAN.md`

- **SA-1 … SA-3 ✅ (Sprint 1):** skin accuracy: engine output matrix for the dermatologist (`export_engine_matrix`, output in `docs/review/`), confidence score (§7.1), question upgrades (RS-11, §7.1).
- **FC-1 … FC-5:** camera check. Sprint 2 status:
  - **FC-1 ✅** in-browser capture: three modes, MediaPipe, quality gate, upload fallback, retake.
  - **FC-2 ✅** on-device measurements; only numbers go to `/api/v1/skin/camera/`.
  - **FC-4 ✅** fusion: a camera signal source with lower weights; confirm-screen disagreements lower SA-2 confidence by 15; healthcare-review safety caps.
  - **FC-3 ⏸ built, OFF** behind `FACE_AI_ENABLED` with no client. An owner decision is needed on provider, cost and data terms.
  - **FC-5 📝 plan only** (`docs/research/FC-5-validation-plan.md`).
  - Open: whether camera bands should drive routines before FC-5 (sprint-2 report, question 1).
- ✅ **Done (Sprint 4, `sprint-4/fashion`; see `docs/reports/sprint-4.md`).** **FA-1, FA-2, FA-9 … FA-12:** Fashion v1: scaffold (`94d2ab3`), profile (`fef0680`), Needs Planner (`e640e6c`), Suit Studio (`504ebd1`), shoes guide (`8b316db`), fashion corpus (`c6f1b30`, 88 cases), each with a review follow-up, and a security follow-up (`a530cc4`). Open for the owner: re-verify the Apex search link 🟨; rain day by calendar or a weather check 🟨; women's suits; Bangla digits in prices. FA-3, FA-4 and FA-7 come after the soft launch.
- ✅ **Done (Sprint 5, `sprint-5/doctor`; see `docs/reports/sprint-5.md`).** **RS-13, DR-1 … DR-6:** doctor profiles (`08e54b8`), booking (`503ccc5`), bKash Stage A payment (`13f72d9`), consultation (`3b0fd55`), entry points (`a845b10`), doctor control of the routine (`224d08c`), each with a review follow-up, plus a security follow-up (`4756b91`) and a clinical follow-up (`a9949ca`). Open for the owner: prescriptions (legal) 🟨; how long doctors see health data and retention 🟨; consent wording for doctor access 🟨; doctor-change expiry and a patient reset control 🟨; "prefer not to say" pregnancy and the doctor check (clinician) 🟨; SMS provider (paid) 🟨. DR-3 Stage B (bKash API) is later.
- **TR-1, GR-1 … GR-3:** trend picks, shareable cards, 28-day challenge, occasion planners.
- **P-1** (affiliate redirect with click logging), **L-2/L-4**, **OPS-0 … OPS-4** (OPS-0 prep ✅ in Sprint 2: env settings, WhiteNoise, gunicorn, /healthz, render.yaml; no accounts or deploy yet): deployment to fashionai.bond on Render Singapore.
- **BZ-***: business streams. **RS-***: research tasks. ECC writes each to `docs/research/`, and the owner has Claude review it.

### Sprint 13 items (owner-approved 13 December 2026; run file `docs/plans/run-sprint-13.md`, decisions N-21 and N-22 in §13)
- ✅ **Done (Sprint 13, `sprint-13/scan-and-suggestions`, PR #14 merged 13 Dec 2026; see `docs/reports/sprint-13.md`):** BIZ-1, SC-1, SC-2, SC-3 and the small items, each with its review applied (healthcare, Django, security, privacy). Open for the owner: the safest readings in the report (shop hosts, pregnancy flag, API `for_baby` null, the 5 children's sunscreens); for the dermatologist: "kids" under the under-3 rules, retinyl esters as retinol, slot-aware clashes.
- **BIZ-1 (N-21):** checked products under each routine step and goal (`skin/suggestions.py`, invariant R3), admin hide, click-out counts on staff metrics.
- **SC-1:** one answer card for a product checked by search or paste: right for me, why, what to watch for, My Shelf overlap, up to 3 cheaper fits.
- **SC-2:** label scan read in the browser (Tesseract.js, English, self-hosted at build), the photo never leaves the device; "Edit text"; fewer than 5 known ingredients → a steadier-photo note; result is the SC-1 card.
- **SC-3 (N-22):** baby products by category or name/label words, "Checking for: me / a baby", the owner's avoid list as "(your own list)".
- **Small items:** the planner's stray msgid; T6 (R-100 property test deadline).
- **Sprint 14 (not built):** front-of-pack scan; result page as cards, goals at the end of the quiz, budget control; forms; Bangla fixes; camera page fixes; style feed (N-23); DF-3; clinical M2; shelf API.

### Sprint 12 items (owner-approved 12 December 2026; run file `docs/plans/run-sprint-12.md`, decisions N-19a … N-19c and N-20 in §13)
- ✅ **Done (Sprint 12, `sprint-12/decisions-and-shelf`, 13 Dec 2026; see `docs/reports/sprint-12.md`):** IC-13, OD-2, OD-3, QA-3, SEC-1, F1 + F2 (owner choices D1–D4), with security, Django and healthcare reviews applied and the phone e2e. **Not built:** DF-3 (Sprint 13). Open for the owner: the avoid list on a children's catalogue product; for the dermatologist: package sections 8 to 10.
- **IC-13:** ingredient entries for retinal, adapalene, ketoconazole, permethrin and coal tar, and plain "Arbutin" (beta-arbutin) apart from alpha-arbutin, with the IC-11 part B texts; retinal and adapalene keep every retinoid safety behaviour (N-19c).
- **OD-2:** a medicine brand pasted alone (the whole paste, minus strengths and form words, is exactly one brand) shows the medicine it contains, with its pregnancy note; inside a longer list brand names never match (N-19a, N-18c).
- **OD-3:** `BannedProduct` links to the substance its notice names; a BSTI-named mercury product reads "Not suggested" (N-19b); other BSTI-named products stay "Caution". Follow-up (13 Dec 2026): each 13 July 2022 row's reason names only what its notice names (mercury for all 17, hydroquinone for Aneeza Gold Whitening Cream and Gold Whitening Cream only; migration skin 0053).
- **QA-3:** property tests for B5, B7, R-76, R-93, R-100; a cheaper e2e per-class clean-up (TRUNCATE instead of flush), before/after times.
- **SEC-1:** the consent API stamps consent only for the current text version (else 400 with the current version); one shared helper so no export, staff page or query shows a group under 30 (N-7), with a design note. Built 13 Dec 2026: `consent_version` checked by `api.views.consent_version_refusal` (analyze with a signed-in save; me/profile/consent/), `skin.anonymise.group_counts` (one field at a time, no group under 30), a table shows nothing when 1 to 29 would be left out; the anonymised-results admin page shows counts only; `docs/design/anonymised-rows.md`; security review done. No new consent version.
- **F1 + F2:** My Shelf (signed-in), clash check with rules as data (PROVISIONAL), profile points, suggested order, share my routine (off by default, revocable, no profile data), my avoid list, reactions and a patch-test tracker; new consent version; deleted with "Delete my data", no anonymised copy.
- **DF-3 (if time):** an optional district on the profile and booking (64 districts, English and Bangla), never in the quiz, not in the anonymised copy.

### Sprint 11 items (owner-approved 12 December 2026; run file `docs/plans/run-sprint-11.md`, decisions N-17, N-18a … N-18e in §13)
- ✅ **Done (Sprint 11, `sprint-11/speed-proof-data`; see `docs/reports/sprint-11.md`):** SP-1, OD-1, QA-1, QA-2, IC-12, IC-11, LOW, with healthcare, security and django reviews applied (migrations skin 0046 … 0050). **Left out whole (Sprint 12):** F1+F2 and DF-3. Open for the owner: N-19a, N-19b, N-19c in §13; for the dermatologist: `docs/review/dermatologist-package.md` sections 5 to 7.
- **SP-1:** a fast test suite: e2e loads seed data once per class (not per test), Django tests with `--parallel` locally and in CI, `--keepdb` locally; before/after times in the report.
- **OD-1:** the PR #11 decisions: (b) `SafetySubstance.not_suggested`, mercury reads "Not suggested" (N-18b); (c) pasted lists scanned by generic name only, for every prescription-medicine brand (N-18c); (d) dashboard consent "is not linked to me", new consent version (N-18d); the FA-13 "older research estimate" label; `DJANGO_SECRET_KEY_FALLBACKS` in `render.yaml`.
- **QA-1:** `docs/review/bug-ledger.md`: every fixed bug with its root-cause class and a property test (`hypothesis`, `dev` and `ci` profiles).
- **QA-2:** `docs/design/invariants.md`: the implicit invariants, each proved (exhaustive), checked symbolically (CrossHair, bounded), tested (Hypothesis) or with a counterexample (a bug, fixed tests first).
- **IC-12:** personal-care data batch 2 (574 products) per `docs/data/incoming/IC-12-spec.md`, with the N-15 wording for the medicated and talc notes.
- **IC-11:** both sides for the common actives (N-16): what it may do, what to know, the pregnancy point where a source states one, sources checked on their own pages.
- **F1 + F2 (if time):** My Shelf with the clash check (rules as data, PROVISIONAL), my avoid list and reactions; new consent version; deleted with "Delete my data", no anonymised copy.
- **DF-3 (if time):** an optional district on the profile and booking (64 districts, English and Bangla), never in the quiz, not in the anonymised copy.
- **LOW:** PR #10 low items (similarity filter vs the GIN index, the unused `IngredientAlias.norm` index, pasted lists vs BSTI-named products).

### Sprint 10 items (owner-approved 12 December 2026; run file `docs/plans/run-sprint-10.md`, decisions D1, D2, N-15, N-16, N-17 in §13)
- ✅ **Done (Sprint 10, `sprint-10/data-and-checker`, PR #11; see `docs/reports/sprint-10.md`).** All items below, with healthcare, security and django reviews applied. Open for the owner and the dermatologist: the lists in the report.
- **IC-8:** product data refresh (1,005 products); categories become data (`ProductCategory`, decision D1): face skincare gets the personal verdict, other groups (baby, hair, lip, makeup) the safety check plus their own rules (under-3 rules for baby products); bugs B6, B7, W1; children's-product safety rules (parabens, salicylic acid, IPBC).
- ✅ **IC-8c:** awareness, not alarm (decisions N-15, N-16, `docs/plans/run-sprint-10-addendum.md`): the checker informs and never blocks; calm labels ("Caution", "Caution: medicine", "Good to know", "Nothing flagged"; "Ask a doctor first" / "Use with care" for `not_for_you`), no commands, "banned" only with where and since, no red; engine keys unchanged; migration skin 0039; texts listed in `docs/reports/sprint-10.md`.
- **IC-8b:** the checker's usage count is saved (`ic_check`, `ic_search` events, on `/staff/metrics/`); a signed-in checker page is `no-store`.
- **IC-9:** "Is this cream a steroid?": Bangladeshi topical steroid and steroid-combination medicines (sourced brand names only), and a 3-question ring-rash red-flag check that points to a doctor.
- **IC-10:** sunscreen coach: how much to apply (cited), cost per day of correct use, a list of sunscreens by cost per day, tips.
- **DF-1:** each camera scan's numbers are saved (never a photo), with a new consent version.
- **DF-2:** "My skin progress": a trend per signal over scans of the same measurement version.
- **DF-4:** a separate, unticked marketing opt-in (decision N-7); no sending yet.
- **FA-13:** fashion prices (64 rows) and shops (26 rows) imported and shown in the Needs Planner and Suit Studio (decision N-9).

### Sprint 9 items (owner-approved 11 December 2026; run file `docs/plans/run-sprint-9.md`, decisions in §13)
- ✅ **Done (Sprint 9, `sprint-9/ingredient-checker`; see `docs/reports/sprint-9.md`).** IC-0a `decbd77`, IC-0b `14e9e29`, IC-1 … IC-4 `b5b2adf` (one commit) + review `8417bf1`, IC-5 `8d79cb1`, addendum `0ec665b` + healthcare review 2 `3727b6c`, IC-6 `a42594b`, IC-7 `ffbdffd`, review follow-up `6ce8d95`. Open for the owner and the dermatologist: fragrance salicylates in the pregnancy family; crude Peru balsam; BSTI generic names; a CosIng check of Annex numbers and dates; 515 unknown names; Bangla drafts to review.
Branch `sprint-9/ingredient-checker`, cut from `main` after PR #9 was merged. The ingredient checker by product name (no barcodes).
- **IC-0a:** research `docs/research/RS-20-ingredient-checkers.md` (global apps, their criticism, the Bangladesh context, fair wording) and the design note `docs/design/ingredient-checker.md` (data model, matching, verdict rules, < 50 ms per product).
- **IC-0b:** anonymised results keep the **month**, not the day (data migration for existing rows).
- **IC-1:** ingredient knowledge (~800 common INCI names, CosIng cited): functions, synonyms (incl. Bangla/Banglish), plain English + Bangla text, sourced flags (pregnancy with the code floor, reactive-skin irritant, EU fragrance allergen, exfoliant). No comedogenic ratings. Extends the existing `Ingredient` model.
- **IC-2:** safety lists with source and date: banned (EU prohibited, mercury), restricted / medicine-only (shared with the S8-6 prescription list), BSTI-banned products by name.
- **IC-3:** label parser and matcher (pure functions, fuzzy with a threshold, unknown words listed, cached product profile).
- **IC-4:** one verdict engine (safety levels for everyone, a personal verdict for profile owners) replacing the Sprint 6 trends verdict; corpus of 100+ cases.
- **IC-5:** catalogue `Product` extended (aliases, ordered ingredients with raw text, source, confidence, BD version, date); `import_products docs/data/*.csv` with validation, dedupe, `docs/review/unknown-ingredients.md` and the no-ingredient-list flag.
- **IC-6:** fuzzy product search (Postgres trigram, Bangla + Banglish), "paste the list" fallback, "suggest this product" admin queue.
- **IC-7:** search, product and paste pages plus `/api/v1/`, English + Bangla, the "label only" note, phone e2e.

### Sprint 8 items (owner-approved 11 December 2026; run file `docs/plans/run-sprint-8.md`, decisions in §13)
Branch `sprint-8/prelaunch`, cut from `main` after PRs #4–#8 were merged.
- ✅ **S8-1:** pre-load the camera files on the start page after render (respect Save-Data); measure first-start time.
- ✅ **S8-2:** account created only at booking, inside the booking flow; quiz and results stay anonymous.
- ✅ **S8-3:** admin on a secret URL (`DJANGO_ADMIN_URL`); no registration enumeration.
- ✅ **S8-4:** `DJANGO_ALLOW_DEMO=1` required in addition to staging for demo data.
- ✅ **S8-5:** Google Meet links only (`https://meet.google.com/...`); no generated Jitsi default.
- ✅ **S8-6:** prescriptions for BMDC-verified doctors only, labelled and logged; the engine never suggests a prescription-only medicine.
- ✅ **S8-7:** anonymise instead of delete (purge and delete-my-data), plus the consent wording.
- ✅ **S8-8:** doctor changes expire at 6 months with a "Time for a check-up" prompt; "prefer not to say" counts as "no" for pregnancy.
- ✅ **S8-9:** red-flag keywords (changing mole, bleeding mole, non-healing sore) in English, Bangla and Banglish.
- ✅ **S8-10:** fashion fixes: rain advice by calendar season, Bangla digits in prices, Apex link re-check.
- ✅ **S8-11:** clinical open questions decided (safe option, cited), `docs/review/clinical-decisions.md`, `docs/review/dermatologist-package.md`.
- ✅ **S8-12:** `NUM_PROXIES=1` on Render until Cloudflare; document pinning `MEDIAPIPE_MODEL_SHA256`.

### Sprint 7 items (owner-approved 10 December 2026; run file `docs/plans/run-sprint-7.md`, plan `docs/plans/sprint-7.md`)
✅ = done in Sprint 7 (branch `sprint-7/hardening`, PR #8, not merged; report `docs/reports/sprint-7.md`). Open: the owner questions in the report (camera budget, unfixed MEDIUMs, a `DJANGO_ALLOW_DEMO` switch, the `doctor_reminders` cron, Bangla review, a palette pass).
- ✅ **HD-1:** Playwright e2e on a phone and desktop, English and Bangla, all main flows; CI job `e2e`.
- ✅ **HD-2:** WCAG 2.1 AA: axe enforced, contrast, focus, skip link, 44 px targets, phone nav bug (Sprint 1) fixed.
- ✅ **HD-3:** load test, Lighthouse and Fast 4G numbers; Brotli, parallel model download, quiz layout shift fixed.
- ✅ **HD-4:** security pass; every HIGH fixed, MEDIUMs listed.
- ✅ **HD-5:** friendly error pages, JSON API errors with codes, offline page, slow-network states on the camera and booking.
- ✅ **HD-6:** `seed_demo` (staging only) and `docs/DEMO_SCRIPT.md`.
- ✅ **HD-7:** admin "Your weekly jobs", filters and actions; `docs/OWNER_GUIDE.md`.
- ✅ **HD-8:** bug bash; zero known CRITICAL or HIGH.

### Sprint 6 items (owner-approved 10 December 2026; run file `docs/plans/run-sprint-6.md`, plan `docs/plans/sprint-6.md`)
Everything that needs an owner account is built switched off, turned on later by an env variable or an admin entry.
✅ = done in Sprint 6 (branch `sprint-6/growth`, not merged; report `docs/reports/sprint-6.md`). Open: the real catalogue (RS-1), the clinician decisions in the report, and the launch checklist boxes.
- ✅ **SG-1 (decision 5):** skin goals move from the quiz to the result page ("Set your goals"). Saved answers keep working.
- ✅ **L-4 + P-1 (decision 8):** catalogue structure only: `Product` (shop, URL, BDT price, several ingredient keys, its own `pregnancy_safe`, skin types, active, demo flag), admin, CSV import with validation, matching on all keys (pregnant users see safe products only), the logged redirect `/go/<id>/` with an affiliate tag from admin or env. Demo products never show when DEBUG is off.
- ✅ **TR-1:** Trend Picks curated in admin with fit-conditions, shown only when they fit; "Is this viral product right for me?" (pick an item or paste an ingredient list) gives Good fit / Use with care / Not for you with reasons. healthcare-reviewer.
- ✅ **GR-1:** shareable PNG cards (Skin Type, Suit design, Season Capsule), 1200×630 and 1080×1080, English and Bangla (vendored OFL font), referral code; only the fields the user ticks; never pregnancy, red flags or doctor data.
- ✅ **GR-2:** 28-Day Glow Challenge: streak, check-ins on days 7, 14 and 28, dermatologist entry point when not improving, optional before/after photo with its own consent, removed by delete-my-data.
- ✅ **GR-3:** occasion landing pages (Eid look, wedding guest, winter capsule), sitemap, robots, hreflang, Open Graph, schema.org; the owner's SEO rules.
- ✅ **GR-4:** "Sign in with Google" with django-allauth, configured from env only; hidden until configured.
- ✅ **L-2:** privacy-safe aggregate events and a staff-only metrics page.
- ✅ **LC-1:** `docs/LAUNCH_CHECKLIST.md` and a clean `check --deploy` with production values.

### Sprint 3 items (owner-approved 9 December 2026; run file `docs/plans/run-sprints-3-5.md`)

- ✅ **Done (Sprint 3, `e38f6f9`).** **E-16 (decision 3): no salicylic acid cleanser on reactive skin.** When `reaction` is `redness` or `burning`, the oily-skin salicylic acid cleanser becomes a gentle non-active cleanser. It stays allowed for `slight`. A doctor can add it back (DR-6). Healthcare-reviewer; corpus triage in writing. *Done when:* corpus cases cover both reactions, `slight`, and pregnancy combined.
- ✅ **Done (Sprint 3, `1f46272`).** **CAM-1 (decisions 1 and 2): camera cautious-only.** The camera may make a routine gentler and drives the "Keep or change?" prompts, but on its own it never adds an active ingredient or raises a score that adds one. No shine in camera mode asks the `after_hours` question instead of assuming normal. Every quiz question gets a **"Not sure"** option that counts as skipped (lower confidence, suggests the camera). Privacy-safe, aggregate-only step drop-off counts. *Done when:* corpus cases prove the camera alone adds no active.
- ✅ **Done (Sprint 3, `0d01eaf`).** **S-11 (decision 5): legacy profiles without consent** ask for consent on the next visit and aren't used until then; they follow the normal 90-day purge.
- ✅ **Done (Sprint 3, `0d01eaf`).** **S-12 (decision 8): anonymous web results** are rate-limited per IP; the privacy text says anonymous results are kept for 90 days.
- ✅ **Done (Sprint 3, `e0ad0cc`).** **OPS-1 (decision 9):** Render's `RENDER_EXTERNAL_HOSTNAME` goes into `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` automatically; an HSTS flag with a short max-age option; API docs on staging only.
- ✅ **Done (Sprint 3, `5c51525`, `ee380ab`, `277ca5f`).** **ARC-1, ARC-2, ARC-3 (decisions 10 and 11):** see `docs/ARCHITECTURE.md` (work-items table, §2–§4, §8–§9). Shared cache with content-version invalidation; gunicorn config, indexes, query budgets, request timing, Sentry via `SENTRY_DSN` only, outbound-call helper, `Idempotency-Key`; inline CSS/JS to static (C-5), PWA, self-hosted MediaPipe loaded on demand, CSP. No paid services.
- ✅ **Done (Sprint 3, `71bdf69`; fake provider only).** **AI-0 (decision 12):** the provider-agnostic `ai/` app (ARCHITECTURE.md §5) with the fake provider only. FC-3 moves onto it. No real provider, no keys.
- ✅ **Done (Sprint 3, `af18b5b`, `9570173`; all Bangla PROVISIONAL until a native review).** **I18N-1, I18N-2 (decision 4):** English / বাংলা per ARCHITECTURE.md §7. Full Bangla for the questionnaire, results, routines and notes; Bangla and Banglish keywords including the pregnancy words (গর্ভবতী, gorbhoboti, pregnent, expecting, breast feeding, breastfeed, trying to conceive). Drafts go to `docs/review/bangla-review.md` for the owner; clinical strings also to healthcare-reviewer. English fallback, never empty.
- ✅ **Done (Sprint 3, `f244b46`; AI pre-review only, the doctor's verdict is still open).** **SA-1b (decisions 13 and 15):** regenerate `docs/review/engine_matrix.*` and add an `ai_prereview` column (OK or CHECK plus a one-line reason) filled by healthcare-reviewer. `doctors_verdict` is never touched; a human dermatologist's sign-off is still required before public launch.

---

## 11. Order of work

```
Phase 0  R-1 → R-2
Phase 1  T-1 → T-2 → T-3 → O-4 → T-4 → T-5            (green build first, always)
Phase 2  E-1 → E-4 → E-5 → E-8 → E-10 → E-11 → E-12
         then the 🟨 items once decided: E-6, E-7, E-9, E-2, E-3
Phase 3  S-1 → S-2 → S-3 → S-4 → S-5 → S-6 → S-7 → S-8 → S-9
Phase 4  T-6 → C-1 → C-2 → C-3 → C-6 → C-4 → C-5
Phase 5  L-1 … L-5
Phase 6  F-1 … F-5  (only after launch metrics exist)
```

**This phase order is superseded by the sprint order in `docs/MASTER_PLAN.md` §3.** D-1 … D-6 and Q1 … Q6 were decided on 9 December 2026 (§13); D-7 and D-8 are deferred to the lawyer.

---

## 12. Rules for the agent

**Workflow (ECC):**
1. **Plan:** run `/ecc:plan <ID>` and wait for the owner's confirmation before changing anything.
2. **Bugs:** use `/ecc:orch-fix-defect`. Reproduce the bug as a failing test, fix it to green, review, then make a gated commit.
3. **New features:** use `/ecc:orch-add-feature`, or `/ecc:feature-dev` for smaller ones.
4. **Review before every commit:**
   - always `/ecc:code-review`;
   - the `django-reviewer` agent for models, views, migrations and settings;
   - the `security-reviewer` agent for auth, forms, settings and anything handling user input;
   - the **`healthcare-reviewer` agent for any change to clinical content, engine rules or what the user is told to put on their skin.**
5. **Tests:** use the `tdd-guide` agent for new behaviour and `/ecc:test-coverage` to find gaps.
6. **Skills to lean on:** `django-patterns`, `django-tdd`, `django-security`, `database-migrations`, `docker-patterns`, `deployment-patterns`, `healthcare-cdss-patterns`, `healthcare-phi-compliance`, `production-audit`.
7. **Sessions:** finish with `/ecc:save-session`, start the next with `/ecc:resume-session`, and keep §2 and §10 current.
8. **Not for this project:**
   - `/ecc:security-scan` and `/ecc:quality-gate` (they audit agent config and a formatter, not this app);
   - ruff, black or mypy reformatting (the project standard is flake8, max line length 150).

**Engineering rules:**
- **Verify first.** Read the real code before writing. Older docs have been wrong before.
- **One item, one branch, one PR.** Branch names look like `fix/E-4-ingredient-keys` or `chore/T-1-test-discovery`. Commit messages follow the existing style, `area: summary` (for example `skin: expose ingredient keys from engine`).
- **Never break the layering in §4.** No ORM in `logic.py`, `routine.py`, `goals.py` or `masks.py`.
- **Follow the multi-value rule in §7.5** on every hop.
- **Corpus discipline (§9):** never edit an expectation without a written reason.
- **Model changes:** every one gets a migration. Any content change ships as a **data migration** plus a matching `load_initial_data` update (see E-1), never as a seed edit alone.
- **Products:** never fabricate a product match. No match means no card.
- **Templates:** never `{% url %}` a route that doesn't exist. State which design language a template uses (§8).
- **Before calling anything done, run:** `flake8 .`, `python manage.py check`, `python manage.py makemigrations --check`, and the full test suite.
- **Ask, don't assume,** on every 🟨 item and on anything that changes what a user is told about their skin.

**Clinical-safety rules (health-adjacent product):**
- No diagnosis language. The engine "suggests" and "explains", it doesn't "diagnose".
- Inform rather than forbid. The exception is pregnancy, which routes away from unsafe ingredients (E-3).
- When in doubt, send the user to a doctor (E-2).
- Clinical content changes go to the `healthcare-reviewer` agent, and they're listed for the dermatologist review (L-3).

---

## 13. Decisions the owner must make

The owner approved every recommendation below on **9 December 2026** (copied from `docs/archive/sprint-1-decisions.md` at the start of Sprint 1). Each answer is dated.

### Brief decisions D-1 … D-8

| ID | Question | Decision (date) | Item | Notes for the implementer |
|---|---|---|---|---|
| **D-1** | What triggers phased mode? | **Decided 9 Dec 2026:** phased mode triggers on a **Sensitized or Compromised Barrier** state. The two remaining sensitivity concern pairs stay as a backup trigger. | E-6 | Update the corpus E-category cases. Triage each changed expectation in writing. |
| **D-2** | What happens on a red-flag keyword? | **Decided 9 Dec 2026:** a "see a dermatologist" banner, and the routine is limited to cleanser, moisturiser and SPF (no actives). The banner carries a **Book a dermatologist** button. | E-2 | The doctor route arrives in Sprint 4. Until then, render the button only if its URL name resolves; the banner text is enough without it. Never `{% url %}` a missing route. Add corpus cases for every red-flag keyword family. |
| **D-3** | Ask about pregnancy and breastfeeding? | **Decided 9 Dec 2026:** optional question, answered yes / no / prefer not to say. **Yes** removes every `pregnancy_safe=False` ingredient and uses the next safe alternative. "Prefer not to say" doesn't filter. The `caution` text shows next to each ingredient for everyone. | E-3 (needs E-4 and E-14a) | Tests prove that no unsafe ingredient, including the salicylic acid cleanser, appears for "yes" in standard or phased mode. |
| **D-4** | Add a "Normal" skin type? | **Decided 9 Dec 2026:** add **Normal** for fully balanced answers: normal after washing, normal later, pores not visible, no flaking. | E-9 | Update the masks and copy that mention Normal. Add corpus cases. |
| **D-5** | Should a detected state guarantee its concern a top-3 slot? | **Decided 9 Dec 2026:** a detected state guarantees its concern a top-3 slot. **Dehydrated always keeps `dehydration` in the top 3.** | E-7 | Fixes C-084, F-105 and F-179. Triage each in writing. |
| **D-6** | Health-data policy? | **Decided 9 Dec 2026:** delete-my-data for logged-in users; a consent checkbox stored with version and timestamp; CASCADE on account delete; anonymous profiles auto-deleted after 90 days. | S-5, S-10 | Moved into **Sprint 2** by decision 3 (Sprint 2 decisions below), before the staging link is shared publicly. |
| **D-7** | Minimum age? | **Deferred by the owner (9 December 2026)** to the lawyer review before market launch. | S-9 | |
| **D-8** | Hosting region? | **Render Singapore** for staging and soft launch. The lawyer confirms data residency before market launch (RS-3). | OPS-0 | |

### Sprint 0 questions Q1 … Q6

| ID | Decision (date) | Item |
|---|---|---|
| **Q1** | **Decided 9 Dec 2026:** "old acne", "acne marks", "acne scars" (singular and plural) count as **pigmentation**, not active acne. This is clinical content: write it as a data migration plus a `load_initial_data` update, reviewed by `healthcare-reviewer`. The reviewer also decides whether text about pitted or textured scars ("holes", "dents", "pits") adds a note that topical routines won't fix them and a dermatologist can. | E-13 |
| **Q2** | **Decided 9 Dec 2026:** whole-word matching with plural folding for free text ("tired" must not match `red`). It's in Sprint 1. | E-13 |
| **Q3** | **Decided 9 Dec 2026:** tie-break when concern scores are equal: concerns the user selected come first, then concerns linked to a detected state, then a fixed order. Write the fixed order in code and in brief §7. | E-7 |
| **Q4** | **Decided 9 Dec 2026:** add `makemigrations --check` to CI. | CI chore |
| **Q5** | **Decided 9 Dec 2026:** E-14 (the three routine safety bugs) is the first engine item in Sprint 1. | E-14 |
| **Q6** | **Decided 9 Dec 2026:** SA-3 uses RS-11's dark-mark tendency question instead of the Fitzpatrick skin-type question, and implements the RS-11 questionnaire as written: new fields `mark_tendency` and `pregnancy`, age `unknown`, `sleep` dropped. Update the SA-3 text in `docs/MASTER_PLAN.md` §3 to match. | SA-3 |

---

### Sprint 2 decisions 1 … 9 (owner-approved, 9 December 2026)

The owner's answers to the open questions from the Sprint 1 review, copied from `docs/archive/sprint-2-decisions.md` at the start of Sprint 2.

| # | Question | Decision (9 Dec 2026) | Where it lands |
|---|---|---|---|
| 1 | Age limit on the `anti_aging` skin goal (E-8 open item) | **No age limit.** Allowed for every age, including teens. | No code change. Record only. |
| 2 | Red-flag marker on the dashboard | **Yes, in Sprint 4.** A dashboard badge ("We suggested seeing a dermatologist") with a Book button. | MASTER_PLAN DR-5 (entry points) |
| 3 | Storing pregnancy and red-flag answers in `raw_input` | **Keep them.** `my_routine` rebuilds the routine from them, and dropping pregnancy would bring retinol back. Protect them with D-6: a consent checkbox, delete-my-data, CASCADE on account delete, and anonymous profiles auto-deleted after 90 days. **Build these before the staging link is shared publicly.** | S-5 + S-10, moved into Sprint 2 |
| 4 | Confidence score weights (SA-2) | **Keep** −10 per skipped answer and −15 per contradiction, with high ≥ 80 and low < 60. Re-tune with camera data. Camera disagreement becomes a confidence input in FC-4. | FC-4 |
| 5 | RS-11 extras | `questionnaire_version`: done in FU-5. Move skin goals to the result page: **yes, in Sprint 5.** Sleep follow-up question: **no.** | MASTER_PLAN Sprint 5 |
| 6 | Pregnancy mentioned in free text ("pregnant", "pregnancy", "breastfeeding", "melasma pregnancy") | **Treat her as a normal user. Not a red flag:** full routine, no "see a doctor" block. Quietly swap the 4 unsafe ingredients (the same filter as answering "yes" to the pregnancy question) and show **one simple awareness line**. This applies to the typed text and to the question alike. Typed text switches the filter on even if the question was answered "no" or skipped. | New item E-15 (clinical content: data migration + `load_initial_data`, healthcare-reviewer) |
| 7 | Doctor control (owner's idea) | **The doctor can add, change or remove any product or step in a patient's routine.** The patient sees "changed by Dr. X", and every change is logged. For pregnant patients, the doctor's view lists the ingredients to confirm. A doctor's change overrides the engine. | New item DR-6 in MASTER_PLAN Sprint 4 |
| 8 | Products with a secondary unsafe ingredient (from the pregnancy review) | Each product gets its own `pregnancy_safe` flag. Pregnant users only see products marked safe. | L-4 / P-1, real catalogue, Sprint 5 |
| 9 | One backend for web, Android and later B2B (owner's idea) | **API-first from now on.** A versioned REST API at `/api/v1/` (DRF, token auth, OpenAPI schema via drf-spectacular, which stays) serves the web app and the Android app from the same engine. Every new feature ships with its API endpoint. The web pages keep server rendering for now. Android: first a Play Store app that wraps the mobile web app (a Trusted Web Activity, so the camera code is shared), built and installed on the owner's phone over USB by ECC once staging has HTTPS. A native app on `/api/v1/` comes later if needed. The B2B API reuses the same engine with API keys and rate limits. | API-1 in Sprint 2 (before FC-4); AND-1 at the start of Sprint 3 |

Awareness line for decision 6 (keep it this short): "Because you mentioned pregnancy, we chose ingredients generally considered safe in pregnancy. Please check any new product with your doctor."


### Sprint 3 decisions 1 … 15 (owner-approved, 9 December 2026)

The owner's answers to the 15 open questions in `docs/reports/sprint-2.md`, copied from `docs/archive/sprint-3-decisions.md` at the start of Sprint 3. The system-design decisions (caching, latency, memory, the AI layer, languages) are in `docs/ARCHITECTURE.md`, which wins on system design; this brief still wins on working rules.

| # | Question | Decision | Item |
|---|---|---|---|
| 1 | Camera readings before validation (FC-5) | **Cautious only.** The camera shows its readings and drives the "Keep or change?" prompts, so the user's confirmed answer counts. Redness may make a routine gentler. The camera alone never adds an active ingredient or raises a concern score that adds one. **Owner's note:** more questions put people off, and they guess when they don't know. So every quiz question gets a **"Not sure"** option, which counts as skipped (lower confidence, suggests the camera) instead of a forced guess. Measure step drop-off. The camera becomes the primary path once beta testing shows it works. | CAM-1 |
| 2 | Camera shine stand-in, dry skin | Keep the `oily_tzone` cap and the −15 penalty. **When the photo shows no shine, ask the "after a few hours" question** instead of assuming normal (a camera can't see dryness). This is the only extra question, and only when needed. | CAM-1 |
| 3 | Salicylic acid cleanser on reactive skin | **Block it** for reaction "Often, with redness" and "Very easily; many products burn". Exfoliating acids are a known irritant for reactive skin, and gentle non-active cleansers are the standard advice. It stays allowed for "Sometimes, mildly". A doctor can add it back (DR-6). Corpus triage in writing, healthcare-reviewer. | E-16 |
| 4 | Pregnancy synonyms, and Bangla | **Full Bangla support.** A language switch (English / বাংলা). When Bangla is chosen, every question, answer option, result, routine and note is in Bangla, and free text in Bangla (and Banglish) is understood. Pregnancy words: গর্ভবতী, gorbhoboti, pregnent (misspelling), expecting, breast feeding, breastfeed, trying to conceive. Translations are drafted, then reviewed by the owner (clinical text also by healthcare-reviewer). | I18N-1, I18N-2 |
| 5 | Profiles saved before consent existed | Ask for consent on the user's next visit. Until they agree, the old answers are not used, and they follow the normal 90-day purge. | S-11 |
| 6 | Purge schedule | Purge on start while on the free plan. Add the daily job when moving to a paid plan. | (none) |
| 7 | Claiming an earlier anonymous result at login on a shared phone | **Keep the current silent claim.** Owner: almost everyone has a personal phone, and accounts for everyone are the direction. Later growth item: "Sign in with Google" to make accounts effortless. | MASTER_PLAN growth sprint |
| 8 | Anonymous web results | Keep storing them (purged after 90 days) and **rate-limit them per IP**. The privacy text says anonymous results are kept for 90 days. | S-12 |
| 9 | HSTS, proxies, API docs | SSL redirect on. HSTS on (short max-age first) once HTTPS is confirmed on staging. API docs on staging only. NUM_PROXIES per ARCHITECTURE.md (Cloudflare later). | OPS-1 |
| 10 | Tokens, Redis, performance | Follow `docs/ARCHITECTURE.md`: shared cache (Redis when available, database cache otherwise) with content-version invalidation, gunicorn tuning, query budgets, indexes, request timing, background jobs for slow work. Expiring tokens come with the native app or the B2B API. | ARC-1 … ARC-3 |
| 11 | Self-host MediaPipe | **Yes.** Pinned files under `/static/vendor/mediapipe/`, loaded only after a camera mode is chosen, cached by the service worker, plus a CSP. | ARC-3 |
| 12 | AI provider and costs | **No AI spending now.** Build a **provider-agnostic AI layer** (any provider, rules per task, budgets, logs, kill switch) with a fake provider only. Real providers and keys get added last. AI never writes clinical content or routines directly: it proposes, the rules decide, and a human approves content. The design is in ARCHITECTURE.md §5. | AI-0 |
| 13 | Dermatologist review | The owner is looking for a dermatologist. Meanwhile, the healthcare-reviewer agent does an **AI pre-review** of the review sheet into a separate `ai_prereview` column. It **never** fills `doctors_verdict`. A human dermatologist's sign-off is still required before public launch; the pre-review only shortens their work. | SA-1b |
| 14 | Old committed images (`app/face_photos/`, `app/body_photos/`) | They are not people (both are the same downloaded desktop wallpaper). **Delete both folders** and git-ignore them. | C-1 (part) |
| 15 | Review sheet out of date | Regenerate it after this sprint's engine changes. | SA-1b |

### Sprint 8 decisions 1 … 13 (owner-approved, 11 December 2026)

The owner's answers to `docs/reports/runs-3-7-summary.md`, given in chat with Claude on 11 December 2026 (17:39 Dhaka) and copied from `docs/plans/run-sprint-8.md`.

| # | Topic | Decision | Item |
|---|---|---|---|
| 1 | Camera speed vs accuracy | **Accuracy is the key; mobile data is not a concern.** Pre-load the camera files in the background on the start page, after it has rendered, so the camera starts faster. Respect the browser's Save-Data flag if set. Accuracy work continues through FC-5 (beta users + dermatologist). | S8-1 |
| 2 | Accounts and security | **No forced accounts.** The quiz and results stay anonymous. An account is created **only at booking**, inside the booking flow (the shortest sign-up possible). Flow: book → pay by bKash TxID → owner confirms → confirmation email. **No email verification.** Invisible protections: admin on a secret URL from env `DJANGO_ADMIN_URL`, and no registration enumeration (same message whether or not the email exists). **Admin 2FA waits until the market launch** (goes on the launch checklist). | S8-2, S8-3 |
| 3 | Demo safety | Add `DJANGO_ALLOW_DEMO=1`, required **in addition to** `DJANGO_ENVIRONMENT=staging` for demo products, `seed_demo` and the demo owner. Off by default. | S8-4 |
| 4 | Reminders | **Waiting list, not for the soft launch.** The booking and confirmation emails still go out immediately. | none |
| 5 | Video calls | **Google Meet only.** The doctor pastes a Meet link; only `https://meet.google.com/...` is accepted, with a clear message otherwise. Remove the generated Jitsi default. | S8-5 |
| 6 | Prescriptions | **Allowed for BMDC-verified doctors only.** A prescribed item is labelled "Prescribed by Dr. <name> (BMDC <no.>)" for the patient and is the doctor's responsibility. The doctor's existing pregnancy confirmation for pregnant patients stays. Every prescription is logged. **The app/engine itself never suggests a prescription-only medicine** (prove it with a test). The launch checklist gets "lawyer confirms telemedicine prescribing before market launch". | S8-6 |
| 7 | Data: keep it, anonymised | **Anonymise instead of delete.** Keep everyone's structured answers and results forever **without identity**: no user id or session link, no name, email or phone, **no free text**, no photos, and the date only (no time). The 90-day anonymous purge becomes this anonymisation. **Delete-my-data and account deletion** remove all personal parts (account, contact details, free text, photos, doctor notes, booking details) and keep only the anonymised answers/results and an anonymised payment record (amount, date, hashed TxID). security-reviewer and healthcare-reviewer. | S8-7 |
| 8 | Consent wording | Plain and short: what is kept (anonymised answers for research and improving the app), what is deleted on request (everything personal), and that a booked doctor sees the attached result and can change the routine. Bangla and English. | S8-7 |
| 9 | Doctor changes expire | Keep the **6-month expiry**. At expiry the patient sees "Time for a check-up" with a Book button, and the app's routine returns. No other new buttons. | S8-8 |
| 10 | Pregnancy | Keep it simple: **"prefer not to say" counts as "no"** for the doctor's pregnancy check too. No "trying to conceive" option. The awareness text and the "yes" safety swap stay as they are. | S8-8 |
| 11 | New red flags | Add free-text red-flag **keywords** (no new questions): a changing mole, a bleeding mole, a sore that doesn't heal, in English, Bangla and Banglish. Content migration + `load_initial_data`, healthcare-reviewer, corpus cases. | S8-9 |
| 12 | Fashion | Rain advice by calendar season (no weather service). Bangla digits in prices when the language is Bangla. Re-check the Apex link. Women's suits wait until after launch. The owner tests on his phone afterwards. | S8-10 |
| 13 | Clinical questions | **ECC (with healthcare-reviewer) decides them now**, from our research (`docs/research/`, RS-2 and the cited sources), choosing the **safe option** each time, and **never adding a question for users** (the owner: more questions make users anxious). The dermatologist **verifies later**. | S8-11 |
| — | Proxies, MediaPipe hash | `NUM_PROXIES=1` on Render until Cloudflare. Document pinning `MEDIAPIPE_MODEL_SHA256` from the first strict build. | S8-12 |

### Sprint 9 decisions (owner-approved, 11 December 2026)

From `docs/plans/run-sprint-9.md` (the owner's answers to the Sprint 8 open items and the Sprint 9 idea).

| Topic | Decision | Item |
|---|---|---|
| Booking sign-up with no email check (Sprint 8 open HIGH) | **Fix before the market launch, not the soft launch** (owner chose 1A). The fix then: a "confirm your email" button in the booking confirmation email. On the MASTER_PLAN waiting list and `docs/LAUNCH_CHECKLIST.md`. No code now. | none |
| Date on anonymised results | **Month, not day** (Claude's recommendation; switching back is a one-line change). | IC-0b |
| Sprint 9 feature | **An ingredient checker by product name.** No barcodes (parked). Three safety levels for everyone (banned / restricted or medicine-only / good to know), never the word "safe"; a personal verdict (Good fit / Not needed / Use with care / Not for you) for profile owners; every ingredient explained in English and Bangla. **No extra questions for users.** | IC-0a … IC-7 |

### Sprint 10 decisions (12 December 2026)

From `docs/plans/run-sprint-10.md`.

| # | Topic | Decision | Item |
|---|---|---|---|
| D1 | What the checker covers | **Owner, 12 Dec 2026:** Fashion AI is a one-stop lifestyle app, so the checker covers every personal-care and cosmetic product, not only face skincare (baby, hair, lip, makeup now; body care and more later). All 1,005 rows are loaded. Face-skincare groups get the personal verdict; the others get the safety check only, plus the group's own rules (e.g. the under-3 rules for baby products). New groups are added as data, without code changes. | IC-8 |
| D2 | Steroid-cream check and sunscreen coach | **Both in this sprint** (default, 12 Dec 2026; the owner's prompt said to use the default). | IC-9, IC-10 |
| N-9 | Fashion prices | Build with the current 64-row data (owner, 11 Dec 2026). This lifts the fashion freeze for FA-13 only. | FA-13 |
| N-17 | Speed rules | **Owner, 12 Dec 2026:** keep one container up and use `docker compose exec`; per item run only the tests of the changed code (`--keepdb --parallel`); the full gate, all reviews and the full e2e suite once, at the end; never re-run a passing suite without a change. | rest of Sprint 10 |
| N-15 | Awareness, not alarm (`docs/plans/run-sprint-10-addendum.md`) | **Owner, 12 Dec 2026:** "we will only set caution, awareness, we don't block things." The app informs; it never blocks or hides a product. No commands ("don't use", "never", "hold off"); "banned" only when literally true, with where and since; a prescription medicine reads "if a doctor prescribed it, use it the way they advised"; no red, no alarm words, no exclamation marks. Labels: "Caution" / "Caution: medicine" / "Good to know" / "Nothing flagged"; "Not for you" shows as "Ask a doctor first" (pregnancy, medicine, red flag) or "Use with care". Engine levels and verdict keys are unchanged. Every clinical text is PROVISIONAL until the dermatologist reviews it after the soft launch (`docs/review/dermatologist-package.md`, "Caution texts for review"). | IC-8c (then IC-9, IC-10) |
| N-16 | Both sides, for everyone | **Owner, 12 Dec 2026:** when the app speaks about a product, an active or a medicine, it gives what it may do (realistic, with a time frame where known, no promises) and what to know (side effects stated specifically: what, with what use, to whom, with the source), pregnant and breastfeeding users included. "Calm does not mean vague." IC-8c keeps every existing finding specific and every source; the full benefits and side-effects content for actives is IC-11 (Sprint 11). | IC-8c, IC-9, IC-10, IC-11 |

### Sprint 11 decisions (12 December 2026)

From `docs/plans/run-sprint-11.md`. The owner approved N-18a … N-18d on 12 December 2026 and chose the default for N-18e.

| # | Topic | Decision | Item |
|---|---|---|---|
| N-18a | Trend Picks | **Owner, 12 Dec 2026:** Trend Picks keeps leaving out products whose personal verdict is "not for you" or "not needed". It is a suggestion list; the products stay in search and on their own pages. No code change; an invariant in QA-2. | QA-2 |
| N-18b | Mercury label | **Owner, 12 Dec 2026:** a mercury finding reads **"Not suggested"**, not "Use with care". Calm, no command, nothing blocked. The dermatologist may add more substances later (as data). | OD-1 |
| N-18c | Medicine brand names in pasted lists | **Owner, 12 Dec 2026:** rule d of IC-9 applies to every prescription-medicine brand name (Retin-A, Accutane, Melacare, Tri-Luma…): pasted lists are scanned by generic name only. | OD-1 |
| N-18d | Dashboard consent wording | **Owner, 12 Dec 2026:** "can't be traced back to me" becomes "is not linked to me", with a new consent version, as DF-1 did. | OD-1 |
| N-18e | Scope | **Owner, 12 Dec 2026 (default):** DF-5 (insights page) waits for real users (groups of 30+ can't exist before launch); DF-6 (volunteer photos) waits for the dermatologist's grading form. Both are on the MASTER_PLAN waiting list. | none |

### Sprint 12 decisions (12 December 2026)

From `docs/plans/run-sprint-12.md`. The owner approved N-19a … N-19c and N-20 on 12 December 2026 (~23:04); they answer the questions left open after Sprint 11.

| # | Topic | Decision | Item |
|---|---|---|---|
| N-19a | A medicine brand pasted alone | **Owner, 12 Dec 2026: yes.** When the whole paste, without a strength or form, is exactly one medicine brand name, show the finding of the medicine it contains (with its pregnancy note). Inside a longer list, brand names still never match (N-18c keeps its purpose). | OD-2 |
| N-19b | BSTI-named mercury products | **Owner, 12 Dec 2026: yes.** A product a BSTI notice names **for mercury** reads "Not suggested", like any mercury finding (N-18b). Other BSTI-named products stay "Caution". | OD-3 |
| N-19c | The IC-11 keys not added | **Owner, 12 Dec 2026: yes.** Add `retinal`, `adapalene`, `ketoconazole`, `permethrin`, `coal_tar`, and give plain "Arbutin" (beta-arbutin) its own entry apart from alpha-arbutin. | IC-13 |
| N-20 | Hosting for the soft launch | **Owner, 12 Dec 2026:** free hosting. Google Cloud Run (Singapore) + Supabase free (Singapore) if a card is available; otherwise Render free (Singapore) + Supabase free. Cloudflare in front, GitHub Actions backups. Built in GO-1 after Sprint 12; nothing to build in Sprint 12. | GO-1 |
| Bangla | Review | The owner, a native Bangla speaker, reviews `docs/review/bangla-review.md` himself; the file stays complete and in order, the consent texts first. | all |

### Sprint 13 decisions (13 December 2026)

From `docs/plans/run-sprint-13.md` (the owner's run file). Built in Sprint 13; safest readings in `docs/reports/sprint-13.md`.

| # | Topic | Decision | Item |
|---|---|---|---|
| N-21 | Product suggestions | **Owner, 13 Dec 2026:** an imported product may appear under a routine step or goal only if all hold: a checked full ingredient list (not no_list or partial); the step's or goal's key ingredient present; the right category for the step; no "Caution", "Caution: medicine" or "Not suggested" finding; personal verdict "Good fit"; no pregnancy flag for a pregnant user; active, with a price and a shop link. At most 3 per step or goal, ordered by fit then price (never commission). "Check the label on your pack" for retailer-copied lists; a "We may earn a commission" line; an admin can hide a product. Click counts per product and shop on the staff metrics page. | BIZ-1 |
| N-22 | Baby products and the avoid list | **Owner, 13 Dec 2026:** the product type comes from the product (its catalogue category, or words on its label or name: baby, kids, infant, শিশু). Baby products get the baby check automatically, with a "Checking for: me / a baby" switch. The user's own avoid-list note always shows to the signed-in owner; on baby products as "On your avoid list: X (your own list)"; it never changes the baby result. | SC-3 |

## 14. Older documents (history only)

| Document | Date | Status |
|---|---|---|
| A Plain MVP Plan for Fashion AI | 2025 | Original roadmap (photo analysis, OpenCV, 3D). **Obsolete.** |
| VISION.md | May 2026 | Its priority list is **outdated**. Most "critical" items are done (confirm fix, saving profiles, product cards, media, real dashboard). The Fashion feature specs (§10 Phase 6) and the business model are still valid. |
| FASHION_AI_MASTER_CONTEXT (CI commit 15) | early 2026 | Describes the removed `body_profile` era. **Obsolete.** |
| CI Commit 15 – System Understand | early 2026 | Good explainer of the layering and the cache. Pre-persistence. |
| Skin Master Reference (both versions) | June 2026 | Accurate build log and rationale. Its claim of "206/206 green, skin feature-complete" is **superseded** by §2.1 and §10. |
| Fashion AI MVP Overview | September 2026 | The pitch and metrics. Still valid as product direction. |
| REPORT.md | 8 September 2026 | Independent review. Findings merged into §10. Kept in `docs/archive/`. |

Move these files into `docs/archive/` in R-2 so they stay findable but out of the way.
