---
title: 'PostgreSQL logical replication evidence: publication scope, filter transitions and subscriber progress'
seo_title: PostgreSQL 18 Logical Replication Evidence and Synchronization Limits
description: Assess PostgreSQL 18 logical replication by publication selection, relation state, worker observations and independent
  dataset comparison.
slug: postgresql-logical-replication-projection-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0106
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/postgresql-logical-replication-projection-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Database evidence
- Backup and recovery
- Evidence quality
- Logging
tools:
- PostgreSQL
- Evidence worksheet
platforms:
- PostgreSQL
- Linux
- Cross-platform
artifact_types:
- Publication metadata
- Subscription statistics
- Relation synchronization record
- Subscriber export
filesystems: []
methods:
- Source scope assessment
- State interpretation
- Replication evidence reconciliation
level: Intermediate
use_cases:
- Database forensic review
- Resilience acceptance planning
- Examiner training
version_scope: PostgreSQL 18 logical publication, filtering, column selection, restrictions, monitoring and relation-state
  documentation reviewed December 31, 2026; PostgreSQL 19 behavior excluded.
execution_status: Documentation-reviewed interpretation method and manually reasoned fictional publication/subscription tabletop.
  No PostgreSQL instance, database, native replication, query, WAL, backup, recovery or load measurement exercised.
prerequisites:
- Basic database replication concepts
- Evidence preservation foundations
- PostgreSQL instance/version awareness
related:
- postgresql-wal-recovery-evidence-scope
- mysql-binlog-row-image-evidence
- backup-restore-evidence-acceptance
- sql-server-backup-header-restore-evidence
content_sha256: 6f355133687d9213fb859cc0b8bc289a66b0ce1fe3233f63a9d6a1c86195e962
---

PostgreSQL logical replication moves selected database changes through a publication and subscription relationship. A subscriber can therefore be a useful source for a bounded evidence question, such as which rows are represented in a particular replica export. It is not automatically a complete image of the publisher, an archive of every SQL statement or a verified recovery point.

This reference is pinned to PostgreSQL 18. A newer major version can change replication capabilities and statistics fields; preserve the actual major and minor build on each side. The article is complementary to the [WAL and recovery evidence guide](/writing/postgresql-wal-recovery-evidence-scope/), which concerns physical/base backup recovery and WAL continuity rather than the logical projection examined here.

## 1. Define the replicated dataset as a projection

The [PostgreSQL 18 publication documentation](https://www.postgresql.org/docs/18/logical-replication-publication.html) describes a publication as a set of table changes in one database. Tables, publication membership and published operations matter. The [row filter documentation](https://www.postgresql.org/docs/18/logical-replication-row-filter.html) and [column list documentation](https://www.postgresql.org/docs/18/logical-replication-col-lists.html) describe additional selection boundaries.

A row present on a publisher may not be selected for publication. A replicated row need not contain every publisher column, and a subscriber's table may contain other data. Publication selection is not an access-control guarantee; PostgreSQL explicitly cautions against relying on a column list as a security boundary. A reviewer must therefore identify what data the subscription is expected to contain before interpreting a sample or absence of a row.

The application owner should provide historically applicable, suitably sanitized configuration records and already authorized exports. Do not acquire connection strings or passwords. The review does not require creating, altering or refreshing any subscription or creating replication slots. Those are operational changes outside the evidence exercise.

Record these elements of the effective boundary:

| Context | Review record |
|---|---|
| Publisher | Instance and database identity, build, relation identity and schema history |
| Publication | Published table membership, operation types, column lists and row filters at the relevant time |
| Subscription | Subscriber identity, publication association, relevant initialization policy and changes |
| Relation | Table mapping, replica identity, synchronization state and schema compatibility |
| Evidence interval | Acquisition times on both sides, known clock uncertainty and data scope |
| Export | Exact record locator, representation, query/filter, row membership and custody record |

Do not substitute a publication definition captured after an incident for the definition in effect before it. Multiple subscriptions or publications, and local subscriber-side writes where allowed, can complicate attribution.

## 2. Separate initial copy from ongoing changes

Initial synchronization and ongoing replication are related but have distinct semantics. The PostgreSQL 18 row filter documentation explains that the initial table-copy process does not simply use the configured set of published data modification operations as a historical operation filter. It also explains how a row crossing a filter boundary can be represented differently on the subscriber: an update moving into the selected set may appear as an insertion; an update moving out may appear as a deletion.

Therefore, a disappearance from a filtered subscriber cannot independently prove that a publisher row was deleted. Likewise, seeing a row in the initial copy does not establish the time it was originally inserted.

Review the official [PostgreSQL 18 restrictions](https://www.postgresql.org/docs/18/logical-replication-restrictions.html). Schema definitions and DDL are not replicated as part of ordinary logical replication in this version; sequence state is also not replicated. This matters for failover and recovery assessments. A subscriber can reflect relevant table values but still lack independently verified schema and sequence readiness.

Do not use PostgreSQL 19 behavior for an 18 instance. State explicitly when a feature or documentation scope differs across versions rather than extrapolating.

## 3. Interpret status as a runtime observation, not a certificate of equality

The [PostgreSQL 18 monitoring guide](https://www.postgresql.org/docs/18/logical-replication-monitoring.html) explains that active subscription workers can vary in number with state, initial synchronization and parallel apply. The [statistics view definitions](https://www.postgresql.org/docs/18/monitoring-stats.html#MONITORING-PG-STAT-SUBSCRIPTION) document worker type, relation, received WAL location and other reported progress fields. Parallel worker rows can lack fields populated for other worker types.

A zero-worker observation alone does not establish whether a subscription was intentionally disabled, failed or had some other configuration history. Worker presence is likewise insufficient to establish that every relevant relation has synchronized successfully.

Keep the following facts separate:

- A reported WAL position indicates progress in an identified origin's coordinate space, subject to the documented field semantics; it is not a row digest.
- A reported receipt time indicates a message observation, not proof of every underlying change having reached an application-visible state.
- Relation synchronization states describe the particular subscription's materialization progress. As documented for the [pg_subscription_rel catalog](https://www.postgresql.org/docs/18/catalog-pg-subscription-rel.html), PostgreSQL 18 distinguishes initialization, copying, copy completion, synchronized and ready states.
- Apply errors and their measurement interval can identify a concern but cannot establish completeness by themselves. Record statistics reset context when retained.
- A row-level comparison depends on a defined, consistent observation boundary. Separate exports made minutes apart need not be comparable even when no fault exists.

Choose the exact data-state question before requesting the evidence. For an application-level consistency question, obtain independent, approved comparison specimens at an agreed boundary rather than declaring consistency from monitoring counters.

## 4. Paper exercise: publication boundaries and status fields

The following invented records are simplified teaching notes. No SQL execution is necessary. Assume one PostgreSQL 18 publication covers a fictional table named training_state, selects rows with scope value blue, publishes insert/update/delete, and publishes only id and scope. Assume the declared replica identity includes both id and scope, a compatible subscriber schema, and no other publication or local subscriber write for the interpretive exercise, but do not assume any delivery or apply outcome.

| Publisher transition | Filter comparison | Supported projection expectation, not observed delivery |
|---|---|---|
| Row 10: green to blue | Outside to inside | May be represented as an insert on subscriber |
| Row 11: blue to green | Inside to outside | May be represented as a delete on subscriber |
| Row 12: blue to blue | Inside before and after | Update if the documented rules apply |
| Row 13: green to green | Outside before and after | No selected update |

Now review a fictional subscriber export. One apply-worker record has an indicated received LSN, a separate table-copy worker is present for another relation, and the training_state relation is listed in the ready state. The projected id and scope fields for row 10 are present. A notes column is absent from the export. Rows 11 and 13 are not present.

The correct method is to report the observed row membership and separately state the expected projection. The missing notes field is consistent with the column selection but does not establish that the publisher had no notes. Row 11 may have left the filter without ever being deleted at the publisher. Row 13 could have remained outside the selected set. The separate table synchronization worker means that the single ready relation must not be generalized to every other table.

Record the possible inference and the unobserved steps in a worksheet:

| Question | Source needed | Status |
|---|---|---|
| Did row 10 appear in the exact subscriber export? | Preserved export, row identity, selection | Observed in tabletop |
| Was row 10 inserted at the publisher at the same time? | Independent publisher-side history | Unverified |
| Is the subscriber schema adequate for application recovery? | Approved schema comparison and acceptance tests | Unverified |
| Did every relevant subscription apply the same data? | Subscription and relation-level evidence plus data validation | Unverified |

Do not use a logical replication exercise to change subscriber state or introduce additional data to a production database.

## 5. Acceptance statement

An evidence report should identify the exact publication/subscription context and the bounded source datasets, describe how selection was applied, state which records or status fields actually support the conclusion and qualify any missing comparison boundary. It must not present a monitoring receipt as a cryptographic validation or successful failover observation.

The PostgreSQL 18 official documentation on publication, row filters, column lists, restrictions, monitoring and relation synchronization was reviewed December 31, 2026. The tabletop was manually assessed using the published semantics. No PostgreSQL server, database, SQL command, publication, replication slot, WAL, subscriber, local data, recovery drill or performance measurement was exercised.
