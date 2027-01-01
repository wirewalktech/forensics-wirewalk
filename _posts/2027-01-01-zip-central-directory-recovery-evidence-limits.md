---
title: 'ZIP recovery evidence: reconcile local records, central directory and partial
  archive reads'
seo_title: 'ZIP Archive Forensics: Central Directory and Recovery Evidence Limits'
description: Assess incomplete or damaged ZIP archive evidence by separating structural
  records, member verification, recovery scope and archive-level authenticity.
slug: zip-central-directory-recovery-evidence-limits
permalink: /writing/zip-central-directory-recovery-evidence-limits/
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
doc_id: WW-F-A-0123
content_type: Research & Evidence Methods
format: Technical reference and recovery acceptance worksheet
topics:
- Backup and recovery
- Evidence preservation
- Evidence quality
- Document evidence
- Data formats
tools:
- ZIP
- Python zipfile
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- ZIP container
- Local file header
- Central directory
- Recovery report
- Member digest
filesystems: []
methods:
- Declared and observed membership reconciliation
- Integrity review
- Recovery result classification
level: Intermediate
use_cases:
- Authorized backup archive review
- Recovery feasibility assessment
- Evidence package validation
version_scope: PKWARE APPNOTE final version 6.3.10 (November 1, 2022); preliminary
  6.3.11 (November 6, 2026) identified but not used as a final standard. Python 3.12
  zipfile interface documentation retrieved January 1, 2027.
execution_status: Documentation-reviewed reference and fictional worksheet only; no
  ZIP archive, recovery program, decompression, encryption, parser or signature verification
  was executed.
prerequisites:
- Whole-file and content digests
- Basic archive format concepts
- Evidence preservation record
related:
- tar-member-order-and-duplicate-name-evidence
- ooxml-package-story-provenance
- sha256-file-manifest-verification
- backup-restore-evidence-acceptance
content_sha256: 9ee26878f857c93a12ce05681fb08fe044e12d2316d137df0a7c87a03313977c
---

A damaged archive can be neither wholly useless nor a complete recovered backup. Individual records might remain readable even if an archive inventory is unavailable. Conversely, a conventional listing can succeed while a member's contents fail validation. The recovery result must be framed against the requested evidence question, not against the appearance of a recovered folder.

This reference addresses lawful review of supplied, static ZIP archive validation and recovery reports. It does not provide a salvage implementation, extraction instructions or methods to defeat access restrictions. Never execute a self-extracting archive, open recovered active content in an ordinary application, or unpack an unknown archive into a host filesystem. A separately approved investigation needs isolation, parser/resource limits and a documented authorization boundary.

## 1. Understand why the records serve different purposes

PKWARE's [APPNOTE final version 6.3.10][appnote] describes ZIP's record layout and integrity fields. The local header describes a member close to its stored data; the central directory organizes member metadata and references the corresponding local records. A terminal directory record establishes the central inventory boundary. Additional structures support features such as streaming, ZIP64 or split archives.

This provides several distinct observations in a recovery report:

| Reported object | Evidence to preserve |
|---|---|
| Received archive | Acquisition ID, byte count and cryptographic digest |
| End and central directory records | Parser version, offsets, counts, variant and validation result |
| Individual local record | Source location, reported member identity, bounds, flags and errors |
| Decoded member | Exact source observation, digest and CRC result if established |
| Reconstructed archive | New derivative identity, reconstruction method and omissions |
| Owner's expected backup manifest | Separately supplied scope and version, not inferred from the archive |

A central listing is information from one layer; it is not a completed read of every member. Likewise, a report of a plausible local record is not a substitute for locating and validating a complete central directory. Distinguish a syntactically recognized signature from a confirmed record boundary. Random or compressed contents can yield candidate byte patterns that a structurally qualified parser must reject.

## 2. Do not mistake format alternatives for corruption

The [format specification][appnote], especially sections 4.3–4.5, describes conditions that affect the interpretation of size and checksum fields, including post-data descriptors for streaming and the extended values used by ZIP64. A report that compares local and central fields without their flags and format context can generate false contradictions. In particular, a streaming layout does not necessarily declare its eventual sizes directly in the local header.

Review whether the producer distinguished classic ZIP and ZIP64, understood any descriptor-associated fields, and identified whether all expected split segments were present. Some variants use capabilities that a given library does not implement; an unsupported format feature is not proof that the original bytes were corrupt. The Python [3.12 zipfile reference][python], for example, supports ZIP64 but documents a lack of multi-disk archive handling. That is an implementation boundary, not a universal ZIP restriction.

Preserve plain descriptions of encrypted or unsupported objects as unexamined if no approved method is available. Do not infer file content, absence or wrongdoing from encryption, and do not seek passwords or access beyond the examiner's authorized process.

## 3. Validate by evidence layer, not by the word "OK"

An authorized validation report can answer several independent questions:

