---
title: 'PostgreSQL evidence: distinguish statement snapshots, consistent exports and
  successful query receipts'
seo_title: 'PostgreSQL Evidence: Transaction Snapshot and Export Scope'
description: Assess PostgreSQL 18 export receipts for transaction isolation, shared
  snapshot evidence, query completion and the limits of multi-table consistency claims.
slug: postgresql-transaction-snapshot-export-scope-evidence
permalink: /writing/postgresql-transaction-snapshot-export-scope-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0272
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Database evidence
- Evidence quality
- Data preservation
tools:
- PostgreSQL
- Python
- Evidence worksheet
platforms:
- Cross-platform
- Linux
- Windows
artifact_types:
- Transaction receipt
- Statement receipt
- Snapshot identifier
- Query result export
filesystems: []
methods:
- Snapshot scope reconciliation
- Export acceptance
- Known-answer validation
level: Intermediate
use_cases:
- Database collection review
- Evidence export reproducibility
- Examiner training
version_scope: PostgreSQL 18 documentation section 13.2, SET TRANSACTION and system
  administration snapshot synchronization functions; CPython 3.12.16 synthetic worksheets
  only.
execution_status: Fourteen fixed receipt classifications executed twice identically
  with CPython 3.12.16. No PostgreSQL server, SQL statement, database backup, snapshots
  or performance tested.
prerequisites:
- Database transaction concepts
- Approved export boundaries
- Disposable Python environment
related:
- postgresql-wal-recovery-evidence-scope
- postgresql-logical-replication-projection-evidence
- sqlite-join-cardinality-evidence
content_sha256: 6d48f3c224369c1f37f9b302d4a54005d171fcb312085bcac550b79707517024
---

A database export can contain a customer table from one successful query, a transaction table from another and a separate count recorded shortly afterward. The files may be perfectly readable and individually hashed. The harder question is whether they describe the same visibility boundary. If one query observed a newly committed revision and the other observed an earlier version of a related record, an apparent inconsistency might arise solely from the extraction procedure.

This article addresses previously approved PostgreSQL logical-export receipts. It is pinned to [PostgreSQL 18 transaction isolation documentation](https://www.postgresql.org/docs/18/transaction-iso.html), [SET TRANSACTION](https://www.postgresql.org/docs/18/sql-set-transaction.html) and [snapshot synchronization functions](https://www.postgresql.org/docs/18/functions-admin.html). It is not a database access, privileged collection or live export tutorial. The classroom worksheet is a documented-state comparison using synthetic receipts only, not a PostgreSQL transaction engine. A database specialist must separately assess any actual collection's isolation and operational impact under authorization.

## 1. Inventory three independent boundaries

The export file is one boundary: a particular sequence of bytes with a recorded digest. The executed query and result are another: projection, predicates and selected rows, query completion, error state and formatting. The transaction visibility boundary defines which committed versions of rows were visible to that statement or group of statements. A digest does not establish correct selection or visibility; an accurate query text alone does not establish that execution completed as intended.

Capture the database identity and environment, exact relevant version, source role and documented execution context, transaction identity, isolation, whether the transaction was read-only, statement identity and observed success or failure, output membership and any known snapshot handling. Obtain these only through the authorized collection receipts. Query text can include sensitive application values; protect it accordingly and retain approved minimized derivatives rather than introducing sensitive sample data into reporting.

Do not merge records solely because a database name, session label or query ordinal matches. These values can be reused across separate instances or collection sessions. Snapshot display labels in a report may also be investigator-assigned rather than native PostgreSQL identifiers. Our worksheet uses invented transaction and snapshot names that are not actual server values.

## 2. Read committed and repeatable read do not mean the same scope

In PostgreSQL 18’s default Read Committed isolation, ordinary queries see a snapshot selected at the start of the statement; later statements within the same transaction may observe concurrent commits. Therefore two successfully completed read-only queries carrying the same transaction label do not automatically share one visibility snapshot. This distinction is crucial when computing a report across related table exports.

For Repeatable Read, the PostgreSQL documentation describes a stable snapshot beginning with the first non-transaction-control statement. It is not necessarily the time recorded next to the transaction start command. Subsequent ordinary queries in that transaction see the stable external-data view. PostgreSQL's Serializable mode also provides a stable snapshot and imposes additional concurrency guarantees, but the latter involves separate success and failure conditions; a transaction may need to be retried in relevant circumstances. A visibility receipt does not settle every business-invariant question.

A transaction can see its own previous changes; the classroom compares only receipts whose read-only status is reported and assumed. Even outside its restrictions, operations on sequences and other source-specific behavior should not be folded into a universal snapshot statement. The worksheet assumes ordinary read-only table queries, not every database object, function, locking read, system view or side effect.

| Receipt combination | Supported scope report |
| --- | --- |
| Same successful read-only statement, compatible isolation and assigned snapshot labels | One statement receipt, not overall export coverage |
| Same read-only Read Committed transaction, distinct statements | Statement visibility must be considered separately |
| Same read-only stable-isolation transaction, distinct statements | Stable external-data view subject to provenance and query scope |
| Distinct transactions, matching local snapshot labels alone | Shared visibility is not established |
| Actual documented successful import into suitable receiver transaction | Shared snapshot context may be supported; query selection remains separate |

A shared view allows a consistent visibility boundary across appropriate queries, not guaranteed business correctness. A database may already hold contradictory application state; the selected projection may omit the distinguishing key or include rows beyond the intended scope. Independently validate query membership, key uniqueness, join cardinality and export serialization. Our [join cardinality guide](/writing/sqlite-join-cardinality-evidence/) demonstrates why a matching row count is an inadequate substitute for key reconciliation.

## 3. Verify the snapshot synchronization receipt

PostgreSQL supports exporting a transaction's snapshot and importing it into another transaction subject to prerequisites. The official SET TRANSACTION documentation describes timing and eligible isolation levels for import, and the administration-function documentation identifies the limited availability period of an exported snapshot. The snapshot must be available at import; a retained identifier after the exporting transaction finishes is not a general-purpose archival recovery artifact. Import has to occur before relevant work in the importing transaction, with required isolation and other restrictions, including Serializable-specific conditions.

For separately executed exports, retain receipts demonstrating the actual successful synchronization event, compatible transaction scopes and output execution under that context. Do not infer these from two rows displaying the same report label. The classroom's `import_verified` value is a supplied evidence assumption. In a real examination, a database specialist has to establish it from authorized producer records and review the exclusions; our script does not connect to or query any server.

There is a further distinction between the logical snapshot of visible rows and a physical database backup or recovery chain. A transaction snapshot label does not identify all archived WAL records or prove recoverability. Our [WAL recovery evidence guide](/writing/postgresql-wal-recovery-evidence-scope/) treats that separate question. Conversely a recovery-point receipt alone does not prove that a logical export used a particular snapshot.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/postgresql-snapshot-scope-receipts/lab.py)
- [Observed output](/assets/labs/postgresql-snapshot-scope-receipts/observations.txt)
- [Instructions and scope](/assets/labs/postgresql-snapshot-scope-receipts/README.md)
- [SHA-256 manifest](/assets/labs/postgresql-snapshot-scope-receipts/SHA256SUMS)

