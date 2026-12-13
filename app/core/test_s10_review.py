"""
Sprint 10 security and django review follow-up (12 Dec 2026).

S1 a camera scan is kept only under the consent ticked on that submission; S2 the per-owner count and the insert run in one
transaction with the user row locked; S3 an opt-out link signed with a rotated-out key works while that key is in
SECRET_KEY_FALLBACKS; S5 the marketing CSV needs its own permission and is streamed; S6 checker pages whose Cache-Control
depends on the sign-in say "Vary: Cookie"; D1 load_fashion_data keeps admin edits and admin-added shops; D2 each app CSV copy
equals its docs/data source (skipped when docs/ isn't mounted); D3 the price import bumps the content version itself; D4 the
sunscreen list never changes its cached rows, and the checker's tables come from caches.
"""

import copy
import csv
import hashlib
import io
import json
from io import StringIO
from pathlib import Path
from unittest import skipUnless

from django.conf import settings
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Permission
from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.http import StreamingHttpResponse
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from hypothesis import given
from hypothesis import settings as hypothesis_settings
from hypothesis import strategies as st
from hypothesis.extra.django import TestCase as HypothesisTestCase

from core.hypothesis_profiles import db_examples
from doctor.tests.helpers import make_user
from skin import camera_scans
from skin.models import CameraScan
from skin.tests.helpers import SeededTestCase
from skin.tests.test_df1 import API_ANSWERS, make_user as make_scan_user, payload, scan_post
from skin.tests.test_ic7 import make_product
from skin.views import CONSENT_VERSION
from user import marketing

LOCMEM = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "s10-review"}}
OLD_KEY = "old-secret-key-for-the-rotation-test-0123456789abcdef"
NEW_KEY = "new-secret-key-for-the-rotation-test-0123456789abcdef"


