"""
IC-10: the sunscreen coach (run-sprint-10.md IC-10, research F8; owner decisions N-15 calm and N-16 both sides).

Pure: no models, no database. The rows come in from skin.db_access through skin.ingredients.service.

How much (every number has a source; each checked on the source page on 12 Dec 2026, healthcare review follow-up):
- The SPF is tested at 2 mg of sunscreen on each cm2 of skin (EU Commission Recommendation 2006/647/EC, recital 14, which
  also says that if the amount is halved, protection may fall by as much as two-thirds).
- Face 565 cm2 and neck 320 cm2: the EU's Scientific Committee on Consumer Safety's default skin areas for a face cream
  and a face cream also applied on the neck (SCCS Notes of Guidance, 12th revision, SCCS/1647/22, Table 4, from Bremmer
  et al. 2006; the rows read "Face cream 565" and "(+applied on neck) 320"). 2 mg x 885 cm2 = 1.77 g for the face and
  neck, shown as "about 1.8 g".
Reviewed by the healthcare-reviewer (12 Dec 2026): NOT_ALL, REAPPLY, TOO_LITTLE (recital 14 confirmed on EUR-Lex), the cost
formula and the 320 cm2 neck figure. Still PROVISIONAL: TWO_FINGERS, MIDDAY, MAY_DO_TINTED (the AAD page names dark spots
and visible light, not melasma). Every text still goes to the dermatologist after the soft launch (N-15).

Cost per day (one application a day at 1.77 g): days = the size divided by 1.77 g, rounded DOWN; taka a day = the lowest
price seen divided by those days, rounded UP. Both roundings make the figure a true "at least". No size or no price: no
figure. A missing number is never estimated.

Size from the product's variant text: g and ml are treated alike (a sunscreen is close to 1 g per ml); oz is converted
(1 oz = 28.35 g, 1 fl oz = 29.57 ml, rounded down to 0.1). We give up (None) on anything unclear: no unit, two different
metric sizes ("100ml/160ml"), packs and counts ("2 x 50 ml", "8gm (3 pcs)", "(1 sheet)"), ranges, or any other word.
A metric size with its oz equivalent ("30 ml / 1 fl oz", "1.19 oz (34 g)") uses the metric size.
"""

import re
from decimal import ROUND_DOWN, Decimal

from django.utils.translation import gettext_noop

TEST_MG_PER_CM2 = 2
FACE_CM2, NECK_CM2 = 565, 320
GRAMS_PER_DAY = Decimal(TEST_MG_PER_CM2 * (FACE_CM2 + NECK_CM2)) / 1000          # 1.77 g
GRAMS_SHOWN = "1.8"
OZ_G, FL_OZ_ML = Decimal("28.35"), Decimal("29.57")

SOURCES = {
    "eu": ("EU Commission Recommendation 2006/647/EC", "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32006H0647"),
    "sccs": ("SCCS Notes of Guidance, 12th revision (Table 4)",
             "https://health.ec.europa.eu/publications/sccs-notes-guidance-testing-cosmetic-ingredients-and-their-safety-evaluation-12th-revision_en"),
    "cancer_council": ("Cancer Council Australia",
                       "https://www.cancer.org.au/cancer-information/causes-and-prevention/sun-safety/preventing-skin-cancer/how-to-apply-sunscreen"),
    "aad": ("American Academy of Dermatology",
            "https://www.aad.org/public/everyday-care/sun-protection/shade-clothing-sunscreen/how-to-apply-sunscreen"),
    "bmj": ("Taylor and Diffey, BMJ 2002", "https://pmc.ncbi.nlm.nih.gov/articles/PMC1123459"),
    "who": ("World Health Organization", "https://www.who.int/news-room/q-a-detail/radiation-protecting-against-skin-cancer"),
}

# The texts (N-15: "about", "at least", no commands and nothing that shames using less; N-16: both sides, with sources).
TITLE = gettext_noop("Sunscreen: how much, and the cost")
AMOUNT = gettext_noop("For the face and neck, about %(grams)s g each time. That is the amount the SPF is tested with (2 mg on "
                      "each square centimetre of skin) over an average adult's face and neck (about %(area)s square centimetres).")
# L11: Cancer Council Australia's page says "5mL (approximately one teaspoon) for each arm, leg, body front, body back and
# face (including neck and ears)"; it does not say "at least" or why, so the line says only that.
GENEROUS = gettext_noop("Cancer Council Australia's everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears.")
# H2: AAD "When applying sunscreen to your face, use at least 1 teaspoon (about the amount needed to cover the length of your
# index and middle fingers)"; Taylor and Diffey (BMJ 2002) give "two fingers" for each of 11 body areas, the first being
# "Head, neck, and face", at about the 2 mg/cm2 test dose.
TWO_FINGERS = gettext_noop("Two finger-lengths: a line of sunscreen along the index and middle fingers. The American Academy of "
                           "Dermatology suggests at least 1 teaspoon for the face, about this amount. The doctors who first "
                           "described the guide used it for the head, face and neck together.")
