---
title: "DHCP lease history as forensic evidence: address reuse, scopes and clock uncertainty"
seo_title: "DHCP Lease Log Forensics: IP Address Reuse, Scope and Attribution"
description: "Review IPv4 DHCP leases, observation times and address scopes without conflating a lease with device or person identity. Includes a 20-case offline lab."
date: '2026-12-30T10:14:00-05:00'
issued: '2026-12-30'
revised: '2026-12-30'
last_modified_at: '2026-12-30T10:14:00-05:00'
version: '1.0'
doc_id: WW-F-A-0040
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: dhcp-lease-history-evidence-scope
permalink: /writing/dhcp-lease-history-evidence-scope/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Logging
- Evidence quality
- Incident response
tools:
- ISC Kea
- Windows DHCP Server
- Python
platforms:
- Cross-platform
- Linux
- Windows Server
artifact_types:
- DHCP lease records
- DHCP server logs
- Network flow records
filesystems: []
methods:
- Observation scope assessment
- Evidence correlation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Defensive network incident response
- Evidence readiness
- Bounded negative findings
version_scope: "DHCPv4 RFC 2131 (1997), RFC 3046 (2001), RFC 4361 (2006), ISC Kea 3.2.0 Administrator Reference Manual and Microsoft Windows Server DHCP guidance reviewed December 30, 2026. Closed synthetic exercise used CPython 3.12.16 on Linux 6.18.64 x86_64."
execution_status: "Two local Python executions returned identical transcripts for 20/20 known-answer synthetic lease-review cases. No DHCP server, client, packets, native lease logs, production system, timestamp parser or acquisition procedure was exercised."
prerequisites:
- Basic IPv4 addressing and subnet concepts
- Evidence preservation and timestamp uncertainty fundamentals
- Python 3.12 for the closed offline exercise
related:
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- pcap-packet-length-timestamp-coverage
- dns-resolver-logging-evidence-negative-findings
- aws-vpc-flow-log-evidence-scope
content_sha256: dcf39d53e7abfc3d51e535e09af20987c6db2851fe8a33d072a4fce5eb68cf49
---

A firewall record associates a connection with an IPv4 address. A DHCP export associates that address with a recorded client identifier. Neither record alone establishes who performed an action. Even the narrower statement that a specific device had the address at the relevant time may require considerable qualification: private address spaces can overlap, leases change, client identifiers have different semantics, and logs can represent a later snapshot rather than the interval under examination.

The defensible question is whether a documented, authorized lease record supports a candidate address association **in the correct address domain during the relevant time interval**. This is a DHCPv4 evidence-review method, not a guide to identifying or monitoring individuals or obtaining access to devices. Use previously authorized preserved records or the supplied synthetic exercise. Never use an IP address as a substitute for a person.

## 1. Separate address selection, assignment and use

[RFC 2131, sections 3 and 4](https://www.rfc-editor.org/rfc/rfc2131.html) specifies the DHCPv4 interaction and lease state machine. Interpret a source event in terms of its actual documented type rather than treating any row mentioning both an address and a client as an assignment.

| Observation | Narrowly supported interpretation | Limitation |
| --- | --- | --- |
| Discover or request | A component recorded a corresponding DHCPv4 message | Request alone is not confirmation of an allocation. |
| Offer | A server proposed an address or configuration | The client may select another offer or never complete the exchange. |
| ACK in an address allocation or renewal exchange | The server confirmed the applicable binding or renewal, within the observed exchange | Receipt at the endpoint, actual address use and user activity are different observations. |
| ACK to DHCPINFORM | A server supplied configuration to a client that already had an address | Not confirmation of a newly assigned address lease. |
| Release or decline | The corresponding message or server event was observed | A message, accepted state transition and actual endpoint behavior are not interchangeable. |
| Expiry or reclamation | The record describes the server's lifecycle state | Does not independently establish actual device power, network or activity state. |
| Current lease snapshot | The supplied dataset describes a recorded state at collection time, with its own time fields | May no longer contain superseded assignments or enough information to reconstruct a historical view. |

An address reservation or configured pool is a policy state rather than direct evidence of historical assignment. Static IP configuration, external address assignment and manually configured hosts may also be outside the lease dataset's observation boundary.

Preserve raw message or event identifiers, the recorded timestamp, the event type and the supplying system. Do not treat a server's state transition, a packet capture or a transformed SIEM row as identical evidence. The [packet capture coverage guide](/writing/pcap-packet-length-timestamp-coverage/) addresses the separate limitations of capture data.

## 2. Resolve the address domain first

The IP address by itself is an inadequate join key. Internal address ranges can be duplicated in separate sites, accounts, routing tables, VPN address spaces and isolated networks. A packet at an observation point may already have been translated by a gateway. Preserve the source observation's actual address representation; before correlating it with DHCP evidence, establish whether it corresponds to an address in the original lease domain.

A scope record should identify:

- The observation point and historically applicable network topology, including network or routing domain and subnet.
- The DHCP service and its local scope/subnet identifier, associated server instance and applicable server settings.
- The date of the scope assignment, configuration history, renewal and retention policies, and any relevant redundant servers or relay infrastructure.
- The event's address, direction and exact time representation; if translation occurred, the separately preserved records that establish the mapping.
- Whether the records cover the correct domain, service and period; missing configuration or uncertain topology remains an unresolved field.

Do not equate a subnet label from one service with a same-named subnet from another. [RFC 3046, section 3](https://www.rfc-editor.org/rfc/rfc3046.html#section-3.0) defines the DHCPv4 relay agent information option, including the circuit and remote identifier sub-options. A circuit identifier is interpreted in its relay context, and the identifiers are opaque values. The relay's actual configuration and historical trust relationship determine what physically corresponding connection, if any, those values support. The specification's security considerations assume trusted relay/server infrastructure; the presence of the option does not alone authenticate a device or person.

Likewise, [RFC 4361](https://www.rfc-editor.org/rfc/rfc4361.html) describes node-specific DHCPv4 client identifiers; it updates aspects of RFC 2131's client identity language. The client identifier may involve an IAID and DUID and need not simply equal the hardware address. Preserve the recorded client identifier and hardware-address fields independently. Do not infer a manufacturer, a unique physical device or an account from an undocumented decoding of a label. MAC randomization, reused interfaces, shared hardware, virtual devices and configuration changes create additional identity uncertainty.

DHCPv6, IPv6 address self-configuration and delegated prefixes require different evidence models and are outside this exercise.

## 3. Establish time bounds and historical state

The time fields of DHCP messages, lease databases and log exports are not automatically interchangeable. RFC 2131 describes a client computing expiry using a request's time and the received lease duration; a server's recorded lease state has a different observation point and may reflect a renewal or state transition. Consult the actual documented product and build before interpreting an expiry value.

The [Kea 3.2.0 hook documentation](https://kea.readthedocs.io/en/kea-3.2.0/arm/hooks.html) relates the client last transaction time and valid lifetime to the recorded expiry. The documentation calls out an exception for the special infinite-lifetime value in certain database storage representations. Do not blindly subtract or add a duration where an unsupported value or state is present. The latest transaction time is not necessarily the original grant time.

For each **already interpreted finite interval** in the lab, use a half-open lease interval from start (inclusive) to end (exclusive). Preserve the raw source fields, and note how, and with what confidence, any effective bounds were established. A known earlier transition may alter the applicable state; a predicted expiry is not proof that the lease survived unchanged until that time.

Represent the observed event time as a closed uncertainty interval, not a reconstructed precise timestamp when the evidence cannot support one. A candidate matches at least some of the event window only if:

```text
lease_start <= event_max  AND  event_min < lease_end
```

A *single* recorded interval covers the entire event window only if:

```text
lease_start <= event_min  AND  event_max < lease_end
```

These are explicitly defined interval conventions for this finite synthetic model, not universal DHCP database rules. Lease rows covering only part of the uncertainty interval do not support one unambiguous association. In the supplied fixture, a transition at second 20 means that the old row's half-open interval ending at 20 excludes the event at 20, and a new row beginning at 20 includes it. If the underlying observation is only known to lie between seconds 19 and 21, both recorded identifiers are candidates. Do not pick whichever start time is closer.

Retain timestamp precision, timezone attribution, known clock accuracy and any export-time changes. The [timestamp normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/) shows why a normalized UTC display alone cannot establish clock agreement.

## 4. Distinguish a surviving record from an audit history

For ISC Kea 3.2.0, the [DHCPv4 server reference, lease storage and lease file cleanup](https://kea.readthedocs.io/en/kea-3.2.0/arm/dhcp4-srv.html#lease-storage) documents memfile persistence and cleanup, as well as supported relational backends. The ordinary memfile file may contain appended updates before cleanup, but cleanup discards superseded entries as part of maintaining lease state. Thus a current file is not automatically a durable append-only audit archive, and several surviving rows might represent updates rather than independent bindings. Preserve whichever authorized consistent backup and historical audit material actually exists; do not reload or run cleanup against evidence to make a file easier to read.

For Windows Server 2016 through 2025, consult the documented [DHCP Server event channels](https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-server-events) and [Microsoft DHCP troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/troubleshoot-dhcp-guidance). The latter describes DHCP Server service logs, which carry additional lease and DNS-update information, and gives the default log location under the Windows system directory. The actual deployment's retention, export, time interpretation, configuration and version must be checked; a channel name or a document saying that auditing is enabled by default is not proof that relevant records survived. Refer to the [Windows event-log preservation guide](/writing/preserve-windows-event-logs/) before treating a derived event export as a complete record.

A planning worksheet for an authorized review should contain a separate row for each log stream, snapshot, backup, configuration record and derivative:

| Field | Completion criterion |
| --- | --- |
| Authority and scope | Approved question, permitted services and time window; unrelated material excluded |
| Source context | Product/patch, service instance, network domain, identifier field definitions and upstream/downstream topology |
| Source lifecycle | Creation, collection time, effective configuration, retention, cleanup, overwrite or failover history |
| Integrity and lineage | Preserved copy identifier, SHA-256, authority, collector, parser/version, transformations and raw row references |
| Consistency | Source-specific snapshot method and database consistency limits, if relevant |
| Coverage | Known time extent, interruptions, gaps, duplicate/overlapping records, unavailable peer archives |
| Findings | Candidate(s), interval comparison, conflicting records, time and identity uncertainty, review status |

Document uncertainty when retention or redundant server coverage cannot be established. Do not manufacture an old lease snapshot from today's state. A missing row in the supplied data is not evidence that a device was absent, inactive, or unconnected. Stop expansion to additional sources when the permitted evidence question is answered or its limits established. See the [preservation record checklist](/writing/build-an-evidence-preservation-record/) for integrity and derivative documentation.

## 5. Reproduce the bounded decision method offline

Download the files into a new empty folder:

- [review_lease_scope.py](/assets/labs/dhcp-lease-scope/review_lease_scope.py)
- [lease-cases.json](/assets/labs/dhcp-lease-scope/lease-cases.json)
- [observed-run.txt](/assets/labs/dhcp-lease-scope/observed-run.txt)
- [Lab instructions and data dictionary](/assets/labs/dhcp-lease-scope/README.md)

This laboratory uses fictional domains, opaque labels and documentation-reserved IPv4 addresses. Each case is independent. The JSON supplies preinterpreted intervals in a common fictional clock, source type and coverage preconditions; it does not implement a native DHCP lease parser, perform identifier resolution, derive lease state from individual protocol events or test a DHCP implementation.

Run the script in the new folder using the local Python executable. It reads only the adjacent supplied JSON and writes no files itself; redirection creates a new replay transcript. No service or live network is needed.

```sh
python3 review_lease_scope.py > replay.txt
cmp observed-run.txt replay.txt
```

Inspect the 20 expected statuses in the JSON independently of the implementation. Coverage is supplied as a teaching assumption, not determined by the script. Matching candidates are checked only against the supplied domain and address. A current snapshot is deferred rather than used as historical evidence. Offers alone are excluded from the binding-row comparison. The logic requires a single interval covering the entire observation window for a positive consistency status and does not attempt to merge consecutive rows.

The following lines are from the actual December 30, 2026 execution on CPython 3.12.16, Linux 6.18.64 x86_64 (intervening lines omitted; full output in the linked transcript).

```text
08-half-open-end: NO_MATCH_IN_SUPPLIED_ROWS | -
09-reused-at-end: LEASE_ROW_CONSISTENT | beta
10-uncertainty-spans-reuse: MULTIPLE_CANDIDATES | alpha, beta
11-conflicting-intervals: MULTIPLE_CANDIDATES | alpha, beta
12-uncertainty-at-start: TIME_BOUNDARY_UNCERTAIN | alpha
13-uncertainty-at-end: TIME_BOUNDARY_UNCERTAIN | alpha
14-covered-window: LEASE_ROW_CONSISTENT | alpha
15-positive-limited-coverage: MATCH_COVERAGE_LIMITED | alpha
16-absence-limited-coverage: NO_MATCH_COVERAGE_LIMITED | -
17-missing-identifier: IDENTIFIER_INCOMPLETE | -
18-same-label-duplicate: LEASE_ROW_CONSISTENT | alpha
19-noncontinuous-single-label: TIME_BOUNDARY_UNCERTAIN | alpha
20-other-scope-overlap: LEASE_ROW_CONSISTENT | alpha
PASS: 20/20 known-answer cases; input SHA-256 dbe814a9917ee6713106da8ba72340cf26a88fde3ddeae878fde5114d5dec1cb
```

Two executions independently read the fixture and produced byte-identical transcripts. The script also checks that the input bytes are unchanged. This establishes deterministic known-answer behavior for this supplied model, **not** validation of a native DHCP server, lease parser, identity or collection method. The fixture models finite binding intervals only, including conservative rejection of ambiguous boundaries; no assessment of invalid native records or real timestamp conversion was made. After review remove only your generated replay transcript if it is no longer needed.

## 6. Report the actual evidentiary association

A useful result for a defensive incident review starts with the network observation and its exact address domain, then records the independent candidate lease observation and scope. A later authorized corroborating source might address a different part of the question: an endpoint interface inventory at a documented time, network access authentication logs at a known observation point, or a gateway record for a specific translation. None can be presumed available or treated as independent merely because a collector formatted it differently.

For an invented training finding:

> The historical training export contained a binding row for 192.0.2.44 in lab-a labelled beta, spanning second 20 in the specified clock. A preceding row labelled alpha ended at that second. The observation at second 20 is consistent with the beta row under the finite half-open interval convention. If clock uncertainty instead spans seconds 19–21, both labels remain candidates. The records do not establish that a device used the address or identify a person.

Do not write that a client identifier is a unique asset, that a network interface is an account, or that an authenticated account proves the human actor. Distinguish verified observations and identification hypotheses in the report. Where historical scope cannot be established, state exactly which service, export or clock reconciliation remains missing instead of escalating an inferred identity into a fact.

**Acceptance condition:** a second reviewer can start with the authorized source manifest, reproduce the candidate selection, account for all matching and competing intervals, and articulate the evidence limit. Seek an appropriately qualified examiner for interpretation beyond the documented scope. This educational method does not establish legal admissibility or authorize examination.

## References and scope

The following primary sources were reviewed December 30, 2026. Use the deployment's exact product and version documentation when applying a technique to a new environment.

- IETF, [RFC 2131 — Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131.html), March 1997, especially sections 3 and 4.
- IETF, [RFC 3046 — DHCP Relay Agent Information Option](https://www.rfc-editor.org/rfc/rfc3046.html), January 2001, sections 3 and 5.
- IETF, [RFC 4361 — Node-specific Identifiers for DHCPv4](https://www.rfc-editor.org/rfc/rfc4361.html), February 2006.
- ISC, [Kea 3.2.0 DHCPv4 server](https://kea.readthedocs.io/en/kea-3.2.0/arm/dhcp4-srv.html) and [hook libraries reference](https://kea.readthedocs.io/en/kea-3.2.0/arm/hooks.html).
- Microsoft, [DHCP server events](https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-server-events) and [DHCP troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/troubleshoot-dhcp-guidance).
