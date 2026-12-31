---
title: 'AI network security analytics: qualify a flow-volume anomaly before escalation'
seo_title: AI-Assisted Network Flow Anomaly Review and Coverage
description: A defensive method for checking an AI-proposed network anomaly against
  comparable observation windows, collector coverage, units, and deterministic flow
  totals.
slug: ai-network-flow-baseline-coverage-comparison
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0085
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-network-flow-baseline-coverage-comparison/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI-assisted security
- Network evidence
- Evidence quality
- Logging and monitoring
tools:
- IPFIX
- Evidence worksheet
platforms:
- Network devices
- Cross-platform
artifact_types:
- Flow record export
- Collector health record
- Baseline window
- Analyst disposition
filesystems: []
methods:
- Coverage assessment
- Deterministic reconciliation
- Human review
level: Intermediate
use_cases:
- Security operations
- Defensive monitoring
- Examiner training
version_scope: IETF RFC 7011 (September 2013), section 3.1 and 9.3, verified errata
  4396; NIST AI 600-1 (July 2024), section 2.2. Source review December 31, 2026. Vendor-neutral
  example; no specific exporter/collector product claims.
execution_status: Documentation-reviewed method and manually reasoned fictional tabletop
  only. No network, packets, exporter, collector, SIEM, model, or anomaly detector
  exercised.
prerequisites:
- Basic flow records and counters
- Evidence provenance
- Ability to compare arithmetic totals
related:
- ipfix-flow-sampling-evidence-limitations
- aws-vpc-flow-log-evidence-scope
- validate-ai-security-log-summaries
- ai-soc-alert-enrichment-case-promotion-evidence
ai_pillar: Security with AI
series_id: D05
content_sha256: 9928dd56bbb0a7faecafa1ed2276c51ecea9697f6c2dc906c9b8fe4bcacbf048
---

A model sees a network traffic dashboard and suggests an unusual increase in outbound communications. Before treating that statement as an incident, establish whether the compared numbers describe the same population. A new observation point, a short collection interruption, a different counter or changed normalization can look like an anomaly even if the underlying activity has not changed.

The purpose of this guide is to qualify a model-proposed **volume comparison**, rather than to estimate true traffic from sampled records or build a detection algorithm. It describes an independent reference lane against which analysts can assess an AI-produced claim. It does not use an actual model, detector or network capture. The teaching table contains invented aggregate records with no real endpoints or identifiers.

## 1. Define the measurement contract

