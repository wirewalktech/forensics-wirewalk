---
title: "AI evaluation evidence: investigate near-duplicate holdout candidates without deduplicating away the record"
seo_title: "AI Holdout Near-Duplicate Evidence and Jaccard Review"
description: "Compare exact-byte identity, normalized-token overlap, threshold sensitivity and nontransitive candidate groups in a ten-case offline teaching exercise."
slug: "ai-holdout-near-duplicate-review"
permalink: "/writing/ai-holdout-near-duplicate-review/"
date: "2027-01-01T17:08:00-05:00"
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: "2027-01-01T17:08:00-05:00"
version: "1.0"
doc_id: "WW-F-A-0224"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["AI security", "Evidence quality", "Tool validation", "AI evaluation"]
tools: ["SHA-256", "Python", "Jaccard index"]
platforms: ["Cross-platform", "Linux"]
artifact_types: ["Dataset membership manifest", "Pair candidate register", "Review decision record"]
filesystems: []
methods: ["Known-answer validation", "Pairwise similarity review", "Evidence provenance"]
level: "Intermediate"
use_cases: ["Evaluation assurance", "Training data provenance", "Analyst training"]
version_scope: "scikit-learn 1.7.2 Jaccard formulation and Python 3.12.16 closed token-set comparison; not an execution of sklearn or a semantic deduplication system."
execution_status: "Ten fictional pair and chain checks executed twice with matching outputs. No real corpora, models, deduplication pipeline, external service or benchmark tested."
prerequisites: ["Basic training/development/holdout roles", "Authorized immutable dataset inventory", "Python 3.12 for offline exercise"]
related: ["ai-holdout-test-evidence-integrity", "ai-training-dataset-lineage-release-evidence", "unicode-normalization-evidence-labels", "ai-model-card-evaluation-release-binding"]
ai_pillar: "Security of AI"
series_id: "A16"
content_sha256: 8be9ccec17958b6a74d6019fed7700d231d93be3fff4b5ad756e3e99bf693564
---

An evaluation owner reports that the training and holdout sets share no identical file hashes. An independent reviewer nevertheless observes recurring boilerplate, re-encoded text, repeated descriptions and related records. The exact-hash result may be accurate and the broader independence claim still unsupported.

The [holdout-integrity guide](/writing/ai-holdout-test-evidence-integrity/) defines independence in terms of the proposed evaluation question, partition membership and use during development. This reference covers a narrower follow-up problem: identifying candidate cross-partition content overlap using one declared similarity representation, while preserving the original records and avoiding the assumption that similarity scores prove semantic equivalence.

No actual dataset, real case evidence, defense system or proprietary model needs to be examined for the exercise. Use only existing authorized dataset artifacts in a real review. Do not acquire unknown training corpora, expose personal data or transmit evidence to an external similarity service.

## 1. Preserve exact identity and the review representation separately

A byte digest describes the identity of a specific byte sequence, computed using a specified algorithm. Depending on the dataset, different bytes can represent the same content after encoding or formatting changes. A source may also repeat short strings without sharing the same underlying observation, so equal content alone does not prove shared source or event identity. Preserve the acquisition identity, source metadata, dataset revision, partition membership and collection policy first.

To search for candidate similarity, define and document a separate representation. The classroom implementation normalizes text to Unicode NFC, casefolds, extracts Python regular-expression word tokens and forms a set of tokens. It does not preserve order, frequency, punctuation or original characters. Retain both the original byte identity and the transformed representation recipe. The [Unicode normalization evidence guide](/writing/unicode-normalization-evidence-labels/) discusses why normalization must not replace an original evidence identity.

