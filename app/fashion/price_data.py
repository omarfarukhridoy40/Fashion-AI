"""
FA-13 (decision N-9): import the fashion price rows and merge the shops from the research CSVs.

The source of truth is docs/data/fashion/ (collected 11 Dec 2026). The app container mounts only ./app, so dated copies
live in app/fashion/data/; a data update is a new dated copy plus CURRENT_* below (and, for a fresh install, a data
migration that names its own file, as 0015 does).

Works with live models (load_fashion_prices, load_fashion_data) and historical ones (migration 0015): it only uses
plain ORM calls, never model methods.

Prices: one row per item + gender + tier, updated in place, never duplicated. A row that leaves the CSV is marked
inactive (not deleted), so it stops showing and comes back if the CSV lists it again. A bad row is rejected and
reported; its key (when readable) keeps whatever the database had.

Shops: merged with the existing rows by normalised name (lower case, no parenthesis, no punctuation, without a
trailing "bangladesh" or "footwear": "Bata" is "Bata Bangladesh", "Apex" is "Apex Footwear"). An existing shop keeps
its name, search link and flags; the CSV adds its website, sources (appended, nothing dropped) and the research
columns. A new shop gets no search link (verified false), so it never produces a link.
"""

import csv
import os
import re

from django.utils import timezone
from django.utils.text import slugify

from .prices import vat_exclusive

HERE = os.path.dirname(os.path.abspath(__file__))
CURRENT_PRICES = os.path.join(HERE, "data", "fashion_item_prices_2026_12_11.csv")
CURRENT_SHOPS = os.path.join(HERE, "data", "fashion_shops_2026_12_11.csv")
RS4D_SOURCE = "RS-4d §5.2 (docs/research/RS-4d-seasonal-capsules.md)"
TIERS = ("budget", "mid", "premium")
PRICE_COLUMNS = ("item", "gender", "tier", "price_low_bdt", "price_high_bdt", "typical_bdt", "basis", "example_shops", "source_url",
                 "date_observed", "confidence", "notes")
SHOP_COLUMNS = ("shop_name", "website", "source_urls")
PRICE_FIELDS = ("position", "price_low", "price_high", "typical", "basis", "example_shops", "source_urls", "date_observed", "confidence",
                "notes", "vat_exclusive", "active")
_TRAILING = ("bangladesh", "footwear")
MAX_PRICE = 10_000_000


def _open_rows(path, required):
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [column for column in required if column not in (reader.fieldnames or ())]
        if missing:
            raise ValueError(f"{os.path.basename(path)}: missing column(s) {', '.join(missing)}")
        return list(reader)


def _urls(text):
    urls = [part.strip() for part in (text or "").split("|") if part.strip()]
    return urls if urls and all(re.match(r"https?://[^\s/]+", url) for url in urls) else None


def _amount(text, allow_blank=False):
    text = (text or "").strip()
    if not text and allow_blank:
        return None
    if not text.isdigit() or int(text) > MAX_PRICE:
        raise ValueError(f"not a whole taka amount: {text!r}")
    return int(text)


def read_price_rows(path=CURRENT_PRICES):
    """(rows, errors). rows: dicts with the model's field names; errors: (line, key or None, reason)."""
    rows, errors, seen = [], [], set()
    for line, raw in enumerate(_open_rows(path, PRICE_COLUMNS), start=2):
        item, gender, tier = (raw.get(column, "").strip() for column in ("item", "gender", "tier"))
        row_key = (item, gender, tier) if item and gender and tier else None
        try:
            if row_key is None:
                raise ValueError("item, gender and tier are required")
            if tier not in TIERS:
                raise ValueError(f"unknown tier {tier!r}")
            if row_key in seen:
                raise ValueError("the same item, gender and tier twice")
            low, high = _amount(raw["price_low_bdt"]), _amount(raw["price_high_bdt"])
            if low > high:
                raise ValueError("low price above high price")
            urls = _urls(raw["source_url"])
            if urls is None:
                raise ValueError("source_url needs web addresses (http or https)")
            date = raw["date_observed"].strip()
            if not date:
                raise ValueError("date_observed is required")
            row = {
                "item": item[:120], "gender": gender[:30], "tier": tier, "position": len(rows), "price_low": low, "price_high": high,
                "typical": _amount(raw["typical_bdt"], allow_blank=True), "basis": raw["basis"].strip(),
                "example_shops": raw["example_shops"].strip(), "source_urls": urls, "date_observed": date[:40],
                "confidence": raw["confidence"].strip().lower()[:30], "notes": raw["notes"].strip(),
                "vat_exclusive": vat_exclusive(raw["basis"], raw["example_shops"], raw["notes"]), "active": True,
            }
        except ValueError as error:
            errors.append((line, row_key, str(error)))
            continue
        seen.add(row_key)
        rows.append(row)
    return rows, errors


def import_prices(ItemPrice, path=CURRENT_PRICES):
    """Create or update the CSV's rows; mark rows the CSV no longer lists inactive. Returns the counts."""
    rows, errors = read_price_rows(path)
    existing = {(row.item, row.gender, row.tier): row for row in ItemPrice.objects.all()}
    counts = {"created": 0, "updated": 0, "unchanged": 0, "deactivated": 0, "rejected": len(errors), "errors": errors}
    new = []
    for row in rows:
        current = existing.get((row["item"], row["gender"], row["tier"]))
        if current is None:
            new.append(ItemPrice(**row))
            counts["created"] += 1
        elif any(getattr(current, field) != row[field] for field in PRICE_FIELDS):
            ItemPrice.objects.filter(pk=current.pk).update(updated_at=timezone.now(), **{field: row[field] for field in PRICE_FIELDS})
            counts["updated"] += 1
        else:
            counts["unchanged"] += 1
    ItemPrice.objects.bulk_create(new)
    keep = {(row["item"], row["gender"], row["tier"]) for row in rows} | {row_key for _line, row_key, _reason in errors if row_key}
    gone = [row.pk for row_key, row in existing.items() if row_key not in keep and row.active]
    counts["deactivated"] = ItemPrice.objects.filter(pk__in=gone).update(active=False, updated_at=timezone.now())
    from .content import _bump        # django review D3: any caller (not only load_all) leaves no stale cached prices
    _bump()
    return counts


