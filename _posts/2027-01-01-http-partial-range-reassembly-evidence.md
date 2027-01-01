---
title: 'HTTP partial response evidence: qualify byte ranges before assembling a representation'
seo_title: 'HTTP Range Forensics: Partial Content and Byte Coverage'
description: Apply strong-validator, content-encoding and interval checks to HTTP
  partial-response evidence with a 19-case offline fixture.
slug: http-partial-range-reassembly-evidence
permalink: /writing/http-partial-range-reassembly-evidence/
date: '2027-01-01T14:20:33-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:33-05:00'
version: '1.0'
doc_id: WW-F-A-0176
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Web evidence
- Evidence quality
- Evidence preservation
tools:
- HTTP
- Python
platforms:
- Cross-platform
artifact_types:
- Partial-response body
- Content-Range field
- Representation validator
- Derived byte sequence
filesystems: []
methods:
- Interval coverage review
- Representation identity reconciliation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Authorized response evidence review
- Examiner training
- Technical reporting
version_scope: RFC 9110 (June 2022), sections 8.8, 14 and 15.3.7; CPython 3.12.16
  offline. Fixed single-part known-total classroom representation only.
execution_status: Nineteen known-answer in-memory cases passed; no HTTP client, server,
  cache, capture, decoder, production traffic or case examined.
prerequisites:
- HTTP response basics
- Byte offsets and hashing
- Disposable Python environment
related:
- http-cache-age-vary-validation-evidence
- http2-proxy-stream-correlation-evidence
- pcap-packet-length-timestamp-coverage
- forensic-finding-reproduction-record
content_sha256: 1dc99d9887ee2f85b7cea3a6a4f7cdca0856d9ca6ee8eee767a0599a27b23058
---

An authorized export may contain several captured HTTP partial responses for the same document. A reviewer who concatenates the bodies in capture order may duplicate bytes, miss a gap, or assemble content from two revisions. Even a file whose final byte count looks right can be wrong if its intervals do not identify the same selected representation.

