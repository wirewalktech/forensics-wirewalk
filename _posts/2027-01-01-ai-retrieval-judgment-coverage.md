---
title: "AI-assisted evidence search: report relevance-judgment coverage before ranking comparisons"
seo_title: "Forensic AI Retrieval Evaluation with Unjudged Results"
description: "Compute rank-five known relevance and conditional precision bounds without changing unjudged evidence into confirmed irrelevant documents."
slug: "ai-retrieval-judgment-coverage"
permalink: "/writing/ai-retrieval-judgment-coverage/"
date: "2027-01-01T17:08:00-05:00"
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: "2027-01-01T17:08:00-05:00"
version: "1.0"
doc_id: "WW-F-A-0223"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["AI-assisted security", "Evidence quality", "Tool validation", "AI evaluation"]
tools: ["Python", "TREC evaluation methodology"]
platforms: ["Cross-platform", "Linux"]
artifact_types: ["Ranked retrieval receipt", "Relevance judgment list", "Source corpus inventory"]
filesystems: []
methods: ["Known-answer comparison", "Ranking evaluation", "Coverage assessment"]
level: "Intermediate"
use_cases: ["Authorized forensic document review", "Retrieval quality assurance", "Analyst training"]
version_scope: "NIST trec_eval v9.0.8 README and P-at-cutoff measure source; CPython 3.12.16 closed binary-judgment rank-list exercise, not trec_eval execution."
execution_status: "Nine synthetic ranking checks executed twice with identical outputs. No search engine, embeddings, model, real documents or operational ranking benchmark tested."
prerequisites: ["Basic information retrieval concepts", "Authorized frozen source inventory and independent judgments", "Python 3.12 for offline exercise"]
related: ["rag-document-permissions-tenant-isolation", "ai-report-citation-resolution-and-support", "ai-abstention-coverage-evaluation", "ai-holdout-test-evidence-integrity"]
ai_pillar: "Security with AI"
series_id: "D20"
content_sha256: 7b24a5273c96995a39a8c2643c08e393cdf2811fa60884166702c5a9678a3c18
---

An AI-assisted forensic search tool proposes five records for an investigator's question. A second retrieval method proposes a different list. A quality report claims that one method is superior because more of its returned records appear in a relevance-judgment table. However, several records in the other list have never been judged.

This is a problem of evaluation coverage, not necessarily one of search quality. A relevance table is a record of review decisions for a question and an identified document or passage version. The absence of a judgment is different from an explicit assessment that the record does not support the information need. This guide works through a deliberately simple ranking comparison without a search engine, real evidence, external index or generated answer.

## 1. Identify the units and authorized corpus

A retrieval evaluation should specify what counts as a result: a document, immutable object version, paragraph, passage, image region, or other defined unit. If two results are derivatives of the same document, the project needs a duplicate or aggregation policy defined before scoring. Distinct ranks and distinct identifiers alone do not ensure distinct evidence. A previously judged document can also be revised, making a relevance label attached to an older revision inappropriate for the new rank list.

Record query or topic identity, purpose, authorized search scope, corpus revision, retrieval index and algorithm versions, filters, returned stable identities and rank order, and the separately established judgment scheme. Keep raw authorized rank lists and rejected/excluded records within scope. Record unjudgeable documents, such as an unavailable file, separately from assessed irrelevant documents if the judgment protocol supports this distinction.

Permission and ranking quality are independent. A relevant unauthorized document cannot be returned merely to improve an evaluation score. See [retrieval authorization and tenant isolation](/writing/rag-document-permissions-tenant-isolation/) for that distinct gate. Neither a relevance score nor an evaluation outcome authorizes collection or disclosure.

## 2. Define the missing-judgment model before computing a score

The authoritative [NIST trec_eval v9.0.8 precision measure source][precision] defines precision at rank cutoffs and describes its treatment of a list shorter than the chosen cutoff, with the missing positions contributing no relevance to the numerator. It establishes an identified measurement convention rather than the general completeness of a forensic document collection. The tool's [README][readme] describes the evaluation architecture and distinct relevance judgments.

For this article, choose a fixed cutoff k and a binary review decision. Define four disjoint categories across the k slots:

| Category | Meaning in this exercise |
| --- | --- |
| R | Returned identity explicitly judged relevant under the frozen scope |
| N | Returned identity explicitly judged not relevant |
| U | Returned identity without a definitive relevance judgment |
| E | Unfilled slot because the returned list is shorter than k |

