---
title: 'SIP signaling evidence: distinguish call identifiers, dialog tags and reported
  states'
seo_title: 'SIP Dialog Evidence: Call-ID, Local Tag and Remote Tag'
description: Reconcile SIP dialog receipts from authorized signaling records using
  local and remote tag orientation, branch separation and explicit state limitations.
slug: sip-dialog-tag-receipt-correlation-evidence
permalink: /writing/sip-dialog-tag-receipt-correlation-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0275
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Telecommunications evidence
- Evidence quality
tools:
- SIP
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Call-ID receipt
- Dialog identity
- Local/remote tags
- State receipt
filesystems: []
methods:
- Identity reconciliation
- Observation-side review
- Known-answer validation
level: Intermediate
use_cases:
- Telecommunications incident review
- Source correlation
- Examiner training
version_scope: RFC 3261 (June 2002), sections 6, 12 and 12.1; base INVITE dialog semantics
  only; CPython 3.12.16.
execution_status: Ten fixed synthetic receipt checks repeated identically in two CPython
  3.12.16 runs. No telephone calls, SIP message parsing, media, private records, routing
  or real service evidence.
prerequisites:
- Protocol identity and state
- Authorized signaling metadata
- Disposable Python environment
related:
- normalize-timestamps-without-inventing-a-timeline
- http2-proxy-stream-correlation-evidence
- smtp-received-trace-transport-responsibility-evidence
content_sha256: f6bd381ed3a8d4c3d120a3ce8ca0f0b845c3cf5baeb3b3703622d24c65d34d5d
---

A telecommunications support log may list one call identifier beside several response or status entries. It is tempting to count all entries as distinct calls, or to take all entries under the same identifier as one uninterrupted conversation. Neither is a reliable evidentiary conclusion. Call-ID is an important SIP correlator, but dialog scope and observation source matter. A matched signaling receipt does not establish the media content, participant identity or even that a conversation occurred.

This guide considers [RFC 3261](https://www.rfc-editor.org/rfc/rfc3261.html) base SIP dialog semantics from sections 6 and 12. It works exclusively with previously authorized signaling metadata or artificial classroom receipts. There is no access to a telephony system, no call creation or monitoring, no tracing of subscribers, no packet collection and no voice analysis. An independent examiner must enforce the applicable authorization and data-minimization conditions when actual telecommunications evidence is involved.

## 1. Identify the observations before joining records

SIP dialog identity is local to the user agent observing it. The base standard identifies a dialog using Call-ID and two tags: one local to that user agent and one remote. The opposite user agent's orientation is reversed. The two tags are opaque values in the standard, not a human name or stable telephone identity. Distinguish the already-decoded local and remote roles from the field positions shown in a raw request or response; direction and the user-agent role govern the mapping.

An evidence receipt should carry the approved producer identity, the observation side, the original record reference and the decoding provenance. It is not enough to label two rows “client” and “server” without showing what those names mean for each observation. A gateway or back-to-back user agent may terminate one relationship and create another. Rewritten values on different legs should be linked only where separately documented mapping evidence supports the relationship. This article does not assume that all signaling intermediaries preserve identifiers or that Call-ID alone uniquely names every relationship in an enterprise.

Prefer preserving the original text values and the exact decoded identifiers under the approved evidence handling arrangement. A general-purpose normalization operation can lose a distinction by trimming or changing the case of tokens that should remain opaque. In the synthetic worksheet, equality is exact for all three text tokens; no host interpretation, telephone-number transformation or whitespace parsing occurs.

## 2. Correlate the mirrored tags at a bounded pair

Consider invented, non-routable labels C-A, L-A and R-A. At the approved left observation, the receipt lists C-A, local L-A and remote R-A. The approved right receipt lists C-A, local R-A and remote L-A. Assuming the relationship between the left and right observations has already been established, the exact mirrored token pair is consistent with the same base dialog identity. The result establishes receipt consistency, not authenticity or a session transcript.

If the right record shares C-A but has a distinct local tag R-B, that is not the same mirrored identity. In the scope of base SIP INVITE processing, multiple provisional or final responses can describe separate dialogs; a new tag should not be silently collapsed into the first. Conversely two rows from the same observing side are not automatically independent cross-side corroboration. A repeated report could be related to retransmission, duplicate export, or a separate state observation; the record must be interpreted according to its producer.

Keep transaction identity separate from dialog identity. The RFC treats request/response transaction matching and in-dialog request sequencing as distinct concerns. This worksheet does not resolve either transaction membership or sequence numbers. An already established dialog identifier does not mean every attached request was successfully processed. Store transaction receipts and request outcome records at their own scope; do not derive them from the dialog key.

| Receipt result | Supported inference |
| --- | --- |
| Same Call-ID, mirrored tag pair, verified pair | Consistent reported dialog identity |
| Same Call-ID, different tag pair | Do not collapse into the same dialog |
| Missing Call-ID or tag | Dialog identity unavailable in this evidence |
| Same-side repeated observation | Cross-side consistency not established |
| Shared identity, different reported state | State reconciliation remains open |

The endpoint pairing is an explicit prior evidence decision. A pair of matching strings cannot establish that the records came from independently observed sources. The supplied worksheet requires the pairing flag before comparing the values. It also distinguishes missing identity fields from affirmative differences rather than silently substituting an empty token.

## 3. Distinguish early and confirmed state observations

RFC 3261 section 12 discusses the early and confirmed dialog states, including dialog formation by applicable provisional responses and transition on final success. This is narrower than business reporting of calls answered or completed, and the baseline RFC does not exhaust the behavior of all later extensions, devices and service platforms. Check the source's state vocabulary and protocol/version applicability before interpreting a textual status.

A left report saying early and a right report saying confirmed may describe consistent identity but different observation times or incomplete views. They may also indicate inaccurate source mapping, normalization or reporting; the worksheet labels the disagreement and stops. The report must preserve both original records and what was established about when each observation was produced. Without a justified clock relationship, a timestamp sort cannot settle the difference; see our [timestamp normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/).

Similarly, both receipts reporting confirmed status is consistency of reported fields. It is not proof that media was carried, intelligible, heard, recorded or produced by any particular person. Any claim involving speech content, telephone account ownership, billing, physical device or participant identity needs independent authorized material and qualified review.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/sip-dialog-receipt-identity/lab.py)
- [Observed output](/assets/labs/sip-dialog-receipt-identity/observations.txt)
- [Instructions and scope](/assets/labs/sip-dialog-receipt-identity/README.md)
- [SHA-256 manifest](/assets/labs/sip-dialog-receipt-identity/SHA256SUMS)

