---
title: 'OpenZFS scrub evidence: separate integrity scan coverage, repair and pool
  state over time'
seo_title: 'OpenZFS Scrub Forensics: Scan Coverage, Repair and Pool State'
description: Interpret OpenZFS scrub, resilver, repair and transaction-group records
  as time-qualified evidence rather than a complete historical integrity guarantee.
slug: openzfs-scrub-repair-state-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/openzfs-scrub-repair-state-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Filesystems
- Recovery
- Evidence quality
tools:
- OpenZFS
- zpool
platforms:
- Linux
- FreeBSD
artifact_types:
- Pool status
- Scrub record
- Storage health log
- Transaction group
filesystems:
- ZFS
methods:
- Source verification
- Collection scope assessment
- Recovery assessment
level: Intermediate
use_cases:
- Storage evidence review
- Recovery acceptance
- Incident response
version_scope: OpenZFS v2.3 zpool-scrub, zpool-status, zpool-history and zpoolprops
  man pages, retrieved January 1, 2027.
execution_status: Documentation review and explicitly hypothetical tabletop comparisons
  only; no OpenZFS installation, pool, device, scrub, import or repair exercised.
prerequisites:
- Evidence preservation fundamentals
- Basic storage integrity and ZFS pool concepts
related:
- openzfs-send-stream-chain-provenance-evidence
- freebsd-ufs-zfs-evidence-inventory
- raid-member-and-logical-volume-evidence
- backup-restore-evidence-acceptance
doc_id: WW-F-A-0181
content_sha256: 37c8a4f1a88dc4ba3c70a91e85cfd5f477f1516de98ece8086a3405624ef2bb4
---

Storage incident review often begins with a healthy status report. The report might state that a scrub completed, that zero bytes were repaired, or that no known data errors were recorded. Those observations can be valuable, but they are not interchangeable with a block-image integrity digest, an independently tested backup, or evidence of what the storage pool contained before the status snapshot.

This guide uses the official OpenZFS v2.3 man pages. It limits its recommendations to interpretation of already authorized receipts and safely obtained read-only status exports. No scrub, import, pause, resume, repair or production operation is recommended for evidence acquisition. A scrub can consume substantial I/O and alter evidence when repairs occur; preservation and remediation decisions require separate authorization.

## What kind of examination occurred?

The [zpool-scrub(8) documentation](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-scrub.8.html) distinguishes an ordinary scrub from a resilver. A scrub checks data integrity using checksums and, for replicated layouts, may automatically repair damage it discovers. A resilver examines data that the implementation already identifies as out of date. Both can be I/O-intensive, and the documented operation restricts concurrent scrub and resilver activity.

The documentation also describes a mode limited to files with known data errors when its stated prerequisites apply, and a mode that begins from a previous transaction-group position. Consequently an ambiguous phrase such as "the pool was checked" is inadequate. An examination record must identify which operation was actually run and under what configuration.

| Receipt class | Typical purpose in v2.3 documentation | Scope limitation relevant to review |
| --- | --- | --- |
| Ordinary scrub | Check pool data against checksums; possible repair with replication | Results apply to the applicable observed scan, not every prior pool state |
| Resilver | Reconcile data known to be out of date | Not equivalent to an ordinary scrub of all pool data |
| Known-error scrub | Revisit files associated with known errors | Narrower operation with prerequisites |
| Continuation from prior transaction-group marker | Review intervening changed data according to documented semantics | Requires provenance for the preceding scan and marker |
| Paused/incomplete operation | Retain progress or report partial examination | Not a completed-scan receipt |

Record installed version, feature state and exact original operation evidence rather than infer the mode from a percent-complete screenshot. Older versions and vendor appliances may have different support, output fields and options.

## Scan progress and current status

The v2.3 scrub man page identifies separate phases of metadata scanning and block scrubbing. A progress report can describe the amount of referenced data encountered during scanning and the portion of that data issued through the scrub I/O. Do not confuse the former with the latter. The documentation also warns that a changing live pool can cause progress calculations to behave counterintuitively, including briefly exceeding 100 percent. This is not evidence of a parser failure without additional context; nor is a displayed percentage a fixed measurement of a forensic image coverage domain.

The [zpool-status(8) reference](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-status.8.html) describes detailed pool health and approximate progress and time estimates. It documents the presentation of vdev identifiers, device paths, exact numeric and structured JSON modes, and verbose error information. A reviewer should retain the original presentation before canonicalizing numbers, converting sizes or stripping context.

