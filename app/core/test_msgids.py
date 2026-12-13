"""
Sprint 13 item 5: makemessages read {% translate "\\"about\\": ..." %} in fashion/planner.html as the msgid "\\\\"; the string was
never extracted. Every template's translatable strings are checked: no msgid made only of escape characters.
"""

import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.utils.translation.template import templatize

STRAY = re.compile(r"gettext\(u'[\\\\\s]*'\)")


class TemplateMsgidTest(SimpleTestCase):
    def test_no_template_yields_a_stray_backslash_msgid(self):
        root = Path(settings.BASE_DIR) / "templates"
        bad = [str(path.relative_to(root)) for path in root.rglob("*.html")
               if STRAY.search(templatize(path.read_text(encoding="utf-8"), origin=str(path)))]
        self.assertEqual(bad, [])

    def test_the_planner_vat_note_is_extracted(self):
        path = Path(settings.BASE_DIR) / "templates" / "fashion" / "planner.html"
        self.assertIn('"about": the brand adds VAT at checkout.', templatize(path.read_text(encoding="utf-8"), origin=str(path)))
