---
title: 'GitHub Enterprise Cloud audit evidence: distinguish historical exports, streamed
  records and event coverage gaps'
seo_title: 'GitHub Enterprise Cloud Forensics: Audit Export and Stream Coverage'
description: Assess enterprise audit exports and streamed logs using retention boundaries,
  delivery duplication, source selection and an evidence coverage worksheet.
slug: github-enterprise-audit-stream-evidence
permalink: /writing/github-enterprise-audit-stream-evidence/
date: '2027-01-01T13:12:04-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:12:04-05:00'
version: '1.0'
doc_id: WW-F-A-0159
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Technical reference and coverage worksheet
topics:
- Cloud evidence
- Logging
- Evidence preservation
- Evidence quality
- Incident response
tools:
- GitHub Enterprise Cloud
- Audit log
- Streamed JSON
platforms:
- Cloud
- Cross-platform
artifact_types:
- Enterprise audit log
- Git event export
- Audit stream object
- Export receipt
filesystems: []
methods:
- Source coverage assessment
- Delivery reconciliation
- Bounded negative findings
level: Intermediate
use_cases:
- Authorized repository-security review
- Evidence readiness
- Examiner training
version_scope: GitHub Enterprise Cloud documentation for enterprise audit access,
  export, streaming and search (enterprise-cloud@latest), retrieved January 1, 2027.
  Not an Enterprise Server, organization-only or product-tier equivalence claim.
execution_status: Documentation-reviewed coverage worksheet with fictional receipts;
  no enterprise account, repository, audit endpoint, stream destination, live export,
  parser or synthetic delivery test was accessed or executed.
prerequisites:
- Repository and enterprise organization concepts
- Log provenance and retention fundamentals
- Established authority for supplied evidence
related:
- google-cloud-audit-log-coverage
- microsoft-365-audit-export-coverage
- azure-activity-resource-log-evidence-coverage
- slsa-build-provenance-attestation-evidence
content_sha256: 99d172670992a0074f4b5d17b087c5cdb4b7b3ee7e06421e437b676efa6a8f9c
---

A project manager supplies an enterprise audit export from GitHub and asks whether it proves that nobody modified a protected repository during a given period. A separate team supplies several archived objects from an audit stream. Both are potentially useful evidence. Neither format alone answers whether a given activity was within coverage, whether the time window survived retention, or whether a downstream change occurred.

This reference scopes the review of **already authorized** preserved GitHub Enterprise Cloud audit records. It does not instruct readers to query private organizations, access credentials, change audit settings or create streams. An authorized enterprise owner should obtain required records through the organization's approved process. Treat these operational exports as potentially sensitive personnel and repository material; do not attach them to public reports.

## 1. Different access methods are not equivalent

GitHub's [enterprise audit-log access documentation](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/accessing-the-audit-log-for-your-enterprise) describes differences in data available via the audit interface, file downloads, REST API and external streaming. Review the actual product tier, source enterprise, organization membership dates and event family. The following coverage distinctions reflect the Enterprise Cloud documentation retrieved January 1, 2027; they are not universal GitHub Enterprise Server semantics.

| Supplied evidence source | Documented coverage boundary to check |
| --- | --- |
| Web audit view | Recent enterprise web audit events; default display window shorter than the maximum available period; not a search of Git events |
| JSON/CSV audit export | Supported event families and applied filters; export processing and file-size ceilings |
| Git events export | Shorter retention and separate JSON export; some activity initiated through web or API is not represented in the export |
| External audit stream | Activity after enablement, destination retention, delivery interruptions and repeated deliveries |
| API-request events | Available in enterprise streamed audit data only when that additional event class is enabled |

The access documentation describes a 180-day historical audit range for web audit events and a seven-day Git-event retention window. The usual unqualified web view displays the preceding three months. The [export guidance](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/exporting-audit-log-activity-for-your-enterprise) also explains that a Git event produced as a side effect of a web-interface or API action may not appear in the Git-event export. For example, a web pull-request merge can cause changes to the base branch without a corresponding push in that export. A Git event export alone is not a complete repository operation history.

The absence of a relevant event class can therefore mean the access method does not expose it, retention elapsed, or an export selection omitted it. It does not necessarily mean the activity never happened.

## 2. Reconcile the requested window with actual evidence

Write down the investigation window using qualified source times and define what is meant by the requested object and activity. Repository name alone can be ambiguous where organizations are renamed or repositories transferred. Preserve source enterprise, organization and repository references under the approved disclosure rules; retain historical identity evidence, not only a current UI label.

