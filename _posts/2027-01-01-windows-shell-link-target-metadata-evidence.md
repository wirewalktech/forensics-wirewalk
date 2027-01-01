---
title: 'Windows Shell Link (.LNK) evidence: distinguish shortcut metadata from target-file
  observations'
seo_title: 'Windows LNK Forensics: Shell Link Target Metadata and Evidence Limits'
description: Review a lawfully acquired Windows .LNK file offline, reconcile its target
  metadata and optional structures, and distinguish stored references from file access
  or execution evidence.
slug: windows-shell-link-target-metadata-evidence
permalink: /writing/windows-shell-link-target-metadata-evidence/
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Windows artifacts
- Endpoint evidence
- Evidence quality
- Filesystems
tools:
- Offline binary-format parser
- Evidence worksheet
platforms:
- Windows
artifact_types:
- Shell Link file
- Target metadata
- File timestamps
- Path reference
filesystems:
- NTFS
methods:
- Artifact structure validation
- Timestamp qualification
- Source reconciliation
level: Intermediate
use_cases:
- Workstation evidence review
- Evidence interpretation
- Report reproducibility
version_scope: Microsoft Shell Link binary-file specification MS-SHLLINK revision
  10.0 (published November 21, 2025). Windows release, producer and parser implementation
  must be established separately for each exhibit.
execution_status: Documentation-reviewed methodology and invented tabletop; no Windows
  host, shortcut, executable, native parser or network target was accessed or tested.
prerequisites:
- Windows filesystem and timestamp concepts
- Safe offline evidence handling
- Distinction between original artifact and derivative
related:
- windows-prefetch-execution-evidence-limits
- ntfs-mft-reference-sequence-evidence
- normalize-timestamps-without-inventing-a-timeline
- forensic-finding-reproduction-record
doc_id: WW-F-A-0111
content_sha256: d71474dd3d0d00ebe8b1a139a6f9397a2560b523299780362fffe22b1b59c6ca
---

A Windows Shell Link can preserve references and properties associated with another data object. For a forensic reviewer, the interesting question is narrower than "what does this shortcut launch?" It is what the acquired bytes actually encode, when that information might have been recorded, and what independent observations support any conclusion about the referenced object.

This reference is for already supplied, authorized evidence and classroom records. Do not open an unknown shortcut in Explorer, invoke its target, resolve a network share, render an untrusted icon, or execute any stored command. A shortcut is data for offline inspection. Work on a verified copy using an isolated, approved parser with network access disabled; preserve the original and never write corrected values into it.

## 1. Inventory distinct objects before interpreting the timestamp

The [Microsoft Shell Link binary-file specification][spec] defines a file containing reference information for another object. Section 2.1 describes the fixed header and related fields. The following are three separate observations; they must remain separate in a timeline:

| Object or observation | Evidence location | Interpretation boundary |
|---|---|---|
| Shortcut file itself | Filesystem record and bytes of the acquired .LNK | A filesystem timestamp describes the shortcut object under that filesystem's semantics |
| Encoded target metadata | Fields in the ShellLinkHeader and optional structures | Reports what the link stores about a referenced target; not an independent read of the target |
| Actual target file | Independently acquired file, filesystem record or other authoritative observation | Can corroborate the existence and properties of a particular file in a specified acquisition |

The [ShellLinkHeader reference][header] defines three target timestamp fields: CreationTime, AccessTime and WriteTime. They use UTC FILETIME representation. A zero timestamp is defined as an unset corresponding value; do not translate it to an observed event at the start of the FILETIME epoch.

The header also contains a four-byte unsigned FileSize field. A target larger than 4,294,967,295 bytes is represented by only its low 32 bits. A shortcut reporting 16 bytes therefore does not establish that the corresponding file had an actual length of 16 bytes. A larger file of length 4,294,967,312 bytes has the same low 32-bit value. Compare source time, acquisition identity and actual filesystem size independently before making a size claim.

Record the original integer values, decoded representations, display timezone and conversion method. Retain the precision of the underlying value where supported; precision does not establish clock accuracy. When a reader exports a formatted date without the raw value, obtain a retained raw-field observation through an approved validated method or report that limitation.

## 2. Validate structural presence and provenance

The format header has an expected length of 76 bytes and designated class identifier. These are useful format checks, not a guarantee that a complete, genuine shortcut follows. [LinkFlags][flags] governs which optional structures are expected. For example, HasLinkTargetIDList indicates whether an item identifier list is stored, and HasLinkInfo governs the presence of a LinkInfo structure. String encodings depend on the applicable structure and flags.

For LinkInfo, the [format reference][linkinfo] describes header and structure sizes, path-related offsets and optional volume or network-location information. It distinguishes local base path, network relative link and suffix fields, with optional Unicode representations. Relative-path information in a different optional field is not interchangeable with every representation in LinkInfo.

An offline reader should check declared offsets against the structure's boundary before interpreting string data. Do not accept an apparently plausible path found by a generic strings search as a structurally validated target. Record the exact source field, bytes or offsets, encoding and parser diagnostics behind each reported representation.

A review worksheet should distinguish:

