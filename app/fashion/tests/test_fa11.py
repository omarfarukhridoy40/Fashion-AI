"""FA-11: the shoes guide (rules, content, web and API)."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from fashion import db_access, labels, shoes
from fashion.migrations import _content_fa11
from fashion.models import FashionProfile, ShoeType, Shop
from skin.content_cache import clear_local_content

TYPES = [
    {"key": "oxford", "gender": "men", "monsoon_ok": False, "life_years": 3, "budget": [800, 1500], "mid": [2000, 3500], "premium": [6000, 15000]},
    {"key": "pump", "gender": "women", "monsoon_ok": False, "life_years": 2, "budget": [800, 1500], "mid": [2500, 4000], "premium": [4500, 6000]},
    {"key": "rain_eva", "gender": "any", "monsoon_ok": True, "life_years": 2, "budget": [180, 650], "mid": [600, 900], "premium": [2000, 2700]},
    {"key": "loafer", "gender": "any", "monsoon_ok": False, "life_years": 2, "budget": [400, 1350], "mid": [1500, 4000], "premium": [6000, 15000]},
]


def _pairing(key, gender="any", kind="casual", shoes_=("loafer",), colours=("black",), avoid_shoes=(), avoid_colours=()):
    return {"key": key, "gender": gender, "kind": kind, "shoes": list(shoes_), "colours": list(colours),
            "avoid_shoes": list(avoid_shoes), "avoid_colours": list(avoid_colours)}


PAIRINGS = [
    _pairing("suit_dark", "men", "formal", ("oxford", "loafer"), ("black", "dark_brown"), ("pump",), ("tan",)),
    _pairing("western_office", "women", "formal", ("pump", "oxford", "loafer")),
    _pairing("jeans", "any", "casual", ("loafer", "oxford", "pump"), ("white", "brown", "black")),
    _pairing("abaya_modest", "women", "casual", ("loafer",)),
    _pairing("rain_day", "any", "casual", ("rain_eva", "loafer"), ("black",), ("oxford", "loafer")),
]


class GuideRulesTest(SimpleTestCase):
    def keys(self, **kwargs):
        args = dict(gender="men", budget="mid", season="winter")
        args.update(kwargs)
        return [row["key"] for row in shoes.guide(TYPES, PAIRINGS, **args)]

    def test_rows_and_shoes_follow_the_clothing_set(self):
        self.assertEqual(self.keys(), ["suit_dark", "jeans"])
        rows = shoes.guide(TYPES, PAIRINGS, "women", "mid", "winter")
        self.assertEqual([row["key"] for row in rows], ["western_office", "jeans", "abaya_modest"])
        jeans = next(row for row in rows if row["key"] == "jeans")
        self.assertEqual([shoe["key"] for shoe in jeans["shoes"]], ["loafer", "pump"])   # no men's oxford

    def test_avoid_lists_drop_other_clothing_sets(self):
        row = shoes.guide(TYPES, PAIRINGS, "men", "mid", "winter")[0]
        self.assertEqual((row["avoid_shoes"], row["avoid_colours"]), ([], ["tan"]))

    def test_kind_filter(self):
        self.assertEqual(self.keys(kind="formal"), ["suit_dark"])
        self.assertEqual(self.keys(kind="casual"), ["jeans"])

    def test_price_comes_from_the_budget_tier(self):
        row = shoes.guide(TYPES, PAIRINGS, "men", "premium", "winter")[0]
        self.assertEqual(row["shoes"][0]["price"], [6000, 15000])

    def test_monsoon_puts_the_rain_row_first_and_warns_on_leather(self):
        rows = shoes.guide(TYPES, PAIRINGS, "men", "mid", "monsoon", kind="formal")
        self.assertEqual([row["key"] for row in rows], ["rain_day", "suit_dark"])   # the rain row ignores the kind filter
        self.assertFalse(rows[0]["shoes"][0]["rain_warning"])
        self.assertTrue(all(shoe["rain_warning"] for shoe in rows[1]["shoes"]))
        self.assertNotIn("rain_day", self.keys(season="summer"))

    def test_rain_row_lists_monsoon_safe_shoes_only(self):
        rain = shoes.guide(TYPES, PAIRINGS, "men", "mid", "monsoon")[0]
        self.assertEqual([shoe["key"] for shoe in rain["shoes"]], ["rain_eva"])

    def test_modest_profiles_see_modest_wear_first(self):
        rows = shoes.guide(TYPES, PAIRINGS, "women", "mid", "monsoon", modesty="hijab")
        self.assertEqual([row["key"] for row in rows][:2], ["rain_day", "abaya_modest"])

    def test_undertone_colours_move_first_but_keep_their_order(self):
        self.assertEqual(shoes.order_colours(["white", "brown", "black", "tan"], ["tan", "brown"]), ["brown", "tan", "white", "black"])
        self.assertEqual(shoes.order_colours(["white", "black"], ()), ["white", "black"])

    def test_first_buys_and_rules(self):
        buys = [{"tier": "mid", "gender": "men", "shoes": ["oxford", "ghost", "loafer"], "why": "w"}]
        self.assertEqual(shoes.first_buys(buys, TYPES, "men", "mid")[0], ["oxford", "loafer"])
        self.assertEqual(shoes.first_buys(buys, TYPES, "women", "mid"), ([], None))
        rules = [{"key": "a", "applies": "men"}, {"key": "b", "applies": "any"}, {"key": "c", "applies": "women"}]
        self.assertEqual([rule["key"] for rule in shoes.rules_for(rules, "women")], ["b", "c"])

    def test_cost_per_wear(self):
        self.assertEqual(shoes.cost_per_wear(TYPES[0], "mid"), 5.1)   # 2750 / (3 x 180) = 5.09


class ContentTest(TestCase):
    """RS-4e tables, loaded by data migration 0011."""

    def test_tables_loaded_with_bangla(self):
        data = db_access.get_shoe_content()
        self.assertEqual(len(data["types"]), len(_content_fa11.SHOE_TYPES))
        self.assertEqual(len(data["pairings"]), len(_content_fa11.SHOE_PAIRINGS))
        self.assertEqual(len(data["rules"]), len(_content_fa11.SHOE_RULES))
        self.assertEqual(len(data["first_buys"]), 6)
        for row in data["types"] + data["pairings"]:
            self.assertTrue(row["label_bn"] and row["note_bn"], row["key"])
        for row in data["rules"]:
            self.assertTrue(row["text_bn"], row["key"])

    def test_content_names_real_shoes_and_colours(self):
        data = db_access.get_shoe_content()
        known = {row["key"] for row in data["types"]}
        for row in data["pairings"]:
            with self.subTest(pairing=row["key"]):
                self.assertTrue(set(row["shoes"]) <= known)
                self.assertTrue(set(row["avoid_shoes"]) <= known)
                self.assertTrue(set(row["colours"] + row["avoid_colours"]) <= set(labels.SHOE_COLOUR))
                self.assertIn(row["kind"], shoes.KINDS)
        for row in data["first_buys"]:
            self.assertTrue(set(row["shoes"]) <= known)
        for row in data["types"]:
            for tier in shoes.TIERS:
                self.assertLessEqual(row[tier][0], row[tier][1])

    def test_every_person_gets_a_guide_and_first_buys(self):
        data = db_access.get_shoe_content()
        for gender in ("men", "women"):
            for budget in shoes.TIERS:
                for season in ("winter", "summer", "monsoon"):
                    with self.subTest(gender=gender, budget=budget, season=season):
                        rows = shoes.guide(data["types"], data["pairings"], gender, budget, season)
                        self.assertGreaterEqual(len(rows), 6)
                        self.assertTrue({"formal", "casual"} <= {row["kind"] for row in rows})
                        self.assertTrue(shoes.first_buys(data["first_buys"], data["types"], gender, budget)[0])
                        self.assertEqual(rows[0]["key"] == "rain_day", season == "monsoon")

    def test_apex_search_is_no_longer_linked(self):
        # RS-4e open question 1: the template returned no results on 10 Dec 2026. S8-10 (owner decision 12) re-checked it on
        # 11 Dec 2026 and it works, so migration 0013 links it again: this now expects it verified (reason: that re-check).
        self.assertTrue(Shop.objects.get(key="apex").verified)
        self.assertTrue(next(row for row in db_access.get_shops() if row["key"] == "apex")["verified"])


def _user(email="fa11@example.com", phone="01700001111"):
    return get_user_model().objects.create_user(first_name="F", last_name="S", email=email, username=email.split("@")[0],
                                                phone_number=phone, password="pw-test-12345")


def _profile(user, **extra):
    data = {"gender": "women", "persona": "office_women", "occasions": ["office"], "budget": "budget", "modesty": "hijab", "city": "dhaka",
            "measure_unit": "in", "measurements": {}, "body_shape": "w_rectangle", "shape_source": "picked", "skin_depth": "medium",
            "depth_source": "picked", "cloth_test": "warm", "metal_test": "warm", "undertone": "warm", "consent_at": timezone.now()}
    data.update(extra)
    return FashionProfile.objects.create(user=user, **data)


class ShoesWebTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("fashion_shoes")).status_code, 302)

    def test_without_a_profile(self):
        response = self.client.get(reverse("fashion_shoes"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.context["gender"], response.context["budget"]), ("men", "mid"))
        self.assertContains(response, 'data-outfit="suit_dark"')
        self.assertContains(response, reverse("fashion_profile"))

    def test_profile_sets_the_defaults(self):
        _profile(self.user)
        response = self.client.get(reverse("fashion_shoes"), {"season": "winter"})
        self.assertEqual((response.context["gender"], response.context["budget"]), ("women", "budget"))
        self.assertEqual(response.context["outfits"][0]["key"], "abaya_modest")
        self.assertNotContains(response, 'data-outfit="suit_dark"')
        self.assertContains(response, 'data-testid="first-buys"')

    def test_query_overrides_and_bad_values(self):
        response = self.client.get(reverse("fashion_shoes"), {"gender": "women", "budget": "premium", "kind": "formal", "season": "x"})
        self.assertEqual((response.context["gender"], response.context["budget"], response.context["kind"]), ("women", "premium", "formal"))
        self.assertTrue(all(outfit["kind"] == "formal" for outfit in response.context["outfits"] if outfit["key"] != "rain_day"))
        self.assertEqual(self.client.get(reverse("fashion_shoes"), {"gender": "<b>"}).context["gender"], "men")

    def test_monsoon_rain_warning(self):
        response = self.client.get(reverse("fashion_shoes"), {"season": "monsoon"})
        self.assertEqual(response.context["outfits"][0]["key"], "rain_day")
        self.assertContains(response, 'data-testid="rain-warning"')

    def test_search_links_only_to_verified_https_shops(self):
        response = self.client.get(reverse("fashion_shoes"), {"budget": "mid"})
        urls = [link["url"] for outfit in response.context["outfits"] for shoe in outfit["shoes"] for link in shoe["links"]]
        self.assertTrue(urls)
        self.assertTrue(all(url.startswith("https://") for url in urls))
        # S8-10: Apex is verified again (re-checked 11 Dec 2026), so its links may appear; they must be https like the rest.
        self.assertTrue(all(url.startswith("https://apex4u.com/") for url in urls if "apex4u.com" in url))

    def test_bangla_page(self):
        response = self.client.get(reverse("fashion_shoes"), HTTP_ACCEPT_LANGUAGE="bn")
        self.assertContains(response, _content_fa11.SHOE_TYPES[0]["label_bn"])
        self.assertContains(response, "জুতা")

    def test_section_is_live(self):
        self.assertContains(self.client.get(reverse("fashion_home")), reverse("fashion_shoes"))


class ShoesApiTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_auth_required(self):
        self.client.logout()
        self.assertIn(self.client.get(reverse("api_fashion_shoes")).status_code, (401, 403))

    def test_guide(self):
        _profile(self.user, gender="men", persona="office_men", body_shape="m_rectangle", modesty="regular", budget="mid", undertone="cool")
        body = self.client.get(reverse("api_fashion_shoes"), {"season": "summer", "kind": "formal"}).json()
        self.assertEqual((body["gender"], body["budget"], body["season"], body["kind"]), ("men", "mid", "summer", "formal"))
        suit = next(outfit for outfit in body["outfits"] if outfit["key"] == "suit_dark")
        self.assertEqual(suit["shoes"][0]["price"], {"tier": "mid", "low": 2000, "high": 3500, "currency": "BDT"})
        self.assertEqual(suit["colours"][0]["key"], "black")   # cool undertone: black and burgundy first
        self.assertEqual([shoe["key"] for shoe in body["first_buys"]["shoes"]], ["oxford", "loafer", "sneaker_leather", "rain_eva"])
        self.assertTrue(body["rules"])

    def test_bangla(self):
        body = self.client.get(reverse("api_fashion_shoes"), {"season": "winter"}, HTTP_ACCEPT_LANGUAGE="bn").json()
        self.assertEqual(body["outfits"][0]["label"], _content_fa11.SHOE_PAIRINGS[0]["label_bn"])


class ReviewFollowUpTest(TestCase):
    """FA-11 django review: M5 (API rejects bad parameters), cache invalidation, idempotent loader, M1 (map lives in shoes.py)."""

    def setUp(self):
        self.client.force_login(_user())
        self.addCleanup(clear_local_content)
        self.addCleanup(cache.clear)

    def test_api_rejects_invalid_parameters(self):
        response = self.client.get(reverse("api_fashion_shoes"), {"kind": "formall", "budget": "cheap"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()["errors"]), {"kind", "budget"})

    def test_api_empty_parameter_means_default(self):
        self.assertEqual(self.client.get(reverse("api_fashion_shoes"), {"kind": ""}).status_code, 200)

    def test_web_page_still_falls_back(self):
        self.assertEqual(self.client.get(reverse("fashion_shoes"), {"kind": "formall"}).status_code, 200)

    def test_saving_a_shoe_type_refreshes_the_guide(self):
        db_access.get_shoe_content()
        ShoeType.objects.filter(key="oxford").update(label="x")   # .update() skips signals: the cached copy stays
        ShoeType.objects.get(key="oxford").save()                  # a save (admin) bumps the content version
        self.assertEqual(next(row for row in db_access.get_shoe_content()["types"] if row["key"] == "oxford")["label"], "x")

    def test_loader_is_idempotent(self):
        call_command("load_fashion_data", stdout=StringIO())
        call_command("load_fashion_data", stdout=StringIO())
        self.assertEqual(ShoeType.objects.count(), len(_content_fa11.SHOE_TYPES))
        self.assertTrue(Shop.objects.get(key="apex").verified)      # S8-10: the later re-check wins over FA-11's correction

    def test_undertone_map_is_in_the_rules_module(self):
        self.assertEqual(shoes.UNDERTONE_SHOE_COLOURS["cool"][0], "black")
        self.assertFalse(hasattr(_content_fa11, "UNDERTONE_SHOE_COLOURS"))
