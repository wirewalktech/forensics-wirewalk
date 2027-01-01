---
title: 'DNS NOTIFY evidence: a notification receipt is not secondary zone convergence'
seo_title: 'DNS Forensics: NOTIFY Receipts and Secondary Convergence'
description: Reconstruct authorized DNS NOTIFY, transfer and served-SOA receipts as
  separate observations; verify eleven synthetic cases without network access.
slug: dns-notify-secondary-convergence-evidence
permalink: /writing/dns-notify-secondary-convergence-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0239
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- DNS
- Network evidence
- Evidence quality
- Logging
tools:
- DNS
- Python
platforms:
- Cross-platform
artifact_types:
- NOTIFY response
- SOA observation
- Zone transfer record
- Secondary state receipt
filesystems: []
methods:
- Receipt-chain reconciliation
- Source scope verification
- Known-answer fixture validation
level: Intermediate
use_cases:
- DNS incident review
- Authoritative DNS recovery
- Examiner training
version_scope: RFC 1996 (August 1996), §§2–4, DNS NOTIFY for SOA; RFC 1982 serial
  arithmetic context. CPython 3.12.16 offline.
execution_status: 11 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native vendor service, network, actual record, performance
  or production operation tested.
prerequisites:
- DNS authority and SOA roles
- Previously authorized DNS receipts
- Disposable local Python environment
related:
- dns-soa-serial-rollover-evidence
- dns-resolver-logging-evidence-negative-findings
- normalize-timestamps-without-inventing-a-timeline
- pcap-packet-length-timestamp-coverage
content_sha256: 1a75b40af5a217abac1f2ee7092e086e094b8521e14ff9fbd1b80defa2dea7ab
---

A secondary DNS server may acknowledge a notification before it stops serving an older version of a zone. If an incident report treats that acknowledgment as proof of convergence, the apparent timeline can be wrong. Even an audit record of a successful zone transfer is not, by itself, an observation of the answers actually served during the examination interval.

