---
title: SQLite database and WAL evidence — why a readable copy can be incomplete
description: A reproducible SQLite lab compares a main-file-only capture, a database with its WAL and SHM sidecars, and an engine-generated backup to expose transaction coverage gaps.
slug: sqlite-wal-evidence-scope
date: '2026-12-24T10:49:46-05:00'
revised: '2026-12-24'
last_modified_at: '2026-12-24T10:49:46-05:00'
author: Wirewalk Forensics Editorial
content_type: Technical Guides
topics:
- Databases
- Evidence preservation
- Evidence quality
- Backup and recovery
tools:
- SQLite
- Python
platforms:
- Cross-platform
- Linux
level: Intermediate
prerequisites:
- Basic SQL SELECT and transaction concepts
- Python 3.12 with its sqlite3 module
- An isolated local lab folder for newly generated files
layout: article
editorial: true
issued: '2026-12-24'
version: '1.0'
format: Reproducible lab
artifact_types:
- SQLite database
- SQLite WAL
- SQLite SHM
filesystems: []
methods:
- Capture scope comparison
- Transaction-state verification
- SHA-256 manifest
use_cases:
- Database evidence preservation
- Backup scope assessment
version_scope: CPython 3.12.16 and SQLite 3.55.0 on Linux; SQLite 3.55.0 release notes and Python 3.12 documentation reviewed December 24, 2026.
execution_status: Two local runs against newly generated synthetic files passed the fixture assertions; existing-destination rejection was verified. No production or client data and no Windows/macOS execution.
permalink: /writing/sqlite-wal-evidence-scope/
doc_id: WW-F-A-0005
related:
- build-an-evidence-preservation-record
- apfs-snapshots-time-machine-evidence-limits
- normalize-timestamps-without-inventing-a-timeline
figure: /assets/publication/sqlite-wal-evidence-scope.svg
figure_alt: The main-only capture yields two baseline rows, the same main plus its contemporaneous WAL and SHM yields three current rows, and a separately generated backup also yields three.
figure_caption: Original diagram of the observed synthetic exercise. The main file bytes were identical in the two raw captures; their transaction coverage was not.
content_sha256: 0d5e03abde45d18fbf5c7759363cc43e45c3c7098223752775c3ac11eb6578a1
---

A database copy may be perfectly readable and still omit already committed transactions. With SQLite in write-ahead logging mode, the main file and its companion files can have different roles in the state the application actually sees.

This lab shows that distinction with a three-row synthetic table, two retained byte captures, and a derived logical backup. All three query views pass SQLite's structural integrity check. Only two return the committed state at our controlled capture point. No real application, endpoint, browser profile, account or production system is involved.

## 1. Separate files from application-visible state

SQLite's write-ahead logging (WAL) design can commit updated pages to a separate log before those changes reach the main database file. A *checkpoint* incorporates suitable WAL contents into the main file. A reader can therefore see committed transactions that are not yet reflected in the main file bytes. See [SQLite Write-Ahead Logging, sections 2 and 3](https://sqlite.org/wal.html).

For an ordinary WAL-mode database, the filenames commonly take this form:

| File or output | Role | What to document |
|---|---|---|
| `training.sqlite` | Main database pages | File identity, capture scope, size, digest |
| `training.sqlite-wal` | Log containing updated pages and commit information | Relationship to the main file, capture time boundary, size, digest |
| `training.sqlite-shm` | Shared-memory index supporting concurrent WAL access | Capture context, size, digest; implementation and host dependencies |
| Engine-generated backup | Separately derived database view | Backup method, source and destination, timing, version, validation |

The SHM file is not an independent transaction history. SQLite's [file format reference, section 4.6](https://sqlite.org/fileformat2.html#wal_index_format) explains that the WAL index is a transient, reconstructible structure, with host-dependent representation. We retain the SHM file in the lab as one observed companion at the known capture point, without assigning its bytes the same meaning as the database and WAL.

