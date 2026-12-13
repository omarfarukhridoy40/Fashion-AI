from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from skin import models as skin_models
from skin.content_bangla import BANGLA_CONTENT
from skin.content_sync import fill_bangla, merge_retired, sync_content
from skin.db_access import clear_all_caches
from skin.ingredient_data import load_knowledge
from skin.ingredient_data.both_sides import load_both_sides
from skin.ingredient_data.categories import load_categories, load_child_rules
from skin.ingredient_data.clash_rules import load_clash_rules
from skin.ingredient_data.medicines import load_medicines
from skin.ingredient_data.safety import load_safety
from skin.models import (
    AvoidIngredient,
    ConcernTimeline,
    ConflictPair,
    FaceMask,
    FaceMaskIngredient,
    FaceMaskStep,
    Ingredient,
    NextGoal,
    PlainTextKeyword,
    SkinGoal,
    SkinGoalIngredient,
)


# Initial content lives in this command on purpose. Do not import these values
# from logic.py, masks.py, or goals.py because those modules now read from the DB.
#
# CONTENT REVIEW — September 2026. Every change is marked [REVIEW].
# Standing rule for this file: we inform rather than forbid. Where something
# carries a real risk, the user is told plainly what the risk is and decides for
# themselves. The single exception is pregnancy routing — see pregnancy_safe below.
INGREDIENT_DB = {
    "niacinamide": {
        "label": "Niacinamide 5%",
        "targets": ["acne", "oiliness", "dullness", "pigmentation", "comedones", "sensitivity"],
        "why": "Regulates sebum and controls oiliness, reduces pore appearance, calms redness and inflammation, brightens dull skin, and fades pigmentation — well tolerated by most skin, including sensitive skin",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 2, "product_type": "serum", "time": "AM/PM",
        # [REVIEW] A small number of people flush or tingle on first use at 5%.
        "caution": "If your skin stings or flushes in the first week, drop to every other day for two weeks before going daily.",
    },
    "salicylic_acid": {
        "label": "Salicylic Acid 1-2%",
        "targets": ["acne", "comedones", "oiliness"],
        "why": "Oil-soluble acid that penetrates pores and dissolves sebum plugs — gold standard for acne and blackheads",
        "sensitivity_safe": False, "dehydrated_safe": False, "pregnancy_safe": False,
        "phase_min": 3, "product_type": "toner/cleanser", "time": "PM",
        # [REVIEW] Topical BHA is usually treated as low risk in pregnancy, but guidance
        # varies and most clinicians advise limiting it. Flagged rather than assumed safe.
        "caution": "Use at night only, and never on the same night as another exfoliating acid. If you are pregnant or breastfeeding, ask a doctor before using this.",
    },
    "hyaluronic_acid": {
        "label": "Hyaluronic Acid",
        "targets": ["dryness", "dullness", "dehydration"],
        "why": "Pulls water into the skin and holds it — essential for any dehydration state regardless of skin type",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "serum", "time": "AM/PM",
        # [REVIEW] Real failure mode in a dry indoor or AC environment.
        "caution": "Apply to damp skin and seal with moisturizer straight after. On bare dry skin in an air-conditioned room it can pull water out instead of in.",
    },
    "ceramides": {
        "label": "Ceramides",
        "targets": ["dryness", "sensitivity", "barrier_damage"],
        "why": "Structural lipids that rebuild the skin barrier — the foundation of all barrier repair routines",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "moisturizer", "time": "AM/PM",
        "caution": "",
    },
    "centella": {
        "label": "Centella Asiatica (Cica)",
        "targets": ["sensitivity", "barrier_damage", "acne", "redness"],
        "why": "Anti-inflammatory herb that calms reactive skin and accelerates barrier repair — widely available in BD market",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "serum/cream", "time": "AM/PM",
        "caution": "",
    },
    "panthenol": {
        "label": "Panthenol (Vitamin B5)",
        "targets": ["sensitivity", "dryness", "barrier_damage"],
        "why": "Draws moisture into skin and supports barrier healing — ideal Phase 1 ingredient for all conflict routines",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "serum/moisturizer", "time": "AM/PM",
        "caution": "",
    },
    "vitamin_c": {
        "label": "Vitamin C 10%",
        "targets": ["dullness", "pigmentation", "aging"],
        "why": "Antioxidant that inhibits melanin and boosts collagen — most effective brightener for sun-damaged skin",
        "sensitivity_safe": False, "dehydrated_safe": False, "pregnancy_safe": True,
        "phase_min": 3, "product_type": "serum", "time": "AM",
        "caution": "Morning use only, and always follow with sunscreen. Vitamin C oxidises — if your bottle turns dark orange or brown, it has gone off and will not work.",
    },
    "alpha_arbutin": {
        "label": "Alpha Arbutin 2%",
        "targets": ["pigmentation", "dark_spots"],
        "why": "Gentle melanin inhibitor — slower than Vitamin C but safe for sensitive skin",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": False,
        # [REVIEW] Arbutin metabolises toward hydroquinone; commonly avoided in pregnancy.
        "phase_min": 2, "product_type": "serum", "time": "PM",
        "caution": "Works slowly — give it eight weeks before judging. Not recommended during pregnancy or breastfeeding.",
    },
    "azelaic_acid": {
        "label": "Azelaic Acid 10%",
        "targets": ["acne", "pigmentation", "redness", "barrier_damage_acne"],
        "why": "Dual action: treats acne and fades marks; it may sting a little at first. One of the few actives usually considered acceptable during pregnancy",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 3, "product_type": "serum/gel", "time": "PM",
        "caution": "A mild tingle for the first few minutes is normal and settles within a week or two.",
    },
    "tranexamic_acid": {
        "label": "Tranexamic Acid 3-5%",
        "targets": ["pigmentation", "melasma", "dark_spots"],
        "why": "Can help fade stubborn pigmentation; the evidence for creams is smaller than for tablets",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": False,
        # [REVIEW] Topical data is thin and the oral form is contraindicated. Flagged.
        "phase_min": 2, "product_type": "serum", "time": "AM/PM",
        "caution": "Will not work without daily sunscreen — pigmentation returns faster than it fades. Ask a doctor first if you are pregnant or breastfeeding.",
    },
    "zinc_pca": {
        "label": "Zinc PCA",
        "targets": ["oiliness", "acne", "comedones"],
        "why": "Regulates sebaceous gland activity without drying — ideal for dehydrated oily skin",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 2, "product_type": "serum/toner", "time": "AM/PM",
        "caution": "",
    },
    "glycerin": {
        "label": "Glycerin",
        "targets": ["dryness", "dehydration", "dullness"],
        "why": "The most universally safe humectant — safe for all skin types, states, and ages",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "all", "time": "AM/PM",
        "caution": "",
    },
    "caffeine": {
        "label": "Caffeine Extract",
        "targets": ["dark_circles", "puffiness"],
        "why": "Constricts blood vessels under thin eye skin, reducing dark circles and puffiness — apply cold for best effect",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 2, "product_type": "eye cream", "time": "AM",
        # [REVIEW] Sets honest expectations. Caffeine treats puffiness and blood-vessel
        # shadowing. It does nothing for pigment or hollowing, which are the two most
        # common causes of dark circles in South Asian skin.
        "caution": "Caffeine helps puffiness and the bluish shadow from blood vessels. If your dark circles are brown pigment or a hollow under the eye, this will not change them — those need different treatment.",
    },
    "retinol": {
        # [REVIEW] Label narrowed. The old range topped out at 0.5%, which is far above
        # anything this engine ever recommends and reads as an invitation to buy strong.
        "label": "Retinol 0.025-0.1%",
        "targets": ["aging", "acne", "pigmentation", "dullness"],
        "why": "Accelerates cell turnover and stimulates collagen — most evidence-backed anti-aging ingredient, requires careful introduction",
        "sensitivity_safe": False, "dehydrated_safe": False, "pregnancy_safe": False,
        "phase_min": 3, "product_type": "serum/cream", "time": "PM",
        "caution": "Night only, and sunscreen every morning without exception. Start twice a week at 0.025%. Weeks 2-6 often bring dryness and flaking — that is normal, but if skin burns or stays red, stop and let it settle. Do not use retinol if you are pregnant, trying to conceive, or breastfeeding.",
    },
    "peptides": {
        "label": "Peptides",
        "targets": ["aging", "firmness"],
        "why": "Signal proteins that stimulate collagen production — gentle enough for sensitive skin, effective for 28+ age group",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 2, "product_type": "serum/moisturizer", "time": "AM/PM",
        "caution": "",
    },
    "squalane": {
        "label": "Squalane",
        "targets": ["dryness", "barrier_damage", "dehydration"],
        "why": "Lightweight non-comedogenic oil that mimics skin's natural lipids — uniquely safe for dry AND acne-prone skin",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "oil/moisturizer", "time": "PM",
        "caution": "",
    },
    "lactic_acid": {
        "label": "Lactic Acid 5%",
        "targets": ["dullness", "dryness", "pigmentation", "comedones"],
        "why": "Gentler AHA exfoliant — larger molecule than glycolic acid, so less irritating. Often better tolerated by dry skin than salicylic acid.",
        "sensitivity_safe": False, "dehydrated_safe": False, "pregnancy_safe": True,
        "phase_min": 3, "product_type": "toner/serum", "time": "PM",
        "caution": "Use it once a week at first, after a patch test. Exfoliating acids make skin more sun-sensitive, so use sunscreen every day while using this, and for a week after you stop.",
    },
    # [REVIEW] NEW — SPF was missing entirely.
    # Every routine this engine builds ends with an SPF step, and it is the single
    # product every user is told to buy and repurchase. Without a row here it could
    # never be matched to a Product, so the most-recommended item in the whole system
    # had no product card and earned nothing.
    "spf": {
        "label": "Broad Spectrum SPF 30-50",
        "targets": ["pigmentation", "aging", "dullness"],
        "why": "The single most effective product for pigmentation and aging. Bangladesh runs a UV index of 9 to 11 from March through October — without daily sunscreen, every brightening ingredient in your routine is working against the sun and losing",
        "sensitivity_safe": True, "dehydrated_safe": True, "pregnancy_safe": True,
        "phase_min": 1, "product_type": "sunscreen", "time": "AM",
        "caution": "Reapply every two hours outdoors and after heavy sweating. UV reaches your skin through cloud cover and car windows, so wear sunscreen on cloudy days and when travelling too.",
    },
}

