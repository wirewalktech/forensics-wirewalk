---
title: 'Defensive AI evaluation: zero observed false positives is not a proven zero
  error rate'
seo_title: 'Zero False Positives in AI Security Evaluations: Exact Upper Confidence
  Bound'
description: Interpret zero observed false positives in a fixed independently sampled
  negative evaluation population with an exact one-sided binomial upper confidence
  bound.
slug: ai-zero-false-positive-confidence-bound-evidence
permalink: /writing/ai-zero-false-positive-confidence-bound-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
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
- Negative evaluation population
- Classification outcome counts
- Threshold record
- Confidence bound
filesystems: []
methods:
- Statistical review
- Known-answer validation
- Detection validation
level: Intermediate
use_cases:
- Defensive classification evaluation
- Evaluation assurance
- Analyst training
version_scope: NIST/SEMATECH Engineering Statistics Handbook section 7.2.4.1 and NIST
  Dataplot exact binomial limits documentation reviewed January 1, 2027; CPython 3.12.16
  standard-library synthetic arithmetic.
execution_status: Fifteen deterministic arithmetic and input checks passed twice with
  matching text. No model, real alert, validation population, production threshold,
  statistical sampling or performance benchmark tested.
prerequisites:
- Binary classification and evaluation denominators
- Basic independent Bernoulli trial concept
- Python for the offline exercise
related:
- ai-alert-probability-calibration-review
- ai-alert-prevalence-workload
- ai-holdout-test-evidence-integrity
- ai-abstention-coverage-evaluation
- validate-ai-security-alert-priority-routing
ai_pillar: Security with AI
series_id: D20
doc_id: WW-F-A-0230
content_sha256: 49b7d7822be705c071dff19bfdc2efd88f48865b4a50e5ba7120e9ad0af5fa01
---

A validation report for a defensive alert classifier describes a sample of 30 independently labeled negative records and reports that none received a false-positive escalation label. The reported sample fraction is zero. Is it reasonable to conclude that false-positive risk in the population is zero?

The observation is limited to the tested records. An upper confidence bound provides one way to communicate how much statistical uncertainty remains, provided the trial and sampling assumptions are supported. It is not a substitute for documented holdout independence, valid labels, adequate coverage and a specified threshold. This exercise shows the simplest exact binomial upper bound for the special case of zero observed errors, without evaluating an actual classifier.

## 1. Establish the denominator and outcome definition

Suppose a binary defensive classifier has a positive outcome defined as an escalation recommendation. Ground truth defines a negative record as one that does not meet the stated escalation criterion. Among fully evaluated ground-truth negatives, an erroneous positive decision is a false positive. For this constrained task the false-positive fraction is the observed false-positive count divided by the number of evaluated ground-truth negatives.

The denominator must not be all alerts, all processed records, or the number of recommendations alone. For example, in a population of 100 records with 10 independently established negatives, 0 false positives out of 10 negatives is not the same evidence as 0 false positives out of 100 negatives.

| Required evidence | What needs to be recorded |
| --- | --- |
| Candidate | Exact model/configuration identity, threshold, label vocabulary and metric definition |
| Population | Eligible ground-truth negatives, selection and sampling procedure, time and domain scope |
| Labels | Independent evidence/adjudication process, deduplication and excluded or unresolved truth labels |
| Outcomes | Unique fully evaluated units, errors/deferrals, positive and negative decisions |
| Statistical assumptions | Independence, fixed sampled population definition and applicability of the model |
| Review | Sample count, observed errors, chosen confidence level, interval method and limitations |

A low false-positive fraction alone does not imply high detection coverage or recall. A system that never recommends escalation could have an observed false-positive fraction of zero and yet fail to detect meaningful positives. Retain the complementary outcome matrix and the [abstention and processing-error denominators](/writing/ai-abstention-coverage-evaluation/).

## 2. Derive the one-sided upper confidence bound

The [NIST/SEMATECH Engineering Statistics Handbook][handbook] discusses confidence intervals for proportions and why an exact binomial method can be useful for sparse outcomes. The [NIST Dataplot exact binomial limits reference][exact] describes finding limits by inversion of binomial tail probabilities and supports one-sided confidence limits. Here we apply that idea to a particularly simple classroom case.

Assume a fixed number n of independent, identically distributed Bernoulli trials, each a properly evaluated negative record sampled under the fixed evaluation design, and let p be the population probability of a false-positive decision under that same design, candidate and threshold. Then the probability of observing zero false positives in n trials is

```text
Pr(X = 0 | p, n) = (1 - p)^n
```

For a one-sided upper confidence bound with nominal coverage 1 minus alpha, set the probability of the observed zero-count tail equal to alpha. Solving for p gives

