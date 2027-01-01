---
title: "Linux sparse-file evidence: distinguish logical content from allocated representation"
seo_title: "Linux Sparse File Forensics: Logical Hashes, Blocks and SEEK_HOLE"
description: "Compare generated sparse and densely written files in a native local test and qualify logical content hashes, reported allocation and hole semantics."
slug: "linux-sparse-file-logical-allocation-evidence"
date: '2027-01-01T14:20:25-05:00'
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: '2027-01-01T14:20:25-05:00'
version: "1.0"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
permalink: "/writing/linux-sparse-file-logical-allocation-evidence/"
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["Filesystems", "Evidence quality", "Backup and recovery"]
tools: ["Python", "stat", "lseek"]
platforms: ["Linux"]
artifact_types: ["Regular file", "Logical content digest", "Allocation metadata"]
filesystems: []
methods: ["Known-answer validation", "Logical hashing", "Metadata comparison"]
level: "Intermediate"
use_cases: ["Evidence review", "Examiner training", "Backup verification"]
version_scope: "Linux man-pages lseek(2) and stat(3type); native CPython 3.12.16 on Linux 6.18.64 in a temporary local classroom directory."
execution_status: "Six native temporary-file known-answer checks passed in two matching runs; st_blocks and offsets separately observed, not portable assertions. No disk image or actual evidence tested."
prerequisites: ["Evidence preservation fundamentals", "Basic Python and SHA-256", "Disposable ordinary-user local Linux classroom"]
related: ["sha256-file-manifest-verification", "ssd-nvme-deallocation-recovery-evidence-limits", "tar-member-order-and-duplicate-name-evidence", "forensic-finding-reproduction-record"]
doc_id: "WW-F-A-0168"
content_sha256: d43a15cd62d41d22c8012c5f1e1a4ab89afe271165115a3bfedbaf47756cdc11
---

A regular file can have the same logical byte stream as another file yet occupy a very different amount of allocated storage. This matters when verifying a backup, producing a logical file collection, interpreting a disk-use report or comparing the representation of a virtual disk. A hash calculated over the bytes read through the file interface answers a narrower question than a comparison of allocation records.

This article demonstrates two freshly generated regular files that return equivalent logical contents. One was written consecutively; the other was created by leaving an intervening range unwritten. The demonstration uses ordinary files in a new temporary classroom directory and requires no device access.

## Three evidence layers

When acquiring and interpreting authorized evidence, identify the storage or logical layer being examined:

| Layer | Evidence question | What a matching value does not establish |
| --- | --- | --- |
| Logical bytes | Does reading the complete file return the same byte sequence? | Identical on-disk allocation, extent layout or file identity |
| File metadata | What size, reported allocation and object identifier are present at this observation? | Complete physical media state or storage ownership |
| Image/storage layout | Are allocated extents, unmapped ranges and representation metadata preserved? | Recoverable data outside acquisition coverage or human activity |

