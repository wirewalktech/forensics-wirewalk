---
title: 'Azure Activity Log versus resource logs: scope management and data operation
  evidence'
description: Separate Azure subscription Activity Log, service-specific resource logs,
  identity observations, retention and diagnostic-setting coverage in forensic reviews.
slug: azure-activity-resource-log-evidence-coverage
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0058
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/azure-activity-resource-log-evidence-coverage/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Cloud evidence
- Logging
- Identity and access management
- Evidence quality
tools:
- Azure Monitor
- Activity Log
- Resource logs
platforms:
- Microsoft Azure
- Cross-platform
artifact_types:
- Activity Log events
- Resource logs
- Diagnostic configuration
- Export inventory
filesystems: []
methods:
- Coverage assessment
- Log correlation
- Evidence documentation
level: Intermediate
use_cases:
- Defensive cloud incident response
- Cloud evidence readiness
- Bounded negative findings
prerequisites:
- Evidence preservation and authorized source-handling concepts
- Basic familiarity with the relevant platform and log or artifact formats
- An isolated training environment or fictional records for the exercise
version_scope: Microsoft Azure Monitor Activity Log, Activity Log event schema, resource
  logs, diagnostic settings and Key Vault logging references as reviewed December
  31, 2026; no specific tenant configuration assumed.
execution_status: Source-reviewed fictional tabletop only; no Azure account, cloud
  log, identity service, diagnostic setting, API or collection tested.
related:
- microsoft-365-audit-export-coverage
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- aws-vpc-flow-log-evidence-scope
content_sha256: ace23701c416ab7c6956f8714c92b7994bc5be272d687eb205a5a523ccefc97b
---

A reviewer receives a Microsoft Azure subscription Activity Log export containing a successful resource-management operation. The investigation concerns whether an application later read data stored inside that resource. The management record may be relevant to the timeline, but it is not the data-operation record requested. Azure's different log families have different producers, selection and retention rules and may arrive through separate collection paths.

The distinction is important for organizations preparing defensive incident response, evidence preservation or discovery. This reference reviews existing authorized Azure Monitor exports and historical configuration records. The exercise is a tabletop using fictional management and resource events; no Azure account, portal, data store or service was accessed.

## 1. Establish the observation plane

Microsoft's [Activity Log reference](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log) describes subscription-level events, commonly associated with resource-management changes, and other categories such as service health. Azure Monitor collects Activity Log entries by default. Microsoft specifically distinguishes it from an authentication or authorization log; a request rejected by Azure Resource Manager during authentication or authorization before an operation starts does not generate an Activity Log entry.

Resource logs are observations produced by a particular Azure resource type. The [Resource logs reference](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/resource-logs) describes their service-specific content and their collection through diagnostic settings. They are not collected by default in Azure Monitor. A diagnostic category may capture certain data operations, but its exact semantics and fields depend on that provider.

| Evidence source | What it may help establish | What it cannot establish independently |
| --- | --- | --- |
| Activity Log | Recorded management operation or other subscription event and its status | All resource data-plane reads, authentication attempts or the contents of a response |
| Resource log | A category-specific operation and reported result within a particular resource | Complete history of the subscription or a human actor's actual intent |
| Identity logs | Authentication or directory events within their own coverage | That a specific resource operation subsequently ran |
| Application log | Observed behavior at an application boundary | Whole-cloud or identity-provider coverage |
| Collector/export | Which selected records were preserved | Whether the provider generated every relevant event before selection |

Start with a concrete question about an operation, resource ID and UTC interval, not “what happened in Azure.” If the question concerns a data read, map the relevant provider and its documented category before examining the export. For example, Azure Key Vault's [logging documentation](https://learn.microsoft.com/en-us/azure/key-vault/general/logging) lists service operations such as SecretGet within AuditEvent logs. A management operation concerning the vault is distinct. Review only authorized metadata about such an operation; do not collect the secret value itself.

## 2. Preserve source and destination separately

Microsoft currently documents a 90-day native Activity Log retention period. Longer retention in a destination depends on a separately configured diagnostic setting and that destination's own retention. Such a copy could be an authorized storage archive, Event Hubs downstream export or Log Analytics workspace. Evidence of the setting's current presence does not prove that it existed at the requested date, that all events were delivered or that older content remains retained.

Resource diagnostic settings have their own per-resource categories, enabled date ranges, destinations, permissions and downstream selection. Microsoft documents [diagnostic settings in Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings), including distinctions between destinations and category settings. Microsoft also cautions that resource log delivery is not transactionally lossless and temporary issues can cause data loss; a configured collection path cannot prove every relevant event arrived.

For each requested source, prepare a manifest containing:

