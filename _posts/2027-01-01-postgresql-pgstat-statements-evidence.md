---
title: 'PostgreSQL pg_stat_statements evidence: qualify aggregate query counters before
  comparing snapshots'
seo_title: 'PostgreSQL Forensics: pg_stat_statements Counter Evidence'
description: Compare PostgreSQL query-statistic snapshots with entry identity, collection
  scope, resets, deallocation and a 17-case offline fixture.
slug: postgresql-pgstat-statements-evidence
permalink: /writing/postgresql-pgstat-statements-evidence/
date: '2027-01-01T13:12:03-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:12:03-05:00'
version: '1.0'
doc_id: WW-F-A-0158
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Databases
- Evidence quality
- Logging
- Incident response
tools:
- PostgreSQL
- pg_stat_statements
- Python
platforms:
- Cross-platform
- Linux
artifact_types:
- Query statistic snapshot
- Statement identifier
- Extension statistics
- Collection configuration
filesystems: []
methods:
- Counter continuity review
- Aggregate snapshot comparison
- Known-answer fixture validation
level: Intermediate
use_cases:
- Authorized database evidence review
- Monitoring evidence quality
- Examiner training
version_scope: PostgreSQL 19 manual for pg_stat_statements reviewed January 1, 2027;
  validate installed server and extension version separately. Fictional comparison
  fixture executed using CPython 3.12.16 on Linux x86_64.
execution_status: Two Python executions returned byte-identical output for 17 known-answer
  comparisons. No PostgreSQL executable, extension, native query ID, live SQL, timing
  measurement or acquisition procedure was exercised.
prerequisites:
- PostgreSQL databases and roles
- Cumulative counter concepts
- Python 3.12 for supplied offline exercise
related:
- postgresql-logical-replication-projection-evidence
- postgresql-wal-recovery-evidence-scope
- oracle-unified-audit-policy-and-trail-scope
- normalize-timestamps-without-inventing-a-timeline
content_sha256: ce6ec4a3c7d4508fd15e2f218a4c50066aa7943a7a1590358d29d66d7d8b4d95
---

A preserved PostgreSQL monitoring export shows a query-shape entry with a calls value of 15. An application owner asks which individual statements were run, what their input records contained, and whether the resulting modifications committed. That export is not a statement history. It is an aggregate from a statistics facility with its own tracking configuration, normalization algorithm, data retention and counter epochs.

