# Sprint 3 report: platform, Bangla and the Sprint 2 decisions

## 0. Docs setup: `b8428bb`
## 1. C-1 (part): `ceee612` — deleted app/face_photos, app/body_photos (one wallpaper png each); git-ignored. Gate 314 tests, corpus 282.
## 2. E-16: `e38f6f9` — REACTIVE_CLEANSER + note for redness/burning in _build_standard_routine. 6 unit tests; corpus 282 -> 287 (E16-001..005). No existing expectation changed. burning never reaches the oily branch today (probe of 1,440 answer sets) so the gate is defensive + unit-tested. Reviewers: pending.
   django-reviewer E-16: APPROVE; M1 burning test near-vacuous (check all steps/phases), M2 camera path untested (fine+marked redness), L3 note wording 'reacts easily', L4 negative tests dehydrated/sensitive. Follow-up pending.
   healthcare-reviewer E-16: NEEDS FIXES — H1 next goal 'maintenance BHA toner' for reactive users; M2 goal roadmap (pore_minimizing) BHA for reactive; L3 lactic acid next goal; M4 corpus gaps; L5 step text repeats note; L6 avoid list.
   Follow-up commit applied: H1 (REACTIVE_NEXT_GOAL swap), M2 (goal roadmap drops acid sentences/ingredients for reactive users — applied (cautious), owner to confirm), L3 (lactic acid covered by pattern), L5 (cleanser text shortened, note has "A doctor can add one back later"), django M1/M2/L3. NOT applied: L6 (avoid-list entry for acid cleansers: content change, listed for owner). Corpus 289. Tests 323.
## 3. CAM-1: `1f46272` — CAMERA_SCORING_SIGNALS=(redness,); CAMERA_STAND_IN_BANDS mild/marked only; run_skin_engine runs core twice when camera used and falls back to the camera-free routine (+CAMERA_CAUTIOUS_NOTE, camera.cautious_fallback) if the camera run's starting keys add a non-gentle key (PROVISIONAL: phased Phase 1 = starting keys). "Not sure" (unsure) on after_wash, after_hours, pores, flaky, reaction, experience, sun_exposure: skipped penalty -10, reason "You weren't sure about", suggest_face_scan; required ones scored neutral (PROVISIONAL). QuizStepCount + POST /api/v1/metrics/quiz-step/ (no auth, cookie-free, allow-list, 200/h/IP), server bumps confirm/result; admin read-only. Client: camera mode adds step 2 when camera_oiliness none. Tests 341 (test_cam1 18, 1 skipped: no answer set where the stand-in alone adds an active — guard is defensive). Corpus 289 -> 296 (CAM1-001..007); FC4-002/010/011 triaged. Reviewers: pending (healthcare, django+JS).
   django-reviewer CAM-1: APPROVE WITH WARNINGS — H1 quiz_step falls into shared AnonRateThrottle (set throttle_classes=[ScopedRateThrottle]); M2 bump() unguarded (500 on DB hiccup); M3 counts inflated by reposts (indicative only); L4 bump query count/imports; L5 schema advertises confirm/result; L6 reuse _normalize_input in guard; L8 JS stale after_hours after retake. Follow-up pending.
   healthcare-reviewer CAM-1: NEEDS FIXES — H1 Phase-1-only comparison let photo redness bring later-phase actives (azelaic acid); M2 Not sure on both skin-type questions still "high"; M3 self-tests couldn't fail, fallback untested; L4 sun exposure Not sure cost nothing; L5 guard failed open; L6 less shine suggested "normal"; NEEDS REVIEW (owner) #7: Not sure on reaction defaults to "slight", which keeps the salicylic acid cleanser.
   Follow-up `910a81c`: all healthcare findings H1–L6 and django H1/M2/L4/L5/L6/L8 applied (M3: model comment "indicative only"). The guard now compares every phase (`_all_keys`) and fails closed. Confidence is capped at moderate with a "best guess" reason. Less shine shows the message only (no swap button). Real guard tests: wrapper vs the unguarded core, a forced fallback via mock, fail-closed. Corpus 296 -> 299 (CAM1-008..010); FC4-017 and CAM1-007 triaged in writing (photo redness no longer keeps "sensitivity" when that would bring azelaic acid; the camera-free routine plus the cautious note is used). Tests 359.
   **Open (owner + dermatologist):** (a) healthcare #7, the reaction default for "Not sure"; (b) PROVISIONAL: for photo redness, full camera-free routine vs a barrier-first plan with the later actives removed.
