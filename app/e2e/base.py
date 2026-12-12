"""
HD-1: the end-to-end harness. Playwright drives Chromium against Django's live test server, on a phone viewport
(360×800, touch) and on desktop, in English and Bangla. HD-2: every page a flow visits is scanned with axe-core
(WCAG 2.1 A and AA rules); serious and critical violations fail the test.

Run (Docker): docker compose --profile e2e run --rm e2e
The files are named e2e_*.py so the normal gate (`manage.py test`, pattern test*.py) never imports Playwright.
"""

import os
import re
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings

from .seed_snapshot import restore_seed_content

# Playwright's sync API runs its own event loop. Process-wide: only the e2e run (pattern e2e_*.py) ever imports this module.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

from axe_playwright_python.sync_playwright import Axe  # noqa: E402
from playwright.sync_api import expect, sync_playwright  # noqa: E402

# SP-1: one file per process, so parallel workers (manage.py test e2e --parallel) never write the same file.
FAKE_VIDEO = Path(os.environ.get("E2E_ARTIFACTS", "/tmp/e2e")) / f"face-{os.getpid()}.y4m"
PHONE = {"viewport": {"width": 360, "height": 800}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}
DESKTOP = {"viewport": {"width": 1280, "height": 800}}
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]
BLOCKING = {"serious", "critical"}
SCREENSHOTS = FAKE_VIDEO.parent
# HD-2: a serious or critical violation fails the flow (the default, and in CI); E2E_AXE=report only writes artifacts/axe-<pid>.json.
AXE_ENFORCE = os.environ.get("E2E_AXE", "enforce") == "enforce"
AXE_FINDINGS = {}


def write_axe_report():
    import json
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    report = {rule: dict(found, where=sorted(found["where"])) for rule, found in sorted(AXE_FINDINGS.items())}
    (SCREENSHOTS / f"axe-{os.getpid()}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")


