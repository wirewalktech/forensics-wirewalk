---
title: 'TCP sequence-space evidence: distinguish control positions, wraparound and
  retained payload'
seo_title: 'TCP Forensics: Sequence Wrap and Payload Coverage'
description: Review TCP sequence coordinates without counting SYN, FIN or retransmitted
  data as new payload, using a 16-case offline arithmetic fixture.
slug: tcp-sequence-space-coverage-evidence
permalink: /writing/tcp-sequence-space-coverage-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0188
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Evidence quality
- Evidence methods
- Tool validation
tools:
- TCP
- Python
platforms:
- Cross-platform
artifact_types:
- TCP sequence metadata
- Retained segment payload
- Derived coverage ledger
filesystems: []
methods:
- Sequence-coordinate review
- Known-answer fixture validation
- Coverage assessment
level: Intermediate
use_cases:
- Authorized network evidence review
- Examiner training
- Defensive monitoring
version_scope: RFC 9293 (August 2022), §3.4 and §3.4.1; CPython 3.12.16, fixed 16-position
  classroom interval.
execution_status: Sixteen known-answer arithmetic checks passed twice with byte-identical
  output. No capture reader, TCP implementation, packet transmission, remote access,
  application or live network exercised.
prerequisites:
- TCP header basics
- Authorized preserved evidence
- Disposable Python environment
related:
- pcap-packet-length-timestamp-coverage
- wireshark-display-filter-export-evidence
- http2-proxy-stream-correlation-evidence
- http-partial-range-reassembly-evidence
content_sha256: 6f4a4ccb33c6962964ab733860a3dec5ab441da2889c3cffab922fb34fbba9e9
---

The sequence numbers displayed by a TCP analyzer are coordinates within a finite numbering system, not global counters of messages or bytes observed by an evidence collector. If a review counts every segment's payload length, it can count a repeat transmission twice. If a review subtracts raw acknowledgment or sequence numbers as ordinary signed integers, it can obtain a negative result when the 32-bit sequence space wraps. If a review equates every occupied TCP sequence position with a retained application byte, it can accidentally count connection lifecycle controls as data.

The narrow task here is to assess an already authorized, preserved segment-metadata export. The accompanying offline exercise uses fixed invented byte strings, not captured traffic, and performs no networking. It supplements the [packet capture evidence guide](/writing/pcap-packet-length-timestamp-coverage/) and is not a TCP stack, recovery utility, traffic monitoring tool or substitute for an authorized examiner.

## 1. Establish the coordinate system and one sending direction

[RFC 9293, §3.4](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.4) defines a finite TCP sequence space of 0 through 2³²−1. Sequence arithmetic is modulo 2³², and an acknowledgment value conventionally denotes the next sequence number expected from the relevant sending direction. Each direction has its own sequence space. A recorded acknowledgment in a reverse-direction segment is therefore not simply another observation of that segment's forward-direction sequence position.

For a scoped review, separately establish protocol family, transport endpoints and connection instance (including opening/closing observations where available), direction, observation point and evidence interval. A repeated address/port combination can belong to a different connection lifetime. A capture without opening segments may leave the initial sequence anchor unknown. Multiple observation points introduce both duplication and capture-time differences.

Determine whether the evidence export preserves the actual on-wire sequence number or a display-relative coordinate supplied by the analysis tool. Preserve the original export configuration and, where authorized, original segment bytes. Do not silently mix relative and raw coordinates or splice two files merely because their displayed counters begin at zero.

## 2. Count payload separately from sequence positions

The RFC's sequence length includes both payload octets and the SYN and FIN controls when present. A SYN occupies a position before the first payload byte, and a FIN occupies a position after the last payload byte. A segment containing only an acknowledgment can carry no payload and occupy no sequence positions; the acknowledgment itself refers to the other direction.

| Invented segment at anchor-relative position | Payload length | Sequence positions consumed | Interpretation |
| --- | ---: | ---: | --- |
| SYN at position 0 | 0 | 1 | Opening control, not a captured data byte |
| Data at position 1 | 4 | 4 | Four payload positions, 1–4 |
| Data at position 5 | 2 | 2 | Two payload positions, 5–6 |
| FIN at position 7 | 0 | 1 | Closing control, not a captured data byte |

