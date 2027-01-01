---
title: 'AI-assisted filesystem review: distinguish file identity, hard-link aliases
  and byte equality'
seo_title: 'AI-Assisted File Identity Evidence: Inodes, Hard Links and SHA-256'
description: Review file identity and content equality separately, with a 12-check
  native temporary-filesystem exercise covering hard links, copies and symbolic-link
  observation.
slug: ai-file-identity-hardlink-evidence
permalink: /writing/ai-file-identity-hardlink-evidence/
date: '2027-01-01T13:10:02-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:10:02-05:00'
version: '1.0'
doc_id: WW-F-A-0162
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- Filesystems
- Disk and device evidence
- Evidence quality
tools:
- Python
- File metadata worksheet
platforms:
- Linux
- Unix
artifact_types:
- Directory entry
- File identity
- Hard link
- Symbolic link
- File digest
filesystems:
- tmpfs
methods:
- Known-answer comparison
- Evidence reconciliation
- Metadata interpretation
level: Intermediate
use_cases:
- Authorized filesystem artifact review
- AI-assisted classification
- Examiner training
version_scope: Python 3.12.16 documentation for os.stat_result and os.path.samefile,
  reviewed January 1, 2027; native CPython 3.12.16 Linux x86_64 exercise on temporary
  tmpfs only.
execution_status: 12 native closed temporary-filesystem checks passed twice with identical
  output. No forensic image, persistent filesystem, actual case, historical inode
  reuse, Windows filesystem or AI model was examined.
prerequisites:
- Basic Unix file and directory concepts
- SHA-256 digest and original-versus-working-copy concepts
- Python 3.12 for the isolated fixture
related:
- sha256-file-manifest-verification
- ext4-inode-timestamp-field-validation
- sleuth-kit-disk-image-partition-offsets
- autopsy-ingest-coverage-and-integrity
- ai-assisted-forensic-triage-evidence-review
ai_pillar: Security with AI
series_id: D13
content_sha256: eb14cd323f1268b892a492b0dda2ebcf234118800f7727a6210dafedb4d162f0
---

A proposed AI-assisted disk inventory reports three different documents because it found three names. A deterministic metadata comparison shows that two names identify the same file object and the third names a separate file with identical current bytes. A count of filenames, objects and unique byte contents answers three different questions.

Reviewers must identify the unit before accepting an automated finding. The following native local exercise demonstrates a narrow part of this problem on a temporary Linux filesystem using only invented text. It does not parse a forensic image, report recovered data, test an AI model or determine who performed an operation.

## 1. Identify the namespace and the observation semantics

On a filesystem that supports hard links, a regular file can be reachable through multiple directory entries. These names can identify one underlying object rather than multiple independent objects. Conversely, independently created files can hold identical bytes. A symbolic link is a distinct entry referring to a pathname, which may or may not resolve to an existing object at the time of observation.

The [Python 3.12 os documentation][os] describes the fields of a stat result. The inode or file-index value, where supported and nonzero, is meaningful in combination with the device identifier; the hard-link count is a separate field. The [Python os.path documentation][path] describes the same-file comparison using device and inode information and notes that a failed stat operation results in an exception.

The evidence scope for this comparison is one relevant filesystem and observation context. Do not compare bare inode numbers from different images and assume they refer to the same file. Different systems, mounts, snapshots, acquisition times and filesystem implementations may assign or report identifiers differently. After an object ceases to exist, a numeric identifier may be reused. Current equality cannot independently supply a historical continuity claim.

For a working image inventory, retain both the acquired source identity and the relevant filesystem or volume identity, the tool/version and parsing convention, observation boundary and the full native file identifier appropriate to that implementation. A live POSIX stat result is not a general cross-image identity format. The example's Python result should not be substituted for an on-disk NTFS file reference, APFS object identifier or any other platform-specific structure.

## 2. Keep object, path and content observations separate

A useful review table keeps distinct fields rather than treating one normalized filename or hash as a universal key.

| Observation | What it helps establish | What it does not establish alone |
| --- | --- | --- |
| Directory entry and path | Observed name in a specific namespace and context | Number of distinct file objects or identity during an earlier interval |
| Qualified file identifier | Object correspondence within documented filesystem and time scope | A permanent global ID or person attribution |
| Link count | Reported number of hard links under the relevant implementation | Every name independently located inside a partial review scope |
| Digest and length | Equality of observed byte representations under the digest convention | Identity of storage object, creator, authorization or custody |
| Symbolic-link value and type | Observed reference and distinct link entry | Whether the target existed earlier or was successfully reached |
| Parser warnings and unreadable ranges | Observed limits of the inventory | Evidence of absence outside captured or validated coverage |

