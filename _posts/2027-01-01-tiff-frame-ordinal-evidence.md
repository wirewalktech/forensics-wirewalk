---
title: 'TIFF evidence: reconcile multi-frame inventory and extracted-image ordinals'
seo_title: 'Multi-frame TIFF Forensics: Frame Inventory and Derivatives'
description: Repeat a native Pillow multi-frame TIFF exercise and distinguish a verified
  source-frame ordinal, decoded pixel observations and a single-frame disclosure derivative.
slug: tiff-frame-ordinal-evidence
permalink: /writing/tiff-frame-ordinal-evidence/
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
version: '1.0'
doc_id: WW-F-A-0266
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
- TIFF image
- Frame inventory
- Image derivative
- Exhibit locator
filesystems: []
methods:
- Ordered inventory
- Known-answer validation
- Hash verification
level: Intermediate
use_cases:
- Multi-page scan review
- Exhibit preparation
- Examiner training
version_scope: Pillow 13.0.0 TIFF multi-frame reader and writer, CPython 3.12.16,
  three generated uncompressed grayscale frames. Not a raw TIFF IFD or BigTIFF validator.
execution_status: 11 native Pillow checks executed twice with equal output; no actual
  scan, imaging device, damaged TIFF or vendor-specific format tested.
prerequisites:
- Basic image formats
- Evidence preservation
- Disposable Python environment
related:
- pdf-page-label-index-exhibit-evidence
- fits-hdu-block-coverage-evidence
- forensic-finding-reproduction-record
last_modified_at: '2027-01-01T20:07:00-05:00'
content_sha256: 8e925dd4a4520c2de8afcab0200fa945d761f315fee4929011fda133351a7708
---

A single TIFF filename can represent more than the first image a review tool displays. Multi-page document scans, imaging workflows and some scientific systems use collections of image representations. A reader who validates one displayed raster and records “image received and reviewed” may have answered only a narrow question when the required scope was the entire delivered object. Conversely, multiple frames in one file are not necessarily multiple sequential pages of a source document: the producer's organization and the intended meaning of each frame require evidence.

This educational reference concerns the frame inventory exposed by a named TIFF reader and the provenance of a derived one-frame image. It uses entirely generated gray rectangles. It is not a TIFF recovery tool, raw Image File Directory parser or approval to examine a case object. Actual media should be handled through an authorized, qualified process.

## 1. Separate object, frame and exhibit identity

Preserve the delivered TIFF bytes, digest, length and authorized acquisition or transfer record. Record any external inventory, scan-batch identifiers and statements about the scope of delivery as source claims rather than assumptions. If a handoff describes 20 pages and the provided file is named page001.tiff, neither the filename nor the stated quantity is an inventory of the represented file. Check both independently.

On a working copy, record the detected format, reader version, warnings, frame count reported by that reader and the results of explicitly selecting each advertised frame. Each item warrants a stable locator containing the source evidence ID, a zero-origin decoded frame ordinal, separate human-facing label if any, dimensions, mode, and any available, relevant frame-specific metadata. Record independently supported raw offsets only if a qualified tool actually supplies and validates them. The frame ordinal in this exercise is not an offset into the original byte stream.

A decoded raster's digest, if computed under a precisely specified normalization, would identify that chosen pixel representation. It is not interchangeable with a digest of the encoded TIFF or an embedded strip. Two equal-looking images may have different source metadata or encodings; two different frames may even contain identical decoded values. Do not deduplicate an ordered frame inventory simply because rendered appearances match.

## 2. Establish reader behavior and a negative control

