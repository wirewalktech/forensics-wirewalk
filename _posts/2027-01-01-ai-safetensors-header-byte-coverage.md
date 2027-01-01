---
title: "Safetensors evidence: verify declared tensor byte coverage without loading a model"
seo_title: "Safetensors Header and Tensor Byte Coverage Forensics"
description: "Reconcile header lengths, typed tensor offsets, coverage and preserved byte identity using a closed 13-case inert-file exercise."
slug: "ai-safetensors-header-byte-coverage"
permalink: "/writing/ai-safetensors-header-byte-coverage/"
date: "2027-01-01T17:08:00-05:00"
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: "2027-01-01T17:08:00-05:00"
version: "1.0"
doc_id: "WW-F-A-0220"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["AI security", "Evidence quality", "Tool validation", "Software supply chain"]
tools: ["Safetensors", "SHA-256", "Python"]
platforms: ["Cross-platform", "Linux"]
artifact_types: ["Safetensors header", "Tensor offset table", "Model artifact manifest"]
filesystems: []
methods: ["Byte-range reconciliation", "Known-answer validation", "Scope assessment"]
level: "Advanced"
use_cases: ["Model release verification", "Software supply-chain review", "Analyst training"]
version_scope: "Safetensors v0.6.2 format README; CPython 3.12.16 closed U8/F32 subset only."
execution_status: "13 inert synthetic byte cases executed twice with matching output. No safetensors library, numerical loader, real model, real evidence or deployment tested."
prerequisites: ["Basic little-endian integer and half-open interval concepts", "Authorized review copy and separate artifact manifest", "Python 3.12 for the offline exercise"]
related: ["verify-ai-model-bundle-membership-and-digests", "ai-onnx-external-tensor-evidence", "ai-model-card-evaluation-release-binding", "sha256-file-manifest-verification"]
ai_pillar: "Security of AI"
series_id: "A09"
content_sha256: 8e63a3dad6822b9db26f079ab47b86216d68524d8d133e240b66bdbf310b3a79
---

A model artifact can contain the expected tensor names but still be incomplete or inconsistent as a byte representation. An examiner who receives an approved copy of a weight file must first establish what bytes were received and which parts the format claims describe tensor data. Loading the model does not substitute for that examination, and a file that satisfies the format constraints is not necessarily a legitimate, safe or useful model.

This guide considers only a preserved file and its recorded release context. The companion exercise constructs small inert byte strings entirely in memory. Do not open a model, execute a model format, import custom loaders, collect model secrets or connect to a repository to complete the exercise. Preserve the original authorized copy, including discrepancies, rather than trying to repair a header so that it loads.

## 1. Locate the tensor data relative to the correct origin

The [Safetensors v0.6.2 format README][format] describes an eight-byte little-endian unsigned header-length field, a UTF-8 JSON header of the specified length, and the data buffer following it. The header associates tensor names with a data type, shape and two data offsets. It can also contain a special metadata entry whose dictionary values are strings. The project prohibits duplicate JSON keys and requires coverage of the entire data buffer without holes. These rules are distinct from the identity of the supplier and from the semantics of a model.

If a header length is N, the data buffer begins at byte 8+N of the file, counting the beginning as zero. A tensor's two offsets are relative to this buffer, not to the file's beginning. The first offset is included; the last is excluded. If a tensor's relative interval is [4, 8), its corresponding absolute interval is [8+N+4, 8+N+8). The interval is four bytes long regardless of N.

For simple whole-byte data types, calculate the expected length from the product of the dimensions times bytes per element. A scalar has an empty dimension list and contributes one element under this convention. A tensor with a dimension of zero has zero elements; do not mistake an empty span for missing bytes solely because its length is zero. More complex packing rules are beyond this exercise.

| Evidence element | What it establishes | What it does not establish |
| --- | --- | --- |
| Whole-file byte digest and size | Identity of the acquired copy under a specified digest convention | Source attribution or approval |
| Header bytes and parser/version | The exact claimed tensor inventory inspected | Completeness of a multi-file model release |
| Buffer-relative intervals and lengths | Which ranges are described by the header | Correctness or intent of the tensor values |
| Shape and data type | Declared representation and expected byte count within a known profile | Architecture compatibility or useful inference |
| Release manifest and authenticated approval | An independent basis for expected file membership and identity | Integrity of a separately observed runtime model |

## 2. Audit the boundary, not the numeric content

