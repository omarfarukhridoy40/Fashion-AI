# Demo script: Fashion AI in 5 minutes

**For:** showing the app to a dermatologist, an investor or friends. **Where:** the staging site, on a phone if you can (the app is built for phones).

## Before you start (5 minutes, once)

0. **Turn demo data on (S8-4):** in Render, set `DJANGO_ALLOW_DEMO=1` on the **staging** service (it is off by default, and production ignores it). Without it, `seed_demo` refuses, demo products stay hidden and the demo accounts can't sign in. Set it back to `0` (or remove it) after the demo: the demo accounts are locked out at once, and `seed_demo --clear` removes the data.
1. On the staging server run:
   ```
   python manage.py seed_demo --force-staging
   ```
   It prints four sign-ins. Copy them somewhere safe; they are shown only once. Run it again to get new passwords. `--clear` removes all demo data.
2. You now have these accounts:

   | Account | What it shows |
   |---|---|
   | `patient@demo.example.com` | A saved skin result, a routine, and a paid booking with the demo doctor |
   | `fresh@demo.example.com` | A brand-new user with no data (the empty screens) |
   | `doctor@demo.example.com` | "Dr. Demo": verified, with evening slots for the next 7 days |
   | `owner@demo.example.com` | The owner: admin, payments, metrics |

3. Everything demo is labelled. The products are named "[DEMO] …" and their shop links go nowhere. The trends are named "[DEMO] …". The doctor is "Dr. Demo (demo account)". Say this out loud if anyone asks: **no product or doctor in the demo is real.**
4. Open two browser windows. Sign in as the patient in one. Keep the other signed out.

## The walkthrough

| Time | Click | Say |
|---|---|---|
| 0:00 | Signed-out window: the home page | "Skincare and style advice made for Bangladesh: our weather, our skin tones, real budgets. In English and Bangla." Tap **বাংলা** in the corner, then switch back. |
| 0:30 | **Analyze My Skin**, then **Questions only** | "Twelve short questions, about two minutes. 'Not sure' is always an answer." Answer a few quickly. Point out the pregnancy question: "If you're pregnant, we change the routine and only show products marked safe." |
| 1:30 | Back on the start screen, choose **Camera check + questions** (optional) | "The camera reads oiliness and redness on the phone itself. The photo never leaves the phone; only numbers are sent." Skip if the light is bad. |
| 2:00 | Patient window: **Dashboard**, then the skin result | "A skin type, the top concerns, and a morning and night routine. Each step says why. If someone mentions a warning sign, like a fast-changing mole, we stop and tell them to see a doctor." |
| 2:40 | **Trends** | "What people are talking about this week, checked against your skin. We say when a trend isn't for you." |
| 3:00 | **Fashion**: the style profile, then the **Needs Planner** | "Colours for your skin tone, shapes for your body, and a buy-less list with fair price ranges." Then open **Suit Studio** and show the printable **tailor sheet**. |
| 3:40 | **Doctors**, then "Dr. Demo", then **My consultations** | "A BMDC-registered dermatologist by video. The patient can share their result, pays by bKash and enters the transaction ID. We check it by hand." Open the booking and show it is paid and waiting. |
| 4:20 | Owner, in admin: **Bookings**, filter "Waiting for you: payment to check", then the **Confirm payment** action | "Each week the owner verifies doctors' BMDC numbers, confirms payments and picks the trends. The steps are in `docs/OWNER_GUIDE.md`." |
| 4:45 | **Share** and **Glow Challenge** | "A picture card to share (never health answers), and a 28-day challenge to keep the routine going." |
| 5:00 | Done | "It is a guide, not a diagnosis. For anything worrying it sends you to a doctor." |

### For a dermatologist, also
- Show the red flag. In the quiz's free-text box, type "I have painful cystic acne on my jaw". The result page opens with a see-a-doctor banner, and the dashboard keeps a red-flag badge.
- Show how pregnancy changes the routine: no retinoids, and only pregnancy-safe products.
- Ask them what they would change. Clinical content changes are reviewed before release.

