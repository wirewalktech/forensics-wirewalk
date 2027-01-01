---
title: "AI execution replay evidence: distinguish environment identity from reproduced results"
seo_title: "AI Execution Reproducibility: PyTorch Context and Replay Evidence"
description: "Review AI execution receipts, randomness controls, environment versions and comparison criteria without treating matching seeds or model digests as proof of repeatability."
slug: ai-execution-replay-reproducibility-evidence
permalink: /writing/ai-execution-replay-reproducibility-evidence/
date: '2027-01-01T14:20:30-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:30-05:00'
version: '1.0'
doc_id: WW-F-A-0173
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and governance worksheet
topics: [AI security, AI evaluation, Evidence quality, Tool validation]
tools: [PyTorch documentation, Execution receipt worksheet]
platforms: [Cross-platform]
artifact_types: [Execution manifest, Randomness configuration, Model release record, Comparison receipt]
filesystems: []
methods: [Document reconciliation, Scope assessment, Reproducibility review]
level: Intermediate
use_cases: [AI release assurance, Independent evaluation review, Defensive regression-test planning]
version_scope: "PyTorch source documentation tagged v2.9.0 (Reproducibility notes), retrieved and reviewed January 1, 2027; NIST AI RMF 1.0 (2023), MEASURE function."
execution_status: "Primary-source documentary review and fictional reconciliation worksheet; no PyTorch workload, model, GPU, hardware performance, real record, or execution replay was tested."
prerequisites: [Basic AI evaluation concepts, Evidence integrity and versioning, Approved evaluation scope]
related: [ai-holdout-test-evidence-integrity, verify-ai-model-bundle-membership-and-digests, ai-model-serving-rollback-dependency-evidence, ai-model-drift-integrity-review-evidence, forensic-finding-reproduction-record]
ai_pillar: Security of AI
series_id: A16
content_sha256: ad1ba4f647d59da2469909e3fdad3c41ada7a0976662c902ffa8dbcb3b734667
---

An AI-assisted security team examines a classification result produced by release R1. The development team conducts a second run with the same input manifest and random seed. Its answer is slightly different. Is this evidence of a compromised release, an undocumented execution change, a permitted numerical variation, or simply an inadequately specified comparison?

Without a defined execution context and comparison method, the disagreement cannot be diagnosed reliably. Conversely, identical outputs do not prove that environments were identical or that the result was correct.

This documentary method extends AI evaluation integrity from the dataset and model artifact to the execution and replay record. It is not a PyTorch performance guide, a platform certification or a tested model benchmark. The fictional review uses declared records, not actual model executions.

## 1. Understand the scope of a determinism claim

The official [PyTorch v2.9.0 reproducibility notes][torch] qualify expectations across software releases, commits, devices and platforms. They explain that seeding randomness and selecting deterministic algorithms for applicable operations address different sources of variation. In particular, a repeated seed does not guarantee matching output across CPU and GPU or across different releases.

A seed is an input to a particular random-number generation mechanism. A workflow may use PyTorch and additional libraries or independently created random generators. Managing one generator does not demonstrate that every source of randomness has been controlled. Nor does a randomness control assert that every numerical algorithm implements equivalent ordering on every platform.

The same document describes deterministic algorithm controls and their limitations. It distinguishes backend algorithm-selection behavior from determinism of a selected operation. Some controls can affect performance; this article measures no timing or throughput and makes no assertion about the cost for a particular deployment.

The framework's documentation does not promise that all models will be bitwise repeatable. Use the edition associated with the installed software and separately review the implementation, inputs, devices and workflow boundaries applicable to the actual evaluation.

## 2. Preserve a request and execution context, not merely a seed

A defensible evaluation record separates several kinds of identity. They can be joined later but should not be conflated:

| Record | Examples of supporting evidence | Limitation |
| --- | --- | --- |
| Candidate identity | Approved model bundle, digest list, release metadata, tokenizer and application revision | Identity does not establish correct runtime binding |
| Input identity | Frozen authorized evaluation specimen IDs, transformation revision, serialization and input digest | Does not establish that the inputs were actually consumed |
| Execution environment | Framework and dependency versions, device type, relevant runtime libraries, architecture and execution parameters | Does not make results invariant |
| Randomness controls | Documented generator identities, initial states or seeds, relevant operations and deterministic settings | Does not establish all sources of variation were controlled |
| Runtime observation | Exact execution ID, applied configuration, completion status, output reference and reported errors | A record about execution is not proof of validity or correctness |
| Comparison record | Predeclared acceptance criterion, independently checked values, unexpected differences and scope | Matching at one criterion does not imply matching at all others |

For an owned, authorized evaluation, obtain these records from the approved release and execution systems. Source identifiers and versions should be linked to independent evidence, not inferred from a label in the output. Some provider-hosted environments may not expose lower-level library or device details. In that case, state the observable boundary and any contractual or technical limitations; do not fill the gap by guessing.

Capture only evidence necessary for the approved purpose. A replay manifest need not expose client inputs or sensitive model contents to an AI service. If an actual evaluation uses confidential artifacts, preserve their authorized references and integrity records under the applicable access rules.

## 3. Declare what "reproduced" will mean

Different purposes justify different comparison criteria. Require the criterion before examining the replay result.

| Criterion | Appropriate review question | Insufficient conclusion |
| --- | --- | --- |
| Exact representation equality | Did this specified output serialization match the earlier representation? | Both runs reached the same correct answer |
| Elementwise numerical tolerance | Are paired numerical values within the agreed bounded tolerance and valid type/range? | Different environments or hidden states were identical |
| Disposition equivalence | Did the downstream decision fall into the same approved classification under the stated rule? | Scores or intermediate values were identical |
| Evaluation statistic | Did repeat trials satisfy the predefined measured acceptance criterion on the frozen population? | Every individual prediction was the same |
| Human adjudication | Did a qualified reviewer find the claims supported by the approved source evidence? | The generated phrasing must be identical |

A tolerance definition must specify value units, representation, aggregation and handling of missing, nonfinite or invalid values. A test may predefine a combination of absolute and relative criteria; the exact method must be appropriate to the question and recorded with its implementation revision. Do not silently round displayed values or change thresholds after discovering differences. A single rounded score is a weak surrogate for output identity.

For a high-consequence workflow, a model's average metric may remain stable while one critical item changes disposition. Report those dimensions separately. [NIST AI RMF 1.0][rmf], section 5.3, emphasizes structured measurement, uncertainty, documentation and independent review in AI risk evaluation. The framework supports disciplined evaluation; it does not establish one universal replay criterion.

## 4. Documentary exercise: review fictional execution receipts

The following records are invented specifically for this article. They are not execution outputs, numerical benchmarks or observed PyTorch behavior. Assume a classroom score of 0.80 is meaningful only within the stipulated application, and the example has a predeclared absolute tolerance of 0.02 for one numeric output, plus a separate required match of the final decision.

| Record | Inputs/candidate | Environment | Stipulated score; decision |
| --- | --- | --- | --- |
| E1 | Manifest X / Model M | Framework F1, device D1, config C1 | 0.80; review |
| E2 | Manifest X / Model M | F1, D1, C1 | 0.81; review |
| E3 | Manifest X / Model M | F1, D2, C1 | 0.80; review |
| E4 | Manifest X / Model M | F1, D1, C2 | 0.81; pass |
| E5 | Manifest X / Model M | F1, device unspecified, C1 | No result supplied |

Review each pair against E1 by hand:

- E2 meets the stipulated tolerance and disposition criteria, but not exact numeric equality.
- E3 matches the displayed score and decision, yet the device identifier changed. Do not call the environments identical.
- E4 meets the numerical tolerance but not the required disposition equivalence. It is not an acceptable replay under both predefined requirements.
- E5 is not an observed match, disagreement or proof of failure. There is insufficient result and environment information for the comparison.

None of these examples proves the input and model records are authentic, the values were generated by PyTorch, or the original output was correct. An actual reviewer would need the relevant source records and the explicitly chosen comparison implementation.

Record the omitted information, uncertainty and next step: a source receipt, applicable environment record, or approved controlled reproduction. If a necessary dependency cannot be restored, preserve that limitation rather than describing the new run as the exact original.

## 5. Review actual results independently before drawing an incident conclusion

A reproduction disagreement first establishes a difference under a particular comparison. It may warrant checking changed inputs, wrong revisions, unsupported execution assumptions, errors, dependency differences or incomplete controls. Do not jump from disagreement to tampering or misconduct without independent supporting evidence. Similarly, a reproduced error is still an error.

An independently reviewed acceptance record should include:

- [ ] Candidate and frozen input identities traceable to their source records.
- [ ] Versions, devices and randomness controls recorded to the extent observable.
- [ ] Actual execution completion, result references and exceptions retained.
- [ ] Comparison criteria and handling of invalid or missing values fixed in advance.
- [ ] Per-item and aggregate results distinguished when both are relevant.
- [ ] Scope and unmeasured variation clearly stated.
- [ ] Differences retained, rather than replaced by a successful later result.

For real incident evidence, an appropriately authorized examiner should decide whether replay is possible and relevant. A controlled reproduction uses an approved isolated environment; do not execute an unknown model artifact or recreate production actions as part of this documentary exercise.

See [model bundle membership and digest validation](/writing/verify-ai-model-bundle-membership-and-digests/) for candidate identity and [holdout evidence integrity](/writing/ai-holdout-test-evidence-integrity/) for selection integrity. This method adds a third, separate proposition: execution context and qualified comparison evidence.

[torch]: https://raw.githubusercontent.com/pytorch/pytorch/v2.9.0/docs/source/notes/randomness.rst
[rmf]: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
