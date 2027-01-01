"""Read a local edition, keep private notes, or export a single permitted passage."""

import argparse
from contextlib import closing
import errno
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile


DEFAULT_EDITION = Path(__file__).resolve().parent / "examples" / "reading-room.json"
EDITION_FIELDS = ("id", "revision", "title", "language", "editor", "tradition", "source", "rights")
TEXT_LABELS = {
    "source_wording": "Source wording",
    "translation": "Translation",
    "editorial_note": "Editorial note",
    "devotional_interpretation": "Devotional interpretation",
}
NOTES_APP_ID = 0x43424E31  # CBN1


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def public_record(record, required, optional=()):
    if not isinstance(record, dict):
        raise ValueError("expected a JSON object for each edition and passage")
    result = {}
    for key in (*required, *optional):
        if key in optional and key not in record:
            continue
        value = record.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} must contain text")
        result[key] = value
    decision = record.get("redistribution", "unknown")
    if decision not in ("permitted", "restricted", "unknown"):
        raise ValueError("redistribution must be permitted, restricted or unknown")
    result["redistribution"] = decision
    return result


def load_edition(path):
    with path.open(encoding="utf-8") as source:
        data = json.load(source, object_pairs_hook=unique_object)
    if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
            or data["schema_version"] != 1):
        raise ValueError("expected edition schema_version 1")
    edition = public_record(data.get("edition"), EDITION_FIELDS, ("translator", "supersedes"))
    records = data.get("passages")
    if not isinstance(records, list) or not records:
        raise ValueError("passages must be a nonempty list")
    index = {}
    for record in records:
        passage = public_record(record, ("id", "boundary", "source_wording"),
                                ("translation", "editorial_note", "devotional_interpretation"))
        if passage["id"] in index:
            raise ValueError(f"duplicate passage ID: {passage['id']}")
        index[passage["id"]] = passage
    return edition, index


def check_notes_database(db):
    app_id = db.execute("PRAGMA application_id").fetchone()[0]
    if app_id != NOTES_APP_ID:
        raise ValueError("this file is not a passage reader notes database")


def read_note(path, key):
    if not path.exists():
        return None
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        check_notes_database(db)
        row = db.execute(
            "SELECT note FROM notes WHERE edition = ? AND revision = ? AND passage = ?", key
        ).fetchone()
        return None if row is None else row[0]


def put_note(db, key, text):
    db.execute("""INSERT INTO notes (edition, revision, passage, note) VALUES (?, ?, ?, ?)
                  ON CONFLICT (edition, revision, passage)
                  DO UPDATE SET note = excluded.note""", (*key, text))


def publish_new_database(candidate, path):
    """Install a complete database exclusively, even if two writers start together."""
    if os.name == "nt":
        candidate.rename(path)  # Windows refuses to replace an existing path.
        return
    try:
        os.link(candidate, path)
    except OSError as exc:
        if exc.errno not in (errno.ENOTSUP, errno.EPERM, errno.ENOSYS):
            raise
        # Some removable filesystems cannot link files. Still reserve the name exclusively.
        data = candidate.read_bytes()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(fd, "wb") as output:
                if os.fstat(output.fileno()).st_mode & 0o077:
                    raise ValueError("choose a private directory that supports owner-only files")
                output.write(data)
        except (OSError, ValueError):
            path.unlink(missing_ok=True)
            raise


def save_note(path, key, text):
    if not text.strip():
        raise ValueError("provide a nonempty private note on standard input")
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            if os.name == "posix" and Path(folder).stat().st_mode & 0o077:
                raise ValueError("choose a filesystem that supports private note directories")
            candidate = Path(folder) / "notes.sqlite"
            with closing(sqlite3.connect(candidate)) as db, db:
                db.execute(f"PRAGMA application_id = {NOTES_APP_ID}")
                db.execute("""CREATE TABLE notes (
                    edition TEXT, revision TEXT, passage TEXT, note TEXT NOT NULL,
                    PRIMARY KEY (edition, revision, passage))""")
                put_note(db, key, text)
            candidate.chmod(0o600)
            if os.name == "posix" and candidate.stat().st_mode & 0o077:
                raise ValueError("choose a private directory that supports owner-only files")
            try:
                publish_new_database(candidate, path)
                return
            except FileExistsError:
                pass  # Another writer won. Validate the existing database before updating it.
    if os.name == "posix" and path.stat().st_mode & 0o077:
        raise ValueError("choose a new private notes file or set your existing reader file to mode 600")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db, db:
        check_notes_database(db)
        put_note(db, key, text)


def show(edition, passage, note):
    for field in (*EDITION_FIELDS, "translator", "supersedes", "redistribution"):
        if field in edition:
            print(f"Edition {field}: {edition[field]}")
    print(f"Passage ID: {passage['id']}\nBoundary: {passage['boundary']}")
    print(f"Passage redistribution: {passage['redistribution']}")
    for field, label in TEXT_LABELS.items():
        if field in passage:
            print(f"\n{label}: {passage[field]}")
    if note is not None:
        print(f"\nPrivate note: {note}")


def export_passage(edition, passage, output):
    if edition["redistribution"] != "permitted" or passage["redistribution"] != "permitted":
        raise ValueError("export requires explicit redistribution permission for edition and passage")
    public = {"schema_version": 1, "edition": edition, "passages": [passage]}
    # ASCII JSON safely round-trips Unicode even when stdout uses a legacy encoding.
    if output is None:
        print(json.dumps(public, ensure_ascii=True, indent=2))
        return
    data = (json.dumps(public, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    handle = output.open("xb")
    try:
        with handle:
            handle.write(data)
    except OSError:
        output.unlink(missing_ok=True)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", type=Path, default=DEFAULT_EDITION, help="local JSON edition")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list passage IDs and boundaries")
    show_cmd = commands.add_parser("show", help="display one passage with its edition metadata")
    show_cmd.add_argument("id", metavar="PASSAGE_ID")
    show_cmd.add_argument("--notes", type=Path, help="display a note from this local database")
    note_cmd = commands.add_parser("note", help="save or replace a private note from standard input")
    note_cmd.add_argument("id", metavar="PASSAGE_ID")
    note_cmd.add_argument("--notes", type=Path, required=True, help="local notes database")
    export_cmd = commands.add_parser("export", help="export one permitted passage as a portable edition")
    export_cmd.add_argument("id", metavar="PASSAGE_ID")
    export_cmd.add_argument("--output", type=Path, help="create a new UTF-8 JSON file")
    args = parser.parse_args(argv)
    try:
        edition, index = load_edition(args.edition)
        if args.command == "list":
            for passage in index.values():
                print(f"{passage['id']}\t{passage['boundary']}")
            return 0
        if args.id not in index:
            raise ValueError(f"unknown passage ID: {args.id}")
        passage = index[args.id]
        key = (edition["id"], edition["revision"], args.id)
        if args.command == "show":
            note = read_note(args.notes, key) if args.notes is not None else None
            show(edition, passage, note)
        elif args.command == "note":
            save_note(args.notes, key, sys.stdin.read().rstrip("\r\n"))
            print("Private note saved.")
        else:
            export_passage(edition, passage, args.output)
    except (ValueError, OSError, sqlite3.Error) as exc:
        print(f"Reader error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
