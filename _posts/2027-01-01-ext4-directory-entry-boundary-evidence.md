---
title: 'ext4 directory evidence: qualify record boundaries, inode references and directory
  block type'
seo_title: 'ext4 Directory Entry Forensics: Record Boundaries and Inodes'
description: Distinguish ext4 names, inode references, record extents, unused records
  and checksum tails using a bounded synthetic directory worksheet.
slug: ext4-directory-entry-boundary-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ext4-directory-entry-boundary-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Filesystems
- Disk and device evidence
- Evidence quality
tools:
- Python
- ext4
platforms:
- Linux
- Cross-platform
artifact_types:
- Directory entries
- Inode references
- Directory block
filesystems:
- ext4
methods:
- Known-answer validation
- Allocation inventory
- Parser scope assessment
level: Intermediate
use_cases:
- Disk evidence review
- Examiner training
- Recovery assessment
version_scope: Linux v6.12 ext4 on-disk directory documentation; CPython 3.12.16 synthetic
  ordinary 1-KiB leaf worksheet only.
execution_status: 14 closed known-answer checks, repeated with byte-identical output.
  No native ext4 image, checksum verification or device operations.
prerequisites:
- Evidence preservation fundamentals
- Basic filesystem block and binary structure concepts
- Disposable Python environment
related:
- ext4-inode-timestamp-field-validation
- ai-file-identity-hardlink-evidence
- sleuth-kit-disk-image-partition-offsets
- fat32-fsinfo-advisory-allocation-evidence
doc_id: WW-F-A-0180
content_sha256: 029ca9a95dbc53cccd0de1ed22a1da404b4e00d088952546a9ef246547349965
---

A filesystem report that shows a name next to an inode number can look more definite than it is. The report might omit which directory block supplied the name, whether the block is a directory index or a leaf, and what portion of the record its parser consumed. Its displayed name might even be a lossy conversion of the original bytes.