CONCERN_TIMELINES = {
    "acne":               {"weeks": "6-8",   "popup": "Acne usually starts improving in 6-8 weeks. If you use an exfoliating acid, a few extra small spots in weeks 1 to 2 can happen. If spots appear in new places, or your skin burns, stays red, swells or gets a rash, stop the new product and let your skin settle. See a doctor if your skin is still getting worse after 4 weeks. If breakouts are deep, painful lumps rather than surface spots, see a doctor — that type does not respond to over-the-counter routines.", "purge_warning": True},
    "barrier_damage_acne": {"weeks": "6-8",   "popup": "Barrier-damage driven acne responds slower. Focus on barrier repair first — breakouts reduce as the barrier heals. Expect 6-8 weeks.", "purge_warning": False},
    "pigmentation":       {"weeks": "8-12",  "popup": "Dark spots are the slowest concern — 8-12 weeks minimum. Daily SPF is non-negotiable. Without SPF, brightening actives cannot work.", "purge_warning": False},
    "dullness":           {"weeks": "2-3",   "popup": "Dullness is the fastest win — most users notice visible glow within 2-3 weeks of consistent routine use.", "purge_warning": False},
    "dryness":            {"weeks": "2-4",   "popup": "Barrier repair takes 2-4 weeks of gentle, consistent care. Introduce no new products during this window.", "purge_warning": False},
    "sensitivity":        {"weeks": "4-6",   "popup": "Sensitized skin needs full 4-6 weeks of gentle routine before any active is introduced. No experiments.", "purge_warning": False},
    "dehydration":        {"weeks": "1-2",   "popup": "Dehydration is usually the fastest to improve — many people feel a difference within 1-2 weeks of consistent hydration layering.", "purge_warning": False},
    "oiliness":           {"weeks": "4-6",   "popup": "Oil control improves over 4-6 weeks. Do not over-cleanse — stripping oil makes the skin overproduce more.", "purge_warning": False},
    # [REVIEW] Rewritten. Caffeine only addresses two of the four common causes.
    "dark_circles":       {"weeks": "6-8",   "popup": "Give this 6-8 weeks. Apply eye cream cold, in the morning. Dark circles have four common causes — pigment, blood vessels showing through thin skin, a hollow under the eye, and lack of sleep. Caffeine can help the blood-vessel shadow and puffiness from poor sleep. If nothing changes by week 8, the cause is likely pigment or structure, and that needs a doctor rather than a cream.", "purge_warning": False},
    "comedones":          {"weeks": "4-6",   "popup": "Blackheads and whiteheads clear gradually over 4-6 weeks. Never squeeze — it pushes bacteria deeper and can leave a mark that lasts far longer than the blackhead would have.", "purge_warning": False},
    # [REVIEW] purge_warning was True. Retinol causes retinization — dryness and
    # flaking — not purging. Different thing, different advice.
    "aging":              {"weeks": "12+",   "popup": "Anti-aging is a long game — real visible results take 12+ weeks, and retinol needs a full 3 months before you judge it. Expect some dryness and flaking in weeks 2-6 as skin adjusts. Daily sunscreen does more for this than any serum.", "purge_warning": False},
}

# [REVIEW] Trimmed from four pairs to two.
#
# Dropped: ("acne", "dryness") and ("dryness", "pigmentation").
# Neither justifies six weeks of no treatment. Dry acne-prone skin is treatable with
# azelaic acid plus ceramides together; dry pigmented skin is extremely common here and
# both alpha arbutin and tranexamic acid are marked sensitivity_safe in our own table.
# Dryness also appeared in two of the four pairs while being the concern that
# accumulates most easily from auto-boosts, which is why so many users were being
# diverted into the phased programme without asking for it.
#
# The two remaining pairs both involve sensitivity, which is evidence-driven rather
# than inferred. Longer term the right rule is to trigger phased mode on a detected
# Compromised Barrier or Sensitized state rather than on concern pairs at all — that
# matches how a clinician actually reasons. Logged for the engine work.
CONFLICT_PAIRS = [
    ("acne", "sensitivity"),
    ("sensitivity", "pigmentation"),
]

