# Sprint 3 plan: platform, Bangla and the Sprint 2 decisions

**Branch:** `sprint-3/platform`, cut from `main` (`4638937`). One commit per item, item ID in the message; review follow-ups are separate commits.
**Source of truth:** `docs/plans/run-sprints-3-5.md` (owner-approved, 9 December 2026). Decisions: brief §13 "Sprint 3 decisions" (archived copy `docs/archive/sprint-3-decisions.md`). System design: `docs/ARCHITECTURE.md`.
**Gate before every commit (Docker):** `flake8 .`, `check`, `makemigrations --check`, the full Django suite, and every node test under `app/*/tests/js/`.
**Unattended rules:** product or design choices not covered by the decisions file, ARCHITECTURE.md or MASTER_PLAN take the simplest reversible option and are marked **PROVISIONAL** in the report. An item is skipped (and reported) only for a clinical-safety call, money, a legal call, an account or key, two failures, or a classifier block.

## 0. Docs commit (first commit)
ARCHITECTURE.md, the run file and this plan; decisions into brief §13; new items in brief §10; MASTER_PLAN sprint order (Sprint 3 platform, 4 Fashion, 5 Doctor, 6 trends/growth/soft launch; AND-1 attended once staging is live; "Sign in with Google" in Sprint 6); CLAUDE.md line; decisions file to `docs/archive/`.

## 1. C-1 (part, decision 14)
`git rm` `app/face_photos/` and `app/body_photos/`; add both to `.gitignore`. Nothing references them (checked with grep before deleting).

## 2. E-16 (decision 3)
`_build_standard_routine`: when `reaction` is `redness` or `burning`, the salicylic acid gel cleanser becomes a gentle non-active cleanser, and `salicylic_acid` is not added to `used_keys` because of the cleanser. `slight` keeps it. A note explains the swap. Failing test first. Corpus cases: redness, burning, slight, burning + pregnancy. Every changed expectation triaged in `docs/archive/corpus-triage.md`. healthcare-reviewer + django-reviewer.

## 3. CAM-1 (decisions 1 and 2)
- **Cautious-only:** camera weights apply only where they make a routine gentler (redness → sensitivity). Camera oiliness, uneven tone and under-eye darkness no longer add score on their own (display and "Keep or change?" only). The camera shine stand-in (capped at `oily_tzone`, −15 on disagreement) stays, but a type that rests on the stand-in never unlocks an active by itself. Tests prove "the camera alone adds no active" across band combinations.
- **No shine → ask:** when camera oiliness is `none`, `after_hours` is required again; the camera form reveals the question (client) and the server refuses to assume normal (web and API).
- **"Not sure":** every quiz question gets a "Not sure" option (`unsure`). It counts as skipped: the skipped-answer confidence penalty, listed in the reasons, and the low-confidence card suggests the camera. For the two required questions, "Not sure" is accepted and scored as neutral, with the same penalty (**PROVISIONAL**; flagged for healthcare-reviewer).
- **Drop-off counts:** a `QuizStepCount` table (step, day, count), incremented by an anonymous endpoint (`POST /api/v1/metrics/quiz-step/`, throttled per IP, no session or user key, step names from an allow-list). Admin read-only.
- Corpus cases for each rule. healthcare-reviewer, django-reviewer, JS reviewer.

## 4. S-11 + S-12 (decisions 5 and 8)
- A profile with no consent record asks for consent on the next visit (dashboard, my routine, API profile). Until the user agrees, the old answers are not used (no regenerated routine, no snapshot; API returns `consent_required`). Agreeing stamps version and time. Unconsented anonymous profiles keep the normal 90-day purge.
- Per-IP rate limit on anonymous `POST /skin/confirm/` saves (shared cache counter; signed-in users are not limited). Over the limit, the result is shown but not saved, with a short note.
- Privacy text: anonymous results are kept for 90 days.

## 5. OPS-1 (decision 9)
`RENDER_EXTERNAL_HOSTNAME` → `ALLOWED_HOSTS` and `https://…` in `CSRF_TRUSTED_ORIGINS`. `DJANGO_HSTS_SHORT=1` gives a short HSTS max-age (1 hour, no subdomains, no preload) for the first HTTPS trial; `DJANGO_SECURE_HSTS_SECONDS` still overrides. API docs only when `DJANGO_API_DOCS=1`, set on the staging service only in render.yaml. SSL redirect stays on. Settings tests.

## 6. ARC-1 (ARCHITECTURE.md §3)
`CACHES` from env: Redis when `REDIS_URL` is set, the database cache in production otherwise (`createcachetable` on start), LocMem in development and tests. A `content_version` key is bumped by every content save (admin, model signals, `content_sync`, `load_initial_data --update`); `db_access` puts the version in its cache keys. Test: a second "worker" sees new content after a save. Throttles use the shared cache automatically.

## 7. ARC-2 (§2–§4, §9)
`gunicorn.conf.py` (2 workers × 4 gthreads, max-requests 1000 ± 100, timeout 30). Indexes for per-request lookups. `assertNumQueries` budgets: result page ≤ 10, dashboard ≤ 8, API analyze ≤ 6 (content cached). Request-timing middleware (method, route name, status, ms, query count; > 500 ms to a slow log; no personal data). Sentry only when `SENTRY_DSN` is set. `core/outbound.py`: 3 s connect / 20 s read, 2 retries with backoff for safe calls, a per-provider circuit breaker, no provider text to users. `Idempotency-Key` on creating API POSTs.

## 8. ARC-3 (§2, §8)
Inline CSS and JS out of the templates into `static/` (C-5). PWA: manifest, SVG icons, a root-scoped service worker that caches static files and the MediaPipe vendor files. Self-hosted MediaPipe under `static/vendor/mediapipe/` (pinned 0.10.14, SHA-256 recorded), loaded only after a camera mode is chosen. CSP middleware (`connect-src 'self'`), with a report-only switch from env.

## 9. AI-0 (§5)
New `ai` app: `AIProvider` interface, `FakeProvider`, registry; `AITask`, `AICallLog`, `Suggestion` models + admin; `run_task()` enforces `AI_ENABLED`, per-task `enabled`, data rules, per-user-per-day limit, monthly budget (auto-disable when spent), schema validation and logging with no personal content. FC-3 runs through `run_task("face_read", …)`. No real provider, no keys.

## 10. I18N-1 (§7)
`LocaleMiddleware`, `LANGUAGES = [en, bn]`, `LOCALE_PATHS`, `set_language`, a switch in the header and on the start screen, every template string wrapped, `.po`/`.mo` for `bn`. Full Bangla drafts for the questionnaire, confirm and result pages and the routine UI. Every Bangla string is listed in `docs/review/bangla-review.md`.

## 11. I18N-2 (§7)
Bangla columns for database content shown to users, filled by a data migration plus `load_initial_data`; `db_access` returns the right language with English fallback. Bangla and Banglish keywords for every concern, plus the pregnancy words. Engine sentences go through the catalogue at the view/API layer (the engine stays pure). healthcare-reviewer on clinical Bangla.

## 12. SA-1b (decisions 13 and 15)
Regenerate `docs/review/engine_matrix.*`. Add an `ai_prereview` column (OK / CHECK + one-line reason) from a healthcare-reviewer pass, kept in a separate file merged at export time so regeneration never loses it. `doctors_verdict` is never written.

## End of sprint
security-reviewer on the whole diff; `docs/reports/sprint-3.md`; `/ecc:save-session`; brief §2 and §10; push; PR against `main`; `gh pr checks --watch`.