The categories sum to k. The conventional known-relevant proportion using a fixed denominator is R/k. For this narrow setup, a conditional lower bound on the actual relevance proportion of the returned slots is R/k; a corresponding upper bound is (R+U)/k. The interval assumes the documented binary judgments are correct, all missing labels could independently be relevant or irrelevant, and the empty slots contain no results. It is not a statistical confidence interval. If existing labels are wrong or the scope changes, these bounds do not survive unchanged. Judgment coverage is (R+N)/k, which accounts for the slots that were judged rather than treating empty slots as reviewed documents.

One should not substitute (R+U)/k for an observed performance score: it is a best-case possibility consistent with incomplete labels. Likewise, (R+N)/k is not retrieval recall. Recall requires knowledge of the eligible relevant population, which is not established by these top-k observations.

## 3. Run the closed rank-five exercise

Download [lab.py](/assets/labs/ai-retrieval-judgment-coverage/lab.py), [observations.txt](/assets/labs/ai-retrieval-judgment-coverage/observations.txt), [README.md](/assets/labs/ai-retrieval-judgment-coverage/README.md) and [SHA256SUMS](/assets/labs/ai-retrieval-judgment-coverage/SHA256SUMS). In a disposable local directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The synthetic rank lists consist solely of letter identifiers and a predefined binary judgment dictionary. List A returns five distinct identities with two relevant, one explicitly irrelevant and two unjudged. List B returns five distinct identities with three relevant and two explicitly irrelevant. Neither identity refers to a real document or search result.

The program prints R, N, U and E, followed by the exact fraction representing the lower bound, upper bound and judgment coverage. In two separately executed CPython 3.12.16 processes, the recording matched exactly:

```text
A (2, 1, 2, 0) 2/5 4/5 3/5
B (3, 2, 0, 0) 3/5 3/5 1
short (1, 0, 1, 3) 1/5 2/5 1/5
empty (0, 0, 0, 5) 0 0 0
unknown (0, 0, 5, 0) 0 1 0
beyond-cutoff (2, 1, 2, 0) 2/5 4/5 3/5
duplicate rejected
zero-cutoff rejected
invalid-label rejected
PASS 9 closed ranked-list checks; no search engine
```

List B has a known relevant proportion of three-fifths. List A has a lower bound of two-fifths but an upper bound of four-fifths. Because both intervals include three-fifths, this evidence does not establish which method has higher true rank-five relevance. The all-unjudged list's interval covers the entire possible scale and is uninformative without further review. The program rejects repeated identities under its deliberately no-duplicate protocol, even if duplicate entries occur beyond the cutoff; a different evaluation can define a different deduplication rule, provided the unit and ordering are explicit.

This code neither executes nor attempts to duplicate trec_eval. It measures supplemental coverage and conditional bounds using exact rational arithmetic. It does not compute ranking-discounted measures, average precision, relevance across all corpus documents, or semantic similarity. The single cutoff also cannot distinguish different orderings with the same number of relevant items among the first five slots.

## 4. Use the comparison to improve the evidence plan

For a substantive evaluation, predeclare the query sample, unit, judgment rules, cutoff, reviewer protocol and handling of missing or disputed labels. Review unjudged results from both methods in a comparably scoped, authorized pool without preferentially selecting favorable candidates. Preserve prior labels and judgment revisions; retain the reason for each revision and source reference. Blind reviewers to method identity where feasible. For larger studies, report per-topic coverage and suitable aggregations along with observed uncertainty and any sampling limitations.

If an AI system next composes a statement from a returned passage, the rank comparison is insufficient to establish the statement's accuracy. The passage must independently support the actual claim, and its revision and source authority must remain tied to the generated report. See [citation resolution and supporting evidence](/writing/ai-report-citation-resolution-and-support/). Ranking quality, source provenance and report validity are separate axes.

A narrowly supported conclusion in this exercise is that list B had greater judged coverage while the available judgments were insufficient to rank the two methods conclusively on actual precision at five. In an actual forensic review, do not describe the result as the number of relevant documents in existence, a measure of evidence completeness or a finding about a real case. Keep known negatives distinct from unexamined material.

## Primary references

- [NIST trec_eval v9.0.8 README][readme].
- [NIST trec_eval v9.0.8 precision at cutoff measure source][precision]. The local fixture implements its own coverage worksheet, not this tool.

[readme]: https://github.com/usnistgov/trec_eval/blob/v9.0.8/README
[precision]: https://github.com/usnistgov/trec_eval/blob/v9.0.8/m_P.c
