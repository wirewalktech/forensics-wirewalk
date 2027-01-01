---
title: "FAT32 FSInfo evidence: compare advisory counts with the selected allocation table"
seo_title: "FAT32 FSInfo Forensics: Free-Cluster Counts and Allocation Evidence"
description: "Qualify FAT32 FSInfo signatures, unknown fields, allocation hints and complete selected-table counts using a closed synthetic worksheet."
slug: "fat32-fsinfo-advisory-allocation-evidence"
date: '2027-01-01T14:20:24-05:00'
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: '2027-01-01T14:20:24-05:00'
version: "1.0"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
permalink: "/writing/fat32-fsinfo-advisory-allocation-evidence/"
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["Filesystems", "Evidence quality", "Disk and device evidence"]
tools: ["Python", "FAT32"]
platforms: ["Cross-platform", "Linux"]
artifact_types: ["FSInfo sector", "FAT allocation table", "Boot parameter block"]
filesystems: ["FAT32"]
methods: ["Known-answer validation", "Allocation inventory", "Source verification"]
level: "Intermediate"
use_cases: ["Disk evidence review", "Examiner training", "Recovery assessment"]
version_scope: "Linux v6.12 FAT source fields and free-cluster implementation; synthetic Python 3.12.16 worksheet. No native FAT32 or driver behavior tested."
execution_status: "Twelve closed known-answer assertions, repeated with matching output; no device, mount, filesystem image, production collection or repair executed."
prerequisites: ["Evidence preservation fundamentals", "Basic little-endian integer representation", "Disposable Python classroom"]
related: ["exfat-allocation-bitmap-entry-set-evidence", "gpt-header-array-crc-evidence", "sleuth-kit-disk-image-partition-offsets", "forensic-finding-reproduction-record"]
doc_id: "WW-F-A-0167"
content_sha256: ff2d832e70c82f1298ea51b6f5988f5fb7b9c18f6fd4748b8314d93f41a1e73b
---

FAT32 provides a convenient sector of filesystem information that can reduce the work associated with finding free space. An examiner who sees a plausible free-cluster count there may be tempted to convert it immediately to unused bytes. A second temptation is to treat the allocation-search hint as an assertion about the state of an individual cluster. Neither should be done without establishing where the fields came from and whether they agree with the applicable allocation table.

This guide studies the distinction between advisory metadata and a complete count of selected table entries. Its small Python worksheet creates synthetic values in memory. It is not a FAT32 image parser, device repair utility or procedure for recovering another person's files.

## Begin with the geometry and the interpretation

