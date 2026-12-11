"""HD-3: load-test accounts on the throwaway perf database (run by serve.sh through `manage.py shell`). Never on a real database."""
import json
from pathlib import Path

from django.conf import settings
from django.db import connection
from django.test import Client
from rest_framework.authtoken.models import Token

from doctor.tests.helpers import make_doctor, make_slot, make_user

assert connection.settings_dict["NAME"].endswith("_perf"), "seed_perf only runs on the throwaway *_perf database"
from django.contrib.auth import get_user_model  # noqa: E402

ALREADY = get_user_model().objects.filter(email__startswith="perf-seeded").exists()

ANSWERS = {"after_wash": "normal", "after_hours": "oily_tzone", "pores": "visible", "flaky": "no", "concerns": ["acne", "pigmentation"],
           "reaction": "fine", "age_group": "adult_20_27", "experience": "intermediate", "mark_tendency": "fades",
           "sun_exposure": "medium_sun", "pregnancy": "no", "consent": "yes", "save": True}
accounts = []
for n in range(1, 41 if not ALREADY else 1):
    user = make_user(9000 + n)
    client = Client(HTTP_HOST="localhost", REMOTE_ADDR=f"10.9.{n}.1", HTTP_X_FORWARDED_FOR=f"10.9.{n}.1")
    client.force_login(user)
    token = Token.objects.get_or_create(user=user)[0].key
    response = client.post("/api/v1/skin/analyze/", ANSWERS, content_type="application/json", HTTP_AUTHORIZATION=f"Token {token}")
    assert response.status_code == 200, response.content[:300]
    accounts.append({"session": client.cookies[settings.SESSION_COOKIE_NAME].value, "token": token, "ip": f"10.9.{n}.1"})
doctors = []
for n in range(1, 4 if not ALREADY else 1):
    doctor = make_doctor(9100 + n, name=f"Dr. Perf {n}")
    for hours in range(24, 24 * 8, 6):
        make_slot(doctor, hours=hours)
    doctors.append(doctor.pk)
if not ALREADY:
    get_user_model().objects.create(username="perf-seeded", email="perf-seeded@example.test")   # marks the database as seeded
out = Path("/perf/out")
out.mkdir(exist_ok=True)
if not ALREADY:
    (out / "accounts.json").write_text(json.dumps({"accounts": accounts, "doctors": doctors}))
print("seed_perf: already seeded" if ALREADY else f"seed_perf: {len(accounts)} users with a saved result, {len(doctors)} doctors with slots")
