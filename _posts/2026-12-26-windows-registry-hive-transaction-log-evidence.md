---
title: "Windows registry evidence: preserve hive files and transaction logs together"
seo_title: "Windows Registry Forensics: Hive and Transaction Log Evidence"
description: "Distinguish native registry hives and LOG1/LOG2 recovery files from logical registry exports; document snapshot membership, WOW64 views, timestamps and replay provenance."
slug: windows-registry-hive-transaction-log-evidence
date: '2026-12-26T10:42:00-05:00'
revised: '2026-12-26'
last_modified_at: '2026-12-26T10:42:00-05:00'
issued: '2026-12-26'
version: '1.0'
doc_id: WW-F-A-0018
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-registry-hive-transaction-log-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Evidence preservation, Windows registry, Evidence quality, Filesystems]
tools: [reg.exe, Python, SHA-256]
platforms: [Windows, Windows Server, Cross-platform]
artifact_types: [Registry hives, Registry transaction logs, Logical registry exports, Evidence manifests]
filesystems: []
methods: [Coverage assessment, Working-copy verification, Metadata inventory, Known-answer comparison]
level: Intermediate
use_cases: [Endpoint preservation, Configuration review, Independent review]
prerequisites:
- Basic Windows registry key and value concepts
- Written authority and a scope-defined evidence package or a disposable training environment
- Python 3.12 for the optional in-memory fixture exercise
version_scope: "Windows 11 and Windows Server 2022/2025 reg.exe documented command scope; x64 WOW64 views; Microsoft Win32 and VSS references reviewed December 26, 2026; historical third-party format documentation identified separately. CPython 3.12.16 on Linux x86_64 for the package-membership exercise."
execution_status: "Windows procedure documentation-reviewed only; no Windows instance, actual hive, registry parser or snapshot accessed. Two local runs of an independent synthetic in-memory Python fixture returned identical results across seven known-answer membership tests."
related:
- build-an-evidence-preservation-record
- preserve-windows-event-logs
- normalize-timestamps-without-inventing-a-timeline
- sqlite-wal-evidence-scope
content_sha256: 2ecd4ec94ed45c9264fc611d247028196e5baeee7153eee3f54f8c2999c87a3a
---

A registry report can show that a configuration value was present, but what was the source: a current query, a logical export, bytes from an earlier volume snapshot, or a hive reconstructed with recovery data? All four may provide useful information. They are not interchangeable evidence.

For configuration auditing, a scoped export may answer the question. For examination of stored registry state at a historical point, the acquisition method, file generation and accompanying recovery files can determine whether the resulting interpretation is defensible. This reference explains how to distinguish and preserve those evidence objects, using only pre-authorized data or a disposable synthetic lab. The small Python exercise checks the package inventory, not Windows registry internals.

**Validation status:** Microsoft documents the referenced commands for Windows 11 and Windows Server 2022 and 2025 (among other releases). Their syntax and the Win32/VSS documentation were reviewed on December 26, 2026. No Windows commands or hive parsing were executed in this publication run. The separate fixture was run twice on Linux with CPython 3.12.16; its actual results appear below.

## 1. First distinguish the evidence objects

A hive is a structured part of the registry represented by keys and associated values. Microsoft's [Registry Hives reference](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives) describes persistent supporting files, including machine and user-related data. It is a conceptual reference that also contains descriptions of earlier releases, not a current-build physical file inventory. For a particular source, obtain and record the inventory actually present.

| Evidence object | What it can represent | What it does not establish alone |
|---|---|---|
| Native hive file from a defined acquisition | Stored registry structure and data at that source boundary | Completeness of live memory state, all user hives, historical states or structural consistency after interruption |
| Matching hive transaction-log files | Recovery material associated with a particular stored hive | An exhaustive, durable audit trail of every change or the identity of a human actor |
| Saved registry subtree (binary file) | Selected logical keys and values written by a save operation | A bitwise copy of the original backing files or all of their recovery data |
| Text registry export (.reg) or query output | Selected logical values and their display representation around observation time | Complete native structure, original file metadata, full history or all key timestamps and security metadata |
| Parser-generated report or reconstructed hive | The result of a specified interpretation or recovery operation | Authenticity or completeness of the original data without source and transformation records |

Microsoft's [reg save command](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-save) saves a named registry scope to a new file; [reg export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-export) writes the selected data to a .reg file. The corresponding Win32 [RegSaveKeyExW API](https://learn.microsoft.com/en-us/windows/win32/api/winreg/nf-winreg-regsavekeyexw) documents that it excludes volatile keys. It recommends VSS for system-state backup applications. These are good reasons not to label a successful registry save as a full disk, memory or native hive acquisition.

