---
title: 'AI-assisted security telemetry: check whether a fitted missing-value indicator
  covers later features'
seo_title: scikit-learn MissingIndicator Fit and Transform Coverage for Security Telemetry
description: Reproduce how scikit-learn 1.8 MissingIndicator handles a feature first
  missing after fit, and reconcile mask coverage with a defensive pipeline's evidence
  contract.
slug: ai-missing-indicator-fit-transform-coverage-evidence
permalink: /writing/ai-missing-indicator-fit-transform-coverage-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Reproducible lab
topics:
- AI-assisted security
- Logging and monitoring
- Evidence quality
- AI evaluation
tools:
- scikit-learn
- NumPy
- Python
platforms:
- Cross-platform
artifact_types:
- Feature matrix
- Missing-value mask
- Fitted transformer receipt
- Collection coverage record
filesystems: []
methods:
- Known-answer validation
- Schema reconciliation
- Scope assessment
level: Intermediate
use_cases:
- Defensive security engineering
- Evaluation assurance
- Analyst training
version_scope: scikit-learn 1.8.0 MissingIndicator API documentation; locally executed
  scikit-learn 1.8.0, NumPy 2.3.5, CPython 3.12.16; reviewed January 1, 2027.
execution_status: Ten native MissingIndicator known-answer checks passed twice with
  identical output on synthetic numeric arrays. No classifier, actual security telemetry,
  producer, model performance or production configuration tested.
prerequisites:
- Basic feature matrices and missing-value semantics
- Fitted transformation versus subsequent transform input
- Approved offline Python environment with scikit-learn and NumPy
related:
- ai-feature-transform-training-serving-lineage
- ai-model-drift-integrity-review-evidence
- ai-network-flow-baseline-coverage-comparison
- ai-alert-probability-calibration-review
- ai-abstention-coverage-evaluation
ai_pillar: Security with AI
series_id: D20
doc_id: WW-F-A-0228
content_sha256: e038d592dca4dcb9790916a9961246fbc51bf3f365706cb74691ea152bfd040f
---

A defensive analytics team tracks whether its numerical event features are missing. A validation matrix has gaps in one field but none in another. Later an upstream collector stops populating the previously complete field. A fitted indicator still emits the same number of columns as before. Is that indicator necessarily reporting the newly absent data?

A missing-value indicator's output schema may depend on which features were missing during fitting. This can be a useful part of a learned pipeline but an unsuitable sole source for a general data-coverage report. This article demonstrates the difference with an actual small scikit-learn transformer exercise. It neither fits a classifier nor proposes an operational model change.

## 1. Define the evidence question

The [scikit-learn 1.8 MissingIndicator reference][api] documents an estimator that produces a boolean mask for missing numeric or other supported values, depending on configured input and missing-value semantics. Its `features` option can select only features that had missing values during fit or output masks for all input features. For the missing-only mode, `error_on_new` controls whether previously complete features becoming missing at transform time raise an error. The fitted `features_` attribute identifies the input feature positions that the transformer will represent.

A mask cell must therefore be interpreted alongside the feature index selection and established input schema. A one-column output might represent the first of three features rather than a summary of the entire input row.

| Boundary | Evidence needed |
| --- | --- |
| Producer | Meaning of missing, absent, not applicable, censored or actual zero in the source format |
| Normalizer | Source schema, ordered feature positions, mapping of placeholders, units and exceptions |
| Fit | Transformer implementation/revision, parameters, fitting population, selected feature indices |
| Transform | Effective loaded transformer identity, ordered input schema, rows eligible for processing, outcomes/errors |
| Monitoring | Expected collection universe, independent received/missing counts, applicable feature definitions and reporting window |
| Consumer | Exact output columns and how downstream code interprets them |

The [imputation guide][impute] discusses the handling of missing inputs separately. An imputer may replace missing values with a numerical estimate or constant; that transformed value does not mean that the original measurement was present. An indicator may be paired with transformed features, but its mask should not be taken as a substitute for the original collection record.

## 2. Establish a controlled synthetic schema

The classroom fixture has three arbitrary numeric features in positional order, numbered 0, 1 and 2. The fit-time input has two rows. Feature 0 is missing once, while features 1 and 2 are complete. A later two-row input introduces missingness into feature 1, which was complete during fit.

| Matrix | Row | Feature 0 | Feature 1 | Feature 2 |
| --- | --- | ---: | ---: | ---: |
| Fit | 1 | NaN | 10 | 20 |
| Fit | 2 | 1 | 11 | 21 |
| Later | 1 | 5 | NaN | 22 |
| Later | 2 | NaN | 12 | 23 |

