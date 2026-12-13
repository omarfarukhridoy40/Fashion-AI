# Fashion AI — Master Plan v2 (owner direction, 9 December 2026; sprint order updated for Sprint 3 the same day)

> **What changed from v1:** the owner set the direction. All three pillars (**Skin, Fashion, Doctor**) go into the first public version. Work runs as **back-to-back sprints, not calendar weeks**. Each sprint ends with something visible deployed to **fashionai.bond**. Legal work is done later with a lawyer, before market launch. The avatar must cost us nothing per use. The goal is a useful product people come back to.
> **How it relates to `PROJECT_BRIEF.md`:** the brief is the engineering backlog and the rulebook. This file is the product direction, the sprint order, the research tasks and the review loop. IDs starting R-, T-, E-, S-, C-, L-, F- point at the brief. IDs starting SA-, FC-, FA-, TR-, DR-, GR-, BZ-, OPS- and RS- are defined here.

---

## 1. What we're building, and why people will use it instead of ChatGPT

**Fashion AI**: one profile, three services, built for Bangladesh.

| Pillar | What the user gets |
|---|---|
| **Skin** | A questionnaire, a camera check, or both (recommended). The result is a skin type, a routine, and products they can actually buy in BDT. They can track progress over time. |
| **Fashion** | Style profile, a "what do I actually need next" planner (buy less, buy right), seasonal and occasion picks, a Suit Studio, and trend picks that fit *them*. |
| **Doctor** | One tap to book a paid video consultation with a real dermatologist. The skin result goes with the booking. |

**Why this beats "upload a photo to ChatGPT"** (this is the pitch, and every feature must support at least one line of it):
1. **It remembers and tracks.** Your profile, routine, day counter, check-ins and before/after photos. ChatGPT gives a one-off answer.
2. **It's consistent and explained.** The same answers always give the same result, the reasoning is shown, and a dermatologist has reviewed the rules. A chatbot can give a different answer every time.
3. **It's local and buyable.** Bangladeshi products, BDT prices, authentic sellers, and advice built for humid, high-UV weather. It understands Banglish ("telte", "kalo dag").
4. **A real doctor is one tap away**, and the doctor sees your result.
5. **One profile covers skin and style.** Skin tone drives colour advice. Occasions (Eid, weddings, winter) drive what to buy next.
6. **It respects your wallet.** It says what you *need*, not what's trending, unless the trend fits you.

**Reach:** Facebook dominates. Bangladesh had about 77 million Facebook users in October 2026, and 18–24 was the largest age group. Every hook is designed to be shared on Facebook and Messenger first.

---

## 2. Calls I've made on the owner's ideas

| Owner idea | Call | How |
|---|---|---|
| 1. More accurate skin answers | **Yes, first sprint after the green build** | Engine v2: fix the known defects, add a confidence score, improve the questions (RS-11), and export the engine's full output matrix for the dermatologist (SA-1). |
| 2. Camera face analysis, user's choice of method | **Yes.** Recommend "both" | A free in-browser face scan (MediaPipe) measures shine, redness, under-eye darkness and tone evenness on the phone. An optional AI read (Claude Haiku 5.5 vision) adds acne and pigmentation signals for about $0.0003 a scan. Both feed the *same* engine as an extra signal source. Camera-only mode still asks 3 essential questions, because a camera can't feel "tight after washing". |
| 3. Hire a dermatologist to review all outputs | **Yes, and we make it efficient** | SA-1 generates every input combination (about 110k), groups them into unique outcomes, and produces a review sheet. The dermatologist reviews the rules plus one example per outcome group, not 110k rows. |
| 4. Paid doctor booking | **Yes, own lightweight booking first** | Doctor profiles, slots, booking with the skin result attached, video link, notes. Payments: confirm manually at first, then bKash checkout once the merchant account exists (DR-*). Red-flag and low-confidence results show "Book a dermatologist". |
| 5. Legal later; focus on users; grab every opportunity | **Agreed.** We keep 3 cheap trust items | A consent checkbox, "not medical advice" text, and a delete-my-data button. They cost a day and help trust and conversion. Business streams are in §6, growth hooks in GR-*. |
| 6. Avatar free first; 3D if free, else 2D | **Free path exists** | 3D: the MakeHuman base mesh exports as CC0, so we can morph it by body shape in three.js with no per-use cost. Suit Studio starts as a 2D clickable configurator (fastest), then 3D. Paid try-on APIs are dropped. |
| 7. Trends, seasonal needs, buy-less, suit guide | **Yes, a core Fashion v1 feature** | A Needs Planner (capsule logic per persona and season), Trend Picks shown *only when they fit the user*, and a Suit Studio (cut, breasting, buttons, fabric, colour) that produces a "tailor sheet" to take to a local tailor. |

