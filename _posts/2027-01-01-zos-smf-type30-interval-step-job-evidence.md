---
title: 'z/OS SMF type 30 evidence: distinguish interval records, step totals and job
  totals'
seo_title: 'z/OS SMF Type 30 Forensics: Interval, Step and Job Accounting'
description: Review z/OS 3.2 common address space work accounting receipts without
  double-counting overlapping scopes or inferring missing activity from absent intervals.
slug: zos-smf-type30-interval-step-job-evidence
permalink: /writing/zos-smf-type30-interval-step-job-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0253
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Specialized systems
- Audit logs
- Evidence quality
- Incident response
tools:
- IBM z/OS SMF
- Accounting records
- Python
- Evidence worksheet
platforms:
- IBM z/OS
- Mainframe
artifact_types:
- SMF type 30
- Interval accounting
- Step total
- Job total
filesystems: []
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Advanced
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: IBM z/OS 3.2 System Management Facilities Record type 30 and Subsystem
  section, IBM Z Decision Support 1.8.1 interval job/step component documentation;
  fixed ordinal and integer worksheet.
execution_status: 9 closed synthetic known-answer checks, repeated byte-identically
  using CPython 3.12.16. No native vendor runtime, actual evidence, production environment
  or collector tested.
prerequisites:
- Evidence preservation fundamentals
- Basic source platform terminology
- Disposable Python environment
related:
- aix-error-log-errpt-evidence-retention
- snmp-interface-counter-discontinuity-evidence
- forensic-finding-reproduction-record
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 5fd3dc6045757594a402cc7a7d8d71263f2ca5a444904f0269092d4989008956
---

An accounting record from a mainframe workload can answer questions about reported execution context and resource consumption without recording every business action. IBM z/OS System Management Facilities (SMF) type 30, common address space work, is particularly useful for this distinction because several subtypes summarize activity at different boundaries. A collection of rows can contain multiple views of the same work, and treating all numeric values as independent observations can produce materially wrong totals.

This guide is intended for examiner review of already supplied authorized SMF extracts and historical accounting documentation. It does not provide mainframe configuration, live log access, data-set retrieval or account investigation procedures. All examples below contain invented workload identifiers and dimensionless numbers; they are not actual CPU counters, production records or business transactions.

## Know which unit a record describes

