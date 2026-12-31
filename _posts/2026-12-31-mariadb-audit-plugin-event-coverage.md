---
title: "MariaDB audit plugin evidence: connect, query and table records are not the same event"
seo_title: "MariaDB Audit Plugin: Query and Table Evidence Coverage"
description: "Review MariaDB Community Audit Plugin logs using event selection, connection and query identifiers, rotation continuity and return codes without overstating disclosure or commit."
slug: mariadb-audit-plugin-event-coverage
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0080
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/mariadb-audit-plugin-event-coverage/
content_type: Technical Guides
format: Technical reference and tabletop
topics: [Database evidence, Logging and monitoring, Evidence quality, Digital identity]
tools: [MariaDB Community Audit Plugin]
platforms: [Linux, Windows, Cross-platform]
artifact_types: [Database audit log, Plugin settings, Rotation inventory, Query identifier]
filesystems: []
methods: [Coverage assessment, Event correlation, Identity qualification, Independent review]
level: Intermediate
use_cases: [Database audit review, Evidence readiness, Incident response, Examiner training]
version_scope: "MariaDB Community Audit Plugin v1 documented file/syslog format and event settings; official current documentation reviewed December 31, 2026. Exact server and plugin release must be established separately; MariaDB Enterprise Audit uses different mechanisms."
execution_status: "Documentation-reviewed method and fictional tabletop only. No MariaDB instance, plugin, database account, audit file, native parser, configuration change or production collection was executed."
prerequisites: [Database session and transaction concepts, Log preservation fundamentals, Authorized synthetic exercise]
related: [mysql-binlog-row-image-evidence, postgresql-wal-recovery-evidence-scope, linux-audit-event-assembly-and-loss-evidence, build-an-evidence-preservation-record]
content_sha256: ddc118c336a2a853efb10615c1205eac8ef2275605c63f46771fb2a654d5b024
---

A database audit file may contain one entry for an authenticated session, another for a submitted statement and other rows for tables touched by that statement. Counting each row as a separate human action can inflate a timeline. Treating a successful statement as proof that every result was returned, received and read is a different mistake. The useful question is not simply whether the audit plugin was installed; it is what the plugin was configured to record, what actually survived and what each retained record means.

This guide concerns the Community Audit Plugin's documented format, not the distinct Enterprise Audit product or a MySQL-compatible service that must be verified on its own terms. Review only supplied, authorized training exports or fictional rows. Do not connect to a database or alter logging merely to reproduce an event.

## 1. Establish the event selection and output boundary

MariaDB's [audit plugin log settings](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-log-settings) describe three principal categories: connection events, statement events and table activity. Finer-grained statement categories are available in documented releases. Those categories are not interchangeable, and some subsets intentionally do not record ordinary read statements. A plugin installation is therefore evidence of a capability, not proof that the capability was in use at the time of interest.

For an authorized evidence handoff, request existing administrative snapshots from the relevant period rather than asking the owner to change the feature. Record the server edition and version, plugin identity and version, node label and operational window. Separately document the effective event policy, inclusion or exclusion scope, output type, location, rotation limits and query text limits. The [plugin configuration reference](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-configuration) and [status-variable reference](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-status-variables) provide the terminology a DBA can use to produce an approved inventory.

An inventory recorded today cannot independently establish yesterday's policy. Pair configuration snapshots with service records, approved change records, retained status observations or other reliable historical material. Report every unsupported interval as unknown. A status indication showing an active plugin at export time is useful, but it says little about records that may have disappeared during an earlier interruption.

| Evidence question | Record to request | Interpretation boundary |
|---|---|---|
| Which connections were included? | Effective event policy and authorized user scope | Cannot extrapolate absent categories |
| Which node produced each event? | Source identity and deployment topology | One replica is not the whole service |
| Were files continuously retained? | File inventory, rotation policy and collector records | A date range in a filename is not proof of continuity |
| Did recording fail? | Existing plugin status observations and collector diagnostics | Present status does not reconstruct a former error |
| Could a text field be incomplete? | Query length settings and original field representation | A truncated statement is not the complete SQL |

## 2. Preserve before interpreting

The [documented file and syslog representations](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-log-format) include timestamps, server and client-related identifiers, connection identity, query identity, operation and relevant data fields. Some fields are absent or empty for certain event types. The vendor reference distinguishes format details for pre-12.0 and current releases (including connection-related fields); qualify the parser against the actual installed server and plugin version rather than imposing a single fixed layout on all audit files. The system-log representation adds an outer syslog envelope; the envelope's host and timestamp are separate observations and should not be substituted for inner event fields.

