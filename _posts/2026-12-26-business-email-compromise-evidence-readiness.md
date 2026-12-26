---
title: "Business email compromise: an evidence-readiness and response checklist"
seo_title: "Business Email Compromise (BEC): Evidence and Response Checklist"
description: "Prepare for business email compromise with a three-track response, a Microsoft 365 evidence coverage inventory, and a downloadable tabletop checklist."
slug: business-email-compromise-evidence-readiness
date: '2026-12-26T10:43:00-05:00'
revised: '2026-12-26'
issued: '2026-12-26'
last_modified_at: '2026-12-26T10:43:00-05:00'
version: '1.0'
doc_id: WW-F-A-0020
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/business-email-compromise-evidence-readiness/
content_type: Resource Checklists
format: Method and checklist
topics: [Incident response, Business email compromise, Email evidence, Evidence preservation, Digital identity]
tools: [Exchange Online message trace, Microsoft Entra ID, Microsoft Purview Audit, Outlook]
platforms: [Microsoft 365, Cross-platform]
artifact_types: [Email message, Internet message headers, Message trace, Sign-in records, Audit records, Payment approval records]
filesystems: []
methods: [Evidence inventory, Coverage assessment, Independent verification, Tabletop exercise]
level: Beginner
use_cases: [Incident response readiness, Payment fraud response, Independent review]
prerequisites:
- Designated incident and finance contacts and authorized evidence scope
- For the tabletop, only fictional records and the blank checklist
version_scope: "US FBI IC3 business email compromise guidance; NIST SP 800-61 Rev. 3 (2025); Microsoft Exchange Online, Microsoft Entra ID and Outlook official documentation checked December 26, 2026. Verify tenant configuration and current product version before use."
execution_status: "Documentation-reviewed tabletop and blank checklist; no tenant, mailbox, account, message, bank, or production system accessed, no financial transaction or incident simulated."
related:
- microsoft-365-audit-export-coverage
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- preserve-windows-event-logs
content_sha256: 89fca581067e086e7674361bd4714ab2fa590c38ebe8864293efb7f6fa2b80cb
---

An unexpected change in bank instructions can be the first sign of business email compromise (BEC), but the appearance of a message is not a forensic finding. A real mailbox may have been misused; a lookalike sender may have impersonated a supplier; a genuine payment change may have been poorly verified. The point of an evidence-ready response is to limit harm promptly while collecting enough reliable information to distinguish these possibilities.

This checklist is for finance managers, IT administrators, incident coordinators and counsel designing an approved readiness exercise. It is not a live-case procedure, a guarantee of financial recovery or legal advice. For a suspected real incident, activate your organization's responsible response team; do not wait for a perfect forensic record to report suspected fraud.

## 1. Separate urgent response from investigation

The US FBI's [IC3 BEC guidance](https://www.ic3.gov/CrimeInfo/BEC) recommends separately verifying changes to payment details, promptly contacting the sending financial institution if fraud is discovered, and filing a complaint through IC3. Use independently established contact details rather than a number or link in the disputed communication.

| Track | Responsible function | Prepared action |
|---|---|---|
| Payment and business continuity | Authorized finance lead and financial institution | Pause disputed instructions under the approved policy; independently verify the request; ask the institution promptly about its fraud response and recall process if a transfer has occurred. |
| Account and service protection | Authorized incident lead and identity/mail administrators | Apply the approved containment process, record scope and timing, and coordinate changes that could affect evidence. |
| Evidence and reporting | Authorized evidence custodian; counsel or examiner when appropriate | Establish the collection authority, preserve relevant records within that scope, document gaps and create a separately controlled timeline. |

Do not reply to the suspicious thread to authenticate the request. Avoid opening unexpected links or attachments. Do not independently contact a suspected offender, attempt to recover funds through an unknown service, access another party's mailbox, or transmit evidence to an unapproved investigator. Prompt protective actions and evidence preservation can conflict: the incident lead should record the reason, authority, UTC time, affected objects and evidence impact of any necessary action. The [NIST incident response community profile](https://csrc.nist.gov/pubs/sp/800/61/r3/final), April 2025, provides broader preparation, response and recovery context.

