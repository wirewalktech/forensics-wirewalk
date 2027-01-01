---
title: 'SMTP delivery-status evidence: separate per-recipient action from status class
  and human receipt'
seo_title: 'Email Forensics: Delivery Status Notification Recipient Evidence'
description: Interpret DSN MIME receipt blocks, delayed versus failed actions, recipient
  address mappings and transport limits with a synthetic native-parser exercise.
slug: smtp-delivery-status-recipient-action-evidence
permalink: /writing/smtp-delivery-status-recipient-action-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0186
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Email evidence
- Network evidence
- Evidence quality
- Incident response
tools:
- SMTP
- MIME
- Python
platforms:
- Cross-platform
artifact_types:
- Delivery status notification
- Machine-readable MIME part
- Per-recipient result
- Original envelope identifier
filesystems: []
methods:
- Recipient-block reconciliation
- Known-answer parser validation
- Source-scope assessment
level: Intermediate
use_cases:
- Authorized email evidence review
- Defensive mail operations
- Examiner training
version_scope: RFC 3464 (January 2003), §§2.2–2.3, 3 and 4; CPython 3.12.16 email
  parser. ASCII classroom DSN only; internationalized DSN extensions and actual mail
  service behavior not evaluated.
execution_status: Eleven known-answer checks passed twice using Python's native email
  parser and fixed synthetic MIME bytes. No mail sent or received, no network, mailbox,
  MTA, identity or live service accessed.
prerequisites:
- MIME and envelope basics
- Authorized message preservation
- Disposable Python environment
related:
- smtp-received-trace-transport-responsibility-evidence
- email-mime-attachment-integrity
- exchange-online-message-trace-evidence
- business-email-compromise-evidence-readiness
content_sha256: efab199d28e8804542b3aaaafb3e7d046e78cf2cf4d657b2244a92a54843fe3b
---

A non-delivery report can concern multiple recipients and report different results for each. A transient-looking numeric status can accompany a final failure, and a delivery action does not establish that a person opened or read the message. Before making a finding from a stored delivery-status notification (DSN), retain its structure and the reported action at recipient granularity rather than reducing the entire notification to one “sent” or “failed” label.