The plugin generates file records and can use rotation. The [location and rotation reference](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-location-and-rotation-of-logs) explains how files are reused after the configured size threshold and retained rotation count. A lone current file can cover only a fraction of the requested period. Preserve the supplied files as separate items, including their metadata, acquisition relationship and hashes. Do not concatenate rotations in the preservation set; produce a derivative index that keeps original file and record references.

Before parsing, preserve the original encoding and record separators. Work on a copy and retain rejected records. Query text can contain punctuation, escaping, whitespace and sensitive material. Splitting a line at every comma is not a valid general parsing strategy. Test a parser with invented statements containing commas and quotes and confirm source-field round tripping before processing approved material. Do not put real SQL text into an unrelated external service. Even partly masked audit records may disclose confidential data, application identifiers or sensitive parameters.

For each retained timestamp, identify its documented format, host clock context and uncertainty. Preserve the source string. Normalize to a common time axis only when the necessary timezone and clock information are established; otherwise keep the interpretation qualified.

## 3. Assemble a statement evidence bundle

The documented query identifier associates query and table events. In a multi-node inventory do not join by that identifier alone. Create a candidate grouping using the acquired server identity, established service lifetime, connection identifier and query identifier, then check source time and record ordering. If two lifetimes or sources cannot be distinguished, leave a relationship uncertain instead of collapsing the records.

Within that bundle, distinguish operations:

- A connection event helps establish that the database represented an account or connection state; another party may have initiated the request and a shared application account may represent multiple users.
- A statement record and its result code support an observation about attempted statement execution and the reported outcome.
- A table record supports an observation about table access associated with execution; it is not a row count, delivered result or transaction durability measurement.

MariaDB's documentation notes that some queries satisfied from a query cache do not yield table activity because the table was not opened for that execution. Do not require every query to have a matched table row in the evidence. Likewise, an absence of query records cannot be promoted to an absence of access without first establishing event selection and continuity.

## 4. Fictional reconciliation exercise

The following is an invented normalized worksheet, not an audit-file transcription or observed result. Time values are simplified logical labels. Assume one supplied node and a declared service lifetime L1. In the worksheet alone a successful statement is represented by result code zero; the table rows carry no independent claim about success.

| Source row | Time | Connection | Query | Type | Object or operation | Result |
|---|---|---:|---:|---|---|---:|
| F01 | T1 | 17 | — | Session | Connect | 0 |
| F02 | T2 | 17 | 52 | Table | Read training catalog | — |
| F03 | T2 | 17 | 52 | Statement | Select catalog | 0 |
| F04 | T3 | 17 | 53 | Statement | Select training totals | 0 |
| F05 | T4 | 17 | 54 | Statement | Requested operation | Nonzero |
| F06 | T5 | 17 | — | Session | Disconnect | 0 |

On paper, group F02 and F03; do not count them as two independently established user requests. F04 lacks table evidence, so one may state the retained statement outcome but cannot identify the actual accessed table from the table records. F05 is a reported unsuccessful operation: record the exact original code in a real review and use documentation for the particular version to interpret it.

Now imagine a second supplied server also has connection 17 and query 52. A grouping that omits the source identity incorrectly merges unrelated events. Finally, imagine a missing rotated file spans T3. The apparent sequence becomes an incomplete observation, not a faithful replay.

These expected conclusions are review criteria for fictional rows. They are not measurements of MariaDB or any parser. A trainee should be able to explain why each grouping exists, why an unmatched row remains in the output and what would have to be established to resolve the uncertainty.

## 5. Separate outcome from downstream effects

When the question concerns a change of state, distinguish the audit statement result from transaction commit and durability. If the question concerns exposure, distinguish the SQL operation from server response, application handling and final delivery. Choose independent evidence appropriate to the question—transaction logs and approved data-state snapshots for a committed change, or approved application and network records for a delivery claim. These sources have their own retention and completeness boundaries.

Write a final conclusion at the level actually supported: an identified supplied source contains a particular class of record, related records are joined under a documented scope, and signal or evidence gaps remain. Do not identify a human from a database account or IP identifier alone. Do not infer absence of activity from an unavailable logging category. Consult qualified database administrators and examiners where the source policy, topology or retention cannot be reconstructed safely.

## 6. Hand-off acceptance checklist

- Inventory the server edition, plugin version and historical configuration evidence separately.
- Retain both raw and normalized event representations and file-level integrity records.
- Document candidate join keys, unmatched rows, corrupt or unparseable records and clock uncertainty.
- Keep connection, statement, table and transaction conclusions separate.
- Explain any missing node, interval or event class and what corroboration would be needed.
- Require independent review of claim wording and privacy-sensitive derivatives before release.

This method supplements rather than replaces acquisition and authorization requirements. It does not prescribe logging changes on live systems or claim compliance with a particular legal retention obligation.
