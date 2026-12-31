---
title: "Active Directory replication metadata evidence: separate originating changes from local observations"
seo_title: "Active Directory Replication Metadata Forensics: Versions and Originating USNs"
description: "Interpret AD DS attribute and linked-value replication metadata with object identity, invocation IDs and independent audit coverage; do not mistake a latest-update stamp for a complete audit."
slug: active-directory-replication-metadata-evidence
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0055
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/active-directory-replication-metadata-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Identity and directory evidence, Windows Server, Evidence quality, Timelines]
tools: [ActiveDirectory PowerShell module, Evidence worksheet]
platforms: [Windows Server]
artifact_types: [AD DS replication metadata, Attribute stamp, Linked-value stamp, Directory service audit event]
filesystems: []
methods: [Directory scope assessment, Metadata reconciliation, Timestamp interpretation, Corroboration]
level: Intermediate
use_cases: [Directory administration review, Evidence readiness, Replication provenance]
prerequisites:
- Familiarity with directories, replication and isolated lab administration
- A scope-defined authorized metadata export or fictional tabletop
- Understanding of timestamps, versions and evidence identity
version_scope: "Windows Server 2025 ActiveDirectory module Get-ADReplicationAttributeMetadata documentation; Microsoft ntdsapi.h DS_REPL_ATTR_META_DATA and MS-DRSR link-value stamp definitions. Microsoft event 5136 reference has historical Windows version scope."
execution_status: "Microsoft documentation reviewed December 31, 2026. Tabletop only; no directory, domain controller, account, production system, object or PowerShell command accessed or executed."
related:
- preserve-windows-event-logs
- normalize-timestamps-without-inventing-a-timeline
- windows-registry-hive-transaction-log-evidence
- build-an-evidence-preservation-record
content_sha256: 655f1e16c5d373b78dc70f8ea72006544deda73eff57b1507be1a3fcb3fd47c7
---

An Active Directory Domain Services (AD DS) controller can report when an attribute's last originating change was made, which originating controller instance it relates to, and how that version was applied locally. Those are useful replication observations, but they answer a different question than an audit entry identifying the context of an operation.

This reference explains how to reconcile pre-authorized, retained replication metadata without treating a latest-update stamp as a complete change history. It is documentation-reviewed only; no directory, domain controller or real object was queried. The examples use fictional training objects and metadata values.

## 1. Name the directory object and replica

A directory object can be retrieved from different replicas at different observation times. Record its stable identifier, observed distinguished name, naming context, source-environment identifier, queried controller identity and exact collection time. The name visible in the derivative may reflect the object's current state in that replica, not every historical name.

The Microsoft [Get-ADReplicationAttributeMetadata reference for Windows Server 2025](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adreplicationattributemetadata?view=windowsserver2025-ps) describes retrieval of metadata for specified attributes of an object. The command returns a readable representation of underlying replication metadata. A saved cmdlet report is therefore a derivative with a source DC, parser/version, filters, output form and observation time.

The following represent separate records even if they refer to one object:

- Metadata obtained from a named DC at the first review time.
- Metadata obtained from another named DC at that or a later time.
- A retained audit-event export from a specified DC.
- An earlier authorized directory snapshot or backup inventory.

Do not collapse these records into one timeless object state. Replica consistency, membership and exact collection time matter. Confirm which replica and attribute scope an existing report covers. A live directory query now would not reconstruct previously uncollected replica observations, and is not part of this publication exercise.

## 2. Differentiate attribute version, timestamps and update sequences

Microsoft's [DS_REPL_ATTR_META_DATA Win32 structure](https://learn.microsoft.com/en-us/windows/win32/api/ntdsapi/ns-ntdsapi-ds_repl_attr_meta_data) specifies the key fields:

| Field | Review meaning |
|---|---|
| Attribute name | Which directory schema attribute the metadata describes |
| Version | Stamp version; originating attribute modifications increment it, while replication of that change does not |
| Last originating change time | Reported time of the originating attribute modification, unchanged by its replication |
| Originating DSA invocation ID | Identifies the originating server invocation associated with the latest originating update |
| Originating USN | Update sequence value assigned by that originating server |
| Local change USN | Update sequence value from the observed destination server where the latest change was applied |

The originating ID and USN relationship matters: an update sequence number is not a globally ordered transaction number for the directory forest. Microsoft notes that local USNs for the same change are generally different across servers. Comparing local numeric values across replicas is not a chronological comparison of when users performed an operation.

The [AD DS virtualization guidance](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/Introduction-to-Active-Directory-Domain-Services-AD-DS-Virtualization-Level-100) explains the relationship between invocation ID and USN in replication state. Preserve actual invocation identity rather than relying on a hostname that may have different operational history. Do not combine numeric sequences across different invocation contexts.

A version value does not supply all earlier attribute content or the person who made a change. At most, the supported metadata describes the relevant latest stamp in the observed context. An originating change timestamp is not the collection time or the time of its local application, and uncertainty about source clocks must be preserved.

