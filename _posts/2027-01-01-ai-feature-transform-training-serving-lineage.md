---
title: 'AI pipeline evidence: reconstruct fitted feature transformations across training
  and serving'
seo_title: ML Feature Transformation Lineage and Training-Serving Evidence
description: Verify a feature transform's fitted parameters, missing-value policy,
  units, categorical codes and output order using a closed synthetic parity exercise.
slug: ai-feature-transform-training-serving-lineage
permalink: /writing/ai-feature-transform-training-serving-lineage/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0205
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Evidence quality
- Data formats
- Software supply chain
tools:
- TensorFlow Transform
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Feature schema
- Fitted transformation artifact
- Vocabulary
- Transformation record
filesystems: []
methods:
- Known-answer validation
- Provenance review
- Schema reconciliation
level: Intermediate
use_cases:
- Defensive security engineering
- Incident review
- Analyst training
version_scope: TensorFlow Extended Transform guide reviewed January 1, 2027; standard-library
  CPython 3.12.16 exact-arithmetic toy transform, not TensorFlow or a trained model.
execution_status: 19 closed synthetic transform checks passed twice with matching
  outputs. No TensorFlow installation, feature store, production data, trained model,
  inference, benchmark or real deployment exercised.
prerequisites:
- Basic machine learning preprocessing concepts
- Approved offline review copy
- Python for the classroom exercise
related:
- ai-training-dataset-lineage-release-evidence
- ai-model-drift-integrity-review-evidence
- verify-ai-model-bundle-membership-and-digests
- ai-execution-replay-reproducibility-evidence
- forensic-finding-reproduction-record
ai_pillar: Security of AI
series_id: A08
content_sha256: bfb54da80ada986aa59720b61e8a2de37c269fcc7a86dfc37408528715ba7889
---

An approved classifier receives a feature vector whose column names match the training schema. Even if the model weights and input shape have not changed, a different fitted scaler, a swapped categorical code, an altered missing-value default, or an unrecorded unit conversion can change the meaning of that vector.

When reviewing a change in the model's outputs, separate the fitted **transformation identity** from the input source, model identity and output distribution. A manifest of the training dataset alone will not establish how the model interpreted a record presented months later in serving. This article provides a bounded evidence review method and a reproducible closed classroom exercise; it neither evaluates a model nor requests online access to a feature store.

## 1. Distinguish transform logic from fitted state

The [TensorFlow Extended Transform component guide][tfx] distinguishes ordinary per-record calculations from operations that must analyze the wider dataset. It describes how computed statistics or vocabularies can be incorporated into a reusable transformation graph that operates consistently at training and serving. This eliminates one potential source of skew when the same transformation is actually applied as intended. It does not establish that your deployment loaded the correct graph, that upstream feature definitions are unchanged, or that the serving data distribution matches the training population.

A preprocessing operation may have two essential identities:

- The function, including unit conversion, ordering, conditional and missing-data logic.
- The fitted state, including means, ranges, vocabulary mappings, bucket boundaries, and other parameters calculated or selected during training.

A feature name and compatible type are often insufficient to recover both. Two preprocessing artifacts can export identically named numeric columns while mapping the same categorical input or measurement to different values. A different output can reflect a legitimate, approved update rather than compromise; the goal is to determine the relevant evidence and avoid unjustified attribution.

The [W3C PROV Ontology][prov] models entities, activities and their provenance relationships. It can inform an evidence graph in which datasets, fitted parameters and feature vectors are entities, and fit or transform executions are activities. There is no requirement to use that ontology for this guide's worksheet, and the exercise does not implement an RDF/OWL parser.

## 2. Trace inputs, transformations and outputs separately

| Layer | What to record | Typical uncertainty |
| --- | --- | --- |
| Raw feature | Source schema/revision, unit, population and time window, identity | Unit information absent or source revised |
| Fit activity | Function version, training partition, fit configuration and run identity | Statistics derived from unknown subset |
| Fitted artifact | Configuration/byte identity, ordered vocabulary, constants and schema | Nominal model release shares another scaler |
| Transform invocation | Loaded artifact identity, runtime options, effective input schema | Receipt describes intended rather than loaded artifact |
| Output vector | Position/name/type, missing-state behavior, test observation | Correct shape but wrong meaning |
| Review decision | Known-answer results, discrepancies, authorization and disposition | Selected rows pass; actual production coverage unknown |

If deployment changes are disputed, record which identifiers came from a manifest, which were observed at runtime, and which are unverified. Retain any approved original and previous transformation artifacts separately. No investigation should replace or repair a production transform simply to make a reference result match.

## 3. Test the fitted state with selected known-answer rows

