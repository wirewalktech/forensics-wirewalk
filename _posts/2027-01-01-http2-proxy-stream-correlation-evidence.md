---
title: 'HTTP/2 evidence: correlate proxy streams without mistaking retries for application
  effects'
seo_title: HTTP/2 Proxy Stream IDs, GOAWAY and Evidence Correlation
description: Separate HTTP/2 connection and stream identity, proxy hop mapping and
  GOAWAY processing bounds from independently confirmed application transactions.
slug: http2-proxy-stream-correlation-evidence
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/http2-proxy-stream-correlation-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Web and application evidence
- Evidence quality
tools:
- HTTP/2
- Python
- Proxy logs
platforms:
- Cross-platform
artifact_types:
- HTTP/2 stream observations
- Proxy hop mapping
- Application transaction log
- Synthetic evidence worksheet
filesystems: []
methods:
- Identifier scope comparison
- Known-answer validation
- Log correlation
level: Intermediate
use_cases:
- Defensive network evidence review
- Incident reconstruction
- Examiner training
version_scope: IETF RFC 9113 (June 2022), sections 5.1.1, 5.4, 6.8 and 8.7, reviewed
  January 1, 2027; local CPython 3.12.16 example.
execution_status: Fourteen closed synthetic worksheet assertions passed in two local
  CPython 3.12.16 executions with byte-identical transcripts; no network, protocol
  decoder, proxy or application tested.
prerequisites:
- Basic HTTP request and response semantics
- Evidence handling and authorized source scope
- Disposable local Python teaching environment
related:
- correlate-nginx-apache-application-logs
- pcap-packet-length-timestamp-coverage
- tls-certificate-path-service-identity-evidence
- http-cache-age-vary-validation-evidence
doc_id: WW-F-A-0136
content_sha256: d59ca9d9fdceed385db864d1b51f90c573412278b7bb48ca400aba93d1fd5bcb
---

A reverse proxy reports that a connection closed while three requests were active. A downstream service reports two successful transactions. The client reports an interrupted request and a later successful response. An investigator needs to determine which observed request connects to which application record without merging independent attempts or treating connection termination as proof that an operation did not occur.

HTTP/2 multiplexing makes that reconstruction different from a simple, sequential HTTP log. Each independently terminated HTTP/2 leg has its own stream namespace. A proxy may also connect to its origin using a different HTTP version. This guide describes the evidence boundary for an authorized review, not live inspection or replay of requests.

## 1. Identify the observation point before joining records

