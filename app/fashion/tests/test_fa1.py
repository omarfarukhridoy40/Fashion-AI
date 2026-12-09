"""FA-1: the Fashion scaffold."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from fashion.sections import SECTIONS


class FashionScaffoldTest(TestCase):
    def test_landing_page_is_open_to_everyone(self):
        response = self.client.get(reverse("fashion_home"))
        self.assertEqual(response.status_code, 200)
        for section in SECTIONS:
            self.assertContains(response, f'data-section="{section["key"]}"')

    def test_landing_page_in_bangla(self):
        self.client.cookies["django_language"] = "bn"
        response = self.client.get(reverse("fashion_home"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Dress for your shape")

    def test_home_links_to_fashion(self):
        self.assertContains(self.client.get(reverse("home")), f'href="{reverse("fashion_home")}"')

    def test_dashboard_links_to_fashion(self):
        user = get_user_model().objects.create_user(first_name="F", last_name="A", email="fa1@example.com", username="fa1",
                                                    phone_number="01700000901", password="pw-test-12345")
        self.client.force_login(user)
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, 'data-testid="fashion-entry"')
        self.assertContains(response, f'href="{reverse("fashion_home")}"')

    def test_api_index_lists_sections(self):
        response = self.client.get("/api/v1/fashion/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["key"] for item in response.json()["sections"]], [s["key"] for s in SECTIONS])
