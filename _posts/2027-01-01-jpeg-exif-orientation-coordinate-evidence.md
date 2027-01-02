---
title: 'JPEG exhibit evidence: preserve stored pixel coordinates and EXIF-oriented
  display coordinates'
seo_title: 'JPEG EXIF Orientation Evidence: Stored and Display Coordinates'
description: Reproduce a JPEG orientation transformation in Pillow and record the
  source raster, orientation tag, derivative identity and display-region mapping without
  attributing camera or user actions.
slug: jpeg-exif-orientation-coordinate-evidence
permalink: /writing/jpeg-exif-orientation-coordinate-evidence/
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
version: '1.0'
doc_id: WW-F-A-0264
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Media evidence
- File formats
- Evidence quality
tools:
- Pillow
- Python
- SHA-256
platforms:
- Cross-platform
artifact_types:
- JPEG image
- EXIF orientation
- Image derivative
- Exhibit locator
filesystems: []
methods:
- Coordinate reconciliation
- Hash verification
- Known-answer validation
level: Intermediate
use_cases:
- Digital exhibit review
- Media evidence
- Examiner training
version_scope: Pillow 13.0.0 ImageOps.exif_transpose and native JPEG/PNG decoding
  in CPython 3.12.16; one generated orientation-6 specimen, not a review of all EXIF
  or JPEG features.
execution_status: 10 native Pillow known-answer checks executed twice with identical
  output. Generated images only; no camera, case image, remote upload or attribution
  tested.
prerequisites:
- Basic raster coordinates
- Evidence preservation
- Disposable Python environment
related:
- png-chunk-inventory-evidence
- pdf-page-label-index-exhibit-evidence
- forensic-finding-reproduction-record
last_modified_at: '2027-01-01T20:07:00-05:00'
content_sha256: d5754b4eb13240a67815de58bf50c17868431cd3c5664dd75dacfd84fbc6b70d
---

A forensic exhibit's annotation may be attached to a coordinate from a rendering rather than from the stored raster. That distinction matters when someone later opens the same original in a different viewer, or compares a crop in a report with a native decoder. A screenshot of a portrait display may have been rendered from a landscape-shaped stored image with an orientation instruction; the mere difference in width and height need not establish that either object was falsified.

The narrow educational question is whether the examiner can locate the cited rectangle in both representations, and explain the transformation connecting them. Use only the generated two-color classroom image here. Do not open suspect or private photographs on a public site or use this exercise to identify a person or device. The lab does not test an actual camera or establish the provenance of a metadata tag.

## 1. Preserve the representation before rendering it

Give the received file an immutable evidence identifier and preserve the original bytes, length, digest, approved receipt and relevant source context. Record whether the supplied object came in a package, was exported by a platform, or was already a derivative. The file's extension is descriptive, not a guarantee about what is inside it. Record the decoder's detected format separately.

For an authorized work copy, document the dimensions and orientation tag as decoded by a specified library. Record decoding errors or unavailable fields rather than silently replacing them with defaults. Preserve the exact original coordinates of the dependent observation. If the interface supplies only a display-space rectangle, retain the display dimensions, renderer and any zoom, scaling, clipping or other transformations as separate review facts.

An EXIF field is a data value attached to an image representation; it is not an independent clock, investigator's notebook or verified account of the camera position. A missing value is not evidence that no rotation occurred elsewhere in the history of the object. Values from two JPEGs received under different evidence IDs cannot be merged on the basis of their filenames.

## 2. State the coordinate convention

For this closed specimen the original raster width is 48 and height 24. A left red half and right blue half identify its geometry independent of a tiny JPEG codec difference near block edges. The orientation value 6 specifies a clockwise display rotation in the tested library. The output width is 24 and height 48; red becomes the upper half and blue the lower half.

For zero-origin integer pixel centers with original width W and height H, a 90-degree clockwise rotation maps (x, y) to (H − 1 − y, x). Under the inverse map, (u, v) in the rotated raster returns to (v, H − 1 − u). This simple integer relationship assumes no resizing, padding, mirroring or interpolation beyond the orientation transform. Bounding boxes with half-open edges use edge coordinates and a different boundary convention; do not use the pixel-center formula unchanged for those edges.

