"""Create an inert FTS5 fixture in memory; never accepts evidence paths."""
import sqlite3
import sys

def run():
    assert len(sys.argv) == 1, "No external input supported"
    db = sqlite3.connect(":memory:")
    n = 0
    def check(label, actual, expected):
        nonlocal n
        if actual != expected:
            raise AssertionError((label, actual, expected))
        n += 1
        print(f"{label}: {actual!r}")

    def rows(sql, params=()):
        return db.execute(sql, params).fetchall()

    def hit(word):
        return rows("SELECT rowid, note FROM finder WHERE finder MATCH ? ORDER BY rowid", (word,))

    def integrity(compare):
        try:
            db.execute("INSERT INTO finder(finder, rank) VALUES('integrity-check', ?)", (compare,))
            return "accepted"
        except sqlite3.DatabaseError as exc:
            return getattr(exc, "sqlite_errorname", type(exc).__name__)

    print(f"Python {sys.version.split()[0]}; SQLite {sqlite3.sqlite_version}")
    db.executescript("""
      CREATE TABLE records(id INTEGER PRIMARY KEY, note TEXT NOT NULL);
      INSERT INTO records VALUES(10,'violet folder'), (20,'amber booklet');
      CREATE VIRTUAL TABLE finder USING fts5(note, content='records', content_rowid='id');
    """)
    check("base rows", rows("SELECT id,note FROM records ORDER BY id"),
          [(10, 'violet folder'), (20, 'amber booklet')])
    check("unqualified virtual scan", rows("SELECT rowid,note FROM finder ORDER BY rowid"),
          [(10, 'violet folder'), (20, 'amber booklet')])
    check("empty index query", hit("violet"), [])
    check("index-only integrity", integrity(0), "accepted")
    check("content-aware integrity", integrity(1), "SQLITE_CORRUPT_VTAB")

    # Classroom database only. Seed one legitimate token occurrence manually.
    db.execute("INSERT INTO finder(rowid,note) VALUES(10,'violet folder')")
    check("seeded index hit", hit("violet"), [(10, 'violet folder')])
    check("unindexed existing row", hit("amber"), [])

    # Simulate a source update that is not reflected in the external index.
    db.execute("UPDATE records SET note='indigo folder' WHERE id=10")
    check("old token retrieves current text", hit("violet"), [(10, 'indigo folder')])
    check("new source token unindexed", hit("indigo"), [])
    check("current source", rows("SELECT note FROM records WHERE id=10"), [('indigo folder',)])
    check("index-only after drift", integrity(0), "accepted")
    check("content-aware after drift", integrity(1), "SQLITE_CORRUPT_VTAB")

    # Add a classroom index entry with no corresponding source row.
    db.execute("INSERT INTO finder(rowid,note) VALUES(99,'silver postcard')")
    check("orphan rowid-only index hit", rows("SELECT rowid FROM finder WHERE finder MATCH ?", ("silver",)), [(99,)])
    try:
        projected = hit("silver")
    except sqlite3.DatabaseError as exc:
        projected = ("error", getattr(exc, "sqlite_errorname", type(exc).__name__), str(exc))
    check("orphan requested content", projected,
          ("error", "SQLITE_CORRUPT_VTAB", "fts5: missing row 99 from content table 'main'.'records'"))
    check("orphan content lookup", rows("SELECT id FROM records WHERE id=99"), [])

    # Synchronization performed ONLY on the disposable fixture, never an evidence copy.
    db.execute("INSERT INTO finder(finder) VALUES('rebuild')")
    check("rebuild current token", hit("indigo"), [(10, 'indigo folder')])
    check("rebuild other source row", hit("amber"), [(20, 'amber booklet')])
    check("rebuild old token", hit("violet"), [])
    check("rebuild orphan token", hit("silver"), [])
    check("content-aware after rebuild", integrity(1), "accepted")
    db.close()
    print(f"PASS {n} explicit native SQLite checks")

if __name__ == "__main__":
    run()
