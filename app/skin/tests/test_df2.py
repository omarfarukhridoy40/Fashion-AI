"""
DF-2: "My skin progress", a signed-in page of the user's own camera scans (DF-1) over time, per signal, in plain words.

- A trend only between scans of the same measurement_version (the latest one); otherwise "We changed how we measure;
  scan again to compare." With no scan or one scan, a calm prompt to do a camera scan.
- Always says that light and camera change the numbers. No medical claims, no "better/worse", no photos, no commands (N-15).
- A server-drawn SVG per signal with a text alternative (title, desc and a table). One query for the scans; no-store.
"""

from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from doctor.tests.helpers import make_user
from skin import progress
from skin.camera import MEASUREMENT_VERSION
from skin.models import CameraScan, UserSkinProfile
from skin.views import CONSENT_VERSION

OLD_VERSION = "fc1-2026-06"
BANDS_A = {"oiliness": "marked", "redness": "mild", "dark_circles": "none", "uneven_tone": "mild"}
BANDS_B = {"oiliness": "mild", "redness": "marked", "dark_circles": "none", "uneven_tone": "mild"}
FORBIDDEN = ("better", "worse", "improv", "healthier", "diagnos", "don't", "do not", "never", "stop", "!", "photo of", "before and after")


def make_scan(owner, when, bands, version=MEASUREMENT_VERSION, session_key=""):
    scan = CameraScan.objects.create(user=owner, session_key=session_key, measurement_version=version, numbers={"tzone_shine_fraction": 0.1},
                                     bands=bands, quality={}, consent_version=CONSENT_VERSION)
    CameraScan.objects.filter(pk=scan.pk).update(created_at=when)      # created_at is auto_now_add
    return scan


def at(year, month, day):
    return timezone.make_aware(timezone.datetime(year, month, day, 10, 0))


