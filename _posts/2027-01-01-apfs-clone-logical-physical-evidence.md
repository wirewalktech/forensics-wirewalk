---
title: 'APFS clone evidence: separate object identity, logical equality and shared
  allocation'
seo_title: 'APFS Clone Forensics: Object Identity, Digests and Extent Scope'
description: Compare APFS clone semantics with hard links and equal copies; distinguish
  logical digest evidence from actual extent observations using eight closed checks.
slug: apfs-clone-logical-physical-evidence
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/apfs-clone-logical-physical-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- macOS artifacts
- Filesystems
- Disk and device evidence
- Evidence quality
tools:
- APFS
- Darwin clonefile documentation
- Python
platforms:
- macOS
- Cross-platform
artifact_types:
- Clone object
- Logical file stream
- File identity
- Extent observation
filesystems:
- APFS
methods:
- Object-identity comparison
- Logical stream verification
- Known-answer validation
level: Intermediate
use_cases:
- Filesystem evidence review
- Examiner training
- Storage evidence interpretation
version_scope: Apple Foundation APFS overview, Apple Platform Security APFS reference
  and Apple XNU clonefile manual source retrieved January 1, 2027; CPython 3.12.16.
execution_status: Eight closed in-memory model checks executed twice with matching
  output; actual SHA-256 of invented strings. No native APFS, clonefile invocation,
  block allocation, Mac volume or recovered content tested.
prerequisites:
- File and path identity
- Logical data digests
- Disposable Python classroom
related:
- apfs-snapshots-time-machine-evidence-limits
- ai-file-identity-hardlink-evidence
- sha256-file-manifest-verification
doc_id: WW-F-A-0213
content_sha256: 46867236a702d141bbbba53e2a8f5da9a3fee67f5c5ea8965aae98922b3bef9f
---

Two files on an APFS volume can have identical logical content without representing one filesystem object. On a filesystem that supports cloning, separately named objects may initially share underlying blocks, and writes can make their contents diverge without changing the other file. This distinction matters when reporting how many objects were observed, what their captured data shows and whether they can be associated with one another.

This reference describes clone evidence from already acquired artifacts or documented examination records. It does not operate APFS, initiate cloning, modify evidence, inspect another user's device or claim to recover deleted content. The teaching artifact is an in-memory relationship model, not an APFS-native experiment.

## Keep identity, equality and physical representation separate

Apple's [Apple File System overview for Foundation](https://developer.apple.com/documentation/foundation/about-apple-file-system?changes=la) describes cloning as a space-efficient way to make copies on the same volume. Its [Platform Security description of APFS](https://support.apple.com/guide/security/role-of-apple-file-system-seca6147599e/web) identifies cloning alongside independent features such as snapshots and shared space. The Apple-published Darwin [clonefile system call manual](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/clonefile.2), reviewed as source on January 1, 2027, clarifies the important distinction: a destination object can initially share file data blocks with the source, while subsequent writes affect the modified object under copy-on-write semantics.

A clone is therefore not interchangeable with an ordinary hard link. A hard-link relationship places different namespace entries in association with the same underlying file identity; a separate clone object can have its own attributes and data evolution. Apple also documents exceptions to copied attributes, including permission-related adjustments and ownership and ACL behavior. Examiners should not assume that source and clone metadata are necessarily identical.

| Observation | Appropriate narrow statement |
| --- | --- |
| Two paths have the same context-qualified file identity | A same-object relationship is a candidate, subject to scope and reuse checks |
| Two separate objects have the same complete logical stream digest | Their observed primary logical streams compare equal by the stated hash method |
| Independently validated evidence of shared APFS data extents | The qualified allocation observation shows common backing for the observed data |
| Separate objects diverge logically | The captured streams differ; the evidence alone does not identify a common ancestor |
| A clone-related property appears in examiner output | Record what the tool means by the property and validate its evidence on the exact format/version |

