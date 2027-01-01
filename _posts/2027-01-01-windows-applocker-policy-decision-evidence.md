---
doc_id: WW-F-A-0152
slug: windows-applocker-policy-decision-evidence
title: 'Windows AppLocker evidence: distinguish audit warnings, enforcement and execution'
seo_title: 'Windows AppLocker Forensics: Policy and Event Evidence'
description: Interpret AppLocker policy and event IDs, distinguish audit-only warnings
  from enforced blocks, and test a safe Windows evidence classification fixture.
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Endpoint evidence
- Windows artifacts
- Evidence quality
- Incident response
tools:
- AppLocker
- Event Viewer
- Get-AppLockerPolicy
- Python
platforms:
- Windows 10
- Windows 11
- Windows Server
- Cross-platform
artifact_types:
- AppLocker event
- Policy export
- Event channel
- Rule decision
filesystems: []
methods:
- Policy provenance
- Known-answer validation
- Event correlation
- Retention review
level: Intermediate
use_cases:
- Authorized endpoint evidence review
- Application control monitoring
- Examiner training
version_scope: Microsoft Learn AppLocker event reference updated October 1, 2024;
  Windows client/server applicability as documented by Microsoft; Get-AppLockerPolicy
  documentation for Windows Server 2025; Python 3.12.16 teaching fixture.
execution_status: 12/12 closed fictional classifier assertions passed in two local
  process invocations with matching output; no actual Windows, EVTX parsing, policy
  deployment, or endpoint tested.
prerequisites:
- Windows event log fundamentals
- Evidence preservation
- Python 3 for teaching exercise
related:
- preserve-windows-event-logs
- windows-group-policy-provenance-rsop-evidence
- windows-event-bookmark-retention-evidence
- ai-sysmon-process-instance-correlation-evidence
date: '2027-01-01T13:15:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:15:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-applocker-policy-decision-evidence/
content_sha256: 45940d56caa9a16a699bd2b3f849406f97ee1c89993b405932ae2031b11905d0
---
An application-control warning can be a record of a hypothetical denial, an actual denial, or something quite different from a decision about an executable. Treating every AppLocker warning as evidence of a blocked launch turns a useful Windows security signal into a false chronology. This reference describes how to evaluate an **already authorized** AppLocker evidence export, preserve the context needed to interpret a rule decision, and report when the available logs cannot answer the examiner's question.

