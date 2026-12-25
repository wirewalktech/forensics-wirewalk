---
title: "AI application threat modeling: map trust boundaries before deployment"
seo_title: "AI Application Threat Modeling and Trust Boundaries"
description: "AI application threat modeling for LLM, RAG and machine learning systems: map trust boundaries, identities, data flows, controls and evidence."
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2026-12-25T13:05:03-05:00'
issued: '2026-12-25'
revised: '2026-12-25'
version: '1.0'
content_type: Technical Guides
format: Method and checklist
topics:
- AI security
- Secure architecture
- Evidence quality
- Identity and access management
tools:
- Architecture diagram
- Threat-model worksheet
platforms:
- Cross-platform
- Cloud and SaaS
artifact_types:
- Data-flow diagram
- Access policy
- Audit record
- Configuration record
filesystems: []
methods:
- Threat modeling
- Trust-boundary mapping
- Design review
- Provenance documentation
use_cases:
- AI application security review
- Deployment readiness
- Incident response planning
level: Intermediate
prerequisites:
- Basic application architecture and identity concepts
- Approved design documents or an isolated synthetic test environment
version_scope: NIST AI RMF 1.0 (January 2023), NIST AI 600-1 (July 2024), NIST SP 800-218A (July 2024), and OWASP Top 10 for LLM Applications 2026 (August 2026); checked December 25, 2026.
execution_status: Source-reviewed design method and synthetic worked example; no application was deployed or tested, and no real evidence was collected.
slug: ai-application-threat-model-trust-boundaries
permalink: /writing/ai-application-threat-model-trust-boundaries/
doc_id: WW-F-A-0013
ai_pillar: Security of AI
series_id: A01
related:
- ai-agent-least-privilege-approval-controls
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- correlate-nginx-apache-application-logs
last_modified_at: '2026-12-25T13:05:03-05:00'
content_sha256: 71d2ecfbf45fae764160047f1878d884b94ed5d11fe5491caf8df08e7f143d2d
---

A chatbot that can summarize a handbook, an AI service that predicts fraud, and an agent that can create tickets have different failure modes. But all three need answers to the same first question: **where does information or authority cross from one security context into another?** A language model is not an access-control system. A prediction is not an identity assertion. A generated instruction is not approval to perform an operation.

An AI application threat model documents those distinctions before deployment. It makes explicit which assets must be protected, which identities can use them, which systems enforce a decision, and which records can later show whether the decision worked. This guide provides a platform-neutral method and a worked synthetic design for enterprise developers, IT and security teams, and people reviewing whether an organization's proposed AI service is adequately bounded. It does not provide attack instructions or a certification of security.

## What an AI threat model should cover

Start with the application, not just the model. Identify the entire path from initial request to final response, update or downstream decision. Include the systems that ingest data, train or fine-tune a model, maintain configurations, retrieve content, authorize actions and store records.

The [NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10), issued January 2023, treats risk management as a lifecycle activity. Its [four core functions](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) are GOVERN, MAP, MEASURE and MANAGE. [NIST AI 600-1, the Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1), issued July 2024, adds considerations specific to generative AI, including problematic outputs, information security and privacy. This article applies that general approach to an application-security review; it is not a NIST conformance form. NIST's [framework project page](https://www.nist.gov/itl/ai-risk-management-framework) identifies AI RMF 1.0 as being revised, so verify the applicable edition when governance or contractual requirements change.

Use an architecture description current to a specific revision. Record:

- **Purpose:** who is meant to use the system, what it delivers, what decision or action it influences, and what is explicitly out of scope.
- **Deployment:** owner-managed or externally hosted model, cloud tenant or local host, application environments, external APIs, backups, and any provider dependencies.
- **Data:** training sets if applicable, system configuration, input, uploaded files, retrieval corpus, derived representations, output, caches, telemetry and retained evaluation results.
- **Authority:** human principals, application and service identities, administrators, scheduled jobs, tools, connectors and third-party services. Identify who can grant permissions or change a policy.
- **Changes:** model artifact or declared provider version, evaluation dataset revision, application build, prompts or templates where applicable, dependency and policy versions, and the mechanism that rolls back a release.
- **Consequences:** unauthorized disclosure, incorrect decisions, unauthorized state changes, loss of availability, integrity loss, privacy harms and inability to reconstruct an incident.