AVOID_MAP = {
    "acne":               ["Coconut oil", "Heavy cream moisturizers", "Isopropyl myristate", "Lanolin", "Cocoa butter"],
    "sensitivity":        ["Alcohol denat", "Synthetic fragrance", "Essential oils (lemon, peppermint, tea tree at full strength)", "Physical scrubs", "Walnut shell or apricot kernel scrubs",
                           "Acid (BHA/AHA) cleansers"],     # S8-11 C11 (migration 0023)
    "dryness":            ["SLS foaming cleansers", "Alcohol denat", "Daily clay masks", "Over-exfoliation", "Hot water on the face"],
    "oiliness":           ["Heavy facial oils", "Thick occlusive creams (shea-heavy)", "Alcohol-based mattifying toners"],
    "pigmentation":       ["Lemon juice or any citrus on skin (phototoxic — can burn in sunlight)", "Citrus essential oils", "Photosensitizing actives without SPF", "Unregulated skin-lightening creams containing mercury or high-dose hydroquinone",
                           "Mixed or 'fairness' creams that contain a steroid"],     # S8-11 C10 (migration 0023)
    "dehydration":        ["Alcohol-based toners", "Skipping moisturizer to control oil", "Very hot showers on the face"],
    "barrier_damage_acne": ["Benzoyl peroxide (high%)", "Strong exfoliating acids", "SLS cleansers", "Physical scrubs"],
    "aging":              ["High-fragrance products", "Physical scrubs on mature skin", "Harsh foaming cleansers"],
    # [REVIEW] These three concerns had no avoid list at all, so a user whose top three
    # were all in this group received an empty list.
    "dullness":           ["Harsh scrubs used daily", "Alcohol-heavy toners", "Skipping sunscreen"],
    "dark_circles":       ["Rubbing or dragging the eye area", "Strong actives too close to the eye", "Fragranced eye creams"],
    "comedones":          ["Coconut oil", "Heavy occlusive balms", "Pore strips used regularly", "Squeezing or extracting at home"],
}

PLAIN_TEXT_KEYWORDS = {
    # [REVIEW] Removed bare "spot" from acne — it collided with "dark spot" under
    # pigmentation and mislabelled a lot of free text. Removed bare "pore" from
    # comedones for the same reason ("my pores are fine" scored a concern).
    # Added common Banglish spellings, since users type this way here.
    "acne":           ["pimple", "pimples", "acne", "breakout", "breakouts", "zit", "zits", "blemish", "brono", "bron"],
    # E-13 + Q1 (migration 0007): matching is whole-word with plural folding, so
    # prefix keywords became whole words, and word forms the old substring test
    # caught implicitly ("dry" in "dryness") are listed. "old acne", "acne mark(s)",
    # "acne scar(s)" are pigmentation; the longest phrase wins over bare "acne".
    "pigmentation":   ["dark spot", "dark spots", "patch", "patches", "uneven", "discoloration", "dark mark", "marks", "scar", "melasma", "dag", "kalo dag",
                       "old acne", "acne mark", "acne marks", "acne scar", "acne scars", "scarring", "patchy"],
    "dullness":       ["dull", "tired", "glow", "bright", "brightness", "radiance", "flat", "lifeless", "nistej", "dullness", "glowing", "brightening"],
    "dryness":        ["dry", "tight", "flaky", "flaking", "rough", "peeling", "peel", "shukno", "dryness", "tightness"],
    "oiliness":       ["oily", "greasy", "shine", "shiny", "sebum", "telte", "oiliness"],
    "sensitivity":    ["sensitive", "react", "reaction", "burn", "burning", "sting", "itch", "itchy", "red", "redness", "jala",
                       "irritated", "irritation", "irritating", "irritate", "sensitivity", "reactive", "itching", "stinging"],
    "dark_circles":   ["dark circle", "dark circles", "under eye", "eye bag", "eye bags", "tired eyes"],
    "comedones":      ["blackhead", "blackheads", "whitehead", "whiteheads", "clogged pore", "open pore"],
    "aging":          ["wrinkle", "wrinkles", "fine line", "fine lines", "aging", "ageing", "sagging", "collagen", "wrinkled"],
    "dehydration":    ["dehydrated", "dehydration", "lacks moisture", "thirsty skin"],
    # [REVIEW] NEW category. These are seeded now and safely ignored by the scoring
    # loop, which only scores keys that exist in `scores`. Wire them in the engine to
    # route the user to "see a doctor" instead of handing them a routine.
    "red_flag":       ["cystic", "nodule", "nodular", "boil", "bleeding", "pus", "oozing", "swollen face", "accutane", "isotretinoin", "tretinoin", "prescribed by doctor", "steroid cream", "eczema", "psoriasis", "rosacea", "fungal", "ringworm",
                       "antifungal",
                       # S8-9 (owner decision 11, migration 0021): possible skin cancer signs, phrases only.
                       "changing mole", "mole changing", "mole is changing", "mole has changed", "mole changed", "mole is growing",
                       "mole growing", "growing mole", "mole getting bigger", "mole is getting bigger", "new mole", "mole itches",
                       "bleeding mole", "mole bleeding", "mole is bleeding", "mole bleeds", "mole bled",
                       "sore that won't heal", "sore that doesn't heal", "sore that does not heal", "sore not healing", "non-healing sore",
                       "non healing sore", "sore won't heal", "sore doesn't heal", "sore not healed", "wound not healing", "wound won't heal",
                       "wound that won't heal", "wound that doesn't heal",
                       # S8-9 healthcare review (migration 0022).
                       "itchy mole", "mole got bigger", "mole has grown", "mole changed colour", "mole changed color", "mole changed shape", "ulcer not healing", "sore not going away"],
    # E-15 (owner decision 6, migration 0009): information-only. A match switches
    # on the pregnancy filter (same as answering "yes") and scores nothing; it is
    # no longer a red flag. "melasma pregnancy" is gone: "pregnancy" catches it.
    "pregnancy":      ["pregnant", "pregnancy", "breastfeeding"],
    # Information-only (E-13, healthcare decision on Q1): adds a dermatologist note
    # for pitted/textured scars; not a scored concern.
    "pitted_scars":   ["pitted", "pit", "pits", "ice pick", "boxcar", "hole", "holes", "dent", "dents", "dented", "crater", "craters", "gorto"],
}

