"""
Frozen content snapshot: S8-11 clinical decisions (owner decision 13, 11 December 2026), used only by migration 0023.
Do NOT edit it to change content: content changes get their own data migration.

- C6: acne timeline 6-8 weeks; the purge line now says spots in new places, burning, redness, swelling or a rash mean
  stop the new product (the doctor line after 4 weeks and for deep, painful lumps stays). The acne next goal follows.
- C7: niacinamide "well tolerated by most skin"; tranexamic acid evidence wording (topical evidence is smaller than oral);
  azelaic acid no longer "gentle for sensitive", may sting at first; sunscreen reapplication every two hours outdoors
  and after heavy sweating, no zinc oxide claim; Phase 3 squalane for dry skin only; lactic acid once a week at first
  after a patch test, with sunscreen during and for a week after.
- C10: steroid-containing mixed or "fairness" creams on the pigmentation avoid list.
- C11: acid (BHA/AHA) cleansers on the sensitivity avoid list.

BANGLA: the Bangla for each new English text (PROVISIONAL drafts until a native reader confirms). An empty value
leaves the Bangla column blank. Keep it equal to skin/content_bangla.py for these texts.
"""

# flake8: noqa: E501
INGREDIENT_DB = {
    'niacinamide': {'why': 'Regulates sebum and controls oiliness, reduces pore appearance, calms redness and inflammation, brightens dull skin, and fades pigmentation — well tolerated by most skin, including sensitive skin'},
    'azelaic_acid': {'why': 'Dual action: treats acne and fades marks; it may sting a little at first. One of the few actives usually considered acceptable during pregnancy'},
    'tranexamic_acid': {'why': 'Can help fade stubborn pigmentation; the evidence for creams is smaller than for tablets'},
    'lactic_acid': {'why': 'Gentler AHA exfoliant — larger molecule than glycolic acid, so less irritating. Often better tolerated by dry skin than salicylic acid.', 'caution': 'Use it once a week at first, after a patch test. Exfoliating acids make skin more sun-sensitive, so use sunscreen every day while using this, and for a week after you stop.'},
    'spf': {'caution': 'Reapply every two hours outdoors and after heavy sweating. UV reaches your skin through cloud cover and car windows, so wear sunscreen on cloudy days and when travelling too.'},
}
CONCERN_TIMELINES = {
    'acne': {'weeks': '6-8', 'popup': 'Acne usually starts improving in 6-8 weeks. If you use an exfoliating acid, a few extra small spots in weeks 1 to 2 can happen. If spots appear in new places, or your skin burns, stays red, swells or gets a rash, stop the new product and let your skin settle. See a doctor if your skin is still getting worse after 4 weeks. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines.'},
}
AVOID_MAP = {
    'sensitivity': ['Acid (BHA/AHA) cleansers'],
    'pigmentation': ["Mixed or 'fairness' creams that contain a steroid"],
}
NEXT_GOALS = {
    'acne': 'Once breakouts are controlled (week 6-8), your next goal is fading post-acne dark marks with Alpha Arbutin or Azelaic Acid.',
    'pigmentation': 'After 8 weeks of brightening, you could add gentle exfoliation (Lactic Acid 5%) to speed up cell turnover — only if your skin has stayed calm throughout. Use it once a week at first, after a patch test; keep using sunscreen every day, and for a week after you stop.',
}
GOALS_DB = {
    'hydration_plump': {'roadmap_text': 'Plump hydrated skin starts in Phase 1 — the entire barrier repair phase is building this foundation. This goal has no blocking concerns. Phase 3 can add squalane at night if your skin is dry; skip it if your skin is oily.'},
}

