---
title: 'AI-assisted timeline review: partial event order with bounded clock uncertainty'
seo_title: 'AI Forensic Timeline Review: Clock Bounds and Partial Order'
description: Verify AI-proposed event ordering against timestamp roles, bounded clock
  intervals and independently reconciled reference clocks using a twelve-case local
  exercise.
slug: ai-timeline-partial-order-clock-intervals
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-timeline-partial-order-clock-intervals/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- Timelines
- Timestamps
- Evidence quality
- Logging
tools:
- Python
- OpenTelemetry
- Syslog
- Evidence worksheet
platforms:
- Cross-platform
- Linux
artifact_types:
- Timestamp record
- Clock assessment
- Event interval
- Analyst disposition
filesystems: []
methods:
- Clock uncertainty assessment
- Known-answer comparison
- Evidence reconciliation
level: Intermediate
use_cases:
- Timeline interpretation
- Investigation reporting
- Examiner training
version_scope: RFC 5424 (March 2009) section 7.1 timeQuality; OpenTelemetry 1.64.0
  online Logs Data Model reviewed January 1, 2027; NIST SP 800-86 (August 2006). CPython
  3.12.16 Linux x86_64 local exercise.
execution_status: Twelve closed synthetic relation checks passed in two local Python
  processes with byte-identical output. No actual clock, NTP service, log collection,
  parser, AI model, or real evidence analyzed.
prerequisites:
- Timestamp roles and UTC normalization
- Evidence provenance
- Python 3.12 for simulation
related:
- normalize-timestamps-without-inventing-a-timeline
- syslog-octet-counted-framing-evidence
- ai-opentelemetry-genai-trace-coverage-evidence
- validate-ai-security-log-summaries
- forensic-finding-reproduction-record
ai_pillar: Security with AI
series_id: D15
doc_id: WW-F-A-0131
content_sha256: f72d15f4e61e629b79011929247c2cf2d6a950db38906dcf835837fea8f62d29
---

An AI-produced incident narrative describes three actions as occurring in immediate sequence. The source records are timestamped to milliseconds, but two of their systems may have clock uncertainty of several seconds. Precision in the display is not the same as accuracy. Ordering rows by the normalized timestamp can conceal the possibility that the recorded actions occurred in a different order.

This guide extends basic timestamp normalization into a deliberately conservative method for testing proposed pairwise chronological relationships. It does not recover accurate clocks from incomplete data, reconstruct a real incident or determine the cause of an event. The accompanying exercise compares only stipulated closed time intervals in an invented coordinate system.

## 1. Separate observed times from estimated event times

A single record may contain several time values. A source can record event time, a collector can record arrival time and an indexing service can record an ingest timestamp. A file can carry modification or metadata-change time. These are distinct observations and may not refer to the same instant.

The [OpenTelemetry Logs Data Model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) distinguishes the source-clock `Timestamp` from the collection-system `ObservedTimestamp`. When an external log is collected, the clocks may be different. The data model allows a missing source timestamp and describes using observed time when transferring an event into a single-timestamp format if the source timestamp is absent. That transfer convention can be useful operationally, but it does not make an observed time the original event time.

