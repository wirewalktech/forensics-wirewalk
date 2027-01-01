# Offline pg_stat_statements snapshot-pair review

Use CPython 3.12 in a disposable folder containing the four files:

    python3 review_snapshots.py > replay.txt
    cmp observed-run.txt replay.txt

The script reads only adjacent cases.json. It does not connect to PostgreSQL,
execute SQL, change a database, or query any network. No credentials are
needed. Delete the replay or disposable folder to roll back. Two runs under
CPython 3.12.16, Linux x86_64 (kernel 6.18.64), returned byte-identical output.

Each fictional case supplies two preinterpreted rows (or a missing row),
a known-answer result, and a flag qualifying snapshot order. Instance and
query-ID provider, major version, database OID, role OID, query ID, top-level
flag, known configuration epoch, global reset marker, entry start marker
and global deallocation count are part of the grouping/continuity evidence.
Calls and rows are arbitrary invented integers. Times are opaque classroom
markers, not native PostgreSQL timestamps. A change in global deallocation
count causes conservative review even though it may be unrelated to the row.
Other cases cover configuration/epoch changes, different scope, missing
values, negative/decreasing counts, and uncertain collection order.

An accepted aggregate difference describes only a mathematical difference
between two qualified fictional aggregate values. It is not a statement
history, result-row inventory, proof of committed effects, timing
measurement or evidence of a particular human's action. The code is not a
production collector, CSV parser, query-ID calculator, validation of the
PostgreSQL extension, or proof of continuity in a real deployment.

Before execution compare the supplied SHA-256 digests against the downloaded
README, script, cases and recorded transcript (the manifest itself is not
listed). Byte correspondence is not provenance, authenticity or test success.
