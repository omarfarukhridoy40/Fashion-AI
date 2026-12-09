# Sprint 2 report: camera check, API foundation and trust basics

**Branch:** `sprint-2/camera`, cut from `main` and pushed, not merged. Each item has its own commit, with the ID in the message, and each review follow-up is a separate commit.
**Run:** unattended, from the Sprint 2 instructions. Decisions come from `docs/archive/sprint-2-decisions.md` (brief §13). The plan is in `docs/plans/sprint-2.md`.

**Totals:**
- 20 commits on top of `main`, including the report.
- Engine corpus: **258 → 282 cases**, all passing.
- **314 Django tests** and **21 node tests** (measure.js) pass.
- Every commit passed the Docker gate: flake8 (150), `check`, `makemigrations --check` and the full suite.
- New migrations: 0009 (E-15 keyword content) and 0010 (consent fields, CASCADE).

**Item status:** every item was done; none was skipped.
- FC-3 is built but **off**, as instructed. No real AI API was called and no keys were asked for.
- FC-5 is a plan only.
- Clinical and owner calls that the decisions file doesn't cover were **recorded, not applied**, except where the reviewer's fix only made the engine more cautious. Those cases are marked "applied (cautious)" and are listed for the owner to confirm.

**Corpus changes:** each expectation change has a one-line reason in `docs/archive/corpus-triage.md`. The new cases are S2-001 to S2-007 and FC4-001 to FC4-017.

---

## 1. Copy fix (phased plan): `a350a0f`, `aacb6af`
- **Changes:**
  - The first note of a phased plan now gives the actual reason: barrier repair for `barrier_state`, or the conflicting concerns only for `concern_conflict`.
  - There is a barrier-state hero note, and a neutral note when no reason is passed.
- **Tests:** a failing test came first (bug rule). Tests pin the first note for each reason.
- **Corpus:** 258, unchanged.
- **Reviewers:** django: findings applied in `aacb6af`.
- **Open:** none.

## 2. E-15: pregnancy words in the free text: `f022b37`
- **Changes:**
  - Pregnancy words in the free text switch on the pregnancy filter instead of a red flag (owner decision 6).
  - The free text and the pregnancy question both show the same one awareness line.
  - Delivered as migration 0009 plus a matching `load_initial_data` update.
- **Tests:** S2-001 to S2-007. S1-027 was triaged (it encoded the old E-2 rule).
- **Corpus:** 258 → 265.
- **Reviewers:**
  - healthcare: findings applied.
  - django: findings applied.
- **Open:** the keyword list covers "pregnant", "pregnancy" and "breastfeeding". Bangla and Banglish spellings, "expecting" and "trying to conceive" are not covered and need a clinical or owner review.

## 3. S-5 + S-10: trust basics: `0f6c222`, `74ce02f`
- **Changes:**
  - A required consent box. Consent is stored with its version and a timestamp, and checked on the server in `skin_form`, `confirm_result` and `_persist_skin_profile`.
  - "Suggestions, not medical advice" text.
  - Delete-my-data (POST, logged in).
  - `linked_user` is now CASCADE (migration 0010).
  - `purge_anonymous_profiles` deletes anonymous profiles after 90 days (`--days`, `--dry-run`).
  - Login claims a logged-out analysis, so delete-my-data reaches it.
- **Tests:** view, model, migration and command tests.
- **Corpus:** 265, unchanged.
- **Reviewers:** django: findings applied in `74ce02f`.
- **Open:**
  - Legacy profile rows saved before S-10 have no consent record. Keep them, ask for consent again, or delete them?
  - Purging on a schedule needs a cron job. Render cron is a paid feature, so for now the purge runs on service start.
  - Security review L3: on a shared phone, logging in claims the previous person's logged-out answers. An owner call: ask "Add these answers to your account?" instead of claiming silently.