# I18N-2 (migration 0014): Bangla and Banglish words, PROVISIONAL until a clinician and
# a native reader confirm them. Same matching as above (whole words, longest phrase).
BANGLA_KEYWORDS = {
    "acne": ["ব্রণ", "ব্রন", "পিম্পল", "ফুসকুড়ি", "bron er somossa", "পিম্পলস"],
    "pigmentation": ["কালো দাগ", "দাগ", "ছোপ", "মেছতা", "ব্রণের দাগ", "daag", "kalo daag", "mechta", "মেসতা", "mesta"],
    "dullness": ["নিস্তেজ", "ফ্যাকাশে", "ম্লান", "উজ্জ্বলতা", "fakashe", "ujjolota"],
    "dryness": ["শুষ্ক", "শুকনো", "খসখসে", "রুক্ষ", "চামড়া ওঠা", "shushko", "khoskhose", "ruksho"],
    "oiliness": ["তৈলাক্ত", "তেলতেলে", "তেলচিটে", "toilakto", "teltele"],
    "sensitivity": ["জ্বালা", "জ্বালাপোড়া", "চুলকানি", "চুলকায়", "লালচে", "সংবেদনশীল", "jalapora", "chulkani", "lalche"],
    "dark_circles": ["চোখের নিচে কালি", "চোখের নিচে কালো", "চোখের নিচে কালো দাগ", "chokher niche kali", "chokher niche kalo", "চোখের নীচে কালি", "চোখের কালি", "ডার্ক সার্কেল"],
    "comedones": ["ব্ল্যাকহেড", "হোয়াইটহেড", "বন্ধ লোমকূপ", "লোমকূপ বন্ধ", "ব্ল্যাকহেডস", "হোয়াইটহেডস"],
    "aging": ["বলিরেখা", "চামড়া ঝুলে", "চামড়া কুঁচকে", "bolirekha"],
    "dehydration": ["পানির ঘাটতি", "ত্বকে পানির অভাব", "panir ghatti"],
    "red_flag": ["পুঁজ", "রক্ত পড়ে", "রক্ত বের", "মুখ ফুলে", "একজিমা", "সোরিয়াসিস", "রোসেশিয়া", "ছত্রাক", "দাদ", "স্টেরয়েড ক্রিম", "puj", "steroid krim", "পুজ", "রস বের", "রস পড়ে", "ঘা", "ঠোঁট ফুলে", "মুখ ফোলা", "শ্বাসকষ্ট", "ফোড়া", "ফোঁড়া", "সিস্টিক", "সিস্ট", "fora", "দাউদ", "ফাঙ্গাস", "ফাঙ্গাল", "ছুলি", "chuli", "অ্যাকুটেন", "আইসোট্রেটিনোইন", "ট্রেটিনোইন", "প্রেসক্রিপশন", "স্টেরয়েড মলম", "রোজেশিয়া", "এগজিমা", "একজেমা", "সোরিওসিস",
                 # S8-9 (owner decision 11, migration 0021): a changing or bleeding mole (তিল), a sore (ঘা, ক্ষত) that doesn't heal.
                 "তিল বড় হচ্ছে", "তিল বড় হয়েছে", "তিল বদলাচ্ছে", "তিল বদলে গেছে", "তিলের রং বদলাচ্ছে", "তিল থেকে রক্ত", "তিলে রক্ত",
                 "ঘা শুকাচ্ছে না", "ঘা শুকায় না", "ঘা সারছে না", "ঘা সারে না", "ক্ষত শুকাচ্ছে না", "ক্ষত সারছে না", "ক্ষত শুকায় না",
                 "til boro hocche", "til boro hoyeche", "til bodlacche", "til theke rokto", "tile rokto",
                 "gha shukacche na", "gha shukay na", "gha sarche na", "ghaa shukacche na", "khoto shukacche na", "khoto sarche na",
                 # S8-9 healthcare review (migration 0022).
                 "নতুন তিল", "তিল চুলকায়", "তিল চুলকাচ্ছে", "আঁচিল বড় হচ্ছে", "আঁচিল থেকে রক্ত", "ঘা শুকাচ্ছেনা", "ঘা সারছেনা", "ঘা ভালো হচ্ছে না", "ক্ষত ভালো হচ্ছে না", "notun til", "til chulkay", "achil boro hocche", "achil theke rokto", "gha valo hocche na", "gha shukasse na", "gha sarse na"],
    "pregnancy": ["গর্ভবতী", "গর্ভাবস্থা", "অন্তঃসত্ত্বা", "বুকের দুধ", "gorbhoboti", "pregnent", "breast feeding", "breastfeed", "trying to conceive", "conceive", "প্রেগন্যান্ট", "প্রেগনেন্ট", "অন্তসত্ত্বা", "gorvoboti", "gorbhobati", "buker dudh", "পোয়াতি", "সন্তানসম্ভবা", "গর্ভধারণ", "বাচ্চা নেওয়ার চেষ্টা", "সন্তান নেওয়ার চেষ্টা", "দুধ খাওয়াই", "দুধ খাওয়াচ্ছি", "ব্রেস্টফিডিং", "গর্ভকালীন", "গর্ভাবস্থায়"],
    "pitted_scars": ["গর্ত", "ব্রণের গর্ত", "খাঁজ"],
}
for _concern, _words in BANGLA_KEYWORDS.items():
    PLAIN_TEXT_KEYWORDS[_concern] = PLAIN_TEXT_KEYWORDS[_concern] + [word for word in _words if word not in PLAIN_TEXT_KEYWORDS[_concern]]

NEXT_GOALS = {
    "acne":               "Once breakouts are controlled (week 6-8), your next goal is fading post-acne dark marks with Alpha Arbutin or Azelaic Acid.",
    "barrier_damage_acne": "After barrier repair (week 6-8), reassess whether acne persists. Many barrier-damage breakouts resolve on their own.",
    "pigmentation":       "After 8 weeks of brightening, you could add gentle exfoliation (Lactic Acid 5%) to speed up cell turnover — only if your skin has stayed calm throughout. Use it once a week at first, after a patch test; keep using sunscreen every day, and for a week after you stop.",
    "dullness":           "After glow is established (week 3), add antioxidant protection and consider an SPF upgrade.",
    "dryness":            "After barrier is repaired (week 4), gradually introduce Niacinamide — the safest first active.",
    # [REVIEW] Promised a 2% product that does not exist in the ingredient table and
    # that the routine builder cannot emit. Rewritten around what we actually recommend.
    "sensitivity":        "After 6 weeks of barrier repair, introduce Niacinamide 5% slowly — twice a week for the first fortnight, then every other day, then daily if your skin stays calm.",
    "dehydration":        "After hydration improves (week 2), assess remaining concerns — oiliness often reduces once dehydration resolves.",
    "oiliness":           "After oil control improves, evaluate whether acne or pigmentation needs targeting next.",
    # [REVIEW] Was: "add Retinol eye cream". Sending beginners to a retinoid on the
    # thinnest skin on the face, automatically, was not a good default.
    "dark_circles":       "If 6-8 weeks of caffeine has not shifted them, the cause is probably pigment or the shape of the socket rather than blood flow. Worth asking a dermatologist rather than buying a stronger cream.",
    "comedones":          "After comedones clear, switch to a maintenance BHA toner 2x per week to prevent recurrence.",
    # [REVIEW] Was a fixed escalation schedule with no reference to how skin responded.
    "aging":              "After 3 months, if your skin has tolerated retinol with no ongoing irritation, you can consider a step up in strength. Response matters more than the calendar — if you are still getting dryness or redness, stay where you are.",
}