## 2. Prepare an evidence-source register before an incident

A BEC review often involves at least two different organizations and several services. Your own records will not necessarily show what happened on the supplier's system. The following source inventory separates evidence of communications, system handling, account activity, and authorization.

| Evidence group | Preserve through an approved process | What it cannot establish by itself |
|---|---|---|
| Message and attachments | Received message in the best authorized native/export format available, complete header fields, associated attachments as inert evidence, source and export details | A screenshot alone is not a full message; apparent sender is not proof of the author or their authority |
| Message transport | Trace query parameters, original result exports, detail rows and relevant available correlation identifiers | Delivery does not establish who read the message or authored its text |
| Identity activity | Authorized sign-in and identity audit exports; source report and tenant scope, timestamps, access and retention configuration | A logged account event does not identify the person at the keyboard |
| Mail and administrative activity | Purview Audit or equivalent records within the relevant workload, activity types, configured coverage, export boundaries and errors | Absence of an event is not necessarily absence of activity |
| Business process | Original request, independent verification attempts and approval records under the organization's evidence policy | An approval entry does not establish whether the instruction was legitimate |
| Payment institution | Authorized transaction reference and communications with the institution, retained through appropriate secure channels | A payment record does not identify who created the underlying request |

For each source, identify a custodian, authorized export location, relevant time range and clock basis, required privilege, retention window and whether new records may still arrive. Preserve original exported bytes, record SHA-256 digests and verify working copies. A digest establishes byte equality within the recorded scope, not authorship or authenticity of every event. Use the [preservation record guide](/writing/build-an-evidence-preservation-record/) for scope, custody and derivative records.

A copied header is a useful derivative but not a substitute for the full message. Microsoft's [Outlook header guidance](https://support.microsoft.com/en-us/outlook/view-internet-message-headers-in-outlook) distinguishes classic and new Outlook interfaces. A prepared custodian should record which version and export path produced the artifact; if only a screenshot or selected headers are available, label the resulting limits. Treat content and attachments as untrusted; do not interact with them merely to complete the inventory.

## 3. Microsoft 365: retention is not one number

For organizations using Exchange Online, Entra ID and Purview, build separate worksheet rows for each source. These are distinct services with distinct logging, permissions, retention and timing.

| Source | Documented scope as of December 26, 2026 | Readiness action |
|---|---|---|
| Exchange Online message trace | Microsoft documents a non-configurable 90-day trace retention period; older queries can take time to return CSV results | Record the query boundaries, identifiers, result type and export checks, and plan timely collection. |
| Entra ID sign-in and audit reports | Default activity-report retention depends on licensing: Free seven days; P1/P2 30 days, subject to separate archive arrangements | Record applicable license, log type and preexisting archival destination; do not assume an upgrade restores expired logs. |
| Purview Audit | Separate workload audit coverage and retention, not interchangeable with Entra activity logs | Check audit configuration, event selection, applicable licensing and export scope using the [Microsoft 365 audit coverage reference](/writing/microsoft-365-audit-export-coverage/). |