## 3. Attribute stamps differ from linked-value stamps

The PowerShell cmdlet documentation distinguishes attribute metadata from linked-value metadata and describes requesting linked values where relevant. Microsoft's [MS-DRSR DS_REPL_VALUE_META_DATA specification](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/8e53006b-9e1d-48e6-ba5f-c675c0a98b3a) documents a value-level stamp that includes specific value context as well as creation/deletion time fields, version, originating identity and sequence fields.

A multivalued linked attribute therefore needs a value-specific representation when the question concerns a particular link. Do not interpret an attribute-wide stamp as an inventory of each historical linked value or the full sequence of link modifications. Availability may depend on the supplied object, actual metadata scope and retention.

Record which category and returned fields the export contains. Any absent value or field must be evaluated against the collection's requested scope, replica state and retained data. A link's absence from a supplied report is not automatically proof that the link was never present.

This article does not supply commands to enumerate users, privilege-bearing groups, private attributes, deleted objects or directory data. Use the minimum relevant already-authorized record, preserving both scope and provenance.

## 4. Plan a narrow, read-only review

For a separately authorized isolated directory training lab only, Microsoft's documented cmdlet can be used to inspect a pre-existing fictional object's innocuous description attribute. The following example is not executed; host and distinguished name are placeholders for an isolated training domain that an instructor has already built. Do not run it against a real domain, and do not create or modify an object for the examination.

```powershell
Get-ADReplicationAttributeMetadata `
  -Object 'CN=TrainingNote,OU=Training,DC=example,DC=test' `
  -Server 'training-dc.example.test' -Properties 'description'
```

Confirm the installed ActiveDirectory module, approved account scope and local isolation before invoking an independently authorized lab query. Record actual module and server version, exact object reference, selected attribute, DC identity, UTC observation time and query diagnostics. The example does not certify the returned data or guarantee that the object exists. No lab output is invented here.

When reviewing already preserved evidence, retain native or original exports, acquisition hashes and provenance. Compare protected analysis copies and document conversion or normalization. Distinguish whether returned attribute values themselves were retained or only the stamps; never invent a missing previous value.

## 5. Tabletop: reconcile three fictional replica observations

Consider invented metadata rows for the same stipulated training object and description attribute. The labels, version values and USNs are fictional, not actual directory results.

| Observation | Replica | Version | Origin invocation | Origin USN | Local USN |
|---|---|---:|---|---:|---:|
| A | Replica-1 | 4 | Invocation-Q | 220 | 220 |
| B | Replica-2 | 4 | Invocation-Q | 220 | 710 |
| C | Replica-3 | 3 | Invocation-P | 810 | 450 |

A and B have compatible latest origin/version stamps despite differing local values. This is consistent with the metadata representing the same originating update at the two specified observations; it does not establish that every attribute was replicated or that any updates preceded or followed at a particular wall-clock time.

C reports a different latest stamp. Possible explanations include different observation times or incomplete convergence, but the tabletop does not establish which. The USN of 810 under Invocation-P cannot be interpreted as occurring after the USN of 220 under Invocation-Q merely because its number is larger. The reviewer needs independently recorded time and replication context.

For each row retain the original identity fields, acquisition and observation time, attribute scope, evidence hash and replica name. State which comparisons are valid and which need more evidence. The fixture is a reasoning exercise only; it does not test directory software, faults or replication.

## 6. Audit context and the final report

Microsoft's [event 5136 reference](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-5136) documents directory-service modification audit observations and their dependence on applicable object/attribute auditing. The reference is historical and should be checked against the actual Windows Server policy, configuration and retained event scope. An event log is evidence from another source with independent limitations; a replication stamp is not its substitute.

Distinguish an origin DC identity, a source security context in an authorized audit record, and the person or process responsible. No attribution to an individual follows solely from metadata or an account association. If audit coverage is unknown or expired, report that gap; never infer that an unauthorized change occurred because replication metadata differs.

Use the [Windows event-log preservation guide](/writing/preserve-windows-event-logs/) and the [timestamp normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/) for related source and time boundaries. Preserve failed queries, unknown or missing fields and review limits. In actual investigations, a qualified examiner and counsel must determine authority and evidence-handling constraints.

**Sources reviewed December 31, 2026:** Microsoft [Get-ADReplicationAttributeMetadata](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adreplicationattributemetadata?view=windowsserver2025-ps), [DS_REPL_ATTR_META_DATA](https://learn.microsoft.com/en-us/windows/win32/api/ntdsapi/ns-ntdsapi-ds_repl_attr_meta_data), [MS-DRSR value stamp](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/8e53006b-9e1d-48e6-ba5f-c675c0a98b3a), [AD DS virtualization](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/Introduction-to-Active-Directory-Domain-Services-AD-DS-Virtualization-Level-100), and [event 5136](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-5136). Educational reference only, not legal advice.
