"""
IC-8b: two fixes from the PR #10 review. The checker's usage counts (ic_check, ic_search) are saved and shown on the
staff page, and no signed-in checker page or API answer is browser-cached (no-store), signed out keeps private, max-age=300.
"""

from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from doctor.tests.helpers import make_user
from metrics.models import DailyEventCount
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_ic7 import make_product
from skin.tests.test_red_flag import BASE

SIGNED_OUT = "private, max-age=300"


def count(name):
    return sum(DailyEventCount.objects.filter(name=name).values_list("count", flat=True))


class UsageCountTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.product = make_product()

    def test_checker_events_are_known(self):
        self.assertIn("ic_check", DailyEventCount.EVENTS)
        self.assertIn("ic_search", DailyEventCount.EVENTS)

    def test_web_check_and_search_are_counted(self):
        self.client.get(reverse("product_check", args=[self.product.pk]))
        self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Glycerin"})
        self.assertEqual(count("ic_check"), 2)
        self.client.get(reverse("ingredient_search"), {"q": "testbrand"})
        self.client.get(reverse("ingredient_search"), {"q": "  "})          # no query: not a search
        self.assertEqual(count("ic_search"), 1)

    def test_api_check_and_search_are_counted(self):
        self.client.get(reverse("api_product_check", args=[self.product.pk]))
        self.client.post(reverse("api_ingredient_check"), {"inci": "Aqua, Glycerin"}, content_type="application/json")
        self.assertEqual(count("ic_check"), 2)
        self.client.get(reverse("api_product_search"), {"q": "testbrand"})
        self.client.get(reverse("api_product_search"), {"q": ""})
        self.assertEqual(count("ic_search"), 1)

    def test_staff_page_shows_the_checker_counts(self):
        self.client.get(reverse("product_check", args=[self.product.pk]))
        self.client.get(reverse("ingredient_search"), {"q": "testbrand"})
        self.client.force_login(make_user(881, is_staff=True))
        page = self.client.get("/staff/metrics/")
        self.assertContains(page, "<th scope=\"col\">ic_check</th>", html=False)
        self.assertContains(page, "<th scope=\"col\">ic_search</th>", html=False)
        self.assertContains(page, 'data-testid="daily" tabindex="0" role="region"')
        report = self.client.get("/api/v1/staff/metrics/").json()
        self.assertEqual((report["totals"]["ic_check"], report["totals"]["ic_search"]), (1, 1))


class CacheHeaderTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.product = make_product()
        self.api = APIClient()

    def web_pages(self):
        return [self.client.get(reverse("product_check", args=[self.product.pk])),
                self.client.get(reverse("ingredient_search"), {"q": "testbrand"}),
                self.client.get(reverse("ingredient_detail", args=["retinol"]))]

    def api_answers(self):
        return [self.api.get(reverse("api_product_check", args=[self.product.pk])),
                self.api.get(reverse("api_product_search"), {"q": "testbrand"}),
                self.api.get(reverse("api_ingredient_detail", args=["retinol"]))]

    def assert_headers(self, responses, expected):
        for response in responses:
            self.assertEqual(response.status_code, 200, response.wsgi_request.path)
            self.assertEqual(response["Cache-Control"], expected, response.wsgi_request.path)

    def test_signed_out_is_cached_privately(self):
        self.assert_headers(self.web_pages(), SIGNED_OUT)
        self.assert_headers(self.api_answers(), SIGNED_OUT)

    def test_signed_in_without_a_profile_is_never_stored(self):
        user = make_user(882)
        self.client.force_login(user)
        self.api.force_authenticate(user)
        self.assert_headers(self.web_pages(), "no-store")
        self.assert_headers(self.api_answers(), "no-store")

    def test_signed_in_with_a_profile_is_never_stored(self):
        user = make_user(883)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        self.api.force_authenticate(user)
        self.assert_headers(self.web_pages(), "no-store")
        self.assert_headers(self.api_answers(), "no-store")
