---
title: 'WebSocket evidence: account for fragments, control frames and complete messages'
seo_title: 'WebSocket Evidence: Fragmentation and Message Coverage'
description: Review normalized RFC 6455 frame receipts without treating TCP packets,
  control frames or incomplete fragments as complete WebSocket application messages.
slug: websocket-fragment-message-coverage-evidence
permalink: /writing/websocket-fragment-message-coverage-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0276
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Web application evidence
- Evidence quality
tools:
- WebSocket
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Frame receipt
- Message receipt
- Connection identity
- Export coverage
filesystems: []
methods:
- Message boundary reconciliation
- Gap review
- Known-answer validation
level: Intermediate
use_cases:
- Application log reconciliation
- Incident timeline review
- Examiner training
version_scope: RFC 6455 (December 2011), sections 5.2, 5.4, 5.5 and 6.2; no negotiated
  extensions in the bounded synthetic worksheet; CPython 3.12.16.
execution_status: Thirteen closed deterministic receipt checks repeated twice identically
  in CPython 3.12.16. No actual WebSocket wire frames, sockets, TLS session, live
  application or performance measurement.
prerequisites:
- Network stream evidence
- Protocol layer boundaries
- Disposable local Python environment
related:
- tcp-sequence-space-coverage-evidence
- http2-proxy-stream-correlation-evidence
- http3-request-rejection-cancellation-evidence
content_sha256: ec46bc7009f76449ffed53031cd33f331368849bbcf54ae15c1c9a5f86f4cc0e
---

When a security analyst compares a browser-side application log with an exported network trace, a mismatch in counts may look like missing transactions. But one application message may contain several protocol fragments, and several protocol messages might accompany one business action. A transport acknowledgement is not an application acceptance receipt. A good reconstruction starts by explaining which boundary each source records.

This guide uses [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html), especially sections 5.2, 5.4, 5.5 and 6.2, to distinguish stored WebSocket frame receipts from complete data messages. It assumes previously authorized, normalized records and a known no-extension context for the classroom. It is not a frame generator, live collection procedure, browser inspector, traffic decryption or application test. The worksheet contains only made-up ordinal labels, frame kinds and lengths.

## 1. Establish separate observation scopes

RFC 6455 describes WebSocket message framing above TCP. A contiguous WebSocket frame may span multiple transport segments, and an individual transport segment may contain all or portions of several frames. Consequently packet count, byte count, frame count and complete-message count are different quantities. Our [TCP sequence coverage reference](/writing/tcp-sequence-space-coverage-evidence/) describes the transport reconstruction question, which must be settled separately before using derived frame data.

Define the authorized connection instance and direction. A proxy might establish separate transport connections against its client and server; shared endpoint labels, close times or protocol names do not establish that the two records came from the same connection. Different connection instances may use identical sequence annotations assigned by an exporter. Use source-specific identity and mapping evidence rather than a generic tuple of addresses copied from an incident note.

Review the preserved opening handshake or reliable configuration receipt for the applicable framing and extension context. If the original application session was encrypted, a lower-layer byte receipt without an already authorized, independently documented decoding source does not expose the WebSocket frame structure. This article provides no method of obtaining such decoding material. Missing handshake or extension metadata is a gap, not a guarantee of standard no-extension payload semantics.

For each source preserve its producer, export settings, filter, observation direction, timestamp origin, truncation or loss indicators and connection ownership. Keep frame receipts distinct from network bytes, library callbacks and business application events. The [HTTP/2 stream correlation guide](/writing/http2-proxy-stream-correlation-evidence/) explains another instance of why upstream and downstream identifiers need independently established mappings.

## 2. Read the message boundary from data and control structure

In the no-extension context, a single final data frame represents a complete message. A non-final text or binary start opens a message; intermediate and terminating continuation frames contribute to the same message. Its ending is determined by the final flag, not by a transport packet ending or a log row threshold. The message type is determined at its starting data frame. RFC 6455 permits control frames between fragments, so a ping or pong has a separate purpose and does not become text or binary application payload.

The classroom keeps only normalized frame kind, final flag and already-decoded application-data length; it never treats raw wire payload length as an automatically correct application-data length. Extensions can change interpretation, and the worksheet declines unknown extension semantics. It counts the lengths of supported data messages rather than attempting to reproduce message bytes. For a text message, semantic content and encoding are additional questions; a numeric length cannot establish the message's original textual content.

Consider three supplied receipts: a non-final text fragment of length three, a final ping of length five and a final continuation of length four. Under the bounded classroom assumptions, this is one seven-byte data message and one control frame. Adding all three lengths would yield twelve and overstate data-message coverage. Counting rows as messages would give three and overstate the message count. If the final continuation is missing, the receipt does not prove a completed fragmented message.

