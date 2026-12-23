---
title: 'APFS snapshots and Time Machine: what each preserves, and what each leaves uncertain'
description: A practical macOS evidence reference for distinguishing APFS snapshots, Time Machine backups and acquisition packages, with an inventory method and preservation worksheet.
slug: apfs-snapshots-time-machine-evidence-limits
date: '2026-12-23T16:23:30-05:00'
author: Wirewalk Forensics Editorial
content_type: Research & Evidence Methods
topics:
- Filesystems
- Evidence preservation
- Backup and recovery
tools:
- Disk Utility
- Time Machine
platforms:
- macOS
filesystems:
- APFS
level: Intermediate
prerequisites:
- Documented collection authority
- Basic macOS storage concepts
- An evidence recording plan
layout: article
editorial: true
issued: '2026-12-23'
revised: '2026-12-23'
version: '1.0'
format: Technical reference
artifact_types:
- APFS snapshots
- Time Machine backups
methods:
- Metadata inventory
- Coverage assessment
use_cases:
- Snapshot preservation
- Backup scope review
version_scope: Apple macOS Tahoe 26 Disk Utility and Time Machine documentation; actual host version must be recorded.
execution_status: Official documentation reviewed; macOS GUI procedure not executed for this article.
permalink: /writing/apfs-snapshots-time-machine-evidence-limits/
doc_id: WW-F-A-0003
related:
- build-an-evidence-preservation-record
- preserve-windows-event-logs
- normalize-timestamps-without-inventing-a-timeline
figure: /assets/publication/apfs-snapshots-time-machine-evidence-limits.svg
figure_alt: An APFS container has distinct System and Data scopes; backup scope is separate.
figure_caption: Original scope diagram. Volume, snapshot and backup coverage must be established separately.
content_sha256: cbc2e51eec38a3280e5a78cc566f8df1119e3aeffdb3d8288970dc33e7aef109
last_modified_at: '2026-12-23T16:23:30-05:00'
---

A Mac can contain several different records of its past: the current files, snapshots of a particular volume, and backups on another device or network destination. Those records answer different questions. Before asking whether a missing document can be recovered, establish which record exists, what it covers, and whether its retention is still changing.

This reference helps an authorized IT team, examiner or counsel frame that first assessment. Its recommendations are a documentation method, not an acquisition-tool validation or a guarantee of recoverability. The GUI inventory steps below follow Apple's **macOS Tahoe 26 documentation**; check the guide for the actual system version. No Mac was examined and no GUI procedure was executed for this article.

## Four objects to identify separately

| Object | Useful description | Question to record |
|---|---|---|
| APFS volume | A filesystem within an APFS container; several volumes can share container space. | Which volume and role contain the material in scope? |
| APFS snapshot | A read-only view of a particular volume at a particular time. | Which parent volume, snapshot identifier and recorded creation time? |
| Time Machine backup | A backup set with its own destination, schedule, scope and available history. | Which destination and backup instances were actually examined? |
| Acquisition package | For this workflow, the collected data plus its provenance, scope, verification records and handling history. | What was collected, by which method, with what omissions? |

The first three descriptions follow Apple's [APFS architecture](https://support.apple.com/guide/security/role-of-apple-file-system-seca6147599e/web), [snapshot viewer documentation](https://support.apple.com/guide/disk-utility/view-apfs-snapshots-dskuf82354dc/22.7/mac/26) and [Time Machine guide](https://support.apple.com/guide/mac-help/back-up-files-mh35860/26/mac/26). The fourth is an operational definition used here: an artifact is useful evidence only to the extent that its origin and limits can be explained.

A filename such as `Macintosh HD.dmg` does not answer those questions. Treat filenames and friendly volume labels as descriptions supplied by a system or operator; retain the more specific identifiers and method record alongside them.

## A system snapshot and a user-data snapshot have different scope

