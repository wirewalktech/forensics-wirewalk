---
title: 'FITS research-data evidence: qualify primary and extension HDU coverage before
  interpreting an image'
seo_title: 'FITS Forensics: Header and Data Unit Coverage, Blocks and Extensions'
description: Review FITS 4.0 header and data units using tiny generated integer arrays,
  aligned prefix and missing-block checks without actual scientific observations.
slug: fits-hdu-block-coverage-evidence
permalink: /writing/fits-hdu-block-coverage-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0247
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- File formats
- Specialized systems
- Digital preservation
- Evidence quality
tools:
- FITS
- Python
- SHA-256
platforms:
- Cross-platform
artifact_types:
- FITS header and data units
- Image arrays
- Data export receipts
filesystems: []
methods:
- Representation reconciliation
- Byte-range reconciliation
- Known-answer validation
level: Intermediate
use_cases:
- Research data preservation
- Examiner training
- Technical evidence review
version_scope: IAU FITS Standard 4.0, sections 3, 4 and 7; NASA FITS primer; CPython
  3.12.16; fixed primary and IMAGE extension one-axis BITPIX=8 teaching records only.
execution_status: Eleven generated-byte Python known-answer assertions passed. No
  Astropy, CFITSIO, native telescope instrument, actual scientific data or full FITS
  validator tested.
prerequisites:
- Basic byte extents
- Integrity verification
- Authorized classroom environment
related:
- png-chunk-inventory-evidence
- dicom-file-meta-dataset-identity-evidence
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
content_sha256: 0be8932c0f7212cfb67958c0d819714f074261e6bed0daf24f7dca81b2cd1b59
---
Scientific data archives may contain multiple measurement arrays, calibration tables, uncertainty maps and technical descriptions inside a single delivered container. Reading the first available image can be correct for a narrow analysis but not necessarily sufficient for preservation or verification of the original research-data package. An examiner should identify the exact sections used, what was not processed and what separate evidence describes scientific provenance.

This article considers FITS, the Flexible Image Transport System. It is a controlled classroom illustration of byte and structure scope, not an assessment of astronomical data, calibration, a research claim or a third-party tool. The data are five invented small integer values and fixed header cards. There are no actual laboratory, clinical, telescope or personal records.

## Identify header and data structures

