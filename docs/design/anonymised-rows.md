# Design: the anonymised rows and the 30-person minimum (SEC-1)

**Status:** build note, 13 December 2026 (Sprint 12, SEC-1). Origin: the OD-1 security review's LOW finding (`docs/reports/sprint-11.md`, "Needs the owner" 4). Owner rules: N-7 and N-18e (groups of 30+). Code: `skin/anonymise.py` (`MIN_GROUP_SIZE`, `GROUP_FIELDS`, `group_counts`), `skin/admin.py` (`AnonymisedSkinResultAdmin`). Tests: `skin/tests/test_sec1.py`.

## 1. What the rows hold

When a skin profile or a camera scan is deleted (delete my data, account deletion, the 90-day purge of logged-out visitors), a copy is kept **only if** the consent text it was given under said so (`KEEP_CONSENT_VERSIONS`, `SCAN_KEEP_CONSENT_VERSIONS`). Written by `skin/apps.py` through `skin/anonymise.py`.

| Table | Holds | Never holds |
|---|---|---|
| `AnonymisedSkinResult` | the month (stored as its first day, IC-0b); the questionnaire version; the structured answers (each a key from a fixed list: concerns, goals, age group, pregnancy, skin answers, camera bands); skin type, skin states, top and main concern, conflict, phased reason, red flag; the consent version | a user or session link, name, email, phone, free text ("anything I wrote"), a photo, the day or time |
| `AnonymisedCameraScan` | the month; the measurement version; the validated camera numbers, bands and quality numbers; the consent version | as above; never a photo or a frame |

Each row has a random id (UUID) and the tables are ordered by month and id, never in deletion order (S8-7 security review L3). One row is one deleted profile or scan, so a count of rows is a count of people (a person who saved, deleted, saved again and deleted again counts twice, which only makes groups look bigger than they are; see §4).

## 2. Why a minimum group size

A row names nobody. But a few answers together are close to a fingerprint: in a small group, "December 2026, oily, acne and pigmentation, pregnant, 28–35" may be one person, and someone who knows that a friend deleted their account that month can recognise them. The OD-1 review named exactly this: month, skin type, concerns, pregnancy and age group together could point to a person.

So no export, staff page or query helper shows a group of fewer than **30** people (`MIN_GROUP_SIZE`). A group that small is not shown at all: no count, no "fewer than 30", no "other" row.

## 3. The rules (`skin.anonymise.group_counts`)

1. **One field at a time, from a fixed list.** `GROUP_FIELDS` lists the fields a count may be grouped by: month, skin type, main concern, red flag and questionnaire version for results; month and measurement version for camera scans. Two counts by one field each cannot be combined into the count of a smaller group; a count by two fields at once ("oily *and* December") could single out a few people. The answers (pregnancy, age group, concerns), free text and the camera numbers are never grouped. Adding a field needs a security review.
2. **No group under 30.**
3. **No small remainder.** Another table, or the total, can show how many people there are; "Oily 30" next to "33 people" would tell that 3 are not oily. So a table shows nothing when 1 to 29 people would be left out of it. (Leaving out only the smallest shown group as well is not enough: with the rule known, "31 left out" would tell that a group of 30 and a group of 1 were hidden; security review LOW-4.)
4. **A filter does not get around it.** A caller that filters first (one month) gets the same rules within the filtered rows.

## 4. Where the rows can be seen

- **The admin page** "Anonymised skin results" shows only `group_counts` tables, one per field. It has no list of rows, no filters or search, and a single row cannot be opened, changed, deleted or added (403). Staff need the model's view permission; the owner is a superuser.
- **Nothing else.** There is no API, export, insights page or other query helper for these rows. `AnonymisedCameraScan` has no admin page. `skin.tests.test_sec1.NoOtherReaderTest` fails if any module outside the writers (`skin/models.py`, `skin/anonymise.py`, `skin/apps.py`) and the admin page names the models, and checks that the admin page reads them only through `group_counts`. DF-5 (the insights page, after launch) must use `group_counts` too.

Not covered, on purpose:
- **Database, shell and backup access** see every row, as do `manage.py dumpdata` and raw SQL. That is protected by server access (the owner only), not by this rule.
- **Live profiles** (`UserSkinProfile`) are identified data, protected by consent, delete my data and the purge. They are not anonymised rows.
- **Event counts** (the staff metrics page, `DailyEventCount`; `QuizStepCount`) hold no answers, only how many times something happened on a day, so they are not groups of people with health data. The purge command's "kept N" line is a count with no attributes.
- **Counting before and after an event** (security review LOW-3). Staff who open the page just before and just after one profile is deleted (for example around a purge run whose "kept N" line says 1) see which single-field groups grew by one, and so that person's month, skin type, main concern and red flag, though never a combination with the answers. Accepted for staff (the owner and people they trust). Before DF-5 shows counts to anyone else, round shown counts (to 5 or 10) or show a change only once it is 30 or more.
- **A missing month.** A row with no month (none today: the writer always sets it) is counted as its own group with a blank label, under the same rules.
- **Repeat rows.** A person counted twice makes a group look bigger than the people in it. That is rare (it needs two saved profiles, each deleted) and is accepted for now; a stored per-person key would undo the anonymity.

## 5. What did not change

What is stored is unchanged (the run file: "No change to what is stored unless the security reviewer asks for it"). The consent texts are unchanged.