1. Can the inspected parser identify and interpret the archive structure?
2. Can it reconcile each claimed member with its corresponding storage location and bounds?
3. Has the actual member data been read successfully under documented limits, with its format-level integrity result preserved?
4. Are the resulting bytes equal to an independent expected member digest, if such a reference exists?
5. Does the archive contain the entire set required for the actual backup or preservation question?

The last two tests are not implied by the first three. CRC-32 is a format-level integrity check, not cryptographic source authentication. A SHA-256 digest of a recovered member fixes the new object's identity and permits an independent byte comparison; it does not establish that the earlier archive contained no other members or that the object was authored by a particular person.

Python's [zipfile reference][python] documents a method that checks member headers and CRC values. A producer's successful invocation of this method on an archive is useful only with the exact archive identity, tool version, scope and result recorded. It is not evidence that it compared against the owner-approved manifest, interpreted the surrounding application's backup format or authenticated a signature. A failure should distinguish archive-open errors, member-read errors, unsupported format features and resource limits rather than convert them into a universal "not recoverable" verdict.

## 4. Preserve the difference between member identity and destination path

A filename displayed in an archive listing is not necessarily a unique entry identity, and a naive extraction may normalize names, overwrite entries, drop duplicates or handle filesystem links and encodings differently. The original archive and its member inventory permit a reviewer to preserve these distinctions without extracting unknown records.

Ask for an inventory keyed by record order or an equivalent unambiguous source ID as well as the decoded filename. Preserve raw name information or a documented reversible representation when feasible. Retain the parser's encoding choices, any disagreement between representations and records of omitted members. Do not normalize two entries with the same displayed path into one observation.

Keep original and derivative hashes separate. A rebuilt archive may contain individually verified member bytes but new container metadata, member order and a different directory structure. This does not establish alteration of the original provided material, provided the rebuild is documented as a derivative.

## 5. A fictional recovery acceptance worksheet

Consider a training scenario in which a source inventory supplied separately by the custodian calls for three approved member objects: M1, M2 and M3. The following worksheet rows are invented to test the distinction between a successful member check and a complete backup. No archive or decoder was executed.

| Member | Reported evidence | Acceptance status |
|---|---|---|
| M1 | Full source extent accounted for; read, recorded CRC match and independent digest match | Specific member verified under the stipulated observations |
| M2 | Entry appears in supplied central directory, but member-data read did not complete | Not verified; retain error and unread scope |
| M3 | Not in supplied incomplete inventory; no independent member observation | Unknown, not demonstrated absent |

The examiner receives two more fictional reports. Report A states that the end record could not be validated, but one examined local record associated with M1 was independently reconciled and its content digest matched a separately supplied trusted digest. Report B states that a rebuilt ZIP opened and all its two listed entries passed CRC checks.

Neither establishes a complete backup. A supports the narrower M1 member observation, assuming all other stipulated evidence holds. B supports a limited integrity observation concerning the rebuilt derivative, but its membership cannot replace the source inventory. In particular, it does not show what happened to a third requested member.

An acceptance report should include a missing and unverified inventory. Treat any unresolved member as outside the verified recovery scope until the evidence supports an updated status.

## 6. Set recovery boundaries before commissioning another pass

If an actual damaged package requires further work, agree the exact source, authorized target data, handling limits, acceptance criteria and permitted recovery method with a qualified examiner. Preserve the original bitstream; work only with independently verified, isolated copies. Retain failed attempts and errors with the tool version, parser limits, resource policy, and the source ranges inspected or excluded. Do not repair the only copy or accept a lossy re-export as the original.

For a backup acceptance question, the strongest next check may be an independently established inventory from the relevant backup application or custodian, not a more aggressive search through the same bytes. A ZIP package may be a transport container for an application-specific object; the successful decoding of member bytes does not necessarily establish the application's own restore requirements.

A concise conclusion for the exercise: "M1 is individually verified under the described observations. M2 remains unread and M3 remains unestablished. The supplied reports do not demonstrate a complete reconstructed archive or a fully restorable backup." Do not claim person attribution, deliberate tampering or admissibility from record disagreement alone.

## Sources and reference scope

- PKWARE, [APPNOTE.TXT ZIP File Format Specification 6.3.10 (final)][appnote], November 1, 2022, sections 4.1–4.5. The [current APPNOTE endpoint][current] returned version 6.3.11, marked preliminary, revised November 6, 2026, when checked January 1, 2027; it is not treated as final here.
- Python Software Foundation, [Python 3.12 zipfile documentation][python], retrieved January 1, 2027, including supported formats and member-check behavior.

This is documentation review and a fictional tabletop exercise, not a recovery or benchmark result. No actual native tool or archive data was examined.

[appnote]: https://pkware.cachefly.net/webdocs/APPNOTE/APPNOTE-6.3.10.TXT
[current]: https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT
[python]: https://docs.python.org/3.12/library/zipfile.html
