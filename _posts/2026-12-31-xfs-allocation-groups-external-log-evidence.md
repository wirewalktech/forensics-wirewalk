---
title: "XFS forensics: allocation-group metadata, external logs and image scope"
seo_title: "XFS Forensics: Allocation Groups and External Log Evidence"
description: "Evaluate an XFS image, allocation-group headers, internal or external metadata log and realtime storage coverage without mounting or replaying evidence."
slug: xfs-allocation-groups-external-log-evidence
permalink: /writing/xfs-allocation-groups-external-log-evidence/
date: '2026-12-31T07:55:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:55:00-05:00'
version: '1.0'
doc_id: WW-F-A-0044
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
- xfs_db
- xfs_logprint
- xfs_metadump
platforms:
- Linux
artifact_types:
- XFS superblocks
- Allocation-group headers
- Metadata log
- Realtime section
filesystems:
- XFS
methods:
- Metadata inventory
- Coverage assessment
- Working-copy verification
use_cases:
- Storage evidence preservation
- Filesystem scope assessment
level: Intermediate
version_scope: "Linux kernel 6.12 XFS logging design and upstream xfsprogs manuals as mirrored December 13, 2026; determine actual kernel, xfsprogs version and on-disk feature set before use."
execution_status: "Documentation-reviewed procedure and invented tabletop; XFS tools, native images, log and replay not executed."
prerequisites:
- Authorized laboratory or already supplied evidence inventory
- Knowledge of image offsets and logical volumes
- Verified working copies and isolated examination environment
related:
- sleuth-kit-disk-image-partition-offsets
- ext4-inode-timestamp-field-validation
- build-an-evidence-preservation-record
- freebsd-ufs-zfs-evidence-inventory
content_sha256: 0385775b5bc8e393fcf2c91bd85782aabe9c79d51f5098007615b3caa80baf39
---

A file called `xfs-volume.img` may contain a perfectly valid copy of an XFS data device and still omit a second device on which the filesystem placed its metadata log. A third device might contain the contents of realtime files. A reliable examination begins by identifying the represented geometry and every storage role before interpreting absence, timestamps or the apparent contents of a journal. This is particularly important with enterprise logical volumes and storage-array exports, where the filename does not declare all dependencies.

This article is an educational approach for evaluating an already supplied authorized training package. XFS utilities and native images were not executed here. The command reference was reviewed on December 31, 2026, against upstream xfsprogs man pages and the Linux kernel's XFS design documentation.

## 1. Begin with three possible storage sections

