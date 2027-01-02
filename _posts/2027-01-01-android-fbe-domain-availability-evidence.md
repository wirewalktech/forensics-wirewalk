---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0267
content_type: Research & Evidence Methods
format: Reproducible lab
title: 'Android file-based encryption evidence: distinguish storage domain, profile
  and availability receipts'
seo_title: 'Android FBE Evidence: CE, DE and Profile Scope'
description: Review Android Direct Boot and file-based encryption scope using separate
  synthetic receipts for storage domains, profiles, boot context and collection result.
slug: android-fbe-domain-availability-evidence
permalink: /writing/android-fbe-domain-availability-evidence/
topics:
- Mobile evidence
- Encryption limitations
- Evidence quality
tools:
- Android Direct Boot
- AOSP
- Python
platforms:
- Android
artifact_types:
- Storage-domain receipt
- Profile scope
- Boot-context receipt
- Collection result
filesystems:
- ext4
- F2FS
methods:
- Scope reconciliation
- Evidence limitations
- Known-answer validation
level: Intermediate
use_cases:
- Forensic evidence review
- Defensive investigation methodology
- Examiner training
version_scope: Android 7.0 (API 24) onward file-based encryption and Direct Boot architecture;
  AOSP Android 10 launch requirement. CPython 3.12.16 synthetic receipts.
execution_status: Ten closed synthetic scope checks repeated twice with identical
  output. No Android device, credentials, acquisition, decryption or native Android
  implementation tested.
prerequisites:
- Android storage concepts
- Profile identities
- Disposable Python environment
related:
- android-auto-backup-evidence-coverage
- android-bugreport-diagnostic-coverage-evidence
- ios-local-backup-inventory-evidence-scope
content_sha256: 22b1f8b4513fa6126cf7e557dae0abd5df6c0ec0d3edf42987d23e6744f9a785
---

A mobile export can contain an empty application folder, a successfully listed system record, or a refusal to read a requested data domain. These are different outcomes. If an Android evidence report describes all three as “no relevant data found,” it loses information about the state and storage scope of the collection. File-based encryption makes that distinction especially important: Android can protect different sets of files under independently available keys, and user or profile state can determine access to them.

This guide uses Android's open-source [File-based encryption documentation](https://source.android.com/docs/security/features/encryption/file-based) and the [Direct Boot developer guide](https://developer.android.com/privacy-and-security/direct-boot), covering the Android 7.0/API 24 onward architecture and the documented requirement for devices launching with Android 10 or later to use file-based encryption. It explains only interpretation of existing authorized collection receipts. It does not describe collecting a locked device, acquiring keys, enabling access, changing a device's state or circumventing any protection. Actual device handling must be delegated to qualified, appropriately authorized examiners. The classroom exercise uses no device or private material.

## 1. Model two storage domains separately

AOSP distinguishes credential-encrypted (CE) storage from device-encrypted (DE) storage. CE is the default application storage domain and becomes available when the corresponding user has unlocked after boot. DE supports selected components that need to function before that point. A system or application may deliberately hold separate data in the two domains. Their contents are not interchangeable, and neither label says that the data is lawfully accessible to a given investigator.

Do not infer that DE content is unencrypted. The Android security description explains that both domains are subject to encryption and different availability conditions. A report listing DE records before the first unlock does not establish access to CE, nor does the presence of a working user interface prove availability of every protected user profile.

The developer documentation describes applications interacting with storage associated with each domain and explains the danger of moving private information into early-boot storage. A producer's design and release affect the domain in which its records exist. A report should identify the application version, storage-domain assignment evidence, and actual source path classification supplied by the examiner, rather than assuming from a generic application name. This is a scope question, not a recommendation to modify applications or their settings.

Record which domain was requested, which was returned, and the independently established state applicable to that user/profile and collection event. If a source receipt contains neither storage class nor profile-specific scope, it does not support a comprehensive user-data completeness finding.

## 2. Keep device state, profile and acquisition epoch visible

Direct Boot permits a useful operating state before the first user unlock following startup. After first unlock, the screen may later be locked again. Screen state alone therefore does not supply the full history or access context. The relevant evidence is the recorded boot and user/profile availability state, not a conclusion from a photograph of the screen or an operator's later recollection.