For two nonempty token sets A and B, the Jaccard score is their intersection size divided by their union size. This general set coefficient is also described in [scikit-learn's versioned metric documentation][jaccard] in the context of label sets. The exercise applies the mathematical definition directly to fictional word sets; it invokes no sklearn function. When both sets are empty, it treats similarity as unscored, rather than defining vacuous perfect agreement. That handling is a documented exercise choice.

| Observation | How to use it |
| --- | --- |
| Equal SHA-256 | Candidate exact byte identity within the documented representation |
| Different SHA-256, equal token set | Investigate transformation and provenance; do not discard either original |
| Similar token sets | Candidate for an independently reviewed overlap decision |
| Dissimilar token sets | Not flagged by this method; other similarity or source-group methods may still matter |
| Empty or unsupported representation | Unknown under this transformation; record affected scope |

## 2. Predeclare a threshold and make its limitations visible

The synthetic workbook flags candidates at Jaccard scores of at least three-fifths. This is not a recommended universal threshold and is not learned from any corpus. Higher thresholds generally flag fewer pairs for a fixed representation and set of comparisons, potentially missing genuine overlap. Lower thresholds increase the number of candidates and often the review burden. Neither outcome establishes the false-negative or false-positive rate without an independently reviewed sample relevant to the intended independence question.

The meaning of a given score depends strongly on the representation. Changing term order leaves a token set unchanged even if order changes meaning. Very short records can differ in a single critical field and yield much lower scores. Boilerplate can inflate scores between genuinely unrelated records. Repeated terms disappear in a set. Normalization can collapse alternate forms, which may be desirable for a candidate search but inappropriate for establishing evidence identity.

In practical evaluation assurance, distinguish same source record, same underlying episode, closely related derivative, boilerplate overlap and unrelated observations. Record whatever source-level grouping rule the evaluation needs independently of the textual candidate filter. A pair can require shared grouping because it derives from the same event despite low string similarity; a different pair can be textually similar but independent of that event. A human review decision must identify the specific independence criterion.

## 3. Run a closed pair and chain exercise

Download [lab.py](/assets/labs/ai-holdout-near-duplicate-review/lab.py), [observations.txt](/assets/labs/ai-holdout-near-duplicate-review/observations.txt), [README.md](/assets/labs/ai-holdout-near-duplicate-review/README.md) and [SHA256SUMS](/assets/labs/ai-holdout-near-duplicate-review/SHA256SUMS). Run only the self-contained synthetic fixture in a disposable directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script compares nine fictional text pairs, checks against declared digest-equality and score results, and compares a tenth chain of three sets. It has no filesystem ingestion, networking or model dependency. Two CPython 3.12.16 executions matched exactly:

```text
byte-equal True 1 review
case-space False 1 review
different-order False 1 review
message-change False 1/2 not-flagged
boilerplate False 3/5 review
unicode False 1 review
different False 0 not-flagged
blank False None unscored
repeated False 1 review
chain 2/3 2/3 1/3
PASS 10 closed pair/chain checks; no real corpus
```

The different-order case demonstrates how a token set equates reordered content even though the exact bytes differ. The message-change case replaces a fictional numeric token 17 with 71; it falls below the exercise threshold. The point is not that it is necessarily independent, but that this candidate filter can fail to flag a materially important difference or related observation. In the Unicode case a composed accented character and its decomposed counterpart produce distinct byte identities but equal normalized sets.

The final test demonstrates nontransitivity. Three sets contain respectively the words alpha/bravo, alpha/bravo/charlie and bravo/charlie. The first and second score two-thirds and the second and third also score two-thirds, but the first and third score one-third. A connected component of all flagged pairs can therefore contain endpoints that do not meet the threshold with one another. Treat clustering as its own method and preserve the individual links explaining group formation. Do not present every pair in a connected component as directly similar.

## 4. Retain a cross-partition overlap decision record

A reviewable candidate register records the two stable record IDs and source references, partition membership, acquired digest, transformation version, exact score, threshold, reason selected, independent reviewer conclusion and the evaluation impact. Maintain rejected candidates and unresolved cases; discarding them erases information needed to assess thresholds. Preserve existing partition inventories and original evaluation results even when corrected groupings lead to a fresh partition.

Record the eligible comparison population, actual candidate generation strategy, exclusions, population not examined, and source/group completeness. A bounded teaching pair program cannot establish the coverage or efficiency of a production candidate search over millions of records. If approximate indexing is used, validate its candidate coverage by a method appropriate to the declared evaluation question. No performance or error rate has been measured here.

If confirmed overlap invalidates the promised independence of a reported evaluation, document the deviation and scope and commission an independent reassessment under an updated approved protocol. Do not quietly remove scores or treat a new partition as the originally tested one. An independent reviewer should be able to trace both the original and corrected evidence through the [dataset lineage record](/writing/ai-training-dataset-lineage-release-evidence/) and the exact evaluated release.

A defensible finding might identify particular cross-partition pairs as candidates under a specified representation, while recording separately whether source review confirms a violation of the declared independence rule. Absence of flagged candidates proves neither absence of semantic duplicates nor absence of prior model exposure. Use this comparison as one bounded evidence layer, not the final assertion of benchmark legitimacy.

## Primary reference and scope

- [scikit-learn 1.7 Jaccard score documentation][jaccard], mathematical set intersection/union formulation; the local implementation is a bespoke exact-fraction token-set exercise, not a scikit-learn execution.

[jaccard]: https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.jaccard_score.html
