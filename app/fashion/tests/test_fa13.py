"""
FA-13 (decision N-9): fashion prices and shops. The import (idempotent, the CSV is the source of truth), the shop merge
(by normalised name, sources kept) and the display rules (checked date, older/low-confidence label, VAT "about", no row:
"price not checked yet" plus the shop search link, never a number), in the Needs Planner and the Suit Studio.
"""

import csv
import os
import re
import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import translation

from fashion import db_access, price_data, prices, services
from fashion.migrations import _content_fa9
from fashion.models import FashionProfile, ItemPrice, Shop

from .test_fa9 import _profile, _user

FA9_KEYS = {row["key"] for row in _content_fa9.SHOPS}
HEADER = ["item", "gender", "tier", "price_low_bdt", "price_high_bdt", "typical_bdt", "basis", "example_shops", "source_url",
          "date_observed", "confidence", "notes"]


def _row(item="Panjabi", gender="men", tier="mid", low="1900", high="4500", typical="3100", basis="Brand list prices",
         shops="Twelve 1969-6919", url="https://twelvebd.com/products.json", date="2026-12-11", confidence="high", notes=""):
    return [item, gender, tier, low, high, typical, basis, shops, url, date, confidence, notes]


class TempCsvMixin:
    def setUp(self):
        super().setUp()
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, name, rows, header=HEADER):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)
        return path


class PriceImportTest(TempCsvMixin, TestCase):
    def setUp(self):
        super().setUp()
        ItemPrice.objects.all().delete()

    def test_the_real_csv_imports_64_rows_and_a_second_run_changes_nothing(self):
        first = price_data.import_prices(ItemPrice)
        self.assertEqual((first["created"], first["updated"], first["rejected"]), (64, 0, 0))
        second = price_data.import_prices(ItemPrice)
        self.assertEqual((second["created"], second["updated"], second["unchanged"], second["deactivated"]), (0, 0, 64, 0))
        self.assertEqual(ItemPrice.objects.count(), 64)
        self.assertEqual(ItemPrice.objects.filter(active=True).count(), 64)

    def test_a_changed_price_updates_in_place(self):
        path = self.write("p.csv", [_row(), _row(tier="budget", low="300", high="1500")])
        price_data.import_prices(ItemPrice, path)
        before = ItemPrice.objects.get(item="Panjabi", gender="men", tier="mid")
        path = self.write("p.csv", [_row(low="2000", high="4800"), _row(tier="budget", low="300", high="1500")])
        counts = price_data.import_prices(ItemPrice, path)
        self.assertEqual((counts["created"], counts["updated"], counts["unchanged"]), (0, 1, 1))
        after = ItemPrice.objects.get(item="Panjabi", gender="men", tier="mid")
        self.assertEqual(after.pk, before.pk)
        self.assertEqual((after.price_low, after.price_high), (2000, 4800))
        self.assertEqual(ItemPrice.objects.count(), 2)

    def test_the_date_is_kept_as_text_with_the_sources_confidence_and_vat_flag(self):
        path = self.write("p.csv", [_row(date="c. 2021-11", confidence="Low", url="https://a.example/x | https://b.example/y",
                                         shops="Yellow 1795-8995 (+ VAT)", typical="")])
        price_data.import_prices(ItemPrice, path)
        row = ItemPrice.objects.get()
        self.assertEqual(row.date_observed, "c. 2021-11")
        self.assertEqual(row.confidence, "low")
        self.assertEqual(row.source_urls, ["https://a.example/x", "https://b.example/y"])
        self.assertTrue(row.vat_exclusive)
        self.assertIsNone(row.typical)

    def test_vat_flag_from_the_real_rows(self):
        price_data.import_prices(ItemPrice)
        self.assertTrue(ItemPrice.objects.get(item="Winter jacket", gender="men (unisex)", tier="mid").vat_exclusive)
        self.assertFalse(ItemPrice.objects.get(item="Winter jacket", gender="men (unisex)", tier="budget").vat_exclusive)

    def test_a_row_removed_from_the_csv_goes_inactive_and_comes_back(self):
        both = [_row(), _row(tier="budget", low="300", high="1500")]
        price_data.import_prices(ItemPrice, self.write("p.csv", both))
        counts = price_data.import_prices(ItemPrice, self.write("p.csv", both[:1]))
        self.assertEqual(counts["deactivated"], 1)
        self.assertFalse(ItemPrice.objects.get(tier="budget").active)
        self.assertEqual(ItemPrice.objects.count(), 2)
        price_data.import_prices(ItemPrice, self.write("p.csv", both))
        self.assertTrue(ItemPrice.objects.get(tier="budget").active)

    def test_bad_rows_are_rejected_and_never_stored(self):
        rows = [_row(tier="luxury"), _row(item="A", low="900", high="100"), _row(item="B", url="javascript:alert(1)"),
                _row(item="C", low="abc"), _row(item="D", date=""), _row(), _row()]
        counts = price_data.import_prices(ItemPrice, self.write("p.csv", rows))
        self.assertEqual(counts["rejected"], 6)        # 5 bad rows and the duplicate key
        self.assertEqual(list(ItemPrice.objects.values_list("item", flat=True)), ["Panjabi"])

    def test_a_missing_column_stops_the_import(self):
        with self.assertRaises(ValueError):
            price_data.import_prices(ItemPrice, self.write("p.csv", [_row()[:-1]], header=HEADER[:-1]))

    def test_the_command_runs_twice_with_the_same_counts(self):
        out = StringIO()
        call_command("load_fashion_prices", stdout=out)
        call_command("load_fashion_prices", stdout=out)
        self.assertEqual(ItemPrice.objects.count(), 64)
        self.assertEqual(Shop.objects.count(), 28)
        self.assertIn("64 unchanged", out.getvalue())

    def test_load_fashion_data_keeps_the_merged_shops_and_prices(self):
        call_command("load_fashion_data", stdout=StringIO())
        self.assertEqual(Shop.objects.count(), 28)
        self.assertEqual(ItemPrice.objects.filter(active=True).count(), 64)
        self.assertIn(price_data.RS4D_SOURCE, Shop.objects.get(key="daraz").sources)


