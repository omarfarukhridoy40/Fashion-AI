"""
Security review M1: remove expired rows from the database cache table.

Django's database cache only culls when it is full, and culling ignores expiry,
so expired idempotency answers (API responses with skin results) and rate-limit
counters would otherwise stay in the table. Runs on every start (render.yaml),
like purge_anonymous_profiles. Does nothing for the Redis or local-memory cache,
which expire keys themselves.
"""

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection
from django.utils import timezone

DATABASE_CACHE = "django.core.cache.backends.db.DatabaseCache"
SQL = "DELETE FROM {table} WHERE expires < %s"


class Command(BaseCommand):
    help = "Remove expired rows from the database cache table."

    def handle(self, *args, **options):
        config = settings.CACHES.get("default", {})
        if config.get("BACKEND") != DATABASE_CACHE:
            self.stdout.write("The cache is not the database cache: nothing to purge.")
            return
        name = config["LOCATION"]
        if name not in connection.introspection.table_names():
            self.stdout.write("The cache table does not exist yet.")
            return
        now = timezone.now() if settings.USE_TZ else timezone.now().replace(tzinfo=None)
        with connection.cursor() as cursor:
            cursor.execute(SQL.format(table=connection.ops.quote_name(name)), [now])
            removed = cursor.rowcount
        self.stdout.write(f"Removed {removed} expired cache rows.")
