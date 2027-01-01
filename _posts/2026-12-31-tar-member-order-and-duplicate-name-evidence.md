---
title: 'TAR archive forensics: preserve member order and repeated names before deriving files'
seo_title: 'TAR Archive Evidence: Member Order, Repeated Names and File Identity'
description: A reproducible Python TAR exercise explains why a unique filename list, name-based lookup and extracted directory
  can lose distinct archived records.
slug: tar-member-order-and-duplicate-name-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0109
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/tar-member-order-and-duplicate-name-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Evidence preservation
- Evidence quality
- File archives
- Cryptographic integrity
tools:
- Python
- tarfile
- SHA-256
platforms:
- Cross-platform
- Linux
- Unix
- macOS
artifact_types:
- TAR archive
- Archive member
- Header offset
- Payload digest
filesystems: []
methods:
- Archive inventory
- Known-answer validation
- Derivative reconciliation
level: Intermediate
use_cases:
- Examiner training
- Evidence package review
- Archive migration validation
version_scope: CPython 3.12.16 tarfile documentation and local implementation; generated regular-file USTAR records only,
  uncompressed. No qualification of other TAR dialects, compressed archives or extraction implementations.
execution_status: Two byte-identical local CPython 3.12.16 runs of two generated in-memory TAR archives, seven known-answer
  checks. No external archive, extraction to disk, client evidence, system data or production tooling was examined.
prerequisites:
- Basic file identity and digests
- Authorized disposable training environment
- Python 3.12
related:
- sha256-file-manifest-verification
- ooxml-package-story-provenance
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
content_sha256: 8852fdc1e0eb4eab728f04e5ecc11a263eff6fae2fdae7da410076ed9b24e82e
---

An archive is not always equivalent to a directory tree. A directory view normally provides one name for a particular directory entry within its namespace. A TAR stream can instead contain several member records bearing the same name. A forensic workflow that converts those records into a name-keyed spreadsheet or a directory of derived files may unintentionally erase the distinction between successive archived observations. This is a representation problem, not inherently evidence of tampering.

This exercise makes the distinction observable using only invented regular files in two memory-resident TAR streams. It is a source identity exercise, not an archive recovery procedure or an endorsement of extracting unfamiliar archives. It reads none of the examiner's files and does not extract to disk.

## Separate source identity from the name displayed by a tool

