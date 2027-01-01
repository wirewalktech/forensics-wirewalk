---
title: 'SQL Server CDC evidence: qualify change capture retention and export boundaries'
seo_title: 'SQL Server CDC Forensics: LSN Validity and Capture Scope'
description: Review capture-instance validity bounds, export projection, capture delay
  and cleanup limits using fifteen offline receipt checks.
slug: sql-server-cdc-validity-window-evidence
permalink: /writing/sql-server-cdc-validity-window-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0203
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Databases
- Evidence quality
- Logging
- Evidence preservation
tools:
- SQL Server
- Change data capture
- Python
platforms:
- Windows
- Linux
artifact_types:
- Capture instance metadata
- Change table export
- LSN validity interval
- Update image
- Extraction receipt
filesystems: []
methods:
- Interval coverage assessment
- Projection reconciliation
- Known-answer comparison
level: Intermediate
use_cases:
- Authorized database change review
- Evidence preservation planning
- Examiner training
version_scope: Microsoft Learn SQL Server version 17 CDC documentation, version-16
  sys.fn_cdc_get_min_lsn behavior and enumerator documentation; CPython 3.12.16 offline.
execution_status: Fifteen closed known-answer synthetic receipt checks passed twice
  with identical output. No SQL Server engine, CDC service, native LSN, database connection
  or actual database records tested.
prerequisites:
- SQL transaction and table basics
- Approved preserved change export
- Disposable Python directory
related:
- sql-server-temporal-row-history-evidence
- postgresql-logical-replication-projection-evidence
- sql-server-backup-header-restore-evidence
- forensic-finding-reproduction-record
content_sha256: 21fd6a193d8f67d09eb605a98650478cbe0b6cd7ed8d300d97f730466c6d4cf7
---

An application owner provides an authorized SQL Server change data capture export with date labels covering a week. A reviewer finds no change rows for the first two days and concludes that there were no updates. That conclusion is unsupported unless the requested extraction was within the retained capture interval for the relevant instance, its projection covered the disputed columns and the capture operation had progressed far enough. This guide is a method for assessing already preserved records, not enabling CDC, connecting to a database or changing retention.

## Establish the capture-instance identity

Microsoft's [CDC overview](https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/about-change-data-capture-sql-server?view=sql-server-ver17) explains that changes from the transaction log feed change tables for selected source tables. The capture instance defines the configured captured columns and associated enumeration functions. Two different capture instances for the same source table may coexist and expose different schemas or start points. A CDC export is therefore not a complete transaction log, general query audit or universal history of the database. An apparently descriptive instance name does not establish database identity.

A documented assessment needs the server and database identity within authorized scope, engine version, source schema/table, capture instance name and configuration history. Preserve the captured-column list and export projection along with all raw export bytes and source-system timestamps. A column added to a source table need not appear automatically in an existing capture instance's fixed result schema. Missing columns cannot be reconstructed from the shape of a CSV using guesses about the current application state.

| Item | Evidence question |
| --- | --- |
| Instance metadata and source definition | Which tracked table and columns are represented? |
| Capture-instance minimum LSN at extraction | What is the earliest currently supported boundary? |
| Maximum captured LSN at extraction | Through what boundary had the database capture process advanced? |
| Requested lower and upper LSN | Which closed enumeration range was submitted? |
| Query variant, filter and success/error | What representation was actually requested and returned? |
| Receipt time and export transform | Are the coverage assumptions contemporaneous with the data? |

A commit LSN identifies an ordering position, not a human identity or a calendar date on its own. Record separately the mapping or clock basis used to describe wall-clock boundaries. Do not treat LSN values from different independent databases as globally comparable.

## Qualify the retention and capture boundaries separately

The validity interval can contract from the left as retention cleanup removes old states. Microsoft documents a default three-day retention, not a guarantee for every installation or capture instance. A newly created capture instance can have its own later lower boundary even when other instances have older capture data. Do not use another instance's minimum to qualify the requested range.

The right boundary represents the capture process's progress, not necessarily the latest committed source transaction. A transaction can be committed while its change information has not yet been materialized into CDC tables. Capture errors or lag require separate evidence. An export requested beyond the captured interval is not an affirmative observation of no activity.

