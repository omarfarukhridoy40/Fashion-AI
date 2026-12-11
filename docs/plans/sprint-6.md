# Sprint 6 plan: growth features without accounts

**Run file:** `docs/plans/run-sprint-6.md`. All global rules of `docs/plans/run-sprints-3-5.md` apply.
**Branch:** `sprint-6/growth`, cut from `sprint-5/doctor` after Sprint 5's gate and PR #6 checks were green.

**Rule for the whole sprint:** anything that needs the owner's account (affiliate IDs, real products, Google keys, Sentry, Render) is built so that an **env variable or an admin entry** switches it on later. Until then it is hidden or harmless.

## Items, in order (one commit each, plus review follow-ups)

### 1. Docs commit
- The run files, this plan, the Sprint 6 IDs in brief §10, and the coverage note in MASTER_PLAN.

### 2. SG-1: skin goals on the result page (decision 5)
- The quiz no longer asks for skin goals. The result page gets a "Set your goals" card that re-runs the analysis with the chosen goals:
  - signed-in users: it is saved to their profile;
  - anonymous users: it is kept in the session.
- Saved answers that already include `skin_goals` keep working.
- The API's analyze endpoint still accepts `skin_goals`.
- Multi-value: `getlist`/`setlist` only.
- Corpus cases for goals added after the result; tests.

### 3. L-4 + P-1: catalogue structure and the logged redirect (no real data)
- **Product model:**
  - shop: Daraz, brand site, verified Facebook shop;
  - URL, price in BDT;
  - **many** ingredient keys;
  - its own `pregnancy_safe` flag;
  - compatible skin types, including Normal;
  - `active`;
  - `is_demo`.
- **Admin, plus `import_products` (CSV).** Validation covers: shop, https URL, price, known ingredient keys, skin types. A dry run is the default, and errors are reported per row.
- **Matching** (pure function):
  - a product matches a routine step when the step's ingredient is among the product's keys, and the product suits the user's skin type;
  - pregnant users only see `pregnancy_safe` products;
  - demo products are **never shown when DEBUG is off**.
- **`/go/<id>/`** logs a `ProductClick` (product, time, user id if logged in, nothing else), then redirects. An affiliate tag is added per shop, from admin or env, when one exists. Only active products with an https URL are redirected.
- **API:** the routine's product matches carry `go_url`.
- **Existing matches:** the earlier matcher goes through the same rules, so it never fabricates a product.

### 4. TR-1: Trend Picks and "Is this viral product right for me?"
- **`TrendItem` admin:**
  - title, what it is, ingredient keys, `active`, week;
  - fit-conditions: concerns, skin types, personas, seasons, budget.
- **Display:** an item shows only when **every** set condition fits the user, together with the reason. The fit is a pure function.
- **"Right for me?"** The user picks a trend item, or pastes an ingredient list (INCI text).
  - `parse_inci(text, aliases)` is pure. It maps names to ingredient keys through aliases (English, INCI, common spellings) and lists the words it didn't recognise.
  - `verdict(keys, profile)` is pure. It returns **Good fit / Use with care / Not for you** with reasons, based on:
    - pregnancy, using the pregnancy floor;
    - reactive skin, against the E-16 actives;
    - skin type;
    - concerns;
    - clashes with the current routine (the engine's conflict pairs).
  - The verdict never claims a product treats or cures anything.
- Web pages and `/api/v1/trends/` plus `/api/v1/trends/check/`.
- healthcare-reviewer.

### 5. GR-1: shareable cards
- Pillow PNG cards, 1200×630 and 1080×1080, in English or Bangla:
  - Skin Type;
  - Suit design;
  - Season Capsule.
- A vendored OFL Bangla font (Noto Sans Bengali), with its licence file.
- **Only the fields the user ticks.** Never pregnancy, red flags or doctor data; this is enforced in a pure allow-list.
- A referral code per user, and `?ref=` capture on arrival. The count goes to metrics.
- Web and `/api/v1/cards/`.

### 6. GR-2: 28-Day Glow Challenge
- Start a challenge.
- A daily routine tick builds the streak.
- Check-ins on days 7, 14 and 28 (better / same / worse, plus an optional note).
- "Worse" or "same" at day 28 shows the "Talk to a dermatologist" entry point (DR-5).
- An optional before/after photo, with its own consent, in private storage per ARCHITECTURE.md §6 (off outside development until object storage exists, like DR-2). It is deletable, and delete-my-data removes it.
- Web and `/api/v1/challenge/`.

### 7. GR-3: occasion planners and SEO
- Landing pages in English and Bangla: Eid look, wedding guest, winter capsule. Each links into Skin, Fashion and Suit.
- `sitemap.xml`, `robots.txt`, hreflang en/bn, Open Graph, schema.org (`WebPage` with `BreadcrumbList`).
- The owner's SEO rules, enforced by a test:
  - the keyword comes first in the title;
  - meta descriptions are 120–140 characters, at most 150, with no brand name;
  - none of the banned words.

### 8. GR-4: "Sign in with Google"
- django-allauth (Google provider only), configured only from `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
- The button is hidden without them.
- The existing email login is untouched.
- Tests mock the provider.

### 9. L-2: events and metrics
- `Event(name, day, count)`: aggregate daily counters only, with no user, IP or content. An allow-list of names:
  - quiz started and finished;
  - camera used;
  - "Not sure" answers;
  - result saved;
  - booking made;
  - share card made;
  - product click;
  - trend check;
  - referral arrival;
  - challenge started.
- A staff-only page with daily counts and the main funnel. API for staff.
- Folds in the existing quiz step counts, which are read only.

### 10. Launch checklist
- `docs/LAUNCH_CHECKLIST.md`.
- A test that `check --deploy` is clean with production-like env values.

## Reviews
- django-reviewer on each item.
- typescript-reviewer on JS-heavy parts (the goals card, the cards UI if it uses JS).
- healthcare-reviewer on SG-1, TR-1 and GR-2.
- security-reviewer on the whole sprint diff.

## Done when
Each item works on the web and through `/api/v1/` where it applies, in English and Bangla, with tests. Everything that needs an account stays hidden until its env variable or admin entry exists.
