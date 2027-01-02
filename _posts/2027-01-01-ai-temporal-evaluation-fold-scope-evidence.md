---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0262
content_type: Research & Evidence Methods
format: Reproducible lab
platforms:
- Cross-platform
filesystems: []
level: Intermediate
slug: ai-temporal-evaluation-fold-scope-evidence
title: 'AI-assisted security evaluation: audit temporal fold indexes, elapsed coverage
  and training-label availability'
seo_title: 'Defensive AI TimeSeriesSplit Evidence: Fold Gaps and Label Availability'
description: Reproduce ordered split membership in scikit-learn 1.8.0, compare equally
  and irregularly spaced observation windows, and detect a training label arriving
  after a forecast cutoff.
topics:
- Security analytics
- AI evaluation
- Time synchronization
- Evidence quality
tools:
- scikit-learn
- Python
- NumPy
artifact_types:
- Evaluation fold manifest
- Timestamped observation
- Label receipt
- Evaluation scope
methods:
- Temporal scope reconciliation
- Known-answer validation
- Data availability audit
use_cases:
- Defensive alert evaluation
- Forecasting review
- Examiner training
version_scope: scikit-learn 1.8.0 TimeSeriesSplit versioned documentation; native
  scikit-learn 1.8.0, NumPy 2.3.5, CPython 3.12.16.
execution_status: Eleven native splitter or closed timestamp/availability known-answer
  checks repeated twice with byte-identical output. No real telemetry, fitted estimator,
  performance measure or operational forecast tested.
prerequisites:
- Timestamp semantics
- Training and evaluation separation
- Approved isolated Python environment
related:
- ai-holdout-test-evidence-integrity
- ai-network-flow-baseline-coverage-comparison
- ai-timeline-partial-order-clock-intervals
- normalize-timestamps-without-inventing-a-timeline
ai_pillar: Security with AI
series_id: D05
permalink: /writing/ai-temporal-evaluation-fold-scope-evidence/
content_sha256: 67297cb957f34e350b21381d4862c6d2c7ee865ae3a3e97b2f7c9df7afb44372
---

A team proposes an AI-assisted review model for periodic defensive alert volumes. Its evaluation report uses a time-series splitting function with a gap of two. The recipient interprets that gap as two minutes, and assumes that no later investigation outcome can influence an earlier evaluation. Neither interpretation follows solely from a split-index receipt.

This reference implements the native scikit-learn 1.8.0 TimeSeriesSplit algorithm on a twelve-row synthetic index. It compares expanding and bounded training membership, tests how irregular timestamps change elapsed spacing and evaluates a separate known-answer label-arrival condition. The exercise has no fitted predictive model or live security telemetry.

## 1. Specify the forecast object and the available time

The [TimeSeriesSplit API][split] is a time-ordered train/test index generator. Its documentation explains that equally spaced samples are required for comparable-duration test folds, that training sets usually accumulate prior observations, and that configurable maximum training size, test size and gap govern sample membership. The gap argument represents samples omitted between the training and test portions. These are indexed positions in the supplied sequence, not inherently wall-clock units.

In security analytics, event time and available time may differ significantly. A review label can be entered minutes or days after the alert it describes. A summarized feature may incorporate later records unless its cutoff is enforced. An ordered split therefore cannot establish whether all information used for training or test-time prediction was actually available by the intended decision cutoff. Align the forecast question with distinct receipts:

| Time or scope | What to preserve |
| --- | --- |
| Source-event time | Event timestamp and clock-domain context |
| Feature availability | Source ingestion, transformation window and released feature receipt |
| Review outcome availability | Label assignment, effective policy and receipt time |
| Training cutoff | Permitted latest information used during fit and tuning |
| Evaluation window | Explicit test index membership, time boundaries and missing observation coverage |

Whether late data are permitted depends on the agreed retrospective or prospective review. If evaluating a simulated prospective decision, unavailable outcomes must not be treated as known at that decision point. Retrospective evaluation may deliberately use outcomes learned later as reference judgments, but should distinguish those from the information supplied as inputs.

## 2. Construct the fixed index cases

The synthetic fixture uses indices 0 through 11, three splits, two test rows per split and a two-row gap. With no maximum training size the successive train slices become larger. With a maximum of three rows they are bounded. The feature matrix itself is uniformly zero, because only splitter membership is being tested.

Instead of treating the row index as a time, the second portion of the exercise assigns two time sequences. One increases by ten arbitrary time units per index. The other is monotonically increasing but has irregular spacing:

```text
uniform:   0,10,20,30,40,50,60,70,80,90,100,110
irregular: 0,10,20,30,40,50,60,61,62,100,101,300
```

These values are generated classroom timestamps, not alerts from a real system. Compute time spans from the first to the last included test sample; these are observation-point spans, not full-duration interval coverage. In a real application a two-row test on uneven sampling may correspond to a long missing-data interval or a burst of observations in a short time. The expected support needs to be declared before comparing scores across folds.

The gap itself omits two rows for every split. The chosen irregular timeline makes the separation in time between the final train sample and first test sample vary. The separate label-arrival test gives index 3 a label arrival time of 65 rather than its event time of 30. For this simplified exercise the rule is strict availability before the earliest test sample's time. The first test begins at 60, so the training membership includes one label that is too late under the specified rule. This extra check is independent of the splitter.

## 3. Run and examine the native fold receipts

The [lab source](/assets/labs/ai-temporal-evaluation-fold-scope/lab.py), [README](/assets/labs/ai-temporal-evaluation-fold-scope/README.md), [actual observations](/assets/labs/ai-temporal-evaluation-fold-scope/observations.txt) and [SHA-256 manifest](/assets/labs/ai-temporal-evaluation-fold-scope/SHA256SUMS) are a self-contained bundle. Use an approved local Python environment with scikit-learn 1.8.0 and NumPy 2.3.5. The script accepts no records, file paths or live service connections and runs no model.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Two fresh local executions produced matching output. Selected observed lines:

```text
expanding_1: ([0, 1, 2, 3], [6, 7])
expanding_2: ([0, 1, 2, 3, 4, 5], [8, 9])
expanding_3: ([0, 1, 2, 3, 4, 5, 6, 7], [10, 11])
bounded_2: ([3, 4, 5], [8, 9])
uniform_test_spans: [10, 10, 10]
irregular_test_spans: [1, 38, 199]
gap_rows: [2, 2, 2]
irregular_train_test_separation: [30, 12, 40]
late_training_label_ids: [[3], [], []]
11 known-answer checks passed.
```

In this experiment equal row counts do not create equal elapsed spans under the irregular timeline. A constant gap omits the same number of rows but creates different elapsed separation. The index-membership check by itself does not flag the late label. The independently applied simple cutoff predicate reports index 3 as too late in the first training fold. This is evidence about the fixture and implementation selected, not a general policy for handling delayed training outcomes.

The bounded second fold has training indices 3, 4 and 5. It omits earlier observations that the expanding second fold retains. Maximum training size therefore changes training scope even if test memberships and gap remain fixed. A metric report should include the actual training and test indexes for each fold and clarify why that training horizon matches its intended operation.

## 4. Reconcile real defensive evaluation receipts

For an authorized analysis of existing evaluation records, obtain the exact row ordering specification, stable record identifiers, timestamps, preprocessing and fit receipts, split configuration and actual membership. Confirm source ordering and timezone handling; a sorted export may order by ingestion time rather than event time. Equal timestamps may also require a declared tie and boundary rule. The [timestamp normalization guide](/writing/normalize-timestamps-without-inventing-a-timeline/) addresses uncertainty in cross-source temporal interpretation.

Identify repeated underlying cases, related events and feature windows that overlap across splits. A gap in row membership does not itself exclude overlapping upstream sources or guarantee separation by case. Preserve unavailable and late data as named statuses. If an input uses a feature computed after the simulated decision point, separately evaluate the actual knowledge-time scope rather than relying on a reported gap. Do not discard an observed discrepancy by moving records to a later fold and silently reusing an earlier score.

Where test durations or label populations differ, report each fold's coverage and support alongside calculated results. A row-count denominator can still be meaningful for a per-row metric, but it is not evidence of equal exposure periods. If labels are missing or revised, identify the judgment date and population of the evaluated results.

## 5. Bound the conclusion

A review can establish the selected fold membership and a stated information-cutoff check under frozen synthetic records. It cannot infer detection sensitivity, forecast accuracy, incident prevalence or operational effectiveness from the splitter. The [holdout integrity reference](/writing/ai-holdout-test-evidence-integrity/) addresses the broader review of information crossing training and evaluation boundaries. This smaller exercise tests one native splitter and an independent availability predicate so readers can see the exact difference.

Retain the temporal population, declared unit of a gap, actual per-fold indexes, observation time spans, availability cutoff and any late records with the score receipt when there is one. No score, trained estimator, real alert or production forecast was produced here, and the isolated exercise needs no rollback.

**Source scope:** scikit-learn 1.8.0 versioned API checked January 1, 2027 ET; native scikit-learn 1.8.0, NumPy 2.3.5, CPython 3.12.16. Only the fixed index and arithmetic cases were executed.

[split]: https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