The [xfs(5) reference](https://www.man7.org/linux/man-pages/man5/xfs.5@@xfsprogs.html) explains the data, log and optional realtime sections. A conventional installation puts the log within the data device and may omit realtime storage. Do not assume that arrangement on the basis of the usual default.

| Section | What it represents | What an examiner needs to establish |
| --- | --- | --- |
| Data | Filesystem metadata, ordinary file data and internal log when configured | Partition/LV start, length, filesystem identity and acquired bytes |
| Log | Metadata transaction records supporting recovery | Whether internal or external; separate acquisition and identity if external |
| Realtime | Separate data allocation for realtime-designated files when in use | Whether present, which representation was acquired and its dependencies |

An XFS filesystem begins inside its own partition or logical volume, not necessarily at the first byte of a supplied disk image. See the [partition-offset guide](/writing/sleuth-kit-disk-image-partition-offsets/). Resolve that boundary independently before passing a file to an XFS parser. A recognizable magic value in an unexpected location is a candidate identifier, not a validated location.

The data section is divided into allocation groups (AGs). The [kernel's XFS self-describing metadata design](https://docs.kernel.org/6.12/filesystems/xfs/xfs-self-describing-metadata.html) distinguishes the allocation-group headers—superblock and allocation-related headers—from structures discovered by following filesystem indexes. Do not extrapolate a single parsed header into a conclusion about every allocation group or tree.

## 2. Stage the input without restoring it

Require the collection manifest, relevant environment version, per-member identity and digest, provided partition or volume boundaries, errors and omissions. If evidence arrived as a whole-disk image, a qualified examiner should prepare and verify the appropriate filesystem-range working copy or use a validated read-only mapping. Never attach original media to an ordinary system that might automatically mount it.

Use an isolated offline training machine without production storage, and a prevalidated, immutable regular-file fixture for a synthetic XFS data device. Put logs and generated tool output on a separate writable directory. Record kernel version, xfsprogs version and the actual feature fields, since the current examination utility may know structures unavailable to an older release. Unknown or conflicting fields must remain unresolved until the version-specific parser is independently validated.

Mounting even read-only is not this workflow's acquisition method. The [xfs(5) manual](https://www.man7.org/linux/man-pages/man5/xfs.5@@xfsprogs.html) describes log recovery after an unclean shutdown. Log replay and repair change filesystem state. Preserve the as-captured representation and do not replay the log, zero it, repair metadata or change UUIDs to make the filesystem easier to inspect.

## 3. Inspect narrowly scoped metadata

The approved training file below is a regular file containing an XFS filesystem beginning at offset zero. Verify that condition first. This is documentation-checked syntax only:

```sh
xfs_db -V
xfs_db -r -f -c 'sb 0' -c 'p' /lab/verified/data.xfs
```

The [xfs_db(8) manual](https://www.man7.org/linux/man-pages/man8/xfs_db.8.html) defines `-r` as read-only opening, `-f` as regular-file image mode and `-c` as a command executed when the tool starts. Its superblock description includes the UUID, data and realtime block counts, log location, allocation group count and group size. Capture the original output and stderr, rather than substituting a reconstructed table for the tool transcript.

For the examined format, a reported `logstart` of zero indicates an external log. A nonzero realtime block count calls for a separate review of realtime coverage. Record the values exactly and corroborate against the supplied volume inventory. Stop if the external dependency is unidentified rather than attaching candidate devices by trial and error. Even a confirmed filesystem UUID is not a cryptographic digest of its contents.

If AG 1 exists according to the validated inventory, repeat the same bounded header inspection with `sb 1`. Record which specific header was inspected. The first superblock and redundant structures can represent different update contexts; expect version-specific differences and document inconsistencies, rather than silently preferring whichever display seems plausible. Do not use a feature bit or a CRC result alone to declare the whole filesystem structurally valid.

## 4. Know what the log can and cannot say

The log is not a continuous audit trail of user operations. XFS records metadata changes needed for recovery. The [kernel 6.12 logging design](https://docs.kernel.org/6.12/filesystems/xfs/xfs-delayed-logging-design.html) describes delayed logging and relogging changed objects: updates and physical log records do not have a simple one-to-one relationship with user actions or event times.

For a verified fixture that uses an **internal** log, the [xfs_logprint(8) reference](https://man7.org/linux/man-pages/man8/xfs_logprint.8.html) describes a format-aware display without altering input content:

```sh
xfs_logprint -V
xfs_logprint -f -t /lab/verified/data.xfs
```

The transactional view is specifically the range pertinent to recovery. It is not a record of every transaction since the filesystem was created. The physical-record view has different boundaries and can encounter partially interpreted records. Preserve tool errors and report the exact view used. For an external-log fixture, use the documented external-device option only under a validated configuration that supplies its correct preserved companion; this article does not provide instructions to attach devices or reconstruct an incomplete journal.

A log transaction indicating metadata changes cannot establish who initiated a change or whether a particular application request succeeded. Corroborate with independently acquired application logs, authenticated audit events and reliable clock information; do not assign wall-clock times to transaction identifiers without an independent correspondence.

## 5. Distinguish a metadata dump from a disk image

The [xfs_metadump(8) manual](https://www.man7.org/linux/man-pages/man8/xfs_metadump.8@@xfsprogs.html) defines a representation for metadata diagnostics rather than ordinary user-file payloads. Different version/option combinations affect obfuscation and included log data. Such a package may contain sensitive un-obfuscated metadata, especially in outstanding log records; it is not automatically anonymous.

If you receive a metadata dump, retain its exact generating command and version, known transformations and source context. Do not claim it preserves entire data-device bytes, external devices or deleted file content. A successful diagnostic command only establishes what it tested, not the suitability of that representation for every other question.

## 6. Tabletop: coverage before conclusions

The following records are invented, not output from XFS tools.

| Supplied item | Observed or reported property | Appropriate starting conclusion |
| --- | --- | --- |
| Data image A | Verified range matches filesystem data section; internally reported log location | Candidate for internal-log review; independently validate geometry and feature support |
| Data image B | Log location reported as external; companion missing | Historical recovery/log scope unresolved |
| Data image C | Nonzero realtime block count; realtime acquisition not supplied | Realtime file-content coverage not established |
| Metadata dump D | Generation method reports diagnostic metadata only | User-file byte coverage not established |

Build your own worksheet with one row per storage section, source identifier, expected byte range, obtained range, observed digest, filesystem identity, version, unexplained gap, and next authorized validation. Ask whether each proposed conclusion depends on an absent companion or a recovery transformation. Compare every working-copy hash before and after inspection; record the individual command exit statuses and diagnostic output. A passing hash comparison supports unchanged bytes, not correct interpretation.

The proper disposition of a missing log is “not supplied” or “not identified,” rather than “no transactions.” Where a method requires a recovered view, preserve the original and separately authorize construction and documentation of that derivative in disposable storage. This educational reference does not authorize a recovery procedure or guarantee a file's availability, completeness or evidentiary value.
