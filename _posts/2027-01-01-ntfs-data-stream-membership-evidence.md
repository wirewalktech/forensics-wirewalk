---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0270
content_type: Research & Evidence Methods
format: Reproducible lab
title: 'NTFS logical data stream evidence: verify membership separately from the unnamed
  file digest'
seo_title: 'NTFS Stream Evidence: Membership, Enumeration and Hashes'
description: Reconcile logically enumerated NTFS data stream membership, names, lengths,
  return statuses and digests using fixed synthetic receipts.
slug: ntfs-data-stream-membership-evidence
permalink: /writing/ntfs-data-stream-membership-evidence/
topics:
- File systems
- Windows artifacts
- Evidence quality
tools:
- NTFS
- Win32 file API
- Python
platforms:
- Windows
artifact_types:
- Data stream receipt
- Enumeration terminal status
- Logical digest
filesystems:
- NTFS
methods:
- Membership reconciliation
- Hash verification
- Known-answer validation
level: Intermediate
use_cases:
- Forensic evidence review
- Defensive investigation methodology
- Examiner training
version_scope: Microsoft Win32 file stream and enumeration documentation, modern supported
  Windows API contract; CPython 3.12.16 synthetic receipts.
execution_status: Ten closed synthetic receipt checks repeated twice with identical
  output. No Windows, NTFS API, client files, network server or vendor tool tested.
prerequisites:
- File hash semantics
- Filesystem object identity
- Disposable Python environment
related:
- ntfs-mft-reference-sequence-evidence
- windows-reparse-point-object-target-evidence
- sha256-file-manifest-verification
content_sha256: c8b1d707957155ace894b729920ef3d1ee894411b7cc6fbcd46c5f97793163ef
---

A commonplace file-integrity question has two different possible answers on NTFS. Has the familiar unnamed content matched a reference copy? Or has the set of logical data streams associated with the object been accounted for, with each stream's bytes checked? A conventional whole-file digest may answer only the first. A reviewer should not upgrade the claim to include unenumerated stream members based on a matching digest.

Microsoft documents the distinction in [File streams (local file systems)](https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams) and the Win32 [FindFirstStreamW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-findfirststreamw) and [FindNextStreamW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-findnextstreamw) API descriptions. This guide is intended for defensive review of authorized logical-copy receipts, not stream creation, covert storage, evasion or live device collection. The included exercise compares known fictional receipt rows; it does not invoke Windows APIs.

## 1. Name the byte sequence in every digest

An NTFS file may contain an unnamed data stream and separately named data streams. The fully explicit form for the unnamed member is `::$DATA` after the object path. In a receipt, preserve the exact name returned by the producing method and its stream type. Do not flatten an entire object's result into an unlabeled checksum. Nor should a reviewer assume a name identifies the creator or purpose of its contents.

The vendor describes distinct sizes and state for individual streams (such as allocation size versus actual byte length). A logical digest normally covers the bytes a caller reads, not all filesystem storage reserved for them. It does not authenticate internal extent mapping, metadata, directory entries, deleted versions or unallocated bytes. Distinguish stream names and bytes from the object's filesystem metadata.

An evidence manifest might bind an object reference and source volume identity, method/version, enumeration status, exact returned stream label, logical length, bytes-read result, digest algorithm and digest. Include errors and processing notes separately. Establish the source object's identity independently, especially when hard links or a reparse point complicate pathname equivalence.

Microsoft also documents that streams do not have their own independent file-time fields; the object's time information can reflect stream-level updates. Even if an application labels one stream with text that includes a time, do not equate that with a native independent timestamp. Report its origin and distinguish it from externally corroborated time evidence.

## 2. Require a terminal enumeration receipt

The API contract enumerates one data-stream member at a time and differentiates continuation from exhaustion. The first call on an ordinary file returns the unnamed member. Microsoft notes that directory objects do not have the unnamed data stream and do not have data streams by default; named ones can exist. For this reason, an empty successful scope of a directory must not be interpreted as equivalent to a file whose unnamed stream was accounted for.

For the first-call contract, the documented no-stream result is ERROR_HANDLE_EOF (38). A filesystem that does not support the interface can instead produce ERROR_INVALID_PARAMETER (87). Subsequent unsuccessful calls need their status checked: exhaustion and arbitrary errors are distinct. Incomplete enumeration cannot be silently converted to empty successful enumeration. The tool should preserve the terminal result code and any preceding row count. A report produced across inconsistent point-in-time states may remain incomplete even if enumeration terminated normally.

