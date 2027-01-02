---
title: 'AI retrieval evidence: preserve vector normalization, score semantics and
  row identity'
seo_title: 'AI Vector Retrieval Evidence: Cosine, Dot Product and Row Binding'
description: Compare cosine and raw inner-product ranking on fixed numeric rows, identify
  zero-vector ambiguity and preserve the score-to-candidate identity mapping.
slug: ai-vector-score-representation-evidence
permalink: /writing/ai-vector-score-representation-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0286
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- AI evaluation
- Evidence quality
- Tool validation
tools:
- scikit-learn
- NumPy
- Python
platforms:
- Cross-platform
artifact_types:
- Vector representation
- Similarity score
- Candidate row mapping
- Rank receipt
filesystems: []
methods:
- Known-answer validation
- Ranking review
- Representation reconciliation
level: Intermediate
use_cases:
- Authorized forensic retrieval review
- Search quality assurance
- Independent reproduction
version_scope: scikit-learn 1.8.0 cosine_similarity and Normalizer API documentation,
  native scikit-learn 1.8.0, NumPy 2.3.5 and CPython 3.12.16.
execution_status: Twelve native known-answer checks reproduced identically in two
  local processes on fixed invented two-dimensional vectors. No embedding model, document
  corpus, index, retrieval service or operational benchmark tested.
prerequisites:
- Basic vector arithmetic
- Authorized frozen evaluation scope
- Approved isolated Python environment
related:
- ai-retrieval-judgment-coverage
- ai-npy-array-representation-receipts
- rag-document-permissions-tenant-isolation
- ai-report-citation-resolution-and-support
ai_pillar: Security with AI
series_id: D20
content_sha256: 0a1f597fb22b180da40af6d764bd0266eb99ebe2295cd9c9b1b0aab116994225
---

An approved retrieval review records a candidate score of 5.0 in one report and 0.707107 in a second. Colleagues conclude that the first retrieval engine is more confident. Another review shows two candidates with identical cosine scores despite substantially different raw inner products. Yet another shows a candidate's score changing after the export is sorted for presentation.

These observations may be explained entirely by the score's mathematical definition and the identity binding of its input rows. None is a relevance judgment or a measure of model confidence by itself. This reference uses native scikit-learn computations on six invented two-coordinate rows, not an embedding model or document search. The purpose is to preserve comparable representation evidence before reviewing an authorized search result.

## 1. Define the scoring operation, not merely its displayed name

The scikit-learn 1.8.0 [cosine similarity API](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) computes similarity using the inner product divided by both vectors' Euclidean norms. Its documented relationship to the linear kernel on L2-normalized data motivates the native comparison below. The [Normalizer API](https://scikit-learn.org/1.8/modules/generated/sklearn.preprocessing.Normalizer.html) describes row-oriented scaling of nonzero samples, and expressly discusses L2 normalization and inner products.

For nonzero real vectors q and x, the two definitions considered here are raw inner product q·x and cosine (q·x)/(|q||x|). Positive scaling of x changes the raw inner product, except where the product is already zero, but not its cosine with nonzero q. These formulas describe arithmetic, not retrieval reliability. In the exercise the query is (1,0); candidate (5,5) has raw product 5 and cosine about 0.707107, while (2,0) has raw product 2 but cosine 1. The candidate prioritized by raw product is not the first candidate by cosine.

A retrieval implementation could rank by a distance (smaller is better), a similarity (larger is better), or a transformed score whose ordering and scale are chosen by its producer. A displayed name such as score or relevance is insufficient. Record the exact API method, metric configuration, pre-normalization behavior, numerical type, scaling and direction, and the version of the operation that created the saved result. Do not infer what metric was executed based on whether a number lies within 0 to 1.

## 2. Keep input state distinct from numerical equality

Mathematical cosine is undefined for a zero-norm argument. The specific native scikit-learn execution for one nonzero query and one all-zero row returned zero. It also returned zero against a nonzero row orthogonal to that query. Thus equal returned scores need not describe equivalent inputs. The zero case could reflect a deliberately empty artificial vector, while nonzero orthogonality is a property of the specified numerical representation. No claim about failure or missing real content can be made without original representation and producer evidence.

| Candidate | Raw product | Cosine returned in this run | Relevant input distinction |
| --- | ---: | ---: | --- |
| (5,5) | 5 | 0.707107 | Larger magnitude, diagonal |
| (2,0) | 2 | 1 | Positively aligned |
| (-2,0) | -2 | -1 | Opposite orientation |
| (0,0) | 0 | 0 | Zero norm; special state |
| (0,3) | 0 | 0 | Nonzero, orthogonal |
| (4,0) | 4 | 1 | Positively aligned, greater magnitude |

