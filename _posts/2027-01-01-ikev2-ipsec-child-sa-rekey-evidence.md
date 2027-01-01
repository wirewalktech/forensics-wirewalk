---
title: 'IKEv2 and IPsec evidence: Child SA rekey receipts do not prove tunnel continuity'
seo_title: 'IPsec Forensics: Child SA Rekey and Traffic Continuity'
description: Distinguish IKE SA establishment, Child SA rekey lineage, endpoint installation
  and bounded traffic observations with ten closed synthetic checks.
slug: ikev2-ipsec-child-sa-rekey-evidence
permalink: /writing/ikev2-ipsec-child-sa-rekey-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0240
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- VPN
- Network evidence
- Incident response
- Evidence quality
tools:
- IKEv2
- IPsec
- Python
platforms:
- Cross-platform
- Network appliances
artifact_types:
- IKE SA receipt
- Child SA rekey receipt
- Endpoint installation record
- Traffic observation
filesystems: []
methods:
- Lifecycle reconciliation
- Bidirectional evidence correlation
- Known-answer fixture validation
level: Intermediate
use_cases:
- VPN incident review
- Secure connection continuity assessment
- Examiner training
version_scope: RFC 7296 (October 2014), §§1.2–1.4, 2.8, 2.18 and 2.21; RFC 4301 (December
  2005), §4.1. CPython 3.12.16 offline. No cryptography or protocol implementation
  tested.
execution_status: 10 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native vendor service, network, actual record, performance
  or production operation tested.
prerequisites:
- VPN and security association concepts
- Authorized endpoint records
- Disposable local Python environment
related:
- openvpn-status-session-identity-evidence
- snmp-interface-counter-discontinuity-evidence
- tcp-sequence-space-coverage-evidence
- normalize-timestamps-without-inventing-a-timeline
content_sha256: dc20fdc9e743c64c353a80dc1d7d127b42c77883c33e7afebedf79e2a7162ee9
---

A VPN monitoring panel reports an IKE security association established, but the application team reports a link interruption. A later audit export contains a Child SA rekey receipt. These are observations about different state domains. They do not establish continuous encrypted traffic across the event interval, and a sequence of successful negotiation receipts alone cannot substitute for an independent observation of the relevant data exchanges.

This guide concerns previously exported, authorized IKEv2 negotiation, administrative installation and bounded traffic receipts. It is scoped to the concepts in [RFC 7296](https://www.rfc-editor.org/rfc/rfc7296.html) and [RFC 4301](https://www.rfc-editor.org/rfc/rfc4301.html). It does not describe keys, packet construction, cryptographic operations, live network probing, bypassing a VPN or access to an endpoint. The classroom example uses closed synthetic labels only.

## 1. Preserve separate association identities

IKEv2 manages the association used for its own protected management exchanges and negotiates Child SAs that protect relevant data traffic. The initial IKE exchange may establish the IKE SA even when establishment of the first Child SA fails, as described in RFC 7296 §1.2. The later CREATE_CHILD_SA exchange can create a Child SA or be used in rekeying an IKE SA or a Child SA; the exchange name alone is insufficient to establish which operation was performed.

IPsec data SAs in this context are direction-specific. A Child SA negotiation commonly establishes a pair of corresponding SAs for the two directions. Preserve the endpoint, direction, protocol, scoped association identifiers and instance/epoch evidence from an already authorized administrative export. Do not publicly expose real network identity, selectors or sensitive key material. An identifier without the relevant endpoint, direction and lifetime context cannot safely join every record bearing the same number.

For each operation, preserve the stated scope of traffic and relevant configuration versions, and identify which source provided the receipt. A local configuration definition does not establish remote acceptance. A published VPN product version alone does not establish these specific associations.

## 2. Build the lineage for a rekey, not merely a count of exchanges

A rekey operation is related to the previous association and establishes a replacement. RFC 7296 discusses the explicit old Child SA reference, semantics for rekeying and possible simultaneous rekey collisions. It expects the replacement to be established before the replaced association is removed. The endpoints can initiate overlapping operations, so seeing more than one replacement proposal is not itself proof of multiple independent VPN users or a compromise.

A review worksheet should distinguish these evidence layers:

| Receipt | Narrow support | Unresolved question |
| --- | --- | --- |
| IKE SA established in administrative records | Observed control association state | Whether a given Child SA exists and forwards traffic |
| Child SA rekey request | Observed rekey proposal for identified predecessor | Response, negotiation outcome |
| Accepted, scoped matching response | Negotiation outcome in supplied evidence | Endpoint installation and relevant selectors |
| Local and peer installation observations | Replacement installed at the documented endpoints/times | Actual traffic and continuity |
| Predecessor deletion observation | Retirement record for scoped old association | Any gap, overlap or application effect |
| Independent traffic receipt | A stated data exchange or counter observation | Entire coverage interval and higher-level application outcome |

Preserve request-response association identity, the meaning of each exported operation and result, and the older/replacement identity context. A repeated message can be a retry, rather than a separate association instance. A successful response to a rekey proposal is not a receipt proving old association retirement. Conversely, retirement without an observed replacement in a truncated export is not enough to conclude that replacement did not occur. Keep the capture and export limits visible.

If both peers supplied records, align the endpoint identity context and independently review clocks. An event timestamp in one endpoint does not automatically establish ordering relative to a second endpoint's observation. Read [bounded timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/) for the separate clock question.

## 3. Why lifetime and traffic counters do not close every gap

IKEv2 rekey behavior is documented in RFC 7296 §2.8. Administrative counters or lifetime configuration can describe aspects of one association, but do not establish continuous successful transmission during that lifetime. An imported status record may describe elapsed time or byte/packet use under one implementation's accounting. Verify semantics, collection intervals, resets, direction and source before comparing counters.

An old association's final observation and a new association's first observation could cover different underlying measurement scopes. Never subtract counters across replaced instances as though they were one monotonically increasing counter. If independent records demonstrate compatible, nonoverlapping windows, retain per-window differences and uncertainty rather than assume no gap. Counter differences, when supported, still do not prove every application request succeeded. The [interface-counter discontinuity evidence reference](/writing/snmp-interface-counter-discontinuity-evidence/) develops similar comparison principles for a distinct protocol.

Suppose classroom administrative receipts show predecessor P, replacement Q, the matching accepted negotiation, local and peer installation reports and P's deletion receipt. A separate authorized traffic source supplies no observations in the intervening window. The evidence supports rekey lifecycle receipts, not continuous traffic. If traffic observations later show a successful transaction at one time, that is one bounded observation, not a reconstruction of traffic during every earlier moment.

## 4. Report mismatches without creating new operational activity

Maintain a derivative chronology with source receipt reference, source clock bounds, IKE association identity, Child pair lineage, negotiation result, independently reported local/peer installation states and predecessor deletion status. A final column records separately the relevant traffic observations. A comparison can flag overlapping candidate rekeys or missing old/new linkage for review, without presuming a specific cause.

Where the actual implementation exposes only a single generic "tunnel up" flag, the individual Child SA and directional evidence may be unavailable. Report that narrower visibility. Do not query or reconnect real endpoints, induce new rekeys, retrieve keys or use capture decryption to fill holes in this read-only review.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/ikev2-child-sa-receipts/check_sa.py)
- [Observed output](/assets/labs/ikev2-child-sa-receipts/observed-run.txt)
- [Instructions and scope](/assets/labs/ikev2-child-sa-receipts/README.md)
- [SHA-256 manifest](/assets/labs/ikev2-child-sa-receipts/SHA256SUMS)

