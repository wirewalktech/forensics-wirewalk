---
title: 'Defensive AI evaluation: measure abstentions and errors alongside conditional
  accuracy'
seo_title: 'Defensive AI Evaluation: Abstention, Coverage and Conditional Accuracy'
description: Audit defensive AI classification results with explicit abstentions and
  processing errors, coverage denominators and a 14-case exact-arithmetic synthetic
  lab.
slug: ai-abstention-coverage-evaluation
permalink: /writing/ai-abstention-coverage-evaluation/
date: '2027-01-01T13:10:03-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:10:03-05:00'
version: '1.0'
doc_id: WW-F-A-0163
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- AI evaluation
- Evidence quality
- Tool validation
tools:
- Python
- Evaluation worksheet
platforms:
- Cross-platform
artifact_types:
- Ground-truth manifest
- Classification result
- Deferral record
- Evaluation record
filesystems: []
methods:
- Known-answer comparison
- Metric reconciliation
- Scope assessment
level: Intermediate
use_cases:
- Defensive classification evaluation
- Analyst training
- Evaluation assurance
version_scope: Geifman and El-Yaniv, Selective Classification for Deep Neural Networks
  (NeurIPS 2017), and scikit-learn 1.10.0 metrics documentation checked January 1,
  2027; exact arithmetic fixture CPython 3.12.16 Linux x86_64.
execution_status: 14 closed synthetic known-answer metric checks passed in two identical
  local executions. No classifier, AI model, scikit-learn package, benchmark corpus,
  workflow latency or analyst performance was tested.
prerequisites:
- Binary classification and confusion-matrix fundamentals
- Holdout selection and ground-truth provenance
- Python 3.12 for the offline exercise
related:
- ai-holdout-test-evidence-integrity
- validate-ai-security-alert-priority-routing
- ai-assisted-forensic-triage-evidence-review
- ai-soc-alert-enrichment-case-promotion-evidence
- forensic-finding-reproduction-record
ai_pillar: Security with AI
series_id: D20
content_sha256: 1136deb3cebee905cecc8f03082b8338be424b0ffd1446f09cf7579418508b96
---

A classifier used for defensive alert review can decline to label difficult records and transfer them to an analyst. Its apparent precision on answered cases may improve, but the remaining manual workload can grow. A separate processing failure might leave some alerts without a disposition at all. A score that excludes both deferrals and errors without reporting their denominators cannot establish the system's effective coverage.

This guide offers a reproducible arithmetic method for examining a defensive AI system's reported outcomes. It does not evaluate an actual model or recommend a deployment threshold. The accompanying closed fixture uses invented binary labels; it executes no detection rule, model or external service.

## 1. Declare the evaluated decision boundary

Begin with an authorized, frozen evaluation population. Define its eligibility, source, unit of analysis, adjudicated labels and candidate revision. The independent holdout procedure in [AI evaluation holdout integrity](/writing/ai-holdout-test-evidence-integrity/) answers how to protect that population from contamination. The current method addresses a different question: what the decision process did with every eligible item.

For simplicity, assume a binary task with ground truth positive or negative. The demonstration treats each item as having one outcome:

- Positive decision: the classification system supplies a positive label.
- Negative decision: it supplies a negative label.
- Deferral: it explicitly declines to decide and requests another review path.
- Processing error: it cannot provide an eligible decision because execution or result validation failed.

An intentional abstention and an implementation failure both reduce completed automated coverage, but they have different operational implications. Do not silently transform one into the other or count either as a correct negative. If uncertain ground truth is a separate class in a real evaluation, account for that eligibility and adjudication outcome separately. The fixture uses fully stipulated known truth, not the judgment of an actual investigator.

## 2. Preserve the complete outcome matrix

Standard binary precision and recall rely on the counts of true positives, false positives and false negatives. The [scikit-learn metrics documentation][metrics] defines those ratios for scored predictions. The following method extends the *reporting worksheet*, not the scikit-learn interface, by maintaining separate nondecision states. Passing a filtered subset to a conventional metric calculation is not sufficient unless the selection is reported.

For a synthetic twelve-item review, construct this matrix:

| Stipulated truth | Positive | Negative | Deferral | Error | All eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Positive | 3 | 1 | 1 | 1 | 6 |
| Negative | 1 | 3 | 1 | 1 | 6 |
| Total | 4 | 4 | 2 | 2 | 12 |

Eight items received labels. Six of those labels are correct. Two deferred and two encountered errors. The distinction matters: a human workflow might appropriately handle the deferrals, but there is no supplied evidence that any item actually reached a human or received a correct final decision.

A report should preserve raw outcome evidence from the candidate, the adjudication evidence, labels and decision threshold applicable to the frozen test, and any schema rejection, timeout or other error classification. If candidate outcomes are missing, account for that explicitly under a predefined failure rule rather than omitting records. The exercise assumes every row is already reconciled; real message matching and label adjudication are additional tasks.

## 3. Report complementary denominators

