---
title: 'ISO 9660 optical-image evidence: reconcile volume descriptors and byte ranges'
seo_title: 'ISO 9660 Forensics: Volume Descriptor and Extent Reconciliation'
description: Examine ISO 9660 volume descriptor pairs, image extent and acquisition
  scope using eleven repeatable closed synthetic field checks.
slug: iso9660-descriptor-reconciliation
date: '2027-01-01T12:16:42-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T12:16:42-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/iso9660-descriptor-reconciliation/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Disk and device evidence
- Evidence quality
- Filesystems
- Data formats
tools:
- Python
- ISO 9660
platforms:
- Cross-platform
artifact_types:
- Volume descriptor
- Optical media image
- Extent inventory
filesystems:
- ISO 9660
methods:
- Known-answer validation
- Parser scope assessment
- Artifact structure validation
level: Intermediate
use_cases:
- Examiner training
- Evidence review
version_scope: ECMA-119 fifth edition (December 2024), sections 7.7, 8.2.4, 8.3.4
  and 9.4; CPython 3.12.16.
execution_status: Eleven synthetic known-answer field checks passed in two matching
  closed local runs. No optical disc, mountable filesystem, commercial examiner, production
  source or complete conformance test used.
prerequisites:
- Evidence preservation fundamentals
- Basic binary representation
- Disposable local classroom directory
related:
- sleuth-kit-disk-image-partition-offsets
- gpt-header-array-crc-evidence
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
doc_id: WW-F-A-0146
content_sha256: 96f5048fc6d803c0382eeee3689b420c0bda5e344c7a12653167e83f9fd18113
---

A disc image can be a useful historical record of a software distribution, archive, installation medium or authorized preserved collection. Its familiar file listing, however, does not establish the scope of the original acquisition. An image may contain a single track's data payload rather than all sectors of a physical medium. It can also be incomplete or contain several filesystem views. The volume descriptor offers a useful initial structural cross-check, provided that its fields are kept separate from assertions about the media's provenance.

