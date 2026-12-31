---
title: "Btrfs snapshot evidence: nested subvolumes, inode identity and replication lineage"
seo_title: "Btrfs Forensics: Snapshot Scope and Subvolume Lineage"
description: "Inventory Btrfs subvolume IDs, nesting, snapshot origin UUIDs and send-stream dependencies to evaluate what a historical snapshot actually preserves."
slug: btrfs-subvolume-snapshot-lineage-evidence
permalink: /writing/btrfs-subvolume-snapshot-lineage-evidence/
date: '2026-12-31T07:55:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:55:00-05:00'
version: '1.0'
doc_id: WW-F-A-0045
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Filesystems
- Evidence preservation
- Backup and recovery
- Evidence quality
tools:
- btrfs subvolume
- btrfs send
platforms:
- Linux
artifact_types:
- Btrfs subvolumes
- Snapshots
- Subvolume UUIDs
- Replication streams
filesystems:
- Btrfs
methods:
- Metadata inventory
- Lineage reconciliation
- Coverage assessment
use_cases:
- Snapshot preservation
- Backup scope assessment
level: Intermediate
version_scope: "Upstream Btrfs subvolumes, stable btrfs-subvolume manual and send-stream manual reviewed December 31, 2026; verify recorded btrfs-progs/kernel versions and send protocol for the examined artifacts."
execution_status: "Documentation-reviewed approach and fictional tabletop. No native Btrfs command, subvolume, snapshot, send stream, mount or recovery was executed."
prerequisites:
- Basic Btrfs and snapshot concepts
- Authorized inventory or prepared isolated synthetic lab
- Evidence manifest and time-context record
related:
- apfs-snapshots-time-machine-evidence-limits
- solaris-zfs-boot-environments-smf-evidence
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 8c0a813b2337090a6ac2015023d8ab0f26add423b7328b1cd58a90890d2841c8
---

A Btrfs snapshot named `root-before-maintenance` sounds like an image of an entire Linux installation. It might contain system configuration but omit a separately nested subvolume containing the application logs. An inode number duplicated across snapshots may look like a collision until the examiner recognizes that subvolumes have independent inode namespaces. A small send stream may be a complete representation of the selected subvolume or depend on precisely matching parent snapshots.

This reference explains an inventory approach to Btrfs snapshot and replication evidence. It addresses scope and lineage rather than deletion recovery, and uses only an invented tabletop. The upstream Btrfs manuals were reviewed on December 31, 2026; no actual Btrfs system or snapshot was accessed.

## 1. Define the four identities independently

| Identity | Example field | Scope |
| --- | --- | --- |
| Filesystem | Filesystem ID and acquired device membership | The containing volume and its storage topology |
| Subvolume | Root ID, UUID and path within the containing filesystem | A particular independently organized tree |
| Path containment | Parent subvolume ID | The subvolume that contains this object in the namespace |
| Snapshot lineage | Parent UUID; received UUID where applicable | The snapshot's reported origin or received-source relationship |

