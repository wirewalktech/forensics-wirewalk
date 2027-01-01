---
title: 'AI GPU tenancy: distinguish MIG memory isolation from allocation and time-sharing
  evidence'
seo_title: 'NVIDIA MIG GPU Tenant Isolation: An Evidence Review'
description: Review NVIDIA Multi-Instance GPU partition geometry, compute instances
  and Kubernetes time-sharing records before making cross-tenant GPU isolation claims.
slug: ai-mig-instance-isolation-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0117
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-mig-instance-isolation-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI security
- Container evidence
- Identity and access management
- Evidence quality
tools:
- NVIDIA Multi-Instance GPU
- NVIDIA GPU Operator
- Evidence worksheet
platforms:
- Linux
- Kubernetes
- NVIDIA GPUs
artifact_types:
- GPU instance inventory
- Compute instance inventory
- Device allocation record
- Configuration revision
- Node lifecycle record
filesystems: []
methods:
- Scope assessment
- Resource identity reconciliation
- Defensive architecture review
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: NVIDIA Multi-Instance GPU User Guide 610 and NVIDIA GPU Operator 25.9.2
  documentation reviewed January 1, 2027; not a compatibility claim for other versions.
execution_status: Documentation-reviewed fictional inventory tabletop only; no GPU,
  driver, scheduler, container, Kubernetes cluster, isolation test, telemetry or performance
  measurement accessed.
prerequisites:
- Basic GPU scheduling concepts
- Container resource inventory
- Authorized synthetic inventory records
related:
- ai-workload-identity-access-review-kubernetes
- ai-kubernetes-pod-security-policy-review
- ai-inference-request-budget-evidence
- ai-application-threat-model-trust-boundaries
ai_pillar: Security of AI
series_id: A13
content_sha256: 7d1c7929d3eddfed6ec80f42de772dcfc62fe812a6ba4846e72c1f32c7ab431e
---

A cluster advertises partitioned GPUs to training and inference workloads. A dashboard shows that two jobs were allocated different GPU resources. Does the recorded allocation demonstrate dedicated GPU memory isolation between the two workloads? Not necessarily: the resource can represent a distinct GPU Instance, a Compute Instance within one GPU Instance, or a time-sharing allocation. A resource name is not equivalent to the hardware boundary or the software access policy that one wishes to validate.

This review method is for architecture and defensive evidence assessment of authorized records. It does not test a real accelerator, prescribe a partition change or examine another tenant's data. The inventory below is fictional. No device commands, live cluster access or cross-tenant probing are needed.

## 1. Define the intended boundary

NVIDIA describes [Multi-Instance GPU (MIG) for supported GPUs](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/introduction.html) as a mechanism that partitions GPU resources with dedicated memory paths at the GPU Instance level. The [MIG concepts reference](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/concepts.html) distinguishes GPU Instances (GIs) and Compute Instances (CIs). A GI includes GPU slices and associated resources. CIs within the same GI use portions of its compute capacity but share that GI's memory resources and engines. Different CIs therefore do not establish independent dedicated GI memory resources.

This is a narrowly defined hardware-resource property, not a statement about every possible protection in the CUDA runtime or host. Do not infer that sharing GI memory resources establishes arbitrary cross-process access to allocations; that would be a different claim. Similarly, documented isolation between GIs does not establish that host identities, network paths, files, CPU memory, device permissions or orchestration controls are correct.

A separate [GPU Operator 25.9.2 time-slicing reference](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/25.9.2/gpu-sharing.html) explains that time-slicing increases advertised GPU replicas without providing the memory and fault-isolation properties between replicas associated with MIG. The same reference describes combining time-slicing and MIG: clients sharing one partition through time slices must not be counted as separate hardware partitions merely because each got an allocation. Time-sharing can be appropriate for workloads that are allowed to share a boundary; it is not equivalent to separate GIs.

Before reviewing any inventory, state the required property. A policy for mutually trusted workloads may intentionally permit shared resources; another policy may require each tenant to occupy a separate GI or dedicated physical GPU. Do not independently decide that policy from a product label.

## 2. Reconcile four layers of evidence

For an authorized review, obtain independent records from the appropriate owners of the accelerator, node, orchestrator and workload. Each inventory record needs a source identity, version, measurement time and collection scope. Retain only approved operational identifiers and exclude prompts, model contents, tenant data and credentials.

| Layer | Record question | Insufficient substitute |
| --- | --- | --- |
| Physical GPU and node | Which specific GPU and host boot/lifecycle were observed? Which driver and hardware generation are relevant? | A count of identical GPU model names |
| MIG geometry | Which GI and CI identities or supported device identifiers were present at the relevant time? What profile and parent GI applied? | MIG mode enabled flag alone |
| Resource advertisement | Which device plugin and sharing configuration revision mapped advertised resources to inventory? Which replicas are intentionally shared? | A capacity count from the scheduler |
| Assignment and access | Which authorized workload and tenant actually received which resolved device and how was that assignment enforced? | Requested resource count or application environment variable alone |

