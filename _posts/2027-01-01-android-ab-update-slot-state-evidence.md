---
title: "Android A/B update evidence: distinguish running, active, successful and merged states"
seo_title: "Android A/B OTA Forensics: Running Slot, Boot Success and Snapshot Merge"
description: "Interpret Android A/B update status and Virtual A/B snapshot merge scope without equating an active slot, successful boot, or update record with full device history."
slug: "android-ab-update-slot-state-evidence"
date: '2027-01-01T14:20:27-05:00'
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: '2027-01-01T14:20:27-05:00'
version: "1.0"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
permalink: "/writing/android-ab-update-slot-state-evidence/"
content_type: "Technical Guides"
format: "Technical reference and tabletop"
topics: ["Mobile evidence", "Evidence quality", "Incident response"]
tools: ["Android Open Source Project", "OTA metadata"]
platforms: ["Android"]
artifact_types: ["Slot-state record", "OTA update status", "Virtual A/B snapshot state"]
filesystems: []
methods: ["Source verification", "State reconciliation", "Defensive preservation planning"]
level: "Intermediate"
use_cases: ["Mobile evidence review", "Incident readiness", "Examiner training"]
version_scope: "AOSP architecture documentation A/B and Virtual A/B; Android 12 and later compressed Virtual A/B context as documented. Manufacturer and release implementation limits noted."
execution_status: "Primary-source documentary review and authored fictional state worksheet. No handset, virtual Android platform, bootloader, OTA, snapshot or native command executed."
prerequisites: ["Mobile evidence authorization", "Evidence preservation fundamentals", "Basic version and state concepts"]
related: ["android-auto-backup-evidence-coverage", "android-bugreport-diagnostic-coverage-evidence", "ios-local-backup-inventory-evidence-scope", "forensic-finding-reproduction-record"]
doc_id: "WW-F-A-0170"
content_sha256: 9b0f1cfe9e2142078994354d5e07d20392865fc94ee530f2142c8830fdc0c362
---

A mobile evidence report often records the device software release near the beginning of the examination. That is useful context, but system-update metadata may describe several overlapping states: the system currently running, the system the boot process is intended to select next, a result recorded for an earlier update stage, and a storage-layer merge that has not finished. A single value called "active" is not automatically a complete statement of the current operating system.

This guide concerns lawful review of already-received device documentation or diagnostic records. It explains the A/B architecture in Android Open Source Project (AOSP) documentation, with a fictional training worksheet. It provides no method to unlock a device, change boot slots, acquire protected partitions or bypass security.

## Separate the state variables first

AOSP's [A/B system update architecture](https://source.android.com/docs/core/ota/ab) explains why A/B updates are designed around two slots and how multiple attributes participate in boot selection. The current slot is the running one. The active slot refers to the preferred next boot choice, not necessarily the system executing at observation time. Each slot may have a bootable state, and the successful indication concerns a slot relevant to boot completion. The documented fallback process can change which slot will be tried after unsuccessful attempts.

These are conceptual definitions in the cited architecture, not a claim that every manufacturer uses the same storage layout, presents all attributes in diagnostics, or stores histories in a uniform record format.

| State dimension | Meaning to record | What it is not |
| --- | --- | --- |
| Currently executing slot | Reported source of the system in operation at observation time | The slot selected for a future boot |
| Active or preferred slot | Reported boot selection preference | Proof that an upcoming boot will succeed |
| Bootable attribute | State relevant to whether a slot can be selected for boot | Independent verification of every partition's integrity |
| Successful attribute | State concerning successful operation of a bootable slot | Proof of every system service or application's correct functioning |
| Update/merge phase | State of a particular documented update or snapshot operation | A complete chronological history |

A report should preserve the terminology and source version, not flatten independent values into a generic "updated: yes." Record whether the fields were contemporaneous, whether the record is current or historical, and whether the diagnostic describes the actual host or merely summarizes another component's result.

