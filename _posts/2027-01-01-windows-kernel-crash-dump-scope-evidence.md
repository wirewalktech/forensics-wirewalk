---
title: 'Windows kernel crash dump evidence: distinguish dump type, retained memory
  and crash identity'
seo_title: 'Windows Crash Dump Evidence: Complete, Active, Kernel and Small Dumps'
description: Compare Windows kernel-mode dump classes, host and guest memory exclusions,
  crash identifiers and copy lineage with eight fictional evidence receipts.
slug: windows-kernel-crash-dump-scope-evidence
permalink: /writing/windows-kernel-crash-dump-scope-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0252
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Windows artifacts
- Memory evidence
- Incident response
- Evidence quality
tools:
- WinDbg
- Windows crash dump
- Python
- Evidence worksheet
platforms:
- Windows
- Windows Server
artifact_types:
- Kernel crash dump
- Dump type
- Crash identity
- Collection receipt
filesystems: []
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Intermediate
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: Microsoft Learn Windows driver debugger dump class references (including
  Active Memory Dump, Windows 10 and later), reviewed January 1, 2027; exact Windows
  build, dump settings and debugger version must be established.
execution_status: 8 closed synthetic known-answer checks, repeated byte-identically
  using CPython 3.12.16. No native vendor runtime, actual evidence, production environment
  or collector tested.
prerequisites:
- Evidence preservation fundamentals
- Basic source platform terminology
- Disposable Python environment
related:
- linux-kdump-vmcore-filtering-provenance-evidence
- volatility-3-memory-image-symbol-validation
- volatility-windows-process-context-pid-reuse-evidence
- forensic-finding-reproduction-record
content_sha256: e35e5a671ad5aede8c75d3958d996e0d1f1c22371384004cca1d279efa2195c7
---

A Windows crash dump may be an excellent answer to a narrowly defined kernel debugging question while remaining insufficient for an evidence question about a user process, a guest virtual machine or an earlier incident. The file is a captured representation produced under a specific dump policy. Its size, extension, successful debugger load or even the name MEMORY.DMP does not establish its coverage.

This guide is for reviewing already supplied, authorized dump files and their existing receipts. It does not describe initiating a crash, changing crash dump settings, collecting a live machine's memory or searching memory for secrets. Memory artifacts can contain confidential information; do not load them into external analysis services or examine unrelated material. Use qualified examiners, a controlled analysis environment and the least scope necessary.

## Separate five capture intentions

Microsoft distinguishes [five kernel-mode dump settings](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/varieties-of-kernel-mode-dump-files). These are capture policies, not assurances that a particular artifact is intact. The documentation provides an important distinction between policy and stored representation: automatic memory dump produces the kernel memory dump representation but changes how Windows may manage the paging file.

| Documented class | Primary scope | Qualification before an evidence finding |
| --- | --- | --- |
| Complete | Physical memory used by Windows | Firmware memory is not ordinarily included; do not assume every address or external device state is represented |
| Active | Memory selected for host debugging, including user and kernel allocations | Guest VM memory, the file cache and other page classes are filtered |
| Kernel | Kernel mode allocations including drivers and HAL | Ordinary user-mode application memory is omitted |
| Automatic | Kernel memory dump representation | Automatic setting concerns paging-file management, not expanded data coverage |
| Small | Restricted diagnostic material around the crash | It is not a comprehensive memory observation |

The [Complete Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/complete-memory-dump) documentation notes that firmware allocation is excluded by default and describes a driver callback, available from Windows 8, that may add driver-specific pages. That exception is not evidence that any particular driver used the callback or that firmware-owned memory was included. A receipt should identify whether the particular page class needed for the question is documented, retained and accessible in the supplied representation.

The [Active Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/active-memory-dump) reference explicitly distinguishes host-oriented debugging from child virtual machine memory, which the active class filters. It is available starting in Windows 10. An investigator assessing what was held in a guest at a particular time must not assume that an active host dump includes guest pages. A separate authorized guest artifact with its own capture identity would be necessary, if available.

The [Kernel Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/kernel-memory-dump) description distinguishes kernel and user allocations. The [Small Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/small-memory-dump) description identifies a selected diagnostic context, stack and lists of driver or module information. Documentation for different Windows generations discusses different small-dump sizes; do not hard-code a nominal byte count as a universal classifier.

## Establish incident identity before analyzing content

A path is not a crash identifier. Multiple events may use the same default dump location; Microsoft [Windows Server memory dump options](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/memory-dump-file-options) describes overwrite conditions for later kernel or complete dumps. A supplied file's filesystem timestamps may have been updated during transfer and its copied name can be arbitrary. Obtain existing crash recovery and archive records for the particular incident.