The [Pillow 13.0.0 TIFF handbook](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#reading-multi-frame-tiff-images) describes frame indexing through seek and tell, with indices from zero through the reported frame count minus one. It also documents an exception on a request after the final frame. The writer section describes use of save_all and additional images for a multi-frame TIFF. These are stated behaviors of this named implementation, not a promise that any tool supports every TIFF feature.

The exercise generates a TIFF with three 12 × 9 grayscale frames. Their uniform intensities are 17, 105 and 221, respectively. It records the initially selected frame, explicitly seeks each reported index and verifies an interior sample as a known answer. It then requests index 3, which is outside the expected valid range, and expects an EOFError. This bounded negative check is important: a last-frame display by itself does not demonstrate that the tool recognized the intended frame boundary.

The test then selects source index 1 and writes a separate one-frame TIFF from the copied image. That derivative starts at index 0, not index 1, and its representative pixel has intensity 105. The derived coordinate must thus record source index 1 and destination index 0. The original encoded bytes remain unchanged.

## 3. Run the closed exercise

Download the [Python source](/assets/labs/tiff-frame-ordinal-evidence/lab.py), [README](/assets/labs/tiff-frame-ordinal-evidence/README.md), [observed run](/assets/labs/tiff-frame-ordinal-evidence/observations.txt) and [SHA-256 manifest](/assets/labs/tiff-frame-ordinal-evidence/SHA256SUMS). Compare the bundle with the manifest before execution. Use the stated local Python and Pillow versions or record your versions separately. Work in a disposable environment, with no case material or external TIFF paths. The script does not download dependencies or open arbitrary files; temporary containers exist only in memory.

```sh
python lab.py
```

Observed output excerpt:

```text
format: 'TIFF' PASS
Pillow frame count: 3 PASS
initial zero-origin ordinal: 0 PASS
initial pixel sample: 17 PASS
ordered inventory: [(0, (12, 9), 'L', 17), (1, (12, 9), 'L', 105), (2, (12, 9), 'L', 221)] PASS
out-of-range ordinal raises EOFError: True PASS
derivative frame count: 1 PASS
derivative source ordinal sample: 105 PASS
derivative starts at zero: 0 PASS
source digest unchanged: True PASS
derivative digest equals source: False PASS
```

The last False is a digest-equality comparison of derivative versus source; it confirms the expected difference, not a failure of the test. All eleven checks passed in two identical executions. This is a native library read/write test on a controlled uncompressed specimen; it is not a measured scanning, recovery or forensic-tool performance benchmark.

## 4. Construct a documented disclosure mapping

For the narrow classroom output, the review record should preserve an ordered list of three frames associated with source A. At zero-origin frame 0, the size is 12 × 9 and the test sample 17; at frame 1 the sample is 105; at frame 2, 221. The derivative B contains one decoded image, whose index is 0 and whose sample maps to source A frame 1. Its separate file digest is not expected to match the original.

If a human-facing exhibit calls the selected image “page 2,” store that label in addition to the actual source ordinal, not as a replacement for it. In a real produced collection, a page number printed on the image, a scan job's document page label, an application index and an image frame offset can all be different. A reviewer should be able to retrieve the declared source representation without guessing how the author counted. The same principle applies to multiple candidate frames with identical content.

Require an independent source inventory to reconcile claimed coverage. If the external scan job claims more captured pages than the reader exposes, record the mismatch before drawing a completeness conclusion. Possible explanations include an incomplete transfer, a producer-specific representation, an incorrect source claim, a decoder error or an unsupported feature. Do not select one explanation without supporting evidence. Preserve the exact source and unreviewed portions; do not overwrite it with a re-encoded version intended to make it easier to open.

## 5. Evidence limits and review gate

An application-readable frame count establishes only what that implementation reports for the particular bytes and settings. The lab does not test sub-IFDs, pyramidal images, unusual compression or tiling, BigTIFF, offset corruption, embedded metadata integrity, medical or scientific variants, scanner completeness, physical page order or provenance. It does not test malicious files or authorize processing untrusted media on ordinary workstations. A single representative sample is intentionally a known-answer fixture, not a method for proving complete raster equality.

For an exhibit, document separately the preserved file identity, decoded frame inventory, candidate label, exact derivative identity and mapping, errors and any approval covering the particular disclosed subset. Reproduce the test and explain why the valid derivative does not prove that all source frames were included. If a tool or version differs, retain observed discrepancies and stop short of claiming source completeness. The legal significance or disclosure scope belongs to counsel; the technical examiner should document the transformation and uncertainty.
