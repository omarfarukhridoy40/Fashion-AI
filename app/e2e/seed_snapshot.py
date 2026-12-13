"""SP-1: the e2e seed content, loaded once per run and restored before each test (no Playwright import here)."""

from django.core.management import call_command

SNAPSHOT_SCHEMA = "e2e_seed_snapshot"
_snapshot_tables = None       # set once per process: the tables copied into SNAPSHOT_SCHEMA


def _require_test_database(connection):
    # Security review (defence in depth): these empty every table, so only ever on a test database.
    if not str(connection.settings_dict["NAME"]).startswith("test_"):
        raise RuntimeError("the e2e seed snapshot runs only on a test database")


def empty_tables():
    """
    QA-3: the e2e class clean-up. One TRUNCATE of every table, in place of `flush`: what the class wrote is gone (nothing
    outlives the class), without flush's post_migrate re-creating the content types and permissions of every app, which the
    next test's restore_seed_content() replaces anyway. Sequences are not reset, so later rows still get fresh ids.
    """
    from django.db import connection
    _require_test_database(connection)
    qn = connection.ops.quote_name
    tables = sorted(connection.introspection.django_table_names(only_existing=True, include_views=False))
    with connection.cursor() as cursor:
        cursor.execute("TRUNCATE " + ", ".join(f"public.{qn(t)}" for t in tables))


def restore_seed_content():
    """
    SP-1: load_initial_data and load_fashion_data used to run before every e2e test (about 900 ingredients and all seed
    data each time). Now the first test of a run loads them once into an empty database and copies every table into a
    side schema; every test (the first included) starts by putting that copy back with plain SQL in one transaction.
    Each test is still isolated: whatever it wrote is removed (the class flush, then the TRUNCATE here), and the content
    is the same as a fresh load. The copy is rebuilt at the start of each run, so a kept database (--keepdb) is never stale.
    """
    global _snapshot_tables
    from django.db import connection, transaction
    _require_test_database(connection)
    qn = connection.ops.quote_name
    if _snapshot_tables is None:
        call_command("flush", interactive=False, verbosity=0)
        call_command("load_initial_data", verbosity=0)
        call_command("load_fashion_data", verbosity=0)
        tables = sorted(connection.introspection.django_table_names(only_existing=True, include_views=False))
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute(f"DROP SCHEMA IF EXISTS {SNAPSHOT_SCHEMA} CASCADE")
            cursor.execute(f"CREATE SCHEMA {SNAPSHOT_SCHEMA}")
            for table in tables:
                cursor.execute(f"CREATE TABLE {SNAPSHOT_SCHEMA}.{qn(table)} AS TABLE public.{qn(table)}")
        _snapshot_tables = tables
    with transaction.atomic(), connection.cursor() as cursor:
        # Django's foreign keys are DEFERRABLE INITIALLY DEFERRED, so the copy order doesn't matter inside one transaction.
        # The flush's post_migrate signal re-created content types and permissions with new ids: they are replaced too.
        cursor.execute("TRUNCATE " + ", ".join(f"public.{qn(t)}" for t in _snapshot_tables))
        for table in _snapshot_tables:
            cursor.execute(f"INSERT INTO public.{qn(table)} SELECT * FROM {SNAPSHOT_SCHEMA}.{qn(table)}")
