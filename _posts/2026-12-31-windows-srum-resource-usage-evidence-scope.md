---
title: "Windows SRUM evidence: resource observations, aggregation and export scope"
seo_title: "Windows SRUM Forensics: Resource Usage and Evidence Limits"
description: "Review System Resource Usage Monitor evidence without confusing aggregated resource records with exact launch times, network payloads or individual attribution."
slug: windows-srum-resource-usage-evidence-scope
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0052
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-srum-resource-usage-evidence-scope/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Windows execution evidence, Database evidence, Evidence quality, Network evidence]
tools: [powercfg, Evidence worksheet]
platforms: [Windows, Windows Server]
artifact_types: [SRUM database, Resource usage records, Energy Estimation export, Evidence manifest]
filesystems: []
methods: [Export coverage assessment, Database provenance review, Timestamp interpretation, Corroboration]
level: Intermediate
use_cases: [Endpoint triage, Evidence readiness, Resource observation interpretation]
prerequisites:
- Familiarity with database source and export distinctions
- A scope-defined authorized package or fictional tabletop
- Basic time and byte-counter semantics
version_scope: "Microsoft Incident Response's Leveraging Windows Internals for Forensic Investigation, SRUM section (Windows 8 and later and Windows Server 2019 and later, as described); Microsoft powercfg and ESE documentation. No build-specific SRUM schema or decoder validated."
execution_status: "Official documentation reviewed December 31, 2026; synthetic tabletop only. No Windows host, actual SRUM database, account data, network activity, parser or powercfg command executed."
related:
- windows-registry-hive-transaction-log-evidence
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- pcap-packet-length-timestamp-coverage
content_sha256: 5083fe03a565b3b90e6800185dc736bde94b9735a07c4246a1e66534fa4b5120
---

Windows resource accounting can provide useful evidence when a question concerns whether an application was observed using particular kinds of system resources. It is not an event-by-event recording of process launches, transfer content or individual users' actions. An analyst should first establish whether a supplied item is an original resource database, a specific report or an interpretation created by another tool.

The following reference focuses on the System Resource Usage Monitor (SRUM) evidence boundary. Its source anchors are Microsoft's vendor-authored [Leveraging Windows Internals for Forensic Investigation guide, SRUM section](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/IR-Guidebook-Final.pdf#page=9), [powercfg documentation](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options) and database engine reference. The guide describes Windows 8 and later and Windows Server 2019 and later, but is not a normative specification of every current-build resource table. No commands or actual SRUM examination were performed; the review workflow below is a tabletop.

## 1. Treat SRUM as an accounting source

Microsoft Incident Response describes SRUM as tracking resource-related information, including application activity, processor usage, network consumption and energy information. Specific observations depend on which data was actually generated and retained. A resource record can relate to a specific application and account identifier, but resource accounting semantics differ from a process creation or interactive logon event.

Keep the evidence question narrower than the source's name:

| Question | Scope of SRUM inference |
|---|---|
| Did a retained record report resource consumption associated with an application? | Possibly, after verifying the record type, identity mapping, time and units |
| Did the application launch at precisely the record timestamp? | Not established; the vendor guide cautions against deriving execution time this way |
| Was a particular destination contacted and what data was transferred? | Aggregate traffic usage alone cannot establish exact connection or payload |
| Did an identified person initiate the operation? | Account-related identifiers do not establish human identity or causation |
| Were no such events present in the interval? | Requires documented source coverage, table population and retention; cache/report silence is insufficient |

Microsoft's SRUM section specifically notes differences in network usage data on Windows Server compared with Windows desktop. Do not treat a missing network table or absent rows as evidence of no transfers. Record the actual source OS, build and artifact population separately from the generic product behavior.

Resource usage may arise in foreground or background contexts. A resource observation should not acquire a user-intent label merely because an account-related identifier appears in its record. An examiner can describe the identifier supported by the source, within authority, without attributing the activity to an individual.

## 2. Identify native database versus derivative

