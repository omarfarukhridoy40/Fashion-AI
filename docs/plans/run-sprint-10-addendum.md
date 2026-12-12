# Sprint 10 addendum: awareness, not alarm (owner decision N-15, 12 Dec 2026)

**Apply this now, as IC-8c, before you finish IC-9 and IC-10.** It changes words and looks only: no engine levels or corpus keys.

## The owner's decision
The app informs; it never blocks. In the owner's words: "we will only set caution, awareness, we don't block things."
- Don't call a product banned or harmful when it isn't.
- Don't over-hype bans or restrictions, and don't make everything critical.
- A doctor sometimes prescribes something that isn't good long-term because the patient needs it now.
- People buy night creams and whitening creams for real reasons in their lives.

After the soft launch, the dermatologist decides what (if anything) becomes stronger or is removed. Until then, every clinical text is PROVISIONAL.

## The rules
They apply wherever the checker or a flow speaks: web, API, English and Bangla.
1. **Nothing is blocked or hidden.** Every product stays searchable and viewable, and the user can always save it or add it to a routine. No feature refuses a product. Search results carry no "banned" or "restricted" badges; the notes are on the product page.
2. **No commands.** Never write "don't use", "do not buy", "stop", "never" or "hold off". Say what was found and what it means, and let the user decide. Allowed phrasings:
   - "you may prefer another product";
   - "if a doctor prescribed it, use it the way they advised";
   - "ask a doctor if …";
   - "check your pack".
3. **"Banned" only when literally true, always with where and since:** "not allowed in EU cosmetics since 2022". Never call a restricted ingredient, a medicine or a product with no list "banned". Never present an EU rule as a Bangladeshi ban. A BSTI notice is stated as a fact: who named the product, when, why, and the source.
4. **Respect the doctor.** A prescription medicine reads: "a prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised."
5. **A calm look:**
   - no red; amber for caution, neutral grey for information;
   - no "danger", "toxic", "harmful", "dangerous" or "warning", and no exclamation marks or alert icons;
   - one short line first, details below.
6. **The dermatologist reviews later.** Add a section "Caution texts for review" to `docs/review/dermatologist-package.md` listing every caution text (English) with where it appears, so he can strengthen, soften or remove each one after the soft launch.

7. **Both sides, for everyone (owner, 12 Dec, N-16).** When the app speaks about a product, an active ingredient or a medicine, it gives both:
   - **what it may do:** honest and realistic, with a time frame where known, e.g. "may fade dark spots over 8 to 12 weeks". No promises such as "makes you fair".
   - **what to know:** the side effects, stated **specifically**. Say what can happen, with what use and to whom, and give the source.

   This includes pregnant and breastfeeding users: they get both sides plus the pregnancy point, and are never blocked.

   **Calm does not mean vague.** "Mercury can damage the kidneys and nerves" stays as specific as it is. Only the tone and the commands go. Reels show only the result; this app shows the result and the cost. Apply this to IC-9 (what a steroid cream does fast, and what long use does) and IC-10 (what sunscreen prevents, and what too little means). The full benefits-and-side-effects content for common actives is a Sprint 11 item (IC-11).

## IC-8c · What changes
Engine levels (`banned`, `restricted`, …) and personal-verdict keys stay as they are. Only the labels, texts and CSS change.

| Now | New (shown to the user) |
|---|---|
| Safety level `banned`, red border | "Caution", amber border |
| `restricted`, orange-red border | "Caution" (a medicine: "Caution: medicine"), amber border |
| `good_to_know` | "Good to know", neutral |
| `none`, green border | "Nothing flagged", neutral (green reads as "safe"; N-5) |
| `partial`, `no_list` | as now, neutral |
| Personal verdict "Not for you" | **"Ask a doctor first"** when the reason is pregnancy, medicine_only or red_flag; **"Use with care"** for every other reason |

**Texts in `skin/ingredients/verdict.py`, rewritten.** Match each sense, and update the Bangla drafts for the Bangla review.

| Text | New wording |
|---|---|
| `banned_substance` ("banned in cosmetics in %(where)s since …") | "It contains %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s." The retailer variant keeps "The list on … (checked …)" and "check the label on your pack". |
| Personal, EU ban ("We'd choose another product … don't use it.") | "Its list includes something not allowed in EU cosmetics (see the safety notes). If your pack lists it too, you may prefer another product." |
| Personal, regulator list ("It is on a banned list … Don't use it.") | "It includes something on a regulator's list (see the safety notes)." |
| `medicine_only` | "It contains a prescription medicine. If a doctor prescribed it, use it the way they advised; if not, ask a doctor first." |
| `red_flag` ("needs a dermatologist first. Hold off new products …") | "Your answers suggest seeing a dermatologist. It's worth asking them before you add new products." |
| `NO_LIST_WHITENING` and the `no_list_whitening` personal text | "We found no ingredient list for this whitening or beauty cream. BSTI has found mercury in some creams sold without a list, and mercury isn't printed on labels. If you use it, buy from a trusted seller and look for the list on the pack." Verdict "Use with care". |
| Any other "don't", "never" or "hold off" in checker, steroid, sunscreen or progress texts | Rewritten under rule 2 |

**Tests:**
- Update every test that asserts old wording. Give each the reason "owner decision N-15 (12 Dec 2026)". This is a wording decision, not "fixing to green".
- Corpus verdict keys and levels are unchanged.
- Add one test that scans the checker's user-facing English strings for "don't use", "do not use", "never", "dangerous", "toxic", "harmful", "banned list" and "!". Keep a small reviewed allowlist only if a real case needs one.

## IC-9 (steroid check) under N-15
Replace the run file's wording:

| Run file says | New wording |
|---|---|
| "use it only on a doctor's advice" | "This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised." |
| "never on the face to lighten skin" | "Used for a long time on the face, or to lighten skin, it can thin the skin and cause acne and marks." |
| "never on an itchy ring-shaped rash" | "On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is." |
| Red-flag flow ending | "It's worth showing this to a doctor", plus the booking link. No alarm. |

The medicine entries stay searchable like any product.

## IC-10 (sunscreen coach) under N-15
The amount and cost are guidance: write "about" and "at least". There is no wording that shames using less.

## Records
- Brief §13: N-15 with the owner's words.
- `docs/review/clinical-decisions.md`: the rule.
- The dermatologist package: the caution-texts section (rule 6).
- `docs/reports/sprint-10.md`: list the texts that changed.