Keep the original source description for every supplied item. A file named `backup.hiv` says little about the acquisition method until the associated record explains how it was produced.

## 2. Why recovery files deserve their own inventory

Registry storage supports recovery from interrupted writes. In addition to a primary file, a hive can have companion transaction logs with names ending in `.LOG`, `.LOG1` and `.LOG2`. Microsoft identifies the purpose of the .log files in its hive reference. Maxim Suhanov's [registry format research](https://github.com/msuhanov/regf/blob/88e878de51bae393143b0ac8daae6c2dfc256bf7/Windows%20registry%20file%20format%20specification.md), last master commit examined through GitHub public metadata dated October 27, 2018 (`88e878de51bae393143b0ac8daae6c2dfc256bf7`), documents both older and newer log structures and historical examples with multiple companions. The research is not a Microsoft specification or proof of compatibility with every current Windows build.

A primary file that a parser opens without error is not necessarily the complete recoverable state. Depending on the stored structure, its transaction logs and the selected parser behavior, examination without recovery can differ from examination after recovery. Conversely, possession of a file named .LOG2 does not establish that it belongs to the primary file, has usable records, or provides an earlier complete state.

Some transactional registry operations use other log formats that are distinct from these hive recovery logs. Do not treat every file with a registry-related name as a replacement or interchangeable recovery source. The Suhanov specification explicitly distinguishes the ordinary hive transaction logs and transactional registry subsystem. This article does not provide a deleted-data or transactional-log extraction procedure.

For a supplied, appropriately acquired package, preserve each companion actually present as a separate object. Record its original source path, snapshot or acquisition identifier, size, hash, and relationship to the primary. Where a companion was outside scope, absent in the recorded source listing, not acquired, or not available, report those as distinct conditions. Do not use a universal expectation that every hive must have exactly two logs or that a missing log always indicates tampering.

Do not combine files from different snapshots simply because their basenames appear to match. If the package's provenance is incomplete, do not describe a reconstructed state as known to represent a particular time.

## 3. Check acquisition coverage before interpreting absence

A provider may deliver a system-state backup, volume snapshot, full image, file-level package or narrow logical export. For each, document the following before examining values.

| Inventory field | Why the reviewer needs it |
|---|---|
| Authorization and scope | Named system, profiles, volume, applications and purpose; exclusions and inaccessible objects |
| Source identity | Acquisition identifier, source volume or image, snapshot or restore-point identifier and timestamp, clock context |
| Object identity | Native path and file name, primary or companion classification, stable item identifier |
| File properties | Byte count and SHA-256 at acquisition or receipt; original file metadata if retained |
| Acquisition method | Tool version, mode, filters, observed errors, consistency guarantees or unknowns |
| User scope | Named authorized profile references, relevant hives included, and whether coverage was separately established |
| Exclusions | Files confirmed absent, not collected, not applicable, unreadable or unknown; never equate them |

A subtle example is a backup produced with the VSS Registry Writer. Microsoft's [registry backup and restore documentation](https://learn.microsoft.com/en-us/windows/win32/vss/registry-backup-and-restore-operations-under-vss) explains that its current general writer scope enumerates the system hives rather than user hives; older Server 2003 behavior is discussed separately. A particular backup application's full backup may include profile files by another mechanism. A report listing a successful writer is therefore not proof that all authorized user-profile registry data is preserved. Ask the backup owner to substantiate actual backup membership and scope. Do not create a fresh snapshot or restore a production system for this reference exercise.

A snapshot is a specific source generation, not necessarily an observation of the current active registry. Keep separate manifests for older and newer snapshots, even when their files have identical hashes. Never redraw an unavailable source boundary from later machine state and present it as measured previously.

Where original evidence is already held, avoid entering, booting or modifying the source system to resolve gaps. Use an independently retained collection record or qualified examiner's approved follow-up plan. See the [preservation-record guide](/writing/build-an-evidence-preservation-record/) for acquisition, custody and derivative documentation.

## 4. Inspect working copies and record recovery as a transformation

For an authorized offline examination, plan the workflow as follows:

1. Retain the received package with its original filenames, path relationships and protected acquisition documentation. Compare hashes against the supplied trusted inventory; if there is no acquisition hash, create a receipt hash and describe its more limited scope.
2. Create verified examination copies in an isolated, appropriately secured workspace. Confirm expected items from the same source are together. Preserve missing-file observations as findings about the package, not immediate conclusions about the original device.
3. Review the tool's supported hive and log format, exact release and recovery defaults. If a tool does not support the supplied format or cannot explain the mode used, mark that interpretation unverified. A tool's ability to print keys is not a confirmation that recovery succeeded.
4. Where supported, compare an unreplayed view and a separately recovered working derivative. Do not mount untrusted hives into the normal workstation registry, or run registry restore/import against an examination machine. Work only with validated offline tooling in the isolated environment; preserve the original unchanged.
5. Maintain the primary and companion input hashes, exact tool configuration, all messages and warnings, any output-file hashes, and the specific view selected for each result. If log recovery changes the state exposed by the parser, identify the changed interpretation as a derivative. If logs are incompatible, missing or incomplete, record the condition rather than guessing their intended sequence.
6. Verify original input hashes again after work, and retain the data products and transformation record under the authorized retention rules. A recovered report from a working copy does not supersede the preserved bytes.

Automatic recovery is a real distinction, not just a theoretical one. For example, the YARP project developer's [example code](https://github.com/msuhanov/yarp/blob/125729d78cc1a72cda47e8e5d8ead260ee46a46c/Example) discovers candidate log files and performs recovery when needed. Its [yarp-print implementation](https://github.com/msuhanov/yarp/blob/125729d78cc1a72cda47e8e5d8ead260ee46a46c/yarp-print) provides a mode to suppress discovery and recovery. GitHub's public repository metadata identified master commit `125729d78cc1a72cda47e8e5d8ead260ee46a46c` (April 15, 2022) at review. These upstream references illustrate a tool-dependent behavior; neither that code nor its contemporary Windows compatibility was tested here. Do not infer that any installed version has the same defaults without its own documentation and validation.

The conceptual comparison resembles the separate [SQLite WAL evidence guide](/writing/sqlite-wal-evidence-scope/): storing only the primary file may omit evidence material that belongs to a given generation. The formats, recovery rules and completeness conditions differ. Do not apply SQLite recovery techniques to a registry file.

## 5. Interpret a logical view cautiously

On x64 Windows, the WOW64 registry redirector can expose different logical views to 32-bit and 64-bit applications. Some portions are shared. Microsoft's [Registry Redirector documentation](https://learn.microsoft.com/en-us/windows/win32/winprog64/registry-redirector) describes this mapping. Record the executable architecture and the selected view, rather than interpreting different outputs from two tools as necessarily a change to the machine.

In a disposable x64 Windows training VM with a benign, pre-created key named `HKLM\Software\TrainingSettings` containing fabricated non-sensitive values, a reviewer can plan two bounded queries:

```text
reg query "HKLM\Software\TrainingSettings" /reg:32
reg query "HKLM\Software\TrainingSettings" /reg:64
```

These are documentation-reviewed commands only, not executed output. The [reg query reference](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-query) defines both registry-view options. Record the command, UTC observation time, OS build, architecture, output and return status separately. A failure requires reading the diagnostic; it is not evidence of absence without establishing access and scope. The two observations may differ because of the view, not the time. Identical output does not prove an exhaustive comparison. Do not create training keys on evidence systems or query unrelated keys.

Preserve the type as well as the text rendered by a tool. Microsoft's [registry value type documentation](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-value-types) distinguishes numbers, binary data, strings and strings with environment-variable references. An expansion carried out in the analyst's environment can be a misleading representation of a value from a different environment. Retain original bytes and type where available; record decoding and display transformations and any assumptions.

For timestamps, Microsoft's [RegQueryInfoKeyW documentation](https://learn.microsoft.com/en-us/windows/win32/api/winreg/nf-winreg-regqueryinfokeyw) associates the returned last-write time with the key or modification of one of its value entries. That does not identify which individual value changed, its former content, the process responsible, or the person using the system. Keep that key-level observation distinct from the containing file's filesystem timestamps and the collection time. See the [timestamp normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/) for preserving raw time fields and reporting uncertainty.

## 6. Reproducible package-membership exercise

The [downloadable Python exercise](/assets/labs/registry-package-scope/check-package.py) models a primary and two companion files as three literal strings held in memory. These are not genuine hives, logs or samples of any Windows data. The test removes a companion, changes bytes, substitutes a different declared acquisition label with the same bytes, inserts an extra or duplicated item, and substitutes a text export for the expected primary.

Download the script into an otherwise empty scratch folder and inspect it. It requires Python 3.12 and its standard library, accepts no user evidence or file-path arguments, makes no external requests, and does not persist any generated data.

```sh
python3 check-package.py
```

This is the actual stdout from the local reruns, excluding the three lines listing fixture byte sizes and digest values. The [complete transcript](/assets/labs/registry-package-scope/observed-run.txt) provides those lines as well.

