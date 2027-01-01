---
title: 'SQLite rollback journal evidence: distinguish retained bytes, transactions
  and recovery'
seo_title: 'SQLite Forensics: Rollback Journal State and Recovery'
description: Use a repeatable SQLite exercise to compare DELETE, TRUNCATE and PERSIST
  journal modes, preserve sidecar identity and avoid treating retained pages as committed
  history.
slug: sqlite-rollback-journal-state-evidence
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Database evidence
- Evidence quality
- Data recovery
- Data formats
tools:
- SQLite
- Python
platforms:
- Cross-platform
artifact_types:
- Rollback journal
- Database file
- Transaction state
filesystems: []
methods:
- Known-answer validation
- Sidecar correlation
- Evidence preservation
level: Intermediate
use_cases:
- Database evidence
- Examiner training
- Independent review
version_scope: SQLite 3 rollback-journal format and locking documentation; native
  SQLite 3.55.0 via Python sqlite3, local filesystem.
execution_status: 15 native SQLite teaching assertions passed in two independent process
  invocations with identical text output; no hot journal, crash, power-loss, attached
  database or real application tested.
prerequisites:
- Evidence preservation fundamentals
- Basic SQL
- Disposable local teaching environment
related:
- sqlite-wal-evidence-scope
- sha256-file-manifest-verification
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
date: '2027-01-01T12:16:42-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T12:16:42-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/sqlite-rollback-journal-state-evidence/
doc_id: WW-F-A-0150
content_sha256: 8764b91384fd2f8148d4b46024e80a44943e37f165cd06706a873f2c0f5bc87c
---
A file called `ledger.db-journal` is not automatically an audit trail, nor does it prove that an application crashed. The rollback-journal mechanism is designed to restore the initial database state during a transaction. It is quite different from the [write-ahead log](/writing/sqlite-wal-evidence-scope/), which stores page changes before checkpointing. A forensic question about what was committed, what was visible to a connection, or what data was formerly present must state which representation the examiner actually acquired.

This reference addresses authorized examination of already preserved SQLite artifacts and a closed training exercise. It deliberately does not induce a crash, recover deleted data, examine a user's application database, or tell an examiner to open an original evidence copy. The most valuable evidence may be the relationship between a database, its sidecar and an acquisition boundary, rather than a string found in one file.

## Interpret the rollback representation

SQLite's [database file format, section 3](https://sqlite.org/fileformat.html#the_rollback_journal) describes a rollback journal as storing earlier versions of information-bearing pages before modification. Page content is not a chronological row-level event stream. The journal can include a database-size boundary and page records; it does not record every SQL statement, user intent or real-world transaction identifier. The database may contain many records that are unaffected by a particular transaction. Free pages and application-level deletion introduce other limitations.

| Observation | Directly supports | Does not establish |
|---|---|---|
| Main file and matching suffix | A naming relationship at the acquisition location | Coherent same-instant acquisition or correct sidecar pairing |
| Nonempty rollback journal | Bytes remain in a file with that name | A crash, pending write, or completed transaction |
| Recognizable saved page | Candidate previous page material under the format definition | A row was committed, visible to everyone or entered by a named person |
| Journal length zero | A zero-length sidecar was acquired | No previous writes, no previous journal, or a complete history |
| Database query successfully returns records | Those records are visible in the particular examined state and connection | The original file is unchanged by the open, or all historic records were recovered |

The documented `journal_mode` options have a concrete implication for interpretation. [SQLite's pragma reference](https://sqlite.org/pragma.html#pragma_journal_mode) describes DELETE as removing the rollback file at transaction conclusion; TRUNCATE as shortening it to zero at commit; and PERSIST as invalidating its header rather than removing the file. The observations in the fixture below are limited to those three modes, ordinary commit and rollback, and a single writer.

A hot journal is a **recovery state**, not a synonym for a nonempty journal. SQLite's [locking guide, sections 4 and 4.1](https://www.sqlite.org/lockingv3.html#the_rollback_journal) specifies checks including a file larger than 512 bytes, valid nonzero header, lock state and super-journal relationship where applicable. Lock state cannot ordinarily be derived from a detached static copy. Even promising bytes and a valid-looking header do not reconstruct the original lock state or acquisition instant. Record those limitations, and if appropriate qualify a candidate as structurally consistent with a recovery sidecar rather than definitely hot at seizure.

## Preserve a coherent evidence set

Before using a database engine, define scope with the custodian: source volume or authorized export, namespace, application version, snapshot semantics, relevant time range, and what ancillary files are included. A routine copy during concurrent writes may capture pieces of different database states. Do not stop a live service or create a snapshot without authorization and an application-consistency plan.

For an already acquired set, assign separate specimen IDs to the main file, each sidecar, and any relevant application export or collection log. Record observed relative path, byte count, SHA-256, original source and acquisition identifiers, acquisition time with zone, and any errors. Keep original filename relationships and avoid merging files from different snapshots because their basenames match. If an attached database or super-journal may be involved, preserve the dependency relationship rather than silently interpreting each file independently. The [atomic commit description](https://www.sqlite.org/atomiccommit.html) explains why multi-database commit has a different coordination sequence.

An apparently harmless ordinary open can cause SQLite to roll a hot journal back before allowing read access. Therefore do not use the evidence master as the target of SQLite connectivity tests, database browsers, integrity checks, or journal-mode queries. Preserve the byte-level original, maintain a controlled derivative, and record all changes made by the examining process on that derivative. Opening a derivative in an incomplete or read-only setup may fail; do not remove the sidecar just to force a query to return. A failed query is a result requiring explanation, not permission to destroy an artifact.

## Native exercise: three sidecar states

Download the [closed teaching script](/assets/labs/sqlite-rollback-mode/lab.py), [recorded output](/assets/labs/sqlite-rollback-mode/observations.txt), and [SHA-256 manifest](/assets/labs/sqlite-rollback-mode/SHA256SUMS). Save the three in a new disposable folder. The script accepts no path or database parameters. It generates its own temporary databases, writes only inside its temporary directory, checks expected states, then removes the temporary directory using Python's context manager. No network or elevated access is used. Do not adapt it to real evidence without a separate reviewed methodology.

Run:

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

On platforms without sha256sum, use a trusted local hash utility to compare the same two file hashes. The `-I` option reduces influence from user Python configuration; it is not a sandbox. Read the script, record the runtime version, and run only in a disposable environment.

The script creates one table containing a single artificial value, `approved`. It begins an explicit transaction and updates the value to `draft`; the writing connection sees its own change. It observes that a nonempty sidecar exists during the transaction, rolls back, and checks the visible value and main-file digest against its baseline. A second transaction commits `released`, then checks the value, digest change and final sidecar state. The test reads journal length and the first 28 bytes only to classify observable state. That is not a parser or a validity check for the source format.

Recorded stdout, January 1, 2027:

```text
SQLite 3.55.0
DELETE: settled=absent; active=nonempty; rollback=approved+same-db-hash; commit=released+changed-db-hash
TRUNCATE: settled=empty; active=nonempty; rollback=approved+same-db-hash; commit=released+changed-db-hash
PERSIST: settled=nonempty-header-zero; active=nonempty; rollback=approved+same-db-hash; commit=released+changed-db-hash
PASS 15/15 assertions
```

A second invocation generated identical stdout and both distributed file hashes passed. These are actual native SQLite observations from a deliberately tiny local fixture, not an estimate of behavior under arbitrary VFS implementations, concurrency or crash timing. The equal main-file digest after this uncomplicated rollback is not a guarantee for all workloads. Different SQLite builds, page-cache settings, and underlying filesystems can change details; if a known-answer assertion fails, report the deviation rather than rewriting the expected outcome to make the test pass.

The decisive counterexample is PERSIST. A normal commit in this fixture left a nonempty file with a zeroed header. A superficial file-existence test would falsely call it an outstanding transaction. The `draft` value seen by the writer was later rolled back. Its transient visibility does not establish a committed application fact.

## Review and report

Separate byte observations, engine-derived observations and interpretive conclusions in the report. For each derived query retain the working-copy IDs and their before/after hashes, engine version and options, query text, result, errors and recovery/change notes. Report whether the examiner tested a complete database set, an incomplete source, or an intentionally recovered derivative; state why that choice fits the question. A reviewable finding might be: “In derivative D-02 after a documented SQLite recovery operation, the selected table contained value X; the original acquisition contained a nonempty sidecar whose recovery status at source could not be verified.” That is narrower than claiming a specific person committed a change at a given time.

For an independent check, a second examiner should start with a fresh derivative of the preserved set, use the same acquisition grouping, compare before/after bytes and query results, and separately document differences. Include contrary indications (mismatching parent snapshot identity, unresolved journal association, unavailable lock state) even if the database is readable. See [finding reproduction records](/writing/forensic-finding-reproduction-record/) for tracking agreement without erasing discordance.

This exercise does not establish recoverability of deleted records, test a power-loss boundary, validate a journal parser or establish a legal conclusion. A qualified examiner should determine whether native processing, specialist recovery or further preservation is warranted. Use appropriate legal counsel when authority, privacy or disclosure scope is disputed.
