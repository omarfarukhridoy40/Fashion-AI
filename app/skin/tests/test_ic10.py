"""
IC-10 sunscreen coach (run-sprint-10.md IC-10; owner input 12 Dec 2026; N-15 "about"/"at least", no shaming; N-16 both sides).

The size comes from the variant text (g and ml alike, oz converted, anything unclear gives up); the cost per day is shown
only when the size and the price are known (days rounded down, taka rounded up); the list page is cheapest per day first,
with the safety label and, signed in with a profile, the personal verdict on each row.
"""

import re
from decimal import Decimal

from django.core.cache import cache
from django.db import connection
from django.test import SimpleTestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.ingredients import sunscreen as ss

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_ic8c import problems, visible_text
from .test_red_flag import BASE

SIGNED_OUT = "private, max-age=300"


class SizeParseTest(SimpleTestCase):
    """Real variant strings from the dev database (12 Dec 2026), sunscreens and other groups."""

    def test_metric_sizes(self):
        cases = {"50ml": ("50", "ml"), "50 ml": ("50", "ml"), "50gm": ("50", "g"), "50 gm": ("50", "g"), "30g": ("30", "g"),
                 "100gm": ("100", "g"), "2 gm": ("2", "g"), "7 gm": ("7", "g"), "88ml": ("88", "ml"), "125 ml": ("125", "ml"),
                 "200ml": ("200", "ml"), " 40 ML ": ("40", "ml"), "15 grams": ("15", "g"), "12.5 ml": ("12.5", "ml")}
        for text, (amount, unit) in cases.items():
            self.assertEqual(ss.parse_size(text), (Decimal(amount), unit), text)

    def test_a_metric_size_with_its_oz_equivalent_uses_the_metric_size(self):
        cases = {"1.01 fl.oz / 30 mL": ("30", "ml"), "1.19 oz (34 g)": ("34", "g"), "15ml / 0.5 fl.oz": ("15", "ml"),
                 "240 ml / 8.1 fl oz": ("240", "ml"), "250 ml / 8.5 FL OZ": ("250", "ml"), "28 g / 0.98 oz": ("28", "g"),
                 "30 ml / 1.0 FL OZ": ("30", "ml"), "300 ml / 10.14 FL.OZ.": ("300", "ml"), "400 ml / 13.5 fl. oz.": ("400", "ml"),
                 "70 ml / 2.36 fl.oz.": ("70", "ml"), "8 FL OZ/236 ml": ("236", "ml"), "8.45 fl. oz / 250 ml": ("250", "ml")}
        for text, (amount, unit) in cases.items():
            self.assertEqual(ss.parse_size(text), (Decimal(amount), unit), text)

    def test_oz_alone_is_converted_and_rounded_down(self):
        self.assertEqual(ss.parse_size("1.7 oz"), (Decimal("48.1"), "g"))          # 1.7 x 28.35 = 48.195
        self.assertEqual(ss.parse_size("2 fl oz"), (Decimal("59.1"), "ml"))        # 2 x 29.57 = 59.14
        self.assertEqual(ss.parse_size("3.4 fl. oz."), (Decimal("100.5"), "ml"))   # 3.4 x 29.57 = 100.538

    def test_unclear_sizes_give_up(self):
        for text in ("", "10", "1pcs", "100ml/160ml", "8gm (3 pcs)", "28 g / 0.98 oz (1 sheet)", "2 x 50 ml", "2x50ml",
                     "30-50 ml", "50 ml + 50 ml", "50 ml pack of 2", "travel size", "0 ml", "1 l", "50 mg", "SPF 50",
                     "1 oz / 2 oz", None):
            self.assertIsNone(ss.parse_size(text), text)


class CostTest(SimpleTestCase):
    def test_the_amount_comes_from_the_cited_numbers(self):
        self.assertEqual(ss.GRAMS_PER_DAY, Decimal("1.77"))                        # 2 mg x (565 + 320) cm2
        self.assertEqual(ss.GRAMS_SHOWN, "1.8")

    def test_days_round_down_and_taka_round_up(self):
        self.assertEqual(ss.cost_per_day(550, (Decimal("50"), "ml")), {"days": 28, "per_day": 20})    # 28.2 days; Tk 19.6
        self.assertEqual(ss.cost_per_day(35, (Decimal("2"), "g")), {"days": 1, "per_day": 35})
        self.assertEqual(ss.cost_per_day(950, (Decimal("7"), "g")), {"days": 3, "per_day": 317})       # Tk 316.7
        self.assertEqual(ss.cost_per_day(531, (Decimal("53.1"), "g")), {"days": 30, "per_day": 18})   # exactly 30 days, Tk 17.7

    def test_no_price_or_no_size_or_less_than_a_day_gives_nothing(self):
        for price, size in ((None, (Decimal("50"), "ml")), (0, (Decimal("50"), "ml")), (550, None), (550, (Decimal("1"), "g"))):
            self.assertIsNone(ss.cost_per_day(price, size), (price, size))


