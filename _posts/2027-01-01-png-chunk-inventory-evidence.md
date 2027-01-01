---
title: 'PNG image evidence: inventory text chunks, offsets and CRC limits'
seo_title: 'PNG Forensics: Text Chunk Inventory and CRC Limits'
description: Reproduce a nine-check synthetic PNG container exercise and distinguish
  repeated metadata keywords, CRC checks and source provenance.
slug: png-chunk-inventory-evidence
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/png-chunk-inventory-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Document evidence
- Data formats
- Documentation
tools:
- Python
- PNG
platforms:
- Cross-platform
artifact_types:
- Image container
- Chunk inventory
- Metadata
filesystems: []
methods:
- Known-answer validation
- Source verification
- Parser scope assessment
level: Intermediate
use_cases:
- Evidence review
- Examiner training
version_scope: W3C PNG specification third edition, sections 5.3, 5.5 and 11.3.3;
  CPython 3.12.16
execution_status: Nine closed synthetic structural checks passed in two byte-identical
  local runs. No real images, external parsers or complete PNG conformance assessed.
prerequisites:
- Evidence preservation fundamentals
- Basic Python
- Disposable local teaching environment
related:
- build-an-evidence-preservation-record
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
- json-object-member-evidence
doc_id: WW-F-A-0134
content_sha256: 13b7681bb71d23e54e86f6fe608a0f959cf949149d6eab6714cd5b8ea937409a
---

An image can display normally even when an image-review application exposes only a subset of its metadata. In digital evidence work, a thumbnail or image information dialog is a derivative view. A useful review must separate the bytes that were acquired, the container structure, the representation shown by a tool and the claims a reviewer is entitled to draw.

This article scopes the question to Portable Network Graphics (PNG) container chunks and repeated textual keywords. It includes a controlled synthetic 1 by 1 grayscale specimen with made-up classroom colors. No photographs, device images, customer content, image recovery, editing of evidence or real-world tool validation is involved.

## Structure and interpretation

The [W3C PNG Specification, third edition](https://www.w3.org/TR/png-3/) describes how a PNG datastream begins with a fixed signature and proceeds through chunks. Section 5.3 specifies the length, type, data and cyclic redundancy check (CRC) fields; section 5.5 specifies CRC calculation over the chunk type and data, not length. Section 11.3.3 defines textual information chunks: tEXt, zTXt and iTXt. They represent related information but have different encoding structures. Repetition of the same textual keyword is permitted.

The distinction matters. A viewer reporting a single Comment field might have selected one value, combined values or intentionally shown just a curated subset. The existence of multiple occurrences does not by itself prove tampering; the format allows it. Conversely, a clean-looking preview does not establish that the container contains no other information.

CRC is a limited structural corruption check. It is not an authenticated digital signature, proof of creation history or identity proof. A digest such as SHA-256 is also not a provenance assertion without a trusted comparison target and a documented acquisition record. Preserve the complete byte stream and examine the results together with the collection context.

## A bounded container inventory

For each structurally observed chunk in an authorized copy, a review table should preserve at minimum:

| Field | Meaning |
| --- | --- |
| Source identifier and digest | Which acquired byte stream is being represented |
| Chunk ordinal and byte offset | Position of a separately observed structure |
| Chunk type and declared length | Interpretation boundaries and scope |
| CRC comparison status | Whether the locally computed CRC matches the stored value |
| Text keyword and encoding if assessed | Structure-specific interpretation, not a claim of authorship |
| Original payload reference | Ability to reconcile a decoded or filtered derivative |
| Parser/version and error state | How and where the interpretation was obtained |

Offsets and ordinals are useful even when keywords match. Treat post-parse views as derivatives; preserve the native original and compare multiple permitted interpretations when needed. Be especially cautious with compressed text, language information and unsupported chunk types. A tool that does not understand a particular chunk cannot establish that it has no evidential value.

## Repeat the synthetic experiment

Downloads: [fixture script](/assets/labs/png-chunk-inventory-evidence/lab.py), [observations](/assets/labs/png-chunk-inventory-evidence/observations.txt), [repeat instructions](/assets/labs/png-chunk-inventory-evidence/README.md), [SHA-256 manifest](/assets/labs/png-chunk-inventory-evidence/SHA256SUMS).

The closed script generates bytes in memory, accepts no input path, performs no network access, and never writes a PNG file. A tiny synthetic static image container is constructed from a fixed grayscale header, one IDAT data stream, two textual chunks and IEND. The specimen's repeated Comment keyword has two unrelated invented classroom values. The sequence deliberately places the second text chunk after IDAT.

Its narrow walker checks the signature, boundaries, CRC comparison and IEND end condition. It preserves offset and payload order in a list. It is not a general-purpose PNG parser, decompressor or validator, and does not decode the IDAT image contents. No external image is read.

| Test condition | Expected result |
| --- | --- |
| Original chunk sequence | Five structures, including both textual chunks |
| CRC comparison | Every original chunk matches |
| Text inventory | Two Comment values remain separately identifiable |
| Key/value projection | A single-key dictionary collapses duplicate membership |
| Synthetic one-byte damage | One original text chunk CRC no longer matches |
| Source digest comparison | Damaged bytes differ |
| Final-chunk truncation | Narrow walker stops with truncation |
| IEND removed | Missing end is reported |
| Byte appended | Trailing data condition is reported |

Save the four furnished files to a disposable classroom directory, inspect the script and verify the downloaded bytes against the manifest. Execute:

```sh
python3 lab.py
```

Two local CPython 3.12.16 runs produced byte-identical transcripts and both ended with `9/9 known-answer checks passed`. The companion output retains the actual specimen SHA-256 and named outcomes. These observations apply only to the closed synthetic implementation and chosen small test. They do not establish support for animation, full format conformance, compressed metadata, EXIF, color profiles or an examiner's commercial tool.

## Evaluate an authorized image-review procedure

Begin with a preservation and authority check. Record what was provided, by whom under authorized scope, the acquisition mechanism and whether the object is an original byte stream or an exported representation. Preserve both the original and any separate preview. Keep any location or identifying metadata within authorized evidence storage; do not disclose it in a public worksheet or online parser.

On a working copy, use a documented image-review tool that supports the intended format and version. Reconcile its results with a structural inventory rather than comparing only the displayed image. Identify if the inventory stops at IEND, upon encountering an invalid chunk, or at an application limit. Record whether it includes non-display data and whether text is returned as ordered occurrences or a merged key/value collection.

When a chunk cannot be validated, preserve the bytes and the precise condition. Separate the observed CRC mismatch from hypotheses about cause. A truncated acquisition, damaged medium, incomplete transfer, parser boundary error or malformed source might need different corroboration. Do not repair a source in place. If authorized and appropriate, create a separately hashed and documented derivative for analysis and record the transformation.

## What can and cannot be concluded

An examiner can report that two text chunks were observed at distinct offsets and both matched their stored CRCs under the stated parser, assuming that observation is actually reproduced on the specific evidence. A reviewer can also report the relationship between the byte inventory and a derivative viewer's presentation. The reviewer cannot thereby authenticate the author, establish that the image was generated on a particular device, prove when text was entered or prove that no metadata was removed earlier in the object's history.

Use [evidence preservation](/writing/build-an-evidence-preservation-record/) and [manifest verification](/writing/sha256-file-manifest-verification/) before interpreting structured metadata. Read [forensic finding reproduction records](/writing/forensic-finding-reproduction-record/) for separating observations from conclusions and identifying the exact derivative under discussion.
