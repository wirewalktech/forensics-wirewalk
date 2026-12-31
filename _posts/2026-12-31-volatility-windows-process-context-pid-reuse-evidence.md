---
title: 'Volatility 3 Windows process context: reconcile list, scan and parent relationships'
seo_title: Volatility 3 Process Context, PID Reuse and Parent Evidence
description: Qualify already-generated Volatility process-list, pool-scan and tree records using
  stable image identity, process lifetime, offset scope and corroboration.
slug: volatility-windows-process-context-pid-reuse-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0078
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/volatility-windows-process-context-pid-reuse-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Memory evidence
- Windows execution evidence
- Evidence quality
- Tool validation
tools:
- Volatility 3
platforms:
- Windows
artifact_types:
- Memory image
- Process-list record
- Process-scan record
- Process-tree record
- Acquisition provenance
filesystems: []
methods:
- Process identity reconciliation
- Temporal consistency
- Cross-source review
- Coverage assessment
level: Advanced
use_cases:
- Memory analysis
- Examiner training
- Investigation reporting
version_scope: Volatility 3 stable 2.28.2 documentation/source for PsList, PsScan and PsTree, plus
  Microsoft Win32_Process and process termination documentation reviewed December 31, 2026. No plugin
  or binary was exercised.
execution_status: Documentation-reviewed interpretation and fictional process-row tabletop only.
  No memory acquisition, image, plugin, Windows host, process, extraction, or live monitoring was
  conducted.
prerequisites:
- Memory symbol validation foundations
- Windows process lifecycle and timestamp semantics
- Already-generated authorized synthetic or training records
related:
- volatility-3-memory-image-symbol-validation
- preserve-windows-event-logs
- windows-prefetch-execution-evidence-limits
- normalize-timestamps-without-inventing-a-timeline
- procmon-trace-filter-export-coverage
content_sha256: 56f304cfc6ec803300ea0d5fc51c99a0d70a6202d5d22bf2176ed7244dd4a37c
---

Process tables drawn from the same memory image may show different sets of records. A process tree can connect records by a numeric identifier even when their lifetimes do not overlap. A pool scan can recover a candidate that is no longer an active process. A qualified interpretation must preserve observation source, object identity and temporal context before forming a historical explanation.

This article is a review method for already-generated, authorized Volatility 3 training outputs. It assumes the foundational image and symbol checks have been documented and does not provide instructions to acquire memory, examine secrets, dump processes, or conduct surveillance on a live system.

## 1. Understand what each representation means

The following distinctions refer to the stable Volatility 3 version 2.28.2 source documentation reviewed on December 31, 2026:

- [PsList source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/pslist.html) obtains Windows process objects by traversing the kernel's active-process list. Its filtering behavior and optional rendering choices affect which records appear.
- [PsScan source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/psscan.html) identifies process candidates through pool scanning; it uses a different discovery mechanism. This is not a continuous activity history.
- [PsTree source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/pstree.html) builds a display hierarchy based on recorded parent process identifiers, drawing its process records from PsList. It is not a separate acquisition of process-creation events.

A difference between first and second representations is a review signal, not a finding of malicious activity. A list-only record, scan-only record, or inconsistent field needs consideration of the underlying object, image coverage, parser behavior, task options and capture consistency. A tree's agreement with its originating list is not independent corroboration.

Check the supplied version against the matching documentation. These cited source pages describe a particular stable version and are not assurances of identical behavior in all releases. Also preserve actual renderer selection, included filters, plugin identities, symbol/layer details and image digest. A screenshot of one view is weaker coverage evidence than a complete, attributed result record with its execution and selection history.

## 2. Establish object identity before joining rows

Numeric process identifiers are not permanent. Microsoft's [Win32_Process class documentation](https://learn.microsoft.com/en-us/windows/desktop/cimwin32prov/win32-process) explains both PID reuse and the resulting ambiguity in parent relationships. A later process can receive an identifier that previously represented a different process. Treat PID as one observation within a known process lifetime on a known system. A recorded parent association also does not independently establish the identity of the initiating caller or user.

