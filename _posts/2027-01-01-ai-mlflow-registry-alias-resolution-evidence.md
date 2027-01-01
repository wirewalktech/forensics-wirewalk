---
title: 'MLflow registry evidence: distinguish an approved alias from the version a
  worker loaded'
seo_title: MLflow Registry Alias Resolution, Version and Worker Identity Evidence
description: Reconcile approval, registry alias resolution and the actual loaded model
  receipt without assuming that a mutable alias preserves historical model identity.
slug: ai-mlflow-registry-alias-resolution-evidence
permalink: /writing/ai-mlflow-registry-alias-resolution-evidence/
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
- MLflow
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Model registry version
- Alias resolution record
- Deployment receipt
- Model artifact manifest
filesystems: []
methods:
- Source reconciliation
- Known-answer validation
- Version reconciliation
level: Intermediate
use_cases:
- Defensive security engineering
- Independent evidence review
- Analyst training
version_scope: MLflow official online 3-series registry concepts and Python client
  reference, reviewed January 1, 2027; closed CPython 3.12.16 worksheet, no MLflow
  installation.
execution_status: Eleven closed invented receipt checks passed twice with identical
  text. No registry, model load, artifact store, service, signatures, approval system
  or real deployment tested.
prerequisites:
- Basic model registry and artifacts
- Authorized deployment documentation
- Python for the offline exercise
related:
- ai-model-card-evaluation-release-binding
- ai-model-serving-rollback-dependency-evidence
- verify-ai-model-bundle-membership-and-digests
- ai-training-dataset-lineage-release-evidence
- ai-execution-replay-reproducibility-evidence
ai_pillar: Security of AI
series_id: A20
doc_id: WW-F-A-0229
content_sha256: 13cf30053bfcc1499c755f1377f8e0c5fe373edd77378ddf371eef05e7e78c79
---

An inference worker's configuration says to use a model called classifier-demo through an alias named approved. A review document records that version 7 was approved. A later registry screen shows that approved now points to version 8. These three observations are not interchangeable. They are observations of a desired name, an approval decision, and a mutable reference at a particular inspection time, respectively.

This guide concerns a security review of deployment **identity**, not whether a model's predictions are correct. Establishing the model version loaded by a particular authorized worker may matter when evaluating an incident, reconstructing a release or explaining why two recorded observations differ. It does not establish that a particular input was processed by that worker, or that a changed model caused an incident.

## 1. Identify distinct MLflow referents

The [MLflow Model Registry documentation][registry] describes a registered model as containing versions, aliases and other metadata. A version-qualified model URI uses a name and version number; an alias-qualified model URI instead uses a named mutable reference. The [Model Registry workflow documentation][workflow] describes resolving the alias again in a later invocation after a reassignment. Do not interpret a current alias resolution as evidence of what a previous invocation resolved. The documentation does not assert that all already-running workers automatically reload when an alias changes.

The [MLflow Python client reference][client] describes creating a model version with a source URI, optional run identity and link, and other attributes. Those references can relate a registry record to a tracking activity and artifact location. Preserve them, but distinguish references from independently verified artifact bytes and from evidence that a running process actually loaded those bytes.

| Evidence object | Preserve in an authorized incident/release review | Does not establish by itself |
| --- | --- | --- |
| Approval record | Decision ID, authorized approver, permitted registry and model name, version, artifact identity, effective scope and timestamp | Worker loaded the approved artifact |
| Alias record | Registry identity, name, alias, resolved version, observation or transaction time and receipt source | Historical resolution outside the observation boundary |
| Version record | Registry identity, model name, version, source URI, run identity if recorded and artifact references | Actual storage contents or their runtime use |
| Artifact manifest | Agreed byte scope, identities and validated digests of constituent objects | That a worker consumed those files |
| Worker receipt | Instance and invocation scope, resolved model version, validated loaded artifact identity, effective configuration | That every request used the same instance |
| Request linkage | Independently supported request identity, applicable worker and runtime invocation | Correct inference or causal attribution |

A registry name and integer version can be scoped to one service or environment. The same name/version in another registry is not necessarily the same record. A digest comparison is only meaningful for compatible byte scope and algorithm, and should use a trusted approved reference rather than a reference generated from the subsequently questioned object.

## 2. Reconciling the time boundary

Define the question first. For a release acceptance review the relevant time might be the load operation; for a retrospective review it might be the processing of a particular request. Do not substitute a time at which the reviewer checked the current registry for either.

