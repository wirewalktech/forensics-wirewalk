---
title: 'AI class-axis evidence: bind score columns to the exact fitted label mapping'
seo_title: 'AI Class-Axis Evidence: LabelEncoder and Score Column Binding'
description: Test target-label encodings across fitted releases and review score-column
  identity without treating matching array shape or encoded integers as semantic identity.
slug: ai-class-index-column-binding-evidence
permalink: /writing/ai-class-index-column-binding-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0285
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Training data provenance
- AI evaluation
- Evidence quality
tools:
- scikit-learn
- NumPy
- Python
platforms:
- Cross-platform
artifact_types:
- Fitted target encoder
- Classifier class axis
- Score row
- Release receipt
filesystems: []
methods:
- Representation reconciliation
- Known-answer validation
- Scope assessment
level: Intermediate
use_cases:
- AI release review
- Defensive triage review
- Independent reproduction
version_scope: scikit-learn 1.8.0 LabelEncoder and LogisticRegression documentation;
  native LabelEncoder with NumPy 2.3.5 and CPython 3.12.16; fixed score rows, not
  model inference.
execution_status: Twelve known-answer checks reproduced in two identical local processes
  with native LabelEncoder and fixed artificial score rows. No classifier trained
  or executed, model artifact inspected or incident evidence used.
prerequisites:
- Target-label concepts
- Frozen release identity
- Approved isolated Python environment
related:
- ai-onehot-category-encoding-receipts
- ai-feature-transform-training-serving-lineage
- ai-multilabel-alert-metric-evidence
- ai-alert-probability-calibration-review
ai_pillar: Security of AI
series_id: A08
content_sha256: 5bd7406bcf41aa27d64906681d32264e4c5f17323cc3a758884384801471f977
---

One defensive triage release describes an alert as class 2. A later release also reports class 2, but its human-readable label is different. Both releases contain valid-looking results and no decoding error appears. A reviewer who treats integer codes as stable identities could silently rename historical recommendations. An array of three scores creates a second version of the problem: a change in column order can preserve its dimensions and numerical values while changing the meaning of every reported score.

The important evidence is the relationship between the encoded value, the ordered class vocabulary, the particular fitted transformer or estimator, and the receipt that records the result. This reference examines native scikit-learn 1.8.0 label encoding alongside an intentionally fixed score worksheet. It does not evaluate the suitability of any model, the correctness of a real alert or a classifier's calibration.

## 1. Distinguish the fitting role from the score producer

