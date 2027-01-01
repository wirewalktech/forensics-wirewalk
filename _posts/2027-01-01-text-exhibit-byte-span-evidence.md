---
title: 'Reviewing text exhibits: distinguish source byte spans from normalized text
  coordinates'
seo_title: 'Text Exhibit Evidence: Byte Offsets, UTF-8 and Line Endings'
description: Map a quoted text exhibit to preserved UTF-8 bytes, distinguish newline-normalized
  coordinates and document reproducible excerpt references.
slug: text-exhibit-byte-span-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/text-exhibit-byte-span-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Documentation
- eDiscovery
- Document evidence
tools:
- Python
- SHA-256
- UTF-8
platforms:
- Cross-platform
artifact_types:
- Text records
- Exhibits
- Evidence worksheet
filesystems: []
methods:
- Source verification
- Known-answer validation
- Derivative provenance
level: Intermediate
use_cases:
- Evidence review
- Examiner training
- Litigation support
version_scope: RFC 3629 (November 2003), section 3; Python 3.12 io documentation;
  CPython 3.12.16 local classroom execution.
execution_status: Eleven closed in-memory native Python assertions passed twice with
  identical output. No legal exhibit, production records, document rendering pipeline
  or arbitrary parser assessed.
prerequisites:
- Basic UTF-8 and byte indexing
- Verified preservation copy
- Disposable local Python environment
related:
- unicode-normalization-evidence-labels
- forensic-finding-reproduction-record
- pdf-disclosure-copy-redaction-verification
- build-an-evidence-preservation-record
doc_id: WW-F-A-0194
content_sha256: d18d9af832dab651583596cbc02f3922b13cbb8d9b9186fffae3b4e276e4e39b
---

A reviewer needs to be able to find a quoted passage in the exact evidence object from which it was derived. Yet a reference such as "character 4, length 4" is ambiguous when the source bytes use UTF-8 and the presentation software has changed the line endings. This is not just a cosmetic difference. If a report's locator points to the wrong range, an independent reviewer can find a different passage even when the text printed in the report is accurate.

The remedy is not to ban text normalization. It is to distinguish the coordinates of each representation, retain the original bytes, and publish a retrievable mapping between the representations actually used. This is a technical evidence-review method, not advice about evidentiary admissibility, discovery obligations, or court exhibit formatting. Counsel should set matter-specific production and confidentiality requirements.

## Choose the coordinate system explicitly

There are several legitimate ways to refer to a portion of text.

| Coordinate | Applies to | Necessary qualifier |
|---|---|---|
| Byte offset and byte length | Exact preserved byte object | Encoding if interpreted as text, offset origin, inclusive/exclusive convention, object digest |
| Unicode code point index | A decoded string | Encoding/error policy, newline policy, index origin |
| Human-perceived character position | A grapheme segmentation of decoded text | Segmentation and applicable Unicode version |
| Line and column | A particular rendering or parser's logical lines | Line-break definition, column counting rules, transformation history |
| PDF page and bounding rectangle | A particular version of a rendered derivative | Derivative digest, page index convention, coordinate origin, rendering version |

