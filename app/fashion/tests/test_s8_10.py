"""
S8-10 (owner decision 12): prices use Bangla digits when the language is Bangla; the Apex search link was re-checked
on 11 Dec 2026 (its search page lists loafers with prices once its script runs) and is linked again. Rain advice keeps
following the calendar season (June to October), with no weather service: test_fa11 covers that.
"""

import re
from io import StringIO

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import translation

from fashion import db_access
from fashion.models import Shop
from fashion.services import _taka
from fashion.tests.test_fa11 import _user


class BanglaDigitsTest(SimpleTestCase):
    def test_s8_10_prices_follow_the_language(self):
        with translation.override("en"):
            self.assertEqual(_taka(12500), "12,500")
        with translation.override("bn"):
            self.assertEqual(_taka(12500), "১২,৫০০")
            self.assertEqual(_taka(0), "০")


class ShoePricesInBanglaTest(TestCase):
    def test_s8_10_the_shoes_page_in_bangla_has_bangla_digits_in_prices(self):
        self.client.force_login(_user())
        response = self.client.get(reverse("fashion_shoes"), {"budget": "mid"}, HTTP_ACCEPT_LANGUAGE="bn")
        self.assertEqual(response.status_code, 200)
        prices = re.findall(r"৳\s*([^\s<]+)", response.content.decode())
        self.assertTrue(prices)
        for text in prices:
            self.assertFalse(re.search(r"[0-9]", text), text)

    def test_s8_10_apex_is_verified_again(self):
        self.assertTrue(Shop.objects.get(key="apex").verified)
        self.assertIsNotNone(Shop.objects.get(key="apex").last_checked)
        self.assertTrue(next(row for row in db_access.get_shops() if row["key"] == "apex")["verified"])

    def test_s8_10_the_loader_keeps_apex_verified(self):
        call_command("load_fashion_data", stdout=StringIO())
        self.assertTrue(Shop.objects.get(key="apex").verified)