Apple describes distinct System and Data volumes in a modern macOS startup container. User documents and other changeable data belong to the Data volume; on macOS 11 and later the operating system boots from a snapshot of the System volume. A snapshot visible on the machine therefore need not contain the user's historical documents. [Apple Platform Security](https://support.apple.com/guide/security/role-of-apple-file-system-seca6147599e/web).

The practical consequence is to inventory by volume and role before selecting an artifact. Record which question each candidate can answer. A boot-related snapshot might be relevant to an operating-system question; it is not a substitute for establishing the coverage of user-data snapshots. If an examination tool displays only one volume, record that limitation instead of describing the result as the whole Mac.

## Local snapshots have a changing retention window

Apple says Time Machine normally makes local snapshots approximately hourly and retains them for 24 hours, with additional handling for the most recent successful backup and updates. It also deletes snapshots as they age or space is needed. The published behavior is a retention policy, not a promise that any particular hourly snapshot will be present when an examiner arrives. [Apple's local-snapshot explanation](https://support.apple.com/en-us/102154).

**Preservation implication:** record what is present now and how that observation was made. A missing snapshot does not, by itself, identify deliberate deletion. Neither a current snapshot count nor a general description of Time Machine proves continuous historical coverage.

Avoid treating ordinary troubleshooting as preservation. Apple's consumer instructions include temporarily disabling automatic backups to remove local snapshots. Do not apply that housekeeping procedure to material being preserved. Escalate acquisition planning before changing backup settings, installing updates or freeing storage. The right decision depends on the machine's state and the authorized question; this article does not prescribe shutting down or keeping every Mac running.

## Backups and local snapshots can contain different files

Time Machine backups do not include the system files and applications installed as part of macOS. Apple also recommends a backup destination separate from the internal disk, because local snapshots reside with the original files. A local snapshot is therefore not an independent disaster-recovery copy. [Time Machine scope](https://support.apple.com/guide/mac-help/back-up-files-mh35860/26/mac/26).

There is a more subtle distinction: Apple's macOS 26 guide states that items excluded from Time Machine backups can still appear in local snapshots. A backup exclusion list should not be reused as a description of snapshot content. [Apple's exclusion documentation](https://support.apple.com/guide/mac-help/exclude-files-from-a-time-machine-backup-mh15622/26/mac/26).

For a specific question, compare the actual artifact sets. Record the backup destination, examined backup dates and documented exclusions separately from each local snapshot inventory. If only one source was accessible, say so. “Not found in the backup examined” is a narrower, defensible statement than “never existed on this Mac.”

## A bounded snapshot inventory in Disk Utility

Use this sequence only in an approved lab or under a qualified examiner's documented plan for a lawfully accessible system. A viewer operation is not evidence that the surrounding operating system is write-blocked. Opening applications on a running Mac is an interaction that belongs in the activity record.

1. Record the computer identity, macOS version and build, Disk Utility version, operator, observed power/lock state, and observation start time with time zone. Record how each value was obtained.
2. Open Disk Utility. Choose **View → Show APFS Snapshots**, then select the relevant volume. Confirm the parent volume rather than relying on the selected row from an earlier session.
3. Show the identifier and time fields needed for the inventory. Apple documents XID, UUID and Date Created among the available columns.
4. Select the relevant rows and use **More (…) → Copy** to record their displayed metadata. Only visible table data is copied; preserve the column labels and selected volume context as well.
5. Record whether the observation completed, whether any volumes or rows were unavailable, and where the resulting inventory was stored. Have a second reader check that every snapshot row maps back to a parent volume.

The menu behavior is documented in the [macOS 26 Disk Utility snapshot guide](https://support.apple.com/guide/disk-utility/view-apfs-snapshots-dskuf82354dc/22.7/mac/26). These steps inventory metadata; they do not acquire snapshot contents. Do not rename, delete or restore snapshots during this inventory. Record an empty list as an observation with scope and time, not as proof that snapshots never existed.

## A disk-image operation needs its own scope check

Apple documents different image-creation operations. Creating an image from a folder does not include the device's free space. Its macOS 26 guide also says Disk Utility cannot create an image of an individual APFS volume, or an APFS container on a Mac with Apple silicon or a T2 Security Chip. These are limits of that documented Disk Utility workflow; they are not a claim that every other acquisition method is impossible. [Apple's disk-image guide](https://support.apple.com/guide/disk-utility/create-a-disk-image-dskutl11888/22.7/mac/26).

Before calling any output a forensic image, require a method description: source object, tool/version, selected scope, format, start/end times, access state, errors and verification procedure. Ask whether the chosen method includes the relevant snapshots and metadata. If that has not been tested for the exact combination of platform, filesystem and tool, mark coverage unverified. A completed progress bar establishes neither that coverage nor completeness.

## Access is a prerequisite, not a promise

With FileVault enabled, Apple describes the internal data volume as requiring valid login credentials or recovery material for authorized unlocking. Record the actual configuration and access state rather than infer them from physical possession. Physical possession of a Mac is not sufficient evidence of readable data access. [Apple Platform Security, published January 28, 2026](https://support.apple.com/guide/security/volume-encryption-with-filevault-sec4c6dc1b6e/web).

Record whether authorized access is available, which data is inaccessible, and the resulting scope limit. Keep secrets out of the public worksheet and report. An access problem calls for the owner's approved recovery or examiner process; this reference provides no bypass method and makes no assurance that data can be recovered.

## The preservation worksheet

Download the [blank APFS preservation worksheet](/assets/resources/apfs-preservation-worksheet.csv). It contains no real device or case details. Use one record for each source and a separate record for each collected output. These are recommended documentation fields, not assertions that a tool automatically provides them.

| Field | What belongs in the record |
|---|---|
| Authority and scope | Written authorization reference, permitted devices/accounts, question and exclusions |
| Source identity | Device identifier, storage/container identity, volume identifier and role |
| Snapshot or backup identity | Snapshot UUID/XID or backup instance and destination identifier |
| Time basis | Original displayed value, time zone/offset, observation time, known clock uncertainty |
| Access and state | Observed lock/power/mount state; authorized access limitations |
| Method | Tool and version, exact selected scope, operator, start/end times |
| Output and verification | Output identifier, verification method/result, error record, storage and custody reference |
| Limits | Unexamined volumes/dates, unavailable objects, unresolved coverage and next review |

Leave unknown values explicitly unknown. Do not silently convert an approximate time into an exact one, or fill an unavailable identifier from a similar-looking object. Record corrections as revisions, preserving the earlier entry.

## Interpret a snapshot as a bounded observation

A snapshot creation time and a file timestamp describe different things. Preserve both labels in the record. Do not silently substitute one for the other or infer that the person associated with an account performed an action at either time.

When comparing two snapshots, write the narrow observation first: which path or identifier was present in which examined source, what content differed, and how the comparison was made. Then identify possible explanations and the additional evidence needed to distinguish them. A difference between two retained views does not by itself establish the exact intervening action, its actor or its intent.

For an internal exercise, prepare a worksheet using an owned lab Mac and a single already-present snapshot inventory. Have another reviewer try to identify the parent volume and time basis from the worksheet alone. The exercise succeeds when the record is independently understandable and its omissions are visible. No sample outcome is asserted here; run results belong in the lab's own dated record.

For a live dispute, preservation urgency, authority and proportional scope should be decided with the responsible examiner and counsel. Educational documentation cannot determine a legal hold obligation or admissibility, and reading it creates no engagement.

## Prerequisite and next reference

Start with [the preservation record method](/writing/build-an-evidence-preservation-record/) to document authority, source scope, transformations and unresolved questions. Then follow the [learning paths](/learn/) for a bounded exercise and its acceptance checks.
