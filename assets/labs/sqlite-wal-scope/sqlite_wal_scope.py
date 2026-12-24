#!/usr/bin/env python3
"""Create and compare synthetic SQLite snapshots. No external databases accepted."""
import argparse
import hashlib
import json
import platform
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

NAME = "training.sqlite"
SUFFIXES = ("", "-wal", "-shm")
BASELINE = [(1, "queued"), (2, "retained")]
CURRENT = [(1, "reviewed"), (2, "retained"), (3, "ready")]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def inventory(directory, suffixes):
    result = {}
    for suffix in suffixes:
        path = directory / (NAME + suffix)
        data = path.read_bytes()  # Fixture-sized files only.
        result[path.name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    return result


def capture(source, destination, suffixes):
    destination.mkdir()
    for suffix in suffixes:
        name = NAME + suffix
        shutil.copyfile(source / name, destination / name)


def query(directory):
    # The engine may write sidecars in these disposable working directories.
    # Never open the raw captures with SQLite.
    uri = (directory / NAME).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        integrity = conn.execute("PRAGMA integrity_check").fetchall()
        rows = conn.execute("SELECT id, state FROM items ORDER BY id").fetchall()
    return integrity, rows


def run(root):
    root.mkdir()  # Refuse any existing destination (including an empty one).
    source = root / "fixture"
    source.mkdir()
    with closing(sqlite3.connect(source / NAME)) as conn:
        mode = conn.execute("PRAGMA journal_mode=WAL").fetchone()[0]
        require(mode == "wal", f"WAL mode unavailable: {mode}")
        require(conn.execute("PRAGMA wal_autocheckpoint=0").fetchone() == (0,),
                "Could not disable automatic checkpoint on the fixture connection")
        conn.execute("CREATE TABLE items(id INTEGER PRIMARY KEY, state TEXT NOT NULL)")
        conn.executemany("INSERT INTO items VALUES(?, ?)", BASELINE)
        conn.commit()
        checkpoint = conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        require(checkpoint == (0, 0, 0), f"Baseline checkpoint did not finish: {checkpoint}")
        baseline_main = inventory(source, ("",))
        baseline = conn.execute("SELECT id, state FROM items ORDER BY id").fetchall()
        require(baseline == BASELINE, "Unexpected baseline")

        conn.execute("UPDATE items SET state=? WHERE id=1", ("reviewed",))
        conn.execute("INSERT INTO items VALUES(?, ?)", (3, "ready"))
        conn.commit()
        current = conn.execute("SELECT id, state FROM items ORDER BY id").fetchall()
        require(current == CURRENT, "Unexpected committed source state")

        # Sole connection stays open, no transactions or other writers run
        # while copying. This is not a method for copying an active application.
        stable_before = inventory(source, SUFFIXES)
        require(stable_before[NAME] == baseline_main[NAME], "Main file changed after baseline")
        require(stable_before[NAME + "-wal"]["bytes"] > 32, "No WAL frames observed")

        raw_main = root / "raw-main-only"
        raw_full = root / "raw-bundle"
        capture(source, raw_main, ("",))
        capture(source, raw_full, SUFFIXES)
        raw_main_before = inventory(raw_main, ("",))
        raw_full_before = inventory(raw_full, SUFFIXES)
        require(stable_before == inventory(source, SUFFIXES), "Source bytes changed during copy")
        require(raw_full_before == stable_before, "Retained bundle did not match source bytes")
        require(raw_main_before[NAME] == stable_before[NAME], "Main-only capture did not match")

        # Deliberately derived, engine-generated logical snapshot.
        backup = root / "logical-backup"
        backup.mkdir()
        with closing(sqlite3.connect(backup / NAME)) as target:
            conn.backup(target)

    work_main = root / "work-main-only"
    work_full = root / "work-bundle"
    capture(raw_main, work_main, ("",))
    capture(raw_full, work_full, SUFFIXES)
    main_integrity, main_rows = query(work_main)
    bundle_integrity, bundle_rows = query(work_full)
    backup_integrity, backup_rows = query(backup)

    results = {"main_only": main_rows, "bundle": bundle_rows, "logical_backup": backup_rows}
    require(main_rows == BASELINE, "Main-only view should return only baseline")
    require(bundle_rows == CURRENT, "Bundle view did not reconstruct current scope")
    require(backup_rows == CURRENT, "Logical backup view did not match committed source")
    require(all(value == [("ok",)] for value in (main_integrity, bundle_integrity, backup_integrity)),
            "A query view failed integrity_check")
    require(inventory(raw_main, ("",)) == raw_main_before, "Retained main-only bytes changed")
    require(inventory(raw_full, SUFFIXES) == raw_full_before, "Retained bundle bytes changed")
    manifest = {
        "script_version": "1.0",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": platform.python_version(),
        "sqlite": sqlite3.sqlite_version,
        "platform": platform.system(),
        "fixture_kind": "Synthetic, new files only, sole connection during raw copy",
        "baseline_main": baseline_main,
        "source_at_capture": stable_before,
        "retained_main_only": raw_main_before,
        "retained_bundle": raw_full_before,
        "source_rows_at_capture": current,
        "query_results": results,
        "integrity_check": {"main_only": main_integrity, "bundle": bundle_integrity,
                            "logical_backup": backup_integrity},
        "retained_bytes_reverified": True,
        "source_stable_during_raw_copy": True,
    }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Python {platform.python_version()}; SQLite {sqlite3.sqlite_version}; {platform.system()}")
    print(f"WAL mode: {mode}; baseline checkpoint: {checkpoint}")
    for name, data in raw_full_before.items():
        print(f"Captured {name}: {data['bytes']} bytes")
    print("Same main file SHA-256 (baseline, source at capture, both raw copies): yes")
    print(f"Committed source rows: {current}")
    for name, rows in results.items():
        print(f"{name}: {rows}; integrity_check=ok")
    print("Source stable during copy: yes")
    print("Retained raw capture bytes reverified: yes")
    print("PASS: fixture assertions; manifest.json written")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory under an isolated local lab folder")
    args = parser.parse_args()
    if args.destination.exists() or args.destination.is_symlink():
        parser.exit(2, f"Refusing existing destination: {args.destination.name}\n")
    run(args.destination)