DRAWING = gettext_noop("A drawing of two fingers, each with a line of sunscreen along its length.")
MAY_DO_TITLE = gettext_noop("What it may do")
MAY_DO = gettext_noop("Sunscreen helps protect the skin against sunburn, skin cancer and early skin ageing.")
# H6: AAD "a tinted sunscreen with iron oxide, you better protect your skin from developing dark spots" and "Iron oxide
# protects your skin from the sun's visible light". Melasma is not named there: PROVISIONAL.
MAY_DO_TINTED = gettext_noop("A tinted sunscreen with iron oxides also blocks some visible light, which can help keep dark patches such as "
                             "melasma from darkening.")
TO_KNOW_TITLE = gettext_noop("What to know")
TOO_LITTLE = gettext_noop("With less than the tested amount, the protection is much lower than the SPF on the label: if the "
                          "amount is halved, protection may fall by as much as two-thirds.")
NOT_ALL = gettext_noop("It delays sunburn but does not block all UV.")
TIPS_TITLE = gettext_noop("Tips")
REAPPLY = gettext_noop("Outdoors, put it on again about every 2 hours, and after sweating or swimming.")
# H3: WHO "The sun's UV rays are the strongest two hours before to two hours after solar noon." (no "hot days"; the page
# does not mention clouds, so neither does the line).
MIDDAY = gettext_noop("The sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in "
                      "Bangladesh.")
SOURCES_LABEL = gettext_noop("Sources:")
COST_TITLE = gettext_noop("Cost per day")
COST = gettext_noop("Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the tested amount ≈ at least Tk %(per_day)s a day")
COST_RANGE = gettext_noop("Seen at Tk %(low)s to %(high)s; the cost per day uses the lowest price.")
COST_BASIS = gettext_noop("Once a day on the face and neck, at about %(grams)s g. Putting it on again outdoors uses more.")
LIST_LINK = gettext_noop("All sunscreens by cost per day")
LIST_TITLE = gettext_noop("Sunscreens by cost per day")
LIST_INTRO = gettext_noop("Sunscreens whose size and price we know, the lowest cost per day first. This is a list, not a "
                          "suggestion: each product's own page has its notes.")
LIST_PRICES = gettext_noop("Prices as seen at shops when checked; they change.")
LIST_EMPTY = gettext_noop("No sunscreen has a known size and price yet.")
ROW_COST = gettext_noop("at least Tk %(per_day)s a day")
# The list's short label where the product page has only a headline (IC-8c gives partial and no_list no label).
ROW_LEVEL_LABELS = {"no_list": gettext_noop("No ingredient list yet"), "partial": gettext_noop("List partly checked")}
ROW_DAYS = gettext_noop("Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days")

_METRIC = re.compile(r"(\d+(?:\.\d+)?)\s*(ml|gms|gm|grams|gram|g)(?![a-z])")
_OZ = re.compile(r"(\d+(?:\.\d+)?)\s*(fl\.?\s*oz|oz)\.?(?![a-z])")
_UNITS = {"ml": "ml", "g": "g", "gm": "g", "gms": "g", "gram": "g", "grams": "g"}


def parse_size(variant):
    """The pack size from a variant text: (Decimal amount, "g" or "ml"), or None when it isn't clear (see the module doc)."""
    text = str(variant or "").strip().casefold()
    if not text or len(text) > 60:
        return None
    metric = [(Decimal(n), _UNITS[u]) for n, u in _METRIC.findall(text)]
    ounces = [(Decimal(n), "ml" if u.startswith("fl") else "g") for n, u in _OZ.findall(text)]
    rest = _OZ.sub(" ", _METRIC.sub(" ", text))
    if re.sub(r"[\s/().]", "", rest):        # a count, a pack, a range, another unit or any other word
        return None
    if len(set(metric)) > 1 or (not metric and len(set(ounces)) != 1):
        return None
    if metric:
        amount, unit = metric[0]
    else:
        amount, unit = ounces[0]
        amount = (amount * (FL_OZ_ML if unit == "ml" else OZ_G)).quantize(Decimal("0.1"), rounding=ROUND_DOWN)
    return (amount, unit) if amount > 0 else None


def cost_per_day(price, size):
    """{"days", "per_day"} for one application a day at GRAMS_PER_DAY, or None without a price, a size or a full day."""
    if not price or price <= 0 or not size:
        return None
    days = int(size[0] // GRAMS_PER_DAY)
    if days < 1:
        return None
    return {"days": days, "per_day": -(-int(price) // days)}


def amount_text(amount):
    """50 -> "50", 29.5 -> "29.5" (no trailing zeros)."""
    return format(amount.normalize(), "f")
