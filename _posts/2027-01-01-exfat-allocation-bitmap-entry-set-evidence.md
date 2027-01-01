---
title: 'exFAT evidence: distinguish allocated clusters, file entry sets and valid
  content length'
seo_title: 'exFAT Forensics: Allocation Bitmap and File Entry Set Evidence'
description: Assess an authorized exFAT image report using the allocation bitmap,
  file entry-set checksum, stream length and cluster-chain semantics, without confusing
  free space with recoverable data.
slug: exfat-allocation-bitmap-entry-set-evidence
permalink: /writing/exfat-allocation-bitmap-entry-set-evidence/
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
doc_id: WW-F-A-0121
content_type: Research & Evidence Methods
format: Technical reference and interpretation worksheet
topics:
- Filesystems
- Storage evidence
- Evidence quality
- Evidence preservation
- Backup and recovery
tools:
- Evidence worksheet
platforms:
- Windows
- macOS
- Linux
- Cross-platform
artifact_types:
- Allocation bitmap
- File directory entry set
- Stream extension
- Cluster map
- Volume metadata
filesystems:
- exFAT
methods:
- Allocation reconciliation
- Metadata consistency review
- Evidence scope qualification
level: Intermediate
use_cases:
- Authorized disk-image review
- Removable-media evidence
- Recovery feasibility assessment
version_scope: Microsoft exFAT File System Specification revision 1.00, public specification
  page last updated 2025-07-10; checked January 1, 2027. Filesystem interpretation,
  not a claim about any specific operating-system implementation or examiner tool.
execution_status: Documentation-reviewed guide and fictional arithmetic worksheet
  only; no exFAT formatter, image, device, parser, repair or recovery tool was executed.
prerequisites:
- Partition and sector size fundamentals
- Evidence preservation record
- Difference between source and derivative
related:
- sleuth-kit-disk-image-partition-offsets
- ntfs-mft-reference-sequence-evidence
- ssd-nvme-deallocation-recovery-evidence-limits
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 5ef1735ad038edc87c062c42148f032cad56d54d3006f8567dc4d186e7049272
---

A report from an exFAT-formatted removable drive may include a filename, an allocation state, a file length and a cluster address. These values answer different questions. In particular, an examiner should not treat the FAT alone as an allocation inventory or equate allocated space with the bytes of user data that a file can reliably supply.

This reference is intended for examining a lawfully supplied, independently generated report from a preserved image or the fictional records below. It does not provide a media recovery or device-access procedure. Do not connect or mount unknown media on a working system, run filesystem checking or repair on the evidence, allocate space on the source, or collect data outside the documented authorization. An unstable device may require a qualified examiner to decide how to preserve it before any further access.

## 1. Establish the volume boundary before comparing records

The [Microsoft exFAT specification][exfat] defines the volume structures in revision 1.00. The volume's boot metadata describes geometry and the location of its allocation structures. For evidence review, capture the image identifier, the partition starting byte and length, the sector and cluster size inferred from validated boot records, and the parser's treatment of the main and backup boot regions. Keep byte offsets distinct from sectors and filesystem cluster numbers.

Ask the report producer to identify the selected boot representation, any validation errors or discrepancies, and whether the evidence covers the whole partition or a sparse, logical or otherwise incomplete subset. A volume identifier or label is not a substitute for the receipt hash and source identity. It is also not an inventory of the attached physical device.

Two reports describing the same named volume can disagree simply because one inspected a different partition boundary, a different point-in-time copy or a different active allocation structure. Reconcile those basics first; do not aggregate contradictory rows into a single retrospective timeline.

## 2. Allocation and linkage are separate observations

Sections 6.4 and 7.1 of the Microsoft specification describe separate structures for stream placement and cluster availability. The active bitmap records whether individual clusters are available. A set bitmap bit can also reflect a bad cluster, so it is not by itself ownership evidence. When the stream’s NoFatChain flag is set, FAT entries for that allocation are not interpreted; a FAT-described stream relies on valid chain entries. With two FATs, the bitmap and FAT must be paired according to the active metadata rather than mixed across states.

This makes a useful three-column inventory:

| Observation | What may be recorded | What remains unknown |
|---|---|---|
| Bitmap state | Which supplied cluster positions are available or unavailable | Owner, allocation time or usable contents |
| Stream placement | First cluster, linkage mode and declared byte length | Whether all referenced clusters are actually covered in the received image |
| Cluster chain (where applicable) | Ordered addresses and parser-reported bounds, loop and termination checks | Whether those bytes are initialized user data or whether they belonged to an earlier state |
| Image coverage | Received byte ranges and read errors | Meaning of bytes in missing ranges |

If a parser reports a contiguous stream by reading FAT entries despite its no-chain flag, the reported extent needs independent review. If a bitmap indicates that a cluster is available while a structurally valid live entry set claims it, preserve the contradiction. Possible explanations include corruption, a partial capture, a parsing mistake or inconsistent metadata. The two fields alone cannot distinguish those explanations.

