---
title: 'FTK Imager evidence qualification: image verification and acquisition error coverage'
seo_title: FTK Imager Hash Verification and Acquisition Coverage
description: Separate integrity verification of a forensic image from original-read completeness,
  documented source geometry, segment handling and error records.
slug: ftk-imager-verification-acquisition-error-coverage
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0077
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ftk-imager-verification-acquisition-error-coverage/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Disk and device evidence
- Evidence quality
- Evidence preservation
- Tool validation
- Storage
tools:
- FTK Imager
- SHA-256
platforms:
- Windows
artifact_types:
- Forensic image
- Image segment manifest
- Hash verification report
- Acquisition error record
- Source geometry record
filesystems: []
methods:
- Image verification
- Coverage assessment
- Integrity comparison
- Error-range reconciliation
level: Intermediate
use_cases:
- Examiner training
- Disk acquisition review
- Investigation reporting
version_scope: Exterro FTK Imager product FAQ, historical FTK 7.4.2 user guide pages 102 and 136,
  NIST IR 8354 (November 2022), NIST 2007 faulty-sector study and October 2016 CFTT FTK Imager v3.4.2.6
  report reviewed December 31, 2026. Distinguish historical tests from the current product; no present
  binary/version validated.
execution_status: Documentation-reviewed method and fictional arithmetic tabletop only. No FTK Imager
  instance, source device, image, damaged media, hash utility, acquisition or recovery was tested.
prerequisites:
- Evidence preservation foundations
- Basic image/container and sector concepts
- Supplied image records from an authorized source
related:
- build-an-evidence-preservation-record
- sha256-file-manifest-verification
- sleuth-kit-disk-image-partition-offsets
- ssd-nvme-deallocation-recovery-evidence-limits
content_sha256: d2f9902798313a62c055bd16d20a7348facea728013a10cf5601c56810de2c5f
---

A forensic image that passes its integrity check can still contain gaps from the initial acquisition. A digest describes a specific representation of bytes. It cannot prove that the acquisition method received every requested source sector, or that a substitution made during a read error represents the original data. FTK Imager is a useful context for distinguishing two questions: whether the preserved image can be read and whether it completely represents the intended acquisition scope.

Exterro's [FTK Imager product documentation](https://www.exterro.com/digital-forensics-software/ftk-imager) describes imaging and hash validation and identifies MD5 and SHA-1 as supported validation functions. Those claims are not used here to assert the behavior of a specific installed release. The older Exterro [FTK 7.4.2 user guide](https://www.exterro.com/uploads/documents/FTK_7.4.2_UG.pdf#page=102) discusses verification of image integrity in the related FTK product. It is a historical explanation, not a current Imager menu guide. This article does not recommend device acquisition or mounting operations; it begins with an already authorized image and its preservation records.

## 1. Identify what the image claims to represent