Record the provenance and temporal scope of every observation. If a registered model was promoted from another version, do not infer an exact binary match just from a familiar source lineage. Querying and preserving any actual registry records requires independent authorization and appropriate access; a routine educational review does not justify remote requests, credential access, new data exports, or collecting real inference content.

When a load receipt is available, compare its decision or transaction link against the authorized approval and resolution records. If the worker booted before an alias change, it may retain its prior version until a load event. That is a possible deployment design, not an observed behavior of every MLflow deployment. Examine the available lifecycle evidence. If the historical alias event history is absent or incomplete, mark the missing interval unresolved instead of guessing the value from the first later snapshot.

## 3. Closed classroom receipt exercise

Download the [Python worksheet](/assets/labs/ai-mlflow-registry-alias-resolution-evidence/lab.py), [README](/assets/labs/ai-mlflow-registry-alias-resolution-evidence/README.md), [recorded observations](/assets/labs/ai-mlflow-registry-alias-resolution-evidence/observations.txt) and [checksum manifest](/assets/labs/ai-mlflow-registry-alias-resolution-evidence/SHA256SUMS) to an offline classroom directory. The script imports standard-library modules, generates no external requests, uses no real registry credentials and does not load a model.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

The fictional baseline contains three receipts. Approval identifies registry training-A, model classifier-demo, version 7 and the SHA-256 digest of an invented string standing in for an already-established artifact digest. Alias resolution identifies version 7 and the same decision ID. The worker also declares version 7, the same decision ID and the same byte receipt. In each alternate case one field or scope changes.

Recorded CPython 3.12.16 output:

```text
match declared-receipts-match
alias-reassigned alias-version-mismatch
loaded-old-version worker-version-mismatch
same-version-different-bytes worker-byte-receipt-mismatch
different-registry registry-mismatch
different-model model-mismatch
wrong-alias alias-mismatch
later-observation decision-scope-mismatch
missing-bytes incomplete
boolean-version invalid-version
zero-version invalid-version
PASS 11 closed registry-receipt checks
```

A later registry observation might be perfectly valid as a statement about the later decision, but it is not a substitute for evidence at sample-001. A matching integer version with a different byte receipt is also a discrepancy requiring review. It could reflect different digest scopes, an erroneous worksheet, a different artifact, or another explanation. The exercise does not attempt to identify which occurred.

This is a literal projected record comparison. Its strict fictional contract uses a positive integer version and one specific alias; it is not MLflow's input validator. It assumes the receipts are already authenticated and bound to the relevant time and operation; matching strings do not themselves establish those prerequisites. It does not parse MLflow responses, authenticate approvals, resolve aliases, verify underlying artifact bytes or check the real model runtime.

## 4. Stage the independent review

Work from authorized copies of the approval, registry and deployment records. Preserve source identity and capture time, relevant clock uncertainty, filtering rules and any missing receipts. Limit the dataset to the required model/deployment identifiers. A registry source location may expose sensitive internal infrastructure and should not be disclosed in a public report.

Reconcile explicit version identity first and then manifest scope. If the provider's response records only a mutable alias, seek a contemporaneous load or resolution record rather than treating a new alias lookup as definitive. If there is an established artifact digest contract, inspect the corresponding approved and loaded receipts using the [model bundle integrity procedure](/writing/verify-ai-model-bundle-membership-and-digests/). If a rollback is questioned, verify the relevant configuration, dependencies and state as well; see [rollback dependency evidence](/writing/ai-model-serving-rollback-dependency-evidence/).

Do not change an alias, re-register a model, deploy a previous version or reload a worker merely to reproduce historical observations. That can erase the distinction under investigation. Any necessary controlled reproduction requires an isolated authorized environment and a documented separate objective.

## 5. Interpret the receipt without promoting it into a finding

A bounded report could say: "The supplied approval names version 7. The later observation of the alias references version 8 and is not tied to the questioned load operation. The worker's loaded version for that operation remains unresolved."

Where matching independent receipts do exist, document precisely which component, version, manifest, time and worker were established, and what remains outside that chain. A model registry helps manage deployment names and versions. Verification depends on binding the approval and resolution to the actual observed load, not relying on the semantics of a mutable name.

## References

- [MLflow Model Registry: concepts][registry], reviewed January 1, 2027.
- [MLflow Model Registry Workflows: fetching a model by version and alias][workflow], reviewed January 1, 2027.
- [MLflow Python client API: create_model_version][client], reviewed January 1, 2027.

[registry]: https://mlflow.org/docs/latest/ml/model-registry/
[workflow]: https://mlflow.org/docs/latest/ml/model-registry/workflow/
[client]: https://mlflow.org/docs/latest/api_reference/python_api/mlflow.client.html