The [Python 3.12 tarfile reference](https://docs.python.org/3.12/library/tarfile.html#tarfile.TarFile.getmember) documents the difference between looking up a member by name and iterating the members. Its name lookup chooses the last occurrence when more than one record has that name. The [getmembers reference](https://docs.python.org/3.12/library/tarfile.html#tarfile.TarFile.getmembers) documents archive-order enumeration. That distinction describes Python's API, not the policy of every archive reader or archive format. A result presented as the contents of `report.txt` should identify which occurrence was selected.

At least four different identities may be involved:

| Representation | What identifies it | What it cannot establish by itself |
|---|---|---|
| Preserved TAR byte stream | Whole-stream digest and independently recorded acquisition identity | Which member was used in a later derivative |
| Individual member record | Source archive, ordinal, format-aware locator and record metadata | That its path is unique or content was in use |
| Member payload | Digest and length of the particular regular-file bytes | That identical bytes came from the same source record |
| Derived file or report row | Transformation, selection rule and destination identity | That every archived occurrence is represented |

Record all four stages when the question requires distinguishing earlier from later member observations. A name collision does not prove when the archive was created or whether any member version was ever installed, used or visible in a source filesystem. Conversely, a unique name inventory is not proof that each name appeared only once.

## Work from a controlled synthetic record set

The teaching archive contains three intentionally uncomplicated USTAR entries. The first and third names repeat; their payloads differ. The second is unrelated. All timestamps and names are invented. The second archive reverses the first and third entries without changing their payloads or metadata. This bounded reversal makes the expected result knowable before running the reader.

| Ordinal in A | Regular-file name | Literal invented payload |
|---:|---|---|
| 1 | `report.txt` | `first` followed by newline |
| 2 | `notes.txt` | `note` followed by newline |
| 3 | `report.txt` | `second` followed by newline |

Download [the closed exercise](/assets/labs/tar-member-review/review.py), [execution transcript](/assets/labs/tar-member-review/results.txt) and [scope notes](/assets/labs/tar-member-review/README.md). Inspect the source first. In an isolated local teaching directory, run:

```sh
python3 review.py
```

The program does not take a path, write an archive to the filesystem, use a network or execute a member. It calls `getmembers()` once per generated archive, reads each specific regular-file `TarInfo` object using `extractfile()` to obtain its bytes, and separately uses the name-based lookup documented above. Here the controlled source format makes the reported uncompressed header offsets meaningful. Do not reinterpret an offset reported for an arbitrary compressed stream or a different TAR dialect as a physical disk address.

The following transcript is from the actual local CPython 3.12.16 execution. A second process produced identical output.

```text
Python 3.12.16
1 report.txt header-offset=0 sha256=b640e840b19d378660b32fb51ae18d67dccb4a8596a29e7bd72c1b2ae5928f41
2 notes.txt header-offset=1024 sha256=389ed6887e49a315f706f6c2b931b1dcf0d797c91437124f32eb98555c669758
3 report.txt header-offset=2048 sha256=480c2336b410f1ad5f8bf1b28944490255804b65350c527787e74ebdd511e3a4
PASS: three member records in archive order
PASS: two distinct report records retain different bytes
PASS: header offsets locate three distinct records
PASS: name lookup selects final report in archive A
PASS: reversing report order changes name-selected bytes
PASS: member name and byte multiset unchanged by order reversal
PASS: whole archive SHA-256 differs
7/7 known-answer checks passed
```

In this fixture, a report generated from every member record will show three entries. A dictionary keyed only by member name would have room for two keys. Name lookup selects the final `report.txt` in the archive order, so reversing those two member occurrences changes the selected bytes even though the multiset of names and payloads stays the same. The complete archive digests differ because archive order is part of the serialized representation. The seven checks establish exactly those facts about these two generated archives and this implementation. They are not a benchmark and do not qualify a parser for every archive.

## Design a defensible archive review

Before interpreting a preserved archive in an authorized examination, clarify the provenance of the container. It might be an original backup stream, an export generated by another service, a derivative created during examination, or a reconstructed subset. Record its source identifier, byte count, digest, scope and collection method according to the preservation record. Preserve the original unchanged and have an authorized examiner determine safe tooling for any unfamiliar format or content.

For the proposed inventory, specify the input representation and tool version, whether the enumeration is complete, the member ordinal and applicable logical offset, raw and interpreted path fields where available, record type, length, and any payload digest computed for the exact record. Format-dependent metadata can require separate treatment; a regular-file payload calculation is not a digest of its header, padding or surrounding metadata. Record whether a logical record contains actual bytes or a reference to other data. Keep duplicate-name rows separate and report incomplete or unreadable records instead of silently dropping them.

Then reconcile the derived outputs to that ordered inventory. If a tool's report claims one row per distinct name, leave it as just that, and do not describe it as one row per archived member. If a selected report is linked to a specific member, record the selection criteria and source locator. If a different tool yields different counts, investigate each representation's semantics and error handling before assigning a cause.

For unfamiliar archives, do not generalize the exercise to extract or open them. The [Python documentation on extraction filters](https://docs.python.org/3.12/library/tarfile.html#extraction-filters) explains that extraction has security issues and that filtering has limitations. This exercise deliberately avoids extraction, special member types and untrusted content. Real handling requires approved read-only source access, an appropriate isolated environment, resource limits, tested tools and a documented response to rejected records. No modification, deletion or restoration operation follows from an inventory result alone.

## Acceptance and reporting

A reviewer should be able to answer these questions without being given the original examination conclusion:

1. Which source object and tool version produced the ordered member inventory?
2. Was the reported count a member count, a unique-name count or a number of derived files? Which exclusions or failures were recorded?
3. For any repeated name, exactly which member record supplied the reported payload? Is that mapping independently reproducible?
4. Does the digest describe the complete archive, a member payload, or a derived file? Has that identity been confused with origin or authorship?
5. Can another reviewer reproduce the relevant transformation from the preserved object and named method, without acquiring new data merely to make the counts agree?

In a training report, a supportable observation is that the generated archive A contains two regular-file records named `report.txt` and the tested Python name lookup selected the later one in the archive's record order. It is not supportable to say a specific person updated the report or that its final version was necessarily used by an application. The scope, existence of duplicate names, and selected bytes are established in the closed fixture; causation, historical use and source authenticity are outside the test.

## Limits and further reading

This lab is deliberately small: uncompressed USTAR records, explicit regular-file metadata, known lengths and benign payloads. It does not test GNU or PAX extensions, sparse or linked members, corrupted records, nested archives, compression, damaged media, malicious input, different filesystem naming rules or other tools. Preserve raw records and note unsupported interpretations in actual work. Python documentation and its version-specific API were reviewed December 31, 2026. No native TAR CLI, third-party extractor, source storage device or forensic case was evaluated. For independent source and derivative identities, continue with the [SHA-256 package manifest guide](/writing/sha256-file-manifest-verification/) and [finding reproducibility record](/writing/forensic-finding-reproduction-record/).
