---
title: 'GPT partition evidence: separate header and entry-array checksums from whole-image integrity'
seo_title: 'GPT Partition Table Evidence: Header CRC, Array CRC and Backup Scope'
description: Learn what GPT checksums cover, why a backup header alone is insufficient and how to qualify partition geometry
  with an offline known-answer exercise.
slug: gpt-header-array-crc-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0110
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/gpt-header-array-crc-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Storage evidence
- Disk imaging
- Evidence quality
- Partition tables
tools:
- Python
- zlib
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- GPT header
- Partition entry array
- Logical block
- Backup GPT
- CRC32
filesystems: []
methods:
- Checksum scope validation
- Geometry review
- Known-answer validation
level: Intermediate
use_cases:
- Examiner training
- Disk image review
- Acquisition scope verification
version_scope: UEFI Specification 2.11 section 5.3 (GPT header revision 1.0); CPython 3.12.16 closed synthetic checksum exercise
  with fixed logical geometry, not a GPT parser.
execution_status: Two byte-identical local Python runs of fixed invented header and array bytes, seven known-answer assertions.
  No partition table on disk, native tool, storage device, filesystem, actual image or recovery operation tested.
prerequisites:
- Evidence preservation foundations
- Basic partition and logical block concepts
- Python 3.12
related:
- sleuth-kit-disk-image-partition-offsets
- sha256-file-manifest-verification
- raid-member-and-logical-volume-evidence
- ftk-imager-verification-acquisition-error-coverage
content_sha256: b06e6157e26efa895419765403e3d2e5a1e544710333126daf802edb304530a2
---

A forensic image may contain a recognizable GUID Partition Table (GPT) signature and a header whose calculated CRC matches its recorded value. That is a useful internal consistency observation, but it does not show that the partition entries were acquired, that a redundant table agrees with the primary table, or that a partition's contents are intact. Each of those questions needs different evidence.

This reference explains the checksum boundaries described by the UEFI 2.11 specification and provides an intentionally small closed teaching exercise. It does not open a disk image, examine an existing partition table, generate a usable disk or attempt to repair one. The earlier [TSK image and partition offsets reference](/writing/sleuth-kit-disk-image-partition-offsets/) concerns geometry and partition-location interpretation; the present guide addresses header, array and redundant metadata evidence.

## Identify the preserved logical view first

