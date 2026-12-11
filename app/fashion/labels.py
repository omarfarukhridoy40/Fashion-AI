"""FA-2: the user-facing labels for the Fashion keys, wrapped for translation."""

from django.utils.translation import gettext_lazy as _

GENDER = {"women": _("Women's clothing"), "men": _("Men's clothing")}
PERSONA = {
    "student": _("Student"),
    "office_men": _("Office worker (men)"),
    "office_women": _("Office worker (women)"),
    "creative": _("Creative or casual work"),
    "modest": _("Modest dress or hijab"),
    "homemaker": _("Homemaker"),
    "traveller": _("Frequent traveller"),
}
OCCASION = {
    "everyday": _("Everyday"),
    "office": _("Office"),
    "wedding": _("Weddings and gaye holud"),
    "eid": _("Eid"),
    "pohela_boishakh": _("Pohela Boishakh"),
    "funeral": _("Funerals and days of mourning"),
}
BUDGET = {"budget": _("Budget"), "mid": _("Mid-range"), "premium": _("Premium")}
MODESTY = {"regular": _("No particular preference"), "modest": _("Modest: covers arms and legs"), "hijab": _("Hijab-friendly")}
CITY = {
    "dhaka": _("Dhaka"), "chattogram": _("Chattogram"), "khulna": _("Khulna"), "rajshahi": _("Rajshahi"),
    "sylhet": _("Sylhet"), "barishal": _("Barishal"), "rangpur": _("Rangpur"), "mymensingh": _("Mymensingh"),
    "other": _("Somewhere else"),
}
UNIT = {"in": _("Inches"), "cm": _("Centimetres")}
SHAPE_METHOD = {"measure": _("I'll enter my measurements"), "pick": _("I'll pick a silhouette")}

# RS-4b §3: depth bands with Monk Skin Tone swatches. "Wheatish" is the
# everyday local word (owner question RS-4b Q1).
DEPTH = {"light": _("Light"), "wheatish": _("Wheatish"), "medium": _("Medium"), "tan": _("Tan or brown"), "deep": _("Deep")}
DEPTH_SWATCH = {"light": "#EADABA", "wheatish": "#D7BD96", "medium": "#BC9A73", "tan": "#A07E56", "deep": "#604134"}
UNDERTONE = {"warm": _("Warm"), "neutral": _("Neutral"), "cool": _("Cool")}
CLOTH_TEST = {"warm": _("Off-white or cream looks better"), "cool": _("Pure white looks better"), "not_sure": _("Not sure")}
METAL_TEST = {"warm": _("Gold looks better"), "cool": _("Silver looks better"), "not_sure": _("Not sure")}

