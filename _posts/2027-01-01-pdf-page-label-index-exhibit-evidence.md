---
title: "PDF exhibit evidence: reconcile page indexes, display labels and visible pagination"
seo_title: "PDF Exhibit Forensics: Page Labels, Indexes and Citation Scope"
description: "Distinguish physical PDF page order, viewer labels and printed pagination; reproduce an eleven-check pypdf lab and document defensible exhibit citations."
slug: pdf-page-label-index-exhibit-evidence
permalink: /writing/pdf-page-label-index-exhibit-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0225
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics: [Evidence quality, Document evidence, Reporting, eDiscovery]
tools: [pypdf, Python, PDF]
platforms: [Cross-platform]
artifact_types: [PDF page tree, Page label, Exhibit citation, Derivative document]
filesystems: []
methods: [Coordinate reconciliation, Known-answer testing, Document identity]
level: Intermediate
use_cases: [Exhibit citation review, Authorized document examination, Examiner training]
version_scope: "pypdf 6.21.4 API; CPython 3.12.16 synthetic in-memory PDF exercise."
execution_status: "Eleven native pypdf known-answer checks executed twice; no viewer rendering, real exhibit, scanned evidence, damaged file, or digital signature analysis."
prerequisites: [Preserved synthetic document, Evidence preservation record, Basic Python]
related: [pdf-disclosure-copy-redaction-verification, forensic-finding-reproduction-record, ai-ocr-page-geometry-evidence, text-exhibit-byte-span-evidence]
content_sha256: 7427fba39479df57fdf7b2a152cd0344b4a4a2321114c52ff96934fb4e14256b
---

A reviewer receives a PDF reference to page “Exhibit-1.” The document viewer can jump to a page with that label, but the reference does not uniquely identify the page. In one controlled five-page document below, two distinct physical pages have that exact label. A reviewer who records only the display label may reproduce a different location from the one selected by the first examiner.

The core problem is coordinate identity. This guide concerns already preserved authorized documents, or wholly synthetic teaching documents. It does not make a legal determination about exhibit sufficiency or recommend changing an evidence document.

## Three pagination systems

A PDF document can have a sequence of page objects, optional labels associated with ranges in that sequence, and visible numbers or Bates identifiers drawn in its page content. These need not align.

| Coordinate | Example | What it identifies |
| --- | --- | --- |
| Zero-based physical position | index 2 | Third page when enumerated in this parsed document |
| One-based ordinal | page 3 of 5 | Same position expressed for a human reader |
| PDF logical page label | Exhibit-1 | Label assigned to a range in the document; not necessarily unique |
| Visible pagination | Appendix 17 | A displayed mark, verified by examining a particular rendered page |
| External document identifier | teaching exhibit A v1 | Identity within the evidence register, bound to the retained bytes |

