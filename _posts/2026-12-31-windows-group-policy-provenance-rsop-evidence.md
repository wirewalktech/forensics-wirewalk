---
title: 'Windows Group Policy evidence: separate GPO intent, replicated versions, RSoP and endpoint state'
seo_title: 'Group Policy Forensics: GPO Provenance and RSoP Evidence'
description: Review Group Policy object versions, source replicas, modeling versus result reports, processing ActivityIDs
  and independently observed client state without changing policy.
slug: windows-group-policy-provenance-rsop-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0093
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-group-policy-provenance-rsop-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Windows Server
- Identity and directory evidence
- Endpoint evidence
- Evidence quality
tools:
- Group Policy Management
- gpresult
- Evidence worksheet
platforms:
- Windows
- Windows Server
artifact_types:
- Group Policy Object
- GPO version
- RSoP report
- Group Policy operational event
filesystems: []
methods:
- Configuration provenance
- Version reconciliation
- Effective-state verification
level: Intermediate
use_cases:
- Defensive configuration review
- Incident response
- Change evidence
version_scope: MS-GPOL server abstract model, glossary and version cache; Microsoft gpresult documentation for Windows 10/11
  and Server 2016–2025; Group Policy Modeling and Results documentation. Exact OS and policy-extension semantics must be verified
  for supplied evidence.
execution_status: Microsoft documentation reviewed and invented tabletop reasoned; no Active Directory, domain controller,
  client computer, GPO, real RSoP report, tool or command was accessed or exercised.
prerequisites:
- Active Directory and policy concepts
- Windows evidence foundations
- Understanding of source identity and observation time
related:
- active-directory-replication-metadata-evidence
- preserve-windows-event-logs
- windows-registry-hive-transaction-log-evidence
- build-an-evidence-preservation-record
content_sha256: cf37176eb54d48b1fe4130cc03a263250f9d6a31234fdfa2e6d2f143e38368ca
---

A central policy definition that instructs managed workstations to behave a certain way is not the same as a record that a particular client processed that definition. A successful processing event is yet another representation, and may not establish that the relevant setting had the intended effect at a later observation time.

This reference provides a way to reconcile an already supplied, authorized evidence package without refreshing policy or modifying an endpoint. It also explains why evidence of a policy version cannot simply replace evidence of effective state. The tabletop uses a harmless fictional preference for display formatting.

## 1. Preserve policy identity and both stores

Microsoft's [Group Policy Core Protocol server abstract data model](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/34f68012-77c5-4487-837f-84a23829273b) describes two conceptual server stores: the directory and the domain-based distributed filesystem. A Group Policy Object (GPO) has logical and filesystem components identified by the same GPO GUID. Both can contain distinct portions relating to users and computers.

For an authorized inventory or backup already supplied for analysis, preserve the GPO GUID, stable domain identity, component source and acquisition time. Identify the directory replica associated with the container observations and the actual filesystem replica represented by the file-copy record. A display name can change, and a domain-based namespace can hide which server fulfilled a request. Do not assume both component observations came from the same replica or time.

The [MS-GPOL glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/2f362c13-9a2d-469b-8c4b-7b4045258995) separately defines directory-side and filesystem-side versions. It also describes the user and computer portions of a version as different 16-bit fields. The [version update protocol](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/70fd86b1-926a-4dcf-9ce7-6f9d2149c20d) describes updating the relevant parts when settings in that mode are modified.

Review the version pair, not just a single concatenated numeric value. Record raw values before decoding or normalizing them, and compare by policy mode. Version numbers are not content digests, nor are they a history of changes. Even equal values cannot by themselves establish byte equality of two supplied policy copies. If copies differ in acquisition time or replica, reconcile those facts before attributing a mismatch to a particular cause.

## 2. Separate modeled results from reported policy processing

Microsoft's [Group Policy Modeling and Results guide](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) distinguishes a simulated policy result and a report drawn from destination-client RSoP, or Resultant Set of Policy, data. The simulation includes configured assumptions; Microsoft also notes that it does not evaluate local GPOs. Identify the report type before extracting a finding.

A model-generated report is suitable for planning and checking what its particular inputs predict. It is not direct endpoint evidence. A results report can establish reported applied policy at the relevant client/user scope, subject to its data freshness and report limits. A central configuration observation obtained later cannot substitute for the policy processed earlier.

The protocol's [client version cache description](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/bc953fef-0ca0-495f-8097-20772b3f6a6e) is particularly useful when interpreting repeated versions. It describes the client remembering both versions and potentially optimizing later extension processing if the observed versions have not changed. The cache therefore represents part of policy-processing state. It does not independently certify the configured behavior of every component at examination time.

