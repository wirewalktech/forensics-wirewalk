---
title: "MySQL binary log forensics: distinguish row changes from SQL statements and access history"
seo_title: "MySQL Binary Log Forensics: Row Images, Query Logs and Evidence Gaps"
description: "A MySQL 8.4 evidence guide and blank worksheet for distinguishing binary log events, row images, query logging, schema context, retention and recovery claims."
slug: mysql-binlog-row-image-evidence
date: '2026-12-30T10:15:00-05:00'
issued: '2026-12-30'
revised: '2026-12-30'
last_modified_at: '2026-12-30T10:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0042
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/mysql-binlog-row-image-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Databases, Evidence quality, Logging, Backup and recovery]
tools: [MySQL, mysqlbinlog]
platforms: [Linux, Windows, Cross-platform]
artifact_types: [Binary log, Row events, Table map, General query log, Schema metadata, Backup manifest]
filesystems: []
methods: [Coverage assessment, Evidence correlation, Working-copy verification]
level: Beginner
use_cases: [Database evidence review, Incident readiness, Recovery assurance]
version_scope: "MySQL 8.4 Reference Manual: binary log, logging formats, options and variables, mysqlbinlog row-event display, general query log and point-in-time recovery, reviewed December 30, 2026. Not a MariaDB or other MySQL-version reference."
execution_status: "Documentation-reviewed methodology and blank planning worksheet with fictional interpretation exercises. No MySQL instance, binary log, real database, recovery operation or parser was tested."
prerequisites:
- Basic understanding of tables and SQL
- Evidence foundations and an authorized examination scope
related:
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- postgresql-wal-recovery-evidence-scope
- sql-server-backup-header-restore-evidence
content_sha256: 148d92c77be352d0a880bb7e5d5ddd00bc6532e58f2cebf9616515fea4e04687
---

A database investigation may begin with the question, “Who read this row?” The supplied binary logs may be intact and readable, but they are not a recording of all database accesses. A second question, “What database state can be reconstructed from this backup and the logs?” requires different evidence again.

This introductory reference concerns already-preserved, authorized MySQL 8.4 evidence packages. It is not an instruction to acquire database contents, change logging on a live server, replay transactions or connect to a system. It describes how to evaluate the source and a reviewed derivative, using fictional records rather than actual database data. The accompanying worksheet can be used with a synthetic exercise or under documented authority by a qualified examiner.

## 1. Identify what the source was designed to record

MySQL's [binary log reference](https://dev.mysql.com/doc/refman/8.4/en/binary-log.html) describes a change-oriented event stream used for replication and recovery. A binary log is not a comprehensive record of reads. It also does not necessarily carry the original SQL text for each row operation.