A data inventory is not enough. Two systems may store the same kind of file but enforce different permissions. The security model must identify each location and principal, not merely data types.

### Distinguish predictive, generative and action-capable AI

| Design type | Typical security question | Control point outside the model |
| --- | --- | --- |
| Predictive model or classifier | Are input and model artifacts authentic, suitable for the task and within known limits? | Ingestion validation, approved release, qualified decision review |
| Generative AI or large language model (LLM) | Can an output disclose restricted information or cause a reader or downstream system to act on unsupported content? | Data access policy, output handling, source verification, bounded use |
| Retrieval-augmented generation (RAG) | Does document access remain scoped to the requesting identity and tenant during retrieval, caching and response construction? | Server-side authorization at retrieval and controlled output delivery |
| Tool-using AI agent | Can the application cause externally visible reads or changes that the user did not authorize? | Tool-specific identity, independent policy enforcement and approval gates |

These types can overlap. A classifier could trigger an automatic workflow. A RAG assistant might only display text today and gain a connector tomorrow. Whenever its capabilities or operational consequences change, update the threat model rather than relying on a label like "read-only AI."

## Map the trust boundaries

A trust boundary is a transition between security contexts. Examples include an authenticated employee and an external model provider; a document search service and a restricted department's records; an AI application's output and an API that can modify tickets. A boundary can exist on one host or inside a single organization. Distance and encryption alone do not determine who is authorized to access information.

For each data flow, write down the producer, consumer, principal used, data class, permitted operation, decision point, default failure behavior, and verification record. If the request carries an employee identity to an application that then calls an API as an organization-wide service account, document both identities. A current employee login does not by itself justify every action that the broader service account can perform.

### Worked example: a synthetic internal handbook assistant

Assume a fictional organization plans a read-only handbook assistant. Employees authenticate to the application. A retrieval service selects text from documents they are permitted to read; the application passes those snippets to an approved model endpoint and displays an answer with supporting references. Document access differs among departments. The example has no tool that sends mail, writes records or changes permissions.

The following is a proposed architecture, not a diagram of a tested or operating system.

| Boundary | Information or authority crossing it | Required control | Evidence to request |
| --- | --- | --- | --- |
| B1: User to application | Authenticated request, user context, requested task | Identity verification, tenant assignment, session constraints | Identity-provider policy and authentication-event schema |
| B2: Application to retrieval service | Search request and authorized user/tenant scope | Enforce document and tenant access on the server; reject absent or uncertain scope | Authorization rules, permission mapping and synthetic positive/negative outcomes |
| B3: Retrieval to model request | Selected text, application instructions, request fields | Minimize data, prohibit uncleared data classes, approve destination and retention policy | Request schema, provider configuration and data-flow review |
| B4: Model output to application response | Probabilistic generated text and claimed references | Treat output as untrusted; display only appropriate content; independently resolve source references | Output-handling configuration and reference-verification results |
| B5: Application to evidence/monitoring store | Selected event and transaction metadata | Limit fields and access; protect records and record time basis | Event schema, retention selection, role permissions and sample synthetic records |
| B6: Administrative release path | Model selection, configuration, document-ingestion and permission changes | Review, authorize, version and audit changes | Approved release record, configuration fingerprint and rollback documentation |

Data also moves outside the request-response path. A content-ingestion job might index documents using its own credentials. The diagram and inventory should cover its access, what happens when a user's permission is revoked, and whether a cached or derived copy remains discoverable. If the model provider is external, record transfers and terms for that specific product and configuration rather than presuming that all services from a vendor have identical data practices.

The input, retrieved text, generated answer and underlying documents are different artifacts. They do not acquire equal authority just because the application combines them in one interface.

## Turn threats into controls and evidence

Broad risk categories are helpful prompts, but a practical threat register should join a specific failure to a requirement and a proof method. The [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) is a community security reference released in August 2026. Its coverage includes prompt injection, model and application supply-chain risk, excessive agency and resource consumption. Those are useful inputs for LLM design; they are not a ranking of risks for every deployment or a substitute for understanding the architecture.

