---
title: 'Android package-install evidence: separate session staging, commit callbacks
  and applied state'
seo_title: 'Android PackageInstaller Forensics: Session State and Commit Receipts'
description: Review authorized Android PackageInstaller session records, multi-package
  parent scope, preapproval callbacks and installed-package corroboration without
  mistaking staging for installation.
slug: android-package-install-session-lifecycle-evidence
permalink: /writing/android-package-install-session-lifecycle-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Reproducible lab
topics:
- Mobile evidence
- Endpoint evidence
- Evidence quality
- Software supply chain
tools:
- Android PackageInstaller
- Python
platforms:
- Android
artifact_types:
- Install session
- Staged session state
- Commit callback
- Installed package receipt
filesystems: []
methods:
- Lifecycle reconciliation
- Version-aware record review
- Known-answer testing
level: Intermediate
use_cases:
- Authorized package inventory review
- Enterprise mobile incident readiness
- Examiner training
version_scope: Android public PackageInstaller.SessionInfo and Session API levels
  21–34 (per-method additions; current reference reviewed January 1, 2027); no native
  database or log schema asserted. Python 3.12.16.
execution_status: 12 closed fictional Python standard-library known-answer checks
  executed twice with identical output; not a native platform test, benchmark, or
  real evidence collection.
prerequisites:
- Basic Android package concept
- Evidence preservation fundamentals
- Basic Python
related:
- android-ab-update-slot-state-evidence
- android-bugreport-diagnostic-coverage-evidence
- android-auto-backup-evidence-coverage
- forensic-finding-reproduction-record
doc_id: WW-F-A-0233
content_sha256: 8cb7d75ffdf30535d10335e43376e4c82b1b4de01ee816a5220db1b03ddcb8b7
---

A retained mobile-management record shows an installation session marked committed. A technician claims that the application must already have been installed. A second record reports a successful callback, but came from a request for preapproval. These receipts have substantially different meanings. With a staged installation, a session may be committed and ready for a future reboot before its packages have been activated.

This guide interprets the API semantics of already preserved installation receipts. It provides no installation, sideloading, recovery, privilege-changing or device access instructions. Obtain the records through an authorized operator or documented export. Do not initiate an install, reboot the device, or inspect a protected storage location simply to resolve missing evidence.

## Establish the producer and version first