@override_settings(CACHES=LOCMEM)
class ScanConsentTest(SeededTestCase):
    """S1: no scan without the consent ticked on this submission (web, API and save_scan itself)."""

    def setUp(self):
        cache.clear()

    def test_save_scan_refuses_without_this_submissions_consent(self):
        user = make_scan_user("s1@example.com")
        for consent in (None, "", "no", "on", True):
            self.assertIsNone(camera_scans.save_scan(scan_post(consent=False), consent=consent, user=user,
                                                     consent_version=CONSENT_VERSION), consent)
        self.assertIsNone(camera_scans.save_scan(scan_post(), consent="yes", user=user, consent_version="2026-12-3"))
        self.assertFalse(CameraScan.objects.exists())
        self.assertIsNotNone(camera_scans.save_scan(scan_post(), consent="yes", user=user, consent_version=CONSENT_VERSION))

    def test_the_web_confirm_without_consent_keeps_no_scan(self):
        self.client.post(reverse("confirm_result"), scan_post(consent=False))
        self.assertFalse(CameraScan.objects.exists())

    def test_the_api_needs_consent_true_to_keep_a_scan(self):
        user = make_scan_user("s1api@example.com")
        self.client.force_login(user)
        body = dict(API_ANSWERS, consent=False, save=True, camera_oiliness="marked", camera_scan=payload())
        response = self.client.post("/api/v1/skin/analyze/", body, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("consent", response.json())
        no_field = {k: v for k, v in body.items() if k != "consent"}
        self.assertEqual(self.client.post("/api/v1/skin/analyze/", no_field, content_type="application/json").status_code, 400)
        self.assertFalse(CameraScan.objects.exists())
        # SEC-1: a signed-in save names the consent version the client showed (sent without it before SEC-1).
        ok = self.client.post("/api/v1/skin/analyze/", dict(body, consent=True, consent_version=CONSENT_VERSION),
                              content_type="application/json")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(CameraScan.objects.filter(user=user).count(), 1)


@override_settings(CACHES=LOCMEM)
class ScanRaceTest(SeededTestCase):
    """S2: for a signed-in owner the count, the repeat check and the insert run with the user row locked."""

    def test_the_user_row_is_locked(self):
        user = make_scan_user("s2@example.com")
        with CaptureQueriesContext(connection) as queries:
            self.assertIsNotNone(camera_scans.save_scan(scan_post(), consent="yes", user=user, consent_version=CONSENT_VERSION))
        sql = [q["sql"] for q in queries.captured_queries]
        locks = [i for i, s in enumerate(sql) if "FOR UPDATE" in s and "user_user" in s]
        inserts = [i for i, s in enumerate(sql) if s.startswith("INSERT") and "skin_camerascan" in s]
        self.assertTrue(locks and inserts and locks[0] < inserts[0], sql)

    def test_a_session_owner_takes_no_lock(self):
        with CaptureQueriesContext(connection) as queries:
            self.assertIsNotNone(camera_scans.save_scan(scan_post(), consent="yes", session_key="s2-session",
                                                        consent_version=CONSENT_VERSION))
        self.assertFalse([q for q in queries.captured_queries if "FOR UPDATE" in q["sql"]])


class UnsubscribeKeyRotationTest(TestCase):
    """S3: a link signed with the old key keeps working while the old key is in SECRET_KEY_FALLBACKS."""

    def test_old_links_survive_a_rotation_with_the_fallback(self):
        user = make_user(1501)
        marketing.opt_in(user)
        with override_settings(SECRET_KEY=OLD_KEY):
            token = marketing.unsubscribe_token(user)
        with override_settings(SECRET_KEY=NEW_KEY, SECRET_KEY_FALLBACKS=[]):
            self.assertIsNone(marketing.pk_from_token(token))
        with override_settings(SECRET_KEY=NEW_KEY, SECRET_KEY_FALLBACKS=[OLD_KEY]):
            self.assertEqual(marketing.pk_from_token(token), user.pk)
            self.client.post(reverse("marketing_unsubscribe", args=[token]))
        user.refresh_from_db()
        self.assertFalse(user.marketing_opt_in)


class StaffCsvPermissionTest(TestCase):
    """S5: is_staff alone is not enough; the CSV needs user.export_marketing (or a superuser) and is streamed."""

    url = "/staff/marketing-opt-ins.csv"

    def setUp(self):
        self.someone = make_user(1511)
        marketing.opt_in(self.someone)

    def test_plain_staff_is_refused_and_nothing_is_logged(self):
        staff = make_user(1512, is_staff=True)
        self.client.force_login(staff)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertNotIn(self.someone.email.encode(), response.content)
        self.assertFalse(LogEntry.objects.exists())

    def rows(self, user):
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response, StreamingHttpResponse)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        return list(csv.reader(io.StringIO(b"".join(response.streaming_content).decode())))

    def test_staff_with_the_permission_and_a_superuser_get_it(self):
        staff = make_user(1513, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="export_marketing", content_type__app_label="user"))
        self.assertIn(self.someone.email, [row[0] for row in self.rows(staff)])
        boss = make_user(1514, is_staff=True)
        type(boss).objects.filter(pk=boss.pk).update(is_superuser=True)
        boss.refresh_from_db()
        self.assertEqual(self.rows(boss)[0], ["email", "opted_in_at", "text_version"])
        self.assertEqual(LogEntry.objects.count(), 2)

    def test_the_rows_are_capped(self):
        staff = make_user(1515, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="export_marketing", content_type__app_label="user"))
        marketing.opt_in(make_user(1516))
        with self.settings(MARKETING_CSV_MAX_ROWS=1):
            rows = self.rows(staff)
        self.assertEqual(len(rows), 2)                          # the header and one row
        self.assertIn("1 rows", LogEntry.objects.get().change_message)


@override_settings(CACHES=LOCMEM)
class CheckerVaryTest(SeededTestCase):
    """S6: the checker pages (and their API twins) change Cache-Control with the sign-in, so caches must key on the cookie."""

    def test_vary_cookie(self):
        from skin.tests.test_ic9 import entry

        cache.clear()
        product = make_product(category_id="sunscreen", name="Testbrand Sun SPF 50", variant="50 ml")
        urls = [reverse("ingredient_search") + "?q=testbrand", reverse("product_check", args=[product.pk]),
                reverse("medicine_check", args=[entry("Elocon").pk]), reverse("sunscreen_list")]
        for url in urls:
            vary = self.client.get(url).get("Vary", "")
            self.assertIn("Cookie", vary, url)
        api = self.client.get(reverse("api_medicine_check", args=[entry("Elocon").pk]))
        self.assertIn("Cookie", api.get("Vary", ""))
        self.assertIn("Authorization", api.get("Vary", ""))


