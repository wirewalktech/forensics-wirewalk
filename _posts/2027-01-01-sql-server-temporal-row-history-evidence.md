---
title: 'SQL Server temporal-table evidence: reconstruct row versions without inventing
  a transaction history'
seo_title: SQL Server Temporal Table History and Evidence Limitations
description: Assess SQL Server system-versioned temporal tables, UTC transaction-start
  periods, zero-duration intermediate rows, retention and evidence scope.
slug: sql-server-temporal-row-history-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0116
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/sql-server-temporal-row-history-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Database evidence
- Evidence quality
- Timestamps
- Evidence preservation
tools:
- SQL Server
- Evidence worksheet
platforms:
- SQL Server
- Windows
- Linux
artifact_types:
- Current table
- Temporal history table
- System-time period
- Retention configuration
filesystems: []
methods:
- Row-version reconciliation
- Source scope assessment
- Time interpretation
level: Intermediate
use_cases:
- Database forensic review
- Evidence readiness
- Examiner training
version_scope: SQL Server 2025 (17.x) temporal-table overview and SQL Server 2017-and-later
  retention documentation reviewed January 1, 2027. Actual edition, database configuration
  and build must be recorded.
execution_status: Documentation-reviewed methodology and manually evaluated fictional
  rows. No SQL Server instance, SQL execution, production data, recovery, or performance
  measurement.
prerequisites:
- Basic relational database concepts
- Evidence preservation and authorization
- UTC timestamp interpretation
related:
- sql-server-backup-header-restore-evidence
- postgresql-logical-replication-projection-evidence
- normalize-timestamps-without-inventing-a-timeline
- build-an-evidence-preservation-record
content_sha256: 3f0df985848b86886ffc001e0cd20c65289744e27b4d3ff476f8e36f8ef71caf
---

A historical SQL Server row can establish what an evidence export represents for part of a system-time period. It need not establish who made the change, the precise time a statement executed, when the transaction committed, or whether the database contains every previous version. A point-in-time query and an audit log therefore answer different questions even when they describe the same business record.

This reference covers system-versioned temporal tables for an educational, authorized evidence review. It complements the [SQL Server backup and restore evidence guide](/writing/sql-server-backup-header-restore-evidence/), which concerns recovery artifacts rather than applying period semantics to row history. No operational configuration changes or direct collection on a live database are required by this exercise.

## 1. Identify both tables and the relevant historical configuration

Microsoft's [SQL Server temporal table overview](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/overview?view=sql-server-ver17) describes a current table, associated history table and two datetime2 period columns. Preserve both table identities rather than relying on an export filename. The column names used by an application may differ from the conventional labels ValidFrom and ValidTo.

A historical query can combine the current and associated history tables. Direct examination of an authorized history-table export offers a different view. The table relationship in force during the interval matters; the relationship seen at transfer time may not describe the entire interval.

Record these details before interpreting any row:

| Item | Why it matters |
| --- | --- |
| Database and table identities | The same logical name may exist in multiple databases or deployments. |
| Current and history table association | Establishes the intended pairing at a specified observation time. |
| Period column names, types and scale | Determines the stored time precision and boundary comparisons. |
| Primary key and relevant schema history | Supports matching earlier and later versions of the correct row. |
| Historically applicable versioning and retention records | Defines what could have reached history and what may no longer be retained. |
| Export selection, filters and acquisition interval | Defines what the delivered dataset actually represents. |

An export obtained for a case is a derivative specimen. Preserve its authorized delivery record, extraction scope and digest, original textual timestamp representations and provenance. Use a verified working copy. Keep personal or confidential field values restricted; there is no need for them in the following lesson.

## 2. Distinguish system time from statement or commit time

The temporal table documentation explains that the period boundaries use the initiating transaction's UTC start time as measured by the system clock. An insertion opens a row version; an update closes the prior version and creates the replacement; a deletion closes the former version in history and removes the current row. Several changes in one transaction can receive the same system-time boundary. Even an update that leaves ordinary column values unchanged can generate a historical record.

The consequence for reconstruction is important: period time is not a stopwatch recording the order and latency of individual statements. Neither is it the moment at which another session necessarily saw a committed state. The clock and recorded precision deserve independent examination. Database transactions, application event times, audit timestamps and export creation times must retain their own meanings. Do not round timestamps until the original value and semantics are recorded.

Microsoft documents the point-in-time qualification rule for AS OF as:

`period_start <= instant AND period_end > instant`

This is a half-open validity interval. At a shared boundary where an old version ends and a new version starts, the old version is no longer selected, but the new version can be. An interval query has a different overlap predicate and a different question. In particular, do not substitute an inclusive end for a point-in-time rule.

Microsoft also describes a special condition: repeated changes to the same primary key in a transaction can produce history rows whose start and end are equal. Temporal querying with FOR SYSTEM_TIME omits zero-duration versions; an approved separate history-table specimen may reveal them. Finding neither in a temporal export does not demonstrate that only one update was performed.

## 3. History retention and continuity are distinct from query syntax

The [history retention documentation](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/manage-retention?view=sql-server-ver17) applies the automatic retention mechanism in SQL Server 2017 and later to eligible historical records according to their end-of-period age. Database retention enablement and table-level retention policy are separate conditions.

The [documentation about stopped system-versioning](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/stop-system-versioning?view=sql-server-ver17) further explains that history stops accumulating changes while versioning is disabled. Do not make a configuration change to investigate history. The evidentiary issue is whether a documented historical period had continuous versioning, an associated history table, retained records and complete export coverage.

A report should distinguish at least four gaps:

- **Capture gap:** an interval during which the relevant versioning did not operate.
- **Retention gap:** records once held in history are not represented in the available archive.
- **Selection gap:** the source includes a record, but an export predicate or temporal query omits it.
- **Interpretation gap:** the fields do not establish the question, even if capture and retention are complete.

These gaps can coexist. A backup inventory or configuration history may help evaluate continuity. A temporal row history alone is not proof of an unchanged retention policy, untampered contents, complete statement coverage or identity of the acting person.

## 4. Fictional row-version exercise

Assume a system-versioned teaching table with primary key 41, simplified UTC times shown in whole seconds, and these manufactured records from an imaginary source. The infinity symbol represents the current row's open period rather than an actual SQL value.

| Specimen | Key | Stored status | Start | End |
| --- | ---: | --- | --- | --- |
| H1 | 41 | queued | 10:00:00 | 10:05:00 |
| H2 | 41 | reviewed | 10:05:00 | 10:05:00 |
| H3 | 41 | accepted | 10:05:00 | 10:08:00 |
| C1 | 41 | closed | 10:08:00 | open |

Under the documented AS OF rule, 10:04:59 selects H1; 10:05:00 selects H3, not H1 or H2; 10:08:00 selects C1, not H3. H2 is relevant as history despite its exclusion from point-in-time results. Multiple versions sharing 10:05:00 are consistent with the documented transaction-time model, not proof of precise statement ordering.

Now imagine the approved delivery contains H1, H3 and C1 only, labeled as combined AS OF query results at the three stated instants. H2's absence is not necessarily evidence of missing source history; the query semantics exclude zero-duration versions. Conversely, if a separate complete history-table export was expected and H2 is absent, the reason is unresolved until pairing, retention, export scope and acquisition time are reconciled.

These are paper-derived expected interpretations, not SQL Server execution results. Do not load real data, modify table versioning, change retention or introduce test transactions into an operational database.

## 5. Report a bounded finding

Use an independently reproduced worksheet:

| Question | Evidence needed | Result for the teaching record |
| --- | --- | --- |
| Which row version qualifies at 10:05:00 UTC? | Identified period semantics and working export | H3 under the stated assumptions |
| Did a zero-duration version exist in the separate history specimen? | Direct history specimen with source locator | H2 represented in the fictional full specimen |
| When did the transaction commit? | Relevant independently preserved transaction evidence | Not determined |
| Who authorized the change? | Validated identity, access and approval evidence | Not determined |
| Is the row history complete? | Independently established continuity, retention and export boundary | Not determined |

A defensible finding describes the exact source and the qualifying version at the stated system time, then distinguishes that result from action, responsibility and provenance. For legal or recovery use, agree with the responsible examiner and counsel or database owner on the authoritative scope and required corroboration before drawing conclusions.

## Source notes

- [Microsoft Learn: Temporal tables, SQL Server 2025 documentation view](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/overview?view=sql-server-ver17), period fields, transaction time and temporal querying semantics.
- [Microsoft Learn: Manage temporal-history retention, SQL Server 2019 documentation view](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/manage-retention?view=sql-server-ver17), SQL Server 2017 and later applicability and retention boundaries.
- [Microsoft Learn: Stopping system-versioning on a temporal table, SQL Server 2017 documentation view](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/stop-system-versioning?view=sql-server-ver17), continuity when versioning is not active.

Source documentation inspected January 1, 2027. The fictional rows are original to this article. Native SQL behavior, recovery, complete event history and performance were not tested.
