---
title: 'ext4 orphan-file evidence: qualify candidate inodes before inferring deletion'
seo_title: 'ext4 Orphan File Forensics: Candidate Inodes and Recovery Limits'
description: Interpret ext4 orphan-file and legacy chain records, feature flags, footer
  boundaries, and deletion limits with nine closed synthetic checks.
slug: ext4-orphan-file-recovery-evidence
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ext4-orphan-file-recovery-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Linux artifacts
- Filesystems
- Disk and device evidence
- Evidence quality
tools:
- ext4
- Python
platforms:
- Linux
- Cross-platform
artifact_types:
- Superblock
- Orphan file
- Inode references
- Block footer
filesystems:
- ext4
methods:
- Representation and scope review
- Known-answer validation
- Inode context reconciliation
level: Advanced
use_cases:
- Disk evidence review
- Recovery assessment
- Examiner training
version_scope: Linux v6.12 ext4 global and dynamic structure documentation; CPython
  3.12.16, fixed fictional block envelopes.
execution_status: Nine closed synthetic envelope checks executed twice with matching
  output. No native ext4, real filesystem, journal processing or checksum validation.
prerequisites:
- Filesystem blocks and inodes
- On-disk feature flags
- Disposable Python classroom
related:
- ext4-directory-entry-boundary-evidence
- ext4-inode-timestamp-field-validation
- forensic-finding-reproduction-record
doc_id: WW-F-A-0210
content_sha256: 715d5899bf3869daa46bbeeb37749ac2b2ca6f536b77cc8482c466004d70a69b
---

An inode that appears in an ext4 orphan-tracking structure is not necessarily a recovered deleted document. An application can keep an unlinked file open, and filesystem operations that change allocation can span transactions. In both cases the filesystem may need cleanup after interruption. The examiner's first task is to describe the tracking record that actually survives and the filesystem state in which it was found, not to use the word "orphan" as a synonym for deliberate deletion.

This reference is scoped to the on-disk documentation for Linux v6.12. It concerns an already acquired and authorized image and its documented interpretation. No device acquisition, mount, journal replay, repair, undelete operation or native ext4 image is part of the teaching exercise.

## Distinguish the two tracking representations