## 4. S-11 + S-12: `0d01eaf` — `UserSkinProfile.has_consent`; dashboard consent card (consent_needed) and POST /skin/consent/ (`give_consent`, `stamp_consent` stamps only this user's rows that lack consent); my_routine redirects and `_regenerate_result` returns None without consent; API GET me/profile returns `consent_required`, and POST /api/v1/me/profile/consent/ {"consent": true}. S-12: `skin/throttles.py` AnonymousSaveThrottle (scope anon_web_save, keyed on DRF get_ident/NUM_PROXIES): over the limit the result is shown with a "not saved" note. Privacy text: "kept for 90 days and then deleted". CONSENT_VERSION 2026-12-2. Tests 351 (test_s11_s12 10). Corpus 296 (unchanged).
   django-reviewer S-11/S-12: APPROVE WITH FIXES — M1 LocMem cache = per-process count (ARC-1); M2 NUM_PROXIES and Bangladeshi mobile CGNAT; M3/M4 missing consent-scope, auth and CSRF tests; L1 start_routine on a no-consent profile; L2 silent redirect; L4 admin filter; L5 test phone collision; L6/L7 noted.
   Bug found by the new tests, fixed separately `ac7004e`: no LOGIN_URL, so every @login_required page sent signed-out users to /accounts/login/ (a 404). Failing test first (user/tests.py).
   Follow-up `161a42c`: M2 limit raised to **60/hour (PROVISIONAL**, CGNAT) plus a proxy test; M3/M4 tests; L1, L2, L4, L5. M1 is handled by ARC-1 (shared cache). Not done: L7 (claim-at-registration test), noted. Tests 369. Corpus 299.
   CAM-1 healthcare re-review: all six findings FIXED. New: MEDIUM (needs the owner and the dermatologist): the fallback drops the barrier-first plan the red photo caused, so a "fine" reactor with marked photo redness gets the full camera-free routine. LOW: when the shine stand-in falls back, the skin type comes from an assumed "normal" after-hours answer. LOW: H1 test conditional. Follow-up `8597710`: a gentle-start redness note on fallback (patch test, 2–3 nights a week), the test made unconditional, corpus notes_include. The barrier-first alternative is NOT built (clinical call): **open question**.
## 5. OPS-1: `e0ad0cc` — the Render host goes into ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS (no duplicates); SSL redirect on by default when RENDER=true; `DJANGO_HSTS` off/short (3600)/full (1 year), exact seconds win; `DJANGO_ENVIRONMENT` development/staging/production (validated); API docs on staging; render.yaml: staging, HSTS off, NUM_PROXIES 1. Tests 373. Corpus 299.
   django-reviewer OPS-1: APPROVE WITH FIXES — M1 docs on for "development" without DEBUG; M2 tests asserted values only; L3 negative HSTS seconds; L4/L5 comments. Follow-up `fe4b757`: all applied. Tests 378. **Owner step:** once HTTPS works on staging, set DJANGO_HSTS=short, then full.