First identify the exact model release and the acquisition boundary. A collection can include multiple weight files, standalone configuration, tokenizer data and other dependencies. Record the name and immutable identity of each retained item; the [model-bundle membership guide](/writing/verify-ai-model-bundle-membership-and-digests/) describes a separate reconciliation gate. No successful parse of one weight shard demonstrates the completeness of the others.

Second assess the preserved file length and header length before representing any interval. Integer conversions must be exact and bounded. A plain JSON dictionary reader can silently keep the last occurrence of a repeated key, hiding ambiguity in the original record. Use a reviewed parser that explicitly handles duplicate-key rejection within the selected format version. Record the original header bytes and parser result separately; do not overwrite a malformed original with reserialized JSON.

Third reconcile each tensor's span against the buffer bounds and the expected byte count for its declared type and shape. Sort ranges by their boundaries to check continuity under the selected profile. An out-of-range end, unexpected overlap, gap or unindexed trailing bytes demands explanation and review. A discrepancy could reflect an incomplete acquisition, incompatible parser, conversion defect or a different file type; the failed test alone does not establish which.

Finally separate byte representation from statistical inspection. The format specification explicitly does not establish validity of tensor values such as NaN or infinity. A well-formed tensor may contain unexpected numeric values, and a complete model artifact might not be the artifact actually served. A format-aware byte check intentionally does not deserialize the array into a numerical framework or run inference.

## 3. Run the closed classroom comparison

Download [lab.py](/assets/labs/ai-safetensors-header-byte-coverage/lab.py), [observations.txt](/assets/labs/ai-safetensors-header-byte-coverage/observations.txt), [README.md](/assets/labs/ai-safetensors-header-byte-coverage/README.md) and [SHA256SUMS](/assets/labs/ai-safetensors-header-byte-coverage/SHA256SUMS). In a disposable offline directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script accepts no external file input. It constructs all byte strings internally from inert synthetic bytes. Its narrow classroom profile admits only U8, F32, bounded dimensions, a maximum header length of 4096 bytes and three exact tensor descriptor fields. These bounds are exercise choices, not the Safetensors library's complete compatibility rules or limits. A rejected profile may be a legitimate non-profile artifact; it is not automatically a corrupt file. The script is not a general-purpose forensic parser, a hardened model loader or a differential comparison against the Rust implementation.

One passing fixture has a four-element U8 tensor at offsets 0 through 4 and an F32 scalar at offsets 4 through 8. All eight data bytes are zero. Other cases vary the header, shape/length, boundaries or metadata. Two actual CPython 3.12.16 runs produced identical output. Selected lines are:

```text
contiguous bounded-coverage
empty-tensor bounded-coverage
metadata-strings bounded-coverage
short short-prefix
header-extends-file header-length
short-data offset-range
size size-mismatch
gap gap-or-overlap
overlap gap-or-overlap
tail unindexed-tail
duplicate duplicate-key
metadata-object metadata-value
non-profile unsupported-profile
PASS 13 closed inert-byte cases; no model loader
```

The fixture compares each returned label with a predeclared known answer. The distinction between the short-data case and the unindexed-tail case is important: one header describes bytes absent from the buffer and the other leaves acquired bytes undescribed. Both require preservation, but not the same diagnosis. No performance, memory-mapping, production compatibility or exploit-resistance claims follow from these tests.

## 4. Prepare an independent inventory and discrepancy record

A reviewer should be able to reconstruct the comparison without loading a model. Retain the original artifact identifier, size, digest algorithm and result, authority and acquisition time, parser and exact version, declared data buffer origin, range table, per-type assumptions and every category of unexamined field. A reviewing engineer should independently reconcile a sample of arithmetic and inspect the original header under the approved access restrictions. Treat metadata as source assertions rather than authoritative evidence of training or ownership.

Where an artifact references other files, retain those dependencies and their independently trusted expected values; the [ONNX external-tensor guide](/writing/ai-onnx-external-tensor-evidence/) discusses another format's distinct dependency boundary. These formats are not interchangeable.

A narrowly justified conclusion might state that the reviewed U8/F32 inventory described the entirety of the eight synthetic payload bytes under the declared exercise profile. A real release decision additionally requires verified membership, authenticated expected digest evidence, compatible runtime identity and whatever independent security assessment the release requires. No conclusion about training quality, inference behavior, authorship or an attack is supported by a successful range comparison.

## Primary reference and scope

- [Safetensors project format specification, v0.6.2 README][format]. The format statements are version-pinned; the local standard-library fixture tests a deliberately restricted subset and never invokes Safetensors.

[format]: https://github.com/huggingface/safetensors/blob/v0.6.2/README.md#format
