---
title: "SSD and NVMe forensics: distinguish file deletion, deallocation and recoverable evidence"
seo_title: "SSD and NVMe TRIM Evidence: Deallocated Block Recovery Limits"
description: "Interpret TRIM, NVMe deallocation read behavior, imaging error maps and surviving metadata without promising deleted-file recovery or inferring sanitization."
slug: ssd-nvme-deallocation-recovery-evidence-limits
date: '2026-12-31T10:43:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T10:43:00-05:00'
version: '1.0'
doc_id: WW-F-A-0072
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ssd-nvme-deallocation-recovery-evidence-limits/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics: [Storage, Disk and device evidence, Data recovery, Evidence quality, Evidence preservation]
tools: []
platforms: [Cross-platform, Windows, Linux]
artifact_types: [Namespace identification record, Acquisition error map, Disk image, Allocation metadata, Snapshot inventory]
filesystems: [NTFS, ReFS]
methods: [Coverage assessment, Evidence interpretation, Acquisition planning, Negative finding qualification]
level: Intermediate
use_cases: [Examiner training, Data recovery assessment, Evidence preservation planning]
version_scope: "NVM Express NVM Command Set Specification 1.3 (ratified July 31, 2026), sections 3.3.3.1, 3.3.3.2.1, 4.1.3.3 and namespace Identify fields; Linux 6.10 ABI documentation; Microsoft Windows client/server fsutil behavior reference; NIST SP 800-88 Rev. 2 (September 2025). Sources reviewed December 31, 2026."
execution_status: "Primary-documentation-reviewed method and fictional paper tabletop only. No device, filesystem, controller, imaging tool, acquisition, destructive operation or data-recovery test was executed."
prerequisites: [Basic logical block and filesystem allocation concepts, Evidence preservation foundations]
related: [sleuth-kit-disk-image-partition-offsets, raid-member-and-logical-volume-evidence, ntfs-mft-reference-sequence-evidence, apfs-snapshots-time-machine-evidence-limits, build-an-evidence-preservation-record]
content_sha256: 8e69469683c654e374b98235b46883c459833b7b9357ea7044241704ca7b942b
---

A deleted name in a directory, a filesystem cluster marked free, and an unreadable sector are three different observations. Solid-state storage adds another distinction: the device can return newly defined contents for a logical block that is no longer allocated, rather than expose bytes that once belonged to a file. A disk image may therefore contain bytes uniformly set to zero in an area where older filesystem metadata describes a file.

Neither a preserved filename nor an image full of zeroes settles whether the file's original contents can be recovered. This guide establishes the limits of ordinary host-visible imaging and a method for reporting them. It is not a drive operation procedure. Do not connect, power-cycle, alter, repair, erase, optimize, or experiment on a device of evidentiary interest based on this article. Decide preservation and power-state handling with the authorized examiner before connecting or accessing a device.

## 1. Separate the storage layers

A file may have a directory entry, a filesystem record, and a block allocation mapping. The operating system and storage driver translate filesystem-relative allocation into host-visible logical block addresses (LBAs). A solid-state drive's controller manages the physical flash internally; logical addresses are not a guaranteed stable map to individual physical flash locations. Storage virtualization, encryption, snapshots, thin provisioning and controller translation may add further boundaries.

Distinguish these questions:

| Layer | Evidence question | Limit of the observation |
| --- | --- | --- |
| Filesystem | Did the allocation metadata mark an extent free, or remove a name? | Does not prove that specific bytes were overwritten or that all copies were deleted. |
| Host storage stack | Was a discard notification supported, configured or recorded? | Configuration does not prove transmission or processing of a particular extent at a historical time. |
| Namespace | What bytes or status did the addressed block return during the documented acquisition? | Only represents the exposed logical address space and acquisition interval. |
| Controller/media | Was underlying stored content reclaimed, transformed or inaccessible through the normal interface? | Cannot be inferred from logical zeroes alone. |
| Copies | Was there an independently retained snapshot, export, replica, backup or attachment? | Their completeness and historical identity require separate verification. |

