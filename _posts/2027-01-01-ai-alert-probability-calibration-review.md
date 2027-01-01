---
title: 'AI-assisted alert review: probability calibration does not transfer with a
  threshold'
seo_title: Defensive Alert Probability Calibration, Brier Score and Threshold Evidence
description: Compare declared probabilities with observed label frequencies and a
  fixed threshold using two closed synthetic security-alert populations and exact
  arithmetic.
slug: ai-alert-probability-calibration-review
permalink: /writing/ai-alert-probability-calibration-review/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0204
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- Incident response
- Evidence quality
tools:
- Python
- scikit-learn
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Probability score
- Ground truth label
- Calibration table
- Threshold policy
filesystems: []
methods:
- Known-answer validation
- Statistical review
- Detection validation
level: Intermediate
use_cases:
- Incident review
- Defensive security engineering
- Analyst training
version_scope: scikit-learn 1.7.2 probability calibration documentation reviewed January
  1, 2027; exact-arithmetic CPython 3.12.16 toy worksheet only.
execution_status: Eight closed synthetic probability worksheet checks passed twice
  with matching outputs. No scikit-learn model, AI service, actual security alerts,
  production threshold, performance benchmark, real-world calibration or population
  estimate tested.
prerequisites:
- Basic binary classification and probability concepts
- Authorized labeled validation data
- Python for the synthetic worksheet
related:
- ai-alert-prevalence-workload
- validate-ai-security-alert-priority-routing
- ai-abstention-coverage-evaluation
- ai-holdout-test-evidence-integrity
- ai-triage-annotation-agreement-evidence
ai_pillar: Security with AI
series_id: D03
content_sha256: 5efeefb699a4cd0ddc2a81cf9b2ca86c8d50af49cebf929d01c4a0a48fa0be08
---

A defensive alert system assigns a score of 0.80 to certain records. An operations team reads that score as an 80 percent chance that the alerts require escalation. Later, the classifier's routing threshold remains unchanged, and the number of items sent for review appears unchanged. Does either observation establish that the score still has the same probability meaning? No.

Probability calibration addresses a narrower question than workload, ranking or overall detection quality. It concerns the relationship between reported probability estimates and observed outcome frequencies in an identified population. Reliability on one evaluated population is not a guarantee of reliability on others. A probability is not itself a forensic finding, and an arbitrary confidence score or the confidence expressed in a language model's prose is not automatically a probability estimate.

This guide presents exact arithmetic over fabricated labels and scores to make that distinction concrete. There is no model inference, security event processing or production decision policy.

## 1. Define the event before interpreting its probability

The [scikit-learn 1.7.2 probability calibration guide][cal] explains reliability in terms of the observed fraction of positives among similar predicted probabilities. Its calibration curves group predictions and compare the average predicted probability within a group against the observed positive-label frequency. These are estimates based on a labeled sample and its definition of a positive event, not proof that any individual record has a particular factual status.

For a defensive alert workflow, first document exactly what a positive label means. It could be independent confirmation of a specified condition, an analyst's escalation decision under a known policy, or another operational outcome. Those events differ. Training to predict one does not establish the probability of another. 

Identify the evaluation unit, label provenance, adjudication policy, handling of ambiguous/unreviewed outcomes and representation of repeat alerts. A changed queue policy may affect labels; selective review can leave low-scored items systematically unlabeled. Record whether the evaluation is truly independent of training and probability-calibration fitting. The [holdout review guide](/writing/ai-holdout-test-evidence-integrity/) addresses evidence for that separation.

| Review quantity | What it concerns |
| --- | --- |
| Score semantics | What the reported number is intended to represent |
| Reliability | Predicted probability versus observed outcome rate in comparable records |
| Discrimination | Ability to distinguish positive and negative outcomes |
| Threshold performance | Outcomes and errors for a specified decision cutoff |
| Workload | Number of items selected for a given workflow |
| Evidence completeness | Population identity, labels, missing observations and review coverage |

These quantities should not be substituted for one another. The same number of alerts routed under a threshold may have a different error profile; a probability estimate may support a task differently even when ranking is unchanged.

## 2. Construct a small transparent calculation