class ShopMergeTest(TestCase):
    def setUp(self):
        # The FA-9 state: the 14 RS-4d shops, no CSV fields yet.
        Shop.objects.exclude(key__in=FA9_KEYS).delete()
        Shop.objects.update(sources=[], website="", research={})
        Shop.objects.filter(key="daraz").update(sources=["https://old.example/daraz-check"])

    def test_merge_by_name_without_duplicates_and_sources_kept(self):
        counts = price_data.merge_shops(Shop)
        self.assertEqual((counts["merged"], counts["added"], counts["rejected"]), (12, 14, 0))
        self.assertEqual(Shop.objects.count(), 28)
        again = price_data.merge_shops(Shop)
        self.assertEqual((again["merged"], again["added"]), (26, 0))
        self.assertEqual(Shop.objects.count(), 28)
        names = [price_data.normalise_name(name) for name in Shop.objects.values_list("name", flat=True)]
        self.assertEqual(len(names), len(set(names)))
        daraz = Shop.objects.get(key="daraz")
        self.assertEqual(daraz.sources[:2], ["https://old.example/daraz-check", price_data.RS4D_SOURCE])
        self.assertIn("https://www.daraz.com.bd/catalog/?q=panjabi", daraz.sources)
        self.assertEqual(len(daraz.sources), len(set(daraz.sources)))

    def test_existing_shops_keep_their_name_link_and_flags(self):
        price_data.merge_shops(Shop)
        bata = Shop.objects.get(key="bata")
        self.assertEqual((bata.name, bata.verified), ("Bata Bangladesh", True))
        self.assertEqual(bata.website, "https://www.batabd.com")
        self.assertEqual(bata.research["price_position"], "budget to premium")
        ecstasy = Shop.objects.get(key="ecstasy")
        self.assertEqual(ecstasy.name, "Ecstasy")
        self.assertFalse(ecstasy.verified)

    def test_new_shops_get_no_search_link(self):
        price_data.merge_shops(Shop)
        added = Shop.objects.exclude(key__in=FA9_KEYS)
        self.assertEqual(added.count(), 14)
        for shop in added:
            with self.subTest(shop=shop.name):
                self.assertFalse(shop.verified)
                self.assertEqual(shop.search_url_template, "")
                self.assertTrue(shop.sources)
        self.assertEqual(Shop.objects.get(name="Fit Elegance").website, "")      # "not verified" is no website

    def test_name_normalisation(self):
        for a, b in (("Bata", "Bata Bangladesh"), ("Apex", "Apex Footwear"), ("Ecstasy (Tanjim men / Zarzain women)", "Ecstasy"),
                     ("Anjan's", "anjans"), ("Le Reve", "LE  REVE")):
            with self.subTest(a=a):
                self.assertEqual(price_data.normalise_name(a), price_data.normalise_name(b))
        self.assertNotEqual(price_data.normalise_name("Bay Emporium (Bay)"), price_data.normalise_name("Bata"))


def _price(**extra):
    row = {"item": "Panjabi", "gender": "men", "tier": "mid", "low": 1900, "high": 4500, "date_observed": "2026-12-11",
           "confidence": "high", "vat_exclusive": False, "source_urls": ["https://www.twelvebd.com/products.json", "https://b.example/"]}
    row.update(extra)
    return row