TRIM is the ATA terminology; the NVM Command Set has a comparable Dataset Management Deallocate function, while SCSI has UNMAP. The mechanisms are not interchangeable command interfaces. The [NVM Express 1.3 specification](https://nvmexpress.org/wp-content/uploads/NVM-Express-NVM-Command-Set-Specification-Revision-1.3-Ratified-2026.07.31.pdf), section 3.3.3.2.1, notes their functional similarity. Verify the actual storage command set, revision and exposed device type instead of assuming everything marketed as an SSD implements the same behavior.

## 2. Interpret NVMe deallocated-block responses

Section 3.3.3.2.1 of the ratified NVM Command Set 1.3 specification addresses both previously deallocated and never-written logical blocks. A namespace capable of indicating such blocks may have the corresponding error behavior enabled. Where that behavior is enabled, a read that includes a deallocated or unwritten logical block is rejected with the defined status; otherwise the namespace's Deallocation Read Behavior (DRB), within its DLFEAT information, governs the returned data.

For this specification, the following table summarizes the documented responses for the relevant condition (excluding protection information):

| Namespace behavior | Meaning for an acquisition |
| --- | --- |
| Deallocation error enabled and supported | A read including one of these blocks returns the designated deallocated/unwritten block error. The tool may report a failed larger request rather than one exact missing block. |
| Error not enabled; DRB reports 001b | The read returns zero-valued bytes for a deallocated/unwritten block. |
| Error not enabled; DRB reports 010b | The read returns bytes with value FF hexadecimal. |
| Error not enabled; DRB reports 000b | The field does not declare which of the two uniform byte values will be returned. |

The specification requires consistent returned content for a deallocated block until it is written again. That guarantee is about host-visible logical reads; it does not say when specific physical flash cells are erased. The specification also allows the controller discretion regarding Dataset Management attributes within processing limits (section 3.3.3.1). Recording that a request was submitted, or observing a uniform block, cannot substitute for an independently documented result and interpretation.

In particular, uniform bytes may be legitimate written data. A deallocation status can also describe a logical block that never held content. Neither identifies a prior file, the time at which its blocks became unavailable, or the person responsible.

## 3. Preserve configuration observations at their actual scope

[Microsoft's fsutil behavior documentation](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-behavior) describes file-delete notifications for NTFS and ReFS and explains that storage reporting no TRIM support will not receive notifications. A retained configuration record that shows notifications enabled therefore documents policy at its recorded time, not the actual state of historical file extents. The default behavior differs between NTFS and ReFS versions.

The [Linux 6.10 block-device ABI documentation](https://docs.kernel.org/6.10/admin-guide/abi-stable.html) distinguishes reported discard capability, allocation granularity, hardware limits and software limits. The old discard-zeroes indicator is not a reliable read-behavior test. These values describe the interface visible to the reporting kernel, which could be a virtual disk, storage array or transformed block layer rather than a directly addressed drive.

Include such existing authorized records in the preservation inventory if they are available and relevant. Do not change TRIM settings, issue discard requests or run diagnostic experiments on a source. Missing policy or interface records should remain an explicit unknown.

## 4. Review an existing acquisition package

This workflow assumes an authorized examiner has already established the preservation decision and supplied a verified working copy, acquisition documentation and a permitted review scope. It is a read-only document review, not acquisition instructions.

1. Record the identified storage endpoint, transport, namespace or virtual volume identifier, logical block size, address range and controller/firmware information available in the package.
2. Identify exactly what acquisition representation was created: for example a logical filesystem export, host-visible namespace image, or snapshot of a virtual disk. Do not treat them as interchangeable.
3. Verify file membership and integrity against independently preserved references. A digest of a materialized image does not prove complete acquisition or absence of error substitution. See [manifest verification](/writing/sha256-file-manifest-verification/).
4. Reconcile the expected logical extent with the imaging status/error map. Record unread areas, read-request boundaries, retry behavior already recorded by the examiner, substitutions or holes, and the distinction between returned bytes and tool-filled values.
5. Compare relevant surviving filesystem metadata to the image's address space using a documented volume/partition offset and applicable block units. Require independent support before assuming an unallocated extent still belongs to a particular historical file.
6. Record evidentiary conclusions separately for bytes readable now, metadata traces, historical copies, and unknown or unavailable data. Review those conclusions against your authorized question.

If the representation or error map is incomplete, stop the review at that boundary. Do not repeatedly test a suspect source. Refer any additional acquisition decision to a qualified examiner.

## 5. Fictional paper exercise: four visually similar regions

The following invented acquisition worksheet is not terminal output or measured device behavior. No disk is required. Assume the examiner supplied distinct region identifiers and a block-size record. For each region, decide what can be claimed about the ordinary image and what is unsupported.

| Region | Fictional retained record | Expected interpretation |
| --- | --- | --- |
| A | Successful read; uniform zeroes; filesystem marks extent free | The successful read returned bytes whose values were all zero. Prior content, reason and physical media state remain unknown. |
| B | Image contains zeroes; acquisition error map records unread area filled by tool | Zeroes represent substitution, not observed source content. The affected region has an acquisition limitation. |
| C | Specific deallocated/unwritten error recorded; no bytes obtained | The recorded interface reported that status. It does not distinguish a deallocated block from one never written. |
| D | Preserved file metadata references old allocation; separately retained snapshot contains matching candidate file | The snapshot is an separately retained candidate evidence representation, not necessarily independently generated corroboration. Establish its timestamp, provenance, version and content before making a historical comparison. |

Print this table or copy it to a blank worksheet. Hide the interpretation column, assign each region a coverage status, and have a second reader justify each answer with the stated evidence. Then remove the error map record for B and repeat the reasoning. The expected result changes to an unresolved distinction between source bytes and acquisition substitution. Do not invent a denominator for unexamined regions or call this exercise a recovery-rate measurement.

## 6. Qualify recovery and sanitization statements

[NIST SP 800-88 Rev. 2](https://csrc.nist.gov/pubs/sp/800/88/r2/final) addresses media sanitization as a controlled process for making access to target data infeasible at a specified level of effort. It is not a deleted-file recovery procedure. A filesystem deletion, deallocation notification, logical zero pattern, or single readable image is not an independent demonstration of successful sanitization.

A defensible report can state which bytes could not be obtained through the documented authorized representation, why those observations may be limited, which other records were reviewed, and what was not established. It should not promise recovery or assign a universal deletion time, claim that every physical copy is gone, or infer deliberate destruction from the block pattern alone. Recovery feasibility on a particular device requires case-specific qualified evaluation; this paper exercise validates no device, parser or recovery method.

## Primary references

- NVM Express, [NVM Command Set Specification 1.3](https://nvmexpress.org/wp-content/uploads/NVM-Express-NVM-Command-Set-Specification-Revision-1.3-Ratified-2026.07.31.pdf), ratified July 31, 2026; sections 3.3.3.1, 3.3.3.2.1, 4.1.3.3 and namespace Identify fields. [Publisher's revision index](https://nvmexpress.org/specification/nvm-command-set-specification/).
- Microsoft Learn, [fsutil behavior](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-behavior), supported Windows client and server releases listed in the reference.
- Linux kernel documentation, [6.10 stable ABI symbols](https://docs.kernel.org/6.10/admin-guide/abi-stable.html), block queue discard fields.
- NIST, [SP 800-88 Rev. 2, Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final), September 2025.

Documentation reviewed December 31, 2026.