The worksheet uses an explicit lexical label tie-break solely for deterministic reporting. It is not a property of scikit-learn search or a claim about tie order in a vector database. Production approximate-search engines may return a subset of candidates or apply a distinct tie policy. Preserve their actual ordering and candidate-population scope rather than re-sorting a received list and calling that the original output.

## 3. Preserve the score-to-candidate correspondence

The returned row of pairwise scores has positions corresponding to the provided candidate rows. If a candidate matrix is permuted while an older ID list remains in use, numerical computations can be correct but the receipt's attribution wrong. The exercise deliberately swaps the first two candidate rows and verifies that the resulting scores do not reconcile until the known inverse permutation is applied.

An authorized review packet should therefore preserve at least the query identity and its generation context; corpus and index snapshot; exact vector-space/model and representation versions; candidate row identity and order; score function and normalization; original returned values and ranking direction; filters and candidate exclusions; and derivative transformations used in reports. Where a row's identifier or source revision is unavailable, the reviewer must not attach a score to a guessed document.

When independent reproduction uses a different floating-point type, software version or tolerance, specify why differences are expected and record the comparison rule. The displayed cosine values in this exercise are rounded to six decimal places for readability, and normalization equality is tested using NumPy's numerical closeness operation. The fixture is not a general floating-point tolerance standard and does not prescribe acceptance thresholds for approximate retrieval engines.

A similarity receipt cannot establish whether the candidate supports a proposition, nor does vector access authorize discovery of underlying material. See [retrieval authorization and tenant isolation](/writing/rag-document-permissions-tenant-isolation/) for the separate permission gate and [independent relevance judgments](/writing/ai-retrieval-judgment-coverage/) for the separate measurement of search effectiveness.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/ai-vector-score-representation/lab.py)
- [Observed output](/assets/labs/ai-vector-score-representation/observations.txt)
- [Instructions and scope](/assets/labs/ai-vector-score-representation/README.md)
- [SHA-256 manifest](/assets/labs/ai-vector-score-representation/SHA256SUMS)

Save all four files locally in an approved disposable teaching directory. Review the source and verify its listed hashes before running the supplied inert fixed fixture.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual stdout, reproduced byte-for-byte in two local processes:

```text
Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0
cosine scores in declared row order: [0.707107, 1.0, -1.0, 0.0, 0.0, 1.0]
raw inner products in declared row order: [5.0, 2.0, -2.0, 0.0, 0.0, 4.0]
raw score ranks: ['large-diagonal', 'large-aligned', 'small-aligned', 'orthogonal', 'zero', 'opposite']
cosine ranks with lexical tie break: ['large-aligned', 'small-aligned', 'large-diagonal', 'orthogonal', 'zero', 'opposite']
normed linear kernel equals cosine: True
zero remains zero after normalization: [0.0, 0.0]
zero row and nonzero orthogonal share numeric score: True
zero and orthogonal are different input states: True
positive scaling preserves aligned cosine: True
positive scaling changes aligned inner product: 2.0
permuted result differs against old row slots: True
reconcile permuted row identity: [0.707107, 1.0, -1.0, 0.0, 0.0, 1.0]
PASS 12 fixed known-answer checks
```

No service interaction, production system, case evidence or external input is involved. This is a known-answer teaching fixture, not a production validator or measured performance benchmark. Remove the disposable directory when finished; there is no operational change to roll back.


## 4. Report compatible comparisons, and mark incomparable ones

Before comparing two authorized result lists, verify that their document identities and revisions are preserved, query and metric settings are compatible, normalization and numerical representation are accounted for, and candidate pool differences are explicitly recorded. If the query itself was independently embedded using a different model, matching vector dimensions do not establish a common coordinate space. Comparing displayed scores across such representations may be unjustified even where score labels and scales look alike.

The known-answer results justify a narrow observation: raw product and cosine produced different rankings on the same six synthetic vectors; the native normalized linear kernel reproduced the cosine values within the tested tolerance; zero and orthogonal rows returned the same displayed numerical value; and swapping input positions changed score-to-row correspondence until the permutation was reconciled. They do not demonstrate that cosine is universally preferable or that the toy vectors represent real document semantics.

For review reports, retain the original score receipts with their producer-specific semantics and provide derived compatible comparisons separately. Record unreviewed or unresolved candidates. A reader should be able to identify whether an apparent ranking change is due to new evidence, candidate scope, score function, row binding or review judgment, rather than treating every change as a model-quality result.

**Source scope:** scikit-learn 1.8.0 versioned cosine_similarity and Normalizer reference pages reviewed January 1, 2027 ET. Native computations on fixed artificial arrays only; no performance, index completeness, search accuracy, model inference or real evidence examined.