The version-specific [pypdf PdfReader API](https://pypdf.readthedocs.io/en/6.21.4/modules/PdfReader.html) exposes pages and page labels. Its [PdfWriter documentation](https://pypdf.readthedocs.io/en/6.21.4/modules/PdfWriter.html) describes range labeling using zero-based positions, numbering styles, starting values and prefixes. The pinned [reader source](https://github.com/py-pdf/pypdf/blob/6.21.4/pypdf/_reader.py) and [writer source](https://github.com/py-pdf/pypdf/blob/6.21.4/pypdf/_writer.py) are also available for version review. Those are parser/writer semantics, not rules governing how a particular third-party viewer displays its page bar. If the PDF has no label ranges, pypdf's decimal fallback should not be confused with a label explicitly stored by the producer.

A footer rendered on a page might say "3" while its logical label is "i", its one-based physical position is 2, and a production identifier references a separate family. A scanner can capture a preprinted identifier as page imagery. An OCR-derived version may extract that mark incorrectly or not at all. Neither a page label nor text extraction proves the visible mark.

## Reconcile a reference without changing the source

1. Identify the exact document version and establish its acquired byte length and SHA-256 in the preservation record. Confirm the working derivative is the intended copy. Do not apply a page-label correction to the preserved object.
2. Enumerate physical page order with a versioned reader and record any parser errors or recovery warnings. Record whether labels were present in the PDF rather than assuming that fallback strings were producer labels.
3. Record all positions matching the requested label. Treat zero matches as an unresolved reference; treat multiple matches as an ambiguous reference. Do not choose the first by default.
4. For the selected candidate position, document the location of the content supporting the finding. If the question concerns a printed identifier or text visible to a reader, independently render the authorized working copy in a controlled environment. Record the rendering tool/version, page ordinal, view, and relevant coordinates or excerpt. A document with forms, annotations or optional layers may appear differently under different viewer settings.
5. Retain the relationship between the source and any derivative, including any pages omitted or reordered. The same ordinal within a split or reassembled PDF can identify different content.

A robust location record includes a document evidence ID, digest, physical position, total parsed pages, observed logical label, separately verified visible mark if applicable, and an exact page-region description. The hash identifies the acquired representation; it does not establish the truth of the page's claims, authorship, or that the source is the only available representation.

## Native teaching lab: two copies of the same label

The exercise creates two blank five-page PDFs in memory using pypdf 6.21.4. One contains multiple label ranges, including a repeated label; one contains no explicit labels. Distinct integer page widths are deliberately embedded as inert page markers. They allow the exercise to distinguish positions without falsely claiming a visual rendering or printed pagination.

Download the closed [exercise instructions](/assets/labs/pdf-page-label-reconciliation/README.md), [Python script](/assets/labs/pdf-page-label-reconciliation/check.py), [recorded results](/assets/labs/pdf-page-label-reconciliation/results.txt), and [integrity manifest](/assets/labs/pdf-page-label-reconciliation/SHA256SUMS). Use a disposable offline directory with the pinned dependency already installed. Verify the downloaded files against the manifest, execute the script, and compare the output. No real or arbitrary input documents are accepted.

```shell
python check.py
sha256sum -c SHA256SUMS
```

Selected actual output (CPython 3.12.16, pypdf 6.21.4; the full recorded output is linked):

```text
0 | 1 | i | 300
1 | 2 | ii | 301
2 | 3 | Exhibit-1 | 302
3 | 4 | Appendix | 303
4 | 5 | Exhibit-1 | 304
PASS ambiguous label
PASS absent label
PASS fallback decimal numbering
PASS different document hashes
11/11 passed
```

The columns are zero-based index, one-based ordinal, label, and marker width. The two references for Exhibit-1 resolve to physical indexes 2 and 4. Their distinct markers demonstrate that these are different positions within the same document. The unlabelled variant has the same five marker widths in the same order, but the byte digests differ and pypdf returns one-based decimal labels. This is a controlled demonstration that a page count and a shared marker sequence do not establish file identity.

The checks were repeated with identical output. They do not exercise damaged page trees, encryption, nested forms, renderer preferences, scan OCR or PDF signatures. The exercise establishes the behavior of these generated documents in this exact library version, not forensic validation of pypdf on arbitrary inputs.

## Examiner handoff worksheet

Use three fields for every proposed reference: **requested coordinate**, **resolved coordinate and content**, **unresolved conditions**. For the teaching document, a reference to “Exhibit-1” alone remains ambiguous. A reference to the third physical page, hash-identified document, label Exhibit-1, marker 302, is reproducible by the checks. A reference to a visible footer cannot be verified by this blank-page exercise at all.

When producing a revised citation index, preserve both the request and its resolution. Do not replace an ambiguous reference with one chosen by inference. If a derivative's pagination changes, make the mapping explicit and record omitted, added or rearranged pages. Refer questions about legally sufficient identification or exhibit use to qualified counsel; this is an educational reproducibility method, not a statement on admissibility.

For related practices, see [finding-level derivation records](/writing/forensic-finding-reproduction-record/), [PDF disclosure-copy verification](/writing/pdf-disclosure-copy-redaction-verification/), and [OCR page-coordinate provenance](/writing/ai-ocr-page-geometry-evidence/).