This document addresses authorized DNS authority receipt review, not resolver reconnaissance or active querying. It uses the standards semantics of the SOA-change notification in [RFC 1996](https://www.rfc-editor.org/rfc/rfc1996.html), and distinguishes notification from transfer, installation and service. It does not collect any data from a DNS server or provide a method to make unauthorized requests. The terms primary and secondary here mean the zone source and receiving authority in a specific relationship; a secondary can also be a transfer source for further authorities.

## 1. Reconstruct the dependency edge

Begin with the approved configuration export that names the zone, view or equivalent scope, primary and secondary instances, and permitted transfer relationship. The documented source relationship should be time-bounded: a rebuilt server or changed view can preserve the same visible name while its state or configuration differs. The examiner should preserve the source export, its scope, collection time, hash and applicable implementation version. Do not merge private and public views, separate virtual servers or different authoritative instances simply because the text of the zone name matches.

A topology might have primary P, secondary S and downstream secondary T obtaining zone data from S. The notification event from P to S does not establish a notification or transfer from S to T. RFC 1996 describes directed transfer relationships and allows recipient configuration to extend beyond the default nameserver set. Consequently, an inventory of publicly advertised nameserver names is not necessarily a complete inventory of the authorities participating in the operation.

For each relevant edge preserve the reported sender, recipient, transport and source record context, alongside the exact zone identity. Use approved evidence references instead of publishing real internal addresses. Time-order these records with known collection-clock bounds, not the precision of a displayed timestamp alone.

## 2. Qualify the notification independently

The protocol's successful NOTIFY response permits its sender to stop waiting for that particular notification transaction. It is not a return of updated zone contents. The standard describes matching a UDP response to the request using the DNS transaction and question identity and transport source information, and specifies best-effort notification. A repeated request can therefore be a retry rather than a fresh zone update.

For a normalized receipt set, record whether the response actually matched the relevant request, the result code and whether both request and response were in the observed capture or supplied log. A response from a separately identified authority is not a matching receipt. An implementation that does not support NOTIFY can return a NOTIMP error; the sender may consider the notification transaction finished even though support for notification-driven refresh is absent. A missing response is not evidence that a recipient ignored the notification. It may be missing from the capture, while periodic refresh can still advance a secondary.

An examiner does not need to resend a notification to review historical delivery. Such an operation would create new network activity and could cause a refresh; it is not part of this procedure.

## 3. Reconcile subsequent work and served-state observations

Under RFC 1996, a secondary receiving the defined SOA notification normally checks its transfer source and may initiate a transfer if the source serial advanced. A verification plan should separate the following observations:

| Receipt state | Narrow conclusion | Corroboration still required |
| --- | --- | --- |
| Matched successful notification response | Notification exchange receipt | Source freshness, transfer, service |
| Source SOA observation | Source reported a serial at a defined time | Correct server/view and comparison with retained state |
| Transfer completed | Source records a transfer completing | Receiver's installation state and observation of serving |
| Secondary installation receipt | Receiver records installing a version | Whether the relevant service actually returned it |
| Secondary authoritative SOA observation | Receiver served the observed serial at a defined point | Contents beyond SOA, continuity over time, other secondaries or views |

For a historical issue where serial comparisons are required, apply the serial semantics from [RFC 1982](https://www.rfc-editor.org/rfc/rfc1982.html) rather than assuming the larger numeric value is always newer. See the independent [SOA serial rollover reference](/writing/dns-soa-serial-rollover-evidence/) for that question. Equal serials at two endpoints alone cannot prove that their full zone records are identical. Comparison of approved zone-content exports, including their interpretation by the authority and specific record identity, is a separate evidence task.

Suppose classroom records show a matched notification receipt at 10:01, a source serial of 12, and a secondary installation report for serial 12 at 10:03. The only available serving observation from the secondary at 10:02 reports serial 11. These receipts support a bounded observation of unequal serials at 10:02 and a later installation claim. The time at which the secondary began serving serial 12 remains unobserved. Later observations cannot close earlier coverage gaps retroactively.

## 4. Distinguish convergence from client experience

A client-side resolver can retain cached information even if each authoritative server later reports the same SOA. A resolver observation has its own vantage point, cache lifetime, answer scope and collection clock. An observed secondary SOA says nothing about whether a client resolved a particular hostname or acted upon the response. Conversely, a changed resolver answer alone does not identify the specific authoritative transfer path. Investigate [resolver logging coverage](/writing/dns-resolver-logging-evidence-negative-findings/) separately.

For multi-secondary review, tabulate one observation window per independent authority and explicitly show missing rows. Avoid a single estate-level green indicator based on the first acknowledgment. If no approved service-side receipts exist, state that convergence was not established rather than creating a new test in an environment where authority to do so is unclear.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/dns-notify-receipts/check_notify.py)
- [Observed output](/assets/labs/dns-notify-receipts/observed-run.txt)
- [Instructions and scope](/assets/labs/dns-notify-receipts/README.md)
- [SHA-256 manifest](/assets/labs/dns-notify-receipts/SHA256SUMS)

In a disposable local directory, save the four linked files, inspect the script, and verify the three listed hashes. The script uses only the Python standard library and fixed in-memory synthetic inputs.

```sh
sha256sum --check SHA256SUMS
python3 check_notify.py
```

Actual captured stdout from CPython 3.12.16 (repeated identically):

```text
notice alone: notice-receipt-observed / target-serial-unobserved
source mismatch: response-unmatched / copy-status-unobserved
NOTIMP: response-error / copy-status-unobserved
missing response: response-unobserved / matching-served-soa-observed
older secondary: notice-receipt-observed / nonmatching-served-soa
conflicting served and install: notice-receipt-observed / nonmatching-served-soa
completed transfer: notice-receipt-observed / transfer-complete-only
installed only: notice-receipt-observed / matching-install-observed-only
matching service: notice-receipt-observed / matching-served-soa-observed
failed transfer: notice-receipt-observed / transfer-failure-observed
equal zero serial: notice-receipt-observed / matching-served-soa-observed
PASS 11 known-answer checks
```

The script does not use real records, credentials, networks or a running service. Matching its known answers checks the stated educational normalization and reconciliation logic, not the correctness of a vendor's implementation, a specific policy deployment or the completeness of any real evidence. The manifest verifies the listed file bytes; it is not itself proof of origin.


In the fixed fixture the classifier treats primary and secondary observed serial equality literally, including zero; it does not implement serial ordering. It assumes the examiner has already established a consistent topology, authority view, order and receipt identity. A successful response and matching served serial remain two separate outputs; the missing-response test illustrates that later serial equality can be observed without evidence of the earlier notification response. When a served-SOA observation conflicts with a matching installation or transfer receipt, the worksheet prioritizes the nonmatching service observation, so the reviewer must retain both original records and assess their time scope.

## Report and retain

Preserve exact original receipt references, the matching method, error or absent states, source and secondary identities, relevant view, transfer status, installed-version status, authoritative observation window and clock uncertainty. A report can say that a particular secondary returned a matching SOA in the stated scope and that a separate notification response was observed. It should not assert continuous availability, complete zone equivalence, every secondary converged, or an individual caused a change.

## Sources

- IETF, [RFC 1996, A Mechanism for Prompt Notification of Zone Changes](https://www.rfc-editor.org/rfc/rfc1996.html), August 1996, §§2–4.
- IETF, [RFC 1982, Serial Number Arithmetic](https://www.rfc-editor.org/rfc/rfc1982.html), August 1996, §§2–3, contextual distinction only.

Primary documentation reviewed January 1, 2027. Only the closed receipt cases were executed.
