"""FA-9: the Needs Planner (rules, content, web and API)."""

from unittest import mock

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from fashion import db_access, logic
from fashion.migrations import _content_fa9
from fashion.models import CapsuleItem, FashionProfile


def _item(key, **extra):
    item = {"key": key, "label": key, "category": "top", "gender": "any", "seasons": ["winter", "summer", "monsoon"],
            "personas": ["all"], "qty": 2, "life_years": 2, "wears_per_year": 50, "budget": [100, 300], "mid": [1000, 1400],
            "premium": [3000, 5000], "modest": True, "priority": 1, "search": key}
    item.update(extra)
    return item


SHOPS = [
    {"key": "a", "name": "A", "template": "https://a.example/s?q={q}", "verified": True, "tiers": ["budget"], "categories": ["top"],
     "genders": ["women", "men"]},
    {"key": "b", "name": "B", "template": "https://b.example/{q}", "verified": False, "tiers": ["budget"], "categories": ["top"],
     "genders": ["women", "men"]},
    {"key": "c", "name": "C", "template": "https://c.example/?s={q}", "verified": True, "tiers": ["mid"], "categories": ["top"],
     "genders": ["men"]},
]


class SeasonTest(SimpleTestCase):
    def test_every_month_has_one_season(self):
        expected = {1: "winter", 2: "winter", 3: "summer", 5: "summer", 6: "monsoon", 10: "monsoon", 11: "winter", 12: "winter"}
        for month, season in expected.items():
            with self.subTest(month=month):
                self.assertEqual(logic.season_for_month(month), season)
        self.assertEqual({logic.season_for_month(month) for month in range(1, 13)}, set(logic.SEASONS))


class PlanRulesTest(SimpleTestCase):
    """RS-4d §6.2-6.3."""

    def plan(self, items, owned=None, persona="student", gender="women", modesty="regular", budget="budget", season="winter"):
        return logic.plan(items, owned or {}, persona, gender, modesty, budget, season)

    def test_cost_per_wear_is_tier_midpoint_over_lifetime_wears(self):
        self.assertEqual(logic.cost_per_wear(_item("x"), "mid"), 12)   # 1200 / (2 x 50)

    def test_owned_items_drop_out_and_gaps_count(self):
        capsule, next_items = self.plan([_item("a"), _item("b", category="bottom")], owned={"a": 2, "b": 1})
        self.assertEqual([entry["key"] for entry in next_items], ["b"])
        self.assertEqual({entry["key"]: entry["gap"] for entry in capsule}, {"a": 0, "b": 1})

    def test_core_before_optional(self):
        items = [_item("extra", priority=3, category="bottom"), _item("core", priority=1)]
        self.assertEqual(self.plan(items, persona="creative")[1][0]["key"], "core")

    def test_this_season_beats_next_and_other_seasons_never_show(self):
        items = [_item("summer_only", seasons=["summer"]), _item("winter_only", seasons=["winter"], category="bottom"),
                 _item("monsoon_only", seasons=["monsoon"], category="outer")]
        capsule, next_items = self.plan(items, season="winter")
        self.assertEqual([entry["key"] for entry in next_items], ["winter_only", "summer_only"])
        self.assertTrue(next_items[1]["for_next_season"])
        self.assertEqual([entry["key"] for entry in capsule], ["winter_only"])

    def test_ties_go_to_the_lower_cost_per_wear(self):
        items = [_item("dear", budget=[900, 1100]), _item("cheap", budget=[90, 110], category="bottom")]
        self.assertEqual([entry["key"] for entry in self.plan(items)[1]], ["cheap", "dear"])

    def test_own_persona_beats_generic(self):
        items = [_item("generic"), _item("mine", personas=["student"], category="bottom")]
        self.assertEqual(self.plan(items)[1][0]["key"], "mine")

    def test_at_most_one_item_per_category(self):
        items = [_item("t1"), _item("t2"), _item("t3"), _item("b1", category="bottom", priority=3)]
        self.assertEqual([entry["key"] for entry in self.plan(items)[1]], ["t1", "b1"])

    def test_clothing_set_persona_and_modesty_filter(self):
        items = [_item("men_only", gender="men"), _item("other_persona", personas=["office_men"]), _item("not_modest", modest=False),
                 _item("ok")]
        self.assertEqual([entry["key"] for entry in self.plan(items, modesty="hijab")[0]], ["ok"])
        self.assertEqual([entry["key"] for entry in self.plan(items, modesty="regular")[0]], ["not_modest", "ok"])

    def test_upgrade_only_when_next_tier_is_clearly_cheaper_per_wear(self):
        lasting = _item("x", budget=[1000, 1000], mid=[1200, 1200])   # same life: mid costs more per wear
        self.assertNotIn("upgrade", self.plan([lasting])[1][0])
        cheap = _item("y", budget=[1000, 1000], mid=[700, 700])
        self.assertEqual(self.plan([cheap])[1][0]["upgrade"], {"tier": "mid", "cost_per_wear": 7})
        self.assertNotIn("upgrade", self.plan([cheap], budget="premium")[1][0])

    def test_at_most_three(self):
        items = [_item(str(index), category=category) for index, category in enumerate(logic.CATEGORIES)]
        self.assertEqual(len(self.plan(items)[1]), 3)


