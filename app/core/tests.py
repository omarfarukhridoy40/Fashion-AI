"""OPS-0 / S-4: settings from env, /healthz."""

import os
import re
import secrets
import subprocess
import sys
from pathlib import Path
from unittest import mock

from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from core.env import env_bool, env_int, env_list

APP_DIR = Path(__file__).resolve().parent.parent


class EnvHelpersTest(SimpleTestCase):
    def test_env_bool(self):
        for raw, expected in (("1", True), ("TRUE", True), ("on", True), ("0", False), ("no", False), ("", False)):
            self.assertIs(env_bool("X", environ={"X": raw}), expected)
        self.assertIs(env_bool("X", True, environ={}), True)
        with self.assertRaises(ValueError):
            env_bool("X", environ={"X": "maybe"})

    def test_env_list(self):
        self.assertEqual(env_list("X", environ={"X": " a.com, ,b.com "}), ["a.com", "b.com"])
        self.assertEqual(env_list("X", ["d"], environ={}), ["d"])

    def test_env_int(self):
        self.assertEqual(env_int("X", 5, environ={}), 5)
        self.assertEqual(env_int("X", 5, environ={"X": "3600"}), 3600)


def _settings_probe(env, expr):
    """Import the settings in a clean interpreter with `env` and print `expr`."""
    base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_") and not k.startswith("RENDER")}
    # Sprint 8 security review M1: a production deploy on Render needs a secret admin path; these probes are about other settings.
    base["DJANGO_ADMIN_URL"] = "office-test-path-7f3k"
    code = f"import core.settings as s; print({expr})"
    return subprocess.run([sys.executable, "-c", code], cwd=APP_DIR, env=dict(base, **env), capture_output=True, text=True)


