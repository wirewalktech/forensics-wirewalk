---
title: 'DHCPv6 prefix delegation evidence: separate identity associations, permitted
  lifetimes and downstream observations'
seo_title: 'DHCPv6 Forensics: Delegated Prefix and IAID Evidence'
description: Qualify DHCPv6 delegated-prefix evidence using DUID and IAID scope, preferred
  and valid lifetimes, and a 15-case offline review lab.
slug: dhcpv6-prefix-delegation-evidence
permalink: /writing/dhcpv6-prefix-delegation-evidence/
date: '2027-01-01T13:12:01-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:12:01-05:00'
version: '1.0'
doc_id: WW-F-A-0156
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Evidence quality
- Incident response
tools:
- DHCPv6
- IPv6
- Python
platforms:
- Cross-platform
artifact_types:
- DHCPv6 delegated prefix
- Identity association
- DHCPv6 record
- Network observation
filesystems: []
methods:
- Protocol evidence scope
- Prefix containment
- Known-answer fixture validation
level: Intermediate
use_cases:
- Authorized network evidence review
- Evidence readiness
- Examiner training
version_scope: RFC 9915 (January 2026; obsoletes RFC 8415), RFC 4862 (September 2007),
  and RFC 3849 (July 2004), reviewed January 1, 2027. Fixture executed with CPython
  3.12.16 on Linux x86_64.
execution_status: Two local runs agreed byte-for-byte on 15 known-answer synthetic
  classifications. No DHCPv6 implementation, network capture, real address, packet
  parser, clock, or collection procedure was tested.
prerequisites:
- IPv6 prefixes and basic DHCP concepts
- Evidence preservation basics
- Python 3.12 for the closed offline exercise
related:
- dhcp-lease-history-evidence-scope
- pcap-packet-length-timestamp-coverage
- normalize-timestamps-without-inventing-a-timeline
- aws-vpc-flow-log-evidence-scope
content_sha256: 05a153fe8d9053e0402fba8be1ece70099d8e769874bbaba2a8792a1c4983ba3
---

A gateway log lists a delegated IPv6 prefix. A separate preserved flow record contains an address within that prefix. A reviewer is asked whether the two records establish that a particular downstream machine sent the traffic. The delegation can support a much narrower proposition: under documented network and time conditions, an observed address falls within an address block assigned for onward use by a DHCPv6 client. Assignment to a specific downstream endpoint, actual packet origin and human activity are different propositions.

This article concerns already-authorized records and an offline fictional worksheet. It is not a method for identifying individuals, monitoring subscribers or obtaining device access. Do not collect live traffic or expand collection authority to pursue additional identifiers. The distinct IPv4 method is described in [DHCP lease history](/writing/dhcp-lease-history-evidence-scope/).

## 1. Establish the protocol and assignment type

