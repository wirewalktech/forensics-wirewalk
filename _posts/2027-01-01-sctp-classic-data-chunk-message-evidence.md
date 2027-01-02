---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0288
title: 'SCTP evidence: reconcile classic DATA chunk receipts, associations and ordered
  message boundaries'
seo_title: 'SCTP Forensic Evidence: TSNs, Stream Sequence Numbers and DATA Fragments'
description: Reconcile normalized classic SCTP DATA metadata in a bounded closed worksheet
  without treating repeated chunks, stream numbers or transport acknowledgements as
  application delivery evidence.
slug: sctp-classic-data-chunk-message-evidence
permalink: /writing/sctp-classic-data-chunk-message-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Evidence quality
- Internet infrastructure
tools:
- SCTP
- Evidence worksheet
- Python
platforms:
- Cross-platform
artifact_types:
- Association receipt
- DATA chunk metadata
- Stream sequence number
- Message coverage
filesystems: []
methods:
- Boundary reconciliation
- Duplicate review
- Known-answer validation
level: Intermediate
use_cases:
- Network evidence review
- Telecommunications evidence training
- Incident timeline review
version_scope: RFC 9260 (June 2022) sections 1.3, 1.5.4, 3.3.1, 6.2, 6.9 and 6.10;
  normalized classic ordered DATA only, no sequence wrap or negotiated extensions;
  CPython 3.12.16.
execution_status: Thirteen closed synthetic metadata checks repeated in two local
  processes with identical output. No actual SCTP packets, traffic capture, sockets,
  payload, retransmission, checksum, or application tested.
prerequisites:
- Transport and application layer distinction
- Association and direction identity
- Disposable local Python environment
related:
- tcp-sequence-space-coverage-evidence
- pcap-packet-length-timestamp-coverage
- sip-dialog-tag-receipt-correlation-evidence
- websocket-fragment-message-coverage-evidence
content_sha256: 40cf28acf06b5dcfd8de230074341374d28db1387fa484bdef50cb4f46e180b9
---

When an authorized telecommunications or infrastructure investigator examines an exported trace, the number of Stream Control Transmission Protocol (SCTP) DATA chunk records may not match the number of reported application messages. A message can be fragmented across DATA chunks. A retransmission can repeat a transmission sequence value. Several streams coexist inside one association while the capture itself provides only a particular observation scope. Counting rows without explaining those distinctions can materially overstate or understate message coverage.

This is a deliberately limited classroom method for normalized classic SCTP DATA chunk receipts, grounded in [RFC 9260][sctp]. It provides no capture, packet construction, network exploration or operational inspection commands. An investigator would use approved, independently preserved source material and documented decoders. The fixture contains no network addresses, payload content, connected service or real event timing.

## 1. Establish association and observation identity

RFC 9260 describes an association supporting multiple unidirectional streams. It also permits multihoming, where transport addresses used by endpoints may vary while the association remains relevant. A network tuple is consequently not enough in every case to establish association identity. Connections or association restarts can reuse familiar addresses and ports.

Start with an independently established association identity and direction; retain the authorized exporter, observation point, source archive identity, decode version, applicable association lifecycle records, capture filter and coverage interval. If available, preserve verification-tag context and appropriate association-establishment receipts without treating a single numeric tag as an infallible identity. A short trace missing association context or changes in address/path requires that limitation to remain visible.

Keep the SCTP-level observation separate from underlying packet capture metadata, IP-layer coverage and the application protocol. A retransmission might appear twice in an export because of actual repeated transport behavior, overlapping observation points or a duplicated export. The source evidence is necessary to distinguish them. The worksheet uses an already assigned association label and direction; it cannot establish either from raw network bytes.

## 2. Distinguish TSN from stream sequence identity

Section 1.5.4 explains that a Transmission Sequence Number (TSN) is associated with each user data fragment or unfragmented message carried in a DATA chunk. It operates independently of the Stream Sequence Number (SSN). The SSN for ordered messages concerns sequencing within a stream. Section 3.3.1 identifies stream ID, SSN, beginning and ending bits, and the user-data portion of a classic DATA chunk. The ordered stream identity and direction matter; the same SSN can appear in another stream or direction. TSN is not by itself a worldwide or enduring message identifier.

