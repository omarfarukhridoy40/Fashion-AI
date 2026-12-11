# Sprint 8 plan: pre-launch fixes

**Written late.** The run rules (`docs/plans/run-sprints-3-5.md`) ask for this plan before any code. In Sprint 8 the item list and the decisions were already fixed in `docs/plans/run-sprint-8.md` (approved by the owner on 11 December 2026), and coding started from that file. This plan was written during S8-11 to record the approach; the Sprint 8 report says so.

Branch `sprint-8/prelaunch`, cut from `main` after PRs #4–#8 were merged. One commit per item (review follow-ups are separate commits with the same ID). The PR is opened and never merged by ECC.

| Item | Decision | Approach | Tests |
|---|---|---|---|
| S8-1 | 1 | `static/skin/camera/preload.js` fetches the MediaPipe files one at a time after the start page has rendered and is idle; skips on Save-Data or a 2G link; files already cached are skipped. Measured with `perf/frontend.py`. | JS unit tests; before/after timing. |
| S8-2 | 2 | No account for the quiz and results. The booking page asks for the shortest sign-up (`user/booking_signup.py`): an existing email signs in, a new one is created; the session's result is claimed; then the booking. | `doctor.tests.test_s8_2`; e2e anonymous quiz to booking. |
| S8-3 | 2 | Admin at `DJANGO_ADMIN_URL`; registration answers a taken email like a new one and emails the owner of that address. | `user.test_s8_3`. |
| S8-4 | 3 | `DJANGO_ALLOW_DEMO=1` required in addition to staging/development for demo data and demo accounts. | `core.test_s8_4`. |
| S8-5 | 5 | Only `https://meet.google.com/<code>` links; no generated Jitsi room. | Updated DR-4 tests; e2e doctor flow. |
| S8-6 | 6 | Prescription flag for verified doctors only, label and log; `skin/rx_only.py` and a never-suggests test. | `doctor.tests.test_s8_6`, `skin.tests.test_s8_6_rx`. |
| S8-7 | 7, 8 | A `pre_delete` signal keeps an anonymised copy (`skin/anonymise.py`, `AnonymisedSkinResult`); the payment ledger keeps dates only; new consent wording. | `skin.tests.test_s8_7`. |
| S8-8 | 9, 10 | `doctor_checkup` in the routine at 6 months; test that "prefer not to say" is "no". | `doctor.tests.test_s8_8`. |
| S8-9 | 11 | `mole_or_sore` red-flag family: phrases (content migrations 0021, 0022) and a same-sentence rule. | `skin.tests.test_s8_9`; corpus cases. |
| S8-10 | 12 | Bangla digits in prices; Apex re-checked and verified; rain stays on the calendar season. | `fashion.tests.test_s8_10`. |
| S8-11 | 13 | Inventory of every clinical open question; safe option each time; `docs/review/clinical-decisions.md`; content migration 0023; regenerate the engine matrix; `docs/review/dermatologist-package.md`. | `skin.tests.test_s8_11`; corpus triage in writing. |
| S8-12 | table | `render.yaml` and docs for `NUM_PROXIES` and `MEDIAPIPE_MODEL_SHA256`. | Docs only. |

Reviews: django-reviewer on the Python items, typescript-reviewer on S8-1, healthcare-reviewer on S8-6, S8-7, S8-9 and S8-11, security-reviewer on S8-2, S8-7 and the whole sprint diff.

Gate before the PR: flake8, `check`, `makemigrations --check`; `test skin`; `test ai api core doctor fashion growth metrics user` (split to fit the 10-minute limit); `node --test app/*/tests/js/*.test.js`; the e2e run.
