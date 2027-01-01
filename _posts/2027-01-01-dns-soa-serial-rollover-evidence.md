---
title: 'DNS SOA serial evidence: compare rollover without inventing a zone-change
  timeline'
seo_title: 'DNS SOA Serial Forensics: Rollover and Version Order'
description: Review preserved authoritative-zone SOA serials, rollover, half-space
  ambiguity and snapshot evidence with fourteen closed arithmetic checks.
slug: dns-soa-serial-rollover-evidence
permalink: /writing/dns-soa-serial-rollover-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0199
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- DNS
- Evidence quality
- Incident response
tools:
- DNS
- SOA
- Python
platforms:
- Cross-platform
artifact_types:
- SOA resource record
- Zone snapshot
- Serial number
- Transfer receipt
filesystems: []
methods:
- Pairwise serial comparison
- Zone snapshot provenance
- Known-answer comparison
level: Intermediate
use_cases:
- Authorized DNS change review
- Zone-version reconciliation
- Examiner training
version_scope: RFC 1982 (August 1996) serial arithmetic; RFC 1035 (November 1987)
  §3.3.13 SOA record definition. CPython 3.12.16 offline.
execution_status: Fourteen closed synthetic comparisons executed twice with matching
  output. No DNS query, transfer, server software, production zone or live resolver
  used.
prerequisites:
- DNS authoritative versus recursive basics
- Existing authorized zone records
- Disposable Python directory
related:
- dns-resolver-logging-evidence-negative-findings
- dnssec-validation-state-evidence
- normalize-timestamps-without-inventing-a-timeline
- forensic-finding-reproduction-record
content_sha256: 45905fcc5115b829768ef6d864ea185b2be003473c86d43a587f1bdf3424de6b
---

Two authorized DNS administration exports report the same zone with SOA serials 4294967295 and 0. Which state is later? Ordering the values as ordinary integers reverses their protocol-defined comparison. Yet the correct serial comparison still cannot tell which record changed, when a transfer completed, or what an individual user resolved. Treat serial arithmetic as one small part of the evidence model, not a substitute for dated zone snapshots.

The discussion concerns review of already preserved, authorized authoritative-zone evidence. It provides no live lookup, zone-transfer procedure, network query, edit or administrator operation.

## Distinguish authoritative version from observation

