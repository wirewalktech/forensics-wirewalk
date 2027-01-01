#!/usr/bin/env python3
"""Closed, in-memory SQLite known-answer classroom exercise. No file input."""
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE observations(id TEXT PRIMARY KEY, source TEXT NOT NULL);
CREATE TABLE labels(label_id INTEGER PRIMARY KEY, obs_id TEXT, label TEXT);
INSERT INTO observations VALUES ('O1','source-A'),('O2','source-A'),
 ('O3','source-B'),('O4','source-B');
INSERT INTO labels VALUES (1,'O1','review'), (2,'O1','review'),
 (3,'O1','context'), (4,'O2',NULL), (5,'O3','review'),
 (6,'O9','review'), (7,NULL,'review');
""")
cases = [
 ("source rows", "SELECT count(*) FROM observations", [(4,)]),
 ("label rows", "SELECT count(*) FROM labels", [(7,)]),
 ("joined row count", "SELECT count(*) FROM observations o JOIN labels l ON l.obs_id=o.id", [(5,)]),
 ("distinct matched observations", "SELECT count(DISTINCT o.id) FROM observations o JOIN labels l ON l.obs_id=o.id", [(3,)]),
 ("left joined row count", "SELECT count(*) FROM observations o LEFT JOIN labels l ON l.obs_id=o.id", [(6,)]),
 ("left matched label rows", "SELECT count(l.label_id) FROM observations o LEFT JOIN labels l ON l.obs_id=o.id", [(5,)]),
 ("left nonnull label text", "SELECT count(l.label) FROM observations o LEFT JOIN labels l ON l.obs_id=o.id", [(4,)]),
 ("left join per observation", "SELECT o.id,count(*),count(l.label_id),count(l.label) FROM observations o LEFT JOIN labels l ON l.obs_id=o.id GROUP BY o.id ORDER BY o.id", [('O1',3,3,3),('O2',1,1,0),('O3',1,1,1),('O4',1,0,0)]),
 ("where review", "SELECT o.id FROM observations o LEFT JOIN labels l ON l.obs_id=o.id WHERE l.label='review' ORDER BY o.id,l.label_id", [('O1',),('O1',),('O3',)]),
 ("on review", "SELECT o.id,l.label_id FROM observations o LEFT JOIN labels l ON l.obs_id=o.id AND l.label='review' ORDER BY o.id,l.label_id", [('O1',1),('O1',2),('O2',None),('O3',5),('O4',None)]),
 ("exists review", "SELECT o.id FROM observations o WHERE EXISTS (SELECT 1 FROM labels l WHERE l.obs_id=o.id AND l.label='review') ORDER BY o.id", [('O1',),('O3',)]),
 ("orphan rows", "SELECT l.label_id FROM labels l LEFT JOIN observations o ON o.id=l.obs_id WHERE o.id IS NULL ORDER BY l.label_id", [(6,),(7,)]),
]
print("SQLite " + sqlite3.sqlite_version)
for name, query, expected in cases:
    actual=db.execute(query).fetchall()
    if actual != expected:
        raise AssertionError((name, actual, expected))
    print(f"{name}: {actual!r}")
print(f"PASS {len(cases)}/{len(cases)} known-answer assertions")
db.close()
