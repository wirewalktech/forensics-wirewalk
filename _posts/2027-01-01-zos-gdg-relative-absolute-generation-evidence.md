---
title: 'z/OS GDG evidence: bind relative dataset references to catalog context and
  generation name'
seo_title: 'z/OS GDG Forensics: Relative and Absolute Generation Receipts'
description: Review cataloged generation data group references, relative-to-absolute
  identity, job-versus-step context and retained data set digests.
slug: zos-gdg-relative-absolute-generation-evidence
permalink: /writing/zos-gdg-relative-absolute-generation-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0279
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Specialized systems
- Evidence quality
- Storage
- Incident response
tools:
- IBM z/OS DFSMS
- Catalog receipts
- Python
platforms:
- IBM z/OS
- Mainframe
artifact_types:
- Generation data groups
- Catalog metadata
- Data set export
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
version_scope: IBM z/OS 3.2 generation data group, processing and job-class GDGBIAS
  documentation; closed fictional ordered catalog-receipt model.
execution_status: 14 closed synthetic known-answer checks repeated byte-identically
  using CPython 3.12.16; no native catalog, JCL execution, allocation, data-set retrieval
  or production environment tested.
prerequisites:
- Evidence preservation fundamentals
- Mainframe data set terminology
- Disposable Python environment
related:
- zos-smf-type30-interval-step-job-evidence
- aix-error-log-errpt-evidence-retention
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
content_sha256: 795991cf9fc5a227c78cee0777f793a5651f32641ee0a6fb3f607e9f6c3a604a
---

A relative reference to the most recent generation of a mainframe data set is not a persistent identifier for evidence. It describes the relationship between a generation data group (GDG) and the catalog or allocation context that resolved the reference. If an examiner asks for the current generation long after an event, the data set legitimately returned may not be the generation that a job used when the event occurred.

This article is intended for review of already supplied, lawfully acquired catalog and export documentation. It describes identification limitations, not live catalog access, job submission, allocation or recovery. No actual data set is collected or queried. All names and digest tokens in the companion are invented classroom values.

## Separate the group, the relative occurrence and the physical evidence