Ask the authorized custodian to provide an export receipt covering filters, UTC bounds, event families, collection date, access method, report completeness, any limit/error, and the actual supplied files. GitHub documents hard audit export ceilings of 100 MB compressed data or ten minutes of processing, or both. Establish from the actual receipt that collection completed rather than assuming an artifact's existence proves complete export. If the request was partitioned by time or family, preserve the individual request/response receipts and reconcile overlaps, missing intervals and resulting row counts. Never silently stitch a missing window out of current repository state.

The documented timestamps in the [enterprise audit API reference](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/using-the-audit-log-api-for-your-enterprise) use UTC epoch milliseconds. For a transformed export, confirm the specific field and unit before normalization. The source event creation time is not necessarily when a downstream storage sink wrote an object or when a reviewer retrieved it. Preserve all distinct times and time uncertainties. Refer to [timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/).

GitHub's [enterprise audit search guidance](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/searching-the-audit-log-for-your-enterprise) may be consulted for the actual deployed syntax; this article does not prescribe operational searches. Document the supplied selection expression rather than treating an undocumented empty or narrow filter as exhaustive.

## 3. Assess stream continuity and duplicates independently

The [Enterprise Cloud streaming documentation](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise) documents activity streaming from enablement onward, using compressed JSON objects and at-least-once delivery. The same event can arrive more than once. Do not use delivered row count as a distinct-event or unique-operation count.

A destination object filename and its date/path structure are collection artifacts, not a universal event identity. Preserve the compressed object bytes with an acquisition digest; record each derived object's decompression and parsing procedure, tool/version, local output digest and exact source location. Restrict processing to an authorized isolated environment with bounded archive handling. No supplied object should be treated as executable content.

Where documented reliable event identifiers are available in the supplied data, qualify their namespace before using them to deduplicate. Keep all original references and separate a confirmed duplicate delivery from a merely similar event. Two events can share a timestamp, actor label, repository and action name without being the same event. Two transformed JSON records may differ by enrichment, dropped fields, representation or ordering. Do not delete originals, and record the comparison basis for any derived grouping. A count of repeated records need not equal repeated repository effects.

The stream documentation also describes pause buffering for seven days, a potential historical gap if paused beyond that period, and fresh start if paused three weeks or more. Misconfigured streams have an operational repair window before events can be dropped. These documented behaviors are not evidence of what happened in any particular destination. Require actual enablement dates, pause intervals, health notices, destination receipts and retention evidence. A current healthy status is not proof that old deliveries survived. Enabling streaming after an incident will not recover earlier activity.

## 4. Distinguish administrative action from repository state

An audit entry can describe an event affecting a repository or organization. Where applicable, the `actor` field records an initiating account; a separate affected `user` field can identify the target. Depending on event type and platform configuration, identities and other fields may be limited. Neither field alone establishes the person operating an account or its device.

A branch reference, commit object, pull-request record, CI build and deployment receipt are different evidence types. For an approved question about a repository change, relate separately preserved object and review records to the relevant documented action, with timestamps and ambiguity. A source tree does not establish what was deployed, and an audit row does not establish exact code content absent the separately preserved repository-object evidence. See [build-provenance attestation evidence](/writing/slsa-build-provenance-attestation-evidence/) for why build identity is another boundary.

## 5. Complete a coverage worksheet before reporting

The following is an invented documentary exercise. It does not represent a real enterprise or event.

| Requested proposition | Available fictional receipt | Review label |
| --- | --- | --- |
| Earlier Git operations, outside the seven-day export range | Current Git-event download only | Outside documented historical window |
| Web-initiated merge omitted from Git export | Pull-request record independently available | Repository action supported by that separate record; Git export gap expected |
| API request during time before optional streaming was enabled | Export of web audit records with no request-event class | Not assessed by supplied record class |
| Two identical source event IDs in a qualified namespace | Two independently preserved delivery objects | Duplicate delivery candidate; preserve both locations and account for any conflicts |
| No corresponding event in a complete selected export with disputed configuration | Filters known, historic event coverage unavailable | No match in supplied artifact; event absence not established |

A bounded negative result states the reviewed source, precise interval, filters, event types, confirmed coverage and unresolved gaps. For example: "No matching recorded action was found in the supplied filtered historical audit export. The Git-event export and historical stream coverage were not sufficient to assess all relevant repository activity." Do not equate this statement with proof that no unauthorized modification occurred.

All conclusions above are document-reviewed. No private repository, GitHub account, audit export API or stream was queried. No parser, event deduplication code, native schema or actual collection completeness was tested. A qualified examiner and responsible enterprise owner should define and authorize any stronger validation.
