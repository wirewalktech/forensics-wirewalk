---
title: "AI-assisted document evidence: review OCR confidence thresholds against known word errors"
seo_title: "OCR Confidence and Word Error Evidence for AI Document Review"
description: "Separate score thresholds, coverage, confirmed errors and human source review using ten reproducible fictional OCR word-row checks."
slug: "ai-ocr-confidence-review"
permalink: "/writing/ai-ocr-confidence-review/"
date: "2027-01-01T17:08:00-05:00"
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: "2027-01-01T17:08:00-05:00"
version: "1.0"
doc_id: "WW-F-A-0222"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
content_type: "Research & Evidence Methods"
format: "Reproducible lab"
topics: ["AI-assisted security", "Evidence quality", "Tool validation", "Digital evidence"]
tools: ["Tesseract", "Python", "Evidence worksheet"]
platforms: ["Cross-platform", "Linux"]
artifact_types: ["OCR TSV", "Word-level confidence", "Source review record"]
filesystems: []
methods: ["Known-answer comparison", "Threshold sensitivity review", "Coverage reconciliation"]
level: "Intermediate"
use_cases: ["Document examination", "AI-assisted evidence review", "Analyst training"]
version_scope: "Tesseract 5.5.0 API header and project TSV documentation reviewed January 1, 2027; CPython 3.12.16 fictional word scores."
execution_status: "Ten closed checks executed twice with byte-identical output; no OCR engine run, model evaluated, real document processed or accuracy benchmark claimed."
prerequisites: ["Authorized source images and OCR derivative", "Basic tabular data and fractions", "Python 3.12 for offline exercise"]
related: ["ai-ocr-page-geometry-evidence", "ai-document-review-source-span-evidence", "ai-report-citation-resolution-and-support", "ai-abstention-coverage-evaluation"]
ai_pillar: "Security with AI"
series_id: "D19"
content_sha256: 7cb70fba691aaa42fb1d5e063cb6e6b32103d45a7f620b57a3be3c41631d7797
---

A document-review program transcribes a date or a transaction amount from an image. Its word-level confidence is high, and an AI assistant repeats the transcription in a polished summary. Neither the OCR score nor the fluency of the summary establishes the actual source reading. Conversely, a low confidence value does not prove that the recognized word is wrong.

A responsible evidence review treats confidence as an engine- and context-specific signal. The source image, exact region, OCR derivative, original recognition result, candidate correction, and review decision are separately attributable evidence objects. This guide develops an explicit threshold and coverage worksheet, using fictional word rows rather than real OCR outputs.

## 1. Interpret the score in its actual extraction format

The [Tesseract 5.5.0 API header][api] documents word confidences and mean-text confidence on a scale from zero to 100. The project's [TSV output documentation][tsv] shows multiple hierarchy levels with separate fields for a region's location, text and confidence. In the documented sample, structural rows have level values one through four and a confidence of minus one, whereas level-five word rows contain recognized text and nonnegative confidence values. Do not include structural placeholders in an ordinary word-confidence average.

This is documentation of one engine and output form. Some other formats use different ranges, confidence definitions and conventions for structural or unavailable values. Do not convert a confidence of 97 into a 97% empirically verified chance that a particular word is correct merely by dividing by 100. That interpretation would require relevant calibration evidence and a defined population and correctness measure, independent of the observed score.

Start by separating observation and evaluation.

| Record | Review question |
| --- | --- |
| Authorized source and region | Is the word present, legible, and actually within the identified image region? |
| OCR derivative identity | Which image, transform, page, segmentation and exact model/language artifacts were used? |
| Output row | Which raw text, hierarchy identifiers, box coordinates and confidence were observed? |
| Human comparison | What is the independently observed reading and what ambiguity remains? |
| Correction or action | Was anything revised, withheld or escalated, and under what policy? |

The [OCR geometry reference](/writing/ai-ocr-page-geometry-evidence/) treats a different issue: recovering an image region after preprocessing. Confidence analysis starts only after region identity and source scope are supportable. It must not be used to excuse a wrong coordinate mapping.

## 2. Define a threshold policy and its denominator

Suppose a review workflow routes words below a threshold to a human reviewer and flags missing or unscored results separately. For this exercise, a reference inventory contains eight fictional word positions. A score at or above the chosen threshold is selected into a simulated shortcut route; there is no permission to release or rely on any such word in actual evidence.

