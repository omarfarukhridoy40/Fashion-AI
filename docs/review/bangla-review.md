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
| 392 |  | (a little more at night) | (রাতে একটু বেশি) | |
| 393 |  | (provisional readings) | (প্রাথমিক রিডিং, নিশ্চিত নয়) | |
| 394 |  | shine none | চকচকে ভাব নেই | |
| 395 |  | shine mild | হালকা চকচকে ভাব | |
| 396 |  | shine marked | বেশি চকচকে ভাব | |
| 397 |  | redness none | লালচে ভাব নেই | |
| 398 |  | redness mild | হালকা লালচে ভাব | |
| 399 |  | redness marked | বেশি লালচে ভাব | |
| 400 |  | under-eye darkness none | চোখের নিচে কালি নেই | |
| 401 |  | under-eye darkness mild | চোখের নিচে হালকা কালি | |
| 402 |  | under-eye darkness marked | চোখের নিচে বেশি কালি | |
| 403 |  | uneven tone none | অসমান রং নেই | |
| 404 |  | uneven tone mild | হালকা অসমান রং | |
| 405 |  | uneven tone marked | বেশি অসমান রং | |
| 406 |  | Oily | তৈলাক্ত | |
| 407 |  | Dry | শুষ্ক | |
| 408 |  | Combination | মিশ্র (কম্বিনেশন) | |
| 409 |  | Normal | স্বাভাবিক | |
| 410 |  | Acne | ব্রণ | |
| 411 |  | Dark spots | কালো দাগ | |
| 412 |  | Dullness | নিস্তেজ ভাব | |
| 413 |  | Dryness | শুষ্কতা | |
| 414 |  | Oiliness | তৈলাক্ত ভাব | |
| 415 |  | Blackheads and clogged pores | ব্ল্যাকহেড ও বন্ধ লোমকূপ | |
| 416 |  | Ageing | বয়সের ছাপ | |
| 417 |  | Dehydration | ত্বকে পানির ঘাটতি | |
| 418 |  | Breakouts from a damaged barrier | দুর্বল সুরক্ষা-স্তর (ব্যারিয়ার) থেকে ব্রণ | |
| 419 |  | Medium | মাঝারি | |
| 420 |  | visible | দেখা যায় | |
| 421 |  | very visible | খুব বেশি দেখা যায় | |
| 422 |  | not visible | দেখা যায় না | |
| 423 |  | slight | সামান্য | |
| 424 |  | redness | লালচে ভাব | |
| 425 |  | burning | জ্বালাপোড়া | |
| 426 |  | acne | ব্রণ | |
| 427 |  | pigmentation | দাগ-ছোপ (পিগমেন্টেশন) | |
| 428 |  | dullness | নিস্তেজ ভাব | |
| 429 |  | dryness | শুষ্কতা | |
| 430 |  | oiliness | তৈলাক্ত ভাব | |
| 431 |  | sensitivity | সংবেদনশীলতা | |
| 432 |  | dark_circles | চোখের নিচে কালি | |
| 433 |  | comedones | ব্ল্যাকহেড/হোয়াইটহেড (কমেডোন) | |
| 434 |  | aging | বয়সের ছাপ | |
| 435 |  | dehydration | ত্বকে পানির ঘাটতি | |
| 436 |  | barrier_damage_acne | দুর্বল সুরক্ষা-স্তর (ব্যারিয়ার) থেকে ব্রণ | |
| 437 |  | Pitted acne scars | ব্রণের ক্ষতচিহ্ন (গর্ত) | |
| 438 |  | See a doctor | ডাক্তার দেখান | |
| 439 |  | Pregnancy | গর্ভাবস্থা | |
| 440 |  | Cleanser | ক্লেনজার | |
| 441 |  | Serum | সিরাম | |
| 442 |  | Moisturizer | ময়েশ্চারাইজার | |
| 443 |  | Sunscreen (SPF) | সানস্ক্রিন (SPF) | |
| 444 |  | Eye cream | আই ক্রিম | |
| 445 |  | Toner | টোনার | |
| 446 |  | Your style profile | আপনার স্টাইল প্রোফাইল | |
| 447 |  | Body shape from your measurements or a picture, and the colours that suit your skin tone. | আপনার মাপ বা ছবি থেকে শরীরের গড়ন, আর আপনার গায়ের রঙে মানায় এমন রং। | |
| 448 |  | Needs Planner | প্রয়োজনের পরিকল্পনা | |
| 449 |  | Buy less, buy right: tick what you own and see the next three things worth buying this season. | কম কিনুন, ঠিকটা কিনুন: আপনার যা আছে তাতে টিক দিন, আর দেখুন এই মৌসুমে পরের কোন তিনটি জিনিস কেনা সবচেয়ে কাজের। | |
| 450 |  | Suit Studio | স্যুট স্টুডিও | |
| 451 |  | Design a suit for your shape, skin tone and budget, then print a sheet for your tailor. | আপনার গড়ন, গায়ের রং আর বাজেট অনুযায়ী স্যুট ডিজাইন করুন, তারপর দর্জির জন্য একটি শিট প্রিন্ট করুন। | |
| 452 |  | Shoes guide | জুতার গাইড | |
| 453 |  | Which shoes go with what, formal and casual, for your budget. | আপনার বাজেটে কোন জুতা কিসের সাথে মানায় — ফরমাল ও ক্যাজুয়াল। | |
| 454 |  | Fashion AI – Style for Bangladesh | Fashion AI – বাংলাদেশের জন্য স্টাইল | |
| 455 |  | ✦ Fashion AI | ✦ Fashion AI | |
| 456 |  | Dress for your shape, <em>your skin and our weather</em> | আপনার গড়ন, <em>গায়ের রং আর আমাদের আবহাওয়া মেনে পোশাক</em> | |
| 457 |  | Buy less, buy right. Every suggestion is a type of item, a price range for your budget and links to search real shops. We never invent products. | কম কিনুন, ঠিকটা কিনুন। প্রতিটি পরামর্শ হলো এক ধরনের পোশাক, আপনার বাজেটের দামের সীমা, আর আসল দোকানে খোঁজার লিংক। আমরা কখনো বানানো পণ্য দেখাই না। | |
| 458 |  | Open | খুলুন | |
| 459 |  | Colours that suit your skin tone, cuts for your body shape, the next few things worth buying this season, and a suit designed with you — built for Bangladesh's weather and your budget. | আপনার গায়ের রঙে মানানো রং, শরীরের গড়ন অনুযায়ী কাট, এই মৌসুমে পরের কয়েকটি কেনার মতো জিনিস, আর আপনার সাথে মিলে ডিজাইন করা স্যুট — বাংলাদেশের আবহাওয়া আর আপনার বাজেট মেনে। | |
| 460 |  | Explore Fashion | ফ্যাশন দেখুন | |
| 461 |  | Your Style | আপনার স্টাইল | |
| 462 |  | Body shape, colours for your skin tone, a buy-less needs planner and a Suit Studio. | শরীরের গড়ন, গায়ের রঙে মানানো রং, কম কেনার পরিকল্পনা, আর স্যুট স্টুডিও। | |
| 463 |  | Open Fashion | ফ্যাশন খুলুন | |
| 464 |  | Women's clothing | মেয়েদের পোশাক | |
| 465 |  | Men's clothing | ছেলেদের পোশাক | |
| 466 |  | Student | শিক্ষার্থী | |
| 467 |  | Office worker (men) | অফিসকর্মী (পুরুষ) | |
| 468 |  | Office worker (women) | অফিসকর্মী (নারী) | |
| 469 |  | Creative or casual work | ক্রিয়েটিভ বা ক্যাজুয়াল কাজ | |
| 470 |  | Modest dress or hijab | শালীন পোশাক বা হিজাব | |
| 471 |  | Homemaker | গৃহিণী | |
| 472 |  | Frequent traveller | প্রায়ই ভ্রমণ করেন | |
| 473 |  | Everyday | প্রতিদিন | |
| 474 |  | Office | অফিস | |
| 475 |  | Weddings and gaye holud | বিয়ে ও গায়ে হলুদ | |
| 476 |  | Eid | ঈদ | |
| 477 |  | Pohela Boishakh | পহেলা বৈশাখ | |
| 478 |  | Funerals and days of mourning | জানাজা, শেষকৃত্য ও শোকের দিন | |
| 479 |  | Budget | সাশ্রয়ী | |
| 480 |  | Mid-range | মাঝারি দামের | |
| 481 |  | Premium | প্রিমিয়াম | |
| 482 |  | No particular preference | বিশেষ কোনো পছন্দ নেই | |
| 483 |  | Modest: covers arms and legs | শালীন: হাত ও পা ঢাকা | |
| 484 |  | Hijab-friendly | হিজাবের সাথে মানানসই | |
| 485 |  | Dhaka | ঢাকা | |
| 486 |  | Chattogram | চট্টগ্রাম | |
| 487 |  | Khulna | খুলনা | |
| 488 |  | Rajshahi | রাজশাহী | |
| 489 |  | Sylhet | সিলেট | |
| 490 |  | Barishal | বরিশাল | |
| 491 |  | Rangpur | রংপুর | |
| 492 |  | Mymensingh | ময়মনসিংহ | |
| 493 |  | Somewhere else | অন্য কোথাও | |
| 494 |  | Inches | ইঞ্চি | |
| 495 |  | Centimetres | সেন্টিমিটার | |
| 496 |  | I'll enter my measurements | আমি মাপ দেব | |
| 497 |  | I'll pick a silhouette | আমি একটি অবয়ব বেছে নেব | |
| 498 |  | Light | হালকা | |
| 499 |  | Wheatish | গমরঙা | |
| 500 |  | Tan or brown | তামাটে বা বাদামি | |
| 501 |  | Deep | গাঢ় | |
| 502 |  | Warm | উষ্ণ | |
| 503 |  | Neutral | নিরপেক্ষ | |
| 504 |  | Cool | শীতল | |
| 505 |  | Off-white or cream looks better | অফ-হোয়াইট বা ক্রিম রঙে বেশি ভালো লাগে | |
| 506 |  | Pure white looks better | ধবধবে সাদায় বেশি ভালো লাগে | |
| 507 |  | Gold looks better | সোনালিতে বেশি ভালো লাগে | |
| 508 |  | Silver looks better | রুপালিতে বেশি ভালো লাগে | |
| 509 |  | Hourglass | আওয়ারগ্লাস (বালিঘড়ি) | |
| 510 |  | Hourglass, fuller hips | আওয়ারগ্লাস, ভরাট হিপ | |
| 511 |  | Hourglass, fuller bust | আওয়ারগ্লাস, ভরাট বুক | |
| 512 |  | Curved hips just below the waist | কোমরের ঠিক নিচে বাঁকানো হিপ | |
| 513 |  | Fuller hips | ভরাট হিপ | |
| 514 |  | Broader shoulders | চওড়া কাঁধ | |
| 515 |  | Straight | সোজা গড়ন | |
| 516 |  | Fuller middle | ভরাট মাঝের অংশ | |
| 517 |  | Fuller middle, narrower shoulders and hips | ভরাট মাঝের অংশ, সরু কাঁধ ও হিপ | |
| 518 |  | No clear match | স্পষ্ট মিল নেই | |
| 519 |  | Gentle taper | হালকা ঢালু গড়ন | |
| 520 |  | Broad shoulders, narrow waist | চওড়া কাঁধ, সরু কোমর | |
| 521 |  | Your closest match from your measurements. Small changes in where the tape sits can change it, so if it doesn't look like you, pick a silhouette instead. | আপনার মাপ থেকে সবচেয়ে কাছের মিল। ফিতা কোথায় বসছে তার সামান্য পার্থক্যেই ফল বদলে যেতে পারে, তাই এটা আপনার মতো না লাগলে একটি অবয়ব বেছে নিন। | |
| 522 |  | You picked this silhouette. | এই অবয়বটি আপনি বেছে নিয়েছেন। | |
| 523 |  | Your measurements don't clearly match one shape. Pick the silhouette that looks most like you. | আপনার মাপ কোনো একটি গড়নের সাথে স্পষ্টভাবে মেলে না। যে অবয়বটি আপনার সবচেয়ে কাছাকাছি, সেটি বেছে নিন। | |
| 524 |  | From your measurements | আপনার মাপ থেকে | |
| 525 |  | You picked this silhouette | এই অবয়বটি আপনি বেছে নিয়েছেন | |
| 526 |  | Tops | টপস | |
| 527 |  | Bottoms | নিচের পোশাক | |
| 528 |  | Kurta and kameez | কুর্তা ও কামিজ | |
| 529 |  | Saree | শাড়ি | |
| 530 |  | Trousers | প্যান্ট | |
| 531 |  | Panjabi | পাঞ্জাবি | |
| 532 |  | Jacket | জ্যাকেট | |
| 533 |  | Bust | বুক (বাস্ট) | |
| 534 |  | Chest | বুক (চেস্ট) | |
| 535 |  | Waist | কোমর | |
| 536 |  | High hip | উঁচু হিপ | |
| 537 |  | Hip | হিপ | |
| 538 |  | Shoulder width | কাঁধের চওড়া | |
| 539 |  | Wear a non-padded bra. Wrap the tape around the fullest part of your bust and across your shoulder blades, level all round. | প্যাড ছাড়া ব্রা পরুন। বুকের সবচেয়ে ভরাট অংশ আর পিঠে কাঁধের হাড়ের ওপর দিয়ে ফিতা ঘুরিয়ে নিন, চারদিকে সমান রেখে। | |
| 540 |  | Lift your arms, wrap the tape under them around the fullest part of your chest, then lower your arms and read. | হাত তুলুন, বগলের নিচ দিয়ে বুকের সবচেয়ে চওড়া অংশে ফিতা ঘুরিয়ে নিন, তারপর হাত নামিয়ে মাপ পড়ুন। | |
| 541 |  | Find your narrowest point, usually 2-3 cm above your navel. Measure there, relaxed, without pulling in your stomach. | কোমরের সবচেয়ে সরু জায়গা খুঁজুন, সাধারণত নাভির ২-৩ সেমি ওপরে। পেট না টেনে, স্বাভাবিকভাবে সেখানে মাপুন। | |
| 542 |  | Optional. Measure about 8-10 cm (3-4 in) below your waist, across the top of your hip bones, keeping the tape level. | ঐচ্ছিক। কোমরের প্রায় ৮-১০ সেমি (৩-৪ ইঞ্চি) নিচে, হিপের হাড়ের ওপর দিয়ে ফিতা সমান রেখে মাপুন। | |
| 543 |  | Stand with feet together. Measure around the fullest part of your bottom, usually 18-23 cm (7-9 in) below your waist. | পা জোড়া করে দাঁড়ান। নিতম্বের সবচেয়ে ভরাট অংশে মাপুন, সাধারণত কোমরের ১৮-২৩ সেমি (৭-৯ ইঞ্চি) নিচে। | |
| 544 |  | Optional. Ask someone to measure across your back, from the bony tip of one shoulder to the other. | ঐচ্ছিক। কাউকে বলুন পিঠের ওপর দিয়ে এক কাঁধের হাড়ের কোণ থেকে অন্য কাঁধের কোণ পর্যন্ত মাপতে। | |
| 545 |  | Add this measurement, or pick a silhouette instead. | এই মাপটি দিন, অথবা এর বদলে একটি অবয়ব বেছে নিন। | |
| 546 |  | This looks out of range. Check the number and the unit (inches or cm). | মাপটি স্বাভাবিক সীমার বাইরে মনে হচ্ছে। সংখ্যা আর একক (ইঞ্চি না সেমি) মিলিয়ে দেখুন। | |
| 547 |  | Your bust and hip are more than 20 inches (51 cm) apart. Did you mix up inches and cm? | আপনার বুক আর হিপের মাপে ২০ ইঞ্চির (৫১ সেমি) বেশি পার্থক্য। ইঞ্চি আর সেমি কি গুলিয়ে গেছে? | |
| 548 |  | Which clothes should we suggest? | কোন পোশাকের পরামর্শ দেব? | |
| 549 |  | Which sounds most like you? | কোনটি আপনার সাথে সবচেয়ে বেশি মেলে? | |
| 550 |  | What do you dress for? | কোন কোন উপলক্ষের জন্য পোশাক লাগে? | |
| 551 |  | Your usual budget | আপনার সাধারণ বাজেট | |
| 552 |  | Coverage | পোশাকে কতটা ঢাকা | |
| 553 |  | Where do you live? | আপনি কোথায় থাকেন? | |
| 554 |  | Body shape | শরীরের গড়ন | |
| 555 |  | Unit | একক | |
| 556 |  | The silhouette closest to you | আপনার সবচেয়ে কাছের অবয়ব | |
| 557 |  | Your skin tone | আপনার গায়ের রং | |
| 558 |  | Hold a pure white cloth, then an off-white or cream one, under your chin in daylight. | দিনের আলোয় থুতনির নিচে প্রথমে ধবধবে সাদা, তারপর অফ-হোয়াইট বা ক্রিম রঙের কাপড় ধরুন। | |
| 559 |  | Hold gold, then silver jewellery near your face. | মুখের কাছে প্রথমে সোনালি, তারপর রুপালি গয়না ধরুন। | |
| 560 |  | Save my style profile, including my measurements, to my account. It is deleted when I delete my account. | আমার মাপসহ স্টাইল প্রোফাইল আমার অ্যাকাউন্টে সংরক্ষণ করুন। অ্যাকাউন্ট মুছে দিলে এটিও মুছে যাবে। | |
| 561 |  | This one is for the other clothing set. Choose another. | এটি অন্য পোশাকের জন্য। আরেকটি বেছে নিন। | |
| 562 |  | Pick the silhouette closest to you. | আপনার সবচেয়ে কাছের অবয়বটি বেছে নিন। | |
| 563 |  | A few questions about you, your body shape and your skin tone. It takes about three minutes. | আপনার, আপনার শরীরের গড়ন আর গায়ের রং নিয়ে কয়েকটি প্রশ্ন। মোটামুটি তিন মিনিট লাগবে। | |
| 564 |  | 1. About you | ১. আপনার সম্পর্কে | |
| 565 |  | 2. Body shape | ২. শরীরের গড়ন | |
| 566 |  | 3. Skin tone | ৩. গায়ের রং | |
| 567 |  | Stand straight, breathe out normally and keep the tape flat and level, snug but not tight. Measure over thin clothes, not over a kameez or jacket. | সোজা হয়ে দাঁড়ান, স্বাভাবিকভাবে শ্বাস ছাড়ুন, আর ফিতা সমান ও চ্যাপ্টা রাখুন — আঁটসাঁট নয়, তবে ঢিলাও নয়। পাতলা কাপড়ের ওপর মাপুন, কামিজ বা জ্যাকেটের ওপর নয়। | |
| 568 |  | We filled this in from your skin camera check. Phone cameras can be off by a shade, so change it if it looks wrong. | আপনার ত্বকের ক্যামেরা চেক থেকে এটি পূরণ করেছি। ফোনের ক্যামেরা এক ধাপ এদিক-ওদিক হতে পারে, তাই ভুল মনে হলে বদলে দিন। | |
| 569 |  | Undertone: two quick checks in daylight. "Not sure" is fine. | আন্ডারটোন: দিনের আলোয় দুটি ছোট পরীক্ষা। "নিশ্চিত নই" বলাও ঠিক আছে। | |
| 570 |  | Please tick the box so we can save your profile. | আপনার প্রোফাইল সংরক্ষণ করতে বক্সে টিক দিন। | |
| 571 |  | See what suits me | আমার কী মানায় দেখুন | |
| 572 |  | What suits you | আপনার কী মানায় | |
| 573 |  | ✦ Your style profile | ✦ আপনার স্টাইল প্রোফাইল | |
| 574 |  | Style rules are convention, not science. Use them as a starting point and wear what you love. | স্টাইলের নিয়মগুলো প্রচলিত ধারণা, বিজ্ঞান নয়। এগুলোকে শুরুর জায়গা হিসেবে নিন, আর যা ভালো লাগে তা-ই পরুন। | |
| 575 |  | Your colours | আপনার রং | |
| 576 |  | Skin tone: %(depth)s, %(undertone)s undertone. | গায়ের রং: %(depth)s, আন্ডারটোন %(undertone)s। | |
| 577 |  | Colours that suit you | যে রংগুলো আপনাকে মানায় | |
| 578 |  | Easy neutrals | সহজ নিউট্রাল রং | |
| 579 |  | Use with care | সতর্কভাবে ব্যবহার করুন | |
| 580 |  | These can still work: wear them away from your face, as trousers or a skirt, or add a contrasting dupatta or collar. | এগুলোও চলতে পারে: মুখ থেকে দূরে পরুন, যেমন প্যান্ট বা স্কার্টে, অথবা সাথে বিপরীত রঙের দোপাট্টা বা কলার যোগ করুন। | |
| 581 |  | Edit my profile | প্রোফাইল বদলান | |
| 582 |  | Back to Fashion | ফ্যাশনে ফিরে যান | |
| 583 |  | No style profile yet. | এখনো কোনো স্টাইল প্রোফাইল নেই। | |
| 584 |  | Send a JSON object. | একটি JSON অবজেক্ট পাঠান। | |
| 585 |  | Send an object of item keys and counts. | আইটেমের কী আর সংখ্যা দিয়ে একটি অবজেক্ট পাঠান। | |
| 586 |  | Unknown item. | অচেনা আইটেম। | |
| 587 |  | Use a whole number from 0 to 20. | ০ থেকে ২০-এর মধ্যে একটি পূর্ণ সংখ্যা দিন। | |
| 588 |  | Winter | শীত | |
| 589 |  | Summer | গ্রীষ্ম | |
| 590 |  | Monsoon | বর্ষা | |
| 591 |  | November to February | নভেম্বর থেকে ফেব্রুয়ারি | |
| 592 |  | March to May | মার্চ থেকে মে | |
| 593 |  | June to October | জুন থেকে অক্টোবর | |
| 594 |  | Traditional wear | দেশি পোশাক | |
| 595 |  | Layers and outerwear | লেয়ার ও বাইরের পোশাক | |
| 596 |  | Accessories | অ্যাক্সেসরিজ | |
| 597 |  | Footwear | জুতা | |
| 598 |  | Rain gear | বর্ষার সরঞ্জাম | |
| 599 |  | ৳%(low)s to ৳%(high)s | ৳%(low)s থেকে ৳%(high)s | |
| 600 |  | About ৳%(price)s ÷ %(wears)s wears ≈ ৳%(cpw)s per wear | প্রায় ৳%(price)s ÷ %(wears)s বার পরা ≈ প্রতিবার ৳%(cpw)s | |
| 601 |  | You have %(owned)s of the %(qty)s you need. | দরকার %(qty)sটি, আপনার আছে %(owned)sটি। | |
| 602 |  | Buy it before next season. | পরের মৌসুমের আগে কিনে নিন। | |
| 603 |  | Worth a look: at %(tier)s prices it costs about ৳%(cpw)s per wear, because it lasts longer. | একবার দেখে নিন: %(tier)s দামে এটি বেশি দিন টেকে, তাই প্রতিবার পরতে খরচ প্রায় ৳%(cpw)s। | |
| 604 |  | ✦ Needs Planner | ✦ প্রয়োজনের তালিকা | |
| 605 |  | Buy less, <em>buy right</em> | কম কিনুন, <em>ঠিকটা কিনুন</em> | |
| 606 |  | Tell us what you already own. We suggest the next things worth buying this season, with a fair price range for your budget and the cost per wear. | আপনার কী কী আছে জানান। এই মৌসুমে এর পরে কোনটা কেনা সবচেয়ে কাজের, তা আমরা বলব: আপনার বাজেটে ন্যায্য দামের সীমা আর প্রতিবার পরার খরচসহ। | |
| 607 |  | Season | মৌসুম | |
| 608 |  | now | এখন | |
| 609 |  | %(season)s: %(months)s in Dhaka. | %(season)s: ঢাকায় %(months)s। | |
| 610 |  | Next to buy | এর পরে কিনুন | |
| 611 |  | Search: | খুঁজুন: | |
| 612 |  | These are search links, not products we picked: we don't sell anything, and shop prices change. For budget buys, New Market and Bangabazar are worth a visit in person too. | এগুলো খোঁজার লিংক, আমাদের বাছাই করা পণ্য নয়: আমরা কিছু বিক্রি করি না, আর দোকানের দাম বদলায়। কম বাজেটে কিনতে নিউ মার্কেট আর বঙ্গবাজারেও একবার ঘুরে আসতে পারেন। | |
| 613 |  | You have everything on the list for this season and the next. Nothing new to buy. | এই মৌসুম আর পরের মৌসুমের তালিকার সবকিছুই আপনার আছে। নতুন কিছু কেনার দরকার নেই। | |
| 614 |  | What you own | আপনার যা আছে | |
| 615 |  | Some counts weren't saved. Use whole numbers from 0 to 20. | কিছু সংখ্যা সেভ হয়নি। ০ থেকে ২০-এর মধ্যে পূর্ণ সংখ্যা দিন। | |
| 616 |  | Item | আইটেম | |
| 617 |  | You need | দরকার | |
| 618 |  | You have | আছে | |
| 619 |  | Save and update my list | সেভ করে তালিকা হালনাগাদ করুন | |
| 620 |  | My style profile | আমার স্টাইল প্রোফাইল | |
| 621 |  | A double-breasted jacket has a peak lapel (or a shawl collar for a groom's reception). Choose peak. | ডাবল-ব্রেস্টেড জ্যাকেটে পিক ল্যাপেল হয় (বরের রিসেপশনে শাল কলারও চলে)। পিক বেছে নিন। | |
| 622 |  | Unit for lengths | মাপের একক | |
| 623 |  | Cloth | কাপড় | |
| 624 |  | Cut | কাট | |
| 625 |  | Front | সামনের অংশ | |
| 626 |  | Buttons | বোতাম | |
| 627 |  | Lapel | ল্যাপেল | |
| 628 |  | Lapel width | ল্যাপেলের চওড়া | |
| 629 |  | Back vents | পেছনের ভেন্ট | |
| 630 |  | Trouser length (break) | প্যান্টের লম্বা (ব্রেক) | |
| 631 |  | Pieces | পিস | |
| 632 |  | black | কালো | |
| 633 |  | burgundy | মেরুন | |
| 634 |  | tan | হালকা বাদামি | |
| 635 |  | oxford | অক্সফোর্ড | |
| 636 |  | derby | ডার্বি | |
| 637 |  | monk strap | মংক স্ট্র্যাপ | |
| 638 |  | loafer | লোফার | |
| 639 |  | You | আপনি | |
| 640 |  | Fine | চলবে | |
| 641 |  | Less flattering for your skin tone | আপনার গায়ের রঙে কম মানায় | |
| 642 |  | Tailor sheet | দর্জির শিট | |
| 643 |  | Tailor: please re-measure. These are home measurements. | দর্জি ভাই: দয়া করে আবার মাপ নিন। এগুলো বাসায় নেওয়া মাপ। | |
| 644 |  | Shoes and belt (belt colour = shoe colour) | জুতা ও বেল্ট (বেল্টের রং = জুতার রং) | |
| 645 |  | Cloth to buy (150 cm wide) | কত কাপড় কিনবেন (১৫০ সেমি বহর) | |
| 646 |  | Blank lines: please measure at the shop. | খালি ঘর: দোকানে মাপ নিন। | |
| 647 |  | Colours that suit your skin tone: %(best)s. Less flattering: %(avoid)s | আপনার গায়ের রঙে মানায়: %(best)s। কম মানায়: %(avoid)s | |
| 648 |  | A shawl collar is for a groom's reception or an evening event only. | শাল কলার শুধু বরের রিসেপশন বা সন্ধ্যার অনুষ্ঠানের জন্য। | |
| 649 |  | Design your <em>suit</em> | আপনার <em>স্যুট</em> ডিজাইন করুন | |
| 650 |  | Suit Studio is cut for a men's suit for now. Guidance for women's blazers and trouser suits is coming. | স্যুট স্টুডিও আপাতত ছেলেদের স্যুটের জন্য। মেয়েদের ব্লেজার ও ট্রাউজার স্যুটের পরামর্শ আসছে। | |
| 651 |  | Tip: <a href="%(profile_url)s">build your style profile</a> and we will suggest a cut for your shape and colours for your skin tone. | টিপস: <a href="%(profile_url)s">আপনার স্টাইল প্রোফাইল বানান</a>, আমরা আপনার গড়ন অনুযায়ী কাট আর গায়ের রং অনুযায়ী রং সাজেস্ট করব। | |
| 652 |  | Suggest a suit for | কোন উপলক্ষের স্যুট | |
| 653 |  | Suggest | সাজেস্ট করুন | |
| 654 |  | Why we suggest this | কেন এটা সাজেস্ট করছি | |
| 655 |  | Picture of your suit | আপনার স্যুটের ছবি | |
| 656 |  | Back of the jacket | জ্যাকেটের পেছন | |
| 657 |  | Worth a second thought | আরেকবার ভেবে দেখুন | |
| 658 |  | Best for: | যাদের জন্য ভালো: | |
| 659 |  | less flattering | কম মানায় | |
| 660 |  | Cloth prices are rough estimates. Check a few shops (Islampur, New Market, Elephant Road) before you buy. | কাপড়ের দাম আনুমানিক। কেনার আগে কয়েকটা দোকানে (ইসলামপুর, নিউ মার্কেট, এলিফ্যান্ট রোড) দাম দেখে নিন। | |
| 661 |  | Measure over a thin shirt with a helper. Leave anything blank: the tailor measures again anyway. | পাতলা শার্টের ওপর কারও সাহায্যে মাপ নিন। যেকোনো ঘর খালি রাখতে পারেন: দর্জি এমনিতেই আবার মাপ নেবেন। | |
| 662 |  | Save and see the tailor sheet | সেভ করে দর্জির শিট দেখুন | |
| 663 |  | Print | প্রিন্ট | |
| 664 |  | Change the design | ডিজাইন বদলান | |
| 665 |  | ✦ Suit Studio | ✦ স্যুট স্টুডিও | |
| 666 |  | Cloth colour | কাপড়ের রং | |
| 667 |  | What is it for? | কিসের জন্য? | |
| 668 |  | No particular occasion | নির্দিষ্ট কোনো উপলক্ষ নেই | |
| 669 |  | Your measurements (optional) | আপনার মাপ (ঐচ্ছিক) | |
| 670 |  | dark brown | গাঢ় বাদামি | |
| 671 |  | Waistcoat | ওয়েস্টকোট | |
| 672 |  | Suits your skin tone | আপনার গায়ের রঙে মানায় | |
| 673 |  | suits you | মানায় | |
| 674 |  | Back | পেছন | |
| 675 |  | Pockets | পকেট | |
| 676 |  | Trouser rise | প্যান্টের রাইজ | |
| 677 |  | Style | স্টাইল | |
| 678 |  | Measurements | মাপ | |
| 679 |  | Start from our suggestion, change anything you like and watch the picture change. Then print a sheet for your tailor. | আমাদের সাজেশন থেকে শুরু করুন, যা খুশি বদলান আর ছবিতে দেখুন। তারপর দর্জির জন্য একটা শিট প্রিন্ট করুন। | |
| 680 |  | No suit design yet. | এখনও কোনো স্যুট ডিজাইন নেই। | |
| 681 |  | ৳%(low)s to ৳%(high)s a metre | প্রতি মিটার ৳%(low)s থেকে ৳%(high)s | |
| 682 |  | kg | কেজি | |
| 683 |  | A double-breasted jacket has a peak lapel, so the lapel is now peak. | ডাবল-ব্রেস্টেড জ্যাকেটে পিক ল্যাপেল হয়, তাই ল্যাপেল এখন পিক। | |
| 684 |  | Good: | ভালো দিক: | |
| 685 |  | Watch out: | খেয়াল রাখুন: | |
| 686 |  | %(metres)s m · %(yards)s yd | %(metres)s মিটার · %(yards)s গজ | |
| 687 |  | about ৳%(low)s to ৳%(high)s | আনুমানিক ৳%(low)s থেকে ৳%(high)s | |
| 688 |  | cm | সেমি | |
| 689 |  | inch | ইঞ্চি | |
| 690 |  | navy | নেভি | |
| 691 |  | white | সাদা | |
| 692 |  | grey | ধূসর | |
| 693 |  | beige | বেইজ | |
| 694 |  | gold | সোনালি | |
| 695 |  | silver | রুপালি | |
| 696 |  | nude | ন্যুড | |
| 697 |  | Casual | ক্যাজুয়াল | |
| 698 |  | All | সব | |
| 699 |  | The right <em>shoes</em> for every outfit | প্রতিটি পোশাকের জন্য ঠিক <em>জুতা</em> | |
| 700 |  | Show | দেখান | |
| 701 |  | Update | হালনাগাদ করুন | |
| 702 |  | Buy these first (%(budget)s) | আগে এগুলো কিনুন (%(budget)s) | |
| 703 |  | What to wear with what | কীসের সাথে কী পরবেন | |
| 704 |  | not for rain days | বৃষ্টির দিনের জন্য নয় | |
| 705 |  | Avoid: | এড়িয়ে চলুন: | |
| 706 |  | Nothing to show for these choices. | এই পছন্দগুলোর জন্য দেখানোর কিছু নেই। | |
| 707 |  | Good habits | ভালো অভ্যাস | |
| 708 |  | brown | বাদামি | |
| 709 |  | Formal | ফরমাল | |
| 710 |  | ✦ Shoes guide | ✦ জুতার গাইড | |
| 711 |  | Which shoes go with what, formal and casual, with a fair price range for your budget. | কোন জুতা কিসের সাথে মানায়, ফরমাল আর ক্যাজুয়াল, আপনার বাজেটে ন্যায্য দামের সীমাসহ। | |
| 712 |  | Tip: <a href="%(profile_url)s">build your style profile</a> and we will use your clothes, budget and skin tone. | টিপস: <a href="%(profile_url)s">আপনার স্টাইল প্রোফাইল বানান</a>, আমরা আপনার পোশাক, বাজেট আর গায়ের রং কাজে লাগাব। | |
| 713 |  | Clothes | পোশাক | |
| 714 |  | Colours: | রং: | |
| 715 |  | Choose one of: %(choices)s. | এগুলোর একটি বেছে নিন: %(choices)s। | |
| 716 |  | Save my style profile, including my measurements, to my account. I can delete it at any time from my style profile page. | আমার মাপসহ স্টাইল প্রোফাইল আমার অ্যাকাউন্টে সেভ করুন। স্টাইল প্রোফাইলের পাতা থেকে আমি যেকোনো সময় এটি মুছে ফেলতে পারি। | |
| 717 |  | Your style profile and suit design have been deleted. | আপনার স্টাইল প্রোফাইল আর স্যুটের ডিজাইন মুছে ফেলা হয়েছে। | |
| 718 |  | There was no fashion data to delete. | মুছে ফেলার মতো কোনো ফ্যাশন তথ্য ছিল না। | |
| 719 |  | Your saved data has been deleted. | আপনার সেভ করা তথ্য মুছে ফেলা হয়েছে। | |
| 720 |  | There was no saved data to delete. | মুছে ফেলার মতো কোনো সেভ করা তথ্য ছিল না। | |
| 721 |  | Delete your saved skin answers, results and routine progress, and your style profile and suit design. Your account stays; you can take the analysis again any time. Answers given while logged out that were not added to your account are deleted automatically after 90 days. | আপনার সেভ করা ত্বকের উত্তর, ফলাফল আর রুটিনের অগ্রগতি, সাথে স্টাইল প্রোফাইল আর স্যুটের ডিজাইন মুছে ফেলুন। আপনার অ্যাকাউন্ট থাকবে; যেকোনো সময় আবার বিশ্লেষণ করতে পারবেন। লগ-আউট অবস্থায় দেওয়া যে উত্তর আপনার অ্যাকাউন্টে যোগ হয়নি, তা ৯০ দিন পর নিজে থেকেই মুছে যায়। | |
| 722 |  | Delete your style profile, measurements and suit design? This cannot be undone. | আপনার স্টাইল প্রোফাইল, মাপ আর স্যুটের ডিজাইন মুছে ফেলবেন? এটি আর ফেরানো যাবে না। | |
| 723 |  | Delete my fashion data | আমার ফ্যাশন তথ্য মুছুন | |
| 724 |  | Date | তারিখ | |
| 725 |  | Start time (Bangladesh) | শুরুর সময় (বাংলাদেশ) | |
| 726 |  | Length | সময়ের দৈর্ঘ্য | |
| 727 |  | %(m)s minutes | %(m)s মিনিট | |
| 728 |  | Choose a length of %(choices)s minutes. | %(choices)s মিনিটের মধ্যে একটি দৈর্ঘ্য বেছে নিন। | |
| 729 |  | That time has already passed. | এই সময়টি পার হয়ে গেছে। | |
| 730 |  | Open slots at most %(days)s days ahead. | সর্বোচ্চ %(days)s দিন আগে পর্যন্ত সময় খুলতে পারবেন। | |
| 731 |  | That time overlaps one of your other slots. | এই সময়টি আপনার অন্য একটি সময়ের সাথে মিলে যাচ্ছে। | |
| 732 |  | You already have the most open slots allowed (%(n)s). | আপনার খোলা সময়ের সংখ্যা সর্বোচ্চ সীমায় পৌঁছে গেছে (%(n)s)। | |
| 733 |  | Bangla | বাংলা | |
| 734 |  | English | ইংরেজি | |
| 735 |  | Slot added: %(when)s. | সময় যোগ হয়েছে: %(when)s। | |
| 736 |  | Slot removed. | সময়টি সরানো হয়েছে। | |
| 737 |  | That slot can't be removed. | এই সময়টি সরানো যাবে না। | |
| 738 |  | You are a doctor on Fashion AI | আপনি Fashion AI-তে একজন ডাক্তার | |
| 739 |  | Manage your times, bookings and patients. | আপনার সময়, বুকিং আর রোগীদের দেখুন ও সামলান। | |
| 740 |  | Open doctor dashboard | ডাক্তারের ড্যাশবোর্ড খুলুন | |
| 741 |  | Doctor dashboard | ডাক্তারের ড্যাশবোর্ড | |
| 742 |  | ✦ Doctor dashboard | ✦ ডাক্তারের ড্যাশবোর্ড | |
| 743 |  | BMDC %(number)s · fee ৳%(fee)s | বিএমডিসি %(number)s · ফি ৳%(fee)s | |
| 744 |  | Waiting for verification | যাচাইয়ের অপেক্ষায় | |
| 745 |  | We check every BMDC registration by hand before patients can see you. You can add times now; they appear once you are verified. | রোগীরা আপনাকে দেখার আগে আমরা প্রতিটি বিএমডিসি রেজিস্ট্রেশন হাতে যাচাই করি। আপনি এখনই সময় যোগ করতে পারেন; যাচাই হলে সেগুলো দেখা যাবে। | |
| 746 |  | Add a time | একটি সময় যোগ করুন | |
| 747 |  | Add time | সময় যোগ করুন | |
| 748 |  | Your upcoming times | আপনার আসন্ন সময়গুলো | |
| 749 |  | %(m)s min | %(m)s মিনিট | |
| 750 |  | Remove | সরান | |
| 751 |  | No upcoming times. Add one so patients can book you. | কোনো আসন্ন সময় নেই। রোগীরা যেন বুক করতে পারেন, একটি সময় যোগ করুন। | |
| 752 |  | ✦ Doctor | ✦ ডাক্তার | |
| 753 |  | Video consultation · fee ৳%(fee)s | ভিডিও পরামর্শ · ফি ৳%(fee)s | |
| 754 |  | Registration checked with the Bangladesh Medical & Dental Council (BMDC). | বাংলাদেশ মেডিকেল অ্যান্ড ডেন্টাল কাউন্সিলে (বিএমডিসি) রেজিস্ট্রেশন যাচাই করা হয়েছে। | |
| 755 |  | Open times (Bangladesh time) | খালি সময় (বাংলাদেশ সময়) | |
| 756 |  | No open times right now. Please check again later. | এখন কোনো খালি সময় নেই। পরে আবার দেখুন। | |
| 757 |  | Talk to a dermatologist | চর্মরোগ বিশেষজ্ঞের সাথে কথা বলুন | |
| 758 |  | Talk to a <em>dermatologist</em> | <em>চর্মরোগ বিশেষজ্ঞের</em> সাথে কথা বলুন | |
| 759 |  | Book a paid video consultation with a dermatologist registered with the BMDC. You can share your skin result so the doctor sees it before the call. | বিএমডিসি-নিবন্ধিত চর্মরোগ বিশেষজ্ঞের সাথে পেইড ভিডিও পরামর্শ বুক করুন। কলের আগে ডাক্তার যেন দেখতে পান, আপনি আপনার ত্বকের ফলাফল শেয়ার করতে পারেন। | |
| 760 |  | Fee ৳%(fee)s | ফি ৳%(fee)s | |
| 761 |  | See times | সময় দেখুন | |
| 762 |  | No doctors are available yet | এখনো কোনো ডাক্তার পাওয়া যাচ্ছে না | |
| 763 |  | We are adding dermatologists now. Please check again soon. If your skin is getting worse quickly, is very painful, or you have a fever, see a doctor in person today. | আমরা এখন চর্মরোগ বিশেষজ্ঞ যোগ করছি। শিগগিরই আবার দেখুন। যদি ত্বক দ্রুত খারাপ হয়, খুব ব্যথা করে, বা জ্বর থাকে, আজই সরাসরি একজন ডাক্তার দেখান। | |
| 764 |  | What would you like help with? (optional) | কী বিষয়ে সাহায্য চান? (ঐচ্ছিক) | |
| 765 |  | Share my latest skin result and routine with the doctor | আমার সর্বশেষ ত্বকের ফলাফল আর রুটিন ডাক্তারের সাথে শেয়ার করুন | |
| 766 |  | Photos of the area (optional, up to 3) | জায়গাটির ছবি (ঐচ্ছিক, সর্বোচ্চ ৩টি) | |
| 767 |  | I agree that this doctor can see what I share here (my note, and my skin result and photos if I add them), and that it is kept with my account until I delete it. | আমি রাজি যে এখানে যা শেয়ার করছি (আমার লেখা, আর যোগ করলে আমার ত্বকের ফলাফল ও ছবি) এই ডাক্তার দেখতে পারবেন, এবং আমি মুছে না ফেলা পর্যন্ত এগুলো আমার অ্যাকাউন্টে থাকবে। | |
| 768 |  | New time | নতুন সময় | |
| 769 |  | Please agree to share these details with the doctor. | এই তথ্য ডাক্তারের সাথে শেয়ার করতে সম্মতি দিন। | |
| 770 |  | Sorry, that time was just booked. Please choose another. | দুঃখিত, এই সময়টি এইমাত্র বুক হয়ে গেছে। অন্য একটি সময় বেছে নিন। | |
| 771 |  | That time starts too soon to book. Please choose a later time. | এই সময়টি বুক করার জন্য খুব কাছে। পরের কোনো সময় বেছে নিন। | |
| 772 |  | You already have %(n)s open bookings. Finish or cancel one first. | আপনার ইতিমধ্যে %(n)sটি চালু বুকিং আছে। আগে একটি শেষ বা বাতিল করুন। | |
| 773 |  | Photos must be JPEG, PNG or WebP images. | ছবি অবশ্যই JPEG, PNG বা WebP হতে হবে। | |
| 774 |  | Each photo must be under %(mb)s MB. | প্রতিটি ছবি %(mb)s MB-এর কম হতে হবে। | |
| 775 |  | You can attach at most %(n)s photos. | সর্বোচ্চ %(n)sটি ছবি যোগ করতে পারবেন। | |
| 776 |  | This booking can't be changed now. | এই বুকিং এখন বদলানো যাবে না। | |
| 777 |  | Please keep the note under %(n)s characters. | লেখাটি %(n)s অক্ষরের মধ্যে রাখুন। | |
| 778 |  | Waiting for payment | পেমেন্টের অপেক্ষায় | |
| 779 |  | Payment sent, waiting for confirmation | পেমেন্ট পাঠানো হয়েছে, নিশ্চিতকরণের অপেক্ষায় | |
| 780 |  | Confirmed | নিশ্চিত | |
| 781 |  | Completed | সম্পন্ন | |
| 782 |  | Cancelled | বাতিল | |
| 783 |  | Booked. Next: pay the fee so we can confirm it. | বুক হয়েছে। এবার ফি পরিশোধ করুন, যেন আমরা নিশ্চিত করতে পারি। | |
| 784 |  | Your booking is cancelled. | আপনার বুকিং বাতিল হয়েছে। | |
| 785 |  | Your booking is moved. | আপনার বুকিংয়ের সময় বদলানো হয়েছে। | |
| 786 |  | The booking is cancelled and the patient has been told. | বুকিং বাতিল হয়েছে এবং রোগীকে জানানো হয়েছে। | |
| 787 |  | Book a consultation | পরামর্শ বুক করুন | |
| 788 |  | ✦ Book a consultation | ✦ পরামর্শ বুক করুন | |
| 789 |  | fee ৳%(fee)s | ফি ৳%(fee)s | |
| 790 |  | You have no saved skin result to share. You can <a href="%(skin_url)s">analyse your skin</a> first, or book without it. | শেয়ার করার মতো কোনো সেভ করা ত্বকের ফলাফল নেই। আগে <a href="%(skin_url)s">ত্বক বিশ্লেষণ</a> করতে পারেন, অথবা এটি ছাড়াই বুক করুন। | |
| 791 |  | Photos are only seen by you and this doctor. We remove hidden photo data such as location. | ছবিগুলো শুধু আপনি আর এই ডাক্তার দেখতে পাবেন। লোকেশনের মতো লুকানো তথ্য আমরা মুছে ফেলি। | |
| 792 |  | This is a video consultation, not emergency care. If your skin is getting worse very quickly, is very painful, or you have a fever, see a doctor in person today. | এটি ভিডিও পরামর্শ, জরুরি চিকিৎসা নয়। যদি ত্বক খুব দ্রুত খারাপ হয়, খুব ব্যথা করে, বা জ্বর থাকে, আজই সরাসরি একজন ডাক্তার দেখান। | |
| 793 |  | Book this time | এই সময়টি বুক করুন | |
| 794 |  | Your consultation | আপনার পরামর্শ | |
| 795 |  | ✦ Your consultation | ✦ আপনার পরামর্শ | |
| 796 |  | Status | অবস্থা | |
| 797 |  | What you shared | আপনি যা শেয়ার করেছেন | |
| 798 |  | Your skin result and routine are shared with the doctor. | আপনার ত্বকের ফলাফল আর রুটিন ডাক্তারের সাথে শেয়ার করা হয়েছে। | |
| 799 |  | Your skin result is not shared. | আপনার ত্বকের ফলাফল শেয়ার করা হয়নি। | |
| 800 |  | Photo %(n)s | ছবি %(n)s | |
| 801 |  | Change time | সময় বদলান | |
| 802 |  | Cancel booking | বুকিং বাতিল করুন | |
| 803 |  | All my consultations | আমার সব পরামর্শ | |
| 804 |  | Refunds for cancelled paid bookings are handled by our team by hand. Reply to your booking email if you need one. | পরিশোধিত বুকিং বাতিল হলে টাকা ফেরত আমাদের টিম হাতে দেখে। দরকার হলে বুকিংয়ের ইমেইলের উত্তর দিন। | |
| 805 |  | Bookings | বুকিং | |
| 806 |  | No bookings yet. | এখনো কোনো বুকিং নেই। | |
| 807 |  | For a Jitsi call, join first and sign in (Jitsi asks the first person in a room to sign in); the patient then joins as a guest. | Jitsi কলে আগে ঢুকে সাইন ইন করুন (রুমে প্রথম যিনি ঢোকেন, Jitsi তাঁকে সাইন ইন করতে বলে); তারপর রোগী অতিথি হিসেবে যোগ দেবেন। | |
| 808 |  | Book | বুক করুন | |
| 809 |  | Consultation | পরামর্শ | |
| 810 |  | Consultation with %(name)s | %(name)s-এর সাথে পরামর্শ | |
| 811 |  | You will see the patient's note, skin result and photos once the booking is confirmed. | বুকিং নিশ্চিত হলে রোগীর লেখা, ত্বকের ফলাফল আর ছবি দেখতে পাবেন। | |
| 812 |  | What the patient shared | রোগী যা শেয়ার করেছেন | |
| 813 |  | No note. | কোনো লেখা নেই। | |
| 814 |  | Skin result at booking time | বুকিংয়ের সময়ের ত্বকের ফলাফল | |
| 815 |  | Skin type: %(t)s · concerns: %(c)s | ত্বকের ধরন: %(t)s · সমস্যা: %(c)s | |
| 816 |  | Red flag in the patient's answers | রোগীর উত্তরে সতর্কসংকেত আছে | |
| 817 |  | Pregnant or may be pregnant | গর্ভবতী বা গর্ভবতী হতে পারেন | |
| 818 |  | The patient did not share a skin result. | রোগী ত্বকের ফলাফল শেয়ার করেননি। | |
| 819 |  | Cancel this booking | এই বুকিং বাতিল করুন | |
| 820 |  | Back to dashboard | ড্যাশবোর্ডে ফিরে যান | |
| 821 |  | We have your booking with %(doctor_name)s on %(when)s (Bangladesh time, %(minutes)s minutes). The fee is ৳%(fee)s. | %(when)s-এ (বাংলাদেশ সময়, %(minutes)s মিনিট) %(doctor_name)s-এর সাথে আপনার বুকিং আমরা পেয়েছি। ফি ৳%(fee)s। | |
| 822 |  | Next: pay the fee and send us the transaction ID from your booking page. We confirm the booking once we have checked the payment. | এবার ফি পরিশোধ করে বুকিং পেজ থেকে ট্রানজ্যাকশন আইডি পাঠান। পেমেন্ট যাচাই করার পর আমরা বুকিং নিশ্চিত করব। | |
| 823 |  | Booking received: %(doctor_name)s | বুকিং পাওয়া গেছে: %(doctor_name)s | |
| 824 |  | The consultation with %(doctor_name)s on %(when)s (Bangladesh time) is cancelled. | %(when)s-এ (বাংলাদেশ সময়) %(doctor_name)s-এর সাথে পরামর্শটি বাতিল হয়েছে। | |
| 825 |  | If you already paid, reply to this email and our team will arrange the refund. | যদি ইতিমধ্যে টাকা দিয়ে থাকেন, এই ইমেইলের উত্তর দিন; আমাদের টিম টাকা ফেরতের ব্যবস্থা করবে। | |
| 826 |  | Booking cancelled: %(doctor_name)s | বুকিং বাতিল: %(doctor_name)s | |
| 827 |  | This is a reminder of the video consultation with %(doctor_name)s on %(when)s (Bangladesh time, %(minutes)s minutes). | মনে করিয়ে দিচ্ছি: %(when)s-এ (বাংলাদেশ সময়, %(minutes)s মিনিট) %(doctor_name)s-এর সাথে ভিডিও পরামর্শ আছে। | |
| 828 |  | The call link is on the booking page. | কলের লিংক বুকিং পেজে আছে। | |
| 829 |  | Reminder: consultation on %(when)s | মনে করিয়ে দেওয়া: %(when)s-এ পরামর্শ | |
| 830 |  | The consultation with %(doctor_name)s is now on %(when)s (Bangladesh time, %(minutes)s minutes). | %(doctor_name)s-এর সাথে পরামর্শটি এখন %(when)s-এ (বাংলাদেশ সময়, %(minutes)s মিনিট)। | |
| 831 |  | New time for your consultation: %(doctor_name)s | আপনার পরামর্শের নতুন সময়: %(doctor_name)s | |
| 832 |  | My consultations | আমার পরামর্শ | |
| 833 |  | You have no consultations yet. | এখনো কোনো পরামর্শ নেই। | |
| 834 |  | Find a dermatologist | চর্মরোগ বিশেষজ্ঞ খুঁজুন | |
| 835 |  | ✦ Change time | ✦ সময় বদলান | |
| 836 |  | Now: %(when)s | এখন: %(when)s | |
| 837 |  | Move my booking | আমার বুকিং সরান | |
| 838 |  | This doctor has no other open times right now. | এই ডাক্তারের এখন আর কোনো খালি সময় নেই। | |
| 839 |  | Photo uploads are not available yet. Please book without photos. | ছবি আপলোড এখনো চালু হয়নি। ছবি ছাড়া বুক করুন। | |
| 840 |  | bKash transaction ID (TrxID) | বিকাশ ট্রানজ্যাকশন আইডি (TrxID) | |
| 841 |  | Enter the 10-character transaction ID (TrxID) from your bKash message. | বিকাশের মেসেজে থাকা ১০ অক্ষরের ট্রানজ্যাকশন আইডি (TrxID) লিখুন। | |
| 842 |  | That transaction ID is already used for another booking. Please check it. | এই ট্রানজ্যাকশন আইডি আরেকটি বুকিংয়ে ব্যবহার হয়েছে। দয়া করে মিলিয়ে দেখুন। | |
| 843 |  | Thank you. We will check the payment and confirm your booking. | ধন্যবাদ। আমরা পেমেন্ট যাচাই করে আপনার বুকিং নিশ্চিত করব। | |
| 844 |  | Open bKash and use <strong>Send Money</strong> to send <strong>৳%(fee)s</strong> to <strong>%(number)s</strong>. | বিকাশ খুলে <strong>সেন্ড মানি</strong> দিয়ে <strong>%(number)s</strong> নম্বরে <strong>৳%(fee)s</strong> পাঠান। | |
| 845 |  | Copy the transaction ID (TrxID) from the bKash message. | বিকাশের মেসেজ থেকে ট্রানজ্যাকশন আইডি (TrxID) কপি করুন। | |
| 846 |  | Enter it below by %(by)s. Unpaid bookings are released after that. | %(by)s-এর মধ্যে নিচে লিখুন। এরপর অপরিশোধিত বুকিং ছেড়ে দেওয়া হয়। | |
| 847 |  | Payment details will be sent to you by email shortly. | পেমেন্টের বিস্তারিত শিগগিরই ইমেইলে পাঠানো হবে। | |
| 848 |  | We are checking your payment (TrxID %(txid)s). You will get an email when the booking is confirmed. | আমরা আপনার পেমেন্ট যাচাই করছি (TrxID %(txid)s)। বুকিং নিশ্চিত হলে ইমেইল পাবেন। | |
| 849 |  | Paid by bKash (TrxID %(txid)s). | বিকাশে পরিশোধিত (TrxID %(txid)s)। | |
| 850 |  | Correct the transaction ID | ট্রানজ্যাকশন আইডি সংশোধন করুন | |
| 851 |  | Send transaction ID | ট্রানজ্যাকশন আইডি পাঠান | |
| 852 |  | Next: send ৳%(fee)s by bKash "Send Money" to %(bkash_number)s, then enter the transaction ID (TrxID) on your booking page within 24 hours. We confirm the booking once we have checked the payment. | এবার বিকাশের "সেন্ড মানি" দিয়ে %(bkash_number)s নম্বরে ৳%(fee)s পাঠান, তারপর ২৪ ঘণ্টার মধ্যে বুকিং পেজে ট্রানজ্যাকশন আইডি (TrxID) লিখুন। পেমেন্ট যাচাই করার পর আমরা বুকিং নিশ্চিত করব। | |
| 853 |  | The payment is checked and the video consultation with %(doctor_name)s on %(when)s (Bangladesh time, %(minutes)s minutes) is confirmed. | পেমেন্ট যাচাই হয়েছে এবং %(when)s-এ (বাংলাদেশ সময়, %(minutes)s মিনিট) %(doctor_name)s-এর সাথে ভিডিও পরামর্শ নিশ্চিত হয়েছে। | |
| 854 |  | Confirmed: consultation on %(when)s | নিশ্চিত: %(when)s-এ পরামর্শ | |
| 855 |  | We didn't receive the payment for the consultation with %(doctor_name)s on %(when)s, so the time has been released for other patients. You can book again at any time. | %(when)s-এ %(doctor_name)s-এর সাথে পরামর্শের পেমেন্ট আমরা পাইনি, তাই সময়টি অন্য রোগীদের জন্য ছেড়ে দেওয়া হয়েছে। যেকোনো সময় আবার বুক করতে পারেন। | |
| 856 |  | Booking released: %(doctor_name)s | বুকিং ছেড়ে দেওয়া হয়েছে: %(doctor_name)s | |
| 857 |  | We couldn't find a bKash payment with the transaction ID you entered for the consultation with %(doctor_name)s on %(when)s. Please check the ID in your bKash message and enter it again on your booking page. | %(when)s-এ %(doctor_name)s-এর সাথে পরামর্শের জন্য আপনার দেওয়া ট্রানজ্যাকশন আইডিতে কোনো বিকাশ পেমেন্ট আমরা পাইনি। বিকাশের মেসেজে আইডিটি মিলিয়ে বুকিং পেজে আবার লিখুন। | |
| 858 |  | We couldn't find your payment: %(doctor_name)s | আপনার পেমেন্ট পাওয়া যায়নি: %(doctor_name)s | |
| 859 |  | You can't book your own time. | নিজের সময় নিজে বুক করা যায় না। | |
| 860 |  | Too many tries. Please reply to your booking email and our team will help. | অনেকবার চেষ্টা করা হয়েছে। বুকিংয়ের ইমেইলের উত্তর দিন, আমাদের টিম সাহায্য করবে। | |
| 861 |  | The call link will be on the booking page before the consultation. | পরামর্শের আগে কলের লিংক বুকিং পেজে থাকবে। | |
| 862 |  | Video call link (https) | ভিডিও কলের লিংক (https) | |
| 863 |  | Notes | নোট | |
| 864 |  | Recommendations for the patient | রোগীর জন্য পরামর্শ | |
| 865 |  | Follow-up date (optional) | ফলো-আপের তারিখ (ঐচ্ছিক) | |
| 866 |  | Enter an https link to the video call (for example Google Meet). | ভিডিও কলের একটি https লিংক দিন (যেমন Google Meet)। | |
| 867 |  | Write at most 5000 characters in each box. | প্রতিটি ঘরে সর্বোচ্চ ৫০০০ অক্ষর লিখুন। | |
| 868 |  | Write the notes or the recommendations. | নোট বা পরামর্শ লিখুন। | |
| 869 |  | Choose a follow-up date in the next 6 months. | আগামী ৬ মাসের মধ্যে একটি ফলো-আপের তারিখ বেছে নিন। | |
| 870 |  | This can't be done for this booking now. | এই বুকিংয়ের জন্য এখন এটি করা যাবে না। | |
| 871 |  | The call link is saved. | কলের লিংক সেভ হয়েছে। | |
| 872 |  | Your notes are saved and the patient can read them. | আপনার নোট সেভ হয়েছে, রোগী এখন পড়তে পারবেন। | |
| 873 |  | Recommendations | পরামর্শ | |
| 874 |  | Follow-up suggested on %(d)s. We will email you a reminder. | %(d)s-এ ফলো-আপের পরামর্শ দেওয়া হয়েছে। আমরা আপনাকে ইমেইলে মনে করিয়ে দেব। | |
| 875 |  | Video call | ভিডিও কল | |
| 876 |  | Start the call | কল শুরু করুন | |
| 877 |  | Jitsi Meet asks the first person in the room to sign in (Google, GitHub or Facebook) to start it. Join a few minutes early, then let the patient in. | Jitsi Meet রুমে প্রথম যিনি ঢোকেন তাঁকে সাইন ইন করতে বলে (Google, GitHub বা Facebook)। কয়েক মিনিট আগে ঢুকুন, তারপর রোগীকে ঢুকতে দিন। | |
| 878 |  | Paste your own link (for example Google Meet) or leave it empty for a new Jitsi Meet room. The patient is emailed the link. | নিজের লিংক দিন (যেমন Google Meet), অথবা নতুন Jitsi Meet রুমের জন্য খালি রাখুন। রোগীকে লিংকটি ইমেইলে পাঠানো হবে। | |
| 879 |  | Save the call link | কলের লিংক সেভ করুন | |
| 880 |  | Notes and recommendations | নোট ও পরামর্শ | |
| 881 |  | The patient can read these on their profile. Do not write prescriptions here. | রোগী এগুলো তাঁর প্রোফাইলে পড়তে পারবেন। এখানে প্রেসক্রিপশন লিখবেন না। | |
| 882 |  | Save notes | নোট সেভ করুন | |
| 883 |  | You can write notes from 15 minutes before the consultation. | পরামর্শের ১৫ মিনিট আগে থেকে নোট লিখতে পারবেন। | |
| 884 |  | Open the link at the booked time. The doctor joins first and lets you in. | বুক করা সময়ে লিংকটি খুলুন। ডাক্তার আগে ঢুকে আপনাকে ঢুকতে দেবেন। | |
| 885 |  | Join the video call | ভিডিও কলে যোগ দিন | |
| 886 |  | Your doctor's notes | আপনার ডাক্তারের নোট | |
| 887 |  | Your doctors' notes | আপনার ডাক্তারদের নোট | |
| 888 |  | Video call link (open it at the booked time): | ভিডিও কলের লিংক (বুক করা সময়ে খুলুন): | |
| 889 |  | %(doctor_name)s suggested a follow-up around now, after your consultation on %(when)s. You can read the notes again and book a follow-up from your booking page. | %(when)s-এর পরামর্শের পর %(doctor_name)s এই সময়ে ফলো-আপের পরামর্শ দিয়েছিলেন। বুকিং পেজ থেকে নোট আবার পড়তে এবং ফলো-আপ বুক করতে পারবেন। | |
| 890 |  | Time for your follow-up with %(doctor_name)s | %(doctor_name)s-এর সাথে ফলো-আপের সময় হয়েছে | |
| 891 |  | %(doctor_name)s has written notes and recommendations after your consultation on %(when)s. You can read them on your booking page. | %(when)s-এর পরামর্শের পর %(doctor_name)s নোট ও পরামর্শ লিখেছেন। বুকিং পেজে পড়তে পারবেন। | |
| 892 |  | A follow-up is suggested on %(follow_up_on)s. We will email you a reminder. | %(follow_up_on)s-এ ফলো-আপের পরামর্শ দেওয়া হয়েছে। আমরা ইমেইলে মনে করিয়ে দেব। | |
| 893 |  | Your notes from %(doctor_name)s | %(doctor_name)s-এর নোট | |
| 894 |  | The video call link for your consultation with %(doctor_name)s on %(when)s (Bangladesh time) is: | %(when)s-এ (বাংলাদেশ সময়) %(doctor_name)s-এর সাথে আপনার পরামর্শের ভিডিও কলের লিংক: | |
| 895 |  | It is also on your booking page. | এটি আপনার বুকিং পেজেও আছে। | |
| 896 |  | Video call link: %(doctor_name)s, %(when)s | ভিডিও কলের লিংক: %(doctor_name)s, %(when)s | |
| 897 |  | %(doctor_name)s has updated the notes and recommendations from your consultation on %(when)s. You can read them on your booking page. | %(when)s-এর পরামর্শের নোট ও পরামর্শ %(doctor_name)s হালনাগাদ করেছেন। বুকিং পেজে পড়তে পারবেন। | |
| 898 |  | Updated notes from %(doctor_name)s | %(doctor_name)s-এর হালনাগাদ নোট | |
| 899 |  | Something in your skin answers needs a doctor's eye. Your routine is kept to the gentle basics until then. | আপনার ত্বকের উত্তরে এমন কিছু আছে যা একজন ডাক্তারের দেখা দরকার। ততদিন আপনার রুটিন শুধু মৃদু বেসিক ধাপে রাখা হয়েছে। | |
| 900 |  | Not sure this fits your skin? | নিশ্চিত নন এটি আপনার ত্বকের সাথে মিলছে কিনা? | |
| 901 |  | Want a doctor to look at your skin and this routine? Book a video consultation with a verified dermatologist. | চান একজন ডাক্তার আপনার ত্বক আর এই রুটিন দেখুন? একজন যাচাই করা চর্মরোগ বিশেষজ্ঞের সাথে ভিডিও পরামর্শ বুক করুন। | |
| 902 |  | Morning | সকাল | |
| 903 |  | Night | রাত | |
| 904 |  | What to do | কী করবেন | |
| 905 |  | Change a step | একটি ধাপ বদলান | |
| 906 |  | Add a step | একটি ধাপ যোগ করুন | |
| 907 |  | Remove a step | একটি ধাপ বাদ দিন | |
| 908 |  | Back to the app's step | অ্যাপের ধাপে ফিরিয়ে দিন | |
| 909 |  | Step (for example Cleanser, Serum, Moisturizer, SPF) | ধাপ (যেমন ক্লিনজার, সিরাম, ময়েশ্চারাইজার, SPF) | |
| 910 |  | Product or instruction | পণ্য বা নির্দেশনা | |
| 911 |  | Note for the patient (optional) | রোগীর জন্য নোট (ঐচ্ছিক) | |
| 912 |  | I confirm this is safe in pregnancy | আমি নিশ্চিত করছি এটি গর্ভাবস্থায় নিরাপদ | |
| 913 |  | Choose morning or night. | সকাল বা রাত বেছে নিন। | |
| 914 |  | Choose what to do with the step. | ধাপটি নিয়ে কী করবেন বেছে নিন। | |
| 915 |  | Name the step (for example Cleanser or Serum), at most 40 characters. | ধাপের নাম লিখুন (যেমন ক্লিনজার বা সিরাম), সর্বোচ্চ ৪০ অক্ষর। | |
| 916 |  | Write the product or step, at most 300 characters. | পণ্য বা ধাপ লিখুন, সর্বোচ্চ ৩০০ অক্ষর। | |
| 917 |  | Keep the note to at most 300 characters. | নোট সর্বোচ্চ ৩০০ অক্ষরের মধ্যে রাখুন। | |
| 918 |  | The routine has no step of that type to change or remove. Use 'Add' instead. | রুটিনে এই ধরনের কোনো ধাপ নেই যা বদলানো বা বাদ দেওয়া যায়। বরং 'যোগ করুন' ব্যবহার করুন। | |
| 919 |  | You haven't changed that step. | আপনি এই ধাপটি বদলাননি। | |
| 920 |  | This patient is or may be pregnant: confirm that the product is safe in pregnancy. | এই রোগী গর্ভবতী বা হতে পারেন: পণ্যটি গর্ভাবস্থায় নিরাপদ কিনা নিশ্চিত করুন। | |
| 921 |  | The patient has no saved routine to change. | রোগীর বদলানোর মতো কোনো সেভ করা রুটিন নেই। | |
| 922 |  | You can change the routine only for a confirmed consultation where the patient shared their skin result, until 30 days after it. | শুধু নিশ্চিত হওয়া পরামর্শে, যেখানে রোগী ত্বকের ফলাফল শেয়ার করেছেন, পরামর্শের ৩০ দিন পর পর্যন্ত রুটিন বদলাতে পারবেন। | |
| 923 |  | The routine is changed and the patient has been told. | রুটিন বদলানো হয়েছে এবং রোগীকে জানানো হয়েছে। | |
| 924 |  | added | যোগ করা হয়েছে | |
| 925 |  | changed | বদলানো হয়েছে | |
| 926 |  | removed | বাদ দেওয়া হয়েছে | |
| 927 |  | back to the app's step | অ্যাপের ধাপে ফেরানো হয়েছে | |
| 928 |  | The patient's routine | রোগীর রুটিন | |
| 929 |  | Pregnant or may be pregnant: confirm each ingredient is safe in pregnancy. | গর্ভবতী বা হতে পারেন: প্রতিটি উপাদান গর্ভাবস্থায় নিরাপদ কিনা নিশ্চিত করুন। | |
| 930 |  | doctor's step: check | ডাক্তারের ধাপ: যাচাই করুন | |
| 931 |  | listed as pregnancy-safe | গর্ভাবস্থায় নিরাপদ হিসেবে তালিকাভুক্ত | |
| 932 |  | NOT listed as pregnancy-safe | গর্ভাবস্থায় নিরাপদ হিসেবে তালিকাভুক্ত নয় | |
| 933 |  | Phased plan: a change applies to every phase. | ধাপে ধাপে পরিকল্পনা: পরিবর্তনটি প্রতিটি পর্যায়ে প্রযোজ্য। | |
| 934 |  | Removed: | বাদ দেওয়া: | |
| 935 |  | Your change stays when the app regenerates the routine, and the patient sees that you made it. | অ্যাপ রুটিন নতুন করে তৈরি করলেও আপনার পরিবর্তন থাকবে, আর রোগী দেখবেন যে আপনি এটি করেছেন। | |
| 936 |  | Save the change | পরিবর্তন সেভ করুন | |
| 937 |  | Change log | পরিবর্তনের তালিকা | |
| 938 |  | %(doctor_name)s has changed your skincare routine. Open "My routine" on your dashboard to see it; the steps your doctor changed are marked. | %(doctor_name)s আপনার স্কিনকেয়ার রুটিন বদলেছেন। দেখতে ড্যাশবোর্ডে "আমার রুটিন" খুলুন; ডাক্তারের বদলানো ধাপগুলো চিহ্নিত আছে। | |
| 939 |  | %(doctor_name)s changed your routine | %(doctor_name)s আপনার রুটিন বদলেছেন | |
| 940 |  | Changes your doctors made to your routine | আপনার রুটিনে ডাক্তারদের করা পরিবর্তন | |
| 941 |  | See my routine | আমার রুটিন দেখুন | |
| 942 |  | Added by %(name)s | %(name)s যোগ করেছেন | |
| 943 |  | Changed by %(name)s | %(name)s বদলেছেন | |
| 944 |  | Removed by your doctor | আপনার ডাক্তার বাদ দিয়েছেন | |
| 945 |  | %(part)s: %(type)s (removed by %(name)s) | %(part)s: %(type)s (%(name)s বাদ দিয়েছেন) | |
| 946 |  | We can't accept that transaction ID. Please check it in your bKash message. | এই ট্রানজেকশন আইডি গ্রহণ করা যাচ্ছে না। আপনার বিকাশ মেসেজে আইডিটি মিলিয়ে দেখুন। | |
| 947 |  | The link opens %(host)s. | লিংকটি %(host)s খুলবে। | |
| 948 |  | Why (shown to the patient; needed to change or remove a step) | কারণ (রোগী দেখবেন; ধাপ বদলাতে বা বাদ দিতে লাগবে) | |
| 949 |  | The routine already has a step of that type. Use 'Change' instead. | রুটিনে এই ধরনের ধাপ আগে থেকেই আছে। বরং 'বদলান' ব্যবহার করুন। | |
| 950 |  | Tell the patient why you are changing or removing this step. | এই ধাপটি কেন বদলাচ্ছেন বা বাদ দিচ্ছেন, রোগীকে জানান। | |
| 951 |  | Delete your skin data, consultations, doctor notes and doctor changes to your routine? Active bookings are cancelled. This cannot be undone. | আপনার ত্বকের তথ্য, পরামর্শ, ডাক্তারের নোট ও রুটিনে ডাক্তারের পরিবর্তন মুছে ফেলবেন? চলমান বুকিং বাতিল হবে। এটি আর ফেরানো যাবে না। | |
| 952 |  | Phased plan: a change touches only the phases that have that step; a new step goes into the last phase, never the early repair phases. | ধাপে ধাপে পরিকল্পনা: পরিবর্তন শুধু সেই পর্যায়গুলোতে হয় যেখানে ধাপটি আছে; নতুন ধাপ যায় শেষ পর্যায়ে, শুরুর মেরামত পর্যায়ে কখনো নয়। | |
| 953 |  | Phase %(n)s | পর্যায় %(n)s | |
| 954 |  | Paused (the patient sees the app's step): | স্থগিত (রোগী অ্যাপের ধাপ দেখছেন): | |
| 955 |  | Your change stays when the app regenerates the routine, and the patient sees that you made it. It pauses if the patient later reports pregnancy, a warning sign or reactive skin, and after 6 months. | অ্যাপ রুটিন নতুন করে তৈরি করলেও আপনার পরিবর্তন থাকবে, আর রোগী দেখবেন যে আপনি এটি করেছেন। রোগী পরে গর্ভাবস্থা, সতর্কসংকেত বা সংবেদনশীল ত্বকের কথা জানালে, এবং ৬ মাস পরে, এটি স্থগিত হবে। | |
| 956 |  | Do not write prescriptions here: no prescription-only medicines. Use the consultation notes for advice. | এখানে প্রেসক্রিপশন লিখবেন না: প্রেসক্রিপশন-ছাড়া-অবিক্রয়যোগ্য ওষুধ নয়। পরামর্শের জন্য কনসালটেশন নোট ব্যবহার করুন। | |
| 957 |  | A booked call can take a day or more to confirm. If your skin is getting worse very quickly, is very painful, or you have a fever, see a doctor in person today. | বুক করা কল নিশ্চিত হতে এক দিন বা তার বেশি লাগতে পারে। ত্বক খুব দ্রুত খারাপ হলে, খুব ব্যথা হলে বা জ্বর থাকলে আজই সরাসরি ডাক্তার দেখান। | |
| 958 |  | Paused: check with your doctor | স্থগিত: আপনার ডাক্তারের সাথে কথা বলুন | |
| 959 |  | Your answers have changed since your doctor changed your routine (or the change is more than 6 months old), so we show the app's step for now. Please check with your doctor before going back to their advice. | ডাক্তার রুটিন বদলানোর পর আপনার উত্তর বদলেছে (অথবা পরিবর্তনটি ৬ মাসের বেশি পুরোনো), তাই আপাতত অ্যাপের ধাপ দেখানো হচ্ছে। ডাক্তারের পরামর্শে ফেরার আগে তাঁর সাথে কথা বলুন। | |
| 960 |  | Your doctor changed this routine. Some of the general advice on this page may not apply; follow your doctor's steps. | আপনার ডাক্তার এই রুটিন বদলেছেন। এই পাতার কিছু সাধারণ পরামর্শ প্রযোজ্য না-ও হতে পারে; ডাক্তারের ধাপগুলো মেনে চলুন। | |
| 961 |  | skin_goals must be a list of known goal keys. | skin_goals অবশ্যই পরিচিত লক্ষ্যের কী-গুলোর একটি তালিকা হতে হবে। | |
| 962 |  | Set your goals | আপনার লক্ষ্য ঠিক করুন | |
| 963 |  | What do you want your skin to look and feel like? Goals come after your concerns are treated: the plan shows when and how each one becomes possible. Goals never override skin problems. | আপনার ত্বক দেখতে ও অনুভবে কেমন হোক চান? সমস্যাগুলোর চিকিৎসার পরে লক্ষ্য আসে: কোন লক্ষ্য কখন ও কীভাবে সম্ভব হবে, পরিকল্পনা তা দেখায়। লক্ষ্য কখনো ত্বকের সমস্যাকে উপেক্ষা করে না। | |
| 964 |  | Update my plan | আমার পরিকল্পনা আপডেট করুন | |
| 965 |  | Step 11 — Pregnancy & breastfeeding | ধাপ ১১ — গর্ভাবস্থা ও বুকের দুধ খাওয়ানো | |
| 966 |  | Goals are held back until a dermatologist has seen this result. | একজন চর্মরোগ বিশেষজ্ঞ এই ফলাফল না দেখা পর্যন্ত লক্ষ্যগুলো স্থগিত থাকবে। | |
| 967 |  | What do you want your skin to look and feel like? Goals come after your concerns are treated: the plan shows when, and whether, each one is suitable for you. Goals never override skin problems. | আপনার ত্বক দেখতে ও অনুভবে কেমন হোক চান? সমস্যাগুলোর চিকিৎসার পরে লক্ষ্য আসে: কোন লক্ষ্য কখন এবং আদৌ আপনার জন্য উপযুক্ত কিনা, পরিকল্পনা তা দেখায়। লক্ষ্য কখনো ত্বকের সমস্যাকে উপেক্ষা করে না। | |
| 968 |  | Your result is uncertain. Consider talking to a dermatologist before adding goals. | আপনার ফলাফল নিশ্চিত নয়। লক্ষ্য যোগ করার আগে একজন চর্মরোগ বিশেষজ্ঞের সাথে কথা বলার কথা ভাবুন। | |
| 969 |  | Demo product (test data, not a real listing) | ডেমো পণ্য (পরীক্ষার তথ্য, আসল তালিকা নয়) | |
| 970 |  | ৳%(price)s | ৳%(price)s | |
| 971 |  | No such trend item. | এমন কোনো ট্রেন্ড আইটেম নেই। | |
| 972 |  | Send a trend item id or an ingredient list of up to 5000 characters. | একটি ট্রেন্ড আইটেমের আইডি অথবা ৫০০০ অক্ষরের মধ্যে একটি উপাদান তালিকা পাঠান। | |
| 973 |  | your concerns: %(list)s | আপনার সমস্যা: %(list)s | |
| 974 |  | your %(type)s skin | আপনার %(type)s ত্বক | |
| 975 |  | this season | এই ঋতু | |
| 976 |  | your style profile | আপনার স্টাইল প্রোফাইল | |
| 977 |  | your budget | আপনার বাজেট | |
| 978 |  | Picked for %(what)s. | বাছাই করা হয়েছে %(what)s অনুযায়ী। | |
| 979 |  | Picked for everyone this week. | এই সপ্তাহে সবার জন্য বাছাই করা। | |
| 980 |  | The ingredient list you pasted | আপনার দেওয়া উপাদান তালিকা | |
| 981 |  | Pick a trend item or paste an ingredient list. | একটি ট্রেন্ড আইটেম বেছে নিন অথবা একটি উপাদান তালিকা পেস্ট করুন। | |
| 982 |  | Your result needs a dermatologist first. Hold off new products until one has seen your skin. | আপনার ফলাফল আগে একজন চর্মরোগ বিশেষজ্ঞকে দেখানো দরকার। তিনি আপনার ত্বক না দেখা পর্যন্ত নতুন পণ্য ব্যবহার করবেন না। | |
| 983 |  | It has %(names)s, which this app never suggests during pregnancy or breastfeeding. | এতে %(names)s আছে, যা এই অ্যাপ গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় কখনো পরামর্শ দেয় না। | |
| 984 |  | It has an exfoliating acid. Your skin reacts easily, and these acids can sting and redden it. | এতে এক্সফোলিয়েটিং অ্যাসিড আছে। আপনার ত্বক সহজে প্রতিক্রিয়া দেখায়, আর এই অ্যাসিড জ্বালা ও লালভাব তৈরি করতে পারে। | |
| 985 |  | exfoliating acids | এক্সফোলিয়েটিং অ্যাসিড | |
| 986 |  | Not yet: your plan repairs your skin barrier first. Strong actives like %(names)s come later, when your plan says so. | এখন নয়: আপনার পরিকল্পনা আগে ত্বকের সুরক্ষা স্তর মেরামত করে। %(names)s-এর মতো শক্তিশালী উপাদান পরে আসবে, যখন পরিকল্পনা বলবে। | |
| 987 |  | Not yet: your plan adds strong actives like %(names)s one phase at a time, when your plan says so. | এখন নয়: আপনার পরিকল্পনা %(names)s-এর মতো শক্তিশালী উপাদান ধাপে ধাপে যোগ করে, যখন পরিকল্পনা বলবে। | |
| 988 |  | It has fragrance or essential oils, which often bother sensitive skin. Patch test first. | এতে সুগন্ধি বা এসেনশিয়াল অয়েল আছে, যা প্রায়ই সংবেদনশীল ত্বকে সমস্যা করে। আগে প্যাচ টেস্ট করুন। | |
| 989 |  | %(names)s can be strong for sensitive skin. Start slowly, every other day. | %(names)s সংবেদনশীল ত্বকের জন্য কড়া হতে পারে। ধীরে শুরু করুন, একদিন পরপর। | |
| 990 |  | It has drying alcohol, which can leave dry or sensitive skin tight. | এতে শুষ্ককারী অ্যালকোহল আছে, যা শুষ্ক বা সংবেদনশীল ত্বককে টানটান করে দিতে পারে। | |
| 991 |  | It has an oil or butter that can clog pores, which matters for acne-prone or oily skin. | এতে এমন তেল বা বাটার আছে যা লোমকূপ বন্ধ করতে পারে, যা ব্রণপ্রবণ বা তৈলাক্ত ত্বকের জন্য গুরুত্বপূর্ণ। | |
| 992 |  | %(first)s and %(second)s should not go on in the same routine. Use them at different times of day. | %(first)s আর %(second)s একই রুটিনে ব্যবহার করবেন না। দিনের ভিন্ন সময়ে ব্যবহার করুন। | |
| 993 |  | Your routine already has %(names)s. Don't double up; use one or the other. | আপনার রুটিনে আগে থেকেই %(names)s আছে। দুটো একসাথে নয়; যেকোনো একটি ব্যবহার করুন। | |
| 994 |  | We did not recognise its main ingredients, so we cannot say whether it suits you. | আমরা এর মূল উপাদানগুলো চিনতে পারিনি, তাই এটি আপনার জন্য উপযুক্ত কিনা বলতে পারছি না। | |
| 995 |  | It has %(name)s, an ingredient often used for %(concerns)s. | এতে %(name)s আছে, যা প্রায়ই %(concerns)s-এর জন্য ব্যবহৃত একটি উপাদান। | |
| 996 |  | It gives sun protection, which every routine needs in the morning. | এটি সূর্য থেকে সুরক্ষা দেয়, যা প্রতিটি রুটিনে সকালে দরকার। | |
| 997 |  | Is this viral product right for me? | এই ভাইরাল পণ্যটি কি আমার জন্য ঠিক? | |
| 998 |  | Pick a trend item | একটি ট্রেন্ড আইটেম বেছে নিন | |
| 999 |  | — or paste an ingredient list below — | — অথবা নিচে একটি উপাদান তালিকা পেস্ট করুন — | |
| 1000 |  | Ingredient list from the pack (INCI) | প্যাকেটের উপাদান তালিকা (INCI) | |
| 1001 |  | Aqua, Niacinamide, Glycerin, Zinc PCA, ... | Aqua, Niacinamide, Glycerin, Zinc PCA, ... | |
| 1002 |  | Check it for my skin | আমার ত্বকের জন্য যাচাই করুন | |
| 1003 |  | We compare the ingredients with your own skin answers. This is not medical advice, and it never means a product treats anything. Patch test anything new. | আমরা উপাদানগুলো আপনার নিজের ত্বকের উত্তরের সাথে মিলিয়ে দেখি। এটি চিকিৎসা পরামর্শ নয়, আর এর মানে কখনো এই নয় যে কোনো পণ্য কিছু সারিয়ে তোলে। নতুন কিছু ব্যবহারের আগে প্যাচ টেস্ট করুন। | |
| 1004 |  | Trend Picks | ট্রেন্ড পিকস | |
| 1005 |  | Saw a viral product? Check whether it suits your skin before you buy. | কোনো ভাইরাল পণ্য দেখেছেন? কেনার আগে যাচাই করুন এটি আপনার ত্বকের উপযুক্ত কিনা। | |
| 1006 |  | Open Trend Picks | ট্রেন্ড পিকস খুলুন | |
| 1007 |  | ✦ Trend Picks | ✦ ট্রেন্ড পিকস | |
| 1008 |  | Is this viral product <em>right for me?</em> | এই ভাইরাল পণ্যটি কি <em>আমার জন্য ঠিক?</em> | |
| 1009 |  | Names we did not recognise (they were not checked): | যে নামগুলো আমরা চিনতে পারিনি (এগুলো যাচাই করা হয়নি): | |
| 1010 |  | Back to Trend Picks | ট্রেন্ড পিকস-এ ফিরে যান | |
| 1011 |  | What's trending, <em>checked for you</em> | যা ট্রেন্ডিং, <em>আপনার জন্য যাচাই করা</em> | |
| 1012 |  | This week's talked-about products, shown only when they fit your own skin answers, with the reason. | এই সপ্তাহের আলোচিত পণ্য, শুধু তখনই দেখানো হয় যখন সেগুলো আপনার ত্বকের উত্তরের সাথে মেলে, কারণসহ। | |
| 1013 |  | Nothing trending this week fits your skin answers. You can still check any product below. | এই সপ্তাহের কোনো ট্রেন্ড আপনার ত্বকের উত্তরের সাথে মেলে না। তবুও নিচে যেকোনো পণ্য যাচাই করতে পারেন। | |
| 1014 |  | Check a product | একটি পণ্য যাচাই করুন | |
| 1015 |  | My routine | আমার রুটিন | |
| 1016 |  | Good fit | ভালো মিল | |
| 1017 |  | Not for you | আপনার জন্য নয় | |
| 1018 |  | You have checked a lot of products this hour. Please try again later. | এই ঘণ্টায় আপনি অনেক পণ্য যাচাই করেছেন। একটু পরে আবার চেষ্টা করুন। | |
| 1019 |  | It has %(names)s, which should never be in skincare you buy yourself (mercury, or a steroid that needs a doctor's prescription). | এতে %(names)s আছে, যা নিজে কেনা ত্বকের পণ্যে কখনো থাকা উচিত নয় (পারদ, অথবা এমন স্টেরয়েড যার জন্য ডাক্তারের প্রেসক্রিপশন লাগে)। | |
| 1020 |  | It has %(names)s, which this app never suggests during pregnancy or breastfeeding. Ask your doctor before using it. | এতে %(names)s আছে, যা এই অ্যাপ গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় কখনো পরামর্শ দেয় না। ব্যবহারের আগে আপনার ডাক্তারকে জিজ্ঞেস করুন। | |
| 1021 |  | It has %(names)s, which should only be used with a doctor's guidance. | এতে %(names)s আছে, যা শুধু ডাক্তারের পরামর্শে ব্যবহার করা উচিত। | |
| 1022 |  | It has an exfoliating acid or another strong active. Your skin reacts easily, and these can sting and redden it. | এতে এক্সফোলিয়েটিং অ্যাসিড বা অন্য কোনো শক্তিশালী উপাদান আছে। আপনার ত্বক সহজে প্রতিক্রিয়া দেখায়, আর এগুলো জ্বালা ও লালভাব তৈরি করতে পারে। | |
| 1023 |  | It has essential oils. Some are best avoided in pregnancy; ask your doctor. | এতে এসেনশিয়াল অয়েল আছে। গর্ভাবস্থায় কিছু এড়িয়ে চলাই ভালো; আপনার ডাক্তারকে জিজ্ঞেস করুন। | |
| 1024 |  | We could not check every ingredient (%(count)s not recognised), so we cannot call it a good fit. | আমরা সব উপাদান যাচাই করতে পারিনি (%(count)sটি চেনা যায়নি), তাই এটিকে ভালো মিল বলতে পারছি না। | |
| 1025 |  | The list was too long to read in full; only the first %(count)s names were checked. | তালিকাটি পুরো পড়ার জন্য অনেক লম্বা; শুধু প্রথম %(count)sটি নাম যাচাই করা হয়েছে। | |
| 1026 |  | You are pregnant or breastfeeding: ask your doctor about the ingredients we could not check. | আপনি গর্ভবতী বা বুকের দুধ খাওয়াচ্ছেন: যে উপাদানগুলো আমরা যাচাই করতে পারিনি সেগুলো নিয়ে আপনার ডাক্তারকে জিজ্ঞেস করুন। | |
| 1027 |  | It contains a UV filter. Check the pack for SPF 30 or more and PA+++. | এতে ইউভি ফিল্টার আছে। প্যাকেটে SPF ৩০ বা বেশি এবং PA+++ আছে কিনা দেখে নিন। | |
| 1028 |  | Based on the ingredients we recognised and your own answers. Not medical advice. | আমাদের চেনা উপাদান ও আপনার নিজের উত্তরের ভিত্তিতে। এটি চিকিৎসা পরামর্শ নয়। | |
| 1029 |  | My skin type | আমার ত্বকের ধরন | |
| 1030 |  | My suit design | আমার স্যুটের ডিজাইন | |
| 1031 |  | My season capsule | আমার ঋতুর ক্যাপসুল | |
| 1032 |  | Skin type | ত্বকের ধরন | |
| 1033 |  | Main concerns | প্রধান সমস্যা | |
| 1034 |  | My goals | আমার লক্ষ্য | |
| 1035 |  | Colour | রং | |
| 1036 |  | Fabric | কাপড় | |
| 1037 |  | Occasion | অনুষ্ঠান | |
| 1038 |  | Capsule pieces | ক্যাপসুলের পোশাক | |
| 1039 |  | Made with Fashion AI · %(link)s | Fashion AI দিয়ে তৈরি · %(link)s | |
| 1040 |  | Share a card | একটি কার্ড শেয়ার করুন | |
| 1041 |  | ✦ Share | ✦ শেয়ার | |
| 1042 |  | Make a card, <em>share your style</em> | কার্ড বানান, <em>আপনার স্টাইল শেয়ার করুন</em> | |
| 1043 |  | A picture card for social media. It shows only what you tick below: never health answers, pregnancy, doctor visits or measurements. | সোশ্যাল মিডিয়ার জন্য একটি ছবির কার্ড। নিচে আপনি যা টিক দেবেন শুধু তা-ই দেখাবে: কখনো স্বাস্থ্যের উত্তর, গর্ভাবস্থা, ডাক্তার দেখানো বা মাপ নয়। | |
| 1044 |  | Card | কার্ড | |
| 1045 |  | Show on the card | কার্ডে দেখান | |
| 1046 |  | Size | আকার | |
| 1047 |  | Wide (1200 × 630) | চওড়া (১২০০ × ৬৩০) | |
| 1048 |  | Square (1080 × 1080) | বর্গাকার (১০৮০ × ১০৮০) | |
| 1049 |  | Language | ভাষা | |
| 1050 |  | Update the preview | প্রিভিউ আপডেট করুন | |
| 1051 |  | Preview of your share card | আপনার শেয়ার কার্ডের প্রিভিউ | |
| 1052 |  | Download the card | কার্ড ডাউনলোড করুন | |
| 1053 |  | Nothing to share yet. Save a skin result, a style profile or a suit design first. | এখনো শেয়ার করার কিছু নেই। আগে একটি ত্বকের ফলাফল, স্টাইল প্রোফাইল বা স্যুট ডিজাইন সংরক্ষণ করুন। | |
| 1054 |  | Your invite link | আপনার আমন্ত্রণ লিংক | |
| 1055 |  | Every card carries this link. We only count visits; we never see who visited. | প্রতিটি কার্ডে এই লিংক থাকে। আমরা শুধু ভিজিট গুনি; কে ভিজিট করেছে তা কখনো দেখি না। | |
| 1056 |  | Share my capsule | আমার ক্যাপসুল শেয়ার করুন | |
| 1057 |  | Share my suit | আমার স্যুট শেয়ার করুন | |
| 1058 |  | Share my skin type | আমার ত্বকের ধরন শেয়ার করুন | |
| 1059 |  | 28-Day Glow Challenge | ২৮ দিনের গ্লো চ্যালেঞ্জ | |
| 1060 |  | ✦ Glow Challenge | ✦ গ্লো চ্যালেঞ্জ | |
| 1061 |  | 28 days of your routine, <em>one tick a day</em> | আপনার রুটিনের ২৮ দিন, <em>দিনে একটি টিক</em> | |
| 1062 |  | Do your routine every day and tick it here. On days 7, 14 and 28 tell us how your skin feels. Results take time: most routines need 4 to 12 weeks. | প্রতিদিন আপনার রুটিন করুন এবং এখানে টিক দিন। ৭, ১৪ ও ২৮তম দিনে জানান আপনার ত্বক কেমন লাগছে। ফল পেতে সময় লাগে: বেশিরভাগ রুটিনে ৪ থেকে ১২ সপ্তাহ লাগে। | |
| 1063 |  | Start the challenge | চ্যালেঞ্জ শুরু করুন | |
| 1064 |  | Day %(day)s of 28 | দিন %(day)s / ২৮ | |
| 1065 |  | Streak: %(streak)s day in a row / Streak: %(streak)s days in a row | টানা %(streak)s দিন / টানা %(streak)s দিন | |
| 1066 |  | %(done)s days done | %(done)s দিন সম্পন্ন | |
| 1067 |  | This challenge is over. Well done for sticking with it. | এই চ্যালেঞ্জ শেষ। লেগে থাকার জন্য অভিনন্দন। | |
| 1068 |  | Start a new challenge | নতুন চ্যালেঞ্জ শুরু করুন | |
| 1069 |  | Today is ticked. See you tomorrow. | আজকের টিক দেওয়া হয়েছে। কাল দেখা হবে। | |
| 1070 |  | I did my routine today | আমি আজ আমার রুটিন করেছি | |
| 1071 |  | Day %(day)s check-in | দিন %(day)s-এর চেক-ইন | |
| 1072 |  | Compared with day 1, my skin is: | প্রথম দিনের তুলনায় আমার ত্বক: | |
| 1073 |  | Better | ভালো হয়েছে | |
| 1074 |  | About the same | প্রায় একই রকম | |
| 1075 |  | Worse | খারাপ হয়েছে | |
| 1076 |  | Save | সংরক্ষণ করুন | |
| 1077 |  | Not improving after 28 days? | ২৮ দিন পরেও উন্নতি হচ্ছে না? | |
| 1078 |  | That happens, and it is a good time to ask a dermatologist. A doctor can look at your skin and change the plan. | এমন হতেই পারে, আর এখনই একজন চর্মরোগ বিশেষজ্ঞকে জিজ্ঞেস করার ভালো সময়। ডাক্তার আপনার ত্বক দেখে পরিকল্পনা বদলাতে পারেন। | |
| 1079 |  | Before and after photos (optional) | আগে ও পরের ছবি (ঐচ্ছিক) | |
| 1080 |  | Photo upload is not available yet. | ছবি আপলোড এখনো চালু হয়নি। | |
| 1081 |  | I agree to store my photos privately for this challenge. Only I can see them. I can delete them any time, and withdrawing this consent deletes them. | এই চ্যালেঞ্জের জন্য আমার ছবি গোপনে সংরক্ষণে আমি সম্মত। শুধু আমি এগুলো দেখতে পারব। আমি যেকোনো সময় মুছতে পারব, আর এই সম্মতি তুলে নিলে ছবিগুলো মুছে যাবে। | |
| 1082 |  | Allow photos | ছবির অনুমতি দিন | |
| 1083 |  | Before photo | আগের ছবি | |
| 1084 |  | After photo | পরের ছবি | |
| 1085 |  | Delete this photo | এই ছবি মুছুন | |
| 1086 |  | Before | আগে | |
| 1087 |  | After | পরে | |
| 1088 |  | Add the photo | ছবি যোগ করুন | |
| 1089 |  | Withdraw photo consent and delete my photos | ছবির সম্মতি তুলে নিন ও আমার ছবি মুছুন | |
| 1090 |  | Tick the photo consent first. | আগে ছবির সম্মতিতে টিক দিন। | |
| 1091 |  | Choose before or after. | আগে বা পরে বেছে নিন। | |
| 1092 |  | You can keep up to 4 photos. Delete one first. | আপনি সর্বোচ্চ ৪টি ছবি রাখতে পারেন। আগে একটি মুছুন। | |
| 1093 |  | Each photo must be under 5 MB. | প্রতিটি ছবি ৫ MB-এর কম হতে হবে। | |
| 1094 |  | Use a JPEG, PNG or WEBP photo. | JPEG, PNG বা WEBP ছবি দিন। | |
| 1095 |  | Choose how your skin has changed. | আপনার ত্বক কেমন বদলেছে তা বেছে নিন। | |
| 1096 |  | This check-in is not open now. | এই চেক-ইন এখন খোলা নেই। | |
| 1097 |  | Your 28-Day Glow Challenge has started. Do your routine and tick today. | আপনার ২৮ দিনের গ্লো চ্যালেঞ্জ শুরু হয়েছে। রুটিন করুন এবং আজ টিক দিন। | |
| 1098 |  | This challenge is over. Start a new one any time. | এই চ্যালেঞ্জ শেষ। যেকোনো সময় নতুন একটি শুরু করুন। | |
| 1099 |  | Too many new cards in an hour. Try again later. | এক ঘণ্টায় অনেক বেশি নতুন কার্ড। পরে আবার চেষ্টা করুন। | |
| 1100 |  | A 28-day consistency challenge, not a promise of results. Follow your routine as planned and tick each day you do it. On days 7, 14 and 28 tell us how your skin feels. Results take time: most routines need 4 to 12 weeks. | এটি ২৮ দিন নিয়মিত থাকার চ্যালেঞ্জ, ফলের প্রতিশ্রুতি নয়। পরিকল্পনা অনুযায়ী রুটিন মেনে চলুন এবং যেদিন করবেন সেদিন টিক দিন। ৭, ১৪ ও ২৮ নম্বর দিনে জানান আপনার ত্বক কেমন লাগছে। ফল পেতে সময় লাগে: বেশিরভাগ রুটিনে ৪ থেকে ১২ সপ্তাহ লাগে। | |
| 1101 |  | Skipping a day because your skin is irritated is the right call: your skin matters more than your streak. If a product burns, stings for more than a few minutes, swells or gives you a rash, stop it and wash it off. | ত্বকে জ্বালা হলে একদিন বাদ দেওয়াই ঠিক সিদ্ধান্ত: আপনার টানা দিনের চেয়ে ত্বক বেশি গুরুত্বপূর্ণ। কোনো প্রোডাক্টে জ্বালাপোড়া হলে, কয়েক মিনিটের বেশি চিনচিন করলে, ফুলে গেলে বা র‍্যাশ হলে সেটি বন্ধ করুন এবং ধুয়ে ফেলুন। | |
| 1102 |  | Your last skin result needs a doctor's attention. Please see a doctor before starting a new routine challenge. | আপনার শেষ ত্বকের ফলাফলে ডাক্তারের মনোযোগ দরকার। নতুন রুটিন চ্যালেঞ্জ শুরুর আগে অনুগ্রহ করে একজন ডাক্তার দেখান। | |
| 1103 |  | Pregnant or breastfeeding? Check any new product with your doctor first. | গর্ভবতী বা বুকের দুধ খাওয়াচ্ছেন? যেকোনো নতুন প্রোডাক্ট আগে আপনার ডাক্তারকে দেখিয়ে নিন। | |
| 1104 |  | Starting again deletes this challenge's ticks, check-ins and photos. | আবার শুরু করলে এই চ্যালেঞ্জের টিক, চেক-ইন ও ছবি মুছে যাবে। | |
| 1105 |  | You cannot change this answer later. | এই উত্তর পরে বদলানো যাবে না। | |
| 1106 |  | Your skin got worse | আপনার ত্বক খারাপ হয়েছে | |
| 1107 |  | If your skin burns, stings for more than a few minutes, swells, peels badly or gets a rash, stop the new product and wash it off. If it does not settle in 2 to 3 days, or your lips, eyes or face swell, see a doctor. | ত্বকে জ্বালাপোড়া হলে, কয়েক মিনিটের বেশি চিনচিন করলে, ফুলে গেলে, খুব খোসা উঠলে বা র‍্যাশ হলে নতুন প্রোডাক্টটি বন্ধ করুন এবং ধুয়ে ফেলুন। ২ থেকে ৩ দিনে না কমলে, বা ঠোঁট, চোখ বা মুখ ফুলে গেলে ডাক্তার দেখান। | |
| 1108 |  | No change yet is common at 4 weeks. If you are worried, a dermatologist can look at your skin and change the plan. | ৪ সপ্তাহে কোনো পরিবর্তন না দেখা স্বাভাবিক। চিন্তা হলে একজন চর্মরোগ বিশেষজ্ঞ আপনার ত্বক দেখে পরিকল্পনা বদলাতে পারেন। | |
| 1109 |  | Your last skin result needs a doctor's attention. Please see a doctor before going on with a new routine. | আপনার শেষ ত্বকের ফলাফলে ডাক্তারের মনোযোগ দরকার। নতুন রুটিন চালিয়ে যাওয়ার আগে অনুগ্রহ করে একজন ডাক্তার দেখান। | |
| 1110 |  | I agree to store my face photos privately for this challenge. Only I can see them: not staff and not doctors, and they are never analysed or shared. I can delete them any time. Withdrawing this consent, starting a new challenge or deleting my data deletes them, and they are deleted 90 days after the challenge ends. | এই চ্যালেঞ্জের জন্য আমার মুখের ছবি নিরাপদে ও ব্যক্তিগতভাবে সংরক্ষণে আমি সম্মত। শুধু আমি এগুলো দেখতে পারব: স্টাফ বা ডাক্তার নয়, এবং এগুলো কখনো বিশ্লেষণ বা শেয়ার করা হয় না। আমি যেকোনো সময় মুছতে পারব। এই সম্মতি তুলে নিলে, নতুন চ্যালেঞ্জ শুরু করলে বা আমার ডেটা মুছলে ছবিগুলো মুছে যাবে, আর চ্যালেঞ্জ শেষ হওয়ার ৯০ দিন পরে এগুলো মুছে ফেলা হয়। | |
| 1111 |  | Too many photos in an hour. Try again later. | এক ঘণ্টায় অনেক বেশি ছবি। পরে আবার চেষ্টা করুন। | |
| 1112 |  | Tick the box to confirm: starting again deletes this challenge's ticks, check-ins and photos. | নিশ্চিত করতে বাক্সে টিক দিন: আবার শুরু করলে এই চ্যালেঞ্জের টিক, চেক-ইন ও ছবি মুছে যাবে। | |
| 1113 |  | Please see a doctor before starting a new routine challenge. | নতুন রুটিন চ্যালেঞ্জ শুরুর আগে অনুগ্রহ করে একজন ডাক্তার দেখান। | |
| 1114 |  | Your 28-Day Glow Challenge has started. Follow your routine and tick today. | আপনার ২৮ দিনের গ্লো চ্যালেঞ্জ শুরু হয়েছে। রুটিন মেনে চলুন এবং আজ টিক দিন। | |
| 1115 |  | Sign in with Google | Google দিয়ে সাইন ইন করুন | |
| 1116 |  | Usage counts | ব্যবহারের হিসাব | |
| 1117 |  | ✦ Staff | ✦ স্টাফ | |
| 1118 |  | From %(since)s to %(until)s. Counts only: no user, answer or text is stored with an event. | %(since)s থেকে %(until)s। শুধু সংখ্যা: কোনো ইভেন্টের সাথে ব্যবহারকারী, উত্তর বা লেখা সংরক্ষণ করা হয় না। | |
| 1119 |  | Show 90 days | ৯০ দিন দেখান | |
| 1120 |  | Show 30 days | ৩০ দিন দেখান | |
| 1121 |  | Main funnel | প্রধান ফানেল | |
| 1122 |  | Daily counts | দৈনিক হিসাব | |
| 1123 |  | Too many sign-in attempts. Try again later. | অনেকবার সাইন ইনের চেষ্টা হয়েছে। পরে আবার চেষ্টা করুন। | |
| 1124 |  | An account with this email already exists. Sign in with your email and password. | এই ইমেইলে আগে থেকেই একটি অ্যাকাউন্ট আছে। আপনার ইমেইল ও পাসওয়ার্ড দিয়ে সাইন ইন করুন। | |
| 1125 |  | Approximate: quiz_started is the first question shown (sent by the page or app); quiz_finished is every analysis run, including repeats; result_saved counts every save. Days are Bangladesh days. | আনুমানিক: quiz_started হলো প্রথম প্রশ্ন দেখানো (পেজ বা অ্যাপ পাঠায়); quiz_finished হলো প্রতিটি বিশ্লেষণ, পুনরাবৃত্তিসহ; result_saved প্রতিটি সংরক্ষণ গোনে। দিনগুলো বাংলাদেশ সময় অনুযায়ী। | |
| 1126 |  | Skip to content | মূল অংশে যান | |
| 1127 |  | Main | প্রধান | |
| 1128 |  | Too many attempts. Please wait a while and try again. | অনেকবার চেষ্টা করা হয়েছে। একটু অপেক্ষা করে আবার চেষ্টা করুন। | |
| 1129 |  | We can't find that page | পাতাটি খুঁজে পাওয়া যায়নি | |
| 1130 |  | The link may be old or mistyped. Start again from the home page. | লিংকটি পুরোনো বা ভুল হতে পারে। হোম পেজ থেকে আবার শুরু করুন। | |
| 1131 |  | You don't have access to this page | এই পাতাটি দেখার অনুমতি আপনার নেই | |
| 1132 |  | If you think you should, log in with the right account and try again. | আপনার অনুমতি থাকার কথা হলে, সঠিক অ্যাকাউন্টে লগইন করে আবার চেষ্টা করুন। | |
| 1133 |  | Something about that request wasn't right | অনুরোধটিতে কিছু একটা ঠিক ছিল না | |
| 1134 |  | Go back and try again. | পেছনে ফিরে আবার চেষ্টা করুন। | |
| 1135 |  | Something went wrong | কিছু একটা ভুল হয়েছে | |
| 1136 |  | It's our fault, not yours. Please try again in a minute. | ভুলটা আমাদের, আপনার নয়। এক মিনিট পরে আবার চেষ্টা করুন। | |
| 1137 |  | This form has expired | এই ফর্মের মেয়াদ শেষ হয়ে গেছে | |
| 1138 |  | For your safety, forms stop working after a while. Go back, reload the page and send it again. | আপনার নিরাপত্তার জন্য কিছু সময় পর ফর্ম আর কাজ করে না। পেছনে ফিরে পাতাটি রিলোড করে আবার পাঠান। | |
| 1139 |  | Try again in a few minutes. This limit protects your account. | কয়েক মিনিট পরে আবার চেষ্টা করুন। এই সীমা আপনার অ্যাকাউন্ট সুরক্ষিত রাখে। | |
| 1140 |  | Nothing has been counted in this period yet. Counts appear here as people use the app. | এই সময়ে এখনো কিছু গোনা হয়নি। মানুষ অ্যাপ ব্যবহার করলে এখানে সংখ্যা দেখা যাবে। | |
| 1141 |  | Sending… | পাঠানো হচ্ছে… | |
| 1142 |  | Still sending. A slow connection can take a while, please keep this page open. | এখনো পাঠানো হচ্ছে। ধীর সংযোগে একটু সময় লাগতে পারে, পাতাটি খোলা রাখুন। | |
| 1143 |  | You're offline. Check your internet connection, then press the button again. Nothing was sent. | আপনি অফলাইনে আছেন। ইন্টারনেট সংযোগ দেখে আবার বোতামটি চাপুন। কিছুই পাঠানো হয়নি। | |
| 1144 |  | Error | ত্রুটি | |
| 1145 |  | Go to the home page | হোম পেজে যান | |
| 1146 |  | Try again | আবার চেষ্টা করুন | |
| 1147 |  | Still loading. This takes longer on a slow connection, please keep this page open. | এখনো লোড হচ্ছে। ধীর সংযোগে বেশি সময় লাগে, পাতাটি খোলা রাখুন। | |
| 1148 |  | The face check couldn't load. Check your internet connection and try again, or answer the questions instead. | ফেস চেক লোড হয়নি। ইন্টারনেট সংযোগ দেখে আবার চেষ্টা করুন, অথবা প্রশ্নগুলোর উত্তর দিন। | |
| 1149 |  | Log out | লগ আউট | |
| 1150 |  | Log out? | লগ আউট করবেন? | |
| 1151 |  | On a shared phone, always log out when you're done. | অন্যের সাথে ভাগ করা ফোনে কাজ শেষে সবসময় লগ আউট করুন। | |
| 1152 |  | We couldn't sign you in with this email and password. If it's your account, check the password, or log in first. | এই ইমেইল ও পাসওয়ার্ড দিয়ে আপনাকে সাইন ইন করানো গেল না। অ্যাকাউন্টটি আপনার হলে পাসওয়ার্ড দেখে নিন, অথবা আগে লগ ইন করুন। | |
| 1153 |  | Your details | আপনার তথ্য | |
| 1154 |  | We make your account now, so you can pay, see the booking and talk to the doctor. No email check needed. Already have an account? <a href="%(login_url)s?next=%(next)s">Log in</a>. | এখন আপনার অ্যাকাউন্ট তৈরি হবে, যাতে আপনি ফি দিতে, বুকিং দেখতে ও ডাক্তারের সাথে কথা বলতে পারেন। ইমেইল যাচাই লাগবে না। আগে থেকে অ্যাকাউন্ট আছে? <a href="%(login_url)s?next=%(next)s">লগ ইন করুন</a>। | |
| 1155 |  | Your name | আপনার নাম | |
| 1156 |  | Phone (for the doctor to reach you) | ফোন (ডাক্তার যেন আপনার সাথে যোগাযোগ করতে পারেন) | |
| 1157 |  | Choose a password | একটি পাসওয়ার্ড দিন | |
| 1158 |  | If you already have an account, use its email and password. | আগে থেকে অ্যাকাউন্ট থাকলে সেটির ইমেইল ও পাসওয়ার্ড দিন। | |
| 1159 |  | Someone tried to create a Fashion AI account with this email address. You already have an account, so nothing was changed. If it was you, log in here: %(url)s  If it wasn't you, you can ignore this email. | কেউ এই ইমেইল ঠিকানা দিয়ে একটি Fashion AI অ্যাকাউন্ট খোলার চেষ্টা করেছেন। আপনার আগে থেকেই অ্যাকাউন্ট আছে, তাই কিছুই বদলানো হয়নি। এটি আপনি হলে এখানে লগ ইন করুন: %(url)s  এটি আপনি না হলে ইমেইলটি উপেক্ষা করতে পারেন। | |
| 1160 |  | Your Fashion AI account | আপনার Fashion AI অ্যাকাউন্ট | |
| 1161 |  | Your account is ready and you're signed in. The booking wasn't made yet: see below, then try again. | আপনার অ্যাকাউন্ট তৈরি হয়েছে এবং আপনি সাইন ইন করেছেন। বুকিং এখনো হয়নি: নিচে দেখুন, তারপর আবার চেষ্টা করুন। | |
| 1162 |  | Only a Google Meet link works here. Paste the link from Google Meet, like https://meet.google.com/abc-defg-hij. | এখানে শুধু Google Meet লিংক চলবে। Google Meet থেকে লিংকটি কপি করে দিন, যেমন https://meet.google.com/abc-defg-hij। | |
| 1163 |  | Add the Google Meet link for this booking. The patient can't join until you do. | এই বুকিংয়ের জন্য Google Meet লিংক দিন। আপনি না দেওয়া পর্যন্ত রোগী যোগ দিতে পারবেন না। | |
| 1164 |  | Create a meeting in Google Meet, join a few minutes early, then let the patient in. | Google Meet-এ একটি মিটিং তৈরি করুন, কয়েক মিনিট আগে যোগ দিন, তারপর রোগীকে ঢুকতে দিন। | |
| 1165 |  | Paste the Google Meet link (https://meet.google.com/...). Only Google Meet links are accepted. The patient is emailed the link. | Google Meet লিংকটি দিন (https://meet.google.com/...)। শুধু Google Meet লিংক নেওয়া হয়। রোগীকে লিংকটি ইমেইলে পাঠানো হবে। | |
| 1166 |  | The doctor will add the Google Meet link here before the call. We'll email you when it's ready. | কলের আগে ডাক্তার এখানে Google Meet লিংক দেবেন। লিংক তৈরি হলে আমরা আপনাকে ইমেইল করব। | |
| 1167 |  | Calls are on Google Meet. Paste each booking's Meet link on its page (or set one default link with the owner), join first, then let the patient in. | কল হয় Google Meet-এ। প্রতিটি বুকিংয়ের পাতায় তার Meet লিংক দিন (অথবা মালিকের সাথে একটি স্থায়ী লিংক ঠিক করুন), আগে যোগ দিন, তারপর রোগীকে ঢুকতে দিন। | |
| 1168 |  | This is a prescription (a prescription-only medicine). I take responsibility for it. | এটি একটি প্রেসক্রিপশন (শুধু প্রেসক্রিপশনে পাওয়া ওষুধ)। এর দায়িত্ব আমার। | |
| 1169 |  | Only a BMDC-verified doctor can prescribe. Ask the owner to verify your registration. | শুধু BMDC-যাচাই করা ডাক্তার প্রেসক্রিপশন দিতে পারেন। আপনার নিবন্ধন যাচাই করতে মালিককে বলুন। | |
| 1170 |  | This names a prescription-only medicine. Tick 'This is a prescription' to prescribe it. | এখানে শুধু প্রেসক্রিপশনে পাওয়া যায় এমন একটি ওষুধের নাম আছে। এটি দিতে 'এটি একটি প্রেসক্রিপশন' টিক দিন। | |
| 1171 |  | Only an added or changed step can be a prescription. | শুধু যোগ করা বা বদলানো ধাপই প্রেসক্রিপশন হতে পারে। | |
| 1172 |  | Prescribed by %(who)s | প্রেসক্রিপশন দিয়েছেন %(who)s | |
| 1173 |  | This is your doctor's prescription and their responsibility. Use it only as they told you, and ask them before you stop or change it. | এটি আপনার ডাক্তারের প্রেসক্রিপশন এবং এর দায়িত্ব তাঁর। শুধু তাঁর বলা নিয়মে ব্যবহার করুন, আর বন্ধ বা বদলানোর আগে তাঁকে জিজ্ঞেস করুন। | |
| 1174 |  | I agree that Fashion AI may use my saved answers, including anything I wrote about my skin or health, to suggest a skincare routine. My answers and results are also kept without anything that identifies me, to research and improve the app. I can delete everything personal from my dashboard at any time. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার সংরক্ষিত উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর ও ফলাফল এমনভাবে রাখা হবে যাতে আমাকে চেনা না যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। | |
| 1175 |  | Delete everything personal: your skin answers, notes, results and routine progress, your style profile and suit design, and your bookings, doctor notes and photos. Your account stays; you can take the analysis again any time. If you agreed to it, a copy of your answers and results is kept without anything that identifies you (no name, contact details, written notes, photos or times), and a payment keeps only its amount and date. | আপনার সব ব্যক্তিগত তথ্য মুছে দিন: ত্বকের উত্তর, লেখা নোট, ফলাফল ও রুটিনের অগ্রগতি, স্টাইল প্রোফাইল ও স্যুট ডিজাইন, এবং বুকিং, ডাক্তারের নোট ও ছবি। আপনার অ্যাকাউন্ট থাকবে; যেকোনো সময় আবার বিশ্লেষণ করতে পারবেন। আপনি রাজি থাকলে আপনার উত্তর ও ফলাফলের একটি কপি এমনভাবে রাখা হয় যাতে আপনাকে চেনা না যায় (নাম, যোগাযোগের তথ্য, লেখা নোট, ছবি বা সময় ছাড়া), আর পেমেন্টের শুধু টাকার পরিমাণ ও তারিখ থাকে। | |
| 1176 |  | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. My answers and results are also kept without anything that identifies me, to research and improve the app. I can delete everything personal from my dashboard at any time; answers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর ও ফলাফল এমনভাবে রাখা হবে যাতে আমাকে চেনা না যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি; লগ-ইন না করে দেওয়া উত্তরের সাথে আমার যোগসূত্র ৯০ দিন পর মুছে যায়। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। | |
| 1177 |  | I agree that Fashion AI may use my saved answers, including anything I wrote about my skin or health, to suggest a skincare routine. My answers (including pregnancy and age group) and results are also kept without my name, contact details, anything I wrote or the time, to research and improve the app; that copy can't be traced back to me, so it stays. I can delete everything personal from my dashboard at any time. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার সংরক্ষিত উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর (গর্ভাবস্থা ও বয়সসীমা-সহ) ও ফলাফল আমার নাম, যোগাযোগের তথ্য, আমার লেখা কিছু বা সময় ছাড়া রাখা হবে; সেই কপি থেকে আমাকে খুঁজে বের করা যায় না, তাই সেটি থেকে যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। | |
| 1178 |  | Delete everything personal: your skin answers, notes, results and routine progress, your style profile and suit design, and your bookings, doctor notes and photos. Your account stays; you can take the analysis again any time. If you agreed to it, a copy of your answers and results is kept without your name, contact details, written notes, photos or times; it can't be traced back to you, so it can't be removed later. A payment keeps only its amount and date. | আপনার সব ব্যক্তিগত তথ্য মুছে দিন: ত্বকের উত্তর, লেখা নোট, ফলাফল ও রুটিনের অগ্রগতি, স্টাইল প্রোফাইল ও স্যুট ডিজাইন, এবং বুকিং, ডাক্তারের নোট ও ছবি। আপনার অ্যাকাউন্ট থাকবে; যেকোনো সময় আবার বিশ্লেষণ করতে পারবেন। আপনি রাজি থাকলে আপনার উত্তর ও ফলাফলের একটি কপি আপনার নাম, যোগাযোগের তথ্য, লেখা নোট, ছবি বা সময় ছাড়া রাখা হয়; সেটি থেকে আপনাকে খুঁজে বের করা যায় না, তাই পরে মোছা যায় না। পেমেন্টের শুধু টাকার পরিমাণ ও তারিখ থাকে। | |
| 1179 |  | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. My answers (including pregnancy and age group) and results are also kept without my name, contact details, anything I wrote or the time, to research and improve the app; that copy can't be traced back to me, so it stays. I can delete everything personal from my dashboard at any time; answers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর (গর্ভাবস্থা ও বয়সসীমা-সহ) ও ফলাফল আমার নাম, যোগাযোগের তথ্য, আমার লেখা কিছু বা সময় ছাড়া রাখা হবে; সেই কপি থেকে আমাকে খুঁজে বের করা যায় না, তাই সেটি থেকে যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি; লগ-ইন না করে দেওয়া উত্তরের সাথে আমার যোগসূত্র ৯০ দিন পর মুছে যায়। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। | |
| 1180 |  | This medicine can harm an unborn baby, and this patient is or may be pregnant. Choose a pregnancy-safe option. | এই ওষুধ গর্ভের শিশুর ক্ষতি করতে পারে, আর এই রোগী গর্ভবতী বা গর্ভবতী হতে পারেন। গর্ভাবস্থায় নিরাপদ একটি বিকল্প বেছে নিন। | |
| 1181 |  | Isotretinoin needs pregnancy prevention and blood tests, so it can't be prescribed through the app. Please arrange it in person. | আইসোট্রেটিনয়িনের জন্য গর্ভধারণ প্রতিরোধ ও রক্ত পরীক্ষা লাগে, তাই অ্যাপের মাধ্যমে এটি দেওয়া যায় না। সরাসরি দেখা করে ব্যবস্থা করুন। | |
| 1182 |  | This is your doctor's prescription and their responsibility. Use it only as they told you, and ask them before you stop or change it. Stop it and contact your doctor if your skin burns, swells or blisters, or if you become pregnant. This note is not a prescription document for a pharmacy. | এটি আপনার ডাক্তারের প্রেসক্রিপশন এবং এর দায়িত্ব তাঁর। শুধু তাঁর বলা নিয়মে ব্যবহার করুন, আর বন্ধ বা বদলানোর আগে তাঁকে জিজ্ঞেস করুন। ত্বক জ্বালা করলে, ফুলে গেলে বা ফোসকা পড়লে, অথবা আপনি গর্ভবতী হলে এটি বন্ধ করে ডাক্তারের সাথে যোগাযোগ করুন। এই নোটটি ফার্মেসির জন্য প্রেসক্রিপশনের কাগজ নয়। | |
| 1183 |  | Time for a check-up | চেক-আপের সময় হয়েছে | |
| 1184 |  | Your doctor's changes to your routine were for 6 months, so we show the app's routine again. Book a check-up to see whether they still suit your skin. | আপনার রুটিনে ডাক্তারের পরিবর্তনগুলো ছিল ৬ মাসের জন্য, তাই আমরা আবার অ্যাপের রুটিন দেখাচ্ছি। সেগুলো এখনো আপনার ত্বকের জন্য ঠিক আছে কি না দেখতে একটি চেক-আপ বুক করুন। | |
| 1185 |  | Book a check-up with %(name)s | %(name)s-এর সাথে চেক-আপ বুক করুন | |
| 1186 |  | Your answers have changed since your doctor changed your routine, so we show the app's step for now. Please check with your doctor before going back to their advice. | ডাক্তার আপনার রুটিন বদলানোর পর আপনার উত্তর বদলেছে, তাই আপাতত আমরা অ্যাপের ধাপ দেখাচ্ছি। ডাক্তারের পরামর্শে ফিরে যাওয়ার আগে তাঁর সাথে কথা বলে নিন। | |
| 1187 |  | A mole that is new, changing, itching or bleeding, or a sore that hasn't healed in 3 to 4 weeks, should be checked by a doctor soon. Most are harmless, but only a doctor can tell. Don't put creams, acids or home remedies on it. | নতুন, বদলাতে থাকা, চুলকানো বা রক্ত পড়া তিল, অথবা ৩ থেকে ৪ সপ্তাহে না শুকানো ঘা শিগগিরই একজন ডাক্তারকে দেখানো উচিত। বেশিরভাগই ক্ষতিকর নয়, কিন্তু শুধু ডাক্তারই বলতে পারেন। এর ওপর কোনো ক্রিম, অ্যাসিড বা ঘরোয়া টোটকা লাগাবেন না। | |
| 1188 |  | A mole that is new, itching, bleeding or changing in size, shape or colour, or has uneven edges, or a sore that hasn't healed in 3 to 4 weeks, should be checked by a doctor soon (sooner if it bleeds or grows fast). Most are harmless, but only a doctor can tell. Don't put creams, acids or home remedies on it, and don't try to cut, burn, tie off or remove it at home. | নতুন, চুলকানো, রক্ত পড়া বা আকার, আকৃতি বা রঙ বদলানো তিল, বা অসমান কিনারার তিল, অথবা ৩ থেকে ৪ সপ্তাহে না শুকানো ঘা শিগগিরই একজন ডাক্তারকে দেখানো উচিত (রক্ত পড়লে বা দ্রুত বাড়লে আরও আগে)। বেশিরভাগই ক্ষতিকর নয়, কিন্তু শুধু ডাক্তারই বলতে পারেন। এর ওপর কোনো ক্রিম, অ্যাসিড বা ঘরোয়া টোটকা লাগাবেন না, আর বাড়িতে কেটে, পুড়িয়ে, সুতো বেঁধে বা অন্যভাবে তুলে ফেলার চেষ্টা করবেন না। | |
| 1189 |  | If your skin burns, stings for more than a few minutes, swells, peels badly or gets a rash, stop the new product and wash it off. If it does not settle in 2 to 3 days, or your eyes or face swell, see a doctor, and get emergency care if your lips or throat swell or breathing is hard. | ত্বক জ্বললে, কয়েক মিনিটের বেশি চিনচিন করলে, ফুলে গেলে, খুব ছাল উঠলে বা র‍্যাশ হলে নতুন পণ্যটি বন্ধ করে ধুয়ে ফেলুন। ২ থেকে ৩ দিনে না কমলে, বা চোখ বা মুখ ফুলে গেলে, ডাক্তার দেখান; আর ঠোঁট বা গলা ফুলে গেলে বা শ্বাস নিতে কষ্ট হলে জরুরি চিকিৎসা নিন। | |
| 1190 |  | Azelaic Acid treats acne and fades marks; it may sting a little at first. Added only when barrier is fully stable. | Azelaic Acid ব্রণ সারায় ও দাগ হালকা করে; শুরুতে একটু জ্বালা করতে পারে। ব্যারিয়ার পুরোপুরি স্থিতিশীল হলেই কেবল যোগ করা হয়। | |
| 1191 |  | Comedones and oiliness: Niacinamide in Phase 2 directly regulates sebum production and reduces pore congestion. Steadying oil production first helps stop pores from clogging again. | কমেডোন ও তৈলাক্তভাব: দ্বিতীয় ধাপের Niacinamide সরাসরি সিবাম উৎপাদন নিয়ন্ত্রণ করে ও লোমকূপের জট কমায়। আগে তেল উৎপাদন স্থির করলে লোমকূপ আবার বন্ধ হওয়া ঠেকাতে সাহায্য করে। | |
| 1192 |  | Gentle fragrance-free gel cleanser (non-foaming) | সুগন্ধিমুক্ত কোমল জেল ক্লিনজার (ফেনা হয় না) | |
| 1193 |  | If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, don't stop or change it suddenly; a doctor can tell you how to come off it safely. | ডাক্তার দিয়ে থাকলে তাঁর নির্দেশনা মেনে চলুন। নিজে স্টেরয়েড ক্রিম কিনে থাকলে হঠাৎ বন্ধ বা বদল করবেন না; কীভাবে নিরাপদে ছাড়বেন তা একজন ডাক্তার বলে দিতে পারবেন। | |
| 1194 |  | If your spots are painful, inflamed or leaving dark marks, don't wait for Phase 3: book a dermatologist. | দানাগুলো ব্যথাযুক্ত, ফোলা বা কালো দাগ রেখে গেলে তৃতীয় ধাপের জন্য অপেক্ষা করবেন না: একজন চর্মরোগ বিশেষজ্ঞের অ্যাপয়েন্টমেন্ট নিন। | |
| 1195 |  | If your spots aren't better after 8 to 12 weeks, or keep leaving dark marks, see a dermatologist. | ৮ থেকে ১২ সপ্তাহ পরেও দানা না কমলে, বা কালো দাগ রেখেই যেতে থাকলে, একজন চর্মরোগ বিশেষজ্ঞ দেখান। | |
| 1196 |  | Light ceramide gel moisturizer | হালকা সেরামাইড জেল ময়েশ্চারাইজার | |
| 1197 |  | Niacinamide 5% serum — pore regulation and sebum control (helps with comedones) | Niacinamide 5% সিরাম — লোমকূপ ও সিবাম নিয়ন্ত্রণ (কমেডোনে সাহায্য করে) | |
| 1198 |  | Oil-free gel moisturizer — don't skip it; oily skin still needs water | তেলমুক্ত জেল ময়েশ্চারাইজার — বাদ দেবেন না; তৈলাক্ত ত্বকেরও পানি দরকার | |
| 1199 |  | Peptide serum — collagen support, a gentle option | পেপটাইড সিরাম — কোলাজেনে সহায়তা, একটি কোমল বিকল্প | |
| 1200 |  | Same gentle gel cleanser | একই কোমল জেল ক্লিনজার | |
| 1201 |  | Strong reactions combined with an existing product routine suggests acquired sensitivity — likely from over-exfoliation or product overload. This usually improves with a consistent, gentle routine. | চলমান পণ্যের রুটিনের সঙ্গে তীব্র প্রতিক্রিয়া অর্জিত সংবেদনশীলতার ইঙ্গিত দেয় — সম্ভবত অতিরিক্ত এক্সফোলিয়েশন বা অনেক পণ্য একসঙ্গে ব্যবহারের কারণে। নিয়মিত, কোমল রুটিনে এটি সাধারণত ভালো হয়ে যায়। | |
| 1202 |  | Tranexamic Acid 3-5% — can help fade stubborn pigmentation | Tranexamic Acid 3-5% — একগুঁয়ে দাগ হালকা করতে সাহায্য করতে পারে | |
| 1203 |  | Treats acne and pigmentation; it may sting a little at first | ব্রণ ও দাগ সারায়; শুরুতে একটু জ্বালা করতে পারে | |
| 1204 |  | You didn't pick a concern, so this routine is based on your other answers. | আপনি কোনো সমস্যা বেছে নেননি, তাই এই রুটিন আপনার অন্য উত্তরগুলোর ভিত্তিতে তৈরি। | |
| 1205 |  | You selected excess oil — Niacinamide in Phase 2 directly regulates sebum production and is a gentle option. Sebum improvement is expected from week 6 to 8. | আপনি অতিরিক্ত তেল বেছে নিয়েছেন — দ্বিতীয় ধাপের Niacinamide সরাসরি সিবাম উৎপাদন নিয়ন্ত্রণ করে এবং এটি একটি কোমল বিকল্প। ৬ থেকে ৮ সপ্তাহের মধ্যে সিবামের উন্নতি আশা করা যায়। | |
| 1206 |  | You weren't sure how your skin reacts to new products, so this routine leaves out exfoliating acids and strong actives for now. Patch-test anything new; once you know how your skin copes, you can redo the analysis. | নতুন পণ্যে আপনার ত্বক কেমন প্রতিক্রিয়া দেখায় তা আপনি নিশ্চিত ছিলেন না, তাই এই রুটিনে আপাতত এক্সফোলিয়েটিং অ্যাসিড ও কড়া অ্যাক্টিভ বাদ রাখা হয়েছে। নতুন কিছু প্যাচ টেস্ট করে নিন; ত্বক কেমন সামলায় জানার পর আবার বিশ্লেষণ করতে পারেন। | |
| 1207 |  | Your barrier appears sensitized — likely from product overload or over-exfoliation rather than genetic sensitivity. This usually improves with a consistent, gentle routine. | আপনার ব্যারিয়ার সংবেদনশীল হয়ে পড়েছে বলে মনে হচ্ছে — সম্ভবত জন্মগত সংবেদনশীলতা নয়, বরং অনেক পণ্য বা অতিরিক্ত এক্সফোলিয়েশনের কারণে। নিয়মিত, কোমল রুটিনে এটি সাধারণত ভালো হয়ে যায়। | |
| 1208 |  | You've seen a doctor about this. Follow their advice, and book again if it changes or gets worse. | এ বিষয়ে আপনি ডাক্তার দেখিয়েছেন। তাঁর পরামর্শ মেনে চলুন, আর বদলালে বা খারাপ হলে আবার অ্যাপয়েন্টমেন্ট নিন। | |
| 1209 |  | ⚠ If you use an exfoliating acid, a few extra small spots in weeks 1 to 2 can happen. If spots appear in new places, or your skin burns, stays red, swells or gets a rash, stop the new product and let your skin settle. See a doctor if your skin is still getting worse after 4 weeks. | ⚠ এক্সফোলিয়েটিং অ্যাসিড ব্যবহার করলে প্রথম ১-২ সপ্তাহে কয়েকটি ছোট বাড়তি দানা উঠতে পারে। নতুন জায়গায় দানা উঠলে, বা ত্বক জ্বলে, লাল হয়ে থাকে, ফুলে যায় বা র‍্যাশ হয়, তাহলে নতুন পণ্যটি বন্ধ করুন এবং ত্বককে শান্ত হতে দিন। ৪ সপ্তাহ পরেও ত্বক খারাপ হতে থাকলে ডাক্তার দেখান। | |
| 1210 |  | Enter a phone number, for example 01712345678. | একটি ফোন নম্বর লিখুন, যেমন 01712345678। | |
| 1211 |  | Please use a different email address. | অনুগ্রহ করে অন্য একটি ইমেইল ঠিকানা ব্যবহার করুন। | |

## Skin result text: engine sentences and database content (I18N-2)

| # | Flag | Where | English | Bangla draft | Reviewer OK? |
|---|---|---|---|---|---|
| 1 | CLINICAL | engine | A dermatologist can tell you what it is and how to treat it. | একজন চর্মরোগ বিশেষজ্ঞ আপনাকে বলতে পারবেন এটি কী এবং কীভাবে এর চিকিৎসা করতে হয়। | |
| 2 |  | engine | Acne is your dominant concern. The routine prioritizes sebum regulation and anti-inflammatory ingredients. | ব্রণ আপনার প্রধান সমস্যা। এই রুটিনে সিবাম (ত্বকের তেল) নিয়ন্ত্রণ এবং প্রদাহ-রোধী উপাদানকে অগ্রাধিকার দেওয়া হয়েছে। | |
| 3 |  | engine | Acne was selected but behavioral signals show minimal breakout frequency and low oil. Priority slightly reduced. | ব্রণ বেছে নেওয়া হয়েছে, কিন্তু আপনার অভ্যাস-সংক্রান্ত উত্তরের লক্ষণ বলছে ব্রণ খুব কম ওঠে এবং তেলও কম। অগ্রাধিকার কিছুটা কমানো হয়েছে। | |
| 4 |  | engine | Active concerns begin to improve. Acne reduces. Dark spots start to fade. Oiliness becomes more controlled. Follow the routine consistently — results take 4 to 8 weeks to show clearly. | সক্রিয় সমস্যাগুলোর উন্নতি শুরু হয়। ব্রণ কমে। কালো দাগ ফিকে হতে শুরু করে। তৈলাক্ত ভাব আরও নিয়ন্ত্রণে আসে। নিয়মিত রুটিন মেনে চলুন — ফল স্পষ্টভাবে দেখা দিতে ৪ থেকে ৮ সপ্তাহ লাগে। | |
| 5 | CLINICAL | engine | Add Azelaic Acid — treats acne and pigmentation without aggravating any conflict. | Azelaic Acid যোগ করুন — পরস্পরবিরোধী কোনো সমস্যাকে না বাড়িয়ে ব্রণ ও দাগ-ছোপের (পিগমেন্টেশন) চিকিৎসা করে। | |
| 6 |  | engine | Alpha Arbutin | Alpha Arbutin | |
| 7 | CLINICAL | engine | Alpha Arbutin 2% — gentle dark spot reduction for beginners | Alpha Arbutin 2% — নতুনদের জন্য কালো দাগ কমানোর মৃদু উপায় | |
| 8 |  | engine | Anti-inflammatory barrier repair | প্রদাহ-রোধী সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত | |
| 9 |  | engine | Anti-inflammatory. Reduces redness and repairs the barrier without any irritation risk. | প্রদাহ-রোধী। কোনো জ্বালার ঝুঁকি ছাড়াই লালচে ভাব কমায় এবং সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত করে। | |
| 10 | CLINICAL | engine | Apple cider vinegar undiluted (pH destroys acid mantle) | পানি না মেশানো অ্যাপল সাইডার ভিনেগার (এর pH ত্বকের প্রাকৃতিক অম্লীয় আবরণ নষ্ট করে) | |
| 11 | CLINICAL | engine | Azelaic Acid 10% | Azelaic Acid 10% | |
| 12 | CLINICAL | engine | Azelaic Acid is the only ingredient that treats acne AND fades marks while being gentle enough for sensitive and dry skin. Added only when barrier is fully stable. | Azelaic Acid-ই একমাত্র উপাদান যা ব্রণের চিকিৎসা করে এবং দাগ ফিকে করে, আবার সংবেদনশীল ও শুষ্ক ত্বকের জন্যও যথেষ্ট মৃদু। সুরক্ষা-স্তর (ব্যারিয়ার) পুরোপুরি স্থিতিশীল হলে তবেই এটি যোগ করা হয়। | |
| 13 |  | engine | B5 draws moisture in and supports the repair of the skin barrier overnight. | B5 ত্বকে আর্দ্রতা টেনে আনে এবং রাতে ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতে সহায়তা করে। | |
| 14 |  | engine | Baking soda (pH 9 disrupts skin barrier and causes long-term damage) | বেকিং সোডা (pH 9 ত্বকের সুরক্ষা-স্তর নষ্ট করে এবং দীর্ঘমেয়াদি ক্ষতি করে) | |
| 15 | CLINICAL | engine | Because you mentioned pregnancy, we chose ingredients generally considered safe in pregnancy. Please check any new product with your doctor. | যেহেতু আপনি গর্ভাবস্থার কথা উল্লেখ করেছেন, আমরা এমন উপাদান বেছে নিয়েছি যা গর্ভাবস্থায় সাধারণত নিরাপদ বলে মনে করা হয়। যেকোনো নতুন পণ্য ব্যবহারের আগে অনুগ্রহ করে আপনার ডাক্তারের সাথে যাচাই করে নিন। | |
| 16 |  | engine | Because your concerns conflict, Phase 2 starts with one bridge ingredient — Niacinamide — which safely treats acne, pigmentation, barrier, and oiliness simultaneously. Only after your skin shows it tolerates this does Phase 2 expand further. | যেহেতু আপনার সমস্যাগুলো পরস্পরবিরোধী, ধাপ ২ শুরু হয় একটি "সেতু" উপাদান দিয়ে — Niacinamide — যা একসাথে নিরাপদে ব্রণ, দাগ-ছোপ (পিগমেন্টেশন), সুরক্ষা-স্তর (ব্যারিয়ার) ও তৈলাক্ত ভাবের চিকিৎসা করে। আপনার ত্বক এটি সহ্য করছে বোঝা গেলে তবেই ধাপ ২ আরও বাড়ানো হয়। | |
| 17 | CLINICAL | engine | Because your skin reacts easily, your cleanser has no exfoliating acid. Acid cleansers can sting and redden reactive skin. A doctor can add one back later if it suits you. | যেহেতু আপনার ত্বক সহজেই প্রতিক্রিয়া দেখায়, আপনার ক্লেনজারে কোনো এক্সফোলিয়েটিং অ্যাসিড নেই। অ্যাসিডযুক্ত ক্লেনজার প্রতিক্রিয়াশীল ত্বকে চিনচিনে জ্বালা ও লালচে ভাব আনতে পারে। আপনার জন্য উপযুক্ত হলে পরে একজন ডাক্তার এটি আবার যোগ করতে পারেন। | |
| 18 | CLINICAL | engine | Before any treatment begins, your skin needs a stable foundation. Phase 1 is simple by design — cleanser, moisturizer, and SPF every single day. This builds the base your skin needs so that when actives are introduced in Phase 2, they can actually work instead of irritating a fragile surface. | কোনো চিকিৎসা শুরুর আগে আপনার ত্বকের একটি স্থিতিশীল ভিত্তি দরকার। ধাপ ১ ইচ্ছা করেই সহজ রাখা হয়েছে — প্রতিদিন ক্লেনজার, ময়েশ্চারাইজার এবং SPF। এতে আপনার ত্বকের প্রয়োজনীয় ভিত্তি তৈরি হয়, যাতে ধাপ ২-এ অ্যাকটিভ উপাদান শুরু হলে সেগুলো দুর্বল ত্বকে জ্বালা না করে সত্যিই কাজ করতে পারে। | |
| 19 | CLINICAL | engine | Burning and stinging indicate a compromised barrier. Barrier repair is the first priority before anything else. | জ্বালাপোড়া ও চিনচিন করা দুর্বল সুরক্ষা-স্তরের (ব্যারিয়ার) লক্ষণ। অন্য সবকিছুর আগে সুরক্ষা-স্তর মেরামতই প্রথম অগ্রাধিকার। | |
| 20 |  | engine | Caffeine eye cream — apply cold, morning only | Caffeine আই ক্রিম — ফ্রিজে রেখে ঠান্ডা করে লাগান, শুধু সকালে | |
| 21 |  | engine | Caffeine eye cream — apply cold, morning only. Safe during all phases. | Caffeine আই ক্রিম — ফ্রিজে রেখে ঠান্ডা করে লাগান, শুধু সকালে। সব ধাপেই নিরাপদ। | |
| 22 |  | engine | Camera check: | ক্যামেরা যাচাই: | |
| 23 |  | engine | Centella Asiatica (Cica) serum — calming and barrier-strengthening | Centella Asiatica (Cica) সিরাম — ত্বক শান্ত করে ও সুরক্ষা-স্তর (ব্যারিয়ার) মজবুত করে | |
| 24 |  | engine | Centella Asiatica serum | Centella Asiatica সিরাম | |
| 25 |  | engine | Centella Asiatica serum — calms and strengthens barrier | Centella Asiatica সিরাম — ত্বক শান্ত করে ও সুরক্ষা-স্তর (ব্যারিয়ার) মজবুত করে | |
| 26 |  | engine | Ceramide moisturizer | Ceramide ময়েশ্চারাইজার | |
| 27 |  | engine | Ceramide moisturizer — richer at night | Ceramide ময়েশ্চারাইজার — রাতে একটু বেশি ঘন | |
| 28 |  | engine | Ceramide-rich moisturizer | Ceramide-সমৃদ্ধ ময়েশ্চারাইজার | |
| 29 |  | engine | Ceramide-rich moisturizer (medium weight) | Ceramide-সমৃদ্ধ ময়েশ্চারাইজার (মাঝারি ঘনত্বের) | |
| 30 |  | engine | Ceramide-rich moisturizer (richer at night) | Ceramide-সমৃদ্ধ ময়েশ্চারাইজার (রাতে আরও ঘন) | |
| 31 |  | engine | Ceramide-rich moisturizer — medium weight | Ceramide-সমৃদ্ধ ময়েশ্চারাইজার — মাঝারি ঘনত্বের | |
| 32 |  | engine | Ceramide-rich moisturizer — slightly richer formula at night | Ceramide-সমৃদ্ধ ময়েশ্চারাইজার — রাতে একটু বেশি ঘন ফর্মুলা | |
| 33 |  | engine | Ceramides rebuild the skin barrier. This is the most important product in Phase 1. | Ceramide ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) আবার গড়ে তোলে। ধাপ ১-এ এটিই সবচেয়ে গুরুত্বপূর্ণ পণ্য। | |
| 34 | CLINICAL | engine | Cinnamon (causes chemical burns and contact dermatitis) | দারুচিনি (রাসায়নিক পোড়া ও কন্টাক্ট ডার্মাটাইটিস ঘটায়) | |
| 35 |  | engine | Comedones and oiliness: Niacinamide in Phase 2 directly regulates sebum production and reduces pore congestion. Treating comedones without stabilizing oil production first causes them to refill immediately. | বন্ধ লোমকূপ ও তৈলাক্ত ভাব: ধাপ ২-এর Niacinamide সরাসরি সিবাম (ত্বকের তেল) তৈরি নিয়ন্ত্রণ করে এবং লোমকূপ বন্ধ হওয়া কমায়। আগে তেল তৈরি স্থিতিশীল না করে বন্ধ লোমকূপের চিকিৎসা করলে সেগুলো সঙ্গে সঙ্গে আবার ভরে যায়। | |
| 36 |  | engine | Complete Phase 1 (barrier repair) fully before thinking ahead. Your only goal for the next 6 weeks is stability. | সামনের কথা ভাবার আগে ধাপ ১ (সুরক্ষা-স্তর মেরামত) পুরোপুরি শেষ করুন। আগামী ৬ সপ্তাহ আপনার একমাত্র লক্ষ্য স্থিতিশীলতা। | |
| 37 |  | engine | Compromised Barrier | দুর্বল সুরক্ষা-স্তর (ব্যারিয়ার) | |
| 38 | CLINICAL | engine | Conditions like eczema, psoriasis and rosacea need a diagnosis and a plan from a dermatologist. | একজিমা, সোরিয়াসিস ও রোজেশিয়ার মতো রোগের জন্য চর্মরোগ বিশেষজ্ঞের রোগনির্ণয় ও চিকিৎসা-পরিকল্পনা প্রয়োজন। | |
| 39 |  | engine | Core barrier or hydration repair | মূল সুরক্ষা-স্তর (ব্যারিয়ার) বা আর্দ্রতা মেরামত | |
| 40 |  | engine | Cream or milk cleanser — no SLS, no foaming agents | ক্রিম বা মিল্ক ক্লেনজার — SLS নেই, ফেনা তৈরির উপাদান নেই | |
| 41 |  | engine | Dark circles: Caffeine eye cream is included from Phase 1 — it is safe at all stages. | চোখের নিচে কালি: ধাপ ১ থেকেই Caffeine আই ক্রিম রাখা হয়েছে — এটি সব পর্যায়েই নিরাপদ। | |
| 42 |  | engine | Deep hydration overnight | রাতভর গভীর আর্দ্রতা | |
| 43 | CLINICAL | engine | Deep, painful or cystic spots can scar; a dermatologist can prescribe treatment that creams can't replace. | গভীর, ব্যথাযুক্ত বা সিস্টিক ব্রণ দাগ রেখে যেতে পারে; একজন চর্মরোগ বিশেষজ্ঞ এমন চিকিৎসা দিতে পারেন যার বিকল্প ক্রিম হতে পারে না। | |
| 44 |  | engine | Dehydration is your most urgent and fastest-to-fix concern. Most people feel a significant difference within 1-2 weeks of consistent hydration layering. | ত্বকে পানির ঘাটতি আপনার সবচেয়ে জরুরি এবং সবচেয়ে দ্রুত ঠিক হওয়া সমস্যা। নিয়মিত স্তরে স্তরে আর্দ্রতা দিলে বেশিরভাগ মানুষ ১-২ সপ্তাহের মধ্যে উল্লেখযোগ্য পার্থক্য টের পান। | |
| 45 |  | engine | Do not skip phases. Stability first, treatment second. | কোনো ধাপ বাদ দেবেন না। আগে স্থিতিশীলতা, পরে চিকিৎসা। | |
| 46 |  | engine | Don't use steroid or mixed steroid-antifungal creams: they can make fungal infections worse. | স্টেরয়েড বা স্টেরয়েড-অ্যান্টিফাঙ্গাল মিশ্র ক্রিম ব্যবহার করবেন না: এগুলো ছত্রাক সংক্রমণ আরও খারাপ করতে পারে। | |
| 47 |  | engine | Dry skin needs a cleanser that cleans without removing what little moisture it has. | শুষ্ক ত্বকের জন্য এমন ক্লেনজার দরকার যা ত্বকের সামান্য আর্দ্রতাটুকু না সরিয়ে পরিষ্কার করে। | |
| 48 |  | engine | Evening application — sebum regulation, pore clearing, and barrier support | সন্ধ্যায় লাগানোর জন্য — সিবাম (ত্বকের তেল) নিয়ন্ত্রণ, লোমকূপ পরিষ্কার এবং সুরক্ষা-স্তর (ব্যারিয়ার) সহায়তা | |
| 49 |  | engine | Eye Cream | আই ক্রিম | |
| 50 |  | engine | Flaking combined with reactive skin strongly indicates a compromised barrier. This is the root cause of several of your other concerns and must be addressed first. | চামড়া ওঠার সাথে প্রতিক্রিয়াশীল ত্বক জোরালোভাবে দুর্বল সুরক্ষা-স্তরের (ব্যারিয়ার) ইঙ্গিত দেয়। এটিই আপনার আরও কয়েকটি সমস্যার মূল কারণ এবং এটি আগে সমাধান করতে হবে। | |
| 51 |  | engine | Flaking combined with reactive skin strongly indicates a damaged moisture barrier — the root cause of many secondary concerns. | চামড়া ওঠার সাথে প্রতিক্রিয়াশীল ত্বক জোরালোভাবে ক্ষতিগ্রস্ত আর্দ্রতা-সুরক্ষা-স্তরের (ব্যারিয়ার) ইঙ্গিত দেয় — যা অনেক আনুষঙ্গিক সমস্যার মূল কারণ। | |
| 52 |  | engine | Follow the phases in order. Do not use Phase 2 products during Phase 1. Do not use Phase 3 products until Phase 2 is established. Using everything at once can trigger reactions, breakouts, or barrier damage. The sequence exists for a medical reason — trust it. | ধাপগুলো ক্রমানুসারে মেনে চলুন। ধাপ ১ চলাকালীন ধাপ ২-এর পণ্য ব্যবহার করবেন না। ধাপ ২ প্রতিষ্ঠিত না হওয়া পর্যন্ত ধাপ ৩-এর পণ্য ব্যবহার করবেন না। সবকিছু একসাথে ব্যবহার করলে প্রতিক্রিয়া, ব্রণ বা সুরক্ষা-স্তরের (ব্যারিয়ার) ক্ষতি হতে পারে। এই ক্রমের পেছনে চিকিৎসাগত কারণ আছে — এর ওপর ভরসা রাখুন। | |
| 53 |  | engine | Fragrance-free ceramide moisturizer | সুগন্ধিমুক্ত Ceramide ময়েশ্চারাইজার | |
| 54 |  | engine | Fragrance-free gentle milk cleanser | সুগন্ধিমুক্ত মৃদু মিল্ক ক্লেনজার | |
| 55 |  | engine | Fragrance-free gentle milk cleanser — no actives, no SLS, no fragrance | সুগন্ধিমুক্ত মৃদু মিল্ক ক্লেনজার — অ্যাকটিভ উপাদান নেই, SLS নেই, সুগন্ধি নেই | |
| 56 |  | engine | Fragrance-free gentle milk cleanser — no actives, no foaming agents | সুগন্ধিমুক্ত মৃদু মিল্ক ক্লেনজার — অ্যাকটিভ উপাদান নেই, ফেনা তৈরির উপাদান নেই | |
| 57 | CLINICAL | engine | Fragrance-free mineral (zinc oxide) SPF | সুগন্ধিমুক্ত মিনারেল (zinc oxide) SPF | |
| 58 | CLINICAL | engine | Gel cleanser with Salicylic Acid 0.5-1% — controls oil and clears pores | Salicylic Acid 0.5-1% যুক্ত জেল ক্লেনজার — তেল নিয়ন্ত্রণ করে ও লোমকূপ পরিষ্কার করে | |
| 59 |  | engine | Gentle balanced gel cleanser | মৃদু, ভারসাম্যপূর্ণ জেল ক্লেনজার | |
| 60 | CLINICAL | engine | Gentle balanced gel cleanser — no actives on the nights you use retinol | মৃদু, ভারসাম্যপূর্ণ জেল ক্লেনজার — যে রাতগুলোতে Retinol ব্যবহার করেন, সেসব রাতে অ্যাকটিভ উপাদান ছাড়া | |
| 61 | CLINICAL | engine | Gentle balanced gel cleanser — your salicylic acid toner already does this job at night | মৃদু, ভারসাম্যপূর্ণ জেল ক্লেনজার — রাতে আপনার Salicylic Acid টোনারই এই কাজটি করে | |
| 62 |  | engine | Gentle cleanser | মৃদু ক্লেনজার | |
| 63 |  | engine | Gentle cleansing keeps the skin ready for what comes in Phase 2. | মৃদুভাবে পরিষ্কার করলে ধাপ ২-এ যা আসছে তার জন্য ত্বক প্রস্তুত থাকে। | |
| 64 |  | engine | Gentle fragrance-free cleanser | মৃদু সুগন্ধিমুক্ত ক্লেনজার | |
| 65 | CLINICAL | engine | Gentle gel cleanser (no SLS, no actives) — avoid stripping, skin is dehydrated despite oiliness | মৃদু জেল ক্লেনজার (SLS নেই, অ্যাকটিভ উপাদান নেই) — ত্বকের প্রাকৃতিক তেল-আর্দ্রতা পুরো সরিয়ে ফেলবেন না; তৈলাক্ত হলেও ত্বকে পানির ঘাটতি আছে | |
| 66 |  | engine | Gentle gel cleanser (no actives) | মৃদু জেল ক্লেনজার (অ্যাকটিভ উপাদান নেই) | |
| 67 |  | engine | Gentle gel cleanser — no actives yet, just clean the skin | মৃদু জেল ক্লেনজার — এখনো কোনো অ্যাকটিভ উপাদান নয়, শুধু ত্বক পরিষ্কার করুন | |
| 68 |  | engine | Gentle gel cleanser — no actives, no SLS | মৃদু জেল ক্লেনজার — অ্যাকটিভ উপাদান নেই, SLS নেই | |
| 69 | CLINICAL | engine | Gentle non-stripping gel cleanser — avoid SLS, avoid actives | মৃদু জেল ক্লেনজার যা ত্বকের প্রাকৃতিক তেল-আর্দ্রতা সরিয়ে ফেলে না — SLS এড়িয়ে চলুন, অ্যাকটিভ উপাদান এড়িয়ে চলুন | |
| 70 |  | engine | Glycerin serum or toner — lightweight hydration safe for oily skin | Glycerin সিরাম বা টোনার — হালকা আর্দ্রতা, তৈলাক্ত ত্বকের জন্য নিরাপদ | |
| 71 |  | engine | Glycerin — locks in moisture without heaviness | Glycerin — ভারী ভাব ছাড়াই আর্দ্রতা ধরে রাখে | |
| 72 |  | engine | Hot water as a base (breaks down ingredients and increases irritation risk) | গরম পানিকে বেস হিসেবে ব্যবহার (উপাদান নষ্ট করে এবং জ্বালার ঝুঁকি বাড়ায়) | |
| 73 | CLINICAL | engine | Hyaluronic Acid serum — apply to damp skin right after washing | Hyaluronic Acid সিরাম — মুখ ধোয়ার ঠিক পরে হালকা ভেজা ত্বকে লাগান | |
| 74 | CLINICAL | engine | Hyaluronic Acid serum — apply to damp skin, dehydration is your first priority | Hyaluronic Acid সিরাম — হালকা ভেজা ত্বকে লাগান, ত্বকে পানির ঘাটতি দূর করাই আপনার প্রথম অগ্রাধিকার | |
| 75 | CLINICAL | engine | Hyaluronic Acid serum — apply to damp skin, hydration foundation | Hyaluronic Acid সিরাম — হালকা ভেজা ত্বকে লাগান, আর্দ্রতার ভিত্তি | |
| 76 | CLINICAL | engine | Hyaluronic Acid serum — damp skin before moisturizer | Hyaluronic Acid সিরাম — ময়েশ্চারাইজারের আগে হালকা ভেজা ত্বকে | |
| 77 | CLINICAL | engine | If your face is swollen, see a doctor today, and get emergency care if your lips or throat swell or breathing is hard. | আপনার মুখ ফুলে থাকলে আজই ডাক্তার দেখান, আর ঠোঁট বা গলা ফুলে গেলে বা শ্বাস নিতে কষ্ট হলে জরুরি চিকিৎসা নিন। | |
| 78 |  | engine | Introduce Niacinamide — addresses acne, pigmentation, oiliness, dullness and barrier simultaneously. | Niacinamide শুরু করুন — একসাথে ব্রণ, দাগ-ছোপ (পিগমেন্টেশন), তৈলাক্ত ভাব, নিস্তেজ ভাব এবং সুরক্ষা-স্তর (ব্যারিয়ার) — সবগুলোর ওপর কাজ করে। | |
| 79 |  | engine | Introduce Niacinamide — regulates sebum, clears pore congestion, addresses comedones and oiliness, and bridges barrier repair. | Niacinamide শুরু করুন — সিবাম নিয়ন্ত্রণ করে, লোমকূপে জমে থাকা তেল-ময়লা পরিষ্কার করে, বন্ধ লোমকূপ ও তৈলাক্ত ভাবের ওপর কাজ করে এবং সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতের সাথে সেতুবন্ধন করে। | |
| 80 | CLINICAL | engine | Introduce actives one at a time. If you are starting a new active ingredient, use it every other day for the first two weeks. If your skin tolerates it well, move to daily use. Never start two new actives in the same week. | অ্যাকটিভ উপাদান একটি একটি করে শুরু করুন। নতুন কোনো অ্যাকটিভ উপাদান শুরু করলে প্রথম দুই সপ্তাহ এক দিন পরপর ব্যবহার করুন। ত্বক ভালোভাবে সহ্য করলে প্রতিদিন ব্যবহার শুরু করুন। একই সপ্তাহে কখনো দুটি নতুন অ্যাকটিভ উপাদান শুরু করবেন না। | |
| 81 | CLINICAL | engine | Keep following your doctor's prescription, and don't stop or start anything without talking to them. | আপনার ডাক্তারের দেওয়া প্রেসক্রিপশন মেনে চলুন, এবং তাঁর সাথে কথা না বলে কিছু বন্ধ বা শুরু করবেন না। | |
| 82 | CLINICAL | engine | Keep going with your current routine. Azelaic acid and niacinamide are generally considered safe options in pregnancy for breakouts and dark marks; check with your doctor before adding anything new. | আপনার বর্তমান রুটিন চালিয়ে যান। গর্ভাবস্থায় ব্রণ ও কালো দাগের জন্য Azelaic acid ও niacinamide সাধারণত নিরাপদ বিকল্প বলে মনে করা হয়; নতুন কিছু যোগ করার আগে আপনার ডাক্তারের সাথে যাচাই করে নিন। | |
| 83 | CLINICAL | engine | Keep your routine gentle and consistent. Because your skin reacts easily, skip exfoliating acids; if you want stronger treatment later, ask a dermatologist what suits your skin. | রুটিন মৃদু ও নিয়মিত রাখুন। যেহেতু আপনার ত্বক সহজেই প্রতিক্রিয়া দেখায়, এক্সফোলিয়েটিং অ্যাসিড বাদ দিন; পরে আরও জোরালো চিকিৎসা চাইলে আপনার ত্বকের জন্য কী উপযুক্ত তা একজন চর্মরোগ বিশেষজ্ঞকে জিজ্ঞেস করুন। | |
| 84 |  | engine | Keeps skin hydrated and ready for Phase 2 actives. | ত্বককে আর্দ্র রাখে এবং ধাপ ২-এর অ্যাকটিভ উপাদানের জন্য প্রস্তুত রাখে। | |
| 85 | CLINICAL | engine | Keeps the barrier calm and hydrated while you wait to see a dermatologist | চর্মরোগ বিশেষজ্ঞ দেখানোর অপেক্ষার সময়টায় সুরক্ষা-স্তর (ব্যারিয়ার) শান্ত ও আর্দ্র রাখে | |
| 86 | CLINICAL | engine | Lemon juice (phototoxic and too acidic — pH of 2 damages skin barrier) | লেবুর রস (রোদে ত্বক পুড়িয়ে দিতে পারে (ফটোটক্সিক) এবং অতিরিক্ত অম্লীয় — pH 2 ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) নষ্ট করে) | |
| 87 |  | engine | Less than 5 hours sleep — dullness and dark circles scores boosted | ৫ ঘণ্টার কম ঘুম — নিস্তেজ ভাব ও চোখের নিচে কালির স্কোর বাড়ানো হয়েছে | |
| 88 |  | engine | Light ceramide moisturizer | হালকা Ceramide ময়েশ্চারাইজার | |
| 89 |  | engine | Light daily moisturizer | হালকা দৈনিক ময়েশ্চারাইজার | |
| 90 |  | engine | Light enough for oily skin but still seals in hydration overnight. | তৈলাক্ত ত্বকের জন্য যথেষ্ট হালকা, তবুও রাতভর আর্দ্রতা ধরে রাখে। | |
| 91 |  | engine | Light moisturizer | হালকা ময়েশ্চারাইজার | |
| 92 |  | engine | Light, oil-free gel moisturizer | হালকা, তেলমুক্ত জেল ময়েশ্চারাইজার | |
| 93 |  | engine | Lightweight water-gel moisturizer | হালকা ওয়াটার-জেল ময়েশ্চারাইজার | |
| 94 |  | engine | Lock in active | সিরামের পরে লাগান — আর্দ্রতা ধরে রাখে | |
| 95 |  | engine | Maintain previous gains | আগের উন্নতি ধরে রাখা | |
| 96 |  | engine | Mild Dehydration Tendency | ত্বকে হালকা পানির ঘাটতির প্রবণতা | |
| 97 |  | engine | Multi-target: oil control, acne, pigmentation, barrier, and dullness | বহুমুখী: তেল নিয়ন্ত্রণ, ব্রণ, দাগ-ছোপ (পিগমেন্টেশন), সুরক্ষা-স্তর (ব্যারিয়ার) এবং নিস্তেজ ভাব | |
| 98 | CLINICAL | engine | Niacinamide 5% | Niacinamide 5% | |
| 99 | CLINICAL | engine | Niacinamide 5% serum — oil control, anti-inflammatory, and brightening | Niacinamide 5% সিরাম — তেল নিয়ন্ত্রণ, প্রদাহ-রোধী এবং ত্বক উজ্জ্বল করে | |
| 100 | CLINICAL | engine | Niacinamide 5% serum — pore regulation and sebum control (essential for comedones) | Niacinamide 5% সিরাম — লোমকূপ ও সিবাম নিয়ন্ত্রণ (বন্ধ লোমকূপের জন্য অপরিহার্য) | |
| 101 | CLINICAL | engine | Niacinamide 5% — brightening, sebum regulation, and barrier support | Niacinamide 5% — ত্বক উজ্জ্বল করা, সিবাম নিয়ন্ত্রণ এবং সুরক্ষা-স্তর (ব্যারিয়ার) সহায়তা | |
| 102 | CLINICAL | engine | Niacinamide 5% — fades pigmentation and regulates sebum simultaneously | Niacinamide 5% — একসাথে দাগ-ছোপ (পিগমেন্টেশন) ফিকে করে এবং সিবাম নিয়ন্ত্রণ করে | |
| 103 | CLINICAL | engine | Niacinamide and Azelaic Acid are your hero ingredients — they treat multiple concerns at the intersection. | Niacinamide ও Azelaic Acid আপনার প্রধান উপাদান — যেখানে সমস্যাগুলো একে অপরের সাথে মেলে, সেখানে এরা একাধিক সমস্যার চিকিৎসা করে। | |
| 104 | CLINICAL | engine | Niacinamide and Azelaic Acid come in later phases, once your skin has calmed down. | আপনার ত্বক শান্ত হলে পরের ধাপগুলোতে Niacinamide ও Azelaic Acid আসবে। | |
| 105 |  | engine | Night moisturizer supports the skin's natural overnight repair cycle. | রাতের ময়েশ্চারাইজার রাতে ত্বকের স্বাভাবিক মেরামত-প্রক্রিয়াকে সহায়তা করে। | |
| 106 |  | engine | Night repair mode | রাতের মেরামত মোড | |
| 107 |  | engine | Night version adds Ceramides to lock in the hydration restored during the day. | রাতের সংস্করণে Ceramide যোগ করা হয়, যাতে দিনে ফিরে পাওয়া আর্দ্রতা ধরে রাখা যায়। | |
| 108 |  | engine | No actives, no SLS, no fragrance | অ্যাকটিভ উপাদান নেই, SLS নেই, সুগন্ধি নেই | |
| 109 |  | engine | No after-hours answer: the shine in your photo was used instead | কয়েক ঘণ্টা পরের প্রশ্নের উত্তর নেই: তার বদলে আপনার ছবির চকচকে ভাব ব্যবহার করা হয়েছে | |
| 110 |  | engine | Non-comedogenic, fragrance-free ceramide moisturizer | নন-কমেডোজেনিক (লোমকূপ বন্ধ করে না), সুগন্ধিমুক্ত Ceramide ময়েশ্চারাইজার | |
| 111 |  | engine | Not enough information to generate a result. Please answer at minimum: how your skin feels after washing and after a few hours. | ফলাফল তৈরির জন্য যথেষ্ট তথ্য নেই। অনুগ্রহ করে অন্তত এটুকুর উত্তর দিন: মুখ ধোয়ার পরে এবং কয়েক ঘণ্টা পরে আপনার ত্বক কেমন লাগে। | |
| 112 |  | engine | Oil-free gel moisturizer — lightweight but do not skip it | তেলমুক্ত জেল ময়েশ্চারাইজার — হালকা, তবে বাদ দেবেন না | |
| 113 | CLINICAL | engine | Oil-free gel moisturizer — never skip, dehydrated skin produces more oil | তেলমুক্ত জেল ময়েশ্চারাইজার — কখনো বাদ দেবেন না, পানির ঘাটতিযুক্ত ত্বক বেশি তেল তৈরি করে | |
| 114 |  | engine | Oily skin still needs moisture. Skipping moisturizer makes oil production worse. | তৈলাক্ত ত্বকেরও আর্দ্রতা দরকার। ময়েশ্চারাইজার বাদ দিলে তেল তৈরি আরও বেড়ে যায়। | |
| 115 |  | engine | Panthenol (B5) serum | Panthenol (B5) সিরাম | |
| 116 |  | engine | Panthenol (B5) serum — barrier repair focus | Panthenol (B5) সিরাম — সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতে জোর | |
| 117 |  | engine | Panthenol (B5) serum — deep barrier repair overnight | Panthenol (B5) সিরাম — রাতভর গভীরভাবে সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত | |
| 118 |  | engine | Panthenol (Vitamin B5) serum — deep barrier repair while you sleep | Panthenol (Vitamin B5) সিরাম — ঘুমের সময় গভীরভাবে সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত | |
| 119 | CLINICAL | engine | Peptide serum — a gentle option that pairs well with your salicylic acid toner | Peptide সিরাম — একটি মৃদু বিকল্প, যা আপনার Salicylic Acid টোনারের সাথে ভালোভাবে মানিয়ে যায় | |
| 120 |  | engine | Peptide serum — collagen support safe for your reactive skin | Peptide সিরাম — কোলাজেন সহায়তা, আপনার প্রতিক্রিয়াশীল ত্বকের জন্য নিরাপদ | |
| 121 |  | engine | Peptide serum — gentle collagen support | Peptide সিরাম — মৃদু কোলাজেন সহায়তা | |
| 122 |  | engine | Persistently tight and dry — water content is low across the board. Humectants come first. | সবসময় টানটান ও শুষ্ক — ত্বকে পানির পরিমাণ সব দিক থেকেই কম। হিউমেকট্যান্ট (যে উপাদান ত্বকে পানি টেনে আনে) আগে। | |
| 123 |  | engine | Phase 1 - Barrier Repair | ধাপ ১ - সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত | |
| 124 |  | engine | Phase 1 barrier repair stack — no actives, all barrier-safe. These rebuild your skin's foundation before anything else is introduced. | ধাপ ১-এর সুরক্ষা-স্তর মেরামতের পণ্যগুলো — কোনো অ্যাকটিভ উপাদান নেই, সবই সুরক্ষা-স্তরের (ব্যারিয়ার) জন্য নিরাপদ। অন্য কিছু শুরু করার আগে এগুলো আপনার ত্বকের ভিত্তি আবার গড়ে তোলে। | |
| 125 |  | engine | Phase 1 — Build Your Skin Foundation | ধাপ ১ — ত্বকের ভিত্তি গড়ুন | |
| 126 |  | engine | Phase 2 - First Active | ধাপ ২ - প্রথম অ্যাকটিভ উপাদান | |
| 127 |  | engine | Phase 2 — Treat Your Skin Concerns | ধাপ ২ — ত্বকের সমস্যার চিকিৎসা করুন | |
| 128 |  | engine | Phase 3 - Target Remaining Concerns | ধাপ ৩ - বাকি সমস্যাগুলোর দিকে মনোযোগ | |
| 129 |  | engine | Phase 3 is where your skin reaches its full potential. Once your concerns are stable, you can focus on enhancement — deeper glow, better texture, long-term anti-aging. When you are ready to define your skin goals, you can add them to your plan. | ধাপ ৩-এ আপনার ত্বক তার পূর্ণ সম্ভাবনায় পৌঁছায়। আপনার সমস্যাগুলো স্থিতিশীল হলে আপনি ত্বকের আরও উন্নতির দিকে মন দিতে পারেন — গভীর উজ্জ্বলতা, ভালো টেক্সচার, দীর্ঘমেয়াদি অ্যান্টি-এজিং। ত্বকের লক্ষ্য ঠিক করতে প্রস্তুত হলে সেগুলো আপনার পরিকল্পনায় যোগ করতে পারেন। | |
| 130 |  | engine | Phase 3 is your personal enhancement phase. Every goal below has a specific plan for how your routine supports it over time. | ধাপ ৩ আপনার নিজস্ব উন্নতির ধাপ। নিচের প্রতিটি লক্ষ্যের জন্য একটি নির্দিষ্ট পরিকল্পনা আছে — সময়ের সাথে আপনার রুটিন কীভাবে তাতে সহায়তা করবে। | |
| 131 |  | engine | Phase 3 — Pursue Your Skin Goals | ধাপ ৩ — ত্বকের লক্ষ্য অর্জন করুন | |
| 132 | CLINICAL | engine | Pigmentation is your primary concern. Bangladesh's UV Index reaches 9-11 from March-October — daily SPF is as important as any brightening ingredient you apply. | দাগ-ছোপ (পিগমেন্টেশন) আপনার প্রধান সমস্যা। মার্চ থেকে অক্টোবর বাংলাদেশে UV ইনডেক্স ৯-১১ পর্যন্ত পৌঁছায় — ত্বক উজ্জ্বল করার যেকোনো উপাদানের মতোই প্রতিদিন SPF ব্যবহার সমান গুরুত্বপূর্ণ। | |
| 133 | CLINICAL | engine | Please see a doctor promptly, and don't apply products on open, bleeding or oozing skin. | অনুগ্রহ করে দ্রুত ডাক্তার দেখান, এবং খোলা, রক্ত পড়া বা রস বের হওয়া ত্বকে কোনো পণ্য লাগাবেন না। | |
| 134 |  | engine | Possible dehydration (not sleep) | সম্ভবত ত্বকে পানির ঘাটতি (ঘুমের কারণে নয়) | |
| 135 |  | engine | Prevents UV-induced melanin overproduction and collagen breakdown | UV-জনিত অতিরিক্ত মেলানিন তৈরি এবং কোলাজেন ভেঙে যাওয়া প্রতিরোধ করে | |
| 136 |  | engine | Prevents further damage | আরও ক্ষতি প্রতিরোধ করে | |
| 137 |  | engine | Protects skin while it is being assessed | মূল্যায়ন চলার সময় ত্বককে সুরক্ষা দেয় | |
| 138 |  | engine | Pulls water into the skin and holds it. Apply while skin is still slightly damp for best absorption. | ত্বকে পানি টেনে এনে ধরে রাখে। ভালোভাবে শোষণের জন্য ত্বক হালকা ভেজা থাকতেই লাগান। | |
| 139 | CLINICAL | engine | Raw garlic directly on skin (can cause chemical burns) | কাঁচা রসুন সরাসরি ত্বকে (রাসায়নিক পোড়া ঘটাতে পারে) | |
| 140 |  | engine | Rebuild lipid barrier | লিপিড (চর্বিজাত) সুরক্ষা-স্তর আবার গড়ে তোলা | |
| 141 |  | engine | Removes oil without stripping. Phase 2 will introduce the active cleanser. | ত্বকের প্রাকৃতিক আর্দ্রতা না সরিয়ে তেল পরিষ্কার করে। ধাপ ২-এ অ্যাকটিভ উপাদানযুক্ত ক্লেনজার শুরু হবে। | |
| 142 |  | engine | Removes residue without disrupting barrier | সুরক্ষা-স্তর (ব্যারিয়ার) নষ্ট না করে ত্বকে লেগে থাকা অবশিষ্টাংশ পরিষ্কার করে | |
| 143 |  | engine | Restores water content without adding heaviness to oily skin. | তৈলাক্ত ত্বকে ভারী ভাব না এনে ত্বকে পানির পরিমাণ ফিরিয়ে আনে। | |
| 144 | CLINICAL | engine | Retinol 0.025% — start 2x/week, increase gradually. Never daytime. | Retinol 0.025% — সপ্তাহে ২ বার দিয়ে শুরু করুন, ধীরে ধীরে বাড়ান। কখনো দিনের বেলায় নয়। | |
| 145 | CLINICAL | engine | Retinol is not in this routine because your night routine already has a salicylic acid toner, and using both on the same night raises the risk of irritation and dark marks. If you want retinol, use it on nights you skip the salicylic acid toner. | এই রুটিনে Retinol নেই, কারণ আপনার রাতের রুটিনে ইতিমধ্যে একটি Salicylic Acid টোনার আছে, এবং একই রাতে দুটো ব্যবহার করলে জ্বালা ও কালো দাগের ঝুঁকি বাড়ে। Retinol ব্যবহার করতে চাইলে যে রাতগুলোতে Salicylic Acid টোনার ব্যবহার করেন না, সেই রাতগুলোতে ব্যবহার করুন। | |
| 146 | CLINICAL | engine | SPF 30 to 50 — the last step every single morning | SPF 30 থেকে 50 — প্রতিদিন সকালের শেষ ধাপ | |
| 147 | CLINICAL | engine | SPF 30-50 — every morning | SPF 30-50 — প্রতিদিন সকালে | |
| 148 | CLINICAL | engine | SPF 30-50 — last step every morning, most important anti-aging and anti-pigmentation product | SPF 30-50 — প্রতিদিন সকালের শেষ ধাপ, সবচেয়ে গুরুত্বপূর্ণ অ্যান্টি-এজিং ও দাগ-ছোপ (পিগমেন্টেশন) প্রতিরোধী পণ্য | |
| 149 | CLINICAL | engine | SPF 50 PA++++ — mandatory for your sun exposure level. Reapply every 2 hours outdoors. | SPF 50 PA++++ — আপনি যতটা রোদে থাকেন, তাতে এটি বাধ্যতামূলক। বাইরে থাকলে প্রতি ২ ঘণ্টা পরপর আবার লাগান। | |
| 150 | CLINICAL | engine | SPF is not optional. UV damage undoes every other step in this routine. | SPF ঐচ্ছিক নয়। UV-র ক্ষতি এই রুটিনের বাকি সব ধাপের উপকার নষ্ট করে দেয়। | |
| 151 | CLINICAL | engine | Salicylic Acid | Salicylic Acid | |
| 152 |  | engine | Same gentle milk cleanser | একই মৃদু মিল্ক ক্লেনজার | |
| 153 |  | engine | Seals in actives and maintains barrier hydration | অ্যাকটিভ উপাদানের পরে লাগানো হয় — আর্দ্রতা আটকে রাখে ও সুরক্ষা-স্তরের (ব্যারিয়ার) আর্দ্রতা বজায় রাখে | |
| 154 | CLINICAL | engine | See a dermatologist first. Once they have looked at your skin, come back and redo the analysis to get treatment steps that fit their advice. | আগে একজন চর্মরোগ বিশেষজ্ঞ দেখান। তিনি আপনার ত্বক দেখার পর ফিরে এসে আবার বিশ্লেষণটি করুন, যাতে তাঁর পরামর্শের সাথে মিলিয়ে চিকিৎসার ধাপ পান। | |
| 155 |  | engine | Sensitivity-safe; no conflict with barrier repair ingredients | সংবেদনশীল ত্বকের জন্য নিরাপদ; সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতের উপাদানগুলোর সাথে কোনো দ্বন্দ্ব নেই | |
| 156 |  | engine | Since no major concerns were detected, Phase 2 focuses on maintenance and prevention. | যেহেতু বড় কোনো সমস্যা পাওয়া যায়নি, ধাপ ২ রক্ষণাবেক্ষণ ও প্রতিরোধে মনোযোগ দেয়। | |
| 157 |  | engine | Skin is very oily 3 hours after washing — strong oily signal (weight: 3) | মুখ ধোয়ার ৩ ঘণ্টা পর ত্বক খুব তৈলাক্ত — তৈলাক্ত ত্বকের জোরালো লক্ষণ (গুরুত্ব: ৩) | |
| 158 |  | engine | Skin repairs itself overnight. A richer ceramide formula supports that process. | রাতে ত্বক নিজেকে মেরামত করে। আরও ঘন Ceramide ফর্মুলা সেই প্রক্রিয়ায় সহায়তা করে। | |
| 159 |  | engine | Skin stays dry hours after washing — dry skin confirmed (weight: 3) | মুখ ধোয়ার কয়েক ঘণ্টা পরেও ত্বক শুষ্ক থাকে — শুষ্ক ত্বক নিশ্চিত (গুরুত্ব: ৩) | |
| 160 |  | engine | Sleep deprivation is actively affecting your skin — it reduces collagen repair, increases inflammation, and worsens dark circles. The routine alone cannot fully compensate. | ঘুমের ঘাটতি সক্রিয়ভাবে আপনার ত্বকের ওপর প্রভাব ফেলছে — এটি কোলাজেন মেরামত কমায়, প্রদাহ বাড়ায় এবং চোখের নিচে কালি আরও বাড়ায়। শুধু রুটিন দিয়ে এটি পুরোপুরি পূরণ করা যায় না। | |
| 161 |  | engine | Slightly richer moisturizer at night | রাতে একটু বেশি ঘন ময়েশ্চারাইজার | |
| 162 |  | engine | Slightly richer water-gel moisturizer with Ceramides | Ceramide যুক্ত একটু বেশি ঘন ওয়াটার-জেল ময়েশ্চারাইজার | |
| 163 |  | engine | Slightly richer water-gel moisturizer with Ceramides at night | রাতে Ceramide যুক্ত একটু বেশি ঘন ওয়াটার-জেল ময়েশ্চারাইজার | |
| 164 | CLINICAL | engine | Some acne scars are small dips or holes in the skin. Creams and serums can't fill these in, so this routine won't make them go away. A skin doctor (dermatologist) has treatments that can help. Please don't try needles or derma-rollers at home. Your routine can still fade dark marks and help stop new scars. | ব্রণের কিছু ক্ষতচিহ্ন (স্কার) ত্বকে ছোট খাঁজ বা গর্তের মতো হয়। ক্রিম ও সিরাম এগুলো ভরাট করতে পারে না, তাই এই রুটিনে এগুলো চলে যাবে না। একজন ত্বকের ডাক্তারের (চর্মরোগ বিশেষজ্ঞ) কাছে এমন চিকিৎসা আছে যা সাহায্য করতে পারে। অনুগ্রহ করে বাড়িতে সুই বা ডার্মা-রোলার ব্যবহার করবেন না। আপনার রুটিন তবুও কালো দাগ ফিকে করতে এবং নতুন ক্ষতচিহ্ন হওয়া ঠেকাতে সাহায্য করতে পারে। | |
| 165 |  | engine | Some of your skin goals can start alongside Phase 2 treatment. Others will begin once your concerns are fully stable. Your full goal roadmap is below — each one with a clear timeline. | আপনার ত্বকের কিছু লক্ষ্য ধাপ ২-এর চিকিৎসার পাশাপাশি শুরু হতে পারে। বাকিগুলো শুরু হবে আপনার সমস্যাগুলো পুরোপুরি স্থিতিশীল হলে। নিচে আপনার সম্পূর্ণ লক্ষ্য-পরিকল্পনা আছে — প্রতিটির স্পষ্ট সময়সূচিসহ। | |
| 166 |  | engine | Some oily signals detected despite dry classification — you may be experiencing barrier-related shine rather than true oil production. | শুষ্ক ত্বক হিসেবে চিহ্নিত হলেও কিছু তৈলাক্ত লক্ষণ পাওয়া গেছে — আপনার চকচকে ভাব হয়তো আসল তেল তৈরির কারণে নয়, বরং সুরক্ষা-স্তরের (ব্যারিয়ার) সমস্যার কারণে। | |
| 167 | CLINICAL | engine | Something you described should be checked by a dermatologist. Until then, keep to the gentle basics below: a mild cleanser, a moisturiser and sunscreen, with no actives. | আপনার বর্ণনার একটি বিষয় চর্মরোগ বিশেষজ্ঞকে দিয়ে পরীক্ষা করানো উচিত। ততদিন নিচের মৃদু মৌলিক ধাপগুলো মেনে চলুন: একটি মৃদু ক্লেনজার, একটি ময়েশ্চারাইজার ও সানস্ক্রিন, কোনো অ্যাকটিভ উপাদান ছাড়া। | |
| 168 |  | engine | Stabilize your skin barrier before introducing any actives. No exceptions. | কোনো অ্যাকটিভ উপাদান শুরু করার আগে ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) স্থিতিশীল করুন। কোনো ব্যতিক্রম নেই। | |
| 169 |  | engine | Still fragrance-free | এখনো সুগন্ধিমুক্ত | |
| 170 |  | engine | Strong reactions combined with an existing product routine suggests acquired sensitivity — likely from over-exfoliation or product overload. This is reversible. | আগে থেকে চলা পণ্যের রুটিনের সাথে তীব্র প্রতিক্রিয়া অর্জিত সংবেদনশীলতার ইঙ্গিত দেয় — সম্ভবত অতিরিক্ত এক্সফোলিয়েশন (মরা চামড়া তোলা) বা অতিরিক্ত পণ্য ব্যবহারের কারণে। এটি আগের অবস্থায় ফেরানো যায়। | |
| 171 |  | engine | Sun damage | রোদে ক্ষতি | |
| 172 |  | engine | T-zone oiliness detected at 3 hours — combination or dehydrated oily indicator | ৩ ঘণ্টা পরে T-জোনে তৈলাক্ত ভাব পাওয়া গেছে — মিশ্র (কম্বিনেশন) ত্বক বা পানির ঘাটতিযুক্ত তৈলাক্ত ত্বকের লক্ষণ | |
| 173 |  | engine | The bridge ingredient — simultaneously treats acne, pigmentation, and barrier without conflicting with either concern. Introduced only after Phase 1 is complete. | "সেতু" উপাদান — কোনো সমস্যার সাথে দ্বন্দ্ব না করে একসাথে ব্রণ, দাগ-ছোপ (পিগমেন্টেশন) ও সুরক্ষা-স্তরের (ব্যারিয়ার) চিকিৎসা করে। ধাপ ১ শেষ হওয়ার পরেই কেবল শুরু করা হয়। | |
| 174 |  | engine | The tightness after washing is NOT dryness — it is your skin lacking water while still overproducing oil. These are two separate systems that need separate treatment. | মুখ ধোয়ার পরের টানটান ভাব শুষ্কতা নয় — এর মানে আপনার ত্বকে পানির ঘাটতি আছে, অথচ তেল তখনও বেশি তৈরি হচ্ছে। এগুলো দুটি আলাদা ব্যবস্থা, যাদের আলাদা চিকিৎসা দরকার। | |
| 175 |  | engine | These recommendations are based on your behavioral answers and age profile, not your selected concerns. | এই পরামর্শগুলো আপনার বেছে নেওয়া সমস্যার ভিত্তিতে নয়, বরং আপনার অভ্যাস-সংক্রান্ত উত্তর ও বয়সের ভিত্তিতে। | |
| 176 |  | engine | This goal is delayed because your skin currently has: | এই লক্ষ্যটি পিছিয়ে রাখা হয়েছে, কারণ আপনার ত্বকে বর্তমানে আছে: | |
| 177 |  | engine | This phase targets your main concerns: | এই ধাপ আপনার প্রধান সমস্যাগুলোকে লক্ষ্য করে: | |
| 178 |  | engine | Tight after wash + oily after hours = dehydrated oily skin pattern detected | ধোয়ার পর টানটান + কয়েক ঘণ্টা পর তৈলাক্ত = পানির ঘাটতিযুক্ত তৈলাক্ত ত্বকের ধরন পাওয়া গেছে | |
| 179 |  | engine | Tight right after washing but normalizes within hours — your skin loses surface water immediately after cleansing but self-regulates. Apply a humectant serum to damp skin within 60 seconds of washing. | মুখ ধোয়ার ঠিক পরে টানটান লাগে, কিন্তু কয়েক ঘণ্টার মধ্যে স্বাভাবিক হয়ে যায় — পরিষ্কারের ঠিক পরে আপনার ত্বক ওপরের স্তরের পানি হারায়, কিন্তু নিজে থেকেই ভারসাম্য ফিরিয়ে আনে। মুখ ধোয়ার ৬০ সেকেন্ডের মধ্যে হালকা ভেজা ত্বকে একটি হিউমেকট্যান্ট (পানি টেনে আনা) সিরাম লাগান। | |
| 180 |  | engine | Tight right after washing but oily within hours — classic dehydrated oily skin. Your skin lacks water and overproduces oil to compensate. These are two separate systems. | মুখ ধোয়ার ঠিক পরে টানটান, কিন্তু কয়েক ঘণ্টার মধ্যে তৈলাক্ত — পানির ঘাটতিযুক্ত তৈলাক্ত ত্বকের পরিচিত লক্ষণ। আপনার ত্বকে পানির ঘাটতি আছে এবং তা পূরণ করতে ত্বক বেশি তেল তৈরি করে। এগুলো দুটি আলাদা ব্যবস্থা। | |
| 181 |  | engine | Toothpaste (contains SLS and menthol — both irritating) | টুথপেস্ট (এতে SLS ও মেনথল থাকে — দুটোই জ্বালা সৃষ্টি করে) | |
| 182 | CLINICAL | engine | Tranexamic Acid | Tranexamic Acid | |
| 183 | CLINICAL | engine | Tranexamic Acid 3-5% — melanin inhibition (highly effective for Bangladesh skin tones) | Tranexamic Acid 3-5% — মেলানিন তৈরি কমায় (বাংলাদেশিদের ত্বকের রঙে খুব কার্যকর) | |
| 184 |  | engine | Treats acne and pigmentation, safe for dry and sensitive skin | ব্রণ ও দাগ-ছোপের (পিগমেন্টেশন) চিকিৎসা করে, শুষ্ক ও সংবেদনশীল ত্বকের জন্য নিরাপদ | |
| 185 |  | engine | Visible pores combined with persistent oiliness indicates active congestion — sebum is not clearing efficiently from pores. | বড় দেখা লোমকূপের সাথে স্থায়ী তৈলাক্ত ভাব সক্রিয়ভাবে লোমকূপ বন্ধ হওয়ার ইঙ্গিত দেয় — সিবাম (ত্বকের তেল) লোমকূপ থেকে ঠিকমতো বের হচ্ছে না। | |
| 186 | CLINICAL | engine | Vitamin C 10% serum — antioxidant brightening (morning + SPF always) | Vitamin C 10% সিরাম — অ্যান্টিঅক্সিডেন্ট, ত্বক উজ্জ্বল করে (সকালে + সবসময় SPF সহ) | |
| 187 |  | engine | Water-based gel moisturizer with Glycerin | Glycerin যুক্ত পানি-ভিত্তিক জেল ময়েশ্চারাইজার | |
| 188 |  | engine | Week 12 onward | ১২তম সপ্তাহ থেকে | |
| 189 |  | engine | Weeks 1 to 2 | ১ থেকে ২ সপ্তাহ | |
| 190 |  | engine | Weeks 1 to 3 | ১ থেকে ৩ সপ্তাহ | |
| 191 |  | engine | Weeks 1 to 6 | ১ থেকে ৬ সপ্তাহ | |
| 192 |  | engine | Weeks 1-6 | ১-৬ সপ্তাহ | |
| 193 |  | engine | Weeks 12+ | ১২+ সপ্তাহ | |
| 194 |  | engine | Weeks 3 to 12 | ৩ থেকে ১২ সপ্তাহ | |
| 195 |  | engine | Weeks 6 to 12 | ৬ থেকে ১২ সপ্তাহ | |
| 196 |  | engine | Weeks 6-12 | ৬-১২ সপ্তাহ | |
| 197 |  | engine | You did not select any concerns but behavioral answers point to several. Results are based on your behavioral signals — review carefully. | আপনি কোনো সমস্যা বেছে নেননি, কিন্তু আপনার অভ্যাস-সংক্রান্ত উত্তর কয়েকটি সমস্যার দিকে ইঙ্গিত করে। ফলাফল আপনার উত্তরের লক্ষণের ভিত্তিতে তৈরি — মনোযোগ দিয়ে দেখে নিন। | |
| 198 | CLINICAL | engine | You indicated no specific concerns — however, your skin's reactivity required a phased approach for medical reasons. Azelaic Acid in Phase 3 is included for skin stability, not because of a concern you selected. | আপনি নির্দিষ্ট কোনো সমস্যার কথা বলেননি — তবে আপনার ত্বকের প্রতিক্রিয়াশীলতার কারণে চিকিৎসাগত কারণে ধাপে ধাপে এগোনো প্রয়োজন হয়েছে। ধাপ ৩-এ Azelaic Acid রাখা হয়েছে ত্বকের স্থিতিশীলতার জন্য, আপনার বেছে নেওয়া কোনো সমস্যার কারণে নয়। | |
| 199 |  | engine | You indicated no specific concerns — this routine focuses on prevention, protection, and maintaining your skin's current health. | আপনি নির্দিষ্ট কোনো সমস্যার কথা বলেননি — এই রুটিন প্রতিরোধ, সুরক্ষা এবং ত্বকের বর্তমান সুস্থতা বজায় রাখার ওপর জোর দেয়। | |
| 200 |  | engine | You report adequate sleep but dullness is high — the cause is likely dehydration or sun damage, not lifestyle. The routine addresses this directly. | আপনি পর্যাপ্ত ঘুমের কথা বলেছেন, কিন্তু নিস্তেজ ভাব বেশি — কারণটি সম্ভবত ত্বকে পানির ঘাটতি বা রোদে ক্ষতি, জীবনযাপন নয়। রুটিন সরাসরি এর সমাধান করে। | |
| 201 |  | engine | You said dark marks tend to stay for months after a spot heals. Daily sunscreen keeps marks from getting darker and helps them fade sooner, and gentle actives at low strength are less likely to leave new marks than strong ones. | আপনি বলেছেন, ব্রণ সেরে যাওয়ার পরও কালো দাগ কয়েক মাস থেকে যায়। প্রতিদিন সানস্ক্রিন ব্যবহার দাগকে আরও গাঢ় হতে দেয় না এবং দ্রুত ফিকে হতে সাহায্য করে, আর কম শক্তির মৃদু অ্যাকটিভ উপাদানে জোরালোগুলোর চেয়ে নতুন দাগ পড়ার সম্ভাবনা কম। | |
| 202 |  | engine | You selected dry patches — your skin's oily behavior suggests this is dehydration rather than true dryness. Niacinamide in your routine strengthens the skin barrier and addresses both conditions. Glycerin provides gentle hydration safe for oily skin. | আপনি শুষ্ক ছোপ বেছে নিয়েছেন — আপনার ত্বকের তৈলাক্ত আচরণ বলছে এটি প্রকৃত শুষ্কতা নয়, বরং ত্বকে পানির ঘাটতি। আপনার রুটিনের Niacinamide ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মজবুত করে এবং দুই অবস্থারই সমাধান করে। Glycerin মৃদু আর্দ্রতা দেয়, যা তৈলাক্ত ত্বকের জন্য নিরাপদ। | |
| 203 |  | engine | You selected excess oil — Niacinamide in Phase 2 directly regulates sebum production while being gentle enough for your reactive skin. Sebum improvement is expected from week 6 to 8. | আপনি অতিরিক্ত তেল বেছে নিয়েছেন — ধাপ ২-এর Niacinamide সরাসরি সিবাম (ত্বকের তেল) তৈরি নিয়ন্ত্রণ করে এবং আপনার প্রতিক্রিয়াশীল ত্বকের জন্যও যথেষ্ট মৃদু। ৬ থেকে ৮ সপ্তাহের মধ্যে সিবামের উন্নতি আশা করা যায়। | |
| 204 |  | engine | You selected excess oil — your skin's current reactivity means oil-control actives could cause a flare right now. Niacinamide (introduced in Phase 2) regulates sebum while being gentle enough for reactive skin. You will see oil improvement from week 6-8. | আপনি অতিরিক্ত তেল বেছে নিয়েছেন — আপনার ত্বক এখন প্রতিক্রিয়াশীল, তাই তেল নিয়ন্ত্রণের অ্যাকটিভ উপাদান এই মুহূর্তে সমস্যা হঠাৎ বাড়িয়ে দিতে পারে (ফ্লেয়ার)। Niacinamide (ধাপ ২-এ শুরু হয়) সিবাম নিয়ন্ত্রণ করে এবং প্রতিক্রিয়াশীল ত্বকের জন্যও যথেষ্ট মৃদু। ৬-৮ সপ্তাহ থেকে আপনি তেলের উন্নতি দেখবেন। | |
| 205 |  | engine | You selected oily skin but answers indicate dry skin. The shine may be from a damaged barrier rather than true oil production. | আপনি তৈলাক্ত ত্বক বেছে নিয়েছেন, কিন্তু উত্তরগুলো শুষ্ক ত্বকের ইঙ্গিত দেয়। চকচকে ভাবটি হয়তো আসল তেল তৈরির কারণে নয়, বরং ক্ষতিগ্রস্ত সুরক্ষা-স্তরের (ব্যারিয়ার) কারণে। | |
| 206 |  | engine | Your answers show an unusual pattern — oily right after washing but dry or tight within hours. This may indicate dehydrated combination skin, or the oily sensation right after washing may be from your cleanser rather than genuine sebum. Try switching to a gentler cleanser and observe whether the pattern changes. | আপনার উত্তরে একটি অস্বাভাবিক ধরন দেখা যাচ্ছে — মুখ ধোয়ার ঠিক পরে তৈলাক্ত, কিন্তু কয়েক ঘণ্টার মধ্যে শুষ্ক বা টানটান। এটি পানির ঘাটতিযুক্ত মিশ্র (কম্বিনেশন) ত্বকের ইঙ্গিত হতে পারে, অথবা ধোয়ার ঠিক পরের তৈলাক্ত অনুভূতি আসল সিবাম থেকে নয়, আপনার ক্লেনজার থেকে হতে পারে। আরও মৃদু একটি ক্লেনজার ব্যবহার করে দেখুন এবং লক্ষ করুন ধরনটি বদলায় কি না। | |
| 207 |  | engine | Your barrier appears sensitized — likely from product overload or over-exfoliation rather than genetic sensitivity. This is reversible with a consistent gentle approach. | আপনার সুরক্ষা-স্তর (ব্যারিয়ার) সংবেদনশীল হয়ে পড়েছে বলে মনে হচ্ছে — সম্ভবত বংশগত সংবেদনশীলতা নয়, বরং অতিরিক্ত পণ্য ব্যবহার বা অতিরিক্ত এক্সফোলিয়েশনের (মরা চামড়া তোলা) কারণে। নিয়মিত মৃদু যত্নে এটি আগের অবস্থায় ফেরানো যায়। | |
| 208 |  | engine | Your barrier is sensitive right now. A harsh cleanser will set back recovery. | আপনার সুরক্ষা-স্তর (ব্যারিয়ার) এখন সংবেদনশীল। কড়া ক্লেনজার সেরে ওঠাকে পিছিয়ে দেবে। | |
| 209 |  | engine | Your breakouts appear barrier-damage driven rather than sebum-driven — an important distinction. Standard acne treatments would make this worse. Barrier repair comes first. | আপনার ব্রণ সিবামের কারণে নয়, বরং সুরক্ষা-স্তরের (ব্যারিয়ার) ক্ষতির কারণে হচ্ছে বলে মনে হচ্ছে — এটি একটি গুরুত্বপূর্ণ পার্থক্য। সাধারণ ব্রণের চিকিৎসা এতে অবস্থা আরও খারাপ করবে। আগে সুরক্ষা-স্তর মেরামত। | |
| 210 |  | engine | Your photo shows less shine than you described. A photo can't show oil that builds up over a few hours, so check your after-hours answer. | আপনি যা বলেছেন, আপনার ছবিতে তার চেয়ে কম চকচকে ভাব দেখা যাচ্ছে। কয়েক ঘণ্টায় জমা হওয়া তেল ছবিতে দেখা যায় না, তাই কয়েক ঘণ্টা পরের প্রশ্নে আপনার উত্তরটি আবার দেখে নিন। | |
| 211 |  | engine | Your photo shows more redness than you described. | আপনি যা বলেছেন, আপনার ছবিতে তার চেয়ে বেশি লালচে ভাব দেখা যাচ্ছে। | |
| 212 |  | engine | Your photo shows more shine than you described. | আপনি যা বলেছেন, আপনার ছবিতে তার চেয়ে বেশি চকচকে ভাব দেখা যাচ্ছে। | |
| 213 | CLINICAL | engine | Your photo shows some redness. Patch-test each new product on a small area for a few days, start any active ingredient two or three nights a week, and stop it if your skin stings or turns red. | আপনার ছবিতে কিছুটা লালচে ভাব দেখা যাচ্ছে। প্রতিটি নতুন পণ্য কয়েক দিন ত্বকের ছোট একটি জায়গায় প্যাচ টেস্ট করুন, যেকোনো অ্যাকটিভ উপাদান সপ্তাহে দুই বা তিন রাত দিয়ে শুরু করুন, এবং ত্বকে চিনচিন করলে বা লাল হয়ে গেলে তা বন্ধ করুন। | |
| 214 |  | engine | Your photo's readings are shown, but on their own they don't add active ingredients until the camera check has been tested on more skin tones. | আপনার ছবির রিডিং দেখানো হয়েছে, তবে ক্যামেরা যাচাই আরও বিভিন্ন ত্বকের রঙে পরীক্ষা না হওয়া পর্যন্ত শুধু এগুলোর ভিত্তিতে কোনো অ্যাকটিভ উপাদান যোগ করা হয় না। | |
| 215 |  | engine | Your plan is phased: barrier repair and your current concerns come first. This goal will become the focus of Phase 3 once your skin is stable. | আপনার পরিকল্পনা ধাপে ধাপে সাজানো: সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত ও আপনার বর্তমান সমস্যাগুলো আগে। ত্বক স্থিতিশীল হলে এই লক্ষ্যটি ধাপ ৩-এর মূল মনোযোগ হবে। | |
| 216 |  | engine | Your plan starts gently and adds stronger ingredients one phase at a time. | আপনার পরিকল্পনা মৃদুভাবে শুরু হয় এবং এক এক ধাপে আরও জোরালো উপাদান যোগ করে। | |
| 217 |  | engine | Your pores show active congestion — sebum is not clearing efficiently, which contributes to both blackheads and breakout risk. | আপনার লোমকূপে তেল-ময়লা জমে আছে — সিবাম ঠিকমতো বের হচ্ছে না, যা ব্ল্যাকহেড ও ব্রণের ঝুঁকি দুটোই বাড়ায়। | |
| 218 |  | engine | Your routine has 3 phases over 12+ weeks. Each phase has a specific purpose — do not rush ahead. | আপনার রুটিনে ১২+ সপ্তাহে ৩টি ধাপ আছে। প্রতিটি ধাপের নির্দিষ্ট উদ্দেশ্য আছে — তাড়াহুড়ো করে এগিয়ে যাবেন না। | |
| 219 |  | engine | Your skin appears balanced: comfortable after washing, no midday shine and no flaking. That is less common in Bangladesh's humid, high-UV environment, so protection is your main job. | আপনার ত্বক ভারসাম্যপূর্ণ বলে মনে হচ্ছে: ধোয়ার পর আরামদায়ক, দুপুরে চকচকে ভাব নেই এবং চামড়া ওঠে না। বাংলাদেশের আর্দ্র, উচ্চ-UV পরিবেশে এটি তুলনামূলক কম দেখা যায়, তাই সুরক্ষাই আপনার প্রধান কাজ। | |
| 220 |  | engine | Your skin appears relatively balanced — less common in Bangladesh's humid, high-UV environment. | আপনার ত্বক তুলনামূলকভাবে ভারসাম্যপূর্ণ বলে মনে হচ্ছে — বাংলাদেশের আর্দ্র, উচ্চ-UV পরিবেশে এটি তুলনামূলক কম দেখা যায়। | |
| 221 |  | engine | Your skin barrier needs repair first — actives on irritated skin make things worse, not better. | আপনার ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) আগে মেরামত দরকার — জ্বালাযুক্ত ত্বকে অ্যাকটিভ উপাদান অবস্থা ভালো নয়, আরও খারাপ করে। | |
| 222 |  | engine | Your skin behaves differently across zones — oilier in the T-zone and drier or balanced on the cheeks. This is the most common skin type in Bangladesh's climate. | আপনার ত্বক বিভিন্ন জায়গায় ভিন্ন আচরণ করে — T-জোনে বেশি তৈলাক্ত এবং গালে শুষ্ক বা ভারসাম্যপূর্ণ। বাংলাদেশের আবহাওয়ায় এটিই সবচেয়ে সাধারণ ত্বকের ধরন। | |
| 223 |  | engine | Your skin consistently produces excess sebum throughout the day. This is a structural characteristic of your skin type, not caused by diet or habits alone. | আপনার ত্বক সারাদিন ধরে নিয়মিত অতিরিক্ত সিবাম (ত্বকের তেল) তৈরি করে। এটি আপনার ত্বকের ধরনের একটি গঠনগত বৈশিষ্ট্য, শুধু খাবার বা অভ্যাসের কারণে নয়। | |
| 224 |  | engine | Your skin goals are in the plan — they are waiting for the right moment. Phase 1 and 2 are clearing the path. Once the active concerns are stable, each goal below becomes the focus. This is not delay — this is the correct order. | আপনার ত্বকের লক্ষ্যগুলো পরিকল্পনায় আছে — সঠিক সময়ের অপেক্ষায়। ধাপ ১ ও ২ পথ পরিষ্কার করছে। সক্রিয় সমস্যাগুলো স্থিতিশীল হলে নিচের প্রতিটি লক্ষ্য মূল মনোযোগ হবে। এটি দেরি নয় — এটাই সঠিক ক্রম। | |
| 225 |  | engine | Your skin has concerns that conflict with each other at the ingredient level — treating them at the same time would make both worse. Phase 1 is the most important phase for you. It builds the foundation that makes Phase 2 treatment safe and effective. Do not rush ahead — the results in Phase 3 will be significantly better because of the patience you show in Phase 1. | আপনার ত্বকের সমস্যাগুলো উপাদানের স্তরে একে অপরের সাথে দ্বন্দ্বপূর্ণ — একসাথে চিকিৎসা করলে দুটোই আরও খারাপ হবে। আপনার জন্য ধাপ ১-ই সবচেয়ে গুরুত্বপূর্ণ ধাপ। এটি এমন ভিত্তি গড়ে যা ধাপ ২-এর চিকিৎসাকে নিরাপদ ও কার্যকর করে। তাড়াহুড়ো করে এগোবেন না — ধাপ ১-এ আপনার ধৈর্যের কারণে ধাপ ৩-এর ফল অনেক ভালো হবে। | |
| 226 |  | engine | Your skin has conflicting concerns — rushing actives will make things worse. | আপনার ত্বকের সমস্যাগুলো পরস্পরবিরোধী — তাড়াহুড়ো করে অ্যাকটিভ উপাদান শুরু করলে অবস্থা আরও খারাপ হবে। | |
| 227 | CLINICAL | engine | Your skin is currently reactive. This means it cannot handle any active ingredients yet — they would cause irritation before they could help. Phase 1 focuses entirely on calming your skin and repairing its natural barrier. Once the barrier is stable and your skin stops reacting to gentle products, Phase 2 begins with the safest possible active first. | আপনার ত্বক এখন প্রতিক্রিয়াশীল। এর মানে এটি এখনো কোনো অ্যাকটিভ উপাদান সহ্য করতে পারবে না — উপকার করার আগেই সেগুলো জ্বালা সৃষ্টি করবে। ধাপ ১ পুরোপুরি আপনার ত্বক শান্ত করা ও এর প্রাকৃতিক সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতে মনোযোগ দেয়। সুরক্ষা-স্তর স্থিতিশীল হলে এবং মৃদু পণ্যে আপনার ত্বক প্রতিক্রিয়া দেখানো বন্ধ করলে, ধাপ ২ শুরু হয় সবচেয়ে নিরাপদ অ্যাকটিভ উপাদানটি দিয়ে। | |
| 228 |  | engine | Your skin is oily but dehydrated. A stripping cleanser makes both worse. | আপনার ত্বক তৈলাক্ত, কিন্তু এতে পানির ঘাটতি আছে। ত্বকের তেল-আর্দ্রতা সরিয়ে ফেলা কড়া ক্লেনজার দুটোই আরও খারাপ করে। | |
| 229 |  | engine | Your skin is showing dehydration signals — it lacks water, not just oil. Phase 1 restores that water content before anything else. Dehydration is the fastest concern to fix — most people notice a difference within 1 to 2 weeks of consistent hydration. Once your skin is properly hydrated, Phase 2 treatment becomes more effective. | আপনার ত্বকে পানির ঘাটতির লক্ষণ দেখা যাচ্ছে — এতে শুধু তেলের নয়, পানির অভাব আছে। অন্য কিছুর আগে ধাপ ১ সেই পানির পরিমাণ ফিরিয়ে আনে। ত্বকে পানির ঘাটতি সবচেয়ে দ্রুত ঠিক হওয়া সমস্যা — নিয়মিত আর্দ্রতা দিলে বেশিরভাগ মানুষ ১ থেকে ২ সপ্তাহের মধ্যে পার্থক্য টের পান। ত্বক ঠিকমতো আর্দ্র হলে ধাপ ২-এর চিকিৎসা আরও কার্যকর হয়। | |
| 230 |  | engine | Your skin is stable and concerns are controlled. Phase 3 is about enhancement — glow, texture, long-term strength. This phase has no end date. It is your ongoing skin care practice. | আপনার ত্বক স্থিতিশীল এবং সমস্যাগুলো নিয়ন্ত্রণে। ধাপ ৩ হলো আরও উন্নতির জন্য — উজ্জ্বলতা, টেক্সচার, দীর্ঘমেয়াদি মজবুতি। এই ধাপের কোনো শেষ তারিখ নেই। এটি আপনার চলমান ত্বকের যত্নের অভ্যাস। | |
| 231 |  | engine | Your skin is stable. Now treatment begins. Phase 2 introduces active ingredients one at a time — following medical logic, not all at once. | আপনার ত্বক স্থিতিশীল। এখন চিকিৎসা শুরু। ধাপ ২-এ অ্যাকটিভ উপাদান একটি একটি করে শুরু করা হয় — চিকিৎসাগত যুক্তি মেনে, সব একসাথে নয়। | |
| 232 |  | engine | Your skin produces excess oil throughout the day but shows clear signs of water dehydration underneath — a very common condition called dehydrated oily skin. | আপনার ত্বক সারাদিন অতিরিক্ত তেল তৈরি করে, কিন্তু ভেতরে ভেতরে পানির ঘাটতির স্পষ্ট লক্ষণ দেখা যায় — এটি খুব সাধারণ একটি অবস্থা, যাকে বলে পানির ঘাটতিযুক্ত তৈলাক্ত ত্বক। | |
| 233 |  | engine | Your skin produces less natural oil than average and shows signs of moisture barrier weakness. Hydration and barrier repair are your non-negotiable foundation. | আপনার ত্বক গড়ের চেয়ে কম প্রাকৃতিক তেল তৈরি করে এবং আর্দ্রতা-সুরক্ষা-স্তর (ব্যারিয়ার) দুর্বল হওয়ার লক্ষণ দেখায়। আর্দ্রতা ও সুরক্ষা-স্তর মেরামত আপনার অপরিহার্য ভিত্তি। | |
| 234 |  | engine | Your skin type is a best guess, because you weren't sure how your skin feels after washing or later in the day. | আপনার ত্বকের ধরনটি একটি আনুমানিক ধারণা, কারণ মুখ ধোয়ার পরে বা দিনের পরের দিকে আপনার ত্বক কেমন লাগে সে বিষয়ে আপনি নিশ্চিত ছিলেন না। | |
| 235 |  | engine | Your skin will feel more comfortable and less reactive. Dryness and tightness reduce. Oiliness may still be present. Do not add any new products during this phase. | আপনার ত্বক আরও আরামদায়ক লাগবে এবং কম প্রতিক্রিয়া দেখাবে। শুষ্কতা ও টানটান ভাব কমে। তৈলাক্ত ভাব তখনও থাকতে পারে। এই ধাপে কোনো নতুন পণ্য যোগ করবেন না। | |
| 236 |  | engine | Your skin's reactivity is the main limiting factor right now. Every recommendation is filtered through this — nothing that your barrier cannot currently handle. | আপনার ত্বকের প্রতিক্রিয়াশীলতাই এখন প্রধান সীমাবদ্ধতা। প্রতিটি পরামর্শ এটি মাথায় রেখে বাছাই করা হয়েছে — আপনার সুরক্ষা-স্তর (ব্যারিয়ার) এখন সহ্য করতে পারবে না এমন কিছুই নেই। | |
| 237 |  | engine | Your tight-after-washing + oily-later pattern is NOT a contradiction — it is dehydrated oily skin. Your routine is adjusted accordingly. | আপনার "ধোয়ার পর টানটান + পরে তৈলাক্ত" ধরনটি পরস্পরবিরোধী নয় — এটি পানির ঘাটতিযুক্ত তৈলাক্ত ত্বক। আপনার রুটিন সেই অনুযায়ী সাজানো হয়েছে। | |
| 238 |  | engine | Zinc PCA serum — regulates sebum without drying | Zinc PCA সিরাম — ত্বক শুষ্ক না করে সিবাম নিয়ন্ত্রণ করে | |
| 239 |  | engine | acne and breakouts | ব্রণ ও ফুসকুড়ি | |
| 240 |  | engine | active acne | সক্রিয় ব্রণ | |
| 241 |  | engine | active pigmentation | সক্রিয় দাগ-ছোপ (পিগমেন্টেশন) | |
| 242 |  | engine | active pore congestion | লোমকূপে তেল-ময়লা জমে থাকা (বন্ধ লোমকূপ) | |
| 243 |  | engine | barrier-damage acne | সুরক্ষা-স্তরের (ব্যারিয়ার) ক্ষতিজনিত ব্রণ | |
| 244 |  | engine | barrier-damage driven breakouts | সুরক্ষা-স্তরের (ব্যারিয়ার) ক্ষতি থেকে হওয়া ব্রণ | |
| 245 |  | engine | blackheads and clogged pores | ব্ল্যাকহেড ও বন্ধ লোমকূপ | |
| 246 |  | engine | dark circles | চোখের নিচে কালি | |
| 247 |  | engine | dark spots and uneven tone | কালো দাগ ও অসমান ত্বকের রং | |
| 248 |  | engine | dryness and barrier weakness | শুষ্কতা ও দুর্বল সুরক্ষা-স্তর (ব্যারিয়ার) | |
| 249 |  | engine | dull and tired-looking skin | নিস্তেজ ও ক্লান্ত দেখানো ত্বক | |
| 250 |  | engine | early aging signs | বার্ধক্যের প্রাথমিক লক্ষণ | |
| 251 |  | engine | excess oiliness | অতিরিক্ত তৈলাক্ত ভাব | |
| 252 |  | engine | oily right after washing but dry a few hours later | ধোয়ার ঠিক পরে তৈলাক্ত, কিন্তু কয়েক ঘণ্টা পরে শুষ্ক | |
| 253 | CLINICAL | engine | prescribed by doctor | ডাক্তারের দেওয়া (প্রেসক্রিপশন) | |
| 254 |  | engine | skin dehydration | ত্বকে পানির ঘাটতি | |
| 255 |  | engine | skin dryness | ত্বকের শুষ্কতা | |
| 256 |  | engine | skin reactivity | ত্বকের প্রতিক্রিয়াশীলতা | |
| 257 |  | engine | steroid cream | স্টেরয়েড ক্রিম | |
| 258 |  | engine | swollen face | ফোলা মুখ | |
| 259 |  | engine | uncontrolled oiliness | অনিয়ন্ত্রিত তৈলাক্ত ভাব | |
| 260 |  | engine | under-eye darkness | চোখের নিচের কালচে ভাব | |
| 261 |  | engine | uneven tone | অসমান ত্বকের রং | |
| 262 |  | engine | you chose dry patches, but your answers point to oily skin | আপনি শুষ্ক ছোপ বেছে নিয়েছেন, কিন্তু আপনার উত্তর তৈলাক্ত ত্বকের দিকে ইঙ্গিত করে | |
| 263 |  | engine | you chose pimples, but your answers show little oil | আপনি ব্রণ বেছে নিয়েছেন, কিন্তু আপনার উত্তরে তেল কম দেখা যাচ্ছে | |
| 264 |  | engine | your answers mix oily and dry signs | আপনার উত্তরে তৈলাক্ত ও শুষ্ক দুই ধরনের লক্ষণই মিশে আছে | |
| 265 |  | engine | Each ingredient is chosen for your specific profile — not a generic recommendation. | প্রতিটি উপাদান আপনার নিজের ত্বকের তথ্য দেখে বেছে নেওয়া হয়েছে — এটি সবার জন্য একই রকম সাধারণ পরামর্শ নয়। | |
| 266 |  | engine | These concerns are being addressed in Phase 2. Once stable, Phase 3 will work toward this goal. | এই সমস্যাগুলোর যত্ন ধাপ ২-এ নেওয়া হচ্ছে। ত্বক স্থিতিশীল হলে ধাপ ৩ এই লক্ষ্যের দিকে কাজ করবে। | |
| 267 |  | engine | steroid krim | steroid krim | |
| 268 | CLINICAL | engine | %(p1)s 30-50 — last step every morning. | %(p1)s 30-50 — প্রতিদিন সকালের শেষ ধাপ। | |
| 269 | CLINICAL | engine | %(p1)s 50 PA++++ — reapply every 2 hours outdoors. | %(p1)s 50 PA++++ — বাইরে থাকলে প্রতি ২ ঘণ্টা পরপর আবার লাগান। | |
| 270 | CLINICAL | engine | %(p1)s detected: %(p2)s... | %(p1)s পাওয়া গেছে: %(p2)s... | |
| 271 | CLINICAL | engine | %(p1)s — generally considered safe in pregnancy | %(p1)s — গর্ভাবস্থায় সাধারণত নিরাপদ বলে মনে করা হয় | |
| 272 | CLINICAL | engine | '%(p1)s' in top concerns — score: %(p2)s | '%(p1)s' শীর্ষ সমস্যাগুলোর মধ্যে আছে — স্কোর: %(p2)s | |
| 273 | CLINICAL | engine | Because you are pregnant or breastfeeding, this plan leaves out %(removed)s and uses alternatives generally considered safe in pregnancy instead. Check any new product with your doctor. | যেহেতু আপনি গর্ভবতী বা বুকের দুধ খাওয়াচ্ছেন, এই পরিকল্পনায় %(removed)s বাদ রাখা হয়েছে এবং তার বদলে গর্ভাবস্থায় সাধারণত নিরাপদ বলে মনে করা হয় এমন বিকল্প ব্যবহার করা হয়েছে। যেকোনো নতুন পণ্য ব্যবহারের আগে আপনার ডাক্তারের সাথে যাচাই করে নিন। | |
| 274 | CLINICAL | engine | Plain text analysis found signals for: %(p1)s | সাধারণ লেখা বিশ্লেষণ করে এগুলোর লক্ষণ পাওয়া গেছে: %(p1)s | |
| 275 | CLINICAL | engine | Pores are %(p1)s — sebum activity confirmed, acne and comedone risk elevated | লোমকূপ %(p1)s — সিবাম সক্রিয়তা নিশ্চিত, ব্রণ ও বন্ধ লোমকূপের ঝুঁকি বেশি | |
| 276 | CLINICAL | engine | Salicylic Acid %(p1)s toner — dissolves sebum plugs in pores | Salicylic Acid %(p1)s টোনার — লোমকূপে জমে থাকা সিবামের প্লাগ গলিয়ে দেয় | |
| 277 | CLINICAL | engine | Salicylic Acid %(p1)s toner — pore clearing, alternate nights if sensitive | Salicylic Acid %(p1)s টোনার — লোমকূপ পরিষ্কার করে, সংবেদনশীল হলে এক রাত পরপর | |
| 278 | CLINICAL | engine | Skin reaction level: %(p1)s — sensitivity flagged as priority concern | ত্বকের প্রতিক্রিয়ার মাত্রা: %(p1)s — সংবেদনশীলতাকে অগ্রাধিকারের সমস্যা হিসেবে চিহ্নিত করা হয়েছে | |
| 279 | CLINICAL | engine | Some answers disagree: %(p1)s. | কিছু উত্তর একে অপরের সাথে মেলে না: %(p1)s। | |
| 280 | CLINICAL | engine | You skipped: %(p1)s. | আপনি বাদ দিয়েছেন: %(p1)s। | |
| 281 | CLINICAL | engine | You weren't sure about: %(p1)s. | আপনি নিশ্চিত ছিলেন না: %(p1)s। | |
| 282 |  | content Ingredient.label | Alpha Arbutin 2% | Alpha Arbutin 2% | |
| 283 |  | content Ingredient.label | Azelaic Acid 10% | Azelaic Acid 10% | |
| 284 |  | content Ingredient.label | Broad Spectrum SPF 30-50 | Broad Spectrum SPF 30-50 সানস্ক্রিন | |
| 285 |  | content Ingredient.label | Caffeine Extract | Caffeine Extract (ক্যাফেইন নির্যাস) | |
| 286 |  | content Ingredient.label | Centella Asiatica (Cica) | Centella Asiatica (Cica) | |
| 287 |  | content Ingredient.label | Ceramides | Ceramides (সেরামাইড) | |
| 288 |  | content Ingredient.label | Glycerin | Glycerin (গ্লিসারিন) | |
| 289 |  | content Ingredient.label | Hyaluronic Acid | Hyaluronic Acid (হায়ালুরোনিক অ্যাসিড) | |
| 290 |  | content Ingredient.label | Lactic Acid 5% | Lactic Acid 5% | |
| 291 |  | content Ingredient.label | Niacinamide 5% | Niacinamide 5% | |
| 292 |  | content Ingredient.label | Panthenol (Vitamin B5) | Panthenol (Vitamin B5) | |
| 293 |  | content Ingredient.label | Peptides | Peptides (পেপটাইড) | |
| 294 |  | content Ingredient.label | Retinol 0.025-0.1% | Retinol 0.025-0.1% | |
| 295 |  | content Ingredient.label | Salicylic Acid 1-2% | Salicylic Acid 1-2% | |
| 296 |  | content Ingredient.label | Squalane | Squalane (স্কোয়ালেন) | |
| 297 |  | content Ingredient.label | Tranexamic Acid 3-5% | Tranexamic Acid 3-5% | |
| 298 |  | content Ingredient.label | Vitamin C 10% | Vitamin C 10% | |
| 299 |  | content Ingredient.label | Zinc PCA | Zinc PCA | |
| 300 |  | content Ingredient.why | Accelerates cell turnover and stimulates collagen — most evidence-backed anti-aging ingredient, requires careful introduction | ত্বকের কোষ পুনর্নবীকরণ দ্রুত করে এবং কোলাজেন তৈরিতে উদ্দীপনা দেয় — বয়সের ছাপ প্রতিরোধে সবচেয়ে বেশি প্রমাণভিত্তিক উপাদান, তবে সাবধানে ধীরে ধীরে শুরু করতে হয় | |
| 301 |  | content Ingredient.why | Anti-inflammatory herb that calms reactive skin and accelerates barrier repair — widely available in BD market | প্রদাহ কমায় এমন ভেষজ উপাদান, যা সহজে প্রতিক্রিয়া দেখানো ত্বককে শান্ত করে এবং ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) দ্রুত সারিয়ে তোলে — বাংলাদেশের বাজারে সহজেই পাওয়া যায় | |
| 302 |  | content Ingredient.why | Antioxidant that inhibits melanin and boosts collagen — most effective brightener for sun-damaged skin | অ্যান্টিঅক্সিডেন্ট, যা মেলানিন তৈরি কমায় এবং কোলাজেন বাড়ায় — রোদে ক্ষতিগ্রস্ত ত্বক উজ্জ্বল করতে সবচেয়ে কার্যকর | |
| 303 |  | content Ingredient.why | Constricts blood vessels under thin eye skin, reducing dark circles and puffiness — apply cold for best effect | চোখের নিচের পাতলা ত্বকের রক্তনালি সংকুচিত করে, চোখের নিচে কালি ও ফোলাভাব কমায় — সবচেয়ে ভালো ফলের জন্য ঠান্ডা অবস্থায় লাগান | |
| 304 |  | content Ingredient.why | Draws moisture into skin and supports barrier healing — ideal Phase 1 ingredient for all conflict routines | ত্বকে আর্দ্রতা টেনে আনে এবং ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) সারাতে সাহায্য করে — পরস্পরবিরোধী সমস্যার সব রুটিনে ধাপ ১-এর জন্য আদর্শ উপাদান | |
| 305 |  | content Ingredient.why | Gentle melanin inhibitor — slower than Vitamin C but safe for sensitive skin | মৃদুভাবে মেলানিন তৈরি কমায় — Vitamin C-এর চেয়ে ধীরে কাজ করে, তবে সংবেদনশীল ত্বকের জন্য নিরাপদ | |
| 306 | CLINICAL | content Ingredient.why | Gentler AHA exfoliant — larger molecule than glycolic acid, so less irritating. Safe for dry skin types that cannot tolerate salicylic acid. | তুলনামূলক কোমল AHA এক্সফোলিয়েন্ট — glycolic acid-এর চেয়ে এর অণু বড়, তাই জ্বালা কম করে। যে শুষ্ক ত্বক salicylic acid সহ্য করতে পারে না, তার জন্য নিরাপদ। | |
| 307 |  | content Ingredient.why | Highly effective for melanin overproduction from sun damage — particularly relevant for Bangladesh skin tones | রোদের ক্ষতির কারণে অতিরিক্ত মেলানিন তৈরি হলে খুবই কার্যকর — বাংলাদেশিদের ত্বকের রঙের জন্য বিশেষভাবে প্রাসঙ্গিক | |
| 308 |  | content Ingredient.why | Lightweight non-comedogenic oil that mimics skin's natural lipids — uniquely safe for dry AND acne-prone skin | হালকা, নন-কমেডোজেনিক (লোমকূপ বন্ধ করে না) তেল, যা ত্বকের প্রাকৃতিক লিপিড (চর্বিজাতীয় উপাদান)-এর মতো কাজ করে — শুষ্ক এবং ব্রণপ্রবণ, দুই ধরনের ত্বকের জন্যই অনন্যভাবে নিরাপদ | |
| 309 | CLINICAL | content Ingredient.why | Oil-soluble acid that penetrates pores and dissolves sebum plugs — gold standard for acne and blackheads | তেলে দ্রবণীয় অ্যাসিড, যা লোমকূপের ভেতরে ঢুকে জমে থাকা সেবাম (ত্বকের তেল) গলিয়ে দেয় — ব্রণ ও ব্ল্যাকহেডের জন্য সবচেয়ে স্বীকৃত উপাদান | |
| 310 |  | content Ingredient.why | Pulls water into the skin and holds it — essential for any dehydration state regardless of skin type | ত্বকে পানি টেনে এনে ধরে রাখে — ত্বকের ধরন যা-ই হোক, ত্বকে পানির ঘাটতি থাকলে এটি অপরিহার্য | |
| 311 |  | content Ingredient.why | Regulates sebaceous gland activity without drying — ideal for dehydrated oily skin | ত্বক শুষ্ক না করেই তেলগ্রন্থির কাজ নিয়ন্ত্রণ করে — পানির ঘাটতি থাকা তৈলাক্ত ত্বকের জন্য আদর্শ | |
| 312 |  | content Ingredient.why | Regulates sebum and controls oiliness, reduces pore appearance, calms redness and inflammation, brightens dull skin, and fades pigmentation — safe across all skin states including sensitive and reactive skin | সেবাম (ত্বকের তেল) নিয়ন্ত্রণ করে ও তেলতেলে ভাব কমায়, লোমকূপ কম দৃশ্যমান করে, লালচে ভাব ও প্রদাহ শান্ত করে, নিস্তেজ ত্বক উজ্জ্বল করে এবং দাগ-ছোপ (পিগমেন্টেশন) হালকা করে — সংবেদনশীল ও সহজে প্রতিক্রিয়া দেখানো ত্বকসহ ত্বকের সব অবস্থায় নিরাপদ | |
| 313 |  | content Ingredient.why | Signal proteins that stimulate collagen production — gentle enough for sensitive skin, effective for 28+ age group | সংকেতবাহী প্রোটিন, যা কোলাজেন তৈরিতে উদ্দীপনা দেয় — সংবেদনশীল ত্বকের জন্যও যথেষ্ট কোমল, ২৮+ বয়সীদের জন্য কার্যকর | |
| 314 |  | content Ingredient.why | Structural lipids that rebuild the skin barrier — the foundation of all barrier repair routines | ত্বকের গঠনগত লিপিড, যা ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) আবার গড়ে তোলে — ব্যারিয়ার মেরামতের সব রুটিনের মূল ভিত্তি | |
| 315 |  | content Ingredient.why | The most universally safe humectant — safe for all skin types, states, and ages | সবচেয়ে সর্বজনীনভাবে নিরাপদ হিউমেকট্যান্ট (আর্দ্রতা টেনে আনে এমন উপাদান) — সব ধরনের ত্বক, ত্বকের সব অবস্থা ও সব বয়সের জন্য নিরাপদ | |
| 316 |  | content Ingredient.why | The single most effective product for pigmentation and aging. Bangladesh runs a UV index of 9 to 11 from March through October — without daily sunscreen, every brightening ingredient in your routine is working against the sun and losing | দাগ-ছোপ (পিগমেন্টেশন) এবং বয়সের ছাপের জন্য একক সবচেয়ে কার্যকর পণ্য। বাংলাদেশে মার্চ থেকে অক্টোবর পর্যন্ত UV index ৯ থেকে ১১ থাকে — প্রতিদিন সানস্ক্রিন ছাড়া আপনার রুটিনের প্রতিটি উজ্জ্বলকারী উপাদান রোদের বিরুদ্ধে লড়ছে এবং হেরে যাচ্ছে | |
| 317 | CLINICAL | content Ingredient.why | Unique dual-action: treats acne AND fades marks while being gentle for sensitive and dry skin — the hero conflict ingredient, and one of the few actives usually considered acceptable during pregnancy | অনন্য দ্বিমুখী কাজ: ব্রণের চিকিৎসা করে এবং দাগও হালকা করে, অথচ সংবেদনশীল ও শুষ্ক ত্বকের জন্য কোমল — পরস্পরবিরোধী সমস্যায় সবচেয়ে কাজের উপাদান, এবং গর্ভাবস্থায় সাধারণত গ্রহণযোগ্য বলে বিবেচিত অল্প কয়েকটি অ্যাকটিভ উপাদানের একটি | |
| 318 |  | content Ingredient.caution | A mild tingle for the first few minutes is normal and settles within a week or two. | প্রথম কয়েক মিনিট হালকা চিনচিনে ভাব স্বাভাবিক, এবং এক-দুই সপ্তাহের মধ্যে তা কমে যায়। | |
| 319 |  | content Ingredient.caution | Apply to damp skin and seal with moisturizer straight after. On bare dry skin in an air-conditioned room it can pull water out instead of in. | ভেজা ত্বকে লাগান এবং সঙ্গে সঙ্গে ময়েশ্চারাইজার দিয়ে আটকে দিন। এসি ঘরে খালি শুষ্ক ত্বকে লাগালে এটি ত্বকে পানি টেনে আনার বদলে ত্বক থেকে পানি টেনে বের করে নিতে পারে। | |
| 320 |  | content Ingredient.caution | Caffeine helps puffiness and the bluish shadow from blood vessels. If your dark circles are brown pigment or a hollow under the eye, this will not change them — those need different treatment. | Caffeine ফোলাভাব এবং রক্তনালির কারণে হওয়া নীলচে ছায়ায় সাহায্য করে। আপনার চোখের নিচে কালি যদি বাদামি পিগমেন্টের কারণে হয়, বা চোখের নিচে গর্তের মতো বসে যাওয়ার কারণে হয়, তাহলে এটি তা বদলাবে না — সেগুলোর জন্য ভিন্ন চিকিৎসা দরকার। | |
| 321 |  | content Ingredient.caution | If your skin stings or flushes in the first week, drop to every other day for two weeks before going daily. | প্রথম সপ্তাহে ত্বক জ্বালা করলে বা লালচে হয়ে গেলে, প্রতিদিন ব্যবহার শুরুর আগে দুই সপ্তাহ একদিন পরপর ব্যবহার করুন। | |
| 322 |  | content Ingredient.caution | Morning use only, and always follow with sunscreen. Vitamin C oxidises — if your bottle turns dark orange or brown, it has gone off and will not work. | শুধু সকালে ব্যবহার করুন, এবং এর পরে সবসময় সানস্ক্রিন লাগান। Vitamin C বাতাসের সংস্পর্শে নষ্ট (অক্সিডাইজ) হয় — বোতলের সিরাম গাঢ় কমলা বা বাদামি হয়ে গেলে বুঝবেন এটি নষ্ট হয়ে গেছে এবং আর কাজ করবে না। | |
| 323 | CLINICAL | content Ingredient.caution | Night only, and sunscreen every morning without exception. Start twice a week at 0.025%. Weeks 2-6 often bring dryness and flaking — that is normal, but if skin burns or stays red, stop and let it settle. Do not use retinol if you are pregnant, trying to conceive, or breastfeeding. | শুধু রাতে ব্যবহার করুন, এবং কোনো ব্যতিক্রম ছাড়া প্রতিদিন সকালে সানস্ক্রিন লাগান। 0.025% দিয়ে সপ্তাহে দুইবার শুরু করুন। ২–৬ সপ্তাহে প্রায়ই শুষ্কতা ও চামড়া ওঠা দেখা দেয় — এটা স্বাভাবিক, তবে ত্বক জ্বালাপোড়া করলে বা লাল হয়ে থাকলে ব্যবহার বন্ধ করুন এবং ত্বক শান্ত হতে দিন। গর্ভাবস্থায়, গর্ভধারণের চেষ্টা করার সময় বা বুকের দুধ খাওয়ানোর সময় retinol ব্যবহার করবেন না। | |
| 324 |  | content Ingredient.caution | Reapply every two to three hours if you are outdoors. A mineral sunscreen with zinc oxide is usually the better choice for reactive or acne-prone skin. Sunscreen works through cloud cover and through car windows. | বাইরে থাকলে প্রতি দুই থেকে তিন ঘণ্টা পরপর আবার লাগান। সহজে প্রতিক্রিয়া দেখানো বা ব্রণপ্রবণ ত্বকের জন্য zinc oxide যুক্ত মিনারেল সানস্ক্রিন সাধারণত ভালো পছন্দ। মেঘলা আকাশের নিচে এবং গাড়ির জানালার ভেতরেও সানস্ক্রিন কাজ করে। | |
| 325 | CLINICAL | content Ingredient.caution | Twice a week is enough to start. Exfoliating acids make skin more sun-sensitive, so daily sunscreen is not optional while using this. | শুরুতে সপ্তাহে দুইবারই যথেষ্ট। এক্সফোলিয়েটিং অ্যাসিড ত্বককে রোদের প্রতি বেশি সংবেদনশীল করে, তাই এটি ব্যবহারের সময় প্রতিদিন সানস্ক্রিন ঐচ্ছিক নয়। | |
| 326 | CLINICAL | content Ingredient.caution | Use at night only, and never on the same night as another exfoliating acid. If you are pregnant or breastfeeding, ask a doctor before using this. | শুধু রাতে ব্যবহার করুন, এবং কখনোই অন্য কোনো এক্সফোলিয়েটিং অ্যাসিডের সঙ্গে একই রাতে নয়। গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় এটি ব্যবহারের আগে ডাক্তারের পরামর্শ নিন। | |
| 327 | CLINICAL | content Ingredient.caution | Will not work without daily sunscreen — pigmentation returns faster than it fades. Ask a doctor first if you are pregnant or breastfeeding. | প্রতিদিন সানস্ক্রিন ছাড়া কাজ করবে না — দাগ-ছোপ (পিগমেন্টেশন) যত দ্রুত হালকা হয়, তার চেয়ে দ্রুত ফিরে আসে। গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় আগে ডাক্তারের পরামর্শ নিন। | |
| 328 | CLINICAL | content Ingredient.caution | Works slowly — give it eight weeks before judging. Not recommended during pregnancy or breastfeeding. | ধীরে কাজ করে — ফল বিচার করার আগে আট সপ্তাহ সময় দিন। গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় ব্যবহারের পরামর্শ দেওয়া হয় না। | |
| 329 | CLINICAL | content ConcernTimeline.popup_text | Acne usually starts improving in 4-6 weeks. Your skin may look slightly worse in weeks 1-2 — this is normal purging. The active is accelerating cell turnover and pushing congestion to the surface. Do not stop. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines. | ব্রণ সাধারণত ৪–৬ সপ্তাহে কমতে শুরু করে। প্রথম ১–২ সপ্তাহে ত্বক একটু খারাপ দেখাতে পারে — এটি স্বাভাবিক পার্জিং (শুরুতে ব্রণ সাময়িক বেড়ে যাওয়া)। অ্যাকটিভ উপাদানটি কোষ পুনর্নবীকরণ দ্রুত করছে এবং লোমকূপে জমে থাকা ময়লা-তেল উপরিভাগে ঠেলে আনছে। বন্ধ করবেন না। ব্রণ যদি ত্বকের উপরের দানার বদলে গভীর, ব্যথাযুক্ত গোটা হয়, তাহলে ডাক্তার দেখান — এই ধরনের ব্রণ প্রেসক্রিপশন ছাড়া পাওয়া পণ্যের রুটিনে সাড়া দেয় না। | |
| 330 | CLINICAL | content ConcernTimeline.popup_text | Anti-aging is a long game — real visible results take 12+ weeks, and retinol needs a full 3 months before you judge it. Expect some dryness and flaking in weeks 2-6 as skin adjusts. Daily sunscreen does more for this than any serum. | বয়সের ছাপ প্রতিরোধ দীর্ঘমেয়াদি ব্যাপার — সত্যিকারের দৃশ্যমান ফল পেতে ১২+ সপ্তাহ লাগে, আর retinol-এর ফল বিচার করার আগে পুরো ৩ মাস সময় দিতে হয়। ত্বক মানিয়ে নেওয়ার সময় ২–৬ সপ্তাহে কিছুটা শুষ্কতা ও চামড়া ওঠা হতে পারে। এ ক্ষেত্রে যেকোনো সিরামের চেয়ে প্রতিদিনের সানস্ক্রিন বেশি কাজ করে। | |
| 331 |  | content ConcernTimeline.popup_text | Barrier repair takes 2-4 weeks of gentle, consistent care. Introduce no new products during this window. | ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতে ২–৪ সপ্তাহ কোমল, নিয়মিত যত্ন লাগে। এই সময়ে নতুন কোনো পণ্য শুরু করবেন না। | |
| 332 |  | content ConcernTimeline.popup_text | Barrier-damage driven acne responds slower. Focus on barrier repair first — breakouts reduce as the barrier heals. Expect 6-8 weeks. | ব্যারিয়ারের ক্ষতির কারণে হওয়া ব্রণ ধীরে সাড়া দেয়। আগে ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামতে মনোযোগ দিন — ব্যারিয়ার সেরে উঠলে ব্রণ কমে আসে। ৬–৮ সপ্তাহ সময় লাগবে বলে ধরে নিন। | |
| 333 | CLINICAL | content ConcernTimeline.popup_text | Blackheads and whiteheads clear gradually over 4-6 weeks. Never squeeze — it pushes bacteria deeper and can leave a mark that lasts far longer than the blackhead would have. | ব্ল্যাকহেড ও হোয়াইটহেড ৪–৬ সপ্তাহে ধীরে ধীরে পরিষ্কার হয়। কখনোই চিপবেন না — এতে ব্যাকটেরিয়া আরও গভীরে ঢুকে যায় এবং এমন দাগ পড়তে পারে যা ব্ল্যাকহেডটির চেয়ে অনেক বেশি দিন থাকে। | |
| 334 | CLINICAL | content ConcernTimeline.popup_text | Dark spots are the slowest concern — 8-12 weeks minimum. Daily SPF is non-negotiable. Without SPF, brightening actives cannot work. | কালো দাগ সবচেয়ে ধীরে কমে — কমপক্ষে ৮–১২ সপ্তাহ। প্রতিদিন SPF ব্যবহার বাধ্যতামূলক, এতে কোনো ছাড় নেই। SPF ছাড়া উজ্জ্বলকারী অ্যাকটিভ উপাদান কাজ করতে পারে না। | |
| 335 |  | content ConcernTimeline.popup_text | Dehydration is usually the fastest to improve — many people feel a difference within 1-2 weeks of consistent hydration layering. | ত্বকে পানির ঘাটতি সাধারণত সবচেয়ে দ্রুত ঠিক হয় — নিয়মিত স্তরে স্তরে আর্দ্রতা দেওয়ার ১–২ সপ্তাহের মধ্যেই অনেকে পার্থক্য টের পান। | |
| 336 |  | content ConcernTimeline.popup_text | Dullness is the fastest win — most users notice visible glow within 2-3 weeks of consistent routine use. | নিস্তেজ ভাব সবচেয়ে দ্রুত দূর হয় — নিয়মিত রুটিন মেনে চলার ২–৩ সপ্তাহের মধ্যে বেশিরভাগ ব্যবহারকারী দৃশ্যমান উজ্জ্বলতা লক্ষ করেন। | |
| 337 | CLINICAL | content ConcernTimeline.popup_text | Give this 6-8 weeks. Apply eye cream cold, in the morning. Dark circles have four common causes — pigment, blood vessels showing through thin skin, a hollow under the eye, and lack of sleep. Caffeine helps the last two. If nothing changes by week 8, the cause is likely pigment or structure, and that needs a doctor rather than a cream. | এর জন্য ৬–৮ সপ্তাহ সময় দিন। আই ক্রিম ঠান্ডা অবস্থায়, সকালে লাগান। চোখের নিচে কালির চারটি সাধারণ কারণ আছে — পিগমেন্ট, পাতলা ত্বকের নিচ দিয়ে রক্তনালি দেখা যাওয়া, চোখের নিচে গর্তের মতো বসে যাওয়া, এবং ঘুমের অভাব। Caffeine শেষের দুটিতে সাহায্য করে। ৮ সপ্তাহের মধ্যে কোনো পরিবর্তন না হলে, কারণটি সম্ভবত পিগমেন্ট বা গঠনগত, এবং সে ক্ষেত্রে ক্রিম নয়, ডাক্তার দেখানো দরকার। | |
| 338 |  | content ConcernTimeline.popup_text | Oil control improves over 4-6 weeks. Do not over-cleanse — stripping oil makes the skin overproduce more. | তেলতেলে ভাব ৪–৬ সপ্তাহে ধীরে ধীরে নিয়ন্ত্রণে আসে। বারবার মুখ ধোবেন না — তেল পুরোপুরি তুলে ফেললে ত্বক আরও বেশি তেল তৈরি করে। | |
| 339 |  | content ConcernTimeline.popup_text | Sensitized skin needs full 4-6 weeks of gentle routine before any active is introduced. No experiments. | সংবেদনশীল হয়ে পড়া ত্বকে কোনো অ্যাকটিভ উপাদান শুরু করার আগে পুরো ৪–৬ সপ্তাহ কোমল রুটিন দরকার। কোনো পরীক্ষা-নিরীক্ষা নয়। | |
| 340 |  | content AvoidIngredient.ingredient_name | Alcohol denat | Alcohol denat (অ্যালকোহল) | |
| 341 |  | content AvoidIngredient.ingredient_name | Alcohol-based mattifying toners | অ্যালকোহলযুক্ত ম্যাটিফাইং (তেলতেলে ভাব কমানো) টোনার | |
| 342 |  | content AvoidIngredient.ingredient_name | Alcohol-based toners | অ্যালকোহলযুক্ত টোনার | |
| 343 |  | content AvoidIngredient.ingredient_name | Alcohol-heavy toners | বেশি অ্যালকোহলযুক্ত টোনার | |
| 344 |  | content AvoidIngredient.ingredient_name | Benzoyl peroxide (high%) | Benzoyl peroxide (বেশি %) | |
| 345 |  | content AvoidIngredient.ingredient_name | Citrus essential oils | লেবুজাতীয় ফলের এসেনশিয়াল অয়েল | |
| 346 |  | content AvoidIngredient.ingredient_name | Cocoa butter | Cocoa butter (কোকো বাটার) | |
| 347 |  | content AvoidIngredient.ingredient_name | Coconut oil | নারকেল তেল | |
| 348 |  | content AvoidIngredient.ingredient_name | Daily clay masks | প্রতিদিন ক্লে (মাটির) মাস্ক | |
| 349 |  | content AvoidIngredient.ingredient_name | Essential oils (lemon, peppermint, tea tree at full strength) | এসেনশিয়াল অয়েল (লেবু, পিপারমিন্ট, পূর্ণ মাত্রার tea tree) | |
| 350 |  | content AvoidIngredient.ingredient_name | Fragranced eye creams | সুগন্ধিযুক্ত আই ক্রিম | |
| 351 |  | content AvoidIngredient.ingredient_name | Harsh foaming cleansers | কড়া ফেনাযুক্ত ক্লেনজার | |
| 352 |  | content AvoidIngredient.ingredient_name | Harsh scrubs used daily | প্রতিদিন কড়া স্ক্রাব ব্যবহার | |
| 353 |  | content AvoidIngredient.ingredient_name | Heavy cream moisturizers | ভারী ক্রিম ময়েশ্চারাইজার | |
| 354 |  | content AvoidIngredient.ingredient_name | Heavy facial oils | ভারী ফেসিয়াল অয়েল | |
| 355 |  | content AvoidIngredient.ingredient_name | Heavy occlusive balms | ভারী অক্লুসিভ বাম (ত্বকের ওপর পুরু আবরণ তৈরি করে) | |
| 356 |  | content AvoidIngredient.ingredient_name | High-fragrance products | তীব্র সুগন্ধিযুক্ত পণ্য | |
| 357 |  | content AvoidIngredient.ingredient_name | Hot water on the face | মুখে গরম পানি | |
| 358 |  | content AvoidIngredient.ingredient_name | Isopropyl myristate | Isopropyl myristate | |
| 359 |  | content AvoidIngredient.ingredient_name | Lanolin | Lanolin (ল্যানোলিন) | |
| 360 |  | content AvoidIngredient.ingredient_name | Lemon juice or any citrus on skin (phototoxic — can burn in sunlight) | ত্বকে লেবুর রস বা যেকোনো লেবুজাতীয় ফল (ফটোটক্সিক — রোদে ত্বক পুড়িয়ে দিতে পারে) | |
| 361 |  | content AvoidIngredient.ingredient_name | Over-exfoliation | অতিরিক্ত এক্সফোলিয়েশন | |
| 362 |  | content AvoidIngredient.ingredient_name | Photosensitizing actives without SPF | SPF ছাড়া রোদে সংবেদনশীলতা বাড়ায় এমন অ্যাকটিভ উপাদান | |
| 363 |  | content AvoidIngredient.ingredient_name | Physical scrubs | দানাদার (ফিজিক্যাল) স্ক্রাব | |
| 364 |  | content AvoidIngredient.ingredient_name | Physical scrubs on mature skin | পরিণত বয়সের ত্বকে দানাদার (ফিজিক্যাল) স্ক্রাব | |
| 365 |  | content AvoidIngredient.ingredient_name | Pore strips used regularly | নিয়মিত পোর স্ট্রিপ ব্যবহার | |
| 366 |  | content AvoidIngredient.ingredient_name | Rubbing or dragging the eye area | চোখের চারপাশ ঘষা বা টানা | |
| 367 |  | content AvoidIngredient.ingredient_name | SLS cleansers | SLS যুক্ত ক্লেনজার | |
| 368 |  | content AvoidIngredient.ingredient_name | SLS foaming cleansers | SLS যুক্ত ফেনাযুক্ত ক্লেনজার | |
| 369 |  | content AvoidIngredient.ingredient_name | Skipping moisturizer to control oil | তেল নিয়ন্ত্রণের জন্য ময়েশ্চারাইজার বাদ দেওয়া | |
| 370 |  | content AvoidIngredient.ingredient_name | Skipping sunscreen | সানস্ক্রিন বাদ দেওয়া | |
| 371 |  | content AvoidIngredient.ingredient_name | Squeezing or extracting at home | বাড়িতে চিপে বা খুঁটে বের করা | |
| 372 |  | content AvoidIngredient.ingredient_name | Strong actives too close to the eye | চোখের খুব কাছে কড়া অ্যাকটিভ উপাদান | |
| 373 |  | content AvoidIngredient.ingredient_name | Strong exfoliating acids | কড়া এক্সফোলিয়েটিং অ্যাসিড | |
| 374 |  | content AvoidIngredient.ingredient_name | Synthetic fragrance | কৃত্রিম সুগন্ধি | |
| 375 |  | content AvoidIngredient.ingredient_name | Thick occlusive creams (shea-heavy) | ঘন অক্লুসিভ ক্রিম (বেশি shea butter যুক্ত) | |
| 376 |  | content AvoidIngredient.ingredient_name | Unregulated skin-lightening creams containing mercury or high-dose hydroquinone | পারদ (mercury) বা উচ্চমাত্রার hydroquinone যুক্ত অনিয়ন্ত্রিত ত্বক ফর্সাকারী ক্রিম | |
| 377 |  | content AvoidIngredient.ingredient_name | Very hot showers on the face | গোসলের সময় মুখে খুব গরম পানি | |
| 378 |  | content AvoidIngredient.ingredient_name | Walnut shell or apricot kernel scrubs | আখরোটের খোসা বা অ্যাপ্রিকট বীজের স্ক্রাব | |
| 379 |  | content NextGoal.goal_text | After 3 months, if your skin has tolerated retinol with no ongoing irritation, you can consider a step up in strength. Response matters more than the calendar — if you are still getting dryness or redness, stay where you are. | ৩ মাস পর, যদি আপনার ত্বক retinol সহ্য করে থাকে এবং কোনো চলমান জ্বালা না থাকে, তাহলে শক্তি একধাপ বাড়ানোর কথা ভাবতে পারেন। ক্যালেন্ডারের চেয়ে ত্বকের প্রতিক্রিয়া বেশি গুরুত্বপূর্ণ — এখনও শুষ্কতা বা লালচে ভাব থাকলে যেখানে আছেন সেখানেই থাকুন। | |
| 380 |  | content NextGoal.goal_text | After 6 weeks of barrier repair, introduce Niacinamide 5% slowly — twice a week for the first fortnight, then every other day, then daily if your skin stays calm. | ৬ সপ্তাহ ব্যারিয়ার মেরামতের পর, ধীরে ধীরে Niacinamide 5% শুরু করুন — প্রথম দুই সপ্তাহ সপ্তাহে দুইবার, তারপর একদিন পরপর, তারপর ত্বক শান্ত থাকলে প্রতিদিন। | |
| 381 |  | content NextGoal.goal_text | After 8 weeks of brightening, you could add gentle exfoliation (Lactic Acid 5%, twice a week) to speed up cell turnover — only if your skin has stayed calm throughout. | ৮ সপ্তাহ উজ্জ্বলতার রুটিনের পর, কোষ পুনর্নবীকরণ দ্রুত করতে কোমল এক্সফোলিয়েশন (Lactic Acid 5%, সপ্তাহে দুইবার) যোগ করতে পারেন — শুধু তখনই, যদি পুরো সময় আপনার ত্বক শান্ত থেকে থাকে। | |
| 382 |  | content NextGoal.goal_text | After barrier is repaired (week 4), gradually introduce Niacinamide — the safest first active. | ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত হয়ে গেলে (৪র্থ সপ্তাহে), ধীরে ধীরে Niacinamide শুরু করুন — প্রথম অ্যাকটিভ উপাদান হিসেবে এটিই সবচেয়ে নিরাপদ। | |
| 383 |  | content NextGoal.goal_text | After barrier repair (week 6-8), reassess whether acne persists. Many barrier-damage breakouts resolve on their own. | ব্যারিয়ার মেরামতের পর (৬–৮ সপ্তাহে), আবার দেখুন ব্রণ রয়ে গেছে কি না। ব্যারিয়ারের ক্ষতির কারণে হওয়া অনেক ব্রণ নিজে থেকেই সেরে যায়। | |
| 384 |  | content NextGoal.goal_text | After comedones clear, switch to a maintenance BHA toner 2x per week to prevent recurrence. | ব্ল্যাকহেড/হোয়াইটহেড (কমেডোন) পরিষ্কার হয়ে গেলে, আবার যাতে না হয় সেজন্য রক্ষণাবেক্ষণ হিসেবে সপ্তাহে ২ বার BHA টোনারে চলে যান। | |
| 385 |  | content NextGoal.goal_text | After glow is established (week 3), add antioxidant protection and consider an SPF upgrade. | উজ্জ্বলতা স্থির হলে (৩য় সপ্তাহে), অ্যান্টিঅক্সিডেন্ট সুরক্ষা যোগ করুন এবং আরও ভালো SPF-এ যাওয়ার কথা ভাবুন। | |
| 386 |  | content NextGoal.goal_text | After hydration improves (week 2), assess remaining concerns — oiliness often reduces once dehydration resolves. | আর্দ্রতা বাড়লে (২য় সপ্তাহে), বাকি সমস্যাগুলো যাচাই করুন — ত্বকে পানির ঘাটতি দূর হলে তেলতেলে ভাব প্রায়ই কমে যায়। | |
| 387 |  | content NextGoal.goal_text | After oil control improves, evaluate whether acne or pigmentation needs targeting next. | তেল নিয়ন্ত্রণে এলে, এরপর ব্রণ নাকি দাগ-ছোপ (পিগমেন্টেশন) নিয়ে কাজ করা দরকার তা যাচাই করুন। | |
| 388 |  | content NextGoal.goal_text | If 6-8 weeks of caffeine has not shifted them, the cause is probably pigment or the shape of the socket rather than blood flow. Worth asking a dermatologist rather than buying a stronger cream. | ৬–৮ সপ্তাহ caffeine ব্যবহারেও যদি কালি না কমে, তাহলে কারণটি সম্ভবত রক্তপ্রবাহ নয়, বরং পিগমেন্ট বা চোখের কোটরের গঠন। আরও কড়া ক্রিম কেনার বদলে একজন চর্মরোগ বিশেষজ্ঞের পরামর্শ নেওয়াই ভালো। | |
| 389 |  | content NextGoal.goal_text | Once breakouts are controlled (week 4-6), your next goal is fading post-acne dark marks with Alpha Arbutin or Azelaic Acid. | ব্রণ নিয়ন্ত্রণে এলে (৪–৬ সপ্তাহে), আপনার পরের লক্ষ্য হলো Alpha Arbutin বা Azelaic Acid দিয়ে ব্রণের পরে থেকে যাওয়া কালো দাগ হালকা করা। | |
| 390 |  | content FaceMask.name | Aloe Vera and Cucumber Calm Mask | অ্যালোভেরা ও শসার প্রশান্তি মাস্ক | |
| 391 |  | content FaceMask.name | Banana and Milk Nourishing Mask | কলা ও দুধের পুষ্টিকর মাস্ক | |
| 392 |  | content FaceMask.name | Egg White and Honey Firming Mask | ডিমের সাদা অংশ ও মধুর টানটান মাস্ক | |
| 393 |  | content FaceMask.name | Honey and Oat Hydration Mask | মধু ও ওটসের আর্দ্রতা মাস্ক | |
| 394 |  | content FaceMask.name | Multani Mitti Cooling Mask | মুলতানি মাটির শীতল মাস্ক | |
| 395 |  | content FaceMask.name | Neem and Turmeric Anti-Acne Mask | নিম ও হলুদের ব্রণরোধী মাস্ক | |
| 396 |  | content FaceMask.name | Oat and Yogurt Anti-Aging Mask | ওটস ও টক দইয়ের অ্যান্টি-এজিং মাস্ক | |
| 397 |  | content FaceMask.name | Potato and Rose Water Brightening Mask | আলু ও গোলাপজলের উজ্জ্বলতা মাস্ক | |
| 398 |  | content FaceMask.name | Tomato and Sandalwood Glow Mask | টমেটো ও চন্দনের গ্লো মাস্ক | |
| 399 |  | content FaceMask.benefit | A traditional remedy used across South Asia for uneven tone and under-eye shadows. Cooling and gentle, though the evidence for it is mostly anecdotal. | অসমান ত্বকের রং ও চোখের নিচের ছায়ার জন্য দক্ষিণ এশিয়াজুড়ে ব্যবহৃত একটি প্রচলিত ঘরোয়া উপায়। শীতল ও কোমল, যদিও এর পক্ষে প্রমাণ বেশিরভাগই লোকমুখে শোনা অভিজ্ঞতা। | |
| 400 |  | content FaceMask.benefit | Absorbs excess oil, unclogs pores, and cools inflamed acne skin. | অতিরিক্ত তেল শুষে নেয়, বন্ধ লোমকূপ খুলে দেয় এবং প্রদাহযুক্ত ব্রণের ত্বক ঠান্ডা করে। | |
| 401 |  | content FaceMask.benefit | Aloe vera calms redness and supports the skin barrier. Cucumber cools and reduces the look of inflammation. | অ্যালোভেরা লালচে ভাব শান্ত করে এবং ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মজবুত রাখতে সাহায্য করে। শসা ঠান্ডা করে এবং প্রদাহের ভাব কম দেখায়। | |
| 402 |  | content FaceMask.benefit | Banana softens dry skin. Milk lactic acid brightens gently. | কলা শুষ্ক ত্বক নরম করে। দুধের lactic acid ত্বককে কোমলভাবে উজ্জ্বল করে। | |
| 403 |  | content FaceMask.benefit | Egg white temporarily tightens the look of pores. Honey moisturizes and adds antioxidants. | ডিমের সাদা অংশ সাময়িকভাবে লোমকূপ টানটান দেখায়। মধু ত্বক আর্দ্র রাখে এবং অ্যান্টিঅক্সিডেন্ট যোগ করে। | |
| 404 |  | content FaceMask.benefit | Honey is a natural humectant that draws moisture into skin. Oats soothe irritation and support the barrier. | মধু একটি প্রাকৃতিক হিউমেকট্যান্ট (আর্দ্রতা টেনে আনে এমন উপাদান), যা ত্বকে আর্দ্রতা টেনে আনে। ওটস জ্বালা প্রশমিত করে এবং ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মজবুত রাখতে সাহায্য করে। | |
| 405 |  | content FaceMask.benefit | Neem has antibacterial properties traditionally used for acne. Turmeric calms redness. Yogurt lactic acid gently brightens. | নিমের ব্যাকটেরিয়ারোধী গুণ আছে, যা প্রচলিতভাবে ব্রণের জন্য ব্যবহার হয়। হলুদ লালচে ভাব শান্ত করে। টক দইয়ের lactic acid ত্বককে কোমলভাবে উজ্জ্বল করে। | |
| 406 |  | content FaceMask.benefit | Tomato contains lycopene, an antioxidant. Sandalwood is traditionally used to soothe and cool the skin. | টমেটোতে lycopene নামের একটি অ্যান্টিঅক্সিডেন্ট আছে। চন্দন প্রচলিতভাবে ত্বককে প্রশান্ত ও শীতল করতে ব্যবহার হয়। | |
| 407 |  | content FaceMask.benefit | Yogurt lactic acid gently resurfaces without irritation. Oats soothe while supporting barrier strength. | টক দইয়ের lactic acid জ্বালা না করে কোমলভাবে ত্বকের উপরিভাগ মসৃণ করে। ওটস ত্বক প্রশান্ত করে এবং ব্যারিয়ার মজবুত রাখতে সাহায্য করে। | |
| 408 |  | content FaceMask.frequency | Once or twice per week | সপ্তাহে একবার বা দুইবার | |
| 409 |  | content FaceMask.frequency | Once per week | সপ্তাহে একবার | |
| 410 |  | content FaceMask.frequency | Twice per week | সপ্তাহে দুইবার | |
| 411 | CLINICAL | content FaceMask.warning | Gentle enough for mature or sensitive skin. Patch test if dairy has irritated you before. | পরিণত বয়সের বা সংবেদনশীল ত্বকের জন্যও যথেষ্ট কোমল। আগে কখনো দুধ বা দুগ্ধজাত কিছুতে জ্বালা হয়ে থাকলে প্যাচ টেস্ট করে নিন। | |
| 412 | CLINICAL | content FaceMask.warning | Keep turmeric to a tiny pinch — more will stain your skin yellow for a day or two, and it stains fabric permanently. Neem can irritate skin that is already reactive, so patch test first. | হলুদ শুধু খুব সামান্য এক চিমটি দিন — বেশি দিলে এক-দুই দিন ত্বক হলুদ হয়ে থাকবে, আর কাপড়ে এর দাগ স্থায়ী হয়ে যায়। যে ত্বক আগে থেকেই সহজে প্রতিক্রিয়া দেখায়, নিম তাতে জ্বালা করতে পারে, তাই আগে প্যাচ টেস্ট করুন। | |
| 413 | CLINICAL | content FaceMask.warning | Patch test if you have ever reacted to honey, oats or dairy. Otherwise this is one of the gentler options on the list. | মধু, ওটস বা দুগ্ধজাত কিছুতে কখনো প্রতিক্রিয়া হয়ে থাকলে প্যাচ টেস্ট করুন। তা না হলে এটি এই তালিকার তুলনামূলক কোমল বিকল্পগুলোর একটি। | |
| 414 |  | content FaceMask.warning | Skip this one if your skin is oily or breakout-prone — it is heavier than it looks. Rinse fully; leftover residue in the hairline is a common cause of forehead breakouts. | ত্বক তৈলাক্ত বা ব্রণপ্রবণ হলে এটি বাদ দিন — যতটা মনে হয় তার চেয়ে এটি ভারী। পুরোপুরি ধুয়ে ফেলুন; চুলের গোড়ার কাছে লেগে থাকা অবশিষ্টাংশ কপালে ব্রণ ওঠার একটি সাধারণ কারণ। | |
| 415 |  | content FaceMask.warning | Take it off while it is still slightly damp. Letting clay dry hard and crack pulls water out of the skin and leaves the barrier worse than before — this is the most common mistake with Multani Mitti. | মাস্কটি সামান্য ভেজা থাকতেই তুলে ফেলুন। মাটি শক্ত হয়ে শুকিয়ে ফেটে গেলে তা ত্বক থেকে পানি টেনে নেয় এবং ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) আগের চেয়ে খারাপ অবস্থায় রেখে যায় — মুলতানি মাটি ব্যবহারে এটিই সবচেয়ে সাধারণ ভুল। | |
| 416 |  | content FaceMask.warning | The gentlest mask on this list. If you cut aloe from the plant yourself, let the yellow sap drain off first and rinse the gel — that sap is the part that irritates. | এই তালিকার সবচেয়ে কোমল মাস্ক। গাছ থেকে নিজে অ্যালোভেরা কাটলে আগে হলুদ কষ ঝরে যেতে দিন এবং জেল ধুয়ে নিন — ওই কষই জ্বালা সৃষ্টি করে। | |
| 417 | CLINICAL | content FaceMask.warning | The tightening is temporary and cosmetic — it lasts an hour or two, not longer. Skip entirely if you have an egg allergy. Some recipes online add lemon juice to this mask: do not. Lemon on skin reacts with sunlight and can cause a real burn that leaves a mark for months. | টানটান ভাবটি সাময়িক এবং শুধু বাহ্যিক — এটি এক-দুই ঘণ্টা থাকে, এর বেশি নয়। ডিমে অ্যালার্জি থাকলে এটি পুরোপুরি বাদ দিন। অনলাইনের কিছু রেসিপিতে এই মাস্কে লেবুর রস যোগ করা হয়: তা করবেন না। ত্বকে লেবু রোদের সঙ্গে বিক্রিয়া করে সত্যিকারের পোড়া সৃষ্টি করতে পারে, যার দাগ মাসের পর মাস থেকে যায়। | |
| 418 | CLINICAL | content FaceMask.warning | Tomato is acidic enough to sting broken or reactive skin. Rinse immediately if it burns rather than tingles. Use at night or indoors — do not apply and then go out into the sun. | টমেটো যথেষ্ট অম্লীয়, তাই কাটা-ছেঁড়া বা সহজে প্রতিক্রিয়া দেখানো ত্বকে জ্বালা করতে পারে। হালকা চিনচিনে ভাবের বদলে জ্বালাপোড়া করলে সঙ্গে সঙ্গে ধুয়ে ফেলুন। রাতে বা ঘরের ভেতরে ব্যবহার করুন — লাগিয়ে তারপর রোদে বের হবেন না। | |
| 419 |  | content FaceMask.warning | Use the juice fresh and throw away what you do not use — potato juice spoils quickly. This is a mild, supportive treatment, not a replacement for sunscreen and a brightening serum. | রস টাটকা ব্যবহার করুন এবং যা ব্যবহার করবেন না তা ফেলে দিন — আলুর রস দ্রুত নষ্ট হয়। এটি একটি মৃদু, সহায়ক যত্ন; সানস্ক্রিন ও উজ্জ্বলকারী সিরামের বিকল্প নয়। | |
| 420 |  | content FaceMaskIngredient.text | 1 egg white (separate from yolk carefully) | ১টি ডিমের সাদা অংশ (কুসুম থেকে সাবধানে আলাদা করুন) | |
| 421 |  | content FaceMaskIngredient.text | 1 tablespoon fresh cucumber juice (grate and squeeze) | ১ টেবিল চামচ টাটকা শসার রস (কুরিয়ে নিয়ে চিপে নিন) | |
| 422 |  | content FaceMaskIngredient.text | 1 tablespoon fresh tomato pulp (scoop from inside a ripe tomato) | ১ টেবিল চামচ টাটকা টমেটোর শাঁস (পাকা টমেটোর ভেতর থেকে চামচ দিয়ে তুলে নিন) | |
| 423 |  | content FaceMaskIngredient.text | 1 tablespoon full-fat milk | ১ টেবিল চামচ ফুল-ফ্যাট দুধ | |
| 424 |  | content FaceMaskIngredient.text | 1 tablespoon plain yogurt (no flavoring) | ১ টেবিল চামচ সাধারণ টক দই (কোনো ফ্লেভার ছাড়া) | |
| 425 |  | content FaceMaskIngredient.text | 1 tablespoon raw honey (unprocessed) | ১ টেবিল চামচ কাঁচা মধু (প্রক্রিয়াজাত নয়) | |
| 426 |  | content FaceMaskIngredient.text | 1 tablespoon rose water | ১ টেবিল চামচ গোলাপজল | |
| 427 |  | content FaceMaskIngredient.text | 1 teaspoon aloe vera gel | ১ চা চামচ অ্যালোভেরা জেল | |
| 428 |  | content FaceMaskIngredient.text | 1 teaspoon honey | ১ চা চামচ মধু | |
| 429 |  | content FaceMaskIngredient.text | 1 teaspoon neem powder or 4-5 fresh neem leaves ground to paste | ১ চা চামচ নিম গুঁড়া অথবা ৪–৫টি তাজা নিমপাতা বেটে তৈরি পেস্ট | |
| 430 |  | content FaceMaskIngredient.text | 1 teaspoon plain cold yogurt | ১ চা চামচ ঠান্ডা সাধারণ টক দই | |
| 431 |  | content FaceMaskIngredient.text | 1 teaspoon plain whole milk yogurt | ১ চা চামচ ফুল-ফ্যাট দুধের সাধারণ টক দই | |
| 432 |  | content FaceMaskIngredient.text | 1 teaspoon raw honey | ১ চা চামচ কাঁচা মধু | |
| 433 |  | content FaceMaskIngredient.text | 1 teaspoon sandalwood powder | ১ চা চামচ চন্দন গুঁড়া | |
| 434 |  | content FaceMaskIngredient.text | 2 tablespoons Multani Mitti (Fuller's Earth) | ২ টেবিল চামচ মুলতানি মাটি (Fuller's Earth) | |
| 435 |  | content FaceMaskIngredient.text | 2 tablespoons finely ground oats | ২ টেবিল চামচ মিহি করে গুঁড়া করা ওটস | |
| 436 |  | content FaceMaskIngredient.text | 2 tablespoons finely ground oats (blend rolled oats into powder) | ২ টেবিল চামচ মিহি করে গুঁড়া করা ওটস (রোলড ওটস ব্লেন্ড করে গুঁড়া করুন) | |
| 437 |  | content FaceMaskIngredient.text | 2 tablespoons fresh aloe vera gel (from the plant leaf if possible) | ২ টেবিল চামচ টাটকা অ্যালোভেরা জেল (সম্ভব হলে গাছের পাতা থেকে) | |
| 438 |  | content FaceMaskIngredient.text | 2 tablespoons fresh potato juice (grate a small raw potato and squeeze the juice) | ২ টেবিল চামচ টাটকা আলুর রস (একটি ছোট কাঁচা আলু কুরিয়ে রস চিপে নিন) | |
| 439 |  | content FaceMaskIngredient.text | 2 tablespoons plain full-fat yogurt | ২ টেবিল চামচ ফুল-ফ্যাট সাধারণ টক দই | |
| 440 |  | content FaceMaskIngredient.text | A few drops of rose water to adjust consistency | ঘনত্ব ঠিক করতে কয়েক ফোঁটা গোলাপজল | |
| 441 |  | content FaceMaskIngredient.text | A tiny pinch of turmeric (less than 1/8 teaspoon — turmeric stains) | খুব সামান্য এক চিমটি হলুদ (১/৮ চা চামচের কম — হলুদে দাগ পড়ে) | |
| 442 |  | content FaceMaskIngredient.text | Half a ripe banana, mashed smooth | অর্ধেকটা পাকা কলা, মসৃণ করে চটকানো | |
| 443 |  | content FaceMaskStep.text | Add rose water drops to reach a spreadable consistency. | লাগানোর মতো ঘনত্ব না আসা পর্যন্ত কয়েক ফোঁটা গোলাপজল যোগ করুন। | |
| 444 |  | content FaceMaskStep.text | Apply a thin, even layer to clean dry skin. | পরিষ্কার, শুকনো ত্বকে পাতলা ও সমান স্তরে লাগান। | |
| 445 |  | content FaceMaskStep.text | Apply to clean damp skin in a gentle circular motion. | পরিষ্কার, ভেজা ত্বকে আলতো করে গোল গোল করে লাগান। | |
| 446 | CLINICAL | content FaceMaskStep.text | Apply to clean skin avoiding the eye area. | চোখের চারপাশ বাদ দিয়ে পরিষ্কার ত্বকে লাগান। | |
| 447 |  | content FaceMaskStep.text | Apply to clean skin in upward strokes. | পরিষ্কার ত্বকে নিচ থেকে উপরের দিকে টেনে লাগান। | |
| 448 |  | content FaceMaskStep.text | Apply to clean skin or under-eye area with a cotton pad. | তুলার প্যাড দিয়ে পরিষ্কার ত্বকে বা চোখের নিচে লাগান। | |
| 449 |  | content FaceMaskStep.text | Apply to clean skin. | পরিষ্কার ত্বকে লাগান। | |
| 450 |  | content FaceMaskStep.text | Extract fresh aloe gel from a leaf or use pure store-bought gel. | পাতা থেকে টাটকা অ্যালোভেরা জেল বের করে নিন, অথবা দোকান থেকে কেনা খাঁটি জেল ব্যবহার করুন। | |
| 451 |  | content FaceMaskStep.text | Follow immediately with moisturizer. | সঙ্গে সঙ্গে ময়েশ্চারাইজার লাগান। | |
| 452 |  | content FaceMaskStep.text | Follow with moisturizer. | এরপর ময়েশ্চারাইজার লাগান। | |
| 453 |  | content FaceMaskStep.text | Follow with your regular moisturizer. | এরপর আপনার নিয়মিত ময়েশ্চারাইজার লাগান। | |
| 454 |  | content FaceMaskStep.text | Grate a small raw potato and press through a cloth to extract the juice. | একটি ছোট কাঁচা আলু কুরিয়ে কাপড়ে চেপে রস বের করুন। | |
| 455 |  | content FaceMaskStep.text | Grate cucumber and press to extract juice. | শসা কুরিয়ে চেপে রস বের করুন। | |
| 456 |  | content FaceMaskStep.text | Leave on for 10 minutes, less if it tingles. | ১০ মিনিট রেখে দিন, চিনচিন করলে আরও কম সময়। | |
| 457 |  | content FaceMaskStep.text | Leave on for 10 minutes. | ১০ মিনিট রেখে দিন। | |
| 458 |  | content FaceMaskStep.text | Leave on for 10 to 12 minutes — not until fully dry. | ১০ থেকে ১২ মিনিট রেখে দিন — পুরোপুরি শুকানো পর্যন্ত নয়। | |
| 459 |  | content FaceMaskStep.text | Leave on for 15 minutes — the mask will feel tight as it dries. | ১৫ মিনিট রেখে দিন — শুকানোর সময় মাস্কটি টানটান লাগবে। | |
| 460 |  | content FaceMaskStep.text | Leave on for 15 minutes. | ১৫ মিনিট রেখে দিন। | |
| 461 |  | content FaceMaskStep.text | Leave on for 15 to 20 minutes. | ১৫ থেকে ২০ মিনিট রেখে দিন। | |
| 462 |  | content FaceMaskStep.text | Mash banana until no lumps remain. | কোনো দলা না থাকা পর্যন্ত কলা চটকান। | |
| 463 |  | content FaceMaskStep.text | Mix all ingredients into a smooth paste. | সব উপকরণ মিশিয়ে মসৃণ পেস্ট তৈরি করুন। | |
| 464 |  | content FaceMaskStep.text | Mix all ingredients to a smooth paste. | সব উপকরণ মিশিয়ে একটি মসৃণ পেস্ট বানান। | |
| 465 |  | content FaceMaskStep.text | Mix all ingredients until smooth. | মসৃণ না হওয়া পর্যন্ত সব উপকরণ মেশান। | |
| 466 |  | content FaceMaskStep.text | Mix all three ingredients. | তিনটি উপকরণই একসঙ্গে মেশান। | |
| 467 |  | content FaceMaskStep.text | Mix in honey. | মধু মিশিয়ে নিন। | |
| 468 |  | content FaceMaskStep.text | Mix in milk and honey. | দুধ ও মধু মিশিয়ে নিন। | |
| 469 |  | content FaceMaskStep.text | Mix ingredients into a thick paste. | উপকরণগুলো মিশিয়ে ঘন পেস্ট তৈরি করুন। | |
| 470 |  | content FaceMaskStep.text | Mix potato juice, rose water and aloe vera together. | আলুর রস, গোলাপজল ও অ্যালোভেরা একসঙ্গে মেশান। | |
| 471 |  | content FaceMaskStep.text | Mix tomato pulp and sandalwood powder into a paste. | টমেটোর শাঁস ও চন্দন গুঁড়া মিশিয়ে পেস্ট তৈরি করুন। | |
| 472 | CLINICAL | content FaceMaskStep.text | Patch test on your jaw and wait 24 hours before using it on your face. | চোয়ালে প্যাচ টেস্ট করুন এবং মুখে ব্যবহারের আগে ২৪ ঘণ্টা অপেক্ষা করুন। | |
| 473 | CLINICAL | content FaceMaskStep.text | Patch test on your jaw first — tomato is acidic. | আগে চোয়ালে প্যাচ টেস্ট করুন — টমেটো অম্লীয়। | |
| 474 |  | content FaceMaskStep.text | Rinse gently with cool water. | হালকা ঠান্ডা পানি দিয়ে আলতো করে ধুয়ে ফেলুন। | |
| 475 |  | content FaceMaskStep.text | Rinse thoroughly with lukewarm water. | কুসুম গরম পানি দিয়ে ভালোভাবে ধুয়ে ফেলুন। | |
| 476 |  | content FaceMaskStep.text | Rinse with cool to lukewarm water. | হালকা ঠান্ডা বা কুসুম গরম পানি দিয়ে ধুয়ে ফেলুন। | |
| 477 |  | content FaceMaskStep.text | Rinse with cool water using gentle circular motions. | হালকা ঠান্ডা পানি দিয়ে আলতো করে গোল গোল করে ধুয়ে ফেলুন। | |
| 478 |  | content FaceMaskStep.text | Rinse with cool water. | হালকা ঠান্ডা পানি দিয়ে ধুয়ে ফেলুন। | |
| 479 |  | content FaceMaskStep.text | Wash your hands and any bowl that touched raw egg. | হাত এবং কাঁচা ডিম লেগেছে এমন যেকোনো বাটি ধুয়ে ফেলুন। | |
| 480 |  | content FaceMaskStep.text | Whisk egg white until slightly foamy. | ডিমের সাদা অংশ হালকা ফেনা না হওয়া পর্যন্ত ফেটিয়ে নিন। | |
| 481 |  | content SkinGoal.label | Anti-Aging Prevention | বয়সের ছাপ প্রতিরোধ | |
| 482 |  | content SkinGoal.label | Control Oiliness Throughout the Day | সারাদিন তেলতেলে ভাব নিয়ন্ত্রণ | |
| 483 |  | content SkinGoal.label | Even Skin Tone | ত্বকের রং সমান করা | |
| 484 |  | content SkinGoal.label | Fade Acne Scars and Marks | ব্রণের ক্ষতচিহ্ন ও দাগ হালকা করা | |
| 485 |  | content SkinGoal.label | Glass Skin | গ্লাস স্কিন (কাচের মতো মসৃণ ত্বক) | |
| 486 |  | content SkinGoal.label | Natural Glow | প্রাকৃতিক উজ্জ্বলতা | |
| 487 |  | content SkinGoal.label | Plump and Hydrated Look | ভরাট ও আর্দ্র ত্বক | |
| 488 |  | content SkinGoal.label | Smaller-Looking Pores | লোমকূপ ছোট দেখানো | |
| 489 |  | content SkinGoal.roadmap_text | A natural glow comes from good hydration, regular gentle exfoliation, and antioxidant protection. Your routine already starts building this from Phase 1 with barrier repair and hydration. In Phase 3, Vitamin C and gentle exfoliation are added to amplify the glow effect. | প্রাকৃতিক উজ্জ্বলতা আসে ভালো আর্দ্রতা, নিয়মিত কোমল এক্সফোলিয়েশন এবং অ্যান্টিঅক্সিডেন্ট সুরক্ষা থেকে। ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার) মেরামত ও আর্দ্রতার মাধ্যমে আপনার রুটিন ধাপ ১ থেকেই এটি গড়ে তুলতে শুরু করে। ধাপ ৩-এ উজ্জ্বলতা আরও বাড়াতে Vitamin C এবং কোমল এক্সফোলিয়েশন যোগ করা হয়। | |
| 490 | CLINICAL | content SkinGoal.roadmap_text | Even tone means reducing melanin overproduction and clearing existing dark marks — evening out patchiness, not changing your natural skin colour. SPF every morning is the most important step. Without it, brightening ingredients cannot win against the sun. The brightening actives introduced in Phase 2 already serve this goal, and Phase 3 can combine two if your skin tolerates it. Avoid any cream promising fast whitening — unregulated products in this category have been found to contain mercury and high-dose hydroquinone. | ত্বকের রং সমান করা মানে অতিরিক্ত মেলানিন তৈরি কমানো এবং বিদ্যমান কালো দাগ দূর করা — ছোপ ছোপ ভাব সমান করা, আপনার স্বাভাবিক গায়ের রং বদলানো নয়। প্রতিদিন সকালে SPF সবচেয়ে গুরুত্বপূর্ণ ধাপ। এটি ছাড়া উজ্জ্বলকারী উপাদান রোদের সঙ্গে পেরে উঠতে পারে না। ধাপ ২-এ শুরু করা উজ্জ্বলকারী অ্যাকটিভ উপাদানগুলো ইতিমধ্যে এই লক্ষ্যে কাজ করে, এবং ত্বক সহ্য করলে ধাপ ৩-এ দুটি একসঙ্গে ব্যবহার করা যেতে পারে। দ্রুত ফর্সা করার প্রতিশ্রুতি দেয় এমন যেকোনো ক্রিম এড়িয়ে চলুন — এই ধরনের অনিয়ন্ত্রিত পণ্যে পারদ (mercury) ও উচ্চমাত্রার hydroquinone পাওয়া গেছে। | |
| 491 | CLINICAL | content SkinGoal.roadmap_text | Flat brown or red marks left behind by old spots will fade, and this routine speeds that up. Pitted or indented scars are a different thing — those are texture damage and creams will not fill them. That needs a dermatologist and an in-clinic treatment. You also cannot fade marks while new breakouts are still forming, so Phase 2 clears active acne first. | পুরোনো ব্রণের রেখে যাওয়া সমতল বাদামি বা লাল দাগ হালকা হয়ে যাবে, আর এই রুটিন সেটি দ্রুত করে। গর্তের মতো বা বসে যাওয়া ক্ষতচিহ্ন আলাদা বিষয় — সেগুলো ত্বকের গঠনের ক্ষতি, ক্রিম দিয়ে তা ভরাট হবে না। এর জন্য চর্মরোগ বিশেষজ্ঞ এবং ক্লিনিকে চিকিৎসা দরকার। নতুন ব্রণ উঠতে থাকা অবস্থায় দাগ হালকা করাও সম্ভব নয়, তাই ধাপ ২-এ আগে সক্রিয় ব্রণ সারানো হয়। | |
| 492 |  | content SkinGoal.roadmap_text | Glass skin is the result of deep, consistent hydration and a completely intact skin barrier. It cannot be achieved over active acne or a compromised barrier — the surface texture will not be clear. Phase 1 and 2 build the barrier and clear congestion. Phase 3 introduces layered hydration and a sealing oil that creates the glass-like finish. Worth saying plainly: much of what you see online is lighting, makeup and editing. Healthy, hydrated skin is the real target. | গ্লাস স্কিন হলো গভীর, নিয়মিত আর্দ্রতা এবং পুরোপুরি অক্ষত ত্বকের সুরক্ষা-স্তর (ব্যারিয়ার)-এর ফল। সক্রিয় ব্রণ বা দুর্বল ব্যারিয়ার থাকা অবস্থায় এটি পাওয়া সম্ভব নয় — ত্বকের উপরিভাগ মসৃণ ও পরিষ্কার হবে না। ধাপ ১ ও ২ ব্যারিয়ার গড়ে তোলে এবং লোমকূপে জমে থাকা ময়লা-তেল পরিষ্কার করে। ধাপ ৩-এ স্তরে স্তরে আর্দ্রতা এবং আর্দ্রতা আটকে রাখার একটি তেল যোগ করা হয়, যা কাচের মতো ফিনিশ তৈরি করে। স্পষ্ট করে বলা ভালো: অনলাইনে যা দেখেন তার অনেকটাই আলো, মেকআপ আর এডিটিংয়ের ফল। স্বাস্থ্যকর, আর্দ্র ত্বকই আসল লক্ষ্য। | |
| 493 |  | content SkinGoal.roadmap_text | Long-term oil control comes from consistent sebum regulation, not from stripping the skin. Over-washing is the single most common cause of worse oiliness — skin compensates for what you remove. Niacinamide in Phase 2 already begins this work, and Phase 3 can add Zinc PCA alongside it. In Bangladesh's humidity, blotting paper during the day does more than another cleanse. | দীর্ঘমেয়াদি তেল নিয়ন্ত্রণ আসে নিয়মিত সেবাম (ত্বকের তেল) নিয়ন্ত্রণ থেকে, ত্বক থেকে তেল পুরোপুরি তুলে ফেলা থেকে নয়। বারবার মুখ ধোয়াই তেলতেলে ভাব বেড়ে যাওয়ার একক সবচেয়ে সাধারণ কারণ — আপনি যা তুলে ফেলেন, ত্বক তা পূরণ করে নেয়। ধাপ ২-এর Niacinamide ইতিমধ্যে এই কাজ শুরু করে, এবং ধাপ ৩-এ এর সঙ্গে Zinc PCA যোগ করা যেতে পারে। বাংলাদেশের আর্দ্র আবহাওয়ায় দিনের বেলা ব্লটিং পেপার আরেকবার মুখ ধোয়ার চেয়ে বেশি কাজ করে। | |
| 494 |  | content SkinGoal.roadmap_text | Plump hydrated skin starts in Phase 1 — the entire barrier repair phase is building this foundation. This goal has no blocking concerns. Phase 3 adds a sealing facial oil at night to lock hydration in and amplify the plump effect. | ভরাট, আর্দ্র ত্বকের শুরু ধাপ ১ থেকেই — পুরো ব্যারিয়ার মেরামত ধাপটিই এর ভিত্তি তৈরি করছে। এই লক্ষ্যে বাধা দেয় এমন কোনো সমস্যা নেই। ধাপ ৩-এ রাতে আর্দ্রতা আটকে রাখার একটি ফেসিয়াল অয়েল যোগ করা হয়, যা আর্দ্রতা ধরে রাখে এবং ভরাট ভাব আরও বাড়ায়। | |
| 495 |  | content SkinGoal.roadmap_text | Pore size is largely genetic — nothing shrinks a pore permanently. What changes is how visible they are, and pores look smaller when they are not packed with sebum. Niacinamide in Phase 2 already starts this by regulating oil. Phase 3 maintains it with a BHA toner used twice a week as upkeep, not daily. | লোমকূপের আকার মূলত বংশগত — কোনো কিছুই লোমকূপ স্থায়ীভাবে ছোট করে না। যা বদলায় তা হলো এগুলো কতটা দেখা যায়, আর লোমকূপ সেবামে (ত্বকের তেলে) ঠাসা না থাকলে ছোট দেখায়। ধাপ ২-এর Niacinamide তেল নিয়ন্ত্রণ করে ইতিমধ্যে এই কাজ শুরু করে। ধাপ ৩-এ রক্ষণাবেক্ষণের জন্য সপ্তাহে দুইবার BHA টোনার দিয়ে এটি ধরে রাখা হয়, প্রতিদিন নয়। | |
| 496 | CLINICAL | content SkinGoal.roadmap_text | The best anti-aging step is sunscreen every single morning — it is already in your Phase 1 routine and it outperforms every serum in this list. In Phase 3, Retinol is introduced if your skin is stable and tolerating actives. Start at 0.025% twice a week. Increase only when your skin has gone a full month without irritation, not on a fixed schedule. Peptides can be added alongside for collagen support. Retinol is not suitable during pregnancy or breastfeeding. | বয়সের ছাপ প্রতিরোধে সবচেয়ে ভালো ধাপ হলো প্রতিদিন সকালে সানস্ক্রিন — এটি ইতিমধ্যে আপনার ধাপ ১-এর রুটিনে আছে, এবং এই তালিকার যেকোনো সিরামের চেয়ে বেশি কার্যকর। ত্বক স্থিতিশীল থাকলে এবং অ্যাকটিভ উপাদান সহ্য করলে ধাপ ৩-এ Retinol শুরু করা হয়। 0.025% দিয়ে সপ্তাহে দুইবার শুরু করুন। নির্দিষ্ট সময়সূচি ধরে নয়, শুধু তখনই বাড়াবেন যখন আপনার ত্বক পুরো এক মাস কোনো জ্বালা ছাড়া কাটিয়েছে। কোলাজেনের সহায়তার জন্য এর সঙ্গে Peptides যোগ করা যেতে পারে। গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় Retinol উপযুক্ত নয়। | |

## Fashion content (Sprint 4): palettes, shape tips and later fashion tables

Stored in the `*_bn` columns of the fashion content tables; fix a line with a new frozen content module and data migration.
Rows marked **CHECK** had no settled Bangla word; the note says why.

| # | Flag | Where | English | Bangla draft | Note | Reviewer OK? |
|---|---|---|---|---|---|---|
| 1 |  | suit_colours | Navy | নেভি |  | |
| 2 |  | suit_colours | Charcoal | চারকোল |  | |
| 3 |  | suit_colours | Mid-grey | মাঝারি ধূসর |  | |
| 4 |  | suit_colours | Light grey | হালকা ধূসর |  | |
| 5 |  | suit_colours | Blue-grey | নীলচে ধূসর |  | |
| 6 |  | suit_colours | Brown | বাদামি |  | |
| 7 |  | suit_colours | Chocolate brown | চকলেট বাদামি |  | |
| 8 |  | suit_colours | Olive | অলিভ |  | |
| 9 |  | suit_colours | Stone | স্টোন |  | |
| 10 |  | suit_colours | Beige | বেইজ |  | |
| 11 |  | suit_colours | Cream | ক্রিম |  | |
| 12 |  | suit_colours | Burgundy | বারগান্ডি |  | |
| 13 |  | suit_colours | Black | কালো |  | |
| 14 |  | suit_fabrics | Poly-viscose (TR) | পলি-ভিসকোস (TR) |  | |
| 15 |  | suit_fabrics | Cheap; resists creases; holds colour; easy to find. | সস্তা; সহজে কোঁচকায় না; রং টেকে; সহজে পাওয়া যায়। |  | |
| 16 | CHECK | suit_fabrics | Traps heat and sweat in humid weather; can look shiny; pills over time. | ভ্যাপসা গরমে তাপ ও ঘাম আটকে রাখে; চকচকে দেখাতে পারে; সময়ের সাথে রোঁয়া ওঠে। | 'pills' (bobbling) wording; check. | |
| 17 |  | suit_fabrics | Cotton twill | কটন টুইল |  | |
| 18 |  | suit_fabrics | Breathable; cheap; a casual summer look. | বাতাস চলাচল করে; সস্তা; গরমের ক্যাজুয়াল লুক। |  | |
| 19 |  | suit_fabrics | Creases; less formal; fades. | কোঁচকায়; কম ফরমাল; রং ফিকে হয়। |  | |
| 20 |  | suit_fabrics | Poly-wool blend | পলি-উল ব্লেন্ড |  | |
| 21 |  | suit_fabrics | Better drape and breathes better than TR; resists creases; good office value. | TR-এর চেয়ে ঝুল ভালো, বাতাসও বেশি চলাচল করে; সহজে কোঁচকায় না; অফিসের জন্য দামে ভালো। |  | |
| 22 |  | suit_fabrics | Warmer than pure wool; quality varies a lot. | খাঁটি উলের চেয়ে গরম; মানের অনেক তারতম্য। |  | |
| 23 |  | suit_fabrics | Linen or linen blend | লিনেন বা লিনেন ব্লেন্ড |  | |
| 24 |  | suit_fabrics | The coolest option; casual, summer and Eid looks. | সবচেয়ে ঠান্ডা কাপড়; ক্যাজুয়াল, গরম ও ঈদের লুক। |  | |
| 25 |  | suit_fabrics | Creases heavily; less formal; not for interviews. | খুব কোঁচকায়; কম ফরমাল; ইন্টারভিউয়ের জন্য নয়। |  | |
| 26 |  | suit_fabrics | Tropical or high-twist wool | ট্রপিক্যাল বা হাই-টুইস্ট উল |  | |
| 27 |  | suit_fabrics | Breathes best while staying formal; springs back from creases; lasts. | ফরমাল থেকেও সবচেয়ে ভালো বাতাস চলাচল; ভাঁজ নিজে থেকে মিলিয়ে যায়; টেকসই। |  | |
| 28 |  | suit_fabrics | Costs more; buy from a shop you trust. | দাম বেশি; বিশ্বস্ত দোকান থেকে কিনুন। |  | |
| 29 |  | suit_fabrics | Fine worsted wool (Super 100s–130s) | মিহি ওরস্টেড উল (Super 100s–130s) |  | |
| 30 |  | suit_fabrics | Smooth, light and formal drape. | মসৃণ, হালকা ও ফরমাল ঝুল। |  | |
| 31 |  | suit_fabrics | Higher Super numbers crease and wear faster; costly; delicate. | Super নম্বর যত বেশি, তত দ্রুত কোঁচকায় ও ক্ষয় হয়; দামি; নাজুক। |  | |
| 32 |  | suit_fabrics | Wool-linen blend | উল-লিনেন ব্লেন্ড |  | |
| 33 |  | suit_fabrics | Cool and textured; a summer-wedding look. | ঠান্ডা ও টেক্সচারওয়ালা; গরমের বিয়ের লুক। |  | |
| 34 |  | suit_fabrics | Creases a little; less formal than worsted. | একটু কোঁচকায়; ওরস্টেডের চেয়ে কম ফরমাল। |  | |
| 35 |  | suit_options | British (structured) | ব্রিটিশ (মজবুত গড়ন) |  | |
| 36 |  | suit_options | Padded, square shoulder; longer jacket; closed front; shaped waist. | প্যাড দেওয়া চৌকো কাঁধ; লম্বা জ্যাকেট; সামনে বন্ধ; কোমরে শেপ করা। |  | |
| 37 |  | suit_options | Narrow or sloping shoulders; formal and office wear; air-conditioned places. | সরু বা ঢালু কাঁধ; ফরমাল ও অফিসের পোশাক; এসি জায়গা। |  | |
| 38 | CHECK | suit_options | Roman (sharp, light) | রোমান (শার্প, হালকা) | Our name for the Italian Roman cut; check that the Bangla reads naturally. | |
| 39 |  | suit_options | Light shoulder padding; clean chest; strong waist; sharp lapel. | কাঁধে হালকা প্যাড; পরিষ্কার বুক; কোমরে স্পষ্ট শেপ; শার্প ল্যাপেল। |  | |
| 40 |  | suit_options | Most builds; weddings; a sharp look without heavy structure. | বেশিরভাগ গড়নে মানায়; বিয়ে; ভারী গড়ন ছাড়াই শার্প লুক। |  | |
| 41 |  | suit_options | Neapolitan (soft) | নেপলিটান (নরম) |  | |
| 42 |  | suit_options | No shoulder padding; shorter jacket; front opens below the button; light or no lining. | কাঁধে প্যাড নেই; ছোট জ্যাকেট; বোতামের নিচে সামনেটা খোলা; হালকা লাইনিং বা লাইনিং ছাড়া। |  | |
| 43 |  | suit_options | Broad shoulders; hot weather; relaxed or smart-casual wear. | চওড়া কাঁধ; গরম আবহাওয়া; আরামদায়ক বা স্মার্ট-ক্যাজুয়াল পোশাক। |  | |
| 44 |  | suit_options | Single-breasted | সিঙ্গেল-ব্রেস্টেড |  | |
| 45 |  | suit_options | One column of buttons and a small overlap. Can be worn open. | এক সারি বোতাম, সামনে অল্প ওভারল্যাপ। খোলা রেখেও পরা যায়। |  | |
| 46 |  | suit_options | Everyone, every occasion. | সবার জন্য, সব অনুষ্ঠানে। |  | |
| 47 |  | suit_options | Double-breasted (6×2) | ডাবল-ব্রেস্টেড (6×2) |  | |
| 48 |  | suit_options | Wide overlap, six buttons, two fasten. Peak lapel. Always worn buttoned. | সামনে চওড়া ওভারল্যাপ, ছয়টি বোতাম, লাগানো হয় দুটি। পিক ল্যাপেল। সবসময় বোতাম লাগিয়ে পরতে হয়। |  | |
| 49 |  | suit_options | Tall, slim or broad-shouldered builds; evening events and weddings. | লম্বা, চিকন বা চওড়া কাঁধের গড়ন; সন্ধ্যার অনুষ্ঠান ও বিয়ে। |  | |
| 50 |  | suit_options | One button | এক বোতাম |  | |
| 51 |  | suit_options | Very deep V; dressier, evening feel. | খুব গভীর V; বেশি ফরমাল, সন্ধ্যার আমেজ। |  | |
| 52 |  | suit_options | Short men; slim builds; receptions. | খাটো পুরুষ; চিকন গড়ন; রিসেপশন। |  | |
| 53 |  | suit_options | Two buttons | দুই বোতাম |  | |
| 54 |  | suit_options | Deep V; fasten the top button only. | গভীর V; শুধু উপরের বোতামটি লাগান। |  | |
| 55 |  | suit_options | Everyone. | সবার জন্য। |  | |
| 56 |  | suit_options | Three buttons | তিন বোতাম |  | |
| 57 |  | suit_options | Higher stance, shallow V; fasten the middle button (top optional). | বোতাম উঁচুতে, অগভীর V; মাঝের বোতামটি লাগান (উপরেরটি ইচ্ছা হলে)। |  | |
| 58 |  | suit_options | Tall men with a long torso. | লম্বা পুরুষ, যাঁদের শরীরের উপরের অংশ লম্বা। |  | |
| 59 | CHECK | suit_options | 3-roll-2 | 3-রোল-2 | Tailoring jargon kept close to the English; confirm that tailors understand it. | |
| 60 |  | suit_options | Three buttons; the top one rolls into the lapel. Fasten the middle one. | তিন বোতাম; উপরেরটি ল্যাপেলের ভাঁজে ঢুকে যায়। মাঝেরটি লাগান। |  | |
| 61 |  | suit_options | Most builds; a softer Italian look. | বেশিরভাগ গড়নে মানায়; নরম ইতালিয়ান লুক। |  | |
| 62 |  | suit_options | Notch lapel | নচ ল্যাপেল |  | |
| 63 |  | suit_options | A step-shaped notch where the collar meets the lapel. | কলার আর ল্যাপেল যেখানে মেলে, সেখানে সিঁড়ির মতো একটি খাঁজ। |  | |
| 64 |  | suit_options | Everyone; office and interviews. | সবার জন্য; অফিস ও ইন্টারভিউ। |  | |
| 65 |  | suit_options | Peak lapel | পিক ল্যাপেল |  | |
| 66 |  | suit_options | Points rise toward the shoulder and add width up top. | ল্যাপেলের কোনা কাঁধের দিকে উঠে যায়, উপরের অংশ চওড়া দেখায়। |  | |
| 67 |  | suit_options | Narrow shoulders; short men; weddings; every double-breasted jacket. | সরু কাঁধ; খাটো পুরুষ; বিয়ে; সব ডাবল-ব্রেস্টেড জ্যাকেট। |  | |
| 68 |  | suit_options | Shawl collar | শাল কলার |  | |
| 69 |  | suit_options | One rounded curve, no notch. Dinner jacket only. | খাঁজ ছাড়া একটানা গোল বাঁক। শুধু ডিনার জ্যাকেটে। |  | |
| 70 |  | suit_options | Groom's reception or an evening event only. | শুধু বরের রিসেপশন বা সন্ধ্যার অনুষ্ঠানে। |  | |
| 71 |  | suit_options | Slim lapel (6–7 cm) | সরু ল্যাপেল (6–7 সেমি) |  | |
| 72 |  | suit_options | Narrow and modern. | সরু ও আধুনিক। |  | |
| 73 |  | suit_options | Slim men with narrow shoulders; slim ties. | সরু কাঁধের চিকন পুরুষ; সরু টাই। |  | |
| 74 |  | suit_options | Medium lapel (8–9 cm) | মাঝারি ল্যাপেল (8–9 সেমি) |  | |
| 75 |  | suit_options | The classic width. | প্রচলিত ক্লাসিক মাপ। |  | |
| 76 |  | suit_options | Wide lapel (10 cm or more) | চওড়া ল্যাপেল (10 সেমি বা বেশি) |  | |
| 77 |  | suit_options | Strong; often with a peak lapel or double-breasted. | জোরালো লুক; সাধারণত পিক ল্যাপেল বা ডাবল-ব্রেস্টেডের সাথে। |  | |
| 78 |  | suit_options | Broad chest; tall men. | চওড়া বুক; লম্বা পুরুষ। |  | |
| 79 |  | suit_options | Double vents | ডাবল ভেন্ট |  | |
| 80 |  | suit_options | Two slits at the sides of the back. | পেছনের দুই পাশে দুটি কাটা। |  | |
| 81 |  | suit_options | Everyone; a seat or hip larger than the waist. | সবার জন্য; কোমরের চেয়ে হিপ বড় হলে। |  | |
| 82 | CHECK | suit_options | Single centre vent | সিঙ্গেল ভেন্ট (মাঝখানে) | Check the term tailors use for one centre vent. | |
| 83 |  | suit_options | One slit at the centre of the back. | পেছনের মাঝখানে একটি কাটা। |  | |
| 84 |  | suit_options | Slim builds; costs a little less to make. | চিকন গড়ন; বানাতে একটু কম খরচ। |  | |
| 85 |  | suit_options | No vent | ভেন্ট ছাড়া |  | |
| 86 |  | suit_options | A closed back: the cleanest line, less room to move. | পেছন বন্ধ: সবচেয়ে পরিষ্কার লাইন, তবে নড়াচড়ার জায়গা কম। |  | |
| 87 |  | suit_options | Formal or evening jackets; slim men who stand more than sit. | ফরমাল বা সন্ধ্যার জ্যাকেট; চিকন পুরুষ, যাঁরা বসার চেয়ে দাঁড়িয়ে থাকেন বেশি। |  | |
| 88 |  | suit_options | Flap pockets | ফ্ল্যাপ পকেট |  | |
| 89 |  | suit_options | The business standard. | অফিসের প্রচলিত স্টাইল। |  | |
| 90 |  | suit_options | Office and every day. | অফিস ও প্রতিদিনের জন্য। |  | |
| 91 |  | suit_options | Jetted pockets | জেটেড পকেট |  | |
| 92 |  | suit_options | A slit with no flap; sleeker. | ঢাকনা ছাড়া কাটা পকেট; বেশি মসৃণ দেখায়। |  | |
| 93 |  | suit_options | Weddings, evening wear, dinner jackets. | বিয়ে, সন্ধ্যার পোশাক, ডিনার জ্যাকেট। |  | |
| 94 |  | suit_options | Patch pockets | প্যাচ পকেট |  | |
| 95 |  | suit_options | Sewn on the outside; casual. | বাইরে থেকে সেলাই করা; ক্যাজুয়াল। |  | |
| 96 |  | suit_options | Linen or cotton summer suits. | লিনেন বা সুতির গরমের স্যুট। |  | |
| 97 |  | suit_options | No break | নো ব্রেক |  | |
| 98 |  | suit_options | The hem just touches the shoe. | প্যান্টের নিচের প্রান্ত জুতো সবে ছুঁয়ে থাকে। |  | |
| 99 |  | suit_options | Short men; slim trousers. | খাটো পুরুষ; চাপা প্যান্ট। |  | |
| 100 |  | suit_options | Quarter break | কোয়ার্টার ব্রেক |  | |
| 101 |  | suit_options | A slight touch and a faint crease. | জুতোয় হালকা ছোঁয়া, সামান্য ভাঁজ। |  | |
| 102 |  | suit_options | Most men. | বেশিরভাগ পুরুষ। |  | |
| 103 |  | suit_options | Half break | হাফ ব্রেক |  | |
| 104 |  | suit_options | One soft fold over the shoe. | জুতোর উপর একটি নরম ভাঁজ। |  | |
| 105 |  | suit_options | Conservative office wear; tall men. | রক্ষণশীল অফিস পোশাক; লম্বা পুরুষ। |  | |
| 106 |  | suit_options | Mid rise | মিড রাইজ |  | |
| 107 |  | suit_options | Sits just below the navel. | নাভির একটু নিচে বসে। |  | |
| 108 |  | suit_options | High rise | হাই রাইজ |  | |
| 109 |  | suit_options | Sits at the navel, often with pleats. | নাভি বরাবর বসে, প্রায়ই প্লিটসহ। |  | |
| 110 |  | suit_options | Short legs, a long torso or a larger stomach. | খাটো পা, লম্বা শরীরের উপরের অংশ বা বড় পেট। |  | |
| 111 |  | suit_options | Two-piece | টু-পিস |  | |
| 112 |  | suit_options | Jacket and trousers. | জ্যাকেট ও প্যান্ট। |  | |
| 113 |  | suit_options | Everyday wear and hot weather. | প্রতিদিনের পোশাক ও গরম আবহাওয়া। |  | |
| 114 |  | suit_options | Three-piece | থ্রি-পিস |  | |
| 115 |  | suit_options | Jacket, trousers and a waistcoat. | জ্যাকেট, প্যান্ট ও ওয়েস্টকোট। |  | |
| 116 |  | suit_options | Weddings, receptions and tall men. | বিয়ে, রিসেপশন ও লম্বা পুরুষ। |  | |
| 117 |  | suit_rules | Black in daylight looks harsh; very pale beige washes you out. | দিনের আলোয় কালো কড়া দেখায়; খুব হালকা বেইজে মুখ ফ্যাকাশে লাগে। |  | |
| 118 |  | suit_rules | Very pale beige or stone close to your skin colour. | গায়ের রঙের কাছাকাছি খুব হালকা বেইজ বা স্টোন। |  | |
| 119 |  | suit_rules | Camel, mustard-brown and olive. | ক্যামেল, সরিষা-বাদামি ও অলিভ। |  | |
| 120 |  | suit_rules | Pale yellow-beige close to your skin colour. | গায়ের রঙের কাছাকাছি হালকা হলদেটে বেইজ। |  | |
| 121 |  | suit_rules | Beige that matches your skin colour exactly. | গায়ের রঙের সাথে হুবহু মেলে এমন বেইজ। |  | |
| 122 |  | suit_rules | Mustard, orange-brown and khaki. | সরিষা, কমলাটে বাদামি ও খাকি। |  | |
| 123 |  | suit_rules | Grey-green that dulls the face. | মুখ নিষ্প্রভ করে এমন ধূসর-সবুজ। |  | |
| 124 |  | suit_rules | A dull mid-brown close to your skin colour. | গায়ের রঙের কাছাকাছি নিষ্প্রভ মাঝারি বাদামি। |  | |
| 125 |  | suit_rules | Khaki and mustard. | খাকি ও সরিষা রং। |  | |
| 126 |  | suit_rules | A mid-brown that matches your skin colour. | গায়ের রঙের সাথে মেলে এমন মাঝারি বাদামি। |  | |
| 127 |  | suit_rules | A brown that matches your skin colour. | গায়ের রঙের সাথে মেলে এমন বাদামি। |  | |
| 128 |  | suit_rules | Dull khaki. | নিষ্প্রভ খাকি। |  | |
| 129 |  | suit_rules | A dark brown that matches your skin colour (too little contrast). | গায়ের রঙের সাথে মেলে এমন গাঢ় বাদামি (কনট্রাস্ট খুব কম)। |  | |
| 130 |  | suit_rules | A dark brown that matches your skin colour. | গায়ের রঙের সাথে মেলে এমন গাঢ় বাদামি। |  | |
| 131 |  | suit_rules | A dark brown that matches your skin colour; a very dull olive. | গায়ের রঙের সাথে মেলে এমন গাঢ় বাদামি; খুব নিষ্প্রভ অলিভ। |  | |
| 132 |  | suit_rules | The easy shape: most styles work. Keep the fit close and avoid boxy jackets. | সহজ গড়ন: বেশিরভাগ স্টাইলই মানায়। ফিটিং গায়ের কাছাকাছি রাখুন, বাক্সের মতো ঢিলা জ্যাকেট এড়িয়ে চলুন। |  | |
| 133 | CHECK | suit_rules | No shoulder padding. Avoid double-breasted and short jackets. Fit the chest, then take in the waist. | কাঁধে প্যাড দেবেন না। ডাবল-ব্রেস্টেড ও ছোট জ্যাকেট এড়িয়ে চলুন। আগে বুকের মাপে ফিট করুন, তারপর কোমর চাপান। | 'take in the waist' wording; check. | |
| 134 |  | suit_rules | A shaped waist and some shoulder structure create a V. Double-breasted adds shape too. | কোমরে শেপ আর কাঁধে কিছুটা গড়ন মিলে V আকার তৈরি হয়। ডাবল-ব্রেস্টেডও শেপ বাড়ায়। |  | |
| 135 |  | suit_rules | Shoulder structure and peak lapels widen the top. The jacket should cover the seat; keep the trousers straight. | কাঁধের গড়ন ও পিক ল্যাপেল উপরের অংশ চওড়া করে। জ্যাকেট যেন হিপ ঢেকে রাখে; প্যান্ট সোজা রাখুন। |  | |
| 136 |  | suit_rules | A deep V with the button at the natural waist. Avoid double-breasted, wide pocket flaps and tight trousers. | গভীর V, বোতাম স্বাভাবিক কোমর বরাবর। ডাবল-ব্রেস্টেড, চওড়া পকেট ফ্ল্যাপ ও আঁটসাঁট প্যান্ট এড়িয়ে চলুন। |  | |
| 137 |  | suit_rules | Keep a long, unbroken line: a low button, a slightly shorter jacket, no or a quarter break, one colour top to bottom. | একটানা লম্বা লাইন রাখুন: নিচু বোতাম, একটু ছোট জ্যাকেট, নো ব্রেক বা কোয়ার্টার ব্রেক, উপর থেকে নিচ এক রং। |  | |
| 138 |  | suit_rules | A jacket long enough to cover the seat; a half break is fine; a three-piece suits you well. | হিপ ঢাকার মতো লম্বা জ্যাকেট; হাফ ব্রেক চলবে; থ্রি-পিস আপনাকে ভালো মানায়। |  | |
| 139 |  | suit_rules | Office | অফিস |  | |
| 140 |  | suit_rules | Light tropical wool or TR. Plain or a subtle stripe. No black. | হালকা ট্রপিক্যাল উল বা TR। প্লেইন বা হালকা স্ট্রাইপ। কালো নয়। |  | |
| 141 |  | suit_rules | Interview | ইন্টারভিউ |  | |
| 142 |  | suit_rules | Plain and well fitted, with black oxford shoes and a quiet tie. | প্লেইন ও ঠিকঠাক ফিটিং, সাথে কালো অক্সফোর্ড জুতো ও সাদামাটা টাই। |  | |
| 143 |  | suit_rules | Wedding guest | বিয়ের অতিথি |  | |
| 144 |  | suit_rules | Don't outshine the groom. A subtle texture or pattern is fine; black for evening only. | বরকে ছাপিয়ে যাবেন না। হালকা টেক্সচার বা প্যাটার্ন চলবে; কালো শুধু সন্ধ্যায়। |  | |
| 145 |  | suit_rules | Groom's reception | বরের রিসেপশন |  | |
| 146 |  | suit_rules | For a walima or bou-bhat reception: the most formal look. A three-piece fits well. | ওয়ালিমা বা বউভাতের রিসেপশনে: সবচেয়ে ফরমাল লুক। থ্রি-পিস ভালো মানায়। |  | |
| 147 | CHECK | suit_rules | Eid visits and parties | ঈদের বেড়ানো ও দাওয়াত | দাওয়াত used for 'visits'; confirm. | |
| 148 |  | suit_rules | Panjabi is the usual Eid wear; a suit suits Eid visits and parties more than prayers. | ঈদে সাধারণত পাঞ্জাবিই পরা হয়; নামাজের চেয়ে ঈদের বেড়ানো ও দাওয়াতে স্যুট বেশি মানায়। |  | |
| 149 | CHECK | suit_rules | Funeral | জানাজা | জানাজা is the funeral prayer; a tailor may expect 'শোক/দাফন'. Check the wording. | |
| 150 |  | suit_rules | Usually panjabi, often white. If you wear a suit, keep it plain and dark. | সাধারণত পাঞ্জাবি, প্রায়ই সাদা। স্যুট পরলে প্লেইন ও গাঢ় রঙের পরুন। |  | |
| 151 |  | tailor_measurements | Height | উচ্চতা |  | |
| 152 |  | tailor_measurements | Stand straight against a wall, no shoes. Mark the top of your head and measure to the floor. | জুতো ছাড়া দেয়ালে পিঠ ঠেকিয়ে সোজা হয়ে দাঁড়ান। মাথার একদম উপরে দেয়ালে দাগ দিন, সেখান থেকে মেঝে পর্যন্ত মাপুন। |  | |
| 153 | CHECK | tailor_measurements | Weight (kg) | ওজন (kg) | Check the unit wording (কেজি). | |
| 154 |  | tailor_measurements | Optional. Helps the tailor judge posture and ease. | ঐচ্ছিক। দর্জিকে আপনার দাঁড়ানোর ভঙ্গি ও কতটা ঢিলা রাখতে হবে তা বুঝতে সাহায্য করে। |  | |
| 155 |  | tailor_measurements | Neck | গলা |  | |
| 156 |  | tailor_measurements | Around the base of the neck where a shirt collar sits, one finger under the tape. | গলার গোড়ায়, যেখানে শার্টের কলার বসে, চারপাশে মাপুন; ফিতার নিচে এক আঙুল রাখুন। |  | |
| 157 |  | tailor_measurements | Chest | বুক |  | |
| 158 |  | tailor_measurements | Around the fullest part of the chest, under the armpits, tape level, arms down, breathing normally. | বুকের সবচেয়ে চওড়া জায়গায়, বগলের নিচ দিয়ে চারপাশে মাপুন। ফিতা সমান রাখুন, হাত নামানো, স্বাভাবিকভাবে শ্বাস নিন। |  | |
| 159 |  | tailor_measurements | Stomach (jacket waist) | পেট (জ্যাকেটের কোমর) |  | |
| 160 |  | tailor_measurements | Around the widest part of the belly, usually at the navel. Stand relaxed; don't pull in. | পেটের সবচেয়ে চওড়া জায়গায়, সাধারণত নাভি বরাবর, চারপাশে মাপুন। স্বাভাবিকভাবে দাঁড়ান; পেট ভেতরে টানবেন না। |  | |
| 161 | CHECK | tailor_measurements | Seat / hip | হিপ / নিতম্ব | হিপ kept in English; confirm. | |
| 162 |  | tailor_measurements | Around the fullest part of the buttocks, feet together, tape level. | নিতম্বের সবচেয়ে চওড়া জায়গায় চারপাশে মাপুন; পা একসাথে, ফিতা সমান। |  | |
| 163 |  | tailor_measurements | Shoulder width | কাঁধের চওড়া |  | |
| 164 |  | tailor_measurements | Across the back from one shoulder bone tip to the other, following the curve. You need a helper. | পিঠের দিক দিয়ে এক কাঁধের হাড়ের কোনা থেকে অন্য কাঁধের কোনা পর্যন্ত, কাঁধের বাঁক ধরে মাপুন। একজনের সাহায্য লাগবে। |  | |
| 165 |  | tailor_measurements | Sleeve length | হাতার লম্বা |  | |
| 166 |  | tailor_measurements | From the shoulder bone tip, down the outside of a slightly bent arm, to the wrist bone. | কাঁধের হাড়ের কোনা থেকে, হাত সামান্য ভাঁজ করে বাইরের দিক দিয়ে কবজির হাড় পর্যন্ত মাপুন। |  | |
| 167 | CHECK | tailor_measurements | Bicep | বাহু (বাইসেপ) | Tailors may say 'হাতার মাসল'. Confirm. | |
| 168 |  | tailor_measurements | Around the widest part of the upper arm, arm relaxed at your side. | বাহুর উপরের অংশের সবচেয়ে মোটা জায়গায় চারপাশে মাপুন; হাত পাশে আলগা করে রাখুন। |  | |
| 169 |  | tailor_measurements | Jacket length | জ্যাকেটের লম্বা |  | |
| 170 |  | tailor_measurements | From the base of the back of the neck straight down to where the jacket should end (about the thumb knuckle). | ঘাড়ের পেছনের গোড়া থেকে সোজা নিচে, যেখানে জ্যাকেট শেষ হবে সেখান পর্যন্ত (মোটামুটি বুড়ো আঙুলের গাঁট বরাবর)। |  | |
| 171 |  | tailor_measurements | Back width | পিঠের চওড়া |  | |
| 172 |  | tailor_measurements | Across the back between the armpit creases, about 15 cm below the base of the neck. You need a helper. | পিঠে দুই বগলের ভাঁজের মাঝে, ঘাড়ের গোড়া থেকে প্রায় 15 সেমি নিচে মাপুন। একজনের সাহায্য লাগবে। |  | |
| 173 |  | tailor_measurements | Trouser waist | প্যান্টের কোমর |  | |
| 174 |  | tailor_measurements | Around where the trousers will sit, just above the hip bones, over a shirt, with one finger of ease. | প্যান্ট যেখানে বসবে, কোমরের হাড়ের একটু উপরে, শার্টের উপর দিয়ে চারপাশে মাপুন; এক আঙুল ঢিলা রাখুন। |  | |
| 175 | CHECK | tailor_measurements | Front rise | সামনের রাইজ | Tailors often keep the English 'রাইজ'. Confirm. | |
| 176 |  | tailor_measurements | From the crotch seam up to the trouser waistline at the front. Measure trousers that fit you well. | দুই পায়ের সংযোগের সেলাই (ক্রচ) থেকে সামনের দিকে প্যান্টের কোমর পর্যন্ত। গায়ে ভালো ফিট হয় এমন একটি প্যান্ট মাপুন। |  | |
| 177 |  | tailor_measurements | Thigh | উরু |  | |
| 178 |  | tailor_measurements | Around the top of the thigh, just below the crotch, leg relaxed. | উরুর একদম উপরে, ক্রচের ঠিক নিচে চারপাশে মাপুন; পা আলগা রাখুন। |  | |
| 179 |  | tailor_measurements | Knee | হাঁটু |  | |
| 180 |  | tailor_measurements | Around the knee with the leg straight, or the knee width of trousers you like. | পা সোজা রেখে হাঁটুর চারপাশে মাপুন, অথবা পছন্দের প্যান্টের হাঁটুর চওড়া মাপুন। |  | |
| 181 | CHECK | tailor_measurements | Leg opening | মুহুরি | মুহুরি is the Dhaka tailor term; confirm. | |
| 182 |  | tailor_measurements | The hem width you want: measure the hem of your favourite trousers laid flat and double it. | যতটা চওড়া মুহুরি চান: পছন্দের প্যান্ট সমান করে বিছিয়ে মুহুরির চওড়া মাপুন, তারপর দ্বিগুণ করুন। |  | |
| 183 | CHECK | tailor_measurements | Outseam | প্যান্টের লম্বা (বাইরের দিক) | Check the tailor term (পুরো লম্বা). | |
| 184 |  | tailor_measurements | From the trouser waist down the outside of the leg to the floor. | প্যান্টের কোমর থেকে পায়ের বাইরের দিক দিয়ে মেঝে পর্যন্ত। |  | |
| 185 | CHECK | tailor_measurements | Inseam | ভেতরের লম্বা (ইনসিম) | Check the tailor term (ভেতরের লম্বা). | |
| 186 |  | tailor_measurements | From the crotch to the hem you want along the inside of the leg, wearing your suit shoes. | ক্রচ থেকে পায়ের ভেতরের দিক দিয়ে যেখানে প্যান্ট শেষ হবে সেখান পর্যন্ত; স্যুটের সাথে যে জুতো পরবেন তা পরে মাপুন। |  | |
| 187 |  | tailor_measurements | Waistcoat front length | ওয়েস্টকোটের সামনের লম্বা |  | |
| 188 |  | tailor_measurements | From the base of the neck at the side, over the chest, to just below the trouser waistband. | গলার গোড়ার পাশ থেকে বুকের উপর দিয়ে প্যান্টের কোমরবন্ধের একটু নিচ পর্যন্ত। |  | |
| 189 |  | tailor_measurements | Waistcoat back length | ওয়েস্টকোটের পেছনের লম্বা |  | |
| 190 |  | tailor_measurements | From the base of the back of the neck straight down to the trouser waistband. | ঘাড়ের পেছনের গোড়া থেকে সোজা নিচে প্যান্টের কোমরবন্ধ পর্যন্ত। |  | |
| 191 |  | shoe_first_buys | One black lace-up for the office and events, one rain pair, one everyday sandal. | অফিস আর অনুষ্ঠানের জন্য একটা কালো ফিতার জুতা, একটা বৃষ্টির জোড়া, একটা রোজকার স্যান্ডেল। |  | |
| 192 |  | shoe_first_buys | A closed flat covers the office and campus; a sandal for every day; a rain pair for the monsoon. | অফিস আর ক্যাম্পাসে একটা বন্ধ ফ্ল্যাট; রোজকার জন্য স্যান্ডেল; বর্ষায় বৃষ্টির জোড়া। |  | |
| 193 |  | shoe_first_buys | A black leather oxford for formal days, a brown loafer for Eid and smart casual, a sneaker for weekends. | ফরমাল দিনের জন্য কালো চামড়ার অক্সফোর্ড, ঈদ আর স্মার্ট-ক্যাজুয়ালে বাদামি লোফার, ছুটির দিনে স্নিকার। |  | |
| 194 |  | shoe_first_buys | A nude or black flat for work, a gold or nude block heel for weddings and Eid. | কাজের জন্য ন্যুড বা কালো ফ্ল্যাট, বিয়ে আর ঈদে সোনালি বা ন্যুড ব্লক হিল। |  | |
| 195 |  | shoe_first_buys | Spend most on the black oxford you wear most; add a festive nagra and a winter boot. | সবচেয়ে বেশি পরা কালো অক্সফোর্ডে বেশি খরচ করুন; সাথে উৎসবের নাগরা আর শীতের বুট। |  | |
| 196 |  | shoe_first_buys | A nude pump for the office, a block heel and a jutti for festive days, a white sneaker for casual. | অফিসে ন্যুড পাম্প, উৎসবে ব্লক হিল আর জুত্তি, ক্যাজুয়ালে সাদা স্নিকার। |  | |
| 197 |  | shoe_pairings | Dark suit (navy, charcoal, black) | গাঢ় স্যুট (নেভি, চারকোল, কালো) |  | |
| 198 |  | shoe_pairings | A black oxford is the safest choice. | কালো অক্সফোর্ড সবচেয়ে নিরাপদ। |  | |
| 199 |  | shoe_pairings | Light or summer suit | হালকা বা গরমের স্যুট |  | |
| 200 |  | shoe_pairings | Brown tones; black only with black trousers. | বাদামি রং; কালো শুধু কালো প্যান্টের সাথে। |  | |
| 201 |  | shoe_pairings | Formal trousers and shirt | ফরমাল প্যান্ট আর শার্ট |  | |
| 202 |  | shoe_pairings | Socks match the trousers; a loafer on smart-casual days. | মোজা প্যান্টের রঙে; স্মার্ট-ক্যাজুয়াল দিনে লোফার। |  | |
| 203 |  | shoe_pairings | Chinos | চিনো |  | |
| 204 |  | shoe_pairings | A brown loafer is the easy default. | বাদামি লোফার সহজ পছন্দ। |  | |
| 205 |  | capsule_items | Jeans | জিন্স |  | |
| 206 |  | shoe_pairings | Boots in winter, sneakers all year. | শীতে বুট, সারা বছর স্নিকার। |  | |
| 207 |  | shoe_pairings | Shorts | শর্টস |  | |
| 208 |  | shoe_pairings | No socks with sandals; no-show socks with sneakers. | স্যান্ডেলে মোজা নয়; স্নিকারে লুকানো মোজা। |  | |
| 209 |  | shoe_pairings | Panjabi (Eid) | পাঞ্জাবি (ঈদ) |  | |
| 210 |  | shoe_pairings | Slip-ons, because you take your shoes off for Eid prayer. | ঈদের নামাজে জুতা খুলতে হয়, তাই পা গলিয়ে পরার জুতা। |  | |
| 211 |  | shoe_pairings | Panjabi (Friday, everyday) | পাঞ্জাবি (জুমা, প্রতিদিন) |  | |
| 212 |  | shoe_pairings | A sandal for the mosque; a rain sandal in the monsoon. | মসজিদে স্যান্ডেল; বর্ষায় বৃষ্টির স্যান্ডেল। |  | |
| 213 |  | shoe_pairings | Sherwani or wedding panjabi | শেরওয়ানি বা বিয়ের পাঞ্জাবি |  | |
| 214 |  | shoe_pairings | An embroidered nagra that matches the sherwani trim. | শেরওয়ানির কাজের সাথে মিলিয়ে কারুকাজ করা নাগরা। |  | |
| 215 |  | shoe_pairings | Kurta-pajama | কুর্তা-পায়জামা |  | |
| 216 |  | shoe_pairings | Flat ethnic shoes, no socks. | চ্যাপ্টা দেশি জুতা, মোজা ছাড়া। |  | |
| 217 |  | shoe_pairings | Saree (festive, wedding) | শাড়ি (উৎসব, বিয়ে) |  | |
| 218 |  | shoe_pairings | A block heel for long days; metallic to match your jewellery. | লম্বা দিনের জন্য ব্লক হিল; গয়নার সাথে মিলিয়ে সোনালি বা রুপালি। |  | |
| 219 |  | shoe_pairings | Saree (everyday, office) | শাড়ি (প্রতিদিন, অফিস) |  | |
| 220 |  | shoe_pairings | Flat or a low heel; keep it simple. | চ্যাপ্টা বা নিচু হিল; সাদামাটা রাখুন। |  | |
| 221 |  | shoe_pairings | Salwar kameez / three-piece | সালোয়ার কামিজ / থ্রি-পিস |  | |
| 222 |  | shoe_pairings | A jutti dresses it up; a block heel for events. | জুত্তিতে একটু সাজানো লাগে; অনুষ্ঠানে ব্লক হিল। |  | |
| 223 |  | shoe_pairings | Kurti with jeans or trousers | জিন্স বা প্যান্টের সাথে কুর্তি |  | |
| 224 |  | shoe_pairings | Sneakers or flats for campus and errands. | ক্যাম্পাস আর কাজে বের হতে স্নিকার বা ফ্ল্যাট। |  | |
| 225 |  | shoe_pairings | Abaya / modest wear | আবায়া / শালীন পোশাক |  | |
| 226 |  | shoe_pairings | Closed shoes; socks if you prefer. | বন্ধ জুতা; চাইলে মোজা। |  | |
| 227 |  | shoe_pairings | Western office wear (women) | ওয়েস্টার্ন অফিস পোশাক (মেয়েদের) |  | |
| 228 |  | shoe_pairings | Closed toe; a heel of 5 cm or less. | আঙুল ঢাকা; হিল ৫ সেমি বা কম। |  | |
| 229 |  | shoe_pairings | Party or wedding (women) | পার্টি বা বিয়ে (মেয়েদের) |  | |
| 230 |  | shoe_pairings | Comfort first for long events. | লম্বা অনুষ্ঠানে আগে আরাম। |  | |
| 231 |  | shoe_pairings | Any outfit on a rain day | বৃষ্টির দিনে যেকোনো পোশাক |  | |
| 232 |  | shoe_pairings | June to October when it rains: this comes before every other row. | জুন থেকে অক্টোবর, বৃষ্টি হলে: এটা বাকি সবকিছুর আগে। |  | |
| 233 |  | shoe_rules | Your belt should match your shoes in colour and finish. | বেল্টের রং আর ফিনিশ জুতার সাথে মিলিয়ে নিন। |  | |
| 234 |  | shoe_rules | Choose shoes at least as dark as your suit or trousers. | জুতা স্যুট বা প্যান্টের মতো বা তার চেয়ে গাঢ় রাখুন। |  | |
| 235 |  | shoe_rules | Match your socks to your trousers, not your shoes. | মোজা জুতার নয়, প্যান্টের রঙে মেলান। |  | |
| 236 |  | shoe_rules | Wear no-show socks with loafers and low sneakers. | লোফার আর নিচু স্নিকারের সাথে লুকানো মোজা পরুন। |  | |
| 237 |  | shoe_rules | Do not wear socks with sandals, kolhapuris, nagras or juttis. | স্যান্ডেল, কোলাপুরি, নাগরা বা জুত্তির সাথে মোজা পরবেন না। |  | |
| 238 |  | shoe_rules | For Eid prayers, pick slip-ons like loafers, nagras or sandals. | ঈদের নামাজে লোফার, নাগরা বা স্যান্ডেলের মতো পা গলিয়ে পরার জুতা বেছে নিন। |  | |
| 239 |  | shoe_rules | Keep leather and suede for dry days; wear rubber or EVA in the rain. | চামড়া আর সোয়েড শুকনো দিনের জন্য; বৃষ্টিতে রাবার বা ইভা পরুন। |  | |
| 240 |  | shoe_rules | Stuff wet shoes with newspaper and let them dry at room temperature, never near a heater. | ভেজা জুতায় খবরের কাগজ গুঁজে ঘরের তাপমাত্রায় শুকান, হিটারের কাছে কখনো নয়। |  | |
| 241 |  | shoe_rules | Never wear a new pair out in the rain. | নতুন জুতা কখনো বৃষ্টিতে পরে বের হবেন না। |  | |
| 242 |  | shoe_rules | Give leather shoes a day of rest between wears. | চামড়ার জুতা একদিন পরলে পরের দিন বিশ্রাম দিন। |  | |
| 243 |  | shoe_rules | Use shoe trees or newspaper to keep the shape and absorb sweat. | আকার ঠিক রাখতে আর ঘাম শুষতে শু-ট্রি বা খবরের কাগজ ব্যবহার করুন। |  | |
| 244 |  | shoe_rules | For daily wear, keep heels to about 5 cm or less and prefer block or kitten heels. | রোজ পরার জন্য হিল ৫ সেমির মতো বা কম রাখুন, ব্লক বা কিটেন হিল ভালো। |  | |
| 245 |  | shoe_types | Oxford (closed lacing) | অক্সফোর্ড (বন্ধ ফিতা) |  | |
| 246 |  | shoe_types | Most formal; black cap-toe for interviews and weddings. | সবচেয়ে ফরমাল; ইন্টারভিউ আর বিয়েতে কালো ক্যাপ-টো। |  | |
| 247 |  | shoe_types | Derby (open lacing) | ডার্বি (খোলা ফিতা) |  | |
| 248 |  | shoe_types | Easier fit for wide feet; the office default. | চওড়া পায়ে সহজে ফিট হয়; অফিসের সাধারণ পছন্দ। |  | |
| 249 |  | shoe_types | Monk strap | মংক স্ট্র্যাপ |  | |
| 250 |  | shoe_types | A buckle instead of laces; few local listings. | ফিতার বদলে বকলস; দেশি দোকানে কম পাওয়া যায়। |  | |
| 251 |  | shoe_types | Loafer / moccasin | লোফার / মোকাসিন |  | |
| 252 |  | shoe_types | Slip-on; the best match for a panjabi on Eid. | পা গলিয়ে পরা যায়; ঈদে পাঞ্জাবির সাথে সবচেয়ে মানানসই। |  | |
| 253 |  | shoe_types | Chelsea boot | চেলসি বুট |  | |
| 254 |  | shoe_types | Winter only; never wear suede ones in rain. | শুধু শীতে; সোয়েডের বুট কখনো বৃষ্টিতে নয়। |  | |
| 255 |  | shoe_types | Desert / chukka boot | ডেজার্ট / চাক্কা বুট |  | |
| 256 |  | shoe_types | Winter, with chinos and jeans. | শীতে, চিনো আর জিন্সের সাথে। |  | |
| 257 |  | shoe_types | Leather sneaker | চামড়ার স্নিকার |  | |
| 258 |  | shoe_types | Plain white or black goes with the most. | সাদামাটা সাদা বা কালোটা সবচেয়ে বেশি কিছুর সাথে চলে। |  | |
| 259 |  | shoe_types | Canvas sneaker | ক্যানভাস স্নিকার |  | |
| 260 |  | shoe_types | Cheap and breathable; soaks through in rain. | কম দামি, বাতাস চলাচল করে; বৃষ্টিতে ভিজে যায়। |  | |
| 261 |  | shoe_types | Leather sandal | চামড়ার স্যান্ডেল |  | |
| 262 |  | shoe_types | The summer default; dry it fully if it gets wet. | গরমের সাধারণ পছন্দ; ভিজলে পুরো শুকিয়ে নিন। |  | |
| 263 |  | shoe_types | Peshawari chappal | পেশোয়ারি চপ্পল |  | |
| 264 |  | shoe_types | Budget ones are artificial leather. | কম দামিগুলো কৃত্রিম চামড়ার। |  | |
| 265 |  | shoe_types | Kolhapuri | কোলাপুরি |  | |
| 266 |  | shoe_types | Ethnic and casual. | দেশি ধাঁচের, ক্যাজুয়াল। |  | |
| 267 |  | shoe_types | Nagra / khussa (men) | নাগরা / খুসসা (ছেলেদের) |  | |
| 268 |  | shoe_types | Festive, with a panjabi or sherwani. | উৎসবে, পাঞ্জাবি বা শেরওয়ানির সাথে। |  | |
| 269 |  | shoe_types | Jutti / nagra (women) | জুত্তি / নাগরা (মেয়েদের) |  | |
| 270 |  | shoe_types | Closed back; works with a saree and a three-piece. | পেছন ঢাকা; শাড়ি আর থ্রি-পিসের সাথে চলে। |  | |
| 271 |  | shoe_types | Closed flat / ballerina | বন্ধ ফ্ল্যাট / ব্যালেরিনা |  | |
| 272 |  | shoe_types | The office and campus default. | অফিস আর ক্যাম্পাসের সাধারণ পছন্দ। |  | |
| 273 |  | shoe_types | Pump (closed heel) | পাম্প (বন্ধ হিল) |  | |
| 274 |  | shoe_types | The most formal women's shoe; keep the heel to 5 cm for daily wear. | মেয়েদের সবচেয়ে ফরমাল জুতা; রোজ পরার জন্য হিল ৫ সেমির মধ্যে রাখুন। |  | |
| 275 |  | shoe_types | Block heel | ব্লক হিল |  | |
| 276 |  | shoe_types | Stable for long saree and wedding days. | লম্বা সময় শাড়ি পরা আর বিয়ের দিনে স্থির থাকে। |  | |
| 277 |  | shoe_types | Kitten heel | কিটেন হিল |  | |
| 278 |  | shoe_types | A low heel for the office and short events. | অফিস আর ছোট অনুষ্ঠানের জন্য নিচু হিল। |  | |
| 279 |  | shoe_types | Wedge | ওয়েজ |  | |
| 280 |  | shoe_types | Casual height. | ক্যাজুয়াল উচ্চতা। |  | |
| 281 |  | shoe_types | Women's sandal / chappal | মেয়েদের স্যান্ডেল / চপ্পল |  | |
| 282 |  | shoe_types | Rain-safe only in synthetic or PU. | শুধু সিনথেটিক বা পিইউ হলে বৃষ্টিতে চলে। |  | |
| 283 |  | shoe_types | Rain sandal / clog (PVC, EVA, rubber) | বৃষ্টির স্যান্ডেল / ক্লগ (পিভিসি, ইভা, রাবার) |  | |
| 284 |  | shoe_types | The monsoon default; wear it instead of leather on rain days. | বর্ষার সাধারণ পছন্দ; বৃষ্টির দিনে চামড়ার বদলে পরুন। |  | |
| 285 |  | palettes | Pair one mid-tone colour with a darker neutral instead of wearing two very pale colours together. | দুটো খুব হালকা রং একসঙ্গে না পরে একটি মাঝারি শেডের রঙের সঙ্গে একটি গাঢ় নিউট্রাল রং মেলান। |  | |
| 286 |  | palettes | coral | কোরাল |  | |
| 287 |  | palettes | terracotta | টেরাকোটা |  | |
| 288 |  | palettes | rust | রাস্ট |  | |
| 289 |  | palettes | mustard | মাস্টার্ড |  | |
| 290 |  | palettes | olive green | অলিভ গ্রিন |  | |
| 291 |  | palettes | warm teal | উষ্ণ টিল |  | |
| 292 |  | palettes | tomato red | টমেটো লাল |  | |
| 293 |  | palettes | turquoise | টার্কোয়াইজ |  | |
| 294 |  | palettes | cream | ক্রিম |  | |
| 295 |  | palettes | camel | ক্যামেল |  | |
| 296 |  | palettes | chocolate | চকলেট |  | |
| 297 |  | palettes | navy | নেভি |  | |
| 298 |  | palettes | beige | বেইজ |  | |
| 299 |  | palettes | peach nude | পিচ ন্যুড |  | |
| 300 | CHECK | palettes | icy blue | বরফ-নীল | Icy: written as ice-blue. | |
| 301 |  | palettes | neon yellow | নিয়ন হলুদ |  | |
| 302 |  | palettes | Medium contrast works best: a clear colour with a soft neutral. | মাঝারি কনট্রাস্ট সবচেয়ে ভালো মানায়: একটি স্পষ্ট রঙের সঙ্গে একটি নরম নিউট্রাল। |  | |
| 303 |  | palettes | teal | টিল |  | |
| 304 |  | palettes | jade | জেড সবুজ |  | |
| 305 |  | palettes | rose pink | রোজ পিংক |  | |
| 306 |  | palettes | cornflower blue | কর্নফ্লাওয়ার নীল |  | |
| 307 | CHECK | palettes | soft red | কোমল লাল | Soft red: literal. | |
| 308 |  | palettes | plum | প্লাম |  | |
| 309 |  | palettes | sage green | সেজ সবুজ |  | |
| 310 |  | palettes | periwinkle | পেরিউইঙ্কল |  | |
| 311 |  | palettes | off-white | অফ-হোয়াইট |  | |
| 312 | CHECK | palettes | taupe | টোপ (ধূসর-বাদামি) | Taupe: transliterated with a gloss (grey-brown). | |
| 313 |  | palettes | mid grey | মাঝারি ধূসর |  | |
| 314 |  | palettes | pale yellow | ফিকে হলুদ |  | |
| 315 |  | palettes | pale pink | ফিকে গোলাপি |  | |
| 316 |  | palettes | neon orange | নিয়ন কমলা |  | |
| 317 |  | palettes | Blue-based colours with white or charcoal give a clean medium-to-high contrast. | নীলঘেঁষা রঙের সঙ্গে সাদা বা চারকোল পরলে পরিচ্ছন্ন, মাঝারি থেকে বেশি কনট্রাস্ট আসে। |  | |
| 318 |  | palettes | sapphire | স্যাফায়ার নীল |  | |
| 319 |  | palettes | emerald | এমারেল্ড সবুজ |  | |
| 320 |  | palettes | raspberry | র‍্যাস্পবেরি |  | |
| 321 |  | palettes | lavender | ল্যাভেন্ডার |  | |
| 322 |  | palettes | fuchsia | ফুশিয়া |  | |
| 323 |  | palettes | cobalt | কোবাল্ট নীল |  | |
| 324 |  | palettes | true red | খাঁটি লাল |  | |
| 325 |  | palettes | pure white | ধবধবে সাদা |  | |
| 326 |  | palettes | charcoal | চারকোল |  | |
| 327 | CHECK | palettes | cool grey | নীলচে ধূসর | Cool grey: written as bluish grey. | |
| 328 |  | palettes | orange | কমলা |  | |
| 329 |  | palettes | neon green | নিয়ন সবুজ |  | |
| 330 |  | palettes | Keep camel and beige away from the face; put a stronger colour near the face instead. | ক্যামেল আর বেইজ মুখের কাছ থেকে দূরে রাখুন; মুখের কাছে বরং একটু জোরালো রং রাখুন। |  | |
| 331 |  | palettes | burnt orange | বার্ন্ট অরেঞ্জ |  | |
| 332 | CHECK | palettes | marigold | গাঁদা হলুদ | Marigold: written as marigold yellow. | |
| 333 |  | palettes | bottle green | বোতল সবুজ |  | |
| 334 |  | palettes | chilli red | মরিচ লাল |  | |
| 335 |  | palettes | ivory | আইভরি |  | |
| 336 | CHECK | palettes | olive drab | ম্যাটমেটে অলিভ | Olive drab: written as matte olive. | |
| 337 |  | palettes | lemon yellow | লেবু হলুদ |  | |
| 338 |  | palettes | baby pink | বেবি পিংক |  | |
| 339 |  | palettes | Medium contrast: a clear colour on top with a darker neutral below. | মাঝারি কনট্রাস্ট: ওপরে একটি স্পষ্ট রং, নিচে একটি গাঢ় নিউট্রাল। |  | |
| 340 |  | palettes | coral red | কোরাল লাল |  | |
| 341 |  | palettes | royal blue | রয়্যাল ব্লু |  | |
| 342 |  | palettes | berry | বেরি |  | |
| 343 | CHECK | palettes | aubergine | অবার্জিন (গাঢ় বেগুনি) | Aubergine: no common Bangla colour word; transliterated with a gloss. | |
| 344 |  | palettes | khaki | খাকি |  | |
| 345 |  | palettes | pastel yellow | প্যাস্টেল হলুদ |  | |
| 346 |  | palettes | Jewel tones with white or charcoal give enough contrast without looking harsh. | জুয়েল টোন রঙের সঙ্গে সাদা বা চারকোল যথেষ্ট কনট্রাস্ট দেয়, অথচ চোখে কড়া লাগে না। |  | |
| 347 |  | palettes | magenta | ম্যাজেন্টা |  | |
| 348 |  | palettes | amethyst | অ্যামেথিস্ট বেগুনি |  | |
| 349 |  | palettes | ruby | রুবি লাল |  | |
| 350 |  | palettes | pine green | পাইন সবুজ |  | |
| 351 |  | palettes | Saturated warm colours stand out well; keep skin-like tans and camels below the waist. | গাঢ়, উষ্ণ রংগুলো ভালোভাবে ফুটে ওঠে; ত্বকের রঙের কাছাকাছি ট্যান আর ক্যামেল কোমরের নিচে রাখুন। |  | |
| 352 |  | palettes | saffron | জাফরানি |  | |
| 353 |  | palettes | maroon | মেরুন |  | |
| 354 | CHECK | palettes | peacock blue | ময়ূরকণ্ঠী নীল | Peacock blue: traditional name used. | |
| 355 |  | palettes | tan | ট্যান |  | |
| 356 |  | palettes | muddy brown | কাদাটে বাদামি |  | |
| 357 |  | palettes | Medium-to-high contrast suits you: one rich colour with a crisp light or dark neutral. | মাঝারি থেকে বেশি কনট্রাস্ট আপনাকে মানায়: একটি গাঢ় রঙের সঙ্গে ঝকঝকে হালকা বা গাঢ় নিউট্রাল। |  | |
| 358 |  | palettes | purple | বেগুনি |  | |
| 359 |  | palettes | dark brown | গাঢ় বাদামি |  | |
| 360 |  | palettes | Rich blue-based colours against white or charcoal give clear contrast. | সাদা বা চারকোলের পাশে গাঢ় নীলঘেঁষা রং স্পষ্ট কনট্রাস্ট দেয়। |  | |
| 361 | CHECK | palettes | royal purple | রয়্যাল পার্পল | Royal purple: transliterated. | |
| 362 |  | palettes | Bright warm colours and ivory give strong, flattering contrast; keep mid browns away from the face. | উজ্জ্বল উষ্ণ রং আর আইভরি জোরালো, মানানসই কনট্রাস্ট দেয়; মাঝারি বাদামি রং মুখের কাছ থেকে দূরে রাখুন। |  | |
| 363 |  | palettes | cream yellow | ক্রিম হলুদ |  | |
| 364 |  | palettes | mid brown | মাঝারি বাদামি |  | |
| 365 |  | palettes | copper | তামাটে |  | |
| 366 | CHECK | palettes | dull khaki | ম্যাটমেটে খাকি | Dull khaki: written as matte khaki. | |
| 367 |  | palettes | High contrast works: pair a bright colour with white or a dark neutral. | বেশি কনট্রাস্ট ভালো মানায়: একটি উজ্জ্বল রঙের সঙ্গে সাদা বা গাঢ় নিউট্রাল মেলান। |  | |
| 368 |  | palettes | white | সাদা |  | |
| 369 |  | palettes | stone grey | পাথুরে ধূসর |  | |
| 370 |  | palettes | dusty beige | ডাস্টি বেইজ |  | |
| 371 |  | palettes | Bright blue-based colours and crisp white give high contrast; keep warm browns minimal. | উজ্জ্বল নীলঘেঁষা রং আর ঝকঝকে সাদা বেশি কনট্রাস্ট দেয়; উষ্ণ বাদামি রং কম রাখুন। |  | |
| 372 | CHECK | palettes | icy pink | বরফ-গোলাপি | Icy: written as ice-pink. | |
| 373 |  | palettes | High contrast suits you: bright warm colours and ivory stand out beautifully. | বেশি কনট্রাস্ট আপনাকে মানায়: উজ্জ্বল উষ্ণ রং আর আইভরি দারুণভাবে ফুটে ওঠে। |  | |
| 374 | CHECK | palettes | kelly green | কেলি সবুজ | Kelly green: transliterated. | |
| 375 |  | palettes | gold yellow | সোনালি হলুদ |  | |
| 376 |  | palettes | deep chocolate | গাঢ় চকলেট |  | |
| 377 |  | palettes | Lean into high contrast: bright colours, clear pastels and white all stand out well. | বেশি কনট্রাস্টের দিকে ঝুঁকুন: উজ্জ্বল রং, স্পষ্ট প্যাস্টেল আর সাদা, সবই ভালোভাবে ফুটে ওঠে। |  | |
| 378 |  | palettes | light grey | হালকা ধূসর |  | |
| 379 |  | palettes | black head to toe | আপাদমস্তক কালো |  | |
| 380 |  | palettes | High contrast: jewel tones, icy pastels and crisp white sit very well on you. | বেশি কনট্রাস্ট: জুয়েল টোন, বরফ-হালকা প্যাস্টেল আর ঝকঝকে সাদা আপনাকে খুব ভালো মানায়। |  | |
| 381 |  | palettes | orchid | অর্কিড |  | |
| 382 |  | shape_advice | Choose tops that follow the waist, such as wrap or darted styles, rather than boxy cuts that hide it. | কোমর ঢেকে দেয় এমন বক্সি কাটের বদলে কোমরের গড়ন বোঝা যায় এমন টপ বেছে নিন, যেমন র‍্যাপ বা ডার্ট দেওয়া স্টাইল। |  | |
| 383 |  | shape_advice | Mid- or high-rise straight or bootcut trousers and A-line skirts keep top and bottom balanced. | মিড বা হাই-রাইজ স্ট্রেট বা বুটকাট প্যান্ট আর এ-লাইন স্কার্ট ওপর-নিচের ভারসাম্য ঠিক রাখে। |  | |
| 384 |  | shape_advice | A fitted, waist-shaped kameez at knee length or just below suits you; side slits keep it easy to move in. | কোমরে ফিট করা, হাঁটু পর্যন্ত বা হাঁটুর একটু নিচ পর্যন্ত লম্বা কামিজ আপনাকে মানায়; পাশে কাটা থাকলে চলাফেরা সহজ হয়। |  | |
| 385 |  | shape_advice | Most drapes work; a neat Nivi drape with a fitted blouse shows your waist. | প্রায় সব ধরনের শাড়ি পরার স্টাইলই মানায়; ফিটেড ব্লাউজের সঙ্গে গোছানো নিভি স্টাইলে পরলে কোমর ফুটে ওঠে। |  | |
| 386 |  | shape_advice | Add detail at the neckline or shoulders, such as boat necks or puff sleeves, to balance fuller hips. | ভরাট হিপের সঙ্গে ভারসাম্য আনতে গলা বা কাঁধে ডিটেইল রাখুন, যেমন বোট নেক বা পাফ হাতা। |  | |
| 387 |  | shape_advice | Straight or bootcut trousers and A-line skirts skim the hips; avoid very tight pencil cuts with stiff fabric. | স্ট্রেট বা বুটকাট প্যান্ট আর এ-লাইন স্কার্ট হিপের ওপর দিয়ে আলতো করে নামে; শক্ত কাপড়ের খুব টাইট পেনসিল কাট এড়িয়ে চলুন। |  | |
| 388 |  | shape_advice | An A-line or Anarkali kameez fitted at the waist and flaring over the hips, ending at or below the knee, works well. | কোমরে ফিট করা আর হিপের ওপর ঘের নিয়ে নামা এ-লাইন বা আনারকলি কামিজ, হাঁটু পর্যন্ত বা তার নিচে, ভালো মানায়। |  | |
| 389 |  | shape_advice | A Nivi or seedha pallu with a structured or detailed blouse draws the eye up and balances the hips. | স্ট্রাকচার্ড বা কারুকাজ করা ব্লাউজের সঙ্গে নিভি বা সিধা আঁচল চোখকে ওপরের দিকে টানে আর হিপের সঙ্গে ভারসাম্য আনে। |  | |
| 390 |  | shape_advice | V or scoop necks and softly fitted tops keep a fuller bust from looking boxy. | ভি বা স্কুপ নেক আর হালকা ফিটেড টপ পরলে ভরাট বুক বক্সি দেখায় না। |  | |
| 391 |  | shape_advice | Wide-leg trousers or flared skirts add some volume below to match the bust. | ওয়াইড-লেগ প্যান্ট বা ফ্লেয়ার্ড স্কার্ট নিচের দিকে খানিকটা ভলিউম আনে, যাতে বুকের সঙ্গে মিল থাকে। |  | |
| 392 |  | shape_advice | A kameez with a V or keyhole neck, shaped at the waist and flaring slightly, balances the bust. | ভি বা কি-হোল গলার কামিজ, কোমরে শেপ করা আর নিচে হালকা ঘেরওয়ালা, বুকের সঙ্গে ভারসাম্য আনে। |  | |
| 393 |  | shape_advice | A pleated pallu worn flat over the bust, with a V-neck blouse, keeps the top streamlined. | ভি-নেক ব্লাউজের সঙ্গে কুঁচি দেওয়া আঁচল বুকের ওপর সমান করে রাখলে ওপরের অংশ ছিমছাম দেখায়। |  | |
| 394 | CHECK | shape_advice | Brighter colours or details on top, like yokes, collars and sleeves, balance a hip shelf below the waist. | ওপরে উজ্জ্বল রং বা ডিটেইল, যেমন ইয়োক, কলার আর হাতার কাজ, কোমরের ঠিক নিচে হিপের উঁচু অংশের সঙ্গে ভারসাম্য আনে। | "Hip shelf" has no common Bangla term. | |
| 395 | CHECK | shape_advice | Flat-front, mid-rise trousers and A-line skirts glide past the high hip; avoid pleats or pockets at the hip. | ফ্ল্যাট-ফ্রন্ট, মিড-রাইজ প্যান্ট আর এ-লাইন স্কার্ট হাই হিপের ওপর দিয়ে মসৃণভাবে নামে; হিপের কাছে প্লিট বা পকেট এড়িয়ে চলুন। | "Flat-front" transliterated; shoppers may say "no pleats in front". | |
| 396 |  | shape_advice | An A-line kameez that starts flaring at the waist, not the hip, and falls below the knee looks smooth. | যে এ-লাইন কামিজ হিপ থেকে নয়, কোমর থেকেই ঘের নিতে শুরু করে আর হাঁটুর নিচে নামে, সেটা মসৃণ দেখায়। |  | |
| 397 |  | shape_advice | Keep pleats flat and tucked firmly; soft fabrics like chiffon or georgette fall better than stiff cotton over the hip. | কুঁচিগুলো সমান করে শক্তভাবে গুঁজে রাখুন; হিপের ওপর শক্ত সুতির চেয়ে শিফন বা জর্জেটের মতো নরম কাপড় ভালো ঝোলে। |  | |
| 398 |  | shape_advice | Add width on top with boat necks, light colours or shoulder detail to balance wider hips. | চওড়া হিপের সঙ্গে ভারসাম্য আনতে বোট নেক, হালকা রং বা কাঁধে ডিটেইল দিয়ে ওপরের দিকটা একটু চওড়া দেখান। |  | |
| 399 |  | shape_advice | Darker, plain trousers in straight or bootcut legs and A-line skirts keep the lower half simple. | গাঢ়, প্লেইন স্ট্রেট বা বুটকাট প্যান্ট আর এ-লাইন স্কার্ট নিচের অংশ সাদামাটা রাখে। |  | |
| 400 |  | shape_advice | An A-line kameez falling to the knee or longer, with detail at the neck, balances wider hips. | হাঁটু পর্যন্ত বা আরও লম্বা এ-লাইন কামিজ, গলায় ডিটেইলসহ, চওড়া হিপের সঙ্গে ভারসাম্য আনে। |  | |
| 401 |  | shape_advice | The Gujarati seedha pallu or a pallu pinned to add volume at the shoulder balances the hips. | গুজরাটি সিধা আঁচল, কিংবা কাঁধে ভলিউম আনতে পিন করা আঁচল, হিপের সঙ্গে ভারসাম্য আনে। |  | |
| 402 |  | shape_advice | Plain or darker tops with V necks and simple shoulders soften broad shoulders. | ভি নেক আর সাদামাটা কাঁধের প্লেইন বা গাঢ় টপ চওড়া কাঁধকে নরম দেখায়। |  | |
| 403 |  | shape_advice | Wide-leg trousers, palazzos and flared or pleated skirts add volume below the waist. | ওয়াইড-লেগ প্যান্ট, প্যালাজো আর ফ্লেয়ার্ড বা প্লিটেড স্কার্ট কোমরের নিচে ভলিউম যোগ করে। |  | |
| 404 |  | shape_advice | A kameez with a flared or panelled hem and a V or round neck, at knee length or longer, balances the shoulders. | নিচে ঘেরওয়ালা বা প্যানেল করা আর ভি বা গোল গলার কামিজ, হাঁটু পর্যন্ত বা আরও লম্বা, কাঁধের সঙ্গে ভারসাম্য আনে। |  | |
| 405 |  | shape_advice | Let the pallu fall loose and long, and choose a saree with a heavier border or print at the hem. | আঁচল ঢিলে আর লম্বা করে ছেড়ে দিন, আর এমন শাড়ি বেছে নিন যার নিচের দিকে ভারী পাড় বা প্রিন্ট আছে। |  | |
| 406 |  | shape_advice | Peplums, belts or wrap tops create a waistline if you want one. | চাইলে পেপলাম, বেল্ট বা র‍্যাপ টপ দিয়ে কোমরের রেখা তৈরি করতে পারেন। |  | |
| 407 |  | shape_advice | Pleated or flared skirts and paperbag-waist trousers add curve at the hip. | প্লিটেড বা ফ্লেয়ার্ড স্কার্ট আর পেপারব্যাগ-ওয়েস্ট প্যান্ট হিপে বাঁক যোগ করে। |  | |
| 408 |  | shape_advice | A kameez with a defined waist seam, belt or Anarkali flare adds shape; a straight cut also suits a clean look. | কোমরে স্পষ্ট সেলাই, বেল্ট বা আনারকলি ঘের থাকা কামিজ শেপ আনে; ছিমছাম লুকের জন্য স্ট্রেট কাটও মানায়। |  | |
| 409 | CHECK | shape_advice | Crisp fabrics and many pleats add volume; a belted saree defines the waist. | কড়কড়ে কাপড় আর বেশি কুঁচি ভলিউম যোগ করে; বেল্ট দেওয়া শাড়ি কোমরকে স্পষ্ট করে। | "Crisp" rendered as stiff/crisp cloth. | |
| 410 |  | shape_advice | Tops that skim, not cling, with V necks and some length below the waist look easy and comfortable. | গায়ে লেপ্টে না থেকে আলতো করে ছুঁয়ে যায় এমন টপ, ভি নেক আর কোমরের নিচ পর্যন্ত একটু লম্বা হলে দেখতে সহজ আর আরামদায়ক লাগে। |  | |
| 411 |  | shape_advice | Straight-leg trousers with a flat front and a comfortable waistband show off slimmer legs. | ফ্ল্যাট-ফ্রন্ট আর আরামদায়ক কোমরবন্ধের স্ট্রেট-লেগ প্যান্ট সরু পা সুন্দরভাবে ফুটিয়ে তোলে। |  | |
| 412 |  | shape_advice | A straight or gently A-line kameez below the knee, without a tight waist seam, falls cleanly. | হাঁটুর নিচ পর্যন্ত স্ট্রেট বা হালকা এ-লাইন কামিজ, কোমরে টাইট সেলাই ছাড়া, পরিপাটিভাবে নামে। |  | |
| 413 |  | shape_advice | Let the pallu fall loose and long to make a vertical line; firmer fabrics drape better than clingy ones. | লম্বা খাড়া রেখা তৈরি করতে আঁচল ঢিলে আর লম্বা করে ছেড়ে দিন; গায়ে লেপ্টে যাওয়া কাপড়ের চেয়ে একটু ভারী কাপড় ভালো ঝোলে। |  | |
| 414 |  | shape_advice | Structured shoulders and open V necks balance a fuller middle. | স্ট্রাকচার্ড কাঁধ আর খোলা ভি নেক পেট-কোমরের ভরাট অংশের সঙ্গে ভারসাম্য আনে। |  | |
| 415 |  | shape_advice | Straight or slightly wide trousers with a smooth, flat front balance the middle. | মসৃণ, ফ্ল্যাট-ফ্রন্ট স্ট্রেট বা একটু চওড়া প্যান্ট মাঝের অংশের সঙ্গে ভারসাম্য আনে। |  | |
| 416 |  | shape_advice | A straight or empire-line kameez that flows from under the bust, at knee length or longer, is comfortable and flattering. | বুকের ঠিক নিচ থেকে ঢিলেভাবে নেমে আসা স্ট্রেট বা এম্পায়ার-লাইন কামিজ, হাঁটু পর্যন্ত বা আরও লম্বা, আরামদায়ক আর মানানসই। |  | |
| 417 |  | shape_advice | A loose, long pallu and a blouse with some shoulder structure draw the eye up and down. | ঢিলে, লম্বা আঁচল আর কাঁধে একটু স্ট্রাকচারওয়ালা ব্লাউজ চোখকে ওপর-নিচে টানে। |  | |
| 418 |  | shape_advice | Choose by fit: tops should sit flat at the shoulder seam and move freely at the bust and waist. | ফিট দেখে বাছুন: টপের কাঁধের সেলাই যেন কাঁধে সমানভাবে বসে, আর বুক ও কোমরে যেন আরামে নড়াচড়া করা যায়। |  | |
| 419 |  | shape_advice | Choose trousers and skirts that fit the fullest part of your hips first, then take in the waist if needed. | প্যান্ট আর স্কার্ট আগে হিপের সবচেয়ে চওড়া জায়গায় ফিট হয় কি না দেখে নিন, তারপর দরকার হলে কোমর ছোট করিয়ে নিন। |  | |
| 420 |  | shape_advice | Ask your tailor to fit bust, waist and hip separately rather than using one standard size. | একটা স্ট্যান্ডার্ড সাইজ না ধরে দর্জিকে বুক, কোমর আর হিপ আলাদা আলাদা মাপে ফিট করতে বলুন। |  | |
| 421 |  | shape_advice | A classic Nivi drape works on every body; adjust pleat depth and pallu length to taste. | ক্লাসিক নিভি স্টাইল সব শরীরেই মানায়; কুঁচির গভীরতা আর আঁচলের দৈর্ঘ্য নিজের পছন্দমতো ঠিক করে নিন। |  | |
| 422 |  | shape_advice | Regular or slim-fit shirts usually fit off the peg; most styles work. | রেগুলার বা স্লিম-ফিট শার্ট সাধারণত রেডিমেডেই ফিট হয়; প্রায় সব স্টাইলই মানায়। |  | |
| 423 |  | shape_advice | Straight or slim trousers with a mid rise keep the balanced line. | মিড-রাইজের স্ট্রেট বা স্লিম প্যান্ট শরীরের সুষম গড়ন ধরে রাখে। |  | |
| 424 |  | shape_advice | A regular-fit panjabi that follows the body without pulling, ending at or just below the knee, suits you. | শরীরের সঙ্গে মিলে থাকে কিন্তু টান পড়ে না, হাঁটু পর্যন্ত বা হাঁটুর একটু নিচে শেষ হয়, এমন রেগুলার-ফিট পাঞ্জাবি আপনাকে মানায়। |  | |
| 425 |  | shape_advice | Standard drop-6 jackets usually fit; single- or double-breasted both work with a mid button stance. | স্ট্যান্ডার্ড ড্রপ-৬ জ্যাকেট সাধারণত ফিট হয়; বোতাম মাঝামাঝি উচ্চতায় থাকলে সিঙ্গেল বা ডাবল-ব্রেস্টেড দুটোই মানায়। |  | |
| 426 |  | shape_advice | Choose shirts that fit the shoulders and chest, then have the waist taken in; avoid very tight sleeves. | কাঁধ আর বুকে ফিট হয় এমন শার্ট বেছে নিন, তারপর কোমর ছোট করিয়ে নিন; খুব টাইট হাতা এড়িয়ে চলুন। |  | |
| 427 |  | shape_advice | Straight or relaxed trousers, not skinny ones, balance broad shoulders. | স্কিনি নয়, স্ট্রেট বা রিল্যাক্সড প্যান্ট চওড়া কাঁধের সঙ্গে ভারসাম্য আনে। |  | |
| 428 |  | shape_advice | Pick a panjabi that fits the shoulders and tapers slightly, with a longer length to balance the chest. | কাঁধে ফিট আর নিচের দিকে হালকা সরু হয়ে আসা পাঞ্জাবি বাছুন, বুকের সঙ্গে ভারসাম্য রাখতে একটু লম্বা দৈর্ঘ্যে। |  | |
| 429 |  | shape_advice | Look for athletic-cut (drop 8) jackets with soft, unpadded shoulders; avoid short, cropped styles. | নরম, প্যাড ছাড়া কাঁধের অ্যাথলেটিক-কাট (ড্রপ ৮) জ্যাকেট খুঁজুন; ছোট, ক্রপড স্টাইল এড়িয়ে চলুন। |  | |
| 430 |  | shape_advice | Slim-fit shirts, layers and horizontal details at the chest add some shape. | স্লিম-ফিট শার্ট, লেয়ারিং আর বুকের কাছে আড়াআড়ি ডিটেইল শরীরে কিছুটা গড়ন আনে। |  | |
| 431 |  | shape_advice | Straight or slightly tapered trousers keep proportions neat. | স্ট্রেট বা হালকা টেপারড প্যান্ট শরীরের অনুপাত পরিপাটি রাখে। |  | |
| 432 |  | shape_advice | A slightly fitted panjabi with a yoke or chest detail adds shape; a koti (vest) over it works well. | ইয়োক বা বুকে কাজ করা হালকা ফিটেড পাঞ্জাবি গড়ন আনে; ওপরে একটা কোটি পরলেও ভালো লাগে। |  | |
| 433 |  | shape_advice | A structured shoulder and a jacket slightly suppressed at the waist add a gentle V; double-breasted can look boxy. | স্ট্রাকচার্ড কাঁধ আর কোমরে হালকা চাপা জ্যাকেট শরীরে একটা মৃদু ভি-শেপ আনে; ডাবল-ব্রেস্টেড বক্সি দেখাতে পারে। |  | |
| 434 |  | shape_advice | Structured or patterned tops, layers and chest pockets widen the upper body. | স্ট্রাকচার্ড বা প্যাটার্নওয়ালা টপ, লেয়ারিং আর বুকপকেট শরীরের ওপরের অংশ চওড়া দেখায়। |  | |
| 435 |  | shape_advice | Darker, plain, straight-leg trousers with a flat front keep the lower half quiet. | গাঢ়, প্লেইন, ফ্ল্যাট-ফ্রন্ট স্ট্রেট-লেগ প্যান্ট নিচের অংশ সাদামাটা রাখে। |  | |
| 436 |  | shape_advice | A panjabi with shoulder or yoke detail that falls straight past the hips, below the knee, balances the shape. | কাঁধে বা ইয়োকে কাজ করা, হিপ ছাড়িয়ে সোজা হাঁটুর নিচ পর্যন্ত নামা পাঞ্জাবি গড়নের ভারসাম্য আনে। |  | |
| 437 | CHECK | shape_advice | Choose single-breasted jackets with structured shoulders that cover the seat. | স্ট্রাকচার্ড কাঁধের সিঙ্গেল-ব্রেস্টেড জ্যাকেট বাছুন, যা পেছনের দিকটা ঢেকে রাখে। | "Cover the seat" softened for politeness. | |
| 438 |  | shape_advice | Shirts that skim the middle, in darker or vertically patterned fabric, with an open collar, look clean. | পেটের কাছে লেপ্টে না থেকে আলতো করে নামে এমন শার্ট, গাঢ় বা লম্বালম্বি প্যাটার্নের কাপড়ে আর খোলা কলারে, পরিচ্ছন্ন দেখায়। |  | |
| 439 |  | shape_advice | A mid or slightly higher rise with a flat front sits better under the belly than low-rise styles. | লো-রাইজের চেয়ে মিড বা একটু হাই রাইজের ফ্ল্যাট-ফ্রন্ট প্যান্ট পেটের নিচে ভালো বসে। |  | |
| 440 |  | shape_advice | A straight, not tight, panjabi falling below the knee creates a long, smooth line. | টাইট নয়, সোজা কাটের পাঞ্জাবি হাঁটুর নিচ পর্যন্ত নামলে লম্বা, মসৃণ একটা রেখা তৈরি হয়। |  | |
| 441 |  | shape_advice | Single-breasted, one- or two-button jackets with a slightly lower button stance and a portly (drop 4) cut fit best. | সিঙ্গেল-ব্রেস্টেড, এক বা দুই বোতামের, বোতাম একটু নিচে বসানো পোর্টলি (ড্রপ ৪) কাটের জ্যাকেট সবচেয়ে ভালো ফিট হয়। |  | |
| 442 |  | capsule_items | Cotton T-shirt | কটন টি-শার্ট |  | |
| 443 |  | capsule_items | Polo shirt | পোলো শার্ট |  | |
| 444 |  | capsule_items | Formal shirt, full sleeve | ফরমাল শার্ট, ফুল হাতা |  | |
| 445 |  | capsule_items | Casual shirt (check or solid) | ক্যাজুয়াল শার্ট (চেক বা সলিড) |  | |
| 446 | CHECK | capsule_items | Cotton vest (genji) | সুতির গেঞ্জি | Genji is already the Bangla word, so the English bracket was dropped. | |
| 447 |  | capsule_items | Thermal inner / warm vest | থার্মাল ইনার / গরম গেঞ্জি |  | |
| 448 |  | capsule_items | Long dress (western) | লং ড্রেস (ওয়েস্টার্ন) |  | |
| 449 |  | capsule_items | House dress / maxi (home) | হাউজ ড্রেস / ম্যাক্সি (বাসায়) |  | |
| 450 |  | capsule_items | Kurti / tunic | কুর্তি / টিউনিক |  | |
| 451 |  | capsule_items | Chinos / gabardine trousers | চিনো / গ্যাবার্ডিন প্যান্ট |  | |
| 452 |  | capsule_items | Formal trousers | ফরমাল প্যান্ট |  | |
| 453 |  | capsule_items | Quick-dry trousers | কুইক-ড্রাই প্যান্ট |  | |
| 454 |  | capsule_items | Salwar / palazzo / ethnic pants | সালোয়ার / পালাজো / এথনিক প্যান্ট |  | |
| 455 |  | capsule_items | Leggings | লেগিংস |  | |
| 456 |  | capsule_items | Sweater / cardigan | সোয়েটার / কার্ডিগান |  | |
| 457 |  | capsule_items | Light jacket (quilted, bomber or denim) | পাতলা জ্যাকেট (কুইল্টেড, বোম্বার বা ডেনিম) |  | |
| 458 |  | capsule_items | Hoodie / sweatshirt | হুডি / সোয়েটশার্ট |  | |
| 459 |  | capsule_items | Blazer | ব্লেজার |  | |
| 460 |  | capsule_items | Shawl / chador (warm) | শাল / চাদর (গরম) |  | |
| 461 |  | capsule_items | Long cardigan / shrug | লং কার্ডিগান / শ্রাগ |  | |
| 462 |  | capsule_items | Abaya / borka | আবায়া / বোরকা |  | |
| 463 | CHECK | capsule_items | Cotton panjabi (everyday, Friday) | কটন পাঞ্জাবি (প্রতিদিন, জুমা) | Friday written as জুমা (Friday prayer); use শুক্রবার if you prefer it literal. | |
| 464 |  | capsule_items | Festive panjabi (Eid, wedding) | উৎসবের পাঞ্জাবি (ঈদ, বিয়ে) |  | |
| 465 |  | capsule_items | Pajama for panjabi | পাঞ্জাবির পায়জামা |  | |
| 466 |  | capsule_items | Fatua | ফতুয়া |  | |
| 467 |  | capsule_items | Lungi (home) | লুঙ্গি (বাসায়) |  | |
| 468 |  | capsule_items | Koti (vest over panjabi) | কটি (পাঞ্জাবির উপরে) |  | |
| 469 |  | capsule_items | Three-piece / salwar kameez, daily (cotton or lawn) | থ্রি-পিস / সালোয়ার কামিজ, প্রতিদিন (কটন বা লন) |  | |
| 470 |  | capsule_items | Three-piece, festive | থ্রি-পিস, উৎসবের |  | |
| 471 |  | capsule_items | Cotton saree (daily, office) | সুতির শাড়ি (প্রতিদিন, অফিস) |  | |
| 472 |  | capsule_items | Festive saree (jamdani, silk) | উৎসবের শাড়ি (জামদানি, সিল্ক) |  | |
| 473 |  | capsule_items | Saree blouse + petticoat | শাড়ির ব্লাউজ + পেটিকোট |  | |
| 474 |  | capsule_items | Winter three-piece (khaddar, linen or wool blend) | শীতের থ্রি-পিস (খদ্দর, লিনেন বা উলের মিশ্রণ) |  | |
| 475 |  | capsule_items | Orna / dupatta | ওড়না / দোপাট্টা |  | |
| 476 |  | capsule_items | Hijab / scarf | হিজাব / স্কার্ফ |  | |
| 477 | CHECK | capsule_items | Hijab under-cap | হিজাবের আন্ডার-ক্যাপ | Not sure what shoppers call it; transliterated. | |
| 478 | CHECK | capsule_items | Niqab / hand gloves / socks set | নিকাব / হাত-মোজা / পা-মোজা সেট | Listings often say হ্যান্ড গ্লাভস. | |
| 479 | CHECK | capsule_items | Muffler and knit cap | মাফলার ও উলের টুপি | Knit cap written as উলের টুপি. | |
| 480 |  | capsule_items | Leather belt | চামড়ার বেল্ট |  | |
| 481 |  | capsule_items | Socks (per pair) | মোজা (প্রতি জোড়া) |  | |
| 482 |  | capsule_items | Sun cap / hat | রোদের ক্যাপ / হ্যাট |  | |
| 483 |  | capsule_items | Everyday sandal / chappal | রোজকার স্যান্ডেল / চপ্পল |  | |
| 484 |  | capsule_items | Rubber slippers (home, bathroom) | রাবারের চপ্পল (বাসা, বাথরুম) |  | |
| 485 |  | capsule_items | Formal leather shoes | ফরমাল চামড়ার জুতা |  | |
| 486 |  | capsule_items | Casual loafers | ক্যাজুয়াল লোফার |  | |
| 487 |  | capsule_items | Sneakers | স্নিকার্স |  | |
| 488 | CHECK | capsule_items | Women's closed flats / pumps | মেয়েদের ক্লোজড ফ্ল্যাট / পাম্প শু | Transliterated; no single standard name. | |
| 489 | CHECK | capsule_items | Rain-safe sandal or clogs (PVC, EVA) | বর্ষার স্যান্ডেল বা ক্লগ (পিভিসি, ইভিএ) | Clog is not an everyday Bangla word. | |
| 490 |  | capsule_items | Folding umbrella | ফোল্ডিং ছাতা |  | |
| 491 |  | capsule_items | Raincoat (two-piece or long) | রেইনকোট (টু-পিস বা লং) |  | |
| 492 |  | capsule_items | Backpack rain cover | ব্যাকপ্যাক রেইন কভার |  | |

## Sprint 9: ingredient checker (IC-4 … IC-7, 11 Dec 2026)

Bangla drafts written by Claude for the checker's texts (verdict, safety findings, pages, API). Not yet checked by a native
speaker. The safety substance reasons (`app/skin/ingredient_data/safety.py`) and the 42 function texts
(`app/skin/ingredient_data/functions.py`) are drafts too.

| English | Bangla draft |
|---|---|
| No such product. | এমন কোনো পণ্য নেই। |
| Send an ingredient list of up to 5000 characters. | ৫০০০ অক্ষরের মধ্যে একটি উপাদান তালিকা পাঠান। |
| No such ingredient. | এমন কোনো উপাদান নেই। |
| You have searched a lot this hour. Please try again later. | এই ঘণ্টায় আপনি অনেকবার খুঁজেছেন। একটু পরে আবার চেষ্টা করুন। |
| Paste the ingredient list from the pack. | প্যাকেটের উপাদান তালিকাটি পেস্ট করুন। |
| You have sent a lot of suggestions today. Please try again tomorrow. | আজ আপনি অনেক প্রস্তাব পাঠিয়েছেন। আগামীকাল আবার চেষ্টা করুন। |
| Thank you. We will check the label and add it. | ধন্যবাদ। আমরা লেবেল যাচাই করে এটি যোগ করব। |
| Not needed | দরকার নেই |
| We don't know this name yet. | এই নামটি আমরা এখনো চিনি না। |
| Brand | ব্র্যান্ড |
| Product name | পণ্যের নাম |
| Ingredient list (as printed, if you have it) | উপাদান তালিকা (যেমন ছাপা আছে, যদি থাকে) |
| Anything else? (where you bought it, what is wrong) | আর কিছু? (কোথা থেকে কিনেছেন, কী ভুল আছে) |
| We judge only what's printed on the label. | আমরা শুধু লেবেলে যা ছাপা আছে তা-ই বিচার করি। |
| No banned or restricted ingredients found. | কোনো নিষিদ্ধ বা সীমিত উপাদান পাওয়া যায়নি। |
| No banned or restricted ingredients found in the names we recognised. We could not read %(count)s. | যে নামগুলো আমরা চিনেছি তাতে কোনো নিষিদ্ধ বা সীমিত উপাদান পাওয়া যায়নি। %(count)sটি নাম আমরা পড়তে পারিনি। |
| We have no ingredient list for this product, so we can't check it. Look for the list on the pack. | এই পণ্যের উপাদান তালিকা আমাদের কাছে নেই, তাই যাচাই করতে পারছি না। প্যাকেটে তালিকাটি দেখুন। |
| This looks like a whitening or beauty cream with no ingredient list. BSTI has found mercury in creams like this, and mercury is usually not printed on the label. Don't use a cream whose ingredients you can't see. | এটি উপাদান তালিকা ছাড়া একটি ফর্সাকারী বা বিউটি ক্রিম বলে মনে হচ্ছে। বিএসটিআই এ ধরনের ক্রিমে পারদ পেয়েছে, আর পারদের নাম সাধারণত লেবেলে ছাপা থাকে না। যে ক্রিমের উপাদান দেখা যায় না, তা ব্যবহার করবেন না। |
| Bangladesh | বাংলাদেশ |
| the EU and under the Minamata Convention | ইউরোপীয় ইউনিয়ন ও মিনামাটা কনভেনশন |
| the EU | ইউরোপীয় ইউনিয়ন |
| %(names)s: not allowed in EU leave-on products (creams, serums, sunscreens); allowed in rinse-off products such as face wash. | %(names)s: ইউরোপীয় ইউনিয়নে ত্বকে রেখে দেওয়া পণ্যে (ক্রিম, সিরাম, সানস্ক্রিন) অনুমোদিত নয়; ফেসওয়াশের মতো ধুয়ে ফেলার পণ্যে অনুমোদিত। |
| It contains %(name)s, not allowed in leave-on products in %(where)s since %(since)s. %(reason)s | এতে %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ ত্বকে রেখে দেওয়া পণ্যে অনুমোদিত নয়। %(reason)s |
| The list on %(source)s (checked %(checked)s) includes %(name)s, not allowed in leave-on products in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. %(reason)s | %(source)s-এর তালিকায় (%(checked)s তারিখে দেখা) %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ ত্বকে রেখে দেওয়া পণ্যে অনুমোদিত নয়। আপনার প্যাকেটের লেবেল দেখুন: নতুন প্যাকেটে তালিকা আলাদা হতে পারে। %(reason)s |
| %(regulator)s named this product on %(date)s: %(reason)s | %(regulator)s %(date)s তারিখে এই পণ্যের নাম প্রকাশ করেছে: %(reason)s |
| The product name mentions %(name)s. %(reason)s | পণ্যের নামে %(name)s-এর উল্লেখ আছে। %(reason)s |
| The list on %(source)s (checked %(checked)s) includes %(name)s, banned in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. %(reason)s | %(source)s-এর তালিকায় (%(checked)s তারিখে দেখা) %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ প্রসাধনীতে নিষিদ্ধ। আপনার প্যাকেটের লেবেল দেখুন: নতুন প্যাকেটে তালিকা আলাদা হতে পারে। %(reason)s |
| It contains %(name)s, banned in cosmetics in %(where)s since %(since)s. %(reason)s | এতে %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ প্রসাধনীতে নিষিদ্ধ। %(reason)s |
| It contains %(name)s, which is on a list of substances banned in cosmetics. %(reason)s | এতে %(name)s আছে, যা প্রসাধনীতে নিষিদ্ধ উপাদানের তালিকায় আছে। %(reason)s |
| It contains %(name)s, a medicine in Bangladesh. %(reason)s | এতে %(name)s আছে, যা বাংলাদেশে একটি ওষুধ। %(reason)s |
| It contains %(name)s, which is restricted in cosmetics. %(reason)s | এতে %(name)s আছে, যা প্রসাধনীতে সীমিতভাবে অনুমোদিত। %(reason)s |
| We think this says %(name)s ("%(raw)s"). Check the label. | আমাদের মনে হচ্ছে এখানে %(name)s লেখা আছে ("%(raw)s")। লেবেলটি দেখে নিন। |
| %(names)s: this app never suggests it during pregnancy or breastfeeding. Matters if you are pregnant. | %(names)s: গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় এই অ্যাপ এটি কখনো পরামর্শ দেয় না। আপনি গর্ভবতী হলে এটি জরুরি। |
| %(names)s can sting or redden skin that reacts easily. | যে ত্বক সহজে প্রতিক্রিয়া করে, %(names)s সেখানে জ্বালা বা লালচে ভাব করতে পারে। |
| %(names)s can cause allergy in some people; the EU requires it to be named on the label. | %(names)s কিছু মানুষের অ্যালার্জি করতে পারে; ইউরোপীয় ইউনিয়নে লেবেলে এর নাম লেখা বাধ্যতামূলক। |
| It has added fragrance or essential oils (%(names)s). | এতে সুগন্ধি বা এসেনশিয়াল অয়েল যোগ করা আছে (%(names)s)। |
| %(names)s exfoliates (removes dead skin). Use sunscreen by day. | %(names)s এক্সফোলিয়েট করে (মৃত কোষ সরায়)। দিনে সানস্ক্রিন ব্যবহার করুন। |
| We'd choose another product: its list includes something banned in the EU (see the safety check above). If your pack's label lists it too, don't use it. | আমরা অন্য একটি পণ্য বেছে নিতাম: এর তালিকায় ইউরোপীয় ইউনিয়নে নিষিদ্ধ একটি উপাদান আছে (উপরের নিরাপত্তা যাচাই দেখুন)। আপনার প্যাকেটের লেবেলেও যদি এটি থাকে, ব্যবহার করবেন না। |
| We'd choose another product: it contains something banned in the EU (see the safety check above). | আমরা অন্য একটি পণ্য বেছে নিতাম: এতে ইউরোপীয় ইউনিয়নে নিষিদ্ধ একটি উপাদান আছে (উপরের নিরাপত্তা যাচাই দেখুন)। |
| It is on a banned list (see the safety check above). Don't use it. | এটি একটি নিষিদ্ধ তালিকায় আছে (উপরের নিরাপত্তা যাচাই দেখুন)। এটি ব্যবহার করবেন না। |
| It contains a medicine. Use it only with a doctor's advice. | এতে ওষুধ আছে। শুধু ডাক্তারের পরামর্শে ব্যবহার করুন। |
| It has %(names)s. Some are best avoided in pregnancy; ask your doctor. | এতে %(names)s আছে। গর্ভাবস্থায় এর কিছু এড়িয়ে চলাই ভালো; আপনার ডাক্তারকে জিজ্ঞেস করুন। |
| It has %(names)s, which often bother sensitive skin. Patch test first. | এতে %(names)s আছে, যা প্রায়ই সংবেদনশীল ত্বকে সমস্যা করে। আগে প্যাচ টেস্ট করুন। |
| It has drying alcohol high in the list, which can leave dry or sensitive skin tight. | তালিকার উপরের দিকে শুষ্ককারী অ্যালকোহল আছে, যা শুষ্ক বা সংবেদনশীল ত্বককে টানটান করে দিতে পারে। |
| Your routine has %(other)s in the %(slot)s. Use this one in the %(other_slot)s, or on different days. | আপনার রুটিনে %(slot)s-এ %(other)s আছে। এটি %(other_slot)s-এ ব্যবহার করুন, বা আলাদা দিনে। |
| A whitening cream with no ingredient list can hide mercury or steroids. Don't use one whose ingredients you can't see. | উপাদান তালিকা ছাড়া ফর্সাকারী ক্রিমে পারদ বা স্টেরয়েড লুকিয়ে থাকতে পারে। যে ক্রিমের উপাদান দেখা যায় না, তা ব্যবহার করবেন না। |
| It has no ingredient list we can check, so we can't say whether it suits you. | এর এমন কোনো উপাদান তালিকা নেই যা আমরা যাচাই করতে পারি, তাই এটি আপনার জন্য উপযুক্ত কিনা বলতে পারছি না। |
| (low in the list) | (তালিকার নিচের দিকে) |
| You already have %(names)s in your routine. You don't need another. | আপনার রুটিনে আগে থেকেই %(names)s আছে। আরেকটির দরকার নেই। |
| It doesn't have an ingredient aimed at your top concerns. | আপনার প্রধান সমস্যাগুলোর জন্য এতে কোনো উপাদান নেই। |
| Safety check | নিরাপত্তা যাচাই |
| Source: | সূত্র: |
| Is it right for me? | এটি কি আমার জন্য ঠিক? |
| Take the skin quiz to see whether this suits your skin. | এটি আপনার ত্বকের সাথে মানায় কিনা দেখতে স্কিন কুইজটি দিন। |
| Take the skin quiz | স্কিন কুইজ দিন |
| Sign in and take the skin quiz to see whether this suits your skin. | এটি আপনার ত্বকের সাথে মানায় কিনা দেখতে সাইন ইন করে স্কিন কুইজটি দিন। |
| %(counter)s ingredient | %(counter)sটি উপাদান |
| The list was too long to read in full; only the first names were checked. | তালিকাটি পুরো পড়ার জন্য অনেক লম্বা; শুধু প্রথম দিকের নামগুলো যাচাই করা হয়েছে। |
| (we read “%(raw)s” as this) | (“%(raw)s”-কে আমরা এটি হিসেবে পড়েছি) |
| (may contain) | (থাকতে পারে) |
| Ingredient names and functions: <a href="%(url)s" rel="noopener nofollow" target="_blank">EU CosIng</a>. Flags and lists show their own source. | উপাদানের নাম ও কাজ: <a href="%(url)s" rel="noopener nofollow" target="_blank">EU CosIng</a>। প্রতিটি সতর্কতা ও তালিকার নিজস্ব সূত্র দেখানো আছে। |
| What it does in a product | পণ্যে এটি কী কাজ করে |
| Good to know | জেনে রাখা ভালো |
| Also printed as: | আরও যে নামে ছাপা হয়: |
| Search for a product | একটি পণ্য খুঁজুন |
| Paste an ingredient list | একটি উপাদান তালিকা পেস্ট করুন |
| ✦ Ingredient checker | ✦ উপাদান যাচাই |
| Copy the list from the pack (English or Bangla). We judge only what's printed on the label. | প্যাকেট থেকে তালিকাটি কপি করুন (ইংরেজি বা বাংলা)। আমরা শুধু লেবেলে যা ছাপা আছে তা-ই বিচার করি। |
| Ingredient list | উপাদান তালিকা |
| Aqua, Glycerin, Niacinamide, … | Aqua, Glycerin, Niacinamide, … |
| Check | যাচাই করুন |
| ৳%(low)s–%(high)s | ৳%(low)s–%(high)s |
| Seen at %(shops)s | যেখানে দেখা গেছে: %(shops)s |
| Made in %(country)s | তৈরি: %(country)s |
| Ingredient list from: %(kind)s, checked %(date)s. | উপাদান তালিকার উৎস: %(kind)s, %(date)s তারিখে দেখা। |
| Source | সূত্র |
| The list may be from a version sold outside Bangladesh; check the label on your pack. | তালিকাটি বাংলাদেশের বাইরে বিক্রি হওয়া সংস্করণের হতে পারে; আপনার প্যাকেটের লেবেল দেখুন। |
| Search again | আবার খুঁজুন |
| Something wrong? Tell us | কিছু ভুল আছে? আমাদের জানান |
| Check a skincare product | একটি স্কিনকেয়ার পণ্য যাচাই করুন |
| Search by brand or name, in English or Bangla. We judge only what's printed on the label. | ব্র্যান্ড বা নাম দিয়ে খুঁজুন, ইংরেজি বা বাংলায়। আমরা শুধু লেবেলে যা ছাপা আছে তা-ই বিচার করি। |
| e.g. Simple face wash | যেমন: Simple face wash |
| Search | খুঁজুন |
| %(regulator)s named this product on %(date)s. | %(regulator)s %(date)s তারিখে এই পণ্যের নাম প্রকাশ করেছে। |
| no ingredient list yet | এখনো উপাদান তালিকা নেই |
| We don't have this product yet. Paste its ingredient list, or suggest it. | এই পণ্যটি এখনো আমাদের কাছে নেই। এর উপাদান তালিকা পেস্ট করুন, অথবা পণ্যটির প্রস্তাব দিন। |
| Suggest a product | একটি পণ্যের প্রস্তাব দিন |
| Tell us what is wrong | কী ভুল আছে জানান |
| We check every suggestion against the label before adding it. Nothing you send is shown as it is. | যোগ করার আগে আমরা প্রতিটি প্রস্তাব লেবেলের সাথে মিলিয়ে দেখি। আপনার পাঠানো কিছুই সরাসরি দেখানো হয় না। |
| Send | পাঠান |

## Sprint 10: IC-8 product data refresh (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. The interface lines are in the catalogue
(`app/locale/bn/LC_MESSAGES/django.po`); the category names and the children's rules are database content
(`app/skin/ingredient_data/categories.py`, seeded by migration 0035 and `load_initial_data`, editable in the admin).
The children's rules' wording also needs the healthcare-reviewer.

| English | Bangla draft |
|---|---|
| Personal fit is worked out for face skincare only. | আপনার ত্বকের সঙ্গে মানানসই কি না, তা শুধু মুখের ত্বকের যত্নের পণ্যের জন্য দেখা হয়। |
| Checked against the EU rules for children under 3. | তিন বছরের কম বয়সী শিশুদের জন্য ইউরোপের নিয়মের সঙ্গে মিলিয়ে দেখা হয়েছে। |
| This is for a baby (under 3) | এটি শিশুর জন্য (৩ বছরের কম বয়সী) |
| %(names)s: %(reason)s | %(names)s: %(reason)s |
| (children's rule, parabens) in the EU, leave-on products for children under three that contain it must say 'Do not use on the nappy area', and nappy-area leave-on products may not contain it. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের জন্য ত্বকে রেখে দেওয়া যে পণ্যে এটি আছে, তার গায়ে 'ন্যাপির জায়গায় ব্যবহার করবেন না' লেখা থাকতে হয়, আর ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি থাকতে পারে না। |
| (children's rule, salicylic acid) in the EU, it must not be used in products for children under three, except shampoos. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, শ্যাম্পু ছাড়া। |
| (children's rule, IPBC) in the EU, it must not be used in products for children under three, except bath products, shower gels and shampoo. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া। |
| (category) Cleanser | ক্লেনজার |
| (category) Toner | টোনার |
| (category) Serum | সিরাম |
| (category) Moisturiser | ময়েশ্চারাইজার |
| (category) Sunscreen | সানস্ক্রিন |
| (category) Whitening cream | ফর্সাকারী ক্রিম |
| (category) Beauty cream | বিউটি ক্রিম |
| (category) Soap | সাবান |
| (category) Mask | মাস্ক |
| (category) Other | অন্যান্য |
| (category) Lip care | ঠোঁটের যত্ন |
| (category) Baby skincare | শিশুর ত্বকের যত্ন |
| (category) Hair care | চুলের যত্ন |
| (category) Makeup | মেকআপ |

## Sprint 10: IC-8c awareness, not alarm (owner decisions N-15, N-16, 12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. Each replaces the Bangla of an English text
whose sense changed (no commands, "not allowed" instead of "banned", the doctor respected). Interface lines are in
`app/locale/bn/LC_MESSAGES/django.po`; the substance and children's reasons are database content (`*_bn` columns, migration
`skin 0039`, seeds in `app/skin/ingredient_data/safety.py` and `categories.py`). Rows marked **CLINICAL** also need a clinician.
The full old/new English list is in `docs/reports/sprint-10.md`.

| Flag | English | Bangla draft |
|---|---|---|
|  | Ask a doctor first | আগে ডাক্তারকে জিজ্ঞেস করুন |
|  | Caution | সতর্কতা |
|  | Caution: medicine | সতর্কতা: ওষুধ |
|  | Nothing flagged | কিছু চিহ্নিত হয়নি |
|  | We found nothing on the safety lists we check. | আমরা যে নিরাপত্তা-তালিকাগুলো দেখি, তাতে কিছু পাওয়া যায়নি। |
|  | We found nothing on the safety lists in the names we recognised. We could not read %(count)s. | যে নামগুলো আমরা চিনেছি, তাতে নিরাপত্তা-তালিকার কিছু পাওয়া যায়নি। %(count)sটি নাম আমরা পড়তে পারিনি। |
| CLINICAL | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury in some creams sold without a list, and mercury isn't printed on labels. If you use it, buy from a trusted seller and look for the list on the pack. | এই ফর্সাকারী বা বিউটি ক্রিমের কোনো উপাদান তালিকা আমরা পাইনি। তালিকা ছাড়া বিক্রি হওয়া কিছু ক্রিমে বিএসটিআই পারদ পেয়েছে, আর পারদের নাম লেবেলে ছাপা থাকে না। ব্যবহার করলে বিশ্বস্ত বিক্রেতার কাছ থেকে কিনুন এবং প্যাকেটে তালিকাটি খুঁজে দেখুন। |
|  | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. %(reason)s | %(source)s-এর তালিকায় (%(checked)s তারিখে দেখা) %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ প্রসাধনীতে অনুমোদিত নয়। আপনার প্যাকেটের লেবেল দেখুন: নতুন প্যাকেটে তালিকা আলাদা হতে পারে। %(reason)s |
|  | It contains %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. %(reason)s | এতে %(name)s আছে, যা %(since)s সাল থেকে %(where)s-এ প্রসাধনীতে অনুমোদিত নয়। %(reason)s |
|  | It contains %(name)s, which is on a regulator's list of substances not allowed in cosmetics. %(reason)s | এতে %(name)s আছে, যা প্রসাধনীতে অনুমোদিত নয় এমন উপাদানের একটি নিয়ন্ত্রক সংস্থার তালিকায় আছে। %(reason)s |
|  | It contains %(name)s. %(reason)s | এতে %(name)s আছে। %(reason)s |
|  | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. Matters if you are pregnant. | %(names)s: গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় এই অ্যাপ এটি পরামর্শ দেয় না। আপনি গর্ভবতী হলে এটি জরুরি। |
|  | Its list includes something not allowed in EU cosmetics (see the safety notes). If your pack lists it too, you may prefer another product. | এর তালিকায় ইউরোপীয় ইউনিয়নের প্রসাধনীতে অনুমোদিত নয় এমন একটি উপাদান আছে (নিরাপত্তার নোট দেখুন)। আপনার প্যাকেটের তালিকাতেও যদি এটি থাকে, আপনি হয়তো অন্য একটি পণ্য বেছে নিতে চাইবেন। |
|  | It contains something not allowed in EU cosmetics (see the safety notes). You may prefer another product. | এতে ইউরোপীয় ইউনিয়নের প্রসাধনীতে অনুমোদিত নয় এমন একটি উপাদান আছে (নিরাপত্তার নোট দেখুন)। আপনি হয়তো অন্য একটি পণ্য বেছে নিতে চাইবেন। |
|  | It includes something on a regulator's list (see the safety notes). | এতে একটি নিয়ন্ত্রক সংস্থার তালিকায় থাকা একটি উপাদান আছে (নিরাপত্তার নোট দেখুন)। |
| CLINICAL | It contains a prescription medicine. If a doctor prescribed it, use it the way they advised; if not, ask a doctor first. | এতে একটি প্রেসক্রিপশনের ওষুধ আছে। ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন; না দিয়ে থাকলে আগে একজন ডাক্তারকে জিজ্ঞেস করুন। |
| CLINICAL | Your answers suggest seeing a dermatologist. It's worth asking them before you add new products. | আপনার উত্তর থেকে মনে হচ্ছে একজন চর্মরোগ বিশেষজ্ঞকে দেখানো ভালো। নতুন পণ্য যোগ করার আগে তাঁকে জিজ্ঞেস করে নেওয়া ভালো। |
|  | It has %(names)s, which this app doesn't suggest during pregnancy or breastfeeding. Ask your doctor before using it. | এতে %(names)s আছে, যা এই অ্যাপ গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় পরামর্শ দেয় না। ব্যবহারের আগে আপনার ডাক্তারকে জিজ্ঞেস করুন। |
|  | Your routine already has %(names)s. Using one or the other is usually enough. | আপনার রুটিনে আগে থেকেই %(names)s আছে। সাধারণত যেকোনো একটিই যথেষ্ট। |
| CLINICAL | (substance reason, mercury) Mercury can damage the kidneys and nerves. | পারদ কিডনি ও স্নায়ুর ক্ষতি করতে পারে। |
| CLINICAL | (substance reason, prescription medicines) A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. | বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন। |
| CLINICAL | (substance reason, steroid creams) A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin and cause acne and marks. | স্টেরয়েড ওষুধ: ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে, ব্রণ ও দাগ হতে পারে। |
| CLINICAL | (children's rule, parabens) in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on products for children under three that contain it have to say on the label that they are not for the nappy area. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি অনুমোদিত নয়, আর এটি আছে এমন শিশুদের অন্য রেখে দেওয়া পণ্যের গায়ে লেখা থাকতে হয় যে সেগুলো ন্যাপির জায়গার জন্য নয়। |
| CLINICAL | (children's rule, salicylic acid) in the EU it isn't allowed in products for children under three, except shampoos. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, শ্যাম্পু ছাড়া। |
| CLINICAL | (children's rule, IPBC) in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া। |

The IC-8 rows above for the three children's rules are superseded by these.

## Sprint 10: IC-8 / IC-8c review follow-up (healthcare-reviewer, 12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. Interface lines are in
`app/locale/bn/LC_MESSAGES/django.po`; the substance and children's reasons and the BSTI notice are database content (`*_bn`
columns, migration `skin 0040`, seeds in `app/skin/ingredient_data/safety.py` and `categories.py`). Rows marked **CLINICAL** also
need a clinician. They replace the matching rows of the IC-8c section above. Old/new English: `docs/reports/sprint-10.md` rows 26-48.

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury and hydroquinone above the legal limits in some whitening creams sold here, and these are rarely printed on labels. Mercury can damage the kidneys and nerves. If you use it, buy from a trusted seller and look for the list on the pack. | এই ফর্সাকারী বা বিউটি ক্রিমের কোনো উপাদান তালিকা আমরা পাইনি। এখানে বিক্রি হওয়া কিছু ফর্সাকারী ক্রিমে বিএসটিআই আইনি সীমার বেশি পারদ ও হাইড্রোকুইনোন পেয়েছে, আর এগুলোর নাম লেবেলে খুব কমই ছাপা থাকে। পারদ কিডনি ও স্নায়ুর ক্ষতি করতে পারে। ব্যবহার করলে বিশ্বস্ত বিক্রেতার কাছ থেকে কিনুন এবং প্যাকেটে তালিকাটি খুঁজে দেখুন। |
|  | the EU, and above 1 ppm under the Minamata Convention | ইউরোপীয় ইউনিয়নে, আর মিনামাটা কনভেনশন অনুযায়ী ১ পিপিএম-এর বেশি |
|  | It contains %(name)s, which is not allowed in cosmetics in %(where)s. %(reason)s | এতে %(name)s আছে, যা %(where)s-এ প্রসাধনীতে অনুমোদিত নয়। %(reason)s |
|  | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s. Check the label on your pack: newer packs may differ. %(reason)s | %(source)s-এর তালিকায় (%(checked)s তারিখে দেখা) %(name)s আছে, যা %(where)s-এ প্রসাধনীতে অনুমোদিত নয়। আপনার প্যাকেটের লেবেল দেখুন: নতুন প্যাকেটে তালিকা আলাদা হতে পারে। %(reason)s |
|  | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. This matters if you are pregnant or breastfeeding. | %(names)s: গর্ভাবস্থা বা বুকের দুধ খাওয়ানোর সময় এই অ্যাপ এটি পরামর্শ দেয় না। আপনি গর্ভবতী হলে বা বুকের দুধ খাওয়ালে এটি জরুরি। |
|  | It contains %(name)s (see the safety notes). You may prefer another product. | এতে %(name)s আছে (নিরাপত্তার নোট দেখুন)। আপনি হয়তো অন্য একটি পণ্য বেছে নিতে চাইবেন। |
|  | for_baby must be true or false. (API error) | for_baby-এর মান true বা false হতে হবে। |
| CLINICAL | (red-flag banner, infection) It's worth seeing a doctor soon. Products put on open, bleeding or oozing skin can sting and slow healing. | শিগগিরই একজন ডাক্তার দেখানো ভালো। খোলা, রক্ত পড়া বা রস বের হওয়া ত্বকে কোনো পণ্য লাগালে জ্বালা করতে পারে এবং সারতে দেরি হতে পারে। |
| CLINICAL | (red-flag banner, prescription) If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, stopping it suddenly can cause a flare; a doctor can tell you how to come off it safely. | ডাক্তার দিয়ে থাকলে তাঁর নির্দেশনা মেনে চলুন। নিজে স্টেরয়েড ক্রিম কিনে থাকলে হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে; কীভাবে নিরাপদে ছাড়বেন তা একজন ডাক্তার বলে দিতে পারবেন। |
| CLINICAL | (red-flag banner, fungal) Steroid or mixed steroid-antifungal creams can make a fungal infection worse and spread it. A doctor can check what the rash is. | স্টেরয়েড বা স্টেরয়েড-অ্যান্টিফাঙ্গাল মিশ্র ক্রিম ছত্রাক সংক্রমণ আরও খারাপ করতে ও ছড়িয়ে দিতে পারে। ফুসকুড়িটি কী, তা একজন ডাক্তার দেখে বলতে পারবেন। |
| CLINICAL | (red-flag banner, mole or sore; only the last sentence changed) …Creams, acids, home remedies or cutting, burning or tying it off at home can cause infection and scars, and can make it harder for a doctor to judge. | …ক্রিম, অ্যাসিড, ঘরোয়া টোটকা, বা বাড়িতে কেটে, পুড়িয়ে বা সুতো বেঁধে তুলে ফেলার চেষ্টায় সংক্রমণ ও দাগ হতে পারে, আর ডাক্তারের পক্ষে বোঝা কঠিন হয়ে যেতে পারে। |
| CLINICAL | (red-flag next goal) It's worth seeing a dermatologist first. After that, redo the analysis to get steps that fit their advice. | আগে একজন চর্মরোগ বিশেষজ্ঞ দেখানো ভালো। তারপর আবার বিশ্লেষণটি করুন, যাতে তাঁর পরামর্শের সাথে মিলিয়ে ধাপগুলো পান। |
| CLINICAL | (substance reason, mercury) Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin discolouration and scarring, and harm an unborn baby. | নিয়মিত ব্যবহারে পারদ ত্বক দিয়ে শরীরে ঢোকে। এটি কিডনি ও স্নায়ুর ক্ষতি করতে পারে, ফুসকুড়ি, ত্বকের রং বদলে যাওয়া ও দাগ সৃষ্টি করতে পারে, আর গর্ভের শিশুর ক্ষতি করতে পারে। |
| CLINICAL | (substance reason, steroid creams) …it can thin the skin (with stretch marks and visible blood vessels) and cause acne and marks. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly after long use can cause a flare. | …ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে। |
| CLINICAL | (substance reason, hydroquinone, after the medicine sentence) Used for months, at high strength or mixed into other creams, it can irritate the skin and, rarely, cause a blue-black darkening (ochronosis) that is hard to treat. Not suggested in pregnancy. | কয়েক মাস ধরে, বেশি মাত্রায় বা অন্য ক্রিমের সঙ্গে মিশিয়ে ব্যবহার করলে এটি ত্বকে জ্বালা করতে পারে, আর কখনো কখনো ত্বকে নীলচে-কালো দাগ (ওক্রোনোসিস) হতে পারে, যা সারানো কঠিন। গর্ভাবস্থায় এটি পরামর্শ দেওয়া হয় না। |
|  | (BSTI notice, 13 July 2022; English unchanged "Named by BSTI…") | বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় এর নাম প্রকাশ করেছে। (was "…নিষিদ্ধ করেছে", "banned"; since Sprint 12 only on the two products named for hydroquinone too, see "OD-3 follow-up" below) |
| CLINICAL | (children's rule, salicylic acid) in the EU it isn't allowed in products for children under three (its salts, used as preservatives, are allowed in shampoos). | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয় (প্রিজারভেটিভ হিসেবে এর লবণগুলো শ্যাম্পুতে অনুমোদিত)। |
| CLINICAL | (children's rule, IPBC) in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo, and not in body lotions or body creams. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া; আর বডি লোশন বা বডি ক্রিমেও এটি অনুমোদিত নয়। |
|  | (rinse-off words for baby products, admin data) shampoo, wash, soap | শ্যাম্পু, ওয়াশ, সাবান |

## Sprint 10: IC-9 steroid-cream check (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. Interface lines are in
`app/locale/bn/LC_MESSAGES/django.po`; the steroid substance reason is database content (`reason_bn`, migration `skin 0042`, seed
in `app/skin/ingredient_data/safety.py`). Rows marked **CLINICAL** also need a clinician. Numbers (strength, the checked date,
counts) show in Bangla digits in Bangla. Old/new English: `docs/reports/sprint-10.md` rows 49-69.

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | (substance reason, steroid creams, first sentence) A steroid medicine: it calms itch and redness, usually within days. … | স্টেরয়েড ওষুধ: এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। … (rest unchanged) |
|  | steroid medicine / medicine | স্টেরয়েড ওষুধ / ওষুধ |
| CLINICAL | This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised. | এটি একটি স্টেরয়েড ওষুধ। ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। |
| CLINICAL | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. | বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন। |
|  | What it may do / What to know / Also in it | এটি যা করতে পারে / যা জেনে রাখা ভালো / এতে আরও আছে |
| CLINICAL | It calms itch and redness, usually within days. | এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। |
| CLINICAL | Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne and marks. | মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। |
| CLINICAL | On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is. | চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। ফুসকুড়িটি কী, ডাক্তার তা দেখে বলতে পারেন। |
| CLINICAL | Stopping suddenly after long use can cause a flare. | অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে। |
| CLINICAL | Not suggested in pregnancy or breastfeeding (also the checker's flag label, which had no Bangla) | গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় এটি পরামর্শ দেওয়া হয় না |
|  | A medicine, not a cosmetic: it is not part of the skincare routines we suggest. | এটি ওষুধ, প্রসাধনী নয়: আমাদের সাজেস্ট করা ত্বকের যত্নের রুটিনে এটি থাকে না। |
| CLINICAL | Antifungal (against fungal infections) / Antibiotic (against bacteria) / Against germs (bacteria and others) | ছত্রাকরোধী (ছত্রাকের সংক্রমণের বিরুদ্ধে) / অ্যান্টিবায়োটিক (ব্যাকটেরিয়ার বিরুদ্ধে) / জীবাণুরোধী (ব্যাকটেরিয়া ও অন্যান্য জীবাণুর বিরুদ্ধে) |
| CLINICAL | Peeling acid (loosens thick, scaly skin) / Retinoid (a vitamin A medicine) / Skin-lightening medicine / Vitamin D medicine / Another medicine | খোসা ছাড়ানো অ্যাসিড (পুরু, আঁশের মতো ত্বক নরম করে) / রেটিনয়েড (ভিটামিন এ জাতীয় ওষুধ) / ত্বক ফর্সা করার ওষুধ / ভিটামিন ডি জাতীয় ওষুধ / আরেকটি ওষুধ |
|  | Using it on a rash? / Three quick questions about the rash. Your answers are not saved. | ফুসকুড়িতে ব্যবহার করছেন? / ফুসকুড়ি নিয়ে তিনটি ছোট প্রশ্ন। আপনার উত্তর সংরক্ষণ করা হয় না। |
| CLINICAL | Is it an itchy patch shaped like a ring or a circle? / Is it getting bigger or spreading? / Did it come back, or get worse, after using a cream? | এটি কি আংটির মতো বা গোল আকারের চুলকানিওয়ালা দাগ? / এটি কি বড় হচ্ছে বা ছড়িয়ে পড়ছে? / কোনো ক্রিম ব্যবহারের পর এটি কি আবার ফিরে এসেছে, বা বেড়ে গেছে? |
|  | No / See what it means | না / এর মানে কী, দেখুন |
| CLINICAL | It's worth showing this to a doctor. / A doctor can check what the rash is. | এটি একজন ডাক্তারকে দেখানো ভালো। / ফুসকুড়িটি কী, ডাক্তার তা দেখে বলতে পারেন। |
| CLINICAL | Thank you. None of these signs came up. If the rash changes or you are unsure, a doctor can check it. | ধন্যবাদ। এই লক্ষণগুলোর কোনোটিই পাওয়া যায়নি। ফুসকুড়ি বদলে গেলে বা নিশ্চিত না হলে ডাক্তার দেখে বলতে পারেন। |
|  | Answer all three questions to see what it means. | এর মানে দেখতে তিনটি প্রশ্নেরই উত্তর দিন। |
|  | Generic name / Form / Strength / Company | জেনেরিক নাম / ধরন / মাত্রা / কোম্পানি |
|  | Facts as listed on a Bangladeshi medicine database, checked %(date)s. | একটি বাংলাদেশি ওষুধের ডেটাবেসে যেমন লেখা আছে, %(date)s তারিখে মিলিয়ে দেখা। |
|  | Did you mean: | আপনি কি এটি খুঁজছেন: |
|  | Showing %(shown)s of %(total)s medicines. Search the brand name to find one. | %(total)sটি ওষুধের মধ্যে %(shown)sটি দেখানো হচ্ছে। নির্দিষ্ট একটি খুঁজতে ব্র্যান্ডের নাম লিখে খুঁজুন। |
|  | No such medicine. / Answer all three questions with true or false. (API) | এমন কোনো ওষুধ নেই। / তিনটি প্রশ্নেরই উত্তর true বা false দিয়ে দিন। |

## Sprint 10: IC-10 sunscreen coach (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. All lines are in
`app/locale/bn/LC_MESSAGES/django.po`. Rows marked **CLINICAL** also need a clinician. Numbers (grams, area, prices, days, taka a
day) show in Bangla digits in Bangla; the units g and ml stay in Latin letters; "Tk" is written ৳. Old/new English:
`docs/reports/sprint-10.md` rows 70-80.

| Flag | English | Bangla draft |
|---|---|---|
|  | Sunscreen: how much, and the cost | সানস্ক্রিন: কতটা লাগে, আর খরচ কত |
| CLINICAL | For the face and neck, about %(grams)s g each time. That is the amount the SPF is tested with (2 mg on each square centimetre of skin) over an adult's face and neck (about %(area)s square centimetres). | মুখ আর গলার জন্য প্রতিবার প্রায় %(grams)s গ্রাম। SPF যে পরিমাণে পরীক্ষা করা হয় (ত্বকের প্রতি বর্গসেন্টিমিটারে ২ মিলিগ্রাম), একজন প্রাপ্তবয়স্কের মুখ আর গলায় (প্রায় %(area)s বর্গসেন্টিমিটার) সেটাই এই পরিমাণ। |
| CLINICAL | Two finger-lengths: a line of sunscreen along the index and middle fingers. The American Academy of Dermatology says this is about a teaspoon, for the face. The doctors who made the guide used it for the whole head, face and neck. | দুই আঙুল: তর্জনী আর মধ্যমা বরাবর সানস্ক্রিনের একটি করে লাইন। আমেরিকান একাডেমি অব ডার্মাটোলজি বলে, এটি প্রায় এক চা-চামচ, মুখের জন্য। যে চিকিৎসকেরা এই হিসাবটি তৈরি করেছিলেন, তাঁরা এটি পুরো মাথা, মুখ আর গলার জন্য ধরেছিলেন। |
|  | A drawing of two fingers, each with a line of sunscreen along its length. | দুটি আঙুলের ছবি, প্রতিটির দৈর্ঘ্য বরাবর সানস্ক্রিনের একটি লাইন। |
| CLINICAL | A generous everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. | রোজকার একটি উদার হিসাব: মুখের জন্য, গলা আর কান সহ, প্রায় ১ চা-চামচ (৫ মিলি)। |
| CLINICAL | Sunscreen helps protect the skin against sunburn, skin cancer and early skin ageing. | সানস্ক্রিন রোদে পোড়া, ত্বকের ক্যানসার আর ত্বক আগেভাগে বুড়িয়ে যাওয়া থেকে ত্বককে রক্ষা করতে সাহায্য করে। |
| CLINICAL | A tinted sunscreen with iron oxide also helps protect against dark spots. | আয়রন অক্সাইডযুক্ত রঙিন (টিন্টেড) সানস্ক্রিন কালো দাগ থেকেও রক্ষা করতে সাহায্য করে। |
| CLINICAL | With less than the tested amount, the protection is much lower than the SPF on the label: if the amount is halved, protection may fall by as much as two-thirds. | পরীক্ষার পরিমাণের চেয়ে কম দিলে সুরক্ষা লেবেলের SPF-এর চেয়ে অনেক কম হয়: পরিমাণ অর্ধেক হলে সুরক্ষা তিন ভাগের দুই ভাগ পর্যন্ত কমে যেতে পারে। |
| CLINICAL | It delays sunburn but does not block all UV. | এটি রোদে পোড়া দেরিতে আনে, তবে সব UV আটকায় না। |
|  | Tips | কিছু পরামর্শ |
| CLINICAL | Outdoors, put it on again about every 2 hours, and after sweating or swimming. | বাইরে থাকলে প্রায় প্রতি ২ ঘণ্টায় এবং ঘাম বা সাঁতারের পরে আবার লাগানো যায়। |
| CLINICAL | On hot days the sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. | গরমের দিনে সূর্যের UV সবচেয়ে বেশি থাকে সৌর দুপুরের দুই ঘণ্টা আগে থেকে দুই ঘণ্টা পর পর্যন্ত: বাংলাদেশে মোটামুটি সকাল ১০টা থেকে দুপুর ২টা। |
|  | Sources: | সূত্র: |
|  | Cost per day | দিনে খরচ |
| CLINICAL | Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the right amount ≈ at least Tk %(per_day)s a day | ৳%(price)s, %(size)s %(unit)s ≈ ঠিক পরিমাণে %(days)s দিন ≈ দিনে অন্তত ৳%(per_day)s |
|  | Seen at Tk %(low)s to %(high)s; the cost per day uses the lowest price. | দাম দেখা গেছে ৳%(low)s থেকে ৳%(high)s; দিনের খরচ সবচেয়ে কম দাম ধরে হিসাব করা। |
| CLINICAL | Once a day on the face and neck, at about %(grams)s g. Putting it on again outdoors uses more. | দিনে একবার মুখ আর গলায়, প্রায় %(grams)s গ্রাম করে। বাইরে আবার লাগালে আরও বেশি লাগে। |
|  | All sunscreens by cost per day | দিনের খরচ অনুযায়ী সব সানস্ক্রিন |
|  | Sunscreens by cost per day | দিনের খরচ অনুযায়ী সানস্ক্রিন |
|  | Sunscreens whose size and price we know, the lowest cost per day first. This is a list, not a suggestion: each product's own page has its notes. | যেসব সানস্ক্রিনের মাপ আর দাম আমরা জানি, দিনে সবচেয়ে কম খরচেরটি আগে। এটি একটি তালিকা, পরামর্শ নয়: প্রতিটি পণ্যের নিজের পাতায় তার নোট আছে। |
|  | Prices as seen at shops when checked; they change. | দাম দোকানে যাচাইয়ের সময় যেমন দেখা গেছে; দাম বদলায়। |
|  | No sunscreen has a known size and price yet. | এখনো কোনো সানস্ক্রিনের মাপ আর দাম জানা নেই। |
|  | at least Tk %(per_day)s a day | দিনে অন্তত ৳%(per_day)s |
|  | Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days | ৳%(price)s, %(size)s %(unit)s ≈ %(days)s দিন |
|  | No ingredient list yet | এখনো উপাদানের তালিকা নেই |
|  | List partly checked | তালিকা আংশিক যাচাই করা |

## Sprint 10: DF-1 camera scan numbers (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. Both lines are in
`app/locale/bn/LC_MESSAGES/django.po` (they replace the earlier consent and camera-privacy lines). Old/new English:
`docs/reports/sprint-10.md` rows 81-82.

| Flag | English | Bangla draft |
|---|---|---|
|  | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. If I use the camera, the numbers it measures (not the photo) are kept so I can see my progress. My answers (including pregnancy and age group), results and camera numbers are also kept without my name, contact details, anything I wrote or the time, to research and improve the app, even if I delete my data or my account; that copy can't be traced back to me, so it stays. I can delete everything personal from my dashboard at any time; answers and camera numbers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। আমি ক্যামেরা ব্যবহার করলে, এটি যে সংখ্যাগুলো মাপে (ছবি নয়) সেগুলো রাখা হবে, যাতে আমি আমার অগ্রগতি দেখতে পারি। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর (গর্ভাবস্থা ও বয়সসীমা-সহ), ফলাফল ও ক্যামেরার সংখ্যা আমার নাম, যোগাযোগের তথ্য, আমার লেখা কিছু বা সময় ছাড়া রাখা হবে, আমি আমার ডেটা বা অ্যাকাউন্ট মুছে দিলেও; সেই কপি থেকে আমাকে খুঁজে বের করা যায় না, তাই সেটি থেকে যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি; লগ-ইন না করে দেওয়া উত্তর ও ক্যামেরার সংখ্যার সাথে আমার যোগসূত্র ৯০ দিন পর মুছে যায়। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। |
|  | Your photo stays on your phone. We only send a few numbers, like how shiny your forehead is, and we don't save the photo. If you tick the agreement at the end, we keep those numbers to show your progress. | আপনার ছবি ফোনেই থাকে। আমরা শুধু কয়েকটি সংখ্যা পাঠাই, যেমন কপাল কতটা তেলতেলে, আর ছবিটি সেভ করি না। শেষে সম্মতিতে টিক দিলে, আপনার অগ্রগতি দেখাতে আমরা সেই সংখ্যাগুলো রাখি। |

## Sprint 10: DF-2 "My skin progress" (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. In `app/locale/bn/LC_MESSAGES/django.po`
(block "DF-2"). "Redness", "Dark circles", "Uneven tone" and "Date" reuse existing lines. Dates use Django's Bangla month
names with Bangla digits. Points for the reviewer: "মাত্রা" for "band"; "স্পষ্ট" / "হালকা" / "দেখা যায়নি" for marked / mild /
not seen (the camera step itself says "clearly / a little / not seen"); the title "অগ্রগতি" should not read as a promise
of improvement.

| Flag | English | Bangla draft |
|---|---|---|
|  | T-zone shine | টি-জোনের তেলতেলে ভাব |
|  | not seen | দেখা যায়নি |
|  | mild | হালকা |
|  | marked | স্পষ্ট |
|  | My skin progress | আমার ত্বকের অগ্রগতি |
|  | What the camera check measured each time you scanned, in plain words. These are camera measurements, not a medical assessment. | প্রতিবার স্ক্যান করার সময় ক্যামেরা চেক যা মেপেছে, সহজ কথায়। এগুলো ক্যামেরার মাপ, চিকিৎসাগত মূল্যায়ন নয়। |
|  | Light and the camera change the numbers. For a fair comparison, scan in the same place and the same light, with the same phone. | আলো আর ক্যামেরা বদলালে সংখ্যাও বদলায়। ঠিকভাবে তুলনা করতে একই জায়গায়, একই আলোয়, একই ফোনে স্ক্যান করুন। |
|  | No camera scans yet. When you use the camera check and tick the agreement at the end, its numbers (not the photo) are kept here, so you can see changes over time. | এখনো কোনো ক্যামেরা স্ক্যান নেই। ক্যামেরা চেক ব্যবহার করে শেষে সম্মতির ঘরে টিক দিলে এর সংখ্যাগুলো (ছবি নয়) এখানে রাখা হয়, যাতে সময়ের সঙ্গে পরিবর্তন দেখতে পান। |
|  | One scan so far. After your next camera scan, you can see how each sign compares. | এখন পর্যন্ত একটি স্ক্যান। পরের ক্যামেরা স্ক্যানের পরে প্রতিটি লক্ষণের তুলনা দেখতে পাবেন। |
|  | We changed how we measure; scan again to compare. | আমরা মাপার পদ্ধতি বদলেছি; তুলনা করতে আবার স্ক্যান করুন। |
|  | Scans from before we changed how we measure are not part of this comparison. | মাপার পদ্ধতি বদলানোর আগের স্ক্যানগুলো এই তুলনায় নেই। |
|  | Do a camera scan | ক্যামেরা স্ক্যান করুন |
|  | Your latest scan, %(date)s | আপনার সর্বশেষ স্ক্যান, %(date)s |
|  | Since your first comparable scan | তুলনা করা যায় এমন প্রথম স্ক্যান থেকে |
|  | Each scan, by sign | প্রতিটি স্ক্যান, লক্ষণ অনুযায়ী |
|  | %(signal)s over %(count)s scans | %(count)sটি স্ক্যানে %(signal)s |
|  | Each point is one scan, from %(first)s to %(last)s. Bottom line: not seen; middle: mild; top: marked. The table below has the same scans. | প্রতিটি বিন্দু একটি স্ক্যান, %(first)s থেকে %(last)s পর্যন্ত। নিচের রেখা: দেখা যায়নি; মাঝের: হালকা; ওপরের: স্পষ্ট। নিচের টেবিলে একই স্ক্যানগুলো আছে। |
|  | Each scan, by date | প্রতিটি স্ক্যান, তারিখ অনুযায়ী |
|  | Scans table | স্ক্যানের টেবিল |
|  | %(signal)s: %(first)s → %(last)s since %(date)s, a lower band. | %(signal)s: %(date)s থেকে %(first)s → %(last)s, আগের চেয়ে নিচের মাত্রা। |
|  | %(signal)s: %(first)s → %(last)s since %(date)s, a higher band. | %(signal)s: %(date)s থেকে %(first)s → %(last)s, আগের চেয়ে ওপরের মাত্রা। |
|  | %(signal)s: %(band)s, the same band as on %(date)s. | %(signal)s: %(band)s, %(date)s-এর মতো একই মাত্রা। |
|  | %(signal)s: %(band)s | %(signal)s: %(band)s |
|  | Back to your dashboard | আপনার ড্যাশবোর্ডে ফিরে যান |
|  | My skin progress (camera scans) | আমার ত্বকের অগ্রগতি (ক্যামেরা স্ক্যান) |

## Sprint 10: DF-4 marketing opt-in (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. In `app/locale/bn/LC_MESSAGES/django.po`
(block "DF-4"). "Save" and "Back to your dashboard" reuse existing lines. Points for the reviewer: "ত্বকের যত্নের টিপস ও অফার"
for "skin tips and offers" (the short form "ত্বকের টিপস ও অফার" elsewhere); the checkbox must read as an invitation, never as
a condition of signing up or booking.

| Flag | English | Bangla draft |
|---|---|---|
|  | Send me skin tips and offers | আমাকে ত্বকের যত্নের টিপস ও অফার পাঠান |
|  | Optional. You can turn this off at any time in your account settings, or with the link in any of these emails. | ঐচ্ছিক। আপনি যেকোনো সময় অ্যাকাউন্ট সেটিংস থেকে, অথবা এই ইমেইলগুলোর যেকোনোটির লিংক দিয়ে এটি বন্ধ করতে পারেন। |
|  | Skin tips and offers are off. We won't email them to you. | ত্বকের টিপস ও অফার বন্ধ করা হয়েছে। আমরা আপনাকে এগুলো ইমেইল করব না। |
|  | Skin tips and offers are on. You can turn them off here at any time. | ত্বকের টিপস ও অফার চালু হয়েছে। আপনি এখানে যেকোনো সময় এগুলো বন্ধ করতে পারেন। |
|  | Nothing changed. Tick the box to get skin tips and offers. | কিছু বদলায়নি। ত্বকের টিপস ও অফার পেতে বাক্সে টিক দিন। |
|  | Account settings | অ্যাকাউন্ট সেটিংস |
|  | ✦ Your account | ✦ আপনার অ্যাকাউন্ট |
|  | Skin tips and offers | ত্বকের টিপস ও অফার |
|  | You don't get skin tips and offers by email. | আপনি ইমেইলে ত্বকের টিপস ও অফার পান না। |
|  | You chose to get skin tips and offers by email on %(date)s. | আপনি %(date)s তারিখে ইমেইলে ত্বকের টিপস ও অফার পেতে বেছে নিয়েছেন। |
|  | You chose to get skin tips and offers by email. | আপনি ইমেইলে ত্বকের টিপস ও অফার পেতে বেছে নিয়েছেন। |
|  | Turn off skin tips and offers | ত্বকের টিপস ও অফার বন্ধ করুন |
|  | Done. You won't get skin tips and offers from Fashion AI by email. If you change your mind, you can turn them on again in your account settings. | হয়ে গেছে। Fashion AI থেকে আপনি আর ইমেইলে ত্বকের টিপস ও অফার পাবেন না। মত বদলালে অ্যাকাউন্ট সেটিংস থেকে আবার চালু করতে পারেন। |
|  | Turn off skin tips and offers from Fashion AI by email? Nothing else about your account changes. | Fashion AI-এর ইমেইলে ত্বকের টিপস ও অফার বন্ধ করবেন? আপনার অ্যাকাউন্টের আর কিছু বদলাবে না। |
|  | Turn them off | বন্ধ করুন |
|  | Deleting your data also turns off skin tips and offers by email. | আপনার ডেটা মুছে ফেললে ইমেইলে ত্বকের টিপস ও অফারও বন্ধ হয়ে যায়। |
|  | Download the emails of people who chose skin tips and offers (CSV) | যাঁরা ত্বকের টিপস ও অফার বেছে নিয়েছেন তাঁদের ইমেইল ডাউনলোড করুন (CSV) |
|  | Every download is logged. | প্রতিটি ডাউনলোড লগ করা হয়। |

## Sprint 10: FA-13 fashion prices (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. In `app/locale/bn/LC_MESSAGES/django.po`
(block "FA-13"). "Search:" reuses the existing line. Points for the reviewer: "যাচাই: ডিসে. ২০২৬" for "checked Dec 2026" (the
month comes from Django's Bangla month names); "প্রায়" for the VAT-exclusive "about"; ৳ and Bangla digits as IC-10.

| Flag | English | Bangla draft |
|---|---|---|
|  | Tk %(low)s to %(high)s | ৳%(low)s থেকে ৳%(high)s |
|  | about Tk %(low)s to %(high)s | প্রায় ৳%(low)s থেকে ৳%(high)s |
|  | checked %(date)s | যাচাই: %(date)s |
|  | approximate, older price | আনুমানিক, পুরোনো দাম |
|  | price not checked yet | দাম এখনো যাচাই করা হয়নি |
|  | source | উৎস |
|  | Shop prices: | দোকানের দাম: |
|  | Shop price | দোকানের দাম |
|  | What a suit costs in Dhaka | ঢাকায় একটি স্যুটের খরচ |
|  | Prices seen in shops and in news reports, for the %(tier)s budget. Shop prices change; older figures are likely higher today. | দোকানে ও সংবাদ প্রতিবেদনে দেখা দাম, %(tier)s বাজেটের জন্য। দোকানের দাম বদলায়; পুরোনো দাম আজ সম্ভবত বেশি। |
|  | "about": the brand adds VAT at checkout. | "প্রায়": ব্র্যান্ড দাম দেওয়ার সময় ভ্যাট যোগ করে। |
|  | Cloth for a 2-piece suit | ২-পিস স্যুটের কাপড় |
|  | Stitching, 2-piece | সেলাই, ২-পিস |
|  | Stitching, 3-piece (with waistcoat) | সেলাই, ৩-পিস (ওয়েস্টকোটসহ) |
|  | Cloth and stitching together | কাপড় ও সেলাই একসাথে |
|  | Ready-made suit, to compare | তুলনার জন্য রেডিমেড স্যুট |

## Sprint 10: IC-9 / IC-10 healthcare review follow-up (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker. In `app/locale/bn/LC_MESSAGES/django.po` (each
replaces the draft of the English line it changes; the pregnancy line and the fourth red-flag question are new, at the end of
the file). The steroid reason in the database (`skin/ingredient_data/safety.py` `_STEROID`, migration skin 0045) uses the same
Bangla for the long-use, eye-pressure and stopping parts. Points for the reviewer: "লাল দানাদার ফুসকুড়ি" for "a red bumpy
rash"; "মেছতা (মেলাজমা)" for melasma; "গড়পড়তা প্রাপ্তবয়স্ক" for "an average adult"; "পরীক্ষার পরিমাণে" for "at the
tested amount"; in the consent box only "সেই কপি আমার সঙ্গে যুক্ত থাকে না" changed ("that copy is not linked to me").

| Flag | English | Bangla draft |
|---|---|---|
|  | Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the eyes, long use can raise eye pressure. | মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার মতো রক্তনালিসহ), আর ব্রণ, গালে বা মুখের চারপাশে লাল দানাদার ফুসকুড়ি, এবং ত্বকে হালকা বা গাঢ় ছোপ হতে পারে। চোখের কাছে অনেক দিন ব্যবহারে চোখের চাপ বাড়তে পারে। |
|  | Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. | অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে; কীভাবে ধীরে ধীরে বন্ধ করবেন, ডাক্তার তা বলে দিতে পারেন। |
|  | Not suggested in pregnancy. If you are pregnant, could become pregnant or are breastfeeding, the doctor who prescribed it can advise. | গর্ভাবস্থায় এটি পরামর্শ দেওয়া হয় না। আপনি গর্ভবতী হলে, গর্ভধারণ করতে পারেন এমন হলে বা বুকের দুধ খাওয়ালে, যে ডাক্তার এটি দিয়েছেন তিনি পরামর্শ দিতে পারেন। |
|  | Vitamin D-like medicine | ভিটামিন ডি-সদৃশ ওষুধ |
|  | Four quick questions about the rash. Your answers are not saved. | ফুসকুড়ি নিয়ে চারটি ছোট প্রশ্ন। আপনার উত্তর সংরক্ষণ করা হয় না। |
|  | Is it on the face or near the eyes, or on a baby or young child? | এটি কি মুখে বা চোখের কাছে, নাকি কোনো শিশু বা ছোট বাচ্চার গায়ে? |
|  | None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If the rash spreads, changes, or hasn't settled within a week or two, a doctor can check it. | এই চারটি লক্ষণের কোনোটিই পাওয়া যায়নি। এতে বোঝা যায় না ফুসকুড়িটি কী, বা এই ক্রিম এতে মানাবে কি না। ফুসকুড়ি ছড়িয়ে পড়লে, বদলে গেলে বা এক-দুই সপ্তাহের মধ্যে না কমলে ডাক্তার দেখে বলতে পারেন। |
|  | Answer all four questions to see what it means. | এর মানে দেখতে চারটি প্রশ্নেরই উত্তর দিন। |
|  | Answer all four questions with true or false. | চারটি প্রশ্নেরই উত্তর true বা false দিয়ে দিন। |
|  | For the face and neck, about %(grams)s g each time. That is the amount the SPF is tested with (2 mg on each square centimetre of skin) over an average adult's face and neck (about %(area)s square centimetres). | মুখ আর গলার জন্য প্রতিবার প্রায় %(grams)s গ্রাম। SPF যে পরিমাণে পরীক্ষা করা হয় (ত্বকের প্রতি বর্গসেন্টিমিটারে ২ মিলিগ্রাম), একজন গড়পড়তা প্রাপ্তবয়স্কের মুখ আর গলায় (প্রায় %(area)s বর্গসেন্টিমিটার) সেটাই এই পরিমাণ। |
|  | Cancer Council Australia's everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. | ক্যানসার কাউন্সিল অস্ট্রেলিয়ার রোজকার হিসাব: মুখের জন্য, গলা আর কান সহ, প্রায় ১ চা-চামচ (৫ মিলি)। |
|  | Two finger-lengths: a line of sunscreen along the index and middle fingers. The American Academy of Dermatology suggests at least 1 teaspoon for the face, about this amount. The doctors who first described the guide used it for the head, face and neck together. | দুই আঙুল: তর্জনী আর মধ্যমা বরাবর সানস্ক্রিনের একটি করে লাইন। আমেরিকান একাডেমি অব ডার্মাটোলজি মুখের জন্য অন্তত ১ চা-চামচ দিতে বলে, মোটামুটি এই পরিমাণ। যে চিকিৎসকেরা প্রথম এই হিসাবটি দিয়েছিলেন, তাঁরা এটি মাথা, মুখ আর গলা মিলিয়ে ধরেছিলেন। |
|  | A tinted sunscreen with iron oxides also blocks some visible light, which can help keep dark patches such as melasma from darkening. | আয়রন অক্সাইডযুক্ত রঙিন (টিন্টেড) সানস্ক্রিন কিছু দৃশ্যমান আলোও আটকায়, যা মেছতার (মেলাজমা) মতো কালচে ছোপ আরও গাঢ় হওয়া ঠেকাতে সাহায্য করতে পারে। |
|  | The sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. | সূর্যের UV সবচেয়ে বেশি থাকে সৌর দুপুরের দুই ঘণ্টা আগে থেকে দুই ঘণ্টা পর পর্যন্ত: বাংলাদেশে মোটামুটি সকাল ১০টা থেকে দুপুর ২টা। |
|  | Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the tested amount ≈ at least Tk %(per_day)s a day | ৳%(price)s, %(size)s %(unit)s ≈ পরীক্ষার পরিমাণে %(days)s দিন ≈ দিনে অন্তত ৳%(per_day)s |
|  | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. If I use the camera, the numbers it measures (not the photo) are kept so I can see my progress. My answers (including pregnancy and age group), results and camera numbers are also kept without my name, contact details, anything I wrote or the time, to research and improve the app, even if I delete my data or my account; that copy is not linked to me, so it stays. I can delete everything personal from my dashboard at any time; answers and camera numbers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. | আমি রাজি যে Fashion AI আমার উত্তর, ত্বক বা স্বাস্থ্য নিয়ে আমি যা লিখেছি তা-সহ, ব্যবহার করে আমাকে স্কিনকেয়ার রুটিন সাজেস্ট করবে। আমি ক্যামেরা ব্যবহার করলে, এটি যে সংখ্যাগুলো মাপে (ছবি নয়) সেগুলো রাখা হবে, যাতে আমি আমার অগ্রগতি দেখতে পারি। অ্যাপ নিয়ে গবেষণা ও উন্নতির জন্য আমার উত্তর (গর্ভাবস্থা ও বয়সসীমা-সহ), ফলাফল ও ক্যামেরার সংখ্যা আমার নাম, যোগাযোগের তথ্য, আমার লেখা কিছু বা সময় ছাড়া রাখা হবে, আমি আমার ডেটা বা অ্যাকাউন্ট মুছে দিলেও; সেই কপি আমার সঙ্গে যুক্ত থাকে না, তাই সেটি থেকে যায়। আমি যেকোনো সময় ড্যাশবোর্ড থেকে আমার সব ব্যক্তিগত তথ্য মুছে দিতে পারি; লগ-ইন না করে দেওয়া উত্তর ও ক্যামেরার সংখ্যার সাথে আমার যোগসূত্র ৯০ দিন পর মুছে যায়। আমি ডাক্তার বুক করলে তিনি আমার সংযুক্ত ফলাফল দেখবেন এবং আমার রুটিন বদলাতে পারবেন। |

## Sprint 11: OD-1 (12 Dec 2026)

**PROVISIONAL drafts** written by Claude, not yet checked by a native speaker (`app/locale/bn/LC_MESSAGES/django.po`). In both
dashboard texts only the "not linked" part changed, using the DF-1 wording ("আমার সঙ্গে যুক্ত থাকে না").

| Flag | English | Bangla draft |
|---|---|---|
|  | Not suggested | পরামর্শ দেওয়া হয় না |
|  | older research estimate: ৳%(low)s to ৳%(high)s | পুরোনো গবেষণার আনুমানিক দাম: ৳%(low)s থেকে ৳%(high)s |
|  | (dashboard consent box) … that copy is not linked to me, so it stays. … | … সেই কপি আমার সঙ্গে যুক্ত থাকে না, তাই সেটি থেকে যায়। … |
|  | (Your Data card) … it isn't linked to you, so it can't be found and removed later. … | … সেটি আপনার সঙ্গে যুক্ত নয়, তাই পরে খুঁজে মোছা যায় না। … |

## Sprint 11: IC-12 personal-care batch 2 (12 Dec 2026)

**PROVISIONAL drafts** (Claude; not yet checked by a native speaker). The category names are seed data (`skin/ingredient_data/categories.py`, migration 0047), the medicated note is in `django.po`, the talc note is the rule's `reason_bn`.

| Flag | English | Bangla draft |
|---|---|---|
|  | The listing sells this as medicated (%(claim)s). Medicines follow different rules from cosmetics; the pack, or a doctor if one prescribed it, gives the directions. (Healthcare review, Sprint 11.) | দোকানের তালিকায় এটি ওষুধযুক্ত হিসেবে বিক্রি হয় (%(claim)s)। ওষুধের নিয়ম প্রসাধনীর নিয়ম থেকে আলাদা; প্যাকেট, বা কোনো ডাক্তার দিয়ে থাকলে তিনি, ব্যবহারের নির্দেশনা দেন। |
|  | In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'. | ইউরোপে, তিন বছরের কম বয়সী শিশুদের ট্যালক পাউডারের গায়ে লেখা থাকে: 'পাউডার শিশুর নাক ও মুখ থেকে দূরে রাখুন'। |
|  | Shampoo / Conditioner / Body wash / Hand wash / Deodorant / Powder | শ্যাম্পু / কন্ডিশনার / বডি ওয়াশ / হ্যান্ড ওয়াশ / ডিওডোরেন্ট / পাউডার |
|  | Baby powder / Baby wash and shampoo / Nappy cream / Shaving | শিশুর পাউডার / শিশুর ওয়াশ ও শ্যাম্পু / ন্যাপি ক্রিম / শেভিং |

The claim inside the medicated note stays as the listing prints it (usually English, e.g. "anti-dandruff").

## Sprint 11: IC-11 both sides (12 Dec 2026)

**PROVISIONAL drafts** (Claude; not yet checked by a native speaker). The 25 actives' Bangla texts (`may_do_bn`, `to_know_bn`, `pregnancy_bn`) are seed data in `app/skin/ingredient_data/both_sides_a.py` and `both_sides_b.py` (frozen for migration 0048); please read them there, next to the English. One new label is in `django.po`:

| English | Bangla draft |
|---|---|
| What it may do, and what to know | এটি যা করতে পারে, আর যা জেনে রাখা ভালো |

## Sprint 11: healthcare review texts (12 Dec 2026)

**PROVISIONAL drafts.** Seed data (`safety.py`, `both_sides_a.py`), migration 0050.

| English | Bangla draft |
|---|---|
| An anti-dandruff ingredient: the EU classes it as a substance that may harm an unborn baby, based on animal studies. | খুশকি-রোধী একটি উপাদান: প্রাণীর ওপর গবেষণার ভিত্তিতে ইউরোপ একে গর্ভের শিশুর ক্ষতি করতে পারে এমন উপাদান হিসেবে ধরে। |
| A tranexamic acid serum may help fade melasma patches, but the evidence is mixed: a 2024 meta-analysis found the serum no better than usual care at 8 and 12 weeks. Tablets did better; they are a medicine taken on a doctor's advice. | ট্রানেক্সামিক অ্যাসিড (tranexamic acid) সিরাম মেছতার ছোপ হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ মিশ্র: ২০২৪ সালের একটি বিশ্লেষণে সিরামটি ৮ ও ১২ সপ্তাহে সাধারণ চিকিৎসার চেয়ে ভালো ছিল না। ট্যাবলেট ভালো ছিল; সেটি ডাক্তারের পরামর্শে খাওয়ার ওষুধ। |

## Sprint 12: IC-13 new ingredient entries (12 Dec 2026)

**PROVISIONAL drafts** (Claude; not yet checked by a native speaker). Seed data: the short description in `app/skin/ingredient_data/inci_1.py` (`what_it_does_bn`), the both-sides texts in `both_sides_a.py` (arbutin) and `both_sides_b.py` (drafted in Sprint 11, shown from Sprint 12); migration 0051. Rows marked CLINICAL also go to the clinician.

| Flag | Key | Field | English | Bangla draft |
|---|---|---|---|---|
|  | retinal | description | A form of vitamin A that the skin turns into retinoic acid. Used for fine lines and uneven texture; it can cause dryness and peeling at first. | ভিটামিন এ-এর একটি রূপ, যা ত্বক রেটিনোয়িক অ্যাসিডে বদলে নেয়। সূক্ষ্ম রেখা ও অসমান গঠনের জন্য ব্যবহার হয়; শুরুতে ত্বক শুষ্ক হতে ও চামড়া উঠতে পারে। |
| CLINICAL | retinal | may do | Retinal (retinaldehyde) is a vitamin A form that the skin turns into retinoic acid. A review ranks it among the stronger cosmetic retinoids for skin renewal and photoageing, but the trials behind it are small and few. | রেটিনাল (retinaldehyde) ভিটামিন এ-এর একটি রূপ, যা ত্বক রেটিনোয়িক অ্যাসিডে বদলে নেয়। একটি পর্যালোচনায় একে প্রসাধনীর শক্তিশালী রেটিনয়েডগুলোর একটি বলা হয়েছে, তবে এর পক্ষে গবেষণা ছোট ও কম। |
| CLINICAL | retinal | to know | In studies it caused less irritation than prescription tretinoin, but some people still get redness, scaling and peeling. Like other retinoids, it may make skin more sun-sensitive. | গবেষণায় এটি প্রেসক্রিপশনের ট্রেটিনয়িনের চেয়ে কম জ্বালা করেছে, তবু কারও ত্বক লাল হয়, খসখসে হয় ও চামড়া ওঠে। অন্য রেটিনয়েডের মতো এটি ত্বককে রোদে বেশি সংবেদনশীল করতে পারে। |
| CLINICAL | retinal | pregnancy | Retinal is a vitamin A form. Retinoids as a group can affect an unborn baby (DermNet NZ), so a doctor or pharmacist can advise if you are pregnant, trying for a baby or breastfeeding. | রেটিনাল ভিটামিন এ-এর একটি রূপ। রেটিনয়েড গর্ভের শিশুর ওপর প্রভাব ফেলতে পারে (DermNet NZ), তাই গর্ভাবস্থায়, গর্ভধারণের চেষ্টায় বা বুকের দুধ খাওয়ানোর সময় ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন। |
|  | adapalene | description | A retinoid medicine for acne (0.1% is sold over the counter). It can cause dryness and irritation at first. | ব্রণের একটি রেটিনয়েড ওষুধ (০.১% প্রেসক্রিপশন ছাড়া বিক্রি হয়)। শুরুতে ত্বক শুষ্ক হতে ও জ্বালা করতে পারে। |
| CLINICAL | adapalene | may do | A retinoid medicine for acne: it may clear blackheads, whiteheads and spots. It works slowly; DermNet NZ says retinoids for acne may take 12 weeks or longer to show improvement. | ব্রণের একটি রেটিনয়েড ওষুধ: এটি ব্ল্যাকহেড, হোয়াইটহেড ও ব্রণ কমাতে পারে। এটি ধীরে কাজ করে; DermNet NZ-এর মতে ব্রণে রেটিনয়েডের ফল দেখতে ১২ সপ্তাহ বা তার বেশি লাগতে পারে। |
| CLINICAL | adapalene | to know | Common: dry skin, irritation, burning and redness; some people sunburn more easily. Among retinoids it is one of the least irritating. If a doctor prescribed it, use it the way they advised. | সাধারণ পার্শ্বপ্রতিক্রিয়া: শুষ্ক ত্বক, জ্বালা, জ্বলুনি ও লালচে ভাব; কারও সহজে রোদে পোড়া হয়। রেটিনয়েডের মধ্যে এটি তুলনায় কম জ্বালা করে। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন। |
| CLINICAL | adapalene | pregnancy | The UK leaflet for adapalene 0.1% gel says it is not for use in pregnancy or when planning one. It says it can be used while breastfeeding, kept off the chest. A doctor or pharmacist can advise. | অ্যাডাপালিন (adapalene) ০.১% জেলের যুক্তরাজ্যের লিফলেট বলে, গর্ভাবস্থায় বা গর্ভধারণের পরিকল্পনায় এটি ব্যবহারের জন্য নয়। বুকের দুধ খাওয়ানোর সময় বুকে না লাগিয়ে ব্যবহার করা যায়। ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন। |
|  | arbutin | description | Also called beta-arbutin. Often used to fade dark spots and uneven tone; its EU limit differs from alpha-arbutin's. | একে বিটা-আরবুটিনও বলে। কালো দাগ ও অসমান রং হালকা করতে প্রায়ই ব্যবহার হয়; ইউরোপে এর সীমা আলফা-আরবুটিনের চেয়ে আলাদা। |
| CLINICAL | arbutin | may do | Arbutin (beta-arbutin) may help fade dark spots and uneven tone, but the evidence is modest: a 2023 melasma review gave arbutin cream a low (D) grade. In one study, a 1% gel was used twice a day for 6 months. | আরবুটিন (beta-arbutin) কালো দাগ ও অসমান রং হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ সীমিত: ২০২৩ সালের একটি মেছতা-বিষয়ক পর্যালোচনায় আরবুটিন ক্রিম নিম্ন (D) মান পেয়েছে। একটি গবেষণায় ১% জেল দিনে দুবার ৬ মাস ব্যবহার করা হয়েছিল। |
| CLINICAL | arbutin | to know | EU experts judged arbutin acceptable up to 7% in face creams. Like alpha-arbutin, it can release small amounts of hydroquinone, so makers are asked to keep hydroquinone to the lowest possible traces. | ইউরোপের বিশেষজ্ঞরা মুখের ক্রিমে ৭% পর্যন্ত আরবুটিন গ্রহণযোগ্য মনে করেন। আলফা-আরবুটিনের মতো এ থেকেও সামান্য হাইড্রোকুইনোন তৈরি হতে পারে, তাই প্রস্তুতকারকদের তা যতটা সম্ভব কম রাখতে বলা হয়। |
|  | ketoconazole | description | An antifungal medicine, used in some dandruff shampoos. | একটি ছত্রাকরোধী ওষুধ, কিছু খুশকির শ্যাম্পুতে থাকে। |
| CLINICAL | ketoconazole | may do | An antifungal medicine for dandruff and seborrhoeic dermatitis. For dandruff, the NHS describes a shampoo every 3 to 4 days for 2 to 4 weeks, then every 1 to 2 weeks to help keep it from coming back. | খুশকি ও সেবোরিক ডার্মাটাইটিসের একটি ছত্রাকরোধী ওষুধ। খুশকির জন্য NHS বলে, ২ থেকে ৪ সপ্তাহ প্রতি ৩-৪ দিনে একবার শ্যাম্পু, তারপর ফিরে আসা ঠেকাতে প্রতি ১-২ সপ্তাহে একবার। |
| CLINICAL | ketoconazole | to know | Some people get an itchy, sore, red or burning scalp, watering eyes, hair loss or a change in hair texture. Serious reactions are rare. If a doctor prescribed it, use it the way they advised. | কারও মাথার ত্বকে চুলকানি, ব্যথা, লালচে ভাব বা জ্বলুনি হয়, চোখ দিয়ে পানি পড়ে, চুল পড়ে বা চুলের ধরন বদলায়। গুরুতর প্রতিক্রিয়া বিরল। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন। |
| CLINICAL | ketoconazole | pregnancy | The NHS says ketoconazole shampoo can usually be used in pregnancy and while breastfeeding, after checking with a doctor or pharmacist. | NHS-এর মতে ডাক্তার বা ফার্মাসিস্টের সাথে কথা বলে কিটোকোনাজোল (ketoconazole) শ্যাম্পু সাধারণত গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় ব্যবহার করা যায়। |
|  | permethrin | description | A medicine for scabies, in creams and some soaps. | স্ক্যাবিস বা খোসপাঁচড়ার একটি ওষুধ, ক্রিম ও কিছু সাবানে থাকে। |
| CLINICAL | permethrin | may do | A medicine for scabies. The treatment is usually repeated after about a week. Itching can carry on for up to 4 weeks after treatment; this alone does not mean the treatment failed. | স্ক্যাবিস বা খোসপাঁচড়ার একটি ওষুধ। সাধারণত প্রায় এক সপ্তাহ পরে আবার লাগাতে হয়। চিকিৎসার পরে ৪ সপ্তাহ পর্যন্ত চুলকানি থাকতে পারে; শুধু এর মানে এই নয় যে চিকিৎসা কাজ করেনি। |
| CLINICAL | permethrin | to know | Soon after putting it on, some people feel mild burning, stinging or tingling that passes. Everyone in the home is usually treated at the same time. If a doctor prescribed it, use it the way they advised. | লাগানোর পরপর কারও হালকা জ্বলুনি, জ্বালা বা ঝিনঝিন লাগে, যা চলে যায়। সাধারণত বাড়ির সবার একসাথে চিকিৎসা হয়। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন। |
| CLINICAL | permethrin | pregnancy | UK pregnancy guidance (UKTIS) calls permethrin the usual first choice for scabies in pregnancy, and DermNet NZ says it is considered acceptable while breastfeeding too. A doctor or pharmacist can advise. | যুক্তরাজ্যের গর্ভাবস্থার নির্দেশিকা (UKTIS) গর্ভাবস্থায় স্ক্যাবিসে পারমেথ্রিনকে (permethrin) সাধারণত প্রথম পছন্দ বলে, আর DermNet NZ-এর মতে বুকের দুধ খাওয়ানোর সময়ও এটি গ্রহণযোগ্য। ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন। |
|  | coal_tar | description | A long-used treatment for scaly, itchy skin and dandruff, in some medicated shampoos and creams. | খসখসে, চুলকানো ত্বক ও খুশকির পুরোনো চিকিৎসা, কিছু ওষুধযুক্ত শ্যাম্পু ও ক্রিমে থাকে। |
| CLINICAL | coal_tar | may do | A long-used treatment for scaly, itchy skin such as psoriasis and eczema, and an active in some dandruff shampoos. It may ease scaling, itching and inflammation. | সোরিয়াসিস ও একজিমার মতো খসখসে, চুলকানো ত্বকের পুরোনো চিকিৎসা, আর কিছু খুশকির শ্যাম্পুর উপাদান। এটি খসখসে ভাব, চুলকানি ও প্রদাহ কমাতে পারে। |
| CLINICAL | coal_tar | to know | It smells and can stain skin and clothes. It can make skin and scalp more sun-sensitive, and tar shampoos can discolour light, bleached or tinted hair. Some get stinging at first. If a doctor prescribed it, use it as they advised. | এর গন্ধ আছে, ত্বক ও কাপড়ে দাগ ফেলতে পারে। ত্বক ও মাথার ত্বক রোদে বেশি সংবেদনশীল হতে পারে, আর টার শ্যাম্পু হালকা, ব্লিচ বা রং করা চুলের রং বদলাতে পারে। শুরুতে জ্বালা হতে পারে। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন। |

## Sprint 12: OD-2 a medicine brand pasted alone (12 Dec 2026)

**PROVISIONAL drafts** (Claude; not yet checked by a native speaker), in `app/locale/bn/LC_MESSAGES/django.po`. The brand and the generic names stay as printed (English).

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | This looks like a medicine name. %(brand)s contains %(generics)s. | এটি একটি ওষুধের নাম বলে মনে হচ্ছে। %(brand)s-এ আছে %(generics)s। |
| CLINICAL | This looks like a medicine name: %(brand)s. It is a prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. | এটি একটি ওষুধের নাম বলে মনে হচ্ছে: %(brand)s। বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন। |
|  | A medicine name: what it contains is in the note above. | একটি ওষুধের নাম: এতে কী আছে, তা ওপরের নোটে আছে। |

## Sprint 12: OD-3 BSTI-named mercury products (12 Dec 2026)

No new text. A product a BSTI notice names for mercury now shows the existing label "Not suggested" (Bangla in the Sprint 11 OD-1 section); the notice's own reason text (`reason_bn`) is unchanged.

## Sprint 12: OD-3 follow-up, the 2022 BSTI reason per product (13 Dec 2026)

**PROVISIONAL draft** (Claude; not yet checked by a native speaker), in `app/skin/ingredient_data/safety.py` (`_BSTI_2022`) and migration `skin 0053`. The 13 July 2022 notice names hydroquinone for two of its 17 products only, so the other fifteen now name mercury only. The two (Aneeza Gold Whitening Cream, Gold Whitening Cream) keep the reviewed text "…পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় এর নাম প্রকাশ করেছে।" (Sprint 10 section above). The wording follows the 4 August 2026 notice's "…সীমার বেশি পারদ পাওয়ায়…", with "আইনি" for "legal" as in the no-list whitening note (healthcare review).

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | Named by BSTI on 13 July 2022 for mercury above the legal limit. | বিএসটিআই ১৩ জুলাই ২০২২ তারিখে আইনি সীমার বেশি পারদ পাওয়ায় এর নাম প্রকাশ করেছে। |

**No new text, a display change (R-104, owner 13 Dec 2026):** in Bangla, a safety term with a Bangla name is now shown by it in the checker's sentences, so "mercury: গর্ভাবস্থা বা…" reads "পারদ: গর্ভাবস্থা বা…" and "এতে mercury আছে…" reads "এতে পারদ আছে…". Only mercury has a Bangla name (`SafetySubstance.term_bn`). **R-105:** a pasted BSTI product name now also shows mercury's existing reason ("নিয়মিত ব্যবহারে পারদ ত্বক দিয়ে শরীরে ঢোকে…"), already reviewed in the Sprint 10 section.

**For the Bangla reviewer (healthcare review of R-104, 13 Dec 2026; not changed in code):**
- **R-106 (open, existed before):** the mercury finding reads "এতে পারদ আছে, যা 2020 সাল থেকে ইউরোপীয় ইউনিয়নে, আর মিনামাটা কনভেনশন অনুযায়ী ১ পিপিএম-এর বেশি-এ প্রসাধনীতে অনুমোদিত নয়।" It dates the EU ban from 2020, "বেশি-এ" is ungrammatical, and the digits are mixed. Reviewer's draft for a sentence of its own: "এতে পারদ আছে, যা ইউরোপীয় ইউনিয়নে প্রসাধনীতে অনুমোদিত নয়, আর মিনামাটা কনভেনশন অনুযায়ী ২০২০ সাল থেকে ১ পিপিএম-এর বেশি অনুমোদিত নয়।"
- Other mercury names have no Bangla name yet and still show in Latin script ("ammoniated mercury", mercuric/mercurous chloride, mercuric iodide/oxide, calomel, hydrargyri/hydrargyrum, "parod").
- "এই অ্যাপ এটি পরামর্শ দেয় না" may read better as "… এটি ব্যবহারের পরামর্শ দেয় না" (pregnancy note and reason).
- The BSTI line repeats itself in both languages ("BSTI named this product on 2022-07-13: Named by BSTI on 13 July 2022 …"), with Latin "BSTI" and an ISO date in the Bangla.

## Sprint 12: SEC-1, the consent version check in the API (13 Dec 2026)

No consent text changed (no new consent version). One new API message, shown when a client sends no consent version or an old one:

| Kind | English | Bangla draft (PROVISIONAL) |
|---|---|---|
| API | Send the version of the consent text you showed; it must be the current one (current_consent_version). | আপনি সম্মতির যে লেখাটি দেখিয়েছেন তার সংস্করণ পাঠান; সেটি বর্তমান সংস্করণ হতে হবে (current_consent_version)। |

## Sprint 12: F1, My Shelf and the web consent version (13 Dec 2026)

**PROVISIONAL drafts** (Claude; not yet checked by a native speaker) in `app/locale/bn/LC_MESSAGES/django.po`. The consent text and the clash rules come first; the clash rules' own titles and texts (`title_bn`, `text_bn` in `app/skin/ingredient_data/clash_rules.py`, migration `skin 0054`) are drafts too and are listed in the healthcare review.

**CONSENT (new text, its own version `SHELF_CONSENT_VERSION` 2026-12-6s).** Bump the version if the reviewer changes the English; a Bangla-only change does not need a new version.

| Flag | English | Bangla draft |
|---|---|---|
| CONSENT | I agree that Fashion AI may keep what I add to My Shelf: the products I own and the dates I opened them, the products I say I reacted to, my avoid list and my patch tests. These can be health details. They are used only to check my shelf and show my notes. They are never shared unless I turn on sharing, which shows only product names, the order and the clash notes. No copy is kept without my name: deleting them here or with “Delete my data” removes them for good. | আমি রাজি যে Fashion AI আমার শেলফে আমি যা যোগ করি তা রাখতে পারবে: আমার পণ্যগুলো ও সেগুলো খোলার তারিখ, যে পণ্যে আমার প্রতিক্রিয়া হয়েছে বলে জানাই, আমার এড়িয়ে চলার তালিকা এবং আমার প্যাচ টেস্ট। এগুলো স্বাস্থ্য-সংক্রান্ত তথ্য হতে পারে। এগুলো শুধু আমার শেলফ যাচাই করতে ও আমার নোট দেখাতে ব্যবহার হয়। আমি শেয়ারিং চালু না করলে এগুলো কখনো শেয়ার হয় না, আর শেয়ারিং শুধু পণ্যের নাম, ক্রম ও সংঘাত-নোট দেখায়। আমার নাম ছাড়া কোনো কপি রাখা হয় না: এখানে বা “আমার তথ্য মুছুন” দিয়ে মুছলে এগুলো চিরতরে মুছে যায়। |
| CONSENT | The consent text has changed since this page was opened. Please read it again and tick the box. (SEC-1 LOW-1, the questionnaire and dashboard boxes) | এই পেজটি খোলার পর সম্মতির লেখাটি বদলেছে। অনুগ্রহ করে আবার পড়ে বক্সে টিক দিন। |
| CONSENT | The My Shelf text has changed since this page was opened. Please read it again. | এই পেজটি খোলার পর আমার শেলফের লেখাটি বদলেছে। অনুগ্রহ করে আবার পড়ুন। |
| DATA | Delete everything personal: … your bookings, doctor notes and photos, and everything on My Shelf. … (dashboard delete card; only "and everything on My Shelf" is new) | … বুকিং, ডাক্তারের নোট ও ছবি, এবং আমার শেলফের সবকিছু। … |
| SAFETY | Provisional: our dermatologist has not checked this rule yet. | অস্থায়ী: আমাদের চর্মরোগ বিশেষজ্ঞ এখনো এই নিয়মটি যাচাই করেননি। |
| N-15 | If you want fewer actives: %(names)s is in %(count)s of these notes. | আপনি যদি কম অ্যাক্টিভ ব্যবহার করতে চান: %(names)s এই নোটগুলোর %(count)sটিতে আছে। |
| SHARE | A private link shows only product names, the order and the clash notes: never your skin answers, pregnancy, dates or reactions. Anyone with the link can see it, so share it only with people you choose. | একটি ব্যক্তিগত লিংক শুধু পণ্যের নাম, ক্রম ও সংঘাত-নোট দেখায়: কখনো আপনার ত্বকের উত্তর, গর্ভাবস্থা, তারিখ বা প্রতিক্রিয়া নয়। লিংকটি যার কাছে থাকবে সে-ই এটি দেখতে পারবে, তাই শুধু আপনার বেছে নেওয়া মানুষদের সাথে শেয়ার করুন। |

The other 66 strings (page titles, buttons, the step and routine names, messages) are plain interface text; see the file. Words to check: "সংঘাত" for "clash" (a softer "মিল নেই" may read better), "শেলফ" for "shelf" (kept in English sound, as "My Shelf" is a feature name), "ছাপ (ফিঙ্গারপ্রিন্ট)" for the link's fingerprint, "অ্যাক্টিভ" for "actives".

### F1 + F2 healthcare review changes (13 Dec 2026)

Replaced on the reviewer's advice: সংঘাত (clash; reads as conflict) is now "একসাথে ব্যবহারের সতর্কতা"; অস্থায়ী (temporary)
for "Provisional" is now "প্রাথমিক (খসড়া)"; in the benzoyl peroxide rule স্থির (motionless) is now স্থিতিশীল (stable); the
patch-test place is "বাহুর ভেতরের দিকে (কবজি ও কনুইয়ের মাঝে)" (হাত can mean the hand). Ten new PROVISIONAL drafts: the new
consent text (version 2026-12-13s, check first), the "could not check" line, the safety and patch-test lines, the order notes,
the fewer-actives line with the doctor sentence, and the card footer. The retinoid + acid and AAD rule texts in Bangla changed
with the English (migration 0055).

### F2: reactions, my avoid list, the patch-test tracker

25 more PROVISIONAL drafts (same file). The ones to check first:

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | How to patch-test: put a little of the product on a small spot on the underside of your arm or the bend of your elbow, twice a day, for 7 to 10 days. If your skin reacts, wash it off and don't use the product again. (AAD, "How to test skin care products") | কীভাবে প্যাচ টেস্ট করবেন: পণ্যটির অল্প একটু হাতের নিচের দিকে বা কনুইয়ের ভাঁজে ছোট একটি জায়গায় দিনে দুবার, ৭ থেকে ১০ দিন লাগান। ত্বকে প্রতিক্রিয়া হলে ধুয়ে ফেলুন এবং পণ্যটি আর ব্যবহার করবেন না। |
| CLINICAL | This may or may not be the cause; a dermatologist can patch-test to find out. | এটিই কারণ হতেও পারে, না-ও হতে পারে; একজন চর্মরোগ বিশেষজ্ঞ প্যাচ টেস্ট করে তা বের করতে পারেন। |
| CHECKER | On your avoid list: %(names)s (shown as "Use with care") | আপনার এড়িয়ে চলার তালিকায় আছে: %(names)s |
| UI | Patch test: Day %(day)s of %(days)s | প্যাচ টেস্ট: %(days)s দিনের %(day)s নম্বর দিন |

Words to check: "এড়িয়ে চলার তালিকা" for "avoid list"; "প্রতিক্রিয়া" for a skin reaction; "হাতের নিচের দিকে" for "the underside of your arm".

Found in passing (not changed): `templates/fashion/planner.html` line 49 (FA-13) has escaped quotes inside `{% translate %}`, so `makemessages` also extracts a stray msgid "\\". The real string is translated; the stray one is left out of the file.


## Sprint 13 (13 Dec 2026): BIZ-1, SC-1, SC-2, SC-3

47 PROVISIONAL drafts, appended to `app/locale/bn/LC_MESSAGES/django.po` (not re-sorted). Check the CLINICAL and PRIVACY rows first.

| Flag | English | Bangla draft |
|---|---|---|
| CLINICAL | During pregnancy we only suggest products our team has also checked for pregnancy. | গর্ভাবস্থায় আমরা শুধু সেই পণ্যগুলোই প্রস্তাব করি, যেগুলো আমাদের দল গর্ভাবস্থার জন্যও যাচাই করেছে। |
| CLINICAL | %(product)s on your shelf also has a strong active. The notes on My Shelf show how the two fit together. | আপনার শেলফের %(product)s-এও একটি শক্তিশালী অ্যাক্টিভ আছে। দুটি কীভাবে একসাথে মানায়, তা মাই শেলফের নোটে দেখা যাবে। |
| CLINICAL | Checked for a baby: the children's rules apply here, not your own skin answers. | শিশুর জন্য যাচাই করা হয়েছে: এখানে শিশুদের নিয়ম প্রযোজ্য, আপনার নিজের ত্বকের উত্তর নয়। |
| CLINICAL | This looks like a baby product. The children's rules are off because “me” is chosen. | এটি শিশুর পণ্য বলে মনে হচ্ছে। “আমি” বেছে নেওয়ায় শিশুদের নিয়ম বন্ধ আছে। |
| PRIVACY | The photo never leaves your phone: the text is read here, in your browser, and only the text you check is sent to us. | ছবিটি কখনো আপনার ফোন থেকে বের হয় না: লেখাটি এখানেই, আপনার ব্রাউজারে পড়া হয়, এবং শুধু আপনি যে লেখাটি যাচাই করেন সেটিই আমাদের কাছে পাঠানো হয়। |
| PRIVACY | Photos are never sent to us. Only the text read from the label is checked. | ছবি কখনো আমাদের কাছে পাঠানো হয় না। শুধু লেবেল থেকে পড়া লেখাটি যাচাই করা হয়। |
| BIZ-1 | Products that pass every check | যে পণ্যগুলো সব যাচাইয়ে উত্তীর্ণ |
| BIZ-1 | From our checked list, only products that pass every check: a full ingredient list we could read, the key ingredient high in it, the right kind of product, nothing marked Caution, and a Good fit for you. Best fit first, then the lower price. Never ordered by commission. | আমাদের যাচাই করা তালিকা থেকে শুধু সেই পণ্যগুলো, যেগুলো সব যাচাইয়ে উত্তীর্ণ: আমরা পড়তে পেরেছি এমন পূর্ণ উপাদান-তালিকা, মূল উপাদানটি তালিকার ওপরের দিকে, সঠিক ধরনের পণ্য, কিছুই "সতর্কতা" চিহ্নিত নয়, এবং আপনার জন্য "ভালো মিল"। সবচেয়ে ভালো মিলটি আগে, তারপর কম দাম। কখনো কমিশন অনুযায়ী সাজানো নয়। |
| BIZ-1 | We may earn a commission if you buy through these links. It never changes which products we show or their order. | এই লিংকগুলো দিয়ে কিনলে আমরা কমিশন পেতে পারি। আমরা কোন পণ্য দেখাই বা কোন ক্রমে দেখাই, তা এতে কখনো বদলায় না। |
| BIZ-1 | This list was copied from a shop's page; packs can differ, so the label on your pack is the one that counts. | এই তালিকাটি একটি দোকানের পেজ থেকে নেওয়া; প্যাক ভিন্ন হতে পারে, তাই আপনার প্যাকের লেবেলটিই আসল। |
| BIZ-1 | No product in our list passes every check for this yet. | এর জন্য আমাদের তালিকার কোনো পণ্য এখনো সব যাচাইয়ে উত্তীর্ণ হয়নি। |
| BIZ-1 | For your goal: %(goal)s | আপনার লক্ষ্যের জন্য: %(goal)s |
| BIZ-1 | View at the shop | দোকানে দেখুন |
| STAFF | Shop clicks | দোকানে ক্লিক |
| STAFF | Clicks through to a shop from a product we suggested, in this period. The order of suggestions never depends on these counts or on commission. | এই সময়ে আমাদের প্রস্তাবিত কোনো পণ্য থেকে দোকানে যাওয়ার ক্লিক। প্রস্তাবের ক্রম কখনো এই সংখ্যা বা কমিশনের ওপর নির্ভর করে না। |
| STAFF | Product | পণ্য |
| STAFF | Shop | দোকান |
| STAFF | Clicks | ক্লিক |
| STAFF | No shop clicks in this period yet. | এই সময়ে এখনো দোকানে কোনো ক্লিক নেই। |
| SC-1 | Your answer | আপনার উত্তর |
| SC-1 | Why | কেন |
| SC-1 | What to watch for | যেদিকে খেয়াল রাখবেন |
| SC-1 | On your shelf | আপনার শেলফে |
| SC-1 | This product is already on your shelf. | এই পণ্যটি আগে থেকেই আপনার শেলফে আছে। |
| SC-1 | %(names)s: also in %(product)s on your shelf. | %(names)s: আপনার শেলফের %(product)s-এও আছে। |
| SC-1 | Cheaper fits for you | আপনার জন্য কম দামের উপযুক্ত পণ্য |
| SC-1 | Each passes every check we use for suggestions, and costs less than this one. | প্রতিটি আমাদের প্রস্তাবের সব যাচাইয়ে উত্তীর্ণ, এবং এটির চেয়ে কম দামের। |
| SC-1 | No cheaper product in our list passes every check yet. | আমাদের তালিকায় কম দামের কোনো পণ্য এখনো সব যাচাইয়ে উত্তীর্ণ হয়নি। |
| SC-1 | More in the full check below. | নিচের পূর্ণ যাচাইয়ে আরও আছে। |
| SC-3 | On your avoid list: %(names)s (your own list) | আপনার এড়িয়ে চলার তালিকায় আছে: %(names)s (আপনার নিজের তালিকা) |
| SC-3 | Checked as a baby product because of its product type. | পণ্যের ধরনের কারণে এটি শিশুর পণ্য হিসেবে যাচাই করা হয়েছে। |
| SC-3 | Checked as a baby product because its name or label says baby, kids or infant. | নাম বা লেবেলে বেবি, কিডস বা ইনফ্যান্ট লেখা থাকায় এটি শিশুর পণ্য হিসেবে যাচাই করা হয়েছে। |
| SC-3 | Checking for | কার জন্য যাচাই |
| SC-3 | Checking for: | কার জন্য যাচাই: |
| SC-3 | me | আমি |
| SC-3 | a baby (under 3) | শিশু (৩ বছরের কম) |
| SC-2 | Scan a label | লেবেল স্ক্যান করুন |
| SC-2 | Take a photo of the ingredient list, or type the list in the box. | উপাদান-তালিকার একটি ছবি তুলুন, অথবা বাক্সে তালিকাটি লিখুন। |
| SC-2 | We recognised only %(count)s ingredients we know, too few for an answer. A steadier photo in good light usually reads better, or the text below can be corrected by hand. | আমাদের জানা মাত্র %(count)sটি উপাদান চেনা গেছে, উত্তরের জন্য যা যথেষ্ট নয়। ভালো আলোয় স্থির ছবি সাধারণত ভালো পড়া যায়, অথবা নিচের লেখাটি হাতে ঠিক করা যায়। |
| SC-2 | Reading the label… | লেবেল পড়া হচ্ছে… |
| SC-2 | Read. Check the text below and correct anything misread before you check it. | পড়া হয়েছে। যাচাইয়ের আগে নিচের লেখাটি দেখে নিন এবং ভুল পড়া কিছু থাকলে ঠিক করুন। |
| SC-2 | The label could not be read here. The list can be typed in the box instead. | লেবেলটি এখানে পড়া যায়নি। এর বদলে বাক্সে তালিকাটি লেখা যায়। |
| SC-2 | The reader could not load. The list can be typed in the box instead. | রিডারটি লোড হয়নি। এর বদলে বাক্সে তালিকাটি লেখা যায়। |
| SC-2 | Take a photo of the ingredient list | উপাদান-তালিকার ছবি তুলুন |
| SC-2 | Fill the photo with the list, in good light, and hold the phone steady. English labels read best for now. | ছবিতে পুরো তালিকাটি রাখুন, ভালো আলোয়, এবং ফোন স্থির রাখুন। আপাতত ইংরেজি লেবেল সবচেয়ে ভালো পড়া যায়। |
| SC-2 | Edit text | লেখা ঠিক করুন |
| SC-2 | What we read from the label. It can be corrected here before the check. | লেবেল থেকে আমরা যা পড়েছি। যাচাইয়ের আগে এখানে ঠিক করা যায়। |

Words to check: "ভালো মিল" and "সতর্কতা" are the existing labels for Good fit and Caution; "শক্তিশালী অ্যাক্টিভ" for a strong active; "শিশু (৩ বছরের কম)" for "a baby (under 3)" (a "kids" product, 3 to 12, also gets it: see the dermatologist question in the Sprint 13 report); "কার জন্য যাচাই" for "Checking for"; "রিডার" for the label reader.

The stray `"\\"` msgid from `templates/fashion/planner.html` is gone (Sprint 13 item 5): the real string was always translated.