Sources: Microsoft [message trace FAQ](https://learn.microsoft.com/en-us/exchange/monitoring/trace-an-email-message/message-trace-faq), [reporting and trace availability](https://learn.microsoft.com/en-us/exchange/monitoring/monitoring), and [Entra activity retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention). The reporting article was updated December 5, 2026. Service-side latency, role restrictions, result pagination, configured retention and other routing paths can all affect a particular export. Check the actual tenant scope and date rather than applying these defaults without verification. No tenant or service was queried for this article.

Capture the complete message identifier when present, the recipient and the authorized search time window. Microsoft's [message trace documentation](https://learn.microsoft.com/en-us/Exchange/monitoring/trace-an-email-message/message-trace-modern-eac) distinguishes Internet Message-ID from Exchange transport identifiers. Correlation requires field-specific semantics; do not silently substitute them or assume that matching values prove unique origin. A missing or duplicated Internet Message-ID is possible. A message header added outside a trusted portion of the transport path may also be unreliable. Record which system reported each identifier, retain the original form and document the join assumptions.

## 4. A synthetic tabletop: can your team find the necessary records?

The following scenario is fictional and contains no addresses, financial account details, live URLs, executable content or real customer data. The exercise is a design review; no event was generated or system queried.

An invented invoice is approved at 09:00 local time. At 09:15 a purported vendor asks for a payment-destination change. A clerk notices a discrepancy at 09:30 and reports it. The exercise leader provides just three fictional records: an email screenshot, a single payment-approval entry, and a written report stating that the vendor change has not been independently verified. All three times lack recorded offsets. No message trace or sign-in export is supplied. There is no actual transaction.

Use the [downloadable blank BEC readiness worksheet](/assets/labs/bec-readiness/bec-readiness.csv) with the scenario. Store the completed worksheet only in an approved local training directory. Do not populate the public template with case facts or upload completed worksheets to a public tool.

1. Identify which function can pause the disputed payment and obtain independent verification; write the escalation path without contacting anyone.
2. For every evidence group, distinguish received material, requested-but-unavailable material and out-of-scope data.
3. Record that the screenshot and approval entry are partial records. Specify the additional authorized source export required to examine the message and account activity.
4. Keep the times as reported. Identify which time-zone and clock facts are missing, and explain why a chronology is provisional until resolved.
5. Write a concise handoff describing what is supported, what requires independent verification and what actions are merely planned.
6. Ask a second reviewer to read the worksheet alone, identify the missing sources and explain whether it supports an account-compromise conclusion.

A satisfactory exercise does not require a conclusion of fraud. It requires an independently understandable response path, preservation scope and limitation register. Never label a synthetic tabletop as an investigation, detection benchmark or actual successful recovery. Retain the source worksheet and any derivatives separately.

## 5. Report categories, not speculation

Use clear language for disputed cases:

- **Observed:** the message export contains the recorded sender address and a payment-destination change request. Specify the actual export scope.
- **Correlated:** transport records appear consistent with the message's delivery to a specified account within a documented time range. State what identifiers were matched.
- **Unresolved:** the available records do not establish the human author, legitimacy of instructions or whether an account was compromised.
- **Action recorded:** an authorized finance or incident owner recorded a specific protective step. Distinguish requested, attempted, verified and unknown outcomes.

These are sample statement structures, not actual case findings. A confirmed delivery, successful authentication event, or consistent timestamp can be one evidence component without proving intent, authorship or responsibility. Use the [timestamp interpretation reference](/writing/normalize-timestamps-without-inventing-a-timeline/) to preserve reported values before normalization. Avoid naming a person or organization based on an uncertain association.

## References and limitations

Reviewed December 26, 2026: FBI [IC3 BEC](https://www.ic3.gov/CrimeInfo/BEC) (US reporting and prevention context); NIST [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (April 2025); Microsoft [Exchange Online trace FAQ](https://learn.microsoft.com/en-us/exchange/monitoring/trace-an-email-message/message-trace-faq), [trace result guide](https://learn.microsoft.com/en-us/Exchange/monitoring/trace-an-email-message/message-trace-modern-eac), [reporting latency](https://learn.microsoft.com/en-us/exchange/monitoring/monitoring), [Entra data retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention), and [Outlook message headers](https://support.microsoft.com/en-us/outlook/view-internet-message-headers-in-outlook).

The worksheet and tabletop are original educational resources, with no provider login or execution and no conclusions about real incidents. Obtain counsel and qualified examination assistance as appropriate to your jurisdiction and obligations. Document authority and protect personal, financial and privileged material; this publication does not request or accept case evidence.
