---
title: 'Microsoft Entra ID evidence: separate sign-in activity from directory changes'
seo_title: Microsoft Entra Sign-In and Audit Log Evidence Review
description: Reconcile Microsoft Entra sign-in categories, directory audit operations,
  tenant scope, correlation identifiers, retention and independent resource outcomes.
slug: microsoft-entra-signin-audit-evidence
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/microsoft-entra-signin-audit-evidence/
content_type: Technical Guides
format: Technical reference and tabletop
topics:
- Cloud evidence
- Identity and access management
- Evidence quality
- Log analysis
tools:
- Microsoft Entra ID
- Microsoft Entra activity logs
- Azure Monitor
- Microsoft Graph
platforms:
- Microsoft Entra ID
- Azure
- Microsoft 365
artifact_types:
- User sign-in record
- Service principal sign-in record
- Directory audit record
- Log coverage worksheet
filesystems: []
methods:
- Identity lineage reconciliation
- Source verification
- Retention assessment
level: Intermediate
use_cases:
- Cloud security operations
- Identity-event interpretation
- Evidence review
- Examiner training
version_scope: Microsoft Learn Microsoft Entra monitoring and health documentation
  reviewed January 1, 2027; Microsoft Graph and Azure Monitor schemas vary by surface,
  version and license.
execution_status: Documentation-reviewed fictional tabletop only; no tenant, Microsoft
  Graph API, Azure Monitor export, token or user session was accessed or tested.
prerequisites:
- Basic identity and access management concepts
- Familiarity with JSON and log export scope
- Authorized synthetic or preserved evidence only
related:
- microsoft-365-audit-export-coverage
- azure-activity-resource-log-evidence-coverage
- ai-cloudtrail-assumed-role-identity-evidence
- active-directory-replication-metadata-evidence
doc_id: WW-F-A-0137
content_sha256: 3c76fe9062e4b2eea8a160027ba2d82b20c05f8e28e5de116dd42d582927ae25
---

A sign-in record and a directory audit record can describe activity using a similar account label and timestamp. That is not, by itself, proof that the sign-in caused the subsequent change. They are separate evidence sources with different event boundaries, identity categories and retention. A useful Microsoft Entra incident timeline shows which authentication activity was recorded, which directory operation was recorded and which links between them have independent support.

This reference is for reviewing existing authorized exports or fictional teaching records. It is not a procedure for accessing a tenant, obtaining tokens, altering identities, monitoring people's activity or collecting a client's data.

## 1. Distinguish the four sign-in categories

The [Microsoft Entra sign-in documentation](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins) distinguishes four familiar sign-in categories in the activity reporting experience. The relevant fields and grouping vary by category. Do not count visible rows from one report as all identity activity.

| Category | Narrow meaning | Common interpretation error |
| --- | --- | --- |
| Interactive user | The identity flow involves user-supplied authentication interaction | Assuming this identifies an actual person or proves that person performed later application actions |
| Non-interactive user | A client acts on behalf of the user without a new interactive prompt | Counting the row as a fresh manual login |
| Service principal | An app or service authenticates independently of a user | Mapping an app display name to a human employee |
| Managed identity | The cloud-managed identity of an Azure resource authenticates | Treating the owning application or administrator as the actor of every request |

The [non-interactive user sign-in guide](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-noninteractive-sign-ins) describes ways background identity operations are aggregated in the reporting view. The [service principal guide](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-service-principal-sign-ins) also documents grouped sign-ins with the underlying timestamps accessible in the report. An exported representation may differ from a table viewed in the portal. Document the exact source of a count: visible grouped summaries, individual event records, or an analytics query using an aggregate function.

Examine tenant, application, target resource, sign-in type, event time, result and stable identity IDs using the actual schema. An application identifier is not necessarily the same entity as its tenant-local service principal object identifier, and a displayed account string is not a stable universal key. Keep home and resource tenant identities where available and applicable.

A sign-in result describes the authentication activity recorded by the provider. It does not prove that a downstream workload accepted a particular request, that the request achieved its intended effect, or that a person was physically present. Conversely an absent interactive sign-in in a narrow export cannot disprove a background client or workload operation.

## 2. Inspect directory changes at their actual evidence boundary

The [Entra audit-log guide](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-audit-logs) covers logged directory events affecting objects such as groups, users and applications. It describes the audit entry's activity, service, status, actor and target data, and, where the operation supports it, changed-property details.

The [activity-log schema guide](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-activity-log-schemas) explains the audit `initiatedBy` and `targetResources` structures. The initiating identity and modified object are different roles in an event. Some records identify an application as initiator; some target properties may not be available. The IP address in audit detail can represent the OAuth client's connection to a service endpoint, not the end user's workstation. Record the source-specific meaning rather than combining every field named IP address.