The [PostgreSQL 19 pg_stat_statements documentation](https://www.postgresql.org/docs/19/pgstatstatements.html) is the version-qualified basis for this article. It describes a server extension for planning and execution statistics. A real deployment may differ in extension version and settings or use a third-party query-ID provider. Preserve whatever approved monitoring snapshots already exist. Do not change configuration, enable the extension, restart a server, reset counters, query another team's database or run workloads to retrieve evidence. No production SQL is provided.

This is distinct from [WAL recovery](/writing/postgresql-wal-recovery-evidence-scope/) and [logical replication projection](/writing/postgresql-logical-replication-projection-evidence/): those concern physical or logical recovery/replication data, not workload aggregates.

## 1. Determine what belongs to one aggregate

Section F.34.1 describes a view grouping by database identifier, executing role identifier, query identifier and top-level versus nested execution. In a derived worksheet qualify this tuple by the source instance and software context. The identifier is not a per-execution ID.

| Field | Evidence interpretation | Important limit |
| --- | --- | --- |
| dbid, userid | Database and role object identifiers in this instance | Not a durable global business identity |
| queryid | Hash-based query-shape identifier for the entry | Different statements can be combined; identical text can have different semantic context |
| toplevel | Whether the tracked statement is top-level | One application request can cause multiple tracked statements |
| query | Representative text for the aggregate | Not complete historical original input text |
| calls, rows | Cumulative tracked execution and aggregate retrieved/affected-row counters | No per-call row membership, per-call timestamp or committed business outcome |
| stats_since, minmax_stats_since | Different starting markers for the relevant collections of statistics | Minimum/maximum statistics may have a different origin from the total counters |

The manual describes limited stability of the query ID derived from the analyzed syntax tree and catalog objects. Identical visible text need not yield the same identifier where name resolution changes; hash collisions are possible. Major-version upgrades, architecture and catalog differences can undermine comparison. A third-party provider may use different semantics, so qualify its identity and version. Do not assume logical replicas share an identifier namespace. Even two physically compatible nodes remain independent sources of recorded workload statistics.

When constants are normalized into parameter placeholders, the displayed text cannot reconstruct all original values. PostgreSQL also describes situations in which literal values may remain visible, and cases in which representative text can be discarded. Lack of visible text can arise from role-based visibility, export design or source behavior; it is not proof of absence of execution. Treat all query text as potentially sensitive. Preserve protected originals only under existing authority; for a classroom or ordinary report use restricted derivatives and invented statement labels.

## 2. Distinguish successful tracked phases from completed transactions

The module tracks planning and execution at their respective successful completion points. Planning and calls may diverge: planning can succeed before execution fails, whereas a reused plan can skip planning. A statement can run successfully and a later enclosing transaction can roll back. For this reason a calls increase is not itself evidence of a committed state change, and a planning-count increase does not establish a successful operation.

The manual defines rows as an aggregate count of rows retrieved or affected. Do not interpret it as distinct business records, completed transactions or a measured count of externally disclosed rows. Repeated executions can count overlapping row sets. The time aggregates are not per-request timestamps or durations for downstream services; a total cannot reconstruct the order of individually observed requests.

A qualified database-side event, transaction commit evidence and application output or effect record can help answer those separate questions when available and explicitly authorized. Keep their source lineage separate. A valid statistic should not be repurposed as a guarantee of audit completeness.

## 3. Establish the collection boundary

Section F.34.4 of the [PostgreSQL 19 extension manual](https://www.postgresql.org/docs/19/pgstatstatements.html) identifies collection settings to capture with an existing export. The following meanings are source-documented, not assumptions about any particular deployment.

- `pg_stat_statements.track` controls whether top-level statements, nested statements or neither are tracked.
- `track_utility` controls utility-command coverage. `track_planning` is separate from execution tracking.
- `max` bounds the number of stored group entries; less frequently executed entries can be discarded when the capacity is exceeded.
- `save` controls persistence of statistics across server shutdown and startup.

Identify both effective settings and their relevant historical changes. Top-level tracking and nested tracking produce different aggregate populations. A zero in an optional timing field can mean collection for that measurement was disabled rather than no elapsed work. Current configuration is not proof of configuration earlier in the review window.

The `pg_stat_statements_info` view described in section F.34.2 supplies the global deallocation indicator and global reset marker. The entry's `stats_since` is a separate per-entry starting field; selective or min/max-only resets have different scopes. Deallocation is not a count of lost executions. A higher value indicates continuity needs qualification rather than proving that a particular row disappeared. A stable global reset marker alone cannot rule out a selective reset, row eviction, server change or incomplete export.

Keep an original snapshot inventory: approval, source instance, server/extension versions, start and end of collection, original column names, projection/filter definitions, effective configuration evidence, export completeness, digest and relevant statistics metadata. Don't use two already-filtered "top five" reports as if both were complete inventories. Collection reads over time may not be atomic with one another; qualify ordering and consistency.

## 4. Use a conservative comparison model

The supplied closed model only considers a difference when identifiers and source context match; both rows and count fields are present; collection order is qualified; global and row reset/epoch indicators agree; configuration and provider labels agree; and the counters have no invalid or decreasing value. It conservatively declines to report differences if the global deallocation indicator changes, even where the affected row might have survived. Passing this model is conditional on the supplied continuity evidence; real monitoring requires stronger independent qualification.

For example these two fictional snapshots are compatible under the classroom assumptions:

| Aggregate | First | Later | Difference |
| --- | ---: | ---: | ---: |
| calls | 12 | 15 | 3 |
| rows | 18 | 23 | 5 |

Those are arithmetic differences, not three identified statements with five unique business records. A missing later row leaves the comparison unavailable. If the entry start marker changed and the new calls value exceeds the earlier one, it is still invalid to interpret their difference as the intervening count because the counter populations may be different. A decline in a cumulative counter should prompt review rather than be converted to a negative workload count.

## 5. Run the classroom comparison

Download into a new local empty folder, inspect the script and compare file bytes against the supplied SHA-256 list before execution:

- [review_snapshots.py](/assets/labs/pgstat-statements-review/review_snapshots.py)
- [cases.json](/assets/labs/pgstat-statements-review/cases.json)
- [observed-run.txt](/assets/labs/pgstat-statements-review/observed-run.txt)
- [SHA-256 digest list](/assets/labs/pgstat-statements-review/SHA256SUMS)
- [Instructions and data dictionary](/assets/labs/pgstat-statements-review/README.md)

```sh
python3 review_snapshots.py > replay.txt
cmp observed-run.txt replay.txt
```

The Python program accepts no production target, database connection or credentials; it reads only the adjacent fictional worksheet. Actual observed output includes:

```text
compatible: AGGREGATE_DIFFERENCE calls=3 rows=5
entry-epoch: EPOCH_OR_CONFIGURATION_CHANGED
dealloc-increased: DEALLOCATION_REVIEW
counter-regression: COUNTER_REGRESSION
no-after-row: MISSING_SNAPSHOT_ROW
PASS 17/17 known-answer comparisons; no native PostgreSQL execution.
```

The block is selected lines from the recorded 17-case transcript. No statement was run on a database. Both runs compared byte-identically; the fixture is not a native view or parser implementation. Delete the disposable directory after review. Independent corroboration of real collection clocks, query-ID behavior, resets, effective configuration, export selection or production instrumentation was not attempted.

## 6. Report the qualified observation

A defensible conclusion is: "Two approved, continuity-qualified snapshots for this scoped aggregate differ by three tracked calls and five retrieved/affected rows according to the observed fields. Individual statement inputs, timing, committed effects, identities and unrecorded executions are not established." Report exactly which assumptions underpin the comparison. Where the source is incomplete, describe the surviving aggregate without overextending the observation.
