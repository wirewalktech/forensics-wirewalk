---
title: "OpenBSD and NetBSD FFS evidence: disklabels, superblocks and tool differences"
seo_title: "OpenBSD and NetBSD FFS Forensics: Disklabel and Dumpfs"
description: "Plan authorized offline FFS examination with verified partition boundaries, OpenBSD and NetBSD dumpfs differences, and cautious metadata interpretation."
slug: openbsd-netbsd-ffs-disklabel-superblock-evidence
permalink: /writing/openbsd-netbsd-ffs-disklabel-superblock-evidence/
date: '2026-12-31T07:55:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:55:00-05:00'
version: '1.0'
doc_id: WW-F-A-0047
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Filesystems
- Evidence preservation
- Evidence quality
tools:
- disklabel
- dumpfs
platforms:
- OpenBSD
- NetBSD
artifact_types:
- BSD disklabels
- FFS superblocks
- Cylinder groups
filesystems:
- FFS
- UFS
methods:
- Partition mapping
- Metadata inventory
- Working-copy verification
use_cases:
- Disk image examination
- Storage evidence assessment
level: Intermediate
version_scope: "OpenBSD 7.8 and NetBSD 10.1 manual pages; pinned reference releases rather than a claim about current latest releases."
execution_status: "Primary-manual-reviewed procedure and synthetic paper exercise; no BSD native utilities or filesystem images executed."
prerequisites:
- Authorized, verified offline synthetic image and storage map
- Release-matched isolated analysis environment
- Documented sector size and partition offset units
related:
- freebsd-ufs-zfs-evidence-inventory
- sleuth-kit-disk-image-partition-offsets
- build-an-evidence-preservation-record
- ext4-inode-timestamp-field-validation
content_sha256: 66e4227795f2492e37bedb98c36661d730a853fc729df3c05317f79cda463bc7
---

A BSD filesystem examination may begin with familiar terms: disklabel, Fast File System (FFS), superblock and cylinder group. Familiar names do not imply identical device conventions, command options or feature support across BSD systems. OpenBSD and NetBSD publish distinct manuals for their native utilities. This article compares two pinned releases, OpenBSD 7.8 and NetBSD 10.1, and focuses on identifying the proper filesystem boundary and interpreting a metadata report—not recovering deleted files or repairing storage.

The proposed examination is for already supplied, authorized synthetic training copies in isolated environments. No native BSD system, image, or commands were executed for this article. The commands are documentation-reviewed references for the stated releases, not verified results.

## 1. Establish three boundaries

A whole-disk image, a BSD partition and an FFS filesystem are different scopes. A whole-disk image can contain outer partition structures, disklabels, and multiple inner partitions. A partition image may begin exactly at the start of its filesystem; it may also contain a container, encryption layer or space beyond the end of the filesystem. A filesystem parser's success does not by itself prove the image retains all surrounding context.

Start an evidence register containing:

- Original imaging scope, exact byte length and expected hash; whether the image represents a disk or a particular partition.
- The storage geometry supplied with acquisition: logical sector size, offset units, and outer partition/container ranges; document any virtual or physical device distinction.
- Source OS release and architecture, original device name if known, and evidence for the selected FFS variant.
- The label/map source, including whether it was produced during acquisition or by attaching a verified copy in a later environment.
- Tool version and environment, command, exit status, raw output, warnings and derived interpretation.

Do not infer the sector size from a familiar convention or use the first plausible superblock as proof of the selected partition boundary. Reconcile the outer map, any BSD label and the selected byte range. If they disagree, stop and retain each observation.

## 2. Disklabel interpretation is platform specific

OpenBSD's [disklabel(8)][ob-label] and NetBSD's [disklabel(8)][nb-label] describe viewing and manipulating label information. For these releases, the basic disk argument allows displaying label information. Both utilities also have options that write or edit data; these are deliberately excluded here.

Given an approved isolated OpenBSD 7.8 lab whose supervisor has already prepared a read-only training device identified as sd1, the review command is:

```sh
disklabel sd1
```

In an equivalent NetBSD 10.1 training environment with the preassigned device wd1:

```sh
disklabel wd1
```

These are documentation examples only. Device labels are not portable identifiers. Never substitute a discovered production disk or attach original evidence to test the command. Independently check the virtual attachment, read-only enforcement, image hash and purpose of the specified device. Preserve the complete output and exit result rather than only the selected partition line.

A subtle distinction: the default utility may report label information known to the kernel rather than independently confirming that every field was read from intact, original bytes. OpenBSD's [sd(4)][ob-sd] documentation, for instance, discusses creation of a label in memory if initialized label information is absent. NetBSD's label manual describes architecture-dependent raw partitions and alternative partition schemes. Thus a displayed label is an observation with its own provenance, not always a direct byte-for-byte representation of a persistent disklabel. Compare it with the separately preserved source map and release-specific interpretation.

Partition letter alone is insufficient to identify content across systems. Do not assume a certain letter universally means the whole disk or the root filesystem. Record the selected start, size, units, filesystem-type hint and architecture, together with how each was obtained.

## 3. Compare the two dumpfs dialects