def sunscreen(**extra):
    fields = dict(name="Testbrand Sun Gel SPF 50", category_id="sunscreen", variant="50 ml", price_min_bdt=550, price_max_bdt=700,
                  inci_raw="Aqua, Glycerin, Phenoxyethanol", source_url="https://example.com/sun")
    fields.update(extra)
    return make_product(**fields)


class ProductPageTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def page(self, product, **headers):
        return self.client.get(reverse("product_check", args=[product.pk]), **headers)

    def test_a_sunscreen_with_size_and_price_shows_its_cost_per_day(self):
        page = self.page(sunscreen())
        self.assertContains(page, 'data-testid="ss-coach"')
        # IC-10 healthcare review L10 (12 Dec 2026): "at the right amount" -> "at the tested amount", text changed by review.
        self.assertContains(page, "Tk 550, 50 ml ≈ 28 days at the tested amount ≈ at least Tk 20 a day")
        self.assertContains(page, "Seen at Tk 550 to 700; the cost per day uses the lowest price.")
        self.assertContains(page, "about 1.8 g")
        self.assertContains(page, reverse("sunscreen_list"))
        self.assertContains(page, "<svg", count=1)
        html = page.content.decode()
        self.assertIn("eur-lex.europa.eu", html)
        self.assertIn("www.cancer.org.au", html)
        self.assertIn("www.who.int", html)
        self.assertEqual(problems(visible_text(html)), [])

    def test_one_price_has_no_range_line(self):
        page = self.page(sunscreen(price_max_bdt=550))
        self.assertContains(page, "at least Tk 20 a day")
        self.assertNotContains(page, "Seen at Tk")

    def test_no_size_or_no_price_shows_the_coach_but_no_cost(self):
        for product in (sunscreen(name="Sun A", variant=""), sunscreen(name="Sun B", variant="2 x 50 ml"),
                        sunscreen(name="Sun C", price_min_bdt=None, price_max_bdt=None)):
            page = self.page(product)
            self.assertContains(page, 'data-testid="ss-coach"')
            self.assertNotContains(page, 'data-testid="ss-cost"')
            self.assertNotContains(page, "a day")

    def test_other_products_have_no_coach(self):
        self.assertNotContains(self.page(make_product()), 'data-testid="ss-coach"')

    def test_bangla_digits_in_bangla(self):
        page = self.page(sunscreen(price_min_bdt=1099, price_max_bdt=1250), HTTP_ACCEPT_LANGUAGE="bn")
        html = page.content.decode()
        self.assertIn("১,০৯৯", html)                     # the price
        self.assertIn("২৮", html)                        # the days
        self.assertIn("৪০", html)                        # Tk 39.25 a day, rounded up
        self.assertIn("১.৮", html)                       # about 1.8 g
        cost = html.split('data-testid="ss-cost"', 1)[1].split("</p>", 1)[0]
        self.assertNotRegex(cost, r"[0-9]")

    def test_the_api_includes_the_cost_for_a_sunscreen(self):
        body = self.client.get(f"/api/v1/products/{sunscreen().pk}/check/").json()
        self.assertEqual(body["sunscreen_cost"]["days"], 28)
        self.assertEqual(body["sunscreen_cost"]["per_day"], 20)
        self.assertIsNone(self.client.get(f"/api/v1/products/{sunscreen(name='Sun D', variant='').pk}/check/").json()["sunscreen_cost"])
        self.assertNotIn("sunscreen_cost", self.client.get(f"/api/v1/products/{make_product().pk}/check/").json())


class ListPageTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.cheap = sunscreen(name="Sun Cheap", variant="100 ml", price_min_bdt=500, price_max_bdt=600)       # Tk 9 a day
        self.mid = sunscreen(name="Sun Mid", variant="50gm", price_min_bdt=550, price_max_bdt=550)            # Tk 20
        self.dear = sunscreen(name="Sun Dear", variant="1.7 oz", price_min_bdt=2400, price_max_bdt=2600,     # 27 days, Tk 89
                              inci_raw="Aqua, Methylisothiazolinone, Glycerin")
        sunscreen(name="Sun No Size", variant="")
        sunscreen(name="Sun Pack", variant="2 x 50 ml")
        sunscreen(name="Sun No Price", price_min_bdt=None, price_max_bdt=None)
        sunscreen(name="Sun Gone", is_active=False)
        sunscreen(name="Sun Demo", is_demo=True)
        make_product(name="Not A Sunscreen", variant="50 ml", price_min_bdt=100)

    def get(self, **headers):
        return self.client.get(reverse("sunscreen_list"), **headers)

    def test_cheapest_per_day_first_and_only_known_costs(self):
        page = self.get()
        self.assertEqual(page.status_code, 200)
        html = page.content.decode()
        self.assertLess(html.index("Sun Cheap"), html.index("Sun Mid"))
        self.assertLess(html.index("Sun Mid"), html.index("Sun Dear"))
        for name in ("Sun No Size", "Sun Pack", "Sun No Price", "Sun Gone", "Sun Demo", "Not A Sunscreen"):
            self.assertNotIn(name, html)
        self.assertIn("at least Tk 9 a day", html)
        self.assertIn("at least Tk 89 a day", html)
        self.assertIn("This is a list, not a suggestion", html)
        self.assertContains(page, reverse("product_check", args=[self.cheap.pk]))
        self.assertEqual(problems(visible_text(html)), [])

    def test_each_row_has_its_safety_label(self):
        html = self.get().content.decode()
        rows = {re.search(r"<strong>Testbrand (Sun \w+)</strong>", li).group(1): li for li in html.split("<li")[1:] if "ss-row-cost" in li}
        self.assertIn('data-level="banned"', rows["Sun Dear"])         # a leave-on MI finding: the amber "Caution"
        self.assertIn(">Caution<", rows["Sun Dear"])
        self.assertIn('data-level="none"', rows["Sun Cheap"])
        self.assertIn(">Nothing flagged<", rows["Sun Cheap"])
        no_list = sunscreen(name="Sun Nolist", inci_raw="", variant="60 ml")
        html = self.get().content.decode()
        self.assertIn(">No ingredient list yet<", html.split("Sun Nolist", 1)[1].split("</li>", 1)[0])
        self.assertContains(self.client.get(reverse("product_check", args=[no_list.pk])), 'data-level="no_list"')

    def test_no_verdict_signed_out_or_without_a_profile(self):
        self.assertNotContains(self.get(), 'data-testid="ss-verdict"')
        self.client.force_login(make_user(1101))
        self.assertNotContains(self.get(), 'data-testid="ss-verdict"')

    def test_personal_verdict_on_each_row_with_a_profile_and_steady_queries(self):
        self.client.force_login(make_user(1102))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.get()
        self.assertContains(page, 'data-testid="ss-verdict"', count=3)
        product = self.client.get(reverse("product_check", args=[self.dear.pk])).content.decode()
        label = product.split('<span class="chip">', 1)[1].split("<", 1)[0]
        dear = page.content.decode().split("Sun Dear", 1)[1].split("</li>", 1)[0]
        self.assertIn(label, dear)                                  # the same verdict as on the product page
        with CaptureQueriesContext(connection) as few:
            self.get()
        for n in range(6):
            sunscreen(name=f"Sun Extra {n}", variant="60 ml", price_min_bdt=600 + n)
        self.get()                                                  # builds the new list once (a Product save bumps the version)
        with CaptureQueriesContext(connection) as many:
            self.assertContains(self.get(), 'data-testid="ss-verdict"', count=9)
        self.assertEqual(len(many), len(few))

    def test_cache_headers(self):
        self.assertEqual(self.get()["Cache-Control"], SIGNED_OUT)
        self.assertEqual(self.client.get("/api/v1/sunscreens/")["Cache-Control"], SIGNED_OUT)
        self.client.force_login(make_user(1103))
        self.assertEqual(self.get()["Cache-Control"], "no-store")
        self.assertEqual(self.client.get("/api/v1/sunscreens/")["Cache-Control"], "no-store")

    def test_bangla_digits_in_bangla(self):
        html = self.get(HTTP_ACCEPT_LANGUAGE="bn").content.decode()
        row = html.split("Sun Dear", 1)[1].split("</li>", 1)[0]
        self.assertIn("৮৯", row)
        self.assertIn("২,৪০০", row)

    def test_the_search_page_links_to_the_list(self):
        self.assertContains(self.client.get(reverse("ingredient_search")), reverse("sunscreen_list"))

    def test_the_api_twin(self):
        body = self.client.get("/api/v1/sunscreens/").json()
        self.assertEqual([row["name"] for row in body["sunscreens"]], ["Sun Cheap", "Sun Mid", "Sun Dear"])
        self.assertEqual(body["sunscreens"][0]["per_day"], 9)
        self.assertEqual(body["sunscreens"][2]["level_label"], "Caution")
        self.assertIsNone(body["sunscreens"][0]["personal"])
        self.assertEqual(body["grams_per_day"], "1.77")
        self.assertIn("not a suggestion", body["note"])
