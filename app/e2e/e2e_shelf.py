"""F1 + F2 (Sprint 12): My Shelf on a phone, in English and Bangla, with axe on every state the owner and a visitor see."""

from doctor.tests.helpers import make_user

from .base import PHONE, E2ETestCase, expect

TOUCH = "a.btn, button.btn, .btn-primary, .lang-switch button"


class ShelfPhoneFlowTest(E2ETestCase):
    def setUp(self):
        super().setUp()
        from skin.models import Product
        Product.objects.get_or_create(
            name="Testbrand Glow Toner", defaults=dict(
                brand="Testbrand", variant="150ml", note="", ingredient_key="", is_recommendable=False, category_id="toner",
                inci_raw="Aqua, Glycolic Acid, Glycerin", source_url="https://example.com/toner", source_kind="retailer",
                sold_at=["Shopone"]))

    def test_shelf_in_english_and_bangla(self):
        for n, lang in enumerate(("en", "bn")):
            with self.subTest(lang=lang):
                self.run_flow(lang, make_user(870 + n))

    def run_flow(self, lang, user):
        page = self.page(PHONE, lang, user)
        page.goto("/shelf/")
        expect(page.get_by_test_id("shelf-consent")).to_be_visible()
        self.check_page(page, f"shelf-consent-{lang}")

        page.locator('[data-testid="shelf-consent"] input[name="consent"]').check()
        page.locator('[data-testid="shelf-consent"] button[type="submit"]').click()
        expect(page.get_by_test_id("shelf-add-list")).to_be_visible()
        self.check_page(page, f"shelf-empty-{lang}")
        self.assert_touch_targets(page, f"shelf-empty-{lang}", TOUCH)

        # A pasted list (a retinoid, used at night) and a catalogue product (an exfoliating acid, both routines): one clash.
        form = page.get_by_test_id("shelf-add-list")
        form.locator('input[name="name"]').fill("Night retinol serum")
        form.locator('textarea[name="inci"]').fill("Aqua, Retinol, Glycerin")
        form.locator('select[name="step"]').select_option("serum")
        form.locator('select[name="routine"]').select_option("pm")
        form.locator('button[type="submit"]').click()
        expect(page.get_by_test_id("shelf-item")).to_have_count(1)

        page.locator('input[name="q"]').fill("Glow Toner")
        page.locator('input[name="q"]').press("Enter")
        page.locator('form[action="/shelf/add/"] button[type="submit"]').first.click()
        expect(page.get_by_test_id("shelf-item")).to_have_count(2)
        expect(page.get_by_test_id("clash-note").first).to_be_visible()
        expect(page.get_by_test_id("provisional")).to_be_visible()
        expect(page.get_by_test_id("shelf-order-night")).to_be_visible()
        expect(page.get_by_test_id("patch-howto")).to_be_visible()
        self.check_page(page, f"shelf-two-items-{lang}")
        self.assert_touch_targets(page, f"shelf-two-items-{lang}", TOUCH)

        # F2: a patch test, then both products marked as reacted (the shared-ingredient list shows).
        page.locator('[data-testid="shelf-item"] button[value="start"]').first.click()
        expect(page.get_by_test_id("patch-test").first).to_be_visible()
        self.check_page(page, f"shelf-patch-{lang}")
        for _ in range(2):
            page.get_by_test_id("reacted").first.click()
            page.wait_for_load_state()
        expect(page.get_by_test_id("reacted-undo")).to_have_count(2)
        expect(page.get_by_test_id("reactions")).to_be_visible()
        self.check_page(page, f"shelf-reactions-{lang}")

        # D3: sharing on; the visitor's page (no sign-in) and its PNG card.
        page.locator('[data-testid="shelf-share"] button[value="on"]').click()
        link = page.locator('[data-testid="share-link"] input').input_value()
        self.assertIn("/shelf/s/", link)
        self.check_page(page, f"shelf-shared-on-{lang}")
        visitor = self.page(PHONE, lang)
        path = link[link.index("/shelf/s/"):]
        self.assertEqual(visitor.goto(path).status, 200)
        expect(visitor.get_by_test_id("clash-note").first).to_be_visible()
        self.check_page(visitor, f"shelf-shared-page-{lang}")
        self.assertEqual(visitor.goto(path.rstrip("/") + "/card.png").status, 200)

        # Delete everything: the consent box is back, the shared link is gone.
        page.locator('[data-testid="shelf-delete"] button[type="submit"]').click()
        expect(page.get_by_test_id("shelf-consent")).to_be_visible()
        self.check_page(page, f"shelf-deleted-{lang}")
        self.assertEqual(visitor.goto(path).status, 404)
