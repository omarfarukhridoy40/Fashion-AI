# Sprint 4 report: Fashion v1

**Branch:** `sprint-4/fashion`, cut from `sprint-3/platform`. It was pushed with a PR against `main` and is **not merged**. Merge it after Sprint 3.
**Run:** unattended, 9–10 December 2026, following `docs/plans/run-sprints-3-5.md`. Plan: `docs/plans/sprint-4.md`.

**Done when:** a user can build a fashion profile, get the next 3 things to buy this season, design a suit and print the tailor sheet, in English and Bangla, on the web and via the API.
**Met.** `fashion.tests.test_sprint4_acceptance` walks that path in both languages, on the web and through the API, together with the shoes guide. The pages were also checked by hand in the browser pane.

## Totals

| Check | At Sprint 3 end | At Sprint 4 end |
|---|---|---|
| Django tests (Docker gate) | 530 | **701**, all green |
| JS tests (node) | 21 | **26**, all green |
| Skin corpus | 299/299 | 299/299 (unchanged; no skin engine change) |
| Fashion corpus (new) | n/a | **88/88** |
| New migrations | | fashion 0001–0012 |

Every commit passed the Docker gate first: flake8, `check`, `makemigrations --check`, the full Python suite and the node tests.

**Performance.** Dev Docker, test database, content cache warm, 20 runs per route:

| Route | p50 (ms) | p95 (ms) |
|---|---|---|
| API planner | 4.0 | 4.5 |
| API suit | 6.0 | 7.5 |
| API tailor sheet | 3.4 | 4.4 |
| API shoes | 4.5 | 5.4 |
| Web planner | 5.9 | 7.0 |
| Web Suit Studio | 38.3 | 73.5 |
| Web tailor sheet | 8.2 | 10.6 |
| Web shoes | 13.4 | 17.3 |

- All are far under the targets of 300 ms for the API and 200 ms for pages.
- The Suit Studio is the heaviest page because every SVG variant is rendered on the server.
- My query-count probe reported 0 queries for every route. That can't be right (a session lookup alone is a query), so I am **not** claiming query counts. Re-measure them with `assertNumQueries` in a later sprint.

## Research (one commit each, sources cited, PROVISIONAL where the evidence is thin)
- **RS-4c suit rules:** `30ece6f`.
- **RS-4b colour from skin tone:** `10ec106`.
- **RS-4a body shape:** `1a066ca`.
- **RS-4d seasonal capsules and shops:** `ae42993`.
- **RS-4e shoes guide:** `af59279`. This was added because FA-11 had no source.

## Items

### FA-1 scaffold: `94d2ab3`, follow-up `b185ba4`
- **What changed:**
  - a `fashion` app with the `/fashion/` landing page in the main-shell design;
  - section cards that go live item by item;
  - `GET /api/v1/fashion/`;
  - a dashboard card.
- **Tests:** in the commit.
- **django-reviewer: Approve.** M3–M5 and L2 were fixed in the follow-up. L1 (a duplicate "soon" card) resolved itself as the sections went live.

### FA-2 style profile: `fef0680`, follow-up `db3d8a0`
- **What changed:**
  - a profile covering clothing set, persona, occasions, budget, modesty and city;
  - body shape, either measured (RS-4a FFIT inch rules, women; drop rules, men) or picked from five SVG silhouettes;
  - skin depth, prefilled from the camera band when the Skin result has one;
  - undertone from two picture questions;
  - a palette with swatches and colours to avoid;
  - `GET/PUT /api/v1/fashion/profile/`.
- **django-reviewer: Warning** (no CRITICAL/HIGH). Fixed: M1 (depth source decided on the server), M2 (bump after commit), M3 (a non-object body gives 400), M4 (inch tenths), L6, L10, L13. Accepted: L7 (cm round-trip drift, 0.1 in), L9, L14.
- **typescript-reviewer: Block on H1.** The pick path failed on a hidden required unit field. Fixed test-first, together with M2–M5.

