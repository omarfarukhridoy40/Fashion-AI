"""GR-1: share cards (only ticked fields, never health or doctor data), sizes, Bangla, referral links."""

import io
from unittest import mock

from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from PIL import Image

from doctor.tests.helpers import make_user
from fashion.tests.test_fa10 import _post, _profile
from growth import cards, services
from growth.models import ReferralCode
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE


class CardRenderTest(SimpleTestCase):
    def test_both_sizes_and_both_scripts(self):
        for size, dims in cards.SIZES.items():
            png = cards.render("skin", size, "আমার ত্বকের ধরন", [("Skin type", "Combination"), ("ধরন", "মিশ্র (Combination)")],
                               "Made with Fashion AI · https://example.test/r/abc/")
            self.assertEqual(Image.open(io.BytesIO(png)).size, dims)

    def test_bangla_and_latin_runs_are_split(self):
        self.assertEqual(cards._runs("SPF ৩০ সানস্ক্রিন daily"), [(False, "SPF "), (True, "৩০ সানস্ক্রিন"), (False, " daily")])

    def test_the_vendored_fonts_and_licences_are_present(self):
        for name in ("NotoSans-Variable.ttf", "NotoSansBengali-Variable.ttf", "OFL-NotoSans.txt", "OFL-NotoSansBengali.txt"):
            self.assertTrue((cards.FONTS / name).is_file(), name)


class ShareCardTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user(631)
        self.client.force_login(self.user)

    def save_skin(self, **answers):
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, **dict({"plain_text_input": ""}, **answers))))

    def card(self, **query):
        return self.client.get(reverse("share_card"), query)

    def test_only_ticked_fields_reach_the_card(self):
        self.save_skin(pregnancy="yes")
        with mock.patch("growth.services.cards.render", return_value=b"png") as render:
            response = self.card(kind="skin", size="square", f=["skin_type"])
        self.assertEqual(response.status_code, 200)
        _kind, size, title, lines, footer = render.call_args.args[:5]
        self.assertEqual((size, [label for label, _v in lines]), ("square", ["Skin type"]))
        self.assertIn("/r/", footer)
        self.assertEqual(response["Cache-Control"], "private, no-store")

    def test_card_fields_never_include_health_or_doctor_data(self):
        self.save_skin(pregnancy="yes")
        self.assertEqual(set(services.FIELDS["skin"]), {"skin_type", "concerns", "goals"})
        self.assertEqual(set(services.FIELDS["suit"]), {"colour", "cut", "lapel", "fabric", "occasion"})
        values = services.available(self.user)["skin"]
        self.assertNotIn("pregnan", " ".join(str(v) for v in values.values()).lower())

    def test_a_real_png_is_served(self):
        self.save_skin()
        png = self.card(kind="skin", size="wide", f=["skin_type", "concerns"], download="1")
        self.assertEqual(Image.open(io.BytesIO(png.content)).size, (1200, 630))
        self.assertIn("attachment", png["Content-Disposition"])

    def test_red_flag_results_get_no_skin_card(self):
        self.save_skin(plain_text_input="it is bleeding and spreading fast")
        self.assertNotIn("skin", services.available(self.user))
        self.assertEqual(self.card(kind="skin", f=["skin_type"]).status_code, 404)

    def test_suit_and_capsule_cards(self):
        _profile(self.user)
        self.client.post(reverse("fashion_suit"), _post())
        with mock.patch("growth.services.cards.render", return_value=b"png") as render:
            self.assertEqual(self.card(kind="suit", f=["colour", "cut"]).status_code, 200)
            self.assertTrue(render.call_args.kwargs["swatch"].startswith("#"))
            self.assertEqual(self.card(kind="capsule", f=["season", "items"]).status_code, 200)
        page = self.client.get(reverse("share"), {"kind": "suit"})
        self.assertContains(page, 'data-testid="share-preview"')

    def test_bangla_card_and_fallback(self):
        self.save_skin()
        with mock.patch("growth.services.cards.render", return_value=b"png") as render:
            response = self.card(kind="skin", lang="bn", f=["skin_type"])
        self.assertEqual(response["Content-Language"], "bn" if cards.bangla_supported() else "en")
        if cards.bangla_supported():
            self.assertIn("ত্বক", render.call_args.args[2])
        with mock.patch("growth.views.cards.bangla_supported", return_value=False):
            self.assertEqual(self.card(kind="skin", lang="bn", f=["skin_type"])["Content-Language"], "en")

    def test_bad_requests_and_limits(self):
        self.save_skin()
        for query in ({"kind": "doctor"}, {"kind": "skin", "size": "huge"}, {"kind": "skin", "lang": "fr"}):
            self.assertEqual(self.card(**query).status_code, 404, query)
        with mock.patch("growth.views.rate_allowed", return_value=False):
            self.assertEqual(self.card(kind="skin", f=["skin_type"]).status_code, 429)
        self.client.logout()
        self.assertEqual(self.card(kind="skin").status_code, 302)

    def test_nothing_to_share(self):
        self.assertContains(self.client.get(reverse("share")), 'data-testid="share-nothing"')
        self.assertEqual(self.card(kind="skin", f=["skin_type"]).status_code, 404)

    def test_the_same_card_is_cached_and_does_not_use_the_limit(self):
        self.save_skin()
        with mock.patch("growth.services.cards.render", return_value=b"png") as render,                 mock.patch("growth.views.rate_allowed", return_value=True) as limit:
            self.card(kind="skin", f=["skin_type"])
            self.card(kind="skin", f=["skin_type"])
            self.assertEqual(render.call_count, 1)
            self.assertEqual(limit.call_count, 2)          # one render: the user limit and the client limit
            self.card(kind="skin", f=["skin_type", "concerns"])
            self.assertEqual(render.call_count, 2)

    def test_429_has_a_message(self):
        self.save_skin()
        with mock.patch("growth.views.rate_allowed", return_value=False):
            response = self.card(kind="skin", f=["skin_type"])
        self.assertEqual((response.status_code, response["Retry-After"]), (429, "3600"))
        self.assertTrue(response.content)


class ReferralTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_unknown_code_sets_nothing(self):
        self.client.get(reverse("referral", args=["nope1234"]))
        self.assertNotIn("ref", self.client.session)

    def test_the_first_code_is_kept(self):
        first, second = ReferralCode.for_user(make_user(634)), ReferralCode.for_user(make_user(635))
        self.client.get(reverse("referral", args=[first.code]))
        self.client.get(reverse("referral", args=[second.code]))
        self.assertEqual(self.client.session["ref"], first.code)

    def test_one_code_per_user_and_counted_visits(self):
        user = make_user(632)
        code = ReferralCode.for_user(user)
        self.assertEqual(ReferralCode.for_user(user), code)
        self.assertRegex(code.code, r"^[a-z2-9]{8}$")
        url = reverse("referral", args=[code.code])
        self.assertRedirects(self.client.get(url), reverse("home"), fetch_redirect_response=False)
        self.client.get(url)                                  # the same visitor again: counted once
        code.refresh_from_db()
        self.assertEqual(code.visits, 1)
        self.assertEqual(self.client.session["ref"], code.code)
        self.assertEqual(self.client.get(reverse("referral", args=["nope1234"])).status_code, 302)


class ShareApiTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_image_accept_header_and_anonymous(self):
        user = make_user(636)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        png = self.client.get("/api/v1/share/card/", {"kind": "skin", "f": "skin_type"}, HTTP_ACCEPT="image/png")
        self.assertEqual((png.status_code, png["Content-Type"]), (200, "image/png"))
        self.client.logout()
        self.assertIn(self.client.get("/api/v1/share/card/", {"kind": "skin"}).status_code, (401, 403))

    def test_options_and_card(self):
        user = make_user(633)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        options = self.client.get("/api/v1/share/").json()
        self.assertEqual([f["key"] for f in options["cards"]["skin"]["fields"]][:1], ["skin_type"])
        self.assertIn("/r/", options["referral_url"])
        png = self.client.get("/api/v1/share/card/", {"kind": "skin", "size": "square", "f": "skin_type"})
        self.assertEqual((png.status_code, png["Content-Type"]), (200, "image/png"))
        self.client.logout()
        self.assertIn(self.client.get("/api/v1/share/").status_code, (401, 403))