The classroom schema has a duration feature in seconds and a category named state. The fitted training record declares a mean of 10 seconds and scale of 2 seconds, so its transformed duration is (seconds minus 10) divided by 2. These constants are invented rather than fitted from any real data. A missing duration has a separate explicit fill policy of 10 seconds.

Category names map to numeric codes: ok to 1, review to 2, and previously unseen categories to 0. The vector order is duration followed by state. These are merely the exercise's declared rules, not a universal ML feature-engineering policy.

Download [lab.py](/assets/labs/ai-feature-transform-training-serving-lineage/lab.py), [observations](/assets/labs/ai-feature-transform-training-serving-lineage/observations.txt), [README](/assets/labs/ai-feature-transform-training-serving-lineage/README.md) and [SHA256SUMS](/assets/labs/ai-feature-transform-training-serving-lineage/SHA256SUMS). In a disposable offline directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script uses Python fractions for exact classroom arithmetic. It defines a digest of its deterministic JSON configuration encoding and compares seven known-answer rows, including explicit unit conversion, missing values, unknown category and unsupported-unit rejection. Each of six deliberately differing fictional configurations must change its configuration digest; each is then checked against the exact set of affected known-answer rows.

The local Python 3.12.16 run recorded, in part:

```text
golden 1 ('0', '1')
golden 2 ('2', '2')
golden 3 ('-2', '1')
golden 4 ('0', '2')
golden 5 ('2', '0')
golden 6 ('2', '1')
golden 7 reject-unit
fit-other-mean changed known answers [1, 2, 3, 4, 5, 6]
unit-mismatch changed known answers [6]
missing-default changed known answers [4]
vocabulary-reordered changed known answers [1, 2, 3, 4, 6]
unknown-default changed known answers [5]
feature-order changed known answers [1, 3, 4, 5, 6]
PASS 19 synthetic transform checks
```

Rows 2 and 6 represent the same duration of 14 seconds in two different units, with different state values. They have equal transformed duration but different category codes. The unknown-category and missing-value controls are independent. Notice that the feature-order change did not change row 2's displayed tuple: both components are 2. A single coincidentally symmetric test row would miss this problem. Select discriminating known answers rather than relying on one convenient sample.

The toy serialization is deterministic for its fixed Python dictionary but is not a universal canonical-JSON specification for arbitrary production artifacts. The exercise does not validate an actual scaler, fit procedure, exported graph, typed tensor, floating-point tolerance, signature or feature store.

## 4. Reconcile an output difference under an authorized review

Locate the approved release evidence and independently document the fitted artifact and schema. Reconcile relevant units and feature semantics at the input boundary. If there are categorical mappings, seek the actual vocabulary representation and unknown/missing policy, not just the human-readable category list. For fitted numeric stages, preserve the statistics and the fit population identity from which they were derived.

Next inspect available deployment receipts to identify which artifact was actually selected, and how the feature order and type were presented to the next component. Use only an approved isolated instance or synthetic copy for validation. If native tools are available, exercise the released transformation itself on approved safe fixtures and compare results using stated precision, rounding and null-handling rules. Record outcomes in a new artifact; leave originals unchanged.

Do not interpret a transformed feature discrepancy as proof of data poisoning, an unauthorized change, or the cause of the full model behavior. An analyst also must consider changed source distributions, stale joins, data availability, routing, runtime changes and downstream use. Where necessary, seek independent review of a documented controlled reproduction rather than trial modifications to a live service.

## 5. Report the evidence at its demonstrated layer

A suitable reporting statement might be: "Within the seven authorized known-answer records, the reviewed feature mapping returned the specified reference vectors except for the missing-duration case. The deployed fitted-artifact identity was not available; the cause and production scope of the discrepancy remain unverified."

A successful check does not establish agreement on all input values or every software/hardware environment. Repeat on relevant boundary cases and independently verify artifact identities. The [training-dataset lineage guide](/writing/ai-training-dataset-lineage-release-evidence/) addresses the upstream source record, while the [execution-replay guide](/writing/ai-execution-replay-reproducibility-evidence/) covers broader reproducibility. Preserve intermediate provenance so that later independent reviewers can decide whether the fitted state, input source, runtime or evaluation claim actually changed.

## References

- [TensorFlow: The Transform TFX Pipeline Component][tfx], reviewed January 1, 2027.
- [W3C Recommendation: PROV-O, The PROV Ontology][prov], April 30, 2013, sections 2 and 3.1, reviewed January 1, 2027.

[tfx]: https://www.tensorflow.org/tfx/guide/transform
[prov]: https://www.w3.org/TR/prov-o/
