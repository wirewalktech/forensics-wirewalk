---
title: 'Google Cloud Storage evidence: distinguish object generation, metadata revision
  and deletion state'
seo_title: Google Cloud Storage Forensics — Generation and Metageneration
description: Assess Cloud Storage object identity, metadata revisions, versioning
  and soft-delete coverage with a closed twelve-check synthetic worksheet.
slug: gcs-generation-metageneration-evidence
date: '2027-01-01T12:16:42-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T12:16:42-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/gcs-generation-metageneration-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Cloud evidence
- Evidence preservation
- Evidence quality
- Data recovery
tools:
- Google Cloud Storage
- Python
platforms:
- Google Cloud
- Cross-platform
artifact_types:
- Object generation
- Object metadata
- Object state inventory
- Synthetic evidence worksheet
filesystems: []
methods:
- Identifier scope comparison
- Known-answer validation
- Coverage assessment
level: Intermediate
use_cases:
- Cloud evidence readiness
- Defensive cloud incident response
- Examiner training
version_scope: Google Cloud Storage object metadata, request precondition, Object
  Versioning and soft delete documentation reviewed January 1, 2027; closed CPython
  3.12.16 worksheet.
execution_status: Twelve closed invented-record classifications passed in two byte-identical
  local CPython 3.12.16 runs. No Cloud Storage bucket, API, SDK, account, object bytes,
  service restoration or provider precondition behavior tested.
prerequisites:
- Evidence preservation fundamentals
- Basic object storage and metadata concepts
- Disposable local Python teaching environment
related:
- google-cloud-audit-log-coverage
- aws-s3-object-version-inventory-evidence
- sha256-file-manifest-verification
- build-an-evidence-preservation-record
doc_id: WW-F-A-0145
content_sha256: b90a1f71886157fecfd4ef4b25d37a4a56272827e544be0e74827c25b60c89e6
---

An approved cloud inventory identifies a file-like object in a bucket. A later metadata export shows a revised record, while an administrator's preserved recovery worksheet mentions an older version. The object name is unchanged. Before correlating these records, establish whether they describe the same stored data generation or merely the same label, and whether the relevant metadata revision matches.

This is an educational review method for Google Cloud Storage. It is not a native API tutorial, a restoration recipe or a guarantee that a previous object is recoverable. No cloud resources are accessed or modified. The accompanying local exercise compares invented records; a separate authorized acquisition process is required for actual evidence.

## 1. Build a version-specific identity rather than a pathname key

