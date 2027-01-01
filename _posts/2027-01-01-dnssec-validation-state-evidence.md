---
title: 'DNSSEC forensic evidence: distinguish secure, insecure, bogus and unknown
  validation'
seo_title: DNSSEC Validation States and DNS Evidence Interpretation
description: Interpret DNSSEC validator evidence, trust anchors, signed denial records,
  AD response flags and historical validation limits without inferring user activity.
slug: dnssec-validation-state-evidence
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/dnssec-validation-state-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Network evidence
- Evidence quality
- Digital identity
tools:
- DNSSEC
- DNS recursive resolver records
- DNS message evidence
platforms:
- Cross-platform
artifact_types:
- DNS response
- Validator result
- Trust-anchor configuration
- Signed denial-of-existence evidence
filesystems: []
methods:
- Source verification
- Trust boundary assessment
- Negative finding review
level: Intermediate
use_cases:
- Defensive network evidence review
- Resolver outage analysis
- Examiner training
version_scope: IETF RFC 4033 and RFC 4035 (March 2005), updated by RFC 6840 (February
  2013), and RFC 9499 DNS Terminology (March 2024), reviewed January 1, 2027.
execution_status: Documentation-reviewed fictional evidence worksheet only; no DNS
  queries, signatures, resolver, trust anchors, network traffic or cryptographic validation
  was tested.
prerequisites:
- Basic DNS recursion and response semantics
- Evidence preservation and time-source concepts
- Authorized preserved evidence or synthetic records only
related:
- dns-resolver-logging-evidence-negative-findings
- tls-certificate-path-service-identity-evidence
- pcap-packet-length-timestamp-coverage
- normalize-timestamps-without-inventing-a-timeline
doc_id: WW-F-A-0135
content_sha256: feae29b5ee718df44138237c97b8df3cbb12947c4fdea79843e6e597d69f9bd4
---

A resolver failure during a service outage may be labeled "DNSSEC failed" in an incident report. The evidence might contain only an ordinary DNS SERVFAIL response, or it might contain an actual validator result and the historical inputs behind it. These are materially different observations. Likewise a returned address that lacks an authenticated-data flag is not automatically evidence of a malicious alteration.

This guide addresses defensible interpretation of already available authorized DNSSEC records. It does not instruct the reader to disable validation, query real domains, retrieve private logs or probe public infrastructure. The exercise uses invented observations only.

## 1. Establish what was validated

