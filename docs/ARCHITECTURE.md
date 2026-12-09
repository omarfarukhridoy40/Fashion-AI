# Fashion AI: architecture (v1, 9 December 2026)

This is the system design. It was written as the architecture review and is executed by ECC.
- **On system design** (structure, performance, caching, AI layer, languages, clients), this file wins.
- **On working rules** (process, tests, clinical review), `docs/PROJECT_BRIEF.md` wins.
- **When the code and this file disagree,** fix this file in the same PR.

The guiding rule is to **measure before scaling**. Every step up in complexity (a new service, queue or instance) needs a number that justifies it.

---

## 1. Shape of the system

```
 Phone browser / Android app (wraps the web app) / later: native app, B2B clients
                │  HTTPS (Cloudflare later)
                ▼
 Render, Singapore ── gunicorn ── Django monolith
   apps: core · user · skin · api (/api/v1) · ai · fashion (Sprint 4) · doctor (Sprint 5)
   engine (pure functions, no I/O): logic · routine · goals · masks · camera
   content only through skin/db_access.py (cached)
                │
                ├── PostgreSQL 16 (one database)
                ├── Cache: Redis (Render Key Value) when REDIS_URL is set, otherwise the database cache
                ├── Background jobs (when Redis exists): one worker process
                └── Object storage for media (Cloudflare R2, S3-compatible), not the app disk
```

- **It's one monolith, on purpose.** There's one codebase, one deploy and one test suite, and the engine runs in-process, which is the lowest-latency option. A part only gets split out when it has a measured, different scaling need (most likely the AI jobs worker).
- **The engine stays pure.** It never touches the database, the network or the disk. That keeps it fast (under 20 ms per run), easy to test (434k runs for the review sheet), and reusable as-is for the B2B API.
- **One backend serves every client.** `/api/v1/` is the contract, and the web pages and the API call the same functions (`_run_full_analysis`, `_persist_skin_profile`). A feature isn't done until it has its API endpoint.

## 2. Latency budget

Targets for a mid-range Android phone in Dhaka on 4G:

| What | Target |
|---|---|
| Server time, page views (p95) | < 200 ms |
| Server time, analyze / API (p95) | < 300 ms |
| First page load (cold) | < 2.5 s |
| Repeat page load | < 1 s |
| Camera ready (first time) | < 6 s |
| Camera ready (repeat) | < 2 s |

How we get there:
- **Region:** Singapore is about 40–60 ms round trip from Dhaka.
- **Edge (later):** put Cloudflare's free plan in front once the site is public. It caches static files at the edge and adds Brotli and HTTP/3, which help most on Bangladeshi mobile networks. When Cloudflare is added, set the client-IP handling to Cloudflare's header (security note M2), or throttles will key on the wrong address.
- **Static files:**
  - Serve them through WhiteNoise, compressed, with hashed names and a one-year immutable cache.
  - Move the inline CSS and JS out of the templates into static files (C-5), so they cache.
- **Camera assets:** the MediaPipe wasm and model total several MB, which is the single biggest cost.
  - Self-host them under `/static/vendor/mediapipe/` with the version pinned.
  - Download them **only after** the user picks a camera mode.
  - The service worker caches them, so they download once.
- **Database:**
  - Keep connections persistent (`CONN_MAX_AGE`).
  - Add an index for every per-request lookup: profile by user, by session key, and by created date (for the purge).
  - Key views get query budgets enforced in tests with `assertNumQueries`: result page ≤ 10, dashboard ≤ 8, API analyze ≤ 6, not counting cached content.

## 3. Caching and memory

**The problem today:** `LocMemCache` is per process, and production runs 2 gunicorn workers. This causes two bugs:
- An admin content edit clears the cache in **one** worker only, so the other keeps serving the old clinical content for up to an hour.
- Throttle limits are counted per worker, so they're effectively doubled.

**The fix (ARC-1):**
- Set `CACHES` from the environment:
  - Redis when `REDIS_URL` is set (Render Key Value);
  - otherwise Django's database cache in production;
  - LocMem only in development and tests.
- **Content versioning:** every content save (admin, `content_sync`, `load_initial_data --update`) bumps a `content_version` key. `db_access` includes the version in its cache keys, so every worker sees new content on its next request. No worker can serve stale clinical content.
- Throttles use the shared cache automatically.

**Memory** (a free instance has 512 MB):
- Run gunicorn with 2 workers × 4 threads (`gthread`; the work is mostly waiting on I/O).
- Recycle workers with `--max-requests 1000 --max-requests-jitter 100` so slow leaks can't build up, and set `--timeout 30`.
- Do no image processing on the server. All pixel maths runs on the phone, and numpy and OpenCV stay out of the web image.
- The engine's content is about 100 KB, so caching all of it is fine.

## 4. Execution flow

- **Keep the request path short and synchronous:** validate → engine (pure) → save → render or JSON.
- **Anything slow or external goes to a background job:**
  - AI calls;
  - SMS and email;
  - the purge;
  - the review-sheet export;
  - translation drafts.

  Use django-q2 or RQ on the same Redis, with one worker process. Until Redis exists, use management commands, plus a cron job on the paid plan.
- **Outbound calls** (AI, payments later) all go through one helper:
  - 3 s connect timeout and 20 s read timeout;
  - 2 retries with backoff, and only for safe calls;
  - a per-provider circuit breaker;
  - no provider error text ever reaches users.
- **Idempotency:** API POSTs that create things accept an `Idempotency-Key` header. Phones on flaky networks retry, and a retry must never create a second booking or profile.

## 5. AI layer: provider-agnostic. The AI proposes, the rules decide, a human approves content.

