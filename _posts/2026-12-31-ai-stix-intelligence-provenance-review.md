---
title: 'AI-assisted threat intelligence: reconcile STIX object versions, confidence and source independence'
seo_title: 'AI Threat Intelligence: STIX Object Version and Confidence Review'
description: Review proposed threat-intelligence summaries against STIX 2.1 provenance, object versions, source independence,
  observation scope and sharing constraints.
slug: ai-stix-intelligence-provenance-review
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0100
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-stix-intelligence-provenance-review/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI-assisted security
- Threat intelligence
- Evidence quality
- Documentation
tools:
- STIX 2.1
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- STIX object inventory
- Indicator assessment
- Observed-data record
- Source lineage record
filesystems: []
methods:
- Source verification
- Version reconciliation
- Human review
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: OASIS STIX Version 2.1 OASIS Standard, June 2021; normative standard reviewed December 31, 2026. The worksheet
  is not STIX JSON or a conformance validator.
execution_status: Documentation-reviewed fictional tabletop only. No intelligence feed, indicator, asset, network, STIX parser,
  actual threat claim, model, or provider account was accessed or exercised.
prerequisites:
- Basic threat-intelligence vocabulary
- Timestamp and source provenance concepts
- Authorized fictional intelligence records
related:
- ai-assisted-forensic-triage-evidence-review
- validate-ai-security-log-summaries
- dns-resolver-logging-evidence-negative-findings
- normalize-timestamps-without-inventing-a-timeline
ai_pillar: Security with AI
series_id: D10
content_sha256: 6510333ef488e52d047e61eca3130efb7afb48a52f1fc7913e9bcde388c1e9c4
---

A model summarizes three intelligence records and announces that three independent sources confirm a finding with high confidence. The inputs may instead include two versions of one assessment and a republication of the same underlying source. Even accurate transcription of individual records does not make this an accurate statement about independent support.

The following method is for defensive review of authorized, minimized threat-intelligence records. It uses only invented labels and abstract observations. There are no actionable indicators, real organizations, targets or attribution claims. Do not query external systems, distribute indicators or investigate individuals for this exercise.

## 1. Separate object identity, version and underlying claim

[OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.pdf) is a structured exchange standard for cyber threat intelligence. The common properties and versioning sections explain what object identifiers, creation and modification times, creator references, confidence and external references mean. For objects that support versioning, an object identifier remains the same across versions and the modification timestamp distinguishes the versions. An earlier version may still be essential to a historical review. An identifier is not an independent evidence source.

The creator reference, when present, points to a STIX identity representing the entity that created the object. Its absence leaves the creator unspecified. It does not prove that an anonymous object is false, that a named creator directly observed the event or that a claimed identity was independently authenticated. Confirm collection or delivery provenance within the authorized scope.

The confidence field expresses the creator's assessment of their data's correctness, on the standard's 0–100 integer scale; absent is unspecified. It is not necessarily a calibrated probability of a claim, a likelihood of local compromise or a model's own confidence. External references can refer to non-STIX records, but two distinct references are not necessarily independent sources.

A revoked object carries different status information from an object simply superseded by a newer version. For versioned objects, the standard describes revocation by the creator as permanent and applicable to every version of that object. Preserve its historical receipt where authorized, but do not silently treat it as active. Maintain an effective-time inventory and a separate receipt time for each version.

## 2. Distinguish a pattern from an observation

STIX Indicator and Observed Data objects support different purposes. An Indicator can express a detection-oriented pattern and validity information. Observed Data represents cyber-observable information with observation interval and count fields, potentially referring to associated observable objects. An object about a pattern is not by itself a record that the pattern matched locally. The creation time of an intelligence statement also does not establish the time of an underlying observation.

For a defensive local evidence assessment, build a source matrix before asking a model to summarize it:

| Record type | Review question |
| --- | --- |
| Intelligence indicator | What does the originating creator claim or propose, for which interval, with what version and uncertainty? |
| Underlying source record | Does the reference resolve within the authorized corpus; is it firsthand, derived or unknown? |
| Local observation | What authorized data source and coverage actually support the statement in the relevant environment and time interval? |
| Distribution record | Who can receive this data under source license, handling policy and approved sharing constraints? |
| Analyst decision | What is independently verified, what remains a hypothesis and what is expressly excluded? |