For a provided result report, record whether the scope is computer policy, user policy or both; target identity; report creation time; data or processing time when actually supplied; and report generation mechanism. Microsoft's [gpresult reference](https://learn.microsoft.com/windows-server/administration/windows-commands/gpresult) documents the scope options and HTML/XML forms. If a report has been converted from HTML into plain text, preserve both and note fields omitted by the conversion.

## 3. Reconcile process-level records by activity, not an arbitrary time span

Microsoft's [Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance) describes correlating the process-instance ActivityID in event records and examining the processing phases. A refresh receives a new ActivityID. Events close in time do not necessarily belong to the same process instance.

When operating on a preserved event export, use read-only review of a verified working copy and the retained correlation identity. Capture the event provider, record identifiers, timestamps, matching activity, start and end observations, reported errors and any missing stages. Do not replace an unknown end status with the last operation in a different activity. Where event messages are missing rendered text, retain the raw structured record rather than selecting a convenient interpretation.

The vendor document is troubleshooting-oriented and includes operations that may alter policy or logging. **Do not perform those actions for evidence preservation.** An administrative refresh, enhanced diagnostic logging or remediation changes the system's observation state. Review the events and reports that were already acquired under authority; a new collection, if necessary, must be separately authorized and timed.

## 4. Build a four-layer evidence record

| Layer | Essential supplied evidence | Reason to retain separately |
|---|---|---|
| Administrative intent | GPO GUID, directory metadata, authorized file inventory, version pair, timestamp, scope | Describes configured policy, not necessarily the client outcome |
| Applicability | Scope, links, user/computer mode and report assumptions or results | A policy in inventory is not necessarily applicable to a given client |
| Processing | RSoP report, processing activity, observed diagnostics and clock context | Reports processing for a particular observed event or scope |
| Endpoint state | Independently retained relevant setting and its observation time | Demonstrates what that measurement observed, not necessarily its cause |

A policy source in a report may be a winning GPO for a particular setting. Verify that the result refers to the intended mode, target and setting, rather than assuming a GPO applies universally. A computer result cannot be casually substituted for a user result. The same machine may have multiple user contexts.

For independent state verification in a real matter, use the platform and setting-specific documentation to identify a legitimate existing observation. Not every setting maps exclusively to a single Registry value, and effective runtime state may be different from persisted configuration. No generic GPO report proves that every control is enforced.

## 5. Instructor tabletop: three policy observations

The table is entirely fictional. Version components are pre-decoded as user/computer pairs. Training preference "date style" has no real policy schema in the exercise.

| Record | Source context | Versions | Observation |
|---|---|---|---|
| A | GPO P, directory replica R1 at 12:00 | 7/12 | Administrator definition specifies style A |
| B | GPO P, filesystem replica R2 at 12:02 | 7/11 | Retained copy describes style B for computer mode |
| C | Endpoint E, computer RSoP at 11:50 | Not recorded | Reported winning policy P; style B |
| D | Endpoint E, activity K at 11:45 | Not recorded | Start and end present; mode computer |
| E | Endpoint E, independent preference observation at 12:05 | Not applicable | Style B |

A and B have different computer-side version observations but equal user-side observations. The times and replica identities differ; this is a reconciliation issue rather than proof of deliberate modification, unauthorized activity or replication failure. A does not establish that E had processed style A by 12:05.

C, D and E can be compatible with earlier computer processing and an observed preference, but the supplied RSoP does not record the versions and the activity lacks a supplied setting-level link to that particular report. Do not claim a fully proven causal chain. Retain the evidence required to investigate the missing link and explain why additional collection, if authorized, might not reconstruct past observations.

## 6. Preserve the distinction in the final report

For each finding, specify the policy identity, client target and mode, report type, effective observation or process time, component source/version pair, corroboration and missing evidence. Keep model assumptions, actual report values and independently observed endpoint state in distinct fields.

A concise defensible conclusion might be: "The supplied central policy and filesystem observations do not agree for computer-mode version. The retained destination report predates those observations. Evidence of a later client processing instance is unavailable in the supplied package." Avoid claims about a human author or intent from configuration data alone.

Read the [AD replication metadata reference](/writing/active-directory-replication-metadata-evidence/) for origin versus local replica stamps and the [Windows Registry evidence guide](/writing/windows-registry-hive-transaction-log-evidence/) when a relevant setting's independently preserved representation involves registry material. The [event-log guide](/writing/preserve-windows-event-logs/) provides a separate preservation methodology. This article is educational, not an authorization to inspect or change policy.

**Primary references checked December 31, 2026:** Microsoft [MS-GPOL model](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/34f68012-77c5-4487-837f-84a23829273b), [glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/2f362c13-9a2d-469b-8c4b-7b4045258995), [version update](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/70fd86b1-926a-4dcf-9ce7-6f9d2149c20d), [client version cache](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/bc953fef-0ca0-495f-8097-20772b3f6a6e), [Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results), [gpresult](https://learn.microsoft.com/windows-server/administration/windows-commands/gpresult), and [troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).
