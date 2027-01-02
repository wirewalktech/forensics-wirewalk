---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0268
content_type: Research & Evidence Methods
format: Reproducible lab
title: 'ext4 extent leaf evidence: distinguish initialized, unwritten and unrepresented
  logical ranges'
seo_title: 'ext4 Extent Evidence: Logical Intervals and Unwritten Blocks'
description: Reconcile logical ext4 block coverage and encoded length boundaries with
  a bounded generated-byte exercise, without reading a disk image.
slug: ext4-extent-leaf-logical-coverage-evidence
permalink: /writing/ext4-extent-leaf-logical-coverage-evidence/
topics:
- File systems
- Disk evidence
- Evidence quality
tools:
- ext4
- Python
- Evidence worksheet
platforms:
- Linux
artifact_types:
- Extent leaf
- Logical block interval
- Extent length encoding
filesystems:
- ext4
methods:
- Representation reconciliation
- Generated-byte validation
- Coverage accounting
level: Intermediate
use_cases:
- Forensic evidence review
- Defensive investigation methodology
- Examiner training
version_scope: Linux kernel 6.12 ext4 on-disk documentation, CPython 3.12.16 generated
  bytes. Inline root leaf only.
execution_status: Eleven deterministic generated-byte checks repeated twice with identical
  output. No native ext4 filesystem, disk image, live recovery or production operations
  tested.
prerequisites:
- Filesystem block coordinates
- Inode concepts
- Disposable Python environment
related:
- ext4-orphan-file-recovery-evidence
- linux-sparse-file-logical-allocation-evidence
- ext4-directory-entry-boundary-evidence
content_sha256: 09e5ee83b272e462829b67d5cbfaf26d959c5b183295d09e407f146824e442ea
---

When examining an authorized ext4 image, a file's logical length and the physical blocks assigned to it are different facts. A report that lists every mapped block as recovered content can conflate an initialized mapping, a reserved but unwritten extent and an unrepresented logical interval. It may also confuse the offset of a metadata record with the block that record references. Each error can artificially make a partial recovery look complete.

The Linux kernel's [6.12 filesystem documentation for inode.i_block](https://docs.kernel.org/6.12/filesystems/ext4/ifork.html) specifies the ext4 extent-tree representations. This guide examines the narrow question of reconciling a decoded inline leaf's logical intervals against a declared file length. It includes a closed generated-byte exercise; it is not a disk-image acquisition, deleted-data recovery technique or replacement for a validated ext4 interpreter. Use only a separately preserved, authorized working copy for actual image analysis.

## 1. Prove the representation before reading the integers

The inode's block-indexing field has 60 bytes, but that space is not always an extent header. Depending on type and feature state it can hold a different representation, including traditional block mapping, in-inode symbolic link data or inline data. Obtain the filesystem feature flags, inode type and flags, inode identity and checksum validation results from a qualified ext4 parser. A number that happens to match an extent magic value is not sufficient evidence of representation.

An extent node begins with a header. Distinguish its depth and recorded count from the capacity of the containing storage. In the inline root, four twelve-byte entries fit after the twelve-byte header. A positive tree-node depth denotes indexes to further extent nodes, not direct file-data mappings. A reviewer who interprets an index as a leaf can construct entirely plausible but incorrect data offsets.

Record each traversed node's source offset, parent reference, declared depth, count/capacity, checksum status (where applicable) and reading errors. The kernel documentation specifies a checksum for external extent blocks when the relevant checksum scheme is in use, incorporating the filesystem and inode context. It also explains that the inode's own checksum covers the inline entries. An external block whose bytes were copied from another filesystem or inode cannot be authenticated merely by reporting its own offset.

Do not reconstruct an unobserved branch from neighboring logical extents; report it as unknown. The generated exercise deliberately handles only a leaf stored in the inline root. It rejects positive depth and does not validate any real filesystem metadata.

## 2. Decode logical and physical quantities independently

A leaf entry identifies the first logical file block, the encoded extent length and a physical start block represented by high and low fields. Physical location belongs to the filesystem's coordinate system, not automatically to an entire device image. Document the filesystem start and unit size; a partition, volume manager or image container introduces another coordinate system. Do not apply an offset formula to an unestablished container layer.

