---
title: 'IPFIX flow evidence: sampling, counter semantics and absence limitations'
description: Separate packet and flow selection, observed and estimated counts, export
  continuity, template metadata and the limits of negative findings in sampled IPFIX
  evidence.
slug: ipfix-flow-sampling-evidence-limitations
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0061
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ipfix-flow-sampling-evidence-limitations/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Logging
- Evidence quality
- Validation
tools:
- IPFIX
- PSAMP
- Python
platforms:
- Cross-platform
- Network devices
artifact_types:
- Flow records
- Selection metadata
- IPFIX template
- Export continuity record
filesystems: []
methods:
- Coverage assessment
- Counter interpretation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Defensive network evidence review
- Network telemetry validation
- Bounded negative findings
prerequisites:
- Evidence preservation and authorized source-handling concepts
- Basic familiarity with the relevant platform and log or artifact formats
- An isolated training environment or fictional records for the exercise
version_scope: IETF RFC 7011 (September 2013), RFC 5475 and RFC 5476 (March 2009),
  IANA IPFIX registry reviewed December 31, 2026; CPython 3.12.16 on Linux x86_64
  for exact arithmetic.
execution_status: Eight known-answer exact rational arithmetic cases ran twice with
  byte-identical stdout; no packets, samples, exporters, selectors, collectors, network
  or actual performance tested.
related:
- aws-vpc-flow-log-evidence-scope
- pcap-packet-length-timestamp-coverage
- dhcp-lease-history-evidence-scope
- build-an-evidence-preservation-record
content_sha256: 2f95f244b8657eabad62fb10eb05561a1942261ffc5e39db28d9c8d8055cc5e0
---

A network-flow record can represent an aggregate of selected traffic, not a record for every connection. Even a correctly functioning exporter can intentionally observe only selected packets or flows. Finding nothing in a collector's archive therefore does not establish that no corresponding traffic crossed a network.

The examiner must establish the selection unit, sampling model and counter semantics before interpreting volume or absence. This article focuses on IPFIX and PSAMP data-model concepts and a small mathematical exercise, not AWS VPC Flow Logs' product-specific subscription and delivery behavior. The [AWS guide](/writing/aws-vpc-flow-log-evidence-scope/) covers that separate question. No network capture, exporter, collector or packet generation takes place in this article.

## 1. Identify where and what was selected

