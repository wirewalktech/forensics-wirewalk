---
title: 'AI model serving recovery: verify a rollback across the full release dependency set'
seo_title: 'AI Model Serving: Rollback and Recovery Dependency Evidence'
description: Plan and qualify a model-serving rollback using immutable release and configuration identities, dependency compatibility,
  traffic scope and independent recovery acceptance.
slug: ai-model-serving-rollback-dependency-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0102
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-model-serving-rollback-dependency-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI security
- Backup and recovery
- Container evidence
- Evidence quality
tools:
- Evidence worksheet
platforms:
- Kubernetes
- Cross-platform
artifact_types:
- Model release manifest
- Serving deployment revision
- Configuration inventory
- Recovery acceptance record
filesystems: []
methods:
- Dependency reconciliation
- Scope assessment
- Recovery validation
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: Kubernetes Deployment and ConfigMap documentation (stable immutability since v1.21), reviewed December 31,
  2026. NIST SP 800-61 Rev. 3 (April 2025). Generic AI serving architecture; no specific model or distribution accepted.
execution_status: Documentation-reviewed fictional recovery tabletop. No cluster, container, model, configuration, lifecycle
  command, actual rollback, service recovery, availability or performance test was executed.
prerequisites:
- Basic model package and serving architecture
- Container deployment concepts
- Artifact provenance and recovery foundations
related:
- verify-ai-model-bundle-membership-and-digests
- oci-image-digest-provenance-graph-evidence
- backup-restore-evidence-acceptance
- ai-holdout-test-evidence-integrity
ai_pillar: Security of AI
series_id: A20
content_sha256: fc3f30da2637a43f8b34375f9c04ebbcf3e0dab531f6bb9eeeea9b4ddb4f938b
---

An inference platform rolls a service to an earlier container revision after a problematic release. Its deployment status indicates success, and an administrator declares recovery complete. But the application can still load a newer model from a mounted store or retain a newer tokenizer, prompt policy or retrieval index. Recreating a previous container does not establish recreation of the previous application behavior or protection boundaries.

This guide concerns defensive recovery acceptance, not a command sequence for changing a live deployment. The method is to enumerate the entire release dependency set and reconcile approved rollback intent with independently observed state. The fictional worksheet can be completed without any cluster or model.

## 1. Define the release as a dependency relationship