The Linux v6.12 [FAT filesystem header](https://github.com/torvalds/linux/blob/v6.12/include/uapi/linux/msdos_fs.h) defines the FSInfo structure used by that implementation. The [mount path](https://github.com/torvalds/linux/blob/v6.12/fs/fat/inode.c) reads the indicated information sector and checks signatures, then evaluates the free-cluster value and previous-allocation hint. It separately tracks whether the free-cluster count is valid; an option affects that interpretation. Later, the implementation range-checks a non-unknown free count against the derived cluster total. The [FAT entry implementation](https://github.com/torvalds/linux/blob/v6.12/fs/fat/fatent.c) contains the free-entry counting operation. These are specific source references; they are not evidence that a particular examined volume was mounted by that kernel or with those options.

The relevant first two signatures and fields are located relative to the FSInfo structure's beginning, not the beginning of the physical device. The following layout follows the field definitions and lengths in the cited Linux header.

| Byte offset | Size | Field | Qualification |
| --- | ---: | --- | --- |
| 0 | 4 | First signature, hexadecimal 41615252 | Little-endian structural indicator |
| 484 | 4 | Second signature, hexadecimal 61417272 | Little-endian structural indicator |
| 488 | 4 | Free-cluster count | Unknown when all 32 bits are set; otherwise a recorded value |
| 492 | 4 | Allocation hint | Record raw value; check domain and actual table state separately |

Before considering the arithmetic, record the authorized image ID, partition and volume offsets, bytes per sector, sectors per cluster, reserved-region bounds, FAT size and number of copies. Establish that the derived data-cluster range is valid for FAT32. Retain the field or record identifying the relevant FSInfo sector; do not assume this relative sector is the same for every format. In particular, the Linux v6.12 source has a fallback for a zero information-sector field during mounting. A reviewer should preserve the original zero rather than silently replace the acquired field with the fallback. Real data could be truncated, damaged, from an invalid volume or from a filesystem of another type.

When the volume has multiple allocation tables, determine from the format and acquired metadata how mirroring and active-table selection apply. Compare separately acquired copies if relevant. A plausible count in one copy does not establish the integrity of the others. If the table selection or part of the image is unknown, withhold claims about the complete allocation domain.

## Record the advisory fields separately from the data-cluster count

An all-ones free count and an actual count of zero are not interchangeable. In the first case the field does not supply a usable numeric count; in the second, the recorded count is zero and can be checked against a table. A count within range may still be stale. Similarly, a hint in the data-cluster domain is not itself a verified free-cluster entry. The examiner can record the table state at that index if the relevant entries are present, without assuming that the hint was intended to describe that state at collection time.

A table scan also has a precisely defined scope. Count only data-cluster entries for the validated volume, beginning with cluster 2, not the reserved entries at indices 0 and 1 or unrelated FAT padding. For FAT32 entry interpretation, distinguish the low 28 bits from the reserved high bits. A nonzero low-order value may represent chain linkage, a bad cluster or an end-of-chain value, not simply application data. The count of zero-valued low-28-bit entries tells us about those entries in the selected FAT, not the number of deleted files, storage-device blocks physically available, or the amount of recoverable data.

Keep raw data, derived interpretation and completeness decisions independently auditable. For instance, a partial table export with 10,000 zero values is not a whole-volume total. Even a complete table may contain corrupt or contradictory chains: table-state arithmetic alone cannot establish the correctness of directory references or cluster ownership. Refer to the separate evidence acquisition and recovery limitations guides before any case work.

## Closed known-answer worksheet

The [lab.py](/assets/labs/fat32-fsinfo/lab.py) script builds its own 512-byte field buffers and a simulated list of 70,002 allocation-table words, including two deliberately excluded reserved slots. It implements the limited educational rules in this article and deliberately refuses an incorrectly sized list. This is a worksheet with FAT-like fields, not a complete FAT32 format validation or reproduction of the Linux driver.

Download the script, [README](/assets/labs/fat32-fsinfo/README.md), [recorded execution](/assets/labs/fat32-fsinfo/observations.txt) and [SHA-256 manifest](/assets/labs/fat32-fsinfo/SHA256SUMS). Inspect the code first. It does not accept device paths, mount filesystems, run an external command or read external data. Use a disposable directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Use an equivalent local hash utility if necessary and record any runtime difference. The observed Python 3.12.16 output included:

```text
PASS zero count retained: ('fields-readable', 0, 2)
PASS unknown sentinels: ('fields-readable', None, None)
PASS out-of-range count: ('fields-readable', None, 3)
PASS hint below data range: ('fields-readable', 4, None)
PASS hint above data range: ('fields-readable', 4, None)
PASS bad signature: ('bad-signature', None, None)
PASS truncated sector: ('incomplete', None, None)
PASS count complete selected FAT: 69997
PASS incomplete FAT refused: None
PASS valid stale advisory differs: True
PASS hint may point at allocated word: True
PASS reserved high bits not allocation state: 0
12 known-answer checks; no native image or filesystem examined
```

Two executions matched byte for byte. The model's first three data entries (indices 2, 3 and 4) contain nonfree states; another word intentionally has only a reserved high bit set. These choices make the selected-table result predictable. An in-range but intentionally stale count differs by one from the scan; the hint deliberately points toward a nonfree entry. The script preserves zero as a number and unknown as a distinct state. This is exactly the distinction a review worksheet should maintain.

The two signatures are tested because the selected implementation explicitly tests them. The worksheet's sector buffer has additional bytes but is not a general spec conformance test; it does not assert all signature, reserved-area, geometry, table-chain or replica invariants. A readable signature means the expected markers were present in the synthetic field buffer, not that the whole volume is sound.

## Reporting worksheet for an authorized acquired copy

Record a finding using columns for: evidence ID; volume geometry and reference; original FSInfo bytes or source locator; raw free count; interpreted count status; raw hint and range; selected table identity and coverage; computed count if complete; differences; verification method and software version. Preserve acquisition errors and unexamined extents separately.

Suppose a fictional selected table has the exact model count above, while FSInfo records 69,998. An appropriately narrow conclusion is that the advisory count differs by one from the complete selected model table, under the stated entry interpretation. We do not know when the advisory field was last maintained. We have not tested a driver, directory ownership, duplication of chains, data contents, or the physical state of removable media. A zero entry does not prove that underlying bytes remain readable; acquisition layer, discard and controller behavior may dominate recovery.

If an image contains two conflicting table copies, report both and the basis for any selection. A repair may rewrite the evidence and remove useful discrepancies. Do not mount writable, run repair, modify the FSInfo count or normalize a suspicious table in place. Preserve the original and work on a documented copy under the applicable authorization and examination plan. A qualified examiner should decide how to handle damage, uncertainty and preservation risks; this exercise is not a recommendation to operate on an actual disk.
