# Handover: finish Sprint 7 in a fresh session (11 December 2026, 15:40 Dhaka)

The previous ECC session ran Sprints 3–7 in one chat for about two days. It stalled after a context compaction stopped its background test runs. **This fresh session finishes Sprint 7 and then stops.** Read this whole file first, then `docs/plans/run-sprint-7.md` and `docs/plans/run-sprints-3-5.md` (global rules), and the plan `docs/plans/sprint-7.md`.

## State at handover (verify it first with `git status`, `git log -3` and `gh pr view 8`)

> If the previous session got further after this snapshot (more commits, a report, a pushed HD-8), **continue from the actual state**: skip the steps already done and never redo or undo committed work.
- **Branch:** `sprint-7/hardening`, HEAD `55ad8d3`, pushed. PR #8 is open, with green checks on earlier commits.
- **Committed and pushed:** HD-1 e2e, HD-2 accessibility, HD-3 performance, HD-4 security, HD-5 error/empty/offline states, HD-6 demo readiness, HD-7 owner operations. `docs/DEMO_SCRIPT.md`, `docs/OWNER_GUIDE.md` and `docs/LAUNCH_CHECKLIST.md` exist.
- **Written but NOT committed: the HD-8 bug-bash fixes.** It reads as five failing-first tests, now passing locally before the stall:
  - the logout became a POST form button, with nav CSS to match;
  - an admin login rate limit;
  - the e2e phone-nav check was updated for the logout button;
  - new Bangla strings, with `.po`/`.mo` and `bangla-review.md` updated.
- **Files** (11 modified, 2 new):
  - modified: `app/doctor/services.py`, `app/e2e/e2e_a11y.py`, `app/locale/bn/LC_MESSAGES/django.po`, `django.mo`, `djangojs.po`, `app/metrics/admin.py`, `app/static/css/base.css`, `app/templates/accounts/logout.html`, `app/templates/base.html`, `app/user/views.py`, `docs/review/bangla-review.md`;
  - new: `app/doctor/tests/test_hd8.py`, `app/user/test_hd8.py`.

  Read the diff (`git diff`) to confirm what each change does before committing. If a change isn't explained by HD-8, report it instead of committing it.
- **`.claude/launch.json` is untracked.** Add `.claude/` to `.gitignore`, and **never commit it**.
- **Not written yet:** `docs/reports/sprint-7.md`, and the brief §2/§10 update for Sprint 7.

## Rules for this session (they fix the stall)
1. **Run every long command in the foreground** and wait for it. **Never end your turn to wait for a background task.**
2. Keep each command under the tool's time limit. Split the gate into separate commands:
   - flake8 + `check` + `makemigrations --check`;
   - the Python tests, split by app if needed (e.g. `skin`, then `fashion`, `doctor`, `api core user metrics ai`);
   - the JS tests;
   - the e2e run.
3. If a command is stopped or times out, run it again in smaller pieces. Don't skip it and don't assume it passed.
4. **If your context passes about 70%:** finish the current step, commit and push, append a short "State at handover" section to this file, and stop with a message saying so. The owner will start a fresh session.
5. Don't start any new sprint or new feature. This session ends when step 8 below is done.

## Steps
1. Verify the state above.
2. Run the full gate (split, foreground) on the HD-8 changes. Fix anything red: failing test first.
3. Add `.claude/` to `.gitignore`. Commit HD-8 (one commit, "HD-8 bug bash: …" listing the fixes) and push.
4. Reviews: django-reviewer on HD-7 + HD-8, and security-reviewer on the HD-8 diff (login and admin limits, logout POST).
5. Fix every CRITICAL and HIGH, test first, as separate commits. List the MEDIUMs.
6. Write `docs/reports/sprint-7.md` as `run-sprint-7.md` asks:
   - per item: commits, changes, tests;
   - before/after performance and accessibility numbers (from HD-2 and HD-3; re-measure only if a number is missing);
   - security results;
   - bugs fixed, grouped by the sprint they came from;
   - PROVISIONAL decisions and open questions.

   Update brief §2 and §10, then run `/ecc:save-session`.
7. Push, then `gh pr checks 8 --watch`. If a check fails, fix it (max 2 attempts) and push again.
8. **Combined summary for the owner and Claude's review:** write `docs/reports/runs-3-7-summary.md` with:
   - the 5 PR links (#4–#8) and their latest check results;
   - the totals (Python tests, JS tests, e2e flows, skin corpus, fashion corpus);
   - **every PROVISIONAL decision and open question from Sprints 3–7**, grouped by sprint, each with its report reference;
   - anything that needs the owner (accounts, keys, content review).

   Commit and push it on `sprint-7/hardening`, and post the same summary in chat. **Then stop.**
