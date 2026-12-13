"""
T4 (bug ledger, 13 Dec 2026): no test may leave a language active for the next one.

LocaleMiddleware activates the request's language on the test thread and never deactivates it, and a test can call
translation.activate itself. skin.tests.test_s11_review.RinseOffTextTest read Bangla after test_df2, test_ic10, test_ic9 and
test_localize ran before it on the same worker. The project's test runner (core.test_runner, settings.TEST_RUNNER) now
deactivates the language after every test, in a serial run and in each --parallel worker.
"""

import io
import pickle
import unittest

from django.conf import settings
from django.test import SimpleTestCase
from django.utils import translation

from core.test_runner import FreshClonesRunner


def leak_then_read(seen):
    """A test that switches to Bangla, then one that records the active language in `seen` (local classes: not discovered)."""
    class LeavesBangla(unittest.TestCase):
        def test_switches_to_bangla(self):
            translation.activate("bn")

    class ReadsTheLanguage(unittest.TestCase):
        def test_records_the_language(self):
            seen.append(translation.get_language())

    return unittest.TestSuite([LeavesBangla("test_switches_to_bangla"), ReadsTheLanguage("test_records_the_language")])


class LanguageResetTest(SimpleTestCase):
    def setUp(self):
        super().setUp()
        translation.deactivate()
        self.addCleanup(translation.deactivate)

    def test_a_serial_run_resets_the_language_after_each_test(self):
        resultclass = FreshClonesRunner(verbosity=0).get_resultclass() or unittest.TextTestResult
        result, seen = resultclass(io.StringIO(), descriptions=False, verbosity=0), []
        leak_then_read(seen)(result)
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(seen, ["en"])

    def test_a_parallel_worker_resets_the_language_after_each_test(self):
        seen = []
        result = FreshClonesRunner.parallel_test_suite.runner_class().run(leak_then_read(seen))
        self.assertEqual([event[0] for event in result.events if event[0] in ("addError", "addFailure")], [])
        self.assertEqual(seen, ["en"])

    def test_the_project_uses_this_runner_and_its_worker_runner_pickles(self):
        # Code review L3: the fix is in force only through settings.TEST_RUNNER, and the pool sends runner_class to each worker.
        self.assertEqual(settings.TEST_RUNNER, "core.test_runner.FreshClonesRunner")
        runner_class = FreshClonesRunner.parallel_test_suite.runner_class
        self.assertIs(pickle.loads(pickle.dumps(runner_class)), runner_class)

    def test_a_debug_sql_run_keeps_its_own_result_class(self):
        from django.test.runner import DebugSQLTextTestResult
        self.assertTrue(issubclass(FreshClonesRunner(verbosity=0, debug_sql=True).get_resultclass(), DebugSQLTextTestResult))