### API-first (owner decision 9, 9 December 2026)

One backend serves the web app, the Android app and, later, B2B clients:
- A **versioned REST API at `/api/v1/`** (Django REST Framework, token auth, an OpenAPI schema from drf-spectacular) runs the same engine as the web pages.
- **Every new feature ships with its API endpoint.** The web pages keep server rendering for now.
- **Android:** first a Play Store app that wraps the mobile web app (a Trusted Web Activity, so the camera code is shared), built and installed on the owner's phone over USB once staging has HTTPS (AND-1). A native app on `/api/v1/` comes later if needed.
- **B2B (BZ-1)** reuses the same engine through the API, with API keys and rate limits.

What I'm deliberately **not** doing in v1:
- **Closet photo upload with an outfit engine.** It ships in v1.1. The v1 Needs Planner uses a quick "what I own" checklist instead, which is faster to build and faster for users.
- **Premium subscription.** Revenue in v1 comes from affiliate links and doctor fees.
- ~~**Bengali UI.**~~ *Changed by Sprint 3 decision 4 (9 December 2026):* full Bangla (English / বাংলা switch) ships in Sprint 3 (I18N-1, I18N-2).

---

## 3. Sprint order (each sprint ends deployed to staging on fashionai.bond)

**Sprint 0: Reconcile and green build**
- Brief items **R-1, R-2, T-1 … T-5, O-4**.
- **OPS-0:** deploy *now* to `staging.fashionai.bond` on Render Singapore. It's the existing app with the bug fix, so every sprint after this is visible live.

Done when: GitHub = local work, CI green, staging URL works.

**Sprint 1: Skin accuracy (engine v2)**
- **Decisions:** the owner answers D-1 … D-6 with Claude in one sitting. D-7 and D-8 are deferred to the lawyer.
- **Fixes:** E-1, E-4, E-5, E-8, E-10, E-11, E-12, then E-6, E-7, E-9 as decided.
- **SA-1 Engine matrix export:** a management command `export_engine_matrix`.
  - It runs every combination of the single-choice answers (3×4×3×4×4×4×4×4×3 ≈ 110k), plus a sampled set of concern and free-text combinations.
  - It groups results by outcome signature: type, states, top-3, mode, routine keys.
  - It writes `docs/review/engine_matrix.csv` and an HTML review sheet with one example per group and a "doctor's verdict" column.

  This is the dermatologist package for idea 3.
- **SA-2 Confidence score:** 0–100 from missing answers, contradictions between answers, and (later) camera disagreement. It's shown on the result page, with "Improve accuracy: add a face scan" when it's low.
- **SA-3 Question upgrades**, implementing the RS-11 questionnaire as written (`docs/research/RS-11-questions.md` §5; owner decision Q6, 9 December 2026):
  - a **dark-mark tendency** question (`mark_tendency`: "what's left after a pimple, bite or scratch heals?") instead of a Fitzpatrick skin-type question, because Fitzpatrick doesn't predict dark marks in South Asian skin;
  - a "blotting paper at midday" question for oiliness;
  - clearer wording, with Banglish hints;
  - optional pregnancy question (`pregnancy`, E-3);
  - age gets a "prefer not to say" (`unknown`) option, and `sleep` is dropped from the questionnaire.

  The corpus is extended for every change.
- **E-2 Red flags** → a referral banner, a basics-only routine, and a **"Book a dermatologist" button** (connects to Sprint 5, Doctor).

Done when: the corpus is green with the new cases, SA-1 produces the review sheet, and the confidence score shows on staging.

