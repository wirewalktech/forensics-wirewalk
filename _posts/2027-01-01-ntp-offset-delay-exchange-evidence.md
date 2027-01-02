---
title: 'NTP timing evidence: distinguish the four-timestamp estimate from a proven
  clock correction'
seo_title: 'NTP Evidence: Four Timestamps, Offset and Delay'
description: Calculate NTPv4 offset and delay in exact classroom cases, including
  asymmetric paths, incomplete receipts and limits on defensible cross-clock event
  ordering.
slug: ntp-offset-delay-exchange-evidence
permalink: /writing/ntp-offset-delay-exchange-evidence/
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0258
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Time synchronization
- Network evidence
- Evidence quality
tools:
- NTP
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- NTP timestamp receipt
- Clock sample
- Delay estimate
- Offset estimate
filesystems: []
methods:
- Clock scope reconciliation
- Known-answer validation
- Uncertainty documentation
level: Intermediate
use_cases:
- Incident timeline review
- Clock evidence reconstruction
- Examiner training
version_scope: RFC 5905 (June 2010) §8, four-timestamp on-wire equations, not a client
  implementation; fixed CPython 3.12.16 cases.
execution_status: 10 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native service, real account, network, hardware, performance
  or production operation tested.
prerequisites:
- Timestamp semantics
- Known clock domains
- Disposable local Python environment
related:
- normalize-timestamps-without-inventing-a-timeline
- ai-timeline-partial-order-clock-intervals
- pcap-packet-length-timestamp-coverage
content_sha256: 66351c02b59e4b9f82393c2ce8f35b3539e526f9ec83d6fe602cd6c2f6ee0b08
---

An incident report may be asked to establish whether an endpoint log preceded a server-side request. Correcting all source event times by the numerical offset shown in a later time-service receipt can look precise while changing the actual ordering. The offset estimate depends on a particular exchange, assumptions about the two clock domains and the network path. A report should not erase that dependency.

