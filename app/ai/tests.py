"""AI-0: the AI layer with the fake provider only (no network, no keys)."""

from decimal import Decimal
from unittest import mock

from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import connection
from django.test import RequestFactory, TestCase, override_settings
from django.test.utils import CaptureQueriesContext

from ai import providers, service
from ai.admin import SuggestionAdmin
from ai.models import AICallLog, AITask, Suggestion
from ai.providers import FakeProvider, ProviderResult


class PaidFake(providers.AIProvider):
    """A pretend paid provider: costs money per call, still no network."""

    name = "paid_fake"
    paid = True
    answer = {"ok": True}
    error = None

    def run(self, task, inputs):
        if PaidFake.error:
            raise PaidFake.error
        return ProviderResult(output=PaidFake.answer, input_tokens=100, output_tokens=20, cost_usd=Decimal("0.40"))


@override_settings(AI_ENABLED=True)
class RunTaskTest(TestCase):
    def setUp(self):
        cache.clear()
        PaidFake.answer, PaidFake.error = {"ok": True}, None
        self.task = AITask.objects.create(key="demo", provider="fake", enabled=True)
        for patcher in (mock.patch.dict(FakeProvider.handlers, {"demo": lambda inputs: {"echo": inputs["x"]}}),
                        mock.patch.dict(providers.ADAPTERS, {"paid_fake": PaidFake})):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.user = get_user_model().objects.create_user(first_name="A", last_name="I", email="ai@example.com", username="ai",
                                                         phone_number="01700000777", password="pw-test-12345")

    def _paid(self, **fields):
        AITask.objects.filter(pk=self.task.pk).update(provider="paid_fake", **fields)
        cache.clear()

    def test_runs_and_logs(self):
        self.assertEqual(service.run_task("demo", {"x": 1}, user=self.user), {"echo": 1})
        log = AICallLog.objects.get()
        self.assertEqual((log.outcome, log.provider, log.schema_ok), ("ok", "fake", True))
        self.assertEqual(len(log.subject), 32)

    def test_global_and_task_switches(self):
        with override_settings(AI_ENABLED=False), self.assertRaises(service.AIUnavailable):
            service.run_task("demo", {"x": 1})
        AITask.objects.filter(pk=self.task.pk).update(enabled=False)
        cache.clear()
        with self.assertRaises(service.AIUnavailable):
            service.run_task("demo", {"x": 1})
        with self.assertRaises(service.AIUnavailable):
            service.run_task("no_such_task", {})

    def test_no_query_while_ai_is_off(self):
        with override_settings(AI_ENABLED=False), CaptureQueriesContext(connection) as queries:
            self.assertFalse(service.task_available("demo"))
        self.assertEqual(len(queries), 0)

    def test_data_rules(self):
        with self.assertRaises(service.AIRefused):
            service.run_task("demo", {"x": 1}, has_photo=True)
        with self.assertRaises(service.AIRefused):
            service.run_task("demo", {"x": 1}, has_personal_data=True)
        self.assertEqual(list(AICallLog.objects.values_list("outcome", flat=True)), ["refused", "refused"])

    def test_invalid_output_is_never_returned(self):
        def strict(output):
            raise ValueError("bad")

        with self.assertRaises(service.AIOutputError):
            service.run_task("demo", {"x": 1}, validate=strict)
        self.assertEqual(AICallLog.objects.get().outcome, "invalid_output")

    def test_budget_switches_the_task_off(self):
        self._paid(monthly_budget_usd=Decimal("1.00"))
        for _ in range(3):  # 3 x 0.40 = 1.20; the third call still runs (spend 0.80 < 1.00)
            service.run_task("demo", {"x": 1})
        with self.assertRaises(service.AIUnavailable):
            service.run_task("demo", {"x": 1})
        self.task.refresh_from_db()
        self.assertFalse(self.task.enabled)
        self.assertIn("budget", self.task.disabled_reason)

    def test_zero_budget_means_no_paid_calls(self):
        self._paid()
        with self.assertRaises(service.AIUnavailable):
            service.run_task("demo", {"x": 1})
        self.assertEqual(AICallLog.objects.get().outcome, "budget")

    def test_fallback_provider_and_no_leaked_text(self):
        self._paid(monthly_budget_usd=Decimal("5"), fallback_provider="fake")
        PaidFake.error = RuntimeError("provider says: secret")
        with self.assertLogs("ai.service", level="WARNING") as logs:
            self.assertEqual(service.run_task("demo", {"x": 2}), {"echo": 2})
        self.assertNotIn("secret", "".join(logs.output))
        self.assertEqual(sorted(AICallLog.objects.values_list("outcome", flat=True)), ["error", "ok"])

    def test_all_providers_failing_is_generic(self):
        self._paid(monthly_budget_usd=Decimal("5"))
        PaidFake.error = RuntimeError("secret")
        with self.assertRaises(service.AIProviderError) as ctx:
            service.run_task("demo", {"x": 1})
        self.assertNotIn("secret", str(ctx.exception))

    def test_daily_limit_counts_only_this_user(self):
        AITask.objects.filter(pk=self.task.pk).update(daily_limit_per_user=1)
        cache.clear()
        service.run_task("demo", {"x": 1}, user=self.user)
        with self.assertRaises(service.AILimitReached):
            service.run_task("demo", {"x": 1}, user=self.user)
        other = get_user_model().objects.create_user(first_name="B", last_name="I", email="b@example.com", username="b",
                                                     phone_number="01700000778", password="pw-test-12345")
        self.assertEqual(service.run_task("demo", {"x": 3}, user=other), {"echo": 3})

    def test_task_cache_is_cleared_on_save(self):
        self.assertTrue(service.task_available("demo"))
        self.task.enabled = False
        self.task.save()
        self.assertFalse(service.task_available("demo"))


class SuggestionReviewTest(TestCase):
    def test_approve_and_reject_only_pending(self):
        task = AITask.objects.create(key="translate_draft")
        admin_user = get_user_model().objects.create_superuser(first_name="O", last_name="W", email="o@example.com", username="o",
                                                               phone_number="01700000779", password="pw-test-12345")
        pending = Suggestion.objects.create(task=task, kind="translation", target="skin.Ingredient:x:label_bn", proposed={"text": "x"})
        done = Suggestion.objects.create(task=task, kind="translation", target="t", proposed={}, status="rejected")
        request = RequestFactory().post("/")
        request.user = admin_user
        model_admin = SuggestionAdmin(Suggestion, AdminSite())
        with mock.patch.object(model_admin, "message_user"):
            model_admin.approve(request, Suggestion.objects.all())
        pending.refresh_from_db()
        done.refresh_from_db()
        self.assertEqual((pending.status, pending.reviewed_by), ("approved", admin_user))
        self.assertEqual(done.status, "rejected")


class FaceReadTaskTest(TestCase):
    def test_migration_creates_face_read_off_with_photo_rule(self):
        task = AITask.objects.get(key="face_read")
        self.assertEqual((task.provider, task.enabled, task.allows_photos, task.allows_personal_data), ("fake", False, True, False))
