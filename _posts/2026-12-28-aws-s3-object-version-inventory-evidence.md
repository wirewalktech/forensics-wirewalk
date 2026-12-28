---
title: 'AWS S3 version inventory as evidence: delete markers, pagination and retained object bytes'
description: 'A defensive AWS S3 evidence guide to object identity, version-list pagination, delete markers, retention and checksum scope, with an executed synthetic inventory lab.'
slug: aws-s3-object-version-inventory-evidence
date: '2026-12-28T10:44:00-05:00'
revised: '2026-12-28'
last_modified_at: '2026-12-28T10:44:00-05:00'
issued: '2026-12-28'
version: '1.0'
doc_id: WW-F-A-0033
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/aws-s3-object-version-inventory-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Cloud evidence
- Storage
- Evidence preservation
- Evidence quality
- Backup and recovery
tools:
- Amazon S3
- AWS CloudTrail
- Python
platforms:
- AWS
- Cross-platform
artifact_types:
- Object versions
- Object version inventory
- Delete markers
- Object retention metadata
- Checksums
filesystems: []
methods:
- Source scope assessment
- Inventory validation
- Working-copy verification
- Known-answer fixture validation
use_cases:
- Cloud evidence preservation
- Object version scope assessment
- Recovery planning
level: Intermediate
prerequisites:
- Basic cloud object storage and versioning concepts
- Documented authority and approved preservation scope
- Python 3.12 for the offline synthetic exercise
version_scope: 'Amazon S3 general purpose buckets; S3 API ListObjectVersions/GetObject and User Guide versioning, retention and object integrity documentation reviewed December 28, 2026. CPython 3.12.16 Linux x86_64 synthetic lab.'
execution_status: '15 known-answer synthetic inventory cases ran twice locally with identical stdout and unchanged script SHA-256. No AWS account, bucket, object, API, credentials, backup restoration or actual cloud evidence was accessed or tested.'
related:
- build-an-evidence-preservation-record
- backup-restore-evidence-acceptance
- apfs-snapshots-time-machine-evidence-limits
- microsoft-365-audit-export-coverage
- normalize-timestamps-without-inventing-a-timeline
content_sha256: f156e59025e3ab6524a2fbe34beab0cca56830c8361427123fe04d7e770a9f81
---

A key missing from the current Amazon S3 object list might still have retained older versions. Conversely, a list of version identifiers is not equivalent to preserved historical object contents. An investigator or organization preparing for litigation or an incident should establish precisely which object versions were represented in an authorized dataset and whether those bytes were actually preserved.

This reference covers S3 general purpose buckets. It deliberately excludes directory buckets, for which the reviewed `ListObjectVersions` API is unsupported. No cloud collection is performed here. The offline lab reviews fictional exports, not an AWS account. A qualified examiner and applicable counsel should establish the appropriate preservation scope and retention obligations; this technical guide is not legal advice.

**Validation boundary:** current AWS documentation was reviewed December 28, 2026. The accompanying Python fixture ran 15 known-answer scenarios twice. We did not access, copy, restore, delete, change retention on or otherwise interact with a real bucket.

## 1. Define object identity separately from version history

In object storage, a key is a name within a bucket rather than an inode or a filesystem pathname. Slashes can be part of key names. The identity needed for a version-aware manifest is broader than the filename offered by a download.

| Manifest field | Purpose |
|---|---|
| Account context, bucket and region | Identify the source boundary; distinguish replicas or other buckets |
| Exact key | Preserve the provider name without lossy case conversion, path normalization or trimming |
| Version ID | Retain the exact returned identifier, including the literal legacy `null` identifier if present |
| Record kind | Distinguish data-bearing version metadata from a delete marker |
| Latest indicator | Describe the reported current state at listing time |
| Source timestamp, size, storage and checksum metadata | Record these as provider metadata, not reconstructed original file or local acquisition times |
| Acquisition evidence | Record response/request references, transfer time, local filename, byte length, SHA-256 and custody separately |

The [AWS versioning guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) distinguishes buckets that never enabled this feature from those with versioning enabled or suspended. An object predating enablement can retain the literal null version ID. Versioning history affects how the service treated future writes. A `null` identifier is not simply an empty database field and should not be converted into a missing version identifier.