The [Kubernetes Deployment documentation](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) explains that its Deployment revision is associated with changes to the Pod template. A rollback of a Deployment reverts that template rather than every other associated object. The [ConfigMap documentation](https://kubernetes.io/docs/concepts/configuration/configmap/) separately describes mounting or consuming configuration, and the immutable ConfigMap behavior, stable since Kubernetes v1.21. A mutable configuration object referenced by an earlier Pod template can still contain later values. Even an immutable object may be deleted and recreated under a name; document independently verified identity and contents instead of relying on its name.

An AI application can have additional layers outside deployment management. Define the approved dependency inventory as an architectural security and recovery control:

| Layer | Evidence and validation question |
| --- | --- |
| Runtime image | Identify exact digest and platform; reconcile to the approved release record |
| Model artifacts | Enumerate actual members, weights and required side data; verify content digests and model registry provenance |
| Input processing | Record tokenizer/preprocessor and compatible vocabulary, not just a model display name |
| Serving configuration | Verify loaded configuration identity, dependency version and effective route policy |
| Retrieval or adapter state | Identify expected compatible index/adapter revision and authorization context, where applicable |
| Persistent and shared state | Determine compatibility, migration status, session/cache scope and separately governed recovery needs |
| Front-end traffic | Identify actual service routing, affected revision/cohort and authorized fallback behavior |
| Telemetry | Preserve independently correlated errors and acceptance results tied to the observed release |

The precise layers depend on the architecture. Some services do not use retrieval or adapters; others depend on managed model providers whose internal state a customer cannot directly observe. Mark those boundaries explicitly and retain provider-supported evidence where authorized. Do not claim a cryptographic identity that the available interface cannot supply.

A manifest that verifies artifact integrity is a necessary part of review, but not the entire recovery decision. Equal bytes do not establish source authorization, operational compatibility or actual use by the serving process. See the [model-bundle verification guide](/writing/verify-ai-model-bundle-membership-and-digests/) and [OCI image graph reference](/writing/oci-image-digest-provenance-graph-evidence/) for two distinct verification layers.

## 2. Make the recovery objective explicit

The recovery intent should distinguish restoration of service availability, restoration of an approved security boundary and restoration of application semantics to a particular release. The three may require different evidence. For example, a health check might demonstrate an endpoint responds, while a separate authorized test checks that the response is from the expected release and conforms to protective policy.

Specify the intended release manifest and preconditions before an exercise. Reconcile which dependencies can roll back independently and which require a compatible set of revisions. If application data underwent a forward-only migration or the old model lacks support for a current format, it may be unsafe to restore one component alone. No generic rollback command can decide this. Record those compatibility questions as explicit holds for the owner.

Review data preservation and approved recovery scope before change; never overwrite original evidence to simplify a return to service. Identify in-flight work, unresolved effects and logs that might expire. Preserve them according to authorization and organizational policy. [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) places recovery within a wider incident-response process, not merely a platform's deployment completion check.

## 3. Fictional acceptance worksheet

Assume an invented serving release R1 and a subsequent release R2. The entries below are paper labels for immutable authorized source records, not actual hashes, observations or deployment output. R1 is the approved recovery target.

| Component | R1 approved | R2 approved | Post-rollback worksheet |
| --- | --- | --- | --- |
| Runtime | image-I1 | image-I2 | I1 independently matched |
| Model | model-M1 | model-M2 | M2 independently matched |
| Preprocessor | tokenizer-T1 | tokenizer-T2 | T1 independently matched |
| Policy | policy-P1 | policy-P2 | P2 from same mutable configuration name |
| Retrieval index | index-X1 | index-X2 | Unknown; receipt absent |
| Traffic route | eligible endpoint E1 | eligible endpoint E2 | E1 mapped for half of recorded cohort; remainder unknown |
| Health signal | defined check H1 | defined check H2 | H1 reports pass for one named cohort |

The fictional container rollback is consistent with the runtime target, but the model and policy differ from the approved recovery manifest. Retrieval identity and half of the cohort's routing remain unestablished. A pass on H1 is only a pass for its declared cohort under the hypothetical evidence; it cannot establish the full recovery scope.

The acceptance disposition for the supplied worksheet is **not established**. Record the two conflicting dependency observations and two gaps separately. The runtime identity and one bounded health observation are partial positive evidence. Do not call them failures merely because the combined acceptance gate remains open.

A second fictional outcome could match all declared component identities but lack an approved compatibility check for persistent state. Again, the dependency comparison is not sufficient to authorize restoration or prove application equivalence. The unresolved compatibility test remains a separate acceptance gate.

## 4. Prepare validation in an authorized environment

For a separately approved disposable rehearsal, commission known-answer checks of configuration and artifact membership, application behavior, protective boundaries and routing coverage. Define the expected result for each check and precisely which release and cohort it covers. Preserve baseline and recovery observations, with their time scope and tool versions. The [holdout evaluation integrity article](/writing/ai-holdout-test-evidence-integrity/) explains why the validation evidence must be independent of candidate development.

For actual operations, obtain explicit change approval from the responsible engineering owner and ensure the prior known state, fallback and recovery evidence are available. A failure to qualify rollback may require continued safe degradation or isolation under that owner's decision; this article does not prescribe an intervention. Reconcile real observations before asserting completion, and document unknowns instead of filling missing fields with desired values.

## Sources and limits

[Kubernetes Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) and [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/#immutable-configmaps), documentation reviewed December 31, 2026; verify installed cluster and distribution semantics separately. [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), April 2025, provides incident-response and recovery context.

This worksheet was manually reasoned from invented records. No model, artifact hash, runtime, cluster, route, recovery time, availability measurement, restore operation or actual recovery exercise was performed. The methodology supports an acceptance review; it does not guarantee restoration.
