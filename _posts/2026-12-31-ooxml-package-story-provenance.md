---
title: "Word document evidence: distinguish the OOXML package, its parts and the visible story"
seo_title: "OOXML Document Forensics: Package and Story Provenance"
description: "Review a Word OOXML package by separating original bytes, part digests, main-story text, headers and relationship context; repeat a closed synthetic ZIP exercise."
slug: ooxml-package-story-provenance
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0090
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ooxml-package-story-provenance/
content_type: Technical Guides
format: Reproducible lab
topics: [Evidence quality, Evidence preservation, Document evidence, eDiscovery]
tools: [Python, ZIP]
platforms: [Cross-platform]
artifact_types: [OOXML package, ZIP entry, XML part, Relationship part, Extracted text]
filesystems: []
methods: [Package inventory, SHA-256 verification, Derivative comparison, Known-answer validation]
level: Beginner
use_cases: [Examiner training, Evidence interpretation, eDiscovery]
version_scope: "Microsoft Open XML SDK documentation on package and WordprocessingML structure (ISO/IEC 29500 references); Python 3.12 zipfile and ElementTree API. Reviewed December 31, 2026. Local CPython 3.12.16; not a Word or schema-conformance test."
execution_status: "Two local CPython executions reproduced seven known answers using three generated, memory-only teaching ZIP packages. No Word application, real document, signature, macro, external relation or client material was examined."
prerequisites: [Evidence preservation foundations, Basic understanding of ZIP files, Python 3 for the closed exercise]
related: [build-an-evidence-preservation-record, sha256-file-manifest-verification, email-mime-attachment-integrity, sqlite-wal-evidence-scope]
content_sha256: c8ddbf105670346f09997f1cb10021162b71ad585ff596bb1d6315fa43499ad0
---

An exported document's extracted body text may be unchanged even though a header has changed. Likewise, two files with identical decompressed member bytes may have different whole-file hashes because their container metadata differs. Neither observation proves that a document was forged or that a specific person made an edit. It establishes a precise difference between representations that should be documented before interpretation.

Microsoft's [Open XML package overview](https://learn.microsoft.com/en-us/office/open-xml/general/how-to-create-a-package) describes a document as a package whose parts are connected through relationships. The [WordprocessingML structure reference](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document) identifies the main document story separately from other possible stories such as headers, footers, comments and footnotes. This reference explains how to preserve the received package and document the limitations of a narrower extracted view. It is educational, not a complete Office parser or legal conclusion.

## Four layers that should not be conflated

| Layer | Record to retain | What a match supports |
|---|---|---|
| Received package | Original byte count, hash, source and transfer record | Byte equality with a specified copy |
| Member inventory | Part name, entry identity, size, member digest and inventory method | Equality for the defined set of decompressed member bytes |
| Relationship context | Relationship source, ID, target and declared mode | A documented reference in the package, subject to validation |
| Extracted story | Story location, extraction method, text and lineage | Equality of the extracted representation under those settings |

A package inventory is a useful intermediate representation, but not a substitute for the original. A text search can be meaningful for a declared story, parser and question; it is not a complete document comparison. A rendering may depend on application behavior, fonts, settings and layout. It is a separate derivative again. Preserve provenance for each result rather than reporting these three outputs as one object.

## Establish the receiving boundary

Begin with a closed, authorized receipt. Document the assigned evidence ID, transfer method, received representation, file size and hash. Distinguish an original received byte stream from a copy that was downloaded through an application, converted from another format, or exported from a case-management system. Keep the preserved file unchanged and perform analysis on a verified working copy.

Do not open unknown evidence in an ordinary Office session simply to see what it displays. A package may contain unexpected content, relationships, linked material or active functionality. An approved examination environment should enforce isolation, disable unnecessary network access, prohibit automatic execution and have resource limits. Do not retrieve external relationship destinations. No procedure here authorizes inspecting someone else's documents or opening case material in a public tool.

Inventory the package in the approved environment with a version-qualified parser. Retain the initial list of entries before applying any inclusion filter. A defensible inventory must specify how it treats duplicate entry names, mismatched metadata, unexpected paths, unsupported compression, encrypted members and size limits. If an interpretation depends on successful parsing, record errors as errors rather than silently ignoring affected entries.