The [IBM z/OS 3.2 type 30 record reference](https://www.ibm.com/docs/en/zos/3.2.0?topic=aczd-record-type-30-x1e-common-address-space-work) describes accounting and operating context such as job and step boundaries, processor activity and I/O-related fields. It distinguishes step-level summaries and a job-termination record which generally accumulates step totals, so the two views must not be added as if disjoint. Read the precise measure definition and record applicability rather than assuming that every section's fields are comparable.

The [subsystem section mapping](https://www.ibm.com/docs/en/zos/3.2.0?topic=mapping-subsystem-section) describes the subtype identifier (SMF30TYP) together with relevant operating-system and system context:

| Subtype | Accounting boundary | Interpretation requirement |
| --- | --- | --- |
| 1 | Start of work unit | Starting identity/context, not a resource total |
| 2 | Interval-ended activity | Check interval recording, actual boundary and associated work unit |
| 3 | Final interval before step completion | Tail interval accounting when enabled; not a total for the whole step |
| 4 | Step-level summary | Compare with relevant interval contributions, not additional consumption |
| 5 | Work-unit completion | Job-level aggregate; do not add to overlapping step totals |
| 6 | System address-space record | Separate applicability; do not assign it to a normal batch job solely from a matching label |

The subsystem mapping specifically states that 2 and 3 depend on interval recording being active. The [IBM Z Decision Support interval job/step accounting description](https://www.ibm.com/docs/en/z-decision-support/1.8.1?topic=zijac-customization) further explains the flow: first interval activity may start at work begin rather than at a prior interval boundary. For this reason, subtype 2 rows in a supplied export cannot be assumed to cover fixed-length intervals without reading the actual time semantics.

## Qualify source identity and record format

The IBM mapping uses a self-describing record structure, including a section location defined through offset, length and number fields. A flattened export might omit optional sections or include conversion logic that joins several values into a derived total. A successful spreadsheet import is not a validation of the original binary section layout. Record the source z/OS release, applicable mapping, producing system/partition and work-unit identifiers, data-set/export provenance, parser version, original record byte digest where supplied, and any section-level unsupported or truncated output. No parser is implemented by this article.

A job name is not a stable occurrence identity. Preserve system context and job/step start evidence and relevant work-unit and step identifiers; repeated names and restarts can refer to different instances. The [IBM z/OS UNIX accounting guidance for SMF](https://www.ibm.com/docs/en/zos/3.1.0?topic=work-using-system-management-facilities-smf) notes that UNIX process accounting can use substeps, so certain work units require additional identity boundaries when interpreting accounting. That source describes version 3.1 and the UNIX accounting context specifically; do not apply it beyond its documented scope without corresponding release documentation.

Collect occurrence keys only from supported retained fields. If an export replaces or redacts source identities, a later cross-reference must have its own provenance. Do not merge solely on a human-readable name. The same principle holds for offsets in a source archive versus row numbers in a later CSV. Preserve both identifiers and their transformation.

## Compare equivalent observation scopes

Imagine a fictional work unit with a supplied step-total row of 40 accounting units and two interval rows of 25 and 15. For a stipulated additive measure covering the same step, those are two distinct totals that agree. Reporting 80 would count the step twice. A second step summary of 12 and a job total of 52 might similarly reconcile under the classroom assumptions; reporting 104, or 156 after adding interval rows, has no defined evidence meaning.

The reconciliation requires more information than the numbers. Confirm the measure's unit and normalization, applicability to each subtype, actual boundary timestamps and accounting policy, inclusion or exclusion of special sections, and whether known continuation or processing transformations were resolved. The IBM source's description of job totals as generally accumulated from step totals is not a promise that arbitrary fields sum identically. Do not use the synthetic arithmetic to assert exact CPU resource equivalence on a real platform.

For a negative result, consider whether the producer recorded the required subtype, the archive and export span covered the work unit, the parser accepted the relevant fields and the queries did not filter them away. Missing intervals may reflect recording policy rather than no work. A retained interval may show activity without establishing the time a specific application operation occurred; accounting boundaries are not event-level traces.

The review worksheet therefore classifies interval rows as noncomparable if recording context, identical scope or additive measure conditions are not established. Known missing coverage is distinct from an arithmetic mismatch in a complete stipulated span. A mismatch should trigger investigation of omitted, duplicated, differently scoped or incompatible rows, not a finding of wrongdoing.

## Classroom receipt exercise

Download the [closed worksheet](/assets/labs/zos-smf30-accounting-review/lab.py), [README](/assets/labs/zos-smf30-accounting-review/README.md), [recorded observations](/assets/labs/zos-smf30-accounting-review/observations.txt) and [SHA-256 manifest](/assets/labs/zos-smf30-accounting-review/SHA256SUMS). The dimensionless numbers are chosen by the author, and prerequisites are separately stipulated as fictional Boolean receipts. The output demonstrates why overlapping total rows are alternative views, not cumulative additions. No actual SMF field, counter, measurement, archive or reader is involved.

In the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual local output from CPython 3.12.16, repeated with identical bytes:

```text
PASS step interval reconciliation: reconciles
PASS missing interval: coverage-unestablished
PASS recording unknown: interval-policy-unestablished
PASS different measure: measure-or-scope-unestablished
PASS unexplained mismatch: arithmetic-conflict
PASS job total not doubled: 52
PASS job scope differs: scope-unestablished
PASS step missing: coverage-unestablished
PASS complete but unequal: arithmetic-conflict
9 known-answer checks; dimensionless numbers only
```

These are 9 fixed known-answer comparisons. The program accepts no external inputs, contacts no system, and validates only explicitly stipulated states. A repeated result confirms the small model and the distributed bytes, not native implementation correctness or the completeness of any acquired artifact.

## Use the result in a finding

The defensible finding states that a particular identified export reports a specific measure over an identified work-unit boundary, says which source subtypes support it and whether the independent representations reconcile. If a source lacks relevant interval coverage, say so explicitly. Avoid inferring application transaction content, human intent, access to a particular file or an exact security event from address-space resource accounting. Obtain authorized and relevant supplementary records where the question actually needs event-level evidence.

The classroom model is limited to fixed invented accounting receipts and integer arithmetic; it does not simulate the z/OS system or parse EBCDIC or SMF binary records. A qualified mainframe examiner must evaluate native record applicability, continuation structures, field units, time semantics and collection policies before using these principles on actual supplied material.

## Primary references

Reviewed January 1, 2027: IBM [z/OS 3.2 common address space work type 30](https://www.ibm.com/docs/en/zos/3.2.0?topic=aczd-record-type-30-x1e-common-address-space-work), [z/OS 3.2 type 30 Subsystem section](https://www.ibm.com/docs/en/zos/3.2.0?topic=mapping-subsystem-section), [IBM Z Decision Support 1.8.1 interval accounting flow](https://www.ibm.com/docs/en/z-decision-support/1.8.1?topic=zijac-customization), and [z/OS 3.1 UNIX work accounting using SMF](https://www.ibm.com/docs/en/zos/3.1.0?topic=work-using-system-management-facilities-smf). These are version-qualified documentation claims, not an observation of a functioning mainframe.