An audit result indicating success supports the logged activity's outcome within its defined operation. If the relevant question is whether permissions were effective at a later time or whether a resource acted on those permissions, the historical directory state and downstream workload records are separate requirements. Forensic interpretation should not turn a report row into a broader claim about an unobserved action.

## 3. Establish correlation rather than assuming it

The schema guide explicitly cautions that the presence of a troubleshooting correlation ID in more than one source does not by itself make those logs joinable. A meaningful join requires a documented cross-source relationship or corroborating service-specific linkage. Same ID spelling, same actor label, close timestamps or same IP value can generate review candidates but not prove identity or causation.

Use separate event identifiers and retain full original records in protected storage. Keep the export form, service/schema version, tenant, timezone representation, query filters and collection bounds in the acquisition record. The Microsoft Graph and Azure Monitor representations can differ; a hidden field due to licensing and a discarded column in a flattened export should not be treated as observed null values in all sources. Record whether a reported failure concerns authentication, directory activity or application effect.

A useful relationship worksheet stores both independent event keys, the proposed linkage, its basis, conflicting observations, expected corroborating records, and the current disposition. Do not collapse a one-to-many relationship into a single row unless the transformation retains its source membership and cardinality. This is particularly important when one identity flow is reused for multiple application operations.

## 4. Check the available historical interval

The [Entra retention reference](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention) currently documents seven days' default in-service retention for sign-in and audit logs with the Free edition and 30 days with P1 or P2. Archive integration may retain authorized exported copies longer, and other report categories have different retention. Microsoft states that a subsequent license upgrade does not resurrect expired logs. Verify the historical license, collection start, export destination and its independent lifecycle rather than applying today's settings to an older case.

Entra activity logs are also distinct from the Microsoft 365 Unified Audit Log, with its own Microsoft Purview retention regime. Cross-reference the [Microsoft 365 audit-export guide](/writing/microsoft-365-audit-export-coverage/) to establish whether a separate relevant event source was searched.

The [log download guide](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/howto-download-logs) explains that download options can preserve more details than the columns selected for display and that filters influence exported scope. For a legitimate historical review, record the exact method, UTC window, event types, filter expressions, pagination or continuation coverage when applicable, source record counts and any collection errors. Store the original authorized exports and hash them before creating normalized derivatives. If coverage cannot be established, use "not present in the supplied export" rather than "did not happen."

## 5. Tabletop: assess the difference between a candidate and a conclusion

The following records are invented shorthand, not actual Entra output or identities.

| Case | Evidence supplied | Defensible disposition |
| --- | --- | --- |
| E1 | Interactive sign-in U-1 succeeded; audit activity for U-1 occurred two minutes later; no documented event link | Same identity is a correlation candidate, not evidence of causation |
| E2 | Non-interactive U-1 row shows three underlying times | Three reported background sign-ins, not three independently proven manual logins |
| E3 | Audit record names service principal P-2 as initiator and group G-6 as target | Distinct actor and target in recorded operation |
| E4 | Two records have identical troubleshooting correlation ID but no known cross-service semantics | Preserve possible relationship, do not assert a forensic join |
| E5 | Audit reports success changing G-6; no resource-side record or historical state supplied | Logged result only; downstream effect unresolved |
| E6 | 21-day-old interval, Free edition with no known archive | Default coverage insufficient for a negative finding |

The last case does not conclude that older records never existed. It establishes that the supplied search cannot support the proposed negative finding. The next step is to identify whether an independently authorized archive existed and document its real retention boundary.

In a future owned teaching exercise, prescribe fictional event IDs, category and tenant scope, include a grouped record and deliberately omit one source. Ask participants to produce six narrow dispositions without inventing a missing event. Score the candidate joins separately from the interpretation of provider results and identify unsupported attribution as an independent review failure. No provider system is needed for the exercise.

## Primary references and limitations

Microsoft Learn, reviewed January 1, 2027:

- [Sign-in logs](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins) and [sign-in activity details](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-in-log-activity-details).
- [Non-interactive sign-ins](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-noninteractive-sign-ins) and [service principal sign-ins](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-service-principal-sign-ins).
- [Audit logs](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-audit-logs) and [activity log schemas](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-activity-log-schemas).
- [Data retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention) and [activity log downloads](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/howto-download-logs).

No tenant access, native export, API, login or artifact examination was carried out for this reference. Platform behavior, historical license and log collection must be verified for each authorized review.
