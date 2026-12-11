"""
HD-3: about 20 people using the main flows at once, against the production-like `perfapp` (gunicorn, DEBUG off).
Each simulated person is a seeded user with their own address (X-Forwarded-For, NUM_PROXIES=1), so per-IP limits act
as they would for 20 different phones. p95 per route comes out in perf/out/run_stats.csv.
"""
import itertools
import json
import random
import re
from pathlib import Path

from locust import HttpUser, between, task

SEED = json.loads(Path("/perf/out/accounts.json").read_text())
ACCOUNTS = itertools.cycle(SEED["accounts"])
ANSWERS = {"after_wash": "normal", "after_hours": "oily_tzone", "pores": "visible", "flaky": "no", "concerns": ["acne", "pigmentation"],
           "reaction": "fine", "age_group": "adult_20_27", "experience": "intermediate", "mark_tendency": "fades",
           "sun_exposure": "medium_sun", "pregnancy": "no"}
CSRF = re.compile(r'name="csrfmiddlewaretoken" value="([^"]+)"')


class Person(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        account = next(ACCOUNTS)
        self.token = account["token"]
        self.client.headers.update({"X-Forwarded-For": account["ip"], "User-Agent": "Mozilla/5.0 (Linux; Android 13) locust"})
        self.client.cookies.set("sessionid", account["session"])

    # Page views (budget p95 < 200 ms)
    @task(3)
    def home(self):
        self.client.get("/", name="page /")

    @task(3)
    def quiz_start(self):
        self.client.get("/skin/", name="page /skin/")

    @task(4)
    def quiz_to_result(self):
        """The web quiz: the questions post to the confirm screen, then 'Yes' renders the result and saves it."""
        page = self.client.get("/skin/?mode=quiz", name="page /skin/")
        token = CSRF.search(page.text)
        if not token:
            return
        form = dict(ANSWERS, consent="yes", csrfmiddlewaretoken=token.group(1))
        confirm = self.client.post("/skin/", data=form, name="post /skin/ (confirm screen)")
        token = CSRF.search(confirm.text)
        if token:
            form["csrfmiddlewaretoken"] = token.group(1)
            self.client.post("/skin/confirm/", data=form, name="post /skin/confirm/ (result + save)")

    @task(3)
    def my_routine(self):
        self.client.get("/skin/my-routine/", name="page /skin/my-routine/")

    @task(3)
    def dashboard(self):
        self.client.get("/users/dashboard/", name="page /users/dashboard/")

    @task(2)
    def fashion(self):
        self.client.get("/fashion/", name="page /fashion/")

    @task(1)
    def planner(self):
        self.client.get("/fashion/planner/", name="page /fashion/planner/")

    @task(2)
    def doctors(self):
        self.client.get("/doctors/", name="page /doctors/")
        self.client.get(f"/doctors/{random.choice(SEED['doctors'])}/", name="page /doctors/<id>/")

    @task(1)
    def bookings(self):
        self.client.get("/bookings/", name="page /bookings/")

    @task(1)
    def challenge(self):
        self.client.get("/challenge/", name="page /challenge/")

    @task(1)
    def trends(self):
        self.client.get("/skin/trends/", name="page /skin/trends/")

    # API (budget p95 < 300 ms)
    @task(3)
    def api_analyze(self):
        self.client.post("/api/v1/skin/analyze/", json=dict(ANSWERS, consent="yes"), name="api POST /skin/analyze/",
                         headers={"Authorization": f"Token {self.token}"})

    @task(2)
    def api_profile(self):
        self.client.get("/api/v1/me/profile/", name="api GET /me/profile/", headers={"Authorization": f"Token {self.token}"})

    @task(1)
    def api_doctors(self):
        self.client.get("/api/v1/doctors/", name="api GET /doctors/", headers={"Authorization": f"Token {self.token}"})
        self.client.get(f"/api/v1/doctors/{random.choice(SEED['doctors'])}/slots/", name="api GET /doctors/<id>/slots/",
                        headers={"Authorization": f"Token {self.token}"})

    @task(1)
    def api_trends(self):
        self.client.get("/api/v1/trends/", name="api GET /trends/", headers={"Authorization": f"Token {self.token}"})

    @task(1)
    def static_css(self):
        self.client.get("/healthz", name="health /healthz")