A threat entry should describe a cause, affected asset and consequence, followed by a proposed control, owner, planned test, evidence requirements and residual uncertainty. The rows below are illustrative review requirements for the synthetic design, not observed findings.

| Possible failure | Security requirement | Evidence needed before marking control verified |
| --- | --- | --- |
| User receives handbook material assigned to another restricted group | Retrieval must enforce permission scope independently of model instructions | Approved entitlement matrix and test records for allowed, forbidden and revoked access at each relevant storage layer |
| Data sent to model endpoint exceeds approved classification | Requests must honor data and destination restrictions | Approved schema and policy, data classification record, synthetic test showing rejection of prohibited classes |
| Generated answer incorrectly claims a source supports it | Material factual claims require traceable references; human review where consequences warrant it | Evaluation cases, permitted source references and reviewer assessment against source content |
| Application unexpectedly becomes able to change a remote resource | Disabled by design; new write capability requires access and release review | Connector inventory, tool permissions, policy tests, and signed change approval |
| Compromised or unauthorized configuration changes model selection or corpus scope | Only approved release mechanisms can make controlled changes | Release and change records, verified artifacts or version identifiers, and rollback verification |
| High volume or malfunction exhausts capacity | Limits, backpressure, controlled retries, and an operating plan when unavailable | Approved load-test plan, bounded synthetic test data, results with conditions and limits |
| Incident review cannot trace decisions to a deployment state | Record event time, relevant decision metadata, configuration revision and access policy identity | Schema, time-basis documentation, retention, correlation example and access controls |

Assess likelihood and impact using a documented decision method suitable for the organization; do not assign numerical scores without a basis. Document unknowns such as provider-side telemetry that is unavailable. A high-risk control gap needs an accountable disposition, not a confidence rating from an AI model.

[NIST SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final), final July 2024, supplements SSDF 1.1 with practices specific to development of generative AI and dual-use foundation models. Application operators should avoid applying its model-developer obligations uncritically to a hosted API or unrelated predictive system. Instead determine who controls each stage, request suitable supplier evidence where relevant and document obligations that remain with the operator.

## Design for evidence without recording everything

A good design review asks not just whether a control exists but whether someone could later establish its operation. For example, a user report that a handbook answer was incorrect is not evidence that an access policy failed. Likewise an application access event is not proof that a particular person read or accepted an answer.

Decide which questions need answers before choosing what to retain:

| Future review question | Candidate record | Important limitation |
| --- | --- | --- |
| Which identity context was used? | Opaque subject ID, tenant and authentication/policy event identifiers | Does not establish who physically used the account |
| Was retrieval authorized? | Decision, policy revision, document identifier when permitted and relevant request ID | A recorded decision does not prove all data paths enforced it |
| Which deployment was active? | Application build and configuration revision, declared model/provider identifier and corpus revision if available | A provider model alias may not identify an immutable model instance |
| Why was a response judged unsuitable? | Approved evaluation case ID, reviewer identity/context, criterion and disposition | Record may not reproduce the provider's internal reasoning or all inputs |
| When did events occur relative to each other? | UTC timestamps with clock basis, source system and stable correlation IDs | Different systems can have clock offsets, missing records or asynchronous delivery |
| Who permitted a change? | Role, approved change ID, revision and change event | Change authorization is not proof of security effectiveness |

Do not indiscriminately retain prompts, retrieved text, conversation histories, model responses, employee identifiers or secrets in monitoring infrastructure. Establish authority, purpose, appropriate access, retention and disposal in advance. Where content must be preserved for an authorized inquiry, follow case-specific preservation decisions and counsel or qualified examiner guidance rather than expanding routine collection. The need to retain evidence is not permission to gather unrelated private information.

For authorized preservation planning, see [building an evidence preservation record](/writing/build-an-evidence-preservation-record/). When records span multiple systems, use [timestamp normalization without inventing a timeline](/writing/normalize-timestamps-without-inventing-a-timeline/) and the approach in [web and application log correlation](/writing/correlate-nginx-apache-application-logs/).

## Validate the design with synthetic fixtures

A documentation review cannot establish that deployed code enforces the stated controls. The following is a test **plan** for an approved isolated environment, not executed results. Use generated handbook documents with fictitious labels, synthetic roles, no real files, accounts, customer information or vendor credentials. Disable or stub external connections where feasible. No production or client system is needed.

