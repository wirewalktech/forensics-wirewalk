---
title: 'HTTP/3 request evidence: distinguish rejected streams, cancelled responses
  and application effects'
seo_title: 'HTTP/3 Forensics: Request Rejection and Cancellation'
description: Qualify HTTP/3 endpoint request outcomes separately from application
  effects using sixteen normalized offline receipt checks.
slug: http3-request-rejection-cancellation-evidence
permalink: /writing/http3-request-rejection-cancellation-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0200
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Web evidence
- Evidence quality
- Incident response
tools:
- HTTP/3
- QUIC
- Python
platforms:
- Cross-platform
artifact_types:
- HTTP/3 request stream
- Endpoint error receipt
- Response completeness
- Application commit receipt
- Correlation key
filesystems: []
methods:
- Receipt correlation
- Protocol-scope assessment
- Known-answer comparison
level: Intermediate
use_cases:
- Authorized web-service evidence review
- Request-outcome reconciliation
- Examiner training
version_scope: RFC 9114 (June 2022), §§4.1, 4.1.1 and 6.1; RFC 9000 (May 2021), stream
  type and ID definitions. CPython 3.12.16 offline.
execution_status: Sixteen fixed synthetic receipt and identity checks executed twice
  with identical output. No actual HTTP/3 or QUIC connection, native implementation,
  packet payload, request replay or server tested.
prerequisites:
- HTTP request/response fundamentals
- Authorized preserved endpoint and application logs
- Disposable Python directory
related:
- quic-connection-path-evidence
- http2-proxy-stream-correlation-evidence
- correlate-nginx-apache-application-logs
- tcp-sequence-space-coverage-evidence
content_sha256: a50d0b91df04e4c0005324544b0b24ad2d06107eaa893c6acd557fb05d5ce600
---

A web service record shows that an HTTP/3 client cancelled its request before receiving a complete response. An incident review treats the action as unexecuted. This can be wrong: cancellation of a stream is not necessarily cancellation or rollback of application-side work. On the other hand, certain specifically documented server rejections carry a stronger protocol-level statement about whether the application started processing that request. The examiner needs to distinguish the meaning of the endpoint's receipt from independently demonstrated application outcome.

This guide builds on [QUIC connection path evidence](/writing/quic-connection-path-evidence/) and [HTTP/2 proxy correlation](/writing/http2-proxy-stream-correlation-evidence/). It focuses on the particular request rejection and cancellation semantics of HTTP/3. It concerns already authorized preserved endpoint records, never traffic decryption, active routing inspection or replay.

## Determine the source and request identity

