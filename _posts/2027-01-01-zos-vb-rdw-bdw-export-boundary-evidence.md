---
title: 'z/OS variable-block records: preserve RDW and BDW boundaries across evidence
  exports'
seo_title: 'z/OS VB Forensics: RDW, BDW and Record Export Boundaries'
description: Review generated unspanned z/OS VB descriptor bytes, logical record payloads,
  framing and conversion provenance without accessing a mainframe.
slug: zos-vb-rdw-bdw-export-boundary-evidence
permalink: /writing/zos-vb-rdw-bdw-export-boundary-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0280
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Specialized systems
- Filesystems
- Storage
- Evidence quality
tools:
- IBM z/OS DFSMS
- Python
- Evidence worksheet
platforms:
- IBM z/OS
- Mainframe
artifact_types:
- RECFM VB
- Record descriptor word
- Block descriptor word
- Data set export
filesystems: []
methods:
- Byte-span verification
- Provenance documentation
- Known-answer validation
level: Advanced
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: IBM z/OS basic skills record-format reference and z/OS 3.2 DCB/block
  and QSAM documentation; generated ordinary unspanned descriptors only.
execution_status: 15 generated-byte known-answer checks repeated byte-identically
  using CPython 3.12.16; no native z/OS data set, access method, transport or collector
  tested.
prerequisites:
- Evidence preservation fundamentals
- Mainframe record format terminology
- Basic binary-hex literacy
- Disposable Python environment
related:
- zos-smf-type30-interval-step-job-evidence
- text-exhibit-byte-span-evidence
- tar-member-order-and-duplicate-name-evidence
- forensic-finding-reproduction-record
content_sha256: beb33f6e95514ac43eb5ca2527c85db465f6a02560bd55a2e7f7989085385548
---

Mainframe record-oriented data sets do not necessarily share the assumptions of a stream-file reader. A display can render one line per record although the supplied native representation uses length descriptors rather than newline boundaries. The difference matters when comparing exported records, validating byte ranges and explaining whether a missing value was omitted by a conversion or was absent from a retained source.

This guide concerns authorized supplied artifacts and a small fixed classroom representation. It does not provide mainframe access, access-method configuration, transfer commands or retrieval procedures. The companion generates a few harmless bytes internally without contacting any device or system.

## Keep record length separate from block length

IBM's [z/OS basic skills guide to data set record formats](https://www.ibm.com/docs/en/zos-basic-skills?topic=set-data-record-formats) distinguishes traditional fixed, fixed-blocked, variable, variable-blocked and undefined record-oriented formats. For an ordinary unspanned variable record, the record descriptor word (RDW) is four bytes. The first two represent the logical record length, including those four descriptor bytes; the remaining two are zero in the ordinary unspanned form. In VB, several variable logical records may share a physical block, which includes a leading block descriptor word (BDW) carrying the block length.

