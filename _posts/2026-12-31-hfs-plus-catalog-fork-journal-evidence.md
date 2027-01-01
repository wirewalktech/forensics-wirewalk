---
title: 'HFS Plus forensic evidence: qualify catalog identity, fork extents and journal coverage'
seo_title: 'HFS Plus Forensics: Catalog, Fork Extents and Journal Scope'
description: Review legacy HFS Plus filesystem evidence using Apple TN1150, distinguish file identity and multiple forks,
  and repeat a closed eight-check extent geometry exercise.
slug: hfs-plus-catalog-fork-journal-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0094
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/hfs-plus-catalog-fork-journal-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Filesystems
- macOS artifacts
- Evidence preservation
- Evidence quality
- Storage evidence
tools:
- Python
- Evidence worksheet
platforms:
- macOS
- Cross-platform
artifact_types:
- HFS Plus volume header
- Catalog record
- Extent record
- Fork
- Filesystem journal
filesystems:
- HFS Plus
- HFSX
methods:
- Filesystem geometry review
- Metadata correlation
- Known-answer validation
level: Intermediate
use_cases:
- Legacy filesystem examination planning
- Examiner training
- Evidence coverage review
version_scope: Apple historical TN1150 HFS Plus Volume Format (not APFS, classic HFS or every modern implementation). Closed
  CPython 3.12.16 in-memory teaching exercise of arithmetic and extent-key matching; no filesystem parser.
execution_status: Two local Python 3.12.16 process executions produced identical transcripts with eight closed known-answer
  checks. No HFS Plus volume, disk image, journal, Mac, native filesystem parser or recovery procedure was acquired, opened
  or exercised.
prerequisites:
- Filesystem allocation concepts
- File image preservation concepts
- Basic Python 3 for the closed lab
related:
- apfs-snapshots-time-machine-evidence-limits
- sleuth-kit-disk-image-partition-offsets
- ntfs-mft-reference-sequence-evidence
- sha256-file-manifest-verification
content_sha256: 9e915ac4a6a853d1db77655f94e578563d55b90bf32400f4400bf118d936b671
---

A legacy HFS Plus file catalog can provide a recognizable file name, file identifier and logical size even when not all allocation information necessary to interpret the associated content has been retained. In particular, a data fork's extent mapping and a separately represented resource fork may have very different coverage. A clean-looking catalog derivative is not a complete evidence acquisition.

This educational reference uses Apple's archived [Technical Note TN1150](https://developer.apple.com/library/archive/technotes/tn/tn1150.html) to describe the historical on-disk representation and a small, deliberately invented exercise in extent arithmetic. It does not mount an HFS Plus device, interpret recoverable content or execute filesystem code. APFS and classic HFS are different formats; determine the actual source format before applying the reference.

## 1. Establish the volume boundary

TN1150 describes the HFS Plus volume header, catalog, extents overflow file, allocation file, attributes file and startup file as interrelated structures. The volume header has a fixed location relative to the start of the volume, not necessarily the start of the supplied image. Allocation blocks are the filesystem's own units and their size belongs to the volume's geometry. Do not substitute an assumed device-sector size for that unit.

Before analyzing a separately authorized source, preserve a record of the image's source identity, container or partition boundaries, exact byte length and acquisition exceptions. Confirm the volume's start, block-size interpretation, and whether all required metadata regions are accessible to the approved read-only analysis implementation. The [disk-image offset reference](/writing/sleuth-kit-disk-image-partition-offsets/) describes why partition start and parser offset units need separate verification.

TN1150 also describes HFSX, a variant of HFS Plus that can have distinct name-comparison behavior. Retain the actual observed format and comparison rules rather than folding observed names by a generic transformation. Stored Unicode spelling and a presentation-normalized path may differ; keep the original name representation as evidence.

## 2. Distinguish identity, hierarchy and data

The catalog B-tree represents the filesystem's file and folder hierarchy. In the catalog, a name and parent relationship are distinct from a catalog node ID, or CNID. The identifier is scoped to the containing volume. The format describes conditions related to identifier reuse, so a numeric CNID without the volume, capture and state does not link arbitrary historical observations. The name itself is not a content digest. Hard links can further complicate comparisons between presented paths and underlying data.

The file record separately describes its data and resource forks. Each fork has its own logical size and extent coverage. The first extent descriptors are held with the fork data in the catalog file record; additional descriptors can reside in the extents overflow B-tree. TN1150 specifies overflow keys in terms of the file identifier, fork kind and offset into the fork measured in allocation blocks. The logical fork offset is not the physical extent's starting block.

Treat the following evidence layers separately:

| Record | Review question |
|---|---|
| Volume geometry | Which partition and allocation-block interpretation apply? |
| Catalog record and thread relationship | Which file/folder identifier and hierarchy are supported at this observation? |
| Data-fork mapping | Are the extents for the logical data range represented and resolved? |
| Resource-fork mapping | Was a distinct resource fork recorded or included in the derivative? |
| Attributes and allocation metadata | Which additional metadata and allocation claims are supported? |
| Journal | What consistency-related metadata records are within the acquired journal scope? |

