---
title: 'Linux mountinfo evidence: process-relative paths and scoped mount identity'
seo_title: 'Linux mountinfo Forensics: Mount Namespaces and Path Identity'
description: Distinguish mount ID, parent, filesystem-relative root, process-relative
  pathname and descriptor scope using eleven closed synthetic checks.
slug: linux-mountinfo-namespace-identity-evidence
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/linux-mountinfo-namespace-identity-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Linux artifacts
- Filesystems
- Evidence quality
- Data formats
tools:
- Linux mountinfo
- Python
platforms:
- Linux
artifact_types:
- Mount inventory
- Mount ID
- File descriptor receipt
- Namespace record
filesystems: []
methods:
- Scoped identifier reconciliation
- Known-answer validation
- Record parsing
level: Intermediate
use_cases:
- Endpoint evidence review
- Container evidence review
- Examiner training
version_scope: Linux man-pages proc_pid_mountinfo(5) retrieved January 1, 2027; Linux
  v6.9 proc filesystem documentation; CPython 3.12.16.
execution_status: Eleven closed synthetic row checks executed twice with matching
  output. No procfs read, process inspection, mount, namespace operation or native
  mount parser test.
prerequisites:
- Process and filesystem identity fundamentals
- Mount-tree concepts
- Disposable Python classroom
related:
- linux-sparse-file-logical-allocation-evidence
- ai-file-identity-hardlink-evidence
- forensic-finding-reproduction-record
doc_id: WW-F-A-0211
content_sha256: cccf86b330aba8312ecf91bc55395d8412d32ee789b779bcadfeb05d0630980d
---

A process's apparent pathname need not identify the object appearing at the same spelling in an administrator's workspace. A namespace, bind root, overmount or process root can change what that pathname means. Preserving a process-scoped mount inventory helps an examiner explain a path observation without guessing which mounted filesystem supplied it.

This is a reference for already preserved, authorized records. It does not direct a reader to enter another process's namespace, collect its descriptors or change a mount. The native interface semantics come from the Linux manual and kernel documentation; the reproducible teaching artifact uses invented text lines only.

## Read the record as a scoped relationship

The [Linux proc_pid_mountinfo(5) manual](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html) defines a line whose first six fields are mount ID, parent ID, device major/minor, filesystem-relative root, process-root-relative mount point and mount options. Zero or more optional fields then precede a hyphen separator. The remaining fields describe the filesystem type, source and superblock options.

These are distinct relationships, not a fixed-width inventory of disk devices.

| Field | What the examiner can compare | What must remain uncertain |
| --- | --- | --- |
| Mount ID | A mount on the observed system in the recorded context | Persistent identity across detach/reuse or reboot |
| Parent ID | Mount-tree relationship within the visible view | Whether an omitted parent is missing evidence or outside the process root |
| Device major/minor | Reported device identifier corresponding to file stat device | Whether different mounts are the same namespace traversal |
| Root | Which filesystem-relative subtree forms this mount's root | The complete historical ancestry of a path |
| Mount point | Reported location relative to the process root | Same visible object in another namespace |
| Mount versus superblock options | Different scopes of options | Universal write protection or application access |
| Optional fields | Recognized propagation relationships with their values | A complete history of mount actions or permissions |

The manual notes that mount IDs can be reused after unmounting. Treat ID equality across separately acquired records as a hypothesis, not as a durable object key. Retain host and boot identity, process instance identity instead of PID alone, namespace identity when independently available, the process root, collection instant and acquisition method. A raw capture and its separately normalized view should both remain available.

## Account for root and overmount interpretation

Suppose an authorized classroom inventory describes mount 20 at process-relative root, mount 35 at `/exam` rooted at a filesystem subtree `/project`, and mount 40 layered on mount 35 at the same mount point. The field describing the root within the filesystem is not another spelling of the process-visible mount point. The distinction is critical when the original source tree cannot be traversed as it would appear to an analyst.

The manual describes a stacked mount's parent relationship to the mount beneath it. In this bounded group, mount 40 is the top candidate because no other same-target mount records it as parent. But the manual also qualifies accessibility when a containing path is itself hidden by another stack. A same-target parent comparison is therefore insufficient to claim that a real path is reachable.

A missing parent row need not be corruption. Mounts outside a process's root can be excluded from its view. Record a gap as "parent ID not present in this captured view" unless further evidence establishes why. The same reasoning applies to a difference between process snapshots: do not equate a missing row with a known unmount event. A changed root, capture scope or process instance may explain it.

## Join descriptor fields narrowly

The [Linux v6.9 proc filesystem documentation](https://www.kernel.org/doc/html/v6.9/filesystems/proc.html) describes the `mnt_id` in file-descriptor information and distinguishes position, flags and inode information. When matching a preserved descriptor receipt to a mount record, compare its mount ID within compatible acquisition context.

For example, a hypothetical descriptor observation from process instance X includes mount ID 35 and inode 145. The included mountinfo record for process X from the same examination interval shows filesystem-relative root /project and target /exam. That correspondence supports a candidate mounted filesystem relationship. It does not identify a persistent filename, prove that the named pathname still exists, or establish that an application read its entire content. An open descriptor can outlive a pathname change. Sequential readings are not inherently one atomic observation, so an intervening state change matters.

Do not join records solely on PID, device number or text source path. If the mount record is missing, reused or outside the available view, fail the join explicitly and document the scope discrepancy. If the artifact is a filtered export rather than the original line inventory, preserve the filter and the count of rows omitted.

## Parse the variable boundary and retain raw labels

The optional region of mountinfo is variable. Counting fixed field positions from the line end or assuming that every row has a propagation field can silently shift the filesystem type. Locate the documented separator at the field boundary in a preserved record; validate the minimum and expected suffix structure. Unknown optional tags are not a reason to misalign subsequent fields. Preserve the raw tag even if the analyzer does not interpret it.

Retain raw escaped path representations alongside any validated display transformation. In particular, a supplied text worksheet can test that a literal escaped token remains intact without attempting to decode or normalize it. Avoid case folding, path canonicalization against the analyst's own filesystem, or resolving symlinks on the evidence host.

## Closed teaching worksheet

- [Synthetic parser and checks](/assets/labs/linux-mountinfo-scope-review/check.py)
- [Observed execution](/assets/labs/linux-mountinfo-scope-review/observed-run.txt)
- [Scope and instructions](/assets/labs/linux-mountinfo-scope-review/README.md)
- [SHA-256 manifest](/assets/labs/linux-mountinfo-scope-review/SHA256SUMS)

The supplied script parses only authored simple rows in memory, includes a parent outside the captured view, deliberately varying optional fields, multiple mounts with a common device value and a local stacked group. It preserves a literal escape token and keeps per-mount and superblock options separate. Two malformed shapes are rejected. The checks do not implement a general mountinfo parser or full path visibility resolution.

In a disposable directory, verify the three files listed in SHA256SUMS, then execute `python3 check.py` and compare against the saved output. The author repeated all eleven closed checks with identical output in Python 3.12.16. Neither run accessed procfs, the operating system's mount state or any process.

Conclude with the exact captured context, mount rows and role of each identifier, and a description of whether a candidate match is adequate for the stated question. Keep filesystem identity separate from path identity and both separate from a person's action. See also [Linux sparse-file observations](/writing/linux-sparse-file-logical-allocation-evidence/) and [file-identity and hard-link evidence](/writing/ai-file-identity-hardlink-evidence/).

Primary Linux documentation retrieved January 1, 2027.