- **Declared present and parsed:** structure is indicated and its required extent was successfully read.
- **Declared absent:** observed flags do not indicate the structure; other reference fields may still exist.
- **Declared present but unavailable:** the candidate extent is incomplete, invalid, unrecognized or not supported by the reader.
- **Parser-derived display:** normalized or combined value computed for convenience, with original fields preserved separately.

A local path may be stored using a particular drive designation from a particular environment. A network-related representation documents a stored reference, not contact with that destination. A path string may have become stale through rename, movement or changes in the environment; it is not a stable content identifier. Do not follow it to determine whether it currently resolves.

## 3. Offline review procedure and acceptance gates

1. Define the question and acquisition boundaries. Identify the supplied source volume or authorized image, acquisition time, filesystem context, original artifact path, file identity and digest.
2. Preserve source bytes and filesystem metadata as separate exhibits. Create a verified derivative; use a known-safe, version-recorded reader in an isolated environment. If format support is uncertain, seek a qualified examiner rather than opening the shortcut.
3. Record the header validation and encoded timestamps and size. Retain unset values and parser failures; do not silently coerce them to dates, empty strings or zero-length files.
4. Record optional structures and their reported representations without performing target resolution. Keep derived path, raw fields and alternative values separate. Validate internal structure lengths before considering derived output.
5. If a target file is independently present in a separately authorized acquisition, reconcile by source scope, file identity, size, digest and known time semantics. A path match alone is insufficient.
6. For an alleged opening or program launch, look for independent evidence appropriate to that assertion and collection interval. The [Prefetch review](/writing/windows-prefetch-execution-evidence-limits/) explains why a different artifact source has its own coverage and interpretation constraints. The [NTFS file-reference guide](/writing/ntfs-mft-reference-sequence-evidence/) discusses identity reuse.
7. Record contradictions and limitations before writing a finding. Describe any source unavailable for comparison and identify which conclusions remain conditional.

A good regression test for a reader is a closed fixture with known header values, absent optional structures, incomplete fields and independently checked representation. Do not substitute a successful parser exit code for semantic validation. If readers disagree, review the relevant field and specification rather than selecting whichever output supports a preferred conclusion.

## 4. Fictional tabletop: three seemingly similar records

These records are a manually invented worksheet, not shell-link bytes or output from any Windows tool. The identifiers and path labels are fictional, do not refer to executable destinations and need not be resolved.

| Record | Shortcut filesystem observation | Encoded target observation | Structure result |
|---|---|---|---|
| A | Acquired shortcut object L1, filesystem time 13:15 UTC | WriteTime 11:30 UTC, FileSize 16 | LinkInfo present, local path components parsed |
| B | Acquired shortcut object L2, filesystem time 13:15 UTC | AccessTime zero, FileSize 16 | LinkInfo declared, extent truncated |
| C | Independently acquired file F7 | Filesystem size 4,294,967,312 bytes | File content digest independently observed; same display name as A's target |

**Questions.** Can the two link records be deduplicated because they share size and filesystem time? Can B prove a target was accessed at the beginning of the FILETIME epoch? Does C's size conflict necessarily eliminate it as a candidate? Does A show the target was opened at 13:15 UTC?

**Answer key.** No to all four. A and B have distinct supplied artifact identities, and B lacks a successful path parse. B's zero access value is unset. C's larger length shares the same low 32 bits with A's encoded value; it is compatible on that single property but not established as the same target or the same version. The shortcut's own observed filesystem time is not an independent target-access observation. No data in the tabletop establishes a person or an access action.

## 5. Reporting the bounded finding

For the invented A record a defensible statement is: "The supplied shortcut derivative includes a locally described target reference and encoded target write timestamp of 11:30 UTC. That timestamp belongs to the target information retained in the link, not to an independently acquired target. The supplied materials do not establish that the named object was opened at 13:15 UTC or who operated the system."

An examiner might subsequently corroborate a target with an independently acquired filesystem record, clock evidence, operation-specific telemetry and a documented examination. Do not treat those as observations that already exist.

Retain the acquisition context, original hash, tool/version and parameters, field offsets, raw values, source timezone context, parser warnings, reported representations and independent evidence references. The [finding reproduction record](/writing/forensic-finding-reproduction-record/) supplies a complementary method for presenting an auditable conclusion. Seek a qualified examiner for ambiguous or disputed evidence.

## Primary references

Reviewed January 1, 2027. Microsoft MS-SHLLINK revision 10.0, published November 21, 2025:

- [Shell Link binary-file format and published revision][spec].
- [Section 2.1, ShellLinkHeader][header].
- [Section 2.1.1, LinkFlags][flags].
- [Section 2.3, LinkInfo][linkinfo].
- [Section 2.2, LinkTargetIDList][idlist].

These sources specify binary structures; they are not an experimental validation of a particular Windows version's shortcut-creation behavior or an individual parser.

[spec]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943
[header]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15
[flags]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/ae350202-3ba9-4790-9e9e-98935f4ee5af
[linkinfo]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/6813269d-0cc8-4be2-933f-e96e8e3412dc
[idlist]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/881d7a83-07a5-4702-93e3-f9fc34c3e1e4
