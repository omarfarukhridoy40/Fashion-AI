"""OPS-0 / S-4: settings from env, /healthz."""

import os
import re
import secrets
import subprocess
import sys
from pathlib import Path
from unittest import mock

from django.db import connection
from django.test import SimpleTestCase, TestCase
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
        self.assertEqual(result.stdout.strip(), "(False, ['staging.fashionai.bond', 'fashion-ai.onrender.com'], "
                                                "['https://staging.fashionai.bond'], True, True, 3600, False)")

    def test_debug_uses_a_local_key_and_localhost(self):
        result = _settings_probe({"DJANGO_DEBUG": "1"}, "(s.DEBUG, s.ALLOWED_HOSTS, s.SESSION_COOKIE_SECURE)")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "(True, ['localhost', '127.0.0.1', '[::1]'], False)")

    def test_check_deploy_with_production_env(self):
        # Only the HSTS subdomain and preload warnings may remain: those flags are
        # the owner's call once every subdomain serves HTTPS (.env.example).
        env = {"DJANGO_SECRET_KEY": secrets.token_urlsafe(50), "DJANGO_ALLOWED_HOSTS": "staging.fashionai.bond", "RENDER": "true",
               "DJANGO_SECURE_SSL_REDIRECT": "1", "DJANGO_SECURE_HSTS_SECONDS": "3600"}
        base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
        result = subprocess.run([sys.executable, "manage.py", "check", "--deploy"],
                                cwd=APP_DIR, env=dict(base, **env), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        output = result.stdout + result.stderr
        found = set(re.findall(r"\((security\.[EW]\d+)\)", output))
        self.assertLessEqual(found, {"security.W005", "security.W021"}, output)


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