```text
Runtime: CPython 3.12.16; Linux x86_64
Synthetic inventory (not Windows hive data):
intact package: matches fixture inventory
omitted companion: missing:TrainingSettings.LOG2
changed same-length bytes: bytes:TrainingSettings.LOG1
identical bytes, different declared source: source-label:TrainingSettings.LOG2
unexpected companion: unexpected:TrainingSettings.LOG
duplicate inventory entry: duplicate:TrainingSettings.LOG1
logical export substituted: missing:TrainingSettings, unexpected:TrainingSettings.reg
Verified: 7 known-answer cases; 1 match; 6 mismatches
No Windows hive parsing, recovery, source acquisition or authentication was tested.
```

The particularly useful case is the different declared source despite identical bytes. Its byte length and SHA-256 can match the fixture reference while the recorded acquisition identifier does not. Hash matching is necessary for many copy checks; it is not an independent attestation of history, time or ownership.

The program uses a known synthetic inventory established from fixed training data before evaluating cases. In actual preservation the inventory needs independent provenance and access protection. The script checks exact fixture names, hashes, byte lengths and declared source labels only. It cannot authenticate those labels, establish source completeness, parse native data, determine compatibility, or decide whether a recovery operation should succeed. It is not an acquisition utility, evidence validator or production configuration audit. The seven cases are counts of test conditions, not performance or reliability statistics.

## 7. Report findings within the observed scope

A helpful report separates observations of a file from assertions about a running system. The following wording is illustrative, not a finding from a real examination:

| If the package or observation establishes… | A carefully bounded conclusion |
|---|---|
| A named value appears in a logical query | The value was returned from the recorded view, key, command and observation interval. |
| A particular key is present in the unreplayed view | The stated parser exposed the key from the preserved primary file without log recovery, under its documented settings. |
| A value appears only after a validated recovery | The recovery derivative exposed that value using the listed primary and companion inputs; preserve the other view and recovery report. |
| A companion does not appear in a delivery manifest | The delivered inventory did not include the companion. Its existence at the original source remains unestablished unless independently documented. |
| Two logical views differ | Establish view, architecture, authorization and time context before attributing the difference to a configuration change. |

A registry configuration or timestamp, by itself, should not be treated as proof that software executed, that a user intended a change or that a particular individual was behind an activity. Compare an authorized, time-scoped event-log record, application documentation or other independently relevant evidence. See the [Windows event-log preservation guide](/writing/preserve-windows-event-logs/) for that separate coverage question.

This is professional educational material, not legal advice, a collection authorization or a guarantee that any evidence can be recovered. For an actual incident, litigation hold or disputed configuration, use authorized preservation processes, appropriate management and legal counsel, and a qualified examiner when needed. [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) (September 2006) gives general forensic process guidance, not a current Windows-specific file-format reference.

## References and source scope

Reviewed December 26, 2026:

- Microsoft Learn, [Registry Hives](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives); conceptual description and historic supporting-file examples.
- Microsoft Learn, [reg save](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-save), [reg export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-export), and [reg query](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/reg-query); explicit Windows 11 and Server 2022/2025 applicability.
- Microsoft Learn, [RegSaveKeyExW](https://learn.microsoft.com/en-us/windows/win32/api/winreg/nf-winreg-regsavekeyexw) and [Registry Backup and Restore Operations Under VSS](https://learn.microsoft.com/en-us/windows/win32/vss/registry-backup-and-restore-operations-under-vss); volatile-key and writer-scope limits.
- Microsoft Learn, [Registry Redirector](https://learn.microsoft.com/en-us/windows/win32/winprog64/registry-redirector), [Registry value types](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-value-types), and [RegQueryInfoKeyW](https://learn.microsoft.com/en-us/windows/win32/api/winreg/nf-winreg-regqueryinfokeyw); logical view, typing and key last-write semantics.
- Maxim Suhanov, [Windows registry file format specification](https://github.com/msuhanov/regf/blob/88e878de51bae393143b0ac8daae6c2dfc256bf7/Windows%20registry%20file%20format%20specification.md); historical third-party format research, master metadata commit `88e878de51bae393143b0ac8daae6c2dfc256bf7`. [YARP](https://github.com/msuhanov/yarp/blob/125729d78cc1a72cda47e8e5d8ead260ee46a46c/ReadMe), upstream documentation and code, master metadata commit `125729d78cc1a72cda47e8e5d8ead260ee46a46c`; cited only to illustrate how a parser may handle recovery.
- NIST, [SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final), September 2006; forensic methodology context.