[IETF RFC 9915](https://www.rfc-editor.org/rfc/rfc9915.html), published January 2026, replaced RFC 8415. Existing product versions may still implement the earlier specification, so record the actual documented version and parser support instead of assuming implementation conformance to the current RFC. In particular the newer standard obsoletes DHCPv6 temporary-address assignment by IA_TA; historical observations of that option should retain their original representation and be assessed against the appropriate version.

IPv6 addressing does not require all addresses to be assigned through DHCPv6. The protocol can supply configuration without assigning an address, assign addresses with state, assign prefixes, and coexist with stateless address autoconfiguration (SLAAC). An exported DHCPv6 history therefore cannot automatically inventory every IPv6 address used in the network.

Under sections 11 and 12 of RFC 9915, DHCP unique identifiers (DUIDs) represent protocol participants. An identity association (IA) groups related configuration information, with a client-selected identifier (IAID). When assessing IAID collisions, the client and IA type matter.

| Association | What a qualified record describes | What it does not establish |
| --- | --- | --- |
| IA_NA | One or more non-temporary addresses associated with a requesting interface | Ownership of a larger routed block or human identity |
| IA_PD | Prefixes delegated to the requesting client; the association need not correspond to just one interface | Which downstream endpoint used each address within the prefix |
| Stateless configuration | Parameters supplied without evidence of an address grant | That any particular address was assigned |
| DUID or IAID in a standalone request | An identifier field recorded in the request | That the server accepted the request or that resulting state persisted |

A numeric IAID used for an IA_NA may also be used for an IA_PD: the number spaces are separate. Store the actual association type, identifier and service domain together. A bare IAID cannot serve as a system-wide unique identifier. DUID type may encode different information; preserve the received value without decoding opaque identifiers into conjectural ownership. Neither an identifier nor a correctly parsed option proves a named person's actions.

## 2. Distinguish the prefix and timing layers

The prefix-delegation options described in sections 21.21 and 21.22 of [RFC 9915](https://www.rfc-editor.org/rfc/rfc9915.html) carry association-level T1 and T2 intervals and prefix-specific preferred and valid durations. The association can contain several prefixes, each with its own lifetime values.

T1 and T2 regulate when a client contacts the delegating service to extend lifetimes; they are not the prefix's expiration instants. A record showing the renewal interval therefore cannot by itself establish when address use becomes invalid. Preferred and valid lifetime semantics are related to [RFC 4862 section 5.5.4](https://www.rfc-editor.org/rfc/rfc4862.html#section-5.5.4). A deprecated address is no longer the preferred choice for new communications but is not necessarily invalid. Prefix delegation has analogous lifetime qualifications; the client's actual downstream advertisement and configuration decisions require separate evidence.

For the closed exercise below define finite, half-open intervals from a *qualified client reception time*:

- Preferred: elapsed seconds are at least zero and below the preferred duration.
- Still valid but outside preferred lifetime: elapsed seconds reach the preferred duration but remain below the valid duration.
- Outside modeled valid interval: elapsed time precedes receipt or reaches/exceeds the valid duration.

These intervals are worksheet conventions, not a reconstruction of server state from arbitrary packet or database timestamps. Do not assume a log-ingest time equals a client reception time. Grant reception might be unknown even where a response transmission time is recorded. A subsequent renewal can change the intervals; prefix release, renumbering, restart and competing records can qualify or render the result indeterminate. The protocol's all-ones lifetime can denote infinity; retain it rather than adding that integer to a wall-clock value and labeling the resulting date expiry.

## 3. Establish containment separately from delegation continuity

Prefix containment is a relationship between bits in an IPv6 address and a network prefix, not a proof of topology. For example, the address 2001:db8:30:1::5 falls within 2001:db8:30::/48, but 2001:db8:31::5 does not. These addresses come from the [RFC 3849 documentation range](https://www.rfc-editor.org/rfc/rfc3849.html); no real observed traffic is represented.

Before comparing a real authorized observation, qualify its routing domain and observation direction. Overlay networks, isolated administrative networks and packet translation can prevent an apparently matching prefix from establishing that the observation came from the delegation's network. The relevant routing record must independently establish the applicable observation domain and version of the topology. If a flow record's address is not established to be the address at the intended boundary, leave the proposed correlation unresolved. See [flow-log evidence scope](/writing/aws-vpc-flow-log-evidence-scope/) and [capture coverage](/writing/pcap-packet-length-timestamp-coverage/).

An IA_PD may supply multiple prefixes; retain each independently and preserve original lengths. Do not round all delegated ranges to a conventional slash-length; the length controls containment. When two candidate records overlap, preserve both candidates and their different provenance rather than selecting the latest display row.

## 4. Qualify source lineage and the evidence question

A reviewer should record the original artifact and digest, supplying service, actual deployment/version, collection authority, decoder/version and field source. DHCPv6 control-plane documents, service logs, a database snapshot and a translated SIEM row are not interchangeable.

| Boundary | Required record |
| --- | --- |
| Assignment | Relevant server-confirmed interpreted delegation, IA type, IAID, DUID references and per-prefix attributes |
| Effective state | Documented time interpretation, known renewals, release/expiry and omitted or unavailable history |
| Observed address | Original address, source observation reference, direction and time uncertainty |
| Network context | Historically applicable domain, gateway/relay documentation and route context |
| Correlation conclusion | Prefix containment, temporal qualification, unresolved alternatives, and the precise question left open |

When a relay record is available, qualify its scope and source trust. RFC 9915 sections 9 and 21.18 describe relay messages and Interface-Id; such labels must be interpreted using the relevant relay configuration rather than assumed to match physical equipment. A current lease export may omit earlier allocations. A missing prefix record is not proof of no earlier delegation, and the absence of DHCPv6 evidence does not exclude SLAAC.

Retain timestamps in their original form, then supply a documented normalization and any uncertainty; see [timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/). Restrict access to identifiers and avoid publishing them in training or disclosure copies.

## 5. Reproduce the finite worksheet offline

Download into a new empty folder, inspect the script and compare file bytes against the supplied SHA-256 list before execution:

- [review_prefix.py](/assets/labs/dhcpv6-prefix-review/review_prefix.py)
- [cases.json](/assets/labs/dhcpv6-prefix-review/cases.json)
- [observed-run.txt](/assets/labs/dhcpv6-prefix-review/observed-run.txt)
- [SHA-256 digest list](/assets/labs/dhcpv6-prefix-review/SHA256SUMS)
- [Instructions and limitations](/assets/labs/dhcpv6-prefix-review/README.md)

Run using CPython 3.12:

```sh
python3 review_prefix.py > replay.txt
cmp observed-run.txt replay.txt
```

The program reads only the accompanying synthetic dataset; it neither requests leases nor consumes packets. Cases use a preinterpreted per-prefix assignment and opaque labels. Qualification flags deliberately take place of external history review, which is not simulated. In the actual local run:

```text
preferred: WITHIN_PREFERRED_PREFIX_CANDIDATE
preferred-boundary: WITHIN_DEPRECATED_PREFIX_CANDIDATE
expired-boundary: OUTSIDE_VALID_INTERVAL
wrong-domain: DOMAIN_MISMATCH
infinite: INFINITE_LIFETIME_REVIEW
PASS 15/15 known-answer classifications; no native DHCPv6 implementation tested.
```

The quoted lines are an excerpt from the recorded transcript; the complete file includes the intermediate cases. Two executions were byte-identical. This result does not validate a DHCP service, packet decoder, operational collection method or downstream allocation. Delete only the disposable replay directory when done.

## 6. Formulate the bounded finding

A suitable fictional conclusion is: "The worksheet contains one qualified prefix-delegation record that includes the observed address during its modeled valid interval. The record represents delegation to the requesting client, not assignment of the individual downstream address. Endpoint origin and actual usage remain unestablished." If time, history or network scope is missing, narrow the conclusion accordingly. Preserve dissenting records and request qualification of the existing authorized evidence, not additional unauthorized monitoring.

The review is source-checked at the protocol level. Native messages, actual relay/server products, downstream address lifetimes, clock differences and topology were not tested. Those require separate, authorized, documented validation before a stronger conclusion.