The literal not-a-number values in this deliberately simple array represent the default missing-value sentinel for the estimator. The numbers are invented, not measurements or transformed security event fields. The exercise does not assume that every producer uses the same sentinel or treats numeric zero as missing. Its scope is fixed dense arrays with the same input dimension and declared positional ordering.

## 3. Run three indicator configurations

Download [the Python program](/assets/labs/ai-missing-indicator-fit-transform-coverage-evidence/lab.py), the [README](/assets/labs/ai-missing-indicator-fit-transform-coverage-evidence/README.md), [recorded observations](/assets/labs/ai-missing-indicator-fit-transform-coverage-evidence/observations.txt) and the [checksum manifest](/assets/labs/ai-missing-indicator-fit-transform-coverage-evidence/SHA256SUMS). The exercise was run with CPython 3.12.16, scikit-learn 1.8.0 and NumPy 2.3.5. Use an already approved offline Python environment containing those dependencies; the worksheet performs no installation, network request, external collection or model training.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

First, fit a missing-only indicator with strict new-missing-feature handling. Next, fit a missing-only indicator that does not raise an error in that situation. Finally, use an all-features indicator. Boolean outputs are rendered as zeros and ones solely for compact display, with one identifying a missing value. The program asserts feature positions, output dimensions, expected masks and per-feature sums, and checks one complete-fit case.

Recorded output:

```text
strict missing-only: new missing feature rejected
permissive features [0] mask [[0], [1]]
all features [0, 1, 2] mask [[0, 1, 0], [1, 0, 0]]
later missing counts [1, 1, 0]
versions 1.8.0 2.3.5
PASS 10 native MissingIndicator known-answer checks
```

The strict missing-only configuration rejected the later input because feature 1 obtained its first missing value after the fit population. The permissive missing-only configuration emitted two values in one column, for feature 0; the missing value in row 1 of feature 1 is not represented. The all-features configuration exposed missingness for both features, and its column totals identify one missing value per column 0 and 1.

These are observed native transformer results on the given arrays, not an assessment of downstream detection behavior. The permissive mode can be suitable for a particular fitted pipeline that intentionally maintains its feature schema. The absence of a column from its output is not evidence of the absence of missing input values. Changing a fitted pipeline from one mode to another may change downstream dimensions or learned feature meaning, so the wider mask is not an instruction to deploy an altered model.

## 4. Separate feature-shape evidence from collection completeness

For an authorized defensive pipeline review, record the fitted indicator settings, feature index selection and exact ordered feature schema. Inspect how the producer or normalizer represents missing, suppressed, unknown and not applicable fields. Verify that a report's expected feature universe matches the observed dataset and the intended collection coverage. If the report uses a fitted mask, explicitly identify the represented subset instead of assuming every expected field is included.

A separate read-only coverage report based on an authorized and independently understood collection boundary may be warranted. It can enumerate expected and observed fields without changing a classifier's feature contract. But even a complete all-features missing mask examines only rows received. If an entire event source failed and produced no row, the mask contains no corresponding observation. A collection-level denominator or completeness receipt is still necessary.

The [training-serving transformation guide](/writing/ai-feature-transform-training-serving-lineage/) explains artifact and feature version reconciliation. The current exercise addresses only the coverage meaning of one native missingness transformer. A changed mask or raised error could indicate a source schema change, late field availability, configured feature handling or another explanation; it does not establish malicious interference.

Keep actual security telemetry away from educational tooling. Where a real review is approved, minimize captured data and preserve any original observations separately from derived representations. Do not change production feature lists, disable errors, add telemetry or upload data to external model services merely to reproduce this exercise.

## 5. State the supported finding

An illustrative finding might be: "The fitted missing-only indicator represents input feature position 0. Its permissive transform on the closed later input reports that position but does not encode the new missing value at position 1. Completeness of all input fields cannot be inferred from this output."

When reporting actual defensive measurements, identify the mask representation and independently supported expected population. If a later measurement differs, document collection, fit and transform provenance before attributing the change to the model. An indicator is evidence of the missingness it is configured to represent, within the input it actually received.

## References

- [scikit-learn 1.8.0 MissingIndicator API][api], options and fitted feature indices, reviewed January 1, 2027.
- [scikit-learn 1.8.0 User Guide: Imputation of missing values][impute], reviewed January 1, 2027.

[api]: https://scikit-learn.org/1.8/modules/generated/sklearn.impute.MissingIndicator.html
[impute]: https://scikit-learn.org/1.8/modules/impute.html
