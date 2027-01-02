---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0263
content_type: Research & Evidence Methods
format: Reproducible lab
platforms:
- Cross-platform
filesystems: []
level: Intermediate
slug: ai-triage-confusion-matrix-scope-evidence
title: 'AI-assisted review confusion matrices: preserve row and column labels, denominators
  and excluded decisions'
seo_title: 'AI Security Triage Confusion Matrix: Class Scope, Normalization and Weights'
description: Reproduce explicit label order, selected labels, row/column normalization,
  absent support and weighting in scikit-learn 1.8.0 using fixed one-label defensive
  triage decisions.
topics:
- Security analytics
- AI evaluation
- Evidence quality
- Incident response
tools:
- scikit-learn
- NumPy
- Python
artifact_types:
- Confusion matrix
- Label dictionary
- Evaluation specimen
- Decision weight receipt
methods:
- Metric denominator reconciliation
- Known-answer validation
- Scope assessment
use_cases:
- Defensive triage validation
- Evaluation assurance
- Report quality review
version_scope: scikit-learn 1.8.0 confusion_matrix versioned documentation and native
  scikit-learn 1.8.0, NumPy 2.3.5, CPython 3.12.16.
execution_status: Thirteen native known-answer checks repeated in two local processes
  with byte-identical output using hand-authored mutually exclusive labels. No trained
  model, analyst system, production alert or metric benchmark tested.
prerequisites:
- Basic count matrices
- Mutually exclusive label definitions
- Approved isolated Python environment
related:
- ai-multilabel-alert-metric-evidence
- ai-triage-annotation-agreement-evidence
- ai-abstention-coverage-evaluation
- ai-alert-prevalence-workload
ai_pillar: Security with AI
series_id: D20
permalink: /writing/ai-triage-confusion-matrix-scope-evidence/
content_sha256: ec5a20b994564aeb630cfeabff5bf0bedbfdf5cd35d6f24259cf27306a0830e3
---

A defensive security team compares two AI-assisted triage evaluations. Both show confusion matrices, but one image labels the rows in a different order, excludes escalation decisions and presents normalized numbers rather than counts. The images cannot support a like-for-like comparison without recovering the underlying evaluation populations, axes and denominators.

This guide tests scikit-learn 1.8.0 confusion matrices using a fixed set of ten fictional single-label triage decisions. It is distinct from multilabel assessment: each reference and proposed decision in these fixtures has exactly one mutually exclusive category. The exercise measures no model's real performance.

## 1. Preserve axis convention and class scope

The [versioned confusion_matrix reference][cm] documents a count matrix whose true-label categories index rows and whose predicted-label categories index columns. Its label argument can reorder or select classes. When omitted, the library determines a sorted axis from labels present in the reference or prediction arrays. Other plotting or evaluation systems may use different conventions, so do not read a matrix without confirming its producer and displayed axis mapping.

A machine-generated proposed disposition should be compared with a separately controlled reference judgment and its definition, not treated as a finding or authorization. Define what the labels mean under the review procedure, which records were eligible, how missing judgments were treated and whether the sample set is representative of the intended use. Labels in this fixture are fictional processing outcomes, not severity grades or assertions about people.

In the classroom, the reference and prediction each choose one of three labels: close, review, escalate. The full explicit matrix is:

| Reference / proposed | close | review | escalate | Row support |
| --- | ---: | ---: | ---: | ---: |
| close | 2 | 1 | 1 | 4 |
| review | 1 | 2 | 0 | 3 |
| escalate | 0 | 1 | 2 | 3 |
| Column support | 3 | 4 | 3 | 10 |

The aggregate diagonal has six matching labels. If escalation is removed from the specified label set, entries involving that label in either reference or prediction no longer appear in the selected matrix. The restricted table shown by the tested API has only six retained observations, four matching. A naive comparison of 4/6 and 6/10 suggests an improvement, but the evaluated population changed. The denominator difference is part of the finding. A selected-label matrix can be useful when its purpose and excluded records are disclosed; it must not be presented as the original complete population.

## 2. Separate raw counts, conditional rates and weights

A normalized matrix alters what each number means. The API supports normalization over reference rows, predicted columns or the full population.

For example, the close-reference row contains four observations. Of those, two were proposed as close, so row normalization returns 2/4 = 0.5. However, there are three proposed-close observations across the population. Column normalization for the same cell uses 2/3, approximately 0.667. Both ratios come from the same count but answer different questions. Neither is a complete evaluation of a security workflow, and an unlabeled heat map of ratios hides the denominators.