A whole-device acquisition, partition acquisition and selected-item collection are different scopes. Review the original record for the source identifier, acquisition scope, source interface and logical sector geometry where applicable, selected representation, time interval, and tool/version. Record the path from physical or logical source to the preserved image. The historical [FTK evidence-information guide](https://www.exterro.com/uploads/documents/FTK_7.4.2_UG.pdf#page=136) includes evidence identity, acquisition software, geometry and hashes among the tracked fields.

Source geometry must have a denominator: which device or partition was identified as the source, and how was the expected size established? Multiplying a known sector count by the declared logical bytes per sector gives an expected byte count only for that sector-addressed region. A compressed container's file size is not that expected count. Do not confuse disk logical sector size with the storage device's physical sector size or filesystem allocation unit.

Where the original documentation is incomplete, qualify the acquisition scope as unresolved. The mere presence of a boot record or filesystem within an image does not establish that every other region was included.

## 2. Record two separate integrity relationships

The first relationship concerns a verification result for the image representation: identify the algorithm, reference digest, freshly observed digest, and exactly what byte stream each value refers to. A report label such as “verified” is insufficient without its byte scope. Some image formats store values about the reconstructed source data, while hashing the container file measures its stored bytes, including any image-format metadata and compression. Values from those two operations are not directly comparable.

The second relationship concerns the custody of the stored image segments and supporting reports. For independently hashing each complete received file, use a documented contemporary algorithm such as SHA-256 according to the practice's approved method. Preserve segment identities, sequence, lengths and each digest. This enables checking transfer and storage of the same representation. Do not convert an old MD5 or SHA-1 digest into a supposed SHA-256 result; compute an independent value over the specifically identified bytes when authorized. A new digest taken today is a present reference, not proof of the condition of a file before it was received.

When an image is segmented, open or verify only an authorized working copy with all recorded components available. Any missing segment, unreadable file, or mismatch is a reason to stop and preserve the discrepancy, not to repair the retained item in place.

## 3. Review acquisition exceptions before drawing conclusions

NIST's [Scientific Foundation Review of Digital Investigation Techniques, IR 8354](https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8354.pdf) describes historical acquisition-tool test issues, including omission of readable parts of media near read errors. The earlier [Lyle and Wozar faulty-sector study](https://www.nist.gov/publications/issues-imaging-drives-containing-faulty-sectors) establishes that some tested tools and interfaces omitted sectors adjacent to unreadable ones. This is not a universal defect claim about modern FTK Imager. It is an evidentiary reason to examine the exact acquisition record rather than equating “error count” with all affected bytes.

The [October 2016 CFTT FTK Imager v3.4.2.6 report](https://www.dhs.gov/sites/default/files/publications/1491_508_Test%20Report_NIST_Disk%20Imaging_FTK%20Imager%20v3.4.2.6_October_14_2016.pdf) documents a historical faulty-sector test of that version. Its stated faulty-sector test compares the clone against the reference, with known faulty sectors accounted for as expected differences. The report's source media, configuration, denominator and evaluation method matter; a reported difference at a known faulty sector is not by itself a defect in the tool. It should not be used to calculate a failure rate for other devices or versions. Wirewalk did not repeat that test or execute FTK Imager.

If an acquisition log describes specific failed-read ranges, preserve those coordinates and the coordinate origin. If it only reports a broad error count, do not turn that count into an invented sector map. Treat the absence of an error list as unestablished coverage, not zero errors. Where the log documents substitute bytes or missing areas, retain that distinction in the record. The verification result alone cannot reconstruct the individual original values.

## 4. Work a synthetic range example

These values are invented and are not FTK output or a claim about its fill behavior.

Suppose a training case identifies a 10,000-sector addressable source at 512 bytes per sector. The planned byte scope is 5,120,000 bytes. Its fictional acquisition report identifies substitute ranges 100–107 and 104–111, inclusive, and states they refer to the same address space. The combined affected span is 100–111: twelve sectors, or 6,144 bytes, not sixteen sectors. The overlapping portion must not be double counted.

If the stored logical stream includes replacements for all twelve sectors, it may still be exactly 5,120,000 bytes. A matching verification value would establish the reproducibility of the stored representation under the defined algorithm, not the correctness of the replaced bytes. The underlying contents at those coordinates would remain unknown.

Now suppose the source was actually partition-relative, but the report's ranges were device-relative. The exercise no longer establishes whether the twelve sectors intersect that partition. Obtain an authoritative coordinate mapping or keep the intersection unresolved. Do not guess an offset based on common partition alignment.

Finally, suppose the error record is absent and a later digest of the container matches an earlier transfer manifest. This is useful custody evidence, but it cannot establish an error-free acquisition. These three examples demonstrate independent acceptance conditions.

## 5. Review gate and reporting

The preservation gate confirms the expected components are present and their stored-byte identities match the documented handoff. The verification gate identifies the interpreted image stream and its specific integrity result. The coverage gate establishes the selected scope, expected representation, source-read exceptions and limitations; no image hash replaces it.

Where all three gates cannot be met, preserve the material and give a bounded finding. For the fictional exercise: “The acquired representation passed its recorded digest comparison; twelve documented sectors in the specified source address space were represented by substitute bytes. Their original contents remain unestablished.” Report whether the error range intersects any material observation only when the mapping has been independently qualified.

Any need for further acquisition, a failing device, or interpretation requiring recovery specialists calls for an authorized plan and qualified review. This article presents no evidence of successful recovery, current-version tool performance, or a universal fault-handling policy. It gives a repeatable way to distinguish integrity observations from acquisition completeness.
