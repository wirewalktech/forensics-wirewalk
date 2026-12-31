---
title: "ReFS evidence: separate metadata integrity, file-data checksums and shared storage blocks"
seo_title: "ReFS Forensics: Integrity Streams, Corrective Writes and Block Clones"
description: "Assess ReFS evidence scope, checksum settings, repair observations and block-clone semantics before interpreting file integrity or physical-copy claims."
slug: refs-integrity-streams-block-clone-evidence
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0053
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/refs-integrity-streams-block-clone-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Filesystems, Disk and device evidence, Evidence preservation, Evidence quality]
tools: [Get-FileIntegrity, Evidence worksheet]
platforms: [Windows Server]
artifact_types: [ReFS volume, File integrity setting, File hashes, Data integrity event]
filesystems: [ReFS]
methods: [Storage layer assessment, Metadata inventory, Integrity scope review, Working-copy verification]
level: Intermediate
use_cases: [Enterprise storage evidence, Backup scope review, Filesystem integrity assessment]
prerequisites:
- Familiarity with filesystem logical and physical layers
- Understanding of hashes and custody records
- A previously authorized ReFS evidence package or fictional tabletop
version_scope: "Microsoft Windows Server 2016–2025 ReFS integrity streams and block cloning documentation; Windows Server 2025 Storage module Get-FileIntegrity syntax. On-disk ReFS structures are not decoded in this article."
execution_status: "Microsoft documentation reviewed December 31, 2026. Tabletop only; no ReFS volume, Storage Spaces pool, repair, cloning, parser or PowerShell command executed."
related:
- sleuth-kit-disk-image-partition-offsets
- ntfs-mft-reference-sequence-evidence
- backup-restore-evidence-acceptance
- build-an-evidence-preservation-record
content_sha256: e50d74c0cd883075262a95cb7214db32faad2119a258174750f9badf6aa3bfa1
---

The Resilient File System (ReFS) can protect metadata and, with applicable settings, file data against corruption. But that design does not give an examiner a cryptographic custody record, a complete copy of a storage pool or an immutable history. A report must distinguish filesystem checksums and resilience from the external process that preserves evidence.

Microsoft's [ReFS overview](https://learn.microsoft.com/en-us/windows-server/storage/refs/refs-overview), [integrity-streams guidance](https://learn.microsoft.com/en-us/windows-server/storage/refs/integrity-streams) and [block-cloning reference](https://learn.microsoft.com/en-us/windows-server/storage/refs/block-cloning) explain the relevant features for supported Windows Server releases. The features are useful to understand before a storage acquisition or review, but the documentation is not a public, complete implementation specification for decoding all on-disk metadata. No ReFS system or parser was tested here.

## 1. Establish the storage and evidence layers

A ReFS logical filesystem can be presented above different storage arrangements, including resilient Storage Spaces layouts. For a supplied evidence package, establish what level was retained. A copy of one named file, an exported VHDX, a logical volume stream, a member device and a storage-pool inventory are distinct evidence items.

| Source item | What can be established | What remains separate |
|---|---|---|
| Logical file copy | Byte content and retained copy metadata | Original volume allocation and storage-layer history |
| Defined volume image | Supplied volume address space and retained bytes | Member-device data and redundant copies unless separately preserved |
| Pool/member acquisition | Acquired devices and related configuration | Whether a validated reconstruction yields a particular logical state |
| Event-log export | Recorded observations and their source/time context | Current file contents, complete event history or past physical state |
| Integrity state report | Returned setting at the specified observation | Whether historical data had that setting at another time |

Avoid assuming an NTFS parser can interpret ReFS simply because both are Windows filesystems. Verify exact source build, reported format information, storage layout, volume and snapshot identity, the intended parser's support, and any collection limitations. Different Windows Server releases and product editions can support different features; do not assume an arbitrary physical deployment matches a generic feature table.

If several storage objects were collected separately, preserve each generation and acquisition context. Do not combine pool members or logical copies from different times into a purported historical image without a validated reconstruction method and explicit limits.

## 2. Metadata integrity is not universal file integrity

The Microsoft integrity-streams reference distinguishes checksums for ReFS metadata from optionally maintained checksums for file data. Data integrity settings can differ among files and directories; settings can be inherited and changed. A current volume or directory setting is not proof of a particular file's historical state, and the existence of ReFS metadata checksums does not establish file content was independently checked.

A defensible review records three different integrity relationships:

1. **Filesystem internal consistency:** the filesystem's own checksums and resilience mechanism, with the observed configuration and scope.
2. **Evidence byte identity:** an external digest over the specified acquired object and comparison of independently verified source and working-copy hashes.
3. **Source authenticity and completeness:** custody, source identity, acquisition mode, collection scope, and independently supported generation and consistency.

The second and third are not supplied by a filesystem's successful read. A matching SHA-256 digest confirms the compared bytes, not that the original source was the intended historical file. A logical file copy's SHA-256 does not cover the original metadata structures or every storage-pool member. Conversely, an unknown integrity-stream setting does not imply the file bytes are invalid; it leaves that feature state unresolved.

