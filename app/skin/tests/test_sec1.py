"""
SEC-1 (Sprint 12; OD-1 security review, LOW): no export, staff page or query helper shows a group of fewer than 30 people.

The anonymised rows (AnonymisedSkinResult, AnonymisedCameraScan) hold no identity, but in a small group the month, skin
type, concerns, pregnancy and age group together could point to a person. skin.anonymise.group_counts is the one way to
read them for display: one field at a time, groups of at least MIN_GROUP_SIZE only, and a table shows nothing when 1 to
MIN_GROUP_SIZE - 1 people would be left out of it, so no small group can be found by subtracting the shown counts from a total.
The staff page shows only its counts and never a single row. docs/design/anonymised-rows.md explains why.
"""

import re
from datetime import date
from pathlib import Path

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin import anonymise
from skin.models import AnonymisedCameraScan, AnonymisedSkinResult

APP = Path(__file__).resolve().parents[2]
SEP, OCT, NOV, DEC = date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1), date(2026, 12, 1)
CHANGELIST = "admin:skin_anonymisedskinresult_changelist"


def results(n, **fields):
    AnonymisedSkinResult.objects.bulk_create([AnonymisedSkinResult(**fields) for _ in range(n)])


def counts(field, model=AnonymisedSkinResult):
    return anonymise.group_counts(model.objects.all(), field)


class GroupCountsTest(TestCase):
    def test_the_minimum_group_is_30_people(self):
        self.assertEqual(anonymise.MIN_GROUP_SIZE, 30)

    def test_a_group_under_30_is_left_out(self):
        results(30, skin_type="Oily")
        results(29, skin_type="Dry")
        results(1, skin_type="Combination")
        self.assertEqual(counts("skin_type"), [{"value": "Oily", "count": 30}])     # 30 left out: no small remainder

    def test_a_small_remainder_is_not_left_to_subtract(self):
        # Another table (or the total) shows 33 people; "Oily 30" alone would tell that 3 people are not oily.
        results(30, skin_type="Oily")
        results(3, skin_type="Dry")
        self.assertEqual(counts("skin_type"), [])
        self.assertEqual(counts("red_flag"), [{"value": False, "count": 33}])        # nobody left out
        # Security review LOW-4: leaving out only the smallest shown group (here 30 + 3 = 33 left out) would still tell
        # that exactly 3 are hidden, so the whole table shows nothing while 1 to 29 would be left out.
        results(31, skin_type="Normal")
        self.assertEqual(counts("skin_type"), [])

    def test_the_remainder_boundary(self):
        results(30, skin_type="Oily")
        results(29, skin_type="Dry")
        self.assertEqual(counts("skin_type"), [])                                    # 29 left out
        results(1, skin_type="Combination")
        self.assertEqual(counts("skin_type"), [{"value": "Oily", "count": 30}])     # 30 left out
        for extra in range(1, 4):                                                     # 31 to 33 left out, made of groups under 30
            results(1, skin_type=f"Other {extra}")
            self.assertEqual(counts("skin_type"), [{"value": "Oily", "count": 30}])

    def test_no_group_is_shown_when_every_group_is_small(self):
        results(29, skin_type="Oily", day=NOV)
        self.assertEqual(counts("skin_type"), [])
        self.assertEqual(counts("day"), [])

    def test_months_and_camera_rows(self):
        results(31, day=NOV)
        results(5, day=DEC)
        results(25, day=OCT)
        self.assertEqual(counts("day"), [{"value": NOV, "count": 31}])
        AnonymisedCameraScan.objects.bulk_create([AnonymisedCameraScan(measurement_version="v1") for _ in range(30)]
                                                 + [AnonymisedCameraScan(measurement_version="v2") for _ in range(2)])
        self.assertEqual(counts("measurement_version", AnonymisedCameraScan), [])
        AnonymisedCameraScan.objects.bulk_create([AnonymisedCameraScan(measurement_version="v3") for _ in range(28)])
        self.assertEqual(counts("measurement_version", AnonymisedCameraScan), [{"value": "v1", "count": 30}])

    def test_only_a_listed_field_and_only_one_at_a_time(self):
        results(30, skin_type="Oily")
        for field in ("answers", "id", "top_concerns", "skin_type,day", "answers__pregnancy", ""):
            with self.subTest(field=field), self.assertRaises(ValueError):
                counts(field)
        with self.assertRaises(ValueError):
            counts("numbers", AnonymisedCameraScan)

    def test_a_filtered_queryset_cannot_narrow_a_group_below_30(self):
        # A caller that filters first (one month) gets the same rules within it: no group under 30, no small remainder.
        results(30, skin_type="Oily", day=NOV)
        results(30, skin_type="Dry", day=DEC)
        results(2, skin_type="Dry", day=NOV)
        self.assertEqual(anonymise.group_counts(AnonymisedSkinResult.objects.filter(day=NOV), "skin_type"), [])
        self.assertEqual(anonymise.group_counts(AnonymisedSkinResult.objects.filter(day=DEC), "skin_type"),
                         [{"value": "Dry", "count": 30}])


