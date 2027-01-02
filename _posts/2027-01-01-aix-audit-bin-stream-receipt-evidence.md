---
title: 'AIX audit evidence: reconcile BIN and STREAM lineage, selection and formatting'
seo_title: 'AIX Audit Forensics: BIN, STREAM and Formatted Record Coverage'
description: Qualify IBM AIX 7.3 audit records, alternating bin receipts and stream/filter
  scope with a closed classroom reconciliation worksheet.
slug: aix-audit-bin-stream-receipt-evidence
permalink: /writing/aix-audit-bin-stream-receipt-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0249
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Unix artifacts
- Audit logs
- Evidence quality
- Incident response
tools:
- AIX audit subsystem
- auditpr
- auditcat
- Python
- Evidence worksheet
platforms:
- IBM AIX
- Unix
artifact_types:
- Binary audit record
- BIN-mode trail
- STREAM export
- Audit configuration receipt
filesystems: []
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Intermediate
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: IBM AIX 7.3 Security guide, Audit record format, kernel audit trail
  modes, audit records processing, audit data-collection method selection, and auditcat/auditstream
  documentation; review date January 1, 2027.
execution_status: 9 closed synthetic known-answer checks, repeated byte-identically
  using CPython 3.12.16. No native vendor runtime, actual evidence, production environment
  or collector tested.
prerequisites:
- Evidence preservation fundamentals
- Basic source platform terminology
- Disposable Python environment
related:
- aix-error-log-errpt-evidence-retention
- aix-lvm-jfs2-mksysb-evidence-scope
- linux-audit-event-assembly-and-loss-evidence
- forensic-finding-reproduction-record
content_sha256: 293f3e055b8cafef7c145bf893e4655b26c306a5adcac8c7107fe9312d44d1be
---

An IBM AIX host may produce security audit records through the audit subsystem while maintaining an operational error log through a separate mechanism. These sources have distinct purposes. The existence of an error-report archive does not establish audit-event coverage, and a readable audit report does not establish that its underlying binary observations are complete. Legacy environments may retain part of an audit trail, an exported stream or an operator report long after the original host is unavailable.

Treat these as authorized archived source artifacts only. This guide does not provide procedures for enabling, disabling, reconfiguring or collecting live audit streams. Do not access a production audit device or protected account data. Do not alter audit classes or object settings to test a hypothesis. The companion uses fictitious receipt states and contains no system identifiers or user records.

## Producer, retained form and report