A report that exports ordinary visible file bytes may omit resource-fork and attribute information. A metadata-only inventory may support no full file-content claim at all. Ask the acquisition or analysis tool what was included. Do not silently replace missing extent bytes with zeros or compute a digest over an incomplete reconstruction without disclosing its exact scope.

## 3. Repeat a bounded extent geometry exercise

Download [review.py](/assets/labs/hfs-plus-fork-geometry/review.py), [the lab instructions](/assets/labs/hfs-plus-fork-geometry/README.md), and [the recorded transcript](/assets/labs/hfs-plus-fork-geometry/results.txt). The script contains no real filesystem records and cannot receive an image path. It performs integer arithmetic and compares hardcoded tuples in memory. Read the script first, then run only that closed fixture in a disposable local folder:

```sh
python3 review.py
```

The model defines a 100-allocation-block volume, 4,096-byte blocks, and a fictional file with logical data-fork size 33,000 bytes. Its eight one-block initial extents describe 32,768 bytes of allocation capacity. The teaching overflow record supplies one additional block. This covers a total allocation capacity of 36,864 bytes, while the last logical block contains only 232 bytes of the hypothetical payload. Allocated area beyond logical length is not automatically file content.

Each extent is represented in the script by its starting physical allocation block and its block count. The added extent's overflow key must identify the same file and fork, and begin at logical allocation-block offset 8. A physically out-of-range extent is rejected; a physical block overlap is also flagged in this deliberately simple model. Actual filesystem interpretation is more complex and requires a qualified parser, full format validation, allocation-state reconciliation, error-region assessment and matching source provenance.

These are the actual closed-fixture results from CPython 3.12.16; a second separate process returned a byte-identical transcript:

```text
CPython 3.12.16
PASS catalog-only: insufficient-mapped-capacity | capacity=32768
PASS matching-overflow: sufficient-mapped-capacity | capacity=36864
PASS wrong-fork: unresolved-overflow-key | capacity=None
PASS wrong-file: unresolved-overflow-key | capacity=None
PASS wrong-fork-offset: unresolved-overflow-key | capacity=None
PASS outside-volume: invalid-volume-bound | capacity=None
PASS physical-overlap: overlapping-physical-extents | capacity=None
PASS final-block logical byte count: 232
8/8 closed synthetic known-answer checks passed
```

The matching case supports only the model's capacity and key checks. It neither reads the described bytes nor demonstrates the completeness of any real volume. "Sufficient" is not a filesystem integrity verdict or recovery guarantee. In particular, the model does not parse B-tree nodes, decode flags, establish allocation ownership, handle damaged metadata or test the actual layout of on-disk extent descriptors.

## 4. Explain why journal coverage is different

TN1150 describes the optional HFS Plus journal as a consistency mechanism for filesystem metadata, rather than protection for payload bytes in a fork. This is distinct from an independent, indefinitely retained activity log. A supplied journal derivative may support narrow observations about the records available within its captured scope. It is not automatically a complete chronology of changes, a list of every user action, or a backup of the referenced file data.

TN1150 also distinguishes active transactions in the journal buffer from inactive regions and describes the journal information block’s location relationship to its device. Preserve the journal header, its context and any externally referenced storage boundary where the source warrants it. Merely finding bytes outside the active transaction range does not establish that those bytes represent valid retained transactions.

An evidence package should distinguish the original preserved state from a reconstructed or replayed state. A journal-related recovery action can change how metadata is interpreted and may modify the underlying storage if performed incorrectly. Do not mount, replay or repair evidence for this exercise. In professional work, if an authorized examiner needs to test reconstruction, preserve the original first, use a separate controlled derivative, document the implementation and actions, and independently validate the resulting representation. Do not imply that replay establishes every prior state.

## 5. Conclude at the fork and source boundary

For each observed file record, identify the volume/capture, observed CNID and name context, fork identity, declared logical size, extent coverage, missing regions and parser version. Qualify the relationship to the allocation metadata and whether an independent content digest was possible. Preserve derivative hashes, method parameters and diagnostic output.

An appropriate narrow finding for the invented incomplete case is: "The supplied model catalog extents map capacity for 32,768 of a declared 33,000 logical bytes. The required additional mapping was not supplied. The record supports a declared size but not complete file content." The exercise does not establish whether the bytes exist elsewhere.

Use the [APFS and Time Machine evidence reference](/writing/apfs-snapshots-time-machine-evidence-limits/) for a different Apple filesystem and backup architecture; do not transplant these HFS Plus structures to APFS. The [SHA-256 manifest guide](/writing/sha256-file-manifest-verification/) provides independent file-package membership checks when an actual authorized derivative is available.

**Primary source:** Apple [Technical Note TN1150, HFS Plus Volume Format](https://developer.apple.com/library/archive/technotes/tn/tn1150.html), reviewed December 31, 2026. This historical documentation is not a statement about current macOS mounting behavior. The exercise validates its own synthetic arithmetic only.