@override_settings(BKASH_NUMBER="01700000000", ADMINS=[("Owner", "owner@example.test")])
class E2ETestCase(StaticLiveServerTestCase):
    """One Chromium for the class; a fresh context (cookies, viewport, language) per page()."""

    host = "localhost"       # the browser runs in the same container (and LiveServerTestCase allows this host)
    axe = None

    @classmethod
    def setUpClass(cls):
        backend = settings.CACHES["default"]["BACKEND"]
        assert backend.endswith("LocMemCache"), f"e2e clears every cache between tests: run it with DJANGO_CACHE=locmem, not {backend}"
        super().setUpClass()
        # Class cleanups run even if a later step here fails, so the live server and the browser never leak.
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        from .synthetic_face import write
        args = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                f"--use-file-for-fake-video-capture={write(FAKE_VIDEO)}"]
        cls.browser = cls.playwright.chromium.launch(args=args)
        cls.addClassCleanup(cls.browser.close)
        cls.addClassCleanup(write_axe_report)
        cls.addClassCleanup(call_command, "flush", interactive=False, verbosity=0)     # review: nothing outlives the class
        cls.axe = Axe()
        cls.scanned = {}

    def setUp(self):
        # The flush between live-server tests empties every table. SP-1: the seed content is loaded once per run and put back
        # from a snapshot before each test, so every test still starts from the same seeded state.
        restore_seed_content()
        from django.core.cache import caches
        for cache in caches.all():
            cache.clear()
        self.contexts = []

    def tearDown(self):
        for context in self.contexts:
            context.close()

    def _fixture_teardown(self):
        # SP-1: no flush after each test. The next test's restore_seed_content() empties every table at once and puts
        # the seed back, so the flush (and the content types and permissions its post_migrate re-creates) is not needed.
        # The class ends with one flush (setUpClass), so what the last test wrote never reaches a later test class.
        pass

    @property
    def base(self):
        return self.live_server_url

    def url(self, path):
        return self.base + path

    def page(self, device=PHONE, lang="en", user=None, service_workers="allow"):
        # Reduced motion: axe measures colours after the fade-ins, not halfway through them (HD-2 also honours it in a11y.css).
        # HD-5: service_workers="block" when a test intercepts requests (page.route can't see the service worker's fetches).
        context = self.browser.new_context(base_url=self.base, locale="bn-BD" if lang == "bn" else "en-US", reduced_motion="reduce",
                                           service_workers=service_workers, **device)
        context.add_cookies([{"name": "django_language", "value": lang, "url": self.base}])
        if user is not None:
            from django.test import Client
            client = Client()          # one session per browser context: a shared client would cycle the other user's session
            client.force_login(user)
            name = settings.SESSION_COOKIE_NAME
            context.add_cookies([{"name": name, "value": client.cookies[name].value, "url": self.base}])
        context.set_default_timeout(15000)
        self.contexts.append(context)
        page = context.new_page()
        page.on("dialog", lambda dialog: dialog.accept())      # data-confirm prompts (delete my data)
        page.errors = []
        page.on("pageerror", lambda error: page.errors.append(str(error)))
        # HD-1 review: a 404 or 500 page would pass axe; record the document status and any failed same-site request.
        page.status = None
        page.failed = []

        def on_response(response):
            if not response.url.startswith(self.base):
                return
            if response.request.is_navigation_request() and response.frame == page.main_frame:
                page.status = response.status
                page.failed = []
            elif response.status >= 400:
                page.failed.append(f"{response.status} {response.url.replace(self.base, '')}")
        page.on("response", on_response)
        return page

    def check_page(self, page, label):
        """HD-2: axe-core on the page as it is now; serious or critical violations fail. No JS errors either."""
        self.assertEqual(page.errors, [], f"{label}: JavaScript errors")
        self.assertIsNotNone(page.status, f"{label}: no page was loaded")
        self.assertLess(page.status, 400, f"{label}: {page.url} answered {page.status}")
        self.assertEqual(page.failed, [], f"{label}: requests that failed")
        lang = page.evaluate("document.documentElement.lang")
        self.assertTrue(lang, f"{label}: <html> has no lang")
        key = re.sub(r"\d+", "N", page.url.split("?")[0].replace(self.base, "")) + "|" + lang
        result = self.axe.run(page, options={"runOnly": {"type": "tag", "values": AXE_TAGS}})
        violations = [v for v in result.response["violations"] if v.get("impact") in BLOCKING]
        self.scanned[key] = sorted({v["id"] for v in violations})
        for v in violations:
            for node in v["nodes"]:
                data = (node.get("any") or [{}])[0].get("data") or {}
                colours = f"  [{data.get('fgColor')} on {data.get('bgColor')} = {data.get('contrastRatio')}]" if "fgColor" in data else ""
                AXE_FINDINGS.setdefault(v["id"], {"impact": v["impact"], "help": v["help"], "where": set()})["where"].add(
                    f"{key}  {node['target'][0]}{colours}")
        if violations and AXE_ENFORCE:
            SCREENSHOTS.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(SCREENSHOTS / f"{label}.png"), full_page=True)
            detail = "\n".join(f"  {v['id']} ({v['impact']}): {v['help']} → " + "; ".join(n["target"][0] for n in v["nodes"][:4])
                               for v in violations)
            self.fail(f"{label} ({page.url}) accessibility:\n{detail}")

    def assert_touch_targets(self, page, label, selector="a.btn, button, .opt label, input[type=submit]"):
        """HD-2: visible controls on the phone are at least 44×44 CSS px (WCAG 2.5.5 target size, AAA; our bar)."""
        small = page.evaluate("""(sel) => [...document.querySelectorAll(sel)].filter(el => {
            const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
            return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && (r.height < 44 || r.width < 44);
        }).map(el => (el.textContent || el.value || el.id).trim().slice(0, 40) + ' ' + Math.round(el.getBoundingClientRect().width)
                     + 'x' + Math.round(el.getBoundingClientRect().height))""", selector)
        self.assertEqual(small, [], f"{label}: touch targets under 44px")


__all__ = ["E2ETestCase", "PHONE", "DESKTOP", "expect"]
