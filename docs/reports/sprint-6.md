# Sprint 6 report: Growth and launch readiness

**Branch:** `sprint-6/growth`, cut from `sprint-5/doctor`. It was pushed with a PR against `main` and is **not merged**. Merge it after Sprints 3, 4 and 5.
**Run:** unattended, 10 December 2026, following `docs/plans/run-sprint-6.md`. Plan: `docs/plans/sprint-6.md`.

**Done when:** each item works on the web and through `/api/v1/` in English and Bangla, with tests, and everything that needs an account stays hidden until its environment variable or admin entry exists.

**Met.**
- Every item has web views and `/api/v1/` endpoints, with Bangla drafts in `docs/review/bangla-review.md`.
- Account-bound features stay off until configured:
  - Google sign-in needs `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`;
  - affiliate tags come from the admin or `AFFILIATE_TAGS`;
  - Trend Picks need TrendItem rows;
  - photos need object storage outside development;
  - the bKash number needs `BKASH_NUMBER`.
- `check --deploy` is clean with production values.

## Totals

| Check | At Sprint 5 end | At Sprint 6 end |
|---|---|---|
| Django tests (Docker gate) | 867 | **1029**, all green |
| JS tests (node) | 26 | 26, all green |
| Skin corpus | 299/299 | **302/302** (SG-1 adds 3 cases) |
| Fashion corpus | 88/88 | 88/88 |
| New migrations | | skin 0017–0019, growth 0001–0002, metrics 0001, user 0002 |
| New dependencies | | `django-allauth[socialaccount]` 65.x, `django-storages[s3]` 1.x (used only when configured); Dockerfile and CI gain fribidi |

Every commit passed the Docker gate first: flake8, `check`, `makemigrations --check`, the full Python suite and the node tests.

## Items

### SG-1 skin goals on the result page: `e9845e8`, follow-up `9f08aa9`
- **What changed:** the quiz no longer asks for goals. The result page offers a goals card instead, which re-runs the plan with the chosen goals.
- **Tests:** 8, and the corpus grows from 299 to 302.
- **Reviews:**
  - django (Warning): fixed M1, M2, L4 and L5.
  - healthcare: fixed 1–4.

### L-4 + P-1 catalogue structure and the logged redirect (no real data): `cccc163`, follow-up `a98e2b8`
- **What changed:**
  - shops (Daraz, brand sites, verified Facebook shops), with a host allowlist per shop;
  - affiliate tags;
  - a CSV import with `--dry-run`;
  - a logged `/go/` redirect, counted once per client and product every 10 minutes.
- **Tests:** 17.
- **Review:** django (Warning): fixed M1–M5 and the LOW findings.

### TR-1 Trend Picks and "Is this viral product right for me?": `db1e376`, follow-up `0af5ba0`
- **What changed:**
  - weekly TrendItem rows with fit conditions;
  - an INCI paste check against the user's saved profile;
  - every spelling of a pregnancy-floor ingredient is caught.
- **Tests:** 17.
- **Reviews:**
  - healthcare (HIGH impact): fixed 1–4, 6, 10 and 12. The rest are clinician decisions, listed below.
  - django: fixed H1–H3 and M1–M4.

### GR-1 shareable cards: `c8b81e5`, follow-up `f1d4c95`
- **What changed:**
  - server-side PNG cards (Pillow, with Bangla shaping through raqm and fribidi) for Skin Type, Suit design and Season Capsule;
  - fixed field whitelists;
  - card values and PNGs are cached;
  - 60 new renders an hour per user and per IP;
  - referral links at `/r/<code>/`.
- **Tests:** 19.
- **Review:** django: fixed H1, M2–M5 and L11.

### GR-2 28-Day Glow Challenge: `87d3bf3`, follow-up `90df8f3`
- **What changed:**
  - daily ticks, a streak, and check-ins on days 7, 14, 21 and 28;
  - optional private progress photos (at most 4), streamed only through an auth-checked view and covered by Delete my data;
  - a "worse" check-in shows stop-and-see-a-doctor advice;
  - a red flag blocks the start;
  - a restart must be confirmed;
  - photos are deleted 90 days after day 28.