The scikit-learn [LabelEncoder 1.8.0 documentation](https://scikit-learn.org/1.8/modules/generated/sklearn.preprocessing.LabelEncoder.html) describes a target-label transformer that represents class labels as consecutive integers and exposes its fitted class vocabulary in the classes_ attribute. This is target encoding, not the feature-encoding operation discussed in our [categorical feature representation guide](/writing/ai-onehot-category-encoding-receipts/). The fact that a training pipeline has both transformations does not imply that they have the same vocabulary or purpose.

A classifier also has a class-axis convention. For example, the [LogisticRegression 1.8.0 API documentation](https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LogisticRegression.html) associates the columns of its probability-returning operations with the estimator's classes. An independent target encoder can be part of the classifier's training data path, but it must not be assumed that the classifier returns the original string labels or that an external decoder shares its mapping. A model wrapper may change output ordering, omit one column or convert a decision function to another unit. Determine which operation actually produced the array first.

A class-map export should be linked to the specific fitted instance and release identified by the authorized evidence packet. Do not restore or deserialize arbitrary model objects simply to retrieve an attribute. An already approved export or a release-engineering receipt can be appropriate when its relationship to the inspected artifact and runtime is established. A saved source configuration records an intention but not necessarily the fitted state that generated the output.

## 2. Preserve the two axes of the result

For a rectangular score export, preserve a row axis identifying each approved record or immutable record revision and a column axis identifying each class or encoded target. Do not infer either from the order of a dashboard screenshot. A CSV retaining column headings may be useful but requires documentation of the exporter, transformations and exact original record references. A screenshot with unlabeled columns cannot disambiguate the class axis, even where the values sum to one.

| Evidence item | What to confirm |
| --- | --- |
| Encoded target | Original value type and exact fitted encoder identity |
| Class list | Ordered values, codebook revision and relationship to score producer |
| Score row | Documented output function, row identity, shape and numeric representation |
| Policy | Which class enters triage, versioned thresholds, abstentions and exceptions |
| Release receipt | Exact fitted artifact, wrapper/configuration and export provenance |

Record the label's approved meaning separately from the training label text. A label such as urgent can indicate a review priority; it does not mean an actual compromise occurred. A class may have an unchanged spelling even when the review policy, training labels or threshold is revised. A valid mapping can establish which score was attached to a label without establishing that the label itself was appropriate.

The synthetic old encoder is fitted with benign, review and urgent. A second instance adds hold. Here urgent moves from index 2 to index 3 and the newer inverse transformation of old index 2 returns review. The two fitted vocabularies are individually valid; the mismatch arises from combining them after the fact. A matching class count is also not enough: the fixed row [0.1, 0.2, 0.7] attaches urgent to 0.7 under the original ordering and 0.1 under a different same-width ordering. The second mapping is a deliberate worksheet error, not another observed native encoder ordering.

## 3. Reject unresolved receipt bindings rather than guessing

A bounded manual reconciliation checks the explicit association between output function and class vocabulary, exact row width, uniqueness of class labels and presence of the requested class. It retains the original order and does not alphabetize columns after export. The artificial bind function below accepts only its narrow fixed vocabulary and deliberately returns UNRESOLVED for mismatched width, duplicate labels or a missing requested target.

This protects against structural ambiguities in the worksheet, but not a false yet structurally valid external mapping. The permutation case illustrates that limitation directly. A row and a wrong-but-unique map still bind numerically. Independent release provenance is thus an acceptance gate that precedes structural comparison. Do not rely on shape, numeric range or the presence of recognizable strings as a substitute for that gate.

If an approved record lacks its fitted class axis, a qualified reviewer may report a score vector at its original positions and explicitly decline semantic interpretation. Preserve the source packet and unresolved state. Do not approximate a label by taking the highest number unless the specific score operation and mapping have been established and the approved decision policy supports such use. Threshold review and [probability calibration](/writing/ai-alert-probability-calibration-review/) remain separate evidence questions.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/ai-class-index-column-binding/lab.py)
- [Observed output](/assets/labs/ai-class-index-column-binding/observations.txt)
- [Instructions and scope](/assets/labs/ai-class-index-column-binding/README.md)
- [SHA-256 manifest](/assets/labs/ai-class-index-column-binding/SHA256SUMS)

Save all four files locally in an approved disposable teaching directory. Review the source and verify its listed hashes before running the supplied inert fixed fixture.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual stdout, reproduced byte-for-byte in two local processes:

```text
Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0
old class axis: ['benign', 'review', 'urgent']
encode urgent, benign, review: [2, 0, 1]
decode 2, 0, 1: ['urgent', 'benign', 'review']
new class axis: ['benign', 'hold', 'review', 'urgent']
same urgent label has new code: [3]
old code 2 decoded by new mapping: ['review']
correct urgent receipt: 0.7
permuted same-width axis changes binding: 0.1
new-width map rejected: 'UNRESOLVED'
duplicate label rejected: 'UNRESOLVED'
absent target rejected: 'UNRESOLVED'
native encoder rejects unknown class: True
PASS 12 fixed known-answer checks
```

No service interaction, production system, case evidence or external input is involved. This is a known-answer teaching fixture, not a production validator or measured performance benchmark. Remove the disposable directory when finished; there is no operational change to roll back.


## 4. Apply the comparison to a versioned review receipt

Before comparing two release results, record each source artifact, exact producer version and row/column schema, the documented class-axis mapping, any preprocessing or inverse transformation, policy revision, and the protected references to original exports. Keep the mapping derived from each release alongside its receipts; do not replace older mappings with a convenient current one. If an old fitted class map was never preserved, note this as a limitation rather than reverse-engineering potentially ambiguous assumptions from the encoded rows.

Use independent known-answer class cases with expected semantic labels and source identity before approving a transformed review table. Retain disagreements and rejected mappings as evidence rather than deleting them to improve the summary. Distinguish a wrongly bound score from a poorly calibrated score, an inaccurate prediction, an unreviewed label definition, or an incomplete evidence population. Those failures have different remedies and different proof requirements.

For the illustrated worksheet a defensible finding is that the retained index 2 denotes urgent in one fitted instance and review in another, and that interpreting the same three-number row using two different orders changes the urgent score. No conclusion about an actual classifier, prediction quality, real alert or affected person follows. The old map and output producer must be bound before the score is used in any defensive decision.

**Source scope:** versioned scikit-learn 1.8.0 LabelEncoder and LogisticRegression API documentation reviewed January 1, 2027 ET; actual local execution is limited to two fitted target encoders and invented probability-like values, not model inference or estimator calibration.
