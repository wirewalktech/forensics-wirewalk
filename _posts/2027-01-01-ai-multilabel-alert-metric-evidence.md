---
title: 'AI-assisted security triage: distinguish complete label-set accuracy from
  individual label errors'
seo_title: 'AI Multilabel Alert Evaluation: Subset Accuracy and Hamming Loss'
description: Evaluate fixed defensive triage label sets with scikit-learn 1.8.0, distinguish
  exact record-level success from label-level error, and preserve per-label exceptions.
slug: ai-multilabel-alert-metric-evidence
permalink: /writing/ai-multilabel-alert-metric-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0245
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- AI evaluation
- Evidence quality
- Detection validation
tools:
- scikit-learn
- NumPy
- Python
platforms:
- Cross-platform
artifact_types:
- Multilabel indicator matrix
- Ground truth label set
- Per-label confusion matrix
filesystems: []
methods:
- Known-answer validation
- Statistical review
- Classification evaluation
level: Intermediate
use_cases:
- Defensive triage evaluation
- Independent review
- Analyst training
version_scope: scikit-learn 1.8.0, NumPy 2.3.5, CPython 3.12.16; versioned scikit-learn
  API documentation.
execution_status: Twelve known-answer checks repeated in two identical local executions
  of the actual scikit-learn metrics on fixed fictitious predictions; no classifier,
  incident, operational workload, model inference or benchmark tested.
prerequisites:
- Binary classification outcome definitions
- Basic matrix indexing
- Authorized offline evaluation exercise
related:
- ai-abstention-coverage-evaluation
- ai-alert-prevalence-workload
- ai-triage-annotation-agreement-evidence
- ai-zero-false-positive-confidence-bound-evidence
- validate-ai-security-alert-priority-routing
ai_pillar: Security with AI
series_id: D20
content_sha256: ac47bb2102620b36f13703daa55f40e7e5447be38197481cdf0a8337a3be902a
---

A proposed AI-assisted triage system assigns several recommendations to each incoming record, such as requesting custody review, escalating to the incident coordinator, conducting document review, or requesting independent confirmation. One validation summary says the system has only two label errors. Another says it assigned the wrong combination to half the records. Both can describe exactly the same predictions.

A defensible review must preserve the unit of measurement, the label universe and the denominator. This method addresses classifications in which a single eligible specimen can belong to several classes simultaneously. It does not describe a model's ability to discover real incidents, and the label names in the exercise represent hypothetical review recommendations rather than facts about any incident.

## 1. Identify what the label asserts

The first question is not which metric reached the highest score; it is which assertion the model is allowed to make. A label such as "custody review needed" is an instruction to a qualified human reviewer, not a finding that custody has been broken. Ground truth for that label needs a written criterion, independently adjudicated training records and a distinction between final judgments and unresolved records.

Specify a frozen column vocabulary with its order and stable identifiers. Two systems might both export four columns named after different policies, or independently reorder the columns. A positional comparison then produces numerical results without semantic correspondence. Link columns to the approved codebook rather than just their positions. A value of zero means the defined criterion was assessed and absent only in a complete binary indicator matrix; an unknown, skipped or inapplicable label cannot simply be recoded as zero.

| Element | Preserve in a review packet |
| --- | --- |
| Eligible specimen | Fixed ID and source scope, inclusion and adjudication status |
| Label | Stable identifier, definition, version, possible outcomes and reviewer evidence |
| Prediction | Candidate configuration and threshold, specimen ID, resolved column mapping |
| Exception | Failed prediction, unresolved true label, abstention or out-of-scope class |
| Metric | Weighting, exact matrix dimensions, definition, count numerator and denominator |

Separate processing errors and deferred labels as described in the [abstention coverage reference](/writing/ai-abstention-coverage-evaluation/). The classroom matrix below contains no deferred or unknown values. A real incomplete matrix requires separately specified inclusion and missingness rules before applying these functions.

## 2. Distinguish whole-record success from label-level quality

The scikit-learn 1.8.0 [accuracy score documentation][accuracy] defines multilabel subset accuracy as the fraction of samples with an exactly matching set of labels, when normalization is enabled. [Hamming loss][hamming] represents the proportion of individual label positions with incorrect predictions. For the unweighted fixed rectangular indicator matrix used here, let N be the number of complete rows and L the number of evaluated labels.

- Subset accuracy = number of identical prediction/ground-truth rows divided by N.
- Hamming loss = number of differing binary cells divided by (N × L).

The first is stringent when each combination matters. The second distinguishes a record missing one recommendation from one missing every recommendation. It is less stringent about full-row success, and it weights every label position equally in this unweighted design.

