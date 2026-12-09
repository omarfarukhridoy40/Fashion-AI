"""SA-1: the outcome-matrix export runs and writes both files."""

import csv
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command

from skin.management.commands.export_engine_matrix import COLUMNS, PREREVIEW_COLUMNS, PREREVIEW_FILE, Command, _cell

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


class ReviewColumnsTest(SeededTestCase):
    """SA-1b: the AI pre-review comes from its own file; the doctor's columns are never lost."""

    def _rows(self, folder):
        with open(Path(folder) / "engine_matrix.csv", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    def _write(self, path, columns, rows):
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)

    def test_prereview_is_merged_and_doctor_verdicts_are_carried_over(self):
        with tempfile.TemporaryDirectory() as folder:
            _export(folder)
            rows = self._rows(folder)
            first, second = rows[0], rows[1]
            self.assertEqual(len(first["signature"]), 12)
            self._write(Path(folder) / PREREVIEW_FILE, PREREVIEW_COLUMNS,
                        [{"signature": first["signature"], "id_at_review": first["id"], "ai_prereview": "CHECK", "ai_prereview_reason": "why"}])
            second["doctors_verdict"], second["doctors_notes"] = "OK", "fine"
            gone = dict(second, signature="000000000000", doctors_verdict="unsafe")
            self._write(Path(folder) / "engine_matrix.csv", COLUMNS, rows + [gone])
            message = _export(folder)
            again = {row["signature"]: row for row in self._rows(folder)}
            self.assertEqual(again[first["signature"]]["ai_prereview"], "CHECK")
            self.assertEqual(again[first["signature"]]["ai_prereview_reason"], "why")
            self.assertEqual((again[second["signature"]]["doctors_verdict"], again[second["signature"]]["doctors_notes"]), ("OK", "fine"))
            self.assertIn("carried over: 1, no longer produced: 1", message)
            orphaned = list(csv.DictReader(open(Path(folder) / "engine_matrix_orphaned_verdicts.csv", encoding="utf-8")))
            self.assertEqual([row["doctors_verdict"] for row in orphaned], ["unsafe"])

    def test_old_export_without_signature_still_carries_verdicts(self):
        with tempfile.TemporaryDirectory() as folder:
            _export(folder)
            rows = self._rows(folder)
            rows[0]["doctors_verdict"] = "change"
            old_columns = [column for column in COLUMNS if column not in ("signature", "ai_prereview", "ai_prereview_reason")]
            self._write(Path(folder) / "engine_matrix.csv", old_columns, [{c: row[c] for c in old_columns} for row in rows])
            _export(folder)
            self.assertEqual(self._rows(folder)[0]["doctors_verdict"], "change")