[UEFI 2.11 chapter 5](https://uefi.org/specs/UEFI/2.11/05_GUID_Partition_Table_Format.html), particularly section 5.3, describes the GPT logical disk layout. It specifies primary and backup headers at separate logical block addresses (LBAs), with the primary at LBA 1 and the backup at the final LBA of the device. The headers refer to their respective entry arrays and the counterpart header. The logical sector size and device's reported extent therefore matter to the interpretation.

A source image with a known byte count but unknown logical block size is not sufficient to map every LBA to a byte offset. An image of a partition is also not necessarily an image of its containing disk. A logical volume produced by a RAID controller can present a different geometry than an individual member. Determine the source type, acquisition boundaries, original logical geometry when known, omitted or unreadable regions, and exact derivative identity before interpreting a table. Record the basis for each value, including whether it came from a source report or an independently validated observation.

In a real examination, a candidate signature at a byte location is not an independent validation of the logical view. Match the stated positions to the source geometry, schema and available bytes. Do not guess a block size merely because a familiar-looking header can be found.

## Separate the checksum questions

The specification defines a header size, its own CRC32 field, and a separate checksum for the partition entry array. In header revision 1.0, the fixed portion occupies 92 bytes. The header checksum computation uses the declared header-length bytes with the checksum field regarded as zero. The entry-array checksum instead covers the declared count multiplied by the declared entry size. Padding outside that range is not included in that checksum. Header and array validation are therefore distinct observations.

| Observation | What it can support | What it cannot establish alone |
|---|---|---|
| Header checksum agrees | The specified sequence of header bytes matches its recorded CRC under that calculation | Full block correctness, original disk identity or completeness |
| Entry-array checksum agrees | The specified available array bytes match the recorded array checksum | Contents or integrity of files and filesystems referenced by entries |
| Redundant header/array comparison | A scoped comparison of the two acquired metadata representations | Which version was historically intended or used without more provenance |
| Whole-image digest | Byte-level identity of the specific acquired representation compared with a recorded digest | That every original device block was acquired or readable |

CRC32 is designed as an error-detection check, not cryptographic authentication. Do not elevate a matching CRC to a verified chain of custody. The [SHA-256 manifest guide](/writing/sha256-file-manifest-verification/) deals separately with source and derivative identity and membership.

## Repeat the isolated checksum exercise

Download [the script](/assets/labs/gpt-checksum-coverage/review.py), [recorded output](/assets/labs/gpt-checksum-coverage/results.txt) and [scope notes](/assets/labs/gpt-checksum-coverage/README.md). Inspect the script first. It creates a 512-byte memory buffer and a 16,384-byte memory buffer to model selected header and array checksum fields, with an invented geometry. Neither is a preserved device or complete usable partition table. It processes only these fixed buffers and changed copies; no file or device paths are accepted. Run in an isolated training directory:

```sh
python3 review.py
```

The code fixes the teaching header size to 92 bytes and its entry array size to 128 records times 128 bytes. This intentionally tests the specified byte scopes, not arbitrary metadata, and does not parse source-supplied size fields. The seven expected decisions were checked before interpreting the result. The following is the actual output from two matching CPython 3.12.16 processes.

```text
Python 3.12.16
PASS: original header CRC matches
PASS: original entry-array CRC matches
PASS: bit change inside header coverage changes result
PASS: bit change outside 92-byte header coverage does not change header CRC result
PASS: bit change in entry array fails array CRC while header remains unchanged
PASS: truncated array rejected before checksum comparison
PASS: correct CRC does not certify entire containing logical block
7/7 known-answer checks passed
```

The fourth check shows that changing one byte outside the defined 92-byte header interval leaves the header CRC comparison unchanged. This does not mean that those additional bytes are valid under the format: reserved areas have separate requirements in the specification. The fifth check changes an array byte, which affects the array comparison but does not change the original header checksum result. These narrow known answers demonstrate why independent conditions cannot be substituted for one another. They do not demonstrate the reliability of a commercial parser or establish a method for damaged storage.

## Qualify redundant structures without reconstructing the source

The backup is not authenticated by its mere location. A qualified examination needs to distinguish the available primary header, available primary array, available alternate header and available alternate array. Each comparison has its own geometry, declaring structure, checksum and failure state. If the device view ends before the expected final block, mark the backup evidence as unavailable in that view rather than presuming absence from the original device.

The UEFI specification also discusses restoration behavior when one metadata copy is invalid, including changes that normal firmware or utilities may perform. Those normative operational requirements are not authorization to repair forensic evidence. Do not use a utility that may write or automatically repair an original. Obtain an approved read-only analysis plan and preserve an independent source copy. If reconstruction is necessary in a separately authorized examination, record it as a new derivative with exact tool/version, original and resulting hashes, inputs, settings and changes. No restoration is needed or permitted for the exercise.

For the following fictional comparison, suppose the source geometry is independently documented and the reported CRC results refer to the same preserved source. A missing array is distinct from a mismatch:

| Record | Observation | Defensible interpretation |
|---|---|---|
| A | Primary header CRC agrees; primary array unavailable | Header check supported; primary array check inconclusive |
| B | Primary header and array CRCs agree; backup bytes not retained | Primary checks supported; redundancy and full-device scope unresolved |
| C | Both header/array pairs have matching CRCs; decoded entry identities disagree | Both sets satisfy the observed checksum comparisons; conflicting metadata needs independent reconciliation |
| D | Both header/array pairs agree and geometry is consistent | Observed metadata checks supported; data-region integrity and historical authenticity remain independent questions |

No row establishes the location or recoverability of missing partitions, nor does disagreement establish intentional alteration. A retained backup may be stale; a current geometry may differ from an earlier view. Explain those possibilities as limitations or hypotheses rather than observed outcomes.

## Report checklist and limits

Document physical or logical source type, acquisition time, logical block size and basis, available extent, error-region list, validated header identity and positions, array coverage, independently observed checksums, redundant copy comparison and unresolved conflicts. Distinguish raw data from tool-decoded values. Identify which check was performed against which byte range and which source record supplied the expected CRC; preserve tool version and any normalization or reconstructed derivatives. Leave unknowns visible. The source acquisition's error coverage and package membership must be reviewed separately, as described in [image acquisition error coverage](/writing/ftk-imager-verification-acquisition-error-coverage/).

Primary source: [UEFI Specification 2.11, GUID Partition Table Disk Layout](https://uefi.org/specs/UEFI/2.11/05_GUID_Partition_Table_Format.html), especially section 5.3.2; reviewed December 31, 2026. The executed local exercise was confined to checksum comparisons of invented buffers. It is not a native disk acquisition, partition validation, filesystem analysis, boot test, recovery procedure, safety certification or performance test.