- **Tests:** 19.
- **Reviews:**
  - django BLOCK (H1–H3), fixed together with M4, M5, L10 and L12.
  - healthcare: fixed 1–8.

### GR-3 occasion planners and SEO: `6b98ef7`, follow-up `9b61cd9`
- **What changed:**
  - landing pages for Eid look, wedding guest and winter capsule in English (`/occasions/<slug>/`) and Bangla (`/bn/occasions/<slug>/`);
  - meta tags, canonical and hreflang, Open Graph and JSON-LD;
  - `sitemap.xml` (XML-escaped) and `robots.txt`.
- **Tests:** 13.
- **Review:** django BLOCK. The public cache served the signed-in nav. Fixed, with M2, L2 and the M4 tests.

### GR-4 "Sign in with Google": `85a84c9`, follow-up `de2743b`
- **What changed:**
  - django-allauth without the sites framework, using PKCE and a POST-only start;
  - only the Google login and callback, the social error, cancel and signup pages, and redirects for the names allauth reverses (`user/allauth_urls.py`). No allauth email, password or connection pages are exposed;
  - every route returns 404 unless both keys are set;
  - a Google email that matches an existing account is sent back to our login with a message, so there is no takeover;
  - an anonymous analysis joins the Google account;
  - 30 sign-in starts an hour per client;
  - booking SMS is skipped when there is no phone number.
- **Tests:** 15.
- **Review:** django BLOCK (H1 dead end, H2 exposed allauth pages), fixed together with M3–M6.

### L-2 events and metrics: `0eeee21`, follow-up `466e4e7`
- **What changed:**
  - a `metrics` app that stores only an event name, a Bangladesh day and a number, so no personal content can be stored;
  - nine events (quiz started and finished, camera used, "Not sure" answers, result saved, booking made, share card made, product click, trend check);
  - `record()` never raises, and takes a savepoint inside a caller's transaction;
  - no third-party analytics;
  - a staff-only page at `/staff/metrics/` and `GET /api/v1/staff/metrics/`, with 30 or 90 days of counts and the main funnel (labelled approximate);
  - a read-only admin where counts cannot be deleted.
- **Tests:** 8.
- **Review:** django (approve with warnings): fixed H1, L1, L4, and M1–M2 by labelling.
- **Expectation change:** the ARC-2 analyze query budget goes from 20 to 23 under TestCase: one counting UPDATE, plus a savepoint that only exists because TestCase wraps each test in a transaction. The reason is written in the test.

### Launch checklist: `1dc48fe`
- `docs/LAUNCH_CHECKLIST.md` is the owner's to-do list before the soft launch.
- `check --deploy` reports **no issues** with production values. To get there:
  - `DJANGO_ADMINS` is read from the environment;
  - the private bucket is configured from the `PRIVATE_STORAGE_*` variables;
  - each shared choice set has one OpenAPI name;
  - the occasions list has its own operation id.

### Security review of the whole sprint diff: no CRITICAL or HIGH, follow-up `5f28048`
- **M1, rate limits depend on the proxy count:** added to the launch checklist (`DJANGO_NUM_PROXIES` must match the real hops; a shared cache, never locmem with several workers).
- **M2, the upload size check trusted Content-Length:** fixed. `core.uploads.MaxSizeUploadHandler` stops any request whose files pass 16 MB as they stream. 2 tests.
- **M3, email addresses are not verified at password registration**, so a pre-registered address blocks that person's Google sign-in. There is no takeover. This is an account decision for the owner, now on the checklist.
- **LOW:**
  - the affiliate redirect, referral, photo access, share cards, OAuth `next`, JSON-LD and sitemap escaping, the INCI parser limits and the metrics privacy were all confirmed safe;
  - the orphan photo sweep stays a Sprint 7 candidate;
  - pip-audit was added to the checklist.