## 6. ARC-1: `5c51525` — CACHES from env: Redis when REDIS_URL is set, the database cache otherwise, LocMem with DEBUG; DJANGO_CACHE overrides; CI uses LocMem; render runs createcachetable; `redis` added to requirements, imported only when configured. Content-version invalidation in `skin/content_cache.py` (imports no models): db_access keys carry the version; post_save/post_delete on all 12 content models; content_sync/load_initial_data bump. **Bugs fixed, failing tests first:** the admin cleared `plain_text_keywords` while the key is `_v2` (keyword edits stale for up to an hour); deletes never cleared the cache. Tests 385. Corpus 299.
   django-reviewer ARC-1: APPROVE WITH FIXES. H1 createcachetable ran after migrate (a data migration's bump would abort). H2 the version was read once per getter (≈18 gets per run). M3 incr on the database cache isn't atomic. M4 a bump storm per row. M5 database-cache culling. M6 bulk writes skip the signals. Plus test gaps.
   Follow-up `16681ff`: all applied. ContentVersionMiddleware gives one version read per request. A bump is max(old+1, now ms) inside a savepoint, logged and never raised. The after-commit bump is queued once per transaction. MAX_ENTRIES is 10000. A comment covers bulk writes. Tests cover CONTENT_MODELS completeness, the after-commit bump, the database cache and the shared throttle cache. Not done: single-flight rebuild after a bump (acceptable at this scale). Redis eviction policy: an **owner step** when Redis is added (`noeviction` or `volatile-lru`). Tests 391.
## 7. ARC-2: `ee380ab` — gunicorn.conf.py (2×4 gthread, max-requests 1000±100, timeout 30; render uses it); indexes (session_key, -created_at, partial anonymous updated_at for the purge; migration 0012); query budgets (result ≤ 10, dashboard ≤ 8, API analyze ≤ 6); RequestTimingMiddleware + slow log (> 500 ms; route pattern only, never values); Sentry via SENTRY_DSN only (sentry-sdk in requirements; bodies, cookies, headers, query strings and user details scrubbed); `core/outbound.py` (3 s/20 s, 2 retries for safe calls, breaker 5 failures/60 s → open 30 s, generic user message); `Idempotency-Key` on POST /api/v1/skin/analyze/ (replay 24 h; 422 different body; 409 in flight). Tests 413. Corpus 299.
   **Performance (dev DB, warm content cache, 20 runs):** API analyze — 1 query, p50 2.7 ms, p95 3.6 ms; web quiz POST to the confirm screen — 2 queries, p50 8.5 ms, p95 9.4 ms. Targets: < 300 ms (API), < 200 ms (pages). The dev database was behind; migrated locally (0009–0012). The hardened QuizStepCount.bump logged instead of failing on the missing table.
   Not done: browser Sentry (needs the SDK from a CDN, decided with ARC-3's CSP); background jobs (no Redis yet, ARCHITECTURE §4).
   **django-reviewer: APPROVE WITH FIXES.** Follow-up `5573606`:
   - H1: Sentry dropped frame locals, source context, request bodies, breadcrumbs and extra, and scrubbed transactions.
   - H2: idempotency re-checks after taking the lock (race).
   - H3: outbound calls get a 25 s total deadline.
   - M4: every value of multi-value form fields is fingerprinted.
   - M5: answers are kept 1 h, not 24 h.
   - M6: budget on the database cache. It found a real cost: 30 queries per API call. It's now 20, because of a per-process content copy keyed by the content version (content reads 14 → 1). The other 18 are DRF throttle writes, 6 per scope, which Redis removes.
   - L9: https only.
   - L10: 408/429 are retried, and answers are capped at 5 MB.

   Tests 422.
   **Not applied:**
   - M7, concurrent index builds. `AddIndexConcurrently` can't be reversed inside the migration tests' transaction, and the table is small before launch. Noted in the migration for future large tables.
   - L12, duplicate django log lines under DEBUG (cosmetic).
   - M8, `NUM_PROXIES` must match the proxies. Noted in the code.
   **Owner step:** set `REDIS_URL` on production (free tier) to drop the throttle queries.

## 8. ARC-3: `277ca5f` (+ fix `cebefb6`)

**What changed**
- Inline CSS and JS moved to static files (C-5):
  - 10 stylesheets in `static/css/`;
  - the quiz script in `static/skin/quiz.js`;
  - inline handlers moved to `static/js/site.js` (`data-confirm`, `data-alert`).
  - A test enforces "no inline script or handlers, no `<style>`".
- PWA:
  - `manifest.webmanifest`, with generated rose/cream icons (no photos);
  - a service worker at `/sw.js` (root scope, `no-cache`). It caches `/static/` only: cache-first for `/static/vendor/`, refresh-in-background for the rest. It never caches pages or API answers (health data).
- MediaPipe:
  - `manage.py fetch_mediapipe` runs in render's build. It checks the npm sha512, writes only the bundle, the wasm and the model to fixed names, and the model hash can be pinned with `MEDIAPIPE_MODEL_SHA256`.
  - If the network is down, the build warns and the camera uses the CDN.
  - The page passes the URLs to capture.js. The files still load only when a camera mode is picked.
- CSP middleware:
  - `DJANGO_CSP` = enforce (default), report or off;
  - `script-src 'self' 'wasm-unsafe-eval'`, plus the CDN only while MediaPipe isn't self-hosted;
  - `frame-ancestors 'none'`, `object-src 'none'`;
  - admin and API docs are exempt.

**Fix `cebefb6`:** a content version re-created after an eviction could repeat the old number within the same millisecond. The existing test failed once reads got faster.

**Tests:** 437. **Corpus:** 299.

**Checked in the browser pane (dev server):**
- quiz, home and login render from the external CSS, with no console errors;
- the CSP header is enforced and the admin is exempt;
- the service worker is registered with scope `/`, and the manifest loads;
- MediaPipe FaceLandmarker loaded from the CDN under the enforced CSP with no violations: **8.6 s cold** on the dev machine.

**PROVISIONAL:**
- `style-src` keeps `'unsafe-inline'` (about 100 `style=""` attributes remain; moving them is follow-up work);
- no offline page.

**Owner steps:**
- after the first build that has network, pin `MEDIAPIPE_MODEL_SHA256` (the build log prints it);
- check the camera on a real phone on staging.
   **typescript-reviewer: WARN** (service worker), **django-reviewer: APPROVE WITH FIXES**. Follow-up `30bb50a`:
   - Service worker: network-first for static files; cache-first only for `/static/vendor/`; only full same-origin 200s are stored, under `waitUntil`; `Response.error()` offline; cache trimmed to 80 entries.
   - `fetch_mediapipe`: strips source-map comments (manifest storage), catches `HTTPException`, and swaps in the files atomically via a `.partial` folder.
   - `.mjs` and `.webmanifest` MIME types are registered.
   - The CSP is sent on HTML responses only.

   Tests 447.
   **Not applied:**
   - django M3: hardcoding the face-model sha256 needs a download. It stays the `MEDIAPIPE_MODEL_SHA256` owner step.
   - `--strict` in render: once that sha is trusted, an owner step.

## 9. AI-0: `71bdf69`

**What changed**
- The `ai/` app per ARCHITECTURE §5, with the fake provider only.
- Models and admin:
  - `AITask`: provider/model and fallback; a per-task switch; prompt and schema versions; photo and personal-data rules; a per-user daily limit; a monthly budget for paid providers that switches the task off; the key only by env var name.
  - `AICallLog`: no content; the caller as an HMAC.
  - `Suggestion` review queue, with approve/reject actions.
- `run_task` service: `AI_ENABLED` is the global switch, with no query while it's off. It tries the fallback provider, validates the output and never returns provider text.
- FC-3 moved onto it as the `face_read` task (off; data migration). `FACE_AI_ENABLED`/`FACE_AI_CLIENT` are replaced by `AI_ENABLED`, and the daily limit returns 429.

**Tests:** 462. **Corpus:** 299.

**PROVISIONAL:**
- Approving a Suggestion records the decision only. Appliers come with the first real content task.
- No new `/api/v1/` endpoint: this is infrastructure, and the face read keeps `/api/v1/skin/face-ai/`.

**django-reviewer: BLOCK** (HIGH, cheap). Follow-up `840062c`:
   - H1: paid calls lock the task row and reserve their estimated cost before running, so there is no overshoot. Over budget falls back to a free provider.
   - H2: the call log can't be deleted and it PROTECTs its task.
   - H3: Suggestion decisions only via permission-checked actions, each written to the admin log.
   - M4: the daily limit counts successful calls only; the "limit" row is logged once a day; days are Dhaka time.
   - M5: composite indexes, plus `purge_ai_logs` (90 days, runs on start).
   - M6: the task cache holds plain values and is cleared on commit.
   - M7: re-enabling clears the budget note.
   - M8: `api_key_env` must be `AI_KEY_*`.
   - L9: the subject HMAC has its own key purpose.
   - L10: `get_or_create` in the data migration.

   Tests 481. **Owner note:** the old `FACE_AI_ENABLED`/`FACE_AI_CLIENT` env vars are now ignored; use `AI_ENABLED` plus the admin task.

## 10. I18N-1: `af18b5b`, follow-up `1d534b8`

**What changed**
- `LocaleMiddleware`, `LANGUAGES` en/bn, `LOCALE_PATHS`, the i18n context processor.
- `set_language` at `/i18n/setlang/`. An English / বাংলা switch in the main nav and on the questionnaire. It shows on the confirm and result pages only when they are GET pages, because those pages answer a POST.
- Every user-facing string wrapped:
  - templates: home, login, register, dashboard, questionnaire, confirm, result;
  - forms and messages;
  - API error details;
  - camera quality and validation messages;
  - face AI input errors.
- `quiz.js` and `capture.js` use the JS catalogue (`/jsi18n/`, cached an hour per language, keyed by the catalogue hash) and fall back to English if it doesn't load.
- The API answers in the request's `Accept-Language`.
- Bangla drafts for all 391 strings are in `docs/review/bangla-review.md`. 15 are flagged CLINICAL. The compiled `.mo` files are committed, because CI and Render have no gettext; the image now has it.

**Tests:** 496 (+15 in `core/test_i18n.py`):
- no empty Bangla, and placeholders and tags match;
- `.mo` matches `.po`;
- English is the default;
- the switch, its redirect safety and its HttpOnly cookie;
- the Bangla questionnaire, including the pregnancy step;
- the JS catalogue, cached per language;
- the API `Accept-Language`;
- English fallback;
- each review fix.

**Corpus:** 299 (no engine change).

**Reviews**
- **django-reviewer:** APPROVE WITH NITS. Fixed: the placeholder, the camera and face AI errors, the signup field labels, the switch on POST pages, the test assertions, a per-language cache test, and the cookie Secure/HttpOnly flags.
- **typescript-reviewer:** HIGH. The live camera hints came from `measure.js` in English. They now go through `qualityText()` with the same msgids as `camera.py`. Also fixed: `quiz.js` is wrapped in a function, and `_fmt` keeps unknown placeholders.
- **healthcare-reviewer:** APPROVE WITH FIXES. All 11 findings applied:
  - MUST: "Dark circles" was the same Bangla as "dark spots".
  - MUST: the purge warning said "Do not stop" with no exception. It now says to stop and see a doctor on burning, swelling, a rash, or worsening after 4 weeks (English and Bangla).
  - SHOULD: the disclaimer, the pregnancy question (Step 12 is now "Pregnancy & breastfeeding"), the conflict and barrier wording, glosses for "actives", "dehydration" and "lipid", UV and pigmentation, the camera redness hedges, and the Banglish repeats.

**PROVISIONAL**
- The purge warning's safety exception. A clinician should confirm the 4-week line.
- All Bangla are machine drafts awaiting a native reviewer.
- Digits in JS-built text (step counter) stay Latin.
- The legacy `body_profile` templates are not translated. They are not linked from any live page; Fashion (Sprint 4) replaces them.

**Open questions**
- Should "trying to conceive" be asked in Step 12? Retinoids are usually stopped before conception too (healthcare reviewer). I18N-2 adds the words to the free-text pregnancy detection.
- Should the consent text say that answers kept by signing in later are not deleted after 90 days?

## 11. I18N-2: `9570173`, follow-up `e8b980d`

**What changed**
- The engine stays pure and English, so the corpus is unchanged. `skin/localize.py` translates a **copy** of the result at the view/API layer, after saving:
  - Engine sentences go through gettext. `engine_msgids.py` is generated from logic/routine/goals/masks by `sync_engine_text`. f-strings become `%(name)s` patterns, and joined text is translated sentence by sentence.
  - DB content goes through new `*_bn` columns (migration 0013). They are filled from `content_bangla.py` by `load_initial_data` and data migration 0014, and cached per content version.
  - Codes (skin type, mode, keys, links) are never translated. A test proves the skipped keys keep their English values.
- `skin_label` template filter for codes on the confirm, result and dashboard pages, including step types.
- The API follows `Accept-Language`. The idempotency fingerprint includes the language: the same key in another language is a 422, not an English replay.
- Bangla and Banglish free-text keywords (pregnancy, red flags, concerns), matched in NFC. Bangla case endings (য়, র, এর, ের, তে, কে, টা, টি, গুলো, গুলি, দের) are folded on both sides of the match, like English plurals.
- **Healthcare follow-up:**
  - Bangla red-flag words now land in the same families as English ones (infection, severe acne, prescription, skin condition, fungal), so Bangla users get the same family advice. মুখ ফুলে / মুখ ফোলা / ঠোঁট ফুলে / শ্বাসকষ্ট show the swollen-face emergency line.
  - More pregnancy, breastfeeding, trying-to-conceive, pitted-scar and spelling-variant keywords.
  - Codes inside sentences are translated ("Pores are very visible", "'acne' in top concerns").
- **Data migration 0015 plus `load_initial_data`** (English content, PROVISIONAL, clinician to confirm):
  - The sunscreen caution now says UV gets through cloud and car windows. It used to say sunscreen "works through" them.
  - The acne timeline gets the stop-and-see-a-doctor exception.
  - The dark-circles caffeine sentence no longer says caffeine helps a hollow under the eye.
  - Bangla wording fixes: apply cold, congestion, scars, sebum, oiliness, shine, prescription.
- **Django follow-up:**
  - Bangla fields are in every admin form and inline.
  - Changing the English blanks stale Bangla (pre_save), so it falls back to English instead of showing an old translation.
  - `--update` keeps reviewer Bangla.
  - 0014 uses a frozen field list.
  - `fill_bangla` uses `bulk_update`.
  - The content map covers active rows only.
  - Lookup tables are built once under a lock; the newest two are kept.
- **Drafts:** 280 engine and 215 content Bangla drafts (PROVISIONAL) are in `docs/review/bangla-review.md`, section I18N-2; 441 interface plus 496 result rows in total.

**Tests:** 522, from `test_localize.py`, `test_content_sync.py` and others:
- the msgids are up to date;
- every sentence and content text has Bangla;
- codes are kept;
- the standard, phased and corpus-sample results are all Bangla apart from ingredient names;
- Bangla keywords and case endings;
- Bangla red-flag families and the emergency line;
- pregnancy words;
- eye puffiness is not a red flag;
- pages and the API;
- admin fields;
- stale-Bangla blanking.

**Corpus:** 299 (no expectation changed). Coverage on every 10th corpus case: 93.9% of display strings are Bangla. Every remaining English string is an ingredient name.

**Performance:** `localize()` takes 1.9 ms warm and about 100 ms cold (first build of the lookup tables per language and content version), against 1.1 ms for the engine.

**Reviews**
- **django-reviewer:** H1–H2 and M1–M6 fixed (see the follow-up commit).
  - Not done: L4 keyword false positives (দাগ, উজ্জ্বলতা); ZWJ/ZWNJ inside words. Both are noted for the next keyword pass.
- **healthcare-reviewer:** BLOCK on the Bangla free-text path, now lifted: M1 (red-flag families), M2 (case endings) and the required keywords are in, with tests.
  - M3–M6 and the wording fixes are applied.
  - The English claims listed under open questions are for the clinician.

**PROVISIONAL**
- All Bangla (machine drafts, native review pending).
- The three English content fixes in 0015.
- The Bangla red-flag word lists.

**Open questions (owner / clinician)**
- Red flags for a changing mole or a sore that doesn't heal: should they be added?
- English claims the healthcare reviewer wants checked:
  - Tranexamic acid "highly effective for Bangladesh skin tones";
  - azelaic acid "the only ingredient that…";
  - "This is reversible" (sensitized barrier);
  - niacinamide "safe across all skin states";
  - the 2–3 hour SPF reapply interval;
  - retinol and "trying to conceive" (the free text now turns on the pregnancy filter; the quiz doesn't ask);
  - the phase-3 sealing facial oil vs AVOID_MAP.

## 12. SA-1b: `f244b46`

**What changed**
- `docs/review/engine_matrix.*` is regenerated after the Sprint 3 engine changes: 434,720 engine runs (414,720 exhaustive, 20,000 sampled, 0 errors), giving 1,959 distinct routines. The phased share is 45.7%.
- Each row has a `signature` (a hash of mode, flags, steps and notes). The doctor's verdict and notes carry over by signature when the sheet is regenerated. They are never written by the export. Rows that disappear are moved to `engine_matrix_orphaned_verdicts.csv`.
- The `ai_prereview` (OK/CHECK) and `ai_prereview_reason` columns are merged at export from `engine_matrix_ai_prereview.csv`. The HTML shows them in blue, marked as not a doctor's verdict.
- "Not sure" answers appear in the random samples.

**The AI pre-review (healthcare-reviewer)**
- **Read one by one:** the 100 most common routines (about 87% of answer sets): 54 CHECK, 46 OK.
- **The rest:** 13 mechanical rules and 8 flagged steps or notes. Each reason says "Read:" or "Rules:".
- **Totals:** 376 OK and 1,583 CHECK (122k and 313k answer sets).
- **Guard rules: 0 rows each.** No pregnancy routine has an unsafe active. No red-flag routine has an active. No phase 1 has an active. No retinol in the morning. No retinol stacked with an acid. No morning routine without SPF. No strong active on reactive skin outside a phased plan.
- **Main findings, for the dermatologist and the next engine item:**
  1. **The phased template ignores skin type.** Dry users get a light or oil-free moisturizer in phase 3, and oily, congested users get a milk cleanser and a rich night cream.
  2. **Acne and comedones are often treated with niacinamide alone.** Pregnant users with acne are never offered azelaic acid, which is pregnancy-safe.
  3. **Acne treatment waits until phase 3 in phased plans.** Confirm the phase lengths and when to escalate to a doctor.
  4. **Wording:**
     - "safe for your reactive skin" is shown to non-reactive users;
     - the tranexamic acid overclaim;
     - "essential for comedones";
     - "dehydrated skin produces more oil";
     - the caffeine eye cream is filed as a serum;
     - the "focuses on prevention" note appears when the engine inferred concerns;
     - the claim that comedones "refill immediately".
  5. Three morning actives are layered in M-0099.
  6. The red-flag referral text is not in the matrix; check it separately.

**Tests:** 6 in `test_export_engine_matrix.py`, including that review columns carry over by signature, the pre-review merges, and the doctor's columns are never written. Corpus 299 (no engine change).

**PROVISIONAL / open questions**
- The pre-review is an AI's reading, not a clinical verdict.
- Findings 1–3 are engine changes. They need the owner's go-ahead and a clinician; they are proposed for after Sprint 5.

## 13. Security review of the Sprint 3 diff: follow-up `db8394e`

**security-reviewer:** no CRITICAL or HIGH findings. Fixed:
- **M1:** expired idempotency answers (API responses with skin results) and rate-limit counters stayed in the database cache table, because Django culls only when the table is full. New `purge_cache` runs on every start. The idempotency docs now say 1 h.
- **M2:** the build runs `fetch_mediapipe --strict`, so production self-hosts MediaPipe instead of falling back to the CDN. Downloads are https-only, including redirects.
- **L1:** Sentry drops exception messages (they can quote input). The type and the stack are kept.
- **L2:** a task with a per-user daily limit refuses anonymous callers, who could never be counted.
- **L8:** a `Permissions-Policy` header: camera for our own pages only; no microphone, location, payment or USB.

**Not changed:**
- **L4:** the face AI size check runs before authentication on purpose: CSRF on session auth can read the body.
- **L5–L7:** notes only (admin hardening, log retention, the CSP's `unsafe-inline` styles, which are already PROVISIONAL).

**Owner questions**
- **M3, proxy topology:** is Render's proxy the only hop? `NUM_PROXIES=1` assumes so; a CDN in front would need 2.
- **Pin the MediaPipe face model hash:** set `MEDIAPIPE_MODEL_SHA256` once the first strict build prints it.

**Tests:** 530 (+8).

## Totals
- 29 commits on `sprint-3/platform` (including this report). Every item and every review follow-up has its own commit.
- Gate on the last commit:
  - flake8, `check` and `makemigrations --check` clean;
  - 530 Python tests and 21 JS tests;
  - corpus 299/299.
- New migrations:
  - skin 0011 (quiz-step counts), 0012 (indexes), 0013–0015 (Bangla columns, Bangla content, review fixes);
  - ai 0001–0002.