A WAL is likewise not a complete application activity or audit log. Frames concern database pages, and the reader must select valid committed state, not simply every byte present. Checkpointing and log reuse can limit historical coverage. The SQLite [database file format, sections 4.1 and 4.5](https://sqlite.org/fileformat2.html#the_write_ahead_log) describes these format and reader semantics.

Do not assume an extension identifies a file format, nor that every SQLite database uses WAL. A rollback-journal-mode database has a different recovery mechanism. An actual application may use other stores, multiple databases, external files or a customized SQLite build. The scope requirement comes before the parser choice.

## 2. Establish a controlled fixture

Download the [lab script](/assets/labs/sqlite-wal-scope/sqlite_wal_scope.py) and [README](/assets/labs/sqlite-wal-scope/README.md). The script accepts only a new local output directory; it never accepts an external database path. It creates a synthetic database with one table:

```sql
CREATE TABLE items(id INTEGER PRIMARY KEY, state TEXT NOT NULL);
```

It inserts two baseline rows, enables WAL mode on the fixture and commits the baseline. The script disables automatic checkpointing on its own connection for this demonstration and performs a deliberate baseline checkpoint with `PRAGMA wal_checkpoint(TRUNCATE)`. None of these configuration or checkpoint actions should be applied to original evidence.

It then updates row 1 and inserts row 3, commits the transaction and keeps its sole connection open. At this stage no other process is accessing the generated database; no writer runs during the file copying. The source query and the hash of the main file establish our known answer before any derivative view is inspected.

Two raw capture directories are created:

- `raw-main-only`: intentionally under-scoped, containing just the main file.
- `raw-bundle`: the main file and its contemporaneous WAL and SHM from the same controlled state.

The main file is copied into both. The script records source hashes before and after copying and checks the retained raw bytes against the source. In a real application, individually copying a database and companions while concurrent writes proceed does **not** establish a synchronized state. The fixture's single-connection, no-concurrent-write design is why the copy comparison is interpretable. This exercise is not an acquisition recipe for a running application.

The script then calls Python's `Connection.backup()` to create a third, derived database in a separate folder. SQLite's [Backup API documentation](https://sqlite.org/backup.html) and the [Python 3.12 sqlite3 backup reference](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.backup) describe this engine-mediated copy. Here no changes occur during that operation.

## 3. Open only disposable working copies

Make a new empty lab folder on local storage, not in any evidence or application directory. Place the downloaded script there, inspect its source and verify which interpreter and SQLite runtime it will use:

```console
python3 -c "import platform, sqlite3; print(platform.python_version(), sqlite3.sqlite_version)"
python3 sqlite_wal_scope.py run-observed
```

The observed environment on December 24, 2026, was Python 3.12.16 with runtime SQLite 3.55.0 on Linux. The runtime library version is measured separately from the Python interpreter. SQLite identifies [3.55.0 in its December 7, 2026 release history](https://sqlite.org/changes.html#version_3_55_0). Other Python distributions may link a different SQLite version.

The program copies each raw capture into its own writable working directory before opening a SQLite connection. It queries those working copies and the derived backup, never opening the retained raw captures with the engine. The query connection uses a file URI with `mode=ro` and `uri=True`. That is a database access setting rather than a forensic write blocker: depending on the database, permissions and WAL state, the engine can need companion files. The [SQLite read-only WAL documentation](https://sqlite.org/wal.html#read_only_databases) explains those conditions.

The script deliberately does not assert `immutable=1` or disable locks to force the engine to open a problematic source. SQLite's [URI parameter reference](https://sqlite.org/uri.html#recognized_query_parameters) warns that declaring a changing file immutable can produce incorrect results or corruption errors. If a working copy cannot be read, retain the exact error and review the copy scope; do not try increasingly invasive options on the master.

## 4. Compare the measured views

The controlled source confirmed the committed state before capturing the files. All three derivative views were queried using the same SQL:

```sql
SELECT id, state FROM items ORDER BY id;
PRAGMA integrity_check;
```

**Observed local execution — generated SQLite fixture:**

```text
Python 3.12.16; SQLite 3.55.0; Linux
WAL mode: wal; baseline checkpoint: (0, 0, 0)
Captured training.sqlite: 8192 bytes
Captured training.sqlite-wal: 4152 bytes
Captured training.sqlite-shm: 32768 bytes
Same main file SHA-256 (baseline, source at capture, both raw copies): yes
Committed source rows: [(1, 'reviewed'), (2, 'retained'), (3, 'ready')]
main_only: [(1, 'queued'), (2, 'retained')]; integrity_check=ok
bundle: [(1, 'reviewed'), (2, 'retained'), (3, 'ready')]; integrity_check=ok
logical_backup: [(1, 'reviewed'), (2, 'retained'), (3, 'ready')]; integrity_check=ok
Source stable during copy: yes
Retained raw capture bytes reverified: yes
PASS: fixture assertions; manifest.json written
```

There are two separate observations to understand:

| Row | Main-only working view | Bundle working view | Backup view |
|---|---|---|---|
| 1 | queued | reviewed | reviewed |
| 2 | retained | retained | retained |
| 3 | Not returned | ready | ready |
| Structural check | ok | ok | ok |

The main-only view returned both an older value and fewer rows. This did not require a damaged database, a failing tool, or an uncommitted transaction. The main-only file was a correct byte copy of the original main file; the source's missing component was the WAL.

The integrity check is particularly instructive. It tests selected internal consistency properties. It cannot know whether the examiner supplied every relevant source file or chose the right capture time. SQLite documents the scope and limits of [PRAGMA integrity_check](https://sqlite.org/pragma.html#pragma_integrity_check). In this exercise, the main-only view passed that check even though our separate known answer demonstrated that its transaction coverage was incomplete.

Raw capture hashes before and after querying matched their recorded values. This verifies consistency of the retained copies in this exercise, not the correctness of the application, the completeness of a real acquisition or the creator of any record. See the [preservation record guide](/writing/build-an-evidence-preservation-record/) for how to record those different claims.

## 5. Understand the status of the logical backup

The backup produced by the SQLite engine agreed with the captured bundle's three-row SQL view. That makes it useful as a derived database for this particular demonstration. It is not a substitute for preserving the separate source files and their relationships when the evidence question concerns the underlying artifacts.

A backup's database view, an SQL export and a byte capture answer different questions. The backup operation is not intended to reproduce the original filesystem timestamps, filename relationships, shared-memory index or separate WAL file as acquired. Even when logical rows agree, the examination scope and acquisition method still need to be recorded. A readable backup alone is not proof that a WAL never contained a distinct state.

Do not start or stop a real application's connections or initiate a checkpoint merely to obtain a convenient single file. SQLite commonly checkpoints and removes its companions when the last connection closes, though particular configurations and shutdown circumstances differ. [SQLite Write-Ahead Logging, sections 4–6](https://sqlite.org/wal.html#the_wal_file). The decision to preserve, acquire or use an approved consistent snapshot of a running system should be made with documented authorization and the responsible administrator or qualified examiner.

## 6. Verify and document a repeat

The [observed manifest](/assets/labs/sqlite-wal-scope/manifest.json) records the input script hash, tool versions, source-at-capture file lengths and SHA-256 digests, query rows, checks and raw capture re-verification. The [execution transcript](/assets/labs/sqlite-wal-scope/verification.txt) records a second successful run and the new-destination guard.

Use another unused directory name for an independent local repeat. WAL and SHM contents can vary between runs, so the published hashes identify the observed run, not a universal dataset expected to regenerate byte-for-byte. The acceptance criteria are stable relationships within a run: unchanged main bytes across the compared capture point, matching retained source hashes, two versus three rows as prescribed by the fixture, and unchanged raw capture hashes after derivative queries.

If the script stops before writing its final manifest, retain the failed output as an incomplete laboratory run. Do not silently reuse its paths. This program reads the tiny fixture files into memory for hashing; it is not tested for large, encrypted, damaged, concurrent or nonstandard databases. It does not recover old/deleted rows, analyze memory, infer chronology, or automate acquisition from any existing system. Linux results do not establish that Windows or macOS behave identically. Cleanup consists only of deleting the generated lab directories after they are no longer needed; never remove potential evidence on the basis of this guide.

A proportionate report for the observed main-only dataset could state: "The examined main-file-only derivative returned two rows. The retained source package in this controlled test included WAL data, and the independently queried bundle returned three. The main database derivative passed structural integrity checks but did not represent the committed source state at the capture point." Avoid claiming why a real companion file is absent, that an absent row never existed, or that any database entry identifies a person. Those require additional evidence.

This resource is educational, not a legal opinion or assurance of admissibility. Real evidence needs a suitable preservation method, documented permission, and qualified review when warranted. Continue with [APFS snapshots and Time Machine scope](/writing/apfs-snapshots-time-machine-evidence-limits/) for a related distinction between stored representations and source coverage.