MASK_DB = [

    # ── OILY AND ACNE MASKS ───────────────────────────────────────────────────

    {
        "name": "Multani Mitti Cooling Mask",
        "for_concerns": ["acne", "oiliness", "comedones"],
        "for_types": ["Oily", "Combination"],
        "avoid_if": ["Dry", "Dehydrated", "Sensitized", "Compromised Barrier", "sensitivity"],
        "ingredients": [
            "2 tablespoons Multani Mitti (Fuller's Earth)",
            "1 tablespoon rose water",
            "1 teaspoon aloe vera gel",
        ],
        "how_to_use": [
            "Mix all ingredients into a smooth paste.",
            "Apply a thin, even layer to clean dry skin.",
            "Leave on for 10 to 12 minutes — not until fully dry.",
            "Rinse with cool water using gentle circular motions.",
            "Follow immediately with moisturizer.",
        ],
        "frequency": "Once per week",
        "benefit": "Absorbs excess oil, unclogs pores, and cools inflamed acne skin.",
        "safe_level": "normal_only",
        "warning": "Take it off while it is still slightly damp. Letting clay dry hard and crack pulls water out of the skin and leaves the barrier worse than before — this is the most common mistake with Multani Mitti.",
    },

    {
        "name": "Neem and Turmeric Anti-Acne Mask",
        "for_concerns": ["acne", "comedones", "pigmentation"],
        "for_types": ["Oily", "Combination", "Normal"],
        "avoid_if": ["Sensitized", "Compromised Barrier"],
        "ingredients": [
            "1 teaspoon neem powder or 4-5 fresh neem leaves ground to paste",
            "A tiny pinch of turmeric (less than 1/8 teaspoon — turmeric stains)",
            "1 tablespoon plain yogurt (no flavoring)",
        ],
        "how_to_use": [
            "Mix all ingredients until smooth.",
            "Patch test on your jaw and wait 24 hours before using it on your face.",
            "Apply to clean skin avoiding the eye area.",
            "Leave on for 10 minutes.",
            "Rinse thoroughly with lukewarm water.",
            "Follow with moisturizer.",
        ],
        "frequency": "Once per week",
        "benefit": "Neem has antibacterial properties traditionally used for acne. Turmeric calms redness. Yogurt lactic acid gently brightens.",
        "safe_level": "normal_only",
        "warning": "Keep turmeric to a tiny pinch — more will stain your skin yellow for a day or two, and it stains fabric permanently. Neem can irritate skin that is already reactive, so patch test first.",
    },

    # ── DRY AND DEHYDRATION MASKS ─────────────────────────────────────────────

    {
        "name": "Honey and Oat Hydration Mask",
        "for_concerns": ["dryness", "dehydration", "sensitivity", "dullness"],
        "for_types": ["Dry", "Normal", "Combination", "Oily"],
        "avoid_if": [],
        "ingredients": [
            "1 tablespoon raw honey (unprocessed)",
            "2 tablespoons finely ground oats (blend rolled oats into powder)",
            "1 teaspoon plain whole milk yogurt",
        ],
        "how_to_use": [
            "Mix ingredients into a thick paste.",
            "Apply to clean damp skin in a gentle circular motion.",
            "Leave on for 15 minutes.",
            "Rinse with cool to lukewarm water.",
            "Follow with your regular moisturizer.",
        ],
        "frequency": "Once or twice per week",
        "benefit": "Honey is a natural humectant that draws moisture into skin. Oats soothe irritation and support the barrier.",
        "safe_level": "all",
        "warning": "Patch test if you have ever reacted to honey, oats or dairy. Otherwise this is one of the gentler options on the list.",
    },

    {
        "name": "Banana and Milk Nourishing Mask",
        "for_concerns": ["dryness", "dullness", "dehydration"],
        "for_types": ["Dry", "Normal"],
        "avoid_if": ["Oily"],
        "ingredients": [
            "Half a ripe banana, mashed smooth",
            "1 tablespoon full-fat milk",
            "1 teaspoon honey",
        ],
        "how_to_use": [
            "Mash banana until no lumps remain.",
            "Mix in milk and honey.",
            "Apply to clean skin.",
            "Leave on for 15 minutes.",
            "Rinse with cool water.",
        ],
        "frequency": "Once per week",
        "benefit": "Banana softens dry skin. Milk lactic acid brightens gently.",
        "safe_level": "all",
        "warning": "Skip this one if your skin is oily or breakout-prone — it is heavier than it looks. Rinse fully; leftover residue in the hairline is a common cause of forehead breakouts.",
    },

    # ── BRIGHTENING AND PIGMENTATION MASKS ───────────────────────────────────

    {
        "name": "Potato and Rose Water Brightening Mask",
        "for_concerns": ["pigmentation", "dullness", "dark_circles"],
        "for_types": ["Oily", "Combination", "Normal", "Dry"],
        "avoid_if": ["Sensitized"],
        "ingredients": [
            "2 tablespoons fresh potato juice (grate a small raw potato and squeeze the juice)",
            "1 tablespoon rose water",
            "1 teaspoon aloe vera gel",
        ],
        "how_to_use": [
            "Grate a small raw potato and press through a cloth to extract the juice.",
            "Mix potato juice, rose water and aloe vera together.",
            "Apply to clean skin or under-eye area with a cotton pad.",
            "Leave on for 15 minutes.",
            "Rinse with cool water.",
        ],
        "frequency": "Twice per week",
        # [REVIEW] The old text asserted a specific enzyme mechanism as established fact.
        # It is a traditional remedy with limited evidence; say so rather than dress it up.
        "benefit": "A traditional remedy used across South Asia for uneven tone and under-eye shadows. Cooling and gentle, though the evidence for it is mostly anecdotal.",
        "safe_level": "all",
        "warning": "Use the juice fresh and throw away what you do not use — potato juice spoils quickly. This is a mild, supportive treatment, not a replacement for sunscreen and a brightening serum.",
    },

    {
        "name": "Tomato and Sandalwood Glow Mask",
        "for_concerns": ["pigmentation", "dullness", "oiliness"],
        "for_types": ["Oily", "Combination", "Normal"],
        "avoid_if": ["Sensitized", "Dry", "Dehydrated"],
        "ingredients": [
            "1 tablespoon fresh tomato pulp (scoop from inside a ripe tomato)",
            "1 teaspoon sandalwood powder",
            "A few drops of rose water to adjust consistency",
        ],
        "how_to_use": [
            "Mix tomato pulp and sandalwood powder into a paste.",
            "Add rose water drops to reach a spreadable consistency.",
            "Patch test on your jaw first — tomato is acidic.",
            "Apply to clean skin.",
            "Leave on for 10 minutes, less if it tingles.",
            "Rinse with cool water.",
        ],
        "frequency": "Once per week",
        "benefit": "Tomato contains lycopene, an antioxidant. Sandalwood is traditionally used to soothe and cool the skin.",
        "safe_level": "normal_only",
        "warning": "Tomato is acidic enough to sting broken or reactive skin. Rinse immediately if it burns rather than tingles. Use at night or indoors — do not apply and then go out into the sun.",
    },

    # ── SOOTHING AND SENSITIVITY MASKS ───────────────────────────────────────

    {
        "name": "Aloe Vera and Cucumber Calm Mask",
        "is_fallback": True,   # E-11: shown when no mask matches (gentlest, safe_level=all, all types)
        "for_concerns": ["sensitivity", "dryness", "dehydration", "dullness"],
        "for_types": ["Oily", "Combination", "Normal", "Dry"],
        "avoid_if": [],
        "ingredients": [
            "2 tablespoons fresh aloe vera gel (from the plant leaf if possible)",
            "1 tablespoon fresh cucumber juice (grate and squeeze)",
            "1 teaspoon plain cold yogurt",
        ],
        "how_to_use": [
            "Extract fresh aloe gel from a leaf or use pure store-bought gel.",
            "Grate cucumber and press to extract juice.",
            "Mix all three ingredients.",
            "Apply to clean skin.",
            "Leave on for 15 to 20 minutes.",
            "Rinse with cool water.",
        ],
        "frequency": "Twice per week",
        "benefit": "Aloe vera calms redness and supports the skin barrier. Cucumber cools and reduces the look of inflammation.",
        "safe_level": "all",
        "warning": "The gentlest mask on this list. If you cut aloe from the plant yourself, let the yellow sap drain off first and rinse the gel — that sap is the part that irritates.",
    },

    # ── ANTI-AGING MASKS ─────────────────────────────────────────────────────

    {
        # [REVIEW] Lemon juice removed entirely. Lemon on skin is phototoxic and causes
        # real chemical burns in sunlight (phytophotodermatitis). It also directly
        # contradicted our own pigmentation avoid-list, which warns against citrus.
        # The mask works without it.
        "name": "Egg White and Honey Firming Mask",
        "for_concerns": ["aging", "oiliness", "dullness"],
        "for_types": ["Oily", "Normal", "Combination"],
        "avoid_if": ["Sensitized", "Dry"],
        "ingredients": [
            "1 egg white (separate from yolk carefully)",
            "1 teaspoon raw honey",
        ],
        "how_to_use": [
            "Whisk egg white until slightly foamy.",
            "Mix in honey.",
            "Apply to clean skin in upward strokes.",
            "Leave on for 15 minutes — the mask will feel tight as it dries.",
            "Rinse thoroughly with lukewarm water.",
            "Wash your hands and any bowl that touched raw egg.",
        ],
        "frequency": "Once per week",
        "benefit": "Egg white temporarily tightens the look of pores. Honey moisturizes and adds antioxidants.",
        "safe_level": "normal_only",
        "warning": "The tightening is temporary and cosmetic — it lasts an hour or two, not longer. Skip entirely if you have an egg allergy. Some recipes online add lemon juice to this mask: do not. Lemon on skin reacts with sunlight and can cause a real burn that leaves a mark for months.",
    },

    {
        "name": "Oat and Yogurt Anti-Aging Mask",
        "for_concerns": ["aging", "dryness", "dullness", "sensitivity"],
        "for_types": ["Dry", "Normal", "Combination"],
        "avoid_if": [],
        "ingredients": [
            "2 tablespoons finely ground oats",
            "2 tablespoons plain full-fat yogurt",
            "1 teaspoon raw honey",
        ],
        "how_to_use": [
            "Mix all ingredients to a smooth paste.",
            "Apply to clean skin.",
            "Leave on for 15 minutes.",
            "Rinse gently with cool water.",
            "Follow with moisturizer.",
        ],
        "frequency": "Once or twice per week",
        "benefit": "Yogurt lactic acid gently resurfaces without irritation. Oats soothe while supporting barrier strength.",
        "safe_level": "all",
        "warning": "Gentle enough for mature or sensitive skin. Patch test if dairy has irritated you before.",
    },
]