UTF-8 uses variable-length encodings; an encoded Unicode code point can occupy one to four octets, as stated in [RFC 3629 section 3](https://www.rfc-editor.org/rfc/rfc3629.html#section-3). Consequently the number of code points in a decoded string is not generally the number of source bytes. Code point count is also not a guarantee of the number of visually perceived characters.

Line endings create a separate issue. Python's [3.12 text I/O reference](https://docs.python.org/3.12/library/io.html#io.TextIOWrapper) documents the newline policies. A text wrapper with universal newline conversion may deliver a line ending as a single LF character even though its source representation was a bare CR or CRLF sequence. The text stream's position indicator is documented separately as an opaque value, and is not a general byte offset. These are ordinary library behaviors, not evidence of tampering.

## Closed classroom exercise

Download the [script](/assets/labs/text-byte-span-review/span_review.py), [instructions](/assets/labs/text-byte-span-review/README.md), [observed output](/assets/labs/text-byte-span-review/observed-run.txt), and [manifest](/assets/labs/text-byte-span-review/SHA256SUMS) into a disposable directory. Confirm the byte hashes and inspect the source before execution.

```sh
python3 span_review.py
```

The script builds its own 12-byte UTF-8 string entirely in memory, using mixed CRLF, bare CR and LF terminations and the word café. It does not open a file or receive text from any external source. It decodes the bytes first without newline conversion, then through an in-memory text wrapper with universal newline conversion. The complete fixture is represented by these bytes:

```text
410d0a20636166c3a90d420a
```

There is an initial A, CRLF, space, the four-code-point word café, bare CR, B, and LF. The accented final character occupies two bytes in this representation. For the fixture's specifically known target word, the native byte-resolved half-open interval is [4, 9): start at offset 4 and exclude offset 9. A separate literal decode yields a code point index of 4; the newline-normalized text yields an index of 3. Those index values describe different objects.

| Observation | Actual closed-fixture result |
|---|---|
| Source byte length | 12 |
| Literal decoded code point count | 11 |
| Newline-normalized decoded count | 10 |
| Byte span [4, 9) | café |
| Native decoded word index | 4 |
| Normalized text word index | 3 |
| Treat normalized start and word count as byte coordinates | bytes for space followed by caf |
| Strict UTF-8 decode of one isolated continuation byte | Rejected |
| SHA-256 of source vs re-encoded normalized derivative | Different |

The script checks all eleven claims—including the actual byte interval, native and normalized positions, incorrect coordinate result, strict decoding rejection, and digest relations. It printed eleven passes and the two separate SHA-256 values on CPython 3.12.16 on 1 January 2027; the repeated output matched exactly. The complete recording is linked above. Neither digest is an authentication claim; each identifies the bytes seen by that hash computation.

This is a deliberately restricted fixture. It does not implement a file-to-exhibit mapping engine or discover a target word in arbitrary data. Do not generalize the chosen interval to an unknown encoding, malformed sequence, different source normalization, compressed stream, or markup fragment.

## Build a retrievable exhibit reference

Start with a lawfully acquired and verifiable source object. Preserve the complete native byte stream and identify the working copy by hash, size, and documented origin. If the object is extracted from a container or compressed stream, record that parent relationship. An offset in a decompressed text stream is an offset in the decompressed derivative, not an offset in the original container.

Select the target at the representation actually reviewed. If it was selected in a text viewer, identify that viewer's text decoding and transformation settings. Relate the selected text to a byte range only when the transformation and correspondence are known. A read-only literal decode and inspection of candidate byte ranges may support the mapping; a mere visual match is not enough when repeated text exists.

For the training exercise the following mapping is specific and checkable:

| Field | Teaching record |
|---|---|
| Source identity | 12-byte fixture; SHA-256 in the captured output |
| Native locator | Byte interval [4,9), zero-origin, half-open |
| Selection | Five bytes, UTF-8 strict decode, four code points |
| Display locator | Newline-normalized string, zero-origin code point index 3, length 4 |
| Transformation | Universal newline conversion after decoding |
| Source comparison | Strict native interval decode equals intended text |
| Limits | Single known fixture, no viewer or production exhibit validated |

If a line/column locator is also supplied, state the counting conventions alongside it. A report may retain a human-friendly line number as a navigation aid, but the byte locator and named source object are the more stable technical handle for the reviewed representation. If exact mapping is unavailable, cite the named derivative and its locator rather than asserting a native range.

## Review and exceptions

An independent reviewer should be able to obtain the same authorized source or identified derivative, compare hashes, extract the recorded range with the same boundary convention, and verify that the result matches the stated selection. For a text-only byte span, do not silently discard undecodable bytes; record the explicit decoding rule or exception and retain the original.

A repeated excerpt needs disambiguation, such as a restricted surrounding context or distinct range verified by the reviewer. If quoting context is constrained by confidentiality, document a restricted evidence reference for authorized review rather than adding unrelated content to a public exhibit. Never share actual evidence through this publication.

Where an exhibit has editorial omissions, redactions, OCR, line wrapping or format conversion, preserve the mapping as a separate derivative record. A redacted exhibit should not contain hidden native confidential bytes merely to make it self-contained. The appropriate retention and disclosure arrangement depends on the authorized workflow and counsel.

This method proves at most that a bounded selection can be reproduced from a specified byte object under a documented transformation. It does not identify a writer, certify the truth of a record, resolve authenticity disputes, or prove that omitted context is unimportant. Those are distinct questions requiring additional evidence and qualified review.

## Primary references

- [RFC 3629: UTF-8](https://www.rfc-editor.org/rfc/rfc3629.html), November 2003, section 3.
- [Python 3.12: io.TextIOWrapper and TextIOBase](https://docs.python.org/3.12/library/io.html), newline handling and stream position; version-scoped review 1 January 2027.
