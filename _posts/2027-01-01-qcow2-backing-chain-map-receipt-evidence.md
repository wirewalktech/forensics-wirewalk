---
title: 'QCOW2 disk evidence: distinguish explicit zero, inherited data and incomplete
  logical coverage'
seo_title: 'QCOW2 Forensics: Backing-Chain Map Receipts and Zero Clusters'
description: Review QCOW2 version 2/3 cluster semantics and QEMU JSON map receipts
  using closed fictitious extent and dependency comparisons without opening image
  files.
slug: qcow2-backing-chain-map-receipt-evidence
permalink: /writing/qcow2-backing-chain-map-receipt-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0251
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Virtualization
- Disk imaging
- File formats
- Evidence quality
tools:
- QEMU
- qemu-img
- Python
- Evidence worksheet
platforms:
- Linux
- Cross-platform
artifact_types:
- QCOW2 disk image
- Backing chain
- Allocation map
- Virtual extent
filesystems: []
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Advanced
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: QEMU QCOW2 Image File Format version 2/3 and documented qemu-img master
  JSON map interface, reviewed January 1, 2027 (unversioned tool documentation; pin
  actual installed version). Worksheet covers only supplied range arithmetic and fictional
  receipt claims.
execution_status: 9 closed synthetic known-answer checks, repeated byte-identically
  using CPython 3.12.16. No native vendor runtime, actual evidence, production environment
  or collector tested.
prerequisites:
- Evidence preservation fundamentals
- Basic source platform terminology
- Disposable Python environment
related:
- vhdx-differencing-parent-chain-evidence
- linux-sparse-file-logical-allocation-evidence
- raid-member-and-logical-volume-evidence
- sha256-file-manifest-verification
content_sha256: 2fdd3b12d396b84fa4c0da2e08dba24b3a7453a256b44a5b0493baf5e7d219b3
---

A qcow2 disk image is an address translation structure as well as a stored file. In a layered virtual disk, a logical sector may resolve to the overlay, a lower image or a known-zero representation. The bytes stored in a single named image therefore do not necessarily describe the disk view that the guest was using. Evidence must specify whether the question concerns the container, the current virtual disk view, an internal snapshot or a historical preserved chain.

This article concerns pre-existing authorized disk images and previously supplied map receipts. It does not teach VM access, attachment, guest mounting, extraction of private data or image modifications. Never start a VM to validate an evidence chain, and never open pointers to uncontrolled external storage or substitute a backing image by filename. Use isolated, independently identified offline copies and a qualified examiner.

## Establish the coordinate system

