"""
Frozen content snapshot: I18N-2 healthcare review, 9 December 2026. Used only by migration 0015.
Do NOT edit it to change content: content changes get their own data migration.

- English fixes (PROVISIONAL, clinician to confirm): the sunscreen caution said
  sunscreen "works through" cloud and car windows (UV does); the acne timeline
  said "Do not stop" with no safety exception; the dark-circles timeline said
  caffeine helps a hollow under the eye.
- Bangla wording fixes for those and other rows (overwrite: no reviewer edits exist yet).
- More Bangla/Banglish keywords: pregnancy forms, red-flag words per family, pitted scars.
"""

# flake8: noqa: E501
CONTENT = {
    "INGREDIENT_DB": {"spf": {"caution": 'Reapply every two to three hours if you are outdoors. A mineral sunscreen with zinc oxide is usually the better choice for reactive or acne-prone skin. UV reaches your skin through cloud cover and car windows, so wear sunscreen on cloudy days and when travelling too.'}},
    "CONCERN_TIMELINES": {"acne": {"popup": "Acne usually starts improving in 4-6 weeks. Your skin may look slightly worse in weeks 1-2 — this is normal purging. The active is accelerating cell turnover and pushing congestion to the surface. Don't stop because of a few extra small pimples, but stop and see a doctor if your skin burns, swells, gets a rash, or is still getting worse after 4 weeks. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines."}, "dark_circles": {"popup": 'Give this 6-8 weeks. Apply eye cream cold, in the morning. Dark circles have four common causes — pigment, blood vessels showing through thin skin, a hollow under the eye, and lack of sleep. Caffeine can help the blood-vessel shadow and puffiness from poor sleep. If nothing changes by week 8, the cause is likely pigment or structure, and that needs a doctor rather than a cream.'}},
    "PLAIN_TEXT_KEYWORDS": {'acne': ['পিম্পলস'],
 'comedones': ['ব্ল্যাকহেডস', 'হোয়াইটহেডস'],
 'dark_circles': ['চোখের নীচে কালি', 'চোখের কালি', 'ডার্ক সার্কেল'],
 'pigmentation': ['মেসতা', 'mesta'],
 'pitted_scars': ['গর্ত', 'ব্রণের গর্ত', 'খাঁজ'],
 'pregnancy': ['প্রেগন্যান্ট',
               'প্রেগনেন্ট',
               'অন্তসত্ত্বা',
               'gorvoboti',
               'gorbhobati',
               'buker dudh',
               'পোয়াতি',
               'সন্তানসম্ভবা',
               'গর্ভধারণ',
               'বাচ্চা নেওয়ার চেষ্টা',
               'সন্তান নেওয়ার চেষ্টা',
               'দুধ খাওয়াই',
               'দুধ খাওয়াচ্ছি',
               'ব্রেস্টফিডিং',
               'গর্ভকালীন',
               'গর্ভাবস্থায়'],
 'red_flag': ['পুজ',
              'রস বের',
              'রস পড়ে',
              'ঘা',
              'ঠোঁট ফুলে',
              'মুখ ফোলা',
              'শ্বাসকষ্ট',
              'ফোড়া',
              'ফোঁড়া',
              'সিস্টিক',
              'সিস্ট',
              'fora',
              'দাউদ',
              'ফাঙ্গাস',
              'ফাঙ্গাল',
              'ছুলি',
              'chuli',
              'অ্যাকুটেন',
              'আইসোট্রেটিনোইন',
              'ট্রেটিনোইন',
              'প্রেসক্রিপশন',
              'স্টেরয়েড মলম',
              'রোজেশিয়া',
              'এগজিমা',
              'একজেমা',
              'সোরিওসিস']},
}