For the 16-bit encoded length, the boundary case matters: 32,768 is a maximum initialized length, not a zero-length unwritten mapping. Larger values indicate an unwritten extent whose actual length is obtained by subtracting 32,768. Thus an encoded 32,770 represents two unwritten blocks. A zero encoded length is rejected by the classroom checker as unusable for this bounded worksheet. Read the field as little-endian as documented, and preserve its original bytes.

Use half-open logical intervals `[start, end)`. A length of three blocks beginning at zero covers blocks zero, one and two. Another extent beginning at five leaves blocks three and four outside the first map. Distinguish gaps in the reviewed mapping from intervals that a fully validated traversal establishes as holes.

The physical start and mapped block count describe allocation representation. They are not a guarantee that these bytes can be read from the image, authenticated or attributed to a user action. A logical file's final partial block must additionally be clipped to its byte length. Do not accumulate an extent's whole allocation as exported logical content when it extends beyond the file's declared end.

## 3. A scoped worksheet

Consider a declared eight-block logical range with two validated leaf entries. One initialized interval covers logical blocks zero through two. A second, unwritten interval covers blocks five and six. A bounded worksheet represents them as follows:

| Logical interval | Mapping category | Interpretation for a report |
| --- | --- | --- |
| 0–3 (end excluded) | Initialized | Candidate mapped data; require read and integrity evidence |
| 3–5 | Unrepresented | No entry in this leaf; only a complete tree can establish a hole |
| 5–7 | Unwritten | Allocation mapping is not proof of initialized file content |
| 7–8 | Unrepresented | Check declared size, traversal coverage and feature state |

Do not combine these categories into one recovered-block counter. A preallocated unwritten interval has distinct representation from a gap. Initialized blocks may still contain unreadable or unsupported content; equality or authenticity must be established separately. If a block-read error occurs, preserve the error interval and any substitution policy employed by the tool. A regular-file byte stream can appear complete in length even when the underlying acquisition contained substitutions.

The appropriate reconciliation asks whether every requested logical byte can be classified, which bytes were actually recovered, and which source and method make each classification defensible. Zero output bytes alone do not establish the original physical contents: a logical representation can synthesize zeros without demonstrating what physical storage would have contained.

## 4. Generated-byte checks

The self-contained [Python exercise](/assets/labs/ext4-extent-leaf-coverage/lab.py) constructs fixed 60-byte inline-root arrays in memory. It never creates or mounts a filesystem, reads raw devices or acquires data. Review the [README](/assets/labs/ext4-extent-leaf-coverage/README.md), verify [SHA-256 membership](/assets/labs/ext4-extent-leaf-coverage/SHA256SUMS) and run `python3 lab.py` as an unprivileged user in a disposable environment.

Eleven known-answer assertions ran twice using CPython 3.12.16 with identical output; [observations](/assets/labs/ext4-extent-leaf-coverage/observations.txt) include little-endian decoding, combination of high/low physical fields, half-open interval accounting, clipping to a requested endpoint, exact length-boundary cases and rejection of incompatible input. The program rejects an internal node, excess inline count, zero encoded length, logical overlap, a short fixture and a logical overflow. The code is only a constrained inline-node oracle, not a real ext4 parser, checksum verifier, allocation checker or recovery utility. The run is not evidence of any live ext4 kernel behavior.

Learners can manually calculate the expected eight-block classification and compare it with the fixed assertion. Reconcile the separate clipped six-block case with a short declared range before moving to an actual tool supplied by a qualified examiner.

## 5. Review the image-analysis receipt

A complete forensic method records the image digest, acquisition errors, filesystem address basis, selected inode identity, link/report context, feature flags, all traversed extents and unverified branches. It preserves original geometry and checksum results, logical byte-length clipping, actual output digests and separate counts of read-error ranges, holes, unwritten ranges and initialized bytes read. If the analyst used independently verified software to interpret the tree, record its name, version, options and output limitations.

Avoid a statement such as “all allocated bytes were recovered.” A specific conclusion might instead say that a stated logical interval was classified according to the recorded mapping, that listed initialized blocks were separately readable in an authorized image, and that other intervals were unavailable or outside validated coverage.

See also [ext4 orphan file evidence](/writing/ext4-orphan-file-recovery-evidence/) and [sparse file logical allocation](/writing/linux-sparse-file-logical-allocation-evidence/). Extent geometry does not identify ownership, modification time, motive or an individual author. It is one layer of the evidence chain, useful precisely when its coordinate system and limits remain visible.