class OwnedCleaningTest(SimpleTestCase):
    def test_counts(self):
        owned, errors = logic.clean_owned({"a": "2", "b": 0, "c": 3.0}, {"a", "b", "c"})
        self.assertEqual((owned, errors), ({"a": 2, "c": 3}, {}))

    def test_bad_values(self):
        owned, errors = logic.clean_owned({"a": "x", "b": -1, "c": 21, "d": 1, "e": 1.5, "f": True, "g": None}, {"a", "b", "c", "e", "f", "g"})
        self.assertEqual(owned, {})
        self.assertEqual(errors, {"a": "number", "b": "number", "c": "number", "d": "unknown", "e": "number", "f": "number", "g": "number"})


class ShopLinkTest(SimpleTestCase):
    def test_only_verified_shops_for_the_tier_category_and_clothing_set(self):
        links = logic.shop_links(_item("x", search="cotton kurti"), "women", "budget", SHOPS)
        self.assertEqual(links, [{"shop": "A", "url": "https://a.example/s?q=cotton+kurti"}])
        self.assertEqual(logic.shop_links(_item("x"), "women", "mid", SHOPS), [])
        self.assertEqual([link["shop"] for link in logic.shop_links(_item("x"), "men", "mid", SHOPS)], ["C"])

    def test_search_words_are_encoded(self):
        url = logic.shop_links(_item("x", search="a&b=c d"), "women", "budget", SHOPS)[0]["url"]
        self.assertEqual(url, "https://a.example/s?q=a%26b%3Dc+d")   # quote_plus in a query string (RS-4d §5.1)


class CapsuleContentTest(TestCase):
    def test_seeded_with_bangla_and_valid_shapes(self):
        items = db_access.get_capsule_items()
        self.assertEqual(len(items), len(_content_fa9.CAPSULE_ITEMS))
        self.assertGreaterEqual(len(items), 50)
        for item in items:
            with self.subTest(item=item["key"]):
                self.assertTrue(item["label_bn"])
                self.assertIn(item["category"], logic.CATEGORIES)
                self.assertTrue(set(item["seasons"]) <= set(logic.SEASONS) and item["seasons"])
                self.assertTrue(set(item["personas"]) <= set(logic.PERSONAS) | {"all"})
                for tier in logic.BUDGETS:
                    self.assertLessEqual(item[tier][0], item[tier][1])
                self.assertGreater(item["life_years"] * item["wears_per_year"], 0)

    def test_shop_links_are_https_templates(self):
        shops = db_access.get_shops()
        self.assertTrue(any(shop["verified"] for shop in shops))
        for shop in shops:
            if shop["verified"]:
                self.assertTrue(shop["template"].startswith("https://") and "{q}" in shop["template"], shop["key"])

    def test_every_persona_and_season_gets_three_suggestions(self):
        items, shops = db_access.get_capsule_items(), db_access.get_shops()
        for persona, fit in logic.PERSONAS.items():
            for gender in ([fit] if fit != "any" else list(logic.GENDERS)):
                for modesty in logic.MODESTY_LEVELS:
                    for season in logic.SEASONS:
                        with self.subTest(persona=persona, gender=gender, modesty=modesty, season=season):
                            next_items = logic.plan(items, {}, persona, gender, modesty, "budget", season)[1]
                            self.assertEqual(len(next_items), 3)
                            self.assertTrue(any(logic.shop_links(entry, gender, "budget", shops) for entry in next_items))

    def test_edit_shows_without_restart(self):
        db_access.get_capsule_items()
        CapsuleItem.objects.filter(key=_content_fa9.CAPSULE_ITEMS[0]["key"]).update(label="Edited")
        CapsuleItem.objects.get(key=_content_fa9.CAPSULE_ITEMS[0]["key"]).save()
        self.assertEqual(db_access.get_capsule_items()[0]["label"], "Edited")


