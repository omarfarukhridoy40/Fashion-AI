"""SA-1: the outcome-matrix export runs and writes both files."""

import csv
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command

from skin.management.commands.export_engine_matrix import COLUMNS, Command, _cell

from .helpers import SeededTestCase


def _export(folder, **options):
    out = StringIO()
    call_command("export_engine_matrix", out=folder, stdout=out, **dict({"samples": 200, "max_combos": 300}, **options))
    return out.getvalue()


class ExportEngineMatrixTest(SeededTestCase):
    def test_writes_grouped_csv_and_html(self):
        with tempfile.TemporaryDirectory() as folder:
            message = _export(folder)
            self.assertIn("500 engine runs", message)
            self.assertIn("0 errors", message)
            with open(Path(folder) / "engine_matrix.csv", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertTrue(rows)
            self.assertEqual(sum(int(r["answer_sets"]) for r in rows), 500)
            self.assertEqual({r["doctors_verdict"] for r in rows}, {""})
            page = (Path(folder) / "engine_matrix.html").read_text(encoding="utf-8")
            self.assertIn("doctors verdict", page)
            self.assertEqual(page.count("<tr>") - 1, len(rows))

    def test_same_seed_gives_identical_files(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            _export(first)
            _export(second)
            for name in ("engine_matrix.csv", "engine_matrix.html"):
                self.assertEqual((Path(first) / name).read_bytes(), (Path(second) / name).read_bytes(), name)

    def test_html_escapes_and_csv_cells_cannot_be_formulas(self):
        row = {column: "x" for column in COLUMNS}
        row["phase2_night"] = "<script>alert(1)</script>"
        page = Command()._html([row], 1, 0)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertEqual(_cell("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(_cell("-1"), "'-1")
        self.assertEqual(_cell("Cleanser: gel"), "Cleanser: gel")

    def test_phased_rows_carry_every_phase_and_note_text(self):
        with tempfile.TemporaryDirectory() as folder:
            _export(folder, samples=300, max_combos=1)
            with open(Path(folder) / "engine_matrix.csv", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
        phased = [r for r in rows if r["mode"].startswith("phased")]
        self.assertTrue(phased)
        for row in phased:
            for column in ("phase1_morning", "phase2_night", "phase3_night"):
                self.assertTrue(row[column], (column, row["id"]))
        self.assertTrue(any(r["notes"] and not r["notes"].isdigit() for r in rows))