class ProductionSettingsTest(SimpleTestCase):
    def test_no_secret_key_without_debug_refuses_to_start(self):
        result = _settings_probe({}, "s.DEBUG")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr)

    def test_placeholder_or_short_key_refuses_to_start(self):
        for key in ("change-me", "short", "django-insecure-" + "x" * 40):
            with self.subTest(key=key):
                result = _settings_probe({"DJANGO_SECRET_KEY": key}, "s.DEBUG")
                self.assertNotEqual(result.returncode, 0)

    def test_a_weak_old_key_refuses_to_start(self):         # Sprint 11 security review: fallbacks get the same check
        for old in ("change-me", "short", "django-insecure-" + "x" * 40):
            with self.subTest(old=old):
                result = _settings_probe({"DJANGO_SECRET_KEY": "x" * 50, "DJANGO_SECRET_KEY_FALLBACKS": old}, "s.DEBUG")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("DJANGO_SECRET_KEY_FALLBACKS", result.stderr)
        strong = _settings_probe({"DJANGO_SECRET_KEY": "x" * 50, "DJANGO_SECRET_KEY_FALLBACKS": "y" * 50}, "len(s.SECRET_KEY_FALLBACKS)")
        self.assertEqual(strong.stdout.strip(), "1", strong.stderr)

    def test_proxy_header_only_behind_render(self):
        key = {"DJANGO_SECRET_KEY": "x" * 50}
        self.assertEqual(_settings_probe(key, "getattr(s, 'SECURE_PROXY_SSL_HEADER', None)").stdout.strip(), "None")
        on_render = _settings_probe(dict(key, RENDER="true"), "s.SECURE_PROXY_SSL_HEADER").stdout.strip()
        self.assertEqual(on_render, "('HTTP_X_FORWARDED_PROTO', 'https')")

    def test_production_values_come_from_env(self):
        env = {
            "DJANGO_SECRET_KEY": "x" * 50,
            "DJANGO_ALLOWED_HOSTS": "staging.fashionai.bond",
            "DJANGO_CSRF_TRUSTED_ORIGINS": "https://staging.fashionai.bond",
            "RENDER_EXTERNAL_HOSTNAME": "fashion-ai.onrender.com",
            "DJANGO_SECURE_HSTS_SECONDS": "3600",
        }
        expr = "(s.DEBUG, s.ALLOWED_HOSTS, s.CSRF_TRUSTED_ORIGINS, s.SESSION_COOKIE_SECURE, s.CSRF_COOKIE_SECURE, s.SECURE_HSTS_SECONDS, s.SECURE_SSL_REDIRECT)"
        result = _settings_probe(env, expr)
        self.assertEqual(result.returncode, 0, result.stderr)
        # OPS-1: the Render host is also a trusted CSRF origin.
        self.assertEqual(result.stdout.strip(), "(False, ['staging.fashionai.bond', 'fashion-ai.onrender.com'], "
                                                "['https://staging.fashionai.bond', 'https://fashion-ai.onrender.com'], True, True, 3600, False)")

    def test_debug_uses_a_local_key_and_localhost(self):
        result = _settings_probe({"DJANGO_DEBUG": "1"}, "(s.DEBUG, s.ALLOWED_HOSTS, s.SESSION_COOKIE_SECURE)")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "(True, ['localhost', '127.0.0.1', '[::1]'], False)")

    def test_check_deploy_with_production_env(self):
        # Only the HSTS subdomain and preload warnings may remain: those flags are
        # the owner's call once every subdomain serves HTTPS (.env.example).
        env = {"DJANGO_SECRET_KEY": secrets.token_urlsafe(50), "DJANGO_ALLOWED_HOSTS": "staging.fashionai.bond", "RENDER": "true",
               "DJANGO_SECURE_SSL_REDIRECT": "1", "DJANGO_SECURE_HSTS_SECONDS": "3600",
               "DJANGO_ADMIN_URL": "office-test-path-7f3k"}       # Sprint 8 security review M1: required on Render production
        base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
        result = subprocess.run([sys.executable, "manage.py", "check", "--deploy"],
                                cwd=APP_DIR, env=dict(base, **env), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        output = result.stdout + result.stderr
        found = set(re.findall(r"\((security\.[EW]\d+)\)", output))
        self.assertLessEqual(found, {"security.W005", "security.W021"}, output)


class Ops1SettingsTest(SimpleTestCase):
    """OPS-1 (decision 9): Render host, SSL redirect, the HSTS flag and API docs per environment."""

    KEY = {"DJANGO_SECRET_KEY": "x" * 50}

    def _probe(self, env, expr):
        result = _settings_probe(dict(self.KEY, **env), expr)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_render_host_is_allowed_and_trusted_once(self):
        env = {"RENDER_EXTERNAL_HOSTNAME": "x.onrender.com", "DJANGO_ALLOWED_HOSTS": "x.onrender.com",
               "DJANGO_CSRF_TRUSTED_ORIGINS": "https://x.onrender.com"}
        self.assertEqual(self._probe(env, "(s.ALLOWED_HOSTS, s.CSRF_TRUSTED_ORIGINS)"),
                         "(['x.onrender.com'], ['https://x.onrender.com'])")

    def test_ssl_redirect_on_by_default_on_render(self):
        self.assertEqual(self._probe({}, "s.SECURE_SSL_REDIRECT"), "False")
        self.assertEqual(self._probe({"RENDER": "true"}, "s.SECURE_SSL_REDIRECT"), "True")
        self.assertEqual(self._probe({"RENDER": "true", "DJANGO_SECURE_SSL_REDIRECT": "0"}, "s.SECURE_SSL_REDIRECT"), "False")

    def test_hsts_flag(self):
        for flag, seconds in (("off", "0"), ("short", "3600"), ("full", "31536000"), ("SHORT", "3600")):
            with self.subTest(flag=flag):
                self.assertEqual(self._probe({"DJANGO_HSTS": flag}, "s.SECURE_HSTS_SECONDS"), seconds)
        self.assertEqual(self._probe({}, "s.SECURE_HSTS_SECONDS"), "0")
        self.assertEqual(self._probe({"DJANGO_HSTS": "short", "DJANGO_SECURE_HSTS_SECONDS": "60"}, "s.SECURE_HSTS_SECONDS"), "60")
        self.assertNotEqual(_settings_probe(dict(self.KEY, DJANGO_HSTS="max"), "1").returncode, 0)

    def test_api_docs_on_staging_only(self):
        self.assertEqual(self._probe({}, "(s.ENVIRONMENT, s.API_DOCS_ENABLED)"), "('production', False)")
        self.assertEqual(self._probe({"DJANGO_ENVIRONMENT": "staging"}, "s.API_DOCS_ENABLED"), "True")
        self.assertEqual(self._probe({"DJANGO_DEBUG": "1"}, "(s.ENVIRONMENT, s.API_DOCS_ENABLED)"), "('development', True)")
        self.assertEqual(self._probe({"DJANGO_ENVIRONMENT": "staging", "DJANGO_API_DOCS": "0"}, "s.API_DOCS_ENABLED"), "False")
        self.assertNotEqual(_settings_probe(dict(self.KEY, DJANGO_ENVIRONMENT="prod"), "1").returncode, 0)
        # Review M1: "development" copied into a DEBUG-off service doesn't serve the docs.
        self.assertEqual(self._probe({"DJANGO_ENVIRONMENT": "development"}, "s.API_DOCS_ENABLED"), "False")

    def test_hsts_seconds_blank_or_negative(self):
        self.assertEqual(self._probe({"DJANGO_HSTS": "short", "DJANGO_SECURE_HSTS_SECONDS": ""}, "s.SECURE_HSTS_SECONDS"), "3600")
        self.assertNotEqual(_settings_probe(dict(self.KEY, DJANGO_SECURE_HSTS_SECONDS="-1"), "1").returncode, 0)

    def test_docs_urls_are_404_when_docs_are_off(self):
        code = ("import django, os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings'); django.setup(); "
                "from django.urls import Resolver404, resolve\n"
                "for path in ('/api/v1/docs/', '/api/v1/schema/'):\n"
                "    try:\n        resolve(path); print('found')\n"
                "    except Resolver404:\n        print('404')")
        base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_") and not k.startswith("RENDER")}
        for env, expected in (({}, "404\n404"), ({"DJANGO_ENVIRONMENT": "staging"}, "found\nfound")):
            with self.subTest(env=env):
                result = subprocess.run([sys.executable, "-c", code], cwd=APP_DIR, env=dict(base, **self.KEY, **env),
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected)


@override_settings(SECURE_SSL_REDIRECT=True, SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"))
class SslRedirectBehaviourTest(TestCase):
    """OPS-1 review M2: with the redirect on, /healthz still answers over HTTP and HTTPS via the proxy isn't redirected."""

    def test_healthz_is_exempt(self):
        self.assertEqual(self.client.get("/healthz").status_code, 200)

    def test_plain_http_redirects(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 301)
        self.assertTrue(response["Location"].startswith("https://"))

    def test_https_via_the_proxy_is_not_redirected(self):
        self.assertNotEqual(self.client.get("/", HTTP_X_FORWARDED_PROTO="https").status_code, 301)


class HealthzTest(TestCase):
    def test_ok(self):
        response = self.client.get(reverse("healthz"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertIn("no-cache", response["Cache-Control"])

    def test_database_down_is_503(self):
        with mock.patch.object(connection, "cursor", side_effect=Exception("down")):
            response = self.client.get(reverse("healthz"))
        self.assertEqual(response.status_code, 503)

    def test_post_not_allowed(self):
        self.assertEqual(self.client.post(reverse("healthz")).status_code, 405)
