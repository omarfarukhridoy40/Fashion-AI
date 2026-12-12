"""IC-7: the checker's web pages and /api/v1/ endpoints (EN + BN), the label note on every result, the personal verdict."""

from django.core.cache import cache
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.models import Product, ProductSuggestion
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

LABEL_NOTE = "We judge only what&#x27;s printed on the label."


def make_product(**extra):
    fields = dict(brand="Testbrand", name="Testbrand Calming Gel", variant="50ml", note="", ingredient_key="", is_recommendable=False,
                  category_id="moisturiser", inci_raw="Aqua, Glycerin, Niacinamide, Phenoxyethanol", source_url="https://example.com/gel",
                  source_kind="retailer", sold_at=["Shopone"], price_min_bdt=500, price_max_bdt=650)
    fields.update(extra)
    return Product.objects.create(**fields)


class PagesTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.product = make_product()

    def test_search_finds_the_product_and_offers_paste_and_suggest(self):
        page = self.client.get(reverse("ingredient_search"), {"q": "testbrand calming"})
        self.assertContains(page, "Testbrand Calming Gel")
        self.assertContains(page, reverse("product_check", args=[self.product.pk]))
        missing = self.client.get(reverse("ingredient_search"), {"q": "zzqqxxkkvv"})
        self.assertContains(missing, "We don't have this product yet")
        self.assertContains(missing, reverse("ingredient_paste"))
        self.assertContains(missing, reverse("product_suggest"))

    def test_product_page_signed_out(self):
        page = self.client.get(reverse("product_check", args=[self.product.pk]))
        self.assertContains(page, LABEL_NOTE)
        self.assertContains(page, "৳500–650")
        self.assertContains(page, "Shopone")
        self.assertContains(page, 'data-testid="ic-ingredients"')
        self.assertNotContains(page, 'data-testid="ic-verdict"')
        self.assertContains(page, "Sign in and take the skin quiz")
        self.assertEqual(page["Cache-Control"], "private, max-age=300")

    def test_product_page_with_a_profile_shows_the_verdict(self):
        user = make_user(731)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(reverse("product_check", args=[self.product.pk]))
        self.assertContains(page, 'data-testid="ic-verdict"')
        self.assertEqual(page["Cache-Control"], "no-store")

    def test_demo_and_unknown_products_are_404(self):
        demo = make_product(name="Testbrand Demo", is_demo=True)
        self.assertEqual(self.client.get(reverse("product_check", args=[demo.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("product_check", args=[999999])).status_code, 404)

    def test_paste(self):
        page = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Mercury, Glycerin"})
        self.assertContains(page, 'data-level="banned"')
        self.assertContains(page, LABEL_NOTE)
        self.assertEqual(page["Cache-Control"], "no-store")
        self.assertContains(self.client.post(reverse("ingredient_paste"), {"inci": "  "}), "Paste the ingredient list")

    def test_ingredient_page(self):
        page = self.client.get(reverse("ingredient_detail", args=["retinol"]))
        self.assertContains(page, "Source:")
        self.assertEqual(self.client.get(reverse("ingredient_detail", args=["no_such_thing"])).status_code, 404)

    def test_bangla(self):
        page = self.client.post(reverse("ingredient_paste") + "?lang=bn", {"inci": "Aqua, Mercury"}, HTTP_ACCEPT_LANGUAGE="bn")
        self.assertContains(page, "আমরা শুধু লেবেলে যা ছাপা আছে তা-ই বিচার করি।")

    def test_suggest_needs_sign_in_and_is_queued(self):
        self.assertEqual(self.client.get(reverse("product_suggest")).status_code, 302)
        self.client.force_login(make_user(732))
        response = self.client.post(reverse("product_suggest"), {"brand": "Fakeco", "name": "Fakeco Night Cream", "product": self.product.pk})
        self.assertEqual(response.status_code, 302)
        suggestion = ProductSuggestion.objects.get()
        self.assertEqual((suggestion.kind, suggestion.product), ("correction", self.product))


class ApiTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.product = make_product()

    def test_search_and_product_check(self):
        found = self.client.get("/api/v1/products/search/", {"q": "testbrand calming"}).json()
        self.assertEqual(found["products"][0]["pk"], self.product.pk)
        check = self.client.get(f"/api/v1/products/{self.product.pk}/check/")
        self.assertEqual(check.status_code, 200)
        body = check.json()
        self.assertEqual(body["product"]["name"], "Testbrand Calming Gel")
        self.assertIsNone(body["personal"])
        self.assertEqual(body["safety"]["label_note"], "We judge only what's printed on the label.")
        self.assertEqual(self.client.get("/api/v1/products/999999/check/").status_code, 404)

    def test_paste_check(self):
        body = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Hydroquinone"}, content_type="application/json").json()
        self.assertEqual(body["safety"]["level"], "restricted")
        for bad in ({}, {"inci": ""}, {"inci": "x" * 5001}, {"inci": 5}):
            self.assertEqual(self.client.post("/api/v1/ingredients/check/", bad, content_type="application/json").status_code, 400, bad)

    def test_ingredient_detail(self):
        self.assertEqual(self.client.get("/api/v1/ingredients/retinol/").json()["key"], "retinol")
        self.assertEqual(self.client.get("/api/v1/ingredients/nothing_here/").status_code, 404)

    def test_suggest(self):
        self.assertIn(self.client.post("/api/v1/products/suggest/", {"name": "X"}, content_type="application/json").status_code, (401, 403))
        self.client.force_login(make_user(733))
        made = self.client.post("/api/v1/products/suggest/", {"name": "Fakeco Night Cream"}, content_type="application/json")
        self.assertEqual((made.status_code, made.json()["kind"]), (201, "new"))
        self.assertEqual(self.client.post("/api/v1/products/suggest/", {"name": ""}, content_type="application/json").status_code, 400)

    def test_bangla_api(self):
        body = self.client.post("/api/v1/ingredients/check/?lang=bn", {"inci": "Aqua, Mercury"}, content_type="application/json",
                                HTTP_ACCEPT_LANGUAGE="bn").json()
        self.assertEqual(body["safety"]["label_note"], "আমরা শুধু লেবেলে যা ছাপা আছে তা-ই বিচার করি।")
