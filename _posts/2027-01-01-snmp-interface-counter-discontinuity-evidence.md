---
title: 'SNMP interface counter evidence: qualify discontinuities before calculating
  traffic'
seo_title: 'SNMP IF-MIB Counter Forensics: Discontinuity and Wrap'
description: Assess preserved IF-MIB polling samples for interface scope, discontinuity
  timestamps and modulo wrap ambiguity with fourteen closed tests.
slug: snmp-interface-counter-discontinuity-evidence
permalink: /writing/snmp-interface-counter-discontinuity-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0202
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Logging
- Evidence quality
- Incident response
tools:
- SNMP
- IF-MIB
- Python
platforms:
- Cross-platform
artifact_types:
- Interface counter
- Agent uptime
- Interface inventory
- Counter discontinuity timestamp
- Polling receipt
filesystems: []
methods:
- Coverage assessment
- Counter reconciliation
- Known-answer comparison
level: Intermediate
use_cases:
- Authorized network monitoring review
- Incident reconstruction
- Examiner training
version_scope: RFC 2863 (June 2000), IF-MIB, and RFC 2578 (April 1999), SMIv2; CPython
  3.12.16 closed fixture. Vendor counters and agent implementations not tested.
execution_status: Fourteen fixed synthetic receipt cases executed twice with identical
  outputs. No SNMP client, network connection, router, credentials, or native counters
  used.
prerequisites:
- Basic counters and network interface concepts
- Authorized preserved monitoring exports
- Disposable Python directory
related:
- ipfix-flow-sampling-evidence-limitations
- pcap-packet-length-timestamp-coverage
- aws-vpc-flow-log-evidence-scope
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 6d510a63968e6399da97fb7ebe11abb9052057549fb7dfe458e500f6cc4c37cc
---

An NMS chart shows a sudden traffic spike followed by zero utilization. Before using that graph as evidence of an incident or claiming that data was transferred, an examiner needs the underlying samples, not merely a chart generated from differences. A device reboot, logical interface reconfiguration, missed polls and counter wrap can produce superficially similar shapes. This reference examines an existing, authorized monitoring export. It never requires connecting to an appliance or collecting a new SNMP response.

## Identify the measurement object

