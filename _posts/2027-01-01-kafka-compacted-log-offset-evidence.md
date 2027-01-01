---
title: 'Apache Kafka compacted log evidence: qualify retained offsets, tombstones
  and state projections'
seo_title: 'Kafka Forensics: Compacted Topic Offsets and Retention'
description: Distinguish compacted Kafka topic snapshots from complete event histories
  using versioned primary documentation and a 12-case synthetic exercise.
slug: kafka-compacted-log-offset-evidence
permalink: /writing/kafka-compacted-log-offset-evidence/
date: '2027-01-01T14:20:34-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:34-05:00'
version: '1.0'
doc_id: WW-F-A-0177
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Logging
- Database evidence
- Evidence quality
- Incident response
tools:
- Apache Kafka
- Python
platforms:
- Cross-platform
artifact_types:
- Topic record
- Partition offset
- Compaction tombstone
- Retained log projection
filesystems: []
methods:
- Retention scope review
- Partition identity reconciliation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Authorized streaming evidence review
- Incident documentation
- Examiner training
version_scope: Apache Kafka 4.0 design and topic configuration documentation, reviewed
  Jan 1, 2027; CPython 3.12.16 synthetic in-memory projection, not a Kafka implementation.
execution_status: Twelve explicit known-answer checks on invented rows. No Kafka broker,
  consumer, protocol, native segment, operational configuration or case used.
prerequisites:
- Partitioned log concepts
- Event ordering basics
- Disposable Python environment
related:
- postgresql-logical-replication-projection-evidence
- redis-rdb-multipart-aof-evidence-scope
- syslog-octet-counted-framing-evidence
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 24ccb785575791429ee9e976b4e064b67e745dfae2c5abbed1dfe29f96b34a9b
---

A Kafka topic can serve as a durable feed of changes and as a mechanism for reconstructing the latest known value for a key. These are not equivalent evidence questions. If the topic is compacted, a later export of retained records can legitimately omit earlier values and delete markers. A file containing sparse offsets is therefore not by itself evidence that an operator removed individual events or that a collection failed.