There's no AI spending now. The layer is built and tested with a **fake provider only**. Real providers get switched on last, by adding a key and enabling a task.

- **App `ai/`:**
  - An `AIProvider` interface: `run(task, inputs) -> validated JSON + usage`.
  - Adapters: `fake` (tests and development), then later `anthropic`, `openai`, `gemini` and `openai_compatible` (which covers other hosted or local models). Building an adapter never needs a key.
- **Configuration lives in the database** (admin-editable). `AITask` (e.g. `face_read`, `translate_draft`, `product_tagging`) has:
  - provider and model;
  - `enabled`;
  - prompt-template version and output JSON-schema version;
  - **data rules** (may this task receive photos or personal data);
  - **limits**: per user per day, monthly budget, max tokens;
  - a fallback provider.
- **API keys never go in the database.** The task only names the environment variable that holds the key.
- **Every call is logged** in `AICallLog`: task, provider, model, tokens, estimated cost, latency, outcome, and whether the output matched the schema. It holds **no** personal content.
- **Kill switches:**
  - a global `AI_ENABLED`;
  - a per-task `enabled`;
  - a task disables itself automatically when its monthly budget is used up.
- **Syncing with the database:** AI never writes clinical content or a user's routine directly.
  - **User-facing reads** (e.g. `face_read`) return **signals**. These enter the engine like the camera does: their own source, low weight, safety gates untouched, and the "Keep or change?" prompt for disagreements.
  - **Content work** (translations, product tagging, content suggestions) creates `Suggestion` rows in an admin review queue. A human approves each one, and approval applies it through the normal content path: `content_sync` or a data migration, plus `load_initial_data`.

## 6. Data

- **Database:** PostgreSQL 16, one database.
- **Health data** (`UserSkinProfile.raw_input`) is protected by consent (with version and timestamp), the 90-day purge for anonymous profiles, CASCADE on account delete, and delete-my-data.
- **Media** (fashion photos, doctor files later) goes to object storage through `django-storages`, never the app disk. Render's disk is wiped on every deploy.
- **Backups:** the free Render database expires, so move to the paid database (daily backups) **before real users arrive**.
- **Migrations:** forward-only. Clinical content changes are data migrations, as the existing rule says.

## 7. Languages: English and বাংলা

- **Django i18n:**
  - `LocaleMiddleware` and a language cookie;
  - a switch in the header and on the start screen;
  - every template string wrapped for translation;
  - `.po` catalogues for the interface text.
- **Engine output:** it moves towards returning **codes and keys** instead of finished English sentences. Text is rendered from the translation catalogue in the user's language, and that output is what both the web and the API return.
- **Database content** gets Bangla columns (`*_bn`, or django-modeltranslation): ingredients, notes, timelines, masks and goals.
- **Free text:** keyword lists in Bangla and Banglish for every concern. The tokenizer already keeps Bangla vowel signs inside words.
- **Translation workflow:**
  1. Drafted by ECC, or later by the AI layer's `translate_draft` task into the Suggestion queue.
  2. Reviewed by the owner.
  3. Clinical text also reviewed by healthcare-reviewer.
- A sentence with no Bangla yet falls back to English, never to an empty string.

## 8. Clients

- **Web:** server-rendered and mobile-first. It's a **PWA** (manifest + service worker), so it installs and caches the camera assets.
- **Android v1:** a Trusted Web Activity (Bubblewrap) wrapping the PWA. It needs `/.well-known/assetlinks.json` on the live HTTPS domain. It's built and installed on the owner's phone over USB in an attended session.
- **Native app and B2B later,** on `/api/v1/`:
  - expiring tokens (knox or JWT);
  - B2B API keys with per-key quotas and usage logs;
  - `/v2` only for breaking changes;
  - the OpenAPI schema as the contract.

## 9. Observability

- **Errors:** Sentry (free tier) for Django and the browser, turned on by `SENTRY_DSN` (no account needed until then).
- **Request timing** middleware logs method, route, status, duration and query count, never personal data. Any request over 500 ms goes to a slow-request log.
- **Health:** `/healthz` and Render's metrics. Check the p95 per route weekly against §2.

## 10. Scale path (each step only when a number says so)

1. Now: free instance, free Postgres, database cache.
2. Soft launch: paid instance, paid Postgres with backups, Redis, background worker, Cloudflare.
3. Growth: 2+ instances behind Render's load balancer (Redis must already be in place), plus edge caching for public pages.
4. Only if measured: split out a service with a different scaling profile (AI jobs first), or add a read replica.

## Work items

| ID | Sprint | What |
|---|---|---|
| **ARC-1** | 3 | Shared cache from env (Redis, database cache fallback), content-version invalidation, shared throttles; tests prove a second worker sees new content |
| **ARC-2** | 3 | gunicorn config (§3), indexes, `assertNumQueries` budgets (§2), request-timing middleware and slow log, Sentry hook via `SENTRY_DSN`, outbound-call helper, `Idempotency-Key` on creating API POSTs |
| **ARC-3** | 3 | Inline CSS/JS to static (C-5), PWA manifest + service worker, self-hosted MediaPipe loaded on demand, CSP |
| **AI-0** | 3 | `ai/` app: provider interface, fake adapter, `AITask` / `AICallLog` / `Suggestion` models + admin, budgets and kill switches. FC-3 moves onto it. No real provider. |
| **I18N-1** | 3 | i18n framework, language switch, the full questionnaire + results + routine UI in Bangla (drafts marked for owner review) |
| **I18N-2** | 3 | Bangla columns for database content, Bangla/Banglish keywords (including the pregnancy words), engine text through the catalogue |
