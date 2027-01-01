---
title: 'Unicode filename evidence: preserve original labels before normalized comparison'
seo_title: 'Unicode Filename Forensics: NFC, NFD and Evidence Label Integrity'
description: Use a controlled Python lab to distinguish raw UTF-8 filename labels
  from normalized comparison keys, retain exhibit identity and document collisions.
slug: unicode-normalization-evidence-labels
date: '2027-01-01T13:11:03-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:11:03-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/unicode-normalization-evidence-labels/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Documentation
- Filesystems
tools:
- Python
- Unicode
platforms:
- Cross-platform
artifact_types:
- Filename labels
- Evidence worksheet
- Text export
filesystems: []
methods:
- Known-answer validation
- Source verification
- Representation comparison
level: Intermediate
use_cases:
- Evidence review
- Examiner training
- Litigation support
version_scope: Unicode 15.0.0 UAX 15 revision 53 (2022-08-17); Python 3.12 documentation;
  local CPython 3.12.16, UCD 15.0.0.
execution_status: Ten synthetic known-answer checks passed twice with byte-identical
  recordings. No filesystem, archive, browser, evidence platform, client data or case
  tested.
prerequisites:
- Evidence preservation fundamentals
- Basic Python and character encoding
- Disposable local teaching environment
related:
- sha256-file-manifest-verification
- json-object-member-evidence
- tar-member-order-and-duplicate-name-evidence
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
doc_id: WW-F-A-0166
content_sha256: 6092bc1921ba60a6cf9214dc6ef956c04632306893f11c7ceb2bc87d94c388ca
---

A filename from a file listing, archive manifest, review application or eDiscovery export is a label, not a sufficient identifier for an exhibit. Two labels may appear identical in a user interface but consist of different encoded character sequences. Conversely, an examiner may deliberately use a normalized representation to find possible matches across systems. Problems arise when the comparison representation replaces the received label or becomes a unique identifier in a database.

This reference isolates one specific source of representation change: Unicode normalization. It does not attempt to reproduce the name-handling rules of any particular filesystem or export product. The laboratory is entirely in memory and uses invented exhibit identifiers and labels. There is no need to access an actual device, directory, archive or account.

## Define the comparison before interpreting its output