class FashionReloadKeepsShopsTest(TestCase):
    """D1: load_fashion_data no longer wipes the shops: an admin's edit and an admin-added shop survive."""

    def test_admin_edits_and_added_shops_survive(self):
        from fashion.models import Shop

        call_command("load_fashion_data", stdout=StringIO())
        count = Shop.objects.count()
        Shop.objects.filter(key="daraz").update(name="Daraz (edited by an admin)", search_url_template="https://x.example/?q={q}")
        Shop.objects.create(key="admin-shop", name="An Admin Shop", position=99)
        Shop.objects.filter(key="aarong").delete()
        call_command("load_fashion_data", stdout=StringIO())
        daraz = Shop.objects.get(key="daraz")
        self.assertEqual((daraz.name, daraz.search_url_template), ("Daraz (edited by an admin)", "https://x.example/?q={q}"))
        self.assertTrue(Shop.objects.filter(key="admin-shop").exists())
        self.assertTrue(Shop.objects.filter(key="aarong").exists())          # a missing seed shop comes back
        self.assertEqual(Shop.objects.count(), count + 1)

    def test_a_renamed_shop_is_not_added_again(self):
        # QA-3 (the R-100 property found it): the reload merged shops by name only, so a shop an admin renamed came back
        # as a second shop (renaming all 28 made 54).
        from fashion.models import Shop

        call_command("load_fashion_data", stdout=StringIO())
        count = Shop.objects.count()
        Shop.objects.filter(key="aarong").update(name="Aarong Lifestyle Store")
        Shop.objects.filter(key="yellow").update(name="Yellow by Beximco")
        call_command("load_fashion_data", stdout=StringIO())
        self.assertEqual(Shop.objects.count(), count)
        self.assertEqual(Shop.objects.get(key="aarong").name, "Aarong Lifestyle Store")

    def test_an_admin_website_is_kept(self):
        # QA-3 (the R-100 property found it): every reload set the website from the shop CSV again. It now fills it only
        # when the shop has none.
        from fashion.models import Shop

        call_command("load_fashion_data", stdout=StringIO())
        Shop.objects.filter(key="aarong").update(website="https://admin.example/aarong")
        call_command("load_fashion_data", stdout=StringIO())
        self.assertEqual(Shop.objects.get(key="aarong").website, "https://admin.example/aarong")


class MergeShopsEvidenceTest(TestCase):
    """Django review M1 (13 Dec 2026): a CSV row takes over an existing shop whose name is not in the CSV only with evidence
    that it is that shop (its FA-9 seed key, or a source URL they share), and never two rows the same shop."""

    def merge(self, rows):
        import csv
        import tempfile

        from fashion.models import Shop
        from fashion.price_data import merge_shops
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shop_name", "website", "source_urls"])
            writer.writerows(rows)
        return merge_shops(Shop, handle.name)

    def make(self, key, name, sources):
        from fashion.models import Shop
        return Shop.objects.create(key=key, name=name, position=900, search_url_template="", verified=False, tiers=[],
                                   categories=[], genders=[], website="", sources=sources, research={})

    def test_an_admin_shop_with_a_matching_key_but_no_shared_source_is_not_taken_over(self):
        from fashion.models import Shop
        mine = self.make("handloom-house", "My Own Shop", ["https://admin.example/mine"])
        self.merge([["Handloom House", "", "https://research.example/handloom"]])
        mine.refresh_from_db()
        self.assertEqual((mine.name, mine.sources), ("My Own Shop", ["https://admin.example/mine"]))
        self.assertTrue(Shop.objects.filter(name="Handloom House").exists())

    def test_two_rows_never_merge_into_one_shop(self):
        from fashion.models import Shop
        self.make("bangladesh-handloom", "Renamed By Admin", ["https://research.example/a", "https://research.example/b"])
        self.merge([["Bangladesh Handloom Emporium", "", "https://research.example/a"],
                    ["Bangladesh Handloom Exports", "", "https://research.example/b"]])
        self.assertEqual(Shop.objects.filter(name__startswith="Bangladesh Handloom").count(), 1)
        self.assertTrue(Shop.objects.filter(name="Renamed By Admin").exists())

    def test_a_renamed_research_shop_is_found_by_its_sources(self):
        from fashion.models import Shop
        self.merge([["Alpha Fashion House", "", "https://research.example/one"],
                    ["Alpha Fashion Housing", "", "https://research.example/two"]])
        second = Shop.objects.get(name="Alpha Fashion Housing")
        Shop.objects.filter(pk=second.pk).update(name="Alpha Two (renamed)")
        count = Shop.objects.count()
        self.merge([["Alpha Fashion House", "", "https://research.example/one"],
                    ["Alpha Fashion Housing", "", "https://research.example/two"]])
        self.assertEqual(Shop.objects.count(), count)
        self.assertEqual(Shop.objects.get(pk=second.pk).name, "Alpha Two (renamed)")


SHOP_FIELDS = ("name", "search_url_template", "website", "position")