**Sprint 2: Camera check, API foundation and trust basics**
- **E-15 Pregnancy in free text** (decision 6): pregnancy words are no longer red flags; they switch on the pregnancy filter and show one awareness line.
- **S-5 + S-10 Trust basics** (decision 3, moved here from Sprint 5): consent checkbox (version + timestamp), "suggestions, not medical advice" text, delete-my-data, CASCADE on account delete, anonymous profiles deleted after 90 days. Built before the staging link is shared publicly.
- **OPS-0 prep:** production settings from env, WhiteNoise, `/healthz`, `render.yaml` (the owner connects Render).
- **API-1 `/api/v1/`** (decision 9), before FC-4, so camera data goes through the API from day one: skin analyze, my profile and routine, camera measurements.
- **FC-1 Capture:**
  - an in-browser camera using MediaPipe Face Landmarker (free, runs on the phone);
  - guidance overlay for light, distance and a frontal pose, plus "no makeup";
  - a quality gate that rejects dark, blurry or angled shots with a clear message;
  - photo upload as a fallback.
- **FC-2 On-device measurements** per face region (forehead/T-zone, cheeks, under-eye):
  - specular shine → oiliness;
  - Lab a* redness → sensitivity/redness;
  - under-eye vs cheek luminance → dark circles;
  - tone variance → uneven tone or pigmentation.

  The raw numbers are sent; **the photo never leaves the phone** in this mode.
- **FC-3 Optional AI read** (separate consent):
  - the photo goes to Claude Haiku 5.5 vision with a strict JSON schema: acne band, visible dark spots, shine, redness, under-eye, each with a confidence;
  - photos aren't stored by default.
- **FC-4 Fusion:**
  - a new engine signal source, `camera`, with its own weights;
  - disagreements show on the confirm screen ("Your photo shows more shine than you described. Keep or change?");
  - three modes: quiz, camera + 3 questions, both (recommended).
- **FC-5 Validation:**
  - beta users can opt in to donating labelled photos;
  - thresholds are tuned against quiz and dermatologist labels;
  - benchmark against a commercial skin-analysis API using its free trial.

  Thresholds are tuned for Bangladeshi skin tones and phone cameras.

Done when: all three modes work on a mid-range Android phone, and the camera signals visibly change the result.

**Sprint 3: Platform, Bangla and the Sprint 2 decisions** (added 9 December 2026; run file `docs/plans/run-sprints-3-5.md`, decisions in brief §13)
- **C-1 (part):** delete the old committed images in `app/face_photos/` and `app/body_photos/` and git-ignore both (decision 14).
- **E-16:** no salicylic acid cleanser on reactive skin (reaction `redness` or `burning`); a gentle non-active cleanser instead (decision 3).
- **CAM-1:** the camera is cautious-only (decision 1); no shine asks the `after_hours` question (decision 2); a "Not sure" option on every quiz question, counted as skipped; aggregate step drop-off counts.
- **S-11 + S-12:** legacy profiles ask for consent on the next visit and aren't used until then (decision 5); per-IP rate limit on anonymous web confirmations, and the privacy text says anonymous results are kept for 90 days (decision 8).
- **OPS-1:** Render hostname in hosts and CSRF origins automatically, an HSTS flag with a short max-age first, API docs on staging only (decision 9).
- **ARC-1 … ARC-3, AI-0, I18N-1, I18N-2:** as specified in `docs/ARCHITECTURE.md` (shared cache and content versioning; gunicorn, indexes, query budgets, timing, Sentry hook, outbound helper, idempotency; static CSS/JS, PWA, self-hosted MediaPipe, CSP; the provider-agnostic AI layer with a fake provider only; English / বাংলা).
- **SA-1b:** regenerate the review sheet and add an `ai_prereview` column filled by healthcare-reviewer (decisions 13 and 15). `doctors_verdict` is never touched.

Done when: the Sprint 2 decisions are in the code, the platform items pass their tests, and the questionnaire, results, routines and notes work in Bangla.