In a disposable local directory, save the four linked files, inspect the script, and verify the three listed hashes. The script uses only the Python standard library and fixed in-memory synthetic inputs.

```sh
sha256sum --check SHA256SUMS
python3 check_sa.py
```

Actual captured stdout from CPython 3.12.16 (repeated identically):

```text
ike-only: ike-observed / rekey-request-unobserved / unobserved
proposal: ike-observed / proposal-only / unobserved
unmatched exchange: ike-observed / lineage-uncertain / unobserved
same instance label: ike-observed / lineage-uncertain / unobserved
unidentified predecessor: ike-observed / lineage-uncertain / unobserved
negotiated only: ike-observed / negotiated-install-uncertain / unobserved
local only: ike-observed / negotiated-install-uncertain / unobserved
both installed: ike-observed / both-installs-old-delete-unobserved / unobserved
retirement: ike-observed / both-installs-old-delete-observed / unobserved
traffic apart: ike-observed / both-installs-old-delete-observed / bounded-traffic-receipt
PASS 10 known-answer checks
```

The script does not use real records, credentials, networks or a running service. Matching its known answers checks the stated educational normalization and reconciliation logic, not the correctness of a vendor's implementation, a specific policy deployment or the completeness of any real evidence. The manifest verifies the listed file bytes; it is not itself proof of origin.


The worksheet assumes an examiner already normalized the old and replacement pair identities, the exchange correlation, and operation outcomes. The labels are fictional tokens, not raw protocol values. The check distinguishes a proposal-only state from accepted negotiation with uncertain installation and a fully observed classroom receipt chain. It keeps an independently stipulated traffic receipt separate. It does not reconstruct IKE wire messages, concurrent collision resolution, data-plane replay state, cryptographic validation or actual endpoint installation.

## Finding and limits

Preserve source versions, collection scope, exact receipt provenance, clock basis, association identifiers within the authorized evidence record and unresolved joins. Report specific lifecycle observations and separately establish any documented traffic claim; avoid stating that the tunnel never went down, that a user caused a disconnect, or that the configuration met a security objective when those conclusions are not supported by the supplied records.

## Sources

- IETF, [RFC 7296, Internet Key Exchange Protocol Version 2](https://www.rfc-editor.org/rfc/rfc7296.html), October 2014, §§1.2–1.4, 2.8, 2.18 and 2.21.
- IETF, [RFC 4301, Security Architecture for the Internet Protocol](https://www.rfc-editor.org/rfc/rfc4301.html), December 2005, §4.1, direction-specific association scope.

Primary documentation reviewed January 1, 2027. The only executed tests are the closed synthetic lifecycle cases.