Count accepted-candidate positions across the full reference inventory to obtain **coverage**. Compute the proportion of correct words only among accepted candidates to get **conditional exact-match accuracy**, provided the reference readings have been independently established. If there are no accepted candidates, that conditional proportion is undefined rather than zero or one. The two quantities answer different questions. A stricter threshold can reduce coverage without ensuring that correctness among the remaining words improves on a small sample.

An output-only inventory can omit unreadable, clipped or unrecognized words and systematically remove difficult evidence from the denominator. When validating a bounded sample, establish the reference inventory independently from the source region, preserve omitted positions, and decide how to treat genuinely ambiguous readings. If a page cannot be enumerated, record unknown scope instead of constructing a complete denominator from the engine's return.

## 3. Compare two score thresholds against known answers

Download [lab.py](/assets/labs/ai-ocr-confidence-review/lab.py), [observations.txt](/assets/labs/ai-ocr-confidence-review/observations.txt), [README.md](/assets/labs/ai-ocr-confidence-review/README.md) and [SHA256SUMS](/assets/labs/ai-ocr-confidence-review/SHA256SUMS). The code contains eight invented words and scores, including a high-confidence numeric transposition and an unrecognized word. It never opens an image or loads an OCR program.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

A separate five-row fictional hierarchy fixture checks that only a nonempty, scored level-five word is counted. The first four counts in a threshold row are the number of automatically selected fictional positions, correctly recognized positions within that group, valid scored positions routed for review, and unscored or omitted positions. These are closed workbook categories, not a universal OCR orchestration protocol.

Two local CPython 3.12.16 executions produced identical observations:

```text
threshold80 (4, 3, 2, 2)
threshold95 (2, 1, 4, 2)
threshold100 (0, 0, 6, 2)
threshold0 (6, 4, 0, 2)
coverage80 1/2
accuracy80 3/4
coverage95 1/4
accuracy95 1/2
scored-word-count 1
high-score-wrong True
PASS 10 fictional word-row cases; no OCR engine
```

At threshold 80, four of eight reference positions are chosen, with three correct. At threshold 95, only two are chosen and one is incorrect. The invented score of 98 assigned to the incorrect reading 71 rather than 17 remains above either threshold. The result deliberately demonstrates that the numerical threshold does not prove accuracy; it says nothing about how common this failure would be for Tesseract, another OCR engine or a real scanned document.

The comparison uses exact string equality as its correctness rule. A real project might distinguish character error rate, word error rate, field-specific exact matching or equivalence under a declared normalization rule. The rule must reflect the question: a one-character error in an account number or date can change the supported conclusion even if the surrounding passage is legible. Do not remove meaningful characters in the name of a more permissive error measure.

## 4. Preserve and independently review critical fields

Before relying on extracted material in a forensic report, identify fields that require independent source verification regardless of score: dates, decimal positions, monetary amounts, negative statements, identity labels and other material terms. Whether a human can independently confirm them depends on lawful access and source condition. If the source is ambiguous, preserve the uncertainty and alternatives rather than resolving it with a language model's likely completion.

Separate raw OCR from corrections. Do not overwrite the original transcription when the reviewer changes a digit; preserve the candidate recognition, source locator, independent finding, reason and revision. An AI-generated summary may consume an OCR derivative with known unresolved recognition issues. Pass the relevant uncertainty into the review and check whether the report's citations genuinely support the conclusions, as described in [claim and citation review](/writing/ai-report-citation-resolution-and-support/).

For a threshold acceptance study, document the exact engine/language artifact and corpus scope, score version, preprocessing, reference-label independence, selected threshold, subgroup coverage, error costs and uncertainty. A threshold selected after inspecting the final sample needs new independent evaluation before it is used to support a generalization claim. The synthetic example has no such deployment relevance.

A report may be justified in stating that a word reading was independently confirmed at the identified source region. If only the OCR score was available, a narrower statement should identify the extracted text as an unverified OCR result. These are different conclusions even if the recognized strings appear identical.

## Primary references and scope

- [Tesseract 5.5.0 BaseAPI header][api], confidence accessors.
- [Tesseract command-line usage][tsv], TSV hierarchy and field examples. Reviewed January 1, 2027. No engine or native OCR was tested by this fixture.

[api]: https://github.com/tesseract-ocr/tesseract/blob/5.5.0/include/tesseract/baseapi.h
[tsv]: https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html#tsv-output