| Receipt pattern | Limited reportable observation |
| --- | --- |
| Final data start | One bounded data-message receipt |
| Complete start plus final continuation | One bounded fragmented message |
| Ping/pong within fragments | Separate control receipt, not message data |
| Continuation without recorded start | Unresolved leading coverage |
| Non-final message at end | Unresolved completion |
| Unsupported extension or missing coverage | Do not apply the bounded worksheet |

A close is a separate connection lifecycle signal. This exercise stops at such a receipt rather than making a claim about connection termination or subsequent frame validity. It validates known ping and pong lengths and final status only as review triggers. Such a mismatch in an export might reflect parser disagreement or missing context; the classroom labels are not an accusation about an endpoint.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/websocket-frame-message-receipts/lab.py)
- [Observed output](/assets/labs/websocket-frame-message-receipts/observations.txt)
- [Instructions and scope](/assets/labs/websocket-frame-message-receipts/README.md)
- [SHA-256 manifest](/assets/labs/websocket-frame-message-receipts/SHA256SUMS)

Save all four files in a disposable local teaching directory. Read the script, verify the listed hashes, and run only the supplied fixed fixture:

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

Observed stdout from CPython 3.12.16, repeated identically in two separate runs:

```text
CPython 3.12.16
single: ('bounded-complete', (7,), 0)
fragmented: ('bounded-complete', (9,), 0)
ping-between: ('bounded-complete', (7,), 1)
two-messages: ('bounded-complete', (2, 6), 0)
zero-size-message: ('bounded-complete', (0,), 0)
trailing-fragment: ('incomplete-message-receipt', (2,), 0)
gap: ('receipt-gap-or-order-review',)
unknown-extension: ('unsupported-coverage',)
unverified-coverage: ('unsupported-coverage',)
no-start: ('continuation-without-start',)
second-start: ('data-interleave-review',)
control-review: ('control-receipt-review',)
close-review: ('close-boundary-review',)
PASS 13 known-answer normalized receipt checks
```

The manifest commits the listed teaching material and observed output, not any actual incident or external artifact. The script accepts no external input and needs no network, credentials or production files. No system changes are made, so there is no operational rollback. Remove the disposable teaching copy when finished.


## 3. Read the check results without overclaiming

The fixture increments its own ordinal per retained row. A missing ordinal or reordered row stops reconstruction. These ordinals are synthetic export identifiers; RFC 6455 does not supply the worksheet's sequence counter. In a real review, establish the actual export's ordering and loss evidence before treating adjacent rows as continuous. An absent ordinal is not synonymous with transport packet loss and cannot establish its cause.

A zero-length final text frame in the fixture is represented as one zero-length data message, so a report based on total bytes alone would miss that receipt. The two-message row case has two lengths and no controls, while the fragmented three-row case has a single combined length. These are tested data structures, not actual transmissions. An incomplete trailing receipt retains the bounded earlier complete message length in its diagnostic result, and does not turn the trailing fragment into another complete message.

The script checks no wire parser, reserved flags, masking, encoding, transport stream, TLS, application delivery, negotiated extensions, or close handshake. No conclusion follows about production implementation behavior. It is deliberately limited to data and ping/pong normalized receipts in one known observation direction and one assumed complete initial boundary.

## 4. Reconcile with application and business records

Distinguish four levels in the report: transport coverage; frame representation; reconstructed complete message coverage; application receipt and outcome. A complete data message at a sender observation boundary need not be a validated application message at a receiver. A receiver's library callback need not establish a committed business action. Compare relevant authorized application receipts by documented session and request identity, processing status, reliable timestamp or source-order relationship, and downstream committed-state evidence.

Avoid matching messages solely by length and time. Many independent messages can share those fields, and any wall-clock mismatch complicates correlation. Where there is no stable correlation key, express the match as provisional and retain alternative interpretations. Where logs redact fields, preserve what redaction is known and what content cannot be compared.

For a finding, cite the original source identifiers, container and extraction provenance, decoded frame receipt span, specified connection/direction and extension scope, discarded or unresolved boundaries, separate data/control counts, and what application evidence corroborates them. For instance: “The retained normalized receipts contain two message boundaries consistent with the bounded no-extension rules; the trailing non-final message lacks completion evidence. The application log does not identify whether the second bounded message was processed.” This is stronger than treating every row as a complete user message.

**Source scope:** RFC 6455 base WebSocket framing, reviewed January 1, 2027 ET; closed CPython receipt arithmetic only. No measurements of latency, throughput, decoder correctness or actual application acceptance were made.
