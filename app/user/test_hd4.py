"""
HD-4 (Sprint 7) security pass, web accounts. Sprint 1 code (accounts):
- H1: the web login had no rate limit (the API token endpoint did), so a script could guess a patient's password.
- M1: registration accepted any password ("1") and any number of sign-ups from one address.
"""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

PASSWORD = "a-long-pass-phrase-77"


def make_account(n):
    return get_user_model().objects.create_user(username=f"hd4user{n}", email=f"hd4-{n}@example.test", password=PASSWORD,
                                                phone_number=f"0171{n:07d}", first_name="H", last_name="D")


class WebLoginLimitTest(TestCase):
    def setUp(self):
        cache.clear()
        self.user = make_account(1)

    def login(self, email, password, ip="10.1.1.1"):
        return self.client.post(reverse("login"), {"email": email, "password": password}, REMOTE_ADDR=ip)

    def test_five_wrong_passwords_lock_that_email_for_a_while(self):
        for _ in range(5):
            self.login(self.user.email, "wrong-guess")
        response = self.login(self.user.email, PASSWORD)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(response, "Too many attempts", status_code=429)      # HD-5: a friendly 429 page

    def test_other_accounts_still_log_in(self):
        other = make_account(2)
        for _ in range(5):
            self.login(self.user.email, "wrong-guess")
        self.login(other.email, PASSWORD, ip="10.1.1.2")
        self.assertEqual(int(self.client.session["_auth_user_id"]), other.pk)

    def test_successful_logins_are_not_counted(self):
        for _ in range(7):
            self.login(self.user.email, PASSWORD)
            self.client.logout()
        self.login(self.user.email, PASSWORD)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_one_address_trying_many_emails_is_stopped(self):
        for n in range(30):
            self.login(f"nobody-{n}@example.test", "guess", ip="10.2.2.2")
        response = self.login(self.user.email, PASSWORD, ip="10.2.2.2")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(response, "Too many attempts", status_code=429)


class RegistrationTest(TestCase):
    def setUp(self):
        cache.clear()

    def register(self, n, password, ip="10.3.3.3"):
        return self.client.post(reverse("register"), {
            "first_name": "R", "last_name": "N", "username": f"hd4reg{n}", "email": f"hd4-reg-{n}@example.test",
            "phone_number": f"0191{n:07d}", "password": password, "password_confirm": password}, REMOTE_ADDR=ip)

    def test_weak_passwords_are_refused(self):
        for n, weak in enumerate(("1", "12345678", "password")):
            with self.subTest(password=weak):
                self.register(n, weak)
                self.assertFalse(get_user_model().objects.filter(username=f"hd4reg{n}").exists())

    def test_a_good_password_registers(self):
        self.register(50, PASSWORD)
        self.assertTrue(get_user_model().objects.filter(username="hd4reg50").exists())

    def test_one_address_can_register_ten_accounts_an_hour(self):
        for n in range(10):
            self.register(100 + n, PASSWORD)
        response = self.register(120, PASSWORD)
        self.assertFalse(get_user_model().objects.filter(username="hd4reg120").exists())
        self.assertContains(response, "Too many attempts", status_code=429)
        self.assertEqual(get_user_model().objects.filter(username__startswith="hd4reg1").count(), 10)

    def test_mistakes_do_not_count_toward_the_sign_up_limit(self):
        for n in range(12):
            self.register(200 + n, "1")          # refused: weak password
        self.register(250, PASSWORD)
        self.assertTrue(get_user_model().objects.filter(username="hd4reg250").exists())
