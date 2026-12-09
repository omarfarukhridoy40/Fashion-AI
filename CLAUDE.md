# Fashion AI — Claude Code instructions

Skincare + fashion recommendation web app for Bangladeshi users. Django 5.2, PostgreSQL 16, Docker Compose. Only the **Skin** pillar is built. v1 adds **Fashion** and **Doctor booking** in back-to-back sprints; the sprint order is in `docs/MASTER_PLAN.md` and overrides the brief's phase order.

**Full context, backlog and rules: `docs/PROJECT_BRIEF.md`. Read it before any work.** It wins over every older doc in `docs/archive/`. The code wins over the brief; when they disagree, fix the brief.

**System design: docs/ARCHITECTURE.md wins.** (structure, performance, caching, the AI layer, languages, clients). The brief still wins on working rules.

## Run everything through Docker (Windows host)

```
docker compose up
docker compose run --rm app sh -c "python manage.py migrate"
docker compose run --rm app sh -c "python manage.py load_initial_data"
docker compose run --rm app sh -c "flake8 ."
docker compose run --rm app sh -c "python manage.py check"
docker compose run --rm app sh -c "python manage.py test skin.tests.test_engine_corpus -v 2"
```

## Non-negotiables

- One backlog item per session, one branch per item. Start with `/ecc:plan <ID>` and wait for confirmation.
- Bugs go through `/ecc:orch-fix-defect`: a failing test first, then the fix.
- `skin/logic.py`, `routine.py`, `goals.py` and `masks.py` never import models. Content comes only through `skin/db_access.py`.
- Multi-value fields (`concerns`, `skin_goals`): always use `getlist`, `lists` or `setlist`. Never `dict(QueryDict)`, `.dict()` or `.items()`.
- Never edit a test-corpus expectation without a written reason (triage, don't "fix to green").
- Clinical content changes are data migrations plus a matching `load_initial_data` update. Review them with the `healthcare-reviewer` agent.
- Never fabricate a product match. Never `{% url %}` a route that doesn't exist.
- flake8 with max line length 150 is the standard. Don't reformat with black or ruff.
- Before saying done, run flake8, `check`, `makemigrations --check` and the tests.
- Ask the owner before any item marked 🟨 in the brief.
- End each session with `/ecc:save-session` and update §2 and §10 of the brief.
