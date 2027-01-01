"""Exercise the public reader through fresh command-line processes and local files."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "passage_reader.py"
EXAMPLE = ROOT / "examples" / "reading-room.json"
FIRST_ID = "reading-room:1"
SECOND_ID = "reading-room:2"


class ReaderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.source = self.work / "edition.json"
        self.edition = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.save_edition()

    def save_edition(self):
        self.source.write_text(json.dumps(self.edition), encoding="utf-8")

    def cli(self, *args, note=None, edition=None, ok=True):
        source = self.source if edition is None else edition
        cmd = [sys.executable, "-I", "-B", str(READER), "--edition", str(source), *args]
        result = subprocess.run(cmd, cwd=self.work, input=note or "", capture_output=True,
                                text=True, encoding="utf-8", timeout=10)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")
        return result

    def test_list_and_reopen_by_stable_id_from_another_directory(self):
        before = self.source.read_bytes()
        listed = self.cli("list").stdout.splitlines()
        self.assertEqual([row.split("\t")[0] for row in listed], [FIRST_ID, SECOND_ID])
        self.assertIn(self.edition["passages"][0]["source_wording"], self.cli("show", FIRST_ID).stdout)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(list(self.work.iterdir()), [self.source])

    def test_public_fields_survive_export_and_reopen(self):
        edition = self.edition["edition"]
        edition.update(translator="Example translator", supersedes="reading-room-example@0")
        passage = self.edition["passages"][0]
        passage.update(translation="Original synthetic paraphrase.",
                       devotional_interpretation="Example reflection for a label test.")
        self.save_edition()
        out = self.work / "portable.json"
        self.cli("export", FIRST_ID, "--output", str(out))
        exported = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(exported, {"schema_version": 1, "edition": edition, "passages": [passage]})
        original_view = self.cli("show", FIRST_ID).stdout
        self.assertEqual(self.cli("show", FIRST_ID, edition=out).stdout, original_view)
        for label in ("Source wording:", "Translation:", "Editorial note:", "Devotional interpretation:"):
            self.assertIn(label, original_view)
        self.cli("show", SECOND_ID, edition=out, ok=False)

    def test_export_ignores_private_and_unselected_data(self):
        private = "Only the local reader should see this."
        self.edition["local"] = {"note": private}
        self.edition["edition"]["internal_source_path"] = private
        self.edition["passages"][0]["private_notes"] = [private]
        self.save_edition()
        self.cli("note", FIRST_ID, "--notes", "notes.sqlite", note=private)
        self.assertIn(private, self.cli("show", FIRST_ID, "--notes", "notes.sqlite").stdout)
        result = self.cli("export", FIRST_ID).stdout
        self.assertNotIn(private, result)
        self.assertNotIn(SECOND_ID, result)
        self.assertNotIn(private, self.cli("show", FIRST_ID).stdout)
        self.cli("export", FIRST_ID, "--notes", "notes.sqlite", ok=False)

    def test_notes_are_scoped_to_edition_revision_and_passage(self):
        opts = ("--notes", "notes.sqlite")
        self.cli("note", FIRST_ID, *opts, note="First draft")
        self.cli("note", FIRST_ID, *opts, note="Replacement note")
        own = self.cli("show", FIRST_ID, *opts).stdout
        self.assertIn("Private note: Replacement note", own)
        self.assertNotIn("First draft", own)
        self.assertNotIn("Private note:", self.cli("show", SECOND_ID, *opts).stdout)
        self.edition["edition"]["revision"] = "2"
        self.save_edition()
        self.assertNotIn("Private note:", self.cli("show", FIRST_ID, *opts).stdout)
        self.edition["edition"].update(id="another-edition", revision="1")
        self.save_edition()
        self.assertNotIn("Private note:", self.cli("show", FIRST_ID, *opts).stdout)

    def test_read_missing_notes_and_empty_write_create_nothing(self):
        self.assertNotIn("Private note:", self.cli("show", FIRST_ID, "--notes", "missing.db").stdout)
        self.cli("note", FIRST_ID, "--notes", "missing.db", note="  \n", ok=False)
        self.assertFalse((self.work / "missing.db").exists())

    @unittest.skipUnless(os.name == "posix", "POSIX file mode check")
    def test_new_notes_private_and_exposed_existing_notes_held(self):
        path = self.work / "notes.sqlite"
        self.cli("note", FIRST_ID, "--notes", str(path), note="local")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        path.chmod(0o640)
        before = path.read_bytes()
        held = self.cli("note", FIRST_ID, "--notes", str(path), note="updated", ok=False)
        self.assertIn("600", held.stderr)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)
        self.assertEqual(path.read_bytes(), before)
        path.chmod(0o600)
        self.cli("note", FIRST_ID, "--notes", str(path), note="updated")

    def test_refuse_unrelated_notes_database(self):
        target = self.work / "other.sqlite"
        with sqlite3.connect(target) as db:
            db.execute("CREATE TABLE old (id INTEGER)")
        if os.name == "posix":
            target.chmod(0o600)
        before = target.read_bytes()
        failed = self.cli("note", FIRST_ID, "--notes", str(target), note="keep out", ok=False)
        self.assertIn("not a passage reader notes database", failed.stderr)
        self.assertEqual(target.read_bytes(), before)
        self.cli("show", FIRST_ID, "--notes", str(target), ok=False)

    def test_refuse_empty_files_and_empty_foreign_database(self):
        for name in ("empty", "foreign.sqlite"):
            path = self.work / name
            if name == "empty":
                path.touch(mode=0o600)
            else:
                with sqlite3.connect(path) as db:
                    db.execute("VACUUM")
            path.chmod(0o600)
            before = path.read_bytes()
            self.cli("note", FIRST_ID, "--notes", str(path), note="leave it alone", ok=False)
            self.assertEqual(path.read_bytes(), before)

    def test_simultaneous_first_notes_keep_both_passages(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [
                pool.submit(self.cli, "note", pid, "--notes", "first.db", note=pid)
                for pid in (FIRST_ID, SECOND_ID)
            ]
            for job in jobs:
                job.result()
        for pid in (FIRST_ID, SECOND_ID):
            self.assertIn(f"Private note: {pid}", self.cli("show", pid, "--notes", "first.db").stdout)

    def test_export_needs_permission_on_both_records(self):
        for item in (self.edition["edition"], self.edition["passages"][0]):
            for state in ("unknown", "restricted", None):
                with self.subTest(item=item["id"], state=state):
                    if state is None:
                        item.pop("redistribution")
                    else:
                        item["redistribution"] = state
                    self.save_edition()
                    self.cli("show", FIRST_ID)
                    self.cli("export", FIRST_ID, "--output", "held.json", ok=False)
                    self.assertFalse((self.work / "held.json").exists())
            item["redistribution"] = "permitted"

    def test_existing_export_destination_is_preserved(self):
        out = self.work / "existing.json"
        out.write_bytes(b"existing output")
        self.cli("export", FIRST_ID, "--output", str(out), ok=False)
        self.assertEqual(out.read_bytes(), b"existing output")
        original = self.source.read_bytes()
        self.cli("export", FIRST_ID, "--output", str(self.source), ok=False)
        self.assertEqual(self.source.read_bytes(), original)

    def test_reject_invalid_or_ambiguous_editions(self):
        invalid = [
            "bad json",
            '{"schema_version":1,"schema_version":1}',
            json.dumps(dict(self.edition, schema_version=True)),
            json.dumps(dict(self.edition, passages=self.edition["passages"] * 2)),
            json.dumps(dict(self.edition, edition=dict(self.edition["edition"], rights=None))),
            json.dumps(dict(self.edition, edition=dict(self.edition["edition"], redistribution=True))),
        ]
        for text in invalid:
            with self.subTest(text=text[:50]):
                self.source.write_text(text, encoding="utf-8")
                self.cli("list", ok=False)


if __name__ == "__main__":
    unittest.main()
