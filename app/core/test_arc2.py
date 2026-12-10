"""
ARC-2 (ARCHITECTURE.md §2-§4, §9): gunicorn config, query budgets, request
timing and slow log, the Sentry hook, the outbound-call helper and
Idempotency-Key on creating API POSTs.
"""

import http.server
import json
import runpy
import sys
import threading
import types
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import connection
from django.test import SimpleTestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from core import outbound
from core.observability import init_sentry, scrub_event
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, qd, with_consent

APP_DIR = Path(__file__).resolve().parent.parent
ANSWERS = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", reaction="fine",
               experience="basic", age_group="adult_20_27", concerns=["acne", "pigmentation"])


class GunicornConfigTest(SimpleTestCase):
    def test_defaults(self):
        with mock.patch.dict("os.environ", {"PORT": "10000"}):
            conf = runpy.run_path(str(APP_DIR / "gunicorn.conf.py"))
        self.assertEqual((conf["bind"], conf["worker_class"], conf["workers"], conf["threads"]), ("0.0.0.0:10000", "gthread", 2, 4))
        self.assertEqual((conf["max_requests"], conf["max_requests_jitter"], conf["timeout"]), (1000, 100, 30))

    def test_env_overrides(self):
        with mock.patch.dict("os.environ", {"GUNICORN_WORKERS": "3", "GUNICORN_TIMEOUT": ""}):
            conf = runpy.run_path(str(APP_DIR / "gunicorn.conf.py"))
        self.assertEqual((conf["workers"], conf["timeout"]), (3, 30))


class QueryBudgetTest(SeededTestCase):
    """ARCHITECTURE.md §2: result page ≤ 10, dashboard ≤ 8, API analyze ≤ 6 queries, content cache warm."""

    def setUp(self):
        super().setUp()
        cache.clear()

    def _count(self, call):
        call()  # warm the content cache
        with CaptureQueriesContext(connection) as queries:
            response = call()
        self.assertLess(response.status_code, 400)
        return len(queries)

    def test_result_page(self):
        self.assertLessEqual(self._count(lambda: self.client.post(reverse("confirm_result"), with_consent(qd(**ANSWERS)))), 10)

    def test_dashboard(self):
        user = get_user_model().objects.create_user(first_name="Q", last_name="B", email="qb@example.com", username="qb",
                                                    phone_number="01700000999", password="pw-test-12345")
        UserSkinProfile.objects.create(linked_user=user, skin_type="Oily", consent_version="t", consent_given_at=timezone.now(),
                                       raw_input={k: (v if isinstance(v, list) else [v]) for k, v in ANSWERS.items()})
        self.client.force_login(user)
        self.assertLessEqual(self._count(lambda: self.client.get(reverse("dashboard"))), 8)

    def test_api_analyze(self):
        body = json.dumps(dict(ANSWERS, consent=True, save=False))
        self.assertLessEqual(self._count(lambda: self.client.post("/api/v1/skin/analyze/", body, content_type="application/json")), 6)


class RequestTimingTest(SeededTestCase):
    def test_logs_route_status_and_queries_never_values(self):
        with self.assertLogs("core.timing", level="INFO") as logs:
            self.client.get("/api/v1/me/profile/?email=someone@example.com")
        [line] = [m for m in logs.output if "api/v1/me/profile/" in m]
        self.assertIn("GET api/v1/me/profile/ 401", line)
        self.assertIn("queries=", line)
        self.assertNotIn("someone@example.com", line)

    @override_settings(SLOW_REQUEST_MS=-1)
    def test_slow_requests_go_to_the_slow_log(self):
        with self.assertLogs("core.slow", level="WARNING") as logs:
            self.client.get("/healthz")
        self.assertIn("slow request GET healthz 200", logs.output[0])