The [z/OS 3.2 optional DCB parameters](https://www.ibm.com/docs/en/zos/3.2.0?topic=parameters-optional) distinguish BLKSIZE from LRECL and explicitly account for both descriptor sizes. The documented maximum record length is not necessarily an actual record length, and block capacity is not necessarily the amount used by a specific record. Record lengths in a VB artifact may vary. Ask whether the provider transferred whole blocks, a sequence of framed logical records, a transformed field-level extract, or a display-oriented text derivative.

The [z/OS 3.2 QSAM next-logical-record description](https://www.ibm.com/docs/en/zos/3.2.0?topic=descriptions-getobtain-next-logical-record-qsam) explains how spanned records can involve segment handling and different interfaces. A simple ordinary-descriptor exercise is therefore not a generic parser for arbitrary RECFM variants or native transport formats. Unsupported spans need source-specific review.

## Account for the exact byte extent

For a fictional ordinary block beginning at offset zero, suppose RDW1 describes a 2-byte payload AB and RDW2 a 3-byte payload XYZ. The actual logical record length indicators are 6 and 7 bytes respectively because each includes its own descriptor. The block contains another four-byte descriptor and has length 17.

| Component | Zero-based start | Bytes |
| --- | ---: | ---: |
| Block descriptor | 0 | 4 |
| Record 1 descriptor | 4 | 4 |
| Record 1 payload | 8 | 2 |
| Record 2 descriptor | 10 | 4 |
| Record 2 payload | 14 | 3 |

This model uses ordinary small two-byte big-endian lengths and zero flags. The next offset is computed from the declared enclosing extent, not by scanning payloads for plausible length values. A second block may have its own record count and descriptor locations. If a supply chain strips the BDW but preserves the RDWs, the payload offsets, whole-artifact length and binary digest can change even if all represented logical payloads remain the same.

A reviewer should retain both the outer source offsets and record-relative positions. The [finding reproduction record](/writing/forensic-finding-reproduction-record/) can preserve the original and derived coordinate systems. Ensure offset conventions (zero-based or one-based, descriptor-inclusive or payload-relative) are explicit before comparing records from spreadsheets and byte views. A field described as position five in an RDW-including one-based record is the first data-byte position, not the fifth byte of an already stripped payload.

## Compare equivalent representations, not arbitrary string concatenations

A reconstructed text export may introduce line delimiters, character encoding conversion, trimming, or replacement of unsupported characters. Such a transformation must have its own provenance. Even concatenating raw payload bytes without any separators loses record-boundary information: AB followed by XYZ yields the same byte stream as A followed by BXYZ. A digest comparison for the concatenated derivative cannot discriminate those two logical sequences, even though it faithfully verifies the derivative bytes. Use an ordered list of record-length and payload-digest receipts or an explicitly specified length-preserving serialization for comparison.

Record-control data can also affect displayed fields. Do not assume that a text view includes all descriptor or control bytes. Receive the source documentation and version-specific semantics before interpreting type-specific data.

Maintain a receipt for each representation with:

- Identified source data set and received artifact, byte size and digest, custody/provenance information.
- Native record attributes as supplied, including RECFM and LRECL/BLKSIZE scope, exporter version and transport framing or conversion.
- Whether blocks, records or payloads are retained, and any known omissions or unsupported flags.
- Ordered block and record identifiers with raw offset and descriptor-inclusive extent; record-payload extent as a separate field.
- The digest scope and original bytes associated with each observation, plus coordinate and encoding conventions.
- Source or derivative errors and where the evidence supporting a finding ends.

Require documentation supporting the declared framing. If it is not supplied, do not select the representation merely because one parser yields attractive rows. Seek qualified review and preserve the original bytes. A descriptor crossing the stated enclosing bound is a structural conflict under that interpretation; it can be caused by truncation, incorrect framing assumption, unsupported variant or damaged material. It does not establish a deliberate alteration or the original complete record content.

## Reproduce the descriptor exercise on generated records

Download the [closed classroom script](/assets/labs/zos-vb-rdw-boundary/lab.py), [README](/assets/labs/zos-vb-rdw-boundary/README.md), [recorded observations](/assets/labs/zos-vb-rdw-boundary/observations.txt), and [SHA-256 manifest](/assets/labs/zos-vb-rdw-boundary/SHA256SUMS). In a disposable copy of that directory run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual CPython 3.12.16 output, repeated with identical bytes:

```text
first block total bytes: 17
first block spans: [(8, 2), (14, 3)]
block count: 2
second block payload: [(25, 1, b'Q')]
RDW-only payload spans: [(4, 2), (10, 3), (17, 1)]
ordered payloads agree: [b'AB', b'XYZ', b'Q']
RDW-only payloads agree: [b'AB', b'XYZ', b'Q']
representations have distinct byte digest: True
payload-only serialization loses boundaries: True
truncated block: invalid BDW length
RDW extends past block: invalid RDW length
spanned flags outside model: unsupported RDW flags
short descriptor: short RDW header
record undersize: invalid RDW length
unknown export representation: representation unresolved
PASS 15 known-answer checks (generated ordinary descriptors only)
```

The script performs no live acquisition and accepts no external input. The output records the known answers for its own bounded fixtures, not actual system observations. The manifest authenticates no author identity; compare it to a trusted copy and retain digest receipts separately. This requires no privileged operation and writes no source evidence.

The tests inventory an original block and an RDW-only serialization of the same three synthetic payloads, with different extents and digests. They check that the first block's data spans match the table, and the rejection tests distinguish truncated blocks, a record exceeding block scope, unsupported flags, missing bytes, undersized records and an unknown representation.

The script is not a general VB parser. It requires the caller's explicit representation label, supports small, ordinary unspanned descriptors, and does not implement larger or extended blocks, alternate flag meanings, physical device layouts, control characters, EBCDIC or any real z/OS access method. It neither infers the format nor recovers damaged records. The closed tests verify only generated bytes under those assumptions.

## State the evidence boundary

A finding can report that a defined supplied representation contained an ordered record sequence, with exact identified spans and digest receipts. A separate comparison can establish equivalence of the represented payload sequence, conditional on reviewed framing and transformations. Do not claim that equal displayed text proves identical native data sets or that a missing displayed field proves omission from the original records. Keep original and derived artifacts distinct and document the necessary source review.

## Primary references

Reviewed January 1, 2027: IBM [data set record formats](https://www.ibm.com/docs/en/zos-basic-skills?topic=set-data-record-formats), [z/OS 3.2 optional DCB parameters](https://www.ibm.com/docs/en/zos/3.2.0?topic=parameters-optional), and [z/OS 3.2 QSAM next logical record, including spanned records](https://www.ibm.com/docs/en/zos/3.2.0?topic=descriptions-getobtain-next-logical-record-qsam). No native z/OS dataset, source transport or access method was used.