### For an investor, also
- `/staff/metrics/` as the owner: counts only, with no user, answer or text stored with an event.
- Doctor bookings are the first revenue. Affiliate shop links come later (`[DEMO]` products stand in for them now).

### If something goes wrong
- **No camera, or it's slow:** say "the questions give the same result" and press **Answer questions instead →**. On a slow connection the camera says "Still loading", and there is a **Try again** button.
- **No internet:** the app shows its offline page. Reconnect and press **Try again**.
- **Too many wrong sign-ins:** the login locks for 15 minutes. Use another demo account.

---

# ডেমো স্ক্রিপ্ট: ৫ মিনিটে Fashion AI

> খসড়া অনুবাদ (Bangla draft): প্রকাশের আগে একজন বাংলাভাষী রিভিউয়ার দেখবেন।

**কার জন্য:** চর্মরোগ বিশেষজ্ঞ, বিনিয়োগকারী বা বন্ধুদের অ্যাপ দেখাতে। **কোথায়:** স্টেজিং সাইটে, সম্ভব হলে ফোনে।

## শুরুর আগে (একবার, ৫ মিনিট)

০. **ডেমো ডেটা চালু করুন (S8-4):** Render-এ **স্টেজিং** সার্ভিসে `DJANGO_ALLOW_DEMO=1` দিন (এটি শুরুতে বন্ধ থাকে, প্রোডাকশনে কাজ করে না)। ডেমো শেষে আবার `0` করুন বা মুছে দিন: ডেমো অ্যাকাউন্টগুলো সাথে সাথে বন্ধ হবে।
1. স্টেজিং সার্ভারে চালান: `python manage.py seed_demo --force-staging`। এটি চারটি সাইন-ইন দেখাবে, শুধু একবার। নিরাপদ জায়গায় রাখুন। আবার চালালে নতুন পাসওয়ার্ড পাবেন। `--clear` দিলে সব ডেমো ডেটা মুছে যায়।
2. অ্যাকাউন্টগুলো:
   - `patient@demo.example.com`: সেভ করা স্কিন রেজাল্ট, রুটিন, আর ডেমো ডাক্তারের সাথে পেইড বুকিং।
   - `fresh@demo.example.com`: একদম নতুন ব্যবহারকারী, কোনো ডেটা নেই (খালি পাতাগুলো দেখাতে)।
   - `doctor@demo.example.com`: "ডা. ডেমো", ভেরিফাইড, পরের ৭ দিনের সন্ধ্যার স্লট।
   - `owner@demo.example.com`: মালিক, অর্থাৎ অ্যাডমিন, পেমেন্ট আর মেট্রিক্স।
3. সব ডেমো জিনিসে লেবেল আছে। পণ্যের নাম "[DEMO] …", ট্রেন্ডের নাম "[DEMO] …", আর ডাক্তার "ডা. ডেমো (ডেমো অ্যাকাউন্ট)"। কেউ জিজ্ঞেস করলে বলুন: **ডেমোর কোনো পণ্য বা ডাক্তার আসল নয়।**
4. দুটি ব্রাউজার উইন্ডো খুলুন। একটিতে রোগী হিসেবে সাইন ইন করুন, অন্যটিতে সাইন আউট থাকুন।

## ধাপে ধাপে