class SentryHookTest(SimpleTestCase):
    def test_off_without_dsn(self):
        self.assertFalse(init_sentry("", "production"))

    def test_starts_with_scrubbing_and_no_pii(self):
        fake_sdk = types.ModuleType("sentry_sdk")
        fake_sdk.init = mock.Mock()
        fake_django = types.ModuleType("sentry_sdk.integrations.django")
        fake_django.DjangoIntegration = mock.Mock(return_value="django-integration")
        modules = {"sentry_sdk": fake_sdk, "sentry_sdk.integrations": types.ModuleType("sentry_sdk.integrations"),
                   "sentry_sdk.integrations.django": fake_django}
        with mock.patch.dict(sys.modules, modules):
            self.assertTrue(init_sentry("https://key@example.ingest/1", "staging"))
        kwargs = fake_sdk.init.call_args.kwargs
        self.assertFalse(kwargs["send_default_pii"])
        self.assertIs(kwargs["before_send"], scrub_event)
        self.assertEqual(kwargs["environment"], "staging")

    def test_missing_sdk_is_a_warning_not_a_crash(self):
        with mock.patch.dict(sys.modules, {"sentry_sdk": None}), self.assertLogs("core.observability", level="WARNING"):
            self.assertFalse(init_sentry("https://key@example.ingest/1", "staging"))

    def test_scrub_removes_health_data(self):
        event = {"request": {"url": "https://x/skin/", "data": {"concerns": ["acne"]}, "cookies": "s=1", "headers": {"A": "b"},
                             "query_string": "q=1"}, "user": {"email": "a@b.c"}, "message": "boom"}
        cleaned = scrub_event(event)
        self.assertEqual(cleaned["request"], {"url": "https://x/skin/"})
        self.assertNotIn("user", cleaned)
        self.assertEqual(cleaned["message"], "boom")


class OutboundTest(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def _call(self, answers, method="GET", **kwargs):
        sleeps = []
        with mock.patch.object(outbound, "_send", side_effect=answers) as send:
            try:
                result = outbound.request_json("prov", method, "https://api.example/x", sleep=sleeps.append, **kwargs)
            except outbound.OutboundError as exc:
                result = exc
        return result, send.call_count, sleeps

    def test_safe_call_retries_with_backoff(self):
        result, calls, sleeps = self._call([OSError("reset"), (503, b""), (200, b'{"ok": true}')])
        self.assertEqual((result, calls, sleeps), ({"ok": True}, 3, [0.5, 1.0]))

    def test_unsafe_call_is_not_retried(self):
        result, calls, _ = self._call([(503, b"")], method="POST", payload={"a": 1})
        self.assertIsInstance(result, outbound.OutboundError)
        self.assertEqual(calls, 1)

    def test_client_errors_are_not_retried_or_counted(self):
        result, calls, _ = self._call([(400, b'{"error": "secret provider text"}')])
        self.assertEqual((calls, result.status), (1, 400))
        self.assertEqual(str(result), outbound.USER_MESSAGE)
        self.assertNotIn("secret", str(result))
        self.assertIsNone(cache.get("outbound:prov:failures"))

    def test_circuit_opens_after_repeated_failures(self):
        for _ in range(outbound.BREAKER_FAILURES):
            self._call([OSError("down")] * 3)
        self.assertTrue(outbound.breaker_open("prov"))
        result, calls, _ = self._call([(200, b"{}")])
        self.assertEqual(calls, 0)
        self.assertIsInstance(result, outbound.OutboundError)

    def test_invalid_json_is_an_error(self):
        result, _, _ = self._call([(200, b"<html>")])
        self.assertIsInstance(result, outbound.OutboundError)

    def test_real_round_trip(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers["Content-Length"])
                body = json.loads(self.rfile.read(length))
                answer = json.dumps({"echo": body, "type": self.headers["Content-Type"]}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(answer)))
                self.end_headers()
                self.wfile.write(answer)

            def log_message(self, *args):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        data = outbound.request_json("local", "POST", f"http://127.0.0.1:{server.server_port}/v1", payload={"a": 1})
        self.assertEqual(data, {"echo": {"a": 1}, "type": "application/json"})


