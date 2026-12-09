# FC-5: camera check validation plan

Status: **plan only, no code.** Written in Sprint 2 (9 Dec 2026), after FC-1, FC-2 and FC-4 shipped with provisional thresholds and FC-3 was built behind a flag.

## 1. Why this is needed

The camera check turns four on-device measurements into bands (`none` / `mild` / `marked`):

| Signal | Measurement (FC-2, `skin/camera.py`) | Provisional thresholds |
|---|---|---|
| Oiliness | T-zone shine fraction (specular highlights) | 0.02 / 0.06 |
| Redness | cheek a* minus T-zone a* | 3 / 6 |
| Dark circles | cheek L* minus under-eye L* | 6 / 12 |
| Uneven tone | cheek L* standard deviation | 4 / 7 |

These numbers come from the literature and from synthetic images. **None has been checked against real Bangladeshi faces.**

Known risks, from the Sprint 2 reviews:

- **Redness on brown skin.** Redness (erythema) shows less contrast on medium and deeper skin, so thresholds of 3 and 6 are probably too high there. This gives false negatives.
- **Redness confounders.** T-zone acne, sunburn or central redness raise the reference area and hide cheek redness. Heat flush and blush give false positives.
- **Shine.** One photo has no time anchor. Moisturiser, sunscreen, sweat in heat and humidity, a flash or a point light all add shine. The shine threshold was relaxed for brown skin in Sprint 2 (`min_l` 55), and that also needs checking.
- **Uneven tone.** Beard or stubble, side lighting, cheekbone shadow and acne marks all raise the tone spread.
- **Under-eye darkness.** Overhead light shadows the tear trough. Darker under-eyes are often constitutional on South Asian skin.
- **Quality gate.** The limits for sharpness, brightness and pose were not calibrated on real phones (common Android models in Bangladesh).
- **Region landmarks.** Not checked on real faces. The forehead region may include hair, hijab or brows.

Until FC-5 is done, the engine treats the camera cautiously. After the healthcare review (Sprint 2):

- Camera weights stay below the user's own answers.
- The camera never moves the oil-based safety gates.
- Shine standing in for the after-hours answer is capped at "oily_tzone".
- Sensitivity stays in the top three when the user reports reactions.
- A disagreeing redness reading still counts a little.

**Open owner decision:** should camera bands stay display-only (weight 0) until this plan is done?

## 2. Who

- **Dermatologist:** a Bangladesh-registered dermatologist (BMDC), paid as a consultant, who is not part of any product brand. They grade every donated photo blind to the camera numbers and to the user's answers.
- **Beta users:** at least 150 adults (18+) with Fitzpatrick types III to VI, recruited to give a spread of:
  - Skin tone: at least 40 users each in types III-IV and V-VI.
  - Sex.
  - Age band: 18-24, 25-34, 35+.
  - Region: Dhaka plus at least two other divisions.
  - Phone: at least 5 common models, including low-end ones.
- **Exclusions:** pregnancy is not an exclusion. Under-18s are excluded. People with an active skin infection or open wounds on the face are excluded from photo donation, but they may still use the app.

## 3. What is collected

For each participant and session:

1. The on-device measurements and quality numbers (the same JSON that is sent to `/api/v1/skin/camera/`) and the bands.
2. The questionnaire answers.
3. **Only with separate photo-donation consent (section 4):** the photo itself, uploaded to a separate research store and never to the app database.
4. The dermatologist's blind grading of the photo, on the same scales: shine, redness, dark circles and uneven tone as none / mild / marked, plus their own notes on confounders (makeup, lighting, beard, active acne).
5. The context at capture: hours since washing, anything applied since, indoor or outdoor light, and phone model. These are asked in the beta build only.

Repeatability: a subset of 30 participants takes three photos in one session and returns after 7 days, so we can measure test-retest agreement.

## 4. Photo-donation consent

Photo donation is a separate, explicit, opt-in step. It is never bundled with the questionnaire consent (S-10) or the FC-3 AI-read consent.

