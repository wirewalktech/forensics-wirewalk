---
title: 'OCI runtime lifecycle evidence: distinguish container state, configuration and workload
  effects'
seo_title: 'OCI Runtime Forensics: Lifecycle State and Configuration Scope'
description: Reconcile preserved OCI runtime state, configuration capture timing and workload
  receipts using a pinned specification and twelve closed checks.
slug: oci-runtime-lifecycle-state-configuration-evidence
permalink: /writing/oci-runtime-lifecycle-state-configuration-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0218
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Containers
- Cloud evidence
- Evidence quality
- Incident response
tools:
- OCI Runtime Specification
- JSON
- Python
platforms:
- Linux
- Cross-platform
artifact_types:
- Runtime state
- Bundle configuration
- Container process identity
- Lifecycle receipt
filesystems: []
methods:
- State qualification
- Identity-scope review
- Known-answer comparison
level: Intermediate
use_cases:
- Container incident evidence review
- Runtime configuration reconciliation
- Examiner training
version_scope: OCI Runtime Specification v1.2.1, Runtime and Lifecycle, Linux container state
  scope. CPython 3.12.16 classroom model.
execution_status: 12 closed known-answer checks executed twice with matching output. No native
  container runtime, application, JSON schema validator, process observation, bundle collection,
  configuration execution or performance tested.
prerequisites:
- Container image and runtime fundamentals
- Authorized saved runtime records
- Disposable Python directory
related:
- oci-image-digest-provenance-graph-evidence
- kubernetes-audit-event-stage-evidence
- linux-process-coredump-metadata-coverage
- volatility-windows-process-context-pid-reuse-evidence
content_sha256: 829617c56932f259cc6e2c419230b54ab9e6722e8a23d8614cda15684b7c26a4
---

An authorized security review finds a container configuration that declares a workload, a runtime record marked created, and a later export of a modified bundle configuration. A report concludes the workload ran with precisely the later settings. That conclusion collapses three separate evidence boundaries: requested configuration, runtime lifecycle state and observed application effects.

