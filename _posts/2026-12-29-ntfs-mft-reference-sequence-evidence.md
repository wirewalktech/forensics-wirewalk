---
title: "NTFS MFT file references: distinguish record identity from a reused slot"
seo_title: "NTFS MFT Forensics: File Reference Numbers, Sequence Tags and Identity"
description: "An NTFS 3.0/3.1 evidence-reference guide with a reproducible 16-case synthetic Python lab for joining MFT identifiers without confusing record reuse, volumes, paths or acquisitions."
date: '2026-12-29T10:15:00-05:00'
issued: '2026-12-29'
revised: '2026-12-29'
last_modified_at: '2026-12-29T10:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0037
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: ntfs-mft-reference-sequence-evidence
permalink: /writing/ntfs-mft-reference-sequence-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Filesystems
- Windows artifacts
- Evidence quality
- Tool validation
tools:
- Python
platforms:
- Windows
artifact_types:
- Master File Table
- File references
- File metadata
- Change journal records
filesystems:
- NTFS
methods:
- Known-answer fixture validation
- Evidence correlation
- Coverage assessment
use_cases:
- Filesystem evidence interpretation
- Parser validation
- Timeline interpretation
level: Intermediate
version_scope: "Microsoft Win32 developer notes for NTFS 3.0 and 3.1 MFT reference and segment header structures, Win32 file identity, hard links and USN_RECORD_V2 documentation reviewed December 29, 2026. Synthetic teaching profile executed with CPython 3.12.16 on Linux 6.18.64 x86_64; no NTFS parser implementation or Windows version tested."
execution_status: "Executed 16 closed synthetic known-answer comparisons twice with identical output. No actual NTFS volume, MFT record segment, file, change journal, Windows API, forensic software or production evidence was examined."
prerequisites:
- Basic hexadecimal and little-endian integer notation
- Basic understanding of filesystems and directory entries
- Verified working-copy and provenance practices
related:
- sleuth-kit-disk-image-partition-offsets
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- ext4-inode-timestamp-field-validation
content_sha256: 85cc354f99338b6ca5a560fea97b0f8b2ced5ee2a19de17d87e5c4606bfcb35e
---

A spreadsheet row might say that Windows file record 42 was associated with a filename yesterday. A second row might show record 42 with a different filename today. Joining the rows on the number alone is tempting. It can also produce a false history: the address could refer to a different file record generation, a different NTFS volume or a later acquisition that no longer describes the earlier namespace.

This exercise examines the reference tag used to distinguish generations of NTFS Master File Table (MFT) entries. It is a narrow method for reviewing identity associations, not an acquisition or deleted-file recovery guide. A positive reference consistency result does not authenticate the file, identify the user who performed an operation, establish full content history or prove any legal conclusion. The local lab uses fixed invented reference bytes and already interpreted teaching rows, not disk images or real MFT segments.

## 1. Understand the file record and the file reference

Microsoft's [Master File Table developer notes](https://learn.microsoft.com/en-us/windows/win32/devnotes/master-file-table) explain the NTFS version 3 structures. The MFT contains file record segments. A file may require more than one segment: a base segment identifies the file and additional segments can carry its attributes. The MFT's own allocation map concerns MFT entries; that should not be confused with the separate volume-level cluster allocation map.

A file reference to the base segment therefore deserves different treatment from a record number found in an export. The reference can contain more than the segment's ordinal address. Microsoft documents the [MFT segment reference](https://learn.microsoft.com/en-us/windows/win32/devnotes/mft-segment-reference) as a combination of a low segment number part, high segment number part and sequence number. The note explicitly scopes this structure to version 3.0 or 3.1; verify the source volume version and the parsing tool's supported layout before applying the rule to real evidence.

Distinguish these observations:

| Object | Evidence question |
| --- | --- |
| Containing volume and capture | Which filesystem, preserved state and acquisition produced the observation? |
| MFT segment number | Which ordinal entry is the observation referring to? |
| Sequence tag in the reference | Does the reference agree with the candidate record's recorded generation? |
| Base or extension record | Is the candidate itself the base file record, or does it point to a base that must be examined separately? |
| Attribute or stream | Which particular attribute, including any attribute name, was represented in the extraction? |
| Namespace path | Which directory association or presentation name is actually supported for the relevant time? |

These are complementary, not interchangeable. A file record identifier is not a content digest. A segment number is not a byte offset for an arbitrary acquisition. A name is not a unique identifier.

## 2. Preserve both identifier components

For the documented reference layout, the low segment component is 32 bits; the high component contributes another 16. The separate sequence component is another 16 bits. With the documented Windows representation interpreted as little-endian fields, a supplied eight-byte teaching reference can be reviewed as follows:

| Byte positions (zero-based) | Width | Interpretation |
| --- | --- | --- |
| 0–3 | 4 bytes | Low segment number |
| 4–5 | 2 bytes | High segment number |
| 6–7 | 2 bytes | Sequence number |

The synthetic reference bytes `2a 00 00 00 00 00 09 00` represent segment 42 and sequence 9. A different reference containing segment 42 with sequence 10 is not equivalent. When displaying the identifier, keeping the original eight bytes alongside the separated integers makes it possible for another reader to check field widths and endianness.

Do not silently truncate the segment number to 32 bits or treat all eight bytes as the ordinal. As illustrated in the fixture, `78 56 34 12 bc 9a f0 de` represents segment `0x9abc12345678` and sequence `0xdef0`. Dropping the high segment part changes the address. The source documentation reserves sequence zero in a reference; this lab rejects it rather than treating it as a wildcard.

Microsoft's [file record segment header description](https://learn.microsoft.com/en-us/windows/win32/devnotes/file-record-segment-header) explains how the record sequence changes on release and warns that disagreement between the sequence in a reference and the record can indicate an obsolete reference. A mismatch can also arise from wrong source selection, an interpretation problem, or an inconsistent collection. It is evidence against the proposed direct association, not a self-contained explanation for how or when the discrepancy arose.

The sequence is finite and reused cyclically. Even a match is not globally unique across forever. Do not turn a complete reference into a permanent identifier independent of collection and history.

## 3. First establish the source and candidate

Before comparing identifiers in a real examination, require documented authority and a verified analysis copy. Protect the original, record the acquisition circumstances, and retain both the original and derived export's identities. Read the [evidence preservation record](/writing/build-an-evidence-preservation-record/) for custody and derivative documentation and the [disk-image geometry reference](/writing/sleuth-kit-disk-image-partition-offsets/) for a separate prerequisite.

An evidence worksheet should establish the original volume identity as observed, the evidence set or snapshot identity, the scope of the supplied export and the relevant tool/version. Neither drive letter nor a volume label is sufficient provenance. Even if two records have the same source volume serial, two captures must still be identified independently: the same volume may have changed between captures, or a duplicated volume may retain identifying metadata.

The target record must be structurally valid for the intended interpretation. The Microsoft header reference describes the multisector structure and update sequence array, which is a separate structural-protection concept from the record's sequence number. Do not equate a marker or a sequence match with a completed structural validation. Reconciliation with allocation state, feature support, attributes and integrity checks requires appropriate documented tooling; this Python lab deliberately does not implement those operations.

When a candidate is an extension record, identify and validate its base association before making a file-level claim. Microsoft describes the base pointer in the segment header and the use of an attribute list in the base record to refer to attributes elsewhere. Multiple MFT segments may therefore be needed to describe one file; counting segments as distinct files is not a defensible general rule.

The fixture's conservative review decision is stricter than a generic identifier comparison. It requires one validated in-use **base** candidate in the same declared volume and capture, with exact segment and sequence equality. Extension records and out-of-scope observations are referred to further review, not dismissed as useless evidence.

## 4. Keep paths, file contents and historical events separate