The [ext4 global structures documentation, section 3.7](https://www.kernel.org/doc/html/v6.12/filesystems/ext4/globals.html#orphan-file) explains why filesystem cleanup needs to track inodes that have been removed from the directory hierarchy while open, or that are undergoing operations whose allocation updates cannot fit into one journal transaction.

The historical representation uses an inode-linked list. The superblock field named `s_last_orphan` identifies the list head; the inode field often interpreted as deletion time, `i_dtime`, holds an inode reference when serving this list. Applying an ordinary timestamp interpretation to that field in this context can produce a deceptively precise but incorrect date.

For the newer orphan-file feature, the superblock identifies a special inode using `s_orphan_file_inum`. Its blocks contain 32-bit little-endian inode-number slots. A zero slot is empty. Two words at the end of each block have different meanings: the magic marker and block checksum. The documented magic is 0x0b10ca04. Neither footer word is a candidate inode number.

| Recorded feature or field | Narrow significance |
| --- | --- |
| `COMPAT_ORPHAN_FILE` | Filesystem supports the special orphan-file representation |
| `RO_COMPAT_ORPHAN_PRESENT` | Indicates potentially valid orphan-file entries requiring examination in the relevant state |
| `s_orphan_file_inum` | Inode reference locating the special orphan file |
| Legacy `s_last_orphan` | Starting reference for the historical linked representation |
| Orphan slot | A candidate referenced inode, when the containing structure and state are corroborated |
| Footer checksum | A value to validate according to the actual format and implementation, not an inode reference |

The documentation describes the presence flag as being set when the filesystem with the feature is mounted writable and cleared on clean unmount. A set flag alone is not proof of an unclean shutdown. A clear flag alone does not establish that there were never orphan inodes. The condition is state-at-observation, not a durable history of all previous events.

## Preserve structure context before interpretation

A collector's record should identify the image and its digests, the filesystem offset, the relevant superblock copy, block size, inode range, feature flags, and whether any replay or repair occurred before the image was produced. It should also describe which blocks could not be read. If a copy contains only selected files, rather than filesystem metadata, this method may be out of scope.

For a legacy chain, retain the raw bytes and decoded reference for each traversed member. A defensible examiner should bound the traversal by inode range and detect repeats, missing records and unexpected termination. Never read a reused inode field as an event time without first deciding which structural interpretation is applicable. If a field looks like a plausible Unix timestamp but also serves a linked structure, report the ambiguity with the raw value.

For a special orphan file, first qualify its referenced inode and block coverage. Use the documented block size to determine the boundary of each block, not an arbitrary sector-size assumption. Separate the nonzero entries from footer fields. Validate the magic, and separately validate the checksum using the exact compatible method. A magic match on an arbitrary block outside the special inode's mapped content is not sufficient to establish membership in the structure.

A nonzero candidate within the inode-number range is only one structural check. Correlate the acquired inode's state and available allocation metadata, journal coverage and directory observations. A duplicate, out-of-range or unavailable reference requires re-examination rather than silent deduplication or replacement. No new evidence is created by selecting the most plausible reading.

## What can the record support?

A hypothetical orphan-file block contains candidate 122. The inode's surviving metadata suggests a regular file but the directory export omits its prior name. The orphan slot does not supply the name. A directory entry referencing inode 122 elsewhere in an earlier snapshot may add a candidate relationship, but the comparison must account for inode reuse and snapshot chronology; the matching number alone does not establish continuity.

Consider a different candidate whose recorded link count and captured state are consistent with an unfinished truncate operation. The examiner should avoid describing that as an unlinked user file without other evidence. The [ext4 dynamic structures documentation](https://www.kernel.org/doc/html/v6.12/filesystems/ext4/dynamic.html) is useful for reviewing the applicable inode fields and directory records; exact interpretation must account for feature and version differences.

Report what data was captured, what was not captured, validation and reconciliation results, and the residual alternatives. Recovery cannot be promised from the orphan mechanism. Previously allocated regions may have changed, read coverage can be incomplete, and results after processing a copy may differ from the original filesystem state. Keep those results separate.

## Reproduce a bounded envelope review

The four companion files hold an entirely fictional worksheet written in Python 3.12. It constructs ordinary 1,024-byte teaching blocks in memory and verifies that the footer occupies the last two 32-bit slots. It checks nonzero references, size and range conditions, an absent feature or presence flag, duplicate candidates and bad magic. A deliberately invalid footer checksum token is retained as a token; the exercise does not implement the ext4 checksum and never labels a block verified merely from magic.

- [Teaching check](/assets/labs/ext4-orphan-file-review/check.py)
- [Observed run](/assets/labs/ext4-orphan-file-review/observed-run.txt)
- [Readme and scope](/assets/labs/ext4-orphan-file-review/README.md)
- [File integrity manifest](/assets/labs/ext4-orphan-file-review/SHA256SUMS)

Download the supplied files to a disposable directory, inspect the script, verify the listed files with `sha256sum --check SHA256SUMS`, and run `python3 check.py`. The recorded execution and its second execution by the author returned nine matching closed checks. No real filesystem structure was acquired or parsed; testing an authored envelope is not native filesystem validation.

## Suggested examination record

Record the representation and source reference, feature flags at acquisition, candidate slots and block locations, magic and checksum results, inode context, missing regions and interpretation limits. Qualify any repaired or replayed derivative with its own digest and transformation record. A conclusion such as "the preserved orphan file contains candidate inode 122, corroboration pending" is more useful than a generalized conclusion that a named item was deleted at a particular time or by a particular person.

Related background: [ext4 directory entry boundaries](/writing/ext4-directory-entry-boundary-evidence/), [ext4 inode timestamp validation](/writing/ext4-inode-timestamp-field-validation/), and [evidence reproduction records](/writing/forensic-finding-reproduction-record/).

Primary technical references above were retrieved January 1, 2027.
