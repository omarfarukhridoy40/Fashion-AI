"""
FA-11 shoes guide rules (docs/research/RS-4e-shoes.md). Pure functions: no models;
content comes in as plain dicts from db_access.get_shoe_content().
"""

KINDS = ("formal", "casual")
TIERS = ("budget", "mid", "premium")
RAIN_ROW = "rain_day"
MODEST_ROW = "abaya_modest"
MODEST_PROFILES = ("modest", "hijab")
# RS-4b §7: shoe colours by undertone, only a tie-breaker within an outfit's colours (RS-4e open question 4, PROVISIONAL).
UNDERTONE_SHOE_COLOURS = {"warm": ["brown", "tan", "dark_brown"], "neutral": ["brown", "black"], "cool": ["black", "grey", "burgundy"]}


def fits(row_gender, gender):
    return row_gender in ("any", gender)


def order_colours(colours, preferred=()):
    """
    The outfit's colours, with the ones that suit the undertone moved first
    (RS-4b §7 as a tie-breaker only, RS-4e open question 4; PROVISIONAL).
    The sort is stable, so each group keeps the outfit's own order.
    """
    preferred = set(preferred or ())
    return sorted(colours, key=lambda colour: colour not in preferred)


def guide(types, pairings, gender, budget, season, kind=None, modesty="regular", preferred_colours=()):
    """
    The outfit rows for this person: [{key, kind, shoes: [{key, price, monsoon_ok, rain_warning}], colours,
    avoid_shoes, avoid_colours}].

    - Rows and shoes are for the user's clothing set (or any).
    - `kind` keeps formal or casual rows only; the rain-day row ignores it.
    - In the monsoon (June to October; RS-4e open question 2: by the calendar,
      not a forecast) the rain-day row comes first and leather picks carry a
      rain warning. Outside it the rain-day row is left out.
    - Modest and hijab profiles see the abaya row first after the rain row.
    """
    by_key = {shoe["key"]: shoe for shoe in types}
    monsoon = season == "monsoon"
    rows = []
    for pairing in pairings:
        if not fits(pairing["gender"], gender):
            continue
        if pairing["key"] == RAIN_ROW:
            if not monsoon:
                continue
        elif kind and pairing["kind"] != kind:
            continue
        shoes = [by_key[key] for key in pairing["shoes"] if key in by_key and fits(by_key[key]["gender"], gender)]
        if pairing["key"] == RAIN_ROW:
            # RS-4e lists the canvas sneaker for rain days but also says it soaks through:
            # the rain-day row shows monsoon-safe shoes only (PROVISIONAL).
            shoes = [shoe for shoe in shoes if shoe["monsoon_ok"]]
        if not shoes:
            continue
        rows.append({
            "key": pairing["key"],
            "kind": pairing["kind"],
            "shoes": [{"key": shoe["key"], "price": shoe[budget], "monsoon_ok": shoe["monsoon_ok"],
                       "rain_warning": monsoon and not shoe["monsoon_ok"]} for shoe in shoes],
            "colours": order_colours(pairing["colours"], preferred_colours),
            "avoid_shoes": [key for key in pairing["avoid_shoes"] if key in by_key and fits(by_key[key]["gender"], gender)],
            "avoid_colours": list(pairing["avoid_colours"]),
        })
    first = [RAIN_ROW] + ([MODEST_ROW] if modesty in MODEST_PROFILES else [])
    return sorted(rows, key=lambda row: first.index(row["key"]) if row["key"] in first else len(first))


def first_buys(buys, types, gender, budget):
    """RS-4e §6 first buys for this tier and clothing set: (shoe keys, the row) or ([], None)."""
    known = {shoe["key"] for shoe in types}
    for row in buys:
        if row["tier"] == budget and row["gender"] == gender:
            return [key for key in row["shoes"] if key in known], row
    return [], None


def rules_for(rules, gender):
    return [rule for rule in rules if fits(rule["applies"], gender)]


def cost_per_wear(shoe, tier, wears_per_year=180):
    """Tier midpoint over the pair's life (RS-4e §4.3; 180 wears a year and every life_years value are PROVISIONAL)."""
    low, high = shoe[tier]
    wears = max(1, round(shoe["life_years"] * wears_per_year))
    return round((low + high) / 2 / wears, 1)