## PROVISIONAL decisions (simplest reversible option; the owner may change any)

**Skin goals (SG-1)**
- The pregnancy step keeps its internal id `12`.
- No goals card on red-flag results.
- A low-confidence line is shown instead of hiding goals.
- Anonymous goal updates count toward the 60-an-hour anonymous save limit.

**Catalogue (L-4, P-1)**
- `pregnancy_safe` defaults to False, so a pregnant user sees a product only once its row is marked safe.
- The CSV import matches rows by URL.
- Only https shop links are redirected.
- The host allowlist is daraz.com.bd, facebook.com and fb.com, plus any https brand site.

**Trend Picks (TR-1)**
- They need sign-in and a saved profile.
- All retinoids count as retinol, and betaine salicylate counts as salicylic acid.
- A UV-filter salicylate counts as SPF, not BHA.
- An unknown persona or budget never matches a rule.
- 60 trend checks an hour.

**Share cards (GR-1)**
- The fields are a fixed list, and concerns are opt-in.
- A red-flag result gets no skin card.
- Referrals count visits only.
- 60 renders an hour.
- The footer reads "Made with Fashion AI".

**Glow Challenge (GR-2)**
- A check-in stays open for 7 days.
- At most 4 photos.
- A restart deletes the old challenge.
- No ticks after day 28.
- The doctor entry shows on a day-28 "same" or "worse".
- Photos are kept 90 days after day 28.
- GRACE_DAYS is 7.

**Occasion pages (GR-3)**
- Per-language URLs exist only for these pages.
- No Open Graph image yet.

**Google sign-in (GR-4)**
- A Google email is never joined to an existing account.
- Google users have no phone number, so they get no SMS.

**Metrics (L-2)**
- `quiz_started` is reported by the client, so it is indicative.
- `quiz_finished` counts every analysis run.
- `result_saved` counts re-saves.
- Counts are kept indefinitely; they hold no personal data.

**Launch**
- Photo storage is any S3-compatible bucket.
- HSTS subdomains and preload are off until the owner opts in.

## Clinician decisions waiting (dermatologist sign-off)

**Trend Picks (TR-1)**
- Mercury and steroids are "Not for you" for everyone.
- Hydroquinone gets a care note outside pregnancy.
- Benzoyl peroxide counts as a strong active; its pregnancy status is open.
- A reactive skin with a retinoid only gets "care".
- Essential oils get a care note in pregnancy, not a stop.
- The "Good fit" label, with its basis line.

**Glow Challenge (GR-2)**
- The "worse at any check-in" advice.
- A red flag blocks the start.
- The "4–12 weeks" claim.

**Skin goals (SG-1)**
- Gating goals on low confidence.

## Left for later (reviewed, accepted)
- **GR-1:**
  - L7: a font cache per thread (the workers are sync);
  - L9: referral code rotation;
  - M6: the referral code is created on GET.
- **GR-2:**
  - M6: a check-in answer is final, and the user is told so;
  - M8: a sweep for orphaned photo files, a Sprint 7 candidate.
- **GR-3:**
  - L3: og:image and og:site_name, once a brand image exists.
- **GR-4:**
  - L9: in production the callback URL relies on the proxy https header. `DJANGO_NUM_PROXIES` and `SECURE_PROXY_SSL_HEADER` are on the launch checklist.
- **L-2:**
  - M3: re-saves are counted;
  - M4: a bulk Trend Picks view counts per item;
  - M5: one hot row per event per day, fine at this scale.
- **TR-1:**
  - L2: trend_views imports skin.views.

## Open questions for the owner
- Verify email addresses at password registration (security review M3)?
- Every box in `docs/LAUNCH_CHECKLIST.md`.
- Should a Google sign-in join an existing password account with the same email (after verification)?
- Which SMS provider? Reminders are email-only today.
- The final affiliate shop list and tags.