The [NIST Guide to Integrating Forensic Techniques into Incident Response](https://csrc.nist.gov/pubs/sp/800/86/final) discusses the effect of clock differences and the importance of knowing the original clock settings. Preserve raw values, field names, original record identifiers, parsing decisions and source version. When a derived timestamp is calculated, retain the calculation separately and do not overwrite the native evidence.

## 2. Construct only defensible bounds

For a source time represented in a common reference, suppose independent contemporaneous evidence supports a maximum possible error of `u` time units in either direction. A narrow conditional representation is the closed interval from `t - u` to `t + u`. Account separately for documented timestamp quantization, rounding, transformations and applicable delays. If those bounds are known asymmetrically, use an asymmetric interval; this method does not require symmetry.

Clock evidence must be appropriate to the actual source and event interval. A screenshot captured later that shows today's synchronization state does not necessarily establish the offset or uncertainty during an earlier event. Nor does a claimed time offset identify the accuracy of all intermediate applications and collectors.

RFC 5424 section 7.1 defines an optional syslog structured-data element, `timeQuality`, that can indicate certain aspects of the originator's clock context. Its `syncAccuracy` value reflects the originator's stated maximum synchronization offset in microseconds between synchronizations when available. The field is not an external certification of timestamp accuracy. An unset value is not a measured zero error; a source can also indicate that it is not synchronized. Review the actual implementation and independently support the bound before using it in a chronology.

A timestamp evidence worksheet should specify:

| Field | Required interpretation |
| --- | --- |
| Raw source time and field | Exact original value, role and record ID |
| Reference and conversion | Common epoch or other coordinate; source timezone handling and conversion assumptions |
| Clock evidence | Relevant calibration or contemporaneous monitoring records, direction and temporal scope |
| Precision and rounding | Original resolution and known conversion or quantization limits |
| Derived lower/upper bounds | Computed from separately documented assumptions, or explicitly unknown |
| Time role and qualifier | Event, receipt, indexing or another field; assumptions and unresolved source questions |

An unbounded clock should remain unbounded. Do not invent uncertainty or infer a synchronization interval from a decimal timestamp alone.

## 3. Compare intervals, not decorative sort order

For two events A and B with closed intervals on the same independently reconciled reference, the condition `upper_A < lower_B` guarantees A's time lies strictly before B's within the supplied bounds. The reverse condition establishes B before A. All overlapping or touching intervals leave strict ordering unresolved by this comparison, including intervals containing the same point.

For example:

| Pair | Stipulated A interval | Stipulated B interval | Supported relation |
| --- | --- | --- | --- |
| P1 | [100, 120] | [130, 145] | A strictly earlier |
| P2 | [100, 140] | [120, 150] | Strict order unresolved |
| P3 | [100, 120] | [120, 140] | Strict order unresolved at touching endpoint |
| P4 | Unknown start/end | [130, 145] | No finite-bound comparison available |

The integers are fictional time units, not actual UTC timestamps. The result does not assert causation or that both observations concern the same episode. Even strict ordering can coexist with unrelated actions; linking them needs independent identifiers or other admissible evidence reviewed by qualified personnel. Correlated sources sharing a real clock might support tighter relative ordering using additional evidence; the interval-only demonstration does not model that dependence or statistically independent errors.

A display can deterministically sort rows without claiming that every adjacent pair is ordered. For example, a reviewer can identify a group of overlapping intervals and list group members by record identifier for convenience. Overlap is not transitive: A might overlap B and B overlap C while A and C are disjoint. A broad display group is therefore not evidence that all pairwise relationships are ambiguous.

## 4. Run the controlled exercise

Retrieve [the closed test script](/assets/labs/ai-timeline-clock-intervals/lab.py), [README](/assets/labs/ai-timeline-clock-intervals/README.md), [recorded transcript](/assets/labs/ai-timeline-clock-intervals/observations.txt) and [SHA-256 manifest](/assets/labs/ai-timeline-clock-intervals/SHA256SUMS). Use a dedicated local directory and inspect the program before running. The script reads no files or arguments and performs no network or clock operations. It treats intervals as previously supported inputs; it does not parse actual timestamps or estimate their bounds.

Each of twelve manually specified expected cases checks one relation, including two differing references, missing bounds, equal points, touching intervals, an invalid interval, nested intervals and an event-versus-receipt role mismatch. Two local isolated CPython executions produced byte-identical text:

```console
$ python3 -I lab.py
T01: A strictly earlier
T02: B strictly earlier
T03: order unresolved
T04: order unresolved
T05: order unresolved
T06: unbounded
T07: invalid interval
T08: unreconciled reference
T09: incomparable time roles
T10: order unresolved
T11: A strictly earlier
T12: unbounded
12/12 known-answer checks passed
```

Only literal synthetic cases were executed with CPython 3.12.16 on Linux x86_64. The allowed time role defaults to event. A different analysis of receipt order could choose a consistent receipt role and retain its distinct meaning; applying an event-order interpretation to receipt order would still be improper.

## 5. Audit an AI-proposed narrative

Ask the assistant to return its proposed chronological edges with source identifiers, roles and independently established bounds rather than a single confident narrative. Review each relation deterministically and preserve a separate disposition: supported under stated assumptions, unresolved, inconsistent with comparison, or unavailable due to missing prerequisites. Do not accept an automatic conversion of source receipt time into event time or a causal statement from adjacency.

A narrowly written finding could read: "Record A's derived event interval precedes record C's interval under the documented clock bounds. A and B overlap and their strict order is unresolved. This chronology does not identify an operator or establish causal linkage." When bounds remain unknown, disclose that rather than expressing an artificial total order.

There is no reason to provide private logs or case evidence to a public model in this educational workflow. Any real application requires approved processing, authorization, version-specific validation and independent examiner review.

## References and limitations

- [IETF RFC 5424, section 7.1](https://www.rfc-editor.org/rfc/rfc5424#section-7.1), March 2009, originator-reported time quality and synchronization scope.
- [OpenTelemetry specification, Logs Data Model](https://opentelemetry.io/docs/specs/otel/logs/data-model/), 1.64.0 documentation reviewed January 1, 2027, source event and observed receipt time fields.
- [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final), August 2006, general forensic methodology, not a legal rule or current platform implementation guide.

The test demonstrates arithmetic decisions on already-adjudicated intervals only. It validates neither an actual clock's accuracy nor an AI model's analysis, ingestion pipeline, real evidence handling, event causality or person attribution.
