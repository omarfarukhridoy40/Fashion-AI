"""L-2: daily counts and the main funnel for the staff page and its API."""

from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone

from .models import DailyEventCount, today as metrics_today

FUNNEL = ("quiz_started", "quiz_finished", "result_saved", "product_click", "booking_made")


def report(days=30):
    today = metrics_today()
    since = today - timedelta(days=days - 1)
    rows = DailyEventCount.objects.filter(day__gte=since).values_list("day", "name", "count")
    table = {}
    for day, name, count in rows:
        table.setdefault(day, dict.fromkeys(DailyEventCount.EVENTS, 0))[name] = count
    daily = [{"day": since + timedelta(i), "counts": table.get(since + timedelta(i), dict.fromkeys(DailyEventCount.EVENTS, 0))}
             for i in reversed(range(days))]
    totals = dict(DailyEventCount.objects.filter(day__gte=since).values("name").annotate(total=Sum("count")).values_list("name", "total"))
    first = totals.get(FUNNEL[0], 0)
    funnel = [{"event": name, "total": totals.get(name, 0),
               "percent_of_start": round(100 * totals.get(name, 0) / first) if first else None} for name in FUNNEL]
    return {"since": since, "until": today, "events": list(DailyEventCount.EVENTS), "daily": daily,
            "totals": {name: totals.get(name, 0) for name in DailyEventCount.EVENTS}, "funnel": funnel}


CLICK_ROWS = 20


def clicks(days=30):
    """
    BIZ-1: shop click-outs per product (the CLICK_ROWS most clicked) and per shop, over the period. Counts only: the user
    stored with a click is never read here.
    """
    from skin.models import Product, ProductClick          # local: skin imports metrics
    from skin.suggestions import shop_host, shop_link
    since = timezone.now() - timedelta(days=days)
    per_product = dict(ProductClick.objects.filter(clicked_at__gte=since, product__isnull=False)
                       .values("product_id").annotate(n=Count("id")).values_list("product_id", "n"))
    products = Product.objects.only("brand", "name", "shop", "buy_link", "source_url", "source_kind").in_bulk(list(per_product))
    rows, shops = [], {}
    for pk, count in sorted(per_product.items(), key=lambda item: (-item[1], item[0])):
        product = products.get(pk)
        if product is None:
            continue
        link = shop_link(product.buy_link, product.source_url, product.source_kind)
        shop = product.get_shop_display() if product.shop else shop_host(link) or "?"
        rows.append({"label": " ".join(part for part in (product.brand, product.name) if part), "shop": shop, "count": count})
        shops[shop] = shops.get(shop, 0) + count
    return {"products": rows[:CLICK_ROWS],
            "shops": [{"label": label, "count": n} for label, n in sorted(shops.items(), key=lambda item: (-item[1], item[0]))]}