[Unicode Standard Annex #15, revision 53](https://www.unicode.org/reports/tr15/tr15-53.html), for Unicode 15.0.0, distinguishes canonical equivalence from compatibility equivalence. Canonical decomposition (NFD) and canonical composition after decomposition (NFC) can put canonically equivalent strings into a common form. NFKD and NFKC use compatibility decomposition as well, potentially removing distinctions meaningful to the source context. A compatibility mapping might, for example, turn a circled digit into an ordinary digit. It does not follow that the two original labels identified the same exhibit.

| Comparison key | Appropriate question | Unsafe conclusion |
| --- | --- | --- |
| Original recorded sequence | Were these particular representations equal? | They must identify the same file. |
| NFC or NFD | Are the decoded strings canonically equivalent? | One source record can be deleted. |
| NFKC or NFKD | Do the strings match after the chosen compatibility transformation? | The distinctions had no evidentiary significance. |
| NFC followed by case folding | Do they match under this specifically defined search key? | A particular filesystem uses this exact collation rule. |

Case folding is a separate transformation, not one of the four normalization forms. None of the listed keys alone proves equivalence of underlying file objects, file contents, archive member occurrences, ownership, or activity. A review system should not assume that a normalized name is a stable key unless it has separately established that property for that data model.

## Preserve source, representation and identity separately

On a lawful examination of authorized evidence, preserve the native source object and its documented acquisition provenance. If working from a received export, record the export's encoding, format, generating software and version, and whether earlier transformations occurred. If the output does not include native name bytes, state that limitation; do not reconstruct bytes from displayed text and label them native metadata.

For each row in a working index, retain the parent evidence ID, original source record identifier or occurrence locator, received label, its representation and encoding, and any independently collected object or content identifiers. Use a stable examination-assigned ID even when multiple records share a label. Preserve the received export or source copy separately, with the relevant integrity manifest. Derived fields can then include the comparison algorithm and version, normalized key, and group membership. Keep the group as a one-to-many mapping to the original record IDs.

A digest of a label encoded as UTF-8 is a digest of that label representation; it is not a digest of the file contents. If the label was decoded from a different encoding or supplied only as text, its re-encoded UTF-8 digest must not be equated with a native filename digest. Failed or ambiguous decoding deserves its own reported status rather than replacement with guessed text.

For review or handoff, display an escaped code-point or hexadecimal representation beside visually ambiguous names. The glyphs shown by a font are not a substitute for the recorded sequence. Even matching raw names can occur in different source objects or directory contexts; do not join exhibits solely on a name match.

## Closed laboratory: eight labels, ten checks

The [Python 3.12 Unicode database documentation](https://docs.python.org/3.12/library/unicodedata.html) describes the normalization interface and identifies the Unicode database for the 3.12 series as version 15.0.0. The laboratory was executed locally using CPython 3.12.16 with its reported UCD 15.0.0. It tests three kinds of deliberately chosen pairs plus two identical labels bearing distinct exhibit IDs.

| Exhibit pair | Distinction introduced |
| --- | --- |
| E01, E02 | Composed versus decomposed accented character |
| E03, E04 | Circled digit versus plain decimal digit |
| E05, E06 | Uppercase versus lowercase letter |
| E07, E08 | Identical labels on distinct exhibit identifiers |

Download [lab.py](/assets/labs/unicode-filename-normalization/lab.py), the [README](/assets/labs/unicode-filename-normalization/README.md), [recorded execution](/assets/labs/unicode-filename-normalization/observations.txt), and [checksum manifest](/assets/labs/unicode-filename-normalization/SHA256SUMS) to an empty disposable classroom directory. Review the source first; the script contains literal invented labels and computes their UTF-8 encodings and hashes. It reads no evidence files, performs no directory traversal and requires no network or additional packages.

Run from the directory that contains the downloaded files:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

On a platform without that checksum utility, use a locally available SHA-256 implementation to compare each of the three named files with the supplied manifest. Preserve the downloaded original files and the actual execution record. On a changed Python/UCD version, note the version difference rather than representing the reproduction as the same runtime.

The following lines are from the recorded execution (the full recording includes all eight concrete UTF-8 hexadecimal values and hashes):

```text
Python 3.12.16; UCD 15.0.0
PASS distinct UTF-8 hashes for canonical equivalents: true
PASS NFC equates composed/decomposed: true
PASS NFD equates composed/decomposed: true
PASS NFC retains compatibility distinction: true
PASS NFKC removes chosen compatibility distinction: true
PASS raw name groups: [["E07", "E08"]]
PASS NFC groups: [["E01", "E02"], ["E07", "E08"]]
PASS NFKC groups: [["E01", "E02"], ["E03", "E04"], ["E07", "E08"]]
PASS NFC plus casefold groups: [["E01", "E02"], ["E05", "E06"], ["E07", "E08"]]
PASS original representation hashes unchanged: true
10 known-answer checks complete; 8 distinct exhibit IDs retained
```

The E01 and E02 label sequences have different UTF-8 encodings but the same NFC and NFD results in this test. Under NFKC, a further pair joins a comparison group. The case-folded NFC key produces a separate additional match. Importantly, the original eight exhibit IDs remain separate; the laboratory does not overwrite or discard any source label.

These results establish the behavior of the fixed synthetic inputs and this implementation, not the behavior of NTFS, APFS, ext4, ZIP, TAR, a database collation, or an eDiscovery application's name handling. The named hash comparisons are not file-content hashing tests or a benchmark.

## Review decision and negative findings

When a normalized grouping identifies multiple candidate rows, keep the original records intact and decide whether other evidence justifies linking them. Compare source identifiers, the parent object or directory, provenance and documented content verification scope. Different name sequences may refer to different objects, and identical content may legitimately reside in different records. If an export or review interface has already collapsed them, seek a more complete authorized source or qualify the results as limited to the surviving rows.

A search that returns no match under NFC does not prove that an exhibit is absent; the chosen source may be incomplete, the query may have a different encoding or spelling, the software may have normalized or filtered differently, or the records may be outside scope. A normalized collision is likewise a review lead, not evidence of intentional alteration, deception or user identity.

For a reproducible report, record the exact transformation order, software and Unicode database version, input format, records processed and excluded, identity key, collision counts, selected source examples, and the separate corroboration used for any final linkage. If a name transformation changes a material evidentiary proposition, preserve and report the original representation and the transformed interpretation. Legal conclusions about discovery production, authentication or admissibility require suitable counsel and jurisdiction-specific review; this technical method is not legal advice.

## References and version notes

- Unicode Consortium, [UAX #15 revision 53, Unicode Normalization Forms](https://www.unicode.org/reports/tr15/tr15-53.html), Unicode 15.0.0, August 17, 2022, sections 1 and 7; intentionally pinned to match the tested database version.
- Python Software Foundation, [Python 3.12: unicodedata](https://docs.python.org/3.12/library/unicodedata.html), including normalize and unidata_version. Runtime version recorded in the downloadable observation, not inferred from the website.

Review date: January 1, 2027. The source documents were retrieved and the teaching fixture was run; native platform name behavior and production review software were not tested.