For evidence review, retain the namespace observation separately from the inode and its payload. That distinction matters when several paths designate the same inode, directory indexing is enabled, or a partial export contains only one leaf. This guide uses the [Linux v6.12 ext4 directory entry specification](https://www.kernel.org/doc/html/v6.12/filesystems/ext4/directory.html). It is a documentary reference with a small closed, independently checkable teaching worksheet, not an ext4 recovery utility.

## Identify the logical directory block first

An ext4 directory associates names with inode numbers. The directory's logical data must be located using the directory inode and applicable mapping. A block at a plausible physical offset is not thereby established as a directory leaf. Record the source image, partition offset, filesystem block size, filesystem feature bits, directory inode and inode generation, logical directory block number, mapping provenance, and acquired byte range. Preserve the native bytes separately from any extracted name list.

The format described in the pinned documentation places a sequence of entries within each ordinary directory data block; an entry is not split across two blocks. The last entry in a block consumes the remaining extent in that block. The filesystem filetype feature determines whether the older two-byte name-length field is applicable or whether the modern layout with separate one-byte name length and file-type indicator is in use.

| Offset relative to declared modern entry start | Size | Interpretation |
| --- | ---: | --- |
| 0 | 4 bytes | Inode number, little endian; zero denotes an unused entry in the ordinary leaf interpretation |
| 4 | 2 bytes | Little-endian record-length encoding; this is the traversal extent, not merely name length |
| 6 | 1 byte | Name length, a byte count |
| 7 | 1 byte | File-type code |
| 8 | Variable | Counted raw name bytes, subject to the entry's bounds |

The worksheet below is deliberately confined to ordinary one-kibibyte blocks. Do not generalize its simple 16-bit length reading to every supported block size or directory representation. Real assessment also needs valid filesystem geometry, bounds, format extensions and consistency checks.

A nonzero inode reference from a valid directory record is evidence of that mapping in the examined representation, not independent confirmation that the referenced inode was acquired, allocated, readable, or correctly attributed to a specific person. A file type value of zero denotes unknown rather than a regular file. A directory-derived type is not a substitute for separately checking the referenced inode's mode.

## Bound every transition before interpreting a name

For a verified ordinary leaf:

1. Confirm acquisition contains the entire logical block and its beginning is known. Do not pretend bytes from another region complete a truncated block.
2. Determine the record layout from the actual feature state. Keep the original feature fields and decoder version.
3. Evaluate the declared entry extent before consuming the name: it must advance, satisfy alignment, remain within the permitted data boundary, and have sufficient space for the header and declared name bytes.
4. Preserve the name bytes as bytes. Use clearly identified display escaping or encoding for human review. A rendered name may otherwise hide distinctions between different byte strings.
5. For ordinary live entries, record the inode, declared type, source block and offset. Do not deduplicate by inode if the question concerns namespace membership.
6. If a record is out of bounds or the block type is unknown, report the affected range as unresolved. Do not fill the gap with inferred ordinary entries.

This method follows the documented block-oriented structure without claiming that these checks alone achieve native format validation. It omits many constraints including actual inode ranges, directory traversal semantics, mapping consistency, and format-dependent minimum record lengths. A malformed record can prevent traversal of subsequent bytes. Distinguish that lost coverage from the total number of files found.

## Do not confuse an index or checksum record with unused namespace

The directory documentation describes hash-tree directories whose index is embedded in the directory file using structures that can appear empty to older linear readers. An entry with a zero inode in an arbitrary directory block is consequently not proof that its bytes are ordinary free directory space. The examiner must establish the block role and index format first, then use a parser that supports that structure.

A classic leaf with metadata checksums may also contain the specified 12-byte directory-entry tail. Its special layout uses zero inode and name length with a distinct type byte of hexadecimal DE; the last four bytes contain the checksum. The format's checksum covers the filesystem identity, directory inode and generation context, and block content preceding the tail. A recognizable tail is not a verified checksum. Do not present a byte-pattern match or a nonzero stored checksum as integrity validation.

Encrypted and case-folded directory entries can include additional hash fields. The documented extension is counted in the record extent. A reviewer should record both relevant features and native parser support instead of treating any extra bytes after a name as disposable padding. These formats and hash-tree nodes are intentionally excluded from the worksheet.

## Closed known-answer worksheet

Download the [worksheet](/assets/labs/ext4-dirent-boundaries/lab.py), [README](/assets/labs/ext4-dirent-boundaries/README.md), [recorded observations](/assets/labs/ext4-dirent-boundaries/observations.txt) and [SHA-256 manifest](/assets/labs/ext4-dirent-boundaries/SHA256SUMS). Inspect the code; it creates every field buffer internally, opens no file or device for input and requires no privilege. It does not mount a volume or implement checksum verification.

In a disposable directory containing these downloaded files:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Use an equivalent local hashing utility if necessary. The manifest identifies these classroom artifacts; it does not authenticate external evidence or an examiner.

Selected output from the executed CPython 3.12.16 session:

```text
PASS hardlink names retained: ('complete-no-tail', ((0, 100, b'a', 1), (12, 100, b'b', 1)))
PASS unused name not emitted: ('complete-no-tail', ())
PASS tail recognized not verified: ('complete-tail-unverified', ((0, 100, b'a', 1),))
PASS cross boundary: ('record-crosses-boundary', ())
PASS cross name: ('name-crosses-record', ())
PASS index nodes refused: ('scope-unsupported', ())
14 known-answer checks; no filesystem read or checksum calculated
```

Two distinct names remain two observations even though both use the same inode. A zero-inode synthetic record is excluded from the ordinary live-entry output even when it contains name-like bytes. The worksheet also deliberately returns no partial row list when a validation condition fails; this is a conservative classroom design, not a statement about how ext4 recovers from damaged blocks. A real reporting tool may expose partial data, with per-range provenance and limitations.

Answer the following questions before comparing the result with a production parser:

- Which fields would identify the exact directory object independently of the name?
- What additional checks would be required before identifying either named entry as a recovered file?
- How would the finding differ if the source block were an index node?
- What must be retained to verify the leaf checksum rather than recognize its position?
- Which byte ranges were actually available to the parser?

## Report record, reference and payload as separate findings

| Evidence layer | Reportable observation | Separate corroboration |
| --- | --- | --- |
| Directory structure | A bounded native entry references inode N from a specific leaf and offset | Block role, mapping, format and applicable checksum validation |
| Identity | More than one observed name references the same inode in this representation | Inode allocation, generation and source identity |
| Content | Bytes obtained from a separately examined inode | Extent mapping, acquisition and integrity scope |
| Completeness | Specific blocks and ranges were decoded or refused | Directory mapping, index traversal and missing ranges |
| Attribution | No person or intention established by the structure alone | Authorized corroborating evidence and contextual review |

Do not infer deletion time, prior file contents, successful use or personal authorship from leftover name-like bytes. If authorized real examination is needed, preserve the evidence before interpreting it and use validated role- and version-aware tools. This article contains no real device examination, native ext4 test or recovery result.

## Primary reference

- Linux kernel documentation, v6.12: [Directory Entries](https://www.kernel.org/doc/html/v6.12/filesystems/ext4/directory.html), classic directories, directory checksum tail, extensions and hash tree. Retrieved January 1, 2027.