The [HTTP/2 specification, RFC 9113](https://www.rfc-editor.org/rfc/rfc9113.html), defines multiple concurrently active streams on a connection. Section 5.1.1 assigns each opened stream a 31-bit identifier, with odd numbers assigned to client-initiated streams and even numbers to server-initiated streams. Zero is reserved for connection-level control. Stream identifiers cannot be reused within the connection.

A stream number is consequently not a global request identifier. Different connections each can contain stream 3, and the same number can also occur on separate legs of one proxy. A session reconstructed from a network address pair is insufficient if addresses and ports were reused over time. Establish connection identity from the provenance actually provided by that source: a connection instance identifier and source identity, observation boundaries, endpoints, and the applicable connection-start and end evidence.

Use a scoped key such as the tuple (observation point, connection instance, stream identifier). Treat direction as additional evidence, especially when multiple sources describe frames from different endpoints. A proxy's internal correlation identifier can provide a separate mapping from an inbound request to an outbound attempt, but its semantics must be established from the software's documented logging behavior and the actual configuration.

| Record type | Bounded evidence | Required independent context |
| --- | --- | --- |
| Client transport observation | Stream on the client's connection | Connection instance and capture scope |
| Front-end proxy request record | Request recognized at the front end | Whether the identifier is assigned or merely forwarded |
| Back-end proxy attempt | A particular dispatched attempt | Explicit hop mapping and retry grouping |
| Server access log | A response or request recorded according to log policy | Server-specific logging boundaries |
| Application transaction record | Internal operation status or state change | Transaction identity, durable commit semantics and scope |

A proxy that responds from cache may have no corresponding origin request. Consult the [HTTP cache and validation evidence guide](/writing/http-cache-age-vary-validation-evidence/) for that separate question. Missing origin rows should not be interpreted before deciding whether an origin request was expected in this particular exchange.

## 2. Read transport termination at the correct scope

Section 5.4 of RFC 9113 distinguishes failures affecting a connection from those affecting a single stream. Section 6.8 describes GOAWAY, a connection-level signal. Its last-stream identifier establishes a bound on the peer-initiated streams that the sender might have processed. A stream beyond that bound has not been passed for processing by that sending endpoint under the specified semantics. A stream within the bound might have been processed, but the bound does not establish completion, success or durable application state. The direction matters: interpret which endpoint sent the GOAWAY and which peer opened the stream.

The later valid GOAWAY observation can refine the earlier bound; multiple GOAWAY frames can occur during graceful shutdown. Their direction, receive ordering and covered connection are part of the evidence. A missing GOAWAY in an incomplete capture cannot establish that none was sent.

Section 8.7 provides another narrow semantic distinction: a correctly scoped REFUSED_STREAM reset indicates the receiving endpoint refused the stream before application processing. A generic reset, cancellation, or observed timeout does not provide the same assurance. In reviewing previously observed evidence, neither signal is a reason for the examiner to repeat a transaction. The specification concerns peer behavior; the examiner still needs complete, reliable observations and independent outcome evidence.

A front-end peer's signal does not describe a distinct upstream connection. Even an authentic upstream GOAWAY cannot establish that an inbound client saw a final response. Record the exact leg to which the signal applies, then cross that boundary only using authenticated, documented linkage.

## 3. Reconcile the attempts, not only successful responses

Consider this invented sequence from an approved classroom case. These are evidence abstracts, not network capture output:

| Source | Scoped identity | Observation |
| --- | --- | --- |
| Client | Front connection F1, stream 3 | Submitted request R |
| Proxy | Front F1/3 → back B1/9 | Recorded origin attempt P1 |
| Origin peer | Back B1, GOAWAY bound 7 | B1/9 lies above bound |
| Proxy | Front F1/3 → back B2/3 | Recorded distinct attempt P2 |
| Application | Back B2/3, operation T8 | Independently recorded committed outcome |
| Client | Front F2, stream 3 | A later request, no mapping to R supplied |

The sequence supports the stipulated P1/P2 relationship through proxy mapping, and the stipulated T8 effect through independent transaction evidence. It supports no conclusion that F2/3 and F1/3 represent the same request. Matching stream numbers and a short interval are insufficient. Without a reliable proxy mapping, even the explicit origin processing information would remain unlinked to the front-end request.

Clock correction is useful for sorting candidate observations, but time proximity is not identity. Preserve source timestamps and precision and bound uncertainty; see [timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/). Where the logging system aggregates, samples or omits requests, specify that source policy rather than estimating a missing count.

## 4. Reproduce the closed worksheet

Download [lab.py](/assets/labs/http2-stream-correlation/lab.py), [README](/assets/labs/http2-stream-correlation/README.md), [recorded observations](/assets/labs/http2-stream-correlation/observations.txt), and [SHA-256 manifest](/assets/labs/http2-stream-correlation/SHA256SUMS). Save them in a disposable teaching folder and verify their digests against the manifest before execution. The script imports only the Python standard library and operates on fixed invented values. It accepts no user data and opens no connections.

```sh
python3 -I lab.py
```

Actual excerpt from the January 1 local run:

```text
reconnect: unlinked
same-number-other-leg: unlinked
explicit-hop-map: documented-cross-leg-link
goaway-above: outside-peer-processing-bound
goaway-at: possibly-processed
refused-other-stream: unrelated-signal
generic-reset: processing-unresolved
PASS 14/14 closed synthetic cases
```

The identical transcript from a second execution and the exact source file can reproduce the abstract classification. This is not a traffic generator or frame parser; the cases assume valid bound observations rather than establishing such authenticity. The exercise does not test protocol implementation behavior, logging completeness, intermediary handling, application transaction correctness or performance. Remove the teaching folder when done; no service change needs rollback.

## 5. Preserve a defensible review record

For each candidate request record, preserve its source and hash, acquisition filters, connection identity and lifecycle, the scoped stream number, direction, signal and processing bound if present, the proxy mapping, the attempt grouping and independent application outcome. Note the difference between protocol-level receipt, application acceptance, commit, and client acknowledgment. If reviewing encrypted traffic, do not assume HTTP/2 frame headers are visible from packet metadata. Use only existing authorized decrypted or application-side observations and approved procedure. Do not collect keys, replay operations, or access unauthorized traffic.

A successful reconstruction can be incomplete. Record which hop linkage remained unsupported, which processing result was only possible, and which independent transaction observation was absent. That is preferable to retroactively building a seamless but fictional sequence.

## Primary references and limitations

- IETF [RFC 9113: HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html), June 2022, sections 5.1.1, 5.4, 6.8 and 8.7.
- IETF [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), June 2022, section 9.2.2 and the request/response semantics applicable across HTTP versions.

Reviewed January 1, 2027. These specifications support protocol interpretation under the stated conditions. No actual proxy, packet trace, production application, or transaction was inspected or tested.