An intake worksheet should retain the following fields:

- Source machine or virtual platform identifier and approved question, as distinct from the local filename.
- Crash occurrence identifier, observed time, source of that time and clock uncertainty. Preserve times of dump creation, export, copying and examiner receipt as separate observations.
- Dump class established from the actual representation or a reliable source receipt, independently of later policy screenshots.
- Machine architecture, Windows operating-system release and exact available build evidence; debugger version, symbols and executable-image dependencies.
- Dump length and computed digest on authorized intake, comparison to original delivery digest when available, file truncation warnings and relevant collection failures.
- Original and any derived dump identifiers; the exact scope of the derived subset and an independent digest for each representation.

A small dump can be derived from a larger crash dump, as the overview documents. Therefore matching a crash timestamp across files is not enough to establish independent corroboration. Record derivation relationships and do not count them as independently acquired memory snapshots.

## Distinguish expected coverage from observed bytes

To qualify a particular proposed finding, write the question in terms of the required structure first. Is this a particular retained kernel call stack, a user application's buffer, guest pages or hardware state? Then check the source class and compatibility evidence. If the question requires a user allocation and a kernel dump is the only available artifact, a negative result is not evidence of absence. If a format is suitable but the specific page cannot be read, the result is still unresolved. If a parser loaded, had matching layout material and returned a particular structure in the retained range, report that bounded observation, not a complete system-memory claim.

A dump that includes a page class under its documented policy does not establish all needed addresses were preserved. Capture failure, filtering, transformation, incompatible symbols or a corrupted representation may invalidate a particular inference. Even a correctly observed sequence of zeros has a narrow scope: identify exactly which retained address region and conversion yielded that sequence. The fact that a debugger can suppress unavailable-page diagnostics is not a basis for treating missing data as zero.

A review should distinguish four dispositions: observed retained data; requested class documented as excluded; unsupported or unresolved format/identity; and a suitable class with missing location-level evidence. The last two must not turn into a negative conclusion under deadline pressure. Source configuration does not override a contradictory file or derivation receipt. Treat apparent conflicts as open questions, not opportunities to select whichever source is convenient.

## Classroom receipt exercise

Download the [closed worksheet](/assets/labs/windows-dump-scope/lab.py), [README](/assets/labs/windows-dump-scope/README.md), [recorded observations](/assets/labs/windows-dump-scope/observations.txt) and [SHA-256 manifest](/assets/labs/windows-dump-scope/SHA256SUMS). The fictional rows distinguish identity evidence, documented exclusion, and recorded location availability. They are not headers, dump bytes, symbol records or simulated WinDbg output.

In the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual local output from CPython 3.12.16, repeated with identical bytes:

```text
PASS active guest: policy-excludes
PASS automatic user: policy-excludes
PASS small selected stack: retained-observation-stipulated
PASS small unrelated: scope-not-established
PASS complete firmware: firmware-not-established
PASS complete missing page: location-unavailable
PASS wrong crash: identity-unresolved
PASS unknown type: class-unresolved
8 known-answer checks; fictional receipts only
```

These are 8 fixed known-answer comparisons. The program accepts no external inputs, contacts no system, and validates only explicitly stipulated states. A repeated result confirms the small model and the distributed bytes, not native implementation correctness or the completeness of any acquired artifact.

## Report acceptance and escalation conditions

Give another examiner the source and derived dump identifiers, version checks, the finding's exact memory region or structure, relevant inclusion policy, symbol provenance and raw observation location. Keep independent observations of crash time apart from estimates based on receiving the dump. In a report on a guest question, write that the host active dump does not provide the needed guest-memory scope, rather than reporting the guest was clear of a condition. If the available file is a derived small dump, qualify that dependence.

The classroom predicate does not decide what a real debugger decodes successfully. For a real supplied artifact obtain an additional verified page-level or structure-level receipt, preserve parser warnings, and use a qualified examiner to decide whether the available evidence addresses the assigned question. Never manufacture an additional crash to fill the evidence gap.

## Primary references

Reviewed January 1, 2027: Microsoft Learn [Varieties of Kernel-Mode Dump Files](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/varieties-of-kernel-mode-dump-files), [Complete Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/complete-memory-dump), [Active Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/active-memory-dump), [Kernel Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/kernel-memory-dump), [Small Memory Dump](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/small-memory-dump) and [Windows Server memory dump options](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/memory-dump-file-options). Check actual support and capture settings for the version under review.