The [OpenBSD 7.8 dumpfs(8)][ob-dump] manual describes its default output as a detailed description of filesystem superblock and cylinder-group information. For the hypothetical OpenBSD lab above, assume the supervisor has also identified the specific approved raw partition as rsd1a and independently verified that it contains the intended FFS:

```sh
dumpfs /dev/rsd1a
```

This is an inventory operation, not a filesystem mount or check. The OpenBSD option that emits a new filesystem creation command is not needed and must not be confused with an inspection workflow. Do not execute a generated creation command.

The [NetBSD 10.1 dumpfs(8)][nb-dump] manual provides a specific regular-file image option and a superblock-only option. If the supervisor has supplied a verified file whose offset zero is the intended NetBSD FFS filesystem boundary:

```sh
dumpfs -F -s /lab/verified/partition.ffs
```

The NetBSD flags are not a portable OpenBSD syntax. NetBSD documents other observation modes for alternate superblocks, cylinder groups, allocated inodes and WAPBL journal details. These are distinct metadata scopes; no claim is made that their outputs represent all historical changes. In particular, a journal inspection mode does not convert journal contents into a complete activity timeline.

| Report element | OpenBSD 7.8 approach | NetBSD 10.1 approach |
| --- | --- | --- |
| Filesystem geometry | Default detailed dump | Superblock-only mode available |
| Cylinder group detail | Default dump | Dedicated selection available |
| Regular-file image syntax | Do not assume a NetBSD option exists | Explicitly documented |
| Journal or alternate metadata modes | Verify separately against release documentation | Documented flags in its own manual |

Capture full text and warnings on a separate analysis destination. Inspect the original before producing condensed excerpts. For each output, record the actual FFS format, feature set, filesystem block/fragment sizes if reported, and bounds. If an output does not identify a format or a feature is unsupported, record that as unknown. A block size is not a disk-sector size: units must be made explicit throughout.

## 4. Work a synthetic boundary exercise

Assume two invented training packages, with numbers chosen for straightforward arithmetic. They are not outputs of any actual tool.

| Package | Supplied object | Start of selected partition in original disk | Selected partition length |
| --- | --- | ---: | ---: |
| O | Full disk image | 4,096 sectors | 32,768 sectors |
| N | Partition-only image | 4,096 sectors on original disk | 32,768 sectors |

Assume the acquisition's verified sector size is 512 bytes for both packages, and the partition-only image has already been extracted correctly. The selected original start is 2,097,152 bytes; the partition length is 16,777,216 bytes. O needs a view starting at byte 2,097,152 within its full disk image. N starts at byte zero in its supplied image and the same offset must not be applied a second time.

The supervisor documents O as OpenBSD 7.8 FFS with a corresponding release-specific screen or report, and N as NetBSD 10.1 FFS with a partition envelope. The examiner calculates the exclusive end of O's range as 18,874,368 bytes and verifies that it fits within O's supplied logical disk length. For N, the supplied partition image length must match the stated 16,777,216 bytes. A different length, unsupported image compression/container, or inconsistent sector unit warrants investigation before parsing.

The expected worksheet outcome is an explicit image-relative interval and an original-disk-relative interval, not fabricated superblock measurements. The correct byte ranges are independently calculable. A matching label report is supporting evidence, not a substitute for this range check.

## 5. Interpret resilience structures cautiously

Superblocks and allocation summaries describe filesystem structure and particular represented state. They are not independent evidence that each stored file is intact. Alternate superblock copies may differ in age or validity. Cylinder-group summaries and observed inode metadata can support checks of filesystem geometry and allocation but do not by themselves identify who created a file or the number of previous files at a location.

If a parser reports disagreement, preserve the reporting tool, address or group identifier when available, warning and original bytes in accordance with the authorized evidence procedure. Consider an inconsistent captured state, unsupported format, wrong boundary, damaged bytes or a parser limitation. Do not run repair utilities to make the observations agree. Do not mount or replay an original filesystem. If a separate recovery step is justified, it requires a separately authorized disposable working derivative and documented before/after state.

Native testing should first use known, disposable, release-matched synthetic filesystems with a predetermined partition map and content manifest. Compare the metadata against that manifest, verify the supplied copy before and after the examination, and keep negative or unsupported results. This article provides a test plan but no execution result. For ambiguous media, disputed findings or unknown feature combinations, use a qualified examiner familiar with the specific BSD release.

## Primary references

Reviewed December 31, 2026. These are release-specific documents.

- OpenBSD 7.8: [disklabel(8)][ob-label], [dumpfs(8)][ob-dump] and [sd(4)][ob-sd].
- NetBSD 10.1: [disklabel(8)][nb-label] and [dumpfs(8)][nb-dump].

[ob-label]: https://man.openbsd.org/OpenBSD-7.8/disklabel.8
[ob-dump]: https://man.openbsd.org/OpenBSD-7.8/dumpfs.8
[ob-sd]: https://man.openbsd.org/OpenBSD-7.8/sd.4
[nb-label]: https://man.netbsd.org/NetBSD-10.1/disklabel.8
[nb-dump]: https://man.netbsd.org/NetBSD-10.1/dumpfs.8