An operational reviewer may care much more about missing a custody-review recommendation than issuing an extra document-review recommendation. Neither aggregate function implements such professional consequences by itself. Define semantic acceptance and cost-sensitive decision rules separately from these mathematical summaries.

The corresponding [multilabel confusion-matrix documentation][mcm] describes one 2-by-2 table per class by default, with true negatives and false positives in the first row and false negatives and true positives in the second. Maintain the column association when exporting or interpreting those tables. Rare labels require their individual support counts and appropriately qualified uncertainty; they should not be hidden by an impressive average.

## 3. Compare two frozen synthetic prediction matrices

Use the four invented recommendations in this exact order: custody review, coordinator review, document review, independent confirmation. All rows have fully assessed binary truth.

| ID | Truth | Candidate A | Candidate B |
| --- | --- | --- | --- |
| R1 | 1000 | 0000 | 0010 |
| R2 | 0100 | 0100 | 0100 |
| R3 | 1100 | 0100 | 1100 |
| R4 | 0011 | 0011 | 0011 |

Candidate A misses custody review for R1 and R3. Candidate B misses custody review in R1 but incorrectly adds document review to that same R1. Both have two incorrect label positions out of 16, yielding a Hamming loss of 0.125. A has two exactly correct complete sets out of four, while B has three.

This result cannot determine which candidate is appropriate. Candidate B introduces an unnecessary document review in one record; A misses both true custody recommendations. A reviewer must compare the per-label error types with the independently approved decision policy and actual domain objectives. Neither prediction matrix was produced by a real model.

The all-zero control tests how a metric depends on the sparse indicator universe. Although it makes no positive recommendations, ten of 16 label positions agree with truth in this fabricated matrix. None of its complete label sets agrees, because all four truth rows contain at least one recommendation. Adding many extra inactive columns would further change this particular Hamming-loss denominator without creating any new positive detection evidence.

## 4. Reproduce the exact arithmetic using the native API

Download the closed [lab source](/assets/labs/ai-multilabel-alert-metric-evidence/lab.py), [README](/assets/labs/ai-multilabel-alert-metric-evidence/README.md), [recorded observations](/assets/labs/ai-multilabel-alert-metric-evidence/observations.txt) and [SHA-256 manifest](/assets/labs/ai-multilabel-alert-metric-evidence/SHA256SUMS) into a disposable directory. Inspect the fixed script before running. It uses NumPy 2.3.5, scikit-learn 1.8.0 and CPython 3.12.16, has no network or external data inputs, and trains nothing. Run only in an authorized isolated environment with these dependencies already available from an approved source.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

This observed output is from the two matching local runs:

```text
A: exact_sets=2/4 label_errors=2/16
B: exact_sets=3/4 label_errors=2/16
all-zero: exact_sets=0/4 label_errors=6/16
exact: exact_sets=4/4 label_errors=0/16
A custody label TN FP FN TP: [2, 0, 2, 0]
B custody label TN FP FN TP: [2, 0, 1, 1]
B review label TN FP FN TP: [2, 1, 0, 1]
12 known-answer checks passed.
```

The script tests equality against independently calculated fixed expectations, including the exact-match control and the per-class matrices. It does not test a probability threshold, train a classifier, evaluate performance or construct a statistical sample. There is no configuration change to undo; discard only this disposable fixture directory when finished.

## 5. State the result within its proper scope

For actual approved evaluation, reconcile every specimen and label identifier before scoring. Review unknown assessments, class definitions and multi-label applicability. Preserve the complete evaluation matrices under authorized evidence controls; a public report should not expose sensitive incident labels or specimen contents. Recompute denominators with an independent method, retain individual label omissions and unsupported assertions, and verify a suitable real sampling plan if drawing statistical conclusions.

If the complete-set decisions control escalation, subset accuracy is a useful report component. If the objective concerns individual recommendations, Hamming loss and per-class confusion matrices provide different evidence. An alerting workflow may need both, together with [sample uncertainty](/writing/ai-zero-false-positive-confidence-bound-evidence/), adjudication agreement and the review workload. A single mathematical score cannot establish that decisions are safe, appropriate or authorized.

**Source scope:** the official scikit-learn 1.8.0 API pages were reviewed January 1, 2027 ET. This is an observed metrics experiment on fixed artificial predictions, not an empirical evaluation of an AI model.

[accuracy]: https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.accuracy_score.html
[hamming]: https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.hamming_loss.html
[mcm]: https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.multilabel_confusion_matrix.html