## 4. OPS-0 prep (no accounts, no deploy): `9c37fe4`, `bdfd617`
- **Changes:**
  - Settings come from the environment: secret key, debug, hosts, CSRF origins, secure cookies, and HSTS and SSL-redirect flags.
  - Placeholder or short secret keys are rejected.
  - WhiteNoise and gunicorn.
  - `/healthz`, which runs `SELECT 1`.
  - `.env.example` with placeholders only.
  - Compose reads `.env`.
  - `render.yaml`: a Singapore web service plus Postgres; the purge runs on start and never blocks it.
- **Tests:** settings and healthz tests.
- **Reviewers:** django: findings applied in `bdfd617`.
- **Open (owner):**
  - The HSTS and SSL-redirect values before go-live.
  - The Render plan (cron is paid).
  - Security review M2: if the staging domain sits behind Cloudflare or another proxy, set `DJANGO_NUM_PROXIES` to the real hop count, or all users behind one edge share a rate limit.

## 5. API-1: versioned REST API: `b0ef816`
- **Changes:**
  - `/api/v1/` with DRF token and session auth, and an OpenAPI schema (drf-spectacular, kept).
  - Endpoints:
    - `auth/token/`: POST to log in, DELETE to revoke.
    - `skin/analyze/`: answers in, full result out. It saves only for a signed-in user who consents.
    - `skin/camera/`: numbers only, with server range checks.
    - `me/profile/`: GET for the profile plus the regenerated routine, DELETE to remove it.
  - Protections:
    - The JSON body is capped at 64 KB.
    - A per-email login throttle.
    - The token is revoked on a password change or deactivation.
    - `NUM_PROXIES` is set.
    - The docs are only served when `DJANGO_API_DOCS` is on.
  - The web form still works the same. API results equal the web flow (tested).
- **Tests:** 48 API tests.
- **Reviewers:** django and security: all findings applied.
- **Open, deferred:**
  - Tokens never expire (move to knox or JWT before the Android app ships).
  - The throttle cache is LocMem, per process (use Redis when there is more than one instance).
  - A typed analyze response schema, plus `spectacular --validate` in CI.
  - Move the private `skin.views` helpers into `skin/services.py`.
  - CGNAT on Bangladeshi mobile networks may make per-IP limits tight.
  - Security review M3: 5 bad logins for a known email lock that email out of API login for 15 minutes. This is an accepted trade-off. A better key would be (email, IP).
  - Security review L4: an automatic password-hash upgrade at web login also revokes the API token.

## 6. FC-2: on-device face measurements: `840c7f2` (+ `8c664fb`)
- **Changes:**
  - Pure JS (`static/skin/camera/measure.js`, UMD) computes:
    - sRGB→CIELAB colour conversion;
    - region polygons from MediaPipe landmarks (T-zone, both cheeks, both under-eyes);
    - the shine fraction;
    - cheek-minus-T-zone a* (redness);
    - cheek-minus-under-eye L* (lightness);
    - the cheek L* spread;
    - the quality numbers (brightness, sharpness, pose, face size).
  - The server (`skin/camera.py`) range-checks every number, re-applies the quality gate and turns the numbers into bands.
  - **Only the numbers are sent**, through `POST /api/v1/skin/camera/`. The photo never leaves the phone.
- **Tests:**
  - 21 node tests on synthetic images. There are no photos of people in the repo.
  - A CI `js` job.
  - Server tests, including Python/JS parity checks on the version, limits, messages and keys.
- **Reviewers:** typescript: BLOCK until H1 and H2 were fixed. Fixed in `8c664fb`, together with H3, M1–M8 and the test gaps:
  - Pitch, composed-rotation and scaled-matrix pose tests.
  - Angles folded so a flipped model still reads as frontal.
  - Aspect-aware roll.
  - The face must be fully in the frame.
  - One frame width for the live check and the shot.
  - **The shine threshold is now relative, so it works on brown skin.** There is a brown-skin test.