### FA-9 Needs Planner: `e640e6c`, follow-up `3ba0ec2`
- **What changed:**
  - a capsule of 52 item types for each persona and season (RS-4d);
  - the user enters how many of each they own;
  - the next 3 items, scored as in RS-4d §6.3, one per category;
  - a price range in the user's tier, and cost per wear;
  - the next tier is mentioned only when it is clearly cheaper per wear;
  - search links to verified shops only, never a product;
  - `GET/POST /api/v1/fashion/planner/`.
- **django-reviewer: Warning** (no CRITICAL/HIGH). Fixed: M1 (a cleared count means none), M2 (`Shop.last_checked`), M3 (URL encoding), L1 (https only), L2 (row lock), L5 (frozen loader). Accepted: L3 (no extra throttle), L4, L6.

### FA-10 Suit Studio: `504ebd1`, follow-up `044a1fa`
- **What changed:**
  - suit rules from RS-4c as content tables;
  - an interactive 2D SVG configurator that works without JS and is CSP-safe;
  - one saved design per user, with optional measurements prefilled from FA-2;
  - a printable tailor sheet in English and Bangla, with cloth in metres and yards, an estimated cloth cost and a shoe pairing;
  - `GET/PUT /api/v1/fashion/suit/` and `GET /api/v1/fashion/suit/tailor-sheet/`.