The [IPFIX protocol, RFC 7011](https://www.rfc-editor.org/rfc/rfc7011.txt), defines observations, flow records, templates and export interpretation. Flow records describe observations under a defined flow key and metering scope, not a reconstruction of every packet. [RFC 5475](https://www.rfc-editor.org/rfc/rfc5475.txt) describes packet-selection and sampling techniques, while [RFC 5476](https://www.rfc-editor.org/rfc/rfc5476.txt) specifies reporting selected packets using PSAMP mechanisms over IPFIX.

An examiner should record whether selection occurred at the packet level before aggregation, the flow level, or later at a collector or archival stage. The meaning of a reported counter changes depending on where selection occurred and what the exporter reports.

| Stage | Evidence question |
| --- | --- |
| Observation point | Which device/interface/direction and traffic class reached the observation boundary? |
| Packet selection | Were packets filtered or sampled before metering? What selection model and effective scope apply? |
| Flow metering | How were observations grouped? Which key, interval and counter representation were used? |
| Flow selection/export | Which metered records were emitted under the active configuration? |
| Transport/collector/archive | Which exported records were received, decoded, retained and included in the authorized examination? |

Sampling and filtering are different operations. Filtering may exclude an entire traffic class by policy. Selection may be systematic or stochastic and can be combined with filters or additional selection stages. If the method or its scope is unknown, report it as unknown; a numerical sampling rate alone is insufficient to identify a probability model.

The official [IANA IPFIX Information Elements registry](https://www.iana.org/assignments/ipfix/ipfix.xhtml) assigns semantics to standardized elements, while an implementation can also use enterprise-specific fields. Preserve the applicable template and metadata association rather than infer semantics from a convenient column name. Useful evidence may include the observation domain and point, selection sequence and selector IDs, selection algorithm and parameters, plus input/output counts and records describing the effective interval of settings. Availability depends on the specific exporter and its configuration; an ordinary flow export does not necessarily include PSAMP options.

## 2. Distinguish a counter from an estimate

A packet or octet total may describe selected observations or an implementation's estimated volume for a broader population. Review the exporter documentation and the preserved record template to determine which. Do not scale a counter automatically because a sampling setting exists. It may already be scaled, describe a delta or another defined scope, or be associated with a different selector and interval.

If the measurement model explicitly uses independent uniform packet sampling with known inclusion probability p, an unscaled observed packet count S can be used to estimate the population count by S/p under that model. The estimate is not a count of actually seen packets and may have substantial uncertainty. Systematic sampling, changing selection probabilities, filtering, flow sampling, aggregation and packet-dependent behavior invalidate use of that simple model without further justification.

For a fixed known population of n candidate observations independently included with probability p, the probability of observing none under that stipulated mathematical model is (1-p) raised to the power n. This is a conditional calculation, not a prediction about an actual network or proof that any unseen traffic occurred.

This distinction is useful for defensive review: even well-defined sampling can mean the absence of a matching record is weak evidence of absence. An independently observed count cannot generally be recovered from an aggregate of selected observations by reversing a simple factor.

## 3. Check export continuity separately

RFC 7011 defines the IPFIX Message Header Sequence Number as an incremental count (modulo 2^32) of Data Records sent within the applicable stream and observation domain. Template and Options Template Records do not increment it. The counter is not packet volume. Transport or exporter reset, ordering, duplicate records, session/domain scope and collector decoding can complicate continuity assessment.

A gap can warrant review for missing exported data records, but source-level sampling may intentionally leave many packets unreported even if sequence continuity is perfect. Conversely, an apparently complete collector range does not prove observation-point availability or selection coverage.

Retain template records, option metadata and exporter identities with the data. Template IDs have a scoped lifecycle and may change; interpreting a retained data record against an unrelated template can assign incorrect fields. Preserve undecodable records rather than silently dropping them from the input count. The collector's decoded table is a derivative; document parser version and mappings, errors and aggregation.

## 4. Execute a bounded arithmetic exercise

The [small Python fixture](/assets/labs/flow-sampling-evidence/check_sampling_math.py) uses exact rational arithmetic only. It calculates expected counts and the probability of zero observations for invented independent inclusion examples, compares the conditional arithmetic with predeclared known answers, and demonstrates why exact observations and estimates are different.

No packets, real addresses, flows, model fitting, sampling implementation or network interface are used. Save the script and [recorded run](/assets/labs/flow-sampling-evidence/observed-run.txt) in a new isolated directory. It requires only Python's standard library and runs with no network or filesystem inputs.

```sh
python3 check_sampling_math.py
python3 check_sampling_math.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

Select a fresh transcript filename. A different Python runtime can change the header. Delete the training files when finished. This is actual stdout from December 31, 2026:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: no candidates: 1
PASS: certain inclusion: 0
PASS: fictional half inclusion, two candidates: 1/4
PASS: fictional half inclusion, four candidates: 1/16
PASS: expected selected count: 4
PASS: one observed, estimate under stipulated model: 2
PASS: three observed, estimate under stipulated model: 6
PASS: estimate rejected at zero probability
Verified 8 known answers; no packets, exporter, sampling process, collector or network measured.
```

Two fresh executions matched byte for byte. These eight known answers validate arithmetic only. The demonstration is not evidence that sampling is independent in any product, and it does not measure capture accuracy, packet rates, missing record rates or network performance. The formula cannot be used for an unknown, systematic, nonuniform or time-varying selection process without a separately justified model.

## 5. Build a defensible scope worksheet

For an authorized export, record each observation boundary, exporter implementation and firmware/software release, observation domain/interface/direction, flow key, effective selection process and interval, template and options metadata, counter definitions, export transport/session and sequence-continuity interpretation, collector parser version, dropped or undecodable-record count, retained periods, query filters and file hashes.

For a second tabletop, assume a fictional collector export has continuous Data Record sequence numbers but the exporter operated with packet selection. A reviewer can state that the examined sequence history is consistent with continuity under the stated reset/scope assumptions. They cannot claim every packet was observed. If the archive lacks any information about whether counters are already scaled, no unqualified packet-volume total should be inferred.

Compare independent approved sources where appropriate: an interface's documented counters, preserved packet captures with known truncation and observation scope, provider flow records and application logs. Different boundaries and time semantics can account for disagreement. Do not treat a discrepancy as evidence of compromise without support or conflate network addresses with a person's identity.

A sound negative finding identifies exactly the examined record set and the observation, selection, export and query limits. In disputed matters obtain qualified technical and legal guidance. This reference authorizes no network collection or configuration changes.

## Primary references

Reviewed December 31, 2026:

- IETF [RFC 7011](https://www.rfc-editor.org/rfc/rfc7011.txt), September 2013, IPFIX protocol, §§3.1 and 5.1.
- IETF [RFC 5475](https://www.rfc-editor.org/rfc/rfc5475.txt), March 2009, packet selection and sampling models.
- IETF [RFC 5476](https://www.rfc-editor.org/rfc/rfc5476.txt), March 2009, PSAMP reporting and selection metadata.
- IANA [IPFIX Information Elements registry](https://www.iana.org/assignments/ipfix/ipfix.xhtml), reviewed December 31, 2026.

These references define protocol/model concepts; no device conformance, actual sampling coverage or performance was tested.