For a contiguous stream the documented geometry permits an arithmetic coverage estimate: declared stream length divided by bytes per cluster, rounded upward. The estimate must be bounded by the captured volume geometry; it is not in itself a validated access range. A zero-byte file does not require the same extent hypothesis as a nonempty contiguous stream.

## 3. Validate the entry set as a unit

The file entry set groups a primary file record with associated secondary records. The latter carry additional information such as the stream and name. The primary count describes the set; the set checksum has its own excluded field. Sections 6.3 and 7.4–7.7 of the [specification][exfat] describe ordering and integrity conditions. A report identifying a filename adjacent to a stream is less convincing than one documenting that these belong to the same validated set.

Request the precise source locations of the records, complete secondary count, validation method, raw flags and fields, and the parser's handling of unrecognized or malformed entries. A checksum match is a format-level consistency observation, not a cryptographic authentication result or proof that every field was assigned correctly.

In-use state, naming information, entry set integrity and cluster availability describe different things. When they disagree, report the state of each separately. Do not join a surviving name from one set to a stream from another merely because the records lie close together or the path looks plausible. Conversely, a damaged entry set does not prove that the named object never existed.

## 4. Preserve the valid-length boundary

The stream extension distinguishes declared stream length from the extent of written user data. Under section 7.6.5, the representation of the bytes beyond that valid boundary is not evidence that those were the file's initialized user bytes; a conforming logical read presents zeros beyond it.

The distinction matters for a source acquired at the volume level versus a file copied through a filesystem interface. A logical derivative can present zeros where the underlying physical representation is not defined for that file. A raw-image reader may instead see other bytes or a substituted value from the acquisition process. Neither difference alone demonstrates an alteration, hidden data or successful recovery.

Preserve the provenance of a logical export and distinguish its hash from the source image digest. Document whether the reported length is allocated, declared, valid or actually read. For time fields, preserve the raw values and offset-validity indications; the source specification defines different precision and offset rules. Do not manufacture UTC from a local timestamp whose offset has not been established.

## 5. A fictional consistency worksheet

Assume a training report describes an exFAT volume with 4,096-byte clusters. These rows are invented inputs to an arithmetic and evidence-scope exercise; they are not bytes parsed from a filesystem and do not represent a real investigation.

| Record | Placement report | Declared / valid length | Bitmap and entry review |
|---|---|---|---|
| A | Contiguous from cluster 22 | 9,000 / 6,000 bytes | Clusters 22–24 unavailable; set checks pass |
| B | FAT-linked, starts at cluster 70 | 5,000 / 5,000 bytes | Report lists 70 and 82, but the image coverage record excludes 82 |
| C | Contiguous from cluster 95 | 1,000 / 1,000 bytes | Cluster 95 available; live entry set reportedly checks |
| D | A matching filename without a complete secondary set | Not established | Set validation unavailable |

Question A: how many clusters are implied? The declared length requires three clusters. Of the 9,000-byte logical stream, no more than the first 6,000 are represented as written user data by the supplied metadata; the final 3,000 are beyond the valid boundary. The remainder of the three-cluster extent is outside the declared file length as well. Nothing in the worksheet verifies the actual contents.

Question B: is the file complete? No such finding is supported. A claimed chain does not repair an unread or excluded source range. Record the second cluster as unavailable for examination rather than converting it into zeros or presenting a complete recovered file.

Question C: which record wins? Neither without further evidence. Preserve the contradiction and request a validated active bitmap, the original entry-set observation and the parser's validation details.

Question D: does a name establish its content? No. Without a reconciled entry set, attribution of a stream to that name remains unestablished.

## 6. Reporting and acceptance

A technically useful report ties each observation to the acquisition ID, selected volume and source offsets; identifies the parsing software and exact version; states the format assumptions; distinguishes metadata integrity from acquisition integrity; and records unread ranges and any conflicting allocation or linkage information. Preserve both the original report and its reconciled worksheet.

Do not mark a file recoverable merely because a cluster is now available, because a directory entry survives, or because a checksum validates. Media behavior, overwrites, sparse evidence, device-side deallocation and the condition of the original data may all limit a claim. A qualified reviewer must separately establish authorization and feasibility before any actual recovery attempt.

A suitable conclusion from the fictional record A would be: "The supplied records support a three-cluster contiguous allocation hypothesis and distinguish 6,000 bytes marked valid from the declared 9,000-byte stream. No native parser, filesystem read or recovered-content validation was conducted." It is deliberately narrower than a statement that a particular person created, deleted or recovered a file.

## Primary source and execution status

- Microsoft, [exFAT File System Specification][exfat], especially sections 3, 6.3, 6.4, 7.1 and 7.4–7.7. Revision 1.00; page update dated July 10, 2025; reviewed January 1, 2027.

This is a specification-based technical reference and fictional worksheet. No native exFAT image or platform-specific driver behavior was tested. The conclusions remain limited to the documented structures and stated arithmetic assumptions.

[exfat]: https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification
