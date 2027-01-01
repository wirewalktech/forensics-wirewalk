---
title: 'SMB 3 durable-open evidence: distinguish transport loss, reconnection and file close'
seo_title: SMB 3 Durable Open and File Close Forensic Evidence
description: Review SMB 3.x durable-handle grants, disconnected transport, scoped reconnection
  receipts and CLOSE flags with thirteen closed classifications.
slug: smb3-durable-open-reconnection-close-evidence
permalink: /writing/smb3-durable-open-reconnection-close-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0217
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
- SMB 3
- Wireshark
- Python
platforms:
- Windows
- Cross-platform
artifact_types:
- SMB CREATE response
- Durable open
- FileId
- CLOSE response
filesystems: []
methods:
- Handle provenance reconciliation
- Known-answer comparison
- Closure evidence review
level: Advanced
use_cases:
- Authorized file-service incident review
- Network trace interpretation
- Examiner training
version_scope: Microsoft [MS-SMB2] Open Specifications, sections 2.2.13.2.12, 2.2.14.1, 2.2.14.2.12,
  2.2.16, 3.3.2.2; SMB 3.x durable-handle v2 scope. CPython 3.12.16 classroom model.
execution_status: 13 closed known-answer checks executed twice with matching output. No SMB
  connections, packets, packet decoding, file handles, storage, authentication, reconnect behavior,
  persistence or performance tested.
prerequisites:
- SMB sessions and open-handle fundamentals
- Preserved authorized decoded records
- Disposable Python directory
related:
- nfsv41-filehandle-change-attribute-evidence
- pcap-packet-length-timestamp-coverage
- wireshark-display-filter-export-evidence
- backup-restore-evidence-acceptance
content_sha256: 78b612ad5ada42e78a814726405763b55cd5487925a08a7b8f15a4d97b8e1e19
---

A file-service incident report concludes that a document was closed when its client connection ended. The network capture later shows another connection, using a file identifier that resembles the earlier value. The reviewer calls the later activity a separate file opening. With SMB 3.x durable opens, neither inference follows from transport records alone. Reconstruct the open-handle evidence, not merely the apparent beginning and end of a TCP connection.

This is an interpretation guide for lawfully preserved and already decoded records. It does not describe how to connect to a share, recover a disconnected handle, craft an SMB request, bypass access, obtain decryption keys or collect traffic. It addresses the durable-handle version 2 context of the SMB 3.x dialect family; legacy SMB2 formats and product-specific logging semantics require a separate review.

## What a durable open represents

A file's filesystem identity and an SMB open instance are different objects. A file can be opened more than once, and a network open can survive a transport disruption under supported conditions. A pathname may be reused or point to different content at different times.

Microsoft's [MS-SMB2 durable-handle response v2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/48c1049f-25a4-4f23-9a57-11ddd72ce985) documents the returned context that signifies a successful durable grant. Assess the response, not simply the presence of a durable request in a trace. It also records a timeout for waiting for durable handle reconnection following failover, and a flag signifying a persistent grant. A persistent grant is a specific observation, not a synonym for every successful ordinary durable-open grant.

The [durable-open scavenger timer](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/399b0664-de54-49cc-b505-d9539823c002) describes keeping a durable handle available for at least its specified timeout when transport is lost, with exceptions including administrative actions and resource constraints. The timer gives relevant context, but it is not an observed close event. Do not derive an exact closure timestamp by adding a duration to a packet timestamp without independent evidence of the actual timer and its outcome. Similarly, a failure to see a later reconnect does not establish that no reconnect occurred; observation coverage might end before it happened.

## Reconcile scoped identifiers, not raw equality

The [SMB2_FILEID structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/f1d9b40d-e335-45fc-9d0b-199a31ede4c3) consists of two handle components. The persistent component remains associated with the reconnected open, while the volatile component may be replaced across reconnection. The persistent component of a FileId and a grant of the persistent durable-handle option are distinct concepts. Equal numerical components in exports do not, without scope, establish one continuous open.

The [durable reconnect v2 context](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/a6d418a7-d2db-47c9-a1c7-5802222ad678) provides evidence fields identifying the intended previously opened handle and create request. Preserve these as decoded source values where authorized. The context is a request, not an outcome. A reported successful matched response is a stronger receipt than the request alone. A denial or failed reconnect does not establish exactly when the prior open ended, or whether there was a separate successful request elsewhere.

| Dimension | Examination use |
| --- | --- |
| Server, share, protocol dialect | Ensure the records are comparable within the same intended file-service context |
| Session and transport lifetimes | Distinguish a disconnected connection from file-open state |
| Original grant and returned flags | Separate request, successful grant and optional persistent-grant evidence |
| Open identifiers and create context | Review matching basis for a successor receipt; preserve raw representations |
| Reconnect result | Determine whether evidence reports accepted, rejected, unknown or unpaired outcome |
| Close result and attribute flag | Separate successful protocol close from useable returned attributes |
| Content evidence | Compare an independent, approved copy, digest, file-state history or application result where relevant |

A decoded field match without acquisition provenance is not sufficient. Use exact source artifact hashes, timestamps with uncertainty, transport/session scope, decoder version, completeness and filtering details, and a documented linkage basis. Avoid treating encrypted or otherwise unreadable capture regions as successful or failed protocol actions.

## Interpret close receipts and their attribute scope

The [CLOSE response structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/c0c15c57-3f3e-452b-b51c-9cc650a13f7b) documents a response indicating successful handling of the close request and includes an attribute-validity flag named SMB2_CLOSE_FLAG_POSTQUERY_ATTRIB. Where the flag is not set, the returned attribute fields are not usable for client interpretation. A zero or populated timestamp in those bytes is therefore not automatically evidence of creation, access, modification or change. Keep the flag as well as the raw field; do not promote every decoded timestamp into a timeline.

The close receipt concerns a particular open, not every open of a file. It does not independently establish file content, all prior writes reaching stable storage, application completion or a person's decision to close a document. Review separate content verification and application evidence when those questions are relevant.

## A normalized incident-review worksheet

The following abstract records are hypothetical evidence labels, not wire data.

| Observation | Reported event | Bounded conclusion |
| --- | --- | --- |
| A | Durable grant receipt | Durable grant was reported for this scoped open |
| B | Transport lost | Connection loss observed; closure not established |
| C | Matched reconnect receipt, success | Reconnection of the scoped prior open reported |
| D | Successfully matched close, attribute flag absent | Closure of that open reported; returned attributes not qualified for use |

If C is absent and capture coverage is limited, keep the reconnect outcome unknown; the connection loss by itself does not close the case. If the identifiers in C overlap another server context, mark the join unresolved and review source identity. If D is a request without a response, retain it as an attempted close rather than an observed successful close. A partial administrative audit source may corroborate file state, but cannot supply an unseen protocol result unless its own event semantics support that conclusion.


## Reproduce the closed classification exercise

- [Teaching script](/assets/labs/smb-durable-open/check.py)
- [Observed execution](/assets/labs/smb-durable-open/observed-run.txt)
- [Fixture scope and running instructions](/assets/labs/smb-durable-open/README.md)
- [SHA-256 manifest](/assets/labs/smb-durable-open/SHA256SUMS)

Download the four files into a disposable directory. Inspect the source before executing it. The program accepts no inputs and contains all its own invented records; do not substitute actual client evidence. Verify the bytes and execute locally.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Observed on CPython 3.12.16; the same output was obtained on two consecutive runs.

```text
grant-request: request-not-grant
grant: grant-reported-success
loss: loss-not-close
reconnect: reconnect-reported-success
reconnect-error: reconnect-reported-error
unmatched: unresolved-pair
scope-conflict: unresolved-scope
close-no-flag: close-attributes-unqualified
close-with-flag: close-attributes-qualified
close-flag-missing: close-attribute-flag-unobserved
close-no-result: unresolved-pair
close-error: close-reported-error
unknown-status: unresolved-response
PASS 13 known-answer checks
```

No SMB connections, packets, packet decoding, file handles, storage, authentication, reconnect behavior, persistence or performance tested. These are classroom assertions, not observations of production equipment or measured performance.


## Document the finding

The synthetic exercise uses Boolean scope and match flags supplied by the examiner; it cannot determine these from data. It reports distinct labels for a loss of transport, matched successful reconnect receipt, reported unsuccessful reconnect, and a successful matched close with or without a qualified attribute flag. The output should be interpreted only as an example of bounded report language.

A strong final record identifies the preserved capture interval, exact protocol scope, grant evidence, response pairing and any additional evidence validating content or persistence. State which open identity was reviewed rather than describing a path as a unique file instance. When only a transport interruption is observed, explicitly decline to assign a close time. If a successful close receipt is attributable to a scoped open, do not infer a durable write, a deleted object, a completed file copy or a human actor merely from that receipt.

## Primary references

- Microsoft, [SMB2_CREATE_DURABLE_HANDLE_RESPONSE_V2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/48c1049f-25a4-4f23-9a57-11ddd72ce985).
- Microsoft, [SMB2_CREATE_DURABLE_HANDLE_RECONNECT_V2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/a6d418a7-d2db-47c9-a1c7-5802222ad678).
- Microsoft, [SMB2_FILEID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/f1d9b40d-e335-45fc-9d0b-199a31ede4c3).
- Microsoft, [Durable Open Scavenger Timer](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/399b0664-de54-49cc-b505-d9539823c002).
- Microsoft, [SMB2 CLOSE Response](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-smb2/c0c15c57-3f3e-452b-b51c-9cc650a13f7b).

Primary specification sections reviewed January 1, 2027. No actual file-service or captured protocol material used.
