# Fashion-AI — Codebase Report

Reviewed at commit `415939a` (branch `main`), working tree containing one uncommitted
modification (`app/skin/logic.py`) and two untracked paths (`app/skin/tests/`, `test_output.txt`).

---

## 1. What the project does

Fashion-AI is a Django 5.2 web application that is branded as a two-pillar product —
**Skin** and **Fashion** — but only the Skin pillar is implemented. The Fashion pillar
exists solely as "Coming Soon" cards on the home page and dashboard.

The working product is a **rule-based skin analysis and skincare-routine engine**:

1. A visitor fills in a ~10-question behavioural questionnaire (how skin feels after
   washing, after three hours, pore visibility, flaking, reactivity, sleep, sun exposure,
   age band, product experience, self-selected concerns, optional free text, optional
   cosmetic goals).
2. A deterministic scoring engine derives a **skin type** (Oily / Dry / Combination),
   overlay **skin states** (Dehydrated, Sensitized, Congested, Compromised Barrier, Mild
   Dehydration Tendency), and ranked **top concerns**.
3. It detects **conflicting concern pairs** and, when present, switches from a single
   routine to a phased 12-week programme.
4. It assembles a morning/night routine, a three-phase plan, DIY face-mask
   recommendations, a goal roadmap, an improvement timeline, an "avoid" list, and a
   reasoning trace shown to the user for transparency.
5. Optionally it attaches curated affiliate **product cards** for the recommended
   ingredients.

There is **no machine learning and no external AI service** anywhere in the codebase,
despite the name — "AI" here means a hand-written weighted rule engine. All clinical
content (ingredients, timelines, masks, goals, keywords) lives in database tables that an
admin edits through Django admin. The content is written for a Bangladesh audience
(BDT budget tiers, local UV/climate references, locally-available product notes).

---

## 2. Repository and module structure

```
Fashion-AI/
├── Dockerfile, docker-compose.yml, .dockerignore
├── requirements.txt, requirements.dev.txt
├── .flake8                      (duplicated verbatim at app/.flake8)
├── .github/workflows/ci.yml
├── README.md                    (2 lines)
└── app/                         ← Django project root; manage.py lives here
    ├── manage.py
    ├── db.sqlite3               (git-ignored; settings actually use PostgreSQL)
    ├── core/                    ← project config
    │   ├── settings.py, urls.py, views.py (single `home` view), wsgi.py, asgi.py
    ├── user/                    ← accounts
    │   ├── models.py            (custom User + manager)
    │   ├── forms.py             (registration + login)
    │   ├── views.py             (register / login / logout / dashboard)
    │   ├── urls.py, admin.py, tests.py (empty)
    ├── skin/                    ← the whole product
    │   ├── models.py            (13 models)
    │   ├── views.py             (4 views + product-matching helpers)
    │   ├── urls.py, admin.py, apps.py
    │   ├── logic.py     (1400 ln) ← the analysis engine, 13 numbered steps
    │   ├── routine.py    (483 ln) ← three-phase plan assembler
    │   ├── goals.py      (152 ln) ← cosmetic-goal roadmap
    │   ├── masks.py      (143 ln) ← DIY mask selection
    │   ├── db_access.py  (334 ln) ← cached DB → plain-dict adapter
    │   ├── management/commands/load_initial_data.py   (708 ln, all seed content)
    │   ├── management/commands/seed_demo_products.py  (demo affiliate rows)
    │   ├── migrations/  (0001_initial, 0002_userskinprofile_raw_input)
    │   ├── tests.py             ← empty stub, SHADOWED (see §6.4)
    │   └── tests/               ← untracked package: corpus harness + 206-case fixture
    ├── templates/
    │   ├── base.html, home.html
    │   ├── accounts/ (login, register, logout[empty])
    │   ├── dashboards/dashboard.html
    │   ├── skin_profile/ (skin_form, confirm, result)
    │   └── body_profile/ (2 orphaned templates — see §6.5)
    ├── static/                  ← empty
    └── body_photos/, face_photos/  ← one orphaned PNG each
```