- **Plain language in Bangla and English, covering:**
  - what is collected (the face photo, the measurements and the answers);
  - why (to check and tune the camera check);
  - who sees it (the research team and one dermatologist);
  - where it is stored (a separate encrypted research bucket, access-logged, in a region the owner approves);
  - how long it is kept (until the validation ends, at most 12 months, then deleted);
  - that it is never used for advertising, model training by third parties, or anything other than this validation.
- **Withdrawal:** a one-tap withdrawal from the profile page and by email. Withdrawal deletes the photo and its grading within 7 days. Already-aggregated statistics stay.
- **Granularity:** separate tick boxes for (a) photo storage and grading, and (b) use of the anonymised measurements in a published summary.
- **No incentive tied to photos.** Any beta incentive is the same whether or not the user donates a photo.
- **Ethics:** owner decision on whether to seek review from an institutional ethics committee in Bangladesh (for example BMRC) before recruitment. This is recommended if results will be published.
- **Data protection:** follow Bangladesh's data-protection rules in force at the time, and the app's privacy policy, which must be updated before recruitment.

## 5. Analysis

For each signal:

1. **Agreement:** weighted Cohen's kappa between the camera band and the dermatologist's band. Report it overall and for each Fitzpatrick group (III-IV and V-VI).
2. **Threshold tuning:** for each measurement, choose cut-points that maximise agreement with the dermatologist. Use a ROC curve for "mild or more" and one for "marked". Constraints:
   - The tuned thresholds may differ by skin-tone group only if the owner and the dermatologist agree that is acceptable. The app does not ask for skin tone today.
   - Redness cut-points are chosen to keep false negatives low (sensitivity of at least 0.8 for "mild or more"), because missing redness errs toward stronger actives.
3. **Fairness check:** the agreement gap between the skin-tone groups must be no more than 0.1 in kappa. Otherwise the signal stays display-only for the group where it underperforms.
4. **Repeatability:** intraclass correlation (ICC) of the raw measurements across the three photos and the 7-day revisit.
5. **Quality gate:** the share of good photos rejected and bad photos passed, for each phone model. Recalibrate the sharpness and brightness limits.
6. **Engine effect:** re-run the corpus and the beta answers with the tuned thresholds. Report how many routines change, and in which direction.

**Acceptance bar (per signal), proposed:**
- kappa at least 0.6 overall and at least 0.5 in each skin-tone group;
- ICC at least 0.7;
- dermatologist sign-off.

A signal that misses the bar stays display-only (weight 0) or is removed.

## 6. Deliverables

- An updated `THRESHOLDS`, `QUALITY_LIMITS` and `SHINE` in `skin/camera.py` and `measure.js`. Changing them bumps `MEASUREMENT_VERSION` and needs new corpus cases with the reason in `docs/archive/corpus-triage.md`.
- A short validation report in `docs/research/` with the kappa and ICC tables per group, the confounders found, and the dermatologist's sign-off.
- Updated copy on the confirm screen if a signal is dropped or downgraded.
- The decision on FC-3, the AI read: whether its output is compared against the same dermatologist grades before it is ever turned on.

## 7. Rough timeline and cost (owner to confirm)

| Step | Time |
|---|---|
| Consent text, privacy policy update, ethics decision | 2-3 weeks |
| Beta build with capture-context questions and the donation flow | 1 sprint |
| Recruitment and capture | 4-6 weeks |
| Dermatologist grading (about 150 participants × 1-3 photos) | 2-3 weeks |
| Analysis and threshold update | 1 sprint |

Costs that need owner approval: the dermatologist's fee, participant incentives, research storage, and an ethics review fee if one is sought.

## 8. Open questions for the owner

1. Should camera bands stay display-only (weight 0) until FC-5 passes?
2. Should the app ask skin tone (Fitzpatrick or Monk scale) at all, if per-group thresholds turn out to be needed?
3. Which dermatologist and research storage provider should we use, in which region?
4. Should we seek ethics committee review, and publish the results?
5. Should FC-3 (the AI read) be part of this validation, or deferred?