Six payload positions and eight sequence positions are supported by this ledger, not eight bytes of application content. A sequence-position jump may represent a gap in captured payload, control occupancy or uncertainty about the connection anchor. Only genuinely retained payload bytes support a claim about byte content. Acknowledgments can support a statement about reported receiver sequence progress without proving that this collector retained those bytes or that the application read them.

## 3. Wraparound is not a time reversal

For the toy interval, fix the known anchor at 4,294,967,292, i.e. 2³²−4. The raw sequence values 4,294,967,293 and 1 have anchor-relative offsets 1 and 5. The four-byte invented segment starting at the first value crosses through raw zero. The next expected raw coordinate after its four occupied positions is 1.

The worksheet extracts an offset by subtracting the anchor and taking the result modulo 2³². It admits only offsets within a predeclared sixteen-position interval. This works for this closed fixture because connection, direction, anchor and narrow interval are given, and the interval cannot encompass an entire wrap period. It is not a general strategy for reconstructing long-running connections, deciding chronological order from ambiguous captures, tracking multiple wraps, or inferring an initial sequence from incomplete observations.

| Evidence question | Useful record | Limit |
| --- | --- | --- |
| Could two fragments overlap? | Same direction, established sequence anchor, payload span | Common raw value alone does not prove same lifetime |
| Is a repeated span identical? | Retained bytes at matching positions | Agreement does not establish the cause of repeated observation |
| Is there a gap? | Declared candidate interval and distinct present data coordinates | Cannot conclude no transmission occurred |
| Has progress been acknowledged? | Reverse-direction ACK and valid connection context | Not independent proof of payload retained or application receipt |

Keep conflicting bytes at overlapping positions as conflicting observations. The toy method refuses to reconcile them. A real analyzer's retransmission or overlap policy and any normalization choices are part of its declared scope, not an authority to rewrite the original evidence.

## 4. Reproduce the bounded arithmetic exercise

- [Teaching script](/assets/labs/tcp-sequence-space/check_sequence.py)
- [Observed output](/assets/labs/tcp-sequence-space/observed-run.txt)
- [Instructions and scope](/assets/labs/tcp-sequence-space/README.md)
- [SHA-256 manifest](/assets/labs/tcp-sequence-space/SHA256SUMS)

In a disposable local directory, save the four files, inspect the script and check the three listed hashes. Run only the included closed fixture with Python 3.12:

```sh
sha256sum --check SHA256SUMS
python3 check_sequence.py
```

The script accepts no external path or command-line input; its invented segments are declared in source. It verifies opening/closing controls, empty payload, wraparound, identical and contradictory overlaps, reorder independence and explicit rejection of coordinates outside the fixture interval. It does not parse packets, evaluate the TCP state machine, validate checksums, infer missing bytes or determine retransmission intent.

Observed selected output:

```text
syn occupies position: (0, 1, ())
wrapped payload: (1, 5, (1, 2, 3, 4))
wrapped continuation: (5, 7, (5, 6))
fin occupies position: (7, 8, ())
next after wrap: 1
repeat payload: ((5, 6), 2)
conflict: conflicting-overlap
PASS 16 known-answer checks
```

The returned tuple comprises the beginning and exclusive end of the occupied span and the retained payload positions. The duplicate count refers to matched byte observations in the toy input, not network retransmission metrics.

## 5. Record the actual conclusion at its narrowest scope

A reviewer should be able to reproduce the mapping from each source record to the normalized coordinate ledger: capture hash, capture and export tool version, qualified connection identifier, direction, coordinate convention, anchor evidence, header/payload length fields, truncation, overlap results, missing ranges and any independent ACK observation. Record which spans are unsupported and which source records were excluded. Never derive missing payload by padding an unobserved interval and presenting it as a captured sequence.

An appropriate conclusion is that the admitted fictional segments support six distinct retained data coordinates within the stated eight occupied sequence positions. The exact same arithmetic does not establish message count, user identity, request content, service operation, transport authenticity or complete traffic capture. Layered application interpretation requires its own authorization, source preservation, parser validation and coverage assessment.

## References

- IETF, [RFC 9293 (August 2022), Transmission Control Protocol, §3.4](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.4).
- IETF, [RFC 9293, §3.4.1, Initial Sequence Number Selection](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.4.1).

Both sections were checked against the primary RFC text on January 1, 2027. The local result is arithmetic validation only; no TCP implementation or real evidence was tested.