- **⚠️ Provisional thresholds:**
  - Redness is harder for a camera to see on brown skin, so the redness thresholds (3 / 6 a*) are likely too high for most users. Expect false negatives.
  - The thresholds for the other signals are provisional too, and none has been checked on real faces.
  - FC-5 is the plan to tune them.
- **Open:**
  - Draw the region hulls on real, consented faces (hair, hijab and brows near the forehead region).
  - Calibrate the sharpness limit on real phones.
  - Check the pose matrix on a real device.

## 7. FC-1: camera capture: `b999434` (+ `8c664fb`)
- **Changes:**
  - A start screen with three modes: camera + questions (recommended), camera + 3 questions, and questions only.
  - MediaPipe Face Landmarker 0.10.14, loaded from a pinned CDN build only in camera modes.
  - An oval overlay with hints for light, distance, looking straight and no makeup.
  - The quality gate rejects dark, blurry and angled shots with a clear message, and also faces partly out of frame.
  - A photo-upload fallback, read on the phone only: the input has no name and is never submitted.
  - Camera mode asks `after_wash`, `reaction` and `age_group`, plus the optional pregnancy question.
  - After the review:
    - A start/stop race no longer leaves the camera on. The fix uses a generation counter and stops the tracks; the camera also stops on `pagehide` and when the page is hidden.
    - "Take it again" (retake).
    - Separate messages for a refused camera permission and an unavailable model.
    - Keyboard-reachable upload.
    - "Change how I start".
    - A safe `?mode=` lookup.
- **Tests:** 9 Django tests for the start screen, the camera-mode form and the privacy guardrails (one network call, upload never named).
- **Reviewers:** typescript: findings applied (see item 6).
- **Open:**
  - Self-host the MediaPipe bundle, WASM and model under `static/` and add a CSP (`connect-src 'self'`). A dynamic `import()` cannot use SRI, and self-hosting makes "the photo never leaves the phone" enforceable (security review L6, typescript review M10).
  - Behavioural JS tests for `capture.js`. Today the tests are source-level guardrails.
  - Hint colour contrast.

## 8. FC-4: camera fusion: `7d29abe` (+ `7177275`)
- **Changes:**
  - A `camera` signal source in `skin/logic.py`, which stays pure: no models, and a test checks this. Its own weights are mild +1 and marked +2, below the user's own choices (+3). Mapping: oiliness → oiliness, redness → sensitivity, dark circles → dark_circles, uneven tone → pigmentation.
  - In camera + 3 questions mode, the photo's shine stands in for the after-hours answer.
  - Disagreements between the photo and the answers show on the confirm screen ("Your photo shows more shine than you described. Keep or change?"). The options are "Use what the photo shows", which re-posts every answer with the photo's value, or carrying on to keep the answer.
  - Each disagreement lowers the SA-2 confidence by 15 and is listed in its reasons.
  - The bands (never the photo) are saved in `raw_input`, so a saved routine regenerates the same way.
  - API analyze accepts the bands. `after_hours` is optional only when `camera_oiliness` is sent.
- **Tests:** 20 fusion tests:
  - weights;
  - bad bands ignored;
  - disagreement scoring and confidence;
  - camera-mode end to end (web and API);
  - the re-post form end to end;
  - a spoofed internal flag;
  - regeneration.
