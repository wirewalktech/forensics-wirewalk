---
title: 'IPv6 Router Advertisement evidence: distinguish router, prefix and address
  lifetime claims'
seo_title: 'IPv6 Router Advertisement Forensics: Lifetime and Evidence Review'
description: Review authorized IPv6 Router Advertisement records by separating router
  and prefix lifetimes, observation coverage, clock uncertainty and endpoint state.
  Includes a 20-case offline lab.
slug: ipv6-router-advertisement-lifetime-evidence
permalink: /writing/ipv6-router-advertisement-lifetime-evidence/
date: '2027-01-01T13:11:02-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:11:02-05:00'
version: '1.0'
doc_id: WW-F-A-0165
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Evidence quality
- Incident response
- Validation
tools:
- IPv6 Neighbor Discovery
- Python
platforms:
- Cross-platform
- Network devices
artifact_types:
- Router Advertisement records
- Packet capture metadata
- Network configuration records
- Endpoint route and address state
filesystems: []
methods:
- Evidence correlation
- Coverage assessment
- Clock uncertainty assessment
- Known-answer fixture validation
level: Intermediate
use_cases:
- Defensive network incident response
- Evidence readiness
- Bounded historical network reconstruction
version_scope: IETF RFC 4861 (September 2007), RFC 4862 (September 2007), RFC 5942
  (July 2010) and RFC 8106 (March 2017) reviewed January 1, 2027 for the identified
  fields and their semantics. Offline arithmetic tested on CPython 3.12.16, Linux
  x86_64.
execution_status: Twenty known-answer synthetic metadata cases passed twice with identical
  stdout and matching file-manifest checks. No native frames, packet parser, network
  interfaces, routes, addresses, endpoint processing or network behavior were exercised.
prerequisites:
- Basic IPv6 addressing, prefixes, Neighbor Discovery and route concepts
- Evidence preservation and clock uncertainty fundamentals
- Python 3.12 for the closed offline exercise
related:
- pcap-packet-length-timestamp-coverage
- dhcp-lease-history-evidence-scope
- normalize-timestamps-without-inventing-a-timeline
- dns-resolver-logging-evidence-negative-findings
- build-an-evidence-preservation-record
content_sha256: 3a7a3716f3e09464ae75a267fa1f9e8aad6f4f4c1cb9743e10bc95e4c482d4c1
---

A troubleshooting export shows an IPv6 Router Advertisement (RA) with a Router Lifetime of zero alongside a Prefix Information option. It can be tempting to summarize this record as an endpoint having lost its IPv6 configuration. That conclusion does not follow from the advertisement. The fields describe separate protocol information; the endpoint's policy, receipt and previous state matter. The export itself may not preserve the whole message or the relevant observation interval.

For forensic review, separate three propositions: an advertisement was recorded at a defined observation boundary; fields in that advertisement support a particular interpretation under an identified specification; and an endpoint actually accepted or used that information. Only the first two propositions can normally be evaluated from the advertisement record alone.

This method is for previously acquired, authorized evidence or the supplied address-free synthetic teaching fixture. It does not send or create network packets, inspect live interfaces, solicit advertisements, modify routes, identify users or monitor a network. Use approved preservation procedures; a forensic interpretation is not an instruction to change a live configuration.

## 1. Account for each lifetime separately