class StaffPageTest(TestCase):
    def setUp(self):
        self.client.force_login(make_user(901, is_staff=True, is_superuser=True))

    def page(self):
        response = self.client.get(reverse(CHANGELIST))
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    def test_the_page_shows_only_groups_of_30_or_more(self):
        results(31, skin_type="Oily", primary_concern="acne", day=NOV)
        results(32, skin_type="Normal", primary_concern="dullness", day=OCT)
        results(27, skin_type="Combination", primary_concern="pores", day=SEP)
        results(3, skin_type="Dry", primary_concern="rosacea", day=DEC)
        html = self.page()
        for shown, people in (("Oily", 31), ("Normal", 32), ("acne", 31), ("dullness", 32), ("November 2026", 31),
                              ("October 2026", 32), ("False", 93)):
            self.assertRegex(html, rf"{shown}</td>\s*<td[^>]*>{people}<")
        # The groups of 27 and 3 are left out: 30 people unaccounted for, never a small group.
        for left_out in ("Dry", "rosacea", "December 2026", "Combination", "pores", "September 2026"):
            self.assertNotIn(left_out, html)

    def test_the_page_names_no_single_row(self):
        results(30, skin_type="Oily")
        html = self.page()
        for pk in AnonymisedSkinResult.objects.values_list("pk", flat=True):
            self.assertNotIn(str(pk), html)
        self.assertNotIn("/change/", html.split('id="content"')[-1])

    def test_a_single_row_cannot_be_opened_changed_or_deleted(self):
        row = AnonymisedSkinResult.objects.create(skin_type="Dry")
        for view in ("change", "history", "delete"):
            with self.subTest(view=view):
                self.assertEqual(self.client.get(reverse(f"admin:skin_anonymisedskinresult_{view}", args=[row.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:skin_anonymisedskinresult_add")).status_code, 403)

    def test_filters_and_search_in_the_address_change_nothing(self):
        results(30, skin_type="Oily", day=NOV)
        results(2, skin_type="Dry", day=NOV)
        html = self.client.get(reverse(CHANGELIST), {"skin_type": "Dry", "q": "Dry", "_facets": "1"}).content.decode()
        self.assertNotIn("Dry", html)

    def test_staff_without_the_view_permission_get_nothing(self):
        self.client.force_login(make_user(902, is_staff=True))
        self.assertEqual(self.client.get(reverse(CHANGELIST)).status_code, 403)


class NoOtherReaderTest(SimpleTestCase):
    """Every place that reads the anonymised rows goes through group_counts: only these modules may name the models."""

    ALLOWED = {"skin/models.py", "skin/anonymise.py", "skin/apps.py", "skin/admin.py"}

    def test_only_the_writers_and_the_staff_page_name_the_anonymised_models(self):
        named = set()
        for path in APP.rglob("*.py"):
            rel = path.relative_to(APP).as_posix()
            if "/tests/" in f"/{rel}" or "/migrations/" in rel or path.name.startswith("test_"):
                continue
            # The class names, and (security review INFO-1) the table names a raw query would use.
            if re.search(r"\bAnonymised(SkinResult|CameraScan)\b|anonymised(skinresult|camerascan)", path.read_text(encoding="utf-8"), re.I):
                named.add(rel)
        self.assertEqual(named - self.ALLOWED, set())

    def test_the_staff_page_reads_through_group_counts(self):
        source = (APP / "skin/admin.py").read_text(encoding="utf-8")
        page = source[source.index("class AnonymisedSkinResultAdmin"):]
        page = page[:page.index("\n@admin.register") if "\n@admin.register" in page else len(page)]
        self.assertIn("group_counts(", page)
        self.assertNotRegex(page, r"\.objects\.(filter|values|get|exclude)\(")