class DisplayRulesTest(SimpleTestCase):
    def setUp(self):
        translation.activate("en")
        self.addCleanup(translation.deactivate)

    def test_a_checked_price(self):
        shown = prices.describe(_price())
        self.assertTrue(shown["checked"])
        self.assertEqual(shown["text"], "Tk 1,900 to 4,500")
        self.assertEqual(shown["checked_text"], "checked Dec 2026")
        self.assertEqual(shown["older_text"], "")
        self.assertEqual(shown["source_url"], "https://www.twelvebd.com/products.json")
        self.assertEqual(shown["source_label"], "twelvebd.com")

    def test_a_year_month_is_parsed_and_other_text_shown_as_is(self):
        self.assertEqual(prices.describe(_price(date_observed="2026-12"))["checked_text"], "checked Dec 2026")
        self.assertEqual(prices.describe(_price(date_observed="2025-01-12"))["checked_text"], "checked Jan 2025")
        self.assertEqual(prices.describe(_price(date_observed="2021-2022"))["checked_text"], "checked 2021-2022")
        self.assertEqual(prices.describe(_price(date_observed="c. 2021-11"))["checked_text"], "checked c. 2021-11")

    def test_older_or_low_confidence_rows_say_approximate(self):
        for date, confidence, older in (("2026-12-11", "medium", False), ("2022", "medium", True), ("c. 2021-11", "medium", True),
                                        ("2020-2025", "medium", True), ("2025-2026", "medium", False), ("2026-12", "low-medium", True),
                                        ("2026-12-11", "low", True), ("2026-12-11", "medium-low", False)):
            with self.subTest(date=date, confidence=confidence):
                shown = prices.describe(_price(date_observed=date, confidence=confidence))
                self.assertEqual(shown["older"], older)
                self.assertEqual(shown["older_text"], "approximate, older price" if older else "")

    def test_vat_exclusive_says_about(self):
        self.assertEqual(prices.describe(_price(vat_exclusive=True))["text"], "about Tk 1,900 to 4,500")

    def test_no_row_says_not_checked_with_the_links_and_no_number(self):
        links = [{"shop": "Daraz", "url": "https://www.daraz.com.bd/catalog/?q=blazer"}]
        shown = prices.not_checked(links)
        self.assertFalse(shown["checked"])
        self.assertEqual(shown["text"], "price not checked yet")
        self.assertEqual(shown["links"], links)
        self.assertIsNone(re.search(r"\d", shown["text"]))

    def test_bangla_digits_and_the_taka_sign(self):
        with translation.override("bn"):
            shown = prices.describe(_price(vat_exclusive=True))
        self.assertIn("৳১,৯০০", shown["text"])
        self.assertIn("৪,৫০০", shown["text"])
        self.assertIn("২০২৬", shown["checked_text"])
        self.assertIsNone(re.search(r"[0-9]", shown["text"] + shown["checked_text"]))

    def test_a_non_web_source_is_not_linked(self):
        shown = prices.describe(_price(source_urls=["javascript:alert(1)"]))
        self.assertEqual(shown["source_url"], "")

    def test_gender_rows(self):
        table = {prices.key("Sweater", "men (unisex)", "mid"): _price(item="Sweater"),
                 prices.key("Winter jacket", "women", "mid"): _price(item="Winter jacket", low=1),
                 prices.key("Winter jacket", "men (unisex)", "mid"): _price(item="Winter jacket", low=2)}
        self.assertEqual(prices.find(table, "Sweater", "women", "mid")["item"], "Sweater")      # unisex row serves women too
        self.assertEqual(prices.find(table, "Winter jacket", "women", "mid")["low"], 1)          # the women row first
        self.assertEqual(prices.find(table, "Winter jacket", "men", "mid")["low"], 2)
        self.assertIsNone(prices.find(table, "Sweater", "men", "premium"))
        self.assertIsNone(prices.find(table, None, "men", "mid"))

    def test_mapped_items_exist_in_the_csv(self):
        names = {row["item"] for row in price_data.read_price_rows()[0]}
        for key, item in prices.CAPSULE_ITEMS.items():
            with self.subTest(key=key):
                self.assertIn(item, names)
        for key, item, _label in prices.SUIT_ITEMS:
            with self.subTest(key=key):
                self.assertIn(item, names)
        capsule_keys = {row["key"] for row in _content_fa9.CAPSULE_ITEMS}
        self.assertLessEqual(set(prices.CAPSULE_ITEMS), capsule_keys)

    def test_calm_words(self):
        from skin.tests.test_ic8c import noop_msgids, problems
        from django.conf import settings
        from pathlib import Path
        msgids = noop_msgids(Path(settings.BASE_DIR) / "fashion/prices.py")
        self.assertGreater(len(msgids), 10)
        for text in msgids:
            self.assertEqual(problems(text), [], text)