**Layering.** The design intent is clean and mostly honoured: `logic.py`, `masks.py`,
`goals.py` and `routine.py` are pure-Python decision modules that never touch the ORM
directly. All content comes through `db_access.py`, which reads the models and reshapes
each table back into the plain dicts/lists the engine originally hard-coded, caching each
for one hour. `views.py` orchestrates; templates render. Business rules do not live in
templates.

---

## 3. Data models and how they relate

`user.User` (`AUTH_USER_MODEL`) — custom `AbstractBaseUser` + `PermissionsMixin`.
`USERNAME_FIELD = "email"`; `username` and `phone_number` are also unique and required.
Carries both `is_admin`/`is_superadmin` (custom, unused by Django) and the standard
`is_staff`/`is_superuser`.

The `skin` app has 13 models in three groups.

### Group A — content tables (admin-editable, engine-read, no FKs between them)

These replace what were formerly Python dictionaries. Relationships are **by string key,
not by foreign key**:

| Model | Replaces | Keyed by |
|---|---|---|
| `Ingredient` | `INGREDIENT_DB` | `key` (unique), e.g. `niacinamide` |
| `ConcernTimeline` | `CONCERN_TIMELINES` | `concern_key` (unique) |
| `ConflictPair` | `CONFLICT_PAIRS` | `(concern_a, concern_b)` unique together |
| `AvoidIngredient` | `AVOID_MAP` | `(concern_key, ingredient_name)` |
| `PlainTextKeyword` | `PLAIN_TEXT_KEYWORDS` | `(concern_key, keyword)` |
| `NextGoal` | `NEXT_GOALS` | `concern_key` (unique) |

Multi-valued fields (`Ingredient.targets`, `FaceMask.for_types`, …) are stored as
comma-separated `TextField`s with `get_*_list()` helpers that split and strip.

### Group B — parent/child content (the only real FKs)

```
FaceMask ─┬─< FaceMaskIngredient   (related_name="ingredients", CASCADE, ordered by `order`)
          └─< FaceMaskStep         (related_name="steps",       CASCADE, ordered by `order`)

SkinGoal ──< SkinGoalIngredient    (related_name="phase3_ingredients", CASCADE)
```

`FaceMask` targets users via `for_types` / `for_concerns` / `avoid_if` string lists plus a
`safe_level` of `all` or `normal_only`. `SkinGoal` gates itself with `requires_stable`
(concern keys that block the goal) and `naturally_supported_by`.

### Group C — user-facing

`Product` — curated affiliate rows. Joined to `Ingredient` by the **plain string**
`Product.ingredient_key` (documented as "must match Ingredient.key" but not enforced by a
FK). Filtered at render time on `compatible_skin_types` (blank = all), `sensitivity_safe`
and `budget_tier` (`low`/`medium`/`high`, BDT bands).

`UserSkinProfile` — the only row that stores user output:

- `linked_user` → `AUTH_USER_MODEL`, `null=True`, `on_delete=SET_NULL`,
  `related_name="skin_profiles"`.
- `session_key` — how anonymous (pre-signup) analyses are tracked.
- `skin_type` (str), `skin_states` (**JSON serialised into a `TextField`**),
  `top_concerns` (comma-separated keys), `primary_concern`, `conflict_detected`.
- `raw_input` — a real `JSONField` holding the verbatim questionnaire submission as a
  dict-of-lists, so the routine can be regenerated later without re-taking the quiz.
- `routine_start_date` — stamped only by the Start Routine action.

The invariant the code assumes is **one profile per user** (`update_or_create` keyed on
`linked_user`), and one per anonymous session (keyed on `linked_user=None` +
`session_key`). Neither invariant has a database constraint behind it (§6.3).

---

## 4. Entry points and request flow

`core/urls.py` mounts four roots: `admin/`, `""` (home), `users/`, `skin/`.
Media is served only while `DEBUG` is on. WSGI entry point: `core.wsgi.application`.