Treat a version ID as opaque; a lexical comparison is not a version timeline. Preserve the provider's reported latest indicator and original timestamp values, and document timing resolution. A new acquisition time tells you when the examination received an object, not when the underlying document was originally authored.

## 2. Separate an ordinary listing from a version listing

A current view answers a different question from a retained-history inventory. The [S3 ListObjectVersions API reference](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectVersions.html) describes an operation that can enumerate object-version records and delete markers within its requested scope. The result can be paginated. Do not use the number of rows on the first page as the historical version count.

For a previously authorized inventory export, preserve the following aspects:

1. The request identity, exact bucket and selection criteria, including any prefix, delimiter and encoded-key handling.
2. Every original response page, status and request reference; keep errors separately rather than discarding them.
3. Returned pagination information and its relationship to each subsequent request.
4. Data version entries and marker entries as separate record types.
5. Start and completion timestamps of the inventory, and a known cutoff or uncertainty about concurrent changes.

A response with a successful HTTP status still requires parse validation. AWS explicitly warns that HTTP 200 need not mean its returned XML can be parsed successfully. If a page was not parseable or not retrieved, classify the inventory as incomplete.

The API may return a truncated page with continuation information comprising key and version-ID markers. Record and preserve that continuation as supplied, including its exact encoding. Do not substitute a local row number or infer the next ID by sorting strings. Delimiters can collapse groups of object keys, so a rolled-up list is not an exhaustive key-level version list.

Even when every page is apparently present, this is a listing over an acquisition interval. Our evidence method does not assume the pages constitute an atomic historical snapshot; the underlying dataset could change during that time. Preserve any known concurrent writes, retention changes or uncertainty, and distinguish a comparison against an earlier independently scoped inventory from reconstructing state at an arbitrary moment.

## 3. Interpret delete markers without equating them to removal

According to the [AWS delete marker documentation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html), a marker is not a data-bearing object version. It can be the current entry for a key while one or more older versions remain. The service can therefore treat a default read as missing even when older data-version entries remain in the retained inventory.

| Version inventory observation | Appropriate limited conclusion |
|---|---|
| Latest marker and listed older data version | Current marker and at least one older data-version metadata record are represented in the inventory. Retrieval and byte integrity still require validation. |
| Marker only | The supplied inventory represents a marker, but lists no data version for that key. Other history cannot be ruled out. |
| Latest data version | The inventory describes a current data-bearing version; this is not a preserved copy of its contents. |
| No matching key in an incomplete inventory | The absence is unresolved. |
| No matching key in a scoped, checked inventory | The key was not listed within the reviewed dataset and acquisition interval. This is not proof it never existed. |

Do not infer permanent deletion from the default response code alone. The [GetObject API documentation](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) distinguishes permission-dependent error responses and specifically versioned access. A denied response does not establish absence. If authorized examination requires actual bytes, an approved version-specific retrieval must use the exact identity, not an unqualified current-key read that could resolve differently.

Object history is not equivalent to an activity log. A marker's creation time is provider metadata, not an identity claim about a human author. An earlier listed version may remain inaccessible because of controls, encryption, archive storage or other conditions. An inventory review should not try to circumvent those constraints.

## 4. Assess retention as a separate evidence question

An inventory describes what is listed at acquisition; retention controls describe protection and expiry conditions. The [S3 Object Lock documentation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) describes version-specific retention and holds. Protection of a particular version does not guarantee that future versions are protected or that the current key remains the protected version.

Capture the existing, approved bucket configuration and verified per-version retention or hold metadata when relevant. A bucket default is not enough to establish the status of an individual earlier version. Record the last verified retention status and timestamps rather than calling the entire bucket immutable.

The [S3 lifecycle guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) explains separate current/noncurrent expiration behavior. Earlier versions are not guaranteed to remain recoverable indefinitely simply because versioning was once enabled. A storage inventory can also be partial because the evidence collector was not granted the required scope.

If preservation is time-critical, promptly coordinate with the owner and qualified counsel or examiner about a lawful authorized preservation plan. No live policy, hold, object, lifecycle or retention change belongs to this offline examination.

## 5. Distinguish metadata verification from preserved-content integrity