BANGLA = {
    "Acne usually starts improving in 4-6 weeks. Your skin may look slightly worse in weeks 1-2 — this is normal purging. The active is accelerating cell turnover and pushing congestion to the surface. Don't stop because of a few extra small pimples, but stop and see a doctor if your skin burns, swells, gets a rash, or is still getting worse after 4 weeks. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines.": 'ব্রণ সাধারণত ৪–৬ সপ্তাহে কমতে শুরু করে। প্রথম ১–২ সপ্তাহে ত্বক একটু খারাপ দেখাতে পারে — এটি স্বাভাবিক পার্জিং (শুরুতে ব্রণ সাময়িক বেড়ে যাওয়া)। অ্যাকটিভ উপাদানটি কোষ পুনর্নবীকরণ দ্রুত করছে এবং লোমকূপে জমে থাকা ময়লা-তেল উপরিভাগে ঠেলে আনছে। কয়েকটা ছোট ব্রণ বাড়লে বন্ধ করবেন না, কিন্তু ত্বকে জ্বালাপোড়া, ফোলা বা র\u200d্যাশ হলে, বা ৪ সপ্তাহ পরেও খারাপ হতে থাকলে ব্যবহার বন্ধ করে ডাক্তার দেখান। ব্রণ যদি ত্বকের উপরের দানার বদলে গভীর, ব্যথাযুক্ত গোটা হয়, তাহলে ডাক্তার দেখান — এই ধরনের ব্রণ সাধারণ দোকানে কেনা স্কিনকেয়ার পণ্যের রুটিনে সাড়া দেয় না।',
    'After hydration improves (week 2), assess remaining concerns — oiliness often reduces once dehydration resolves.': 'আর্দ্রতা বাড়লে (২য় সপ্তাহে), বাকি সমস্যাগুলো যাচাই করুন — ত্বকে পানির ঘাটতি দূর হলে তৈলাক্ত ভাব প্রায়ই কমে যায়।',
    'Alcohol-based mattifying toners': 'অ্যালকোহলযুক্ত ম্যাটিফাইং (তৈলাক্ত ভাব কমানো) টোনার',
    'Apply to damp skin and seal with moisturizer straight after. On bare dry skin in an air-conditioned room it can pull water out instead of in.': 'হালকা ভেজা ত্বকে লাগান এবং সঙ্গে সঙ্গে ময়েশ্চারাইজার দিয়ে আটকে দিন। এসি ঘরে খালি শুষ্ক ত্বকে লাগালে এটি ত্বকে পানি টেনে আনার বদলে ত্বক থেকে পানি টেনে বের করে নিতে পারে।',
    'Blackheads and whiteheads clear gradually over 4-6 weeks. Never squeeze — it pushes bacteria deeper and can leave a mark that lasts far longer than the blackhead would have.': 'ব্ল্যাকহেড ও হোয়াইটহেড ৪–৬ সপ্তাহে ধীরে ধীরে পরিষ্কার হয়। কখনোই চাপ দিয়ে বা খুঁটে বের করবেন না — এতে ব্যাকটেরিয়া আরও গভীরে ঢুকে যায় এবং এমন দাগ পড়তে পারে যা ব্ল্যাকহেডটির চেয়ে অনেক বেশি দিন থাকে।',
    'Constricts blood vessels under thin eye skin, reducing dark circles and puffiness — apply cold for best effect': 'চোখের নিচের পাতলা ত্বকের রক্তনালি সংকুচিত করে, চোখের নিচে কালি ও ফোলাভাব কমায় — সবচেয়ে ভালো ফলের জন্য ফ্রিজে রেখে ঠান্ডা করে লাগান',
    'Control Oiliness Throughout the Day': 'সারাদিন তৈলাক্ত ভাব নিয়ন্ত্রণ',
    'Give this 6-8 weeks. Apply eye cream cold, in the morning. Dark circles have four common causes — pigment, blood vessels showing through thin skin, a hollow under the eye, and lack of sleep. Caffeine can help the blood-vessel shadow and puffiness from poor sleep. If nothing changes by week 8, the cause is likely pigment or structure, and that needs a doctor rather than a cream.': 'এর জন্য ৬–৮ সপ্তাহ সময় দিন। আই ক্রিম ফ্রিজে রেখে ঠান্ডা করে, সকালে লাগান। চোখের নিচে কালির চারটি সাধারণ কারণ আছে — পিগমেন্ট, পাতলা ত্বকের নিচ দিয়ে রক্তনালি দেখা যাওয়া, চোখের নিচে গর্তের মতো বসে যাওয়া, এবং ঘুমের অভাব। Caffeine এর মধ্যে রক্তনালির কারণে হওয়া কালচে ছায়া এবং কম ঘুমের কারণে হওয়া ফোলাভাবে সাহায্য করতে পারে। ৮ সপ্তাহের মধ্যে কোনো পরিবর্তন না হলে, কারণটি সম্ভবত পিগমেন্ট বা গঠনগত, এবং সে ক্ষেত্রে ক্রিম নয়, ডাক্তার দেখানো দরকার।',
    "Long-term oil control comes from consistent sebum regulation, not from stripping the skin. Over-washing is the single most common cause of worse oiliness — skin compensates for what you remove. Niacinamide in Phase 2 already begins this work, and Phase 3 can add Zinc PCA alongside it. In Bangladesh's humidity, blotting paper during the day does more than another cleanse.": 'দীর্ঘমেয়াদি তেল নিয়ন্ত্রণ আসে নিয়মিত সিবাম (ত্বকের তেল) নিয়ন্ত্রণ থেকে, ত্বক থেকে তেল পুরোপুরি তুলে ফেলা থেকে নয়। বারবার মুখ ধোয়াই তৈলাক্ত ভাব বেড়ে যাওয়ার একক সবচেয়ে সাধারণ কারণ — আপনি যা তুলে ফেলেন, ত্বক তা পূরণ করে নেয়। ধাপ ২-এর Niacinamide ইতিমধ্যে এই কাজ শুরু করে, এবং ধাপ ৩-এ এর সঙ্গে Zinc PCA যোগ করা যেতে পারে। বাংলাদেশের আর্দ্র আবহাওয়ায় দিনের বেলা ব্লটিং পেপার আরেকবার মুখ ধোয়ার চেয়ে বেশি কাজ করে।',
    'Oil control improves over 4-6 weeks. Do not over-cleanse — stripping oil makes the skin overproduce more.': 'তৈলাক্ত ভাব ৪–৬ সপ্তাহে ধীরে ধীরে নিয়ন্ত্রণে আসে। বারবার মুখ ধোবেন না — তেল পুরোপুরি তুলে ফেললে ত্বক আরও বেশি তেল তৈরি করে।',
    'Oil-soluble acid that penetrates pores and dissolves sebum plugs — gold standard for acne and blackheads': 'তেলে দ্রবণীয় অ্যাসিড, যা লোমকূপের ভেতরে ঢুকে জমে থাকা সিবাম (ত্বকের তেল) গলিয়ে দেয় — ব্রণ ও ব্ল্যাকহেডের জন্য সবচেয়ে স্বীকৃত উপাদান',
    'Pore size is largely genetic — nothing shrinks a pore permanently. What changes is how visible they are, and pores look smaller when they are not packed with sebum. Niacinamide in Phase 2 already starts this by regulating oil. Phase 3 maintains it with a BHA toner used twice a week as upkeep, not daily.': 'লোমকূপের আকার মূলত বংশগত — কোনো কিছুই লোমকূপ স্থায়ীভাবে ছোট করে না। যা বদলায় তা হলো এগুলো কতটা দেখা যায়, আর লোমকূপ সিবামে (ত্বকের তেলে) ঠাসা না থাকলে ছোট দেখায়। ধাপ ২-এর Niacinamide তেল নিয়ন্ত্রণ করে ইতিমধ্যে এই কাজ শুরু করে। ধাপ ৩-এ রক্ষণাবেক্ষণের জন্য সপ্তাহে দুইবার BHA টোনার দিয়ে এটি ধরে রাখা হয়, প্রতিদিন নয়।',
    'Reapply every two to three hours if you are outdoors. A mineral sunscreen with zinc oxide is usually the better choice for reactive or acne-prone skin. UV reaches your skin through cloud cover and car windows, so wear sunscreen on cloudy days and when travelling too.': 'বাইরে থাকলে প্রতি দুই থেকে তিন ঘণ্টা পরপর আবার লাগান। সহজে প্রতিক্রিয়া দেখানো বা ব্রণপ্রবণ ত্বকের জন্য zinc oxide যুক্ত মিনারেল সানস্ক্রিন সাধারণত ভালো পছন্দ। মেঘলা দিনেও এবং গাড়ির জানালার কাচ ভেদ করেও UV ত্বকে পৌঁছায়, তাই মেঘলা দিনে ও গাড়িতে থাকলেও সানস্ক্রিন লাগান।',
    'Regulates sebum and controls oiliness, reduces pore appearance, calms redness and inflammation, brightens dull skin, and fades pigmentation — safe across all skin states including sensitive and reactive skin': 'সিবাম (ত্বকের তেল) নিয়ন্ত্রণ করে ও তৈলাক্ত ভাব কমায়, লোমকূপ কম দৃশ্যমান করে, লালচে ভাব ও প্রদাহ শান্ত করে, নিস্তেজ ত্বক উজ্জ্বল করে এবং দাগ-ছোপ (পিগমেন্টেশন) হালকা করে — সংবেদনশীল ও সহজে প্রতিক্রিয়া দেখানো ত্বকসহ ত্বকের সব অবস্থায় নিরাপদ',
    'Twice a week is enough to start. Exfoliating acids make skin more sun-sensitive, so daily sunscreen is not optional while using this.': 'শুরুতে সপ্তাহে দুইবারই যথেষ্ট। এক্সফোলিয়েটিং অ্যাসিড ত্বককে রোদের প্রতি বেশি সংবেদনশীল করে, তাই এটি ব্যবহারের সময় প্রতিদিন সানস্ক্রিন অবশ্যই লাগাতে হবে।',
}

# The Bangla columns that exist at migration 0013 (frozen).
FIELDS = (
    ("Ingredient", ("label", "why", "caution")),
    ("ConcernTimeline", ("popup_text",)),
    ("AvoidIngredient", ("ingredient_name",)),
    ("NextGoal", ("goal_text",)),
    ("FaceMask", ("name", "benefit", "frequency", "warning")),
    ("FaceMaskIngredient", ("text",)),
    ("FaceMaskStep", ("text",)),
    ("SkinGoal", ("label", "roadmap_text")),
    ("SkinGoalIngredient", ("text",)),
    ("Product", ("note",)),
)