In classic DATA fragmentation, section 6.9 gives sequential TSNs to fragments of the same user message, with the same SSN in those fragments. Its B/E flag combinations distinguish the first, interior, final, and complete unfragmented cases. For this classroom, the fixture has no sequence wrap, only ordered messages in classic DATA chunks and a short bounded observation epoch. It does not accept [I-DATA interleaving under RFC 8260](https://www.rfc-editor.org/rfc/rfc8260.html), partial reliability operation, unordered delivery or stream resets. Do not extend the worksheet to those cases without a separate protocol-aware method.

| Evidence unit | Limited information conveyed |
| --- | --- |
| Packet receipt | One observed transport-layer packet, possibly holding several chunks |
| Classic DATA chunk | One fragment or unfragmented SCTP user-data receipt |
| Ordered stream message | Boundary reconstructed from appropriate scoped chunk evidence |
| Transport acknowledgement | Receiver-side SCTP-level TSN acknowledgement under its protocol semantics |
| Application event | Separately observed and correlated application processing receipt |

Chunk length, captured packet length and user-data length are not interchangeable. The fixture supplies normalized user-data lengths directly. It does not parse SCTP headers, check padding, compute checksums, inspect payloads or decide that the supplied length field is faithful.

## 3. Review duplicates and gaps before summarizing coverage

The local worksheet groups candidate metadata by an association-direction-stream-SSN identity and indexes DATA metadata by association, direction and TSN. It keeps a distinct count of repeated identical metadata receipts and flags contradictory metadata for the same scoped TSN. Identical metadata is not proof that retransmitted payload bytes are identical because the candidate does not have payload bytes. Content identity, capture-source overlap and retransmission interpretation need separate review.

A bounded message is represented by one beginning and one ending marker, appropriately placed through one or more consecutive classic DATA TSNs. The fixture uses two fragments labeled 10 and 11, carrying six and four user-data octets. When both receipts are available in the declared fictional association and direction, the classroom can account for one ten-octet metadata-defined candidate message. A repeated copy of TSN 10 adds another observation, not another six octets to that candidate. With only the ending receipt, or with a missing intermediate TSN, the candidate remains incomplete.

A second stream with the same SSN and its own complete DATA chunk is a separate candidate. The identical TSN in another association or opposite direction is also separate. The script detects conflicting metadata that places a TSN into different stream groups and marks both affected groups conflicting. Its integer order assumes a non-wrapping TSN segment with unique ordered SSN identity in the bounded scope. Sequence rollover, stream resetting and unknown association boundaries require an independently established extended identity. A conflicting grouping is not an allegation that a packet was deliberately altered.

## Reproduce the closed classroom exercise

- [Fixed teaching script](/assets/labs/sctp-classic-data-receipts/lab.py)
- [Observed execution transcript](/assets/labs/sctp-classic-data-receipts/observations.txt)
- [Scope, prerequisites and verification](/assets/labs/sctp-classic-data-receipts/README.md)
- [SHA-256 integrity manifest](/assets/labs/sctp-classic-data-receipts/SHA256SUMS)

Save the four files in a disposable directory. Review the code and the scope first; verify the supplied digests with an approved SHA-256 utility (on a Linux teaching host, `sha256sum -c SHA256SUMS`). Run `python lab.py` in the documented environment with CPython 3.12.16 and its standard library. The script has no external inputs or network operations. It does not modify the fixtures or any evidence. A failed assertion is a review signal, not permission to repair evidence or substitute a convenient result.

Thirteen observed checks cover complete fragments, reversed order, a duplicate metadata observation, stream separation, missing boundaries, TSN gaps, inconsistent metadata and placements, association and direction separation, a complete single chunk and an impossible repeated message boundary in the bounded scope. The synthetic receipt processing is deterministic and was repeated in two separate Python processes.

## 4. Do not mistake acknowledgment for application processing

Section 6.2 describes acknowledgement of received DATA TSNs with cumulative and gap information. Those are transport-level receipts. Section 6.9 distinguishes reassembly, potential stream reordering and final dispatch. An acknowledgement for some DATA chunks cannot establish that an application parsed a complete user message, accepted its contents, executed a business action or saved an authoritative record.

If a separate source is available under the investigation's authorization, identify an application-level transaction or message receipt and independently document the mapping between that source and the transport event. Shared timestamps or stream labels alone do not supply such a correspondence. Preserve uncertain ordering, clock quality, dropped capture data and ambiguous associations. The [packet capture coverage reference](/writing/pcap-packet-length-timestamp-coverage/) and [TCP sequence-space evidence guide](/writing/tcp-sequence-space-coverage-evidence/) describe other layer-specific limits relevant to a wider network reconstruction.

## Primary documentation and limitations

- [RFC 9260, Stream Control Transmission Protocol][sctp], June 2022: definitions and §1.5.4, DATA structure (§3.3.1), §6.2, fragmentation and bundling (§6.9–6.10).

The standard was checked January 1, 2027. The worksheet does not decode packets, evaluate SCTP endpoint behavior or negotiated options, reconstruct actual message content, validate real associations, prove packet receipt or establish application delivery. It is an independently repeatable accounting method for the named synthetic metadata scope, not a wire parser or live protocol test.

[sctp]: https://www.rfc-editor.org/rfc/rfc9260.html