- Tenant and subscription scope, provider type and full resource identity where known, plus historical resource aliases or migrations.
- Native retention applicability, requested event period, and the effective diagnostic settings or collection rules during that period.
- Categories, category group behavior where applicable, destination identities and retention policies, historical changes and known ingestion delays or missing intervals.
- Export scope, event-time and ingestion-time fields, query definition, export paging or partition coverage, acquisition role and tool/version.
- Counts as returned in the approved export, raw-object hashes, duplicate definitions, and documented exclusions or unavailable source materials.

The permission used to read an export can restrict its contents. Verify the approved scope with the authorized owner rather than seeking broader privileges independently. If the exact source is unavailable, record that limitation. It is better to report a gap than construct a timeline from unrelated resource types or other tenants.

## 3. Interpret schema, statuses and correlation carefully

The [Azure Activity Log event schema](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log-schema) documents differences among REST/portal, archive/event-hub and Log Analytics representations. Retain a mapping of the fields used if an approved export normalizes the structure. Administrative event fields may include operationName, operationId, correlationId, eventDataId, eventTimestamp, submissionTimestamp, status and resourceId. Do not assume that identically named fields in another resource/provider log have the same scope.

Activity Log can report different phases of a management operation. A started or accepted status does not independently establish the terminal outcome, and a successful management operation does not establish a downstream data operation. Preserve status details and terminal responses where observed.

A correlation identifier groups related observations within documented scope. It is not a universal unique transaction key spanning all Azure providers and application systems. Use service-specific documentation and other recorded identities to evaluate joins. When two records share a broad operation or resource but not an authoritative correlation relation, preserve them separately and describe a possible association as uncertain.

Event time and submission or ingestion time are separate clocks. Late availability does not prove that the administrative activity happened late. The [timestamp interpretation guide](/writing/normalize-timestamps-without-inventing-a-timeline/) describes retaining both raw and normalized time semantics.

## 4. Tabletop: determine which claim is supportable

The following rows are fabricated abstractions, not Azure exports. The resource identity V1 is a fictional training vault. The requested interval is a 20-minute historical window. Assume only the displayed records are retained and their historical coverage has not otherwise been established.

| Evidence ID | Source | Resource | Operation class | Reported state |
| --- | --- | --- | --- | --- |
| M1 | Activity Log | V1 | Management write | Started |
| M2 | Activity Log | V1 | Management write | Succeeded |
| D1 | Resource log | V1 | SecretGet | Success |
| D2 | Resource log | V2 | SecretGet | Success |
| A1 | Identity log | Account reference | Sign-in | Success |

Assume M1 and M2 share a documented management operation identity. D1 has no independently validated linkage to M2 or A1. Challenge a reviewer to identify whether each statement is supported:

1. A successful management operation concerning V1 was observed. **Supported by M2**, within the stipulated records.
2. The export contains a resource-log observation for a successful data operation concerning V1. **Supported by D1**; this is a recorded service result, not proof of personal use of the data.
3. V1 had exactly one data read in the interval. **Not established** without category, collection, query and delivery coverage.
4. V2's record establishes another V1 read. **Unsupported**: resource identity differs.
5. A1 proves the person named by the account did the operation D1. **Unsupported**: the join and actor attribution are not established.
6. M1 independently establishes a completed management action. **Unsupported**: the observed state is Started.

For a second exercise, replace D1 with an unavailable export and keep the management records. The supported statement changes: the management result remains observed, but there is no preserved V1 data-operation record to assess. Do not change that unknown to “no read occurred.”

An independent reviewer can check these decisions from the table alone. This is planning material, not a measured comparison or product acceptance test. It requires no operational changes or rollback.

## 5. Design an evidence-readiness review

For an approved readiness exercise, create a matrix of needed observation classes, the producers capable of emitting them, retention and known exclusions, destinations, and authorized readback responsibilities. A harmless test in a separately authorized nonproduction facility may later demonstrate an expected event and its observed delivery latency; it cannot establish production completeness. The owner should agree on retention, cost, privacy, and rollback before any new collection change. This article does not direct enabling diagnostics or collecting additional data.

Report findings using the source name, exact operation semantics, resource identity, interval and observed status. Mark history outside retention or unknown configuration explicitly. Keep raw exports separate from normalized review material, and review redactions and sensitive identity fields under approved handling. For actual disputed evidence consult qualified examiners and counsel.

## Primary sources

Reviewed December 31, 2026: Microsoft Azure Monitor [Activity Log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log), [Activity Log event schema](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log-schema), [Resource logs](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/resource-logs), [diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings), and the [Azure Key Vault logging reference](https://learn.microsoft.com/en-us/azure/key-vault/general/logging).

The source-reviewed tabletop is original. No native Azure log, tenant or service was tested.
