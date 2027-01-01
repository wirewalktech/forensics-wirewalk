---
title: 'AI security triage evaluation: preserve paired reviewer labels before interpreting
  agreement'
seo_title: 'Security Triage Annotation Agreement: Paired Labels and Cohen Kappa'
description: Use exact paired-label calculations to separate observed agreement, label
  prevalence and reviewer disagreement before relying on AI-assisted security evaluation.
slug: ai-triage-annotation-agreement-evidence
permalink: /writing/ai-triage-annotation-agreement-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0192
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- AI evaluation
- Incident response
- Evidence quality
tools:
- Python
- Evaluation worksheet
platforms:
- Cross-platform
artifact_types:
- Paired reviewer label
- Agreement table
- Adjudication record
filesystems: []
methods:
- Known-answer validation
- Metric reconciliation
- Scope assessment
- Evaluation review
level: Intermediate
use_cases:
- Defensive triage evaluation
- Annotation quality review
- Analyst training
version_scope: scikit-learn 1.8 cohen_kappa_score reference, NIST AI RMF 1.0 (2023)
  section 5.3, CPython 3.12.16 exact arithmetic worksheet.
execution_status: 25 closed exact-arithmetic and eligibility checks passed twice with
  byte-identical output. Synthetic paired labels only; no AI, external evaluation
  dataset, analyst behavior, model performance or operational accuracy measured.
prerequisites:
- Understanding of nominal labels and paired observations
- Basic fractions
- Python 3.12 for the exercise
related:
- validate-ai-security-alert-priority-routing
- ai-holdout-test-evidence-integrity
- ai-abstention-coverage-evaluation
- ai-alert-prevalence-workload
- ai-soc-alert-enrichment-case-promotion-evidence
ai_pillar: Security with AI
series_id: D03
content_sha256: 8366612ebde7ab1b7e1f9fdf8db99abd8b1ac5cd8b55ccf41f1a79cd48014e26
---

A security team is developing an evaluation set for an AI-assisted alert-review workflow. Two reviewers independently assign a routing label to each selected classroom event. They agree on eight of ten items. Is that agreement strong evidence that the labels are dependable? What if almost all labels are from one category? What if the reviewers disagreed precisely on the rare items that matter most to the proposed workflow?

An evaluation set's reference labels are evidence objects, not unquestionable truth. Agreement between its annotators can reveal one aspect of consistency, but agreement is not a substitute for independently documented underlying evidence, a defensible rubric and a scope-qualified adjudication procedure. This article examines two-annotator nominal agreement, using closed arithmetic and no model outputs or real incidents.

## 1. Preserve the paired decisions

Before calculating agreement, define the evaluated unit: one event, one grouped alert or one analyst case. Mixing units changes the denominator and gives repeated activity greater weight without an explicit design decision.

For the deliberately simple exercise, the two nominal labels are `review` and `defer`. Neither is a definitive finding of maliciousness. An independent reviewer could reasonably mark an incomplete event as unresolved rather than selecting either. The two-label arithmetic fixture excludes such incomplete cases and rejects them at its input boundary; a real evaluation must separately count and describe these cases, not silently discard them.

A useful review record includes:

- Stable evaluation item identity and an authorized evidence reference with preserved acquisition limits.
- Rubric version and the fields available to both reviewers, including any omissions or presentation differences.
- Original paired labels, independent assignment context, review times, uncertainty and any abstentions or missing values. Preserve disagreement before adjudication.
- Separate adjudication decision, method, rationale, reviewer role and change history, if adjudication was performed.
- Total eligible items, number of complete pairs, exclusions by reason and selection procedure, including grouping and duplication.

If one reviewer can see the other's pending labels, they may be influenced, and agreement is no longer an uncomplicated measure of independent application of the rubric. Likewise if both receive the same model-generated suggested label, they may share anchoring effects. Document such design limits instead of assuming independence.

## 2. Distinguish raw and expected agreement