The [Linux stat(3type) manual](https://man7.org/linux/man-pages/man3/stat.3type.html) documents the logical size and allocated-block fields. On Linux, the latter uses units of 512 bytes; it does not become a physical-device location by multiplication. A reported allocation amount lower than logical length can prompt a closer look at file representation. It is not a map of all physical extents, and filesystem sharing, allocation policies and underlying storage may complicate its meaning.

The [Linux lseek(2) manual](https://man7.org/linux/man-pages/man2/lseek.2.html) describes SEEK_DATA and SEEK_HOLE, which allow a program to query the next data position or hole reported through the filesystem interface. The end of file acts as an implicit hole. Filesystems need not expose an exact allocation map through these operations; the manual describes a valid minimal behavior that reports the whole logical stream as data until end of file. Written zero bytes can also differ from unallocated zeros in the representation. Interpret the returned offsets only as the behavior of the tested interface, not an independently verified disk map.

A byte-wise logical copy may expand holes; a sparse-aware tool may preserve or reconstruct sparse ranges according to its own rules. Both copies could return the same content hash even if their storage representations differ. A content hash should therefore be named according to its exact scope rather than simply being called the hash of the image.

## Closed native classroom demonstration

The [lab.py](/assets/labs/sparse-file-representation/lab.py) creates two 1 MiB regular files with four ASCII bytes at each end and the same logical zero-filled middle. One file is written in full. To create the other, the script seeks forward after the first four bytes and writes the final four bytes. It synchronizes each file, reopens it read-only, records the metadata on the descriptor, reads its logical contents, and queries the first data and hole offsets if the interface supports them. It does not attempt direct media acquisition or modify any existing file.

Download the script, [README](/assets/labs/sparse-file-representation/README.md), [recorded observations](/assets/labs/sparse-file-representation/observations.txt) and [checksum manifest](/assets/labs/sparse-file-representation/SHA256SUMS). Review the source; it generates its temporary directory automatically, takes no path arguments and removes both generated files upon normal exit. Do not point an analogous exercise at a source evidence directory. Run as an ordinary user in a disposable local classroom environment, with Python 3.12 installed:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The actual native run in Linux 6.18.64 with Python 3.12.16 recorded:

```text
PASS dense logical size
PASS sparse logical size
PASS dense complete byte stream
PASS sparse complete byte stream
PASS logical SHA-256 equality
PASS distinct file object identities
logical SHA-256 d6198c1f2ec35534bae2f0be7b97e9d0c32b48aef72cb3e35e9d5fdd40351aad
dense st_blocks 2048 offset report {'SEEK_DATA': 0, 'SEEK_HOLE': 1048576}
sparse st_blocks 16 offset report {'SEEK_DATA': 0, 'SEEK_HOLE': 4096}
6 known-answer checks; allocation observations are not assertions
```

The two local invocations in the author environment produced identical recordings. The six known answers are deliberately about stream length, logical bytes, digest equality and two distinct objects. Neither a particular block-count ratio nor a particular SEEK_HOLE offset is asserted across filesystems. Here, the reported allocation values multiplied by 512 are 1,048,576 bytes and 8,192 bytes respectively. This is an observed property of the two temporary files and local filesystem interface; it is not proof of how many bytes were written to a physical SSD, a compression ratio, copying performance, or storage efficiency under production conditions. The test reports Linux runtime version, not filesystem-specific internals or underlying physical hardware. A rerun in an environment without the two seek modes can still verify logical bytes while reporting unsupported interface behavior.

Further, this lab queries only the first occurrence from offset zero. It is not a complete extent enumerator. For a complete mapped representation, select a suitable method for the format and acquisition scope and validate that method separately with known-answer fixtures.

## Acceptance criteria for evidence copies

Before collecting a file, determine whether the question requires logical contents, file metadata, allocation representation, or a block-device image. Preserve authorization and written scope. In an approved read-only examination of an acquired copy, record the file's source identifier, acquisition timestamp and location, the representation type, logical length and exact byte stream hashed, and acquisition/verification tool versions. If storage layout is material, record which metadata were actually captured, which method obtained reported extents, and the interpretation limits.

Account for compression, copy-on-write and other layers without assuming they are present. A file-level report does not preserve unallocated media or all filesystem state. A disk-image hash may include its own container framing or compression, while a logical image-content hash may cover an exposed virtual stream; label these separately. No single digest can replace a manifest of coverage.

For a test or review worksheet, introduce these fictional outcomes:

| Observation | Acceptance decision |
| --- | --- |
| Complete source and destination logical hashes agree, but allocation differs | Logical-content criterion satisfied for these byte streams; representation criterion not satisfied or not established |
| Digests agree, but acquisition tool skipped alternate metadata outside the selected stream | Bytes validated within scope; other metadata not validated |
| Hole information unsupported | Preserve observed interface result; don't derive the allocation map from zero-valued reads |
| Source read error or uncertain coverage | Record error range and acquisition behavior; do not call complete equality verified |

Where copy verification is significant to litigation or a complex storage failure, obtain qualified examiner guidance on the relevant preservation method. Avoid writing to the source, including running a conversion or sparse-rewrite tool. A logical hash is valuable integrity evidence when its scope is explicitly stated. It does not by itself prove the completeness of an acquisition, the previous storage allocation or who created or used the file.
