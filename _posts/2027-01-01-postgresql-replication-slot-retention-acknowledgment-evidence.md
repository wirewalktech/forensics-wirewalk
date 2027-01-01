---
title: 'PostgreSQL replication slot evidence: distinguish WAL retention from consumer acknowledgment'
seo_title: PostgreSQL Replication Slot Retention and Receipt Evidence
description: Compare PostgreSQL 18 replication slot snapshots, WAL availability and logical
  receipt positions without treating them as downstream commits.
slug: postgresql-replication-slot-retention-acknowledgment-evidence
permalink: /writing/postgresql-replication-slot-retention-acknowledgment-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0216
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Databases
- Evidence preservation
- Backup and recovery
- Evidence quality
tools:
- PostgreSQL
- Python
platforms:
- Cross-platform
- Linux
artifact_types:
- Replication slot snapshot
- WAL position
- Consumer receipt
- Slot invalidation
filesystems: []
methods:
- Scoped position comparison
- Known-answer comparison
- Retention claim review
level: Advanced
use_cases:
- Replication continuity review
- Authorized recovery evidence assessment
- Examiner training
version_scope: PostgreSQL major version 18 documentation, sections 53.20 and 47.2. CPython 3.12.16
  classroom model.
execution_status: 14 closed known-answer checks executed twice with matching output. No native
  PostgreSQL, slot query, checkpoint, archive inventory, logical stream, subscriber commits,
  actual WAL retention, performance or business data tested.
prerequisites:
- Physical and logical WAL fundamentals
- Documented source and slot identity
- Disposable Python directory
related:
- postgresql-wal-recovery-evidence-scope
- postgresql-logical-replication-projection-evidence
- postgresql-timeline-ancestry-lsn-evidence
- backup-restore-evidence-acceptance
content_sha256: c0c8c68c9317be51726d5d03168bece79c75be28f703682fdb4a0157ea79a700
---

Two snapshots of a logical replication slot show that its confirmed position moved forward while its oldest required WAL position stayed the same. A recovery reviewer reads this as evidence that the downstream database has committed all transactions. Another reviewer takes the oldest WAL requirement as the consumer's last received change. The fields have different meanings. Neither observation demonstrates that a subscriber stored the desired data durably.

This reference addresses examination of previously preserved PostgreSQL 18 replication-slot records. It complements the [WAL recovery scope](/writing/postgresql-wal-recovery-evidence-scope/), [logical publication projection](/writing/postgresql-logical-replication-projection-evidence/) and [timeline ancestry](/writing/postgresql-timeline-ancestry-lsn-evidence/) guides. It does not query a real database, create, advance or drop a replication slot, manipulate archive files, or provide a recovery procedure.

## Three independent questions