Retain counts even if normalized values are displayed, and include per-class support. A missing reference class may have no eligible observations, even when the class is specified explicitly in the axis. For that case, any class-conditional rate lacks empirical support. A numeric zero emitted by a library for that row should not be read as either measured failure or established absence of disagreement: there were no reference observations to test.

Weighting introduces another scope. A workflow may predefine weights to reflect sampling, review costs or other evaluation choices. Weighted cell totals are not raw numbers of incidents; report the weight policy, total weight, raw support and unweighted counts. Do not use weights to silently alter the interpretation of a previously reported raw count. Whether weighting is appropriate requires a separate review of the evaluation design.

## 3. Run the fixed native comparison

Download the [lab source](/assets/labs/ai-triage-confusion-matrix-scope/lab.py), [README](/assets/labs/ai-triage-confusion-matrix-scope/README.md), [actual observations](/assets/labs/ai-triage-confusion-matrix-scope/observations.txt) and [SHA-256 manifest](/assets/labs/ai-triage-confusion-matrix-scope/SHA256SUMS). Use an approved isolated local Python environment with scikit-learn 1.8.0 and NumPy 2.3.5. The code compiles no prediction from source evidence; the ten reference and proposed labels are fixed directly in the script. No external input, service or model is accessed.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Selected observed output, identical in two fresh local runs, follows:

```text
explicit_order: [[2, 1, 1], [1, 2, 0], [0, 1, 2]]
full_scope: 10
truth_denominator: [4, 3, 3]
predicted_denominator: [3, 4, 3]
default_sorted_order: [[2, 1, 1], [0, 2, 1], [1, 0, 2]]
selected_matrix: [[2, 1], [1, 2]]
selected_denominator: 6
absent_class_zero_row: [0.0, 0.0, 0.0, 0.0]
absent_class_raw_support: 0
weighted_total: 14
weighted_escalate_diagonal: 6
13 known-answer checks passed.
```

The default sorted axis orders labels close, escalate, review in this specific case, so visual positions differ from the explicit close, review, escalate axis even though the data are unchanged. The transcript also includes the row- and column-normalized matrices rounded to six places. Explicitly adding a fourth defer category yields zero raw reference observations for that class, which explains the zero row emitted by the native row-normalization operation. There is no supported class-specific performance conclusion for defer.

In the weighted case the final record is assigned weight five instead of one, and all others have weight one. The total is 14 weight units, while the raw population stays at ten. The weighted escalation diagonal is six weight units, not six observed escalation decisions. The fixed results demonstrate numerical interpretation and scope changes only.

## 4. Review an authorized comparison

Reconstruct the reference judgment policy and estimated-label mapping for both evaluations. Keep stable specimen identifiers so that each reference/prediction pair corresponds to the same underlying item, and retain records not assessed, excluded from the matrix or still awaiting judgment. A system with a defer option needs its own declared treatment of deferred decisions; the [abstention coverage reference](/writing/ai-abstention-coverage-evaluation/) addresses that separate scope. Do not silently map missing outcomes to close or remove hard classes without a documented population change.

Verify software version and options, complete class dictionary and ordering, preprocessing of labels, sample-weight source, raw row and column counts, any exclusion membership and normalization rule. Recompute a small independent sample where permitted. If the published chart cannot be tied to a full matrix receipt, state the limitation rather than guessing the omitted categories.

Results should distinguish the decision label from eventual case findings: review merits review, not proof of compromise. Assessing workflow quality needs reference judgment reliability, population coverage, decision costs and monitoring boundaries in addition to count arithmetic.

## 5. Report the evaluated population alongside the matrix

A qualified result says which category set, reference and proposed decisions, exact denominator, normalization and weight policy generated the stated cells. Compare results only where definitions and populations are compatible, or explicitly explain the change. This exercise is limited to a frozen single-label population with deterministic hand-authored labels. It does not test incident response effectiveness, analyst judgment, model accuracy or real alert distributions. No operational change was made.

**Source scope:** scikit-learn 1.8.0 versioned documentation checked January 1, 2027 ET. Native CPython 3.12.16/scikit-learn 1.8.0/NumPy 2.3.5 execution repeated twice. It is not a production benchmark or a recommendation to automate disposition.

[cm]: https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.confusion_matrix.html
