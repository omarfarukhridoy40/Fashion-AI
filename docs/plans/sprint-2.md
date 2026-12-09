# Sprint 2 plan: camera check, API foundation and trust basics

Written 9 December 2026 by Claude Code (unattended session). Every item below is pre-approved by the owner; the decisions are in `docs/archive/sprint-2-decisions.md` (copied into brief §13 by the first commit).
Sources: `CLAUDE.md`, `docs/PROJECT_BRIEF.md`, `docs/MASTER_PLAN.md` §3 (Sprint 2), the decisions file and `docs/reports/sprint-1.md`.

## Branch and gate

- Branch `sprint-2/camera` from `main` (`37d6b53`). One commit per item, ID in the message. Pushed, not merged; a PR at the end with the CI result.
- Before every commit, in Docker: `flake8 .`, `check`, `makemigrations --check`, the full test suite. JS maths: `node --test` (also a CI job).
- Reviews: `django-reviewer` on each item, `healthcare-reviewer` on clinical content (E-15, FC-4 weights and copy), `security-reviewer` on the whole diff at the end.

## Items

| # | Item | What I'll do | Verify with |
|---|---|---|---|
| 0 | Docs | Decisions into brief §13 (dated 9 Dec 2026); E-15 and API-1 in brief §10; MASTER_PLAN: API-first principle (decision 9), AND-1 at the start of Sprint 3, DR-6 in Sprint 4, dashboard badge under DR-5, per-product `pregnancy_safe` under L-4/P-1, skin goals to the result page in Sprint 5; S-5 + S-10 and API-1 into Sprint 2. Decisions file → `docs/archive/`. | Docs only. |
| 1 | Copy fix | The phased routine's first note says "Your skin has conflicting concerns" for every phased plan. Make it depend on `phased_reason` (barrier/sensitivity text vs concern-conflict text). | Failing test first. |
| 2 | E-15 (decision 6) | Pregnancy words in free text leave the `red_flag` group for a new information-only `pregnancy` group (data migration 0009 + `load_initial_data` + content snapshot). A match switches on the same filter as answering "yes" (even after "no" or a skip) and shows the decision's one-line awareness text. The `pregnancy` red-flag family and its advice go. | Tests + corpus cases (text alone, text vs "no", text + red flag, no-mention control); changed corpus expectations triaged in `docs/archive/corpus-triage.md`; `healthcare-reviewer`. |
| 3 | S-5 + S-10 (decision 3) | Required consent checkbox on the questionnaire, stored on the profile with a version and a timestamp; "suggestions, not medical advice" text on the questionnaire, confirm and result pages; delete-my-data (POST, logged in, from the dashboard); `UserSkinProfile.linked_user` → CASCADE; `purge_anonymous_profiles` (90 days, `--days`, `--dry-run`) and how to schedule it. | View, model, migration and command tests. |
| 4 | OPS-0 prep (S-4) | Settings from env (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, secure cookies, HSTS and SSL redirect behind flags); WhiteNoise; gunicorn; `/healthz`; `.env.example` placeholders; compose reads `.env` with fallbacks; `render.yaml` (Singapore web service + Postgres). No accounts, no deploy. | Settings tests, `/healthz` test, `check --deploy` with production-like env. |
| 5 | API-1 (decision 9) | `/api/v1/` with DRF: token auth (`/api/v1/auth/token/`), OpenAPI schema and docs (drf-spectacular, kept), throttling. Endpoints: `POST skin/analyze/` (answers in, full result JSON out; saves only for a logged-in user who consents), `GET me/profile/` (profile + regenerated routine), `POST skin/camera/` (FC-2 measurements in, validated camera signals out). The web form keeps working. | API tests per endpoint (auth, validation, multi-value, schema); `security-reviewer` on auth. |
| 6 | FC-1 | Start screen with three modes (quiz / camera + 3 questions / both, "both" recommended). In-browser camera with MediaPipe Face Landmarker (pinned CDN build, loaded only in camera modes); overlay for light, distance, frontal pose and "no makeup"; a quality gate that rejects dark, blurry or angled shots with a clear message; photo upload fallback. Camera mode asks `after_wash`, `reaction`, `age_group` and the optional pregnancy question. | Node tests for the gate maths on synthetic images; Django tests for the start screen and the camera-mode form. |
| 7 | FC-2 | Pure JS maths per region (T-zone, cheeks, under-eye): shine → oiliness, Lab a* → redness, under-eye vs cheek L* → dark circles, L* spread → uneven tone. Only numbers go to the API-1 camera endpoint; the photo never leaves the phone. The server validates ranges and turns numbers into bands with provisional thresholds (`skin/camera.py`, pure). | Node unit tests on synthetic images; API range tests. |
| 8 | FC-4 | `camera` signal source in the engine with its own weights (pure code, no models). Camera oiliness can stand in for the `after_hours` answer in camera mode. Disagreements show on the confirm screen ("Your photo shows more shine than you described. Keep or change?") and lower the SA-2 score. | Corpus cases for each signal and disagreement; `healthcare-reviewer`. |
| 9 | FC-3 | Optional AI read, built and OFF (`FACE_AI_ENABLED=False`): its own consent checkbox, a strict JSON schema (acne band, dark spots, shine, redness, under-eye, each with a confidence), the photo held in memory only and never stored. Tests use a fake client. No real API call, no keys. | Tests: disabled → 404; consent required; schema rejects bad output; nothing written to disk or DB. |
| 10 | FC-5 | Plan only: `docs/research/FC-5-validation-plan.md`. | Docs only. |

Then: `security-reviewer` on the whole diff, `docs/reports/sprint-2.md`, brief §2 and §10, `/ecc:save-session`, push, PR, `gh pr checks --watch`.

## Choices made without asking (reported, reversible)

- Camera numbers become bands (`none` / `mild` / `marked`) on the server, so thresholds live in one place and can be tuned without shipping JS. The form carries the bands the API returned; the engine re-validates them.
- Camera disagreement costs 15 confidence points, the same as an answer contradiction (decision 4 keeps the SA-2 weights and says camera disagreement becomes an input).
- Consent is required to run the analysis on the web form (it processes health data), not only to save it.

## Stop rules

Skip and report an item if it needs a decision not in the decisions file, a login, an API key or a paid service; if it fails twice; if a reviewer finding needs a clinical or owner call; or if the classifier blocks an action. Then carry on with the next item.