A provider's ETag is not a universally interchangeable whole-file SHA-256 or MD5 digest. AWS distinguishes supported full-object and composite checksum methods, described in its [data integrity reference](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity-upload.html). Validate the checksum algorithm, type and representation before comparing locally calculated object bytes with provider metadata.

In an approved collection process, preserve an exact version-specific transfer's original response metadata and unchanged downloaded payload separately. Calculate an independent SHA-256 over that local preserved file, record its byte length, and verify the examination copy against the recorded local digest. If a provider checksum is available and its scope is confirmed compatible, document that comparison separately. Matching two local hashes establishes stability of those bytes, not who created them or the completeness of their version history. Metadata-only findings cannot substitute for content verification.

Store exported key names as data in the manifest rather than concatenating arbitrary key strings into local paths. A safe locally assigned artifact identifier avoids collisions and traversal ambiguity while preserving original names and version IDs explicitly. Do not execute, render or expose untrusted object contents unnecessarily.

A separate data-event source can help explain activity. AWS describes optional [CloudTrail data event logging](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) for object-level API operations; data events are not enabled by default for trails or event data stores. Establish the actual selectors, retention, record period and identity context before correlating events. If activity was not logged, the object metadata does not fill that gap.

## 6. Reproduce a local version-inventory quality check

Download the [training script](/assets/labs/s3-version-inventory/review_version_inventory.py) and its [observed transcript](/assets/labs/s3-version-inventory/observed-run.txt). All records are fictional. Rather than parse XML, the script models a normalized two-page fixture with a deliberately narrow prefix, exact key, simplified continuation markers and returned record types.

Run it in a new local directory:

```sh
python3 --version
python3 review_version_inventory.py
```

Script SHA-256 observed in the authoring environment:

```text
46206ac324ebc1aab4c4ee9292a08ca8166509e04fa4f9af03a867bd047ef1cb
```

Actual selected output from December 28, 2026:

```text
Python 3.12.16 (Linux x86_64)
PASS hidden_prior_version: marker_with_prior_data
PASS only_first_page: page_chain_unresolved
PASS repeated_identity: duplicate_identity
PASS marker_only: marker_only
PASS current_null: current_null_version
PASS two_latest: latest_state_unresolved
PASS rolled_up_prefix: scope_unresolved
15/15 known-answer cases; no AWS requests
```

Both local runs produced identical stdout; the script's SHA-256 did not change. These tests show the fixture flags missing pagination, duplicate item identity and incompatible latest states, while preserving a literal null version. The function's `scope_confirmed` input is an author-supplied training assumption, not the product of permission or provenance verification. It deliberately expects both synthetic continuation fields in its own page model and cannot validate every legitimate provider response shape. It does not decode S3 object names, retrieve bytes or assess concurrent mutation.

To exercise a new finding, duplicate only this synthetic local script and add a known-answer training case, such as a marker beside two noncurrent data versions. Record the expected classification before running. No AWS account, storage fees, credentials, upload, retrieval, deletion or actual object data is needed.

## 7. Report version evidence without overstating recovery

A defensible inventory finding specifies the provider, acquisition time, exact selection scope, missing pages or errors, available version identities and the difference between metadata-only and content-verified records. Sample report language for a fictional situation:

> Within the reviewed version-list export for the stated key and acquisition interval, the latest listed record was a delete marker and a noncurrent data-version record was also listed. The earlier version's object bytes were not acquired or independently verified. No inference is made about unlisted history or the identity responsible for creating the marker.

For a recovery-readiness question, separately inventory retrieval rights and archive constraints, authorized restoration scope, preserved copies and any independently tested restoration. The [backup restoration acceptance guide](/writing/backup-restore-evidence-acceptance/) explains why inventories alone are insufficient to establish recoverability. No tool or versioning configuration can guarantee recovery of all past object bytes.

## Primary references

Reviewed December 28, 2026:

- AWS, [S3 versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) — bucket states and legacy version IDs.
- AWS, [ListObjectVersions API](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectVersions.html) — selection, markers, parse caveats and pagination.
- AWS, [Delete markers](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) and [GetObject API](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) — current-state representation, version-specific access and limitations.
- AWS, [S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) and [Lifecycle expiration](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) — retention and version availability.
- AWS, [Object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity-upload.html) — provider checksum definitions and verification.
- AWS, [CloudTrail data event logging](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) — activity-log scope and selection.
