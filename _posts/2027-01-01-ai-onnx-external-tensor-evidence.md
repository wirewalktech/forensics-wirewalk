---
title: 'ONNX external tensor evidence: reconcile model references with exact dependency
  bytes'
seo_title: 'ONNX External Tensor Data: Dependency Evidence and Range Review'
description: Preserve the model and external-data inventory, distinguish named dependencies
  from exact byte extents, and test a closed evidence-reconciliation worksheet.
slug: ai-onnx-external-tensor-evidence
permalink: /writing/ai-onnx-external-tensor-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0191
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Evidence quality
- Software supply chain
tools:
- ONNX
- Python
platforms:
- Cross-platform
artifact_types:
- Model metadata
- Tensor reference
- File manifest
- Byte range
filesystems: []
methods:
- Dependency inventory
- Known-answer validation
- Hash verification
- Scope assessment
level: Intermediate
use_cases:
- AI model release review
- Independent reproduction
- Defensive integrity review
version_scope: ONNX v1.19.1 ExternalData documentation (pinned release); closed local
  inventory lab in CPython 3.12.16.
execution_status: 14 known-answer checks passed twice with byte-identical recordings.
  Toy byte arrays only; no ONNX model or parser loaded, no model inference or release
  authenticity verified.
prerequisites:
- Hash and manifest fundamentals
- Byte offsets
- Authorized offline working copies
related:
- verify-ai-model-bundle-membership-and-digests
- ai-model-serving-rollback-dependency-evidence
- ai-execution-replay-reproducibility-evidence
- sha256-file-manifest-verification
- ai-gated-model-distribution-copy-evidence
ai_pillar: Security of AI
series_id: A09
content_sha256: 76b4d9528b01cee10dfaea6be789966b02aa09e6f40be4401ed32a5f9a5223f5
---

An ONNX model is handed over as a single file, with a valid cryptographic digest. A separate directory of large binary objects also arrives. The release verifier confirms the model digest and reports that the same model was delivered. What has actually been established? If tensor data resides outside the model protobuf, the model file can identify bytes in the other files without containing them. Hashing that model alone cannot establish the identity of bytes it refers to.

This article considers an authorized, offline artifact review, not model execution. It starts after a competent reviewer has extracted an inventory of references from a working copy using an approved, version-identified method. The purpose is to qualify evidence at the file and byte-range layers, preserve exceptions, and avoid overstating what a matching manifest establishes.

## 1. Separate serialized model structure and tensor data

ONNX v1.19.1's [External Data documentation][onnx] describes two relevant TensorProto fields: `data_location` and `external_data`. External references contain string key-value pairs; the documented location is relative to the stored model directory. Offset and length are optional; the optional checksum refers to the file at that location and the documented algorithm is SHA-1, not SHA-256. The documentation also describes model-loading APIs and large-model checker constraints. It is a format and implementation reference, not proof that every parser handles every malformed value identically.

A model digest is an identity for the preserved serialized bytes. External-object digests identify separately acquired bytes. An extraction record associates a tensor's position or stable identity in that serialized structure with its recorded reference. These are complementary:

| Layer | Record to preserve | Finding it can support |
| --- | --- | --- |
| Serialized graph | Immutable acquired copy, bytes and digest | Which serialized artifact was reviewed |
| Extracted reference | Parent location in the graph, data-location state, original key-value pairs, extractor identity | Which external location and extent the extractor reported |
| External object | Authorized relative member identity, acquisition scope, byte count, SHA-256 | Which physical bytes were available for this review |
| Reconciled extent | Numeric offset, length, range and reconciliation state | Whether the stated extent is covered by the acquired object |
| Runtime | Actual deployed identities, version and load record, if authorized | Separate evidence about what was actually loaded |

A relative path is not a globally unique artifact ID; its meaning depends on the directory context and preservation scheme. Two different deliveries can contain the same relative filenames and lengths with different contents. Never resolve unknown references on an uncontrolled host. A reviewer should operate against an approved, bounded package inventory; refer ambiguous, missing or unexpected references to the appropriate authorized maintainer.

## 2. Treat the range as its own evidence object

For a file of N bytes, a finite interval starting at integer offset S with length L represents the half-open interval from S through S+L, excluding the endpoint. For a complete interval with nonnegative integers, a simple bounds requirement is S <= N and L <= N-S. The subtraction form makes the boundary explicit and avoids relying on an overflow-prone sum in a fixed-width representation.

This is a structural coverage check, not a tensor-validity check. A tensor could have the wrong type, dimensions, encoding, byte order or semantic value, although its named extent falls inside the agreed file. A valid external file digest also does not prove that a particular tensor refers to an intended subsection. Conversely a short acquired copy does not prove that the original model was defective; acquisition truncation is another possibility.

