# Bangla review sheet

**Status: PROVISIONAL drafts.** Written by the build agent (I18N-1 / I18N-2, Sprint 3), not by a native speaker.
Every line needs a native Bangla reviewer before launch; rows marked **CLINICAL** also need a clinician.

How to fix a line: edit `msgstr` in `app/locale/bn/LC_MESSAGES/django.po` (or `djangojs.po` for quiz/camera text),
then run `docker compose run --rm app sh -c "python manage.py compilemessages -l bn"` and commit both the `.po` and `.mo`.
Content from the database (concern names, routine steps, notes) is in the `*_bn` columns; see the second table.

Rules used for the drafts: plain everyday Bangla, the app's own English terms kept where people in Bangladesh use them
(SPF, T-zone, serum, AI), Banglish words from the questionnaire written in Bangla script, numbers in Bangla digits
inside sentences. Missing or empty Bangla always falls back to English.

## Interface text (I18N-1)

| # | Flag | English | Bangla draft | Reviewer OK? |
|---|---|---|---|---|
| 1 |  | This field is required unless camera_oiliness is mild or marked. | camera_oiliness mild বা marked না হলে এই ঘরটি পূরণ করতে হবে। | |
| 2 |  | Consent is required before we can analyse your skin. | আপনার ত্বক বিশ্লেষণের আগে আপনার সম্মতি দরকার। | |
| 3 |  | Unknown goal(s): %(goals)s. | অজানা লক্ষ্য: %(goals)s। | |
| 4 |  | Email or password is wrong. | ইমেইল বা পাসওয়ার্ড ভুল। | |
| 5 |  | No photo, or the photo is larger than 2 MB. | কোনো ছবি নেই, অথবা ছবিটি ২ MB-এর বেশি বড়। | |
| 6 |  | Please agree to send this one photo for the AI read. | AI দিয়ে দেখার জন্য এই একটি ছবি পাঠাতে রাজি হোন। | |
| 7 |  | You've used today's AI reads. Please try again tomorrow. | আজকের AI রিড শেষ হয়ে গেছে। আগামীকাল আবার চেষ্টা করুন। | |
| 8 |  | The AI read is not available right now. | AI রিড এখন পাওয়া যাচ্ছে না। | |
| 9 |  | The AI read could not be used. Nothing was saved. | AI রিড ব্যবহার করা যায়নি। কিছুই সেভ করা হয়নি। | |
| 10 |  | No skin profile yet. Take the skin quiz first. | এখনও কোনো স্কিন প্রোফাইল নেই। আগে স্কিন কুইজ দিন। | |
| 11 |  | Agree to the use of your saved answers first: POST me/profile/consent/. | আগে আপনার সেভ করা উত্তর ব্যবহারে সম্মতি দিন: POST me/profile/consent/। | |
| 12 |  | Unknown step. | অজানা ধাপ। | |
| 13 |  | consent must be true. | consent অবশ্যই true হতে হবে। | |
| 14 |  | The photo is too dark. Face a window or a bright light and try again. | ছবিটি খুব অন্ধকার। জানালা বা উজ্জ্বল আলোর দিকে মুখ করে আবার চেষ্টা করুন। | |
| 15 |  | The photo is too bright. Move out of direct sunlight or away from the lamp. | ছবিটি খুব উজ্জ্বল। সরাসরি রোদ বা বাতি থেকে একটু সরে দাঁড়ান। | |
| 16 |  | The photo is blurry. Hold the phone still, or rest it on something, and try again. | ছবিটি ঝাপসা। ফোন স্থির রাখুন বা কিছুর উপর রেখে আবার চেষ্টা করুন। | |
| 17 |  | Your face is turned or tilted. Look straight at the camera. | আপনার মুখ ঘোরানো বা কাত হয়ে আছে। সোজা ক্যামেরার দিকে তাকান। | |
| 18 |  | Move the phone a little closer so your face fills the oval. | ফোনটি একটু কাছে আনুন, যাতে মুখ ডিম্বাকার ঘরটি ভরে যায়। | |
| 19 |  | Move the phone a little further away so your whole face fits in the oval. | ফোনটি একটু দূরে নিন, যাতে পুরো মুখ ডিম্বাকার ঘরের ভেতরে আসে। | |
| 20 |  | Please tick the box to agree that we may use your answers to suggest a routine. We need it before we can analyse your skin. | রুটিন সাজেস্ট করতে আমরা আপনার উত্তর ব্যবহার করতে পারি, এতে রাজি থাকলে বক্সে টিক দিন। ত্বক বিশ্লেষণের আগে এটি দরকার। | |
| 21 |  | We showed your result but didn't save it, because many results were sent from your network recently. Sign in to keep your routine. | আপনার ফলাফল দেখানো হয়েছে কিন্তু সেভ করা হয়নি, কারণ সম্প্রতি আপনার নেটওয়ার্ক থেকে অনেক ফলাফল পাঠানো হয়েছে। রুটিন রাখতে সাইন ইন করুন। | |
| 22 |  | Please agree to the use of your saved answers first. | আগে আপনার সেভ করা উত্তর ব্যবহারে সম্মতি দিন। | |
| 23 |  | Your skin data has been deleted. | আপনার ত্বকের তথ্য মুছে ফেলা হয়েছে। | |
| 24 |  | There was no skin data to delete. | মুছে ফেলার মতো কোনো ত্বকের তথ্য ছিল না। | |
| 25 |  | Login – Fashion AI | লগইন – Fashion AI | |
| 26 |  | ✦ Welcome Back | ✦ আবার স্বাগতম | |
| 27 |  | Sign In | সাইন ইন | |
| 28 |  | Enter your credentials to continue your style journey. | আপনার স্টাইল যাত্রা চালিয়ে যেতে লগইন তথ্য দিন। | |
| 29 |  | Forgot password? | পাসওয়ার্ড ভুলে গেছেন? | |
| 30 |  | Sign In → | সাইন ইন → | |
| 31 |  | don't have an account? | অ্যাকাউন্ট নেই? | |
| 32 |  | Create a free account | ফ্রি অ্যাকাউন্ট খুলুন | |
| 33 |  | Create Account – Fashion AI | অ্যাকাউন্ট খুলুন – Fashion AI | |
| 34 |  | ✦ Get Started Free | ✦ ফ্রিতে শুরু করুন | |
| 35 |  | Create Account | অ্যাকাউন্ট খুলুন | |
| 36 |  | Set up your profile and discover your personal style. | প্রোফাইল সাজিয়ে নিন আর নিজের স্টাইল খুঁজে নিন। | |
| 37 |  | Create My Account → | আমার অ্যাকাউন্ট খুলুন → | |
| 38 |  | already have an account? | আগে থেকেই অ্যাকাউন্ট আছে? | |
| 39 |  | Sign in instead | সাইন ইন করুন | |
| 40 |  | Confirm Password | পাসওয়ার্ড আবার লিখুন | |
| 41 |  | Passwords do not match. | পাসওয়ার্ড দুটি মেলেনি। | |
| 42 |  | Email | ইমেইল | |
| 43 |  | Invalid email or password. | ইমেইল বা পাসওয়ার্ড সঠিক নয়। | |
| 44 |  | This account is inactive. | এই অ্যাকাউন্টটি নিষ্ক্রিয়। | |
| 45 |  | Account created successfully! Please log in. | অ্যাকাউন্ট তৈরি হয়েছে! এবার লগইন করুন। | |
| 46 |  | You have successfully logged in. | আপনি লগইন করেছেন। | |
| 47 |  | Invalid username or password. | ইউজারনেম বা পাসওয়ার্ড সঠিক নয়। | |
| 48 |  | Fashion AI – Your Personal Style Assistant | Fashion AI – আপনার নিজস্ব স্টাইল সহকারী | |
| 49 |  | Home | হোম | |
| 50 |  | How It Works | কীভাবে কাজ করে | |
| 51 |  | Dashboard | ড্যাশবোর্ড | |
| 52 |  | Hi, %(name)s | হাই, %(name)s | |
| 53 |  | Logout | লগআউট | |
| 54 |  | Login | লগইন | |
| 55 |  | About | আমাদের কথা | |
| 56 |  | Privacy | গোপনীয়তা | |
| 57 |  | Contact | যোগাযোগ | |
| 58 |  | Fashion AI. All rights reserved. | Fashion AI. সর্বস্বত্ব সংরক্ষিত। | |
| 59 |  | Dashboard – Fashion AI | ড্যাশবোর্ড – Fashion AI | |
| 60 |  | ✦ Your Hub | ✦ আপনার জায়গা | |
| 61 |  | Welcome back, | আবার স্বাগতম, | |
| 62 |  | Your skincare and style, in one place. | আপনার স্কিনকেয়ার আর স্টাইল, এক জায়গায়। | |
| 63 |  | Live | চালু | |
| 64 |  | Skin AI | স্কিন AI | |
| 65 |  | Before we continue | এগোনোর আগে | |
| 66 |  | May we use your saved skin answers? | আপনার সেভ করা ত্বকের উত্তরগুলো কি আমরা ব্যবহার করতে পারি? | |
| 67 |  | You took the skin analysis before we asked for consent. We won't use those answers until you agree. You can also delete them, or take the analysis again. | আমরা সম্মতি চাওয়ার আগে আপনি স্কিন বিশ্লেষণ দিয়েছিলেন। আপনি রাজি না হওয়া পর্যন্ত ওই উত্তর ব্যবহার করব না। চাইলে সেগুলো মুছে দিতে বা আবার বিশ্লেষণ দিতে পারেন। | |
| 68 |  | I agree that Fashion AI may use my saved answers, including anything I wrote about my skin or health, to suggest a skincare routine. I can delete them from my dashboard at any time. | আমি রাজি যে Fashion AI স্কিনকেয়ার রুটিন সাজেস্ট করতে আমার সেভ করা উত্তর, আমার ত্বক বা স্বাস্থ্য নিয়ে যা লিখেছি তা সহ, ব্যবহার করতে পারে। আমি যেকোনো সময় ড্যাশবোর্ড থেকে এগুলো মুছে দিতে পারি। | |
| 69 |  | Agree and show my routine | রাজি, আমার রুটিন দেখান | |
| 70 |  | Delete your skin data? This cannot be undone. | আপনার ত্বকের তথ্য মুছে ফেলবেন? এটি আর ফেরানো যাবে না। | |
| 71 |  | Delete my saved answers | আমার সেভ করা উত্তর মুছে দিন | |
| 72 |  | Your Skin Snapshot | আপনার ত্বকের এক নজর | |
| 73 |  | Skin Type | ত্বকের ধরন | |
| 74 |  | Primary Concern | প্রধান সমস্যা | |
| 75 |  | Skin States | ত্বকের অবস্থা | |
| 76 |  | Top Concerns | প্রধান সমস্যাগুলো | |
| 77 |  | ⚠ Your plan follows a phased, barrier-first approach. | ⚠ আপনার প্ল্যান ধাপে ধাপে চলে, আগে ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) ঠিক করা হয়। | |
| 78 |  | Update My Skin Analysis | আমার স্কিন বিশ্লেষণ আপডেট করুন | |
| 79 |  | Your Routine | আপনার রুটিন | |
| 80 |  | Your full morning and night routine, ingredients, and phased plan — rebuilt from your saved analysis. | আপনার পুরো সকাল ও রাতের রুটিন, উপাদান আর ধাপে ধাপে প্ল্যান — সেভ করা বিশ্লেষণ থেকে আবার তৈরি। | |
| 81 |  | View My Full Routine | আমার পুরো রুটিন দেখুন | |
| 82 |  | Your Progress | আপনার অগ্রগতি | |
| 83 |  | Day | দিন | |
| 84 |  | of your routine | আপনার রুটিনের | |
| 85 |  | Restart | আবার শুরু | |
| 86 |  | Start your routine to track your progress day by day. | প্রতিদিনের অগ্রগতি দেখতে রুটিন শুরু করুন। | |
| 87 |  | Start My Routine | আমার রুটিন শুরু করুন | |
| 88 |  | Your Data | আপনার তথ্য | |
| 89 |  | Delete your saved skin answers, results and routine progress. Your account stays; you can take the analysis again any time. Answers given while logged out that were not added to your account are deleted automatically after 90 days. | আপনার সেভ করা ত্বকের উত্তর, ফলাফল আর রুটিনের অগ্রগতি মুছে দিন। অ্যাকাউন্ট থেকে যাবে; যেকোনো সময় আবার বিশ্লেষণ দিতে পারবেন। লগআউট অবস্থায় দেওয়া যে উত্তর অ্যাকাউন্টে যোগ হয়নি, তা ৯০ দিন পরে নিজে থেকেই মুছে যায়। | |
| 90 |  | Delete My Skin Data | আমার ত্বকের তথ্য মুছুন | |
| 91 |  | Get Started | শুরু করুন | |
| 92 |  | Analyze your skin to get started | শুরু করতে আপনার ত্বক বিশ্লেষণ করুন | |
| 93 |  | Answer a few quick questions to get your skin type, concerns, and a morning-and-night routine built for Bangladesh's climate and your budget. | কয়েকটি ছোট প্রশ্নের উত্তর দিন, পেয়ে যাবেন আপনার ত্বকের ধরন, সমস্যা আর বাংলাদেশের আবহাওয়া ও আপনার বাজেট অনুযায়ী সকাল-রাতের রুটিন। | |
| 94 |  | Analyze My Skin | আমার ত্বক বিশ্লেষণ করুন | |
| 95 |  | Coming Soon | শীঘ্রই আসছে | |
| 96 |  | Fashion AI | Fashion AI | |
| 97 |  | Outfit Recommendation | পোশাকের পরামর্শ | |
| 98 |  | Personalized outfits matched to your skin tone, body type, and the local climate. | আপনার গায়ের রং, শরীরের গড়ন আর স্থানীয় আবহাওয়া মিলিয়ে নিজের মতো পোশাক। | |
| 99 |  | Virtual Closet | ভার্চুয়াল আলমারি | |
| 100 |  | Upload your wardrobe and let AI mix, match, and plan complete looks for you. | আপনার পোশাকগুলো যোগ করুন, AI মিলিয়ে পুরো লুক সাজিয়ে দেবে। | |
| 101 |  | Style Chatbot | স্টাইল চ্যাটবট | |
| 102 |  | Ask anything about fashion, colour matching, and styling — and get instant advice. | ফ্যাশন, রং মেলানো আর স্টাইল নিয়ে যা খুশি জিজ্ঞেস করুন — সাথে সাথে পরামর্শ পান। | |
| 103 |  | Fashion AI – Skincare & Style, Built for Bangladesh | Fashion AI – বাংলাদেশের জন্য স্কিনকেয়ার ও স্টাইল | |
| 104 |  | ✦ Skincare &amp; Style for Bangladesh | ✦ বাংলাদেশের জন্য স্কিনকেয়ার ও স্টাইল | |
| 105 |  | Your skin and style,<br><em>decoded by AI</em> | আপনার ত্বক আর স্টাইল,<br><em>AI দিয়ে বোঝা</em> | |
| 106 |  | Personalized skincare and fashion guidance built for Bangladesh's climate, local skin tones, and real-world budgets — so your routine and your wardrobe actually fit your life. | বাংলাদেশের আবহাওয়া, এখানকার গায়ের রং আর বাস্তব বাজেট মাথায় রেখে স্কিনকেয়ার ও ফ্যাশন গাইড — যাতে আপনার রুটিন আর পোশাক সত্যিই আপনার জীবনের সাথে মেলে। | |
| 107 |  | Two Pillars | দুটি অংশ | |
| 108 |  | Where would you like to start? | কোথা থেকে শুরু করতে চান? | |
| 109 |  | Live Now | এখন চালু | |
| 110 |  | Answer a few quick questions and get a personalized read on your skin type, concerns, and a morning-and-night routine matched to Bangladesh's humidity and your budget. Clear ingredients to use, ingredients to avoid, and a plan you can actually follow. | কয়েকটি ছোট প্রশ্নের উত্তর দিন, আর পান আপনার ত্বকের ধরন, সমস্যা আর বাংলাদেশের আর্দ্রতা ও আপনার বাজেট অনুযায়ী সকাল-রাতের রুটিন। কোন উপাদান ব্যবহার করবেন, কোনটা এড়াবেন, আর এমন একটি প্ল্যান যা সত্যিই মেনে চলা যায়। | |
| 111 |  | Soon you'll get colors, outfits, and styling guidance tuned to your skin tone, body type, and the local climate — turning everyday choices into a wardrobe that feels unmistakably yours. We're building it now. | শীঘ্রই পাবেন আপনার গায়ের রং, শরীরের গড়ন আর স্থানীয় আবহাওয়া অনুযায়ী রং, পোশাক আর স্টাইলের পরামর্শ — রোজকার পছন্দ থেকে একেবারে আপনার নিজের মতো আলমারি। আমরা এখন এটি বানাচ্ছি। | |
| 112 |  | The Process | যেভাবে কাজ করে | |
| 113 |  | Tell us about your skin | আপনার ত্বকের কথা বলুন | |
| 114 |  | Answer a short, mobile-friendly questionnaire — no photos or sign-up required to begin. | মোবাইলে সহজ একটি ছোট প্রশ্নমালার উত্তর দিন — শুরু করতে ছবি বা সাইন আপ লাগবে না। | |
| 115 |  | Get your analysis | আপনার বিশ্লেষণ নিন | |
| 116 |  | See your skin type, primary concern, and a routine built for local weather and budgets. | দেখুন আপনার ত্বকের ধরন, প্রধান সমস্যা আর স্থানীয় আবহাওয়া ও বাজেট অনুযায়ী রুটিন। | |
| 117 |  | Follow your plan | প্ল্যান মেনে চলুন | |
| 118 |  | Use your day and night steps, recommended ingredients, and goals to track real progress. | দিন ও রাতের ধাপ, পরামর্শ দেওয়া উপাদান আর লক্ষ্য দিয়ে আসল অগ্রগতি দেখুন। | |
| 119 |  | Welcome back — your skin<br>is ready when you are | আবার স্বাগতম — আপনি প্রস্তুত হলেই<br>আপনার ত্বকও প্রস্তুত | |
| 120 |  | Jump back into your dashboard or run a fresh skin analysis in minutes. | ড্যাশবোর্ডে ফিরে যান বা কয়েক মিনিটে নতুন করে স্কিন বিশ্লেষণ দিন। | |
| 121 |  | Go to Dashboard | ড্যাশবোর্ডে যান | |
| 122 |  | Ready to understand<br>your skin? | নিজের ত্বক বুঝতে<br>প্রস্তুত? | |
| 123 |  | Create a free account to save your results, or log in to pick up where you left off. | ফলাফল সেভ করতে ফ্রি অ্যাকাউন্ট খুলুন, বা যেখানে থেমেছিলেন সেখান থেকে শুরু করতে লগইন করুন। | |
| 124 |  | Create Your Account | আপনার অ্যাকাউন্ট খুলুন | |
| 125 |  | Confirm Your Skin Profile | আপনার স্কিন প্রোফাইল নিশ্চিত করুন | |
| 126 |  | Review Before We Continue | এগোনোর আগে দেখে নিন | |
| 127 |  | Here's What We Found | আমরা যা পেয়েছি | |
| 128 |  | Read through what your answers revealed about your skin.<br>Confirm if it sounds right — or go back and correct anything. | আপনার উত্তর থেকে ত্বক সম্পর্কে যা জানা গেছে তা পড়ে দেখুন।<br>ঠিক মনে হলে নিশ্চিত করুন — নইলে ফিরে গিয়ে ঠিক করে নিন। | |
| 129 |  | How confident is this result? | এই ফলাফল কতটা নিশ্চিত? | |
| 130 |  | /100 &middot; | /১০০ &middot; | |
| 131 |  | High | বেশি | |
| 132 |  | Moderate | মাঝারি | |
| 133 |  | Low | কম | |
| 134 |  | confidence | নিশ্চয়তা | |
| 135 |  | Improve accuracy: add a face scan. | আরও নির্ভুল করতে: মুখের স্ক্যান যোগ করুন। | |
| 136 |  | Your Skin Story | আপনার ত্বকের গল্প | |
| 137 |  | Detected Skin Type | পাওয়া ত্বকের ধরন | |
| 138 |  | Consistent sebum overproduction — throughout the day, beyond the T-zone. | সারা দিন ধরে বেশি তেল (সিবাম) তৈরি হয় — T-জোনের বাইরেও। | |
| 139 |  | Below-average natural oil production with barrier weakness signals. | স্বাভাবিকের চেয়ে কম প্রাকৃতিক তেল, আর ত্বকের সুরক্ষা-স্তর দুর্বল হওয়ার লক্ষণ। | |
| 140 |  | T-zone oily, cheeks normal or dry — the most common BD skin type. | T-জোন তৈলাক্ত, গাল স্বাভাবিক বা শুষ্ক — বাংলাদেশে সবচেয়ে বেশি দেখা যায় এমন ত্বক। | |
| 141 |  | Balanced: comfortable after washing, no shine or flaking. Less common in Bangladesh's humid climate. | ভারসাম্যপূর্ণ: মুখ ধোয়ার পর আরাম লাগে, তেলতেলে বা খসখসে নয়। বাংলাদেশের আর্দ্র আবহাওয়ায় কম দেখা যায়। | |
| 142 |  | Relatively balanced — rare in Bangladesh's climate. | মোটামুটি ভারসাম্যপূর্ণ — বাংলাদেশের আবহাওয়ায় বিরল। | |
| 143 |  | Detected Skin States (Overlay Conditions) | পাওয়া ত্বকের অবস্থা (সাথে থাকা অবস্থা) | |
| 144 |  | Detected Top Concerns | পাওয়া প্রধান সমস্যা | |
| 145 |  | Detected from Your Description | আপনার লেখা থেকে পাওয়া | |
| 146 |  | %(counter)s mention / %(counter)s mentions | %(counter)s বার উল্লেখ / %(counter)s বার উল্লেখ | |
| 147 |  | Auto-Corrections & Notes | স্বয়ংক্রিয় সংশোধন ও নোট | |
| 148 |  | Why These Results — Signal Trace | কেন এই ফলাফল — সংকেতের হিসাব | |
| 149 |  | Your camera check | আপনার ক্যামেরা চেক | |
| 150 |  | Shine | তেলতেলে ভাব | |
| 151 |  | Redness | লালচে ভাব | |
| 152 |  | Under-eye darkness | চোখের নিচে কালচে ভাব | |
| 153 |  | Uneven tone | অসমান রং | |
| 154 |  | not picked up | ধরা পড়েনি | |
| 155 |  | a little | একটু | |
| 156 |  | more | বেশি | |
| 157 |  | &middot; | &middot; | |
| 158 |  | We used the shine in your photo instead of asking how your skin looks after a few hours. | কয়েক ঘণ্টা পরে ত্বক কেমন দেখায় তা জিজ্ঞেস না করে আমরা আপনার ছবির তেলতেলে ভাব ব্যবহার করেছি। | |
| 159 | CLINICAL | Rough readings from one photo, not a diagnosis. Redness can be hard for a camera to pick up on medium and deeper skin tones, so if products make your skin red, sting or burn, say so in the questions: your answer counts more than the photo. | একটি ছবি থেকে মোটামুটি হিসাব, রোগনির্ণয় নয়। মাঝারি ও গাঢ় গায়ের রঙে ক্যামেরার পক্ষে লালচে ভাব ধরা কঠিন হতে পারে, তাই কোনো প্রোডাক্টে ত্বক লাল হলে, জ্বালা বা পোড়া লাগলে প্রশ্নে তা বলুন: ছবির চেয়ে আপনার উত্তরের গুরুত্ব বেশি। | |
| 160 |  | Your photo and your answers | আপনার ছবি আর আপনার উত্তর | |
| 161 |  | Keep or change? | রাখবেন না বদলাবেন? | |
| 162 |  | Shine can also come from moisturiser, sunscreen, sweat or a bright lamp. | তেলতেলে ভাব ময়েশ্চারাইজার, সানস্ক্রিন, ঘাম বা উজ্জ্বল বাতি থেকেও আসতে পারে। | |
| 163 |  | To keep your answer, just carry on below. | আপনার উত্তর রাখতে চাইলে নিচে এগিয়ে যান। | |
| 164 |  | Use what the photo shows | ছবিতে যা দেখা গেছে তা ব্যবহার করুন | |
| 165 |  | My skin does react a little | আমার ত্বকে একটু প্রতিক্রিয়া হয় | |
| 166 |  | Your Decision | আপনার সিদ্ধান্ত | |
| 167 |  | Does this sound like your skin? | এটা কি আপনার ত্বকের মতো শোনাচ্ছে? | |
| 168 |  | If yes, we'll generate your personalized routine and ingredient plan.<br>If something is off, go back and adjust your answers. | হ্যাঁ হলে আমরা আপনার নিজস্ব রুটিন আর উপাদানের প্ল্যান তৈরি করব।<br>কিছু ভুল মনে হলে ফিরে গিয়ে উত্তর বদলান। | |
| 169 |  | Yes — Show My Routine ✦ | হ্যাঁ — আমার রুটিন দেখান ✦ | |
| 170 |  | ← Correct Something | ← কিছু ঠিক করুন | |
| 171 | CLINICAL | Fashion AI gives skincare suggestions, not medical advice. It doesn't diagnose skin conditions; for anything that worries you, see a doctor. | Fashion AI স্কিনকেয়ারের পরামর্শ দেয়, চিকিৎসা পরামর্শ নয়। এটি ত্বকের কোনো রোগ নির্ণয় করে না; যেকোনো বিষয়ে আপনার দুশ্চিন্তা হলে ডাক্তার দেখান। | |
| 172 |  | Your Skin Results | আপনার ত্বকের ফলাফল | |
| 173 |  | Analysis Complete | বিশ্লেষণ সম্পূর্ণ | |
| 174 |  | Your Skin Profile | আপনার স্কিন প্রোফাইল | |
| 175 |  | Personalized analysis based on your answers and behavioral signals | আপনার উত্তর আর ত্বকের আচরণের সংকেত থেকে নিজস্ব বিশ্লেষণ | |
| 176 |  | Consistent sebum overproduction throughout the day. Focus: regulation without stripping. | সারা দিন বেশি তেল তৈরি হয়। লক্ষ্য: ত্বক শুষ্ক না করে তেল নিয়ন্ত্রণ। | |
| 177 |  | Below-average natural oil, barrier weakness. Focus: hydration and lipid repair. | স্বাভাবিকের চেয়ে কম তেল, দুর্বল সুরক্ষা-স্তর। লক্ষ্য: আর্দ্রতা আর ত্বকের প্রাকৃতিক তেল-স্তর (লিপিড) মেরামত। | |
| 178 |  | T-zone oily, cheeks balanced or dry. Focus: zone-appropriate balance. | T-জোন তৈলাক্ত, গাল ভারসাম্যপূর্ণ বা শুষ্ক। লক্ষ্য: জায়গা অনুযায়ী ভারসাম্য। | |
| 179 |  | Balanced oil and moisture, no flaking. Focus: protection (SPF) and maintenance. | তেল আর আর্দ্রতা ভারসাম্যপূর্ণ, খসখসে নয়। লক্ষ্য: সুরক্ষা (SPF) আর যত্ন বজায় রাখা। | |
| 180 |  | Relatively balanced. Focus: maintenance and targeted concerns. | মোটামুটি ভারসাম্যপূর্ণ। লক্ষ্য: যত্ন বজায় রাখা আর নির্দিষ্ট সমস্যা। | |
| 181 |  | Active Skin States | বর্তমান ত্বকের অবস্থা | |
| 182 |  | Your Top Concerns | আপনার প্রধান সমস্যা | |
| 183 |  | Auto-Corrections Applied | স্বয়ংক্রিয় সংশোধন করা হয়েছে | |
| 184 | CLINICAL | Please see a dermatologist | অনুগ্রহ করে একজন চর্মরোগ বিশেষজ্ঞ দেখান | |
| 185 |  | Book a dermatologist | চর্মরোগ বিশেষজ্ঞের অ্যাপয়েন্টমেন্ট নিন | |
| 186 |  | Your skin needs a phased approach | আপনার ত্বকের জন্য ধাপে ধাপে যত্ন দরকার | |
| 187 | CLINICAL | Your skin barrier needs repair first — actives on irritated skin make things worse, not better. We've built a 3-phase plan that heals the barrier before introducing anything stronger. Follow each phase fully before moving to the next. | আগে আপনার ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত দরকার — জ্বালা হওয়া ত্বকে অ্যাকটিভ (শক্তিশালী কার্যকর উপাদান) দিলে অবস্থা ভালো না হয়ে খারাপ হয়। আমরা ৩ ধাপের একটি প্ল্যান বানিয়েছি, যা আরও শক্তিশালী কিছু দেওয়ার আগে সুরক্ষা-স্তর সারিয়ে তোলে। পরের ধাপে যাওয়ার আগে প্রতিটি ধাপ পুরোপুরি মেনে চলুন। | |
| 188 | CLINICAL | Your concerns conflict at the ingredient level — rushing actives will make things worse, not better. We've built a 3-phase plan that introduces ingredients in the correct order. Follow each phase fully before moving to the next. | আপনার বিভিন্ন সমস্যার জন্য দরকারি উপাদানগুলো একসাথে ব্যবহার করা ঠিক নয় — তাড়াহুড়া করে অ্যাকটিভ (শক্তিশালী কার্যকর উপাদান) দিলে অবস্থা ভালো না হয়ে খারাপ হবে। আমরা ৩ ধাপের একটি প্ল্যান বানিয়েছি, যা সঠিক ক্রমে উপাদান যোগ করে। পরের ধাপে যাওয়ার আগে প্রতিটি ধাপ পুরোপুরি মেনে চলুন। | |
| 189 |  | Your Phased Skincare Routine | আপনার ধাপে ধাপে স্কিনকেয়ার রুটিন | |
| 190 |  | ☀ Morning | ☀ সকাল | |
| 191 |  | 🌙 Night | 🌙 রাত | |
| 192 |  | <strong>What to expect:</strong> | <strong>কী আশা করবেন:</strong> | |
| 193 |  | Your Daily Routine | আপনার প্রতিদিনের রুটিন | |
| 194 |  | ☀ Morning Routine | ☀ সকালের রুটিন | |
| 195 |  | 🌙 Night Routine | 🌙 রাতের রুটিন | |
| 196 |  | Why Each Ingredient Was Chosen | কেন প্রতিটি উপাদান বেছে নেওয়া হয়েছে | |
| 197 |  | Hero Ingredients Across All Phases | সব ধাপের প্রধান উপাদান | |
| 198 |  | Ph %(number)s | ধাপ %(number)s | |
| 199 |  | Recommended Products | পরামর্শ দেওয়া প্রোডাক্ট | |
| 200 |  | Curated picks for the ingredients in your routine. We only show products we have — nothing is auto-generated. | আপনার রুটিনের উপাদানের জন্য বাছাই করা প্রোডাক্ট। শুধু আমাদের তালিকায় থাকা প্রোডাক্টই দেখাই — কিছুই বানিয়ে দেখানো হয় না। | |
| 201 |  | View Product → | প্রোডাক্ট দেখুন → | |
| 202 |  | Why Your Skin Looks Dull | কেন আপনার ত্বক নিস্তেজ দেখায় | |
| 203 |  | Ingredients to Avoid | যে উপাদান এড়িয়ে চলবেন | |
| 204 |  | What to Expect | কী আশা করবেন | |
| 205 |  | weeks | সপ্তাহ | |
| 206 |  | for first results | প্রথম ফলাফলের জন্য | |
| 207 | CLINICAL | ⚠ Purge warning: Your skin may look slightly worse in weeks 1–2. This is the active accelerating cell turnover and clearing congestion. It is normal. Don't stop because of a few extra small pimples, but stop and see a doctor if your skin burns, swells, gets a rash, or is still getting worse after 4 weeks. | ⚠ পার্জিং (শুরুতে ব্রণ সাময়িক বেড়ে যাওয়া) সতর্কতা: প্রথম ১–২ সপ্তাহে ত্বক একটু খারাপ দেখাতে পারে। অ্যাকটিভ উপাদান কোষ বদলের গতি বাড়ায় আর বন্ধ লোমকূপ পরিষ্কার করে, তাই এমন হয়। এটা স্বাভাবিক। কয়েকটা ছোট ব্রণ বাড়লে বন্ধ করবেন না, কিন্তু ত্বকে জ্বালাপোড়া, ফোলা বা র‍্যাশ হলে, বা ৪ সপ্তাহ পরেও খারাপ হতে থাকলে ব্যবহার বন্ধ করে ডাক্তার দেখান। | |
| 208 |  | Your Next Goal | আপনার পরের লক্ষ্য | |
| 209 |  | ⚠ Follow the phases in order | ⚠ ধাপগুলো ক্রম অনুযায়ী মেনে চলুন | |
| 210 |  | Your steps are in <strong>Your Daily Routine</strong> above. | আপনার ধাপগুলো উপরে <strong>আপনার প্রতিদিনের রুটিন</strong>-এ আছে। | |
| 211 |  | Awaiting Phase 2 | ধাপ ২-এর অপেক্ষায় | |
| 212 |  | Active in Phase 3 | ধাপ ৩-এ চালু | |
| 213 |  | Phase 3 ingredients for this goal: | এই লক্ষ্যের জন্য ধাপ ৩-এর উপাদান: | |
| 214 |  | No goals selected yet. When you are ready to define your skin goals, you can add them to your plan. | এখনও কোনো লক্ষ্য বেছে নেননি। প্রস্তুত হলে প্ল্যানে ত্বকের লক্ষ্য যোগ করতে পারবেন। | |
| 215 |  | Weekly Face Masks — Homemade | সাপ্তাহিক ফেস মাস্ক — ঘরে তৈরি | |
| 216 | CLINICAL | Use 1 to 2 times per week maximum. Never use on the same day you use strong actives. | সপ্তাহে সর্বোচ্চ ১ থেকে ২ বার ব্যবহার করুন। যেদিন শক্তিশালী অ্যাকটিভ ব্যবহার করবেন, সেদিন কখনোই নয়। | |
| 217 |  | &nbsp;·&nbsp; | &nbsp;·&nbsp; | |
| 218 |  | Ingredients | উপাদান | |
| 219 |  | How to Use | যেভাবে ব্যবহার করবেন | |
| 220 |  | How We Reached This Result | আমরা কীভাবে এই ফলাফলে পৌঁছেছি | |
| 221 |  | Your Personal Report | আপনার নিজস্ব রিপোর্ট | |
| 222 |  | Download as PDF | PDF হিসেবে ডাউনলোড | |
| 223 |  | Save your complete skin profile, three-phase plan, mask guide, and goal roadmap as a personal report. | আপনার পুরো স্কিন প্রোফাইল, তিন ধাপের প্ল্যান, মাস্ক গাইড আর লক্ষ্যের রোডম্যাপ একটি রিপোর্ট হিসেবে সেভ করুন। | |
| 224 |  | PDF export is coming soon. Your report will be available to download in the next update. | PDF এক্সপোর্ট শীঘ্রই আসছে। পরের আপডেটে রিপোর্ট ডাউনলোড করা যাবে। | |
| 225 |  | ↓ Download My Skin Report | ↓ আমার স্কিন রিপোর্ট ডাউনলোড করুন | |
| 226 |  | PDF export — coming soon | PDF এক্সপোর্ট — শীঘ্রই আসছে | |
| 227 |  | Skin Analysis | স্কিন বিশ্লেষণ | |
| 228 |  | Skin Intelligence | স্কিন ইন্টেলিজেন্স | |
| 229 |  | Your Personal<br><em>Skin Analysis</em> | আপনার নিজস্ব<br><em>স্কিন বিশ্লেষণ</em> | |
| 230 |  | Step 1 of 12 | ১২টির মধ্যে ধাপ ১ | |
| 231 |  | After wash | ধোয়ার পর | |
| 232 |  | How would you like to start? | কীভাবে শুরু করতে চান? | |
| 233 |  | Camera check + questions | ক্যামেরা চেক + প্রশ্ন | |
| 234 |  | Recommended | পরামর্শ দেওয়া | |
| 235 |  | <small>Most accurate: a quick photo check of shine, redness, under-eyes and tone, then the full set of questions.</small> | <small>সবচেয়ে নির্ভুল: তেলতেলে ভাব, লালচে ভাব, চোখের নিচ আর রঙের দ্রুত ছবি-চেক, তারপর সব প্রশ্ন।</small> | |
| 236 |  | Camera check + 3 questions <small>Quickest: a photo check, then three short questions.</small> | ক্যামেরা চেক + ৩টি প্রশ্ন <small>সবচেয়ে দ্রুত: একটি ছবি-চেক, তারপর তিনটি ছোট প্রশ্ন।</small> | |
| 237 |  | Questions only <small>No camera: answer twelve short questions.</small> | শুধু প্রশ্ন <small>ক্যামেরা ছাড়া: বারোটি ছোট প্রশ্নের উত্তর দিন।</small> | |
| 238 |  | With the camera check, your photo stays on your phone. Only a few numbers are sent. | ক্যামেরা চেকে আপনার ছবি ফোনেই থাকে। শুধু কয়েকটি সংখ্যা পাঠানো হয়। | |
| 239 |  | Camera check | ক্যামেরা চেক | |
| 240 |  | Let's look at your skin | চলুন আপনার ত্বক দেখি | |
| 241 |  | Wash your face and pat it dry. <strong>No makeup</strong>, cream or sunscreen. | মুখ ধুয়ে আলতো করে মুছে নিন। <strong>মেকআপ</strong>, ক্রিম বা সানস্ক্রিন নয়। | |
| 242 |  | Face a window or a bright light. Avoid a lamp behind you. | জানালা বা উজ্জ্বল আলোর দিকে মুখ করুন। পেছনে বাতি রাখবেন না। | |
| 243 |  | Hold the phone at arm's length and look straight at it. | ফোনটি হাত সোজা করে ধরুন আর সোজা তাকান। | |
| 244 |  | No makeup · good light · look straight | মেকআপ নয় · ভালো আলো · সোজা তাকান | |
| 245 |  | Take photo | ছবি তুলুন | |
| 246 |  | or upload a photo | বা একটি ছবি আপলোড করুন | |
| 247 |  | What the camera saw | ক্যামেরা যা দেখেছে | |
| 248 |  | These are rough readings from one photo. Redness is harder to see on brown skin, so we weigh it carefully. You can still answer the questions your own way. | এগুলো একটি ছবি থেকে মোটামুটি হিসাব। বাদামি ত্বকে লালচে ভাব দেখা বেশি কঠিন, তাই আমরা এটি সাবধানে বিবেচনা করি। আপনি তবুও নিজের মতো প্রশ্নের উত্তর দিতে পারেন। | |
| 249 |  | Take it again | আবার তুলুন | |
| 250 |  | Also send this one photo for an AI read of acne, dark spots, shine, redness and under-eye darkness. Unlike the camera check, the photo leaves your phone for this. It is not saved by us, and you can skip it. | ব্রণ, কালো দাগ, তেলতেলে ভাব, লালচে ভাব আর চোখের নিচের কালচে ভাব AI দিয়ে দেখতে এই একটি ছবিও পাঠান। ক্যামেরা চেকের মতো নয়, এর জন্য ছবিটি আপনার ফোন থেকে বাইরে যায়। আমরা এটি সেভ করি না, আর চাইলে বাদ দিতে পারেন। | |
| 251 |  | Your photo stays on your phone. We only send a few numbers, like how shiny your forehead is. Nothing is saved from the photo. | আপনার ছবি ফোনেই থাকে। আমরা শুধু কয়েকটি সংখ্যা পাঠাই, যেমন কপাল কতটা তেলতেলে। ছবি থেকে কিছুই সেভ হয় না। | |
| 252 |  | Answer questions instead → | এর বদলে প্রশ্নের উত্তর দিন → | |
| 253 |  | Change how I start | শুরুর ধরন বদলান | |
| 254 |  | Step 1 — Skin Behavior | ধাপ ১ — ত্বকের আচরণ | |
| 255 |  | Wash your face with your usual face wash and pat dry. Before putting anything on, how does it feel? | আপনার সাধারণ ফেসওয়াশ দিয়ে মুখ ধুয়ে আলতো করে মুছুন। কিছু লাগানোর আগে কেমন লাগে? | |
| 256 |  | If your face wash is a bar soap, tightness may come from the soap. | ফেসওয়াশ হিসেবে সাবান ব্যবহার করলে টানটান ভাব সাবান থেকেও হতে পারে। | |
| 257 |  | Tight or rough (<em>tan tan lage</em>) | টানটান বা খসখসে (<em>টান টান লাগে</em>) | |
| 258 |  | Comfortable | আরামদায়ক | |
| 259 |  | Already oily | এর মধ্যেই তেলতেলে | |
| 260 |  | Not sure | নিশ্চিত নই | |
| 261 |  | Step 2 — Skin Behavior | ধাপ ২ — ত্বকের আচরণ | |
| 262 |  | Around midday on a normal day, press a tissue on your forehead, nose and cheeks. What do you see? | সাধারণ একটি দিনে দুপুরের দিকে কপাল, নাক আর গালে একটি টিস্যু চেপে ধরুন। কী দেখেন? | |
| 263 |  | Sweat dries clear. Oil leaves a see-through greasy spot. Answer for a normal day, not right after the gym or a long time in the sun. | ঘাম শুকিয়ে কোনো দাগ রাখে না। তেল একটি স্বচ্ছ তেলতেলে দাগ রাখে। সাধারণ দিনের কথা ভেবে উত্তর দিন, জিমের ঠিক পরে বা অনেকক্ষণ রোদে থাকার পরের নয়। | |
| 264 |  | Nothing, and skin feels tight or dry | কিছুই না, আর ত্বক টানটান বা শুষ্ক লাগে | |
| 265 |  | Little or no oil anywhere | কোথাও তেমন তেল নেই | |
| 266 |  | Oil on forehead and nose only | শুধু কপাল আর নাকে তেল | |
| 267 |  | Oil on forehead, nose <strong>and</strong> cheeks (<em>mukh telte</em>) | কপাল, নাক <strong>আর</strong> গালে তেল (<em>মুখ তেলতেলে</em>) | |
| 268 |  | Step 3 — Texture Signals | ধাপ ৩ — ত্বকের গঠন | |
| 269 |  | Two quick texture questions | ত্বকের গঠন নিয়ে দুটি ছোট প্রশ্ন | |
| 270 |  | These fine-tune your skin type accuracy — especially for the dehydration and oil detection. | এগুলো ত্বকের ধরন আরও নির্ভুল করে — বিশেষ করে ত্বকে পানির ঘাটতি (আর্দ্রতার অভাব) আর তেল বোঝার জন্য। | |
| 271 |  | Pore visibility on your nose and cheeks | নাক আর গালে লোমকূপ কতটা দেখা যায় | |
| 272 |  | (look in a mirror in daylight: tiny dots, not blackheads) | (দিনের আলোয় আয়নায় দেখুন: ছোট ছোট বিন্দু, ব্ল্যাকহেড নয়) | |
| 273 |  | Not really visible | তেমন দেখা যায় না | |
| 274 |  | Somewhat visible, especially on nose | কিছুটা দেখা যায়, বিশেষ করে নাকে | |
| 275 |  | Very visible on cheeks and nose | গাল আর নাকে বেশ দেখা যায় | |
| 276 |  | Do you get dry, flaky patches? | ত্বকে কি শুষ্ক, খসখসে ছোপ হয়? | |
| 277 |  | Never | কখনো না | |
| 278 |  | Only in AC or in the cooler months | শুধু এসিতে বা শীতের মাসে | |
| 279 |  | Sometimes through the year | সারা বছর মাঝে মাঝে | |
| 280 |  | Often (<em>shukno</em>, peeling) | প্রায়ই (<em>শুকনো</em>, চামড়া ওঠে) | |
| 281 |  | Step 4 — Your Concerns | ধাপ ৪ — আপনার সমস্যা | |
| 282 |  | What are your biggest skin worries right now? | এখন ত্বক নিয়ে আপনার সবচেয়ে বড় চিন্তা কী? | |
| 283 |  | Pick up to 3. Or select "My skin is fine" if you have no specific concerns. | সর্বোচ্চ ৩টি বেছে নিন। নির্দিষ্ট কোনো সমস্যা না থাকলে "আমার ত্বক ঠিক আছে" বেছে নিন। | |
| 284 |  | Pimples (<em>brono</em>) | <em>ব্রণ</em> (পিম্পল) | |
| 285 |  | Dark spots or marks left by pimples (<em>dag</em>) | কালো দাগ বা ব্রণের পরে থাকা <em>দাগ</em> | |
| 286 |  | Dull or tired (<em>nistej</em>) | <em>নিস্তেজ</em> বা ক্লান্ত দেখায় | |
| 287 |  | Dry or peeling (<em>shukno</em>) | <em>শুকনো</em> বা চামড়া ওঠা | |
| 288 |  | Too oily (<em>telte</em>) | খুব <em>তেলতেলে</em> | |
| 289 |  | Redness or irritation | লালচে ভাব বা জ্বালা | |
| 290 |  | Dark circles | চোখের নিচে কালি (কালচে ভাব) | |
| 291 |  | Blackheads or whiteheads | ব্ল্যাকহেড বা হোয়াইটহেড | |
| 292 |  | Fine lines (28+) | সূক্ষ্ম রেখা (২৮+) | |
| 293 |  | My skin is generally fine — no major concerns | আমার ত্বক মোটামুটি ঠিক আছে — বড় কোনো সমস্যা নেই | |
| 294 |  | Selected: | বেছে নেওয়া: | |
| 295 |  | / 3 &nbsp;·&nbsp; | / ৩ &nbsp;·&nbsp; | |
| 296 |  | Step 5 — Your Skin in Your Words | ধাপ ৫ — নিজের ভাষায় আপনার ত্বক | |
| 297 |  | Optional | ঐচ্ছিক | |
| 298 |  | Describe your skin the way you'd tell a friend | বন্ধুকে যেভাবে বলতেন, সেভাবে আপনার ত্বকের কথা লিখুন | |
| 299 | CLINICAL | Mention any medicines or creams a doctor gave you. Any problems, history, or things you've noticed that the questions didn't cover. The more detail you give, the more the engine can cross-check and catch what you might have missed. | ডাক্তার কোনো ওষুধ বা ক্রিম দিয়ে থাকলে লিখুন। কোনো সমস্যা, আগের ইতিহাস, বা প্রশ্নে আসেনি এমন কিছু লক্ষ্য করে থাকলে তাও। যত বিস্তারিত লিখবেন, তত ভালোভাবে মিলিয়ে দেখে আপনার বাদ পড়া কিছু ধরা যাবে। | |
| 300 |  | <strong>Why we ask this:</strong> Your written description is scanned for skin keywords and cross-checked against your answers. If you mention something you didn't select — like dark spots or sensitivity — we'll detect it and add it to your analysis. You'll see exactly what we found on the next screen before your routine is shown. | <strong>কেন জিজ্ঞেস করছি:</strong> আপনার লেখায় ত্বক-সংক্রান্ত শব্দ খোঁজা হয় আর আপনার উত্তরের সাথে মিলিয়ে দেখা হয়। বেছে নেননি এমন কিছু লিখলে — যেমন কালো দাগ বা সংবেদনশীলতা — আমরা তা ধরে বিশ্লেষণে যোগ করব। রুটিন দেখানোর আগে পরের পাতায় ঠিক কী পেয়েছি তা দেখতে পাবেন। | |
| 301 |  | Step 6 — Sensitivity | ধাপ ৬ — সংবেদনশীলতা | |
| 302 | CLINICAL | When you use a new product, or after sweat or sun, does your face sting, burn or itch? | নতুন প্রোডাক্ট ব্যবহার করলে, বা ঘাম বা রোদের পরে কি মুখে জ্বালা, পোড়া ভাব বা চুলকানি হয়? | |
| 303 |  | Think about how your skin feels, not about breakouts. | ব্রণ নয়, ত্বকে কেমন অনুভূতি হয় তা ভাবুন। | |
| 304 |  | Rarely or never | কদাচিৎ বা কখনো না | |
| 305 |  | Sometimes, mildly | মাঝে মাঝে, হালকা | |
| 306 |  | Often, with redness | প্রায়ই, লালচে ভাবসহ | |
| 307 | CLINICAL | Very easily; many products burn (<em>jala kore</em>) | খুব সহজেই; অনেক প্রোডাক্টে <em>জ্বালা করে</em> | |
| 308 |  | Step 7 — Age & Experience | ধাপ ৭ — বয়স ও অভিজ্ঞতা | |
| 309 |  | Which age group are you in? | আপনার বয়স কোন গ্রুপে? | |
| 310 |  | Age determines which concerns and ingredients are relevant to you. Younger skin and mature skin need different approaches. | কোন সমস্যা আর উপাদান আপনার জন্য প্রাসঙ্গিক তা বয়সের উপর নির্ভর করে। কম বয়সী আর বেশি বয়সী ত্বকের যত্ন আলাদা। | |
| 311 |  | Under 20 | ২০-এর নিচে | |
| 312 |  | 35 or older | ৩৫ বা তার বেশি | |
| 313 |  | Prefer not to say | বলতে চাই না | |
| 314 |  | Step 8 — Current Routine | ধাপ ৮ — বর্তমান রুটিন | |
| 315 |  | What does your current skincare routine look like? | আপনার বর্তমান স্কিনকেয়ার রুটিন কেমন? | |
| 316 |  | Be honest — your routine is matched to where you actually are, not where you want to be. | সত্যি বলুন — আপনি যেখানে আছেন সেই অনুযায়ী রুটিন সাজানো হয়, যেখানে থাকতে চান সেই অনুযায়ী নয়। | |
| 317 |  | I use nothing right now | এখন কিছুই ব্যবহার করি না | |
| 318 |  | Just face wash — nothing else | শুধু ফেসওয়াশ — আর কিছু না | |
| 319 |  | A few products — wash, moisturizer, maybe SPF | কয়েকটি প্রোডাক্ট — ফেসওয়াশ, ময়েশ্চারাইজার, হয়তো SPF | |
| 320 |  | Full routine — serums, actives, multiple steps | পুরো রুটিন — সিরাম, অ্যাকটিভ, অনেক ধাপ | |
| 321 |  | Step 9 — Dark Marks | ধাপ ৯ — কালো দাগ | |
| 322 |  | When a pimple, insect bite or scratch heals, what is usually left? | ব্রণ, পোকার কামড় বা আঁচড় সেরে গেলে সাধারণত কী থাকে? | |
| 323 |  | <em>Dag thake?</em> This tells us how careful to be with strong actives. | <em>দাগ থাকে?</em> এ থেকে বুঝি শক্তিশালী অ্যাকটিভ নিয়ে কতটা সাবধান হতে হবে। | |
| 324 |  | No mark | কোনো দাগ নেই | |
| 325 |  | A light mark that fades within a few weeks | হালকা দাগ, কয়েক সপ্তাহে মিলিয়ে যায় | |
| 326 |  | A dark brown or black mark that stays for months (<em>kalo dag</em>) | গাঢ় বাদামি বা কালো দাগ, মাসের পর মাস থাকে (<em>কালো দাগ</em>) | |
| 327 |  | Step 10 — Sun Exposure | ধাপ ১০ — রোদে থাকা | |
| 328 |  | How long are you outside in daylight on a normal day? Commuting by rickshaw, bus or on foot counts. | সাধারণ একটি দিনে কতক্ষণ দিনের আলোয় বাইরে থাকেন? রিকশা, বাস বা হেঁটে যাতায়াতও ধরবেন। | |
| 329 | CLINICAL | Bangladesh's UV Index reaches 9–11 from March to October. Your answer changes the SPF recommendation and affects pigmentation and dullness treatment. | মার্চ থেকে অক্টোবর বাংলাদেশে UV ইনডেক্স (সূর্যের অতিবেগুনি রশ্মির মাত্রা) ৯–১১ পর্যন্ত ওঠে। আপনার উত্তরে SPF-এর পরামর্শ বদলায়, আর দাগ-ছোপ (পিগমেন্টেশন) ও নিস্তেজ ভাবের যত্নেও প্রভাব পড়ে। | |
| 330 |  | Mostly indoors — office or home | বেশিরভাগ সময় ঘরের ভেতরে — অফিস বা বাসা | |
| 331 |  | Outdoors 1–2 hours daily (commuting, errands) | প্রতিদিন ১–২ ঘণ্টা বাইরে (যাতায়াত, কাজকর্ম) | |
| 332 |  | Outdoors most of the day | দিনের বেশিরভাগ সময় বাইরে | |
| 333 |  | Step 11 — Your Skin Goals | ধাপ ১১ — আপনার ত্বকের লক্ষ্য | |
| 334 |  | What do you want your skin to look and feel like? | আপনার ত্বক দেখতে আর অনুভবে কেমন চান? | |
| 335 |  | Goals sit in Phase 3 of your plan — after your concerns are treated. Select as many as you want. The plan will show you when and how each goal becomes achievable. | লক্ষ্যগুলো আপনার প্ল্যানের ধাপ ৩-এ থাকে — সমস্যাগুলোর যত্নের পরে। যত খুশি বেছে নিন। কখন আর কীভাবে প্রতিটি লক্ষ্য পূরণ করা যাবে, প্ল্যানে তা দেখানো হবে। | |
| 336 |  | Goals never override skin problems. If a goal requires your concerns to be resolved first, the plan will explain exactly when it becomes active and what needs to happen first. | লক্ষ্য কখনো ত্বকের সমস্যার আগে আসে না। কোনো লক্ষ্যের জন্য আগে সমস্যা মেটানো দরকার হলে, প্ল্যানে বলা থাকবে কখন সেটি চালু হবে আর আগে কী করতে হবে। | |
| 337 | CLINICAL | Step 12 — Pregnancy & breastfeeding | ধাপ ১২ — গর্ভাবস্থা ও বুকের দুধ খাওয়ানো | |
| 338 | CLINICAL | Are you pregnant or breastfeeding? | আপনি কি এখন গর্ভবতী, অথবা শিশুকে বুকের দুধ খাওয়াচ্ছেন? | |
| 339 | CLINICAL | This only changes which ingredients we suggest. If you say yes, we leave out actives that aren't recommended during pregnancy or breastfeeding. | এতে শুধু কোন উপাদান সাজেস্ট করব তা বদলায়। হ্যাঁ বললে, গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় যে অ্যাকটিভ উপাদান ব্যবহারের পরামর্শ দেওয়া হয় না, সেগুলো বাদ দিই। | |
| 340 |  | Yes | হ্যাঁ | |
| 341 |  | No or not applicable | না বা প্রযোজ্য নয় | |
| 342 | CLINICAL | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. If I am logged in, they are saved to my account and I can delete them from my dashboard at any time; otherwise they are kept for 90 days and then deleted. | আমি রাজি যে Fashion AI স্কিনকেয়ার রুটিন সাজেস্ট করতে আমার উত্তর, আমার ত্বক বা স্বাস্থ্য নিয়ে যা লিখেছি তা সহ, ব্যবহার করতে পারে। আমি লগইন থাকলে এগুলো আমার অ্যাকাউন্টে সেভ হয় আর আমি যেকোনো সময় ড্যাশবোর্ড থেকে মুছে দিতে পারি; নইলে ৯০ দিন রাখা হয়, তারপর মুছে ফেলা হয়। | |
| 343 |  | Please make a selection to continue. | এগোতে একটি উত্তর বেছে নিন। | |
| 344 |  | ← Back | ← পেছনে | |
| 345 |  | Continue → | এগিয়ে যান → | |
| 346 |  | Analyse My Skin ✦ | আমার ত্বক বিশ্লেষণ করুন ✦ | |
| 347 |  | not seen | দেখা যায়নি | |
| 348 |  | clearly | স্পষ্টভাবে | |
| 349 |  | Move so your whole face is inside the oval. | এমনভাবে সরুন যাতে পুরো মুখ ডিম্বাকার ঘরের ভেতরে থাকে। | |
| 350 |  | Put your whole face inside the oval. | পুরো মুখ ডিম্বাকার ঘরের ভেতরে আনুন। | |
| 351 |  | Looks good. Hold still and tap “Take photo”. | ঠিক আছে। স্থির থাকুন আর “ছবি তুলুন” চাপুন। | |
| 352 |  | Checking the numbers… | সংখ্যাগুলো দেখা হচ্ছে… | |
| 353 |  | Please try again. | আবার চেষ্টা করুন। | |
| 354 |  | We couldn't check that photo. Please try again, or answer the questions instead. | ছবিটি দেখা যায়নি। আবার চেষ্টা করুন, বা এর বদলে প্রশ্নের উত্তর দিন। | |
| 355 |  | Done. Your photo was not sent or saved, only these readings. | হয়ে গেছে। আপনার ছবি পাঠানো বা সেভ করা হয়নি, শুধু এই হিসাবগুলো। | |
| 356 |  | We couldn't find your face. Try again. | আপনার মুখ খুঁজে পাওয়া যায়নি। আবার চেষ্টা করুন। | |
| 357 |  | Something went wrong. Please try again. | কিছু একটা সমস্যা হয়েছে। আবার চেষ্টা করুন। | |
| 358 |  | That photo is too large. Please pick a smaller one. | ছবিটি অনেক বড়। ছোট একটি ছবি বেছে নিন। | |
| 359 |  | Reading the photo on your phone… | আপনার ফোনেই ছবিটি দেখা হচ্ছে… | |
| 360 |  | We couldn't find a face in that photo. Try one taken straight on, in good light. | ছবিতে কোনো মুখ পাওয়া যায়নি। ভালো আলোয়, সোজা তোলা একটি ছবি দিন। | |
| 361 |  | That photo couldn't be read. Try another one. | ছবিটি পড়া যায়নি। অন্য একটি দিন। | |
| 362 |  | The camera check isn't available right now. Please answer the questions instead. | ক্যামেরা চেক এখন পাওয়া যাচ্ছে না। এর বদলে প্রশ্নের উত্তর দিন। | |
| 363 |  | Loading the face check… | মুখ-চেক লোড হচ্ছে… | |
| 364 |  | Live camera isn't available here. Upload a photo instead. | এখানে লাইভ ক্যামেরা পাওয়া যাচ্ছে না। এর বদলে একটি ছবি আপলোড করুন। | |
| 365 |  | Camera permission was refused. You can upload a photo instead. | ক্যামেরার অনুমতি দেওয়া হয়নি। এর বদলে একটি ছবি আপলোড করতে পারেন। | |
| 366 |  | The camera couldn't start. You can upload a photo instead. | ক্যামেরা চালু হয়নি। এর বদলে একটি ছবি আপলোড করতে পারেন। | |
| 367 |  | After hours | কয়েক ঘণ্টা পর | |
| 368 |  | Texture | ত্বকের গঠন | |
| 369 |  | Concerns | সমস্যা | |
| 370 |  | Your words | আপনার কথা | |
| 371 |  | Sensitivity | সংবেদনশীলতা | |
| 372 |  | Age group | বয়স | |
| 373 |  | Routine | রুটিন | |
| 374 |  | Dark marks | কালো দাগ | |
| 375 |  | Sun exposure | রোদে থাকা | |
| 376 |  | Your goals | আপনার লক্ষ্য | |
| 377 |  | Pregnancy & breastfeeding | গর্ভাবস্থা ও বুকের দুধ খাওয়ানো | |
| 378 |  | Step %(n)s of %(total)s | %(total)sটির মধ্যে ধাপ %(n)s | |
| 379 |  | Take a photo first, or tap “Answer questions instead”. | আগে একটি ছবি তুলুন, বা “এর বদলে প্রশ্নের উত্তর দিন” চাপুন। | |
| 380 |  | Please tick the consent box to see your result. | ফলাফল দেখতে সম্মতির বক্সে টিক দিন। | |
| 381 |  | Great — we'll build a prevention routine based on your skin type. | চমৎকার — আপনার ত্বকের ধরন অনুযায়ী আমরা সমস্যা প্রতিরোধের রুটিন বানাব। | |
| 382 |  | Maximum 3 selected. | সর্বোচ্চ ৩টি বেছে নেওয়া হয়েছে। | |
| 383 |  | Example: my skin gets really oily by lunch but feels tight after washing. I get pimples around my chin every month. I have dark marks from old pimples that will not fade. My under-eyes always look dark even after sleep... | উদাহরণ: দুপুরের মধ্যে মুখ খুব তেলতেলে হয়ে যায়, কিন্তু ধোয়ার পর টান টান লাগে। প্রতি মাসে থুতনির চারপাশে ব্রণ ওঠে। পুরনো ব্রণের কালো দাগ যায় না। ঘুমানোর পরেও চোখের নিচে কালি থাকে... | |
| 384 |  | This field is required. | এই ঘরটি পূরণ করতে হবে। | |
| 385 |  | Must be a number. | একটি সংখ্যা হতে হবে। | |
| 386 |  | Must be between %(low)s and %(high)s. | %(low)s থেকে %(high)s-এর মধ্যে হতে হবে। | |
| 387 |  | Unknown field. | অজানা ঘর। | |
| 388 |  | Unsupported image type. | এই ধরনের ছবি চলবে না। | |
| 389 |  | Image is empty or too large. | ছবিটি খালি বা অনেক বড়। | |
| 390 |  | The file is not the image type it claims to be. | ফাইলটি যে ধরনের ছবি বলে দাবি করছে, আসলে তা নয়। | |
| 391 |  | %(signal)s: %(band)s | %(signal)s: %(band)s | |
