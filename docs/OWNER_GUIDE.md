# Owner guide

This guide covers the jobs you do each week to run Fashion AI. Each job takes a few minutes.

**Where:** the admin is on a **secret address** (Sprint 8, S8-3), not `/admin/`. It is the value of `DJANGO_ADMIN_URL` in Render (Dashboard → the web service → Environment). For example, if it is `office-7f3k2q`, go to `https://fashionai.bond/office-7f3k2q/` and sign in with your owner account. Bookmark it, and don't share or post it. `/admin/` itself shows "page not found". If you forget it, read it again in Render; changing it there (and redeploying) moves the admin. The first box on the page is **Your weekly jobs**. It shows how many things are waiting for you. Click a line to go straight to them.

**A good habit:** do the jobs in this order, once a week. Check payments more often, every day if people are booking.

---

## 1. Add and verify a doctor (BMDC)

Doctors don't sign up on their own. You add them, and patients see a doctor only after you verify them.

**Add a doctor:**
1. Ask the doctor to register on the site like any user, with their own email.
2. In admin, open **Doctors** and click **Add doctor**.
3. Pick their account in **User**. Fill in the name as patients will see it, the **BMDC registration number** and the **Fee (BDT)**. Leave **Verified** unticked.
4. Click **Save**. The doctor can now open their own doctor page and add time slots, but patients can't see them yet.

**Verify the doctor:**
1. On the admin home page, click **Doctors to verify (BMDC)**.
2. Note the doctor's **BMDC registration number** and name.
3. Click **Open the BMDC site**. Search for the number there.
4. Check that the number exists, that the name matches, and that they are a dermatologist.
5. If everything matches, go back to the list. Tick the doctor, choose **Verify (I found this BMDC number and this name on bmdc.org.bd)** from the **Action** menu, and click **Go**.
6. If something doesn't match, don't verify. Email the doctor and ask.

**To hide a doctor later:** tick them, choose **Remove verification (hide from patients)**, and click **Go**. Their open slots disappear from the site at once.

## 2. Confirm bKash payments

A patient books, pays the fee by bKash, and types the transaction ID (TxID). The booking is confirmed only after you check it.

1. On the admin home page, click **Payments to check**. The oldest payments are at the top.
2. Open your bKash statement (app or merchant portal).
3. For each booking, find its **bKash TxID** in the statement. Check that the amount is the **fee** shown.
4. Tick the bookings you found. Choose **Confirm payment (I found this TxID and amount in the bKash statement)** and click **Go**.
5. The next page lists each TxID and fee again. Check them, then confirm. The patient and the doctor get an email.

**If you can't find a TxID:** tick the booking, choose **Reject payment (TxID not found): ask the patient again**, and click **Go**. The patient is asked to type it again.

**If a booking must be cancelled:** choose **Cancel booking (refund by hand if paid)**. If they had paid, send the refund yourself in bKash.

**Never delete a booking.** It is the record of the payment. The admin doesn't allow deleting bookings.

## 3. Choose this week's trends

Trends are what people are talking about (for example, a popular serum). Users see only the trends that fit their skin.

1. On the admin home page, click **Trends shown now** to see what is live.
2. To hide old ones, tick them, choose **Hide from users**, and click **Go**.
3. To add a new one, open **Trend items** and click **Add trend item**:
   - **Title** and **Why trending**: one short line each. Don't say it treats or cures anything.
   - **Bangla title** and **Bangla why**: add them if you can. Otherwise the English is shown.
   - **Ingredient keys**: the main ingredients, for example `["niacinamide"]`.
   - **Shown only to users who fit**: leave a list as `[]` to show it to everyone.
   - **Product**: optional, and only a real product you have checked.
4. To bring back an older trend, tick it, choose **Show this week (active, dated this week)**, and click **Go**.

The app checks every trend against each user. It never shows a trend to someone it isn't safe for (pregnancy, reactive skin, a damaged skin barrier).

## 4. Approve Bangla and AI suggestions

Some texts are written by an AI helper, such as a Bangla translation or a product tag. They only go live after you approve them.

1. On the admin home page, click **Suggestions to review (Bangla and AI)**.
2. Read the **Proposed** column. For Bangla, ask: is it natural, correct Bangla that a patient would understand?
3. Tick the good ones, choose **Approve the selected pending suggestions**, and click **Go**.
4. Tick the bad ones, choose **Reject the selected pending suggestions**, and click **Go**.

Approving records your decision. A developer then puts the approved text into the app with the next update.

**The app's own Bangla words** (buttons, pages) are not in admin. They are listed in `docs/review/bangla-review.md` for a Bangla speaker to check before launch.

**Anything medical** (routines, ingredients, warnings) is never changed from admin suggestions alone. It is checked by a reviewer first.

## 5. Watch the metrics

1. On the admin home page, click **Usage counts (last 30 days)**.
2. **Main funnel**: how many people started the skin quiz, finished it and saved a result. If finishes drop, something may be broken. Try the quiz yourself.
3. **Daily counts**: the same, day by day. Click **Show 90 days** for a longer view.

The counts contain no names, answers or texts. Nobody can be identified from them.

---

## Good to know

- **The camera model's fingerprint (once, after the first deploy):** in Render, open the web service → **Events** → the latest deploy's log, and search for `face model sha256`. Copy the long code after it into **Environment** as `MEDIAPIPE_MODEL_SHA256`, then save (Render redeploys). This makes sure the camera always uses exactly the file we tested.

- **Changing the secret key:** never just replace `DJANGO_SECRET_KEY`: put the old one in `DJANGO_SECRET_KEY_FALLBACKS` first, or every opt-out link in emails already sent stops working. Steps in `docs/LAUNCH_CHECKLIST.md`, "Rotating the secret key".
- **Who can download the marketing emails:** only a superuser, or a staff account given the permission "Can download the marketing opt-in CSV" (admin → Users → the account → User permissions). Plain staff accounts don't see the link.
- **Showing the app to someone:** see `docs/DEMO_SCRIPT.md`. The demo data is only for the staging site.
- **Too many wrong sign-ins:** after 5 wrong passwords for one email, the site locks that email for 15 minutes, on the site and in admin. Anyone typing your email can trigger this, so a lock doesn't always mean you made a mistake. Wait 15 minutes, then try again. After 30 wrong passwords in an hour from one internet connection, that connection waits an hour. If you are locked out again and again, tell the developer.
- **Something looks wrong:** take a screenshot, write down the time, and tell the developer. Don't change medical content or delete records to fix it.