| সময় | কোথায় চাপবেন | কী বলবেন |
|---|---|---|
| ০:০০ | সাইন-আউট উইন্ডোতে হোম পেজ | "বাংলাদেশের জন্য বানানো স্কিনকেয়ার আর স্টাইলের পরামর্শ: আমাদের আবহাওয়া, আমাদের গায়ের রং, বাস্তব বাজেট। ইংরেজি আর বাংলায়।" **বাংলা** চেপে দেখান। |
| ০:৩০ | **আমার ত্বক বিশ্লেষণ করুন**, তারপর **শুধু প্রশ্ন** | "বারোটি ছোট প্রশ্ন, প্রায় দুই মিনিট। 'নিশ্চিত নই' সবসময় একটা উত্তর।" গর্ভাবস্থার প্রশ্নটি দেখান: "গর্ভবতী হলে রুটিন বদলায়, আর শুধু নিরাপদ চিহ্নিত পণ্য দেখায়।" |
| ১:৩০ | **ক্যামেরা চেক + প্রশ্ন** (ইচ্ছা হলে) | "ক্যামেরা ফোনেই তেলতেলে ভাব আর লালচে ভাব মাপে। ছবি ফোন থেকে কোথাও যায় না, শুধু সংখ্যা যায়।" |
| ২:০০ | রোগীর উইন্ডোতে **ড্যাশবোর্ড**, তারপর রেজাল্ট | "ত্বকের ধরন, প্রধান সমস্যা, আর সকাল-রাতের রুটিন, প্রতিটি ধাপের কারণসহ। বিপদের লক্ষণ থাকলে আমরা থামি আর ডাক্তার দেখাতে বলি।" |
| ২:৪০ | **ট্রেন্ড** | "এ সপ্তাহে কী নিয়ে কথা হচ্ছে, আপনার ত্বকের সাথে মিলিয়ে। কোনো ট্রেন্ড আপনার জন্য না হলে তা-ও বলি।" |
| ৩:০০ | **ফ্যাশন**: স্টাইল প্রোফাইল, তারপর **নিডস প্ল্যানার** | "গায়ের রঙের সাথে মানানসই রং, শরীরের গড়ন অনুযায়ী কাট, আর কম কেনার তালিকা ন্যায্য দামে।" তারপর **স্যুট স্টুডিও** আর দর্জির শিট দেখান। |
| ৩:৪০ | **ডাক্তার**, তারপর "ডা. ডেমো", তারপর **আমার পরামর্শ** | "বিএমডিসি-নিবন্ধিত চর্মরোগ বিশেষজ্ঞের সাথে ভিডিও পরামর্শ। বিকাশে পেমেন্ট, ট্রানজ্যাকশন আইডি আমরা হাতে মিলিয়ে দেখি।" |
| ৪:২০ | মালিক (অ্যাডমিন): **বুকিং**, পেমেন্ট যাচাইয়ের অপেক্ষায় থাকা ফিল্টার, **পেমেন্ট কনফার্ম** | "প্রতি সপ্তাহে মালিক ডাক্তারের বিএমডিসি নম্বর যাচাই করেন, পেমেন্ট কনফার্ম করেন আর ট্রেন্ড বাছেন।" |
| ৪:৪৫ | **শেয়ার** আর **গ্লো চ্যালেঞ্জ** | "শেয়ার করার মতো ছবির কার্ড (কখনো স্বাস্থ্যের উত্তর থাকে না), আর রুটিন ধরে রাখার ২৮ দিনের চ্যালেঞ্জ।" |
| ৫:০০ | শেষ | "এটা একটা গাইড, রোগনির্ণয় নয়। চিন্তার কিছু হলে ডাক্তারের কাছে পাঠায়।" |

**সমস্যা হলে:** ক্যামেরা না চললে বা ধীর হলে "প্রশ্নের উত্তর দিন" চাপুন। ধীর সংযোগে ক্যামেরা "এখনো লোড হচ্ছে" বলে, আর একটি **আবার চেষ্টা করুন** বোতাম থাকে। ইন্টারনেট না থাকলে অ্যাপ অফলাইন পাতা দেখায়। ভুল পাসওয়ার্ড বারবার দিলে লগইন ১৫ মিনিট বন্ধ থাকে; অন্য ডেমো অ্যাকাউন্ট ব্যবহার করুন।