The [IAU FITS Standard 4.0](https://fits.gsfc.nasa.gov/standard40/fits_standard40aa-le.pdf), especially sections 3, 4 and 7, specifies the primary header/data unit and optional subsequent extensions. A header and data unit (HDU) may consist of a header with no data. The standard describes FITS blocks of 2,880 bytes. A header contains 80-character ASCII cards and occupies complete blocks; the required END card terminates the meaningful header, with fill to the block boundary. The structure of an associated data unit follows the header's declaration. See also the [NASA FITS primer](https://fits.gsfc.nasa.gov/fits_primer.html) for an introductory overview of headers, data arrays and extensions.

Do not equate a data-array row count with a count of physical observations or exposures. Some extensions are not arrays at all. The full standard allows formats and conventions that this exercise intentionally does not support.

A stable file identifier and whole-byte digest are the starting point for an export or preserved copy. A manifest or export receipt should specify the source generation and separately expected HDUs, if known, so that successfully reading one unit is not mistaken for confirmation of the entire expected set. Recording a primary HDU digest can assist a limited comparison; it is not a digest of all extension units or of an external catalog.

## Document the comparison unit

In the narrow generated fixture BITPIX is 8, NAXIS is 1, and NAXIS1 specifies the number of array elements. The data elements take one byte each. The first array has three bytes and the second has two. Both occupy a full 2,880-byte data block because of fill. Each generated header occupies one complete block. The simple image extension includes the required PCOUNT and GCOUNT declarations used in this exercise.

The exact byte scopes are different from the logical array values. In a general investigation, preserve the raw bytes separately from any decoded array and record the interpretation, byte order, scaling, masks, missing-value conventions and tool/version if the result depends on them. A consumer that recognizes an image may not interpret every additional metadata or table structure. A comparison of interpreted values alone is not an identity check of the received original, and it cannot establish instrument calibration or authorship of scientific results.

## Closed teaching experiment

Save these files together in a disposable folder. The script produces only manufactured FITS-like byte objects in memory that follow the specified limited image structure. It does not accept external inputs or make network requests. Inspect before execution.

- [Fixed Python exercise](/assets/labs/fits-hdu-block-coverage-evidence/lab.py)
- [Readme and limitations](/assets/labs/fits-hdu-block-coverage-evidence/README.md)
- [Recorded output](/assets/labs/fits-hdu-block-coverage-evidence/observations.txt)
- [SHA-256 manifest](/assets/labs/fits-hdu-block-coverage-evidence/SHA256SUMS)

With GNU coreutils and CPython 3.12.16:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Construct two arrays, concatenate the generated primary and extension units, and compare a second object whose extension value differs. Then compare the aligned primary-only prefix and a negative control that removes the extension data block. The classroom inventory checks a deliberately tiny subset with single header and data blocks, a one-axis unsigned 8-bit array, and fixed required fields. The generated input scope is deliberately known in advance.

The following selected lines are recorded from the actual local run, not simulated results:

```text
PASS primary extent: 5760
PASS multiple HDU extent: 11520
PASS first HDU bytes identical: True
PASS whole files differ: True
PASS extension data differs: True
PASS aligned primary prefix can be parsed: True
PASS partial block: not integral blocks
PASS missing extension data: missing declared data block
11 known-answer checks passed
```

Retain the complete output, including its offset inventory and invalid header-fill control. This demonstrates selected fixed byte checks, not a FITS implementation certification or measured performance.

## Trace the physical and logical ranges

The ranges use zero-origin half-open coordinates. The first three data values are 01 02 03 in hexadecimal; the second two are 04 05. They are arbitrary numerical fixture elements, not observations.

| HDU | Header extent | Logical array bytes | Data block end |
|---|---|---|---:|
| Primary | [0,2880) | [2880,2883) | 5760 |
| Extension | [5760,8640) | [8640,8642) | 11520 |

The first data block's remaining bytes are fill. Appending the second unit doubles the object's physical size in this fixture. Changing one extension element leaves the entire primary unchanged, but the complete object differs. An aligned primary prefix is acceptable to the limited local inventory by itself; this does not establish that the prefix is the originally expected transfer. A separate upstream receipt can establish that another HDU was expected even if a saved copy is independently readable.

Removing the final 2,880-byte data block leaves the file length aligned to the block boundary but the retained extension header still declares data. The exercise rejects that representation rather than treating block divisibility as sufficient. The nonblank header-fill control separately shows a structural inconsistency in the generated subset. In real data, investigate version and scope using an authorized, appropriately qualified parser and do not silently discard unexplained bytes.

## Examiner record for research-data preservation

Use a per-source worksheet to record the exact file ID, acquisition scope, byte length and digest. Record observed HDU ordinal, header interval, declared type, dimensions, data interval, fill and parse warnings. For decoded output, identify the tool, version, selected HDUs, settings and result identity. Preserve any externally supplied dataset release identifier, instrument configuration, calibration reference, pipeline version or expected inventory separately from what the binary structure establishes. Missing upstream inventory stays unknown rather than being inferred from observed records.

A second reader should be able to reproduce exactly which bytes and which interpreted values supported a claim, including failed checks and parser limitations. Scientific accuracy, publication priority and author attribution require external evidence. The scope of actual evidence collection or preservation decisions should be determined by the responsible data custodian and qualified examiner under the applicable authorization.

## Acceptance and limitations

Repeat the eleven checks. Explain why equal primary bytes do not establish equal complete data packages, why block alignment alone cannot establish completeness, and why a valid-looking primary prefix does not prove the absence of omitted extensions. The fixture supports neither real FITS parser robustness nor full standard conformance: no table, compressed image, NAXIS=0, multi-axis image, multiple header blocks, larger data arrays, scaling, checksum convention, non-image extension or telescope pipeline was tested. Use the [manifest methodology](/writing/sha256-file-manifest-verification/) and [finding reproduction record](/writing/forensic-finding-reproduction-record/) to qualify any future authorized implementation.