Review object locations only after confirming the address representation used by each supplied result. Virtual and physical offsets are not interchangeable; a displayed value from one layer may not directly match a value from another. Use comparable addresses only when their mapping and address-space context are documented. Avoid joining solely on process name or executable basename. Even matching name, PID and time may be insufficient when the timestamps are unreadable, were normalized differently, or have low precision.

A durable review record may include image identifier, record source, object address and address-space type, PID, recorded parent PID, raw creation and exit values, normalized times and status of each field. Keep duplicate candidate rows if their identities cannot be established. Recording an unresolved difference is preferable to making an artificial one-to-one relationship.

## 3. Test parent relationship chronology

The recorded parent PID can refer to a process that has terminated before image acquisition. Microsoft's [process termination guidance](https://learn.microsoft.com/en-us/windows/win32/procthread/terminating-a-process) also notes that process objects can outlive termination while relevant handles remain. The lifetime of an object representation is not the same as continual execution of its program.

When assessing a proposed parent link, consider the child's recorded creation time and the candidate parent's recorded creation and exit times. If the parent candidate clearly started after the child, that candidate cannot be the earlier creator on the times as understood. If the candidate clearly exited before the child began, it is also inconsistent with the proposed chronology. Equality at coarse or uncertain timestamp resolution needs careful qualification rather than a categorical conclusion.

A candidate whose lifetime includes the child's creation time is temporally compatible, not proven. A complete causal explanation would require appropriately independent, same-system creation evidence with qualified time and identity. A missing parent in the supplied table can be consistent with normal termination, capture limitations, filters or other unestablished circumstances. Do not label it as evasion or tampering without independent evidence.

## 4. A fictional process-lifetime exercise

All names, identities and times below are invented teaching observations. No Volatility command or memory image produced this table. For this exercise only, assume all timestamps use a common exact UTC timebase, the image identifies one system, and the symbolic object identifiers are already normalized to a common representation.

| Object label | PID | Parent PID | Created | Exited | Report membership |
|---|---:|---:|---|---|---|
| A | 110 | 30 | 09:00 | 09:35 | Scan |
| B | 510 | 110 | 09:20 | Unknown | List and scan |
| C | 110 | 30 | 10:05 | Unknown | List and scan |
| D | 610 | 510 | 09:25 | Unknown | List |
| E | 820 | 30 | Unknown | 09:50 | Scan |
| F | 910 | 820 | 10:00 | Unknown | List |

The intended comparison does not assume that any missing exit time means still running. B can be temporally compatible with historical object A: it was created during A's documented lifetime. It is inconsistent with C as the creator if the time values are correct. D's parent could be B, but B's incomplete exit information and missing independent creation evidence restrict the conclusion to a candidate relationship rather than a confirmed parent. E's documented exit predates F's creation in this exercise, so the proposed link to E is inconsistent if those timestamps are correct. Another object with PID 820 may have existed; the supplied table cannot settle that.

A naive join from B to the listed process with the same parent PID would connect B to C, thereby creating a chronology contradiction. A simple review rule based on process lifetime catches it. A join from F to E would similarly be unsound. Neither result establishes malicious process activity.

Now remove A's exit time or replace C's creation time with an unknown value. The resulting decisions must become weaker because important chronology constraints are lost. The correct handling is not to invent approximate times. Record which relationship is no longer assessable and why.

## 5. Independent review and report language

Retain image-level provenance and the exact input representations. Identify every relevant row by its original locator and plugin-specific record identity. Preserve unresolved list/scan disagreements and review appropriate independent Windows process-creation records or ecosystem telemetry only if they have been lawfully supplied. Qualify their own logging coverage and time bases. A process name alone does not identify an executable hash, and a process association does not establish action by a person.

A useful conclusion for the exercise is: “Object B's recorded parent PID is temporally compatible with object A; object C begins after B. The supplied process outputs do not independently establish the creator.” This states how the records were compared, does not overstate scan-only records as active processes, and preserves uncertainty for later review.

Do not use this workflow as a substitute for image acquisition validation or an assumption that plugin output is correct merely because symbols resolved. No memory image was processed here; the paper exercise trains reviewers to distinguish derived hierarchy, discovery result and established process identity.