A collection receipt should relate to an established boot/session identifier, device identity, profile identity, Android build and tool version. Work profiles and other users are separately meaningful contexts in the Android encryption architecture. A valid receipt from one profile must not be treated as a substitute for another, even when both contain an application with an identical package name.

If two reports concern different boot contexts, a changed availability status need not mean the underlying data was deleted or created between them. Preserve original receipt times, collection boundaries and independent evidence of state. A later successful listing cannot establish the scope of a previous failed or unavailable listing. Attempting to change a device's state to recreate a historical collection receipt risks alteration and is not part of this review.

For an older or vendor-specific device, do not infer the encryption type merely from its Android major version or display text. The official developer guide distinguishes FBE from earlier full-disk encryption and describes device-policy status behavior that depends on an application's target API. Prefer documented device-specific records supplied under authorization. The source also includes development procedures that can erase data; they are not forensic preservation steps and should not be used on evidence devices.

## 3. Separate scope from outcome

Construct a per-domain result table. This example is a fictional review worksheet, not a device recording.

| Declared requested domain/context | Returned status | Defensible interpretation |
| --- | --- | --- |
| CE, known pre-unlock context for the relevant user | Not available | Domain was not assessable under this context |
| DE, same boot and user | Listed | Only the declared accessible scope was listed |
| CE, recorded available context | Permission refused | Access was denied, not an empty result |
| CE, recorded available context | Successful empty list | No members returned in the explicitly tested method and scope |
| CE, one profile | Listing from different profile | Scope mismatch; do not substitute |

A successful empty list establishes a stronger but still limited proposition than an unavailable or denied result. Even when the domain was declared available, other platform controls, permissions, collection errors, exclusions, storage architecture or tool limitations can affect what the method returns. The word “empty” must refer to the precise query/method and representation. This guide does not claim that any particular authorized product can establish complete coverage.

If the source is a backup, export, or application-generated summary, its own inclusion and exclusion policies also matter. A backup membership receipt is not equivalent to a storage-domain access result. Ask for evidence at both levels before explaining why a member is absent. Do not sum the sizes of two exports as though they were mutually exclusive without independently establishing coverage and duplicate handling.

## 4. Classroom scope receipt check

Use the [Python exercise](/assets/labs/android-fbe-scope-receipts/lab.py) after reviewing the [README](/assets/labs/android-fbe-scope-receipts/README.md) and checking [SHA-256 bundle membership](/assets/labs/android-fbe-scope-receipts/SHA256SUMS). Run `python3 lab.py` in a disposable local environment. The program constructs small fictional records entirely in memory. It never calls Android APIs, examines system paths, reads physical devices, requests credentials, changes storage, or communicates with a network.

Ten known-answer assertions passed twice in CPython 3.12.16 with identical [observed output](/assets/labs/android-fbe-scope-receipts/observations.txt). They distinguish correct scoped results from a wrong profile, wrong boot context, DE substituted for CE, unknown state, denied access, errors and bounded emptiness. One case declares CE before first unlock while recording an empty list; the oracle classifies that domain as unavailable in the declared state rather than permitting a negative content inference. These are expected policy/receipt categories, not tests of device behavior, permissions, real encryption or any Android acquisition tool.

Students can predict the classification of each fixture and explain what additional evidence would be needed to support a more comprehensive conclusion. In particular, explain why a valid DE list and a denied CE result cannot be merged into a single successful all-data listing.

## 5. Prepare a defensible scope statement

Retain the device/build identity, boot/session and relevant profile, method and collection version, provenance of storage-domain assignments and access-state fields, exact requested/returned scope, authorization and independent errors or exceptions. Distinguish observations supplied by the collection tool from interpretation based on Android's documentation. Provide original file or export receipts only through the established confidential process, not public forms. Sensitive mobile records and identifiers require controlled handling.

A bounded finding may state that the supplied export returned no entries in one specified, available domain under a defined procedure, while another requested domain was unavailable. It does not establish historical absence, prior deletion, individual attribution, or access to every encrypted byte. When the applicable profile or device state is unknown, leave the conclusion unresolved.

The related [Android auto-backup coverage](/writing/android-auto-backup-evidence-coverage/), [Android diagnostic coverage](/writing/android-bugreport-diagnostic-coverage-evidence/), and [iOS local backup inventory](/writing/ios-local-backup-inventory-evidence-scope/) guides address different layers and should be read as complementary methods, not substitutes for proving state and authorized collection scope.