AOSP also documents [Virtual A/B](https://source.android.com/docs/core/ota/virtual_ab). For dynamic partition data, the documented update architecture uses snapshots and merges data after confirming successful boot. The compressed approach described for Android 12 and higher uses an Android-specific copy-on-write snapshot format. The documentation explains that a merge interrupted by reboot may resume afterward. Storage and runtime state therefore need to be distinguished: a successful boot record does not ensure that the associated merge has finished. The specific Android release, vendor implementation, partition type and update mode matter. A traditional physical A/B architecture must not be interpreted using an assumed Virtual A/B layout.

## Preserve what the record actually describes

A qualified mobile examination plan should document authorization and device handling constraints before collection. A currently running device may have volatile state, pending operations, encryption and access limitations. A change of state during handling could remove information or alter the device. An examiner must not reboot, select a different slot, install an update, wait for a merge to finish, or make any other change merely to resolve documentary uncertainty without an approved preservation decision.

When reviewing a supplied record, retain its original bytes, identity and hash. Document its source, whether it was generated by an operating-system component, management service, manufacturer diagnostic or previously captured report. Capture timezone semantics and any timing interval; a report can combine asynchronously collected values. Label missing fields as absent or unknown, not false. Preserve reported status codes verbatim where their schema is known, and explain their documented interpretation separately.

If the update record identifies a release or installed version, verify whether that field refers to the currently running build, the offered target, downloaded content, the attempted update or a historical inventory. An offered release and installed state are different claims. A successful installation operation is not alone an independent release-integrity verification, and a pending update does not show that the new software ever executed. Separate artifact-level digest or signature observations only when available and appropriately scoped.

## Fictional state reconciliation worksheet

The following authored rows are simplified training data, not native diagnostic output or a measured Android sequence. All attributes are fictional. Assume the trainer supplies confirmed record provenance for the same classroom device and explains that these rows were collected at separately identified instants.

| Record | Running slot | Preferred slot | New slot state | Merge status |
| --- | --- | --- | --- | --- |
| A | A | B | Bootable, not marked successful | Unknown |
| B | B | B | Bootable, marked successful | In progress |
| C | B | B | Bootable, marked successful | Complete |
| D | A | A | B marked unbootable | Not supplied |

In record A the running and preferred values differ. An investigator can report that A describes execution from A and preference for B, rather than saying B was already executing. The bootable attribute associated with B does not establish successful execution. In record B the simplified source reports a successful boot state of B and separately an unfinished merge. If independently established Virtual A/B applies, these values are consistent with the documented architectural distinction. Record C reports completed merge; an external reviewer would still ask which component generated that status and which update instance it covers.

Record D describes A as both running and preferred, while B has an unbootable indication. It is consistent with a possible fallback state in a traditional A/B model. The record alone does not explain why the indication was set, who caused it, whether the update was actually attempted, or when the preceding state changed. A row from a different device or unrelated update with matching slot names cannot establish a transition. A and D also cannot supply merge conclusions if the update type or merge record was not established.

A suggested exercise is to delete the preferred-slot value from record A, then write a one-sentence finding. It should state the observed running slot and that preference was not supplied; it should not infer a preference from the running slot. Next, remove record B's device provenance. Its attributes remain readable fictional data, but the examiner can no longer safely use the row as proof of a transition for the other records.

## Review and reporting limits

Use separate findings for received slot-state evidence, received software-build identifiers, update-instance and timing information, and snapshot/merge coverage. Document how each record was generated, its version applicability, device or acquisition identity, what was disclosed, and unavailable fields. Explain contradictions rather than silently choosing the value that seems most convenient.

An apparently missing update record may reflect retention, management reporting delays, a different component, lack of diagnostic visibility or incomplete acquisition. A status indicator does not identify a person, intent or root cause. It also does not prove that the contents of a protected partition were acquired, that all applications are intact, or that no compromise occurred.

This is a primary-documentation reference with a fictional worksheet. No handset, Android emulator, bootloader tool, actual update, snapshot mechanism or native collection method was tested. For a real examination, qualified mobile examiners should determine what lawful capture is possible and how to balance preservation, volatility, platform restrictions and the risks of changing the device. Do not attempt to obtain a missing attribute by changing device boot or update state.
