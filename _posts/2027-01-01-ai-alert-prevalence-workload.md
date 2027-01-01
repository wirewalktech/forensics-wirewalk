---
title: "Defensive AI alert evaluation: distinguish expected workload from benchmark precision"
seo_title: "Defensive AI Alert Evaluation: Prevalence and False Positive Workload"
description: "Model how event prevalence changes expected defensive alert workload even at stipulated fixed true- and false-positive rates, using a 15-case exact arithmetic lab."
slug: ai-alert-prevalence-workload
permalink: /writing/ai-alert-prevalence-workload/
date: '2027-01-01T14:20:31-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:31-05:00'
version: '1.0'
doc_id: WW-F-A-0174
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics: [AI-assisted security, AI evaluation, Incident response, Evidence quality]
tools: [Python, Evaluation worksheet]
platforms: [Cross-platform]
artifact_types: [Confusion matrix, Population estimate, Evaluation scope, Review workload estimate]
filesystems: []
methods: [Known-answer validation, Metric reconciliation, Sensitivity analysis, Scope assessment]
level: Intermediate
use_cases: [Defensive alert review, Independent classification evaluation, Analyst training]
version_scope: "NIST AI RMF 1.0 (2023), section 5.3; scikit-learn 1.9 confusion_matrix documentation (reviewed January 1, 2027); exact arithmetic exercise CPython 3.12.16 Linux."
execution_status: "15 known-answer exact arithmetic checks passed twice with byte-identical output. Inputs are stipulated hypothetical expectations; no model, benchmark dataset, operational prevalence, security detection, analyst capacity or production workload was measured."
prerequisites: [Binary confusion-matrix concepts, Understanding of evaluation population and ground truth, Python 3.12 for exercise]
related: [ai-abstention-coverage-evaluation, ai-holdout-test-evidence-integrity, validate-ai-security-alert-priority-routing, ai-soc-alert-enrichment-case-promotion-evidence, ai-model-drift-integrity-review-evidence]
ai_pillar: Security with AI
series_id: D20
content_sha256: a1c5a1943fcc57a25e5dc49db4d3677de12dbaf80ed1ada0f4ade9f782cd8732
---

An AI-assisted security detection system is evaluated on a balanced, carefully curated set of cases. The resulting precision looks strong. The same type of detector might be deployed against an operational event stream in which the condition of interest is much rarer. If analysts review every alert, an apparently modest false-positive rate may generate much more work than a benchmark precision suggests.

This article is a sensitivity-analysis method, not a measurement of any detection product. It uses stipulated rates and exact arithmetic to show why population context matters. No application, model or event feed was evaluated. No operational recommendation is inferred from the arithmetic alone.

## 1. Define the population and decision unit

A binary classification confusion matrix separates outcomes according to adjudicated truth and predicted label. See the [scikit-learn 1.9 confusion matrix reference][cm] for its matrix convention. Be explicit about the ordering and positive class in any supplied export; tools may offer different display arrangements.

For a bounded example, an event population has exactly two stipulated truth categories, positive and negative, and two completed decision outcomes. Define:

- **Prevalence**: the fraction of eligible items with true positive-class membership.
- **True-positive rate**: the fraction of truth-positive items classified positive.
- **False-positive rate**: the fraction of truth-negative items classified positive.
- **Precision**: the fraction of predicted positive decisions that are true positives, for a nonempty positive-decision set.

The denominator matters. A false-positive rate is measured among truth-negative items, not all items or all predicted positives. Precision concerns predicted positives. Prevalence refers to the ground-truth population, not the system's alert rate.

Fix the unit of analysis before proceeding. A raw security event, grouped alert, analyst case and confirmed incident are different units. Repeated or correlated events can generate multiple detections for one activity. Do not apply event-level rates to case-level workload or incident counts without independently validating the mapping.

The exercise excludes abstentions and processing errors. Real systems may require additional outcome categories and coverage denominators as described in the [abstention evaluation guide](/writing/ai-abstention-coverage-evaluation/). Excluding errors is not an acceptable operational accounting shortcut; here it is a clearly declared mathematical assumption.

## 2. Model the expected counts under stated assumptions

Let the stipulated population be N, the prevalence p, true-positive rate t, and false-positive rate f. Under the conditional-rate assumptions, the expected numbers are:

- True positives: N multiplied by p and t.
- False positives: N multiplied by the complement of p and f.
- False negatives: N multiplied by p and the complement of t.
- True negatives: N multiplied by both complements of p and f.

The sum of all four equals N. The expected positive-decision count is the sum of expected true positives and false positives. The ratio of those expected true-positive counts to expected positive-decision counts is a projected precision under the fixed-rate mixture. This is not a sample measurement or, generally, the expected value of the random finite-sample precision ratio. A fractional count is a valid model expectation but cannot be presented as an observed count of actual items.

These formulas help ask how the expected review volume responds to a change in the assumed population. They do not establish that conditional rates remain constant across deployment conditions. A change in event mix, source data, labels, processing quality or decision threshold can change the true- and false-positive rates themselves. Therefore the illustration is conditional, not a forecast.

## 3. Compare two deliberately hypothetical operating populations

For simplicity assume two populations of 10,000 eligible items, a 90% true-positive rate and 1% false-positive rate in both. The only parameter changed is prevalence.

| Stipulated quantity | Population A | Population B |
| --- | ---: | ---: |
| Positive-class prevalence | 10% | 0.1% |
| Expected true positives | 900 | 9 |
| Expected false positives | 90 | 99.9 |
| Expected positive decisions | 990 | 108.9 |
| Projected precision | 90.91% | 8.26% |

The expected total alerts fall from 990 to 108.9, but the projected precision falls substantially. In population B the expected false-positive count exceeds the expected true-positive count. A team interested in whether most queued items will be confirmed requires more evidence than a statement that the detector has a 1% false-positive rate.

The apparent fractional numbers do not represent actual fractional alerts. They show the expected mixture under the classroom assumptions. Sample outcomes vary, and operational counts need a measured and approved population, a documented threshold, eligible time interval and actual ground-truth assessment.

Review costs cannot be inferred merely by multiplying counts by a guessed constant. Confirmation of one alert may be quick while another needs complex source reconciliation. Case grouping and duplicates affect queue burden. A practical planning exercise would separately measure approved reviewer workload with those factors and document its uncertainty.

## 4. Run the exact arithmetic exercise

Download the [Python source](/assets/labs/ai-alert-prevalence-workload/lab.py), [recorded output](/assets/labs/ai-alert-prevalence-workload/observations.txt), [README](/assets/labs/ai-alert-prevalence-workload/README.md) and [checksum manifest](/assets/labs/ai-alert-prevalence-workload/SHA256SUMS). Inspect the fixture and use an isolated teaching directory; no network, data sources or external libraries are necessary.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The fixture uses exact rational arithmetic in Python's standard library to avoid floating-point rounding before the report calculation. It checks stipulated answers for the two scenarios, conservation of expected counts, all-positive and all-negative populations, undefined precision when no positive decisions are expected, and out-of-domain inputs. These lines are from the actual local CPython 3.12.16 execution; two runs produced identical output.

```text
high true positives: 900
high false positives: 90
high precision: 10/11
low true positives: 9
low false positives: 999/10
low precision: 10/121
low expected queue: 1089/10
high conservation: 10000
low conservation: 10000
undefined precision with no alerts: None
PASS 15 known-answer checks (hypothetical expectations, no model)
```

For the no-alert scenario, precision is undefined, not a perfect score. The exercise leaves it as `None` rather than imposing a convention specific to another library. The reference link describes scikit-learn's confusion-matrix convention, but scikit-learn is neither installed nor used by the fixture.

An optional classroom extension is to choose another hypothetical prevalence fraction, compute all four expected counts independently, then update a private copy of the test case. Do not enter live operational counts, case evidence or client data into this fixture. No model is evaluated, and no operational controls or alerts are created.

## 5. Request evidence before transferring reported metrics

[NIST AI RMF 1.0][rmf], section 5.3, treats measurement as contextual and emphasizes uncertainty, documented methodology and independent review. A defensive detection assessment should request records sufficient to evaluate applicability, not merely a high headline score.

| Evidence to request | Why it changes interpretation |
| --- | --- |
| Frozen and deduplicated eligibility register | Determines the evaluated population and unit |
| Adjudication method and unresolved ground truth | Qualifies truth-category counts |
| Threshold, model release and recorded outcomes | Allows rate calculation under a stated decision policy |
| Fixed-rate transport assumption and justification | Indicates whether the projected mixture is plausible |
| Target population and sampling limitations | Establishes whether prevalence is known, estimated or unavailable |
| Actual reviewer dispositions and scope | Distinguishes modeled workload from recorded operational consequences |

If the real prevalence is unavailable, report conditional scenarios as conditional. If the conditional rates were measured only on a special cohort, do not assume they apply unchanged elsewhere. When a small sample is involved, avoid overinterpreting a decimal place: assess the estimate's uncertainty using suitable methods and an independent review.

A bounded report might say: "Under a hypothetical population of 10,000, stipulated prevalence of 0.1%, true-positive rate of 90%, and false-positive rate of 1%, the model expects 108.9 positive decisions, of which 9 are true positives. None of these rates was measured on an actual tenant or operational stream." That separates the arithmetic result from the untested assumptions.

No deployment threshold, security response or analyst staffing level is recommended by this lab. It is one sensitivity method complementing the [holdout guide](/writing/ai-holdout-test-evidence-integrity/) and [alert-priority review](/writing/validate-ai-security-alert-priority-routing/).

[cm]: https://scikit-learn.org/1.9/modules/generated/sklearn.metrics.confusion_matrix.html
[rmf]: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