```text
(1 - p_upper)^n = alpha
p_upper = 1 - alpha^(1/n)
```

At a hypothetical p above this bound, observing zero errors becomes less probable than alpha under the stated binomial model. This is the zero-count case of an exact one-sided upper confidence limit; it is not the upper limit of a two-sided 95% confidence interval. Using both tails for a two-sided interval would change the tail probability.

The procedure's frequentist coverage concerns repeated samples under the model, not a posterior probability that this particular unknown p is below the computed number. No prior probability distribution for p is stipulated. If the trials are not independent or the evaluation design does not support this model, the computed number does not establish the claimed coverage.

## 3. Calculate four closed synthetic comparisons

Download [the Python exercise](/assets/labs/ai-zero-false-positive-confidence-bound-evidence/lab.py), [README](/assets/labs/ai-zero-false-positive-confidence-bound-evidence/README.md), [recorded observations](/assets/labs/ai-zero-false-positive-confidence-bound-evidence/observations.txt) and [checksum manifest](/assets/labs/ai-zero-false-positive-confidence-bound-evidence/SHA256SUMS). Use an offline classroom directory with Python 3.12. The four sample sizes and zero event counts are invented inputs, not observations of any real security system. The script uses standard-library numeric functions only.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

The calculation uses `expm1` and logarithms to evaluate the expression without unnecessary subtraction of nearly equal floating-point numbers. It compares against stated numeric targets and evaluates the binomial zero-count probability again at each computed boundary. It also checks behavior at one trial, monotonicity as n increases, and invalid inputs.

Recorded CPython 3.12.16 output:

```text
n=  10 zero observed errors upper95=0.258866 (25.887%)
n=  30 zero observed errors upper95=0.095034 (9.503%)
n= 100 zero observed errors upper95=0.029513 (2.951%)
n=1000 zero observed errors upper95=0.002991 (0.299%)
PASS 15 deterministic arithmetic and input checks
```

All imagined samples have the same observed false-positive fraction, zero. Yet for a fixed confidence level the upper limit varies substantially with the number of trials. The n=30 case gives approximately 9.5%, while n=1000 gives approximately 0.3%. These are **computed values conditional on hypothetical binomial observations**, not measured model rates or guarantees of acceptable performance.

The implementation is only the zero-event special case. It does not calculate general binomial intervals for nonzero counts, evaluate sample design, handle cluster correlation, perform hypothesis-test selection correction or address mistakes in labels. For a different statistical question a qualified reviewer should select and justify the appropriate method.

## 4. Examine whether the proposed evaluation supports the assumptions

Do not claim the binomial coverage simply because a table has rows. Duplicate alert events or repeated requests concerning the same incident may be statistically dependent. Treating correlated rows as independent trials would overstate the information collected. Highly heterogeneous domains may also violate the assumption of one common error probability. Preservation of a sample manifest with stable identity and independently assessed eligibility matters before any inference.

If the test deliberately selected known easy negatives, or if an analyst repeatedly tuned the threshold until a test produced zero errors, an unadjusted final calculation is not evidence of an independently assessed generalization rate. Record selection, tuning and independent holdout scope, as discussed in [holdout test evidence integrity](/writing/ai-holdout-test-evidence-integrity/).

Specify how missing classifications, deferrals, duplicate items and label disagreements are handled. For example, ignoring negatives for which no automated decision was returned could make a sample fraction look reassuring while service coverage collapses. The zero-error calculation does not resolve incomplete measurements. A stratified or clustered design, changing prevalence or differing cost of errors may require a materially different method. Obtain statistical expertise where justified by consequences.

Any new evaluation should use only authorized, minimized and appropriately scoped held-out data in the approved environment. This article does not recommend a production threshold or a change to automated security decisions.

## 5. Report both what occurred and what is inferred

A classroom report could say: "Zero false-positive outcomes were observed among 30 fully evaluated negative records. Under the specified independent fixed-design binomial assumptions, the calculated one-sided 95% upper confidence limit is approximately 9.50%. The estimate is conditional on that sampling design and says nothing by itself about recall or other domains."

If the independent-sampling assumptions cannot be established, report the observed counts and scope as descriptive evidence and explicitly withhold the inferential claim. A zero count is an observed outcome, not proof of zero risk. Separating those statements helps keep defensive automation assurance quantitatively honest.

## References

- [NIST/SEMATECH Engineering Statistics Handbook, section 7.2.4.1: Confidence intervals for proportions][handbook], reviewed January 1, 2027.
- [NIST Dataplot: Exact Binomial Confidence Limits][exact], including one-sided limit discussion, reviewed January 1, 2027.

[handbook]: https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
[exact]: https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm
