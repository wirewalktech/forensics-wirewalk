---
title: "Android Auto Backup evidence: distinguish app eligibility, transfer scope and restored state"
seo_title: "Android Auto Backup Forensics: Scope and Evidence Limits"
description: "Review Android application backup scope by OS version, target SDK, backup rules, transfer channel and retained datasets; avoid inferring deletion from missing restored files."
date: '2026-12-31T08:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T08:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0064
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: android-auto-backup-evidence-coverage
permalink: /writing/android-auto-backup-evidence-coverage/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Mobile evidence, Backup and recovery, Evidence quality]
tools: [Android Auto Backup]
platforms: [Android]
artifact_types: [Application backup rules, Application manifest, Backup dataset, Restore receipt]
filesystems: []
methods: [Coverage assessment, Configuration comparison, Restore validation]
use_cases: [Mobile evidence review, Evidence planning, Backup review]
level: Intermediate
version_scope: "Android Developers Auto Backup documentation for API 23 onward, with particular attention to Android 11/API 30 and Android 12/API 31 and target SDK differences; reviewed December 31, 2026. OEM and later release variations require confirmation."
execution_status: "Documentation-reviewed method and fictional tabletop; no Android device, app, cloud account, backup, actual restore or mobile evidence examined."
prerequisites: [Evidence preservation foundations, Basic Android application storage and SDK concepts, Authorized supplied records or fictional training materials]
related: [backup-restore-evidence-acceptance, apfs-snapshots-time-machine-evidence-limits, sqlite-wal-evidence-scope]
content_sha256: 3d4766a95136a2c46ab95ce0dab28495401af3388445b401867ff239849bf9f1
---

A restored Android application may open successfully while some earlier local files are absent. That outcome is not sufficient to conclude that a user deleted the files. Application backup eligibility, exclusion rules, the available backup dataset, and the path used for restoration all affect which bytes could be observed. The central forensic question is not simply whether a backup exists but what it could actually contain.

This reference addresses Android's Auto Backup application-level facility using the platform developer documentation. It is not a device extraction procedure, does not describe accessing someone else's account or device, and does not assume that a backup is an image of physical storage. A qualified mobile examiner should determine how to handle an actual device, preserving its state and respecting authorization and confidentiality before any action.

## Scope begins with app identity and version