The base reference is [RFC 4861, sections 4.2 and 4.6.2](https://www.rfc-editor.org/rfc/rfc4861.html), which describes Neighbor Discovery messages and the Prefix Information option (PIO). The related [IPv6 stateless address autoconfiguration specification, RFC 4862](https://www.rfc-editor.org/rfc/rfc4862.html), describes how an endpoint may form and maintain addresses. Keep these concerns separate in the examiner's data model.

| Advertisement field or observation | Evidence interpretation | What this does not establish |
| --- | --- | --- |
| Router Lifetime | Number of seconds associated with eligibility as a default router; zero advertises no default-router role for this sender | A host's complete routing table, whether a packet was forwarded, or whether all configuration information expired |
| PIO on-link flag (L) | A positive on-link indication for the specified prefix when set | That clearing the flag proves the prefix off-link; the unset flag supplies no such conclusion |
| PIO autonomous flag (A) | The prefix is proposed for stateless address autoconfiguration when the flag is set | A specific address was formed, passed applicable checks, or carried traffic |
| PIO Valid Lifetime | Advertised interval used in on-link determination and applicable address-configuration processing | The actual lifetime remaining on a host |
| PIO Preferred Lifetime | Advertised duration of preferred status for addresses created from the prefix by stateless autoconfiguration | A specific address was selected or ceased to be used |
| Recursive DNS Server (RDNSS) and DNS Search List (DNSSL) options | Separately timed DNS configuration information defined by [RFC 8106, sections 5.1–5.3](https://www.rfc-editor.org/rfc/rfc8106.html) | Which resolver a specific application used or whether a name was resolved |

RFC 4861's Router Lifetime uses an unsigned 16-bit representation. PIO valid and preferred durations use unsigned 32-bit representations, with the all-ones value interpreted as infinite rather than an ordinary finite number of seconds. Zero, infinite, finite, absent and undecodable are different states. A data-export mapping should preserve these distinctions and field widths rather than treating all nonpositive or missing-looking values as a common null. The full sender-conformance assessment is outside this article; consult the [RFC 4861 status and updates](https://www.rfc-editor.org/info/rfc4861/) if it is necessary.

[RFC 5942](https://www.rfc-editor.org/rfc/rfc5942.html), which updates the IPv6 subnet model in RFC 4861, clarifies the separation of address assignment and on-link determination. An address's configured prefix or neighbor-cache observation is not by itself the complete on-link state of a host.

Preferred and valid address states are also distinct. In [RFC 4862, sections 2 and 5.5](https://www.rfc-editor.org/rfc/rfc4862.html), expiration of the preferred period can leave an address deprecated but still valid; existing communications may continue under the specified behavior. The preferred duration declared in a PIO must not exceed the valid duration. A mismatch warrants a source/decoder reconciliation rather than an assumption that the host accepted the option. The treatment of an existing autoconfigured address can depend on the previous state and specification-defined lifetime processing. Do not implement a host-state simulator by adding one field to a timestamp.

## 2. Preserve the network and decoding boundary

The RA is link-scoped protocol evidence. Preserve the observation boundary before making joins across sources. A reused link-local router address, a changed interface assignment or an ambiguous observation-point label can produce false matches. An address, source identifier or option advertised in a message is not person attribution or a verified physical asset identity.

A review record for one observed RA should contain:

- The preserved acquisition ID and digest, exact packet/frame locator or original event ID, capture or logging source, associated interface and observation direction where known.
- The historically applicable logical link and its scope, including site or segment identity and any known forwarding/capture context. Distinguish stable inventory identifiers from local interface names.
- Native observation timestamp and documented clock source, resolution, uncertainty, capture/session limits and any gaps or truncation. Preserve reported original packet length, captured byte count and relevant decoding status separately.
- Recorded RA header fields and each individual option, including option occurrence and whether the relevant field was fully available. Retain unknown, unsupported, duplicate and partially decoded options in the provenance record.
- Decoder name, version, export settings and transformation mapping; separate original bytes from an exported or normalized derivative. Where only a derivative is available, label what can no longer be independently checked.
- Historically effective authorized configuration/change records, applicable device inventory, and any contemporaneous endpoint address and route observations, each with its own timestamps and limitations.

RFC 4861 section 6.1.2 defines message validation requirements. A protocol decoder labeling a captured message as an RA is not evidence that a given endpoint received and passed its validation checks. A checksum status may itself require qualification according to capture context and what bytes were actually retained. When evidence is incomplete, state that the requirement was not assessed. Do not replace missing evidence with a classification inferred from one successful decoder label.

The [packet capture coverage reference](/writing/pcap-packet-length-timestamp-coverage/) provides a separate method for capture lengths and timing, and the [evidence preservation record](/writing/build-an-evidence-preservation-record/) covers chain-of-custody documentation.

## 3. Treat clock and lifetime calculations as bounded interpretations

A lifetime value is not an absolute timestamp. The PIO definitions in RFC 4861 refer to advertised time relative to sending; RFC 8106 defines its DNS option lifetime relative to receipt. The endpoint's actual state transition depends on its processing, not the capture timestamp alone. There may be later observations, losses or configuration sources outside the preserved dataset.

For a narrow arithmetic worksheet, suppose an independently justified sending-time interval lies between lower and upper reference-clock seconds S-low and S-high. For an observed finite duration D, the two arithmetic endpoints S-low + D and S-high + D bound the end of the single advertised interval under that stipulated time basis. This sum is not a reconstruction of a host timer. If the only time is a collector timestamp, with no established bound on the delay or clock basis, do not substitute that timestamp for sending time.

For example, in an artificial time frame, a documented sending-time interval from second 100 through second 103 and a finite duration of 30 seconds produce an arithmetic range of 130–133. A query at 125 precedes both endpoints. A query at 131 lies between them, and the relative order against an unknown precise end is unresolved. A query at 133 is at or after every endpoint within those bounds. None of these conclusions establishes that an endpoint ever applied the advertised value, remained eligible, or forwarded a packet. The exercise uses a definite query instant; real incident timestamps can have their own uncertainty intervals, addressed in the [timeline normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/).

An observation of a later advertisement can modify the analysis, but do not automatically treat capture sequence as endpoint receipt order. A single advertisement need not contain all previously advertised options. Section 6.3.4 of RFC 4861 addresses processing information from multiple sources rather than treating one message as a full replacement snapshot. A gap between recorded messages cannot prove an absence of other advertisements.

## 4. Reproduce the closed 20-case teaching fixture

Download these five files into a new disposable directory:

- [Python arithmetic checker](/assets/labs/ipv6-ra-lifetime-evidence/check_lifetime.py)
- [Invented cases and declared expected labels](/assets/labs/ipv6-ra-lifetime-evidence/cases.json)
- [Recorded run](/assets/labs/ipv6-ra-lifetime-evidence/observations.txt)
- [Fixture instructions and limitations](/assets/labs/ipv6-ra-lifetime-evidence/README.md)
- [SHA-256 manifest](/assets/labs/ipv6-ra-lifetime-evidence/SHA256SUMS)

The standard-library checker reads only the fixed JSON fixture beside it and prints a comparison with known answers. It performs no network operations, packet handling, route changes, acquisition or file writes. On a lab system with Python and a suitable local SHA-256 utility, use:

```sh
sha256sum -c SHA256SUMS
python3 check_lifetime.py
python3 check_lifetime.py > fresh-run.txt
diff -u observations.txt fresh-run.txt
```

The digest manifest establishes the supplied files' byte correspondence, not truth or authenticity of a real incident record. The following is an excerpt from actual stdout recorded January 1, 2027:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS finite-before: 130..133:before-all
PASS finite-boundary-ambiguous: 130..133:order-unresolved
PASS finite-after: 130..133:at-or-after-all
PASS exact-deadline: 108..108:at-or-after-all
PASS zero-router: zero-advertised-interval
PASS zero-prefix: zero-advertised-interval
PASS infinite-prefix: no-finite-advertised-deadline
PASS max-width-router-is-finite: 65535..65535:at-or-after-all
PASS missing-field: unknown-field
PASS missing-send-bound: unknown-time
```

The complete transcript reports 20/20 known answers passed. The second local run matched the first byte for byte. A different Python or operating system changes the runtime header. The large Router Lifetime case tests representation width only, not a permissible sending configuration. Other cases cover missing or inconsistent values, preservation of infinity as a separate state, and PIO preferred/valid field ordering. No real platform packet decoder, device, host lifetime processing, policy or forwarding behavior was tested. The supplied worksheet labels are local teaching conventions, not protocol-defined incident classifications.

If a learner changes a case, copy the fixture first, declare the expected result in advance and preserve both versions. Delete the disposable training files after finishing; the exercise requires no operational rollback.

## 5. Reconcile an incident finding with independent evidence

Suppose an examiner has separately identified a symptom of intermittent IPv6 connectivity in a fictional business network. An authorized historical RA dataset is one candidate source for reviewing that symptom. Use the following progression:

| Review question | Additional record needed if the RA archive is insufficient |
| --- | --- |
| Did the recorded information agree with approved configuration at the time? | Dated configuration baseline and authorized change history for the relevant logical link |
| Did the affected host receive and process applicable information? | Existing endpoint-side observations or logs with independently established device, interface and time scope |
| Did routing or address state actually differ at the relevant moment? | Contemporaneous host route/address evidence, not a later inventory snapshot alone |
| Did applications experience a distinct name-resolution problem? | Existing resolver or application evidence with documented coverage; see [DNS resolver log limitations](/writing/dns-resolver-logging-evidence-negative-findings/) |
| Could a gap or discrepancy be explained by incomplete observation? | Capture, exporter, parser and retention health records including what was not collected |

A review may identify an undocumented configuration discrepancy worthy of escalation. Treat a difference as evidence to investigate, not a conclusion that an intrusion occurred. An authorized change, incomplete capture, stale inventory, transformation error or distinct logical link can each explain apparently inconsistent records. An ordinary RA observation is not cryptographic proof of sender identity or authority.

A defensible written finding names the preservation and observation identifiers, the exact observed fields, the standard section and interpretation, and the time basis used in any bounded calculation. Then separate any corroborated host state from the unresolved questions. For missing evidence, prefer a specific negative statement: the supplied records contained no matching observation within the preserved range and documented scope. Do not expand it to the entire network or assert no event occurred.

In particular, the fictional zero-lifetime example at the beginning supports interpreting the recorded router field independently of its prefix information. It cannot explain host connectivity without the other evidence lanes. This disciplined separation improves the review even when no definitive causation finding can be made.

## Primary references

- IETF [RFC 4861, Neighbor Discovery for IP version 6 (IPv6)](https://www.rfc-editor.org/rfc/rfc4861.html), September 2007, sections 4.2, 4.6.2, 6.1.2, 6.3.4–6.3.5; base specification and applicable updates.
- IETF [RFC 4862, IPv6 Stateless Address Autoconfiguration](https://www.rfc-editor.org/rfc/rfc4862.html), September 2007, sections 2 and 5.5; [status and update record](https://www.rfc-editor.org/info/rfc4862/).
- IETF [RFC 5942, IPv6 Subnet Model: The Relationship between Links and Subnet Prefixes](https://www.rfc-editor.org/rfc/rfc5942.html), July 2010.
- IETF [RFC 8106, IPv6 Router Advertisement Options for DNS Configuration](https://www.rfc-editor.org/rfc/rfc8106.html), March 2017, sections 5.1–5.3.

The sources were reviewed January 1, 2027. The fixture validates a bounded metadata arithmetic method only. Obtain qualified assistance where the actual device policy, acquisition authority or evidence interpretation remains uncertain.