| URL | Name | View | Auth |
|---|---|---|---|
| `/` | `home` | `core.views.home` | public |
| `/users/register/` | `register` | `user.views.register` | public |
| `/users/login/` | `login` | `user.views.login_view` | public |
| `/users/logout/` | `logout` | `user.views.logout_view` | public |
| `/users/dashboard/` | `dashboard` | `user.views.dashboard` | `@login_required` |
| `/skin/` | `skin_form` | `skin.views.skin_form` | **public** |
| `/skin/confirm/` | `confirm_result` | `skin.views.confirm_result` | **public** |
| `/skin/my-routine/` | `my_routine` | `skin.views.my_routine` | `@login_required` |
| `/skin/start-routine/` | `start_routine` | `skin.views.start_routine` | `@login_required` |

### The analysis flow

```
GET  /skin/                 → skin_form.html (goal checkboxes from get_goal_choices())
POST /skin/                 → _run_full_analysis(request.POST)
                              ├─ error?  → re-render skin_form.html with form_error
                              └─ ok      → confirm.html   (NOTHING is persisted yet)
POST /skin/confirm/         → _run_full_analysis(re-posted fields)   ← runs the engine AGAIN
                              ├─ _persist_skin_profile(request, result)
                              └─ result.html
```

`confirm.html` re-posts every original field as hidden inputs, iterating
`request.POST.lists` and emitting **one input per value** so multi-selects survive; a
fresh CSRF token is issued and the stale one skipped.

`_run_full_analysis()` is the single orchestration point shared by both POST paths:

```
run_skin_engine(post_data)          # logic.py — 13 steps, see below
  → build_goal_roadmap(...)         # goals.py
  → get_mask_recommendations(...)   # masks.py
  → build_three_phase_plan(...)     # routine.py
  → _attach_product_matches(...)    # views.py + Product table
```

### Inside `run_skin_engine` (logic.py)

Step 0 validate/default → 1 free-text keyword extraction → 2 skin-state detection →
3 skin-type calculation (weighted oil/dry scores plus four override rules) →
4 concern scoring from seven sources → 5 concern validation (down-weights
self-reports the behavioural data contradicts) → 6 top-3 concerns with score ≥ 2 →
7 conflict detection against `ConflictPair` → 8 dullness cause attribution →
9 routine build (`_build_phased_routine` if a conflict, else `_build_standard_routine`) →
10 skin story prose → 11 consistency notes → 12 timeline + next goal →
13 reasoning trace. Returns one flat dict consumed directly by the templates.

### The account flow

- `register` → on success calls `_claim_anonymous_skin_profile()`, which re-keys a single
  `linked_user IS NULL` profile matching the current session onto the new account, so a
  pre-signup analysis survives signup. It refuses to act if the new account already has a
  profile.
- `dashboard` reads the one `UserSkinProfile`, JSON-decodes `skin_states` defensively,
  splits `top_concerns`, and computes `routine_day` as `(today - start_date).days + 1`.
- `my_routine` rebuilds a `QueryDict` from `raw_input` via `setlist` and re-runs
  `_run_full_analysis` — read-only, never re-persists. Falls back to the quiz if
  `raw_input` is empty or fails validation.
- `start_routine` is POST-only and stamps `routine_start_date`, using a narrow
  `update_fields=["routine_start_date", "updated_at"]` save.

---

## 5. External dependencies and services

**Runtime packages** (`requirements.txt`): Django ≥5.2 <5.3, djangorestframework,
psycopg[binary] 3.x, drf-spectacular, Pillow, python-dotenv.
**Dev**: flake8.

**Actually used**: Django, psycopg (PostgreSQL driver), python-dotenv (optional — the
import is wrapped in `try/except ImportError`).
**Declared but unused**: `rest_framework` is in `INSTALLED_APPS` but there is not one
serializer, viewset, or API route in the codebase. `drf-spectacular` is installed but not
in `INSTALLED_APPS` and has no schema URL. `Pillow` is installed but there is no
`ImageField`/`FileField` anywhere — `MEDIA_URL`/`MEDIA_ROOT` are configured for uploads
that do not exist.

**Services**: PostgreSQL 16 (via `docker-compose`, service `db`). Django's in-process
`LocMemCache` for the content cache. No Redis, no Celery, no email backend, no object
storage, no third-party API, no payment provider. Affiliate `buy_link`s are outbound
plain links only.