Define completed automated coverage as the count of labeled items divided by all eligible items. Conditional accuracy is the proportion of correct decisions among labeled items only. Conditional error is the complement of conditional accuracy when at least one item receives a label.

For the stipulated matrix:

| Measure | Computation | Fraction |
| --- | --- | ---: |
| Automated coverage | 8 completed labels / 12 eligible | 2/3 |
| Conditional accuracy | 6 correct / 8 completed labels | 3/4 |
| Conditional error | 2 wrong / 8 completed labels | 1/4 |
| Correct automatic fraction | 6 correct / 12 eligible | 1/2 |
| Positive precision among positive decisions | 3 true / 4 positive decisions | 3/4 |
| Recall among positives with an automated label | 3 true positive / 4 labeled actual positives | 3/4 |
| Automatic positive capture among all actual positives | 3 true positive / 6 eligible actual positives | 1/2 |

The last ratio is explicitly an automatic capture measure, not a replacement for the conventional recall definition. It counts actual positives that were deferred or errored in its denominator. The eventual recall of a full analyst-plus-AI workflow requires its own end-to-end disposition evidence; do not treat unresolved cases as final misses or assume reviewers handled them correctly.

When no labels are emitted, coverage can be zero while conditional accuracy is undefined. When there are no eligible rows, even coverage is undefined. These are distinct from zero accuracy or a perfect score. State denominator, status and policy rather than choosing a convenient default.

Selective prediction research, including the 2017 work of [Geifman and El-Yaniv][selective], examines the risk and coverage relationship when a classifier can reject some inputs. The author study used neural-network classification datasets and its own statistical methods. This elementary security-review fixture demonstrates only the denominator relationship; it reproduces none of those experiments or their guarantees.

## 4. Run the exact-arithmetic exercise

Download [the script](/assets/labs/ai-abstention-coverage-evaluation/lab.py), [README](/assets/labs/ai-abstention-coverage-evaluation/README.md), [observation transcript](/assets/labs/ai-abstention-coverage-evaluation/observations.txt) and [SHA-256 manifest](/assets/labs/ai-abstention-coverage-evaluation/SHA256SUMS). Inspect and hash-check the downloads before running locally. The script uses Python's standard-library fraction arithmetic, literal invented labels and manually specified known answers. It reads no external files and accepts no observations from an AI service.

The author ran the fixed test twice with CPython 3.12.16 on Linux x86_64 and compared the output byte for byte:

```console
$ python3 -I lab.py
01: all eight outcome cells reconcile to the 12-row denominator
02: coverage
03: conditional accuracy
04: conditional error
05: correct automatic fraction
06: positive precision
07: covered-positive recall
08: all-positive automatic capture
09: deferral and processing-error outcomes remain distinct
10: perfect conditional score still only half coverage
11: all deferred yields zero coverage and undefined conditional accuracy
12: zero denominator is undefined, not a perfect score
13: no true or predicted positives makes positive metrics undefined
14: unrecognized result rejected, not silently dropped
14/14 known-answer metric checks passed
```

The additional selective fixture has four correct automated decisions and four unresolved items. This yields perfect conditional accuracy but only half coverage. That outcome alone does not establish whether the selective system is preferable. It shows why a report must include both measures, explicitly.

## 5. Review the assisted workflow as a separate system

A security team may care about positive detection coverage, analyst workload, erroneous escalations and unresolved outcomes. Measure these against the intended use. For example, report coverage by relevant predefined strata where data permit, because a system could preferentially defer input of one artifact type. The distribution of errors and deferrals should accompany overall numbers.

For a real authorized evaluation, an independent reviewer should:

1. Compare identical eligibility and adjudication definitions across candidate versions.
2. Include every eligible input in the result accounting, and retain error and deferral reasons separately.
3. Record the candidate's configuration, threshold, frozen source revisions and whether the threshold was selected before testing.
4. Check the denominator and reconcile the matrix independently before accepting calculated ratios.
5. Evaluate actual referral acceptance, reviewer outcomes, queue age and time-to-disposition only when those measures are observed and authorized.

A model that labels every item is not inherently safe, and one that defers everything is not inherently effective. Conditional accuracy, coverage and the downstream handling record support different inferences. For incident work, keep all AI output subordinate to authorized evidence and independent qualified review.

## References and limitations

- [Geifman and El-Yaniv, Selective Classification for Deep Neural Networks][selective], NeurIPS 2017, risk-coverage relationship.
- [scikit-learn 1.10.0, precision_recall_fscore_support][metrics], conventional precision, recall and support documentation checked January 1, 2027.

No model, corpus, real alert stream, operational threshold or human performance was tested. The metric exercise provides no statistical confidence interval, real benchmark score, estimate of deployment risk or claimed efficacy of security tooling. It checks only the arithmetic of a fixed, fully adjudicated classroom fixture.

[selective]: https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html
[metrics]: https://scikit-learn.org/1.10/modules/generated/sklearn.metrics.precision_recall_fscore_support.html
