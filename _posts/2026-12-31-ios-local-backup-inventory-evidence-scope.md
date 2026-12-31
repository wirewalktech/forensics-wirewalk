---
title: 'iPhone and iPad backup evidence: qualify authorized local backup inventories'
seo_title: iOS and iPadOS Local Backup Evidence Inventory
description: Document authorized existing iPhone or iPad backup copies, encryption state, synchronization
  exclusions, and time boundaries without assuming full device acquisition.
slug: ios-local-backup-inventory-evidence-scope
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0079
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ios-local-backup-inventory-evidence-scope/
content_type: Technical Guides
format: Method and checklist
topics:
- Mobile evidence
- Evidence preservation
- Backup and recovery
- Evidence quality
- Encryption
tools:
- Finder
- Apple Devices
- iTunes
platforms:
- iOS
- iPadOS
- macOS
- Windows
artifact_types:
- Backup inventory
- Backup archive
- Encryption status indicator
- Preservation manifest
- Device association record
filesystems: []
methods:
- Backup inventory review
- Coverage assessment
- Integrity comparison
- Provenance review
level: Beginner
use_cases:
- Evidence readiness
- Examiner training
- Backup preservation
version_scope: Apple Support articles 108771 (backup methods), 108353 (encrypted backup guidance)
  and 108809 (backup management), living support guidance retrieved December 31, 2026. No specific
  OS build, app version or internal backup format verified.
execution_status: Documentation-reviewed backup inventory method and fictional worksheet only. No
  iOS or iPadOS device, account, Mac, Windows PC, backup directory, password, restoration or content
  analysis was accessed or performed.
prerequisites:
- Evidence preservation foundations
- Existing authorized backup inventory or fictional training record; no account access required
related:
- build-an-evidence-preservation-record
- apfs-snapshots-time-machine-evidence-limits
- android-auto-backup-evidence-coverage
- backup-restore-evidence-acceptance
- sha256-file-manifest-verification
content_sha256: 93eaaa7217829bab20d5d8f29cdfec13362ce7d75c9620d7edce1474718d56fa
---

An existing computer backup can be a valuable preservation object, but it is not automatically an image of an iPhone or iPad. Apple distinguishes synchronized information from backed-up information, and local computer backups have explicit content exclusions. A backup inventory therefore needs to describe the specific representation received, its time and encryption state, and what independent evidence would be required to support a statement about its coverage.

This article is for a person reviewing a backup they lawfully own or an examiner reviewing an explicitly authorized, already preserved backup package. The procedure does not access a device or account, extract sensitive contents, read private activity, change passwords, or bypass encryption. When a potential matter involves another person's information or a device of uncertain ownership, stop and obtain appropriate authorization and qualified advice before reviewing the data.

## 1. Separate the preservation question from recovery

The preservation question is whether an existing backup representation can be identified and retained without changing it. The recovery question is whether permitted data can be interpreted or restored under approved conditions. A successful answer to the first does not establish success of the second.