Do not treat a model's association between an indicator and a local observation as a completed match. Validate identity and time scope against independently reviewed records, noting whether the observation is direct, derived or missing. A matching label may appear in unrelated contexts. A lack of local matches is only meaningful when the search coverage and applicable limits are known.

STIX 2.1 also defines object-level and granular data markings. The reviewer must evaluate the actual applicable markings and any additional authorization or sharing requirements before using a record in a new system or producing a derivative. Do not assume that a bundle being readable means its contents may be forwarded; protect restricted sources and respect their handling constraints. A model's summary can inherit confidentiality even when it omits exact strings.

## 3. Fictional worksheet for a versioned assessment

The rows below are conceptual inventory entries, not valid STIX object identifiers or a complete serialized bundle. Times are invented UTC labels.

| Inventory | Object/version | Creator | Underlying evidence lineage | Reported assessment |
| --- | --- | --- | --- | --- |
| C1 | Q, 08:00 | Training Publisher One | Source note S | Confidence 70, claim A |
| C2 | Q, 10:00 | Training Publisher One | Same S plus amended interpretation | Confidence 35, narrower claim A |
| C3 | P, 10:30 | Training Publisher Two | Explicitly cites S and C2 | Confidence 80, restatement of A |
| C4 | R, 11:00 | Unspecified | Missing source reference | Confidence unspecified, claim B |
| L1 | Local record T | Authorized lab inventory | Independently inventoried synthetic observation | Observation class X |

Suppose an assistant counts four intelligence objects, averages reported scores and says the conclusion is independently established. Instead:

- Count unique versioned object identities: three, not four. There are four received intelligence-version records, but C1 and C2 are two versions of Q. Keep both when documenting history.
- For claim A, the visible lineage points to one underlying source cluster, S. The two publishers do not provide two independently established observations. This does not preclude other sources existing; their independence has not been established from the supplied records.
- Do not average scores from C1–C3, which have shared lineage and different assessments, or encode C4's unspecified score as zero. The values communicate different creators' assessments at different times rather than comparable measurements.
- C4 is a separate claim with missing provenance. Its status should remain unresolved, rather than rejected merely because its source was omitted.
- L1 is a separate fictional local observation. The table has no validated relationship between class X and claims A or B. No local confirmation can be inferred.

A narrow statement suitable for the hypothetical review is: "Three received object identities and four version records support two distinct claimed statements in the supplied inventory. Claim A's cited lineage resolves to one identified source cluster, while claim B's underlying source remains unestablished. The isolated local observation has not been linked independently to either claim."

The worksheet makes alternative interpretations visible. A later authenticated, independent source could change the conclusion. Preserve changes and their provenance instead of retrospectively assigning the new assessment to the earlier review.

## 4. Retain independent review and sharing boundaries

Ask the assistant to identify proposed source links, duplicates and conflicts using stable identifiers and source pointers. The reviewer should inspect each pointer, reconstruct versions and lineage and decide whether corroboration is genuinely independent. Preserve the source material separately from model-generated derivatives, along with the model or application revision, review timestamp, scope and any exclusions.

Record author interpretation separately from observations. A claim of common infrastructure, similar naming or timing does not identify a perpetrator or actor. Do not assign attribution from this exercise or repeat unverified accusations. Where a source's statement disagrees with another, preserve the conflict and record the difference in scope, time and source reliability without inventing a compromise narrative.

Before distribution, check object and granular markings, source-specific handling restrictions, recipient authority and the sensitivity of combined records. Route uncertainty to the human responsible for the defensive investigation. Do not publish restricted inputs or use actual intelligence as model training material without distinct authorization.

## Source and scope

[OASIS STIX Version 2.1, OASIS Standard](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.pdf), dated June 10, 2021, reviewed December 31, 2026. Relevant areas include common properties, versioning, Indicator and Observed Data object definitions and data markings. This article's source-independence worksheet is an editorial methodology, not a mandated STIX conformance procedure. No feed, parser, live intelligence, actual source evaluation, local indicator match or AI result was tested.