As a review check, the stored position (12, 12) maps to (11, 12), which is in the upper red half. The stored position (36, 12) maps to (11, 36), which is in the lower blue half. The script checks the exact mapped coordinates and compares broad color regions rather than requiring exact RGB equality after JPEG compression.

## 3. Native library exercise

[Pillow 13.0.0's ImageOps reference](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html?highlight=image#PIL.ImageOps.exif_transpose) documents that the operation applies orientation when it requires transposition and removes the orientation instruction from the transformed result. The default non-in-place call returns a separate image. This is a library operation on a decoded object, not a write to the original evidence file.

Download the [source](/assets/labs/image-orientation-coordinate-evidence/lab.py), [README](/assets/labs/image-orientation-coordinate-evidence/README.md), [observations](/assets/labs/image-orientation-coordinate-evidence/observations.txt) and [manifest](/assets/labs/image-orientation-coordinate-evidence/SHA256SUMS) together into an isolated teaching folder. Verify their manifest with the procedure in the [file-package integrity guide](/writing/sha256-file-manifest-verification/). Use a locally available environment with the stated Pillow release. The program accepts no input paths, makes no network requests and creates the JPEG and PNG in memory.

```sh
python lab.py
```

Observed excerpt, CPython 3.12.16 and Pillow 13.0.0:

```text
stored dimensions: (48, 24) PASS
stored orientation: 6 PASS
display dimensions: (24, 48) PASS
derivative orientation absent: None PASS
source object retains orientation: 6 PASS
stored left/right: ['red', 'blue'] PASS
display top/bottom: ['red', 'blue'] PASS
derivative reopened dimensions: (24, 48) PASS
PNG digest equals original: False PASS
original unchanged: True PASS
```

The penultimate boolean is a digest-equality test: False means the PNG representation did not equal the original JPEG digest; this is the expected negative control. Ten assertions passed twice. Exact JPEG bytes can vary with encoder builds; the intended known answers are the dimensions, tags, broad color regions and within-run comparison of preserved bytes. The experiment does not claim a digest for an independently generated photograph.

## 4. Carry the result into an exhibit review

Record two evidence references, not one overwritten filename. A compact worksheet would identify the source object, digest, detected JPEG format, decoded 48 × 24 raster, orientation 6 and pixel-center coordinate convention. Then record the transformed object, its separate digest, PNG format, decoded 24 × 48 dimensions, absent orientation field as observed by the tested API and the specific source-to-display coordinate relationship. Include the exact software release and whether the report displays the original with viewer orientation applied or the transformed file.

If a reviewer points at the top of the displayed image, ask which coordinate space their statement uses. A reproducible report includes a rectangle or marker in a named representation, a mapping to the stored raster and the version of the artifact shown to the reader. If a crop was additionally resized, record both intermediate representations or the full transform; the simple rotation equation alone is insufficient.

A discrepancy between viewers should be recorded with the original digest, viewer versions, output dimensions and behavior. It may reveal a difference in metadata interpretation rather than a source alteration. Do not modify the original to make displays agree. Keep a derived image clearly marked and separately hashed. If a disputed image is needed for a report, counsel determines applicable disclosure and exhibit requirements, and a qualified examiner evaluates the actual files safely.

## 5. Limits and acceptance criteria

This fixture uses a single JPEG orientation value and a synthetic PNG derivative. It does not validate arbitrary files, malformed EXIF, embedded previews, color management, camera signatures, cropping history, scene geometry, authenticity, timestamps or JPEG recompression detection. It does not prove that a viewer will use the same transform. A matching original digest verifies byte identity under the stated comparison, not who took the photograph or how it reached the examiner.

For acceptance, reproduce the known answers, label both representations, correctly map a pixel location and explain why removal of the tag from the transformed copy is not evidence that the original lacked it. If the dimensions or selected sample differ, record the failed assertion and stop; investigate version or fixture differences before extending the conclusion. No actual image evidence should be submitted to this publication.
