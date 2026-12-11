# Run: Sprint 9, the ingredient checker (11 December 2026)

**This is a fresh session.** The global rules of `docs/plans/run-sprints-3-5.md` apply (quality rules, PROVISIONAL decisions, stop rules), plus:
- **Run every long command in the foreground.** Never end your turn to wait for a background task.
- **Split the gate:**
  - flake8 + `check` + `makemigrations --check`;
  - `manage.py test skin`;
  - the other apps (`ai api core doctor fashion growth metrics user` + any new app);
  - JS tests;
  - e2e, one module at a time.
- **If context passes about 70%:** finish the current item, commit, push, append "State at handover" to this file, and stop.
- **Re-read this file** at the start and after any compaction.

## Step 0: PR #9 (Sprint 8)
- **Merge it only if the owner's prompt for this session says to.** If it does:
  1. `gh pr checks 9` must be all green;
  2. `gh pr merge 9 --merge --delete-branch`;
  3. `git checkout main && git pull`;
  4. watch CI on `main`.
- **If the prompt doesn't say so,** stop and ask.

## Owner decisions on the Sprint 8 open items
| Topic | Decision |
|---|---|
| Booking sign-up with no email check (open HIGH) | **Fix before the market launch, not the soft launch** (owner chose 1A). The fix then: a "confirm your email" button in the booking confirmation email. Add it to MASTER_PLAN's waiting list and `LAUNCH_CHECKLIST.md`. No code now. |
| Date on anonymised results | **Month, not day** (Claude's recommendation; the owner may switch it back, which is a one-line change). Item IC-0b. |

## What Sprint 9 builds (owner's idea, decided 11 Dec 2026)
**An ingredient checker by product name.** No barcodes (parked by the owner).

A user searches a popular product by name, or pastes an ingredient list, and gets:
- **For everyone, a safety check in three levels:**
  - 🔴 **Banned:** a banned ingredient, or a product banned by BSTI;
  - 🟠 **Restricted / medicine-only** (steroids, hydroquinone, tretinoin…): use only with a doctor's advice;
  - 🟡 **Good to know** (pregnancy, reactive skin, fragrance…).

  When nothing is found, it says **"No banned or restricted ingredients found"**. **Never the word "safe".** A product with **no ingredient list** gets a warning of its own.
- **For users with a skin profile, a personal verdict:** **Good fit / Not needed / Use with care / Not for you**, with reasons:
  - **does it suit me:** skin type, pregnancy (the code floor), reactive skin;
  - **how it helps me:** ingredients that target their top concerns, **weighted by position in the list**;
  - **do I need it:** duplicates their current routine ("you already have a niacinamide serum");
  - **will it clash:** for example an exfoliating acid on their retinol night;
  - red-flag users are pointed to a doctor.
- **Every ingredient explained** in plain words, in English and Bangla.

The **three data pillars:**
1. All common ingredients;
2. Banned, restricted and caution lists (EU + BSTI + ours);
3. A database of popular Bangladeshi products with ingredient lists. The owner's other Claude chat is collecting this as a CSV into `docs/data/`.

**Owner's constraint:** no extra questions for users.

## Branch
`sprint-9/ingredient-checker`, cut from `main` after Step 0. One commit per item. Open the PR with `gh`, watch the checks, and **don't merge**.

**First commit (docs):** this file; the IC-* IDs in brief §10; the two decisions above in brief §13 (dated 11 Dec 2026); the waiting-list and checklist lines.

## Items, in order
- **IC-0a research:** `docs/research/RS-20-ingredient-checkers.md`.
  - **Global apps** (Yuka, INCIDecoder, EWG Skin Deep, SkinSort, CosDNA, Think Dirty, COSMILE Europe): what they show, how they score, what has been **criticised** (alarmist hazard scores with weak evidence, unreliable comedogenic ratings), and what to copy (plain explanations, routine-clash checks, personal fit).
  - **Bangladesh context:** BSTI's banned whitening creams (mercury, hydroquinone), counterfeit "BSTI" marks, unlabelled products.
  - **Wording rules** that are fair and safe legally.
  - Then the design note `docs/design/ingredient-checker.md`: data model, matching algorithm, verdict rules and performance targets (verdict under 50 ms per product). **Build from this note.**
- **IC-0b:** anonymised results store the **month**, not the day. Data migration for existing rows, plus tests.
- **IC-1 ingredient knowledge**, about 800 common INCI ingredients (start from the EU CosIng inventory; respect its terms and cite it). For each ingredient:
  - its functions;
  - synonyms (Aqua/Water, Parfum/Fragrance, CI colour numbers, common marketing names, Bangla/Banglish names);
  - a plain "what it does" in English and Bangla;
  - flags with a source each: pregnancy (always including the code floor), irritant for reactive skin, EU-labelled fragrance allergen, exfoliant.

  **No comedogenic ratings.** Content via data migration + `load_initial_data`, admin-editable, healthcare-reviewer. Reuse the existing `Ingredient` model where it fits (extend it rather than build a parallel table) and keep the engine's current keys working.
- **IC-2 safety lists**, each entry with its source and date, admin-editable:
  - **banned** (EU prohibited substances relevant to cosmetics, mercury compounds);
  - **restricted / medicine-only** (one list shared with the S8-7 prescription list);
  - **BSTI-banned products by name** (from BSTI notices and news, with URL and date).
- **IC-3 parser and matcher** (pure functions):
  - split real-world labels (commas, slashes, brackets, "may contain", CI numbers, line breaks, typos via fuzzy matching with a threshold);
  - map each to an ingredient, keeping the order;
  - list the unknown words;
  - cache the product profile.
- **IC-4 verdict engine** (pure functions), as described above. **Replace the Sprint 6 trends verdict with this one engine** (no two verdict engines). Corpus of at least 100 cases (tricky labels, pregnancy, reactive, duplicates, clashes, banned and restricted), with a reason for any expectation change.
- **IC-5 products:** extend the Sprint 6 catalogue `Product` model (aliases including Banglish, the ordered ingredient list with the raw text, source URL, confidence, Bangladesh version, date) rather than a new model.
  - The `import_products docs/data/*.csv` command:
    - validates every row;
    - dedupes on brand + name + variant;
    - writes `docs/review/unknown-ingredients.md` (ingredients to add next);
    - flags "whitening/beauty cream with no ingredient list".
  - **If no CSV is in `docs/data/` yet,** build and test the importer with a small made-up fixture and report it. Never invent real products.
- **IC-6 search:**
  - fuzzy product search on brand + name + aliases (Postgres trigram, with a migration that enables the extension), Bangla and Banglish included;
  - "not found → paste the ingredient list";
  - a "suggest this product" form into an admin review queue.
- **IC-7 screens + API:**
  - search, product page (each ingredient explained, the safety levels, the personal verdict) and paste-a-list page;
  - English and Bangla, on the web and `/api/v1/`;
  - a short "we judge only what's printed on the label" note on every result;
  - e2e flows on a phone screen.

**Reviews:** healthcare-reviewer on the flags, verdict rules and wording; security-reviewer on search, the import command and the suggestion form; django-reviewer on each item.

**Done when:** all items are committed, the PR checks are green, `docs/reports/sprint-9.md` is written, brief §2 and §10 are updated, `/ecc:save-session` has run, and the final summary is posted (PR link, checks, totals, numbers of ingredients/products/flags loaded, anything that needs the owner). **Then stop.**
