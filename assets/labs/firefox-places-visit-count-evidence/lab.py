#!/usr/bin/env python3
"""Closed synthetic Firefox Places visit-count lesson; no real profiles or files."""
import datetime as dt
import sqlite3
import sys

if len(sys.argv) != 1:
    raise SystemExit("This closed lab accepts no arguments.")
BASE = 1767225600000000  # 2026-01-01T00:00:00Z
EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)

def utc(raw):
    return (EPOCH + dt.timedelta(microseconds=raw)).isoformat(timespec="microseconds")

def require(name, actual, expected):
    if actual != expected:
        raise RuntimeError(f"FAIL {name}: {actual!r} != {expected!r}")
    print(f"PASS {name}: {actual!r}")

def main():
    db = sqlite3.connect(":memory:")
    try:
        # Invented, intentionally incomplete model; not native Firefox DDL.
        db.executescript("""
            CREATE TABLE teaching_place(
                id INTEGER PRIMARY KEY, label TEXT, stored_count INTEGER,
                stored_last INTEGER
            );
            CREATE TABLE teaching_visit(
                id INTEGER PRIMARY KEY, place_id INTEGER,
                prior INTEGER, raw_us INTEGER, kind INTEGER
            );
            CREATE TABLE teaching_bookmark(place_id INTEGER);
        """)
        db.executemany("INSERT INTO teaching_place VALUES(?,?,?,?)", [
            (1, "A", 2, BASE+4),
            (2, "B", 0, BASE+5),
            (3, "C", 0, None),
            (4, "D", 1, BASE+6),
            (5, "E", 1, BASE+7),
        ])
        db.executemany("INSERT INTO teaching_visit VALUES(?,?,?,?,?)", [
            (11, 1, 0, BASE+1, 2),
            (12, 1, 11, BASE+2, 1),
            (13, 1, 12, BASE+3, 9),
            (14, 1, 13, BASE+4, 7),
            (21, 2, 999, BASE+5, 9),
            (41, 4, 0, BASE+6, 1),
            (42, 4, 41, BASE+6, 3),
            (51, 5, 0, BASE+7, 77),
            (91, 99, 0, BASE+8, 1),
        ])
        db.execute("INSERT INTO teaching_bookmark VALUES(3)")
        # Force read-only queries for the rest of the lesson.
        db.execute("PRAGMA query_only=ON")
        by_place = db.execute("""
            WITH agg AS (
                SELECT place_id,
                    COUNT(*) AS retained,
                    SUM(CASE WHEN kind IN (1,2,3,5,6) THEN 1 ELSE 0 END) AS counted,
                    SUM(CASE WHEN kind IN (0,4,7,8,9) THEN 1 ELSE 0 END) AS excluded,
                    SUM(CASE WHEN kind IS NULL
                             OR kind NOT IN (0,1,2,3,4,5,6,7,8,9)
                             THEN 1 ELSE 0 END) AS unknown,
                    MAX(raw_us) AS latest
                FROM teaching_visit GROUP BY place_id
            )
            SELECT p.label,p.stored_count,COALESCE(a.retained,0),
                   COALESCE(a.counted,0),COALESCE(a.excluded,0),
                   COALESCE(a.unknown,0),a.latest,
                   CASE
                       WHEN COALESCE(a.unknown,0)>0 THEN 'unqualified'
                       WHEN COALESCE(a.counted,0)=p.stored_count THEN 'consistent'
                       ELSE 'mismatch'
                   END
            FROM teaching_place p LEFT JOIN agg a ON p.id=a.place_id
            ORDER BY p.id
        """).fetchall()
        rows = {row[0]: row[1:] for row in by_place}
        print(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}; SQLite {sqlite3.sqlite_version}")
        print("label stored retained counted excluded unknown latestUTC_us status")
        for row in by_place:
            print(*row)
        require("all visit rows", db.execute("SELECT COUNT(*) FROM teaching_visit").fetchone()[0], 9)
        require("A count exclusion", rows["A"], (2,4,2,2,0,BASE+4,"consistent"))
        require("B zero counted, reload retained", rows["B"], (0,1,0,1,0,BASE+5,"consistent"))
        require("C bookmark only", (rows["C"],db.execute("SELECT COUNT(*) FROM teaching_bookmark WHERE place_id=3").fetchone()[0]), ((0,0,0,0,0,None,"consistent"),1))
        require("D mismatch", rows["D"], (1,2,2,0,0,BASE+6,"mismatch"))
        require("E unknown transition", rows["E"], (1,1,0,0,1,BASE+7,"unqualified"))
        require("unmatched visit", db.execute("""
            SELECT v.id,v.place_id FROM teaching_visit v
            LEFT JOIN teaching_place p ON v.place_id=p.id
            WHERE p.id IS NULL ORDER BY v.id
        """).fetchall(), [(91,99)])
        require("dangling predecessor", db.execute("""
            SELECT v.id,v.prior FROM teaching_visit v
            LEFT JOIN teaching_visit p ON p.id=v.prior
            WHERE v.prior<>0 AND p.id IS NULL ORDER BY v.id
        """).fetchall(), [(21,999)])
        require("equal timestamp, two records", db.execute("""
            SELECT COUNT(DISTINCT id) FROM teaching_visit WHERE raw_us=?
        """, (BASE+6,)).fetchone()[0], 2)
        require("integer microsecond UTC conversion", (utc(BASE+2),utc(BASE+3)), ("2026-01-01T00:00:00.000002+00:00","2026-01-01T00:00:00.000003+00:00"))
        require("max across retained kinds vs counted kinds", db.execute("""
            SELECT p.stored_last, MAX(v.raw_us),
                   MAX(CASE WHEN v.kind IN (1,2,3,5,6) THEN v.raw_us END)
            FROM teaching_place p JOIN teaching_visit v ON p.id=v.place_id
            WHERE p.id=1 GROUP BY p.id
        """).fetchone(), (BASE+4,BASE+4,BASE+2))
        print("11 closed checks passed; no Firefox instance or profile exercised.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