[RFC 4033, DNSSEC introduction](https://www.rfc-editor.org/rfc/rfc4033.html), describes protection of DNS data authenticity and integrity. The design authenticates signed DNS resource-record sets (RRsets). A validating resolver must establish a trust relationship and verify applicable signed records under its local policy. [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035.html) details the validation procedures.

A DNSSEC record set is not a network endpoint's identity certificate, and successful DNSSEC validation is not authentication of an application session. An authentic DNS answer can describe a misconfigured service or a valid DNS change that is inappropriate for a particular client. It does not establish a human operator, whether someone visited that service, or whether the content served was safe. DNSSEC also does not provide confidentiality for DNS records or queries.

Preserve the actual question name, record type and class, responder/observation point, relevant returned RRsets, applicable DNSSEC records when available, response flags, timestamps and original bytes. An address inventory produced later is a derivative and may have lost aliases, answer type, validation status or denial information. For negative findings, preserve the original response and reason rather than reducing every absence of an address to one value.

## 2. Understand the validator's result classes

Section 5 of RFC 4033 outlines four validation states. Their definitions differ slightly in RFC 4035; [RFC 9499](https://www.rfc-editor.org/rfc/rfc9499.html), section 11, specifically notes those differences. Use the actual resolver documentation and applicable rules before interpreting a particular implementation's diagnostic wording.

| State | Narrow teaching interpretation | What not to conclude |
| --- | --- | --- |
| Secure | Under established trust inputs, the resolver authenticates the required response data | The destination application is trusted, the user visited it or the service returned particular content |
| Insecure | The resolver establishes an unsigned branch under applicable trust and policy, for example a proven unsigned delegation | That a failed signature was ignored or that the answer was tampered with |
| Bogus | Validation was expected in the trust context, but did not succeed | That an attacker caused the failure; timing or configuration can also cause it |
| Indeterminate | The available trust context cannot establish security of the relevant data | That the resolver has demonstrated an unsigned delegation or a signature attack |

The state pertains to the validator's evidence and policy, not to an examiner's independent proof. An incomplete export may not support any of these dispositions. In that situation record that the validation state is unknown from supplied material. This is not the same as a resolver explicitly reporting the named indeterminate state.

A historical reconstruction also needs the historical validation time. A DNSSEC signature has a validity interval, and a resolver may have used trust-anchor and key material different from today's. A later fresh lookup would not reconstruct the received RRsets, signatures, cache and resolver configuration at the event time. Preserve contemporaneous records and document what was missing.

## 3. Interpret AD and SERVFAIL without overreach

The AD (Authenticated Data) response bit is a resolver assertion under its protocol rules. RFC 4035 section 4.9.3 addresses cases where a non-validating stub relies on that assertion, emphasizing dependence on a trusted recursive resolver reached via a secure channel. A packet bearing AD without such provenance should not be treated as independent cryptographic proof.

[RFC 6840](https://www.rfc-editor.org/rfc/rfc6840.html), sections 5.7–5.8, extends query-side AD semantics and clarifies when validators should set AD in replies. Response AD can be absent in circumstances where the records were authenticated, depending on query signaling and implementation. Do not derive a binary validating/not-validating classifier from that flag alone. The DNSSEC OK (DO) request indication concerns DNSSEC record availability in responses; its presence is not evidence that the requester performed validation.

A SERVFAIL response is similarly not synonymous with a bogus DNSSEC conclusion. RFC 4033 describes its use to report bogus data to a non-validating client, but other resolver failure paths can yield server failure. The response code alone cannot identify the cause. A separately preserved validator diagnostic, scope and configuration may narrow the explanation. This investigation does not change resolver settings or request alternate policy behavior for production traffic.

For the broader reason that a resolver record may not represent every client-side lookup or subsequent interaction, see [resolver logging and negative findings](/writing/dns-resolver-logging-evidence-negative-findings/).

## 4. Treat authenticated denial as a distinct claim

A DNS response can indicate nonexistence of a name or absence of a requested record type at an existing name. DNSSEC uses signed denial evidence, including NSEC records and the NSEC3 mechanism defined in [RFC 5155](https://www.rfc-editor.org/rfc/rfc5155.html). RFC 4035 section 5.4 details authentication of denial using NSEC. RFC 6840 clarifies related implementation issues including NSEC3. A signed denial is a scoped statement under a validator's trust context at the relevant time; it is not a statement about all names, record types or historical versions of a zone.

A useful examiner worksheet asks whether the record was an NXDOMAIN result, a no-data result, an operational error or a query with no preserved answer. Then document whether the validator's actual state and relevant denial proof were retained. If a log preserves only textual "not found," the underlying distinction may be irrecoverable. Do not reconstruct the missing response code from such shorthand.

Zone signing, key rollovers, caching, local policy, negative answers and signature validity affect what evidence a particular resolver can report. In an authorized review, seek historical configuration records, actual validator diagnostics and preserved message evidence. A present-day validation result cannot replace those inputs.

## 5. Tabletop: review fictional response abstracts

These stipulated observations are not DNS wire data, validator output or actual domains. For a paper exercise, the reviewer records the narrow conclusion and one unresolved question per case.

| Case | Supplied observation | Defensible disposition |
| --- | --- | --- |
| D1 | Preserved trusted resolver record explicitly reports secure RRset validation, with applicable historical configuration | Resolver-reported authenticity under stated conditions, not a service visit |
| D2 | Resolver reports verified proof of unsigned delegation | Insecure branch under recorded policy, not a failed signature |
| D3 | Secure delegation, actual validator reports signature expired at its recorded validation time | Bogus according to supplied validator record; clock and historical configuration require review |
| D4 | Validator reports no applicable trust anchor and indeterminate result | Indeterminate as reported; not an authenticated unsigned delegation |
| D5 | Only client-facing response with AD absent, original query and validator log not supplied | State unknown from evidence |
| D6 | SERVFAIL only, no diagnostic | Failure observed; DNSSEC cause unestablished |
| D7 | Verified signed proof of no requested record type at stated name | Bounded denial in supplied proof and policy, not absence of all records |
| D8 | Response AD present, unestablished responder identity and channel | Flag observed; validator claim not independently trusted |

A training reviewer should keep D4 and D5 separate: one is a specifically reported validator state, the other a missing evidentiary basis. Likewise D6 does not become proof of D3 because the observed operational symptoms are similar. No real queries, signing or validator operations are necessary.

## Primary references and limitations

- IETF [RFC 4033](https://www.rfc-editor.org/rfc/rfc4033.html), March 2005, particularly DNSSEC features and resolver states.
- IETF [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035.html), March 2005, including sections 3.2.3, 4.9.3 and 5.
- IETF [RFC 5155](https://www.rfc-editor.org/rfc/rfc5155.html), March 2008, hashed authenticated denial of existence.
- IETF [RFC 6840](https://www.rfc-editor.org/rfc/rfc6840.html), February 2013, particularly sections 5.7–5.8 on AD signaling.
- IETF [RFC 9499: DNS Terminology](https://www.rfc-editor.org/rfc/rfc9499.html), March 2024, section 11 and the distinction between the cited state definitions.

Reviewed January 1, 2027. The article is a source-reviewed interpretation exercise, not a full DNSSEC validation profile, cryptographic audit or opinion concerning specific domains. No resolver or cryptographic specimen was tested.