HTTP/3 maps HTTP messages onto QUIC. According to [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html), a client-initiated bidirectional request stream carries a request and its response. Unidirectional streams may carry HTTP control or other functions; their appearance does not imply an additional user request. The [QUIC transport specification](https://www.rfc-editor.org/rfc/rfc9000.html) defines stream IDs and their locally meaningful roles. The same numerical stream ID from another connection is a different scope. A client-to-edge connection is not necessarily the edge-to-origin connection through which a service was reached.

In a preserved authorized export, document the observed endpoint, role, layer, connection reference and request-stream reference, including whether these are actual protocol fields or software-generated labels. If a proxy translated HTTP/3 to HTTP/2 or another protocol, the downstream stream identity cannot be presumed equal to the upstream identity. Link the transaction using trustworthy correlation receipts from each hop, and preserve ambiguity where two requests could share a derived log key.

| Evidence object | Interpretation boundary |
| --- | --- |
| Connection plus request-stream reference | Scope of the exchange at one observed endpoint |
| Client or server stream cancellation code | Endpoint's protocol-level reported state |
| Complete response receipt | Evidence that a response was received or emitted, as observed by that endpoint |
| Application processing log | Evidence of some reported application action, not necessarily a durable result |
| Separately linked durable-effect receipt | Support for a stated application effect, independent of stream termination |

The endpoint log must identify direction and semantics accurately. A generic dashboard status such as reset, disconnect or aborted could represent multiple protocol conditions or a transform-specific grouping. Do not map it to an exact HTTP/3 code without data documenting that mapping.

## Separate rejection from cancellation

RFC 9114 §4.1.1 differentiates a server rejecting a request without initiating application processing from cancellation after the possibility of processing. The specification associates H3_REQUEST_REJECTED with no application processing and prohibits servers from using that rejection code for requests that were partially or fully processed. The threshold is not simply the presence of a complete request body: transferring request data to a higher layer capable of acting is enough to count as processing for this purpose.

A validated server-side rejection receipt under the standard therefore supports a narrower statement than just finding no response: the endpoint reports rejection before application processing. It is not independent proof that no other request, retry, duplicate or concurrent service action affected the same workflow. If other trustworthy evidence shows that the supposed identical request was passed to application processing, report a contradiction. Revisit source identity, direction, scope and software behavior rather than choosing the convenient source.

The cancellation code H3_REQUEST_CANCELLED does not provide the same no-processing guarantee. Client cancellation can simply show that the response was no longer needed; a server cancelling an incomplete response might have already performed part of its work. RFC 9114 also permits complete responses before the complete request body has been received in applicable circumstances. Consequently, completion of one stream direction does not imply receipt of every byte in the other.

A complete response that was received before later cancellation is also different from a partial response that ended. Retain response completeness and observation direction explicitly. A response can acknowledge, reject or report the result of an operation without certifying a particular persistence policy. Determine any durable effect from separately linked application or datastore records. Never interpret a cancellation receipt as a directive to repeat a real request for forensic verification.

## Reconcile independent receipt types

Consider an invented three-step workflow: endpoint receipt A indicates client cancellation, application receipt B records that the operation was submitted for processing, and datastore receipt C records a completed effect linked to the same request identity. If identity linkage and all three sources are established, the incident report should preserve the cancellation while qualifying the independently reported outcome. The cancellation alone would have been insufficient.

If there is only A, the correct application outcome is unknown. If B exists but C is unlinked, the processing report is not proof of the disputed durable result. If A instead reports a verified server rejection and B is securely linked to the same request, there is a contradiction with the protocol's intended rejection semantics. Evidence normalization should not erase that contradiction.

Preserve raw log records, documented log mapping, endpoint role, exact versions, timestamp basis, scope of retained records, potential gaps, and transformations performed in creating a joined view. The join needs its own provenance; a shared integer or nearby timestamps do not safely resolve connection- or proxy-scoped IDs. Where transport and application clock uncertainty matters, qualify it using the [timestamp normalization reference](/writing/normalize-timestamps-without-inventing-a-timeline/).

## Offline receipt exercise

- [Teaching script](/assets/labs/http3-request-receipts/check.py)
- [Observed execution](/assets/labs/http3-request-receipts/observed-run.txt)
- [Fixture scope and run procedure](/assets/labs/http3-request-receipts/README.md)
- [SHA-256 manifest](/assets/labs/http3-request-receipts/SHA256SUMS)

Download the four files to a disposable local directory. Inspect the program, verify hashes using its manifest, then repeat its fixed receipt checks with Python 3.12.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

This program intentionally uses normalized fictional receipts and independent booleans for evidence that an application commit was reported and whether its correlation was separately established. It does not infer a commit from a response, rejection or stream reset. It detects stipulated contradictions in normalized rejection receipts (including an incompatible complete response) as flags for review, not proof of native protocol violations. A rejection with an unlinked commit receipt remains unresolved rather than establishing contradiction. Two fictional connections with the same stream number are explicitly different keys.

Observed output:

```text
rejection: server-rejection-reported
rejection-and-processing: contradictory-rejection
rejection-and-response: contradictory-rejection
rejection-unlinked-commit: rejection-unlinked-commit
client-cancel: cancelled-effect-unverified
server-cancel: cancelled-effect-unverified
complete-response: response-observed-effect-unverified
complete-then-cancel: response-observed-effect-unverified
linked-commit: linked-commit-receipt
unlinked-commit: unlinked-commit-receipt
cancel-with-commit: linked-commit-receipt
processing: processing-observed-effect-unverified
unknown-source: request-scope-unverified
nonrequest-stream: request-scope-unverified
no-receipt: insufficient-receipts
equal stream number, different connection: distinct keys
PASS 16 known-answer checks
```

This is not an HTTP/3 state machine, error-code decoder, conformance test or native runtime exercise. It does not send or replay any request.

## Findings and limits

A bounded finding distinguishes the observed endpoint's report, response completeness, corroborated application processing, and separately evidenced effect. Identify each connection-scoped request key and any uncertain or contradictory joins. A transport event cannot establish a user's intent, identity or authorization; an application receipt cannot validate statements about other unexamined requests. Preserve incomplete and unknown outcomes as such. Use the evidence to improve incident-record quality, not to change network behavior.

## References

- IETF, [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html), June 2022, §§4.1, 4.1.1, 6.1.
- IETF, [RFC 9000, QUIC: A UDP-Based Multiplexed and Secure Transport](https://www.rfc-editor.org/rfc/rfc9000.html), May 2021, §2.1, stream types and identifiers.

Primary protocol text reviewed January 1, 2027. No real endpoint, application or network behavior tested.
