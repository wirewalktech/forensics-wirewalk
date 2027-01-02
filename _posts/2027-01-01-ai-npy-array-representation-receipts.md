---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0260
content_type: Research & Evidence Methods
format: Reproducible lab
platforms:
- Cross-platform
filesystems: []
level: Intermediate
slug: ai-npy-array-representation-receipts
title: 'NumPy NPY tensor evidence: distinguish stored bytes, numeric dtype, order
  and logical array equality'
seo_title: 'AI NPY Array Evidence: Shape, Dtype, Byte Order and File Integrity'
description: Compare generated numeric NPY arrays in NumPy 2.3.5, inspect header and
  payload boundaries, and distinguish a matching value comparison from exact representation
  or complete-file identity.
topics:
- AI security
- Model provenance
- File formats
- Evidence quality
tools:
- NumPy
- Python
- SHA-256
artifact_types:
- NPY array header
- Numeric tensor
- Payload bytes
- Representation receipt
methods:
- Byte boundary verification
- Hash verification
- Known-answer validation
use_cases:
- AI model bundle review
- Data interchange assurance
- Examiner training
version_scope: NumPy versioned 2.3 documentation; native NumPy 2.3.5, CPython 3.12.16;
  NPY format 1.0 simple numeric arrays.
execution_status: Nineteen native known-answer checks repeated twice with byte-identical
  output using generated in-memory NPY files only. No real tensors, model loader,
  estimator, external file, object array or production workload tested.
prerequisites:
- Array shape and dtype concepts
- Digest scope
- Approved isolated Python environment
related:
- ai-safetensors-header-byte-coverage
- ai-onnx-external-tensor-evidence
- ai-arrow-schema-metadata-evidence
- verify-ai-model-bundle-membership-and-digests
ai_pillar: Security of AI
series_id: A09
permalink: /writing/ai-npy-array-representation-receipts/
content_sha256: 84bb7ebc6ed6f73f5d11c751a9ae1e253dacd7a89ee10092ec6db7c7112b1d1b
---

An approved model release bundle contains a numeric array stored as a NumPy NPY file. A comparison of its loaded values against the accepted reference succeeds. However, the archived and delivered file digests differ. The examination must identify whether the difference is explained by representation, whether the representation was permitted and whether the full stored object was consumed.

This is not necessarily a contradiction. The numeric array, its NPY representation and the file containing that representation answer different identity questions. This reference tests controlled numeric NPY specimens under NumPy 2.3.5, independently of any machine-learning model or inference runtime.

## 1. Record the stored representation before interpreting values

The [NPY format reference][format] specifies a format for storing array information, including shape, data type and memory ordering. A file includes a magic prefix and format version, then a header whose details depend on the version. In the NPY 1.0 cases used here, the [header reader][header] returns shape, whether the stored array is Fortran-ordered and its dtype, leaving the read position beyond the header. The data bytes following that position are a distinct scope from the header and the entire stored object.

In these simple fixed-width numeric arrays the intended payload byte length is the product of the declared dimension sizes times the element width. This arithmetic is not a general validation procedure for every possible NPY dtype or encoding. In particular, object-containing arrays introduce separately documented serialization concerns. The [NumPy load API][load] warns about object arrays using Python pickle and about trust boundaries for loading. The specimen code generates only bounded numeric data; it explicitly sets `allow_pickle=False` and retains default header size controls. Do not load arbitrary or unfamiliar binary artifacts using potentially executable deserialization. This demonstration is not an untrusted-file parser or a safe sandbox claim.

| Evidence question | Distinct receipt |
| --- | --- |
| Same stored file? | Whole original byte digest against an independently established expected digest |
| Same declared representation? | Header version, dimensions, dtype and storage order |
| Complete expected numeric payload? | Format-specific byte boundary and independently established expected coverage |
| Same represented numeric values? | Defined comparison function, options, shape and dtype observations |
| Same model interpretation? | Independently approved tensor identity, axis meaning, type and consumer-version contract |

A single equality result cannot substitute for all five checks. The shape and dtype may be meaningful even when individual values compare equal. A stored numeric array also supplies no inherent proof that its stated use in a model was authorized.

## 2. Build representations whose expected difference is known

The classroom reference has two rows and three columns of small integers. The native library generates five NPY objects, all in memory:

| Specimen | Declared shape | Storage layout | Element type |
| --- | --- | --- | --- |
| little_c | (2, 3) | C order | little-endian 16-bit integer |
| little_f | (2, 3) | Fortran order | little-endian 16-bit integer |
| big_c | (2, 3) | C order | big-endian 16-bit integer |
| flat_c | (6,) | C order | little-endian 16-bit integer |
| wide_c | (2, 3) | C order | little-endian 32-bit integer |

