---
title: "PostgreSQL WAL evidence: define the recoverable range before restoring a backup"
seo_title: "PostgreSQL WAL Evidence: Backup Scope, Timelines and Recovery"
description: "A PostgreSQL 19 reference to base backups, WAL ranges, timeline history, pg_verifybackup and offline inventory checks. Learn what verification establishes and what requires an isolated restore."
date: '2026-12-26T10:41:00-05:00'
revised: '2026-12-26'
last_modified_at: '2026-12-26T10:41:00-05:00'
issued: '2026-12-26'
version: '1.0'
doc_id: WW-F-A-0019
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: postgresql-wal-recovery-evidence-scope
permalink: /writing/postgresql-wal-recovery-evidence-scope/
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Databases
- Evidence preservation
- Evidence quality
- Backup and recovery
tools:
- PostgreSQL
- pg_controldata
- pg_verifybackup
- pg_waldump
- Python
platforms:
- Linux
- Cross-platform
artifact_types:
- Physical base backup
- PostgreSQL WAL
- Backup manifest
- Timeline history
- Recovery record
filesystems: []
methods:
- Capture scope comparison
- Coverage assessment
- Known-answer comparison
- Working-copy verification
level: Intermediate
use_cases:
- Database evidence preservation
- Backup scope assessment
- Disaster recovery evidence
prerequisites:
- Basic PostgreSQL transaction, backup and storage concepts
- Documented examination authority and evidence scope
- Python 3.12 for the optional offline synthetic filename-inventory exercise
version_scope: "PostgreSQL 19.0 and version-19 manual pages reviewed December 26, 2026; verify the source major version and installed utility versions separately. Synthetic exercise executed using CPython 3.12.16 on Linux x86_64."
execution_status: "PostgreSQL commands are documentation-reviewed, not runtime-tested; PostgreSQL executables were unavailable in the local authoring environment. Two actual Python fixture runs returned identical results for six known-answer filename comparisons; no real WAL, database or recovery operation was exercised."
related:
- sqlite-wal-evidence-scope
- backup-restore-evidence-acceptance
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 881484aa32b4bb12563081fb6ebe99df2e8b39d596beb211adee1ff88dd09936
---

A PostgreSQL backup directory can have all its expected database files and still lack the write-ahead log (WAL) needed to reach the state under examination. Conversely, a large archive filled with WAL segments may not be recoverable if paired with the wrong base backup. Even apparently sequential segment names cannot establish that two fragments belong to the same database history.

