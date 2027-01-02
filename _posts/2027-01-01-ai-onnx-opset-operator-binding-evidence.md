---
title: 'ONNX model assurance: reconcile operator-set imports with schema binding receipts'
seo_title: 'ONNX Opset Evidence: Operator Domain, Version and Schema Binding'
description: Distinguish ONNX serialized model identity, IR version, domain-specific
  operator imports and independently reviewed compatibility and runtime receipts.
slug: ai-onnx-opset-operator-binding-evidence
permalink: /writing/ai-onnx-opset-operator-binding-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0246
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Software supply chain
- Evidence quality
- Tool validation
tools:
- ONNX documentation
- Python
- Operator schema worksheet
platforms:
- Cross-platform
artifact_types:
- ModelProto import inventory
- Operator declaration
- Node inventory
- Binding receipt
filesystems: []
methods:
- Scope assessment
- Dependency inventory
- Known-answer validation
- Version reconciliation
level: Intermediate
use_cases:
- AI model release review
- Defensive regression planning
- Independent assurance
version_scope: ONNX 1.25.0 IR Specification and Versioning documentation (edition
  displayed by project, reviewed January 1, 2027 ET); CPython 3.12.16 fictional worksheet.
execution_status: Eleven deterministic synthetic worksheet cases repeated twice with
  matching output. The inventory contains invented operator names, domains and versions;
  no ONNX runtime, parser, real model, schema registry, model inference or hardware
  tests.
prerequisites:
- AI model artifact identity
- Graph and dependency vocabulary
- Authorized offline training question
related:
- ai-onnx-external-tensor-evidence
- verify-ai-model-bundle-membership-and-digests
- ai-execution-replay-reproducibility-evidence
- ai-model-serving-rollback-dependency-evidence
- ai-model-card-evaluation-release-binding
ai_pillar: Security of AI
series_id: A09
content_sha256: 650ba95bcd8cfb539638b435f46d592b0d76b497423e8081c45116a1afddc72a
---

A release team produces an ONNX model whose serialized bytes match the approved manifest. Another reviewer reports that the target application binds an operator to a different declaration than expected. Is the discrepancy possible without changing the model file?

The model bytes are one part of the answer. The interpretation of an operator depends on a declared operator-domain/version binding. The implementation that executes it is a further matter. This article presents an evidence reconciliation worksheet, not a compatibility checker or instructions for loading arbitrary models. It concerns an authorized, offline assurance review in which a qualified reviewer has supplied a structured inventory, not the direct examination of an untrusted protobuf.

## 1. Identify the distinct version layers

The ONNX project's [Intermediate Representation specification][ir] defines the serialized graph and describes model-specific operator-set imports. The associated [Versioning document][version] treats operators as contracts describing signatures and semantics; an operator declaration has a domain, name and introduction version. An operator set is identified by a domain/version pair. Those pairs declared by a model constrain which operator declarations it requires.

An ONNX release label, the model's IR version, a producer's model version and a domain-specific opset version are not interchangeable. The ONNX operator inventory can evolve independently of the IR. The model file may also contain human-oriented identifying fields that are useful metadata but do not replace cryptographic artifact identity.

For each ordinary graph operator, identify its domain and operator name and the imported opset version applicable in the relevant graph context. The Versioning document's illustrative operator-set history demonstrates that a declaration can continue into a later set without a change to its introduction version. For an operator known to remain present and compatible in the imported set, the worksheet models this by selecting the latest listed introduction version no later than the import. The actual set membership matters: the project documentation also illustrates removal of an operator, so a historical version number alone cannot establish availability in a later set. The simple toy inventory below explicitly assumes no removals; it does not implement real binding rules. Do not infer an operator's signature from just its unqualified name or the latest schema visible in a different software release.

| Identity | Evidence expected |
| --- | --- |
| Model package | Serialized model digest, separate external tensor data inventory when present |
| Format interpretation | Exact extractor, IR version and applicable spec edition |
| Imports | Domain-specific operator-set versions from the relevant context |
| Graph node | Stable location or scoped identity, domain, operator name and extraction boundary |
| Schema binding | Reviewed versioned schema inventory and applicable operator declaration |
| Runtime implementation | Installed runtime release, execution provider, approved extension/function handling and independently observed compatibility |
| Actual evaluation | Frozen configuration, inputs, runtime result comparison and qualified limits |

This extends the [external tensor dependency reference](/writing/ai-onnx-external-tensor-evidence/), which addresses distinct byte-level dependency concerns. Matching a model file or all its tensor objects does not establish that an installed runtime can interpret or execute it correctly.

## 2. Describe the scope of a declaration inventory