The public [PackageInstaller.SessionInfo reference](https://developer.android.com/reference/android/content/pm/PackageInstaller.SessionInfo) defines methods on a session descriptor. It is not a promise about a retained log, file path, database layout, administrative visibility, or historical retention. A vendor's reporting interface can transform or omit fields. Preserve the original export, source identifier, collection time, API level, reporter version, user/profile scope when lawful and relevant, and documented schema before making a field-level interpretation.

API availability differs by release: the session ID, progress, owner package and active indicator date to API level 21; creation time was added at API 30; package source at API 33; installer UID at API 34. Accordingly, a record from an earlier release may legitimately lack a later field. Do not silently fill missing values from a different session or a later device inventory.

| Field or context | Supported interpretation | Unsupported shortcut |
| --- | --- | --- |
| Session ID | Identifier within the relevant session/source scope | A globally persistent installation identity |
| Owner package | App identified by the API as session owner | The human who initiated or approved the operation |
| Creation time | Timestamp reported for session creation (API 30+) | Time the package was activated or first used |
| Progress | Reported fraction of work for this session | Installation success or authenticated package contents |
| Package source | Value provided in session parameters (API 33+) | Independently verified source or download history |
| Install reason | Reported installation reason (API 26+) | Person-level attribution or proof of user intent |

The API describes the overall progress as reflecting both installer staging and platform work. The active indicator concerns ongoing processing, including a session held open or platform work after commit. A closed but uncommitted session may become inactive. Neither a value of one for progress nor an active indicator is a receipt verifying package activation.

## Distinguish ordinary and staged lifecycle

API level 29 adds the committed indicator and staged-session methods. The [PackageInstaller.Session documentation](https://developer.android.com/reference/android/content/pm/PackageInstaller.Session) describes commit as an attempt whose final outcome arrives through a callback. A session becomes sealed when commit is called, but the operation can still require user intervention. Commit is a request boundary; successful completion is an outcome boundary.

Staged state adds further distinctions. The readiness indicator concerns a staged session prepared for a next reboot; application of that session indicates successful activation under the documented scope. A failed staged session is not an activated session. These readiness, applied, and failed methods are meaningful for staged sessions. API level 30's active-staged method refers to a committed staged session still awaiting verification or application; for multi-package sessions, the documented logic applies to the parent. Do not confuse ordinary active sessions and active staged sessions merely because both include the term active.

A multi-package session represents an atomic commit group. A parent session need not contain a target package name; its child references identify the group. Before drawing a package-specific conclusion, record the applicable parent and child relationships. An unresolved parent relation prevents assigning a whole-group completion to a selected child. The guide's teaching classifier assumes a single appropriately scoped row; it does not validate those graphs.

## Callback semantics and installed inventory

PackageInstaller.Session's commit API documents the receiver that reports changes and final outcomes. It also documents a preapproval request API introduced in API level 34. That separate operation can report success before the installation session is committed. The associated callback indicates preapproval context through the extra specified in its API. A generic success token is therefore not a sufficient completion claim.

A retained callback should include documented action/source scope, session ID, stage, status, receipt time, associated package/group where available, and any relevant pending or failure status. Record explicit evidence distinguishing a preapproval callback from a commit callback. Do not turn an unknown marker into false merely because the export does not display it. If the sender or reporting product lacks those distinctions, report only the literal recorded status.

An independent current package inventory may corroborate that the particular package/version is present in the relevant user/profile context at the inventory time. It does not establish which historical session installed it. A later uninstall or update can explain a mismatch with a prior successful completion report. Conversely, a current matching version may have been installed before the session under review. Establish the package version, signing identity where separately supplied and verified, scope and collection interval needed for the particular question.

## Scenario: two receipts do not answer one question

A fictional policy export identifies session 31 as committed, staged and ready but not applied. Another shows a success callback marked preapproval for session 32. No native package inventory is provided. Neither justifies a report that either version was activated at that time. Session 31 is reported ready; session 32 is reported preapproved. A third receipt for session 33 reports a final commit success; that is evidence of reported completion within its demonstrated scope, but not independent proof of who installed the application, what content it processed, or whether it still exists today.

Preserve all receipts, identify the platform/management version and completeness of the export, and seek an appropriately scoped inventory from an authorized operator only if required. Never conflate data that was not exported with a negative value.
## Reproduce a closed evidence-review exercise

The script classifies fictional staged-session state combinations and separately typed callback receipts. It assumes its callback rows have already been independently attributed to either the commit or preapproval operation; a false preapproval flag alone is not sufficient to establish commit origin in a real export. It deliberately marks contradictory or missing fields as unresolved; preapproval success is never elevated into commit completion. It is a review worksheet, not an Android emulator or lifecycle simulation.

Download the [instructions](/assets/labs/android-package-session-review/README.md), [script](/assets/labs/android-package-session-review/check.py), [recorded output](/assets/labs/android-package-session-review/results.txt), and [integrity manifest](/assets/labs/android-package-session-review/SHA256SUMS). Copy these four files into an empty disposable directory, verify them, and run locally with Python 3.12.16 or a compatible Python 3 release. The exercise uses only the standard library, accepts no external input, and changes nothing outside the explicitly created classroom directory.

```sh
sha256sum -c SHA256SUMS
python check.py
```

Actual recorded output, CPython 3.12.16:

```text
PASS non-staged
PASS staged ready
PASS staged applied
PASS staged failed
PASS uncommitted
PASS pending verification
PASS contradictory outcome
PASS missing outcome
PASS preapproval success
PASS callback scope missing
PASS commit success
PASS pending user action
12/12 passed
```

A test passes when the simplified expected claim or value equals the computed result for that fixture. All checks were repeated with identical output. Review the expected claims before execution: a successful run establishes only the documented behavior of this worksheet, not validation of a native platform, acquisition procedure, or production evidence parser. Clean up only your disposable classroom directory.

## Report bounded claims

A defensible report distinguishes three observed statements: a session receipt described installation intent or preparation; a callback described a particular operation and outcome; a separate package inventory described presence at another identified time. Document any relationship between those statements as an inference, with evidence supporting the identity and timing join. Without authoritative receipts, use unknown rather than inventing the missing lifecycle segment.

For adjacent Android evidence methods, see [A/B update state](/writing/android-ab-update-slot-state-evidence/) and [bugreport coverage](/writing/android-bugreport-diagnostic-coverage-evidence/). Use the [finding reproduction record](/writing/forensic-finding-reproduction-record/) to make the scope of each receipt independently reviewable.