- **Corpus:** 265 → 282 (FC4-001 to FC4-017). New checkers: `camera_used`, `camera_after_hours`, `camera_disagreements` and `confidence_score`.
- **Reviewers:**
  - django: no CRITICAL or HIGH. M1 fixed: a POSTed `after_hours_source` is ignored. L1 fixed: the redness card keeps the answers. Test gaps closed.
  - healthcare: **NEEDS FIXES** (two HIGH). Applied in `7177275`, all in the cautious direction:
    - **H1:** camera readings could crowd the user's own reported reactivity out of the top three and unlock a salicylic acid cleanser on reactive skin. Now sensitivity stays in the top three when the user reports redness or burning, or the photo shows redness (FC4-014).
    - **H2:** in camera mode one shine reading was counted up to three times. Now the stand-in is **capped at `oily_tzone`**, its shine is not added again as a concern, and camera mode no longer defaults pores to "visible", which had invented a Congested state (FC4-015). FC4-001's expectation changed from Oily to Combination, with the reason in the triage file.
    - **M3:** camera oil no longer moves the oil-based safety gates (barrier-damage acne, the flaky gate, acne without signals) (FC4-016).
    - **M4:** a disagreeing redness reading still adds the mild weight instead of nothing (FC4-017). The redness card now offers "My skin does react a little" and keeps every answer.
    - **M6:** "Use what the photo shows" suggests at most `oily_tzone`. The card adds "Shine can also come from moisturiser, sunscreen, sweat or a bright lamp."
    - **L8:** copy now says "not picked up" instead of "not seen", plus the reviewer's line about medium and deeper skin tones.
- **Open (clinical or owner, not applied):**
  1. **Should camera bands affect the routine at all before FC-5 validates them** (healthcare issue 7)? The alternative is display-only (weight 0), or using them only in the cautious direction (sensitivity, dark circles).
  2. The stand-in mapping and its cap (marked → `oily_tzone`) need confirmation from the owner and a dermatologist.
  3. Camera mode cannot express dry skin, because no shine maps to "normal" (issue 5). Should it ask the after-hours question when shine is none or the skin feels tight after washing?
  4. Wording for "uneven tone" and "under-eye darkness", so nothing reads as fairness or lightening pressure (issue 8).
  5. In camera mode the confidence card says "you skipped: pores, flaky, experience" for questions that were never asked, and the stand-in has no confidence penalty of its own (issue 9). Which wording and penalty?
  6. A real red-flag case alongside camera input (FC4-013 covers only pregnancy).
  7. Not tied to the camera: the salicylic acid cleanser is not gated on `reaction_safe` (issue 1b). That would change non-camera routines, so it is left for a clinical decision.

## 9. FC-3: optional AI read, built but off: `b2b4b56` (+ `ee9bbf7`, `e08ae1c`)
- **Changes:**
  - `skin/face_ai.py`: the feature is on only when `FACE_AI_ENABLED` is true **and** a client class is configured in `FACE_AI_CLIENT`. Both default to off or empty, and no client exists.
  - Its own consent checkbox: unticked, unnamed, and shown only when the feature is on.
  - A strict reply schema: exactly `acne_band`, `dark_spots`, `shine`, `redness` and `under_eye`, each `{value: enum, confidence: 0..1}`. Anything else is rejected and nothing from it is used.
  - `POST /api/v1/skin/face-ai/` returns 404 while off. When on, it is for signed-in users only and throttled at 20/hour. It refuses an oversized body from Content-Length before parsing, uses only the in-memory upload handler (nothing is written to disk), and checks the file signature against the declared type.
  - Provider errors are never echoed; only the class name is logged. A misconfigured client returns 503.
  - The photo is never stored anywhere.
- **Tests:** 20 tests with a fake client: schema strictness, off by default, the flag alone not enough, consent, size and type, in-memory upload, error leaks and sign-in. **No real API was called.**
- **Reviewers:**
  - django: one HIGH (an oversized body was read in full) and four MEDIUM. All fixed in `ee9bbf7`.
  - security: M1 (public endpoint, so paid spend) fixed in `e08ae1c`. L1 and L2 were already fixed.
- **Open (owner, before ever turning it on):**
  - Choice of provider, cost, data-processing terms and region.
  - A client with a timeout of 20 s or less.
  - A global daily cap (Redis or DB).
  - Downscale photos on the phone to under 2 MB.
  - The phone-side JS to send the photo. Not built: only the consent UI exists.
  - Whether to compare its output against the FC-5 dermatologist grades first.

