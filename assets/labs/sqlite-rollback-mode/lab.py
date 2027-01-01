"""Closed teaching fixture. Creates only its own disposable SQLite databases."""
import pathlib
import sqlite3
import tempfile
import hashlib

def state(p):
    if not p.exists():
        return "absent"
    with p.open("rb") as f:
        head = f.read(28)
    if p.stat().st_size == 0:
        return "empty"
    if head == bytes(28):
        return "nonempty-header-zero"
    return "nonempty-other-header"

def row(c):
    return c.execute("SELECT value FROM records WHERE id=1").fetchone()[0]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run():
    print("SQLite", sqlite3.sqlite_version)
    checks = 0
    with tempfile.TemporaryDirectory(prefix="ww-sqlite-rollback-") as tmp:
        for mode, settled in [("DELETE", "absent"), ("TRUNCATE", "empty"), ("PERSIST", "nonempty-header-zero")]:
            p = pathlib.Path(tmp) / (mode.lower() + ".db")
            j = pathlib.Path(str(p) + "-journal")
            c = sqlite3.connect(p, isolation_level=None)
            try:
                assert c.execute("PRAGMA journal_mode="+mode).fetchone()[0] == mode.lower()
                checks += 1
                c.execute("CREATE TABLE records(id INTEGER PRIMARY KEY, value TEXT)")
                c.execute("INSERT INTO records VALUES (1,'approved')")
                assert state(j) == settled
                checks += 1
                baseline = digest(p)
                c.execute("BEGIN IMMEDIATE")
                c.execute("UPDATE records SET value='draft' WHERE id=1")
                assert row(c) == "draft" and j.is_file() and j.stat().st_size > 0
                checks += 1
                c.execute("ROLLBACK")
                assert row(c) == "approved" and digest(p) == baseline and state(j) == settled
                checks += 1
                c.execute("BEGIN IMMEDIATE")
                c.execute("UPDATE records SET value='released' WHERE id=1")
                c.execute("COMMIT")
                assert row(c) == "released" and digest(p) != baseline and state(j) == settled
                checks += 1
                print(f"{mode}: settled={settled}; active=nonempty; rollback=approved+same-db-hash; commit=released+changed-db-hash")
            finally:
                c.close()
    print(f"PASS {checks}/15 assertions")

if __name__ == "__main__":
    run()
