---
title: 'Kubernetes NetworkPolicy evidence: declared policy union is not dataplane
  observation'
seo_title: 'Kubernetes Forensics: NetworkPolicy and Dataplane Evidence'
description: Reconcile NetworkPolicy ingress and egress direction, additive rule scope
  and separate dataplane receipts using ten inert known-answer checks.
slug: kubernetes-networkpolicy-effective-scope-evidence
permalink: /writing/kubernetes-networkpolicy-effective-scope-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0241
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Kubernetes
- Container security
- Network evidence
- Evidence quality
tools:
- Kubernetes
- NetworkPolicy
- Python
platforms:
- Linux
- Cloud
- Containers
artifact_types:
- NetworkPolicy object
- Pod label inventory
- Network plugin receipt
- Dataplane observation
filesystems: []
methods:
- Policy scope reconstruction
- Control and dataplane correlation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Container network evidence review
- Defensive network governance
- Examiner training
version_scope: Kubernetes v1.36 documentation for networking.k8s.io/v1 NetworkPolicy
  and ordinary new Pod-to-Pod TCP; CPython 3.12.16 offline.
execution_status: 10 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native vendor service, network, actual record, performance
  or production operation tested.
prerequisites:
- Kubernetes objects and labels
- Previously approved policy and observation exports
- Disposable local Python environment
related:
- kubernetes-audit-event-stage-evidence
- ai-kubernetes-pod-security-policy-review
- aws-vpc-flow-log-evidence-scope
- forensic-finding-reproduction-record
content_sha256: ba3a51165c4bc0bfe5aab8aa297165b5f3151833bd8e9cf00534100265bf5901
---

An incident review includes a Kubernetes NetworkPolicy object named "deny-all." A separate collector recorded a successful application connection. Does one record disprove the other? Not without knowing which Pods were selected, which direction and protocol applied, all other applicable policies, and whether an enforcing network plugin implemented the resulting declaration at the observation time.

This guide concerns ordinary newly initiated TCP connections between two distinct Pods on distinct nodes. It reviews authorized historical configuration and dataplane receipts. It does not provide actual cluster queries, scanning, connectivity tests, enforcement changes, traffic steering or advice for bypassing network controls. The version scope is the [Kubernetes v1.36 Network Policies documentation](https://v1-36.docs.kubernetes.io/docs/concepts/services-networking/network-policies/). Other policy resources, custom controllers and plugin extensions can introduce different semantics.

## 1. Start with object identity and a versioned inventory

A NetworkPolicy is namespaced and selects Pods against labels within its own namespace. Peers can be defined by the documented selector and address criteria. A Pod's current labels are not necessarily the labels that existed at a prior event time. A reused resource name is not the same Pod identity after deletion and recreation.

For a review derived from approved historical exports, retain the cluster identity, namespace identities and labels, Pod identifiers, labels, policy definitions, applicable versions and observation timestamps. Record API object identifiers and resource versions as provided by the source, rather than fitting a name to an unrelated audit event. Include the collection scope and whether all relevant policy objects were represented. A time-matched change-history or protected export may be needed; a current snapshot is not automatically historical evidence.

A policy audit record may indicate the creation or update of the API object, with the usual stage and request/response limitations described in [Kubernetes audit event evidence](/writing/kubernetes-audit-event-stage-evidence/). This supports a control-plane event. It does not by itself establish propagation to a dataplane agent, enforcement convergence or what traffic traversed a particular node.

## 2. Reconstruct the declared result in each direction

The Kubernetes model separates ingress and egress isolation. A direction is non-isolated if no applicable NetworkPolicy selects the Pod for that direction. For an isolated direction, the effective allowable set is additive: the permitted combinations from all applicable rules for that direction are combined. An empty allow set contributes no permitted combination but does not override permissions contributed by another applicable policy. Both source egress and destination ingress must admit an ordinary Pod-to-Pod connection for it to be allowed under the described policy semantics.

For this review, consider fictional source Pod S and destination Pod D, with a documented TCP port 443 question. This is a normalized worksheet, not a policy deployment recipe.

| Source egress set | Destination ingress set | Declared outcome for S → D:443 |
| --- | --- | --- |
| Non-isolated | Non-isolated | No restriction from these policies |
| Contains relevant combination | Empty isolated set | Not allowed by declaration |
| Empty isolated set | Contains relevant combination | Not allowed by declaration |
| Contains relevant combination | Union contains relevant combination | Allowed by declaration |
| Inventory incomplete | Any | Not qualified by this worksheet |

Retain whether isolation is explicit, the basis for assuming a complete inventory, and the per-policy contributions. If examining a real policy manifest, verify the exact schema semantics rather than guessing defaults from absent text. For example, selector list structure determines whether requirements within a peer entry combine or whether separate peer entries represent alternatives. Preserve the selector and port interpretation evidence before projecting into a normalized pair set.

A declaration allowing a connection does not require the service to accept it. A policy-neutral connection may still fail due to endpoint availability, route, TLS, application-level authorization or other controls. Conversely, a declared restriction and a success receipt are grounds for a careful mismatch review, not proof of a specific vulnerability. Reconcile the observations in time, identities and scope before classifying the difference.

## 3. Require network implementation and actual observation evidence

Kubernetes documentation is explicit that an API policy object has no enforcement effect in the absence of a network solution supporting it. Support can also differ by feature. Distinguish broad plugin product identity from the exact deployed plugin version, its relevant capabilities, active node configuration and status at the event time. Do not assume support solely from the name of a stored manifest.

Review approved deployment/version evidence, controller success or error receipts, traffic observations and their clock and identity scope. A service-level "connected" message requires corroboration that it refers to the same Pod-to-Pod exchange and transport boundary. In an authorized known-answer environment, use separately approved evidence of both a permitted and a denied synthetic connection, without drawing an implementation conclusion from config review alone. This article performs no such native test.

Network Policies are not a universal representation of every communication mechanism. The documentation qualifies behavior for hostNetwork Pods, non-targeted protocols, certain traffic involving a Pod's own node, address translation and already-established connections. Policy updates can take time to be reflected by implementations. These cases are outside this worksheet; if historical receipts involve any of them, retain the uncertainty and obtain the correct implementation-specific documentation rather than stretching the ordinary-new-TCP result into a blanket deny statement.

## 4. Keep a decision receipt with separate observation columns

Create a derivative review row containing source/destination Pod and namespace identities, authenticated export references, relevant label snapshots and policy object identity, protocol and port, source and destination isolation status, per-direction contributions, plugin support/coverage and separate runtime observation evidence.

The row can contain a declared outcome **and** an observed outcome. Neither overwrites the other. For a mismatch, record the unresolved questions: was the connection new, did the right policy apply at that moment, was the observed endpoint the identified Pod, and was the plugin implementing the documented semantics? Correlate approved node evidence rather than performing a new live probe. A failed connection receipt can show a transport outcome but not the reason unless independent diagnostics attribute it.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/kubernetes-network-policy-scope/check_policy.py)
- [Observed output](/assets/labs/kubernetes-network-policy-scope/observed-run.txt)
- [Instructions and scope](/assets/labs/kubernetes-network-policy-scope/README.md)
- [SHA-256 manifest](/assets/labs/kubernetes-network-policy-scope/SHA256SUMS)