By contrast, the [general query log](https://dev.mysql.com/doc/refman/8.4/en/query-log.html), when enabled and directed to an appropriate destination, records client connection activity and statements received. That is a record of receipt, not necessarily successful execution or transaction commit. The documented order of receipt can differ from the order of execution. Neither log establishes the full sequence of interactions at an application or user interface.

| Question | Candidate source | What remains to establish |
| --- | --- | --- |
| Which logged change affected a row? | Binary log events, contemporaneous table definitions and transaction context | Event decoding, scope, identity, and omitted fields |
| Which SQL statement was submitted? | General query log or other authorized statement records | Coverage, receipt vs outcome, session context |
| Which database reads were performed? | Appropriately scoped query/audit records and independent application evidence | Actual audit configuration, completeness, execution and access context |
| Can a prior database state be reproduced? | Compatible base backup, relevant binary log interval and restoration record | Recovery continuity, exact engine and validated recovered state |
| Which individual performed an operation? | Authentication and application evidence evaluated alongside database records | Account-to-person association, shared/service accounts, delegated access and independent corroboration |

Never substitute a change log for an access log. A stored procedure, scheduled event, background application process, trigger or replica can introduce records without a directly corresponding human action.

## 2. Establish provenance and coverage before reading rows

Start with the [preservation record](/writing/build-an-evidence-preservation-record/). Document the specific server or replica, source role, database and collection boundaries, acquisition method, supplied file names and cryptographic digests, and the identity of the working copies. Keep original bytes separate from textual tool output. Byte equality to a documented reference digest does not prove authenticity or coverage.

The [MySQL 8.4 binary logging options](https://dev.mysql.com/doc/refman/8.4/en/replication-options-binary-log.html) describe defaults and configuration variables. Although binary logging is normally enabled with row-based logging by default in this version, neither default is a historical observation. A current settings export does not establish what was configured for the entire examined interval.

Record, from authorized existing metadata:

- The source engine build, server identity, source or replica role and any observed instance changes.
- The available log file sequence, index or backup inventory, start and end positions, capture point and whether the final file may have been active or incomplete.
- Evidence of binary logging, row image policy, encryption, relevant source/replica behavior and logging filters at the material period; identify where this is unknown.
- The extraction method and its boundaries, including which files, time or byte ranges and whether any data was transformed or omitted.
- The original and normalized time basis. Do not equate a decoded event timestamp with a user-visible time without independently assessing clock and time-zone context.

The documentation for binary logging variables describes expiry and auto-purge behavior. An inventory that starts later than the requested event cannot demonstrate absence before its first supported boundary. Likewise, consecutive filenames without evidence of provenance and continuity are not a guarantee of a complete sequence: filenames can belong to another instance or acquisition.

If an encrypted file is not directly readable with the authorized offline tooling, retain it intact and report that limit. The [point-in-time recovery reference](https://dev.mysql.com/doc/refman/8.4/en/point-in-time-recovery-binlog.html) distinguishes encrypted logs from directly readable logs. Do not attempt to circumvent encryption or connect to the source under this guide. Escalate any additional acquisition requirement through the established authorization and preservation process.

## 3. Understand the three logging formats

The [logging formats reference](https://dev.mysql.com/doc/refman/8.4/en/binary-log-formats.html) distinguishes how changes may be represented:

- Statement-based events describe SQL operations rather than supplying a full row-state history.
- Row-based events describe affected rows rather than necessarily retaining the original submitted SQL.
- Mixed logging means the stream can contain either representation depending on the operation and circumstances.

Do not infer one format from the tool output's appearance. MySQL 8.4's documentation marks the binary logging format variable as deprecated; this is a historical interpretation guide, not a recommendation to configure statement or mixed logging.

For a fictional inventory, suppose a reviewer is given a statement event that refers to an update. The statement representation alone is not a before-and-after inventory of all affected records; the relevant state and transaction context are still required. Conversely, a row event can show particular values without identifying whether an interactive client, a trigger or an application issued the original operation. Retain the distinction in every derived report.

## 4. Distinguish omitted values from SQL NULL

The [row-image settings](https://dev.mysql.com/doc/refman/8.4/en/replication-options-binary-log.html) govern what MySQL may include in before and after images for row events. In simplified terms, the documented full policy includes all columns in the applicable images; minimal limits identifying information in the before image and writes SQL-specified or auto-increment-generated values in the after image; the noblob option may omit certain unnecessary or unchanged large-text or binary values. Some other event features and storage-engine restrictions need separate review. Confirm the actual event's column representation rather than assuming a configured policy guarantees particular values in every event.

Imagine a teaching table with an identifier, a status field and a note field. A fictional row-change representation has the identifier in the before image and the status in the after image. The note is not represented. Three observations must remain distinct:

| Fictional represented state | Permitted interpretation |
| --- | --- |
| After-image status is present with value `closed` | The decoded event represents that field with that value, subject to event and schema validation. |
| Note column is present and explicitly represented as SQL NULL | The decoded image represents NULL for that field, subject to validation. |
| Note column is not included in the image | No value is represented in that image. Do not write NULL, blank or the previously assumed value. |

A downstream CSV export can accidentally collapse the last two cases. Preserve a separate presence indicator and the represented value. Define how binary data, character encodings, numeric types and NULL are serialized. Reviewers must be able to trace an export row to the original event position and working-copy identity, not merely a spreadsheet row number.

## 5. Treat decoded tool output as a derivative

MySQL's [mysqlbinlog row-event display documentation](https://dev.mysql.com/doc/refman/8.4/en/mysqlbinlog-row-events.html) describes how the tool can present row events as commented pseudo-SQL, including numbered column positions. Display syntax can look like the original statement even when it is only a representation generated by the tool. The documentation also warns of display limitations in data type representation and missing original column names.

For an already-approved offline examination, the reviewer should preserve the exact tool build, invocation, selected local working-copy paths, options and output/error records produced by the qualified operator. Record whether the rendering is human-readable rather than suitable for a recovery operation. Never treat a review derivative as executable SQL; do not pass it to a database client.

Map numbered columns to a contemporaneous schema using the relevant table-map and schema evidence. If definitions changed, a later schema export may assign the wrong names or types to positions. Flag unknown or conflicting schema versions rather than guessing from a current table. Establish the boundaries and outcome of the relevant transaction separately. A file contains events from a database system, not an authoritative narrative of the human activity that caused them.

## 6. Separate recovery planning from proof of recovery

The [point-in-time recovery overview](https://dev.mysql.com/doc/refman/8.4/en/point-in-time-recovery.html) describes incremental restoration following a base backup. A continuous-looking set of binary logs is not by itself a verified database state. A recovery assessment requires precisely identifying the base backup and associated recovery coordinate, source identity, required later log interval, target point, engine compatibility and evidence of actual isolated restoration.

The recovery plan is not authorization to run a restoration. For an authorized restoration, separately document validation of the selected inputs and the recovered database under controlled conditions. Retain the recovery output and any failures as new derivatives. Other databases and external application services may still be outside the restored scope. See [backup restoration acceptance](/writing/backup-restore-evidence-acceptance/) for additional acceptance distinctions.

## 7. Apply the worksheet to a fictional package

[Download the blank MySQL evidence worksheet (CSV)](/assets/resources/mysql-binlog-evidence-worksheet.csv). Keep it empty until you have a defined training or examination question. It contains review checkpoints, not sample observations or automatic conclusions. No real data or database engine is required for this paper exercise.

For each fictional claim below, name the missing checks and draft a narrowed conclusion:

| Fictional supplied evidence | Review disposition |
| --- | --- |
| A valid binary-log derivative with row updates, no query or audit records | It may support a bounded change observation; the absence of a read in that derivative does not establish that nobody read the table. |
| A general query log entry representing receipt of a statement, without transaction outcome evidence | Record statement receipt in that log; execution, result and attribution remain separate questions. |
| A row image omitting a note column, with a later spreadsheet export displaying an empty cell | Distinguish omitted field from NULL and empty string; refer back to the event, representation and schema before drawing conclusions. |
| A backup manifest and binary log inventory, with no restoration record | A candidate recovery package exists in the scenario. The state at the requested time has not been validated. |
| A decoded column ordinal with conflicting contemporary schema information | Do not name the column or infer the associated business meaning until the mapping is resolved. |

These are suggested interpretations of invented propositions, not results from an executed test. Document unobserved or unknown fields explicitly; never prefill “pass” because the worksheet asks for a check. For real evidence, record source and scope, the exact observation, external corroboration, competing explanations, and remaining uncertainty. Review the determination independently with a qualified database examiner where needed.

## References and scope

Primary documentation reviewed on December 30, 2026: [binary log](https://dev.mysql.com/doc/refman/8.4/en/binary-log.html), [binary logging formats](https://dev.mysql.com/doc/refman/8.4/en/binary-log-formats.html), [binary logging options and row images](https://dev.mysql.com/doc/refman/8.4/en/replication-options-binary-log.html), [general query log](https://dev.mysql.com/doc/refman/8.4/en/query-log.html), [mysqlbinlog row-event display](https://dev.mysql.com/doc/refman/8.4/en/mysqlbinlog-row-events.html), and [point-in-time recovery](https://dev.mysql.com/doc/refman/8.4/en/point-in-time-recovery.html). This is scoped to the MySQL 8.4 manual; do not extrapolate to MariaDB, other versions or extensions without checking their respective documentation and actual builds. This educational methodology is neither an examination of a real source nor a finding of completeness, attribution or recoverability.