GOALS_DB = {

    "glow": {
        "label": "Natural Glow",
        "key": "glow",
        "requires_stable": ["sensitivity", "barrier_damage_acne"],
        # [REVIEW] All phase3_ingredients across this file now use exact Ingredient
        # labels, so the result page can name them consistently. (Product matching
        # now uses the engine's ingredient_keys, not these labels: E-4.)
        "phase3_ingredients": ["Vitamin C 10%", "Niacinamide 5%", "Lactic Acid 5%"],
        "roadmap_text": (
            "A natural glow comes from good hydration, regular gentle exfoliation, and antioxidant protection. "
            "Your routine already starts building this from Phase 1 with barrier repair and hydration. "
            "In Phase 3, Vitamin C and gentle exfoliation are added to amplify the glow effect."
        ),
        "naturally_supported_by": ["dullness", "dehydration"],
    },

    "glass_skin": {
        "label": "Glass Skin",
        "key": "glass_skin",
        "requires_stable": ["acne", "sensitivity", "barrier_damage_acne", "comedones"],
        # [REVIEW] "Snail Mucin" had no Ingredient row, so it could never match a
        # product. Replaced with Centella, which does.
        "phase3_ingredients": ["Hyaluronic Acid", "Centella Asiatica (Cica)", "Squalane"],
        "roadmap_text": (
            "Glass skin is the result of deep, consistent hydration and a completely intact skin barrier. "
            "It cannot be achieved over active acne or a compromised barrier — the surface texture will not be clear. "
            "Phase 1 and 2 build the barrier and clear congestion. "
            "Phase 3 introduces layered hydration and a sealing oil that creates the glass-like finish. "
            "Worth saying plainly: much of what you see online is lighting, makeup and editing. "
            "Healthy, hydrated skin is the real target."
        ),
        "naturally_supported_by": ["dehydration", "dryness", "sensitivity"],
    },

    "pore_minimizing": {
        "label": "Smaller-Looking Pores",
        "key": "pore_minimizing",
        "requires_stable": ["acne"],
        "phase3_ingredients": ["Niacinamide 5%", "Salicylic Acid 1-2%"],
        "roadmap_text": (
            "Pore size is largely genetic — nothing shrinks a pore permanently. What changes is how visible they are, "
            "and pores look smaller when they are not packed with sebum. "
            "Niacinamide in Phase 2 already starts this by regulating oil. "
            "Phase 3 maintains it with a BHA toner used twice a week as upkeep, not daily."
        ),
        "naturally_supported_by": ["oiliness", "comedones", "acne"],
    },

    "even_tone": {
        "label": "Even Skin Tone",
        "key": "even_tone",
        "requires_stable": ["sensitivity", "barrier_damage_acne"],
        "phase3_ingredients": ["Tranexamic Acid 3-5%", "Alpha Arbutin 2%", "Vitamin C 10%"],
        "roadmap_text": (
            "Even tone means reducing melanin overproduction and clearing existing dark marks — evening out patchiness, "
            "not changing your natural skin colour. "
            "SPF every morning is the most important step. Without it, brightening ingredients cannot win against the sun. "
            "The brightening actives introduced in Phase 2 already serve this goal, and Phase 3 can combine two if your skin tolerates it. "
            "Avoid any cream promising fast whitening — unregulated products in this category have been found to contain mercury and high-dose hydroquinone."
        ),
        "naturally_supported_by": ["pigmentation", "dullness"],
    },

    "anti_aging": {
        "label": "Anti-Aging Prevention",
        "key": "anti_aging",
        "requires_stable": ["sensitivity"],
        "phase3_ingredients": ["Retinol 0.025-0.1%", "Peptides", "Vitamin C 10%"],
        "roadmap_text": (
            "The best anti-aging step is sunscreen every single morning — it is already in your Phase 1 routine and it "
            "outperforms every serum in this list. "
            "In Phase 3, Retinol is introduced if your skin is stable and tolerating actives. "
            "Start at 0.025% twice a week. Increase only when your skin has gone a full month without irritation, not on a fixed schedule. "
            "Peptides can be added alongside for collagen support. "
            "Retinol is not suitable during pregnancy or breastfeeding."
        ),
        "naturally_supported_by": ["aging", "dullness", "pigmentation"],
    },

    "hydration_plump": {
        "label": "Plump and Hydrated Look",
        "key": "hydration_plump",
        "requires_stable": [],
        "phase3_ingredients": ["Hyaluronic Acid", "Glycerin", "Ceramides", "Squalane"],
        "roadmap_text": (
            "Plump hydrated skin starts in Phase 1 — the entire barrier repair phase is building this foundation. "
            "This goal has no blocking concerns. "
            "Phase 3 can add squalane at night if your skin is dry; skip it if your skin is oily."
        ),
        "naturally_supported_by": ["dryness", "dehydration"],
    },

    "acne_scar_fade": {
        "label": "Fade Acne Scars and Marks",
        "key": "acne_scar_fade",
        "requires_stable": ["acne", "barrier_damage_acne"],
        "phase3_ingredients": ["Azelaic Acid 10%", "Alpha Arbutin 2%", "Niacinamide 5%"],
        "roadmap_text": (
            "Flat brown or red marks left behind by old spots will fade, and this routine speeds that up. "
            "Pitted or indented scars are a different thing — those are texture damage and creams will not fill them. "
            "That needs a dermatologist and an in-clinic treatment. "
            "You also cannot fade marks while new breakouts are still forming, so Phase 2 clears active acne first."
        ),
        "naturally_supported_by": ["acne", "pigmentation"],
    },

    "oil_control": {
        "label": "Control Oiliness Throughout the Day",
        "key": "oil_control",
        "requires_stable": ["sensitivity"],
        "phase3_ingredients": ["Zinc PCA", "Niacinamide 5%"],
        "roadmap_text": (
            "Long-term oil control comes from consistent sebum regulation, not from stripping the skin. "
            "Over-washing is the single most common cause of worse oiliness — skin compensates for what you remove. "
            "Niacinamide in Phase 2 already begins this work, and Phase 3 can add Zinc PCA alongside it. "
            "In Bangladesh's humidity, blotting paper during the day does more than another cleanse."
        ),
        "naturally_supported_by": ["oiliness", "acne", "comedones"],
    },
}


