---
title: 'AI observability evidence: separate trace sampling, model identity and sensitive
  content capture'
seo_title: OpenTelemetry GenAI Trace Coverage and Content Governance
description: Build a privacy-conscious AI trace review that distinguishes sampled
  operational telemetry, configuration history, opt-in content and independent audit
  records.
slug: ai-opentelemetry-genai-trace-coverage-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0118
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-opentelemetry-genai-trace-coverage-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI security
- Logging and monitoring
- Privacy
- Evidence quality
tools:
- OpenTelemetry
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Trace span
- Sampling configuration
- Exporter record
- Audit event
- Model identity record
filesystems: []
methods:
- Coverage assessment
- Source reconciliation
- Privacy boundary review
level: Intermediate
use_cases:
- Defensive security engineering
- Incident review
- Examiner training
version_scope: OpenTelemetry semantic conventions 1.46.0 migration notice, separate
  GenAI semantic conventions repository main-branch documentation and Trace SDK sampling
  specification as reviewed January 1, 2027; no particular instrumentation version
  assumed compliant.
execution_status: Documentation-reviewed fictional evidence tabletop only. No telemetry
  SDK, Collector, exporter, trace backend, model, API, prompts or live audit data
  exercised.
prerequisites:
- Basic distributed tracing concepts
- AI application architecture
- Authorized synthetic evidence records
related:
- ai-incident-evidence-action-reconstruction
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- validate-ai-security-log-summaries
ai_pillar: Security of AI
series_id: A17
content_sha256: 2d975ae83590d138b5874a69a57ec3560894b8d37e2f9af02b107f9bf8fbacd3
---

Operational tracing is valuable for diagnosing an AI application's slow request or unexpected model response. It is not necessarily a complete history of all sensitive access and decisions. Sampling may deliberately discard records, instrumentation may omit data, and content capture may be prohibited by policy. A forensic review has to distinguish telemetry coverage from independent audit evidence instead of demanding that every prompt be retained.

This is a documentation-reviewed design method and a fictional evidence worksheet. It does not request prompt collection, access to a customer's observations or new instrumentation. Use it to plan a review of records already authorized for a specific purpose.

## 1. Establish the exact telemetry convention and implementation

OpenTelemetry's semantic-conventions website identifies the [former GenAI spans page as moved](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/) and directs readers to the separately maintained GenAI conventions repository. At review, the original website identified its general conventions as version 1.46.0. The separate [GenAI documentation](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md) describes signal schema and explicit content-capture opt-in. The moving main branch is not a pinned release of your application's instrumentation; some GenAI conventions remain development-stage. The Trace SDK documentation displayed OpenTelemetry version 1.64.0 when reviewed.

Record what the deployed library actually emits: its library and language version, schema/version identifiers when exposed, effective configuration, the applicable provider semantics, and dates of change. Verify the installed version against its own release documentation. Do not assume every field in the latest standard is required, present or understood by an earlier SDK.

The [former attribute registry](https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/) documents fields such as request and response model names, and explicitly notes their migration to the separate repository. The [current GenAI span model](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/model/gen-ai/spans.yaml) likewise includes distinct request and response model attributes. A model name provided by the client and a returned model name are operational identifiers, not necessarily immutable artifact identities. A service may expose only a provider-controlled alias. Where identification of the exact loaded artifacts is required, independently reconcile it to an approved deployment or provider receipt if available; retain the unresolved limitation if that evidence cannot be obtained.

## 2. Trace availability is not action completeness