In a disposable local directory, save the four linked files, inspect the script, and verify the three listed hashes. The script uses only the Python standard library and fixed in-memory synthetic inputs.

```sh
sha256sum --check SHA256SUMS
python3 check_policy.py
```

Actual captured stdout from CPython 3.12.16 (repeated identically):

```text
no isolation: declared-allowed / unobserved
ingress denies: declared-not-allowed / unobserved
egress denies: declared-not-allowed / unobserved
allow union: declared-allowed / unobserved
other port: declared-not-allowed / unobserved
incomplete inventory: undetermined / unobserved
implementation unknown: undetermined / unobserved
contradictory observation: declared-not-allowed / success-receipt
allowed but failed: declared-allowed / failure-receipt
allowed and observed: declared-allowed / success-receipt
PASS 10 known-answer checks
```

The script does not use real records, credentials, networks or a running service. Matching its known answers checks the stated educational normalization and reconciliation logic, not the correctness of a vendor's implementation, a specific policy deployment or the completeness of any real evidence. The manifest verifies the listed file bytes; it is not itself proof of origin.


The teaching script consumes already evaluated fictional peer-and-port sets. An empty outer inventory means the reviewer has stipulated no applicable policy; an inner empty set is one applicable policy allowing no listed combination. A missing inventory remains unknown, as does a stipulated unsupported or unverified implementation. Two independent output columns preserve declaration and observation. It does not parse YAML, evaluate selectors or IP blocks, named ports, plugin-dependent behavior or native rules, and it cannot determine whether Pod traffic actually occurred.

## Reporting boundary

Document what was and was not observed. A defensible report can say that the declared ordinary connection outcome was not allowed under the complete reconstructed policy model as of a stated evidence snapshot, and that an independently supplied dataplane receipt used a separately identified endpoint and time. If time or instance identity is not established, present the discrepancy as unresolved. Never assert absolute isolation, successful remediation or individual attribution based on a policy name, an API receipt or the synthetic tests.

## Source

- Kubernetes project, [v1.36 Network Policies documentation](https://v1-36.docs.kubernetes.io/docs/concepts/services-networking/network-policies/), sections covering prerequisites, isolation, policy resource, Pod lifecycle and implementation limitations. Reviewed January 1, 2027.

Declared policy union and separate evidence status were exercised only with closed synthetic records.
