"""
SP-1: the test runner (settings.TEST_RUNNER).

`--keepdb --parallel` reuses the main test database (it is migrated forward on each run), but Django also reuses each
worker's clone as it was, so a clone made before a new migration misses it. This runner re-clones the workers from the
migrated main test database on every run (PostgreSQL CREATE DATABASE ... TEMPLATE, about a second each) and keeps
--keepdb for the main one, where it saves the migrations.

Each parallel worker also gets its own folders for files (private booking photos, media): with one shared folder, a test
that sweeps orphan files in one worker deletes the files another worker's test just wrote (doctor.tests.test_dr2 failed
only under --parallel).
"""

import tempfile

from django.db import connections
from django.test import runner as django_runner
from django.test.runner import DiscoverRunner, ParallelTestSuite


def _init_worker(*args, **kwargs):
    django_runner._init_worker(*args, **kwargs)
    from django.conf import settings
    from django.test.utils import override_settings
    root = tempfile.mkdtemp(prefix=f"test-worker-{django_runner._worker_id}-")
    storages = dict(settings.STORAGES)
    if storages["private"]["BACKEND"].endswith("FileSystemStorage"):
        storages["private"] = {**storages["private"], "OPTIONS": {**storages["private"].get("OPTIONS", {}), "location": f"{root}/private"}}
    # Enabled for the worker's whole life; setting_changed resets the cached storages (doctor.models._reset_private_storage).
    override_settings(STORAGES=storages, MEDIA_ROOT=f"{root}/media").enable()


class _WorkerFolders(ParallelTestSuite):
    init_worker = _init_worker


class FreshClonesRunner(DiscoverRunner):
    parallel_test_suite = _WorkerFolders

    def setup_databases(self, **kwargs):
        for alias in connections:
            creation = connections[alias].creation
            clone = creation._clone_test_db

            def fresh(suffix, verbosity, keepdb=False, _clone=clone):
                return _clone(suffix, verbosity, False)      # an existing clone is dropped and made again
            creation._clone_test_db = fresh
        return super().setup_databases(**kwargs)