The [IBM AIX 7.3 Security guide](https://www.ibm.com/docs/en/ssw_aix_73/pdf/security_pdf.pdf) describes a common audit-record header and event-specific data. The record format description distinguishes kernel-originated contextual fields from data supplied by the code that detected the event. As a result, an event's formatted command name or subject field must be interpreted in the context of its particular event type and version. One generic table of fields is not proof that all possible event tails share the same meaning.

The security guide's kernel audit trail modes and data-collection method selection sections describe two retention paths. BIN mode buffers binary records in alternating files and processes completed bins into a trail using a configured backend. STREAM mode provides event data via a circular buffer for processing as it arrives. Both may be used; a downstream stream report can be one configured consumer's output, not the whole underlying producer scope. See IBM's [auditcat](https://www.ibm.com/docs/en/aix/7.3.0?topic=auditcat-command) and [auditstream](https://www.ibm.com/docs/en/aix/7.3.0?topic=auditstream-command) documentation for the release-specific descriptions of the backends and stream-selection behavior.

A useful record captures these layers distinctly:

| Layer | Independent identity | Evidence boundary |
| --- | --- | --- |
| Event producer | Host/partition, version, event definition and supported identity fields | Not a universal recorder of every operating-system activity |
| BIN receipt | Specific binary segment, capture time and recorded backend result | Alternating filenames can be reused; a name alone is not historical identity |
| Trail | Received binary file, covered period and transformations | Presence of a trail does not establish successful processing of every buffered record |
| STREAM export | Consumer, selection, time and output receipt | Consumer filtering and retention may differ from producer scope |
| Formatted report | Source digest, formatter release, selected fields and output digest | A derived subset, not independent corroboration of its source |

Audit data is inherently scope-dependent. The IBM guide describes configuring event classes and monitored objects, with possible limitations to access categories. A configuration snapshot must be tied to the relevant time; a later setting cannot retroactively attest to historical enablement. The guide describes the audit system as lacking a universal default set of events that covers every desired activity. A missing event thus requires an inquiry into effective producer configuration, successful recording, collection, processing, retention and query scope.

## Reconstruct evidence lineage from existing receipts

Before comparing a native binary trail and a formatted report, gather their original receipt IDs and hashes, documented covered boundaries, relevant clock semantics and export/transfer records. Identify the AIX release and technical level of the event producer, the applicable event definition material, and the formatter release. If the supplied record is formatted text, identify fields selected and omitted and whether event-specific data was included. A string label resolving an account ID in a later environment is not necessarily the historical name at event time; retain the original numeric identity where provided.

The guide describes audit processing utilities that can filter, merge and format records. In particular auditpr can present different amounts of data, and its detailed event-tail reporting depends on options. A derived report that omits an event's tail is therefore not the same artifact as a binary record containing the tail. A merged trail may be an aggregate of several original hosts; a timestamp alone does not distinguish source partitions, repeated messages or a duplicate introduced during processing.

IBM's [auditcat reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=auditcat-command) describes processing BIN records into standard output or a file and compression options. A trail generated by appending processed bins may not have the same byte representation as the individual input bins. Record separate copy identities and derive relationships from documented backend receipts rather than assuming identical byte hashes should be expected across forms. The audit stream documentation describes optional class selection at a consumer, so even an active producer and a recorded output do not establish all event classes are represented.

If both BIN and STREAM receipts identify the same underlying producer observation and evidence supports the correspondence, retain one occurrence with secondary representation links. Do not simply add record counts across both modes. Conversely, do not deduplicate distinct events just because formatted fields and timestamps match; the source may legitimately produce repeated events. Unresolved correspondence should remain unresolved.

## Assess a bounded negative result

For a claim that no audit observation of a given event was found within an interval, enumerate the producer's known event-selection policy and historical coverage, the relevant capture mode, receipt continuity and backend status, the formatter/filter scope, and the query over retained records. An apparently functioning report may only be a selected view. If a bin is missing, processing status unresolved or a consumer filtered away the class, the negative result must be limited to the material actually examined.

The review is a set of independent evidence gates. Producer selection is not proof of collection; a captured record is not proof that every related event retained; report rendering is not proof that event-specific fields were included. A record referring to an account or process does not establish the responsible person. Consider separately corroborated authorization and application context in a scoped investigation.

## Classroom receipt exercise

Download the [closed worksheet](/assets/labs/aix-audit-receipts/lab.py), [README](/assets/labs/aix-audit-receipts/README.md), [recorded observations](/assets/labs/aix-audit-receipts/observations.txt) and [SHA-256 manifest](/assets/labs/aix-audit-receipts/SHA256SUMS). Each Boolean indicates only whether a fictional receipt established the condition being reviewed; False means missing evidence or known scope gap, not proof of a native subsystem failure. Producer IDs are invented cross-representation labels and deliberately not a claim of a universal AIX event identifier.

In the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual local output from CPython 3.12.16, repeated with identical bytes:

```text
PASS no historical state: producer-state-unestablished
PASS event not selected: producer-scope-gap
PASS missing segment: retention-unestablished
PASS backend receipt absent: backend-unestablished
PASS filtered report: report-scope-gap
PASS tail not supplied: tail-unestablished
PASS tail supplied: tail-receipt
PASS two receipt views: 2
PASS unlinked repeat: correlation-unresolved
9 known-answer checks; no AIX I/O
```

These are 9 fixed known-answer comparisons. The program accepts no external inputs, contacts no system, and validates only explicitly stipulated states. A repeated result confirms the small model and the distributed bytes, not native implementation correctness or the completeness of any acquired artifact.

## Report acceptance

A defensible report identifies the relevant AIX producer event definition, retained representation, source artifact and exact raw or formatted row reference, evidence available for selection and record coverage, any conversion/merge limitations, and the proposed interpretation. If a classroom receipt lacks the event-tail field, record that the report cannot answer a tail-specific question rather than assuming the underlying binary record omitted it. If a trail receipt lacks processing confirmation, do not promote coverage from potential to verified.

For qualified examination of a supplied legacy AIX archive, documentation establishes possible mechanics but an isolated compatible reader and independently reviewed sample would be needed for native format interpretation. Preserve uncertainties rather than changing any source host to fill missing evidence.

## Primary references

Reviewed January 1, 2027: IBM [AIX Version 7.3: Security](https://www.ibm.com/docs/en/ssw_aix_73/pdf/security_pdf.pdf), Audit record format, kernel audit trail modes, audit records processing and audit data-collection method selection; [auditcat](https://www.ibm.com/docs/en/aix/7.3.0?topic=auditcat-command) and [auditstream](https://www.ibm.com/docs/en/aix/7.3.0?topic=auditstream-command). No native binary format, actual audit device, collector or IBM system was tested.