**Frontend**: no build step, no npm. Every template inlines its own `<style>` block and
pulls Google Fonts from a CDN. `app/static/` is empty and `STATICFILES_DIRS` is not set.
`base.html` provides nav/messages/footer, but the three `skin_profile/` templates are
standalone full HTML documents that do **not** extend it — so the analysis flow has no
site navigation.

**CI** (`.github/workflows/ci.yml`): on push/PR to `main`, runs `manage.py check`,
`flake8 .`, `manage.py test` on Python 3.11, plus a separate Docker build job.

**Container**: `python:3.10-alpine3.19`, venv at `/py`, non-root `django-user`, no `CMD`
— the run command comes from `docker-compose.yml`, which runs `migrate` then `runserver`.

---

## 6. Broken, half-finished, and risky

### 6.1 The test corpus has been rewritten to match the engine instead of the spec — high

`app/skin/tests/` is an untracked test package containing a 206-case corpus
(`fixtures/engine_corpus.json`) and a well-built harness. The harness's own docstring is
explicit: *"a failing case means the engine and the corpus DISAGREE… the expected value in
the corpus may be the thing that is wrong. Triage every failure; do not blindly 'fix' the
engine to make a case pass."*

`test_output.txt` (also untracked, in the project root) records a run with **17 failures**.
I compared each recorded failure against the fixture as it stands today: **in all 17 cases
the current expected value is now character-for-character the engine's actual output from
that run.** Examples:

| Case | Was expected | Engine produced | Fixture says today |
|---|---|---|---|
| C-003 (canonical happy path) | `mode = standard` | `phased` | `phased` |
| C-084 (dehydrated-combination persona) | must include `dehydration` | `[dullness, dryness, comedones]` | `[dullness, dryness]` |
| F-105 | `[pigmentation, dark_circles, …]` | `[pigmentation, acne, oiliness]` | `[pigmentation, acne, oiliness]` |

I re-ran the full corpus against the current working-tree engine (SQLite in-memory, seeded
with `load_initial_data`): **206 cases, 0 failing assertions.** The suite is green because
the expectations were moved, not because the behaviour was fixed. The two questions those
cases were raising are still open — and both look like genuine engine defects (§6.2).
`test_output.txt` is a stale artefact of the pre-rewrite run and should not be committed.

### 6.2 Two substantive engine defects, currently unasserted — high

**(a) Phased mode over-triggers on incidental scores.** `get_top_concerns` admits anything
scoring ≥ 2, but several sources contribute `+1` automatically without any user input:
skin-type auto-boost, skin-state auto-boost, pore visibility, and the *default* value of a
skipped question. Two such `+1`s reach the threshold on their own. Verified with corpus
case C-003 — a Combination user whose only selected concern is `comedones`:

```
scores: comedones 6, acne 2, dryness 2, oiliness 1, pigmentation 1
        ^ selected  ^ Congested +1, pores +1    ^ Combination +1, flaky "sometimes" +1
top_concerns: [comedones, acne, dryness]
conflict_pair ("acne","dryness") matched  →  mode = phased
```

Neither `acne` nor `dryness` was reported by the user, yet together they divert them into a
12+ week barrier-repair programme that defers all treatment of the concern they actually
came for. The same shape recurs across the fuzz cases, where `dryness` repeatedly leads the
ranking. A user who answers only the two required questions comes out as
`top_concerns = ['dryness']` purely from defaults.

**(b) A detected state can be crowded out of its own ranking.** In C-084 the engine detects
the `Dehydrated` state and scores `dehydration` at 3, but three other concerns score 4, so
`dehydration` never appears in the top-3 the user sees. The routine still hydrates
correctly (`has_dehydration` is read from `skin_states`, not from `top_concerns`), so this
is a reporting/priority defect rather than a treatment one — but it directly contradicts
the skin story text, which tells some users dehydration is "your most urgent" concern.

### 6.3 The "one profile per user" invariant has no database constraint — medium

`UserSkinProfile` has no `unique` or `UniqueConstraint` on `linked_user`, nor on
`(linked_user, session_key)`. Every read is `.filter(...).first()` and every write is
`update_or_create(linked_user=request.user, …)`. Two concurrent confirm POSTs from the same
account can both miss and both insert; from then on `update_or_create` raises
`MultipleObjectsReturned` (a 500 on every subsequent analysis) and `.first()` silently
serves whichever row sorts first. The same applies to the anonymous
`(linked_user=None, session_key)` pair.