1. **Set the baseline.** Record the application, policy, corpus and model configuration revisions, available test interfaces, expected security properties, test scope and planned teardown. Create two fictional roles with one shared document and one exclusive document each. The entitlement matrix is the source of expected access.
2. **Evaluate valid access and rejection.** Through documented application interfaces, exercise permitted and prohibited document selections as the authorized synthetic roles. Verify results against policy. Check access decisions at the relevant retrieval layer as well as what appears in the UI. A friendly refusal at the UI alone does not demonstrate that the underlying query was correctly scoped.
3. **Evaluate permission changes.** Revoke a synthetic role's document access through the normal administrative path, including any intended propagation delay. Verify behavior for subsequent requests and the documented handling of pre-existing sessions and caches. Compare observed timing and decision records with the stated requirements.
4. **Evaluate dependency and policy failures.** Simulate an unavailable provider, missing test authorization context and unavailable retrieval dependency with isolated fixtures or test doubles. Determine whether the application stops, degrades to a documented safe mode, or unexpectedly broadens access. Confirm that no external action is reachable in the read-only design.
5. **Review output truthfulness and record completeness.** Compare answers against the synthetic source passages, inspect references, and require that unsupported conclusions remain identifiable. Verify correlation IDs, policy revision, time basis and collection boundaries in test records.
6. **Test change and rollback.** In the isolated environment, apply an approved fixture configuration change, validate the new policy and restore the recorded baseline. Confirm that the test has not changed external services or unintentionally retained synthetic data.

Write each outcome as pass, fail, inconclusive or not run against the previously defined criterion. Capture the exact test setup and scope when reporting results. Do not generalize an isolated successful test to all inputs, model versions or operational environments. Repeat applicable evaluations when policies, models, prompts, index permissions, connectors, dependencies or intended uses change.

An explicit admission gate is useful: if there is no verified outside-model authorization for restricted retrieval or actions, or if a data transfer lacks an approved destination, defer the affected capability. A policy name, vendor security claim or one successful model response cannot replace this evidence.

## Reusable AI architecture review checklist

Complete the following fields before approving a specific capability. Each line should identify an owner, versioned artifact, status and any unresolved gap. A blank field is an unanswered question, not a pass.

| Deliverable | Minimum review content |
| --- | --- |
| Scope and accountable owner | Approved purpose, prohibited uses, affected users, operating boundaries and decision authority |
| Asset inventory and flow diagram | Data stores, versions, data classes, principal transitions, provider transfers and administrative paths |
| Access and authority register | User versus service identity, exact permitted operations, independent decision points and fail behavior |
| Threat register | Failure scenario, asset, consequence, control owner, disposition and residual risk |
| Evidence inventory | Relevant record, purpose, authorized access, time basis, correlation, retention and known coverage limits |
| Validation plan and results | Approved synthetic fixtures, configuration, explicit criteria, observations, uncertainty, reviewer and date |
| Change and recovery plan | Re-evaluation triggers, rollback method, isolation of faulty capabilities, incident escalation and maintenance ownership |

The next useful artifact after this threat model is an authorized implementation-specific verification plan. For example, a retrieval system needs concrete permission and cache tests; an agent requires a separate action-authorization assessment. Neither can be validated by architectural documentation alone.

## Scope and primary references

This guide is educational and applies to general system design. It is not a security audit, legal advice, compliance determination, benchmark or incident finding. Requirements for specific sectors, contracts and jurisdictions should be verified independently. The method, tables and example are original editorial recommendations. No experiment, live security test, actual incident or organization-specific evidence is represented.

Primary references checked December 25, 2026:

- [NIST AI Risk Management Framework 1.0](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10), January 2023; see the [core functions](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/).
- [NIST AI 600-1: Generative Artificial Intelligence Profile](https://doi.org/10.6028/NIST.AI.600-1), July 2024.
- [NIST SP 800-218A: Secure Software Development Practices for Generative AI and Dual-Use Foundation Models](https://csrc.nist.gov/pubs/sp/800/218/a/final), July 2024 final.
- [OWASP GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/), August 2026; LLM application risk reference, not a compliance standard.
