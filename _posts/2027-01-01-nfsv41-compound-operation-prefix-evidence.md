---
title: 'NFSv4.1 COMPOUND evidence: reconstruct evaluated operations without assuming rollback'
seo_title: 'NFSv4.1 COMPOUND Forensics: Ordered Result Boundaries'
description: Reconcile an authorized NFSv4.1 request and result array, distinguish completed
  prefixes from unknown effects, and test eleven closed cases.
slug: nfsv41-compound-operation-prefix-evidence
permalink: /writing/nfsv41-compound-operation-prefix-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0215
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Network storage
- Evidence quality
- Incident response
tools:
- NFSv4.1
- RPC
- Python
platforms:
- Cross-platform
- Linux
- Unix
artifact_types:
- COMPOUND request
- Result array
- Session scope
- Operation status
filesystems: []
methods:
- Ordinal response reconciliation
- Known-answer comparison
- Coverage assessment
level: Advanced
use_cases:
- Authorized storage incident reconstruction
- Storage transaction evidence review
- Examiner training
version_scope: IETF RFC 8881 (August 2020), §§2.3, 16.2; NFS version 4 minor version 1 only.
  CPython 3.12.16 classroom model.
execution_status: 11 closed known-answer checks executed twice with matching output. No native
  NFS server, protocol parsing, packets, operation execution, identity attribution, durability
  or actual file state tested.
prerequisites:
- Read-only access to preserved decoded RPC records
- NFSv4.1 session concepts
- Disposable Python directory
related:
- nfsv41-filehandle-change-attribute-evidence
- tcp-sequence-space-coverage-evidence
- pcap-packet-length-timestamp-coverage
- forensic-finding-reproduction-record
content_sha256: 80324fdd434a383c42f7c06aac7e0b974ee514bf26d8b885ff96878357b09fff
---

An authorized file-service incident review contains one NFSv4.1 COMPOUND request and a response marked with a failing status. A summary states that none of the operations succeeded. That is not what the protocol necessarily says. Another summary counts every requested operation as completed because the request was decoded successfully. That is equally unsupported. Before evaluating a possible change to a file or namespace, the examiner needs the precise evaluated prefix, the outcome of each position, and separate evidence for actual file state.

This guide addresses reconstruction from already preserved and lawfully supplied decoded records. It does not cover generating RPC requests, access to shares, replaying operations, or using network traces to obtain access. The protocol model is anchored in the v4.1 specification and is distinct from the earlier guide to [filehandle and change-attribute interpretation](/writing/nfsv41-filehandle-change-attribute-evidence/).

## An ordered list, not a transaction