CONTENT = {
    "INGREDIENT_DB": INGREDIENT_DB,
    "CONCERN_TIMELINES": CONCERN_TIMELINES,
    "CONFLICT_PAIRS": CONFLICT_PAIRS,
    "AVOID_MAP": AVOID_MAP,
    "PLAIN_TEXT_KEYWORDS": PLAIN_TEXT_KEYWORDS,
    "NEXT_GOALS": NEXT_GOALS,
    "MASK_DB": MASK_DB,
    "GOALS_DB": GOALS_DB,
}

# Rows a content review removed. `--update` deactivates them, so an old database
# ends up with exactly the content above. Each entry mirrors the RETIRED list of
# the data migration that removed it; add to this list, never edit history.
RETIRED = merge_retired(
    # September 2026 review (migration 0004).
    {
        "conflict_pairs": [("acne", "dryness"), ("dryness", "pigmentation")],
        "keywords": [("acne", "spot"), ("comedones", "pore"), ("pigmentation", "mark")],
        "avoid": [
            ("aging", "Skipping SPF"),
            ("pigmentation", "Citrus oils on skin (phototoxic)"),
            ("sensitivity", "Essential oils (lemon, peppermint)"),
        ],
    },
    # E-13 whole-word keywords (migration 0007).
    {"keywords": [("dehydration", "dehydrat"), ("sensitivity", "irritat")]},
    # E-15 pregnancy keywords leave red_flag (migration 0009).
    {"keywords": [("red_flag", "melasma pregnancy"), ("red_flag", "pregnant"), ("red_flag", "pregnancy"), ("red_flag", "breastfeeding")]},
)


