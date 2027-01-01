---
title: 'Windows reparse evidence: distinguish link metadata, filter semantics and
  acquired file content'
seo_title: 'Windows Reparse Point Forensics: Object, Tag and Target Evidence'
description: Qualify Windows reparse-point metadata and target resolution separately
  from acquired file content with a safe synthetic tag worksheet.
slug: windows-reparse-point-object-target-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-reparse-point-object-target-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Windows artifacts
- Filesystems
- Evidence quality
tools:
- Windows file API
- Python
platforms:
- Windows
- Cross-platform
artifact_types:
- Reparse tag
- Reparse data
- File object inventory
filesystems:
- NTFS
- ReFS
methods:
- Source verification
- Known-answer validation
- Collection scope assessment
level: Intermediate
use_cases:
- Endpoint evidence review
- Examiner training
- Evidence preservation
version_scope: Microsoft Win32 reparse-point and file-operation documentation (retrieved
  January 1, 2027), closed CPython 3.12.16 flag worksheet.
execution_status: 10 closed known-answer checks, repeated byte-identically. No Windows
  runtime, live traversal, filter, filesystem or file hydration tested.
prerequisites:
- Evidence preservation fundamentals
- Basic Windows namespace and object concepts
- Disposable Python environment
related:
- ntfs-mft-reference-sequence-evidence
- windows-shell-link-target-metadata-evidence
- refs-integrity-streams-block-clone-evidence
- windows-vss-shadow-copy-membership-evidence
doc_id: WW-F-A-0183
content_sha256: 30ebc90e59d69e40e61b32e5f560fc191f0cd0156ddbb3a68f3f5afef4a29751
---

An inventory of a Windows directory is not necessarily an inventory of the data represented by all its visible names. A namespace object may carry a reparse point, with associated data whose interpretation depends on the tag and relevant file-system infrastructure. A copy utility, a forensic exporter and an application may report different things for what appears to be the same path.

The distinction is especially important when a namespace contains a mounted folder, symbolic link, placeholder or a filter-managed representation. An examiner must make clear whether the original object metadata, another resolved object, or both were collected. There are also confidentiality and scope implications: resolving an object could lead outside an approved collection boundary. No such resolution or access is performed in the worksheet below.

## The tag, blob and target are different evidence objects

Microsoft's [Win32 reparse point documentation](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-points) describes associated data plus a tag that identifies its format. The format may be interpreted by a corresponding file system filter when the object is opened. The source documentation describes examples ranging from file system links and mounted folders to a remote-storage implementation; it does not establish that every reparse point behaves like a symbolic link.

The [reparse tag reference](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-point-tags) describes the tag as a DWORD and identifies its Microsoft ownership and name-surrogate bits. The Microsoft [MS-FSCC section 2.1.2.1](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/c8e77b37-3909-4fe6-a4ea-2b9d423b1ee4) specifies the directory bit and its incompatibility with the name-surrogate bit. The low-order identifying portion of the tag helps distinguish formats, but the presence of a particular flag alone does not implement that format.

In a directory enumeration using the documented Win32 result structure, the reparse-point attribute must be evaluated before relying on the reported tag field. The retrieval contract of [FSCTL_GET_REPARSE_POINT](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_get_reparse_point) concerns associated reparse data for the object identified by an already obtained handle. That is not an API promise to return a separate destination object's content.

A defensible inventory distinguishes at least three fields:

| Layer | Candidate observation | Does not establish |
| --- | --- | --- |
| Object | File attribute, volume-qualified source identity and enumerated tag | Presence or bytes of a separate destination |
| Reparse data | Raw associated data, acquisition context, format and byte count | Successful interpretation or successful resolution |
| Acquired content | Bytes and integrity record for an explicitly identified representation | That the same bytes belong to every visible name or were available historically |

A report should distinguish retrieval not attempted from failed, unsupported, denied or incomplete. These states must not collapse into a generic empty target.

## Opening an object is a collection boundary

Microsoft's [Reparse Points and File Operations](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-points-and-file-operations) describes handling that varies with filter implementation and notes special attention for backup utilities, stream handling and the reparse-point opening flag. If direct metadata preservation is intended, tool configuration and documentation should support opening or copying the reparse object rather than silently treating it as a resolved target. Record the observed mode and error states for the exact utility version; do not assume a generic recursive copy preserves the same semantics.

This is a review procedure, not instructions to collect live data. On an authorized forensic acquisition or previously approved inventory, record:

1. The approved source volume, source artifact, filesystem and operating-system version. A path is not a stable identity by itself.
2. The tool's enumeration and handle-opening semantics as documented and tested on an inert authorized lab. Note whether it automatically follows reparse points or invokes filter behavior.
3. The object attributes and exact observed tag as separate fields. Preserve the raw value and any formatting or signed-to-unsigned transformation by the tool.
4. Whether associated data bytes were exported, and their size, hash and parser provenance.
5. Whether a separate destination was within the scope of authorization, whether it was acquired independently, and whether the content observation can be reconciled with source identity at the collection time.
6. Any paths omitted, unresolved, unsupported, or outside scope. Do not expand acquisition merely because a record refers to an additional location.

For a cloud or remote-storage placeholder, apparent path presence, logical size, reparse metadata, local allocated bytes and an authorized remote export are separate measurements. Reading through an operational filter may alter the system state or involve network access. Neither is justified by a metadata-only evidence request. Preserve existing acquired evidence and obtain separate explicit authorization and tool-specific validation before any interaction with another resource.

The same conceptual distinction applies when an acquired source is a restored directory or a snapshot. Copy and restore semantics may have transformed metadata. Hash equality of the ordinary data stream does not demonstrate preservation of the reparse blob, and blob equality does not demonstrate equal target content.

## Closed tag-scope worksheet

Download the [worksheet](/assets/labs/reparse-tag-scope/lab.py), [README](/assets/labs/reparse-tag-scope/README.md), [recorded observations](/assets/labs/reparse-tag-scope/observations.txt) and [SHA-256 manifest](/assets/labs/reparse-tag-scope/SHA256SUMS).

The Python program has no path inputs, never opens a Windows object, and does not locate or follow targets. All bit-patterns are invented for classroom purposes and are not claimed to be assigned real tag values. It models only the documented high-order flags and the independent availability of associated data or content. It deliberately rejects signed and out-of-range integers so the class cannot confuse an invalid field representation with a legitimate DWORD; real exported signed values need an explicit documented conversion and preservation of the original field.

In a disposable directory containing the companion files:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Selected actual output:

```text
PASS attribute absent: ('attribute-absent', (), True)
PASS missing tag: ('tag-missing', (), False)
PASS surrogate not content: ('tag-and-blob', ('microsoft', 'name-surrogate'), False)
PASS directory flag: ('tag-and-blob', ('microsoft', 'directory'), False)
PASS flag conflict: ('flag-conflict', ('microsoft', 'name-surrogate', 'directory'), True)
PASS body separate: ('tag-and-blob', ('microsoft', 'name-surrogate'), True)
10 known-answer checks; no Windows I/O, path traversal or tag assignment
```

The same illustrative flag pattern can be accompanied by either a content observation or no content observation. The worksheet does not infer that content from the flags and does not prove a particular Windows filter implementation. Its application-type row deliberately leaves the tag's exact semantics unknown. It detects one documented flag conflict but is not a valid-tag registry or complete tag validator. The instructor can ask which metadata would be needed to assert the identity of actually acquired content; no remote lookup is required.

## Report the limitation before the result

A defensible sentence about an acquired file-list export might read: "The export identifies an object marked as a reparse point at the stated source location and reports a tag. No associated data blob or resolved content receipt was supplied; the actual target and its availability are therefore untested." If both were collected, report them as separate identified artifacts, with time and collection scope.

Do not treat an absent target export as proof that the underlying file never existed, that it was deleted, or that anyone attempted to conceal it. Similarly, a successful copy of an object with visible bytes does not establish that every linked object or remote resource was preserved.

For vendor-specific tags and formats, consult supported documentation, tool version and an authorized inert validation environment. This article does not establish native Windows behavior, support for every filesystem, acquisition completeness or any legal conclusion.

## Primary references

- Microsoft Learn, Win32: [Reparse points](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-points), last updated July 9, 2025; [Reparse Point Tags](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-point-tags), last updated May 1, 2023.
- Microsoft Learn, Win32: [FSCTL_GET_REPARSE_POINT](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_get_reparse_point), last updated May 18, 2021; [Reparse Points and File Operations](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-points-and-file-operations). All retrieved January 1, 2027.
- Microsoft Open Specifications, [MS-FSCC section 2.1.2.1: Reparse Tags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/c8e77b37-3909-4fe6-a4ea-2b9d423b1ee4), retrieved January 1, 2027.