This guide uses the versioned [Apache Kafka 4.0 Design, Log Compaction](https://kafka.apache.org/40/design/design/) and [4.0 topic configuration reference](https://kafka.apache.org/40/configuration/topic-level-configs/) as its documentary scope. Kafka 4.0 is a documented historical release, not a claim that it is current or deployed in any environment. The technical question here is retained topic-record coverage, not an application audit-trail entitlement, a Kafka segment recovery technique or an examination of a live broker.

## 1. Establish partition-local identity

A source topic can contain multiple partitions, each with its own ordered log and offsets. Treat a position as qualified by the source cluster and topic generation as well as partition and offset. Neither a filename nor an offset alone identifies a record across different topics, partitions or deployments. A deleted and recreated topic of the same name can further undermine a name-only join.

A message key can support partitioned compaction and state reconstruction. It is not automatically a durable record identifier, business subject, transaction identifier or person identity. Qualify its schema, serialization and source version. Compaction itself does not establish a globally ordered history between partitions.

For an approved preserved export, obtain the source inventory and collection boundaries:

| Field | What to preserve | Caution |
| --- | --- | --- |
| Source cluster, topic, topic ID if available | Exact namespace and creation/generation evidence | Same display name need not be same historical object |
| Partition, record offset | Local ordering and reference | An offset is not a cross-partition timestamp |
| Key, value and representation | Raw or approved restricted representation and serialization context | Value NULL is different from an empty string or JSON text spelling null |
| Headers and record timestamp | Available fields with actual timestamp type and producer/broker context | A displayed event time need not equal the underlying business event time |
| Collection bounds | Requested and actual first/last observed positions, time and filters | A requested offset need not return a record of exactly that offset |
| Source consistency policy | Topic cleanup configuration, observer isolation, version, known gaps | Current config need not describe historical state |

Preserve native authorized exports as received, alongside collection method, hashes, effective versions and filtering/exclusion criteria. Logs may include sensitive application data, so restrict derivatives to the defined examination question.

## 2. Distinguish three retention mechanisms

The versioned Kafka 4.0 topic configuration documentation identifies policy-controlled behavior. A delete cleanup policy discards older log segments under retention constraints. Compaction retains the latest records by key within retained data, allowing older values for that key to be removed. A topic configured with both policies can be affected by both mechanisms.

Under compaction the offsets assigned to surviving records are not renumbered. A consumer requesting a compacted-away offset may progress to the next available record. A gap in retained offsets can be natural. This is not permission to ignore unexplained gaps: distinguish what the policy could allow from what retained source and collection evidence actually support.

A keyed record with a null value can operate as a delete marker (tombstone) for compaction. It is itself subject to eventual cleanup according to the topic's settings. A marker's disappearance does not mean the original key was never present. An earlier value might not survive even when a later value is still available.

The lag, cleaning and retention settings in the [versioned Kafka 4.0 topic configuration documentation](https://kafka.apache.org/40/configuration/topic-level-configs/) identify variables relevant to a collection's boundary. Record `cleanup.policy`, applicable retention constraints, `delete.retention.ms`, compaction lag controls and effective overrides. Do not compute a promised historical-availability deadline by assuming the configured threshold is an exact execution time. Cleaning is a background process, eligibility differs from completion, and source conditions may change.

If the collection concerns an application transaction or consumer, separately investigate whether it used committed-only versus broader visibility and what the recorded offset/status represents. A group cursor or a successful consumer position update is not evidence that all preceding messages produced the intended business effect. Do not infer that observed message count equals unique events or users.

## 3. Use a known-answer history contrast

Two possible invented histories can yield the same preserved latest-state projection. In each history, partition 0 has records at positions 10–14.

| Offset | Key | History A | History B |
| ---: | --- | --- | --- |
| 10 | a | red | green |
| 11 | b | yellow | white |
| 12 | a | blue | blue |
| 13 | b | NULL (tombstone) | NULL (tombstone) |
| 14 | c | black | black |

An imagined retained slice contains positions 12, 13 and 14. Another slice, where the tombstone has expired, contains only positions 12 and 14. Each supplied row sequence produces the same latest observed non-null value mapping for this fixed invented history: a → blue; c → black.

The matching projection cannot tell whether a was red or green before position 12. If position 13 is absent, the lack of a surviving b value does not independently establish whether there was a b deletion marker, no b record ever, or another unobserved history. Conversely, a received tombstone establishes a null value record at the specific preserved position under the documented schema, not the authorization or motive for that action, nor the completion of external erasure in every subscriber.

The example deliberately picks a retained slice. It does not simulate Kafka's segment cleaner, determine real eligibility, prove when compaction occurred or establish an exact algorithmic relation for every topic type.

## 4. Run the offline contrast

The companion uses fixed immutable artificial records and a minimal Python mapping operation. It performs no connection to a broker, protocol execution, topic read, consumer-group operation, disk segment parsing, retention change or external data access.

- [review_projection.py](/assets/labs/kafka-compacted-log-review/review_projection.py)
- [observed-run.txt](/assets/labs/kafka-compacted-log-review/observed-run.txt)
- [README.md](/assets/labs/kafka-compacted-log-review/README.md)
- [SHA256SUMS](/assets/labs/kafka-compacted-log-review/SHA256SUMS)

Download to an empty local teaching directory, verify the supplied member hashes and read the source. Run:

```sh
python3 review_projection.py
```

The closed model is explicitly partition-local, sorts observed positions within partition, rejects duplicate positions, removes keys on observed null-valued records and makes no claim about unobserved records. It contrasts histories A and B; both have identical projection. A key with the same visible label in partition 1 is maintained independently rather than merged. A partial slice missing later records yields an earlier observed state; the model cannot determine what happened beyond the slice.

Actual selected output from CPython 3.12.16:

```text
full fictional history A: [((0, 'a'), 'blue'), ((0, 'c'), 'black')]
full fictional history B: [((0, 'a'), 'blue'), ((0, 'c'), 'black')]
retained offsets with gaps: [12, 14]
earlier histories differ: True
tombstone without earlier row: []
absent key without tombstone: []
duplicate position: rejected
PASS 12 known-answer checks
```

The complete recorded run retains the original order of checks. This measured result concerns only the supplied classroom variables and known answers; no Kafka software was exercised.

## 5. Record scope and missingness before interpreting a retained log

For an independent review of authorized records, first freeze the claim being tested. “What was the latest value for this key in the observed retained slice?” has different required evidence from “What changes were made over the last quarter?” or “Was deletion propagated to all downstream systems?”

Next, align source and collection scope. Compare topic generation, partition inventory, observed acquisition bounds, effective cleanup settings across the review period, versions and the actual exported record classes. If the exporter shows only selected keys, a search filter, a subset of partitions, a bounded time range or committed-only visibility, document those limitations. Ask a qualified source owner for available preexisting independent preservation copies or documented upstream/downstream audit records through the approved evidence process; do not change retention or trigger reads on a system without authority.

Distinguish these outcomes:

- A **qualified positive observation** is tied to a preserved record occurrence and its exact meaning.
- A **qualified latest-observed projection** is a derived state over specified retained scope; it is not complete history.
- A **negative finding** is limited to the searched retained/exported records and known filters.
- A **coverage gap** means the desired interval, partition, state, value or event class is unavailable or has unestablished provenance.

For a reporting worksheet, preserve the primary evidence ID, source-qualified position, field representation, acquisition boundaries, parser version, policy evidence, visibility mode, and supporting/contradictory sources. Include the query or transformation specification and output digest in the [finding reproduction record](/writing/forensic-finding-reproduction-record/). Join business events using independently established fields, not an apparent proximity of local offsets across partitions. If uncertain topic generation or retention prevents historical reconstruction, state that limitation rather than treating a retained projection as an immutable complete audit log.