Identify the existing copy by a stable inventory record, its recorded device association, the backing-up application and observed version if known, the time at which it was made if documented, and the time it was received for preservation. Apple documents computer backup methods in its [backup methods support article](https://support.apple.com/en-us/108771). A backup date displayed by a management application is about that representation; individual objects within it may have earlier and different dates.

Do not connect the original device, initiate a new backup, synchronize content, delete or archive anything as part of an evidentiary review unless those actions have been specifically authorized. Such operations can change the state being evaluated. The existing [Apple backup management guidance](https://support.apple.com/en-us/108809) describes ways to manage computer backups. Those consumer management actions are not a forensic preservation protocol and should not be applied to originals during this review.

## 2. Record explicitly what type of backup is present

Distinguish a computer backup from synchronized content or an iCloud backup. The existence of a local backup provides no proof that an iCloud backup also exists. Likewise, an Apple ID, device nickname or a familiar folder label is not sufficient to establish which physical device generated an existing package. Use approved provenance and identity evidence and label any discrepancy. A supplied device association may reflect what a person said at handoff, not a fact independently verified by a reviewer.

Apple's current [backup-method guidance](https://support.apple.com/en-us/108771) explains that computer backups exclude certain data, including categories stored through synchronization, and that backup representations differ from synchronization. The practical review implication is to avoid reporting that an item never existed on a device simply because it is absent from a backup. Different applications and account settings can produce different coverage.

For each question, record the relevant backup type, whether the category is documented as potentially included, applicable sync settings if independently known, whether the specific supplied copy is intact, and whether its contents were actually examined. The last distinction is critical: an inventory review does not inspect content.

## 3. Treat encryption state as an observed attribute

Apple's [encrypted backup support document](https://support.apple.com/en-us/108353) explains that encrypted local backups can include additional material compared with unencrypted ones. The article also describes a management display that can identify the encryption state. A supplied management screenshot showing an encrypted backup can be evidence of what that interface displayed for the identified backup. It does not establish that all eligible data was present, verify the backup's content, or prove that decryption is currently possible.

Record the observation and its source. If the status was only reported by the owner, identify it as a reported state rather than an independently inspected property. Preserve encrypted material without attempting to unlock it during inventory. Authorization to receive or preserve a backup does not necessarily authorize accessing all protected contents. If legitimate interpretation is needed, establish the necessary scope and qualified procedure separately. Do not record or request passwords in the inventory. Restrict access to the preservation package itself according to its confidentiality requirements.

Encryption also changes what an inventory can establish. Comparing the stored bytes of two encrypted copies may establish their retained-byte identity, but cannot establish what plaintext the preserved representation contains. Keep these questions separate.

## 4. Establish preservation identity and time boundaries

On an authorized supplied backup copy, maintain a preservation manifest containing file identities, byte lengths and computed hashes where permissible. The manifest can refer to stable relative paths within the preserved package without exposing names or personal details in a public report. Maintain a private mapping of original identifiers if necessary. Preserve the entire set of received components, not merely the file whose name appears to describe the backup. A partial package may not be suitable for later interpretation.

Document the source of each time value: time displayed in the original inventory, time recorded by the supplying application, time of transfer and time of verification are different observations. A storage filesystem modification time alone is not necessarily the time of the underlying backup operation. Preserve original time zones or state when they are unknown. If a copy's metadata changed during transfer, distinguish that metadata change from the stored bytes; a fresh transfer timestamp does not make the original backup newer.

## 5. Practice with fictional inventories

No device or backup was accessed for this exercise. These records are invented descriptions, not native Apple backup records or a parser demonstration.

| Record | Supplied information | Inventory decision |
|---|---|---|
| B01 | Computer backup dated May 3; encrypted status recorded in supplied management view; full package manifest matches handoff | Representation integrity supported; content and decryptability untested |
| B02 | Computer backup dated May 10; sync configuration unknown; encryption state not documented | Date reported; coverage and protection state unresolved |
| B03 | Owner reports an older cloud backup, no export or service record supplied | Reported existence only; no acquired copy |
| B04 | Supplied directory labelled latest; one manifest member missing | Package completeness failed; retain unresolved package |
| B05 | Copy transfer dated June 1; backup creation time unknown | Transfer date established only, backup date unresolved |

A proposed statement that B01 contains all device data is unsupported. The documented encrypted status changes potential scope but not the proof of actual presence. B02 cannot establish whether synchronized categories would be included in that backup. B03 should not be counted among acquired backups. B04 is not fixed by deleting the missing manifest entry; preserve it as a discrepant item. B05 does not establish that a backup was created on June 1.

Try drafting a five-row preservation register with fields for copy ID, supplied source identity, backup date and provenance, receipt date, backup type, reported or confirmed encryption status, package integrity outcome, and content review status. Every row should state that content review was not performed. The exercise tests reporting discipline, not backup software or device recovery.

## 6. Document a bounded conclusion

An initial inventory should distinguish received, reported, absent and discrepant copies. Report limitations that prevent stronger conclusions and identify what authorized clarification or independent record would help. For example: “The received computer backup B01 was associated with the stated device by the supplied management record. Its retained package matched the handoff manifest; the recorded encryption state was encrypted. No content review or restoration was performed.”

Do not use a new device backup operation as a remedy for uncertain historical coverage. A new backup would have a different creation time and potentially different data and sync configuration. Preserve the question about the earlier representation.

This method does not promise recovery, confirm item-level presence, or authorize an inquiry into private information. Its purpose is to make an existing authorized backup inventory precise and reviewable before separately deciding whether further examination is appropriate.