[Microsoft's hard-link documentation](https://learn.microsoft.com/en-us/windows/win32/fileio/hard-links-and-junctions) explains that several paths in one NTFS volume can refer to the same file and that visible metadata in directory entries can be updated differently from the underlying object. Two distinct names do not necessarily identify two distinct files. Conversely, a name observed at two times does not guarantee continuous file identity. Do not count distinct paths as distinct physical files, and do not substitute a current path for a historically observed one without documenting that derivation.

Document the relevant attribute or stream identity as well as the base reference. Microsoft treats data streams as MFT attributes. A digest for an extracted data stream does not automatically cover every named stream, other metadata or the original directory association. If an assertion refers to content, record which preserved bytes support it and their digest rather than relying on record identity.

A further observation in a change journal can be useful for correlation, but not by joining integers indiscriminately. Microsoft's [USN_RECORD_V2 documentation](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ns-winioctl-usn_record_v2) identifies the file and parent reference fields and the journal record version. It also documents how reason flags summarize accumulated changes and how rename or move operations can yield the old and new parent observations. Preserve the actual journal record layout, raw identifiers, record ordering and event context. Other journal record versions may require different interpretation. A V2 export's column title is not proof that the original record was version 2, nor that its history is complete.

For a proposed comparison between a historical journal row and a later MFT export, retain both source states separately. A sequence disagreement prevents a direct purported current-record join; a match can support continued investigation but does not establish the historical filename or prove uninterrupted identity over an unobserved interval. Journal and record metadata do not identify a person's action without independent corroboration. See [timestamp normalization and uncertainty](/writing/normalize-timestamps-without-inventing-a-timeline/) for chronological interpretation rather than assuming raw ordering is a full event narrative.

## 5. Do not confuse Windows API identifiers with raw NTFS fields

Windows also exposes identifier structures at higher-level interfaces. In [BY_HANDLE_FILE_INFORMATION](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/ns-fileapi-by_handle_file_information), Microsoft describes combining the returned file identifier and volume serial for two open handles on the same computer. It explicitly cautions that identifiers depend on the filesystem and may be reused or may change over time. The ReFS 64-bit value is not guaranteed unique; the separate [FILE_ID_INFO structure](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) provides a 128-bit identifier for that interface.

These documentation scopes are different from direct interpretation of a version 3 NTFS reference. A higher-level exported ID must not be truncated into the teaching layout simply because it is an integer or hexadecimal string. Preserve the original interface, length, encoding and version. A tool that emits a combined identifier, a decomposed reference, or only a record number could be accurate in its respective scope while two resulting exports remain unsuitable for an undifferentiated join.

## 6. Run the closed reference-review lab

Download the [Python fixture](/assets/labs/ntfs-reference-identity/check_reference_identity.py), [lab notes](/assets/labs/ntfs-reference-identity/README.md) and [observed transcript](/assets/labs/ntfs-reference-identity/observed-run.txt). Save the script in a clean isolated training directory and inspect it before execution. The script takes no inputs, opens no files, and reads no device metadata; the invented raw reference and interpreted target rows are constant values. It performs only integer decoding and comparisons.

```sh
python3 --version
uname -srm
python3 check_reference_identity.py
```

The captured result from December 29, 2026 is:

```console
Python 3.12.16
Linux 6.18.64 x86_64
PASS exact: reference-consistent
PASS segment-reused: sequence-mismatch
PASS wrong-volume: target-not-supplied-in-scope
PASS wrong-capture: target-not-supplied-in-scope
PASS unknown-capture: scope-unknown
PASS missing-target: target-not-supplied-in-scope
PASS duplicate-target: ambiguous-target
PASS unvalidated: record-unvalidated
PASS not-in-use: not-in-use
PASS extension: extension-needs-base-review
PASS reserved-zero: reserved-sequence
PASS short-reference: invalid-width
PASS oversized-reference: invalid-width
PASS high-segment-part: reference-consistent
PASS low-part-only: target-not-supplied-in-scope
PASS same-slot-other-volume-extra: reference-consistent
PASS 16/16 known-answer reference-join cases
```

All 16 cases passed, and an independent second process execution reproduced the transcript byte for byte. The exact, high-segment-part and same-slot-other-volume-extra cases check preservation of full reference identity and proper candidate selection. The mismatch, missing, wrong-capture and wrong-volume cases prevent attaching metadata to a record simply because the ordinal looks familiar. Duplicate and unvalidated rows prevent unexamined positive claims. The not-in-use and extension cases remain review states; the fixture's output is not a generic NTFS allocation or recovery decision.

The results show that this small deterministic fixture agrees with its specified synthetic known answers. They do not validate NTFS, a Windows build, a third-party parser, a journal export, a forensic tool, or an actual file record segment. No repair, mounting, recovery, alteration, querying of a live filesystem or production collection was performed.

## 7. Write the report at the level of the evidence

For each proposed association, keep a reviewable record of:

- Evidence identifier, preserved object digest or manifest and the source volume/capture context.
- The extraction tool, version, original representation, record layout and structural-validity status.
- Raw reference bytes or original lossless representation, decoded full segment number and sequence, and candidate's sequence.
- Record allocation/in-use status where reliably available, base or extension status, attribute/stream identity and any unresolved structural questions.
- Original observed filename or parent relationship, separately from any reconstructed path, with the derivation method.
- Whether the comparison involves one preserved state or multiple captures, and any unobserved interval.
- The bounded result and alternative explanations, with corroborating artifacts recorded separately.

A careful hypothetical conclusion might read: "In supplied capture A, the version 3.1 file reference in derivative X agrees with the validated base-record identifier in derivative Y. This supports a reference association within that capture. The previous pathname, prior contents and identity of an operator were not established." If the tags disagree, retain the original values and document that the proposed direct join was not established; do not overwrite the earlier tag to force the association.

Missing candidates establish only what was absent from the supplied representation, not absence from the source volume or absence of an event. A qualified examiner must determine what the acquired material, filesystem/tool version and context actually support. This guide is educational, not a legal-admissibility opinion or a claim that any particular data can be recovered.