This review does not assume a particular implementation collects all stream types: the named Win32 operations enumerate data streams, not every internal NTFS attribute type. The source method and target representation matter. A copy program, archive, network source or forensic image parser can have different support and constraints. Confirm the exact tool and release, its access result and the preserved object/version. Do not infer that a stream list contains all historical object attributes.

Treat a failed read of one listed member as a distinct result. A successful listing is not a successful content read. A file movement or data update between enumeration and hashing can change membership and bytes; acquire and review consistent point-in-time copies using an appropriately validated method when required.

## 3. Compare membership and content separately

Suppose a classroom source manifest lists three rows. The unnamed member contains six bytes, a named review note contains four bytes, and an additional named member is zero length. A derivative with only the unnamed member might still have the same conventional digest. That does not establish membership equivalence.

A second derivative could preserve the names but replace the four-byte note with different four-byte content. Its length alone would match, but its independently computed digest would differ. A third derivative could preserve all the bytes yet alter the name of a member; a logical stream-aware comparison should still flag a membership mismatch. A zero-byte member must remain in the identity set even though it adds no logical byte length to the total. Empty is a value, not an absent row.

In a defensible receipt, check enumeration completeness first, then object scope and uniqueness of row identity, then stream membership, then individual lengths and digests. Do not compare only an aggregate byte count or concatenate unlabeled digests. Both can overlook membership disagreements. The synthetic checker uses exact text receipt identities for clarity; a real Windows implementation must document how name representations and comparison semantics were preserved and avoid assuming this simplified policy encodes all filesystem name rules.

If duplicate member labels occur in an exported report, preserve and resolve them before reducing the report to a key/value map. A naive dictionary would hide one row without establishing which one was genuine. Similarly, preserve raw labels where export decoding or sanitization changed representation.

## 4. Reproducible classroom receipt exercise

The [lab](/assets/labs/ntfs-stream-receipt-coverage/lab.py) creates only bytes and lists in memory, computes SHA-256 using the Python standard library and compares identity/length/hash receipts. Read its [README](/assets/labs/ntfs-stream-receipt-coverage/README.md), check [bundle digests](/assets/labs/ntfs-stream-receipt-coverage/SHA256SUMS) and run `python3 lab.py` on a disposable local workstation.

The [observations](/assets/labs/ntfs-stream-receipt-coverage/observations.txt) show ten deterministic assertions repeated twice in CPython 3.12.16. They include reordered rows, a missing named or zero-length member, changed content at equal length, altered identity despite equal bytes, duplicate rows and failure to establish exhaustion. An empty bounded successful list can compare equal; an empty failed list cannot. No actual NTFS filesystem, Windows API, network server, application copy or tool behavior was tested. This is a receipt-reconciliation exercise, not a universal stream inventory tool.

Students can first predict whether each case is a membership, byte-length or enumeration defect. Then inspect the program's order of decisions. Confirm that a digest match is never allowed to supersede an incomplete listing. For a real review, add tool-specific proof of object identity, acquisition consistency and authorization before applying any comparison.

## 5. Record bounded conclusions

Request collector version, authorized scope and volume identity, snapshot or acquisition state, complete listing and end status, content-read receipts for each listed member, digest algorithm, bytes processed and every excluded or unavailable member. Preserve original reports and hashes separately from any comparison worksheet. Where a destination cannot represent each source member, record precisely which logical bytes and names it preserves and which it does not. Do not alter evidence originals or attempt stream operations to prove historical state.

An acceptable finding describes agreement among listed logical streams under a particular successful enumeration and read methodology. It does not assert physical-image completeness, origin, user action, intent or recoverability. If only an ordinary logical file copy survives, say whether the unnamed member was verified and why the earlier stream inventory remains unknown.

Related guides cover [NTFS MFT reference sequences](/writing/ntfs-mft-reference-sequence-evidence/), [reparse points](/writing/windows-reparse-point-object-target-evidence/), and [SHA-256 file manifest verification](/writing/sha256-file-manifest-verification/). The comparison method is strongest when the separately bound object identity and reported byte sets are kept visible.