These observations answer separate questions. A content hash is not a file identity identifier. Nor does a matching hash distinguish a bytewise copy from a clone, an independently created equal file, or a preserved historical copy. Even when a valid extent observation is available, record the snapshot and address scope; compare allocation observations only under a documented compatible mapping.

## Examine copy scope rather than infer a creation path

Start with the source acquisition record. Does it contain only a file-level export, preserved volume snapshots, or acquisition data including supported filesystem allocation metadata? If a tool extracted two files and supplied their stream digests, the resulting files may be adequate for a logical-content comparison but lack the filesystem metadata required to examine clone relationships.

For each source object preserve a context-qualified volume and file identity when available, the path and its namespace relation, observation instant or snapshot scope, logical stream size, hash algorithm and digest, available attribute and extended-attribute coverage, and allocation records if legitimately within scope. Where a transformation generated separate logical copies for analysis, name it, keep its derivative hashes and distinguish those artifacts from the acquired representation.

Consider a fictional examiner worksheet containing these rows:

| Volume | Object label | Logical stream | Backing observation |
| --- | --- | --- | --- |
| A | object 10 | Bytes X | Extent token E1 |
| A | object 11 | Bytes X | Extent token E1 |
| A | object 12 | Bytes X | Extent token E2 |
| B | object 10 | Bytes X | Extent token E1 |

The first two A observations suggest a shared-backing relationship in this authored model, but an exact creation event does not follow. The third A observation has equal bytes without that relation. The B observation uses the same invented labels, but comparing the raw tokens across unrelated volume contexts would be invalid in the model. In a native APFS examination, even within-volume extent comparisons require exact semantics and compatible address context. The toy tokens are not actual APFS block identifiers.

If a subsequent version of object 11 contains Bytes Y, while a compatible snapshot of object 10 still contains X, that result is consistent with private subsequent writes to object 11. The comparison is not on its own proof a cloning call created the first object, that the application had a particular intent, or that a specific person wrote Y. Preserve software and event evidence independently when the creation mechanism is material.

## Interpret snapshots and copies conservatively

A snapshot may retain an older state in which observations differ from the currently captured volume. Snapshot membership and clone membership are not interchangeable claims. Both must be demonstrated using the actual acquired sources and examined representation. Read the [APFS snapshot and Time Machine evidence limitations](/writing/apfs-snapshots-time-machine-evidence-limits/) separately for snapshot coverage issues.

A file count, apparent logical-size total and uniquely allocated physical storage are different quantities. If the examiner's task is calculating logical evidence export size, do not subtract equal content merely because it might be cloned. If the task is preserving uniquely allocated raw bytes, avoid estimating physical space from a sum of logical sizes. Neither metric establishes recoverability, because a complete interpretation depends on the captured container and volume state and exact examination method.

## Run a closed relationship worksheet

- [Python model](/assets/labs/apfs-clone-relationship-review/check.py)
- [Observed execution](/assets/labs/apfs-clone-relationship-review/observed-run.txt)
- [Readme and limitations](/assets/labs/apfs-clone-relationship-review/README.md)
- [SHA-256 manifest](/assets/labs/apfs-clone-relationship-review/SHA256SUMS)

Download the four files, inspect the script, verify the listed files with the manifest and run `python3 check.py` in a disposable directory. The model compares authored object tuples and actual SHA-256 digests of invented short byte strings. Eight assertions passed in both author executions, using CPython 3.12.16. Because the model holds complete logical byte strings, it also checks that identical digests occur for three separately labeled objects. It does not use the APFS allocator, native Mac file API, actual volume metadata, permissions, snapshots or forensic files.

The intended lesson is a reporting distinction rather than a test of an APFS implementation. State the object count, evidence of logical equality or divergence, extent relationship if proven and exactly what representation was examined. Leave a clone creation mechanism, precise chronology, actor or space-saving estimate unasserted when the evidence cannot establish it.

Primary Apple documentation and XNU manual source retrieved January 1, 2027. Native behavior on a particular Apple OS release and APFS format has not been tested for this article.