The [Cloud Storage object metadata reference](https://docs.cloud.google.com/storage/docs/metadata) describes two numeric properties with different scopes. A data version has a generation identifier. Replacing the data under the same object name produces a new generation; its numeric value is not a guaranteed increasing sequence. Two different names need independent scope even if their numbers coincide. Each data generation starts its own metadata revision numbering at one, with subsequent metadata changes advancing the metageneration for that data generation.

Preserve the cloud account and authorized project/bucket context, exact object name, generation and metadata revision. For ordinary versioned object inventories, use (bucket identity, literal object name, generation) as the data identity tuple and extend it with metageneration for metadata revision identity. Keep the source export's observation time and state separate from those tuples. Google's soft-delete guide describes a rare exception in hierarchical-namespace buckets: folder renames can leave distinct soft-deleted objects with the same path and generation. Preserve the distinguishing restore token in that context, alongside the documented bucket and object identity; never use this classroom tuple as a substitute for endpoint-specific identity requirements.

Do not sort generation numbers and call the sorted order a timeline. Instead record documented historical observation times, operation events, explicit source mappings and time coverage. Export tooling also must preserve exact identifier representation. A large decimal number interpreted through an imprecise floating point representation may compare identically to a neighboring number. Preserve raw decimal strings from the export, validate using an appropriate exact representation, and document any normalization.

| Observation | What it supports | What it does not establish |
| --- | --- | --- |
| Same authorized bucket and name | Same logical label within that scope | Same stored data generation |
| Matching generation; different metageneration | Same data-generation identity, different metadata revision | Identical metadata |
| Different generation; same metageneration | Distinct data-generation identities | Numeric ordering in time |
| Same scoped generation and metageneration | Identifier agreement | Actual acquired byte agreement, source authenticity |
| Different bucket or name; equal numeric fields | Numeric coincidence | Same object |

If the finding depends on exact bytes, preserve authorized acquired representations and compute an independent hash for those bytes. Provider metadata or checksums have their own representation and coverage rules: distinguish a stored object representation from any decompression, encoding or derivative in the acquisition path. The broader [file manifest verification guide](/writing/sha256-file-manifest-verification/) explains why an integrity comparison is narrower than a provenance conclusion.

## 2. Review acquisition races without changing the source

Metadata may be observed in one approved request and bytes in another. If the object name resolves to a different generation between those operations, recording both under the original label creates a misleading evidence package.

Google's [request preconditions reference](https://docs.cloud.google.com/storage/docs/request-preconditions) explicitly addresses consistency between successive data and metadata retrievals. The documentation supports generation conditions and metadata revision conditions; it warns against relying on the metadata revision alone because another generation may coincidentally share that number. The JSON API's matching-generation condition fails with HTTP 412 if its target does not meet the requirement. This is an evidence acceptance boundary: a failed condition is not a reason to substitute latest data or to retry against a different version without documenting the change and obtaining appropriate authorization.

An acquisition specification should require the approved administrator or examiner to retain the exact requested generation, applicable metadata revision, matching response identifiers, response time, failure status, representation details and the resulting independent content hashes. Retain source request/response provenance where available without storing unnecessary authentication material. The specific API and permission context must be reviewed with the authorized operator; no cloud commands, credentials or write requests are needed for this classroom exercise.

If an approved export supplies metadata but not version-bound bytes, label it as an inventory observation. If bytes are collected from a later approved generation, preserve the identities separately. Do not alter object metadata, retention policies, versioning or soft-delete configuration during assessment.

## 3. Distinguish live, noncurrent and soft-deleted objects

The [Object Versioning documentation](https://docs.cloud.google.com/storage/docs/object-versioning) describes behavior when the feature is enabled: in its documented ordinary object-name replacement/deletion cases a previous live version can become noncurrent. Noncurrent versions keep the object name but require version-inclusive inventory scope. Existing noncurrent versions are not automatically removed just because future accumulation is disabled. Lifecycle rules and explicit version removals may affect them. Do not infer that today's configuration was active during an earlier time window.

[Soft delete](https://docs.cloud.google.com/storage/docs/soft-delete) is a distinct retention state. Google describes a policy-dependent interval during which qualifying deleted resources remain retained but subject to that feature's access and restore semantics. The documentation limits normal operations on retained soft-deleted resources to listing and restoration, rather than reading the deleted payload in place. The currently documented default duration is seven days for supported new buckets; the actual historical policy and applicability need verification. Policy changes do not retroactively reassign already deleted resources' retention duration. Bucket deletion, object lifecycle behavior and explicit version identity matter to the interpretation. A live-object-only inventory is not a complete list of all potentially retained object states.

A restoration is not a read-only preservation step. Google's restore documentation describes creation of a new live generation and potential replacement of a current live version. Therefore a previously restored object should be documented as a new identity with explicit derivation from a preserved source version, not quietly relabeled as the original. Never invoke restoration, rename an object, or change its holds or retention to test a theory on a production bucket. For actual urgent preservation or recovery, coordinate separately with authorized operators, counsel if needed, and a qualified examiner.

Evidence that a state exists is not evidence that a given investigator has permission to access it. A state-listing result is bounded by feature configuration, endpoint, time, requested filters, page continuation and authorized visibility. Report missing generation searches under that exact scope, not as proof that a generation never existed.

## 4. Reproducible closed comparison worksheet

Download all four companion files: [README](/assets/labs/gcs-generation-metageneration/README.md), [Python exercise](/assets/labs/gcs-generation-metageneration/lab.py), [recorded observations](/assets/labs/gcs-generation-metageneration/observations.txt), and [SHA-256 manifest](/assets/labs/gcs-generation-metageneration/SHA256SUMS). Use a disposable local training directory. Inspect the source before execution; it uses only hardcoded invented records and the Python standard library. It accepts no external inputs, uses no SDK, makes no network requests and modifies no objects.

After independently verifying file hashes, execute the enclosed script twice with the same interpreter. Compare outputs, accounting only for a different interpreter version if reproducing elsewhere.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
python3 -I lab.py
```

The author executed the two runs with CPython 3.12.16 and compared transcripts byte-for-byte. All three manifest entries checked successfully. The following selected lines were recorded from the actual exercise; the full transcript is available above.

```text
CPython 3.12.16 | closed invented export records
PASS 03: replacement resets metadata revision -> different data generations
PASS 07: adjacent large decimal strings remain distinct -> different data generations
PASS 09: same key but state changed -> state observation mismatch
PASS 10: soft-deleted state not interchangeable with noncurrent -> state observation mismatch
PASS 11: restore creates new generation in worksheet -> data identity mismatch
PASS 12: identity and state do not establish byte integrity -> identifier and state agreement; bytes not checked
12/12 known-answer classifications passed
```

The exercise deliberately assigns a lower numeric generation to a later hypothetical replacement and holds exact decimal strings that exceed typical binary floating point safe integer precision. Both demonstrate why identity comparison is not chronological inference and why serialization choices matter. A second comparison function checks agreement between an invented inventory record and an invented returned record, including state. Even perfect agreement is explicitly not byte verification.

This is a known-answer review worksheet, not an API simulation or tested claim about actual Cloud Storage restore, version retrieval, retention, permissions, consistency guarantees, data bytes or error semantics. It does not verify the historical existence of a generation. Remove only the disposable teaching directory to finish.

## 5. Build a report that can be independently reproduced

Start with an inventory ledger containing source reference, authorized scope, bucket and name, exact generation and metageneration, state, observation timestamp, policy context, collection mode and export completeness. Keep audit records in a separate ledger; the [Cloud Audit Logs coverage guide](/writing/google-cloud-audit-log-coverage/) explains why log availability varies by operation class and historical configuration. Cross-reference a version identity to any independently preserved bytes and hash records, and document each derived copy with its own identity.

For a questioned metadata change, compare the same scoped data generation, retained metadata revisions, source observations, and supporting operation evidence. If the older metadata revision was never independently preserved, its earlier value remains unresolved. For a questioned replacement, establish version-specific references and independent temporal evidence. For a restoration event, distinguish restored generation from the original retained generation.

A defensible report names the observed identifiers and relevant policy/visibility limits, preserving raw values and all inconsistent records. It does not convert an object-name match into byte identity, a revision number into an attribution, or a current policy into historical availability. It describes actual examined material only. A qualified examiner and authorized cloud administrator should evaluate real object acquisition, time-sensitive retention and evidentiary requirements; legal counsel should resolve scope and preservation obligations when applicable.