The [Interfaces Group MIB](https://www.rfc-editor.org/rfc/rfc2863.html) defines objects describing network interfaces at different layers. Its octet counters include framing according to the defined object. The 64-bit high-capacity counterparts have equivalent basic semantics but a larger value range. Neither is a file-byte total nor a measurement of application content. An octet count on a VLAN, tunnel, aggregated link or physical port can count overlapping underlying transport; summing all interfaces may duplicate the same activity.

Preserve the exact counter name and type, agent identity, interface index, a separately supported mapping to a stable interface identity and the layer or role of that interface. Collect the preserved contemporaneous mapping, topology documentation, poll interval and time basis supplied with the export. A display label can be edited or duplicated. RFC 2863 specifically anticipates that index values may change after agent reinitialization; an unchanged number after a restart is not a stable device identity guarantee.

| Field in preserved receipt | Supports | Does not itself establish |
| --- | --- | --- |
| ifIndex and inventory | Mapping to an interface row in scope | Same physical or logical object across reboots |
| Counter object and width | Measurement and numeric modulus | Application byte count or transferred file count |
| sysUpTime | Management subsystem continuity assessment | Wall-clock instant or host boot time |
| ifCounterDiscontinuityTime | Last reported interface counter discontinuity relative to agent uptime | Universal reset-free interval across unknown monitoring epochs |
| Poll receipt and elapsed time | Observed sample interval | Packet-by-packet activity or exact time of a burst |

The original agent receipt may contain counters and timestamps that were collected at slightly different moments, even if monitoring software flattens them onto one row. Record the collector's grouping method and whether sample coherence was established. Preserve original integer values: floating point representations of large 64-bit values can lose low-order digits and introduce false small deltas.

## Separate wrap from discontinuity

Under [SMIv2](https://www.rfc-editor.org/rfc/rfc2578.html), a Counter32 or Counter64 increments until its maximum then rolls over. The class has no meaningful assumed initial absolute value. A smaller later value is not automatically a reset. A larger later value does not prove a reset did not occur. RFC 2863 tells management applications to discard differences where the discontinuity marker changed, and requires the normal agent reinitialization check separately. A marker of zero indicates no reported discontinuity since management-subsystem initialization, not a date or evidence of unchanged state across unknown epochs.

The marker and uptime use finite time values. If polling gaps, uptime rollovers or unsupported object semantics prevent a continuity test, do not force the interval into the same epoch. An independently documented agent restart receipt, identity change, timestamp rollover or known missed monitoring period can make its exact difference uncertain. Similarly, do not interpolate a counter through a reconfiguration just because endpoints look plausible.

For an otherwise valid same-counter interval, the smallest nonnegative difference of raw counter integers is

```text
modulus = 2**width
minimum_delta = (new - old) modulo modulus
```

There can be other admissible differences: minimum_delta plus one or more multiples of the modulus. The smallest value is unique only when a credible conservative bound on possible counted octets rules out the next candidate. If the minimum difference itself exceeds that bound, the assumptions or samples are inconsistent; that interval cannot supply a valid rate.

As an invented arithmetic example, suppose a 32-bit counter changes from 4,294,967,293 to 4. The smallest increment is seven octets. If there is verified continuity and a credible maximum increment of 100 octets, seven is uniquely supported under that bound. If at least 4,294,967,303 octets were possible in the interval, another admissible value is seven plus 4,294,967,296. Neither can be chosen just because one looks like a familiar transfer volume.

A conservative bound is not automatically the dashboard interface speed times a rounded polling interval. Link aggregation, speed changes, interface-stack semantics, timing skew and vendor implementation details affect applicability. A 64-bit counter reduces the risk of wrap ambiguity, but does not establish validity in an unrelated epoch.

## Audit an existing monitoring report

For each disputed graph point, preserve the input samples, counter width, acquisition timestamps (including interval precision), agent and interface mapping, declared gaps and the transform version. Record which interval differences you rejected and why. Keep accepted raw octet increments separate from derived rates and account for sample interval uncertainty when presenting a rate. A dashboard might interpolate or smooth missing data; the original absence should remain distinguishable from observed zero.

Compare the interval with other available independent records, such as [flow summaries](/writing/ipfix-flow-sampling-evidence-limitations/) or packet coverage in an [authorized capture](/writing/pcap-packet-length-timestamp-coverage/). Their scopes differ. Even perfect agreement between aggregate interface and flow-byte records does not uniquely identify a file, transaction or person.

## Closed receipt lab

- [Teaching script](/assets/labs/snmp-counter-interval/check.py)
- [Observed execution](/assets/labs/snmp-counter-interval/observed-run.txt)
- [Fixture scope and run procedure](/assets/labs/snmp-counter-interval/README.md)
- [SHA-256 manifest](/assets/labs/snmp-counter-interval/SHA256SUMS)

Save the four files in a disposable local directory. Inspect the script, verify the three manifest entries, then run the fixed program with Python 3.12.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

The inputs intentionally supply a separately established fictional continuity-epoch tag and a bound in octets. They do not derive either from a guessed line rate or real uptime. The arithmetic checks compare identical counter scope, known discontinuity markers, positive interval ordering and admissible integer values. Marker changes and uncertain wrap possibilities produce named rejection reasons instead of numbers.

Observed output:

```text
ordinary: admitted-minimum-is-unique (5 octets)
unchanged: admitted-minimum-is-unique (0 octets)
one-wrap: admitted-minimum-is-unique (7 octets)
equal-after-full-wrap-possible: wrap-ambiguous
multiple-wrap-possible: wrap-ambiguous
changed-discontinuity: discontinuity
unproven-continuity: continuity-unverified
new-epoch: epoch-change
new-interface: scope-mismatch
counter-change: scope-mismatch
bound-too-low: inconsistent-bound
unordered-polls: invalid-interval
bad-sample: counter-out-of-range
64-bit-wrap: admitted-minimum-is-unique (2 octets)
PASS 14 known-answer checks
```

The model assumes monotonically counted octets within the proven epoch. It cannot establish correct equipment instrumentation or collector sampling, and it is not a detector of attacks, policy violations or anomalous traffic.

## Reporting acceptance

A defensible result would retain a series of individually admitted differences and the rejected intervals, not a single total across the discontinuities. Report the measurement object, admitted interval, modulus, continuity evidence, conservative bound and derived increment with explicit qualifications. If the aim is transfer attribution, request separately authorized application and network evidence; an interface counter alone cannot answer that question.

## References

- IETF, [RFC 2863, The Interfaces Group MIB](https://www.rfc-editor.org/rfc/rfc2863.html), June 2000, §§3.1.5–3.1.7 and interface object definitions in §6.
- IETF, [RFC 2578, Structure of Management Information Version 2](https://www.rfc-editor.org/rfc/rfc2578.html), April 1999, §§7.1.6, 7.1.8 and 7.1.10.

Primary text reviewed January 1, 2027. No native SNMP response was collected or interpreted as measured traffic.