The scope is AppLocker on the Windows releases listed in [Microsoft's audit-mode documentation](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/applocker/configure-an-applocker-policy-for-audit-only), not a universal account of Windows application control. It does not change policies, test unknown programs, or request access to an endpoint. Use separately authorized preservation and work on isolated derivatives rather than operating on a live system or original evidence.

## First distinguish policy, evaluation and process behavior

There are at least four different representations that can enter a case file:

- A desired rule configuration, such as the administrator's approved change record.
- A policy representation exported from a particular device at a recorded time.
- Events indicating whether AppLocker evaluated a particular file and which result it recorded.
- Independent records of process creation, loaded modules, installation completion or other execution behavior.

An approved policy is not proof that it reached every device. Microsoft documents that AppLocker rule collections can be configured for enforcement or auditing; in the latter mode the determination is recorded without the AppLocker restriction being imposed. The rule collection matters: review of an executable event does not by itself explain what happened when an installer or script was evaluated. A policy application success is evidence of an application event, not proof that the intended rules were active in every earlier interval.

Microsoft's [event-ID reference, updated October 1, 2024](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/applocker/using-event-viewer-with-applocker) distinguishes these cases:

| Event ID family | Decision documented by Microsoft | Interpretive ceiling |
|---|---|---|
| 8000 / 8001 | Unsuccessful policy conversion / successful policy application | Policy handling, not a file decision |
| 8002 / 8005 | Rule permitted an executable/DLL or script/MSI, respectively | A recorded permission decision, not proof of completed execution |
| 8003 / 8006 | File would be denied under enforcement, but auditing permitted it | A warning about what the configured policy would do |
| 8004 / 8007 | File denied by enforcement | A denial for this evaluated object and event context |
| Other event families | Require the appropriate version-specific definition | Do not collapse into the table without checking |

The source also documents packaged-application and Config CI events, including distinctions within the same provider's logs. This table deliberately excludes those families; its numbers are not universal Windows event codes. Preserve provider/channel identity and schema context alongside the numeric identifier. Do not use severity alone to decide whether a file was prevented from running.

An allowed DLL decision is not evidence that a DLL completed a particular function. A script policy verdict is not the same thing as installation success. A blocked executable must be matched to the appropriate path and time before drawing even a narrow inference about an attempted launch. It does not exclude an earlier launch, another copy, another host, or a different security control making a separate decision.

## Preserve the policy provenance without overclaiming it

The [Get-AppLockerPolicy reference for Windows Server 2025](https://learn.microsoft.com/en-us/powershell/module/applocker/get-applockerpolicy?view=windowsserver2025-ps) describes local, domain and effective Group Policy representations; the effective output merges applied domain policy with local policy. Microsoft explicitly limits this tool to Group Policy and warns that its results cannot be relied upon to represent configuration applied through the AppLocker configuration service provider (CSP). Therefore a file named effective-policy.xml is not evidence of completeness unless its provenance excludes that gap.

For an already acquired collection, require the following before accepting its policy context:

| Evidence item | Minimum context to retain |
|---|---|
| Endpoint identity | Stable managed-device or specimen ID; OS release, build, edition and collection time |
| Policy representation | Export method, actor role, management channel, policy identifier/version if present, source hash |
| Rule collections | Which types were represented and what enforcement state was recorded |
| Management delivery record | Approved revision, target, delivery and acknowledgment times; any failures |
| Event provider and channels | Native export identity, source retention interval, export selection and event errors |
| Other telemetry | Process or installer records with documented sensor version, enabled fields and coverage |

Keep the files separately inventoried and hashed. The export produced after an incident belongs to its collection instant. It cannot simply be assigned to the incident instant because the device name matches. When policy-change records are unavailable, report the gap rather than reconstructing a historic policy from a current screenshot. See [Group Policy provenance](/writing/windows-group-policy-provenance-rsop-evidence/) for a complementary distinction between intended and resulting configuration.

## Analyze exported events as a two-step join

Start with the native logs, not solely an exported spreadsheet or forwarded dashboard. Document each input's record identifier, timestamp and UTC conversion, provider, channel, recorded evaluation object, and available rule/user fields as represented by that version. Preserve the raw data alongside the normalized table. Collisions can occur when different devices or channels have a similarly numbered record; use the acquisition identity and constituent event keys rather than a row number alone.

Then correlate independent observations, without making the relationship automatic. For example, a recorded permission for a fictional application followed by a separately recorded process start on the same test device is stronger support for a process-start claim than the policy decision alone. Check whether the path identifies the same file instance and whether independent artifact digests are available. Clock uncertainty and path reuse may leave the proposed join unresolved. A user label in the event is not conclusive identification of the human who directed the activity.

Missing rows require an equally careful review. Microsoft's [monitoring documentation](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/applocker/monitor-application-usage-with-applocker) describes multiple AppLocker event channels. Some organizations limit forwarding of verbose information events (Microsoft's event-ID page notes this possibility). An error-only central export cannot establish a population of permitted or audit-only evaluations. An empty executable channel does not imply the script channel is empty. Compare native-versus-forwarded provenance and retention before interpreting a negative result. See [Windows bookmark and retention evidence](/writing/windows-event-bookmark-retention-evidence/).

## Closed review exercise: classify twelve fictional records

Download the [teaching script](/assets/labs/applocker-decision-classification/lab.py), [recorded stdout](/assets/labs/applocker-decision-classification/observations.txt), and [SHA-256 manifest](/assets/labs/applocker-decision-classification/SHA256SUMS) to a disposable local folder. No Windows computer or policy is read. All case values are literal fictional normalized data inside the script; they are not native EVTX records or its actual provider schema. Inspect the source before executing it. Run it with ordinary unprivileged Python in an isolated environment:

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

If the hash utility is unavailable, use a trusted local equivalent. The script takes no paths, input records, network endpoints or policy parameters. It does not write any files. The shorthand provider and channel values demonstrate the need for context, not real provider identifiers. Its first six cases distinguish rule permission, audit-only predicted denial and enforcement denial for the two families. Additional cases exercise policy status, a mismatching provider, a conflicting channel, an out-of-scope event family and an unknown identifier.

Selected actual stdout from January 1, 2027 (the complete file contains all twelve rows):

```text
Python 3.12.16
b: audit_would_block
c: enforced_block
i: unclassified
j: unclassified
PASS 12/12 fictional classification assertions
```

Two process invocations produced identical output and both downloaded-file digests were checked locally. This validates only the closed classification logic against these known answers. There was no Windows execution, native event parsing, policy deployment or real incident measurement. A native validation would require a separately authorized test VM, controlled benign software and provenance for actual generated events across the relevant supported modes.

## State findings at the right level

A defensible hypothetical report would say that one exported event, identified by its channel and record key, recorded an AppLocker enforcement denial for the named executable at the represented time. That language identifies a control observation. It does not claim that no related code ever ran. If the same source instead contained an audit record, use conditional language: the configured rule evaluation predicted a denial; an enforced denial was not observed in that row.

Retain contrary evidence, such as a different policy delivery time or incomplete native retention. Record the uncertainty separately from the observation, ask whether another source can resolve the gap, and have a reviewer repeat the classification from the original authorized derivative. Do not modify policy or run a questionable application merely to make an ambiguous historical observation easier to explain. If preservation or access authority is uncertain, consult an authorized examiner and appropriate counsel before additional collection.