Related: `on_delete=SET_NULL` means deleting a user leaves their profile behind as an
anonymous row that still carries a `session_key`, which is exactly the shape
`_claim_anonymous_skin_profile()` looks for. Anonymous profiles are also never cleaned up —
they accumulate one per analysing session, indefinitely, with no retention policy, and each
one stores the free-text `plain_text_input` in which people describe their skin.

### 6.4 `skin/tests.py` and `skin/tests/` both exist — medium

`app/skin/tests.py` (an empty `# Create your tests here.` stub) and the new
`app/skin/tests/` package occupy the same import name. Python resolves the package and
silently shadows the module (confirmed: `skin.tests` resolves to `tests/__init__.py`), so
nothing breaks today — but this is exactly the kind of latent conflict that surfaces as an
inexplicable import error later. The package docstring anticipates it and asks for the old
module to be relocated to `test_legacy.py`; that step was never done, and the `EXPLAIN.md`
it points at does not exist in the repo.

### 6.5 CI is currently red for three independent reasons — medium

1. **No database service.** The `django` job runs `python manage.py test`, which must
   create a test database, but the workflow declares no `services:` block and no
   PostgreSQL. `settings.py` defaults to `DB_HOST=localhost` with an empty password. The
   test step cannot connect. (`manage.py check` passes because it does not touch the DB.)
2. **Lint failures.** `flake8 .` from `app/` reports three `W292 no newline at end of file`
   errors: `skin/logic.py:1401` (introduced by the uncommitted edit),
   `skin/tests/__init__.py:11`, `skin/tests/test_engine_corpus.py:450`.
3. `requirements.dev.txt` is installed but the test corpus fixture and harness are
   untracked, so CI would not even see them.

### 6.6 Production-unsafe settings — medium

`settings.py` is still the `startproject` scaffold: `SECRET_KEY` is the literal
`django-insecure-…` value committed to git, `DEBUG = True` is hard-coded with no
environment override, and `ALLOWED_HOSTS = []`. There is no `SECURE_*`, `CSRF_COOKIE_*`, or
`SESSION_COOKIE_SECURE` configuration. `docker-compose.yml` hard-codes
`DB_PASSWORD=your_password_here`, and `.env.example` is committed with the same value.
None of this matters in local dev; all of it blocks a deploy.

### 6.7 Logout accepts GET — low/medium

`base.html` renders logout as `<a href="{% url 'logout' %}">` and `logout_view` calls
`logout(request)` on any method, with no CSRF check. Django's own `LogoutView` has required
POST since 4.1 for exactly this reason: any third-party page can force-log-out a visitor
with an `<img>` tag. Low impact (a nuisance, not an account compromise), trivial to fix by
making it a POST form.

### 6.8 `LocMemCache` invalidation does not survive multiple workers — low/medium

`db_access.py` caches nine content blobs for one hour, and each `ModelAdmin.save_model`
calls `cache.delete(<key>)` to invalidate. `LocMemCache` is **per-process**: under any
multi-worker WSGI deployment (gunicorn, uwsgi), the admin edit clears the cache in the one
worker that served the admin request, and every other worker keeps serving stale clinical
content for up to an hour. Works correctly under `runserver`; breaks quietly on deploy.
A shared cache backend (Redis/Memcached) or explicit versioning is the fix.

### 6.9 String-key coupling with no referential integrity — low/medium

Concern keys, ingredient keys, and skin-type names are plain strings that must match across
`logic.py`, the seed command, six content tables, `Product.ingredient_key`, and the HTML
form's `value=` attributes. There is no FK, no choices enumeration, and no validation. A
typo in admin silently produces a row that never matches anything. Concrete instances
already in the tree:

- **`views._ingredient_keys_from_result()`** reverse-maps ingredient *display labels* back
  to *keys* by inverting the ingredient DB, because the engine never exposes the keys it
  used. Rename an ingredient's label in admin and its product cards silently vanish. The
  docstring acknowledges this; the engine returning keys alongside labels would remove it.
