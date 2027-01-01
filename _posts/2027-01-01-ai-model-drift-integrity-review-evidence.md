---
title: 'AI model integrity monitoring: distinguish drift, measurement changes and
  unresolved artifact identity'
seo_title: AI Model Drift Investigation and Integrity Evidence
description: Review AI model drift using release identity, cohort-matched error rates,
  capture and label completeness, and a reproducible twelve-case synthetic exercise.
slug: ai-model-drift-integrity-review-evidence
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-model-drift-integrity-review-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- AI evaluation
- Evidence quality
- Validation
tools:
- Python
- Evidence worksheet
platforms:
- Cross-platform
- Linux
artifact_types:
- Model release manifest
- Cohort measurements
- Label coverage record
- Monitoring decision
filesystems: []
methods:
- Known-answer comparison
- Scope assessment
- Release reconciliation
level: Intermediate
use_cases:
- AI application security review
- Evaluation assurance
- Defensive security engineering
version_scope: NIST AI 100-2 E2025 final (March 2025; April correction and June notice
  acknowledged), NIST AI RMF 1.0 Measure playbook (online, reviewed January 1, 2027).
  CPython 3.12.16 Linux x86_64 synthetic arithmetic only.
execution_status: Twelve closed synthetic known-answer decisions passed in two local
  Python executions with byte-identical transcripts. No real model, dataset, monitoring
  system, statistical drift detector, or deployment was used.
prerequisites:
- Basic classification error rates
- Release and dataset provenance
- Python 3.12 for offline exercise
related:
- ai-holdout-test-evidence-integrity
- ai-training-dataset-lineage-release-evidence
- verify-ai-model-bundle-membership-and-digests
- ai-model-serving-rollback-dependency-evidence
- ai-network-flow-baseline-coverage-comparison
ai_pillar: Security of AI
series_id: A10
doc_id: WW-F-A-0130
content_sha256: 5572139a65120d153b21f841a0b15c65ed34540d88a12c2775f4040ccfd2077f
---

The error rate of a deployed AI classifier rises between two reporting periods. The model may have changed, but so may the distribution of requests, the quality of the recorded inputs or the population of observations for which ground truth has become available. A change in a metric is not sufficient evidence of model tampering or intentional interference.

A model integrity review should identify the changed layer before deciding what to investigate. This reference concerns an authorized, internally controlled classification service. It offers a small reproducible decision exercise, not an attack demonstration or a model benchmark. No model or production service is required or tested.

The [NIST AI RMF Measure playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) discusses monitoring deployed AI behavior, distribution changes and comparisons with independently established ground truth. [NIST AI 100-2 E2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final) separately describes adversarial ML terminology and lifecycle risks. Their purposes differ: monitoring can identify a change that deserves examination while an adversarial explanation requires supporting evidence. Neither publication establishes an organization-independent numerical drift threshold.

## 1. Identify the thing measured

A recurring measure needs a written definition that can be recovered for either observation period. Record the intended classifier task, the unit of observation, the definition of an eligible inference, the output label vocabulary, the ground-truth adjudication rule and the time basis used to assign requests to a reporting period. Name excluded outcomes such as abstentions, service errors and unsupported input classes rather than silently removing them.

Three ratios have different meanings:

| Quantity | Defined numerator and denominator | Review question |
| --- | --- | --- |
| Capture coverage | Captured eligible requests / eligible requests | Did telemetry observe the intended population? |
| Label coverage | Requests with accepted truth labels / captured eligible requests | Are enough observations mature enough to score? |
| Observed error rate | Incorrect classifications / captured requests with accepted truth labels | What happened within the subset actually comparable with the accepted labels? |

These definitions assume one classification outcome per eligible request and one accepted label per scored outcome. A multi-label, ranking, generation or abstaining service needs additional rules. In particular, an unlabeled request is not a correct classification. The coverage ratios above require an independently supported eligible count; if no such count is available, report that limitation instead of deriving perfect capture from captured records.

Separate the time of inference from the time a label was assigned or amended. A late-arriving adjudication can change a prior reporting window. Preserve the observation snapshot, cutoff date and revised result rather than substituting new labels into an already cited number without versioning the report.

## 2. Locate the candidate change

Before comparing error rates, examine whether both periods refer to compatible versions of the measurement contract and deployment.

| Evidence class | What to reconcile | Do not conclude solely from it |
| --- | --- | --- |
| Model bundle | Expected approved digest or independently validated manifest versus actual artifact identity | A mismatch does not identify the actor or establish malicious intent |
| Deployment | Model release, preprocessing, thresholds, feature schema and dependency/configuration identifiers | A familiar version label is not proof that the complete deployed configuration stayed constant |
| Monitoring | Collector boundary, sampling and exclusions, parser/version and counting rule | A metric increase necessarily reflects a service behavior change |
| Ground truth | Label availability, review policy, revised labels and disagreements | Unscored requests had no errors |
| Cohorts | Stable, predefined input classes with compatible definitions | Aggregate movement reflects movement inside all cohorts |

