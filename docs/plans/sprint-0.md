# Sprint 0 plan — Reconcile and green build

Written 9 December 2026 by Claude Code (autonomous session; owner pre-approved R-1, R-2, T-1, T-2, T-3, O-4, T-4, T-5).
Source of truth: `docs/PROJECT_BRIEF.md` §10 and `docs/MASTER_PLAN.md` §3.

## Order and approach

| # | Item | Branch | What I'll do | Verify with |
|---|---|---|---|---|
| 1 | R-1 | none (docs only) | Rebuild the Docker image, run `check`, `makemigrations --check`, `flake8 .`, `test`, the corpus, against Postgres 16. Compare with brief §2.1. | Record results in §2.1 at the end of the session. |
| 2 | R-2 | `chore/reconcile-local-work` → merge into `main`, push `main` | Commit `logic.py`, `models.py`, migration 0003, `load_initial_data.py`, `skin/tests/`. Then a docs commit: move `REPORT.md` and `test_output.txt` into `docs/archive/`, add `docs/PROJECT_BRIEF.md`, `docs/MASTER_PLAN.md`, this plan and `CLAUDE.md`. `db.sqlite3` and `__pycache__` stay untracked (already in `.gitignore`). Merge with `--no-ff`, push `main`. | `git status`, `git ls-files`, `git log origin/main`. |
| 3 | T-1 | `sprint-0/green-build` (from new main) | Delete `app/skin/tests.py`. | `python manage.py test` discovers the corpus. |
| 4 | T-2 | same | Add the missing final newline to the 4 W292 files. No other reformatting. | `flake8 .` exits 0. |
| 5 | T-3 | same | Add a `postgres:16` service with a health check and `DB_*` env vars to the `django` CI job. | Local CI simulation: `python:3.11` container + `postgres:16` container on one network, running the CI steps. GitHub CI only runs on push to main / PRs to main, so the real green run needs a PR — the owner opens it (not authorized this session). |
| 6 | O-4 | same | Dockerfile → `python:3.11-alpine3.19`. CI already uses 3.11. | `docker compose build` + full test run in the image. |
| 7 | T-4 | same | Delete `app/.flake8` only if `flake8 .` run from `app/` still picks up the root config. flake8 7 only reads config from the current directory, so it may need to stay, or CI must pass `--config`. Decide from an actual run. | `flake8 .` from `app/` in the container and the CI simulation. |
| 8 | T-5 | same | C-003 → `standard`; F-099 → `['pigmentation','acne','sensitivity']` (both per brief). Re-check the other 15 June-rewritten cases against current content; one-line verdict each in `docs/archive/corpus-triage.md`. C-084 waits for D-5. Any doubtful case goes to the report as an open question, not into the corpus. | 206/206, with reasons written. |

One commit per item on `sprint-0/green-build`, ID in the message. The branch is pushed, not merged.

## Out of scope (skipped and reported)

- **OPS-0** (staging on Render): needs an account login; not in the approved list.
- Opening a PR on GitHub: not authorized; the owner opens it to get the real CI run for T-3.
- Any 🟨 decision (D-1 … D-6), including C-084 (D-5).

## Stop rules

Skip and report if an item needs a 🟨 decision, a login or anything not in the brief; if something fails twice; or if the classifier blocks an action.

## After Sprint 0 (if time remains)

Research RS-11, then RS-2 (files in `docs/research/`, no code changes).

## Finish

`docs/reports/sprint-0.md`, update brief §2.1 and §10, `/ecc:save-session`.