The [Open Container Initiative Runtime Specification](https://github.com/opencontainers/runtime-spec/blob/v1.2.1/runtime.md) defines semantics for runtime state and operations. This guide pins version 1.2.1. It covers review of existing authorized exports with Linux-specific process field requirements and doesn't rely on a particular runtime's command syntax, orchestrator event names, storage layout or log format. It does not access, start, stop, inspect or execute any real container.

## Interpret the state word before assigning a workload outcome

The specification's State section defines the container's identifier, status, bundle path and associated information. Its four standard status names provide a structured vocabulary.

| Runtime status | Bounded interpretation |
| --- | --- |
| creating | Runtime creation is in progress |
| created | Runtime creation finished; the user program has not been executed and the container process has not exited |
| running | User program executed and container process has not exited |
| stopped | Container process exited |
| implementation-specific value | Requires the vendor's definition and evidence of that version; don't map automatically |

The runtime may define additional status values. These are not synonyms for the four standard values; confirm their implementation-specific meanings. A configuration's existence is not a runtime start receipt. A standard running observation supports a report about the process lifecycle, but is not an application readiness check, a network service availability guarantee, successful task completion or proof of actions performed. A stopped observation is not an exit-code record or explanation of why the process stopped. The specification describes several possible ways a process can end. Establish a cause only with suitable additional evidence.

The standard describes lifecycle operations, not a mandated command-line interface. Different runtimes and orchestrators may expose logs and higher-level statuses with other names and lifecycle semantics. For example, an external desired-state object and a runtime state response can both be meaningful while describing different points in a reconciliation process.

## Scope identifier and process observations

The standard specifies container identifier uniqueness on a host, not across hosts. Preserve the host identity, runtime identity, scope of the exporting entity and separately established lifecycle identity. A host-local container ID seen on different hosts must not automatically be joined. Reusing an identifier after deletion and a new creation can also complicate historical joins. The bundle path is an absolute host path in the specification; it points at the relevant directory but is not a digest of the directory's historical contents.

For Linux, the process ID is required in created and running state. Its meaning can be relative to the namespace of the observer for hooks, as documented in the State definition. Preserve how a process identifier was observed and the namespace context. A matching PID is not sufficient to establish continuity across observations without an appropriate lifetime or creation identity. Do not substitute a PID from another namespace or a later process with the same numerical identifier.

| Source | Information to preserve |
| --- | --- |
| State response | Exact runtime identity and spec version, host scope, ID, status and bundle path |
| Process evidence | PID where applicable, observation namespace, birth/exit evidence if independently available |
| Lifecycle events | Export interval, create/start/exit observations, success or error evidence and source scope |
| Configuration artifact | Acquisition identity, capture time, exact bytes or digest, and evidence binding those bytes to the create operation |
| Workload records | Application readiness, action, transaction or completion receipts independently qualified for their producer |
| Orchestration evidence | Desired-state meaning, identity, scope, lifecycle relationship and reconciliation timing |

## A later configuration is not a historical receipt

The Lifecycle section of the pinned specification describes creation of the environment according to configuration at the create stage, followed later by running the user-specified program during start. It further specifies that subsequent edits to the configuration file after creation do not change the already created container. This is a key reason to preserve the exact configuration version bound to creation.

An acquisition made after a service interruption might find a later file version, perhaps written by a configuration management system for a future creation. A digest proves the captured bytes can be checked subsequently; it alone does not identify which configuration was consumed historically. The runtime state bundle path can help associate the observation with a location, but does not prove byte identity or the time at which the file was interpreted. Establish those relationships with a separately preserved create receipt, versioned build or configuration records tied to the actual instance, or equivalent evidence. Likewise, an approved image digest identifies image content within its own model; it does not identify all runtime environment overrides or mounted data.

## Normalize a hypothetical record sequence

| Evidence item | Invented observation | What can be supported |
| --- | --- | --- |
| state A | created, instance X | Creation stage reached; user program not executed per state semantics |
| configuration B | digest B, collected later | Bytes of B at collection, historical linkage unresolved |
| state C | running, instance X | User program executed, not yet exited at this observation |
| application D | no receipt available | Business outcome unresolved |
| state E | stopped, instance X | Process exit reported; cause unresolved |

When A and C have matching lifecycle identity and reliable ordering, they support the specified progression. They do not define a precise start timestamp unless an independently qualified event records it. Two state snapshots may bound a transition within an interval when observation order and scope are known. If one snapshot is cached or collected with a different timestamp basis, even the interval requires qualification.

Now assume another state record appears with the same ID but different host or an unresolved lifecycle boundary. Do not append it to the first sequence automatically. A later configuration matched by pathname without create binding remains a point-in-time observation. If a create operation is documented to have consumed precisely the archived bytes, say how that relationship was established; this is a separate claim from current runtime or application effects.


## Reproduce the closed classification exercise

- [Teaching script](/assets/labs/oci-runtime-state/check.py)
- [Observed execution](/assets/labs/oci-runtime-state/observed-run.txt)
- [Fixture scope and running instructions](/assets/labs/oci-runtime-state/README.md)
- [SHA-256 manifest](/assets/labs/oci-runtime-state/SHA256SUMS)

Download the four files into a disposable directory. Inspect the source before executing it. The program accepts no inputs and contains all its own invented records; do not substitute actual client evidence. Verify the bytes and execute locally.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Observed on CPython 3.12.16; the same output was obtained on two consecutive runs.

```text
creating: creation-in-progress
created: created-program-not-yet-executed
running: program-executed-not-exited
stopped: exit-reported-cause-unresolved
created-missing-pid: linux-process-field-unqualified
running-invalid-pid: linux-process-field-unqualified
vendor-status: implementation-status-unresolved
unresolved-instance: unresolved-instance
create-bound: create-bound-configuration
later-config: observed-bytes-only
missing-digest: configuration-unresolved
other-instance: configuration-unresolved
PASS 12 known-answer checks
```

No native container runtime, application, JSON schema validator, process observation, bundle collection, configuration execution or performance tested. These are classroom assertions, not observations of production equipment or measured performance.


## Findings and limitations

The script uses the four standard state words and an explicit scope declaration, plus a separate configuration-linkage classification. For Linux created or running records the normalized PID must be a positive integer under this teaching acceptance rule. It does not implement the OCI JSON schema or validate all runtime implementations. Its record labels only exercise decision branches, with no vendor-specific inference about unknown statuses.

A defensible report includes the pinned runtime specification scope, export producer and version, host and lifecycle linkage, observation interval, original state word and any process semantics. Keep the captured configuration digest and creation linkage separate, and identify which downstream evidence addresses workload effects. If the expected outcome is not independently observed, explicitly decline to claim that work succeeded. If a later configuration differs, describe both byte identities without labeling the difference malicious or causal absent further evidence.

## Primary reference

- Open Container Initiative, [Runtime and Lifecycle, Runtime Specification v1.2.1](https://github.com/opencontainers/runtime-spec/blob/v1.2.1/runtime.md), sections State, Lifecycle, Operations (Query State and Create).

Tagged primary source reviewed January 1, 2027. No runtime, container system or actual workload tested.