This reference addresses the machine-readable delivery-status format specified by [RFC 3464](https://www.rfc-editor.org/rfc/rfc3464.html). Its fixture is ASCII, fictional and parsed without communicating with any mail system. It supplements [SMTP Received trace evidence](/writing/smtp-received-trace-transport-responsibility-evidence/) and [Exchange Online message trace evidence](/writing/exchange-online-message-trace-evidence/). Do not use the guide to send test messages to third parties, collect mail outside approval or infer any person's communication behavior.

## 1. Preserve the original message and its MIME layers

A DSN can be carried in a multipart/report message with a human-readable explanation and a machine-readable message/delivery-status part. Retain the complete original message bytes or authorized provider export with recorded source and format. A rendered message view or a copied failure paragraph may omit machine-readable fields needed to reproduce the claim. The [MIME attachment integrity guide](/writing/email-mime-attachment-integrity/) explains related source-versus-decoded-artifact distinctions.

Within the delivery-status part, RFC 3464 defines per-message fields and per-recipient fields. Multiple recipient blocks can occur. A reporting mail transfer agent (MTA) describes results within its own delivery context, potentially including the received-from or remote MTA and timing or diagnostics when present. The outer message headers and the DSN's internal reporting fields are different layers; preserve both.

| Record | What to qualify |
| --- | --- |
| Outer sender, received fields and transport metadata | Envelope and transport provenance from the preserved source; possible forwarding or fabrication |
| Reporting-MTA | Agent identified by the DSN as reporting the disposition |
| Original-Envelope-ID, when present | Transport-envelope association, not automatically a message-header Message-ID |
| Final recipient, Action, Status | Per-recipient reported outcome |
| Original recipient, when present | Additional address mapping context, not proof of identity |
| Diagnostic-Code or Remote-MTA, when present | Specific reported detail, not a substitute for Action |
| Arrival/attempt/retry values, when supplied | Qualified time fields; not automatically time a human saw anything |

The original-envelope identifier serves DSN association in an SMTP transfer context; a displayed Message-ID is a separate message header. Correlation between the two, or between vendor-specific identifiers, requires actual service records or documented mapping. Never join solely on a subject string.

## 2. Action and Status answer different questions

RFC 3464 §2.3.3 identifies five action values. The status field in §2.3.4 is a structured, transport-independent status code whose class describes success, persistent temporary failure or permanent failure. In the RFC's discussion, a temporary-failure class can be associated with continued attempts or abandoned delivery efforts. Therefore the class alone is not an adequate delivery lifecycle summary.

| Reported action | Narrow interpretation |
| --- | --- |
| delayed | Reporting agent reports that attempts remain in progress |
| failed | Reporting agent reports that it has ceased attempts for the specified recipient |
| delivered | Agent reports delivery to the addressed target in the applicable sense; not user reading |
| relayed | Transfer to a system that does not provide the specified responsibility for further success DSNs |
| expanded | Address was delivered/expanded to multiple additional recipients; later notices can still follow |

Treat these as reported statements by the relevant agent, not independently verified events. Even the successful delivery of a message to a mailing-list address does not establish receipt by every list subscriber. The term delivered is not a read receipt or proof that a particular human controlled the address.

## 3. Recipient identity can change through transport

The Final-Recipient field is required for each reported block. The Original-Recipient field, when available, may associate a previous address with the final one; forwarding, rewriting or gateway conversion can lead to distinct addresses. Do not assume address normalization is universally safe or lower-case all mailbox local-parts. Preserve the address type, complete source value and mapping evidence. Avoid printing real recipients or unrelated message body when the review finding only requires a pseudonymized label and disposition.

The fixture includes three fully invented blocks:

| Recipient label | Action | Status | Interpretation within the fictional report |
| --- | --- | --- | --- |
| alpha | delayed | 4.0.0 | Temporary failure category with continued efforts |
| beta | failed | 4.0.0 | Same status class but efforts abandoned |
| gamma mapped to alias | delivered | 2.0.0 | Delivery reported for mapped address, not reading |

One report therefore supports three separate actor-reported dispositions. A single global success or failure label discards material information. A real source could contain additional contradictory notices at different times; preserve them as separate observations and qualify ordering instead of blindly replacing older records.

## 4. Reproduce the inert MIME exercise

- [Teaching script](/assets/labs/smtp-dsn-actions/check_dsn.py)
- [Observed output](/assets/labs/smtp-dsn-actions/observed-run.txt)
- [Instructions and scope](/assets/labs/smtp-dsn-actions/README.md)
- [SHA-256 manifest](/assets/labs/smtp-dsn-actions/SHA256SUMS)

In a disposable local directory, save the four files, inspect the script and check the three listed hashes. Run only the included closed fixture with Python 3.12:

```sh
sha256sum --check SHA256SUMS
python3 check_dsn.py
```

The script embeds fixed CRLF-delimited bytes containing a multipart/report and a message/delivery-status part. Its reserved .invalid domains are fictional; it does not send mail, make requests, process attachments or accept arbitrary input. Python's email parser returns a payload whose first block contains per-message fields and whose three subsequent blocks contain the recipient fields in this particular specimen. The included tests exercise MIME type, block count, envelope ID, action/status separation and original-recipient presence. This is parser behavior on a valid synthetic specimen, not an RFC conformance test or forensic email collection tool.

Observed selected output:

```text
machine-readable block count: 4
recipient count: 3
status classes: ('4', '4', '2')
actions: ('delayed', 'failed', 'delivered')
same status, different action: True
absent optional field: None
final-recipient differs: True
PASS 11 known-answer checks
```

The human-readable sibling in the fixture is intentionally simplistic. A real report with malformed MIME, duplicate fields, internationalized address formats, missing structured parts or parser warnings needs independent format-appropriate review and preservation of the exact original bytes. Do not equate the mere presence of a parsed field with proof that its statement was true.

## 5. Authenticate and qualify the source separately

RFC 3464's security considerations address the possibility of forged notification contents. A syntactically valid report does not verify the reporting service or establish that any delivery was attempted. Where authorized, corroborate it with source-side mail tracking, server transport events, scoped provider trace receipts, known route context and preserved timing and identifiers. If the original message or transport record is unavailable, record that limit rather than trying to reconstruct unrelated private mail.

A concise conclusion names the preserved DSN and reporting agent as stated, each relevant recipient block, Action and Status, source and parsing record, identifier association, qualified timing and independent corroboration where present. Avoid extending it to actual message reading, account control, content authenticity or delivery success outside the reported recipient scope.

## Reference

- IETF, [RFC 3464 (January 2003), An Extensible Message Format for Delivery Status Notifications, §§2–4](https://www.rfc-editor.org/rfc/rfc3464.html), including §2.3.3 Action and §2.3.4 Status. Primary text reviewed January 1, 2027.

The teaching result establishes only the parsing and interpretation of the invented DSN structure described. Actual MTAs, source authenticity, human action and delivery outcomes were not tested.
