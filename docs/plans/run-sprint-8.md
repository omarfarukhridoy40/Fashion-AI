# Run: merge Sprints 3–7, then Sprint 8 (pre-launch fixes)

The owner approved this in chat with Claude on 11 December 2026 at 17:39 Dhaka: merging PRs #4–#8 (reviewed by Claude: all green; 1,103 Python and 26 JS tests re-run independently) and the decisions below.

**This is a fresh session.** The global rules of `docs/plans/run-sprints-3-5.md` apply (quality rules, PROVISIONAL decisions, stop rules), plus these rules learned from the last run:
- **Run every long command in the foreground.** Never end your turn to wait for a background task.
- **Split the gate:**
  - flake8 + `check` + `makemigrations --check`;
  - `manage.py test skin`;
  - `manage.py test ai api core doctor fashion growth metrics user`;
  - JS tests (`node --test app/*/tests/js/*.test.js`);
  - the e2e run.
- **If context passes about 70%:** finish the current item, commit, push, append "State at handover" to this file, and stop.
- **Re-read this file** at the start and after any compaction.

## Step 0: merge PRs #4–#8
1. `gh auth status` must show omarfarukhridoy40.
2. For each PR **in order, #4, #5, #6, #7, #8**:
   - confirm its checks are green (`gh pr checks N`);
   - `gh pr merge N --merge --delete-branch`.

   Use **merge commits only**: never squash or rebase, because later PRs build on earlier commits. If a PR shows a conflict or red checks, **stop and report**.
3. `git checkout main && git pull`, then delete the merged local branches.
4. Watch the CI run on `main` after the last merge (`gh run watch`). If it's red, fixing it is the first item of Sprint 8.

## Sprint 8: pre-launch fixes
**Branch:** `sprint-8/prelaunch`, cut from `main`. One commit per item. Open the PR with `gh`, watch the checks, and **don't merge**.

**First commit (docs):**
- Copy the decisions table below into brief §13, dated 11 Dec 2026.
- Add the S8-* IDs to §10.
- Add the deferred items to MASTER_PLAN's waiting list: reminders, admin 2FA, email verification, "trying to conceive" and women's suits.
- Commit `docs/plans/finish-sprint-7.md` and this file.

### Owner decisions (answers to `docs/reports/runs-3-7-summary.md`)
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

### Items, in order
1. **S8-1** camera pre-load on the start page (decision 1). Measure the before/after first-start time.
2. **S8-2** account created only at booking, inside the booking flow; quiz and results stay anonymous. e2e covers anonymous quiz → booking with a new account.
3. **S8-3** admin URL from `DJANGO_ADMIN_URL`, and no registration enumeration. Update `OWNER_GUIDE.md` with the admin address.
4. **S8-4** `DJANGO_ALLOW_DEMO`.
5. **S8-5** Google Meet links only.
6. **S8-6** prescriptions for verified doctors (decision 6).
7. **S8-7** anonymise instead of delete, plus the consent wording (decisions 7 and 8). A migration converts the existing purge. Tests prove that an anonymised row can't be linked back to a person.
8. **S8-8** the doctor-change check-up prompt at 6 months, and "prefer not to say" = "no" (decisions 9 and 10).
9. **S8-9** the red-flag keywords (decision 11).
10. **S8-10** the fashion fixes (decision 12).
11. **S8-11** clinical decisions (decision 13):
    - Go through every clinical open question from Sprints 1–8 (the reports and `docs/reports/runs-3-7-summary.md`).
    - For each, choose the safe, evidence-based option, cite the source, implement it if it changes behaviour (content migrations, corpus triage in writing), and add no user questions.
    - Record every one in `docs/review/clinical-decisions.md` (question, decision, source, "pending dermatologist verification").
    - Then write `docs/review/dermatologist-package.md`: a short plain-English guide for the dermatologist, covering what the app does, how to use `docs/review/engine_matrix.html` (CHECK rows first; regenerate it after this item), and the clinical-decisions list to verify.
12. **S8-12** the proxies and MediaPipe docs.

**Done when:** all items are committed, the PR checks are green, `docs/reports/sprint-8.md` is written, brief §2 and §10 and `LAUNCH_CHECKLIST.md` are updated, `/ecc:save-session` has run, and the final summary is posted (PR link, checks, totals, anything that needs the owner). **Then stop.**
