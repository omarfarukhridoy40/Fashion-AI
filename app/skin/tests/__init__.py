"""
skin.tests package.

Converted from a former single skin/tests.py module so the engine corpus harness
(test_engine_corpus.py) can live alongside any existing tests.

If skin/tests.py previously held tests, relocate it into this package as
test_legacy.py (see EXPLAIN.md) so Django's test runner still discovers it — the
runner auto-discovers any test_*.py in this package, so no explicit imports are
needed here.
"""