- **`masks.py`** falls back by hard-coded name: `if mask["name"] == "Aloe Vera and Cucumber
  Calm Mask"`. Rename that row and users matching no mask get nothing.
- **`age_group` default mismatch.** `validate_minimum_data` and `run_skin_engine` default a
  missing `age_group` to `"adult_25_35"` — a value the form never emits (it offers `teen`,
  `adult_20_27`, `adult_28_35`, `adult_35_plus`) and which matches no age-gated branch. The
  effect is benign today (aging boosts are simply skipped) but it is a dead sentinel.
- **`seed_demo_products`** tells the operator to run `python manage.py initial_db_load`;
  the command is actually called `load_initial_data`.

### 6.10 Dead and orphaned code — low

- `app/templates/body_profile/` (1331 lines across two templates) survives the
  `remove body_profile app` commit. Both reference `{% url 'update_body_profile' %}`, a URL
  name that no longer exists — rendering either would raise `NoReverseMatch`. Nothing
  routes to them, so they are inert, but they are misleading.
- `app/body_photos/862186.png` and `app/face_photos/862186.png` are tracked in git and
  referenced by nothing.
- `app/templates/accounts/logout.html` is a 0-byte file.
- `app/static/` is empty and unwired.
- `app/user/tests.py` and `app/skin/tests.py` are empty stubs. There is **no test coverage
  at all** for views, forms, authentication, persistence, the anonymous-profile claim, or
  the product-matching filters — the corpus covers only `run_skin_engine`.
- `.flake8` is duplicated verbatim at the repo root and at `app/.flake8`.
- `README.md` is two lines and describes nothing.

### 6.11 Smaller correctness and efficiency notes — low

- **Double engine run.** `POST /skin/` runs the full analysis (including all content
  queries and the `Product` query) purely to render the confirmation screen, then
  `POST /skin/confirm/` runs the identical work again. Caching makes it cheap, but it is
  two full passes per submission, and the two runs are not guaranteed to agree if content
  changes between them.
- **Shared dict aliasing in `routine.build_phase1_routine`.** The same `cleanser` /
  `hydration_serum` / `barrier_serum` dict objects are appended to both the morning and
  night lists, and both lists then overwrite `step["step"]` in place. It is correct only
  because the two lists happen to place each shared object at the same index; reordering
  either list would corrupt the other's step numbers.
- **`MEDIA_ROOT` resolves outside the container app dir.** `BASE_DIR.parent / "media"` is
  `/media` inside the image (since `BASE_DIR` is `/app`), a path the non-root `django-user`
  cannot create or write. Harmless while nothing uploads; a latent failure the moment
  anything does.
- **Inconsistent serialisation on one model.** `UserSkinProfile.skin_states` is
  `json.dumps`'d into a `TextField` while `raw_input` alongside it is a real `JSONField`,
  and `top_concerns` is comma-separated. Three encodings on one row.
- **Local environment drift.** Django 6.0.5 is installed in the local interpreter while
  `requirements.txt` pins `>=5.2,<5.3` and CI uses Python 3.11 against the 5.2 pin.
- `validate_minimum_data` returns `missing_recommended` in the slot the caller names
  `missing`; only the error branch reads it, so nothing is wrong today, but the name lies.

---

## 7. Summary

The skin engine is the substantial part of this codebase and it is genuinely well built:
clearly staged, heavily commented with the *reasoning* behind each rule, and cleanly
separated from both the ORM and the templates. The recent work — DB-backed content,
`raw_input` for routine regeneration, product matching, the corpus harness — is
thoughtfully done and well documented in-comment.

The two things I would fix first are the ones that undermine that work. **Restore the
17 rewritten corpus expectations** and triage them as the harness instructs; right now the
suite is green over two real defects. Then **address the ≥ 2 concern threshold** so that
`+1` auto-boosts and default answers cannot, on their own, route a user into a 12-week
phased routine for concerns they never reported. After those, the operational items —
CI's missing database, the production settings, and the missing uniqueness constraint on
`UserSkinProfile` — are all small, self-contained changes.