class PlannerPricesTest(TestCase):
    def setUp(self):
        self.user = _user(email="fa13@example.com", phone="01700001313")
        self.client.force_login(self.user)

    def test_the_planner_shows_checked_ranges_and_not_checked_items(self):
        profile = _profile(self.user)          # men, office, mid
        with translation.override("en"):
            data = services.planner(profile, "winter")
        entries = data["capsule"] + data["next_items"]
        self.assertTrue(all("shop_price" in entry for entry in entries))
        shirt = next(entry for entry in data["capsule"] if entry["key"] == "formal_shirt")
        self.assertEqual(shirt["shop_price"]["text"], "about Tk 1,500 to 3,300")
        self.assertEqual(shirt["shop_price"]["checked_text"], "checked Dec 2026")
        missing = [entry for entry in entries if not entry["shop_price"]["checked"]]
        self.assertTrue(missing)
        for entry in missing:
            self.assertNotIn(entry["key"], prices.CAPSULE_ITEMS)
            self.assertEqual(entry["shop_price"]["text"], "price not checked yet")
        response = self.client.get(reverse("fashion_planner") + "?season=winter")
        self.assertContains(response, "about Tk 1,500 to 3,300")
        self.assertContains(response, "checked Dec 2026")
        self.assertContains(response, "price not checked yet")
        source = ItemPrice.objects.get(item="Shirt (formal/casual)", gender="men", tier="mid").source_urls[0]
        self.assertContains(response, f'href="{source}"')

    def test_a_not_checked_item_has_the_shop_search_link(self):
        profile = _profile(self.user, budget="budget")
        with translation.override("en"):
            data = services.planner(profile, "winter")
        missing = next(entry for entry in data["capsule"] if not entry["shop_price"]["checked"])
        self.assertTrue(missing["shop_price"]["links"])
        self.assertTrue(all(link["url"].startswith("https://") for link in missing["shop_price"]["links"]))

    def test_the_planner_in_bangla(self):
        _profile(self.user)
        self.client.cookies["django_language"] = "bn"
        response = self.client.get(reverse("fashion_planner") + "?season=winter")
        self.assertContains(response, "৳১,৫০০")
        self.assertNotContains(response, "Tk 1,500")

    def test_the_api_planner_carries_the_shop_price(self):
        _profile(self.user)
        response = self.client.get("/api/v1/fashion/planner/?season=winter")
        self.assertEqual(response.status_code, 200)
        self.assertIn("shop_price", response.json()["capsule"][0])


class SuitPricesTest(TestCase):
    def setUp(self):
        self.user = _user(email="fa13s@example.com", phone="01700001314")
        self.client.force_login(self.user)

    def test_the_studio_without_a_profile_shows_mid_prices(self):
        response = self.client.get(reverse("fashion_suit"))
        self.assertContains(response, 'data-testid="suit-prices"')
        self.assertContains(response, "Tk 4,500 to 12,000")            # cloth, mid, 2025-01-12
        self.assertContains(response, "checked Jan 2025")
        self.assertContains(response, "Tk 6,000 to 7,500")             # stitching 3-piece, 2021-2022, low-medium
        self.assertContains(response, "approximate, older price")
        self.assertContains(response, 'href="https://www.ajkerpatrika.com/')
        self.assertNotContains(response, "price not checked yet")

    def test_a_tier_without_a_row_says_not_checked(self):
        _profile(self.user, budget="budget")
        response = self.client.get(reverse("fashion_suit"))
        self.assertContains(response, "Tk 2,000 to 4,500")             # cloth, budget
        self.assertContains(response, "price not checked yet")          # no budget ready-made or 3-piece row
        self.assertContains(response, "daraz.com.bd/catalog/?q=")

    def test_the_studio_in_bangla(self):
        self.client.cookies["django_language"] = "bn"
        response = self.client.get(reverse("fashion_suit"))
        self.assertContains(response, "৳৪,৫০০")

    def test_db_access_lists_active_rows_only(self):
        ItemPrice.objects.filter(item="Panjabi", tier="mid").update(active=False)
        ItemPrice.objects.first().save()                       # a save bumps the content version
        table = db_access.get_item_prices()
        self.assertNotIn(prices.key("Panjabi", "men", "mid"), table)
        self.assertIn(prices.key("Panjabi", "men", "budget"), table)
        self.assertFalse(FashionProfile.objects.exists())