The [upstream Btrfs subvolume documentation](https://btrfs.readthedocs.io/en/latest/Subvolumes.html) describes an independent directory and inode namespace within the filesystem. A subvolume ID is not a disk partition number and does not represent the physical location of the data. Btrfs snapshots are themselves subvolumes; unchanged file extents may be shared with other objects, rather than occupying separate independent copies.

The same source explicitly notes that inode numbers are not unique across an entire Btrfs filesystem. Within a verified filesystem, the pair of subvolume ID and inode number is a more appropriate object index than inode number alone. For examination of multiple images, also record the filesystem identity and acquire/observation context; an identifier repeated across derived views need not denote the identical version of a file.

A friendly snapshot name is merely one attribute. Renaming a snapshot can change the path without necessarily changing its identity. Equally, another snapshot may be created bearing a similar name. Preserve the raw metadata, including identities and the method that obtained them.

## 2. Document the nonrecursive snapshot boundary

Btrfs snapshot creation does not descend recursively into nested subvolumes. The [nested subvolume reference](https://btrfs.readthedocs.io/en/latest/Subvolumes.html#nested-subvolumes) describes placeholder directories at the locations of nested subvolumes in a snapshot; an empty placeholder can therefore be a consequence of snapshot scope, not evidence that its original directory had no files.

Suppose an invented installation has a root subvolume and a distinct nested subvolume for `/var/log`. A historical snapshot of root might retain configuration files but not the contents nested in that separate logging subvolume. The original system's mount table may also have mapped another subvolume or filesystem underneath a visible directory. The acquired snapshot's apparent directory structure is not sufficient to reconstruct these historical relationships.

Make a mount-and-containment map from a preserved inventory where available. For each case-relevant directory, record which source filesystem/subvolume actually supplied it during the relevant period. If a separately scoped tree was not included in the package, record the gap. Do not broaden collection scope or search unrelated subvolumes merely to resolve a missing field.

## 3. Query only a prepared lab

The operator should supply an already-mounted, isolated synthetic Btrfs environment with documented device membership and at least one harmless nested subvolume and existing snapshot. There must be no original evidence device, production storage or remote service exposed. A read-only command is not a claim of write-blocking on a mounted filesystem; any actual reconstruction or exposure of an image should be designed and validated separately by a qualified examiner.

The following documentation-checked queries describe the prepared synthetic tree only:

```sh
btrfs --version
btrfs subvolume list -a -p -u -q -R /lab/btrfs
btrfs subvolume show /lab/btrfs/root-before
```

Per the [btrfs-subvolume manual](https://btrfs.readthedocs.io/en/stable/btrfs-subvolume.html), `-p` adds the containment-parent ID while `-q` adds a snapshot's origin UUID. The fields refer to different relationships. `-u` reports the subvolume UUID and `-R` adds the received UUID. The `-a` view is broader than a filter for only immediate descendants; the exact visibility and permissions of the selected mount context still need to be recorded. Restrict this broader inventory to the synthetic filesystem approved for the exercise.

Record the path and identifiers, generation fields, creation time as reported, flags, and parent or received identifiers where available. Generation is an internal transaction-related value, not a wall clock. Do not expect generation values from unrelated filesystems to form one timeline.

The [upstream manual](https://btrfs.readthedocs.io/en/stable/btrfs-subvolume.html) describes listing snapshots with `-s` and readonly subvolumes with `-r`. Those are filters, not independent validations that every relevant snapshot existed in the collected representation. Preserve the full inventory and requested filters separately. An inaccessible or deleted historical object is not represented by a verified empty result.

## 4. Separate read-only property from mount options

A read-write subvolume can appear through a read-only mount; the read-only mount option does not establish its persistent subvolume flag. The [upstream flag discussion](https://btrfs.readthedocs.io/en/latest/Subvolumes.html) also explains why changing a received subvolume to writable can undermine assumptions used by replication tooling.

Preserve, rather than normalize, the reported property and mount context. A read-only snapshot is still not a separately write-blocked image. A snapshot can share storage with its origin, and a device failure or incomplete acquisition may affect multiple subvolumes. An acquisition package requires independent source validation and preservation. Avoid changing snapshot flags, default subvolumes, mount policy, quota settings or cleanup state during an examination.

## 5. Account for send-stream dependencies

A Btrfs send stream represents operations for reproducing a subvolume, not the original disks. Per the [btrfs-send manual](https://btrfs.readthedocs.io/en/latest/btrfs-send.html), full and incremental modes differ; incremental streams may depend on parent or clone-source snapshots in matching states. The documentation also describes a no-file-data mode that lacks the corresponding file payloads, and protocol differences among implementations.

Inventory streams with their hashes, recorded send mode, source UUID, target snapshot, parent and clone-source identities, tool and kernel versions, protocol version and independently supplied dependency records. Do not infer that a parent is present simply because an earlier stream has a similar filename. A successful stream read does not establish that missing nested subvolumes were transferred, and a source snapshot identity is not a byte hash.

Retain the original stream. A receive operation writes destination state and can resolve references to other objects; it belongs to a separate approved reconstruction test in disposable storage, not this source-inventory method.

## 6. An invented historical coverage exercise

| Object in the fictional manifest | Containment and lineage evidence | Gap to record |
| --- | --- | --- |
| Root snapshot R7 | Snapshot of root subvolume R; current supplied export | Independent log subvolume not included |
| Logs L | Nested beneath root, separate identity | Historical version not supplied |
| Received root R8 | Received UUID tied to another send source | Compare the exact dependency records, not names alone |
| Incremental stream S | Parent P and clone source C reported | Only P supplied; C and matching state unresolved |

Create a worksheet containing one row per expected subvolume and snapshot identity, with parent ID, parent UUID, received UUID, path, raw generation and timestamp, acquisition description, hash, inclusion decision and scope limitation. Join each source to the relevant historical path, and separately reconcile the dependencies for each stream. Test a negative control: if a directory is an empty nested-subvolume stub, a conclusion that its earlier logs did not exist must be withheld.

For actual examination, verify tool version and all source relationships independently, retain stderr and the exact commands, and hash the immutable inputs before and after analysis. The worksheet is a derived source map, not replacement evidence. It allows a reviewer to identify which parts of the historical question remain unsupported without forcing a recovery, mounting an original or manufacturing missing information. No snapshot or backup label alone establishes a person's actions or the recoverability of specific data.