The [OpenTelemetry Trace SDK sampling specification](https://opentelemetry.io/docs/specs/otel/trace/sdk/#sampling) distinguishes spans that are not recorded, spans recorded but not sampled for export, and spans recorded and sampled. Sampling can occur at more than one stage of the telemetry pipeline. Export, collection and storage introduce additional potential gaps. A retained trace may be incomplete, and the absence of a stored trace is not evidence that the request or downstream action never occurred.

Start with a bounded coverage matrix instead of reading a search result as a complete transaction list.

| Layer | Evidence question |
| --- | --- |
| AI request boundary | Which approved service and interval accepted requests? What independent counter or receipt exists and what does it count? |
| Instrumentation | Which operations are covered and which attributes are intentionally omitted? What versions and sampling decisions applied? |
| Collector/export | Which pipelines and filters applied; what errors, dropped data or incomplete export observations were recorded? |
| Retention and query | What time range, source identity, retention policy and query scope can actually be examined? |
| Independent audit | Which authorization decisions, tool outcomes or significant data-access events have separate authoritative receipts? |

A sampled span is useful for diagnosis and context within its scope. Independently governed action receipts can be appropriate for selected consequential operations even when operational traces are sampled, subject to authorization and privacy policy. Do not claim those receipts exist unless the responsible owner confirms them. Never extrapolate a trace sample into the exact number of approvals or distinct people.

Parent and child trace relationships are useful correlation hints but cannot alone establish that an invoked action was approved, completed or attributable to a person. A trace ID is a correlation identifier rather than a signer, and identical span names describe a type of operation rather than an individual event. Establish actor and action authority from appropriate independent records. Validate clock domains before constructing event sequences, especially across asynchronous processing and retries.

## 3. Avoid capturing sensitive content to fix an evidence gap

The separate GenAI conventions [content-capture section](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md#recording-content-on-attributes) governs explicit opt-in for prompts, system instructions, completion content, retrieval queries and certain tool-related content. This design boundary matters when logs cross trust boundaries. Disabling prompt content capture is not the same as disabling all operational telemetry; conversely, disabling one content attribute does not prove that another layer such as application logging does not retain it.

Design the review around the minimum evidence needed to support the question. Prefer a bounded operation type, scoped correlation reference, policy revision, authorization decision, approved tool identity, coarse outcome and applicable release identity when those are sufficient. These are examples of local evidence requirements, not assertions that each is an OpenTelemetry standardized attribute.

Avoid routinely recording user prompts, secrets, model completions or tool arguments in diagnostic traces. A model request containing private data might be sensitive long after a troubleshooting window closes. Hashing arbitrary text does not by itself establish anonymity or authorization, particularly for predictable or low-entropy inputs. Consider access segregation, retention, deletion, transport and downstream export scopes before any authorized capture. Separate approved preservation requirements from general diagnostic retention, and obtain the responsible privacy, legal and security review where appropriate. This educational method does not authorize any monitoring expansion.

## 4. Fictional evidence worksheet

Assume an invented AI service whose authorized operational corpus is retained for a named interval, with content capture disabled and an approved independent receipt for a specific tool decision. The entries below are illustrative assertions to review, not actual output from an SDK or provider.

| Observation | What can be said | What remains unresolved |
| --- | --- | --- |
| Request receipt R1 records an attempted action; no trace exists; sampling decision is recorded as discard | The source receipt documents the attempted action; the missing trace is consistent with the stated sampling decision | Model behavior and tool completion require independent evidence |
| Trace R2 records alias M and a returned model name M2 | The recorded fields differ and represent the two observed identifiers | Actual immutable loaded artifact and reason for alias resolution |
| Trace R3 lacks input messages; effective content capture disabled | Missing content is consistent with the declared setting | Whether all other application/export paths obeyed privacy policy |
| Trace R4 shows a tool invocation but no authoritative effect receipt | Invocation was observed in a retained trace | Approval, completion, state change and responsible actor |

For each row, retain the source identifier, record time, setting provenance and exact review disposition. A missing independent source should become an explicit uncertainty, not an excuse to collect more private content or fill a gap with an AI-generated summary. Do not reconstruct actual model text from a label, usage estimate or guessed intent.

The meaningful tests are different. A coverage check asks whether expected test event identities were observed in a specific pipeline under a declared sampling setting. A privacy check asks whether agreed synthetic content remained out of designated signals and exporters. An authorization check asks whether independent action records correctly describe decisions. A model identity check asks whether a requested alias and actual loaded revision can be reconciled. A pass on one check cannot stand in for the others.

## 5. Write the review record and retest triggers

A review-ready record names the source version and collection interval, those intentional omissions, the applicable sampling and retention policies, the query and normalization method, the independently observed corroborating receipts, unresolved gaps and the reviewer. Document pipeline migration and instrument changes as triggers for a fresh coverage review. Keep immutable originals separate from normalized derivatives and record transformations.

If designing a new laboratory acceptance test, use only locally generated non-sensitive toy events and an isolated approved receiver. Define known expected records before testing and compare both included and excluded fields. Document any collection loss separately from the intended omission. Do not test this design by transmitting real prompts, increasing operational retention or enabling content capture in a deployed AI service. No such exercise was performed for this article.

## Primary references and limitations

- [OpenTelemetry: migrated GenAI spans documentation](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/).
- [OpenTelemetry GenAI semantic conventions: documentation and content recording](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md) and [span model](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/model/gen-ai/spans.yaml).
- [OpenTelemetry Trace SDK: sampling](https://opentelemetry.io/docs/specs/otel/trace/sdk/#sampling).

Reviewed January 1, 2027. The new repository main-branch documentation was read on that date, but its source commit was not pinned for this review; use the applicable release for a real conformance exercise. This worksheet establishes no compliance, collection completeness, privacy-policy effectiveness, actual model identity or telemetry retention result. See the [incident action reconstruction guide](/writing/ai-incident-evidence-action-reconstruction/) for independent effect and approval records.