The [scikit-learn 1.8 Cohen's kappa documentation][kappa] describes the two-annotator statistic as observed agreement adjusted by expected agreement estimated from the annotators' marginal label distributions. Let po be the fraction of completed paired decisions on which the reviewers agree. Let pe be the sum, over categories, of the product of the first and second reviewers' marginal label fractions. Under the statistic's chance-agreement construction, kappa is (po-pe)/(1-pe), provided pe is not one.

These quantities have different meanings:

- Raw agreement is the actual observed proportion of matching labels among included pairs.
- Expected agreement is a mathematical quantity derived from the empirical marginal distributions, not evidence of random real-world reviewer actions.
- Kappa adjusts the observed proportion against that expected-agreement quantity; it can be negative, and a denominator of zero makes this calculation undefined.

No one statistic settles whether a review rubric is valid, labels are factually correct, a model performs well or a defensive queue is safe to automate. The nominal unweighted statistic does not distinguish the consequences of different types of disagreement. If the labels have a genuine ordinal structure, an appropriate weighted measure may be considered with an explicitly justified weighting scheme and separate reporting.

## 3. Compare two closed label sets

Each fixture has ten fully paired synthetic items. The reviewers agree on eight in both; the marginal distributions differ.

| Label pair (A/B) | Balanced fixture | Skewed fixture |
| --- | ---: | ---: |
| Review / Review | 4 | 8 |
| Review / Defer | 1 | 1 |
| Defer / Review | 1 | 1 |
| Defer / Defer | 4 | 0 |
| Total | 10 | 10 |

In the balanced set, both reviewers have five of each label; the expected agreement is one-half. Observed agreement is four-fifths, so kappa is three-fifths. In the skewed set each reviewer assigns nine review labels and one defer label. The expected agreement is 81/100 + 1/100 = 41/50. Despite unchanged raw agreement, kappa is -1/9.

The second example does not prove that either synthetic reviewer is wrong, and neither example is a sample of actual analyst behavior. The unequal marginal distributions change the adjustment. Note the absence of jointly agreed defer items in the skewed set; the corresponding table can be more informative for task-specific review than the summary scalar.

## 4. Reproduce the exact calculations

Download the [Python worksheet](/assets/labs/ai-triage-annotation-agreement-evidence/lab.py), [observations](/assets/labs/ai-triage-annotation-agreement-evidence/observations.txt), [README](/assets/labs/ai-triage-annotation-agreement-evidence/README.md) and [SHA-256 manifest](/assets/labs/ai-triage-annotation-agreement-evidence/SHA256SUMS). No external packages or datasets are used.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The fixture uses exact fractions for the observed and expected proportions and the adjusted statistic. In addition to the two sets above, it checks perfect agreement across both labels, completely opposite labels on a balanced set, a single-label set, one-sided marginal variation and swapped reviewer order. Empty or incompletely paired data are rejected under these narrow classroom eligibility rules. Excerpts from two identical local recordings follow:

```text
balanced observed 4/5 expected 1/2 kappa 3/5
skewed observed 4/5 expected 41/50 kappa -1/9
perfect observed 1 expected 1/2 kappa 1
opposite observed 0 expected 1/2 kappa -1
single-label observed 1 expected 1 kappa None
one-sided observed 1/2 expected 1/2 kappa 0
PASS 25 exact checks; synthetic paired labels only
```

The single-label fixture illustrates why perfect raw agreement does not guarantee a defined kappa; expected agreement is also one. Here `None` is an explicit undefined result. The worksheet does not invoke scikit-learn and does not assert that an installed library uses this specific representation or warning convention.

## 5. Use disagreement as evidence for review

The [NIST AI Risk Management Framework][rmf], section 5.3, emphasizes documented measurement methodology, context and uncertainty. In an authorized evaluation, preserve raw paired rows and counts before adjudication. Defer unresolved or unavailable items under a documented policy. Examine disagreement by the declared security task, label type and relevant evidence coverage, and retain the application context instead of hiding inconsistency behind a pooled number.

If evaluation labels come from one reviewer, or the underlying observations were not preserved, label agreement cannot simply be inferred. If the labels are generated from another system, distinguish that system's outputs from reviewer-assigned reference labels. The evaluation can otherwise accidentally measure consistency with itself rather than independent accuracy.

For a subsequent model assessment, preserve both the original annotator decisions and the adjudicated reference dataset identity. Tie model outcomes independently to the relevant version, selected items, coverage, abstentions and processing failures. Do not overwrite the paired record when reference labels change. A future reader needs to know what task and evidence the original reviewers actually saw. Disagreement can identify a need for clearer evidence requirements; it is not itself grounds to change operational alert routing or suppress real security work.

## References

- [scikit-learn 1.8, Cohen's kappa API reference and statistic definition][kappa].
- [NIST AI 100-1, AI Risk Management Framework 1.0, January 2023, section 5.3][rmf].

[kappa]: https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.cohen_kappa_score.html
[rmf]: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