The C-oriented and Fortran-oriented sequences preserve logical indexing but organize the values differently in memory and on disk. The byte-order variant uses a different byte ordering for each integer. The flattened variant holds the same sequence of integers under a different shape, and the wider variant preserves the same numeric values using twice the per-element bytes.

Any one of these representational differences could be either intended or disallowed under an independent release specification. In a real review, a permitted type conversion may require range, precision, overflow and consumer-compatibility checks. The test uses exact small integers so that those additional numerical questions are intentionally excluded.

## 3. Inspect the versioned header and compare values

Download the [lab source](/assets/labs/ai-npy-array-representation/lab.py), [README](/assets/labs/ai-npy-array-representation/README.md), [actual observations](/assets/labs/ai-npy-array-representation/observations.txt) and [SHA-256 manifest](/assets/labs/ai-npy-array-representation/SHA256SUMS). Execute in an approved isolated Python environment with NumPy 2.3.5. The program creates bytes in memory, verifies the exact known NPY version, reads the headers and loads only its own numeric specimens. No external file path or request is accepted.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The [array_equal reference][equal] describes a predicate comparing shape and elements; it has a separately configurable NaN option. It is not a byte identity predicate. In these particular integer cases two runs produced identical transcripts. Selected lines follow (each header tuple contains shape, Fortran-order flag, dtype string and available bytes after the header):

```text
little_c_header: ((2, 3), False, '<i2', 12)
little_f_header: ((2, 3), True, '<i2', 12)
big_c_header: ((2, 3), False, '>i2', 12)
flat_c_header: ((6,), False, '<i2', 12)
wide_c_header: ((2, 3), False, '<i4', 24)
flat_c_values_equal: False
wide_c_values_equal: True
five_distinct_file_digests: 5
19 known-answer checks passed.
```

The full transcript also reports value equality for both storage orders and the byte-order variant. The flattened shape fails despite carrying the same number of values. The native test establishes only these cases; comparisons involving floating-point precision, NaN, structured dtype fields or other semantic conventions require their own criteria. It is important to keep the representational differences visible rather than silently normalizing them before the initial integrity check.

## 4. Examine coverage beyond the first decoded array

The fixture appends exactly five inert bytes to the generated reference and reads the first NPY representation using an in-memory file object. The native library returns the expected array. The application then reads the rest of the buffer and reports those five remaining bytes:

```text
appended_read_values: True
remaining_bytes: b'extra'
trailing_digest_differs: True
```

This is a controlled demonstration that success decoding one array from a stream is not proof that the whole supplied byte object was consumed. The remaining bytes are accounted for explicitly, and the appended object's full digest differs. The fixture does not claim the extra bytes imply an attack, that arbitrary trailing bytes are acceptable or that this result generalizes to other readers or malformed data. The authorized container or stream specification may allow multiple consecutive representations or may require an exact single object. State the actual rule before interpreting a discrepancy.

In a real model package assessment, match every representation to its expected component identity and declared byte boundary, rather than comparing only a guessed first array. If actual contents are larger than a safe review budget or the format differs from expectation, stop and record the limitation. The [model bundle membership reference](/writing/verify-ai-model-bundle-membership-and-digests/) discusses separate container membership checks.

## 5. Document type and representation uncertainty

Retain the original digest, expected release digest and provenance, file length, verified format version, header and numeric payload receipt, any remaining bytes, comparison options, library version and accepted conversion specification. Preserve originals and conduct transformation or export only on approved working copies. If the representation changed but values compare equal, report both facts and the specific comparison method. Confirm separately that the intended consumer expects those dimensions, dtype and axis meanings; no value comparison proves an array served as a particular model weight.

This is an isolated numeric-format experiment, not a model compatibility test, data recovery guarantee or parser safety validation. No real model package was examined, and the in-memory exercise needs no rollback.

**Source scope:** NumPy 2.3 documentation reviewed January 1, 2027 ET; executed CPython 3.12.16 with NumPy 2.3.5. Only the generated simple numeric NPY 1.0 objects were tested.

[format]: https://numpy.org/doc/2.3/reference/generated/numpy.lib.format.html
[header]: https://numpy.org/doc/2.3/reference/generated/numpy.lib.format.read_array_header_1_0.html
[load]: https://numpy.org/doc/2.3/reference/generated/numpy.load.html
[equal]: https://numpy.org/doc/2.3/reference/generated/numpy.array_equal.html
