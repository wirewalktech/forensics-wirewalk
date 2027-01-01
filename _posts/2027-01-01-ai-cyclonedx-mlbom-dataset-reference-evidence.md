---
title: 'CycloneDX ML-BOM evidence: reconcile model-to-dataset references without assuming
  complete provenance'
seo_title: CycloneDX ML-BOM Dataset Reference and Provenance Evidence
description: Review local CycloneDX 1.7 references from model cards to dataset components,
  distinguish structural resolution from provenance and assess declared completeness.
slug: ai-cyclonedx-mlbom-dataset-reference-evidence
permalink: /writing/ai-cyclonedx-mlbom-dataset-reference-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Software supply chain
- Evidence quality
- Documentation
tools:
- CycloneDX
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Machine learning bill of materials
- Model card
- Dataset component reference
- Dependency graph
filesystems: []
methods:
- Graph reconciliation
- Known-answer validation
- Scope assessment
level: Intermediate
use_cases:
- Defensive security engineering
- Independent evidence review
- Analyst training
version_scope: CycloneDX JSON 1.7 reference and official OWASP ML-BOM guidance reviewed
  January 1, 2027; CPython 3.12.16 projected local graph exercise.
execution_status: Nine closed synthetic local-graph checks passed twice with matching
  text. No full CycloneDX serialization/schema validator, signing system, real BOM,
  dataset, model or production asset tested.
prerequisites:
- Basic SBOM and ML lifecycle concepts
- Authorized inventory documentation
- Python for the offline exercise
related:
- ai-training-dataset-lineage-release-evidence
- ai-model-card-evaluation-release-binding
- verify-ai-model-bundle-membership-and-digests
- slsa-build-provenance-attestation-evidence
- ai-holdout-test-evidence-integrity
ai_pillar: Security of AI
series_id: A08
doc_id: WW-F-A-0227
content_sha256: 870d4019d565107c1d6b86ec976b62db87fcfecd93e35915612506f97b6fcede
---

A machine-learning bill of materials (ML-BOM) may enumerate the model, the data used for training or evaluation, and related software components. An analyst can explore the inventory without access to the original private datasets. That is a useful way to organize a review. A document that points to a named dataset, however, does not by itself prove that the specified records were delivered to a particular training activity.

This guide considers the narrower structural question: **do the declared model-to-dataset references identify the intended local components within this BOM, and what additional evidence is needed to establish a supported lineage finding?** It complements byte-level artifact verification and build provenance; it is not a substitute for either.

## 1. Read the document types and references

The [CycloneDX 1.7 JSON reference][spec] describes a machine-learning model component and its model-card object, which can contain model parameters and dataset information. The [OWASP CycloneDX ML-BOM guide][guide] distinguishes two representations for dataset information: an inline description inside model-card parameters, or a reference to a separately described data component. The JSON reference documents the dataset reference using the target component's BOM reference, and also specifies a form for links to another BOM.

A local BOM reference, the field spelled `bom-ref`, functions as an identifier within the document. It is not necessarily a globally resolvable name, a digest, or independently issued identity. Preserve the BOM identity and revision when referring to its internal references. The same `bom-ref` string in two different documents must not silently merge unrelated records.

Consider four different fields or relationships:

| Evidence layer | What it can help identify | Evidence needed beyond the declaration |
| --- | --- | --- |
| Model component | Named model entry and metadata | Approved artifact binding, digest scope, effective model version |
| Model-card dataset information | Dataset descriptions or component references | Which exact subset, release and role were used |
| Local reference resolution | Whether an edge leads to an identifiable target within the reviewed BOM | Whether the underlying dataset exists and has been independently identified |
| Software dependency graph | Declared software/component relationships | Graph completeness, selected versions, actual build or runtime use |
| Training or evaluation receipt | Activity and the declared artifacts it consumed or produced | Authenticated provenance, validated artifact/dataset identity, appropriate review scope |

