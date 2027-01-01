#!/usr/bin/env python3
"""Generate and examine only a new temporary classroom database; no external paths."""
import sqlite3
import tempfile
from pathlib import Path

checks = 0


def check(label, got, expected):
    global checks
    assert got == expected, (label,got,expected)
    print(f"{label}: {got}")
    checks += 1


def rows(db):
    return db.execute("SELECT id, value FROM specimen ORDER BY id").fetchall()


def main():
    print(f"SQLite runtime: {sqlite3.sqlite_version}")
    with tempfile.TemporaryDirectory(prefix="sqlite-backup-classroom-") as d:
        srcpath = Path(d) / "source.db"
        dstpath = Path(d) / "copy.db"
        writer = sqlite3.connect(srcpath)
        reader = sqlite3.connect(srcpath)
        target = sqlite3.connect(dstpath)
        try:
            check("journal mode", writer.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
            writer.execute("PRAGMA wal_autocheckpoint=0")
            writer.execute("CREATE TABLE specimen(id INTEGER PRIMARY KEY, value TEXT)")
            writer.execute("INSERT INTO specimen VALUES (1,'committed')")
            writer.commit()
            check("synthetic WAL exists", (Path(d)/"source.db-wal").is_file(), True)
            reader.execute("ATTACH DATABASE ':memory:' AS supplementary")
            reader.execute("CREATE TABLE supplementary.other(value TEXT)")
            reader.execute("INSERT INTO supplementary.other VALUES ('not in main')")
            reader.commit()
            writer.execute("BEGIN")
            writer.execute("INSERT INTO specimen VALUES (2,'uncommitted')")
            check("writer view before commit",rows(writer),[(1,"committed"),(2,"uncommitted")])
            check("separate reader view",rows(reader),[(1,"committed")])
            reader.backup(target, name="main")
            check("backup logical rows",rows(target),[(1,"committed")])
            check("backup quick check",target.execute("PRAGMA quick_check").fetchone()[0],"ok")
            check("source supplementary exists",reader.execute("SELECT value FROM supplementary.other").fetchall(),[("not in main",)])
            check("target tables",target.execute("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name").fetchall(),[("specimen",)])
            writer.commit()
            check("source after commit",rows(reader),[(1,"committed"),(2,"uncommitted")])
            check("older backup unchanged",rows(target),[(1,"committed")])
        finally:
            target.close()
            reader.close()
            writer.close()
        check("closed backup remains present",dstpath.is_file(),True)
        with sqlite3.connect(dstpath.as_uri()+"?mode=ro", uri=True) as verify:
            check("reopened copy rows",rows(verify),[(1,"committed")])
            check("reopened copy integrity",verify.execute("PRAGMA integrity_check").fetchall(),[("ok",)])
        verify.close()
    print(f"PASS {checks} native SQLite checks")


if __name__ == "__main__":
    main()