Save all four files in a disposable local teaching directory. Read the script, verify the listed hashes, and run only the supplied fixed fixture:

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

Observed stdout from CPython 3.12.16, repeated identically in two separate runs:

```text
CPython 3.12.16
same-repeatable-transaction: same-transaction-stable-view
same-serializable-transaction: same-transaction-stable-view
read-committed-two-queries: separate-statement-view
snapshot-disagreement: stable-snapshot-receipt-disagrees
separate-tx-same-label: separate-transaction-view-unestablished
documented-import: documented-shared-snapshot
inconsistent-import-label: separate-transaction-view-unestablished
db-different: database-scope-different
own-write-unknown: own-write-scope-review
query-failed: query-completion-unestablished
isolation-mismatch: isolation-disagreement
same-query: same-statement-receipt
same-query-isolation-mismatch: isolation-disagreement
same-query-snapshot-disagreement: same-statement-snapshot-receipt-disagrees
PASS 14 known-answer worksheet checks
```

The manifest commits the listed teaching material and observed output, not any actual incident or external artifact. The script accepts no external input and needs no network, credentials or production files. No system changes are made, so there is no operational rollback. Remove the disposable teaching copy when finished.


## 4. Interpret and report a scope result

The fourteen cases are known-answer classifications on fixed records—not results returned from PostgreSQL. Even matching statement labels do not establish compatible receipts when their isolation or assigned snapshot labels disagree; such cases are flagged before classifying them as the same statement. The stable-isolation case with contradictory assigned snapshot labels is flagged for review; the script cannot say whether a real producer reported an impossible state, different snapshot representations or an incorrect transaction mapping. The separate-transaction case with the same label remains unestablished until documented import is provided as an input. Failed completion, dissimilar database identity, or potentially different own-write state produce separate review outcomes.

Ensure an approved collection's completion report covers the relevant query and export operation, not a process supervisor's generic success indicator. If a cursor or external export process only read part of the result, retain that limitation separately from isolation. Attaching a complete file hash to a truncated result cannot restore rows not exported. Retain row membership by approved stable key, expected serialization and observable output coverage while protecting sensitive values.

A defensible finding should identify the transaction context, exact observed statement scopes, source and received export status, separately supported snapshot synchronization and remaining limitations. For example, two files conducted under a documented common read-only stable view still might have different predicates; state that separately. For exports in different read-committed statements with no synchronized snapshot evidence, decline the claim that both describe one consistent point-in-time population.

**Source scope:** PostgreSQL 18 docs reviewed January 1, 2027 ET; the fixture is only a CPython model of receipt classification. No PostgreSQL database, transaction, server query, native backup, workload or concurrency performance was executed.