A single JSON document may supply more than one type of information, but the questions remain separate. A structurally resolved dataset reference in a model card does not independently prove dataset membership, purpose, authorization, or the absence of leakage into a holdout set. The [document's build provenance](/writing/slsa-build-provenance-attestation-evidence/) may bind a product to a build activity yet not answer which records were used in evaluation.

## 2. Preserve unknown and inline information

A reviewer should not require every documented dataset to be a top-level standalone component. That would dismiss a valid inline representation. Record the document's chosen representation, distinguishing embedded information, local references and externally linked references. Do not fetch an external BOM, dataset location or linked asset merely because a public inventory describes it. External retrieval requires authorization and independently considered provenance, privacy and retention boundaries.

The official [CycloneDX dependency graph guidance][dependencies] treats omission from that graph differently from an explicit empty dependency list. An omitted graph entry may reflect unknown dependencies; it is not automatically a declaration of no dependencies. This is a software-dependency pattern, not a claim that the same specific list semantics automatically apply to every dataset field. An absent model-card dataset field or lack of a local dataset reference must not be promoted into a finding that no training or evaluation data were used.

For a bounded review, identify what the BOM author declares about coverage and completeness and what sources were examined. Distinguish a list intended to describe declared runtime libraries from one intended to cover build tools, training assets or development data. A completeness statement still needs corroboration.

## 3. Execute a closed projected reference check

Download [lab.py](/assets/labs/ai-cyclonedx-mlbom-dataset-reference-evidence/lab.py), the [README](/assets/labs/ai-cyclonedx-mlbom-dataset-reference-evidence/README.md), [recorded observations](/assets/labs/ai-cyclonedx-mlbom-dataset-reference-evidence/observations.txt) and [checksum manifest](/assets/labs/ai-cyclonedx-mlbom-dataset-reference-evidence/SHA256SUMS) into an offline working directory. No BOM or dataset is fetched. The fixture contains a hand-constructed projection of a model entry, two data entries and a library entry into tiny local records; it is not a complete or schema-conforming CycloneDX document.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

The worksheet uses a class exercise contract: the source model has local ID m; its two intended local dataset targets have IDs d1 and d2. The worksheet first detects ambiguous or incomplete local component identities, then checks that local targets exist and have the projected data kind. The duplicate-reference case is an exercise review rule to flag repetition before counting identities, not a claim that all repeated edges are forbidden by CycloneDX. The check assesses the supplied edges only: a subset of the intended d1/d2 set would still resolve, so this exercise does not establish completeness or expected-set equality.

Recorded CPython 3.12.16 observations:

```text
resolved local-dataset-references-resolved
dangling unresolved-local-dataset-reference
wrong-kind dataset-target-kind-mismatch
self-reference dataset-target-kind-mismatch
duplicate-id duplicate-local-ref
duplicate-edge repeated-dataset-reference
missing-id missing-local-ref
no-reference no-local-dataset-references
wrong-model-kind model-unresolved
PASS 9 synthetic local-graph checks
```

These checks expose different conditions rather than hiding every discrepancy behind a single failure flag. A locally dangling reference needs additional evidence or correction in the source inventory. A component identified as a library cannot stand in for the intended data component in this projected exercise. An empty list is labeled as no local references, not "no datasets used."

The checker handles only the supplied simplified record type. It does not recursively traverse real BOM components, validate global BOM reference constraints, interpret model-card inline datasets, resolve external BOM-Links, validate JSON/XML, check hashes, reconstruct actual training lineage or authenticate the BOM issuer. It is a small test of an analytical distinction, not a replacement for a schema-aware CycloneDX implementation.

## 4. Review a real document on an authorized copy

Retain the captured BOM bytes, source information, declared specification version, revision and relevant capture times. Use a separate working copy to perform version-appropriate schema checks, documenting the validator, exact schema and any unsupported extension. Do not treat a schema pass as confirmation that the represented assets were actually used.

Enumerate the references within the applicable model card, preserving the exact representation and relationships. For local references, resolve against the appropriate document scope and determine which object type was referred to. For external references, record the unresolved link separately until it is competently and lawfully corroborated. Keep exceptional or missing fields in the worksheet. A working copy may be annotated for analysis; never change the preserved BOM to make its references appear complete.

Next, reconcile dataset descriptors with approved release receipts and, when authorized, independently maintained membership or digest manifests. Consider transformations and selection: a dataset name or bucket label may not identify the exact version and filtered population. The [dataset lineage guide](/writing/ai-training-dataset-lineage-release-evidence/) addresses this broader problem. If a training and evaluation dataset are described by the same name, avoid assuming overlap or independence without the relevant population evidence.

The privacy boundary is important: a dataset reference may have deliberately limited content to protect confidential materials. Do not expose samples, private paths, access tokens, personal records or proprietary metadata to the public or a model service just to fill a graph edge. Where supporting material cannot lawfully be reviewed, report the limitation.

## 5. Preserve structure and factual support separately

A defensible finding might state: "The dataset references in the reviewed model card resolved to two distinct local data components within the supplied BOM revision. No independently verified training record or dataset membership manifest was available; whether either referenced component identifies the exact training population is unresolved."

If an authorized, independently corroborated training receipt does exist, bind it to its explicit model, data revisions, transforms and activity. Report graph resolution, schema validity, authentication, byte integrity and substantive provenance as separate checks with their evidence and limitations. A complete-looking diagram cannot supply a missing receipt.

## References

- [CycloneDX 1.7 JSON specification reference][spec], modelCard, modelParameters, datasets and reference forms, reviewed January 1, 2027.
- [OWASP CycloneDX Authoritative Guide to AI/ML-BOM][guide], declaring datasets, reviewed January 1, 2027.
- [CycloneDX Software Dependencies use case][dependencies], graph reference and unknown-dependency guidance, reviewed January 1, 2027.

[spec]: https://cyclonedx.org/docs/1.7/json/
[guide]: https://cyclonedx.org/guides/OWASP_CycloneDX-Authoritative-Guide-to-AI-ML-BOM-en.pdf
[dependencies]: https://cyclonedx.org/use-cases/software-dependencies/
