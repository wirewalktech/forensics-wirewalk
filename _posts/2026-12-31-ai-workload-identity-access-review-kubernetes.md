---
title: 'Security of AI workloads: separate Kubernetes service identity from user authorization'
seo_title: AI Workload Identity and Kubernetes Service Account Access Review
description: Design a review matrix for AI-serving workloads, Kubernetes service accounts,
  user and workload authorization, token lifespan and resource-level audit evidence.
slug: ai-workload-identity-access-review-kubernetes
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0087
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-workload-identity-access-review-kubernetes/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI security
- Identity and access management
- Digital identity
- Secure architecture
- Container evidence
tools:
- Evidence worksheet
platforms:
- Kubernetes
- Cross-platform
artifact_types:
- Workload identity inventory
- Role binding record
- Authorization decision
- Token metadata summary
- Access review
filesystems: []
methods:
- Identity boundary analysis
- Least privilege review
- Authority reconciliation
level: Advanced
use_cases:
- AI platform security
- Defensive architecture
- Access review
version_scope: Kubernetes v1.38 Service Accounts and RBAC good-practices documentation,
  reviewed December 31, 2026; conceptual controls applying to an invented AI application.
  Verify specific deployment versions and identity-provider behavior separately.
execution_status: Documentation-reviewed architecture and fictional authorization
  tabletop only. No identity provider, token, cluster, model, API, access attempt,
  or configuration was tested.
prerequisites:
- Kubernetes Pods and ServiceAccounts
- Basic authentication and authorization
- AI application trust boundaries
related:
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- mcp-connector-audience-and-action-authority
- kubernetes-audit-event-stage-evidence
ai_pillar: Security of AI
series_id: A07
content_sha256: d6e53835817596d28005841de207ca9bba1562b4e2b7e379dbc756ee011359b8
---

An AI-powered application often sits between a user, a model-serving workload and several data services. Each component can have a different identity. If a platform audit records the application workload as the caller, that fact does not automatically identify or authorize the human who initiated a request. Equally, a human allowed to use an application does not necessarily have authority to access every backend asset the application can reach.

This guide applies a workload identity review to an invented AI-serving application deployed conceptually on Kubernetes. It is distinct from connector-specific token audience checks: the subject is architectural separation of workload and user identities, credential lifecycle, resource permissions and audit evidence. It contains no credentials, token-generation steps, live permission probes or actual Kubernetes records.

## 1. Identify the caller at every trust boundary