Download [lab.py](/assets/labs/ai-alert-probability-calibration-review/lab.py), [recorded observations](/assets/labs/ai-alert-probability-calibration-review/observations.txt), [README](/assets/labs/ai-alert-probability-calibration-review/README.md) and [SHA256SUMS](/assets/labs/ai-alert-probability-calibration-review/SHA256SUMS). In an offline scratch directory with Python 3.12:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Both fabricated populations contain ten binary labels: five records assigned a probability of 1/5 (0.2) and five assigned 4/5 (0.8). Population A has one positive in the low-score group and four in the high-score group. Population B has two positives in each group. These are hand-designed classroom inputs, not results produced by a classifier or measured from any particular threat environment.

The program groups exact equal probability values, rather than implementing a general calibration curve with a variable binning policy. It computes each group's observed positive fraction, the mean squared difference between each probability and its binary label (the binary Brier loss in this exercise), and an inclusive threshold decision at 1/2. It uses Python fractions to keep arithmetic exact.

Recorded output from Python 3.12.16:

```text
threshold 1/2 positive when p >= threshold
A score 1/5 n 5 positives 1 observed 1/5
A score 4/5 n 5 positives 4 observed 4/5
A Brier 4/25
A TP FP FN TN (4, 1, 1, 4)
B score 1/5 n 5 positives 2 observed 2/5
B score 4/5 n 5 positives 2 observed 2/5
B Brier 17/50
B TP FP FN TN (2, 3, 2, 3)
PASS 8 synthetic probability worksheet checks
```

At the same threshold, five records route for review from both populations. The number of actual positives among the routed records drops from four to two in the fabricated data. Observed positive frequency in B's high-score group is 0.4, although its declared probability is still 0.8. Population B has different overall positive prevalence as well; the construction does not isolate or establish the cause of this difference.

The calculation is exact for these records. It is not a reliable estimate of an underlying production calibration curve: each score group contains only five records. Population A's perfect agreement between two point estimates and observed fractions does not establish ideal underlying probability calibration. The measured Brier losses here are properties of the fabricated score-label pairs, not model benchmark results.

## 3. Review probability evidence for the proposed population

First distinguish actual probability outputs from ordinal risk scores, logits, ranks, heuristic indicators, and verbal confidence. If a separate calibration stage converts a score to a probability, record its fitted parameters, training and validation partition, version identity and dependency on the upstream model.

Use a suitably scoped independently labeled test set that reflects the proposed deployment population or a separately defined control population. Document score grouping, support counts, uncertainty and limitations, including how missing labels, duplicate items and selective review are addressed. Preserve out-of-scope records separately rather than silently dropping inconvenient outcomes. Where small groups are reported, qualify the uncertainty instead of portraying a few labels as stable observed probabilities.

Review relevant error measures and detection characteristics alongside reliability, rather than using only one score. The scikit-learn guide notes that proper probability scoring rules such as Brier loss assess several aspects at once. A lower Brier loss need not imply uniformly better calibration. Threshold changes also depend on authorized decision objectives and error costs, not just probability reliability.

Do not select a threshold based on the same held-out observations used to assert unbiased final performance without acknowledging that dependence. Preserve the threshold policy, selection procedure, chosen objective, and independent validation. Recalibration or threshold experiments belong to an isolated approved environment; no live defense routing change or expanded collection is authorized by this guide.

## 4. Document threshold transfer as an unverified assumption until checked

If the source of the alert population, labeling policy, model, upstream transform, or calibration artifact changes, treat prior evidence as scope-limited until the relationship to the proposed population is established. Review the actual evaluation procedure and avoid interpreting coincidentally stable queue counts as approval.

An illustrative report might say: "The threshold produced the same review count in both evaluated classroom populations, but observed positive frequency in the high-score group differed. Reliability and downstream error behavior cannot be transferred without evaluation against a suitable independently labeled population."

This is not advice to use a particular probability or threshold for operational response. It is a method for evaluating the evidence behind a proposed decision. See the [alert prevalence and workload guide](/writing/ai-alert-prevalence-workload/) for a separate analysis of changing prevalence and the [abstention guide](/writing/ai-abstention-coverage-evaluation/) for coverage limitations when decisions may be withheld. Keep human authorization and evidence review independent of probability scores.

## References

- [scikit-learn 1.7.2 documentation: Probability calibration][cal], sections 1.16 and 1.16.1, reviewed January 1, 2027.

[cal]: https://scikit-learn.org/1.7/modules/calibration.html