The Python [zipfile documentation](https://docs.python.org/3.12/library/zipfile.html) distinguishes listing entry information with `infolist()` from reading a file in an archive; the returned ZipInfo objects describe individual members. Its CRC checks are useful for format-level error detection but are not cryptographic proof of authenticity. The lab below deliberately handles known, small, self-generated fixtures only. It is not a general archive intake procedure.

## Compare identical stories using separate package digests

Three synthetic packages are generated entirely in memory. A and B have the same main story, but a changed header. C repeats A's member bytes while changing the ZIP entry timestamps. All three have five parts, with a minimal illustrative package relationship and header reference. They are format-shaped teaching specimens; no Word rendering, OOXML schema validity or digital signature is established.

| Specimen | Main story | Header story | ZIP entry metadata |
|---|---|---|---|
| A | Training note | Draft A | Assigned year 2024 |
| B | Training note | Draft B | Assigned year 2024 |
| C | Training note | Draft A | Assigned year 2025 |

The dates are assigned fixture values, not observations of file creation or modification. In particular, neither ZIP entry time nor embedded author or date properties independently establishes who wrote or edited a document.

Download [the closed lab script](/assets/labs/ooxml-package-review/package-review.py), [instructions](/assets/labs/ooxml-package-review/README.md) and [recorded run](/assets/labs/ooxml-package-review/results.txt). Use a fresh unprivileged training directory and a local Python installation. The code accepts no input files, generates only predetermined bytes, does not extract members onto disk and makes no network requests.

```sh
python3 package-review.py
```

The following output was actually captured on CPython 3.12.16 and independently repeated in a second process. Both transcripts matched byte-for-byte.

```text
PASS: same main story in A and B
PASS: header story changed
PASS: only header member digest changed
PASS: whole archive digest changed with different header
PASS: all member digests equal after ZIP metadata change
PASS: whole archive digest changed with ZIP metadata
PASS: all ZIP CRC checks passed
7/7 known-answer checks passed
```

For A and B the main XML bytes are identical as well as the extracted text, while the header bytes differ. A report based only on the main story would miss the difference. For A and C, all five member digests match, but the package hashes differ. The exercise therefore supplies two counterexamples to a simplistic assumption that matching extracted content means matching documents.

The checks are intentionally narrow. They do not establish how Word would render a document, whether a package is standards-conforming, whether a ZIP structure is valid under every parser, whether a signature is valid, or whether a real document has been altered. The sample code is not hardened for arbitrary archives; resource ceilings, malformed input handling, duplicate-name handling, XML security review, parser cross-checking and an independent test corpus are needed for any real analysis tool.

## Interpret a real comparison without overclaiming

In a separately authorized examination, a package hash mismatch warrants identifying the representation boundary. Determine whether the difference is present in the received material or appeared during export or transformation. Compare defined member identities rather than treating a count as proof of equal membership. Record relationship metadata without dereferencing external targets. Document whether the extraction included all relevant stories or just an explicitly selected subset.

If the question concerns visible content, an independently qualified rendering may be warranted. Preserve the exact application version and output settings; consider that even identical text values may occupy different locations or render differently. If the question concerns editing history or attribution, corroborating version history, reliably collected application records and testimony may be necessary. None is supplied by this synthetic lab.

A written comparison should avoid a broad statement such as "the files are identical" when the actual test compared only text from one part. A more defensible statement is, "The main-story extraction from the two supplied working copies matched under the recorded procedure; whole package hashes differed and the header part digest also differed. No conclusion regarding origin, editing sequence, author or admissibility follows from those differences alone."

## Acceptance and handoff worksheet

For a fictional review request, fill in the following before another examiner repeats it.

- Received evidence identities, hash algorithm, byte counts and original-copy relationship.
- Working-copy identity and verification record; software and configuration used to enumerate members.
- Explicit selected part set, duplicate or unreadable entries, and any relationships excluded from the review.
- Separate package, part and extracted-text results; exact scope of any comparison, including exceptions.
- Source-linked conclusion, independent reviewer and unresolved issues.

Check that the reported results can be recreated without using any confidential input or transmitting a document to an external service. A second reader should identify exactly which representation matched and which did not. For consequential matters, qualified examiners and counsel should determine the scope, review and applicable legal requirements. This exercise provides neither an authenticity certificate nor an admission decision.
