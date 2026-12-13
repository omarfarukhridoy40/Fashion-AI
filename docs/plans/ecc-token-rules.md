# ECC token rules (owner, 13 Dec 2026)

1. One backlog item per session; `/ecc:save-session` at the end of each.
2. Commit messages: at most 5 lines. Details go in `docs/reports/sprint-N.md`.
3. While building: run only the tests the item touches. Full gate (flake8, check, makemigrations --check, all tests, e2e) once, before the PR.
4. Reviewer agents (healthcare, security, django) only for clinical, privacy, consent or security changes. UI, copy and housekeeping skip them.
5. Reports: short tables, no essays. Final summary to the owner: at most 10 lines.
6. Ask the owner only when blocked; otherwise take the safest reading and note it in the report.
