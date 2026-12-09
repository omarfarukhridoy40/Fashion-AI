"""
Sprint 4 done-when (docs/plans/run-sprints-3-5.md): a user can build a fashion profile, get the
next 3 things to buy this season, design a suit and print the tailor sheet, in English and
Bangla, on the web and via the API. The shoes guide (FA-11) is checked on the same path.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from fashion import suit
from fashion.migrations import _content_fa9

BANGLA_LABELS = {item["key"]: item["label_bn"] for item in _content_fa9.CAPSULE_ITEMS}
PROFILE = {
    "gender": "men", "persona": "office_men", "occasions": ["office", "eid"], "budget": "mid", "modesty": "regular", "city": "dhaka",
    "shape_method": "measure", "measure_unit": "in", "chest": 42, "waist": 34, "skin_depth": "medium", "cloth_test": "warm",
    "metal_test": "warm", "consent": True,
}
SUIT = dict(suit.HOUSE_DEFAULT, colour="navy", fabric="poly_wool", occasion="office", measure_unit="in", m_chest="42", m_height="68")


def _user(n):
    email = f"s4-accept-{n}@example.com"
    return get_user_model().objects.create_user(first_name="A", last_name="C", email=email, username=f"s4accept{n}",
                                                phone_number=f"0171000{n:04d}", password="pw-test-12345")


class Sprint4AcceptanceTest(TestCase):
    def test_api_path_in_both_languages(self):
        for n, lang in enumerate(("en", "bn")):
            with self.subTest(lang=lang):
                self.client.force_login(_user(n))
                headers = {"HTTP_ACCEPT_LANGUAGE": lang}
                response = self.client.put(reverse("api_fashion_profile"), PROFILE, content_type="application/json", **headers)
                self.assertEqual(response.status_code, 200, response.content)

                planner = self.client.get(reverse("api_fashion_planner"), {"season": "winter"}, **headers).json()
                self.assertEqual(len(planner["next_items"]), 3)
                for item in planner["next_items"]:
                    self.assertTrue(item["links"], item["key"])
                    if lang == "bn":
                        self.assertEqual(item["label"], BANGLA_LABELS[item["key"]])

                response = self.client.put(reverse("api_fashion_suit"), SUIT, content_type="application/json", **headers)
                self.assertEqual(response.status_code, 200, response.content)
                sheet = self.client.get(reverse("api_fashion_suit_sheet"), **headers)
                self.assertEqual(sheet.status_code, 200)

                shoes = self.client.get(reverse("api_fashion_shoes"), **headers).json()
                self.assertEqual((shoes["gender"], shoes["budget"]), ("men", "mid"))
                self.assertTrue(shoes["outfits"] and shoes["first_buys"]["shoes"])
                self.client.logout()

    def test_web_path_in_both_languages(self):
        for n, lang in enumerate(("en", "bn"), start=10):
            with self.subTest(lang=lang):
                self.client.force_login(_user(n))
                headers = {"HTTP_ACCEPT_LANGUAGE": lang}
                self.client.put(reverse("api_fashion_profile"), PROFILE, content_type="application/json")
                self.assertEqual(self.client.get(reverse("fashion_profile_result"), **headers).status_code, 200)
                planner = self.client.get(reverse("fashion_planner"), {"season": "winter"}, **headers)
                self.assertContains(planner, 'data-testid="next-items"')
                response = self.client.post(reverse("fashion_suit"), SUIT, **headers)
                self.assertRedirects(response, reverse("fashion_suit_sheet"), fetch_redirect_response=False)
                sheet = self.client.get(reverse("fashion_suit_sheet"), **headers)
                self.assertEqual(sheet.status_code, 200)
                shoes = self.client.get(reverse("fashion_shoes"), **headers)
                self.assertContains(shoes, 'data-testid="first-buys"')
                if lang == "bn":
                    self.assertContains(planner, "কিনুন")
                    self.assertContains(shoes, "জুতা")
                self.client.logout()
