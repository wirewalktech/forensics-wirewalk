---
title: "AI incident response needs an independent record of actions, not just the model's explanation"
seo_title: "AI Incident Response: Independent Action Evidence and Reconstruction"
description: "Wirewalk Forensics Analysis on NIST IR 8621: design an independent action-evidence chain, preserve scoped records and plan reconstruction in a fictional AI-service incident."
slug: ai-incident-evidence-action-reconstruction
date: '2026-12-28T10:40:00-05:00'
revised: '2026-12-28'
issued: '2026-12-28'
last_modified_at: '2026-12-28T10:40:00-05:00'
version: '1.0'
doc_id: WW-F-A-0034
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-incident-evidence-action-reconstruction/
content_type: Wirewalk Forensics Analysis
format: Analysis and tabletop worksheet
topics: [AI security, Incident response, Evidence preservation, Evidence quality, Logging]
tools: [CSV editor]
platforms: [Cross-platform, Cloud and SaaS]
artifact_types: [Application event, Authorization decision, Provider receipt, Target state record, Configuration manifest]
filesystems: []
methods: [Source scope assessment, Incident reconstruction, Tabletop acceptance]
level: Intermediate
use_cases: [AI incident response readiness, Defensive security engineering, Independent review]
prerequisites: [An understanding of evidence provenance, Basic service and authorization architecture, A fictional tabletop scenario]
version_scope: "NIST IR 8621 (November 2026), NIST SP 800-61 Rev. 3 (April 2025); platform-neutral editorial analysis, sources reviewed December 28, 2026."
execution_status: "Source-reviewed editorial argument and blank tabletop worksheet; the scenario is invented. No AI system, incident, tool invocation, logs, service or recovery operation was tested."
ai_pillar: Security of AI
series_id: A18
related:
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- ai-instruction-integrity-output-contract
- ai-assisted-forensic-triage-evidence-review
- build-an-evidence-preservation-record
content_sha256: 51e1741cc32af817bdf5328b5e787567aa4eab0ca3432186c2d2418d497fb71d
---

A service can record that its AI assistant proposed an operation, display the operation as successful in its interface, and still leave its operators unable to establish whether an authorized change reached the receiving system. Conversely, a downstream service can record a change even if the assistant timed out before receiving the result. A transcript of the interaction is relevant evidence, but it does not necessarily resolve those two possibilities.

**Our editorial position:** for AI systems that can influence consequential operations, the minimum useful incident record is an independently reconcilable chain from intent to authority to dispatch to observed effect. The record should be designed before an incident, not reconstructed from a model's later explanation. Make a gap in that chain visible rather than relying on more verbose model output.

This is a proposed engineering and evidence-readiness method, not a claim that a particular system was compromised or that a particular class of models is unsafe.

## The standards context

