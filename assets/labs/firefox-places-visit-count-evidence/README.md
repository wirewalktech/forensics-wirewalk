# Firefox Places visit-count reconciliation — closed teaching lab

Version 1.0, January 1, 2027. Original synthetic fixture code and known answers for Wirewalk Forensics Editorial. No Firefox code, real user history, URLs, files, accounts or browser profiles are included. No network requests, package installation, filesystem scan, input file or external arguments are used. The schema and values are invented; it is not a native Firefox artifact, parser or a measurement of Firefox behavior.

Run with Python 3, including its standard-library SQLite module:

```console
python3 lab.py
```

It constructs a tiny in-memory database with five invented place labels, nine visit rows, and a bookmark association. After insertion, the connection is set to query-only. Read-only grouped and relationship queries distinguish modeled count-eligible transitions, excluded transitions, unsupported kinds, missing joins, timestamp ties and summary mismatches. The process closes the only database connection automatically; no database file is created. It rejects all command-line arguments. No source material is read. Do not adapt this lab to an actual profile or original evidence. An authorized evidence examination requires separate approval and version-specific validation.

Tested January 1, 2027 with Python 3.12.16 / SQLite 3.55.0; eleven known-answer checks passed in two executions with identical stdout. The separate prohibited-argument invocation was rejected. The output record is [observations.txt](observations.txt). Different Python/SQLite versions will change the version line and may require revalidation.

The teaching inclusion/exclusion sets are based on the December 28, 2026 source snapshot of Mozilla's Places visit-count trigger and documented transition types from the December 31, 2026 IDL snapshot. Unknown/null types deliberately fail qualification; no attempt is made to emulate the full native trigger, migration, retention, synchronization, pruning, integrity constraints or Firefox ranking logic. See article for sources, scope and interpretation. Verify bundle checksums using `sha256sum -c SHA256SUMS` in this directory where supported. No performance results.