The aim of this reference is to qualify a **derived byte-coverage claim** from already preserved response components. It does not obtain data from servers, recover protected material, or supply a packet extraction or HTTP client recipe. The reference is based on [RFC 9110, June 2022, §§8.8, 14.1.2, 14.4, 15.3.7](https://www.rfc-editor.org/rfc/rfc9110.html). It is distinct from [HTTP cache Age and Vary evidence](/writing/http-cache-age-vary-validation-evidence/) and [HTTP/2 stream correlation](/writing/http2-proxy-stream-correlation-evidence/): those concern cache behavior and multiplexed request identity.

## 1. Establish what one component represents

Capturing fragments without authorization or reconstructing another person's traffic is outside this reference. For a previously authorized, preserved collection, identify the evidence source and the parser or exporting system that produced each response component. Record whether the object represents raw transport, HTTP message content, dechunked message content, content-decoded bytes, a single multipart component, or an application-exported file. Those are different representations.

The RFC's byte-range positions are zero-based with an inclusive last position. A response described by `Content-Range: bytes 0-3/8` identifies four bytes of a selected representation whose total length is eight. `bytes 4-7/8` identifies the other four. The length after the slash refers to the complete selected representation if known, not necessarily the current message body's length.

| Field or observation | Interpretation in an authorized export | Evidence limit |
| --- | --- | --- |
| Status 206 | Server is returning one or more partial representation components | Does not establish that all representation bytes were received |
| Content-Range | The selected unit, inclusive extent and total where known | Requested Range and returned range can differ |
| Strong ETag | Server validator for the selected representation, used with its resource context | Is not necessarily a cryptographic digest |
| Content-Encoding | Coding of representation data | Offsets apply to encoded bytes, not automatically to decoded bytes |
| Multipart component range | Extent for the particular enclosed body part | Multipart boundary bytes are not representation bytes |
| Observed body length | Payload bytes retained by the evidence source | Packet loss, truncation and transformation may have changed available bytes |

[Section 14.1.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-14.1.2) defines byte positions against the coded sequence where a representation has content coding applied. A tool that silently decompresses responses can therefore present convenient text but lose the byte coordinates needed for this purpose. Preserve the coded sequence if that is the relevant authorized artifact; treat any content-decoded output as a documented separate derivative.

## 2. Match representation identity before positions

[Section 15.3.7.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.7.3) allows a client to combine multiple partial responses of a target resource sharing a strong validator. An evaluator cannot replace this requirement with a common filename, visible URL fragment, similar timestamps, or equally sized bodies. Establish source resource identity, selected variant and strong validator across the relevant response components. An ETag is opaque and should not be interpreted as a hash unless the source has separately documented an exact hash procedure.

A changed validator, content coding or variant can make two apparently adjacent intervals incompatible. Weak validators convey a weaker equivalence than the byte identity needed to combine these components. A missing validator is a limitation rather than an invitation to assume consistency. Keep distinct source identities even if two servers use identical-looking tags. Account for intermediary response behavior and the effective endpoint from which the preserved response was selected.

This guide's classroom policy uses a narrow subset: single-part ranges with a known total, ASCII strong-tag syntax limited to simple fixture tokens, a fictional exact resource identity and an explicit normalized coding label. The model declines incomplete or unsupported forms rather than attempting permissive repair.

## 3. Reconcile interval coverage

Use an interval ledger separate from the original captured data.

| Component ID | Resource and variant | Validator | Inclusive positions | Available bytes | Review |
| --- | --- | --- | --- | --- | --- |
| A | Fixture object A, identity | rev-1 (strong) | 0–3 / 8 | abcd | 4 expected, 4 present |
| B | Fixture object A, identity | rev-1 (strong) | 4–7 / 8 | efgh | 4 expected, 4 present |
| C | Fixture object A, identity | rev-1 (strong) | 2–5 / 8 | cdef | Overlap agrees with A and B |
| D | Fixture object A, identity | rev-2 (strong) | 4–7 / 8 | efgh | Incompatible validator |

The values are invented. A and B provide complete coverage 0–7; uniquely position C, if also present, without appending its bytes afresh. D is incompatible with A regardless of its visible byte equality with B. It may be a different generation.

For each admitted component, validate start and end ordering, the declared total, and the body length against the declared interval. Flag contradictory total lengths for review. Build a set of byte positions with known values and count only distinct positions. Require equal bytes within every shared position. Do not prefer “newest” silently in an overlap conflict; preserve and investigate both source interpretations.

A complete known interval can be hashed as a derived byte sequence. A partial interval must retain its range and holes rather than pad the missing bytes with zeros and label the output whole. If a known total is unavailable, the classroom method stops; a more complete implementation may handle other valid protocol cases under a separately documented procedure.

## 4. Closed local lab and observed checks

The companion is a Python standard-library exercise using fixed in-memory bytes. It performs no network access and does not read any evidence file, interpret a real HTTP message, execute requests, or decode compression. It cannot accept input from another location.

- [check_ranges.py](/assets/labs/http-range-reassembly/check_ranges.py)
- [observed-run.txt](/assets/labs/http-range-reassembly/observed-run.txt)
- [README.md](/assets/labs/http-range-reassembly/README.md)
- [SHA256SUMS](/assets/labs/http-range-reassembly/SHA256SUMS)

Download and verify the listed hashes in a new disposable directory, inspect the script, then execute:

```sh
python3 check_ranges.py
```

The script checks 19 explicit cases including reordered intervals, identical overlap, missing extent, conflicting bytes, representation mismatches and malformed declarations. It deliberately constrains the total to at most 64 bytes, allocates no unbounded structure from external input and computes a digest only when known coverage equals the declared length.

Actual selected output using CPython 3.12.16:

```text
reverse order: complete-coverage
same overlap: complete-coverage
hole: partial-coverage
weak tag: validator-unproven
changed tag: representation-mismatch
unknown total: unsupported-range
short body: invalid-extent
conflicting overlap: overlap-conflict
combined synthetic bytes SHA-256: 9c56cc51b374c3ba189210d5b6d4bf57790d351c96c47c02190ecf1e430635ab
PASS 19 known-answer cases
```

This fixture digest belongs to the invented eight bytes abcdefgh. It is not a server ETag, a remote object identity, or a measured production artifact.

## 5. Handle representations the exercise excludes

A 206 response may be multipart; use each part's Content-Range rather than infer its placement from order. A 416 response may describe an unsatisfiable range and representation size but is not a substitute for the missing bytes. A prematurely terminated body, uncertain parser representation or missing header fields requires a different acquisition qualification. [Sections 14.4 and 15.3.7.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.7.2) describe the relevant message rules. Do not treat this teaching script as a compliant HTTP parser.

A production case may also have encrypted transport, data omitted by capture policy, retransmission, request retries or time-varying server state. Those questions must be addressed with duly authorized material and tool-specific evidence. A packet-level record and an application-level body can have different coverage; see [packet capture evidence coverage](/writing/pcap-packet-length-timestamp-coverage/). Request and connection identifiers alone are not object identifiers.

## 6. Record a reproducible conclusion

An examiner can retain a component table with protected resource identifiers, the original capture or export digest, parser and version, each admitted range, coding and validator evidence, expected and observed byte lengths, duplicate/overlap outcomes, excluded components, missing positions and the resulting digest when complete. An independent reviewer should compare both coverage and the derived sequence against the source references.

State the conclusion narrowly: “For these received components sharing the recorded resource selection and validator, all eight declared positions in this fictional representation were supported and overlapping bytes agreed.” Do not extend it to a guarantee that a user downloaded a whole object, that a person accessed a particular document, that the origin was authentic, or that the captured response is the one in an actual dispute. This experiment measured deterministic local classification only. No HTTP server, client, cache, network or evidence collection was operated.