The [Kubernetes ServiceAccounts documentation](https://kubernetes.io/docs/concepts/security/service-accounts/) distinguishes machine-oriented ServiceAccount identity from human users. Service accounts are namespaced objects. Kubernetes RBAC can grant permissions to a service account, including a deliberately configured grant to resources in another namespace. Assigning a service account to a running workload does not alone describe the complete authorization available to it.

Sketch the intended boundaries before reviewing permissions:

| Actor in invented architecture | Intended authority |
| --- | --- |
| Application user | Submit work within the user's authorized workspace and view its approved outputs |
| Request-handling workload | Accept validated request context and forward authorized operations to a model-serving workload |
| Model-serving workload | Process the provided inputs; no unrelated Kubernetes resource or data access implied |
| Retrieval service workload | Read only approved dataset representations within its assigned workspace |
| Release operator | Maintain approved software and configuration under separate change controls |

Avoid a shared administrative identity spanning all five roles. Distinct principals permit separate grants, revocation and audit records. They do not by themselves guarantee isolation: the application still has to enforce each user's permitted operation and data scope before dispatching work.

For a model-serving workload that does not need Kubernetes API access, determine whether an automatically mounted Kubernetes credential is necessary at all. The official service-account documentation describes the automatic mounting behavior and the option to disable it on the Pod specification. This is a configuration-review question, not an instruction to edit a live Pod.

## 2. Review effective permission, not just role names

A list of role names can be misleading: role authors choose names, whereas the rules and bindings establish Kubernetes RBAC permissions. The official [RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) recommend minimizing assigned permissions, assessing broad or unnecessary access and accounting for the indirect privileges conferred by some workload-management operations.

Ask the workload owner to supply the approved policy boundary and an appropriately scoped configuration representation for review. Record service-account namespace and object identity, relevant role/binding identity, scope of the referenced role, applicable resources and verbs, and effective period. For authorization outside Kubernetes, separately record the governing service policy and intended requestor mapping. Neither Kubernetes role review nor possession of a service credential establishes access to an independent data service.

An operational assessment may also need admission decisions and other configured authorization mechanisms. This article does not claim that inspecting a selected RBAC manifest establishes all effective access. Do not use live permission-discovery commands against an unauthorized cluster. An approved security team can arrange an isolated acceptance environment and decide which native validation mechanism is appropriate.

## 3. Require credential-lifecycle evidence

Kubernetes documentation describes the automatic use of short-lived rotating projected service-account tokens from v1.22 onward, as well as the continuing existence of legacy-style indefinite service-account token Secrets when manually created. Credential names or copies are not needed in an editorial worksheet.

Review these lifecycle questions:

- Is a credential required for this workload, and for what named recipient?
- Which component is responsible for credential issuance, validity and rotation?
- Is the credential associated with the intended workload identity and applicable bound object?
- What happens when the identity, bound object or authorization is removed?
- Which evidence records the actual validation decision, not merely a configured expiry?
- Is the service's authorization policy independent of an authenticated identity's mere existence?

A protected lifecycle record may include credential type, issuing authority, intended recipient, validity interval and revocation-exercise disposition without exposing secret token contents. Avoid putting authentication material in prompts, model logs or review tickets. Where a recipient uses a local JWT validation approach rather than an authoritative online review, its behavior when bound objects disappear requires separate verification; do not assume the two approaches have identical revocation semantics. The Kubernetes docs explicitly distinguish TokenReview and OIDC discovery for recipients validating tokens.

## 4. Fictional permission review

The following are invented design-policy rows. They are not Kubernetes RBAC evaluation results, request traces, actual platform policy or model decisions.

| Proposed request | Intended result | Evidence needed to justify an actual decision |
| --- | --- | --- |
| User in workspace A requests inference using an allowed A record | Allow if both user and workload policies permit | User authorization decision, data scope, workload identity and service decision |
| User in workspace A requests a B-only document | Deny under this design | Workspace authorization and authoritative resource scope |
| Model workload asks for unrelated cluster configuration | Deny under this design | Effective cluster permissions and request decision |
| Authorized operator submits approved release | Allow within separate operations policy | Change approval, operator authority, release identity and actual admission result |
| Previously authorized workload identity is retired | Reject future requests under lifecycle policy | Retired object evidence and a later credential/authorization validation observation |

These paper outcomes describe desired behavior only. A practical acceptance test should use inert inputs and predeclared expected outcomes, including allowed operations, denied operations and missing or invalid identity context, in an isolated approved environment. An authority failure must not lead the application to silently substitute another, broader identity. If a credential stops being valid, fail safely rather than fall back to an unrelated credential.

## 5. Keep request and authorization provenance distinct

For each processing stage preserve only the approved audit fields necessary to answer the operational question: stable request ID or correlation key, validated user or workload identity reference, requested operation and resource scope, authorization decision, policy version and relevant UTC time. Correlation keys are not authorization tokens. They are links between observations.

A downstream service may faithfully record the workload principal while not knowing the upstream user's identity. The downstream observation then establishes an action in service context, not the person who caused it. Avoid filling this gap with a model-generated attribution. Find an independent approved linkage or state that it is unavailable.

When privilege or lifecycle findings are ambiguous, record missing evidence and request qualified review. Maintain separate records for proposed configuration, tested behavior and verified deployment. These distinctions support a later incident reconstruction, but an identity review alone does not establish that the application is secure or that a person performed any specific action.