According to [Android Developers, Back up user data with Auto Backup](https://developer.android.com/identity/data/autobackup), the facility covers eligible apps targeting and running on Android 6/API 23 or later. It preserves selected app data and allows developers to customize or disable backup. The applicable behavior depends on the device OS, the app's target SDK and sometimes implementation details. The app version installed at the relevant backup time may differ from the version currently installed or that used for restoration.

The same document explains that ordinary app files, shared preferences and database directories are generally eligible under default rules, while cache and explicitly designated no-backup locations are excluded. Cloud Auto Backup has a 25 MB limit per app, backup conditions and a latest-only backup model within each dataset rather than an unlimited historical archive. Those properties matter when evaluating missing records. A device-to-device transfer has separate conditions and may not obey the same rules as the cloud pathway.

Record:

- An app package identifier and version/build for the source and target, and whether they are actually known.
- Device OS release, target SDK for that app build, relevant manufacturer/platform variations, and the approved date range.
- Provenance of the app manifest and backup rule documents. A current developer source tree is not automatically the configuration of an installed earlier build.
- The exact pathway represented by preserved records: cloud backup, device transfer, manually provided app-level export, or something else.
- Time of the dataset, conditions or failures recorded in source receipts, and any unknowns about retention.

An app setting from today's manifest cannot establish the contents of a historical backup. For example, a newer build may exclude a database that an earlier build included; the reverse may also occur. Require a version-to-rule relationship in the analysis, and explicitly retain an unresolved version when it cannot be verified.

## Compare channel-specific backup policy

Google's documentation distinguishes older XML backup rules from the newer extraction-rule format on Android 12 and later for apps targeting API 31 and above. It also describes manufacturer variation: disabling app backup in the manifest may not prevent device-to-device transfer on some devices. The relevant XML rule set can vary with the actual device OS and target SDK combination; do not reason from a single manifest attribute without resolving the applicable branch.

| Record | Meaning to evaluate | Insufficient by itself |
|---|---|---|
| App manifest backup setting | Eligibility preference in this verified build | Exact retained files |
| Include/exclude rules | Scope by file domain and applicable channel | Evidence that a backup occurred |
| App directory classification | Potential inclusion or exclusion | Actual acquired contents |
| Backup receipt or dataset metadata | Observed generation or reported state | Complete image of all device data |
| Restored app output | Observed state after restore and app behavior | Unmodified historical state |

The documentation distinguishes included default locations and intentionally omitted cache/no-backup paths. A missing cache record therefore may be consistent with expected backup behavior. The application database directory's eligibility does not establish that every database companion artifact was preserved consistently. Where SQLite is involved, apply the [SQLite WAL evidence scope](/writing/sqlite-wal-evidence-scope/) principles; an isolated main database file is not proof of the full database state at a particular instant.

## Design a review without touching a device

In a supplied-record review, first inventory the existing authorized materials. Preserve the originals and receipts, use separately verified copies, and do not initiate backup, restore, reinstall, reset, transfer or change settings just to test a hypothesis. Those are state-changing actions and can destroy or alter evidence. This reference supplies no commands for invoking them.

On the copies, establish app version and the relevant platform behavior from authoritative documents or supplied build metadata. Build a matrix with an expected artifact class, rule domain, effective channel, version applicability, and source record. Label each row included by design, excluded by design, conditional, or unknown. This is a policy assessment, not observation of backup contents.

Next inventory the supplied backup evidence or already-existing restore receipt, if authorized. Give each item a stable identifier, record its byte integrity and any access limits, and record the actual observation date. Do not collect additional account details to fill gaps beyond the authorized purpose. Compare the inventory to the expectation row by row.

A restore is a transformation. Application initialization, migration, remote synchronization and newly created files can change the result. If an independently approved training study later tests restore behavior on an expendable synthetic device, record the source app version, fixture bytes, channel, backup receipt, target build, pre-restore target state, and whether initialization and network synchronization occurred. Separate the original fixture from the observed restored result. Never generalize that controlled experiment to another OEM, OS version or actual case without validation.

## Fictional tabletop: resolve four missing items

Assume a fictional app targeted API 31 and its preserved matching Android 12 build rules included database files in cloud backup but excluded a training preferences file. A supplied fictional restore inventory lists an app database only; there is no original backup receipt. A separate note claims a device transfer occurred but does not document which channel produced the inventory.

| Invented source item | Observed in supplied inventory | Supported assessment |
|---|---|---|
| database plan.db | Yes | A database object is represented; its historical state and sidecars require scrutiny. |
| excluded prefs file | No | Consistent with assumed cloud rule, but channel is unresolved. |
| cache status.tmp | No | Consistent with default cache exclusion; no deletion finding. |
| other internal file | No | Scope, backup generation and actual channel need verification. |

This tabletop is intentionally ambiguous. A strong review does not classify all absences as policy exclusions because the cloud-versus-transfer assumption is unresolved, and no verified backup receipt fixes the dataset age. If a reliable independent receipt later establishes channel, generation and app build, revise the assessment with that source rather than silently replacing the original uncertainty.

## Acceptance and limits

A review record should let a second examiner reconstruct which platform version and rule branch were applied, which app build and transfer pathway were independently established, and which artifacts were actually observed rather than expected. Distinguish unavailable material, deliberate exclusions, absent records, unresolved scope and unreadable data. Where needed, ask the authorized source custodian or qualified examiner for further records through the agreed process, not an ad hoc device action.

No mobile acquisition, backup, restoration or vendor-specific comparison was executed for this article. The fictional table illustrates reasoning only. It neither establishes recoverability nor identifies a person. For cases involving legal process or potentially sensitive records, consult counsel and a qualified examiner; this is not legal advice.

## Primary reference

- Google, Android Developers, [Back up user data with Auto Backup](https://developer.android.com/identity/data/autobackup), including the backup-file, dataset, scheduling, restore and version-dependent rule sections, reviewed December 31, 2026.