Subject to an explicitly authorized operational collection and existing runbook, a read-only *observation* may be documented with commands like these for an already loaded designated classroom or approved system:

```sh
# Documentation only; not executed in this review.
zpool status -g -p TESTPOOL
zpool get guid,load_guid,last_scrubbed_txg TESTPOOL
zpool history -il TESTPOOL
```

These display current state or retained history without requesting a scrub, repair or pool import. Replace the inert pool identifier only if the collection is authorized, the version supports these fields, identity is independently verified, and the activity is approved. For evidence devices, prefer existing preserved receipts and validated forensic copies. Never import an unknown evidence pool just to obtain this report. The history command can expose identifying administrative context, so keep the original under the appropriate confidentiality controls.

## Link the scan to the right pool and time range

The [v2.3 pool properties reference](https://openzfs.github.io/openzfs-docs/man/v2.3/7/zpoolprops.7.html) distinguishes pool GUID and load GUID. The latter changes when the pool is loaded, whereas the pool GUID is its more persistent identifier. The properties reference also describes the transaction group up to which the last applicable scrub checked and repaired the dataset, and notes that an error-only scrub does not update the marker.

A transaction group is an implementation marker, not a calendar timestamp. Preserve it as such; correlate wall clock only from relevant supporting records, with source clock and uncertainty explicitly retained. A matching pool name can be ambiguous after migration, restoration or re-creation. A matching pool GUID alone does not establish that two status exports came from the same load episode or pool state. Use independent acquisition receipts and, when available, the load context.

The [zpool-history(8) reference](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-history.8.html) distinguishes retained command history from optional internally logged records and extended identifying context. A command history entry identifies a recorded action, but not necessarily its successful completion or checked data set. Do not assume the retained history contains every prior action. Preserve the original record boundary and observed export coverage.

For a storage acceptance or incident review, request the following separately:

- Pool identity and layout, version, feature-state and relevant load context.
- Start, progress, completion or interruption receipts, with raw dates and clock context.
- Scan kind and documented coverage, including whether continuation or known-error-only mode was used.
- Current errors and repair information, including whether those values have reset or changed since earlier receipts.
- Independently retained alerts, operations history and available backup or restore verification.
- Scope evidence for the specific files, datasets, snapshots or other artifacts of interest.

Encrypted datasets do not require loaded keys for an ordinary scrub under the documented v2.3 behavior. The scrub documentation states a separate limitation: if keys are unloaded, a file's name may not be available to verbose status for an unrepairable checksum error. Do not treat absent filenames as absent damage; there may be a scope or resolution limitation.

## Three hypothetical review cases

These are decision worksheets, not measurements on a running pool.

| Supplied classroom receipts | Finding one could support after validation | Further question |
| --- | --- | --- |
| A status snapshot says scan completed and describes repairs | Recorded scan outcome includes repairs | What prior damage evidence was preserved and what did repair change? |
| A progress snapshot shows metadata scan near completion, little issued data | Metadata phase advanced; final block-scrub coverage not shown | Is there a later verified completion receipt? |
| Healthy status after a recovery, prior error report unavailable | A healthy state was reported at observation time | Were earlier errors, original data and scan scope preserved? |

Assess each row without replacing missing records with later healthy status. The verbose error display described in the status reference concerns error-reporting scope; treatment of entries may vary with features and file removal. An empty current error listing is not a historical proof of absence of errors, corruption, deletion, intentional modification or unreadable prior data.

## Report an integrity observation, not an identity guarantee

An examiner might state: "The supplied OpenZFS v2.3 status receipt for pool X reports a completed ordinary scrub at the recorded time, with the stated repair outcome. The receipt's transaction-group marker and pool identity were preserved. The underlying devices, original data state before repair and complete historical error coverage were not independently examined." That wording makes the difference between observed current health and verified historical integrity auditable.

A scrub checks storage-level consistency against checksums. It does not test application correctness, authenticate the author of data, validate a separate evidence copy, prove an independent backup recoverable, or establish absence of unauthorized modifications. Maintain separate custody and cryptographic digest records for acquired evidence. Stop and consult authorized storage specialists and examiners if operational actions would change evidence.

## Primary references

- OpenZFS v2.3: [zpool-scrub(8)](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-scrub.8.html), [zpool-status(8)](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-status.8.html).
- OpenZFS v2.3: [zpool-history(8)](https://openzfs.github.io/openzfs-docs/man/v2.3/8/zpool-history.8.html), [zpoolprops(7)](https://openzfs.github.io/openzfs-docs/man/v2.3/7/zpoolprops.7.html). All retrieved January 1, 2027.