def normalise_name(name):
    text = re.sub(r"\([^)]*\)", " ", (name or "").lower())
    text = re.sub(r"['’]", "", text.replace("&", " and "))
    words = re.sub(r"[^a-z0-9]+", " ", text).split()
    while len(words) > 1 and words[-1] in _TRAILING:
        words.pop()
    return " ".join(words)


def _website(text):
    text = (text or "").strip()
    return text if re.match(r"https?://[^\s/]+", text) else ""


def _base_key(name):
    return (slugify(normalise_name(name))[:20].strip("-")) or "shop"


def _new_key(name, taken):
    base = _base_key(name)
    candidate, n = base, 2
    while candidate in taken:
        suffix = f"-{n}"
        candidate, n = base[:20 - len(suffix)].strip("-") + suffix, n + 1
    return candidate


def seed_existing_sources(Shop):
    """The FA-9 shops came from RS-4d §5.2: make that their first source (idempotent; other sources stay)."""
    from .migrations._content_fa9 import SHOPS

    for shop in Shop.objects.filter(key__in=[row["key"] for row in SHOPS]):
        if RS4D_SOURCE not in shop.sources:
            Shop.objects.filter(pk=shop.pk).update(sources=list(shop.sources) + [RS4D_SOURCE])


def _renamed_shop(by_key, shops, seed_key, base_key, urls, csv_names, used):
    """
    QA-3 / Django review M1 (13 Dec 2026): the shop an admin renamed, or None. Its name must be no CSV shop's name, it must
    not be merged already in this run, and there must be evidence it is this row's shop: the FA-9 seed key of the row's
    name, or (for a shop this loader added) the row's base key or any other key together with a source URL they share.
    """
    def free(shop):
        return shop is not None and shop.pk not in used and normalise_name(shop.name) not in csv_names

    seeded = by_key.get(seed_key) if seed_key else None
    if free(seeded):
        return seeded
    wanted = set(urls)
    keyed = by_key.get(base_key)
    if free(keyed) and wanted & set(keyed.sources):
        return keyed
    return next((shop for shop in shops if free(shop) and wanted & set(shop.sources)), None)


def merge_shops(Shop, path=CURRENT_SHOPS):
    """
    Merge the CSV shops into Shop by normalised name. Returns the counts. QA-3 (R-100 property): a shop an admin renamed is
    found by its key (the FA-9 seed key for its seed name, else the key this loader gives the name), not added again; the
    website is filled only when the shop has none.
    """
    from .migrations._content_fa9 import SHOPS as FA9_SHOPS

    seed_keys = {normalise_name(row["name"]): row["key"] for row in FA9_SHOPS}
    seed_existing_sources(Shop)
    shops = list(Shop.objects.all())
    by_name = {normalise_name(shop.name): shop for shop in shops}
    by_key = {shop.key: shop for shop in shops}
    taken = {shop.key for shop in shops}
    position = max([shop.position for shop in shops] or [0])
    counts = {"merged": 0, "added": 0, "sources_added": 0, "rejected": 0, "errors": []}
    rows = list(_open_rows(path, SHOP_COLUMNS))
    csv_names = {normalise_name(raw["shop_name"]) for raw in rows}
    used = set()
    for line, raw in enumerate(rows, start=2):
        name = raw["shop_name"].strip()
        urls = _urls(raw["source_urls"])
        if not name or urls is None:
            counts["rejected"] += 1
            counts["errors"].append((line, name or None, "a name and web sources (http or https) are required"))
            continue
        research = {column: (value or "").strip() for column, value in raw.items() if column not in SHOP_COLUMNS and column}
        shop = by_name.get(normalise_name(name))
        if shop is None:
            shop = _renamed_shop(by_key, shops, seed_keys.get(normalise_name(name)), _base_key(name), urls, csv_names, used)
        if shop is not None and shop.pk in used:
            shop = None         # Django review M1: two rows never merge into one shop
        if shop is None:
            position += 1
            shop = Shop.objects.create(key=_new_key(name, taken), position=position, name=name[:120], search_url_template="",
                                       verified=False, tiers=[], categories=[], genders=[], website=_website(raw["website"]),
                                       sources=urls, research=research)
            taken.add(shop.key)
            used.add(shop.pk)
            by_name[normalise_name(name)] = shop
            counts["added"] += 1
            counts["sources_added"] += len(urls)
            continue
        sources = list(shop.sources) + [url for url in urls if url not in shop.sources]
        counts["sources_added"] += len(sources) - len(shop.sources)
        Shop.objects.filter(pk=shop.pk).update(website=shop.website or _website(raw["website"]), sources=sources, research=research)
        shop.sources = sources
        used.add(shop.pk)
        counts["merged"] += 1
    return counts


def load_all(get_model, prices_path=CURRENT_PRICES, shops_path=CURRENT_SHOPS):
    """Shops then prices, as load_fashion_prices, load_fashion_data and migration 0015 run them. Returns (shops, prices)."""
    shop_counts = merge_shops(get_model("Shop"), shops_path)
    price_counts = import_prices(get_model("ItemPrice"), prices_path)
    from .content import _bump
    _bump()
    return shop_counts, price_counts