The [QEMU qcow2 format specification](https://www.qemu.org/docs/master/interop/qcow2.html) describes versions 2 and 3, fixed-size allocation units and the translation of addresses in the guest disk to locations in the stored image. The image header can describe a backing filename and a backing format extension; it can also have other features and dependencies, such as an external data file. Feature combinations are constrained: the documented raw external-data-file mode is incompatible with a backing file. Image metadata therefore needs its own byte-level identity and supported feature interpretation. A sparse host file's apparent allocated size is not a substitute for the guest coordinate map.

Maintain an inventory at each level of the supplied chain:

| Object | Essential identifiers | Scope limitation |
| --- | --- | --- |
| Top image | Stable receipt ID, container digest and length, virtual size, format features | Container integrity is not inherited data integrity |
| Intermediate or base image | Independent digest, length and its place in the relationship graph | Same basename or location is not proof of correct version |
| External data file | Explicit dependency and independently identified received copy | An image with metadata separately stored may not contain all guest bytes |
| Guest view | Requested snapshot identity, virtual interval and read/representation evidence | Derived view does not preserve all container internals |

The documentation distinguishes ordinary cluster descriptors and extended mapping entries which may address smaller subclusters. It also describes compressed data. As a consequence, a host offset and stored byte count cannot universally be used as the logical offset and byte count. The exact reader and feature compatibility must be established before translation. The classroom fixture does not parse any of these fields.

## Interpret absent allocation narrowly

In the specified ordinary cluster mapping, a cluster lacking its own allocation ordinarily resolves through its backing file; if that file does not cover a region, the specification establishes a zero result for the uncovered portion. In qcow2 version 3 with standard entry semantics, a descriptor can explicitly indicate a known-zero result even where a host allocation exists or a lower image would otherwise supply data. Extended entries use different feature-specific representation.

Three situations can look alike if an inventory uses only allocated-byte counts. A sparse overlay may have no allocation for a region which contains data in its base. A virtual zero representation may deliberately mask lower data. A base chain may have a range outside its defined backing capacity that resolves to zero under supported format semantics. A fourth situation, an unresolved backing dependency, is not a zero result at all. A supplied overlay that references an unavailable lower file must not be silently treated as a standalone disk.

A statement about an archived image's zero-valued logical range is only a statement about that supported and resolved view. It does not establish prior physical erase, secure disposal, historical guest behavior, previous backing contents or absence of a file outside the selected view. Likewise a map row reporting data is not evidence that a specific file exists there. Filesystem interpretation is a separate operation with its own scope.

## Review the mapping receipt independently

The [qemu-img map documentation](https://www.qemu.org/docs/master/tools/qemu-img.html) explains its JSON output fields. A review should keep the following distinctions instead of collapsing them into a single allocated/not allocated Boolean:

- The guest interval is described by start and length. Record the requested range, which may be smaller than the entire virtual disk.
- The data indicator distinguishes actual data from unallocated or optimized zero representations.
- The zero indicator describes a known-zero read result. It is not the inverse of the data indicator.
- The present indicator concerns backing-chain membership and what would happen if the chain were based on a deeper file; it is not a universal file-existence flag.
- Depth identifies where the range resolves in the chain. Depth zero refers to the top; nonzero depth requires qualification of the corresponding lower dependency.
- A host offset can be absent. It must not be reconstructed by assuming a fixed linear mapping. A reported offset with no actual data may describe preallocation.

Preserve the original map bytes, exact QEMU version, source identity, configured chain and selected range, command parameters in the existing receipt, and any diagnostics. Human-readable map output omits known-zero and completely unallocated parts; the documentation warns against treating it as safe machine parsing. A JSON receipt can still contain gaps or overlapping rows after export, truncation or conversion. Verify the claimed coordinate domain independently using sorted half-open intervals, each with positive length and an end no greater than the requested upper bound. Detect gaps, overlaps and invalid extents separately. A complete interval map is structural evidence about reporting, not verified data content.

If the resolved depth is beyond the supplied inventory or the chain is unverified, hold conclusions requiring those rows. Do not repair or rewrite image headers or alter backing references to make the evidence convenient. The QEMU documentation includes mutating operations; they are outside this review. Capture transformed or converted views only in a separate expressly authorized process, with new digests and preservation of the original stored bytes and all known dependencies.

## Classroom receipt exercise

Download the [closed worksheet](/assets/labs/qcow2-chain-map-review/lab.py), [README](/assets/labs/qcow2-chain-map-review/README.md), [recorded observations](/assets/labs/qcow2-chain-map-review/observations.txt) and [SHA-256 manifest](/assets/labs/qcow2-chain-map-review/SHA256SUMS). The rows use invented logical offsets and fictional reported depth/zero/data indicators. The extent check reports coverage of a fixed requested span; the region check assumes a separately stipulated set of verified depth dependencies. No real image or QEMU execution is involved.

In the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual local output from CPython 3.12.16, repeated with identical bytes:

```text
PASS exact interval: bounded-complete
PASS missing tail: gap
PASS overlap: overlap
PASS out of scope: invalid-range
PASS inherited data: data-receipt
PASS missing base: dependency-unverified
PASS optimized zero: known-zero-receipt
PASS data and zero: known-zero-receipt
PASS neither flag: not-established
9 known-answer checks; no disk images opened
```

These are 9 fixed known-answer comparisons. The program accepts no external inputs, contacts no system, and validates only explicitly stipulated states. A repeated result confirms the small model and the distributed bytes, not native implementation correctness or the completeness of any acquired artifact.

## Evidence record and acceptance

An acceptable report identifies a specific view and logical interval, records exactly which source image supplied the range (if known), whether the source reports zero or data, and any absent dependency or unsupported feature. For a map reporting no structural gap within its requested interval, write that the interval coverage of the supplied map was consistent. Do not state that all disk bytes were read and verified unless a separate read and content integrity receipt actually supports it.

The companion intentionally does not reproduce qemu-img, resolve backing paths, interpret header bytes, or execute virtual storage commands. It does not validate all possible combinations of map flags. If the actual evidence question requires a complete view and the dependency graph cannot be authenticated, document the affected portions as unresolved and refer the matter to the authorized examiner.

## Primary references

Reviewed January 1, 2027: QEMU [Qcow2 Image File Format](https://www.qemu.org/docs/master/interop/qcow2.html), especially Header, Cluster Mapping, Standard Cluster Descriptor and Extended L2 Entries; and [QEMU disk image utility](https://www.qemu.org/docs/master/tools/qemu-img.html), map JSON fields. The second source is master documentation, not evidence that an older installed utility emits the same fields. Establish the exact binary version and applicable format support first.