The documented min and max functions have distinct semantics. In particular, [sys.fn_cdc_get_min_lsn](https://learn.microsoft.com/en-us/sql/relational-databases/system-functions/sys-fn-cdc-get-min-lsn-transact-sql?view=sql-server-ver16) returns a zero-valued binary value if the instance is absent or permission is not established. That is not a real observed start of database history. Preserve the returned value and access outcome; do not replace it with a real LSN.

An illustrative receipt uses ordered labels, not binary SQL Server positions. For requested interval 30 through 70, with a contemporaneous capture-instance minimum of 20 and database high-water mark of 80, the stated bounds admit the range. For minimum 40 the requested start is no longer covered. For maximum 60 the end is not yet covered. A later successful extraction of 40 through 60 cannot certify the originally requested 30 through 70. The report should distinguish the bounded subset from the uncovered portions.

Generated enumerators are expected to error for an inappropriate LSN range; an application might flatten exceptions into empty data or suppress them in its export. Preserve the actual query status and error information including permission-related outcomes. The absence of CSV rows cannot distinguish these outcomes. Evidence concerning interval coverage should be tied to extraction time because retention and capture progress may change afterwards.

## Determine what the export projection contains

Documentation for [working with change data](https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/work-with-change-data-sql-server?view=sql-server-ver17) distinguishes the all-changes and optional net-changes enumerators. The all-changes variant with its normal filter returns an update's after image; specifying the old-image variant returns its before and after images. A net-changes result represents combined effects on the relevant key over the selected interval rather than the entire sequence of intermediate states.

The all-change export's operation field distinguishes inserts, deletes and update images. For update images, use sequence metadata, captured columns and documented result ordering; counting rows as a count of distinct business transactions is incorrect. For example, two rows representing before and after an update may correspond to one change. A single transaction can contain multiple captured changes. Do not infer human responsibility or business authorization from those rows.

Review documented NULL semantics before making absence claims. Certain large-value and legacy data types have special rules for update or delete images; computed columns may be NULL in the result. An absent before value may therefore be a projection limitation rather than proof of a null original value. Reconcile actual export schema and data types to the appropriate [all-changes function documentation](https://learn.microsoft.com/en-us/sql/relational-databases/system-functions/cdc-fn-cdc-get-all-changes-capture-instance-transact-sql?view=sql-server-2017) and exact engine version.

## Closed coverage exercise

- [Teaching script](/assets/labs/sql-server-cdc-receipts/check.py)
- [Observed execution](/assets/labs/sql-server-cdc-receipts/observed-run.txt)
- [Fixture scope and run procedure](/assets/labs/sql-server-cdc-receipts/README.md)
- [SHA-256 manifest](/assets/labs/sql-server-cdc-receipts/SHA256SUMS)

Download the four files to a disposable local directory. The fixed inputs are ordered fictional labels and receipt booleans; the code is not a SQL engine or LSN decoder. Verify the three file digests and execute the script.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

The model distinguishes extraction errors, unavailable endpoints, wrong capture identity, both sides of undercoverage, and valid but different requested projection. An in-range empty result is explicitly differentiated from missing query evidence.

Observed output:

```text
valid: in-range-all-images
inclusive-boundaries: in-range-all-images
empty-valid: in-range-empty
expired-low: low-end-uncovered
unprocessed-high: high-end-uncovered
both-uncovered: both-endpoints-uncovered
different-instance: wrong-instance
absent-minimum: bounds-unverified
zero-minimum: bounds-unverified
missing-maximum: bounds-unverified
query-error: query-not-established
reversed-request: invalid-receipt
net-change: in-range-net-changes
after-only: in-range-after-only
unknown-projection: projection-unverified
PASS 15 known-answer checks
```

An interval accepted by the fixture is admitted under the supplied synthetic assumptions; it does not prove that a real export is complete or that the database has not changed. The program does not query, enable, disable or alter CDC.

## Compose a bounded finding

State the precise source and capture identity, requested interval, contemporaneous capture boundaries, observed success and projection, any omitted row classes or columns, coverage gaps, and whether the intended time mapping was established. Retain the original evidence separately from transformed results. Do not silently widen the admitted interval to match a date heading on an analyst worksheet. Use [temporal-table history](/writing/sql-server-temporal-row-history-evidence/) or other independently authorized records only after their different capture semantics and retention gaps are assessed. No statement here establishes actor attribution, deleted-row recoverability, authorization or an engagement commitment.

## References

- Microsoft Learn, [What is change data capture?](https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/about-change-data-capture-sql-server?view=sql-server-ver17), capture instances, change tables and validity interval.
- Microsoft Learn, [Work with change data](https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/work-with-change-data-sql-server?view=sql-server-ver17), enumeration variants.
- Microsoft Learn, [sys.fn_cdc_get_min_lsn](https://learn.microsoft.com/en-us/sql/relational-databases/system-functions/sys-fn-cdc-get-min-lsn-transact-sql?view=sql-server-ver16) and [all-changes enumerator](https://learn.microsoft.com/en-us/sql/relational-databases/system-functions/cdc-fn-cdc-get-all-changes-capture-instance-transact-sql?view=sql-server-2017).

Primary documentation reviewed January 1, 2027. No native SQL Server execution or actual transaction history tested.