def _user(email="fa9@example.com", phone="01700000909"):
    return get_user_model().objects.create_user(first_name="F", last_name="N", email=email, username=email.split("@")[0],
                                                phone_number=phone, password="pw-test-12345")


def _profile(user, **extra):
    data = {"gender": "men", "persona": "office_men", "occasions": ["office"], "budget": "mid", "modesty": "regular", "city": "dhaka",
            "measure_unit": "in", "measurements": {}, "body_shape": "m_rectangle", "shape_source": "picked", "skin_depth": "medium",
            "depth_source": "picked", "cloth_test": "warm", "metal_test": "warm", "undertone": "warm", "consent_at": timezone.now()}
    data.update(extra)
    return FashionProfile.objects.create(user=user, **data)


class PlannerWebTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_login_and_profile_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("fashion_planner")).status_code, 302)
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse("fashion_planner")), reverse("fashion_profile"))

    def test_next_three_with_price_cost_per_wear_and_search_links(self):
        _profile(self.user)
        response = self.client.get(reverse("fashion_planner"), {"season": "winter"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["next_items"]), 3)
        self.assertContains(response, 'data-testid="next-items"')
        self.assertContains(response, "per wear")
        self.assertContains(response, 'rel="noopener noreferrer nofollow"')
        self.assertContains(response, "৳")

    def test_ticking_owned_items_moves_the_list_on(self):
        profile = _profile(self.user)
        first = self.client.get(reverse("fashion_planner"), {"season": "winter"}).context["next_items"][0]
        response = self.client.post(f"{reverse('fashion_planner')}?season=winter", {f"owned_{first['key']}": first["qty_needed"]})
        self.assertRedirects(response, f"{reverse('fashion_planner')}?season=winter#next", fetch_redirect_response=False)
        profile.refresh_from_db()
        self.assertEqual(profile.owned_items, {first["key"]: first["qty_needed"]})
        keys = [entry["key"] for entry in self.client.get(reverse("fashion_planner"), {"season": "winter"}).context["next_items"]]
        self.assertNotIn(first["key"], keys)

    def test_zero_removes_and_bad_count_is_refused(self):
        profile = _profile(self.user, owned_items={"chinos": 2})
        self.client.post(reverse("fashion_planner"), {"owned_chinos": "0"})
        profile.refresh_from_db()
        self.assertEqual(profile.owned_items, {})
        response = self.client.post(reverse("fashion_planner"), {"owned_chinos": "99"})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'role="alert"', status_code=400)

    def test_bad_season_falls_back_to_the_current_one(self):
        _profile(self.user)
        with mock.patch("fashion.services.timezone.localdate", return_value=timezone.datetime(2026, 7, 1).date()):
            response = self.client.get(reverse("fashion_planner"), {"season": "spring"})
        self.assertEqual(response.context["season"], "monsoon")

    def test_bangla_labels(self):
        _profile(self.user)
        response = self.client.get(reverse("fashion_planner"), {"season": "winter"}, HTTP_ACCEPT_LANGUAGE="bn")
        item = next(row for row in _content_fa9.CAPSULE_ITEMS if row["key"] == response.context["next_items"][0]["key"])
        self.assertContains(response, item["label_bn"])
        self.assertContains(response, "শীত")

    def test_home_links_to_the_planner(self):
        self.assertContains(self.client.get(reverse("fashion_home")), reverse("fashion_planner"))


class PlannerApiTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.url = reverse("api_fashion_planner")

    def test_auth_and_profile_required(self):
        self.client.logout()
        self.assertIn(self.client.get(self.url).status_code, (401, 403))
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_get_and_post(self):
        _profile(self.user)
        data = self.client.get(self.url, {"season": "summer"}).json()
        self.assertEqual(data["season"], "summer")
        self.assertEqual(len(data["next_items"]), 3)
        first = data["next_items"][0]
        self.assertEqual(first["price"]["currency"], "BDT")
        self.assertIn("links", first)
        response = self.client.post(f"{self.url}?season=summer", {"owned": {first["key"]: first["qty_needed"]}}, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(first["key"], [entry["key"] for entry in response.json()["next_items"]])

    def test_bad_bodies(self):
        _profile(self.user)
        for body in ([], {"owned": []}, {"owned": {"nope": 1}}, {"owned": {"chinos": -1}}, {"owned": {"chinos": "lots"}}):
            with self.subTest(body=body):
                self.assertEqual(self.client.post(self.url, body, content_type="application/json").status_code, 400)

    def test_only_my_own_list(self):
        other = _user("other9@example.com", "01700000919")
        _profile(other, owned_items={"chinos": 2})
        mine = _profile(self.user)
        self.client.post(self.url, {"owned": {"formal_shirt": 1}}, content_type="application/json")
        other.fashion_profile.refresh_from_db()
        mine.refresh_from_db()
        self.assertEqual(other.fashion_profile.owned_items, {"chinos": 2})
        self.assertEqual(mine.owned_items, {"formal_shirt": 1})

    def test_index_marks_the_planner_live(self):
        sections = {row["key"]: row for row in self.client.get(reverse("api_fashion_index")).json()["sections"]}
        self.assertTrue(sections["planner"]["live"])


class ReviewFollowUpTest(TestCase):
    """FA-9 review follow-up: each test failed before its fix."""

    def setUp(self):
        self.user = _user("fa9fix@example.com", "01700000929")
        self.client.force_login(self.user)

    def test_blank_count_does_not_lose_the_other_counts(self):
        # M1: a cleared number input posts "".
        profile = _profile(self.user, owned_items={"chinos": 1})
        response = self.client.post(reverse("fashion_planner"), {"owned_chinos": "", "owned_formal_shirt": "2"})
        self.assertEqual(response.status_code, 302)
        profile.refresh_from_db()
        self.assertEqual(profile.owned_items, {"formal_shirt": 2})

    def test_search_words_with_a_slash_stay_one_path_segment(self):
        # M3: path templates need quote(safe=""); query templates use quote_plus.
        shops = [dict(SHOPS[0], template="https://p.example/search/{q}")]
        self.assertEqual(logic.shop_links(_item("x", search="a/b c"), "women", "budget", shops)[0]["url"], "https://p.example/search/a%2Fb%20c")
        self.assertEqual(logic.shop_links(_item("x", search="a/b c"), "women", "budget", SHOPS)[0]["url"], "https://a.example/s?q=a%2Fb+c")

    def test_non_https_templates_never_become_links(self):
        # L1.
        shops = [dict(SHOPS[0], template="javascript:alert('{q}')"), dict(SHOPS[0], template="https://a.example/no-query")]
        self.assertEqual(logic.shop_links(_item("x"), "women", "budget", shops), [])

    def test_shops_record_when_they_were_checked(self):
        # M2: RS-4d §5.2 asks for a last_checked date.
        from fashion.models import Shop
        self.assertTrue(all(shop.last_checked for shop in Shop.objects.filter(verified=True)))