class Command(BaseCommand):
    help = (
        "Load the skin engine's content into the database. By default only missing rows are created. "
        "--update also updates existing rows by key and deactivates retired rows; add --dry-run to see "
        "what --update would change without writing anything."
    )

    def add_arguments(self, parser):
        parser.add_argument("--update", action="store_true", help="Update existing rows to the current content and retire removed rows.")
        parser.add_argument("--dry-run", action="store_true", help="With --update: list the changes, then roll them back.")

    def handle(self, *args, **options):
        if options.get("dry_run") and not options.get("update"):
            raise CommandError("--dry-run only works together with --update.")
        if options.get("update"):
            self._update(dry_run=options.get("dry_run", False))
            return

        self.stdout.write("Loading initial skin data...")

        self._load_ingredients()
        self._load_timelines()
        self._load_conflict_pairs()
        self._load_avoid_map()
        self._load_keywords()
        self._load_next_goals()
        self._load_masks()
        self._load_goals()
        # I18N-2: Bangla next to each English text; an admin's Bangla edit is kept.
        fill_bangla(lambda name: getattr(skin_models, name), BANGLA_CONTENT)
        # IC-1/IC-2 after the Bangla fill, as in the data migrations, so a migrated and a fresh database match.
        self._load_ingredient_knowledge(only_if_missing=True)
        load_safety(skin_models.SafetySubstance, skin_models.BannedProduct, skin_models.Ingredient)
        # IC-8: product categories (data, D1) and the children's (under 3) rules; missing rows only.
        load_categories(skin_models.ProductCategory)
        load_child_rules(skin_models.ChildSafetyRule)
        # IC-9: the medicine entries (topical steroids sold in Bangladesh, from MedEx); missing rows only.
        load_medicines(skin_models.MedicineProduct)
        # IC-11: both sides for the common actives; empty fields only, so an admin's edit is kept.
        load_both_sides(skin_models.Ingredient)
        # F1: the My Shelf clash rules (PROVISIONAL); missing rows only.
        load_clash_rules(skin_models.ClashRule)

        clear_all_caches()
        self.stdout.write(self.style.SUCCESS("Done. Verify at /admin/."))

    def _load_ingredient_knowledge(self, only_if_missing):
        """IC-1: the checker's ~800 ingredients (skin.ingredient_data). By default only into a database without them,
        so an admin's edits are kept; --update reloads them."""
        Ingredient = skin_models.Ingredient
        if only_if_missing and Ingredient.objects.filter(is_routine=False).exists():
            return None
        return load_knowledge(Ingredient, skin_models.IngredientAlias, skin_models.IngredientFlag)

    def _update(self, dry_run):
        with transaction.atomic():
            changes = sync_content(lambda name: getattr(skin_models, name), CONTENT, RETIRED)
            loaded = self._load_ingredient_knowledge(only_if_missing=False)
            added = load_safety(skin_models.SafetySubstance, skin_models.BannedProduct, skin_models.Ingredient)
            if added:
                changes.append(f"safety lists: {added} row(s) added")
            for label, count in (("product categories", load_categories(skin_models.ProductCategory)),
                                 ("children's rules", load_child_rules(skin_models.ChildSafetyRule)),
                                 ("medicine entries", load_medicines(skin_models.MedicineProduct)),
                                 ("both-sides texts (ingredients)", load_both_sides(skin_models.Ingredient)),
                                 ("clash rules (My Shelf)", load_clash_rules(skin_models.ClashRule))):
                if count:
                    changes.append(f"{label}: {count} row(s) added")
            if loaded and loaded[0]:
                changes.append(f"ingredient checker: {loaded[0]} ingredient(s) added")
            # Bangla already there (a reviewer's edit) is kept; changed English blanks its
            # Bangla first (skin/apps.py), so new English gets the new Bangla here.
            changes += fill_bangla(lambda name: getattr(skin_models, name), BANGLA_CONTENT)
            if dry_run:
                transaction.set_rollback(True)
        for line in changes:
            self.stdout.write(f"  {line}")
        if dry_run:
            self.stdout.write(self.style.WARNING(f"Dry run: {len(changes)} change(s) found, nothing written."))
            return
        clear_all_caches()
        self.stdout.write(self.style.SUCCESS(f"Content updated: {len(changes)} change(s)."))

    def _load_ingredients(self):
        created = skipped = 0
        for key, data in INGREDIENT_DB.items():
            _, was_created = Ingredient.objects.get_or_create(
                key=key,
                defaults={
                    "label": data["label"],
                    "why": data["why"],
                    "targets": ",".join(data["targets"]),
                    "sensitivity_safe": data["sensitivity_safe"],
                    "dehydrated_safe": data["dehydrated_safe"],
                    # [REVIEW] Two new fields. Both require a migration on Ingredient:
                    #   pregnancy_safe = models.BooleanField(default=True)
                    #   caution        = models.TextField(blank=True, default="")
                    "pregnancy_safe": data["pregnancy_safe"],
                    "caution": data.get("caution", ""),
                    "phase_min": data["phase_min"],
                    "product_type": data["product_type"],
                    "time": data["time"],
                },
            )
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(
            f"  Ingredients: {created} created, {skipped} skipped"
        )

    def _load_timelines(self):
        created = skipped = 0
        for key, data in CONCERN_TIMELINES.items():
            _, was_created = ConcernTimeline.objects.get_or_create(
                concern_key=key,
                defaults={
                    "weeks": data["weeks"],
                    "popup_text": data["popup"],
                    "purge_warning": data["purge_warning"],
                },
            )
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(
            f"  Concern Timelines: {created} created, {skipped} skipped"
        )

    def _load_conflict_pairs(self):
        created = skipped = 0
        for concern_a, concern_b in CONFLICT_PAIRS:
            _, was_created = ConflictPair.objects.get_or_create(
                concern_a=concern_a,
                concern_b=concern_b,
            )
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(
            f"  Conflict Pairs: {created} created, {skipped} skipped"
        )

    def _load_avoid_map(self):
        created = skipped = 0
        for concern_key, items in AVOID_MAP.items():
            for ingredient_name in items:
                _, was_created = AvoidIngredient.objects.get_or_create(
                    concern_key=concern_key,
                    ingredient_name=ingredient_name,
                )
                created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(
            f"  Avoid Ingredients: {created} created, {skipped} skipped"
        )

    def _load_keywords(self):
        created = skipped = 0
        for concern_key, keywords in PLAIN_TEXT_KEYWORDS.items():
            for keyword in keywords:
                _, was_created = PlainTextKeyword.objects.get_or_create(
                    concern_key=concern_key,
                    keyword=keyword,
                )
                created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(
            f"  Plain Text Keywords: {created} created, {skipped} skipped"
        )

    def _load_next_goals(self):
        created = skipped = 0
        for concern_key, goal_text in NEXT_GOALS.items():
            _, was_created = NextGoal.objects.get_or_create(
                concern_key=concern_key,
                defaults={"goal_text": goal_text},
            )
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(f"  Next Goals: {created} created, {skipped} skipped")

    def _load_masks(self):
        created = skipped = 0
        for mask_data in MASK_DB:
            mask, was_created = FaceMask.objects.get_or_create(
                name=mask_data["name"],
                defaults={
                    "benefit": mask_data["benefit"],
                    "frequency": mask_data["frequency"],
                    "warning": mask_data.get("warning", ""),
                    "for_types": ",".join(mask_data["for_types"]),
                    "for_concerns": ",".join(mask_data["for_concerns"]),
                    "avoid_if": ",".join(mask_data["avoid_if"]),
                    "safe_level": mask_data["safe_level"],
                    "is_fallback": mask_data.get("is_fallback", False),
                },
            )
            if was_created:
                self._create_mask_children(mask, mask_data)
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(f"  Face Masks: {created} created, {skipped} skipped")

    def _load_goals(self):
        created = skipped = 0
        for goal_key, goal_data in GOALS_DB.items():
            goal, was_created = SkinGoal.objects.get_or_create(
                key=goal_key,
                defaults={
                    "label": goal_data["label"],
                    "roadmap_text": goal_data["roadmap_text"],
                    "requires_stable": ",".join(
                        goal_data["requires_stable"]
                    ),
                    "naturally_supported_by": ",".join(
                        goal_data["naturally_supported_by"]
                    ),
                },
            )
            if was_created:
                self._create_goal_children(goal, goal_data)
            created, skipped = self._count(created, skipped, was_created)
        self.stdout.write(f"  Skin Goals: {created} created, {skipped} skipped")

    @staticmethod
    def _create_mask_children(mask, mask_data):
        for order, text in enumerate(mask_data["ingredients"]):
            FaceMaskIngredient.objects.create(
                mask=mask,
                text=text,
                order=order,
            )
        for order, text in enumerate(mask_data["how_to_use"]):
            FaceMaskStep.objects.create(mask=mask, text=text, order=order)

    @staticmethod
    def _create_goal_children(goal, goal_data):
        for order, text in enumerate(goal_data["phase3_ingredients"]):
            SkinGoalIngredient.objects.create(
                goal=goal,
                text=text,
                order=order,
            )

    @staticmethod
    def _count(created, skipped, was_created):
        if was_created:
            return created + 1, skipped
        return created, skipped + 1