Preserve original paths exactly, including native encoding, case and escaping where known. Normalized display forms may simplify an index but must not silently replace the original representation when it affects interpretation. A path in one acquired namespace may be unrelated to an identically spelled path in another.

Retain the link-versus-target observation explicitly. A program that follows links may report metadata for a target rather than for the link entry. A reviewer asking which entries are present must not discard link-entry evidence when target resolution fails. A reviewer asking about the observed file bytes must separately identify what object was read.

## 3. Run the closed native exercise

Download [the exercise script](/assets/labs/ai-file-identity-hardlinks/lab.py), [README](/assets/labs/ai-file-identity-hardlinks/README.md), [observation transcript](/assets/labs/ai-file-identity-hardlinks/observations.txt) and [SHA-256 manifest](/assets/labs/ai-file-identity-hardlinks/SHA256SUMS). Verify the downloaded files and inspect the source before executing. Use only a local scratch environment; the script creates its own temporary directory, writes a few fictional text strings, creates hard and relative symbolic links, performs bounded metadata checks and cleans up its temporary directory.

This is a native filesystem exercise, not a simulation of inode values. The author used CPython 3.12.16 on Linux x86_64, where the temporary directory was under `/tmp` and its filesystem type was reported as tmpfs. The program reports assertion labels rather than the machine's dynamic identifier values.

Two local runs produced the same recorded result:

```console
$ python3 -I lab.py
01: nonzero inode in this fixture
02: hard-link path has the same device/inode
03: hard-link count equals two
04: both hard-link names resolve to the same file
05: byte-identical independent copy has equal digest
06: equal digest does not imply equal file identity
07: following symlink yields target identity
08: not following symlink identifies symlink itself
09: dangling symlink still has a directory entry
10: alias modification visible at original
11: independent copy unchanged
12: renamed path retains identity while old path resolves no target
12/12 closed fixture checks passed
```

The alias modification and rename are deliberate changes to newly created synthetic text only. Never execute these operations against acquired evidence, a live application or files outside the disposable fixture. The experiment assumes local filesystem support and an environment permitting ordinary symbolic and hard links; unsupported configurations should report failure rather than being adjusted to imply success.

## 4. Reconcile an assistant's proposed findings

For a synthetic classroom review, stipulate the exact observed results from the first phase of the lab, before any modification; these statements describe the fixture, not case evidence.

| Proposed finding | Disposition |
| --- | --- |
| There are two names for a given regular-file object | Supported by the consistent qualified identity and observed link metadata in this fixture |
| The independent copy is the same object | Unsupported; equal content does not resolve object identity |
| The symbolic link is a second complete copy | Unsupported; the link is an object referring to a path, not itself the observed regular-file representation |
| The failed resolution of the dangling link proves no related data was ever present | Unsupported; it concerns present path resolution only |
| A particular person created the alternative names | No supporting source; identity and attribution need distinct evidence |

Ask the assistant to return proposed unit, original source row IDs, filesystem context, observation mode and a qualification for each conclusion. Cross-check the actual objects and counts deterministically using validated metadata and applicable tools. A report may include both an entry-level inventory and a content-deduplicated list for review convenience, but the latter must remain a derived view with its completeness and mapping documented.

Two contextual paths naming a single object may have distinct evidentiary significance. Removing one from the inventory because its bytes duplicate the other discards the namespace context. Conversely, a byte-identical file may have a distinct origin, lifecycle and custody record. Retain both observations.

## 5. Stop where the evidence stops

Any expanded exercise on an actual acquired image must be separately authorized and designed for the specific filesystem, parser, image scope and integrity controls. The [Sleuth Kit partition offset guide](/writing/sleuth-kit-disk-image-partition-offsets/) and [Autopsy ingest coverage reference](/writing/autopsy-ingest-coverage-and-integrity/) address other evidence boundaries. Neither is executed here.

Do not infer a historical rename, link-creation time or human operator solely from the observed file identifier. The lab author created and changed fixture objects under controlled conditions; an analyst reviewing static evidence may not have that independent action record.

## References and limitations

- [Python 3.12 os documentation][os], stat result fields and link-related behavior.
- [Python 3.12 os.path documentation][path], same-file comparison and error behavior.

The twelve checks demonstrate current-state relationships on one specific local temporary filesystem, not the accuracy of a forensic parser, AI assistant, historical recovery method or a different platform. Treat discrepancies and missing scope as unresolved findings rather than extending the exercise beyond what was measured.

[os]: https://docs.python.org/3.12/library/os.html
[path]: https://docs.python.org/3.12/library/os.path.html