Microsoft's guide identifies the familiar SRUM database name SRUDB.dat and describes its underlying ESE format. Microsoft's [Extensible Storage Engine overview](https://learn.microsoft.com/en-us/windows/win32/extensible-storage-engine/extensible-storage-engine) describes transactional updates, write-ahead logging and crash recovery. That general mechanism does not establish what files were required for a particular supplied SRUM generation. Obtain the actual acquisition inventory and independently assess consistency.

A native database acquired with a documented filesystem source state can differ from a logical export created at a later time. A database file received without a collection record may still be analyzable, but its original source generation and completeness cannot be assumed. If associated database files were supplied, preserve each as a separately hashed item with the same source-generation documentation. Do not merge companions from another copy, run recovery on the original, or use a repaired derivative as though it were unchanged evidence.

For a provided CSV or XML, establish which exporter produced it, selected tables and fields, scope, timestamps, version, omissions, errors and whether the original database remains available. The rows support claims about the supplied export, not an independent native database examination if no source was examined.

## 3. The powercfg export has a narrower documented scope

Microsoft's [powercfg command options](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options#srumutil) describe the SRUM utility argument as an export of Energy Estimation records, with XML or CSV output. The documented meaning is not a guarantee that it exports every table in the native resource database or a complete incident history.

On an independently authorized, isolated Windows training VM with only synthetic activity, a documentation-reviewed example using an existing approved output directory is:

```powershell
powercfg /srumutil /output C:\TrainingOutput\energy.csv /csv
```

The command was not executed for this article. It queries the training system, writes a report, and should be run only in a separately approved disposable environment with the documented local requirements satisfied. Confirm the actual command release and output location first, choose a new filename, and record the observed tool status and report identity. Do not run this on a case endpoint or in a production environment to resolve a historical evidence gap.

A successfully produced energy report would remain a logical derivative with its own collection time and documented scope. An empty or failed export is not proof that the underlying resource database had no other records. Conversely, the presence of energy-related rows does not establish network activity. If the question concerns a different resource category, request the existing authorized artifact inventory and relevant validated interpretation instead of treating the command as an all-purpose acquisition method.

## 4. Review time ranges and measurement units

For a provider-supplied package, maintain a record of source and derivative identity, source collection time, database generation, exported record type, applicable table schema, exporter version and errors. Record the meaning of each reported time field from the documentation of the chosen validated parser. Keep raw fields separately from normalized times.

Resource-related measurements may represent an interval or aggregated observation rather than an individual event. Do not convert a recorded timestamp into an exact start time unless the relevant field specifically supports that proposition. Preserve uncertainties in interval boundaries and time-zone presentation.

Similarly, a numeric value labeled as a count, byte total, duration or energy measurement needs a defined unit and source semantics. If the table's field interpretation or aggregation scope is unknown, do not compare it with a differently named metric or multiply it into a purported transfer total. Totals from overlapping intervals or different dimensions may duplicate contributions; an independently verified data dictionary is needed before aggregation.

A narrow reporting worksheet can record the raw resource value, parsed unit, observation time basis, source table or export category, application identifier, relevant authorized account label, grouping dimensions, coverage and the qualified proposition. Keep identities private in real evidence handling. Nothing in this procedure requires extracting data from a device beyond an approved evidence package.

## 5. Tabletop: separate what is recorded from what is inferred

These fictional rows and cases are made-up training propositions, not native SRUM records, parser output or measured values.

| Case description | Proposed interpretation to assess |
|---|---|
| Resource row stamped 14:00, application label training-A | Supports a bounded resource observation if field semantics are verified, not an exact 14:00 launch |
| Network-related record reports a byte total | May support a recorded usage quantity within its dimensions; does not reveal payload or destination |
| Energy CSV supplied, no native database | Describe the export; other tables' membership remains unknown |
| Network record absent on a server-artifact listing | Check platform behavior and actual coverage; not evidence that no network activity occurred |
| Two records share an application label but have unclear interval relationship | Do not sum until units, grouping and overlap are resolved |

The reviewer should identify a required next item for each case: time-field documentation, unit semantics, the original package manifest, actual source version and collection scope, or documented grouping rules. When the missing item cannot be supplied, the proposition may remain unresolved. The tabletop provides a control checklist only and does not test any parser.

## 6. Corroborate within authorization

Network message evidence, independent event records and filesystem observations have different clocks and observation boundaries. If appropriately preserved and within scope, their combination may make a narrower explanation more supportable. No one source should be treated as a substitute for missing data from another. In particular, an application resource observation doesn't establish that a particular human initiated a connection.

See the [Windows event-log evidence guide](/writing/preserve-windows-event-logs/) and [packet capture coverage guide](/writing/pcap-packet-length-timestamp-coverage/) for separate source semantics. Preserve the exact question, applicable authority, source hashes and review limits. No real client evidence or personal data should be shared through this resource.

**Primary references:** Microsoft Incident Response's [SRUM Guide, PDF page 9](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/IR-Guidebook-Final.pdf#page=9), [Powercfg command-line options](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options), and [Extensible Storage Engine](https://learn.microsoft.com/en-us/windows/win32/extensible-storage-engine/extensible-storage-engine), checked December 31, 2026. Educational methodology only, not legal advice.