[IETF RFC 7011](https://www.rfc-editor.org/info/rfc7011/) defines the IP Flow Information Export protocol and describes its observation points, observation domains, template scope and message sequence counters. The protocol exports flow information, not a guarantee that all packets traversing an enterprise have been seen.

Before a comparison, document the collection contract:

| Field | Why the comparison depends on it |
| --- | --- |
| Observation point, exporter, domain and transport/session context | A flow seen twice along a path may not represent twice the activity. Domain IDs are not global device identities. |
| Population, direction and aggregation | An outbound-only series cannot be compared directly with another series containing both directions. |
| Counter definition and unit | Flow count, packet count, octet count and estimated octets are different measurements. Decimal MB and binary MiB are not equal units. |
| Window definition | The comparison needs an event-time assignment rule such as flow ending time, not a mixture of arrival time and flow end time. |
| Sampling and normalization | The selection and any weighting must have a consistent documented meaning. |
| Missing records, templates and collector status | Rows accepted by the parser may still omit parts of the measured interval. |

The RFC assigns meaning to the sequence number within an exporter stream and observation domain. Its [inline verified errata](https://www.rfc-editor.org/rfc/inline-errata/rfc7011.html) clarifies the sequence definition in section 3.1. Gaps, resets, duplicate delivery and out-of-order messages need separate investigation. Do not interpret an apparent discontinuity as a direct count of missing application actions. A continuous sequence is also not proof that the observation point metered all intended traffic.

An AI proposal should cite the approved measurement contract and reference an input extract by immutable identifier. An attractive chart is not a substitute for missing contract fields.

## 2. Compare only qualified windows

Define an analysis population in plain language before aggregating:

- one designated observation boundary, measured in one direction;
- one documented selection policy and unchanged exporter configuration;
- retained rows whose flow-ending time falls within a half-open interval (inclusive start, exclusive end);
- the same octet counter semantics and transformation rules;
- the same expected duration, plus independently reviewed coverage status.

This is only one defensible population definition; a flow that spans an interval can contribute differently when allocated by start time, end time or a separate interval splitting method. State which choice was used and why. Never silently switch choices between the baseline and candidate.

Maintain two outputs: an aggregate and a collection-qualification flag. The aggregate can be a correct sum of the available rows while the qualification flag is still uncertain. A missing source is not an observed zero.

## 3. Fictional tabletop: three comparison decisions

The following table represents arbitrary training summaries, not an exporter capture or test result. All octet counts are already in decimal MB. There are no actual dates, addresses, traffic records or customers.

| Window | Contract | Retained volume | Collection status |
| --- | --- | ---: | --- |
| B1 | alpha, outbound, unsampled, flow end, 60 minutes | 100 MB | Complete for the stipulated fictional scope |
| B2 | alpha, outbound, unsampled, flow end, 60 minutes | 120 MB | Complete for stipulated scope |
| C1 | alpha, outbound, unsampled, flow end, 60 minutes | 150 MB | Complete for stipulated scope |
| C2 | alpha, outbound, unsampled, flow end, 60 minutes | 160 MB | Unresolved gap of unknown size |
| C3 | beta, both directions, estimated volume, 60 minutes | 220 MB | Complete for a different stipulated scope |

For the training baseline, the simple mean of B1 and B2 is 110 MB. The C1 row is directly comparable under this fictional contract: the retained value is 40 MB above that mean, approximately 36.4 percent. Two observations are insufficient to establish an operational normal distribution or robust baseline. Even a perfectly correct arithmetic summary cannot establish whether the difference is routine or suspicious.

C2's retained sum is larger but incompleteness invalidates the direct comparison as a complete-window statistic. Keep the 160 MB observation and the gap together. Dividing by the number of apparently covered minutes may be inappropriate if traffic intensity varied and coverage duration is itself uncertain.

C3 changes multiple attributes simultaneously. Its value is not a candidate for this baseline; create a separately scoped comparison only if compatible historical records exist. Do not multiply or divide by a guessed sampling factor to manufacture comparability.

Suggested review of fictional model text:

| Model proposal | Review disposition |
| --- | --- |
| C1 is 36 percent above the two-window average and warrants context review | Arithmetic supported; retain the small-baseline qualification. |
| C2 proves an increase because no other traffic was recorded | Reject the completeness implication; preserve the recorded subtotal and unresolved gap. |
| C3 is exactly twice normal | Reject mixed scope and counter semantics. |
| Increased volume identifies a real person or proves data theft | Reject attribution and cause; flow summaries do not establish either on their own. |

These are expected paper-exercise decisions, not measured detector accuracy.

## 4. Separate arithmetic verification from incident review

Resolve the candidate window without giving the model control of the authoritative query, threshold or incident disposition. An approved, reproducible transformation can recompute totals from an already authorized extract and compare them with the model's numbers. Record the source revision, predicate, timestamp conversion, units, included row count, omitted row count and numeric result. Review grouping keys and duplicate handling independently. Preserve the unfiltered retained source before creating derivatives.

The [NIST Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), section 2.2, describes how generative systems can produce confident falsehoods. A numerical assertion from generated text therefore needs the same source-level review as a textual assertion. An analyst may use generated summaries to identify questions, but cannot substitute a model's self-reported confidence for source coverage.

A separate investigation lane can compare authorized business-change records, known transfer windows, configuration history and other independent context. Those are additional observations, not a justification to broaden collection without authority. Keep proposed explanations distinct from substantiated observations. An unexpected number can trigger review without automatically labeling a host compromised.

## 5. Acceptance record and stop conditions

For each comparison record its exact scope, baseline and candidate source IDs, deterministic aggregate, coverage verdict, model text, analyst corrections and disposition. Require a documented reason where the proposed disposition changes after review. Retain previous revisions rather than replacing the first incorrect proposal.

Stop and ask the relevant source owner for clarification if the exporter mapping, counter semantics, retention or gap status cannot be verified using authorized records. Do not probe live networks, enable further capture, or export unrelated traffic to a model. Maintain privacy and redaction boundaries and do not retain unnecessary endpoint details in the review record.

This workflow improves the interpretability of an anomaly claim. It is neither a measured performance evaluation nor a guarantee of identifying all abnormal communications.