class IdempotencyKeyTest(SeededTestCase):
    URL = "/api/v1/skin/analyze/"

    def setUp(self):
        super().setUp()
        cache.clear()

    def _post(self, body, key=None):
        headers = {"HTTP_IDEMPOTENCY_KEY": key} if key else {}
        return self.client.post(self.URL, json.dumps(body), content_type="application/json", **headers)

    def test_retry_with_the_same_key_replays_the_first_answer(self):
        body = dict(ANSWERS, consent=True, save=False)
        first = self._post(body, "retry-1")
        with mock.patch("api.views._run_full_analysis") as engine:
            second = self._post(body, "retry-1")
        engine.assert_not_called()
        self.assertEqual(second.json(), first.json())
        self.assertEqual(second["Idempotent-Replayed"], "true")

    def test_same_key_different_body_is_refused(self):
        self._post(dict(ANSWERS, consent=True, save=False), "k2")
        self.assertEqual(self._post(dict(ANSWERS, consent=True, save=False, reaction="slight"), "k2").status_code, 422)

    def test_without_a_key_nothing_is_stored(self):
        response = self._post(dict(ANSWERS, consent=True, save=False))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.has_header("Idempotent-Replayed"))

    def test_errors_are_not_replayed(self):
        self.assertEqual(self._post({"consent": True}, "k3").status_code, 400)
        self.assertEqual(self._post({"consent": True}, "k3").status_code, 400)
        self.assertEqual(self._post(dict(ANSWERS, consent=True, save=False), "k4").status_code, 200)

    def test_too_long_key_is_refused(self):
        self.assertEqual(self._post(dict(ANSWERS, consent=True, save=False), "x" * 300).status_code, 400)


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "django_cache"}})
class QueryBudgetDatabaseCacheTest(SeededTestCase):
    """
    ARC-2 review M6: production falls back to the database cache, where each cache
    read is a query. Content comes from the per-process layer (one version read);
    the rest is DRF's throttle history (a read, a cull count and a write per scope,
    6 queries each), which Redis removes (owner step: REDIS_URL on production).
    """

    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command
        call_command("createcachetable", verbosity=0)
        super().setUpTestData()

    def test_api_analyze_within_budget_on_the_database_cache(self):
        body = json.dumps(dict(ANSWERS, consent=True, save=False))
        call = lambda: self.client.post("/api/v1/skin/analyze/", body, content_type="application/json")  # noqa: E731
        call()
        with CaptureQueriesContext(connection) as queries:
            self.assertEqual(call().status_code, 200)
        # Measured 20: 1 version read, 1 product query, 18 for three throttle scopes (6 each).
        # L-2 (Sprint 6) adds the privacy-safe quiz_finished count: one UPDATE (two with "Not sure" answers, none here),
        # plus SAVEPOINT and RELEASE, because TestCase runs inside a transaction (in production, outside one, the
        # count is the UPDATE alone: metrics.models.record takes the savepoint only inside a caller's transaction).
        self.assertLessEqual(len(queries), 23)
        content_reads = [q for q in queries.captured_queries if "content:" in q["sql"] and "plain_text" not in q["sql"]]
        self.assertLessEqual(len(content_reads), 1)


