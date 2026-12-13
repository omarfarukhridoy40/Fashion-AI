# Sprint 13 run file: scan → personal answer + BIZ-1

Branch `sprint-13/scan-and-suggestions`. Follow `docs/plans/ecc-token-rules.md` and CLAUDE.md. One item per session, in this order. Never merge.

## 1. BIZ-1 product suggestions (owner decision N-21)
Imported products may appear under a routine step or goal only if ALL hold: checked full ingredient list (not no_list/partial); the step's/goal's key ingredient present; right category for the step; no "Caution", "Caution: medicine" or "Not suggested" finding; personal verdict "Good fit"; no pregnancy flag for a pregnant user; active, with price and shop link. Max 3 per step/goal, ordered by fit then price (commission never). "Check the label on your pack" for retailer-copied lists; "We may earn a commission" line; admin can hide a product. Rewrite invariant R3 as these rules with property tests. Click counts per product/shop on the staff metrics page. Reviews: healthcare + django.
Done when: property tests prove no suggestion ever breaks a rule; empty state is honest.

## 2. SC-1 answer card (search/paste first, no camera)
One card for a product checked by search or paste: right for me or not (personal verdict), why, what to watch for, overlap with My Shelf, up to 3 cheaper fits (BIZ-1 rules). Anonymous users: the safety level + a quiz link. N-15 wording. Review: healthcare.

## 3. SC-2 label scan (camera → OCR in the browser)
Tesseract.js (self-hosted assets, English first), photo never leaves the device (same rule as the face camera). Show the read text with "Edit text"; if fewer than ~5 known ingredients are recognised, ask to hold steady or retake, no weak answer. Result = the SC-1 card. Works on a 360x800 phone; axe clean. Review: security (no upload, CSP).

## 4. SC-3 baby products + avoid list (owner decision N-22)
Product type comes from the product: catalogue category, or label/name words (baby, kids, infant, শিশু). Baby products get the baby check automatically, with a "Checking for: me / a baby" switch. The user's own avoid-list note always shows to the signed-in owner; on baby products as "On your avoid list: X (your own list)"; never changes the baby result. Review: healthcare + privacy.

## 5. Small items if time (else Sprint 14)
Stray `"\\"` msgid in `templates/fashion/planner.html`; T6 flaky Hypothesis deadline.

## Not in this sprint (Sprint 14)
Front-of-pack scan; result page as cards + goals at end of quiz + budget control; forms; Bangla fixes; camera page fixes; style feed (N-23); DF-3; clinical M2; shelf API.

## End
Full gate once, report `docs/reports/sprint-13.md` (short), brief §2/§10, PR. Bangla strings as PROVISIONAL drafts in `docs/review/bangla-review.md`.
