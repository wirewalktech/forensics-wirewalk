---
title: "AI evaluation holdout integrity: check split evidence before trusting a security benchmark"
seo_title: "AI Security Evaluation: Holdout Integrity and Data Leakage"
description: "Audit training, development and holdout separation, time scope and fit receipts with a reproducible 17-case synthetic Python exercise."
slug: ai-holdout-test-evidence-integrity
date: '2026-12-30T10:14:00-05:00'
issued: '2026-12-30'
revised: '2026-12-30'
last_modified_at: '2026-12-30T10:14:00-05:00'
version: '1.0'
doc_id: WW-F-A-0039
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-holdout-test-evidence-integrity/
content_type: Research & Evidence Methods
format: Reproducible lab
topics: [AI security, AI evaluation, Evidence quality, Tool validation]
tools: [Python]
platforms: [Cross-platform, Linux]
artifact_types: [Dataset split manifest, Stage input receipt, Evaluation record]
filesystems: []
methods: [Known-answer comparison, Scope assessment, Evidence reconciliation]
level: Intermediate
use_cases: [AI application security review, Evaluation assurance, Defensive security engineering]
prerequisites:
- Familiarity with training, development and test partitions
- Evidence inventory and dataset provenance fundamentals
- Python 3.12 for the offline exercise
version_scope: "NIST AI RMF 1.0 (January 2023); scikit-learn 1.10.0 documentation on cross-validation and leakage, reviewed December 30, 2026. Synthetic Python exercise run with CPython 3.12.16 on Linux x86_64; scikit-learn was not executed."
execution_status: "17 closed synthetic known-answer checks executed in two local processes with identical output. No real corpus, model, fit, benchmark score, access control, or external service was evaluated."
ai_pillar: Security of AI
series_id: A16
related:
- ai-training-dataset-lineage-release-evidence
- ai-application-threat-model-trust-boundaries
- verify-ai-model-bundle-membership-and-digests
- nist-deepfake-detection-evaluation-forensic-evidence
- build-an-evidence-preservation-record
content_sha256: ff4438a198729aa132f769421902d869ec77bd3d481168559e0105eb9e76d846
---

A security classifier can appear unusually reliable because its evaluation examined records related to the material used to develop the classifier. A similar problem can affect an AI tool that summarizes security alerts or interprets evidence. A dashboard may faithfully report the scored labels and still tell the reviewer little about performance on a genuinely independent case.

The assurance question is not simply whether the reported score was computed correctly. It is whether the evaluation design supports the intended inference. This guide examines the evidence for keeping a final holdout independent of model development. It focuses on an internally controlled training and evaluation process, not on extracting or inspecting the unknown training data of a proprietary model.

## 1. Define what the holdout must represent

