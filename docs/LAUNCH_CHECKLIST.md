# Launch checklist (soft launch)

The owner's to-do list before the soft launch. Everything below needs an account, money, a signature or a professional's sign-off, so the code ships with each one **switched off** until its environment variable or admin entry exists. Tick each box when it is done.

Last updated: Sprint 6 (10 December 2026).

## 1. Hosting and domain
- [ ] **Render paid plan** for the web service and Postgres. The free plan sleeps and its disk is wiped on every deploy.
- [ ] **Domain** bought and pointed at Render, with HTTPS confirmed.
- [ ] Set `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` (https://…) and `SITE_URL` (https://…) to the domain.
- [ ] Turn on HSTS in two steps: first `DJANGO_HSTS=short` for a day, then `DJANGO_HSTS=full`. Add `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=1` only if every subdomain is HTTPS, and `DJANGO_SECURE_HSTS_PRELOAD=1` only before submitting to hstspreload.org.
- [ ] `DJANGO_NUM_PROXIES` equal to the real number of proxies in front of the app (1 on Render; S8-12: render.yaml sets 1 until Cloudflare, then 2 in the same deploy that adds Cloudflare). Too low and every user shares one rate-limit bucket; too high and an attacker can forge `X-Forwarded-For` and is never throttled.
- [ ] `MEDIAPIPE_MODEL_SHA256` pinned (S8-12): after the first deploy, open the build log, find the line `face model sha256 <hash>` printed by `fetch_mediapipe --strict`, and paste the hash into Render → Environment. From then on a changed model file fails the build instead of reaching users. Update it only on purpose, when the MediaPipe version in `fetch_mediapipe.py` changes.
- [ ] A shared cache in production: `REDIS_URL` or the database cache, never locmem with more than one worker (rate limits would be per worker).
- [ ] A request body limit at the proxy or CDN (about 20 MB). The app also stops file uploads past 16 MB as they stream.
- [ ] **Secret admin address (S8-3):** set `DJANGO_ADMIN_URL` in Render to a hard-to-guess path (for example `office-` plus 6 random letters and digits). Bookmark `https://<domain>/<that path>/`. `check --deploy` warns (doctor.W005) while it is still `/admin/`, and a production deploy on Render **refuses to start** without a path of at least 12 characters.
- [ ] **Before the market launch (not the soft launch):** two-factor sign-in for the admin (owner decision 2, 11 December 2026).
- [ ] `pip-audit` (or GitHub Dependabot) on `requirements.txt` before launch, especially Pillow, django-allauth and django-storages.
- [ ] Optional: `REDIS_URL` (Render Key Value) for the shared cache and rate limits. Without it, the database cache is used.

**Rotating the secret key** (if it leaks, or as routine; Sprint 10 security review S3). The opt-out link in every marketing
email (`/account/unsubscribe/<token>/`) is signed with `DJANGO_SECRET_KEY` and never expires, so a plain key change would break
every link already sent (and sign everyone out). Instead:
1. In Render → Environment, set `DJANGO_SECRET_KEY_FALLBACKS` to the **current** key, then set `DJANGO_SECRET_KEY` to a new
   random value (`python -c "import secrets; print(secrets.token_urlsafe(50))"`). Save; Render redeploys.
2. Old opt-out links, sessions and password-reset links still work (Django checks the fallback key); everything new is
   signed with the new key.
3. Keep the old key in the fallbacks for as long as old emails may be opened (we suggest at least a year for opt-out links).
   If the old key leaked, remove it sooner: old opt-out links then stop working, so send the next email with fresh links
   first. Removing it also signs out anyone still on an old session.

## 2. Backups
- [ ] Render Postgres daily backups on, with point-in-time recovery if the plan offers it.
- [ ] One test restore into a scratch database, written down with the date.
- [ ] Backups of the photo bucket (versioning or a lifecycle copy), or a written decision that photos are not backed up.

## 3. Error reports
- [ ] **Sentry** project created, and `SENTRY_DSN` set. `SENTRY_TRACES_SAMPLE_RATE` stays 0 unless performance tracing is wanted.
- [ ] `DJANGO_ADMINS` set to the address that receives server errors and bKash transaction IDs.

## 4. Email and SMS
- [ ] An email provider (SMTP) and the `EMAIL_*` variables, with `DEFAULT_FROM_EMAIL` on the domain (SPF and DKIM set up).
- [ ] **SMS provider** chosen and connected. `doctor/notify.send_sms` is a stub today: booking reminders go by email only. Accounts made with Google have no phone number and get no SMS.

## 5. Google sign-in
- [ ] A Google Cloud OAuth client (web application). Authorised redirect URI: `<SITE_URL>/accounts/google/login/callback/`.
- [ ] `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` set. Without both, the button is hidden and the routes return 404.
- [ ] OAuth consent screen published (app name, privacy policy URL, support email).
- [x] Decided (owner, 11 December 2026): no email verification. Today addresses are not verified, so someone could register another person's address first and block that person's Google sign-in (security review, Sprint 6).
- [ ] Decide: should a Google sign-in with the email of an existing password account join that account? Today it does not, and the user is asked to sign in with their password (PROVISIONAL).

## 6. Photos (doctor bookings, Glow Challenge)
- [ ] An S3-compatible bucket (AWS S3, Cloudflare R2 or Backblaze B2), **private**, with no public access.
- [ ] `PRIVATE_STORAGE_BACKEND=storages.backends.s3.S3Storage` plus `PRIVATE_STORAGE_BUCKET`, `PRIVATE_STORAGE_ENDPOINT_URL`, `PRIVATE_STORAGE_REGION`, `PRIVATE_STORAGE_ACCESS_KEY` and `PRIVATE_STORAGE_SECRET_KEY`. Without them, photo uploads are switched off outside development (deploy warning doctor.W001).

## 7. Money
- [ ] **bKash** merchant or personal number for consultation fees, set as `BKASH_NUMBER`. Without it, patients are not told where to pay (deploy warning doctor.W003).
- [ ] **Affiliate accounts**: Daraz and the brand sites. Put the affiliate tags in the admin (Shop affiliates) or `AFFILIATE_TAGS`. Without them, links go out untagged.
- [ ] **Real catalogue (RS-1)**: real products with checked ingredient lists, prices and the pregnancy-safe flag, imported with `import_products` (try `--dry-run` first). Demo rows are never shown with DEBUG off.

## 8. Clinical and legal sign-off
- [ ] **Dermatologist's review (Sprint 8):** send `docs/review/dermatologist-package.md`; they check `docs/review/engine_matrix.html` (CHECK rows first) and every row of `docs/review/clinical-decisions.md` (C-10, steroid creams, first).
- [ ] **Dermatologist's sign-off** on the review sheet: the clinical rules, the red-flag list, the pregnancy floor, the Trend Picks checks and every item marked PROVISIONAL in the sprint reports (docs/reports/).
- [ ] **Lawyer review**:
  - Bangladesh data protection (the PDPO / Personal Data Protection Ordinance as in force at launch);
  - the minimum age and parental consent;
  - telemedicine rules for paid doctor consultations;
  - **the lawyer confirms telemedicine prescribing before the market launch** (Sprint 8 lets BMDC-verified doctors mark a routine step as a prescription; each one is labelled with the doctor's name and BMDC number and logged);
  - **the anonymised research copy (Sprint 8, S8-7):** everyone's structured answers are kept without identity, with the **month only** since Sprint 9 (IC-0b), under the main consent; the reviewers suggest the month only and a separate optional research consent;
  - **sign-up at booking without email verification** (owner decision 2): it shows whether an email has an account and lets someone register another person's email. **Owner decision 1A (11 December 2026): fixed before the market launch** with a "confirm your email" button in the booking confirmation email (see below);
  - the privacy policy and terms pages (the footer links are placeholders today).
- [ ] **Before the market launch (not the soft launch):** a "confirm your email" button in the booking confirmation email (owner decision 1A, 11 December 2026).
- [ ] Verified doctors only: each doctor's BMDC registration checked in the admin before their profile is shown.

## 9. Language
- [ ] After the first deploy of Sprint 8: `python manage.py backfill_red_flag` once, so saved results pick up the new mole and sore red flags.
- [ ] **Bangla review**: a native speaker reviews and corrects `docs/review/bangla-review.md`, and the .po files are updated from it.

## 10. Final check before going live
Run with the production values (in the Render shell or locally with the same variables):

```
python manage.py check --deploy
```

It must report **no issues**. Sprint 6 confirmed this with production-like values, including `DJANGO_DEBUG=0`, `DJANGO_ENVIRONMENT=production`, a strong `DJANGO_SECRET_KEY`, the domain, SSL redirect, `DJANGO_HSTS=full` with subdomains and preload, the static manifest, `DJANGO_CSP=enforce`, `DJANGO_ADMINS`, `BKASH_NUMBER` and the S3 storage variables. Any warning that is left is one of the boxes above.

- [ ] `python manage.py migrate` and `python manage.py load_initial_data` on the production database.
- [ ] A staff account created, and `/staff/metrics/` opens.
- [ ] One full test run on the live site: the skin quiz, save, a doctor booking (with a test doctor), a share card and Google sign-in.