BANGLA = {
    'Gentler AHA exfoliant — larger molecule than glycolic acid, so less irritating. Often better tolerated by dry skin than salicylic acid.': 'কোমল AHA এক্সফোলিয়েন্ট — glycolic acid-এর চেয়ে বড় অণু, তাই কম জ্বালা করে। শুষ্ক ত্বকে প্রায়ই salicylic acid-এর চেয়ে ভালো সহ্য হয়।',
    'Use it once a week at first, after a patch test. Exfoliating acids make skin more sun-sensitive, so use sunscreen every day while using this, and for a week after you stop.': 'প্যাচ টেস্টের পরে, শুরুতে সপ্তাহে একবার ব্যবহার করুন। এক্সফোলিয়েটিং অ্যাসিড ত্বককে রোদে বেশি সংবেদনশীল করে, তাই এটি ব্যবহারের সময় প্রতিদিন সানস্ক্রিন লাগান, এবং বন্ধ করার পরও এক সপ্তাহ লাগিয়ে যান।',
    'Regulates sebum and controls oiliness, reduces pore appearance, calms redness and inflammation, brightens dull skin, and fades pigmentation — well tolerated by most skin, including sensitive skin': 'সিবাম নিয়ন্ত্রণ করে ও তৈলাক্তভাব কমায়, লোমকূপ ছোট দেখায়, লালচে ভাব ও প্রদাহ শান্ত করে, নিষ্প্রভ ত্বক উজ্জ্বল করে এবং দাগ হালকা করে — সংবেদনশীল ত্বকসহ বেশিরভাগ ত্বকেই সাধারণত ভালোভাবে সহ্য হয়',
    'Dual action: treats acne and fades marks; it may sting a little at first. One of the few actives usually considered acceptable during pregnancy': 'দুই রকম কাজ: ব্রণ সারায় ও দাগ হালকা করে; শুরুতে একটু জ্বালা করতে পারে। গর্ভাবস্থায় সাধারণত গ্রহণযোগ্য ধরা হয় এমন অল্প কয়েকটি অ্যাক্টিভের একটি',
    'Can help fade stubborn pigmentation; the evidence for creams is smaller than for tablets': 'একগুঁয়ে দাগ হালকা করতে সাহায্য করতে পারে; ক্রিমের পক্ষে প্রমাণ ট্যাবলেটের চেয়ে কম',
    'Reapply every two hours outdoors and after heavy sweating. UV reaches your skin through cloud cover and car windows, so wear sunscreen on cloudy days and when travelling too.': 'বাইরে থাকলে প্রতি দুই ঘণ্টায় এবং খুব ঘামার পরে আবার লাগান। মেঘ আর গাড়ির জানালা ভেদ করেও UV ত্বকে পৌঁছায়, তাই মেঘলা দিনে ও যাতায়াতের সময়ও সানস্ক্রিন লাগান।',
    'Acne usually starts improving in 6-8 weeks. If you use an exfoliating acid, a few extra small spots in weeks 1 to 2 can happen. If spots appear in new places, or your skin burns, stays red, swells or gets a rash, stop the new product and let your skin settle. See a doctor if your skin is still getting worse after 4 weeks. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines.': 'ব্রণ সাধারণত ৬-৮ সপ্তাহে কমতে শুরু করে। এক্সফোলিয়েটিং অ্যাসিড ব্যবহার করলে প্রথম ১-২ সপ্তাহে কয়েকটি ছোট বাড়তি দানা উঠতে পারে। নতুন জায়গায় দানা উঠলে, বা ত্বক জ্বলে, লাল হয়ে থাকে, ফুলে যায় বা র\u200d্যাশ হয়, তাহলে নতুন পণ্যটি বন্ধ করুন এবং ত্বককে শান্ত হতে দিন। ৪ সপ্তাহ পরেও ত্বক খারাপ হতে থাকলে ডাক্তার দেখান। ব্রণ যদি ওপরের দানা না হয়ে গভীর, ব্যথাযুক্ত গোটা হয়, ডাক্তার দেখান — এ ধরনের ব্রণ দোকানের সাধারণ রুটিনে সারে না।',
    'Acid (BHA/AHA) cleansers': 'অ্যাসিডযুক্ত (BHA/AHA) ক্লিনজার',
    "Mixed or 'fairness' creams that contain a steroid": "স্টেরয়েডযুক্ত মিশ্র বা 'ফর্সা করার' ক্রিম",
    'Once breakouts are controlled (week 6-8), your next goal is fading post-acne dark marks with Alpha Arbutin or Azelaic Acid.': 'ব্রণ নিয়ন্ত্রণে এলে (৬-৮ সপ্তাহে), আপনার পরের লক্ষ্য Alpha Arbutin বা Azelaic Acid দিয়ে ব্রণের পরের কালো দাগ হালকা করা।',
    'After 8 weeks of brightening, you could add gentle exfoliation (Lactic Acid 5%) to speed up cell turnover — only if your skin has stayed calm throughout. Use it once a week at first, after a patch test; keep using sunscreen every day, and for a week after you stop.': '৮ সপ্তাহ উজ্জ্বল করার পর কোষ নবায়ন দ্রুত করতে কোমল এক্সফোলিয়েশন (Lactic Acid 5%) যোগ করতে পারেন — শুধু যদি পুরো সময় ত্বক শান্ত থাকে। প্যাচ টেস্টের পরে, শুরুতে সপ্তাহে একবার ব্যবহার করুন; প্রতিদিন সানস্ক্রিন লাগান, এবং বন্ধ করার পরও এক সপ্তাহ লাগিয়ে যান।',
    'Plump hydrated skin starts in Phase 1 — the entire barrier repair phase is building this foundation. This goal has no blocking concerns. Phase 3 can add squalane at night if your skin is dry; skip it if your skin is oily.': 'টানটান আর্দ্র ত্বক শুরু হয় প্রথম ধাপেই — পুরো ব্যারিয়ার মেরামতের ধাপটিই এই ভিত্তি গড়ছে। এই লক্ষ্যে কোনো বাধা দেওয়া সমস্যা নেই। ত্বক শুষ্ক হলে তৃতীয় ধাপে রাতে squalane যোগ করা যায়; ত্বক তৈলাক্ত হলে এটি বাদ দিন।',
}

CONTENT = {
    "INGREDIENT_DB": INGREDIENT_DB,
    "CONCERN_TIMELINES": CONCERN_TIMELINES,
    "AVOID_MAP": AVOID_MAP,
    "NEXT_GOALS": NEXT_GOALS,
    "GOALS_DB": GOALS_DB,
}

# The Bangla columns these texts live in (frozen, like 0015's FIELDS).
FIELDS = (
    ("Ingredient", ("why", "caution")),
    ("ConcernTimeline", ("popup_text",)),
    ("AvoidIngredient", ("ingredient_name",)),
    ("NextGoal", ("goal_text",)),
    ("SkinGoal", ("roadmap_text",)),
)