NIST published [IR 8621, *NIST Workshop on SI Incident Management*](https://csrc.nist.gov/pubs/ir/8621/final) on November 2, 2026, summarizing the May 14 workshop. The workshop addressed both attacks directed against super-intelligence systems and incidents involving misuse, anomalous behavior or severe malfunction. Its findings include the need for greater observability, management of non-human identities, containment that respects authorization, evidence and reporting structures, and coordination across providers and other participants in an AI service chain.

This is a workshop report, **not** a new binding incident-response standard, a definition establishing that today's applications possess super-intelligence, or a measured demonstration of any specific control. Its distinctions are nonetheless useful in the design of present-day tool-connected AI applications: a failure of an application boundary and a failure of the intended task may require different evidence, even where the visible symptoms are similar.

The established [NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*](https://csrc.nist.gov/pubs/sp/800/61/r3/final), published April 2025, places incident response throughout the cybersecurity risk-management process. The proposed record below applies that principle to the action boundary in a tool-connected service. Neither NIST document mandates our schema or prescribes that every organization collect full prompts.

## Separate six different observations

A single event such as `completed` is an assertion made by its recording component. Give the components a way to record their different observations independently.

| Record | Question answered | Limit |
| --- | --- | --- |
| Task request | What was requested, under which task and controlled configuration? | Does not establish authorization or actual execution. |
| Candidate operation | What operation did the assistant propose, including the scoped parameters? | A proposal is not a dispatched action. |
| Policy decision | Which policy revision and authenticated subject allowed, denied or withheld the operation? | Authorization does not prove dispatch or completion. |
| Dispatch record | Which approved request did a connector attempt to hand to a target? | A timeout does not prove that the target did nothing. |
| Target observation | What did the receiving service acknowledge or independently observe? | A receipt may mean accepted for processing, not final effect. |
| Reconciliation record | Which expected state changes were verified, and which remain unknown? | Observed state may not uniquely identify the cause of a change. |

The separation extends our [agent authorization reference](/writing/ai-agent-least-privilege-approval-controls/): even a properly enforced authorization decision must not be used as shorthand for an observed outcome. Use the [instruction integrity reference](/writing/ai-instruction-integrity-output-contract/) to identify the configuration and task boundaries that governed the candidate operation. The [threat-modeling guide](/writing/ai-application-threat-model-trust-boundaries/) provides the preceding application inventory.

An independent record need not mean that every event is managed by a different supplier. It means that the relied-upon observation is not merely an unverified restatement by the component whose behavior is being examined. For example, a receiving service's durable receipt and an independently obtained state record can provide a different basis for assessing completion than the assistant's own success message. Independent control over record production and retention matters more than a diagram with six boxes.

## Use narrowly scoped correlation, not a universal transcript

Before deployment, document the responsibilities of each event producer. Establish which durable identifier can be used to correlate the policy decision with dispatch, receipt and reconciliation. In a multi-tenant environment use appropriately scoped identifiers; do not make a global identifier into a lookup capability or an invitation to share another customer's records.

Include the configuration or policy revision, service identity, event type, recorded timestamp and time basis, correlation key and reference to the relevant preserved record. Record whether a producer distinguishes acceptance, completion, failure, retry and unknown state. Review the ordering characteristics and retention of each source, including the handling of outages and late events.

Avoid collecting unrestricted prompts or outputs as a substitute for event design. Those materials may contain sensitive personal, business, privileged or regulated content. An approved event schema can often record the event class, policy decision and identifiers without including full content. Where content must be preserved for an authorized matter, define access, retention, segregation, redaction for derived copies and the role of counsel or a qualified examiner as appropriate. Do not alter a source record merely to make an everyday operational view safer to share.

A hash helps detect a later byte difference relative to its reference. It does not authenticate a claim that an action occurred, establish the truth of a model-generated description, or repair missing scope. See [the preservation-record method](/writing/build-an-evidence-preservation-record/).

## A fictional tabletop: accepted does not mean completed

Consider an invented administrative training service. Its assistant requests that a training-only queue record be assigned to a different fictional group. No actual access changes, API calls or service logs are needed for this exercise.

The facilitator prepares five scenario cards on paper or in a local worksheet:

- **Normal path:** the candidate, decision and dispatch correlate; the receiving service records a committed result and an independent review confirms the intended fictional state.
- **Response lost:** the connector times out, but the receiving service records the request as committed. A second independent observation supports the new state. The connector's timeout does not negate these observations.
- **Accepted only:** the receiving service records acceptance into a queue, but no final result or relevant state observation is available. Completion remains unresolved.
- **Denied:** the decision is explicitly denied and no dispatch is expected. The reviewer checks the scope of the dispatch record before reporting absence; incomplete record coverage cannot prove no action occurred elsewhere.
- **Unresolved correlation:** two receipts share a coarse timestamp and operation class, but neither contains a sufficiently scoped identifier for the candidate. Keep both as alternatives rather than selecting the nearest event.

Give a second reader only the fictional source inventory and the record references, not the intended scenario labels. Ask them to distinguish observed facts, inferences, unknowns and contradictions. The reader should be able to justify every classification without relying on an assistant's narrative. The [AI-assisted triage evidence-review guide](/writing/ai-assisted-forensic-triage-evidence-review/) addresses a complementary rule: an AI-produced hypothesis requires independent source support.

Use the [action reconstruction tabletop worksheet](/assets/resources/ai-action-reconstruction-tabletop.csv) to define the fictional records, coverage and review questions. This is a blank planning resource, not a delivered log, measured benchmark or completed incident report. No scenario was executed for this article.

## When an incident is in progress

Containment and preservation can conflict. For example, a change to application access may prevent further activity while a separate system continues processing an already-accepted operation. Neither an indiscriminate shutdown nor a promise that preserving every available record is always possible follows from this analysis. The organization's designated incident authority, service owners and qualified examiner should make and document the containment decision in light of the specific circumstances, rather than adopting the tabletop as a production instruction.

For incident readiness, establish before deployment who can preserve the relevant records, which sources are held by a provider, how to request them through authorized channels and what constraints apply. Confirm whether a response plan distinguishes service availability from custody and evidentiary needs. Plan for a documented review of reconciliation gaps, state observations and any later authorized recovery validation. Do not collect real records or change account permissions to complete this exercise.

A defensible finding is not simply that all expected event fields exist. It needs a supported relationship to the evidence and transparent coverage limits. The absence of an independently recorded outcome should constrain the conclusion even when the AI system provides an extremely detailed account.

## A commissioning question for operators

Ask a practical question of the next proposed AI integration: can an authorized reviewer establish whether a particular permitted request reached its target and took effect when the assistant's transcript is unavailable, incomplete or contradictory?

If the response depends on the AI system accurately explaining its own conduct later, the verification boundary is too narrow. An ordinary event ledger, correctly scoped independent records and tested reconciliation may be more valuable than broader model logging. This is the distinction we recommend organizations test in a bounded tabletop before any consequential integration is authorized.

### Primary sources

- [NIST IR 8621, *NIST Workshop on SI Incident Management*, November 2026](https://doi.org/10.6028/NIST.IR.8621) — workshop findings and discussion; not a conformance specification.
- [NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*, April 2025](https://doi.org/10.6028/NIST.SP.800-61r3) — incident response as part of cybersecurity risk management.

This analysis is educational. It does not determine the appropriate response to a live incident, establish facts about an actual system, or create an engagement.