Save all four files in a disposable local teaching directory. Read the script, verify the listed hashes, and run only the supplied fixed fixture:

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

Observed stdout from CPython 3.12.16, repeated identically in two separate runs:

```text
CPython 3.12.16
mirrored: mirrored-id-and-reported-state
status-change: mirrored-id-state-different
confirmed-both: mirrored-id-and-reported-state
fork-tag: tag-pair-different
case-different: different-call-id
not-mirrored: tag-pair-different
missing-tag: dialog-identity-incomplete
missing-id: dialog-identity-incomplete
same-side: same-observation-side-review
uncorrelated-pair: endpoint-pair-unestablished
PASS 10 known-answer receipt checks
```

The manifest commits the listed teaching material and observed output, not any actual incident or external artifact. The script accepts no external input and needs no network, credentials or production files. No system changes are made, so there is no operational rollback. Remove the disposable teaching copy when finished.


## 4. Reconcile a preserved export within its population

Inventory approved source systems and observation directions. Record producer type and instance, receipt windows, timestamp formats, retention periods and whether filtering or redaction removed tag values. Keep the raw receipts or authorized protected copies and the worksheet transformation provenance. If a particular leg was not preserved, mark that relationship uncorroborated instead of assuming no dialog existed.

When comparing two exact identifier receipts, retain the original role mapping and how the observation pair was established. Then evaluate whether local and remote tags are mirrored. State equality and timing are separate checks and may need other sources. A source receipt that only lists a Call-ID, or a redacted tag, may legitimately be insufficient for dialog-level support. That is not evidence of misconduct or a technical defect by itself.

Avoid claiming counts by grouping every record under only Call-ID or endpoint labels. Instead specify the denominator: observed identity tuples from known sources within approved windows, duplicate and incomplete handling, cross-pair corroboration, and distinct unresolved candidate relationships. Keep identifiers from different observation domains separate unless independently mapped. For another example of multi-hop observation identity, compare our [SMTP transport responsibility reference](/writing/smtp-received-trace-transport-responsibility-evidence/).

A narrowly worded finding might say, “Two retained observation receipts had consistent mirrored tag identities on the established pair; their reported lifecycle states differed. No independent evidence of media transfer or participant identity was examined.” This wording tells a reader precisely which question was answered and which was not.

**Scope and limits:** Base RFC 3261 dialog semantics reviewed January 1, 2027 ET. The run demonstrates comparisons of ten hypothetical receipt pairs only. No service, signaling traffic, media, subscribers, deployed SIP stack or performance was tested.