This article examines NTPv4 timing receipts supplied under an approved review. It describes the four-timestamp relationship in [RFC 5905](https://www.rfc-editor.org/rfc/rfc5905.html), §8, using small exact rational values to test the algebra. It does not send timing packets, inspect live hosts, alter synchronization settings or simulate clock manipulation. The procedure is intended to help an examiner evaluate previously preserved records, not configure an operational time service.

## 1. Identify the four observation boundaries

In a matched exchange, endpoint A sends a request at its clock value T1. Endpoint B receives it at its own clock value T2 and transmits a response at T3. Endpoint A receives the response at T4, measured in A's clock. The server's returned receive and transmit timestamps cannot be replaced with the client-side packet capture arrival time. A capture may have a third clock and capture positioning delay of its own.

Record the approved source identities, request/response association, clock source and timestamp origin for every field. Different received records can reuse textual labels even where the source device was rebuilt. Do not calculate across independently sourced or unmatched requests and responses. The RFC describes correspondence and duplicate checks in the exchange state; this worksheet assumes that the supplied match was established elsewhere using the source-specific protocol and acquisition evidence.

Keep raw timestamp fields alongside the decoded values. The classroom uses already decoded, signed, short millisecond values in a common illustrative scale. Actual timestamp representation, era context, wrap, leap/service-time semantics, precision and source-specific normalization require separate technical assessment. Subtracting formatted date text by hand or rounding to whole seconds before computing a difference can introduce additional error.

## 2. Keep two calculated quantities distinct

Let the estimated offset of B relative to A be theta, and the calculated round-trip delay after subtracting B's internal processing interval be delta. The standard's equations, expressed symbolically, are:

`theta = ((T2 - T1) + (T3 - T4)) / 2`

`delta = (T4 - T1) - (T3 - T2)`

A positive theta means the inferred B clock is ahead of A for this calculation; it is not the A-minus-B value. The units follow those of the decoded inputs. If T1=0, T2=130, T3=150 and T4=80 in milliseconds, the computed offset is 100 ms and residual round-trip delay is 60 ms. The two inputs from B are from a different clock: T3 need not be less than T4 for the exchange to be coherent. Only the two within-clock intervals must be interpreted under consistent clock assumptions.

For the negative-offset case the same processing and residual delay occur while the estimated signed relationship reverses. Preserve that convention explicitly before deriving event timestamps. A zero or small computed offset does not demonstrate that either clock had the correct absolute UTC time.

## 3. Asymmetry makes the estimate conditional

Consider a simple fixed-offset model with no rate error during the exchange. The true B-minus-A offset is O; the outward path costs d1 and the return path d2. The offset estimate is O + (d1 - d2)/2 and the residual delay is d1 + d2. Thus the estimate equals the true offset only if the two path delays are equal in this model. For O=100 ms, a 10-ms outward and 50-ms return path yield theta=80 ms, although the residual remains 60 ms. The symmetric positive and asymmetric worksheet rows deliberately have this equal residual and differing estimates.

This is an arithmetic illustration, not a measured path. With nonnegative delays, the simple model bounds the asymmetry component by half the residual. It does not bound all real error: timestamp acquisition, systematic asymmetry, rate change, source error, imperfect matching, clock adjustments and implementation behavior introduce further uncertainty. Distinguish calculated residual from NTP filtering, dispersion, jitter or root quality indicators; the standard treats those as additional timing statistics. One sample is not a complete disciplined clock state.

A negative residual in the classroom worksheet is labeled for review. RFC timing implementations can encounter negative computed delays in particular clock-frequency circumstances, and the worksheet is not a standards implementation or a verdict of impossible transmission. A reversed local-clock order similarly requires compatible clock/decode evidence before interpretation; it might reflect a clock change or unsuitable inputs rather than an event that occurred before itself.

## 4. Tie clock evidence to an event interval

| Evidence item | Defensible use | Do not infer |
| --- | --- | --- |
| Matched four-timestamp receipt | Offset and residual-delay computation for that exchange | True absolute UTC or path symmetry |
| Mismatched or incomplete receipt | Unresolved estimate | Zero offset |
| Source synchronization status | Reported state when observed | Continuous state outside observation |
| Separate event timestamp | Original source-clock observation | Cross-clock order without adequate relation |

Preserve sampled source time, interval, extraction provenance and any source clock adjustment record. If a past event lies far from the sample, continuity and rate/step behavior are independent questions. Do not blindly apply a later estimate to an earlier event. Instead retain original values, record any supported correction interval and explain which proposed orders remain compatible with uncertainty. See [timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/) for retaining original values and [partial-order clock intervals](/writing/ai-timeline-partial-order-clock-intervals/) for reasoning about overlapping intervals.

The exercise calculates exact fractions so a value such as 8.5 ms is not silently truncated. It flags incomplete/unmatched rows, inconsistent local order and negative residual according to its classroom policy. It neither decodes NTP binary timestamps nor checks authenticity, clock accuracy, precision or real network behavior. A report may reproduce a sample calculation, state the sign convention and conditions, and decline a cross-clock ordering conclusion where the supporting interval cannot be established.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/ntp-four-timestamp-receipts/check_receipts.py)
- [Observed output](/assets/labs/ntp-four-timestamp-receipts/observed-run.txt)
- [Instructions and scope](/assets/labs/ntp-four-timestamp-receipts/README.md)
- [SHA-256 manifest](/assets/labs/ntp-four-timestamp-receipts/SHA256SUMS)

Save the four linked files together in a new classroom directory, inspect the script, check the listed byte hashes and execute only the local teaching script. It uses fixed synthetic values and Python's standard library.

```sh
sha256sum --check SHA256SUMS
python3 check_receipts.py
```

Actual captured stdout from CPython 3.12.16, repeated identically:

```text
symmetric positive: 100/60 ms (offset/delay)
symmetric negative: -100/60 ms (offset/delay)
asymmetric: 80/60 ms (offset/delay)
half unit: 17/2/3 ms (offset/delay)
missing: unavailable
unmatched: unavailable
server order: inconsistent-local-order
client order: inconsistent-local-order
negative residual: negative-residual-review
zero residual: 10/0 ms (offset/delay)
PASS 10 known-answer checks
```

No vendor service, production data or native protocol implementation was tested. These known answers check the defined classroom method only. A passing manifest confirms the delivered bytes listed in it, not their origin or completeness. Preserve the script, fixture version and exact output separately from the original evidence in any documentation-only review.

## Sources

- IETF, [RFC 5905: Network Time Protocol Version 4](https://www.rfc-editor.org/rfc/rfc5905.html), June 2010, §§4 and 8, especially the four-timestamp exchange and offset/delay equations.

Primary documentation reviewed January 1, 2027 ET.