class ArcTwoReviewFollowUpTest(SeededTestCase):
    URL = "/api/v1/skin/analyze/"

    def setUp(self):
        super().setUp()
        cache.clear()

    def test_in_flight_key_gets_409_and_the_lock_is_released_after_an_error(self):
        from core import idempotency
        body = json.dumps(dict(ANSWERS, consent=True, save=False))
        post = lambda: self.client.post(self.URL, body, content_type="application/json", HTTP_IDEMPOTENCY_KEY="busy")  # noqa: E731
        real_add = cache.add
        with mock.patch.object(idempotency.cache, "add", return_value=False):
            self.assertEqual(post().status_code, 409)
        with mock.patch("api.views._run_full_analysis", side_effect=RuntimeError("boom")), self.assertRaises(RuntimeError):
            self.client.raise_request_exception = True
            post()
        self.assertTrue(real_add("idem-lock-probe", 1))  # the cache still works
        self.assertEqual(post().status_code, 200)  # the lock was released

    def test_replay_found_after_taking_the_lock(self):
        """Review H2: a request that finished between the first check and the lock is replayed, not run again."""
        from core import idempotency
        body = dict(ANSWERS, consent=True, save=False)
        first = self.client.post(self.URL, json.dumps(body), content_type="application/json", HTTP_IDEMPOTENCY_KEY="race")
        real_get = idempotency.cache.get
        calls = {"n": 0}

        def get(key, *args):
            if key.startswith("idem:"):
                calls["n"] += 1
                if calls["n"] == 1:
                    return None  # the first check misses; the check after the lock finds it
            return real_get(key, *args)

        with mock.patch.object(idempotency.cache, "get", side_effect=get), mock.patch("api.views._run_full_analysis") as engine:
            second = self.client.post(self.URL, json.dumps(body), content_type="application/json", HTTP_IDEMPOTENCY_KEY="race")
        engine.assert_not_called()
        self.assertEqual(second.json(), first.json())

    def test_multi_value_form_bodies_are_fingerprinted_whole(self):
        """Review M4 (getlist rule): two different concern lists are two different requests."""
        from core.idempotency import _body_fingerprint
        self.assertNotEqual(_body_fingerprint(qd(concerns=["acne", "pigmentation"])), _body_fingerprint(qd(concerns=["pigmentation"])))

    def test_another_user_with_the_same_key_is_not_replayed(self):
        body = json.dumps(dict(ANSWERS, consent=True, save=False))
        users = [get_user_model().objects.create_user(first_name="A", last_name=str(i), email=f"i{i}@example.com", username=f"i{i}",
                                                      phone_number=f"0170000088{i}", password="pw-test-12345") for i in range(2)]
        self.client.force_login(users[0])
        self.client.post(self.URL, body, content_type="application/json", HTTP_IDEMPOTENCY_KEY="shared")
        self.client.force_login(users[1])
        second = self.client.post(self.URL, body, content_type="application/json", HTTP_IDEMPOTENCY_KEY="shared")
        self.assertEqual(second.status_code, 200)
        self.assertFalse(second.has_header("Idempotent-Replayed"))

    def test_sentry_drops_frame_locals_breadcrumbs_and_extra(self):
        event = {"exception": {"values": [{"stacktrace": {"frames": [{"function": "f", "vars": {"post": {"concerns": ["acne"]}}}]}}]},
                 "breadcrumbs": {"values": [{"message": "SELECT ... acne"}]}, "extra": {"raw_input": "x"}}
        cleaned = scrub_event(event)
        self.assertEqual(cleaned["exception"]["values"][0]["stacktrace"]["frames"], [{"function": "f"}])
        self.assertNotIn("breadcrumbs", cleaned)
        self.assertNotIn("extra", cleaned)


class OutboundReviewFollowUpTest(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_total_deadline_stops_retries(self):
        now = {"t": 0.0}

        def slow_send(*args):
            now["t"] += 20  # each attempt uses the whole read timeout
            raise OSError("timeout")

        with mock.patch.object(outbound, "_send", side_effect=slow_send) as send, self.assertRaises(outbound.OutboundError):
            outbound.request_json("p", "GET", "https://api.example/x", sleep=lambda s: None, clock=lambda: now["t"])
        self.assertEqual(send.call_count, 2)  # 20 s + 20 s > 25 s: no third attempt
        self.assertLessEqual(send.call_args_list[1].args[5], 5)  # the second read timeout is what is left

    def test_429_is_retried(self):
        with mock.patch.object(outbound, "_send", side_effect=[(429, b""), (200, b"[]")]) as send:
            self.assertEqual(outbound.request_json("p", "GET", "https://api.example/x", sleep=lambda s: None), [])
        self.assertEqual(send.call_count, 2)

    def test_plain_http_only_to_this_machine(self):
        with self.assertRaises(outbound.OutboundError):
            outbound.request_json("p", "GET", "http://api.example/x", retries=0)
