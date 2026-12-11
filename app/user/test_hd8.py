"""
HD-8 (Sprint 7) bug bash, from the HD-4 security pass:
- L1 (Sprint 1 accounts): logging out was a GET link, so any page (an image tag) could sign a user out. It is a POST now.
- M6 (admin): the admin login, where payments are confirmed, had no limit on wrong passwords. It has the web login's limit.
"""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

PASSWORD = "a-long-pass-phrase-88"


def make_account(n, **flags):
    user = get_user_model().objects.create_user(username=f"hd8user{n}", email=f"hd8-{n}@example.test", password=PASSWORD,
                                                phone_number=f"0151{n:07d}", first_name="H", last_name="E")
    for name, value in flags.items():
        setattr(user, name, value)
    user.save()
    return user


class LogoutTest(TestCase):
    def test_get_does_not_log_out(self):
        self.client.force_login(make_account(1))
        response = self.client.get("/users/logout/")
        self.assertIn("_auth_user_id", self.client.session)
        self.assertContains(response, 'method="post"')

    def test_post_logs_out(self):
        self.client.force_login(make_account(2))
        response = self.client.post("/users/logout/")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(response, "/", fetch_redirect_response=False)

    def test_nav_logs_out_with_a_form(self):
        self.client.force_login(make_account(3))
        page = self.client.get("/users/dashboard/").content.decode()
        self.assertIn('action="/users/logout/"', page)
        self.assertNotIn('<a href="/users/logout/"', page)


class AdminLoginLimitTest(TestCase):
    def setUp(self):
        cache.clear()
        self.owner = make_account(10, is_staff=True, is_superuser=True)

    def login(self, password, ip="10.8.8.8"):
        return self.client.post("/admin/login/?next=/admin/", {"username": self.owner.email, "password": password}, REMOTE_ADDR=ip)

    def test_five_wrong_passwords_lock_the_admin_login(self):
        for _ in range(5):
            self.login("wrong")
        response = self.login(PASSWORD)
        self.assertEqual(response.status_code, 429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_right_password_still_works(self):
        self.login("wrong")
        response = self.login(PASSWORD)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.owner.pk)


class AdminLoginReviewTest(TestCase):
    """HD-8 review M1: success is judged by this attempt, not by who was already signed in."""

    def setUp(self):
        cache.clear()
        self.owner = make_account(20, is_staff=True, is_superuser=True)

    def test_a_signed_in_staff_member_guessing_is_counted(self):
        self.client.force_login(make_account(21, is_staff=True))
        for _ in range(5):
            self.client.post("/admin/login/?next=/admin/", {"username": self.owner.email, "password": "wrong"}, REMOTE_ADDR="10.9.9.9")
        response = self.client.post("/admin/login/?next=/admin/", {"username": self.owner.email, "password": PASSWORD}, REMOTE_ADDR="10.9.9.9")
        self.assertEqual(response.status_code, 429)
