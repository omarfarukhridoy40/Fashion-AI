# For the dermatologist: what to check, and how

Thank you for reviewing Fashion AI's skin advice. This page takes about five minutes to read. The review itself is two files: the **engine matrix** (every routine the app can give) and the **clinical decisions** list (the judgement calls we made from the literature while waiting for you).

## What the app does

- A Bangladeshi user answers a short skin quiz (15 questions, in English or Bangla), and can optionally use the phone camera for shine, redness and skin-depth bands. The camera is not validated yet and is only used cautiously.
- Free text ("anything else about your skin?") is scanned for words in English, Bangla and Banglish. Some words are **red flags** (signs of infection, severe acne, a possible allergy, a changing mole or a sore that doesn't heal, steroid use and others). A red flag shows a "see a dermatologist" banner and limits the routine to basics: cleanser, moisturiser, sunscreen.
- The app gives a morning and night routine of **ingredients, not brands**. Some users get a **phased plan** (barrier first, actives later, over about 12 weeks) when their skin is reactive or damaged.
- **Pregnancy:** if the user says she is pregnant or breastfeeding, actives that are unsafe or unstudied in pregnancy are swapped out.
- The app never suggests a prescription-only medicine. Doctors on the platform (BMDC-verified) can change a patient's routine, and only they can add a prescription item.
- The app gives no diagnosis. Every result says it is not medical advice.

## 1. The engine matrix (`docs/review/engine_matrix.html`)

Open it in any browser. Each row is **one routine** and the kinds of people who get it: skin types, states, top concerns, how many answer combinations lead to it, and one example answer set.

**Start with the rows marked CHECK** in the "ai prereview" column. An AI did a first pass and flagged these, with a one-line reason; it is only a filter, not a review. Then look at the largest rows (the "share" column), because they reach the most users.

For each row, fill in **doctor's verdict** (OK, CHANGE or WRONG) and **doctor's notes**. The CSV version (`engine_matrix.csv`) has the same columns if a spreadsheet is easier. Send the file back; every change you ask for becomes a content update and a test.

The matrix was regenerated after the Sprint 8 changes, so it shows the routines as they are today.

## 2. The clinical decisions (`docs/review/clinical-decisions.md`)

These are open questions from the last eight sprints. The owner asked us not to wait, and not to add questions for users, so we chose the **safe, evidence-based option** each time from our research notes (`docs/research/RS-2-clinical-evidence.md`, which cites AAD, NICE, the FDA and published trials). Every row is marked **pending dermatologist verification**.

The list has four parts:
- **A.** Decisions the owner made (red flags for moles and sores, pregnancy "prefer not to say", prescriptions, data). Check that the medical side is right.
- **B.** Places where we kept today's behaviour because it is already the safe choice.
- **C.** Changes we made in Sprint 8: wording, phased plans by skin type, the salicylic acid cleanser at night only, more caution when the user isn't sure how her skin reacts, and others.
- **D.** Questions only you can answer, such as prescription strengths and the steroid advice.

Please check **C-10 (steroid creams)** first: our source for it is marked unverified.

## 3. Other things worth a look

- `app/skin/red_flag_words.py`: the mole and sore words, including the rule that catches a mole word and a change word in the same sentence.
- `app/skin/rx_only.py`: the medicines the app treats as prescription-only.
- The Bangla wording is reviewed separately by a native speaker (`docs/review/bangla-review.md`), but tell us if a medical term reads wrong.

## How to send feedback

Write in the two files directly, or send notes by email with the row id (matrix) or the decision number (for example "C-4"). Nothing you change needs a programmer to understand the medicine: we turn each note into a content update and a test, and send you the new matrix.