class FashionReloadPropertyTest(HypothesisTestCase):
    """QA-3, ledger R-100 (priority): for any admin edit or added shop, load_fashion_data keeps it and adds no duplicate."""

    @classmethod
    def setUpTestData(cls):
        call_command("load_fashion_data", stdout=StringIO())

    # Ledger T6 (Sprint 13): no per-example deadline. Each example runs a full load_fashion_data against the database, which
    # took 1.93 s once in a loaded --parallel run (FlakyFailure; 0.98 s on the retry). The test checks reload behaviour, not speed.
    @hypothesis_settings(max_examples=db_examples(), deadline=None)
    @given(st.integers(min_value=0), st.sampled_from(SHOP_FIELDS), st.text(alphabet="abcdefghij klmnop", min_size=3, max_size=30),
           st.integers(min_value=0, max_value=500), st.booleans())
    def test_r100_any_admin_edit_or_added_shop_survives_a_reload(self, index, field, text, position, add_shop):
        from fashion.models import Shop

        shops = list(Shop.objects.order_by("key"))
        shop = shops[index % len(shops)]
        value = {"name": f"Admin {text}".strip()[:120], "search_url_template": f"https://admin.example/?q={{q}}&t={text.strip()}",
                 "website": f"https://admin.example/{text.strip().replace(' ', '-')}", "position": position}[field]
        Shop.objects.filter(pk=shop.pk).update(**{field: value})
        if add_shop:
            Shop.objects.create(key="admin-added", name=f"Zq Admin Shop {text}"[:120], position=99)
        count = Shop.objects.count()
        call_command("load_fashion_data", stdout=StringIO())
        self.assertEqual(Shop.objects.count(), count, (shop.key, field, value))
        self.assertEqual(getattr(Shop.objects.get(pk=shop.pk), field), value)
        self.assertEqual(Shop.objects.filter(key="admin-added").exists(), add_shop)


DOCS = Path(settings.BASE_DIR).parent / "docs"
CSV_PAIRS = (
    ("skin/ingredient_data/steroid_medicines_2026_12_12.csv", "data/steroid-medicines-2026-12-12.csv"),
    ("fashion/data/fashion_item_prices_2026_12_11.csv", "data/fashion/fashion-item-prices.csv"),
    ("fashion/data/fashion_shops_2026_12_11.csv", "data/fashion/fashion-shops.csv"),
)


def _sha256(path):
    # Line endings folded: a Windows checkout (autocrlf) must not differ from Linux.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class CsvCopiesTest(TestCase):
    """D2: the dated copies in app/ (the container mounts only ./app) equal their docs/data source."""

    @skipUnless(DOCS.is_dir(), "docs/ is not mounted here (the container mounts only ./app)")
    def test_each_copy_equals_its_source(self):
        for copy_path, source in CSV_PAIRS:
            with self.subTest(copy=copy_path):
                self.assertEqual(_sha256(Path(settings.BASE_DIR) / copy_path), _sha256(DOCS / source))

    def test_the_app_copies_exist(self):
        for copy_path, _source in CSV_PAIRS:
            self.assertTrue((Path(settings.BASE_DIR) / copy_path).is_file(), copy_path)


@override_settings(CACHES=LOCMEM)
class PriceImportBumpTest(TestCase):
    """D3: import_prices bumps the content version itself."""

    def test_import_prices_bumps(self):
        from fashion import price_data
        from fashion.models import ItemPrice
        from skin.content_cache import content_version

        before = content_version()
        with self.captureOnCommitCallbacks(execute=True):
            price_data.import_prices(ItemPrice)
        self.assertGreater(content_version(), before)


@override_settings(CACHES=LOCMEM)
class SunscreenCacheTest(SeededTestCase):
    """D4: the personal verdicts on the sunscreen list leave the shared cached rows as they were; tables() reads caches."""

    def test_cached_rows_are_not_mutated_and_tables_are_cached(self):
        from skin.ingredients import service
        from skin.trend_views import trend_user

        cache.clear()
        make_product(category_id="sunscreen", name="Testbrand Sun SPF 50", variant="50 ml",
                     inci_raw="Aqua, Zinc Oxide, Fragrance, Salicylic Acid, Retinol")
        before = copy.deepcopy(service._sunscreen_rows())
        user = make_scan_user("d4@example.com")
        from skin.models import UserSkinProfile
        UserSkinProfile.objects.create(linked_user=user, skin_type="Sensitive", top_concerns="acne", consent_version=CONSENT_VERSION,
                                       raw_input={"pregnancy": ["pregnant"], "reaction": ["stings"], "concerns": ["acne"]})
        rows = service.sunscreen_list(trend_user(user))
        self.assertTrue(rows)
        self.assertEqual(json.dumps(service._sunscreen_rows(), sort_keys=True, default=str), json.dumps(before, sort_keys=True, default=str))
        service.tables()
        with self.assertNumQueries(0):
            service.tables()