NFSv4.1 groups individual operations within the COMPOUND RPC procedure. [RFC 8881, section 2.3](https://www.rfc-editor.org/rfc/rfc8881.html#section-2.3) describes the evaluation order and explicitly removes any general guarantee of atomic execution. Section 16.2 describes processing and the structure of the results. In the ordinary response, the server advances through the requested operations until an operation returns failure or all have succeeded. The reply carries results for the evaluated operations.

This creates three meaningful positions: successful operation results, the first failing operation, and the suffix that was not evaluated because of that failure. They are not interchangeable. A single request has no general rollback promise. A result reporting successful status for an operation is protocol evidence of success at that position; it does not automatically establish every side effect, durable storage, replication to another node, or who initiated a human action.

Certain error paths do not fit the ordinary prefix pattern. Section 16.2.3 specifies, for example, a minor-version mismatch response with an empty results array. The same section also specifies a result using OP_ILLEGAL when the request opcode is not defined; an apparent request/result opcode mismatch in that documented case must not be mistaken for a mispaired response. The classroom classifier below covers ordinary normalized operation labels, not this special protocol encoding. A decoded RPC error or incomplete capture is not equivalent to the minor-version-mismatch response. Keep the error layer and completeness flags. Do not invent operation status values to fill missing rows.

## Identify the pair before measuring prefix coverage

A packet analyzer may display the original request, retransmissions, a partially captured reply, and a separate request with the same transaction label at different times. A row name or packet number cannot by itself establish the correct pair. The receiver and sender direction, decoded RPC transaction context, preserved transport and capture instance, protocol minor version and session context all matter. If the session records include SEQUENCE, retain the session identity, slot and sequence values as reported. They are part of the protocol's retry and duplicate-request handling, not a user identifier.

| Evidence dimension | Preserve independently |
| --- | --- |
| Capture provenance | Capture source, interval, capture length, acquisition digest, applicable filters and known gaps |
| Request envelope | Request direction, RPC transaction context, minor version, full ordered operation names and relevant parameters in authorized scope |
| Response envelope | Response direction, RPC status distinct from COMPOUND status, complete result array and decoder warnings |
| Ordinal relation | Request position, corresponding result position and exact status, retaining duplicate names |
| Object relation | Server and export context, relevant filehandle lineage, independent state observations |
| Retry context | Session, slot and sequence where recorded, repeated request information and matching basis |

Use the ordinal position rather than a dictionary keyed by operation name. Repeated names can refer to different objects or components in a single sequence. A filehandle can change during evaluation. The request's position is also not proof that the operation was attempted: it expresses requested behavior.

## A hypothetical case record

The following is a normalized teaching worksheet, not network traffic or an executable sequence. Abstract operation names represent four positions in an imagined request.

| Position | Requested label | Preserved result | Interpretation |
| --- | --- | --- | --- |
| 1 | scope | OK | Reported successful |
| 2 | action | OK | Reported successful, independent effect still requires evidence |
| 3 | verify | ERROR | Failure at this position |
| 4 | inspect | — | Unevaluated under the complete ordinary result pattern |

If the response is complete and matches the request, the last position was not evaluated in this COMPOUND. This is narrower than claiming it was never performed by another request. The second position is not erased merely because the third failed. The first failing position may require operation-specific interpretation of the returned status and other evidence; general COMPOUND rules are insufficient to infer its exact internal behavior.

Now suppose the response was truncated after the second successful result. Even though the visible prefix matches, positions three and four are unresolved. Neither failure nor success can be assigned. If the response has operation names in a different order, or an OK result following a failed result, the normalized records are inconsistent with the ordinary model. Check pairing, decoder output and collection completeness rather than correcting the trace.

## Model acceptance in three layers

First identify response coverage: full, partial, transport-only or unpaired. Second check internal consistency of the available result positions and terminal status. Third investigate the business or storage question with a different source where possible: a preserved file state, application-level acknowledgment, write-stability information, storage logs, independent digest or backup inventory. A successful protocol status is not automatically proof that an application processed a result or that a subsequent read observed the same content.

A safe examiner workflow starts with preservation of the authorized acquisition and all filter settings. Construct the positional worksheet on a working copy. Mark uncertain suffixes explicitly. Review nearby retries using preserved session and transaction records, not just a time gap, so repeated delivery or a cached response does not become an unsupported claim of a second effect. If the available capture excludes one direction or has insufficient snap length, report the limitation before assigning an operation outcome.


## Reproduce the closed classification exercise

- [Teaching script](/assets/labs/nfs-compound-prefix/check.py)
- [Observed execution](/assets/labs/nfs-compound-prefix/observed-run.txt)
- [Fixture scope and running instructions](/assets/labs/nfs-compound-prefix/README.md)
- [SHA-256 manifest](/assets/labs/nfs-compound-prefix/SHA256SUMS)

Download the four files into a disposable directory. Inspect the source before executing it. The program accepts no inputs and contains all its own invented records; do not substitute actual client evidence. Verify the bytes and execute locally.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Observed on CPython 3.12.16; the same output was obtained on two consecutive runs.

```text
all: all-reported-success
middle: failure-prefix
first: failure-prefix
truncated: incomplete
unpaired: unpaired
short-ok: inconsistent
wrong-order: inconsistent
after-failure: inconsistent
wrong-terminal: inconsistent
minor-mismatch: pre-evaluation-rejection
repeat-name: failure-prefix
PASS 11 known-answer checks
```

No native NFS server, protocol parsing, packets, operation execution, identity attribution, durability or actual file state tested. These are classroom assertions, not observations of production equipment or measured performance.


## Findings and review criteria

The classification distinguishes complete ordinary successful results, an ordinary failing prefix, supported pre-evaluation minor-version mismatch, incomplete evidence and inconsistent normalized records. Its arbitrary operation labels and error tokens avoid any real RPC construction; it is not a protocol validator and cannot adjudicate all legitimate operation-specific errors.

A defensible written finding names the acquisition digest, request and response identifiers, supported protocol version, pairing rationale, whether the reply was complete, each evaluated ordinal and the explicit terminal status. Include the exact uncertainty for positions not covered. Separate the strongest supported protocol finding from any inference about persistence or user behavior. If a management export says an object was modified before the request, it may describe a different observation interval; cite both sources rather than treating one as proof of the other's timing.

## Primary references

- IETF, [RFC 8881: NFS Version 4 Minor Version 1 Protocol](https://www.rfc-editor.org/rfc/rfc8881.html), August 2020, sections 2.3, 2.10 and 16.2.
- IETF, [RFC 5531: RPC — Remote Procedure Call Protocol Specification Version 2](https://www.rfc-editor.org/rfc/rfc5531.html), May 2009, for distinguishing RPC calls and replies.

Reviewed January 1, 2027. No production storage, packet acquisition or service changes used.