**Sprint 4: Fashion v1**
- **AND-1 Android app:** moved out of this sprint. It is an **attended session** (the owner's phone over USB) once staging is live with HTTPS (Sprint 3 decision, 9 December 2026). Same plan as before: a Play Store app that wraps the mobile web app as a Trusted Web Activity, so the camera code is shared.
- **FA-1 Scaffold** the `fashion` app and connect the home and dashboard buttons. It uses the main-shell design language.
- **FA-2 Fashion profile:**
  - gender presentation, style personas, occasions, budget, modesty level, city;
  - body shape from measurements (RS-4 formulas) or from a visual picker;
  - colour palette from skin tone, reusing the Skin result when there is one.
- **FA-9 Needs Planner (buy less, buy right):**
  1. A persona × season "capsule" list of essentials. For example, winter: 1 jacket (3–4-year life), 2 sweatshirts or sweaters, closed shoes. Summer and monsoon: breathable cotton, quick-dry wear.
  2. The user ticks what they already own.
  3. The app suggests the **next most useful item**, with a cost-per-wear explanation and options from several shops, budget first.
- **FA-10 Suit Studio** (formal section):
  - **Guided rules:** occasion → style; body shape → cut and button stance; skin tone → suit colours; Bangladeshi climate → fabric (tropical wool, wool-linen, poly-viscose by budget).
  - **Interactive 2D configurator:** British vs Italian cut, single vs double-breasted, 2 vs 3 buttons, notch vs peak lapel, vents, and fabric colour. Clicking changes the picture.
  - **"Tailor sheet":** choices plus measurements as a printable page to take to a local tailor.
  - Later: a Panjabi/Eid studio using the same engine.
- **FA-11 Shoes guide:** formal and casual pairing rules for suits and outfits, by budget.
- **FA-12 Fashion corpus:** test cases for the planner and suit rules, with the same discipline as the skin corpus.

Done when: a user can build a fashion profile, get the next 3 things to buy for the season, and design a suit and print the tailor sheet.

**Sprint 5: Doctor**
- **DR-1 Doctor profiles:** name, BMDC registration number (checked manually by the owner), fee, languages, availability slots. There's a simple doctor dashboard.
- **DR-2 Booking:**
  - the user picks a slot and attaches their skin result (with consent) plus optional photos;
  - confirmation and reminders by email/SMS;
  - cancel and reschedule.
- **DR-3 Payment:**
  - **Stage A:** the user pays the fee to the business bKash number, enters the transaction ID, and the owner confirms in the admin.
  - **Stage B:** bKash checkout once the merchant account is ready (RS-7).
- **DR-4 Consultation:**
  - a video link (Jitsi Meet, which is free and open-source, or a Google Meet link);
  - the doctor writes notes and recommendations, which are saved to the user's profile;
  - a follow-up reminder.
- **DR-5 Entry points:** red-flag results, low-confidence results, "not improving at day 42" check-ins, and a "Talk to a dermatologist" button on every result.
  - **Dashboard badge** (decision 2): "We suggested seeing a dermatologist", with a Book button, for users whose result had a red flag.
- **DR-6 Doctor control of the routine** (decision 7): the doctor can add, change or remove any product or step in a patient's routine. The patient sees "changed by Dr. X", and every change is logged. For pregnant patients, the doctor's view lists the ingredients to confirm. A doctor's change overrides the engine.

Done when: an end-to-end booking works on staging with a test doctor account.

**Sprint 6: Trends, growth and soft launch**
- **TR-1 Trend Picks:**
  - the owner curates weekly from Daraz bestsellers, Facebook pages and TikTok;
  - each trend item is tagged with fit-conditions (concern, skin type, persona, season, budget);
  - it's shown **only when it fits the user**, with the reason.
  - **"Is this viral product right for me?":** the user pastes or chooses a product and gets a yes/no with reasons from their profile. That's the hook.
- **GR-1 Shareable result cards:** a Skin Type card, a Suit design card and a Season Capsule card, as images sized for Facebook and Messenger, with a referral link.
- **GR-2 28-Day Glow Challenge:** routine streak, check-ins on days 7, 14 and 28, and an optional before/after (stored only with consent).
- **GR-3 Occasion planners:** Eid look, wedding guest, winter capsule. They're seasonal landing pages built for SEO and Facebook.
- **L-4 + P-1:** the real product catalogue (RS-1) and the logged affiliate redirect. Products come from multiple shops: Daraz, brand sites and verified Facebook shops.
  - **Per-product `pregnancy_safe` flag** (decision 8): each product gets its own flag, because a product can carry a secondary unsafe ingredient. Pregnant users only see products marked safe.
- **Skin goals move to the result page** (decision 5, RS-11 Q4).
- **GR-4 "Sign in with Google"** (Sprint 3 decision 7, 9 December 2026): make accounts effortless, so the silent claim of an earlier anonymous result stays safe on personal phones.
- **L-2 Events and metrics page.**
- **OPS-1 … OPS-4 (minimum):** production on Render Singapore with `fashionai.bond` pointed at it, backups, error tracking, `check --deploy` clean.
- **Soft launch:** friends, Facebook groups, 50–100 users. Watch the metrics daily and fix.

> **Covered by the unattended Sprint 6 run (`docs/plans/run-sprint-6.md`, 10 December 2026):** skin goals on the result page, L-4 + P-1 catalogue **structure** (no real products or affiliate IDs), TR-1, GR-1 … GR-4, L-2 and the launch checklist. **Not covered (needs the owner's accounts or presence):** OPS-1 … OPS-4 production and domain, real products and affiliate IDs, Google OAuth keys, the Sentry DSN, the soft launch itself. Sprint 7 (`docs/plans/run-sprint-7.md`) is launch hardening, no new features.

> **Sprint 8 (`docs/plans/run-sprint-8.md`, 11 December 2026):** pre-launch fixes S8-1 … S8-12 from the owner's answers to `docs/reports/runs-3-7-summary.md` (brief §13).

> **Sprint 9 (`docs/plans/run-sprint-9.md`, 11 December 2026):** the ingredient checker by product name (IC-0a … IC-7, brief §10); no barcodes.

**Waiting list (owner decisions, 11 December 2026; not for the soft launch):**
- booking reminders (the `doctor_reminders` cron); the booking and confirmation emails still go out immediately;
- admin two-factor sign-in (on the launch checklist, before the market launch);
- email verification for accounts;
- **before the market launch (owner decision 1A, 11 December 2026):** a "confirm your email" button in the booking confirmation email, closing the Sprint 8 booking sign-up HIGH;
- a "trying to conceive" option in the pregnancy question;
- women's suits in Fashion.

> **Sprint 10 (`docs/plans/run-sprint-10.md`, 12 December 2026):** product data refresh with categories as data, steroid-cream check, sunscreen coach, saved scans and skin progress, marketing opt-in, fashion prices (IC-8 … FA-13, brief §10).

**Waiting list → Sprint 11 (from the Sprint 10 run file, 12 December 2026):**
- DF-3: an optional district on the profile and booking, never in the quiz;
- DF-5: a private insights page (district, age group, season, groups of 30+); needs DF-3 and real users first;
- DF-6: the opt-in volunteer photo programme for FC-5; needs the dermatologist's grading form; uses the existing `private_storage` (as GlowPhoto does);
- F1 + F2: My Shelf with the clash check, then the avoid list;
- PR #10 LOW items: search filters on the similarity annotation (the GIN index isn't used); the unused `IngredientAlias.norm` index; a pasted list isn't checked against BSTI-named products.

> **Sprint 11 (`docs/plans/run-sprint-11.md`, 12 December 2026):** SP-1, OD-1, QA-1, QA-2, IC-12, IC-11, LOW; F1 + F2 and DF-3 if time (brief §10, decisions N-18a … N-18e).

**Waiting list → Sprint 12 (from the Sprint 11 run file, 12 December 2026):**
- F1 + F2 or DF-3, if not built in Sprint 11;
- DF-5: private insights page (district, age group, season, groups of 30+), after launch, once real users exist (N-18e);
- DF-6: volunteer photo programme (FC-5), once the dermatologist's grading form exists; reuse `private_storage` (N-18e);
- the earlier waiting list above (booking reminders, admin two-factor, email verification, "trying to conceive", women's suits).

> **Sprint 12 (`docs/plans/run-sprint-12.md`, 12 December 2026):** IC-13, OD-2, OD-3, QA-3, SEC-1, F1 + F2; DF-3 if time (brief §10, decisions N-19a … N-19c, N-20). Then GO-1: the soft launch on free hosting (N-20).

**Waiting list → Sprint 13 (from the Sprint 12 run file, 12 December 2026):**
- DF-3, if not built in Sprint 12;
- the owner's Bangla corrections (when the owner sends them: update the `.po` files and the seeds from `docs/review/bangla-review.md`);
- the dermatologist's answers (clash rules, medicated status, pregnancy flags without a source);
- DF-5 insights (after launch, groups of 30+); DF-6 volunteer photos (needs the dermatologist's grading form);
- a BSTI-named product with no linked substance (owner, 13 Dec 2026; healthcare review M2 of R-103): a pregnant user then gets no pregnancy guidance and the "pregnant_unchecked" reason is hidden. Reachable only if an admin removes a link, deletes the mercury row (`on_delete=SET_NULL`) or adds a notice without one; all 25 rows are linked today. Suggested: show that reason in this case, `on_delete=PROTECT` (a migration), the pregnancy effect in the field's help text;
- the earlier waiting list above.

**After soft launch, iterate (v1.1 → v2):**
- closet photo upload + outfit engine (FA-3/FA-4);
- 3D mannequin by body shape (FA-7, free CC0 base + three.js morphs), then a 3D Suit Studio;
- progress photos timeline;
- B2B API (BZ-1);
- own-product research (BZ-3).

---

## 4. Testing (applies to every sprint)

- **Rules engines** (skin, camera fusion, fashion planner, suit rules) each get a corpus with triage discipline, and the corpus runs in CI.
- **Views and flows:** Django tests for auth, booking, payment confirmation, consent and delete-my-data.
- **Mobile E2E:** the `e2e-runner` agent runs Playwright at 360-px width for the quiz, camera fallback, booking, suit studio and share card.
- **Camera:** a fixed photo set (various skin tones and lighting) with expected signal ranges, rerun whenever thresholds change.
- **Reviews:** `django-reviewer` and `security-reviewer` on every PR. `healthcare-reviewer` on anything that changes skin or doctor content.
- **Dermatologist:** sign-off of the SA-1 matrix before soft launch.

---

## 5. Hosting and domain

- **Domain:** `fashionai.bond` (registered at Nicnames, auto-renew on, expires 19 October 2027).
  - `staging.fashionai.bond` → Render staging service (CNAME).
  - `fashionai.bond` + `www` → Render production (records per Render's custom-domain guide).
  - TLS is automatic on Render.
- **Render Singapore:** web (gunicorn, WhiteNoise), Postgres, Key Value (cache, rate limits), cron (reminders, retention).
- **Media** (doctor attachments, optional before/after) goes in a private S3-compatible bucket with signed URLs.
- **Costs that scale with use:** Claude API for the optional AI face read and later tagging. These are fractions of a cent each at Haiku 5.5 prices, and there's a daily budget cap in settings.

---

## 6. Business: every revenue stream, in order

| # | Stream | When | Notes |
|---|---|---|---|
| BZ-a | Skincare affiliate (Daraz + others) | v1 | Logged redirect; official sellers only |
| BZ-b | Fashion affiliate / shop referrals | v1 | Multi-shop; budget-first |
| BZ-c | Doctor consultation fee (platform share) | v1 | DR-*; the doctor is paid per consult |
| BZ-d | Tailor referrals from Suit Studio | v1.1 | Partner tailors in Dhaka and Chattogram get the tailor sheet |
| BZ-e | Sponsored placement for local brands | v1.1 | Always labelled "Sponsored". Never overrides fit rules. |
| BZ-1 | **B2B skin-analysis API / widget** for BD pharmacies, skincare shops, salons and clinics | v2 | Local advantage over global vendors such as Perfect Corp, Haut.AI and Revieve: Bangla/Banglish, BDT catalogue, local price. Needs the camera module to be validated first (FC-5). |
| BZ-2 | Aggregated insight reports for brands (anonymised) | v2 | Which concerns, ingredients and price tiers are in demand, by segment |
| BZ-3 | Own skincare line, then own essentials apparel | Later | Built from the demand data in BZ-2 |
| BZ-4 | Premium subscription | Only if needed | Only if a feature has real per-use cost (for example, an AI advisor) |

---

## 7. Research: done now, and tasks for ECC

**Already checked (9 December 2026):**
- **In-browser face analysis:** MediaPipe's free Face Mesh / Face Landmarker gives 468 facial landmarks in the browser, enough to crop forehead, cheek and under-eye regions on the phone.
- **Open skin models are weak.** One public acne detector reports mAP50 0.47 and precision 0.50. So: rules + measurements + an optional AI read, validated by us, rather than trusting a public model.
- **Commercial benchmark:** Perfect Corp's skin API covers 15+ concerns and offers a free trial (40 units). They're the B2B competitor and a useful accuracy yardstick.
- **Local competitor, Bio-Xin DermaScan** (launched December 2025): a Bangladeshi skincare brand's web-based camera skin analyzer. It reports skin type and age, pores, acne, oiliness, wrinkles and hydration, and recommends that brand's own products. Our difference: brand-neutral, multi-shop, doctor booking, fashion, progress tracking.
- **Telemedicine market:** DocTime already offers video consultations with dermatologists (acne, hair loss) and accepts bKash, Nagad and Rocket. They're both the benchmark and a possible partner.
- **Avatars:** Ready Player Me shut down on 31 January 2026. MakeHuman models exported from official versions are CC0, which makes a free 3D body-shape mannequin feasible.
- **Audience:** about 77.1 million Facebook users in Bangladesh (October 2026), with 18–24 the largest group.
- **Data law:** PDPO 2025, amended February 2026. Deferred by the owner to a lawyer before market launch. Findings are kept in RS-3.

**Tasks for ECC.** Run with: `Run research task RS-x from docs/MASTER_PLAN.md §7`. Use the `research-ops` skill (or `market-research` for markets). Every claim gets a source and a confidence level; anything unverifiable is marked UNVERIFIED. Then the owner asks Claude to "review RS-x".

| ID | Question | Output | Sprint |
|---|---|---|---|
| **RS-11** | Better skin questions: validated self-assessment items (oiliness, sensitivity, Fitzpatrick-style tone), how other apps ask them, and a proposed revised questionnaire with no more than 12 items and the reasoning for each change | `docs/research/RS-11-questions.md` | 1 |
| **RS-2** | Clinical evidence per ingredient: concentration, skin-of-colour dark-mark risk, pregnancy status, interactions, humidity notes. List every disagreement with the current seed content. | `docs/research/RS-2-clinical-evidence.md` | 1 |
| **RS-12** | Camera method: thresholds and colour-space methods for shine, redness, under-eye darkness and tone unevenness on darker skin tones; lighting normalisation; the quality gate; a validation protocol | `docs/research/RS-12-camera.md` | 2 |
| **RS-4** | Fashion rules: body-shape formulas (FFIT-style for women, a men's typology), undertone → palette, colour harmony, Bangladeshi garment taxonomy and pairings, monthly climate/fabric rules, modesty levels, a capsule-essentials list per persona × season | `docs/research/RS-4-fashion-rules.md` | 4 |
| **RS-16** | Suit guide spec: British vs Italian vs American cut, breasting, buttons, lapels, vents, fabric by climate and budget, colour by skin tone and occasion, typical Dhaka tailor prices and lead times, the tailor-sheet fields | `docs/research/RS-16-suit-studio.md` | 4 |
| **RS-13** | Doctor service: own booking vs partnering (DocTime and others), typical dermatologist fees online, doctor sourcing and BMDC verification steps, video tools (Jitsi vs Meet), prescription and notes practice | `docs/research/RS-13-doctor-service.md` | 5 |
| **RS-7** | Payments: bKash merchant and checkout onboarding, documents, fees, sandbox; the manual-confirmation flow in the meantime | `docs/research/RS-7-payments.md` | 5 |
| **RS-1** | Product catalogue: 1–3 real products per ingredient per BDT tier from official sellers, plus fashion essentials per capsule item from several shops. Affiliate terms per shop. | `docs/research/RS-1-catalogue.md` + CSV | 6 |
| **RS-17** | Trend sourcing: how to spot viral skincare and fashion items in Bangladesh each week (Daraz bestsellers, Facebook pages and groups, TikTok, Google Trends), and a 30-minute weekly curation routine | `docs/research/RS-17-trends.md` | 6 |
| **RS-14** | Growth: hooks and channels for Bangladeshi 18–35s (Facebook/Messenger-first), what made local apps and pages go viral, a launch playbook for 100 → 1,000 users | `docs/research/RS-14-growth.md` | 6 |
| **RS-8** | Hosting and operations cost on Render Singapore at soft-launch and 10× scale; email/SMS provider for Bangladesh; error tracking | `docs/research/RS-8-ops-cost.md` | 0–6 |
| **RS-18** | Free 3D mannequin: MakeHuman CC0 base → glTF with body-shape morph targets in three.js, file size and performance on mid-range Android, garment approach for a 3D suit | `docs/research/RS-18-3d-avatar.md` | v1.1 |
| **RS-15** | B2B API market: global vendors (Perfect Corp, Haut.AI, Revieve) pricing and models; potential Bangladeshi buyers (pharmacies, shops, salons, clinics) and what they'd pay | `docs/research/RS-15-b2b.md` | v2 |
| **RS-5** | Closet photo pipeline: background removal (rembg) + Claude Haiku 5.5 tagging accuracy on local garments | `docs/research/RS-5-closet-pipeline.md` | v1.1 |
| **RS-9** | Competitor scan: skincare, fashion and telemedicine apps in Bangladesh and India. **Include Bio-Xin DermaScan**: use it as a normal user and record the flow, metrics, capture guidance and result screens. No decompiling or traffic interception. | `docs/research/RS-9-competitors.md` | 6 |
| **RS-3** | Legal pack: PDPO checklist, privacy policy and terms drafts. Kept for the lawyer before market launch. | `docs/research/RS-3-pdpo.md` | before market launch |

RS-6 (paid try-on) and RS-10 (premium pricing) are retired. v1 has no paid try-on and no premium.

---

## 8. Owner tasks (no agent can do these)

- **Sprint 1:** answer D-1 … D-6 with Claude. Find and contract the dermatologist, who reviews SA-1 and can also be the first doctor in Sprint 5.
- **Sprint 2:** recruit 10–20 friends with different skin tones for camera testing (with consent).
- **Sprint 5:** set up a business bKash number (then a merchant account). Recruit 1–3 doctors and verify their BMDC numbers.
- **Sprint 6:** sign up for Daraz affiliate and other programmes. Do the weekly trend curation. Run the soft launch in Facebook groups.
- **Before market launch:** hire a lawyer (RS-3 pack).

---

## 9. Review loop

1. ECC works one item per session (brief §12) and writes code, tests and reports in the repo. Research goes to `docs/research/`, plans to `docs/plans/<ID>.md`.
2. The owner tells Claude "review RS-12" or "review FC-2". Claude reads the files from `F:\Backend Project\Fashion-AI` and replies with **Accept**, **Fix list**, or **Reject with reason**.
3. Accepted work updates the brief (§2, §10, §13) and this plan.
4. At the end of each sprint, Claude does a sprint review against its "done when" line before the next sprint starts.

---

## 10. Sources for §1 and §7

- Facebook users in Bangladesh, October 2026: NapoleonCat (https://napoleoncat.com/stats/social-media-users-in-bangladesh/2020/)
- MediaPipe face-mesh skin analysis approach: https://www.c-sharpcorner.com/article/how-we-built-an-ai-powered-skin-analyzer-with-media-pipe-and-gpt-4o
- Open acne detector metrics: https://huggingface.co/mufasabrownie/glowlytics-skin-models
- Perfect Corp skin analysis API: https://yce.perfectcorp.com/vi/ai-api/products/skin-analysis-api ; https://yce.perfectcorp.com/ko/ai-api/products/skin-analysis-api
- DocTime: https://apps.apple.com/sb/app/doctime/id1586295223 ; https://apps.apple.com/us/app/doctime/id1586295223?l=ru
- Bio-Xin DermaScan launch: https://digibanglatech.news/161179 ; https://online-d11.thedailystar.net/business/organisation-news/press-releases/news/bio-xin-launches-ai-based-derma-scan-skin-analyzer
- Ready Player Me shutdown: https://avatarsdk.com/ready-player-me-alternative/
- MakeHuman licence (CC0 exports): https://en.wikipedia.com/wiki/Makehuman
- Claude Haiku 5.5 pricing: https://www.anthropic.com/claude/haiku
- PDPO and earlier v1 sources: see `PROJECT_BRIEF.md` history and RS-3.