Before comparing records, make the inventory identity explicit. A provider can support different operator domains, and the same operation name does not necessarily refer to an identical contract across domains. The ONNX default operator set uses an empty domain string in the model-import representation described by the Versioning documentation. Preserve the original representation and record any version-appropriate normalization applied by an approved extractor.

A real review also needs to account for graph nesting, model-local functions, operator overload identity and separately declared function-level imports where applicable. The IR specification describes model-local functions and contexts. Do not apply an outer model import map indiscriminately to a function's body or treat every node as a simple standard-domain primitive. Operators can require additional availability, type, shape or semantic constraints beyond the import declaration.

The worksheet below intentionally reduces this complexity to a flat list, an explicit domain/version mapping and a fictional catalog of reviewed operator declarations stipulated to persist after introduction for the exercise's range. It assumes an import record for each domain being assessed and a one-to-one positional association of nodes with reported binding receipts. That is only the exercise's declared receipt format, not a full implementation of ONNX constraints. A proper extraction report should use stable node paths, identify incomplete graph traversal and retain any missing nodes, functions or declarations.

A catalog lacking a declaration is evidence that it was not found in the supplied inventory; it does not establish that no such operator exists anywhere. A matching receipt similarly means the worksheet values reconcile under its stipulated assumptions, not that a live runtime selected a particular implementation.

## 3. Work through a controlled version gap

Define the fictional operator ExampleA in the default domain, introduced in schema versions 1, 3 and 7 in our invented catalog. At imported version 6, the exercise expects the declaration introduced at version 3. An import version 7 instead expects the declaration introduced at version 7.

An explicitly different fictional domain, org.training, supplies ExampleB introduced at versions 2 and 5. Imported version 4 falls between those two declared versions and the worksheet expects 2. Operators are not compared across these domains even if other names or version numbers happen to match.

These are invented toy names and schema histories: they are not real ONNX operators or registered domains. Negative cases deliberately supply an absent domain import, a missing schema record, an import older than the first applicable declaration, conflicting receipts, duplicate domain records, an incomplete receipt list and an invalid Boolean imported as a version. The goal is not to probe software acceptance of invalid inputs but to practice a narrowly defined evidence-boundary check.

## 4. Run the closed receipt exercise

Save the local [lab source](/assets/labs/ai-onnx-opset-operator-binding-evidence/lab.py), [README](/assets/labs/ai-onnx-opset-operator-binding-evidence/README.md), [observations](/assets/labs/ai-onnx-opset-operator-binding-evidence/observations.txt) and [manifest](/assets/labs/ai-onnx-opset-operator-binding-evidence/SHA256SUMS) to a disposable directory. Review the source. The only input is fixed, invented data in the script. It uses CPython 3.12.16 standard library and does not open a model, load an ONNX library, run a provider or query a service.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The two local runs produced identical results, including:

```text
older-import: worksheet-consistent
version-gap: worksheet-consistent
new-schema: worksheet-consistent
wrong-schema: binding-receipt-conflict
other-domain: worksheet-consistent
missing-domain: missing-import
unknown-schema: schema-not-in-inventory
too-early: no-compatible-schema-in-inventory
duplicate-domain: duplicate-import
missing-receipt: receipt-coverage-mismatch
boolean-version: invalid-version
11 known-answer checks passed. Fictional schema inventory only.
```

Observe that the success category is worksheet-consistent, not "model valid." It compares a claimed declaration tuple with the greatest introduction version not exceeding the stipulated domain import, after checks for the simplified receipt shape. The worksheet is not intended to validate arbitrary inputs, model graph validity, real ONNX schema compatibility, signatures, shapes, data types, runtime implementation or actual behavior. There is no production modification or rollback.

## 5. State what remains necessary

In a real, independently authorized evaluation, preserve the release artifact and source, scope the complete operator and dependency inventory, document the exact versioned schema source and confirm applicability against the model IR and distinct graph contexts. Review runtime and provider support separately with appropriate qualified tools and controlled procedures; do not execute unfamiliar supplied model artifacts in an evidence environment to obtain a receipt. A documentation or inventory review cannot establish real model correctness.

A qualified finding can report that a particular declared import and supplied operator binding receipt disagree with the independently reviewed catalog for a specified node. It cannot establish why, prove intentional tampering, or determine runtime behavior without additional evidence. The [execution replay evidence guide](/writing/ai-execution-replay-reproducibility-evidence/) addresses the separate conditions for a controlled comparison of outputs.

**Source scope:** IR and Versioning documentation in the project's displayed ONNX 1.25.0 documentation edition, reviewed January 1, 2027 ET. The exercise intentionally uses a fictional operator registry and never imports ONNX or executes a model.

[ir]: https://onnx.ai/onnx/repo-docs/IR.html
[version]: https://onnx.ai/onnx/repo-docs/Versioning.html
