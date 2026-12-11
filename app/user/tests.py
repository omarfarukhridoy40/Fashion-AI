from django.test import TestCase
from django.urls import reverse


class LoginRedirectTest(TestCase):
    """Bug (found by the S-11 review tests): no LOGIN_URL, so @login_required sent people to /accounts/login/, a 404."""

    def test_signed_out_dashboard_goes_to_the_real_login_page(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("login") + "?next="), response["Location"])