- **Tests:** 48 Python and 5 JS.
- **django-reviewer: Warning.** M1–M4, L1–L4 and L8 were fixed. Open: L5 (a shawl lapel off the groom's reception is advice only, as intended), L6 (convention: later content goes in a new `_content_*` module), L7 (a 404 returns `{"detail"}` while a 400 returns `{"errors"}`, consistent with FA-2 and FA-9).
- **typescript-reviewer: Warning.**
  - Fixed: H1 (hidden waistcoat inputs blocked a two-piece save), M1–M3, L1, L3, L4.
  - CI now runs every app's JS tests.
  - Open: L2 (there is no reset listener; there is also no reset button) and DOM-level JS tests.

### FA-11 shoes guide: `8b316db`, follow-up `f7a85c3`
- **What changed:**
  - RS-4e as content tables: 20 shoe types, 18 outfit pairings, 12 rules, first buys by tier (migrations 0010–0011);
  - outfits for the user's clothing set, with a formal/casual filter, prices in the user's tier and cost per wear;
  - in the monsoon, the rain-day row comes first with rain-safe shoes only, and leather picks carry a warning;
  - modest and hijab profiles see modest wear first;
  - undertone only reorders an outfit's colours;
  - search links to verified shops only;
  - `/fashion/shoes/` works without a style profile;
  - `GET /api/v1/fashion/shoes/`.
- **Tests:** 31.
- **Browser:** checked in English and Bangla, in the monsoon.
- **django-reviewer: Approve with changes** (no CRITICAL/HIGH).
  - Fixed: M1 (the undertone map moved out of the frozen migration data), M3 (a comment on why the reverse migration is a no-op), M5 (the API answers 400 with the allowed values; the web page still falls back to defaults).
  - Added tests: the cache refreshes on save, and the loader is idempotent.
  - Accepted: M2 (0011 imports `fashion.content._bump`, as 0004 and 0008 do), M4, L6–L9.
- **Found while building:** RS-4e lists the canvas sneaker for rain days, but its own row says it soaks through. The rain row now shows only monsoon-safe shoes (PROVISIONAL).

### FA-12 fashion corpus: `c6f1b30`, follow-up `c20b462`
- **What changed:** 88 cases.

  | Engine | Cases |
  |---|---|
  | Body shape | 24 |
  | Undertone | 7 |
  | Planner | 10 |
  | Suit | 15 |
  | Suit hard rules | 4 |
  | Cloth | 8 |
  | Shoes | 20 |

  - Every expectation was worked out by hand from RS-4a..e. The reviewer re-checked the shapes, planner scores, cloth and suit colours by hand and found no wrong expectation.
  - The harness is `fashion.tests.test_fashion_corpus`. A mutation check showed that every kind of wrong expectation fails.
  - There is a Fashion section in `docs/archive/corpus-triage.md`.
- **django-reviewer: Approve** (no CRITICAL/HIGH). Fixed:
  - M1: a stale `FASHION_CORPUS_ONLY_ID` used to run nothing and pass;
  - M2: the content caches are now cleared for each run;
  - LOW: positive checks added to the negative-only cases, `errors_after` added, plus 12 boundary cases.
- **Changed expectations:** none.

### Security review of the whole sprint diff, follow-up `a530cc4`
- **security-reviewer:** no CRITICAL. No IDOR, no mass assignment, no SVG or link injection, CSRF intact, inputs bounded, and no per-user data in the content cache.
- **H1 (fixed): delete-my-data left the body measurements behind.**
  - Dashboard delete and `DELETE /api/v1/me/profile/` now also delete the fashion profile and the suit design. The response gains `fashion_deleted`.
  - A fashion-only delete is on the style-profile page (`POST /fashion/profile/delete/`) and at `DELETE /api/v1/fashion/profile/`. This closes FA-2 L11.
  - The consent text no longer promises an account deletion that doesn't exist.
- **L1 (fixed):** `PaletteColour.hex` is validated (migration 0012).
- **L2 (fixed):** editing the profile keeps the first consent time.
- **Accepted:**
  - M1: there is no scoped throttle on the fashion writes. They are login-only with a size-capped body; revisit with Redis.
  - M2: there is no cap on `owned_*` keys on the web path. It is bounded by `DATA_UPLOAD_MAX_NUMBER_FIELDS`.
- **Also in this commit:** the Sprint 4 acceptance test. Two API tests were updated for the added `fashion_deleted` field; the change is additive.

## PROVISIONAL decisions (simplest reversible option; the owner may change any)

**Profile**
- Signed-in users only. There is no anonymous fashion profile, so there is no 90-day purge for fashion.
- One persona per user.
- Gender presentation means which clothing set is shown.
- Modesty levels: regular, modest and hijab. Modest and hijab both see modest-friendly items only.
- Cities: the 8 divisions plus "other".
- Neutral shape names.
- The high-hip question is not asked. Without it, the women's split defaults to bottom hourglass.
- The camera skin-depth band is used for prefill only. The RS-4b cut-offs are provisional.

**Planner**
- November counts as winter.
- Score weights follow RS-4d §6.3, with own-persona fit ×1.2, the next season weighted 0.6, and one item per category.
- The next tier is mentioned when it is at least 20% cheaper per wear.
- Owned counts run from 0 to 20.
- The mapping of shops to tier, category and clothing set.

**Suit**
- The house default is a Roman cut.
- Short is below 163 cm and tall is from 180 cm.
- A double-breasted jacket needs a peak lapel. A shawl lapel is for the groom's reception only.
- One design per user, and every measurement is optional.
- The swatch colours.
- Men's suit only; women see a note.
- Occasion formality is applied after body shape.
- Cloth is 3.5 m for two pieces and 4.5 m for three, plus 0.5 m when the chest is over 112 cm or the height over 185 cm.
- The cloth price ranges.

**Shoes**
- The rain-day row is triggered by the calendar season (June–October), not a weather forecast.
- The rain row shows only shoes marked rain-safe.
- Undertone is a colour tie-breaker only.
- Cost per wear assumes 180 wears a year.
- The RS-4e prices and life years are as provisional as RS-4e marks them.
- The page works without a profile and defaults to men's clothing, mid-range budget.

**Apex shop**
- The Apex search link is marked unverified because its template returned no results.

## Open questions for the owner

1. 🟨 **Apex search link.** Re-check it and set `verified` back in the admin if it works (RS-4e Q1).
2. 🟨 **Rain day.** Is the calendar season enough, or do you want a weather check? A weather check is new scope and may need an API key (RS-4e Q2).
3. **Women's suits.** Should they be offered? Today the Suit Studio is men's only.
4. **Bangla.** All Bangla is a draft, including the tailor terms flagged CHECK and the shoe names. Do prices need Bangla digits (FA-9 L7)?
5. **RS-4e content gaps:** a women's jeans row, an "ethnic" flag and Nagra prices (Q3, Q5, Q6).
6. **Privacy copy (FA-2 L12).** Should it mention that the stored skin-depth band is used for the fashion palette?
7. **Throttle on fashion writes (security M1).** Add one when Redis arrives?