IBM's [z/OS 3.2 Generation data groups](https://www.ibm.com/docs/en/zos/3.2.0?topic=sets-generation-data-groups) describes catalog-indexed groups of successive data sets whose full generation suffix contains both a generation number and version number in the form GxxxxVyy. IBM's [processing generation data groups](https://www.ibm.com/docs/en/zos/3.2.0?topic=files-processing-generation-data-groups) describes the order represented by relative references: zero designates the newest, negative one the next newest, and so forth. A positive reference relates to creating generations; this review model excludes creation entirely.

Record the base name and exact absolute generation name as distinct fields. Do not silently remove the version component or treat a partial suffix as global identity. Include the catalog context, system or environment identity where known and the collection/export date. A base name may exist in different environments, and independently collected receipts can contain the same spelling. Even equal qualified names are not proof of byte equality.

IBM documents that only the latest version is cataloged and that catalog management retains an age-ordered group. The catalogue has retention limits and may remove older generations. Consequently a missing number in one current retained list is not sufficient to prove a data set never existed, was deleted in a particular manner, or was deliberately concealed. Relevant retention configuration, contemporaneous documentation and actual authorized preserved artifacts are separate sources. Numeric suffixes are not timestamps. Use observed order and qualified source documentation rather than performing arithmetic subtraction of generation numbers to guess an identity.

## Account for the job and step binding

A job-control statement containing a relative name is evidence of a request in that statement, not by itself evidence of the concrete generation that was accessed. IBM's [z/OS 3.2 job-class characteristics documentation](https://www.ibm.com/docs/en/zos/3.2.0?topic=section-t-jobclass-set-job-class-characteristics) describes GDGBIAS controlling whether relative generation relationships are resolved for the job or independently at the step boundary. A job setting can override the job-class setting. Binding is established when the generation data set is first referenced in the relevant work scope. Hence even a complete catalog receipt collected at the beginning of a job might not establish a binding for a later step.

For retrospective interpretation, preserve the documented applicable binding behavior, job occurrence and step occurrence, relative reference and any independently retained absolute-name resolution record. Correlate by time, producing system and supported identity. A later current-list export cannot reconstruct historical allocation context merely because names look plausible. A complete ordered list at a stipulated instant is a narrower question than what a particular job actually opened or used.

The [SMF type 30 accounting guide](/writing/zos-smf-type30-interval-step-job-evidence/) describes distinct work-unit and accounting boundaries. These kinds of records can supplement occurrence context but must not be assumed to contain application-level access, catalog resolution or exact data contents without applicable field documentation.

## Build a receipt that preserves uncertainty

Suppose two complete, ordered fictional snapshots of the same group are supplied. The suffixes shown below are only teaching labels:

| Relative reference | Receipt T1 | Receipt T2 |
| --- | --- | --- |
| (0) | G0003V00 | G0004V00 |
| (-1) | G0001V00 | G0003V00 |
| (-2) | Not represented | Not represented |

The T1 current generation now corresponds to the T2 prior generation. T1's previous known member skips a numeric value. If the question is whether T1's current content equals T2's previous content, the relative-to-absolute identity mapping makes the comparison plausible but is not sufficient. Preserve the actual supplied bytes and verify a digest for the same representation; both the name and representation's provenance are important.

Useful receipt fields include:

- Catalog source identifier, source/export timestamp and time basis, provider and exporter version.
- Exact GDG base, ordered membership source, completeness and relevant filters.
- Absolute generation and version name, relative ordinal in the stated view, and documented binding context.
- Native data-set attributes as supplied, medium or location information if applicable, and the received export representation.
- Original supplied byte digest, parent provenance, any conversion receipt and digest scope; no fabricated digest values.
- Unresolved identity, omitted rows, unavailable catalog context, and reason that a named generation is not presently represented.

A catalog entry and a content export should preserve distinct receipt identities. Character conversion, reblocking and descriptor or newline removal can yield a derivative whose byte digest differs from native record representation. An equal digest measured within a stated representation supports equality of those compared bytes, not an assertion that all metadata or source histories are equal.

## Reproduce ordered fictional receipts

Download the [closed classroom script](/assets/labs/zos-gdg-catalog-receipts/lab.py), [README](/assets/labs/zos-gdg-catalog-receipts/README.md), [recorded observations](/assets/labs/zos-gdg-catalog-receipts/observations.txt), and [SHA-256 manifest](/assets/labs/zos-gdg-catalog-receipts/SHA256SUMS). In a disposable copy of that directory run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual CPython 3.12.16 output, repeated with identical bytes:

```text
T1 current: DEMO.ARCHIVE.G0003V00
T1 prior skips absent number: DEMO.ARCHIVE.G0001V00
T2 current: DEMO.ARCHIVE.G0004V00
T2 previous now same absolute name as T1 current: DEMO.ARCHIVE.G0003V00
older generation outside T2 receipt: not represented in receipt
incomplete ordered export: scope unresolved
duplicate rows: duplicate receipt row
base mismatch: different base
foreign member: invalid membership
allocation request excluded: outside retrospective model
qualified name but conflicting digest: byte identity not established
same absolute suffix in different catalog: different catalog context
same generation number different version: different absolute generation name
same qualified identity and represented digest: same stipulated digest and qualified name
PASS 14 known-answer checks (fictional catalog and identity receipts only)
```

The script performs no live acquisition and accepts no external input. The output records the known answers for its own bounded fixtures, not actual system observations. The manifest authenticates no author identity; compare it to a trusted copy and retain digest receipts separately. This requires no privileged operation and writes no source evidence.

The model validates a complete ordered list as stipulated, duplicate rows, exact base membership and negative/zero ordinal interpretation. It does not discover the order or derive the catalog context. The comparison uses invented digest tokens h1 and h2, not computed hashes. The test that two contexts or two version-qualified names differ prevents collapsing identities that share the same spelling or generation number.

The code accepts no actual catalog data and is not a JCL or catalog parser, allocation model, recovery utility or vendor conformance test. It does not implement retention policy, concurrent changes, name rollover, allocation semantics, version validity or physical media mapping. The classroom completeness flag is stipulated, not independently demonstrated. An actual review must establish completeness through provider provenance and evidence documentation.

## Report without overstating absence

A responsible finding identifies the catalog view, whether it contains the named generation, and whether a retained independent record binds the relative reference to the generation for the particular workload interval. If original bytes or equivalent export provenance are unavailable, report that byte identity is unresolved. Distinguish missing catalog membership now from generation nonexistence at an earlier time. Do not infer an individual's actions or a data-loss incident solely from a changed relative index.

## Primary references

Reviewed January 1, 2027: IBM [z/OS 3.2 generation data groups](https://www.ibm.com/docs/en/zos/3.2.0?topic=sets-generation-data-groups), [processing generation data groups](https://www.ibm.com/docs/en/zos/3.2.0?topic=files-processing-generation-data-groups), and [job-class characteristics, GDGBIAS](https://www.ibm.com/docs/en/zos/3.2.0?topic=section-t-jobclass-set-job-class-characteristics). These document source semantics; this exercise has no native mainframe observation.