## 3. Understand corrective writes and preserve before testing

Microsoft documents that ReFS can compare data with its stored checksum when integrity streams is enabled. Its response depends on the storage layout: a detected corruption can yield an error on a nonresilient arrangement, while supported resilient layouts may attempt recovery from redundant data. A successful correction may trigger a write to restore data while the application receives valid data. The guide also describes System Event Log reporting of corruption and background scrubbing.

The consequence for an examiner is that ordinary use and autonomous integrity processes must not be confused with read-only evidence preservation. Do not mount the original on an ordinary working filesystem or run scrubbing, repair, clone, conversion or checkpoint operations to answer a historical question. A successful subsequent read may represent a logically corrected state; it does not necessarily expose the original lower-layer corruption or establish when it first occurred. The supplied event logs, acquisition context and independently authorized storage evidence should preserve the distinction.

The [Get-FileIntegrity command reference for Windows Server 2025](https://learn.microsoft.com/en-us/powershell/module/storage/get-fileintegrity?view=windowsserver2025-ps) and the integrity-streams guide document querying an existing file's setting. In a separately approved disposable ReFS training volume with a known synthetic file, the following is an unexecuted documentation example:

```powershell
Get-FileIntegrity -FileName 'T:\Training\note.txt'
```

Check the actual volume identity, Windows release and installed command syntax before use. This query concerns an existing setting and is not an acquisition or repair operation. No source should be mounted merely to run this example. Record returned fields and diagnostics if actually tested in the training lab; do not present the example as an observed result or apply settings changes in an investigation.

## 4. Byte identity is not physical separation

Microsoft's block-cloning documentation describes ReFS copy operations that can remap logical storage ranges through metadata, allowing multiple files to refer to shared underlying clusters. Later writes use an allocation-on-write process for the affected ranges. The logical bytes in two files may therefore be equal without requiring two independent sets of physical data blocks at that time.

This matters for backups and evidence preservation. Two equal logical file hashes say the particular files returned matching bytes when read; they do not prove how their physical storage was allocated, whether failure domains were separate, or that both are independent recovery copies. A genuine external copy can provide independence only if the separate storage and verification conditions are established.

Similarly, a change to one file may leave another logically unchanged according to copy semantics; the current physical allocation does not disclose a fully reconstructable history of prior sharing. A physical or logical acquisition must be interpreted at its actual address space. Do not count shared extents as independent physical copies or infer block ownership from filenames alone.

## 5. Tabletop: assess five ReFS evidence claims

These are fictional training conditions, not actual storage results.

| Supplied observation | Proposed claim | Disposition |
|---|---|---|
| ReFS filesystem reported, per-file setting unavailable | Every file was data-checksummed | Unsupported by metadata checksums alone |
| Training file setting reports integrity enabled now | It was enabled for that file at a prior incident time | Current setting is insufficient without historical evidence |
| Event export reports a corrected corruption | No corruption occurred, because later read succeeded | Keep repair observation and later logical read distinct |
| Two file copies have equal logical hash | Two independent physical copies exist | Hash agreement does not establish storage separation |
| One member image supplied from an incompletely documented pool | Complete original logical dataset is available | Pool membership, generation and validated reconstruction remain unresolved |

For each row, record the source ID, time/build, verified setting or observation, collected layer, actual evidence hash and the narrowest supported proposition. Record which further evidence would be needed and whether authorized. The table exercises review logic, not Windows or storage performance, data recovery or repair capability.

## 6. Review the package and report the boundaries

Before interpreting any ReFS artifact, preserve the original received package, document exact acquisition layers and compare the verified hashes. Review parser support and runtime mode on working copies only, with explicit evidence of how native structures are decoded. Retain format and collection errors as limitations. Any necessary reconstruction or automated filesystem modification belongs to a separately authorized, documented procedure using an appropriately isolated derivative, not the preserved original.

A report should distinguish logical file bytes, external verification, filesystem condition and the available storage-layer observations. Report "not checked" when a setting or earlier condition is unavailable. Report observed consistency only for the evidence and method actually evaluated, not as a general recoverability promise. See [disk image partition and offset scope](/writing/sleuth-kit-disk-image-partition-offsets/) and [backup restoration acceptance](/writing/backup-restore-evidence-acceptance/) for related questions about acquisition and independent verification.

**Primary sources checked December 31, 2026:** [ReFS overview](https://learn.microsoft.com/en-us/windows-server/storage/refs/refs-overview), [ReFS integrity streams](https://learn.microsoft.com/en-us/windows-server/storage/refs/integrity-streams), [ReFS block cloning](https://learn.microsoft.com/en-us/windows-server/storage/refs/block-cloning), and [Get-FileIntegrity](https://learn.microsoft.com/en-us/powershell/module/storage/get-fileintegrity?view=windowsserver2025-ps), Microsoft Learn. This is educational methodology and does not authorize acquisition or provide legal advice.