Before interpreting a recovered row, determine which cluster, timeline and recovery boundary the restored state represents. This reference separates preservation, scope assessment, version-specific validation and evidence that must be obtained from a separately authorized restore test. It uses the PostgreSQL 19 manuals; the [PostgreSQL version policy](https://www.postgresql.org/support/versioning/) listed 19.0 as the current minor of major version 19 when reviewed December 26, 2026.

## 1. PostgreSQL is not a single-file SQLite database

The [SQLite WAL evidence guide](/writing/sqlite-wal-evidence-scope/) describes a compact synthetic database and its associated sidecar files. PostgreSQL's physical recovery model covers a server-managed database **cluster**, which can contain multiple databases, shared structures, tablespaces and a separate WAL volume. WAL records describe physical recovery information rather than an independent audit stream of application queries, requests or identities.

The [WAL internals](https://www.postgresql.org/docs/19/wal-internals.html) reference describes segment allocation, checkpoints and redo. An LSN (log sequence number) marks a byte position in the WAL stream. It is not a wall-clock timestamp, a count of transactions or an identifier globally unique among independent PostgreSQL systems. A checkpoint helps locate the redo starting point; it is not a retrospective guarantee of retained history.

Contrast three distinct objectives:

| Objective | Material to evaluate | What is not established by that material alone |
|---|---|---|
| Reconstruct a captured cluster state | Complete physical capture and necessary crash-recovery WAL | Historical states before the capture |
| Reconstruct a later specified state | Compatible base backup, required continuous WAL chain and correct lineage up to the target | Whether that state matches every external application's records |
| Preserve a logical export for examination | Approved logical dump, tool/version, source scope and timing | Physical page history, cluster-wide byte acquisition or a valid starting point for WAL replay |

The [physical backup documentation](https://www.postgresql.org/docs/19/backup-file.html) explains why individual relation files are not independently restorable: transaction status and cluster-wide structures are also needed. The [continuous archiving documentation](https://www.postgresql.org/docs/19/continuous-archiving.html) distinguishes logical dumps from physical recovery. Recovering a coherent cluster is also not equivalent to obtaining every configuration, system log or application record surrounding the database.

## 2. Inventory the evidence set before selecting a recovery target

The approved collection plan should identify the question and its scope before any access or copying. Acquisition from a running service is a separate governed operational procedure, not a consequence of this article. Do not interrupt a service, trigger a checkpoint, change archival settings or run a backup against production for this exercise.

For an existing authorized capture, preserve at least the following inventory and document unavailable items:

| Artifact or context | Evidence task |
|---|---|
| Source database system identifier, major version, known role (primary/standby), host and collection reference | Distinguish clusters and source context; record unknowns rather than deriving identity from filenames |
| Complete physical base backup or coordinated storage snapshot set | Record capture method, consistency boundary, start/end, source volumes, tablespace mapping, external WAL volume and dependencies |
| Original backup manifest and backup software records | Preserve unmodified manifest and backup-generation details; establish required WAL ranges, source identity and validation method |
| Required WAL archive objects | Retain names, object versions, compression or packaging, size, hash and source; identify missing, partial, corrupt or conflicting copies |
| Timeline-history files and available backup history | Establish parent history, fork position and branch needed for the examination |
| Environment and supporting records | Preserve relevant version/configuration facts, database/application/security logs, clock references, archive and restore records under the approved scope |

PostgreSQL's [base backup utility](https://www.postgresql.org/docs/19/app-pgbasebackup.html) produces physical full or incremental backups. An incremental backup has dependencies that cannot be treated as optional: the prescribed combination process is necessary before use. Preserve backup identifiers, references and ordering separately from any resulting derivative. Do not silently replace a missing base backup with a similar-looking directory or a logical dump.

Storage snapshots need an explicit consistency argument. The [file-system backup guidance](https://www.postgresql.org/docs/19/backup-file.html) addresses the difficulty of obtaining coordinated snapshots where data, WAL or tablespaces occupy different filesystems. Similar names and near-identical timestamps do not prove a shared boundary. A documented capture mismatch is a limitation, not an invitation to alter an evidence copy until the software starts.

Record byte hashes separately for retained objects, the copy used for examination and any extracted/decompressed derivative. A manifest generated by PostgreSQL describes a backup; the examiner's separate evidence inventory tracks received files, provenance, working copies and handling events. See the [evidence preservation record](/writing/build-an-evidence-preservation-record/).

## 3. Interpret WAL ranges and lineage separately from file presence

PostgreSQL version 19 describes the [backup manifest top-level object](https://www.postgresql.org/docs/19/backup-manifest-toplevel.html) and [WAL range object](https://www.postgresql.org/docs/19/backup-manifest-wal-ranges.html). A manifest produced in this version includes the database system identifier, file inventory, WAL-range entries and a manifest checksum. The file inventory does not enumerate required WAL payloads as ordinary backup files; examine the distinct WAL-range list.

Each range specifies a timeline, replay starting LSN and earliest ending LSN sufficient to use the backup on that timeline. Multiple ranges are possible in the documented format. Those fields describe the backup's recovery requirement, **not** the entire retained or desired investigative history. A later recovery target usually requires additional continuous WAL; the manifest does not guarantee that extension is available.

The [LSN type reference](https://www.postgresql.org/docs/19/datatype-pg-lsn.html) explains the two-part hexadecimal representation. PostgreSQL normally uses 16 MiB WAL segments, but segment size may differ by cluster. Do not assume a filename maps to the same byte interval on every installation.

Timeline identity matters independently of numeric location. In section 25.3.6 of the [continuous archiving manual](https://www.postgresql.org/docs/19/continuous-archiving.html), PostgreSQL describes the leading eight hexadecimal digits of segment names as the timeline identifier and history files that record where a branch diverged. A higher timeline number is not proof that it is the intended investigative branch. Two files with different timeline prefixes and otherwise identical names cannot be assumed interchangeable. The intended timeline and range must be established from compatible backup and history evidence, not from whichever archive looks newest.

A genuine review should record both the minimum verified backup coverage and the separately requested target. Do not interpolate across a gap. A timestamp or named restore point needs clock and source context; an LSN is not itself a time. If the question requires a time when the selected base backup was still being created, section 25.3.5 of the same official manual explains why an earlier base backup may be required.

## 4. Reproduce a small filename-inventory exercise

The [offline Python script](/assets/labs/postgresql-wal-scope/wal_inventory.py) and [README](/assets/labs/postgresql-wal-scope/README.md) demonstrate only logical-name comparison. They accept no files or arguments, read no PostgreSQL records and make no network request. There are no databases or actual WAL payloads in the exercise.

The instructor-defined model assumes one cluster, 16 MiB segments, uncompressed logical names and a known branch at a segment boundary. An approved target inventory in the model requires three consecutive segment labels on timeline 1, followed by two on timeline 2 and the timeline-2 history label:

| Required label | Model role |
|---|---|
| `000000010000000000000021` | Parent segment |
| `000000010000000000000022` | Parent segment |
| `000000010000000000000023` | Parent segment |
| `000000020000000000000024` | Child segment |
| `000000020000000000000025` | Child segment |
| `00000002.history` | Child history |

This is an instructor-provided expected-name list, not a calculation from a PostgreSQL backup manifest or a claim that these labels correspond to an actual valid recovery chain. The exercise compares exact required labels, missing entries, repeated required labels and extras. For real archives, resolve compression, retention, object/version identity and lineage before a logical-name comparison. A repeated name can refer to an identical copy or different bytes; the correct conclusion is to review the underlying objects.

Download the script into an isolated local training directory and run:

```console
python3 wal_inventory.py
```

Actual stdout on December 26, 2026, from two fresh byte-identical runs on CPython 3.12.16, Linux x86_64:

```text
Runtime: CPython 3.12.16; Linux x86_64
Synthetic model: required 5 segment labels + 1 timeline-history label
complete-label-list: label-set present; missing=-; ambiguous=-; extra=-
missing-middle: review required; missing=000000010000000000000022; ambiguous=-; extra=-
wrong-timeline: review required; missing=000000020000000000000024; ambiguous=-; extra=000000010000000000000024
missing-history: review required; missing=00000002.history; ambiguous=-; extra=-
partial-label: review required; missing=000000020000000000000025; ambiguous=-; extra=000000020000000000000025.partial
duplicate-label: review required; missing=-; ambiguous=000000020000000000000024; extra=-
PASS: 6/6 known-answer cases; no backup, WAL bytes or recoverability tested
```

The script also refused an unexpected argument with exit status 1. The [retained complete transcript](/assets/labs/postgresql-wal-scope/observed-run.txt) is available separately. All six results are comparisons of known-answer synthetic lists, not measurements of WAL parsing, database state or restore success.

In particular, the complete-name case offers no proof of correct bytes, usable transaction records, compatibility, an actual branch, or recoverability. The partial-name case reports only that the exact expected name is missing; some partial WAL may contain evidence, but must not be silently substituted or renamed in the preserved set. The original labels and payloads in a real capture remain intact. Cleanup in this lab is limited to removing the downloaded training files.

## 5. Use each PostgreSQL verification tool for the question it answers

PostgreSQL tools require the correct version. Reference commands below are drawn from version 19 manuals and **were not run** in the authoring environment; no PostgreSQL binaries were available. These are documentation-reviewed commands for authorized, isolated working copies only, never a live server or original evidence directory. Ensure explicit paths refer to staged local disposable copies that do not traverse symlinks into source volumes; keep output and temporary data in a separate controlled workspace.

Record utility versions before examination:

```console
pg_controldata --version
pg_verifybackup --version
pg_waldump --version
```

Use `pg_controldata` to examine cluster-wide control metadata from a compatible staged directory:

```console
pg_controldata -D ./working-cluster
```

The [pg_controldata manual](https://www.postgresql.org/docs/19/app-pgcontroldata.html) identifies its control, WAL and checkpoint scope. A readable control file is not a validated cluster and should not substitute for checking backup lineage and acquisition provenance.

For an appropriate plain-format physical base backup accompanied by an original manifest, with required WAL available in a separate staged directory, use:

```console
pg_verifybackup --format=plain --wal-path=./working-wal ./working-basebackup
```

The [version 19 pg_verifybackup manual](https://www.postgresql.org/docs/19/app-pgverifybackup.html) describes manifest and system-identifier checks, manifest-listed file verification, checksums as recorded in the manifest and required WAL parsing through the corresponding `pg_waldump`. It also documents exceptions and excluded files. Retain tool stdout, stderr, status, utility version and options plus the input inventory, rather than reporting an unqualified pass. Do not suppress errors or skip checksum/WAL checks to manufacture success. A successful check of a base backup does not validate extra WAL beyond the backup's required range.

For an explicitly bounded, already identified range on a chosen timeline, `pg_waldump` can parse WAL from an offline directory. The following LSNs are fictional scope placeholders for illustrative segment labels; a real command can only be populated from the established evidence range and complete inputs. They are **not** a runnable demonstration with the downloadable filename exercise, which contains no WAL files:

```console
pg_waldump --path=./working-wal --timeline=1 --start=0/21000000 --end=0/24000000 --quiet
```

The [pg_waldump reference](https://www.postgresql.org/docs/19/pgwaldump.html) warns about potentially incorrect results on running servers and limits each invocation to one timeline. Here the quiet option requests error output only rather than a dump of data-bearing records. It does not test every condition necessary for recovery. Preserve diagnostic output in controlled storage and note the exact range examined. Use plain directory copies to avoid unexpected tar extraction behavior; the version 19 reference notes temporary-file writes when parsing certain out-of-order tar contents.

Never treat a successful range parse as an audit trail of commands, human actions or successful transactions. WAL describes recovery structures; record retention and format vary, and content can include sensitive database material. Application history, statement execution, identity and external transactions require appropriate independent records. Do not repurpose an archive for user attribution or disclose its contents.

## 6. Establish a separate restore acceptance gate

A meaningful restore test requires more than starting PostgreSQL. Follow an authorized, separately reviewed test plan in an isolated disposable environment with version-matched binaries and extensions, independently staged working copies, approved tablespace mappings, no production service connections, no network or outbound application effects and sufficient local capacity. Use a disposable dedicated VM or filesystem namespace with no original or production storage mounted: the PostgreSQL 19 PITR caveats describe replay of tablespace creation using the original absolute paths. Confirm those paths cannot affect any retained or production data before testing. Recovery may write to data directories and control files, replay WAL and change state. Do not start a server directly from retained original evidence or allow an isolated copy to act as a production replica. Keep the backup immutable and rebuild the disposable environment for every distinct tested branch or target.

Predefine the acceptance requirements:

1. Base backup identity and dependency set match the examined source.
2. Required payloads and chosen lineage have been validated; limitations are recorded.
3. The requested stop boundary is achievable from this backup. The recovery plan explicitly identifies timeline, target and interpretation of the target boundary; uncontrolled continuation into a newer branch is unacceptable.
4. Restore records establish whether recovery reached the intended state, halted early or failed. A service starting successfully is not sufficient.
5. Approved read-only checks in the restored state establish the expected application invariants or known-answer training records, and document what queries and roles could actually see.
6. Retained originals and input hashes are rechecked. The restored state, logs and examiner notes are preserved as derivatives, not silently relabeled as original source records.

Use the [backup restore acceptance reference](/writing/backup-restore-evidence-acceptance/) for the broader distinction between a recoverable artifact and a tested, accepted recovery. Map clock-dependent observations using the [timestamp normalization reference](/writing/normalize-timestamps-without-inventing-a-timeline/).

### Report the narrowest defensible finding

A useful report has separate columns for the requested target, verified base backup and manifest, tested timeline/range, method/output, actual result and uncertainty. For example, the filename-only lab demonstrates a bounded inventory result, with all content and recovery questions expressly untested. In an actual examination, if the backup passed verification but a later required range was unavailable, report that additional requested interval as unverified. Do not claim the last known valid file necessarily proves the last recoverable transaction or source state.

This article is educational, not a recovery promise or legal advice. Obtain documented authority, preserve originals and coordinate with qualified database/evidence specialists and counsel when applicable.

## Primary references

PostgreSQL Global Development Group, sources reviewed December 26, 2026:

- [Versioning policy](https://www.postgresql.org/support/versioning/), version 19.0 listed as the current minor release for version 19.
- PostgreSQL 19 [WAL internals](https://www.postgresql.org/docs/19/wal-internals.html) and [LSN data type](https://www.postgresql.org/docs/19/datatype-pg-lsn.html).
- PostgreSQL 19 [filesystem backup](https://www.postgresql.org/docs/19/backup-file.html), [continuous archiving and PITR](https://www.postgresql.org/docs/19/continuous-archiving.html) and [pg_basebackup](https://www.postgresql.org/docs/19/app-pgbasebackup.html).
- PostgreSQL 19 [manifest format: top-level](https://www.postgresql.org/docs/19/backup-manifest-toplevel.html) and [WAL ranges](https://www.postgresql.org/docs/19/backup-manifest-wal-ranges.html).
- PostgreSQL 19 utility manuals: [pg_controldata](https://www.postgresql.org/docs/19/app-pgcontroldata.html), [pg_verifybackup](https://www.postgresql.org/docs/19/app-pgverifybackup.html) and [pg_waldump](https://www.postgresql.org/docs/19/pgwaldump.html).

The filename comparison, training labels and acceptance checklist are original educational material. No actual database or PostgreSQL version was executed or evaluated.