class ProgressPageTest(TestCase):
    url = reverse("skin_progress")

    def setUp(self):
        self.user = make_user(9201)
        self.client.force_login(self.user)

    def get(self, **extra):
        return self.client.get(self.url, **extra)

    def text(self, response):
        return response.content.decode()

    def assert_calm(self, html):
        body = html.split('data-testid="progress-page"', 1)[1].split("</section>", 1)[0].casefold()
        for word in FORBIDDEN:
            self.assertNotIn(word, body, word)

    def test_login_required(self):
        self.client.logout()
        response = self.get()
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_no_store_and_the_light_note(self):
        response = self.get()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertIn(progress.TEXTS["light"], self.text(response))

    def test_no_scan_gives_a_calm_prompt_with_the_camera_link(self):
        html = self.text(self.get())
        self.assertIn('data-testid="progress-none"', html)
        self.assertIn(reverse("skin_form") + "?mode=camera", html)
        self.assertNotIn("<svg", html.split('data-testid="progress-page"', 1)[1])
        self.assert_calm(html)

    def test_one_scan_shows_its_bands_and_asks_for_another(self):
        make_scan(self.user, at(2026, 1, 12), BANDS_A)
        html = self.text(self.get())
        self.assertIn('data-testid="progress-one"', html)
        self.assertIn("T-zone shine: marked", html)
        self.assertIn(reverse("skin_form") + "?mode=camera", html)
        self.assertNotIn('data-testid="progress-chart"', html)
        self.assert_calm(html)

    def test_two_scans_show_the_trend_in_plain_words(self):
        make_scan(self.user, at(2026, 1, 12), BANDS_A)
        make_scan(self.user, at(2026, 2, 3), BANDS_B)
        html = self.text(self.get())
        self.assertIn('data-testid="progress-trend"', html)
        self.assertIn("T-zone shine: marked → mild since 12 January 2026, a lower band.", html)
        self.assertIn("Redness: mild → marked since 12 January 2026, a higher band.", html)
        self.assertIn("Dark circles: not seen, the same band as on 12 January 2026.", html)
        self.assertNotIn(progress.TEXTS["changed"], html)
        self.assert_calm(html)

    def test_the_chart_is_an_svg_with_a_text_alternative(self):
        make_scan(self.user, at(2026, 1, 12), BANDS_A)
        make_scan(self.user, at(2026, 2, 3), BANDS_B)
        html = self.text(self.get())
        self.assertEqual(html.count('data-testid="progress-chart"'), 4)
        self.assertIn('role="img"', html)
        self.assertIn("<title id=", html)
        self.assertIn("<desc id=", html)
        self.assertIn('data-testid="progress-table"', html)
        self.assertIn("<caption>", html)
        self.assertNotIn("<img", html.split('data-testid="progress-page"', 1)[1])      # no photos

    def test_mixed_versions_say_the_measurement_changed(self):
        make_scan(self.user, at(2026, 1, 12), BANDS_A, version=OLD_VERSION)
        make_scan(self.user, at(2026, 2, 3), BANDS_B)
        html = self.text(self.get())
        self.assertIn(progress.TEXTS["changed"], html)
        self.assertNotIn("→", html)
        self.assertNotIn('data-testid="progress-chart"', html)
        self.assertIn("T-zone shine: mild", html)          # the latest scan's bands

    def test_only_the_latest_versions_scans_are_compared(self):
        make_scan(self.user, at(2025, 12, 1), {"oiliness": "none"}, version=OLD_VERSION)
        make_scan(self.user, at(2026, 1, 12), BANDS_A)
        make_scan(self.user, at(2026, 2, 3), BANDS_B)
        html = self.text(self.get())
        self.assertIn("T-zone shine: marked → mild since 12 January 2026, a lower band.", html)
        self.assertIn(progress.TEXTS["older_left_out"], html)
        self.assertNotIn(progress.TEXTS["changed"], html)

    def test_another_users_and_session_scans_are_not_shown(self):
        other = make_user(9202)
        make_scan(other, at(2026, 1, 12), BANDS_A)
        make_scan(other, at(2026, 2, 3), BANDS_B)
        make_scan(None, at(2026, 2, 4), BANDS_B, session_key=self.client.session.session_key or "s" * 32)
        html = self.text(self.get())
        self.assertIn('data-testid="progress-none"', html)

    def test_one_query_for_the_scans(self):
        for day in range(1, 6):
            make_scan(self.user, at(2026, 1, day), BANDS_A if day % 2 else BANDS_B)
        self.get()          # warm the session and the user
        with self.assertNumQueries(3):          # session, user, scans
            self.assertEqual(self.get().status_code, 200)

    def test_at_most_the_latest_scans(self):
        start = at(2026, 1, 1)
        for n in range(progress.MAX_SCANS + 5):
            make_scan(self.user, start + timedelta(hours=n), BANDS_A)
        html = self.text(self.get())
        table = html.split('data-testid="progress-table"', 1)[1].split("</table>", 1)[0]
        self.assertEqual(table.count("<tr"), progress.MAX_SCANS + 1)      # header + rows

    def test_bangla_digits_and_words(self):
        make_scan(self.user, at(2026, 1, 12), BANDS_A)
        make_scan(self.user, at(2026, 2, 3), BANDS_B)
        html = self.text(self.get(HTTP_ACCEPT_LANGUAGE="bn"))
        self.assertIn("১২", html)
        self.assertIn("২০২৬", html)
        body = html.split('data-testid="progress-trend"', 1)[1].split('data-testid="progress-table"', 1)[0]
        self.assertNotIn("2026", body)
        self.assertNotIn("12 ", body)

    def test_the_dashboard_links_to_the_page(self):
        # S-11: a profile without consent is hidden on the dashboard, so this row carries consent.
        UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", consent_version="test", consent_given_at=timezone.now())
        html = self.client.get(reverse("dashboard")).content.decode()
        self.assertIn(self.url, html)


class ProgressSummaryTest(TestCase):
    """The pure part (skin/progress.py, no models): bands in, plain words and chart points out."""

    def rows(self, *items):
        return [{"measurement_version": v, "bands": b, "created_at": d} for v, b, d in items]

    def test_states(self):
        self.assertEqual(progress.summarise([])["state"], "none")
        one = self.rows((MEASUREMENT_VERSION, BANDS_A, at(2026, 1, 12)))
        self.assertEqual(progress.summarise(one)["state"], "one")
        mixed = self.rows((MEASUREMENT_VERSION, BANDS_B, at(2026, 2, 3)), (OLD_VERSION, BANDS_A, at(2026, 1, 12)))
        self.assertEqual(progress.summarise(mixed)["state"], "changed")
        same = self.rows((MEASUREMENT_VERSION, BANDS_B, at(2026, 2, 3)), (MEASUREMENT_VERSION, BANDS_A, at(2026, 1, 12)))
        self.assertEqual(progress.summarise(same)["state"], "trend")

    def test_unknown_bands_are_left_out(self):
        same = self.rows((MEASUREMENT_VERSION, {"oiliness": "huge"}, at(2026, 2, 3)), (MEASUREMENT_VERSION, {"oiliness": "mild"}, at(2026, 1, 12)))
        summary = progress.summarise(same)
        self.assertEqual([line for line in summary["lines"] if "→" in line], [])
        self.assertEqual(summary["charts"][0]["points"].count(","), 1)        # one point only

    def test_the_texts_read_calmly(self):
        texts = list(progress.TEXTS.values()) + list(progress.SIGNAL_LABELS.values()) + list(progress.BAND_LABELS.values())
        for text in texts:
            for word in FORBIDDEN:
                self.assertNotIn(word, text.casefold(), text)