Record host access controls, container security policy and network/storage tenancy independently. The [device naming reference](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/mig-device-names.html) explains how a MIG device's profile reflects GI and CI composition. That profile describes shape, not unique identity: multiple devices can have the same profile. Identify each instance within its actual parent and lifecycle; do not treat a profile or local number alone as a durable globally unique key.

NVIDIA's [MIG setup documentation](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/getting-started-with-mig.html) says enabling MIG is insufficient without configured instances and that created devices do not persist across reboot. A previous assignment must be tied to the applicable geometry, not a later report collected after a restart. A reconfiguration also changes the relevant comparison interval. Record any missing interval explicitly rather than backfilling present geometry into a historical workload record.

## 3. Tabletop: four allocations, different conclusions

Assume the stated fictional policy is dedicated GI-level memory resources for different tenants sharing one physical GPU. It does not permit inter-tenant time-slicing of a partition. The records below use invented identifiers, not NVIDIA UUIDs or command output. Every comparison except row D refers to matching host, parent physical GPU, node lifecycle and inventory interval.

| Review | Tenant 1 assignment | Tenant 2 assignment | Supplied evidence |
| --- | --- | --- | --- |
| A | GI-1 / CI-1 | GI-2 / CI-1 | Separate GIs mapped to observed workload devices, no shared replica relationship |
| B | GI-3 / CI-1 | GI-3 / CI-2 | Two CIs mapped to the same parent GI |
| C | GI-4 / CI-1, replica one | GI-4 / CI-1, replica two | Same resolved device under time-sharing |
| D | Advertised partition profile | Different instance label in a later inventory | Missing assignment-to-instance mapping; host restarted between records |

For A, the documented architecture and supplied fictional mapping are consistent with the intended GI resource separation. The same local CI number under different parents does not establish a shared CI. This remains a scoped inventory consistency result, not a measurement of all isolation controls.

For B, compute allocation differs while the parent GI is shared. The inventory does not meet this specific dedicated-GI policy; there is no evidence in the exercise about access to another workload's content.

For C, the distinct advertised replicas resolve to one shared device. Replica count cannot support the required inter-tenant hardware partitioning. The review must identify the effective sharing configuration, not merely detect a string containing a MIG profile.

For D, a restart and missing mapping make the interval unreviewable from these records. The policy might have been satisfied or not; neither can be asserted from the recorded labels.

The four outcomes establish how much can be concluded from identity and geometry, even before testing operational enforcement.

## 4. Turn an inventory review into an acceptance plan

A design review should retain the measured configuration of the approved environment; the operator owns any actual authorization check or change. Define the exact supported platform versions and acceptable hardware-resource properties in a test plan. Use synthetic workloads and dedicated, non-production authorized test resources if a real test is commissioned. Do not use active customer data, try to access another workload's memory, modify active partition geometry, reset a device or alter access controls for this educational exercise.

A defensible review record contains the time interval and exact reviewed policy version, the observed physical inventory and GI/CI relationships, device plugin configuration and actual assignment receipts, outstanding identity/access checks, and the reviewer's disposition. The record must separate a configuration-consistency check from a runtime enforcement test. If the former detects an unexpected or unresolvable parent relationship, route it to the accountable cluster owner; preserve the source records and abstain from a positive isolation claim.

If a later authorized acceptance exercise includes changes, define a separate safe change window, workload draining, fallback and post-change checks. The worksheet does not authorize those changes. Driver or GPU hardware upgrades, device reconfiguration, plugin strategy changes and scheduler changes are reasons to revalidate the mapping and associated policy. Identical capacity numbers after an update do not establish equivalent security.

## Primary references and limitations

- [NVIDIA MIG User Guide 610: Introduction](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/introduction.html), [concepts](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/concepts.html), [device names](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/mig-device-names.html) and [setup considerations](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/610/getting-started-with-mig.html).
- [NVIDIA GPU Operator 25.9.2: Time-Slicing GPUs in Kubernetes](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/25.9.2/gpu-sharing.html).

Documentation reviewed January 1, 2027. The worksheet does not establish a platform-specific compatibility matrix, isolation certification, device access behavior, throughput or cross-tenant confidentiality. It tests no hardware. Review actual supported versions and approved test evidence before drawing production conclusions. For related independently governed boundaries, see the [workload identity review](/writing/ai-workload-identity-access-review-kubernetes/) and [Pod Security Admission review](/writing/ai-kubernetes-pod-security-policy-review/).