Do not treat a missing offset or length as zero without documenting the exact parser/version semantics and evidence supporting that treatment. The worksheet in this article requires explicit finite intervals; it declares omitted values unresolved by design and does not imitate ONNX defaulting behavior. Similarly an empty range is a review event, not automatically format-invalid. A separate shape/encoding assessment may determine whether zero data bytes are legitimate.

Maintain separate rows even if multiple tensor references share a data file. Two rows may name different extents in the same file. Overlap or gaps might be intentional and should be documented rather than silently eliminated; byte overlap alone does not prove alteration. Count file-level integrity checks separately from reference-level range checks.

## 3. Review a closed acquisition receipt

Use the [Python worksheet](/assets/labs/ai-onnx-external-tensor-evidence/lab.py), [recorded observations](/assets/labs/ai-onnx-external-tensor-evidence/observations.txt), [README](/assets/labs/ai-onnx-external-tensor-evidence/README.md) and [SHA-256 manifest](/assets/labs/ai-onnx-external-tensor-evidence/SHA256SUMS). Verify the downloaded bytes and inspect the script:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

No ONNX dependency is needed. The fixture explicitly approves two inert eight-byte arrays, corresponding to two imagined external objects. Their bytes are created in memory: no paths or supplied files are actually opened. Each candidate row supplies a location, offset and length; the workbook's own rules require membership and whole-object digest consistency before range coverage.

The test checks the first and second halves of one array, another subrange, a complete second array, overlapping end conditions, negative and non-integer extents, missing extent fields, an unapproved member, a missing object and a changed object. In the last case, the first requested four bytes are unchanged but the last four have changed; whole-file digest reconciliation fails before the range is marked covered.

The following are excerpted actual observations, with test numbering retained:

```text
case 01: covered:41424344
case 02: covered:45464748
case 05: out-of-bounds
case 07: empty-review
case 10: unresolved-extent
case 13: missing
case 14: file-digest-mismatch
PASS 14 closed inventory checks; no ONNX parser or model
```

The labels are classroom decisions. `covered` means a specific included interval passed the supplied fixture conditions. It does not indicate that the bytes decode into a valid tensor, a trained system or authentic released weights. With no genuine model or parser involved, the experiment verifies the method's chosen bookkeeping on known answers only.

## 4. Request a dependency-aware model delivery record

For a real approved examination, ask the responsible collector for, rather than infer, the following:

1. Acquisition boundary, model-copy identity, directory context, custody and exact digest of every permitted delivered member. Record missing, withheld and intentionally excluded objects distinctly.
2. The authoritative extracted reference inventory: extractor version, parameters, supported scope, errors, repeated keys and any transformed metadata; retain original records before normalization.
3. For each external reference, a conservative reconciliation against the approved inventory, with original fields and normalized numbers kept separate. Record whole-file digest and row-level extent status; do not silently synthesize default values.
4. If separately authorized, a version-identified test of parser and tensor interpretation on an approved isolated copy, using a known-answer reference and documenting tool limitations. A passed workbook is not evidence that native loading works.
5. If the question concerns deployment, actual released and deployed artifact identities, loader/runtime version, configuration and independent deployment receipt. Do not assume an inventory represents what a service actually loaded.

The receiving party may need an explicitly documented trusted reference manifest or signed release provenance to answer an authenticity question; an independently calculated digest of the examined copy alone only identifies that copy. The [model bundle guide](/writing/verify-ai-model-bundle-membership-and-digests/) explains the file-level distinction. A deployment comparison also needs provenance from the applicable execution environment.

## 5. Record qualified outcomes rather than a global verdict

A report might state: "The serialized object and its two authorized external files matched the reviewed manifest; 47 extracted references had finite extents inside those files. One reference omitted its length and was not resolved by this procedure. Native loading, tensor type/shape validation, provenance authenticity and production use were outside scope." The quantities in this sentence are a hypothetical reporting pattern, not measured model results.

If reconciliation fails, retain the original artifact IDs and the exact row-level exceptions. Distinguish missing evidence from observed mismatch and distinguish both from a claimed substantive change to the model. Do not attempt to repair a preserved delivery or execute a model to make the inventory loss disappear.

The independent reviewer should be able to repeat a range calculation using the preserved manifest, original fields and recorded parser version. If even one parent layer is unknown, label that uncertainty explicitly. That practice is valuable to incident response, model-release governance and later independent forensic examination even when no final conclusion about model safety is supportable.

## References

- [ONNX v1.19.1 External Data documentation — TensorProto `data_location`, `external_data`, external file bytes and checker scope][onnx].

[onnx]: https://raw.githubusercontent.com/onnx/onnx/v1.19.1/docs/ExternalData.md