# Neutral names (no fruit or object names; RS-4a open question).
SHAPE = {
    "w_hourglass": _("Hourglass"),
    "w_bottom_hourglass": _("Hourglass, fuller hips"),
    "w_top_hourglass": _("Hourglass, fuller bust"),
    "w_spoon": _("Curved hips just below the waist"),
    "w_triangle": _("Fuller hips"),
    "w_inverted_triangle": _("Broader shoulders"),
    "w_rectangle": _("Straight"),
    "w_oval": _("Fuller middle"),
    "w_diamond": _("Fuller middle, narrower shoulders and hips"),
    "w_unclassified": _("No clear match"),
    "m_trapezoid": _("Gentle taper"),
    "m_inverted_triangle": _("Broad shoulders, narrow waist"),
    "m_rectangle": _("Straight"),
    "m_triangle": _("Fuller hips"),
    "m_oval": _("Fuller middle"),
}
SHAPE_NOTE = {
    "measured": _("Your closest match from your measurements. Small changes in where the tape sits can change it, "
                  "so if it doesn't look like you, pick a silhouette instead."),
    "picked": _("You picked this silhouette."),
    "unclassified": _("Your measurements don't clearly match one shape. Pick the silhouette that looks most like you."),
}
SHAPE_SOURCE = {"measured": _("From your measurements"), "picked": _("You picked this silhouette")}
GARMENT = {
    "tops": _("Tops"), "bottoms": _("Bottoms"), "kurta_kameez": _("Kurta and kameez"), "saree": _("Saree"),
    "trousers": _("Trousers"), "panjabi": _("Panjabi"), "jacket": _("Jacket"),
}
MEASUREMENT = {
    "bust": _("Bust"), "chest": _("Chest"), "waist": _("Waist"), "high_hip": _("High hip"), "hip": _("Hip"),
    "shoulder": _("Shoulder width"),
}
# RS-4a §5.3.
MEASUREMENT_HINT = {
    "bust": _("Wear a non-padded bra. Wrap the tape around the fullest part of your bust and across your shoulder blades, level all round."),
    "chest": _("Lift your arms, wrap the tape under them around the fullest part of your chest, then lower your arms and read."),
    "waist": _("Find your narrowest point, usually 2-3 cm above your navel. Measure there, relaxed, without pulling in your stomach."),
    "high_hip": _("Optional. Measure about 8-10 cm (3-4 in) below your waist, across the top of your hip bones, keeping the tape level."),
    "hip": _("Stand with feet together. Measure around the fullest part of your bottom, usually 18-23 cm (7-9 in) below your waist."),
    "shoulder": _("Optional. Ask someone to measure across your back, from the bony tip of one shoulder to the other."),
}


def choices(mapping):
    return list(mapping.items())


# FA-9.
SEASON = {"winter": _("Winter"), "summer": _("Summer"), "monsoon": _("Monsoon")}
SEASON_MONTHS = {"winter": _("November to February"), "summer": _("March to May"), "monsoon": _("June to October")}
CATEGORY = {
    "top": _("Tops"), "bottom": _("Bottoms"), "traditional": _("Traditional wear"), "outer": _("Layers and outerwear"),
    "accessory": _("Accessories"), "footwear": _("Footwear"), "rain": _("Rain gear"),
}


# FA-10.
SUIT_GROUP = {
    "cut": _("Cut"), "breasting": _("Front"), "buttons": _("Buttons"), "lapel": _("Lapel"), "lapel_width": _("Lapel width"),
    "vents": _("Back vents"), "pockets": _("Pockets"), "trouser_break": _("Trouser length (break)"), "trouser_rise": _("Trouser rise"),
    "pieces": _("Pieces"),
}
SHOE_COLOUR = {"black": _("black"), "dark_brown": _("dark brown"), "burgundy": _("burgundy"), "tan": _("tan")}
SHOE_STYLE = {"oxford": _("oxford"), "derby": _("derby"), "monk": _("monk strap"), "loafer": _("loafer")}
SUIT_GARMENT = {"all": _("You"), "jacket": _("Jacket"), "trousers": _("Trousers"), "waistcoat": _("Waistcoat")}
COLOUR_FIT = {"best": _("Suits your skin tone"), "ok": _("Fine"), "avoid": _("Less flattering for your skin tone")}
SHEET_TITLE = _("Tailor sheet")
SHEET_CHOICES = _("Style")
SHEET_CLOTH = _("Cloth")
SHEET_MEASUREMENTS = _("Measurements")
SHEET_REMEASURE = _("Tailor: please re-measure. These are home measurements.")
SHEET_SHOES = _("Shoes and belt (belt colour = shoe colour)")
SHEET_BUY = _("Cloth to buy (150 cm wide)")
SHEET_BLANK = _("Blank lines: please measure at the shop.")

# FA-11.
SHOE_COLOUR.update({
    "brown": _("brown"), "navy": _("navy"), "white": _("white"), "grey": _("grey"), "beige": _("beige"), "gold": _("gold"),
    "silver": _("silver"), "nude": _("nude"),
})
SHOE_KIND = {"formal": _("Formal"), "casual": _("Casual")}
SHOE_ALL = _("All")
