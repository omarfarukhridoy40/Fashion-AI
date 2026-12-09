# Sprint 4 plan: Fashion v1

**Branch:** `sprint-4/fashion`, cut from `sprint-3/platform` (`a3de15b`, PR #4 green). One commit per item, item ID in the message; review follow-ups are separate commits.
**Source of truth:** `docs/plans/run-sprints-3-5.md`, Sprint 4. Item text: `docs/MASTER_PLAN.md` "Sprint 4: Fashion v1". System design: `docs/ARCHITECTURE.md` (the `fashion` app is planned in §1).
**Gate before every commit (Docker):** `flake8 .`, `check`, `makemigrations --check`, the full Django suite, and the node tests.
**Unattended rules:** uncovered product or design choices take the simplest reversible option and are marked **PROVISIONAL** in the report.

**Done when:** a user can build a fashion profile, get the next 3 things to buy this season, design a suit and print the tailor sheet, in English and Bangla, on the web and via the API.

## Shape (mirrors the skin pillar)
- `fashion/logic.py` holds the pure rules and never imports models: body shape, palette, season, next items, suit, shoes. Content comes only through `fashion/db_access.py`, cached with the shared content version (ARC-1).
- **Content tables, seeded by a data migration plus `load_fashion_data`:** palettes, capsule items, shops (search-URL templates), suit rules and shoe rules. Bangla columns `*_bn`, as in I18N-2. Content is edited only through new data migrations.
- **User data:** `FashionProfile` (signed-in user, or the session for anonymous users, like the skin profile), `OwnedItem`, `SuitDesign`. CASCADE on user delete. Measurements are personal data: consent checkbox, 90-day anonymous purge (same command family).
- **Never a fabricated product.** Every recommendation is an item type, a BDT price range for the user's budget tier and shop **search** links.
- **No photos of real people:** body-shape picker, suit configurator and shoes are inline SVG.
- **API:** `/api/v1/fashion/profile/`, `/api/v1/fashion/planner/` (GET next items; POST owned items), `/api/v1/fashion/suit/` (POST a configuration → advice and tailor-sheet data), `/api/v1/fashion/shoes/`. Same functions as the web views.
- **Languages:** every string wrapped; Bangla drafts in `docs/review/bangla-review.md` (section "Sprint 4 Fashion").
- **Design:** main-shell design language (base.html, the dashboard card styles).

## Research first (one commit each, `docs/research/`, sources cited, PROVISIONAL where evidence is thin)
1. **RS-4a body shape:**
   - women: FFIT-style formulas from bust/waist/hip (and high hip);
   - men: a shoulder/waist/chest typology;
   - the visual picker;
   - what each shape means for cut.
2. **RS-4b colour from skin tone:**
   - depth × undertone for South Asian / brown skin;
   - palettes with hex values;
   - colours to avoid;
   - how the Skin result can prefill it (the camera's cheek L* when stored; otherwise the user picks).
3. **RS-4c suit rules:**
   - British vs Italian;
   - single vs double-breasted;
   - 2 vs 3 buttons;
   - lapels, vents;
   - cut by body shape;
   - colour by skin tone;
   - fabric for Bangladesh by budget (tropical wool, wool-linen, poly-viscose);
   - shoe pairing;
   - the measurements a local tailor needs.
4. **RS-4d seasonal capsules:**
   - winter / summer / monsoon for the Bangladeshi middle class, "buy less, buy right";
   - item life, wears per year;
   - BDT price ranges by budget tier;
   - modest-wear and hijab-friendly options;
   - Bangladeshi garments (panjabi, salwar kameez, saree, fatua).

## Items
1. **FA-1 scaffold:**
   - the `fashion` app;
   - URLs `/fashion/`;
   - the home and dashboard Fashion cards link to it;
   - main-shell landing page;
   - `/api/v1/fashion/` routes registered;
   - the legacy `body_profile` templates are removed (unlinked; replaced).
2. **FA-2 fashion profile:**
   - form (web + API): gender presentation, style personas, occasions, budget tier, modesty level, city;
   - body shape from measurements (RS-4a formulas) or the SVG picker;
   - skin depth and undertone from a swatch picker, prefilled from the Skin result when it holds camera tone readings;
   - result: shape, palette (swatches) and short reasons.
3. **FA-9 Needs Planner:**
   - the persona × season capsule from content;
   - the user ticks what they own;
   - the next most useful items (top 3 first): cost per wear = mid price ÷ (wears per year × life years); gap priority first;
   - price range by budget tier, shop search links;
   - season from the Dhaka month (Nov–Feb winter, Mar–May summer, Jun–Oct monsoon; PROVISIONAL).
4. **FA-10 Suit Studio:**
   - guided rules (occasion → style, shape → cut and button stance, palette → colours, climate and budget → fabric);
   - the SVG configurator (cut, breasting, buttons, lapel, vents, colour; each click redraws);
   - a saved design;
   - a printable tailor sheet in Bangla and English (choices + measurements, print CSS).
5. **FA-11 shoes guide:** formal and casual pairing rules by outfit and budget, with SVG shoe shapes and shop search links.
6. **FA-12 fashion corpus:** `fashion/tests/fixtures/fashion_corpus.json`, cases for body shape, palette, planner, suit and shoes; changes need a written reason in `docs/archive/corpus-triage.md`, as for skin.

**Reviews:**
- django-reviewer on each item;
- typescript-reviewer on FA-2 (picker) and FA-10 (configurator);
- security-reviewer on the whole sprint diff;
- no clinical content, so healthcare-reviewer only if a fashion rule touches skin advice.