## 10. FC-5: validation plan: `2a992f8`
- `docs/research/FC-5-validation-plan.md` covers:
  - Blind grading by a BMDC dermatologist.
  - 150+ beta users across Fitzpatrick skin types III–VI, on at least 5 phone models.
  - Separate photo-donation consent in Bangla and English, with withdrawal and at most 12 months' retention.
  - Weighted kappa and test-retest ICC agreement measures, overall and per skin-tone group, with a fairness gap of at most 0.1.
  - Redness tuned for few false negatives.
  - An acceptance bar per signal, plus timeline and cost.
- No code.
- **Open:** the plan's section 8 lists them: display-only until validated, whether to ask skin tone, dermatologist and storage choice, ethics review, and FC-3's role.

---

## Security review, whole diff
**security-reviewer: no CRITICAL or HIGH.**

**Fixed this sprint:**
- M1: FC-3 is for signed-in users only.
- L1: provider text could leak.
- L2: the content type was trusted.

**Still open:**
- M2: NUM_PROXIES behind a CDN (item 4).
- M3: per-email login lockout (accepted; item 5).
- **M4: anonymous web confirmations are not rate-limited.** A script can fill the database with consented anonymous rows; the 90-day purge runs only on start. Fix: a per-IP limit on `/skin/confirm/`, or don't save anonymous profiles.
  - Note: the API never stores anonymous results, but the **web confirm flow does**, with consent. The privacy text should say so.
- L3: shared-phone claim at login (item 3).
- L4: hash upgrade revokes the token (item 5).
- **L5 (not this sprint):** `app/face_photos/862186.png` and `app/body_photos/862186.png` are committed from an older commit. The owner should confirm they are not real people; if they are test uploads, remove them and git-ignore the folders.
- L6: self-host MediaPipe and add a CSP (item 7).

**Confirmed fine:**
- No IDOR on `me/profile`.
- CSRF works for session API calls from the camera page.
- No mass assignment (the `raw_input` allow-list).
- No XSS in the hidden-field re-posts or the camera result.
- No open redirects.
- No path that writes a photo or pixels anywhere.

## All open questions (combined)
1. **Camera bands and routines before FC-5:** display-only, cautious-only, or as now (FC-4 issue 7)?
2. Camera stand-in mapping and cap; dry skin in camera mode; confidence wording and penalty in camera mode (FC-4 items 2, 3 and 5).
3. Gate the salicylic acid cleanser on `reaction_safe` (FC-4 item 7). This would change non-camera routines.
4. E-15 synonym list (Bangla and Banglish, "expecting", "trying to conceive").
5. Legacy profiles without consent: keep, ask again, or delete?
6. Purge schedule: the paid Render cron, or keep purging on start.
7. Shared-phone claim at login: ask or keep silent?
8. Rate limit, or no storage, for anonymous web confirmations (security M4).
9. HSTS and SSL redirect, `DJANGO_NUM_PROXIES` behind a CDN, public API docs.
10. Token expiry before Android ships (knox or JWT); Redis for throttles.
11. Self-host MediaPipe and add a CSP.
12. FC-3 provider and costs, before it is ever turned on.
13. FC-5 decisions (plan section 8).
14. Old committed photos in `app/face_photos/` and `app/body_photos/`.
15. SA-1 matrix: still not regenerated after the Sprint 2 engine changes. Regenerate before the next clinical review.

## CI
- **PR:** https://github.com/omarfarukhridoy40/Fashion-AI/pull/3 (open, not merged).
- **Run** `48319255715`, from `gh pr checks 3 --watch`:
  - **django: pass** (56 s). This runs `check`, `makemigrations --check`, flake8 and the full test suite on Postgres.
  - **docker: pass** (29 s).
  - **js: success per the job record** (`conclusion: success`, completed at 14:03:34 UTC). GitHub still lists its status as `in_progress`, so `gh pr checks` shows it as "pending". The run itself is `completed`. This is stale state on GitHub's side, not a failure, and the job log was not yet available to confirm the test count.
  - Locally, `node --test app/skin/tests/js/measure.test.js` passes 21/21.
- This report commit triggers a new run; check that the PR shows all three green before merging.
