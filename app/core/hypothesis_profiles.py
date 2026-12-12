"""
QA-1: Hypothesis profiles for the property tests (docs/review/bug-ledger.md). Imported by each property test module.

dev (the default): 50 examples a test, for a quick local run. ci: 500 (HYPOTHESIS_PROFILE=ci in .github/workflows/ci.yml).
Both are derandomized (the same examples every run, so a failure is reproducible and a green run stays green) and keep a
deadline per example, so a slow regex or loop fails the test instead of passing slowly.
"""

import os
from datetime import timedelta

from hypothesis import HealthCheck, settings

_COMMON = dict(derandomize=True, deadline=timedelta(milliseconds=1500), database=None,
               suppress_health_check=[HealthCheck.too_slow, HealthCheck.differing_executors])
settings.register_profile("dev", max_examples=50, **_COMMON)
settings.register_profile("ci", max_examples=500, **_COMMON)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "dev"))


def db_examples():
    """Tests that use the database run a fifth of the examples (10 in dev, 100 in CI)."""
    return max(10, settings.default.max_examples // 5)