The [NIST AI Risk Management Framework 1.0](https://doi.org/10.6028/NIST.AI.100-1), MEASURE 1.3 and 2.1–2.5, describes independent participation, documentation of evaluation material and measures, deployment-relevant assessment and limits on generalization. The framework is a risk management resource, not a requirement to use one particular split method.

Consider a security product intended to classify incident records from new customer cases in the future. If one incident produced multiple log snippets, different messages and an analyst's amended notes, those records might be correlated. A random row split can put records from that same incident into training and testing, even if every row has a different identifier. That does not establish performance on an unfamiliar incident.

Different evaluation questions require different independence units:

| Intended inference | Separation to examine | Important limitation |
| --- | --- | --- |
| New incident in an existing environment | Group by incident or underlying episode | A group may be incompletely linked across systems |
| Generalization to previously unseen environments | Group by environment, device family or other predefined domain | Training and target environments may differ in prevalence or coverage |
| Performance on future observations | Time-ordered development and evaluation, using known availability dates | An event timestamp does not establish when its fields and labels were available |
| Resistance to accidental reuse of exact records | Check stable identities and exact-content digests across boundaries | Different bytes may encode substantively the same record |
| Independence from prior prompt or threshold selection | Separate the final evidence from iterative development feedback | An undocumented earlier exposure may not be observable |

Use the intended deployment question to choose the grouping, cutoff and eligibility criteria before scoring. The [scikit-learn cross-validation documentation](https://scikit-learn.org/1.10/modules/cross_validation.html) describes group-aware validation and the problems of ordinary randomized splits when observations depend on time. Group protection and chronology answer different questions; selecting a group splitter does not by itself enforce prospective time boundaries.

## 2. Inspect all paths by which evaluation information could influence development

The project's [data leakage guidance](https://scikit-learn.org/1.10/common_pitfalls.html#data-leakage) describes how statistics learned by preprocessing and feature selection can contaminate estimation if the test samples contribute to fitting. Treat vocabulary building, normalization, imputation, feature selection and model training as separately attributable activities. For an AI assistant, also record retrieval-corpus revisions, demonstrations used during development, prompt revisions and scoring or decision-threshold changes.

There are three distinct roles in the evaluation design here:

- **Training material:** information eligible to fit model and learned transformations.
- **Development material:** feedback eligible to influence candidate selection, hyperparameters or other predeclared choices.
- **Final holdout:** material reserved for the declared final test of the frozen candidate and scoring procedure. If inspection of its results influences further design, its independence for that new candidate must be reassessed.

Some valid pipelines refit a chosen model using training plus development after tuning. That is a different declared policy. It still excludes the final holdout; document the combined training scope and candidate freeze rather than calling both workflows identical.

A strict access boundary alone is not sufficient. A model developer may receive repeated summary scores instead of the test rows, adapt choices based on those scores, and thereby make the final evaluation part of development. Plan the number of permitted evaluations, retain the original result and decision history, and reserve fresh independent evidence for reassessment when adaptation invalidates the original inference.

## 3. Preserve an independently reviewable record

A dataset membership spreadsheet supplied by the model's training owner is useful, but does not independently establish what a model consumed. Follow the [dataset lineage method](/writing/ai-training-dataset-lineage-release-evidence/) to record source versions, authorized uses and processing dependencies. The holdout-specific evidence record adds the following:

| Record | Preserve and reconcile |
| --- | --- |
| Evaluation protocol | Predeclared target population, unit of independence, split rule, exclusions, time basis, candidate freeze, metrics and review criteria |
| Partition membership | Immutable artifact revision, stable sample identities, relevant source/group identities, digest convention, split tool/configuration and excluded groups |
| Stage input receipts | Exact revisions and membership used during fitting, candidate selection and preprocessing; event provenance, recording boundaries and discrepancies |
| Final evaluation | Frozen model/application identity, transformation and metric implementation versions, holdout revision, execution record, counts and failures |
| Exposure and decisions | Who or what was authorized to use each partition, recorded access and release scope, results that were available to developers, deviations and dispositions |

Record observations from their respective origins. Authenticate and retain the stage receipts and evaluation records under the approved evidence handling policy. An authorized reviewer should compare the declared membership with the material identified by those receipts, rather than merely copying the partition label into all records. Store confidential data only where authorized and necessary; the working manifest may use controlled pseudonymous group identifiers and protected references rather than republishing record contents.

For exact-content comparison, calculate the digest over the predeclared representation. The same source record may have different encodings, whitespace or formatting, and materially different sources can share identical short strings. Exact-byte equality is useful evidence of overlap under a particular design; neither equal digests nor differing digests alone answer whether the semantic examples are independent. If the benchmark requires near-duplicate detection, separately document and validate that method, its threshold, manual review and error tradeoffs.

Chronology deserves two time fields. For prospective evaluation, document both when an event occurred and when each relevant observation was available to the development process. Later-created labels and retroactively updated reference information may carry early event dates while conveying later knowledge. Identify the cutoff and time zone, explain how missing and uncertain clocks affect coverage, and do not assign invented times. The [timestamp normalization method](/writing/normalize-timestamps-without-inventing-a-timeline/) explains preserving raw values and uncertainty.

## 4. Exercise the review policy in a synthetic fixture

The [Python checker](/assets/labs/holdout-evidence/check_holdout.py) implements a deliberately narrow, prospective teaching policy using invented strings, sample IDs, case grouping, timestamps and stage-input lists. No actual dataset or model is needed. Its clean case has three rows, with the cutoff set to January 10, 2026 at 00:00 UTC:

| ID | Partition | Case group | Event and availability date (UTC) |
| --- | --- | --- | --- |
| t1 | Train | case-a | January 3 |
| v1 | Development | case-b | January 7 |
| h1 | Holdout | case-c | January 12 |

The asserted policy requires exact membership labels; no repeated sample IDs or missing group; no overlap of case-group IDs or exact synthetic string digests across train/development versus holdout; development material available by the cutoff; and holdout events strictly after it. This synthetic profile requires every event to occur no later than its recorded availability time.

The modeled stage receipts separately assign the three fit stages to training only. Candidate selection can use either training or development. A missing stage, unknown sample reference or disallowed input is a discrepancy. The checker intentionally requires only a predefined stage set; in a real pipeline, establish the complete stage inventory through independent documentation and instrumentation. The fixture cannot discover hidden stages.

Download the script, [lab notes](/assets/labs/holdout-evidence/README.md) and [recorded stdout](/assets/labs/holdout-evidence/observed-run.txt) into a disposable directory. Review the program and execute it with Python 3.12's standard library:

```sh
python3 check_holdout.py
python3 check_holdout.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

The checker writes no data, changes no settings and has no network dependency. The optional redirection creates a fresh local transcript. Delete only the disposable lab directory when finished. Actual stdout recorded on December 30, 2026:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: separate: READY_FOR_FURTHER_REVIEW
PASS: duplicate_id: DUPLICATE_SAMPLE_ID
PASS: missing_group: GROUP_UNKNOWN
PASS: unknown_partition: PARTITION_UNKNOWN
PASS: missing_holdout: PARTITION_MISSING
PASS: shared_case: CROSS_HOLDOUT_GROUP
PASS: duplicate_bytes: CROSS_HOLDOUT_EXACT_BYTES
PASS: late_development: DEVELOPMENT_AFTER_CUTOFF
PASS: early_holdout: HOLDOUT_NOT_AFTER_CUTOFF
PASS: clock_without_zone: TIME_UNKNOWN
PASS: impossible_time: TIME_ORDER_INVALID
PASS: missing_receipt: RECEIPT_SCOPE_UNRESOLVED
PASS: unscoped_stage: RECEIPT_SCOPE_UNRESOLVED
PASS: unknown_input: RECEIPT_INPUT_UNRESOLVED
PASS: holdout_fit: FIT_INPUT_OUT_OF_POLICY
PASS: development_fit: FIT_INPUT_OUT_OF_POLICY
PASS: holdout_selection: SELECTION_INPUT_OUT_OF_POLICY
17/17 known answers matched.
Synthetic metadata and strings only; no training, external dataset, model or score tested.
```

Two separate process executions produced byte-identical stdout. The 17 known answers reflect this small program's decision behavior, not model accuracy. The initial case passes the specified evidence checks; every other case introduces one isolated policy problem. The checker reports its first detected discrepancy and assumes its synthetic records have correctly typed fields. It does not authenticate the receipts, test group assignment accuracy, inspect real records, quantify semantic overlap, establish completeness or model access, or verify the scorer.

The phrase **ready for further review** is deliberate. A production assessment still needs evidence about dataset representativeness, labeling, class distributions, actual access and the validity of the chosen measures. Even a perfectly separated evaluation corpus does not establish operational reliability under unsampled conditions.

## 5. Put the correct qualification beside the score

An unresolved overlap is not necessarily intentional contamination. It could result from a legitimate repeated template, incomplete grouping, a faulty export, or a design whose claimed independence was too broad. Preserve the original evidence and record any exception with its actual impact on the interpretation. Do not silently delete duplicated rows after seeing scores, reset the original run or modify the holdout without recording a new revision.

In the case of a failed independence review, distinguish the raw calculation from its intended interpretation: a score might describe the originally submitted examples, while evidence for independent future performance remains insufficient. If the final holdout affected redesign, freeze the revised candidate under a new record and evaluate with newly authorized independent material.

For a third-party pretrained model, absence of access to the pretraining or post-training corpora is an explicit scope limitation. An internally controlled split can assess the boundaries of your own subsequent evaluation and development process, but cannot establish that the public benchmark never appeared in the provider's training. Do not infer prior exposure simply from impressive performance or claim zero exposure simply from the absence of accessible conflicting records.

Review this evidence before relying on an AI security tool for consequential decisions. The evaluation itself is one input to the risk decision: the test conditions, counts, uncertainty, representativeness, observed errors and safe-human-approval boundaries remain relevant. Actual evidence review requires authorization and appropriate professional judgment; this reference is educational, not a finding about any model or organization.

## Primary references and scope

Reviewed December 30, 2026:

- NIST, [Artificial Intelligence Risk Management Framework 1.0](https://doi.org/10.6028/NIST.AI.100-1), January 2023, MEASURE 1.3 and 2.1–2.5: independent review, documented evaluations, deployment conditions and limits.
- scikit-learn, [Common pitfalls and recommended practices, data leakage](https://scikit-learn.org/1.10/common_pitfalls.html#data-leakage), 1.10.0 documentation observed on the review date: keeping test samples separate from fitted transformations and model-development choices.
- scikit-learn, [Cross-validation: evaluating estimator performance](https://scikit-learn.org/1.10/modules/cross_validation.html) and [GroupKFold](https://scikit-learn.org/1.10/modules/generated/sklearn.model_selection.GroupKFold.html), 1.10.0 documentation observed on the review date: group-aware validation and separate treatment of time-dependent data.

The review contract, synthetic fixtures and known answers here are original educational work. They were not derived from observed model behavior and are not a performance benchmark or a finding of compliance.