Record the lineage of independently collected evidence. The artifact reference should not be a digest produced only after the questioned change and then accepted as the trusted baseline. Reconcile against an approved release record that predates or independently identifies the expected state. Similarly, a collector health dashboard is not automatically independent if it derives from the same incomplete stream as the error metric.

## 3. A closed comparison exercise

Download [the Python exercise](/assets/labs/ai-model-drift-evidence/lab.py), its [README](/assets/labs/ai-model-drift-evidence/README.md), [recorded transcript](/assets/labs/ai-model-drift-evidence/observations.txt) and [SHA-256 manifest](/assets/labs/ai-model-drift-evidence/SHA256SUMS) into a new working directory. The program operates only on literal synthetic counts. Inspect it before executing; it imports standard-library modules and performs no collection, training, deployment, file writes or network operations.

The baseline has 100 eligible, captured, and labeled requests across two invented cohorts. Eight of cohort A's 80 classifications differ from their labels; ten of cohort B's 20 differ. The candidate M02 reverses cohort sizes and retains exactly the same within-cohort error rates:

| Window | A errors / labels | B errors / labels | Pooled errors / labels |
| --- | ---: | ---: | ---: |
| Baseline | 8 / 80 (10%) | 10 / 20 (50%) | 18 / 100 (18%) |
| Candidate M02 | 2 / 20 (10%) | 40 / 80 (50%) | 42 / 100 (42%) |

The 24-percentage-point pooled increase can be accounted for entirely by the cohort mix in this closed example. It does not prove the model's classification behavior within either class worsened. An actual deployment could involve finer populations, changing labels, other error categories and sampling uncertainty. This result is solely about the stipulated counts.

The program first checks contract, release and artifact-identity status. It then checks comparable cohort identifiers, count consistency, minimum cohort size, capture and label coverage before calculating exact rational rates. The exercise flags a change of at least ten percentage points either within one cohort or in the pooled rate. These are deliberately arbitrary teaching gates (ten eligible observations and 90% capture/label coverage are also fixture policies). They are not confidence levels, NIST requirements, acceptable production thresholds or an assertion that these denominators are sufficient for statistical inference.

The scripted comparisons use CPython's standard-library rational arithmetic; they do not fit a model or estimate uncertainty. The two repeated local runs on CPython 3.12.16, Linux x86_64, produced identical text:

```console
$ python3 -I lab.py
M01: no threshold crossing in supplied counts
M02: pooled shift; cohort mix review needed
M03: within-cohort review needed
M04: capture coverage insufficient
M05: label coverage insufficient
M06: measurement contract changed
M07: release changed
M08: artifact identity unresolved
M09: cohort scope changed
M10: invalid counts
M11: insufficient cohort size
M12: within-cohort review needed
12/12 known-answer checks passed
```

The cases exercise a threshold boundary (M12), missing cohorts, a bad count, a changed release and explicitly unresolved artifact identity. The identity boolean is supplied by each teaching case: the script does not check actual model hashes or signatures. A reviewer must independently establish that input before using a real decision method.

## 4. Turn a monitoring discrepancy into bounded evidence

A useful investigation record preserves the first observed alert, the specific metric definition, both reporting windows, eligible/captured/labeled counts, cohort definitions, release references, validated artifact receipts and the subsequent corrected measurement if available. Document the source and revision of each truth label policy. Do not add telemetry or export sensitive prompts solely for this exercise; use only authorized, minimized records and defined retention practices.

Prioritize missing prerequisite evidence. If collection coverage changed, investigate the measurement boundary before comparing model performance. If the artifact reference cannot be reconciled to an approved release, refer the discrepancy to the responsible authorized incident team for examination rather than declaring the model corrupted. Changes in within-cohort performance can justify a review of data quality and dependencies, but they still do not establish whether a change was intentional.

A defensible report might say: "For the specified reporting snapshots and eligible populations, the observed pooled error rate increased; both predefined within-cohort rates remained equal. The shift is consistent with a changed cohort distribution. Deployment identity and the label collection mechanism require separate verification." State exactly what was compared and what is unknown.

## Primary references and limitations

- [NIST AI RMF Measure playbook](https://airc.nist.gov/airmf-resources/playbook/measure/), especially Measure 2.4: monitoring changing operational conditions and comparing observed measures to earlier evaluations. The page notes the framework is being updated; reviewed January 1, 2027.
- [NIST AI 100-2 E2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final), final March 2025 edition. NIST also records an April 2025 corrected PDF and a June 2025 error notice. The official terminology informs the distinction between a detected change and an adversarial explanation; no attack method is reproduced.
- The twelve cases independently specify expected teaching outcomes for a deterministic program, not an empirical detection evaluation. No model accuracy, detection rate, false-positive rate, production integrity or attack resistance was measured. A qualified deployment-specific reviewer must design and validate any real statistical test and decide appropriate escalation boundaries.