The [PostgreSQL 18 replication slot view reference](https://www.postgresql.org/docs/18/view-pg-replication-slots.html) describes fields exposed for slots present at the time of the query. A slot is cluster-scoped, but a logical slot is associated with a database; physical slots are not. Its name alone cannot distinguish clusters, every historical incarnation of a slot, a newly created replacement or a synchronized standby copy.

The first question is availability: what does the source's current slot state indicate about WAL retention? The second question is receipt: to what logical stream position has the consumer reported receiving data? The third question is business effect: which records actually reached the intended target, were committed and could be retrieved? No single slot view answers all three.

| Field | What to assess |
| --- | --- |
| slot_name, slot_type, datoid, plugin | Reported slot identity, physical/logical distinction and logical decoding context |
| temporary, active, active_pid | Lifetime category and current streaming observation, not total historical activity |
| restart_lsn | Oldest WAL position potentially needed by the slot's consumer, subject to availability and retention configuration |
| confirmed_flush_lsn | Reported logical consumer receipt position; not populated for a physical slot |
| wal_status, safe_wal_size | Reported WAL retention state and remaining headroom estimate when available |
| invalidation_reason | Stated reason for an invalidated slot, when present |
| failover, synced, inactive_since | Additional context for synchronized slots and inactivity; interpret with node role and version |

The source documents explicitly distinguish oldest required WAL from the logical confirmation position. The latter has significance for data that remains available from that logical slot: changes committed before its confirmed boundary are no longer available from that slot. Do not turn the boundary into proof about unrelated archives, other slots or independent target databases. A null value is also meaningful; an unreserved position, inapplicable physical-slot confirmation or indefinite headroom must not be converted to numeric zero.

## Read retention categories as statuses, not guarantees

PostgreSQL 18 lists four WAL availability statuses for a slot. A reserved slot's claimed files lie within the documented WAL size threshold; extended means retention exceeds that threshold but files remain retained. Unreserved means required files are no longer held by the slot, with removal pending for some files at the next checkpoint, and the slot may return to a retained state. Lost denotes a slot no longer usable.

These labels describe the server's view at the time of observation. They are not an independent list or digest of archive segments. In particular, do not call an unreserved slot permanently lost solely from its status. Do not call a reserved slot a verified backup. Retention can depend on configuration and on subsequent activity. A null safe-WAL-size observation can arise for an unlimited retention setting or a lost slot; a blank value alone cannot decide which. If the reason for invalidation is present, preserve it verbatim as a server-reported reason.

## Compare two scoped observations

Imagine the following wholly invented logical slot observations. Numerical coordinates are in simplified hexadecimal LSN notation and represent no real database.

| Observation | restart_lsn | confirmed_flush_lsn | wal_status |
| --- | --- | --- | --- |
| Snapshot A | 0/10 | 0/50 | reserved |
| Snapshot B | 0/10 | 0/90 | extended |
| Snapshot C | 0/20 | 0/70 | reserved |

If the preserved source identity, WAL lineage, database, slot incarnation, decoding context and collection chronology all match, snapshot B reports a logical receipt position 64 bytes farther along the WAL coordinate space than A, while the oldest needed WAL position is unchanged. No row count can be calculated from that difference. Snapshot C reports a lower confirmation position than B, requiring investigation rather than a fabricated explanation. The [logical decoding concepts](https://www.postgresql.org/docs/18/logicaldecoding-explanation.html) describe a crash scenario in which checkpointed slot position can restart earlier and cause changes to be delivered again. That is one documented possibility, not proof of a crash in a particular matter.

If snapshot C was taken from a different timeline, a standby copy, a different cluster or a replacement slot, ordinary arithmetic does not establish meaningful progression of the original stream. Verify identity and lineage before subtracting positions. The acquisition timestamp orders observations when its basis is reliable; an LSN is not a timestamp. Cross-source timestamps can also overlap uncertainty bounds.

## What to preserve

Ask the authorized data custodian for the existing version-qualified slot export and collection interval, source cluster and node role identity, timeline scope, database identity, slot creation or restoration records, and relevant checkpoint or restart evidence. Preserve evidence of the exact capture projection, column definitions and omitted values. The slot record may contain identifiers that should not be shared outside approved access.

For an anticipated continuity conclusion, also preserve available WAL inventory and integrity records as a separate source; the slot view is a control-plane observation rather than an examination of segment contents. For an actual target business result, reconcile the logical consumer's receipt records, transaction identity where applicable, independently preserved downstream state, sink acknowledgments and documented durability semantics. Acknowledgments can occur at different processing boundaries for different consumer implementations. Acknowledgment advancement by itself cannot prove completed downstream writes. Treat a re-delivered logical change as a possible repeated message, not automatically a distinct application effect.


## Reproduce the closed classification exercise

- [Teaching script](/assets/labs/postgresql-slot-receipt/check.py)
- [Observed execution](/assets/labs/postgresql-slot-receipt/observed-run.txt)
- [Fixture scope and running instructions](/assets/labs/postgresql-slot-receipt/README.md)
- [SHA-256 manifest](/assets/labs/postgresql-slot-receipt/SHA256SUMS)

Download the four files into a disposable directory. Inspect the source before executing it. The program accepts no inputs and contains all its own invented records; do not substitute actual client evidence. Verify the bytes and execute locally.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Observed on CPython 3.12.16; the same output was obtained on two consecutive runs.

```text
advance: reported-advance
same: equal-position
regression: reported-regression
low-part-rollover: reported-advance
different-scope: unresolved-scope
uncertain-order: unresolved-scope
physical: not-applicable
missing: unresolved-position
overflow: unresolved-position
reserved: claimed-retained
extended: claimed-retained-above-threshold
unreserved: required-wal-not-retained-by-slot
lost: reported-unusable
unknown-retention: unresolved-retention
PASS 14 known-answer checks
```

No native PostgreSQL, slot query, checkpoint, archive inventory, logical stream, subscriber commits, actual WAL retention, performance or business data tested. These are classroom assertions, not observations of production equipment or measured performance.


## Review checklist

The closed model classifies normalized retention labels independently of a simplified logical acknowledgment comparison. It intentionally requires explicit scope matching, ordered observation evidence and valid finite hexadecimal LSN components before comparing. Its classification vocabulary is an editorial worksheet rather than PostgreSQL output.

Report both fields separately, preserve missing values, qualify what the server reported at each observation, and list the strongest independent evidence for continuity and target effect. If the slot was reported lost, state when that was observed and what separate archive or target evidence was available. If the logical position advanced, avoid replacing the bounded receipt finding with a claim of subscriber commit or complete recovery. If the source and slot incarnation cannot be matched, leave the comparison unresolved.

## Primary references

- PostgreSQL 18, [pg_replication_slots](https://www.postgresql.org/docs/18/view-pg-replication-slots.html), section 53.20.
- PostgreSQL 18, [Logical Decoding Concepts](https://www.postgresql.org/docs/18/logicaldecoding-explanation.html), section 47.2.
- PostgreSQL 18, [pg_lsn type](https://www.postgresql.org/docs/18/datatype-pg-lsn.html), section 8.20.

Version-specific primary documentation reviewed January 1, 2027. No real slot or WAL records accessed.
