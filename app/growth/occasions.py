"""
GR-3: occasion landing pages (SEO), in English and Bangla. Each page has its own URL per language (hreflang),
so the text lives here per language instead of in the .po files. Skin advice stays general: no product
claims, nothing clinical (the tools give the personal plan).

Owner's SEO rules (tested): the title starts with the keyword; the description is 120-140 characters (150 at
most), encouraging and without the brand name; none of the banned words appear.
"""

BANNED_WORDS = ("discover", "navigate", "understanding", "learn", "explore", "uncover", "unlock")

OCCASIONS = {
    "eid-look": {
        "en": {
            "keyword": "Eid look",
            "title": "Eid Look Ideas: Outfits, Skin Prep and Colours That Suit You",
            "description": "Plan your Eid look in three steps: prep your skin two weeks ahead, pick colours that suit your undertone and choose your outfit.",
            "h1": "Your Eid look, planned in three steps",
            "intro": "Eid days start early and run late: prayers, visits, food and photos. A little planning means you look fresh in the evening pictures, not just at breakfast.",
            "sections": [
                ("Two weeks before: skin", [
                    "Keep your usual routine steady. A big event is not the week to start a strong new product.",
                    "Patch-test anything new on a small area for a few days before you use it on your face.",
                    "Wear sunscreen every morning, and reapply it before going out in the afternoon.",
                ]),
                ("Colours that suit you", [
                    "Warm undertones glow in gold, mustard, olive and deep green; cool undertones in silver, navy, emerald and soft pink.",
                    "Not sure of yours? The style profile works it out from a few quick questions.",
                ]),
                ("Outfit", [
                    "For men: a well-fitted panjabi or a light suit in a breathable fabric for the evening.",
                    "For women: one outfit for the day and a lighter one for evening visits beats one heavy outfit all day.",
                ]),
            ],
        },
        "bn": {
            "keyword": "ঈদের লুক",
            "title": "ঈদের লুক আইডিয়া: পোশাক, ত্বকের প্রস্তুতি আর মানানসই রং",
            "description": "তিন ধাপে ঈদের লুক সাজান: দুই সপ্তাহ আগে থেকে ত্বকের যত্ন নিন, আন্ডারটোনের সাথে মানানসই রং বেছে নিন, তারপর পোশাক ঠিক করুন।",
            "h1": "তিন ধাপে আপনার ঈদের লুক",
            "intro": "ঈদের দিন শুরু হয় ভোরে, শেষ হয় রাতে: নামাজ, বেড়ানো, খাওয়া আর ছবি। একটু পরিকল্পনা করলে সন্ধ্যার ছবিতেও আপনাকে সতেজ দেখাবে।",
            "sections": [
                ("দুই সপ্তাহ আগে: ত্বক", [
                    "আপনার নিয়মিত রুটিন ঠিক রাখুন। বড় অনুষ্ঠানের সপ্তাহে নতুন কড়া প্রোডাক্ট শুরু করবেন না।",
                    "নতুন কিছু মুখে লাগানোর আগে কয়েক দিন ছোট জায়গায় প্যাচ টেস্ট করুন।",
                    "প্রতিদিন সকালে সানস্ক্রিন দিন, আর বিকেলে বের হওয়ার আগে আবার দিন।",
                ]),
                ("আপনার মানানসই রং", [
                    "উষ্ণ আন্ডারটোনে সোনালি, সরিষা, জলপাই ও গাঢ় সবুজ মানায়; শীতল আন্ডারটোনে রুপালি, নেভি, পান্না সবুজ ও হালকা গোলাপি।",
                    "নিজেরটা জানেন না? কয়েকটি ছোট প্রশ্নের উত্তরে স্টাইল প্রোফাইল তা বের করে দেয়।",
                ]),
                ("পোশাক", [
                    "ছেলেদের জন্য: ঠিক মাপের পাঞ্জাবি, বা সন্ধ্যার জন্য বাতাস চলাচল করে এমন কাপড়ের হালকা স্যুট।",
                    "মেয়েদের জন্য: সারাদিন এক ভারী পোশাকের চেয়ে দিনের জন্য একটি আর সন্ধ্যার জন্য হালকা একটি ভালো।",
                ]),
            ],
        },
    },
    "wedding-guest": {
        "en": {
            "keyword": "Wedding guest outfits",
            "title": "Wedding Guest Outfits: What to Wear From Skin Prep to Suit",
            "description": "Dress well as a wedding guest: an outfit for each event, colours that suit your skin tone, a tailored suit and skin that stays calm.",
            "h1": "Wedding guest outfits for every event",
            "intro": "A Bangladeshi wedding is several events, from the holud to the reception. Each one has its own dress code, and you will be in a lot of photos.",
            "sections": [
                ("One outfit per event", [
                    "Holud: bright yellow, orange or green, light and comfortable for a long evening.",
                    "Wedding and reception: richer colours and fabrics; leave white and the bride's colour to the bride.",
                ]),
                ("The suit or panjabi", [
                    "A suit that fits matters more than an expensive one. Get it tailored at least two weeks ahead.",
                    "Our suit designer gives your tailor a sheet with the cut, lapel, colour and your measurements.",
                ]),
                ("Skin before the big days", [
                    "Keep your routine simple and steady in the weeks before; avoid new strong products and facials right before.",
                    "Long days in heat and makeup: cleanse gently at night and moisturise.",
                ]),
            ],
        },
        "bn": {
            "keyword": "বিয়ের অতিথির পোশাক",
            "title": "বিয়ের অতিথির পোশাক: ত্বকের প্রস্তুতি থেকে স্যুট পর্যন্ত কী পরবেন",
            "description": "বিয়ের অতিথি হিসেবে সুন্দর সাজুন: প্রতিটি অনুষ্ঠানের জন্য আলাদা পোশাক, ত্বকের রঙে মানানসই রং, মাপমতো স্যুট আর শান্ত ত্বক।",
            "h1": "প্রতিটি অনুষ্ঠানের জন্য বিয়ের অতিথির পোশাক",
            "intro": "বাংলাদেশি বিয়ে মানে কয়েকটি অনুষ্ঠান, গায়ে হলুদ থেকে বৌভাত। প্রতিটির নিজস্ব ড্রেস কোড আছে, আর অনেক ছবিও তোলা হবে।",
            "sections": [
                ("প্রতি অনুষ্ঠানে একটি পোশাক", [
                    "গায়ে হলুদ: উজ্জ্বল হলুদ, কমলা বা সবুজ, লম্বা সন্ধ্যার জন্য হালকা ও আরামদায়ক।",
                    "বিয়ে ও বৌভাত: গাঢ় রং ও ভারী কাপড়; সাদা আর কনের রং কনের জন্যই রাখুন।",
                ]),
                ("স্যুট বা পাঞ্জাবি", [
                    "দামি স্যুটের চেয়ে ঠিক মাপের স্যুট বেশি জরুরি। অন্তত দুই সপ্তাহ আগে দর্জিকে দিন।",
                    "আমাদের স্যুট ডিজাইনার আপনার দর্জির জন্য কাট, ল্যাপেল, রং আর মাপসহ একটি শিট দেয়।",
                ]),
                ("বড় দিনগুলোর আগে ত্বক", [
                    "আগের সপ্তাহগুলোতে রুটিন সহজ ও নিয়মিত রাখুন; ঠিক আগে নতুন কড়া প্রোডাক্ট বা ফেসিয়াল এড়িয়ে চলুন।",
                    "গরমে আর মেকআপে লম্বা দিন: রাতে আলতো করে মুখ ধুয়ে ময়েশ্চারাইজার দিন।",
                ]),
            ],
        },
    },
    "winter-capsule": {
        "en": {
            "keyword": "Winter capsule wardrobe",
            "title": "Winter Capsule Wardrobe: Warm, Simple Outfits for Bangladesh",
            "description": "Build a winter capsule that keeps you warm without overspending, and keep dry winter skin comfortable with a simple moisturising routine.",
            "h1": "A winter capsule wardrobe that works here",
            "intro": "Winter here is short and mild in the day, cold at night and in the north. A few pieces that mix well cover it better than a full new wardrobe.",
            "sections": [
                ("The capsule", [
                    "Start from what you own: a jacket or shawl, two warm layers, trousers that go with both and closed shoes.",
                    "Our season planner lists what you already have and the next few pieces worth buying, with prices per wear.",
                ]),
                ("Colours", [
                    "Winter suits deeper colours: navy, olive, maroon and charcoal pair with almost everything.",
                ]),
                ("Dry winter skin", [
                    "Dry air and hot showers strip the skin. Use lukewarm water and a richer moisturiser on damp skin.",
                    "Keep wearing sunscreen in winter: the sun is still there on clear days.",
                    "Lips and hands crack first; a plain balm or cream several times a day helps.",
                ]),
            ],
        },
        "bn": {
            "keyword": "শীতের ক্যাপসুল ওয়ার্ডরোব",
            "title": "শীতের ক্যাপসুল ওয়ার্ডরোব: বাংলাদেশের জন্য উষ্ণ ও সহজ পোশাক",
            "description": "বেশি খরচ না করে উষ্ণ থাকার মতো শীতের ক্যাপসুল বানান, আর সহজ ও নিয়মিত ময়েশ্চারাইজিং রুটিনে শীতের শুষ্ক ত্বক সারাদিন আরামে রাখুন।",
            "h1": "এখানকার শীতের জন্য একটি ক্যাপসুল ওয়ার্ডরোব",
            "intro": "এখানে শীত ছোট, দিনে হালকা, রাতে ও উত্তরে ঠান্ডা। পুরো নতুন ওয়ার্ডরোবের চেয়ে মিলিয়ে পরা যায় এমন কয়েকটি পোশাকই যথেষ্ট।",
            "sections": [
                ("ক্যাপসুল", [
                    "যা আছে তা দিয়ে শুরু করুন: একটি জ্যাকেট বা শাল, দুটি গরম লেয়ার, দুটোর সাথে মেলে এমন প্যান্ট আর বন্ধ জুতা।",
                    "আমাদের ঋতু পরিকল্পক দেখায় আপনার কী আছে আর পরের কোন কয়েকটি কেনা উচিত, প্রতিবার পরার খরচসহ।",
                ]),
                ("রং", [
                    "শীতে গাঢ় রং মানায়: নেভি, জলপাই, মেরুন আর চারকোল প্রায় সবকিছুর সাথে যায়।",
                ]),
                ("শীতের শুষ্ক ত্বক", [
                    "শুষ্ক বাতাস আর গরম পানির গোসল ত্বক শুষ্ক করে। কুসুম গরম পানি ব্যবহার করুন এবং ভেজা ত্বকে ঘন ময়েশ্চারাইজার দিন।",
                    "শীতেও সানস্ক্রিন দিন: পরিষ্কার দিনে রোদ ঠিকই থাকে।",
                    "ঠোঁট আর হাত আগে ফাটে; দিনে কয়েকবার সাধারণ বাম বা ক্রিম সাহায্য করে।",
                ]),
            ],
        },
    },
}

# Where each page sends the reader: the three tools.
TOOL_LINKS = [
    ("skin_form", {"en": "Get your skin routine", "bn": "আপনার ত্বকের রুটিন নিন"}),
    ("fashion_profile", {"en": "Find your colours and style", "bn": "আপনার রং ও স্টাইল জানুন"}),
    ("fashion_suit", {"en": "Design your suit", "bn": "আপনার স্যুট ডিজাইন করুন"}),
]
