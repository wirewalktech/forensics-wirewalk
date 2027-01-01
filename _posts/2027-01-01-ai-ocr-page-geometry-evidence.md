---
title: 'AI-assisted document review: preserve OCR page geometry and crop provenance'
seo_title: 'OCR Forensic Evidence: Page Geometry, Crops and Coordinate Provenance'
description: Reconcile OCR word boxes with their source image coordinates in a repeatable
  synthetic Tesseract exercise before relying on AI-assisted document review.
slug: ai-ocr-page-geometry-evidence
permalink: /writing/ai-ocr-page-geometry-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0190
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- Digital evidence
- Documentation
- Evidence quality
tools:
- Tesseract
- Python
- Pillow
platforms:
- Cross-platform
- Linux
artifact_types:
- Raster derivative
- OCR TSV
- Word bounding box
- Transformation record
filesystems: []
methods:
- Native tool validation
- Known-answer validation
- Coordinate reconciliation
- Hash verification
level: Intermediate
use_cases:
- Document examination
- Independent evidence review
- Analyst training
version_scope: Tesseract documented TSV output, local Tesseract 5.5.0 with leptonica
  1.84.1 English language data, CPython 3.12.16, Pillow 13.0.0, synthetic DejaVu Sans
  raster.
execution_status: 8 native OCR checks passed twice with byte-identical recordings
  on two generated raster inputs in one local environment. No third-party AI model,
  real document, legal finding, benchmark or OCR accuracy rate measured.
prerequisites:
- Authorized offline document copy
- Basic image-coordinate geometry
- Python and local Tesseract for exercise
related:
- ai-document-review-source-span-evidence
- pdf-disclosure-copy-redaction-verification
- forensic-finding-reproduction-record
- png-chunk-inventory-evidence
- unicode-normalization-evidence-labels
ai_pillar: Security with AI
series_id: D19
content_sha256: 310c8e6f8109341beda872611dcc43810a887f0704f873703cbd0629ca7357e5
---

A document-review system returns a passage extracted through OCR (optical character recognition), followed by a page index and an apparently precise rectangle. The reviewer opens the original page and finds that the rectangle highlights another region. The reason can be mundane: the source of the OCR word box was a cropped image created during preprocessing, not the full page image. An AI-assisted reviewer that uses that OCR text has inherited the same coordinate provenance problem.

Even if the recognized text is correct, the supporting citation may not identify the relevant region of the examined artifact. This guide covers one limited transformation, integer translation of a crop without rescaling or rotation, and a native local test on generated synthetic content. It is not a procedure for automated access to documents, nor a test of any external AI model.

## 1. Identify each evidence layer

The [Tesseract command-line documentation][tess] describes tab-separated value (TSV) output and shows hierarchical fields including page, block, paragraph, line and word numbers; left, top, width and height; confidence; and recognized text. These fields describe the OCR output, not the original document in every possible preprocessing pipeline.

OCR output is a derived representation. Page or image identity, dimensions, coordinate origin, units and transformations must be recorded before its geometry can be reconciled. Another format may express geometry differently. The Library of Congress's [ALTO structural reference][alto] describes a hierarchy with description metadata including measurement units, source-image information and processing information. This is another reason to preserve the format and units, rather than treating all returned rectangles as interchangeable. There is no ALTO parser in this exercise.

| Layer | Record to preserve | What it can support |
| --- | --- | --- |
| Source object | Exact identity, acquisition scope, page identifier/order | Which source item is under examination |
| Full-page raster | Renderer/version, options, dimensions, coordinate system, digest | Identity and scope of the raster used |
| Preprocessed image | Parent raster identity, crop/scale/orientation, output dimensions, digest | Link between derivative pixels and parent |
| OCR export | Tool/version, language data, segmentation settings, raw export digest | Which text, hierarchy and boxes the tool returned |
| Review citation | Source identity, resolved page, mapped region, text and reviewer observations | Independently checkable supporting reference |

Do not assume a source PDF page coordinate system is identical to a raster coordinate system. Rasterization can change units and origin, and source page boxes, rotation, resolution, crop and deskew can matter. If a source-to-raster mapping is unavailable, qualify any finding at the raster layer; do not claim exact original-document coordinates.

## 2. Keep geometry distinct from recognition

For this guide, the parent raster is 800 pixels wide and 400 high. It has an upper-left origin and is cropped using the half-open rectangle with left 60, top 180, right 440 and bottom 320. The resulting derivative is 380 wide and 140 high. No resizing, rotation or nonlinear preprocessing is performed.

A word box in the derivative has left x, top y, width w, height h. Under this particular transformation the corresponding parent rectangle begins at x+60, y+180 and keeps w and h unchanged. The mapped rectangle must fit inside the stated crop and the parent raster. This translation is not applicable to arbitrary review pipelines: scaling, perspective correction and rotation require their own identified mappings, and an inverse may not be simple or fully recoverable.

OCR can recognize different text or disagree about word segmentation on the full page and its crop. Do not force their word boxes to be identical as a universal acceptance rule. Text matching and coordinate reconciliation are separate questions, and the program's confidence field does not alone establish a factual text reading. An AI-generated passage or summary adds another derived layer and should retain links to the actual examined source and relevant OCR records. A reviewer needs context, not just an apparently exact rectangle.

## 3. Run the native synthetic OCR test

Download the [Python fixture](/assets/labs/ai-ocr-page-geometry-evidence/lab.py), [recorded observations](/assets/labs/ai-ocr-page-geometry-evidence/observations.txt), [README](/assets/labs/ai-ocr-page-geometry-evidence/README.md) and [checksum manifest](/assets/labs/ai-ocr-page-geometry-evidence/SHA256SUMS). The script generates both raster images in a private temporary directory and processes only those images. It accepts no user input, path argument or network resource. Do not adapt it to ingest case material.

For reproduction, use an approved local environment with CPython 3.12, Pillow, Tesseract 5.5.0 including its English language data and the DejaVu Sans font at `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`, or an equivalent isolated teaching environment with deviations explicitly recorded. The script uses local installed components; it installs or downloads nothing.

```sh
sha256sum -c SHA256SUMS
tesseract --version
python3 lab.py
```

One synthetic raster contains ALPHA and BRAVO on separate lines. The derivative crop contains only BRAVO. The fixture runs the local executable with English language selection, page segmentation mode 6 and TSV output. The script parses nonempty word rows (level 5) and preserves exact raster and TSV byte digests in the recording. It deliberately does not claim full source-document page mapping.

Two actual local runs produced the same recording, including the following word boxes. Each tuple means left, top, width, height in pixels.

```text
page word rows [('ALPHA', (101, 72, 195, 44)), ('BRAVO', (106, 221, 196, 46))]
crop word rows [('BRAVO', (46, 41, 196, 46))]
mapped words [('BRAVO', (106, 221, 196, 46))]
PASS 8 synthetic-image/TSV checks; no AI model, case, or production OCR
```

The crop-derived box's top coordinate is 41, but the mapped parent coordinate is 221. A direct reuse of 41 on the parent page would identify the upper part rather than the lower part of the synthetic raster. This happens despite a correct recognized word. In this particular run, the mapped box agrees with the full-image OCR box. That exact agreement is an observation, not an asserted universal property.

Eight explicit checks cover the full and cropped text inventories, distinct raster identity, bounds of both sets of word boxes, bounds of the mapped region, and its placement in the different halves of the parent raster. These results do not characterize OCR accuracy across language, skew, noise, fonts or actual case documents. Different libraries or trained language artifacts may produce different boxes or byte digests; identify them rather than replacing the observed output.

## 4. Reconcile a reported citation

A responsible reviewer should ask which raster and OCR derivative the citation actually used. Obtain the source identity and the exact transform record for that derivative under applicable authorization. Check that each mapping's units and dimensions match the adjacent layer. Resolve the intended region, compare the recognized text with the authorized source image, and record ambiguity or unresolved layout rather than constructing a confident replacement.

Preserve failed OCR attempts, omitted pages and clipped words when within scope, not just successful extracts. An independent reviewer needs to distinguish an empty result, an unprocessed region, an unrecognized word and an actual absence in the source. If an OCR export was generated from a disclosure derivative, that may have different content and geometry than the preserved original. The [source-span review guide](/writing/ai-document-review-source-span-evidence/) discusses separate text mapping and the [PDF disclosure guide](/writing/pdf-disclosure-copy-redaction-verification/) addresses transformation boundaries of another kind.

## 5. Report the layer at which a finding is justified

A report might state: "The recognized word was confirmed in the reviewed raster. Its supplied derivative coordinate was translated using the recorded integer crop offset and agrees with the inspected raster region. The original document's coordinate mapping was unavailable; no source-document rectangle is asserted." This is an illustrative reporting pattern.

Do not present an OCR snippet or AI-assigned citation as independently verified until the actual supporting region is examined using the authorized source and transformation record. Reviewers should preserve original and derivative copies separately; no alteration of evidence or new collection from production is needed to repeat the classroom exercise. A version-specific result is strongest when the parent image, preprocessing operations, export and independent review can be independently reconstructed within their known scope.

## References

- [Tesseract documentation, command-line usage and TSV output][tess].
- [Library of Congress, ALTO Technical Metadata for OCR, structure overview][alto].

[tess]: https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html
[alto]: https://www.loc.gov/standards/alto/techcenter/structure.html