The [SOA record definition](https://www.rfc-editor.org/rfc/rfc1035.html) includes an unsigned 32-bit serial field representing the original zone copy's version, retained across transfers. This field is distinct from the refresh and retry parameters, the expiry period and the SOA record's other values. Those parameters govern protocol behavior; none supplies the acquisition instant of the record.

An authoritative server's serial is one observation of a named zone served in a particular context at a particular time. Different authoritative replicas can have different versions during propagation; distinct configured views can intentionally present different content. An approved archived configuration artifact can represent an intended state rather than evidence of what an instance actually served. A recursive cache can reflect earlier answers. Logs that show a transfer attempt are not necessarily evidence of successful installation on a secondary.

For each preserved record, retain the following examination context.

| Context | Why needed |
| --- | --- |
| Zone name, class and authorized view identifier | Avoid comparing unrelated namespaces or distinct views |
| Source role and separately established instance identity | Separate origin, secondary, cache or management export |
| Serial in original representation and exact integer conversion | Preserve the numeric input; avoid treating it as a timestamp |
| Source acquisition time, time basis and precision | Keep observed chronology distinct from logical version preference |
| Full record-set export or preserved relevant subset, hash and coverage | Establish whether actual RRset content comparison is possible |
| Transfer/notification event scope and completion receipts | Distinguish attempted operations from confirmed served state |

A convention such as YYYYMMDDxx for an editable source file may be useful to administrators but is not mandated by the serial arithmetic standard. Do not parse a serial that resembles a calendar date as proof of a change time without independent documented evidence of the convention and its application.

## Pairwise comparison within a 32-bit space

[RFC 1982](https://www.rfc-editor.org/rfc/rfc1982.html) specifies a finite serial space and limits permitted increments. For the DNS 32-bit field, compare old and new by taking the nonnegative remainder of their difference modulo 4,294,967,296. Here old and new are merely labels for the candidate comparison; their chronology has not been proven.

| Difference after modulo | Pairwise relation for new relative to old |
| --- | --- |
| Zero | Equal numeric serial |
| 1 through 2,147,483,647 | New follows old |
| Exactly 2,147,483,648 | Ordering undefined |
| 2,147,483,649 through 4,294,967,295 | New precedes old |

The last row does not prove a recording error; it expresses only the standard's pairwise relation. Incrementing from 4294967295 to zero is valid rollover. The two possible directional comparisons at exactly half of the number space have no defined ordering. Forensic review must not treat any implementation’s chosen tie-break as protocol-defined ordering; RFC 1982 leaves that result undefined.

Do not sort a pile of unrelated historic serial values with this comparator. Pairwise preferences across arbitrary values need not be globally transitive. For example, 0, 1610612736 and 3221225472 express a three-way cycle under pairwise comparison. This does not represent a proven valid zone history; it demonstrates why comparison cannot reconstruct one without independently bounded progression and recorded observations. A serial can be reused after a sufficiently long history. Equal observations do not alone establish identical contents.

## Investigate a discrepancy without a new query

Start with the existing snapshots rather than network interaction. Document each artifact's retrieval provenance and the exact question being examined. If the question concerns the state of a secondary, distinguish its own recorded SOA from a primary's later report. If the question concerns a changed address, compare the relevant record sets of preserved snapshots, retaining owner names, type/class, TTL and RDATA under a documented canonical representation where applicable. Keep the original source bytes and any normalized view separate.

If two snapshots with equal serials have different record sets, record the discrepancy rather than declaring them the same version. A restored backup, configuration view mismatch, incomplete export, defective administration or an intentional versioning change could contribute. The serial itself cannot decide among them. If different serials accompany equivalent observed records, consider whether the collected subset omits the actual differences or administrative changes affected unrelated records. Do not manufacture missing snapshots out of transfer journal labels.

Where event records show a failed or incomplete transfer, the candidate newer serial at the source does not establish that the intended receiver served it. Independently documented secondary snapshots and service receipts are stronger evidence of the receiver's observed state. For user-specific resolution questions, see separately [resolver log coverage](/writing/dns-resolver-logging-evidence-negative-findings/) and [DNSSEC validation state](/writing/dnssec-validation-state-evidence/). The serial number is neither a cryptographic seal nor a user activity record.

## Reproduce the serial arithmetic

- [Teaching script](/assets/labs/dns-soa-serial-order/check.py)
- [Observed execution](/assets/labs/dns-soa-serial-order/observed-run.txt)
- [Fixture scope and run procedure](/assets/labs/dns-soa-serial-order/README.md)
- [SHA-256 manifest](/assets/labs/dns-soa-serial-order/SHA256SUMS)

The Python fixture has no input or network access. Download the four files and inspect the script before running it in a disposable directory.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

The permitted sample values are exact integers in the unsigned 32-bit range. It checks ordinary order, rollover in both directions, equal values, the half-space boundary, invalid values and a three-value cycle. The last check specifically prevents the arithmetic from being mistaken for a global chronology reconstruction algorithm.

Observed output:

```text
regular: new-follows-old
reverse: new-precedes-old
same: equal
rollover: new-follows-old
rollover-distance: new-follows-old
rollover-reverse: new-precedes-old
half-space: undefined-half-space
half-space-reverse: undefined-half-space
just-below-half: new-follows-old
just-above-half: new-precedes-old
out-of-range: invalid
negative: invalid
text: invalid
arbitrary-three-value cycle: observed
PASS 14 known-answer checks
```

The code is not a DNS protocol implementation, parser or verification of any name server's behavior. It measures neither replication lag nor query performance. It tests only the specified arithmetic on wholly synthetic values.

## Report the bounded finding

A suitable result identifies the source artifacts, precise zone and view scope, raw serials and observed collection chronology. Next state the pairwise result and the applicable standard. Separately report any independently observed record-set differences, transfer completion evidence and gaps. An undefined pairwise comparison remains undefined even if the artifacts have reliable timestamps; those timestamps can order observations, not resolve the arithmetic ambiguity. Do not infer unauthorized modification, attack attribution or an affected user from serial differences.

## References

- IETF, [RFC 1982, Serial Number Arithmetic](https://www.rfc-editor.org/rfc/rfc1982.html), August 1996, §§2–4.
- IETF, [RFC 1035, Domain Names — Implementation and Specification](https://www.rfc-editor.org/rfc/rfc1035.html), November 1987, §3.3.13.

Primary definitions reviewed January 1, 2027. No production or third-party DNS data was accessed.