This guide addresses the CD-ROM-style volume descriptor conventions in [ECMA-119, fifth edition (December 2024)](https://ecma-international.org/publications-and-standards/standards/ecma-119/). It deliberately narrows the exercise to reading a selected set of fields in synthetic descriptor-shaped fragments. It is not a procedure for recovering unreadable sectors or accessing an unapproved disc.

## First establish the representation

Sector, logical block and acquired file offset describe different aspects of evidence. A physical optical medium may contain more than the payload represented by a regular 2048-byte-sector image. A captured track may begin at a different address in the original medium than byte zero of its stored derivative. Record the acquisition's sector layout, track/session selection, error log, reported addresses and output format. Never assume a filename ending in ISO describes those properties.

[ECMA-119 section 7.7](https://ecma-international.org/wp-content/uploads/ECMA-119_5th_edition_december_2024.pdf) defines a descriptor sequence whose first logical sector is numbered 16. That sequence includes a primary descriptor and ends with a descriptor-set terminator; other descriptor types can precede or coexist with the primary descriptor. Consequently, a genuine primary descriptor need not be the very first descriptor encountered. For a classroom specimen where each logical sector is represented by 2048 bytes starting at zero, the sixteenth sector begins at byte 32,768. That arithmetic is not a universal search offset for raw optical acquisitions.

Review the acquisition metadata before decoding numeric fields. If the stored format is unknown, the correct interpretation status is unresolved format, not a repair of the image. Preserve the acquisition log and any associated track metadata with the image; an extracted data stream is a separately documented derivative.

## Field inventory

The standard describes certain numeric fields in both byte orders. Instead of choosing the conveniently decoded number, reconcile the independently decoded little-endian and big-endian copies. The following offsets are relative to the descriptor start, zero-based and specific to the primary descriptor described in section 9.4.

| Byte range | Selected field | Review question |
| --- | --- | --- |
| 0 | Descriptor type | Is this the intended primary descriptor (type 1)? |
| 1–5 | Standard identifier | Do these bytes match CD001? |
| 6 | Descriptor version | Is the version supported by the reviewing decoder? |
| 40–71 | Volume identifier | What label appears, retaining original bytes and decoding context? |
| 80–87 | Two copies of volume-space block count | Do independently interpreted values agree? |
| 128–131 | Two copies of logical-block size | Do independently interpreted sizes agree? |

Sections 8.2.4 and 8.3.4 specify the both-order encodings. The logical-block count multiplied by the declared block size gives a declared byte extent. Compare that quantity with the applicable acquisition extent only after mapping offsets and units. A disagreement between the two encodings is a structural inconsistency; picking the value that best matches a file length would conceal rather than resolve the inconsistency.

An exact extent comparison is not a whole-filesystem integrity check. Directory records and extent references, path tables, multiple descriptor views, interleaving, media-specific read failures and additional volume sets are outside this first-pass table. A matching size cannot establish that unreadable blocks were absent or that each byte was correctly read.

## Run the synthetic descriptor exercise

Download [lab.py](/assets/labs/iso9660-descriptor-reconciliation/lab.py), [observations.txt](/assets/labs/iso9660-descriptor-reconciliation/observations.txt), [README.md](/assets/labs/iso9660-descriptor-reconciliation/README.md) and [SHA256SUMS](/assets/labs/iso9660-descriptor-reconciliation/SHA256SUMS).

The standard-library Python script generates descriptor-shaped bytes in memory. These deliberately incomplete specimens contain neither a valid directory structure nor usable files and must not be mounted. The exercise uses one primary descriptor at the known fixture offset, a following terminator and otherwise zero-filled bytes. It therefore does not scan arbitrary descriptor sequences. No external input, device or network is accessed.

Save the provided files in a disposable working directory, inspect the script, verify the published manifest, then run:

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

The environment used was CPython 3.12.16. Two local runs returned the same stdout transcript, ending with `11/11 known-answer checks passed`. The base fragment SHA-256 recorded in that transcript identifies only these synthetic bytes. The following conditions were checked:

| Fixture condition | Result observed in the closed exercise |
| --- | --- |
| Forty 2048-byte logical blocks and equal specimen length | Selected fields agree |
| Disagreeing second block-count or size field | Both-order disagreement, two separate cases |
| Eighty 1024-byte logical blocks in the same length | Selected fields agree |
| Zero block count | Unsupported dimension |
| Declared size larger or smaller than represented bytes | Two distinct extent statuses |
| Changed primary identifier | Primary not at fixture offset |
| Truncated primary or terminator sector | Two distinct truncation statuses |
| Changed terminator identifier | Fixture terminator missing |

These checks are bounded arithmetic and field observations, including negative controls. They do not demonstrate accurate reading of real optical media, native tool compatibility, complete ECMA-119 validation, Joliet, Rock Ridge, UDF, bootability or session handling. A genuine disc can have other descriptor sequences that this intentionally restricted script will not recognize.

## Examiner workflow and report boundaries

For an authorized examination, explicitly record the source item identifier, role and method of each stored copy, acquisition address range, expected sector representation, actual bytes obtained, tool/version, warnings and digest. Keep the original media and first acquisition distinct from any cooked image, directory export or converted derivative. If a conversion is permitted, retain the original and establish its mapping to the derivative before counting byte ranges.

Use an approved read-only analysis process on a working copy. Preserve the complete descriptor sequence when available, including supplementary views. Record field location, raw bytes, numeric interpretation, unit, expected scope and any mismatch. A decoder's friendly label should be one representation of those fields, not a replacement for them. If a second parser disagrees, compare its documented support for sector layout, descriptors and extensions rather than selecting the preferred file listing.

Where a supplementary filesystem view differs from the primary view, preserve each observed namespace and its relationship to underlying extents if supported. Matching names do not necessarily establish identical file instances; different names do not necessarily imply separate physical byte ranges. Avoid collapsing entries solely by display name. If additional media-specific tooling or expertise is needed, defer that interpretation.

A bounded report could state that a particular derivative contains an observed primary descriptor with mutually consistent block-count and block-size fields and that the calculated extent equals the documented derivative length. A stronger statement about complete physical media acquisition requires independent acquisition coverage and error evidence. A negative conclusion about missing files requires a supported search across applicable filesystem views, not just the descriptor exercise.

A date, volume label or associated identifier alone does not establish who authored the media, its date of creation, custody or completeness. Retain contradictory observations in the preservation record. Review the related [offset and partition evidence guide](/writing/sleuth-kit-disk-image-partition-offsets/) and [manifest procedure](/writing/sha256-file-manifest-verification/) before interpreting an actual acquisition.
