---
title: 'macOS quarantine evidence: extended attribute coverage and provenance limits'
seo_title: 'macOS Quarantine Forensics: Extended Attributes, Metadata and Evidence
  Scope'
description: Assess quarantine metadata and exact extended-attribute acquisition separately
  from file contents, origin attribution and security-policy decisions.
slug: macos-quarantine-extended-attribute-provenance-evidence
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/macos-quarantine-extended-attribute-provenance-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- macOS artifacts
- Evidence preservation
- Evidence quality
- Filesystems
tools:
- Apple Foundation
- Extended attribute APIs
- Python
platforms:
- macOS
- Cross-platform
artifact_types:
- Extended attribute receipt
- Quarantine resource property
- Logical file digest
- Acquisition metadata
filesystems:
- APFS
- HFS+
methods:
- Acquisition scope comparison
- Byte-level integrity review
- Known-answer validation
level: Intermediate
use_cases:
- Endpoint evidence review
- Evidence preservation
- Examiner training
version_scope: Apple Foundation quarantine-property documentation and archived Darwin
  getxattr/listxattr system-call contracts, retrieved January 1, 2027; synthetic worksheet
  tested in CPython 3.12.16.
execution_status: Nine synthetic known-answer checks repeated with matching recordings.
  No native macOS, APFS, HFS+, quarantine API, attribute manipulation or security
  policy test performed.
prerequisites:
- Evidence preservation and hashing fundamentals
- Basic macOS file-object concepts
- Disposable Python classroom
related:
- macos-gatekeeper-notarization-policy-evidence
- macos-spotlight-index-metadata-evidence
- apfs-snapshots-time-machine-evidence-limits
- hfs-plus-catalog-fork-journal-evidence
doc_id: WW-F-A-0197
content_sha256: 6fc6b3fc2bec48020d9a632ffbacaf25b82681153cc5d2308be5093d5f205eb0
---

A macOS file exported from a filesystem image may have identical ordinary content to a file preserved by a logical copy but carry different supplemental metadata. If the question is whether quarantine-related information accompanied an object at the time it was acquired, the equality of those ordinary streams does not resolve it.

An examiner should distinguish the ordinary data stream, any acquired extended-attribute names and values, parsed quarantine metadata, and a documented security-policy evaluation. These measurements may have different scope and timestamps. The presence of a quarantine property is an observation about the resource metadata; it is not independently authenticated proof of a download, the identity of the human who obtained the file, or whether execution succeeded.

## The object, named attributes and resource-level interpretation

Apple's archived [getxattr(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/getxattr.2.html) and [listxattr(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/listxattr.2.html) manual pages describe supplemental metadata associated with filesystem objects. The listing interface returns attribute names separately from the retrieval of value bytes for a particular name. The names are not returned in guaranteed sorted order. These historical Darwin contracts are useful for identifying the evidence question, but the examiner needs version-specific verification of collection behavior on the actual macOS release, relevant filesystem and authorized acquisition tool.

Foundation's documented [URLResourceValues quarantineProperties](https://developer.apple.com/documentation/foundation/urlresourcevalues/quarantineproperties) represents quarantine properties defined by Apple's quarantine-header contract. The [NSURLQuarantinePropertiesKey reference](https://developer.apple.com/documentation/foundation/urlresourcekey/quarantinepropertieskey?language=objc) links separate documented application-name and bundle-identifier fields, quarantine time and type, source/origin URL and data URL fields.

These documented properties are not a guarantee that every relevant file has all the keys. A resource property as exposed by a high-level API is also not necessarily the same byte sequence as a raw named attribute. Preserve the representation and parsing method independently. Do not treat documented field labels as a version-independent format for decoding a private raw structure, or infer that every raw attribute on a file is associated with quarantine.

A source or origin field, where present and interpretable, may prompt a provenance question; it must not be confused with a verified server transaction. Do not contact URLs found in evidence. Corroboration can rely on separately authorized browser, application, ingress or other records with known coverage. URLs and resource metadata can themselves contain sensitive information, including internal paths or query parameters. Preserve under controlled access and minimize exposure in derived publications and reports.

## Record completeness before testing equality

A useful per-object receipt includes the authorized source context and version, acquisition time, object identifier within the captured namespace, ordinary data-stream size and digest, and an explicitly scoped supplemental-metadata inventory. The inventory should list the named attributes actually processed, whether their value bytes were acquired and whether any errors affected enumeration or retrieval. Name-only processing is not a claim of value-byte capture.

Separate successful empty values from a documented absence, an inaccessible attribute, a source that cannot expose the relevant metadata, a partial read and an attribute never requested. The absence of a name from an incomplete enumeration may have different meaning from a successful exact-name lookup under validated tool semantics. A copied resource might also have experienced an authorized backup, migration or archive transformation that did not preserve all supplemental attributes. Test this on a separately generated inert fixture with the actual acquisition and restore versions, not on client material.

| Receipt | Defensible classification |
| --- | --- |
| Ordinary stream digest agrees; named attribute value digests differ | Content criterion and supplemental metadata criterion yield different results |
| Successful complete zero-length value | Present value of zero bytes, not absent |
| Name listed, value unread | Inventory observation, value scope unverified |
| API reports an absence on a complete, identified object | Absence observed within the validated interface and time |
| Export never requested metadata | No conclusion about metadata presence |
| High-level properties parse; raw value absent from export | Parsed interpretation supplied; raw value integrity and completeness are not established |

If filesystem-level object identity is material, record how the tool handles separate directory entries, symbolic links, cloned or restored files and snapshots. A path may refer to a different object after a restore. A supplemental value observed on one file-object representation is not automatically metadata of another object having the same ordinary content digest. Avoid opening or following links outside the authorized acquisition scope.

This review is deliberately not a guide to changing extended attributes, suppressing security checks or altering quarantine state. Any workflow that modifies the original file or its metadata risks destroying the evidence question under review. Acquired copies used for examination should not be launched to determine whether a quarantine indication affects execution. Instead, preserve independent historic policy observations if relevant, qualified according to their validation.

## Closed byte-receipt worksheet

The [lab script](/assets/labs/quarantine-metadata-receipts/lab.py) models receipt scopes using short invented byte strings. Its byte values are opaque classroom text, not real Apple quarantine structures, and it does not query or set any file attributes. The same ordinary bytes appear in two objects while separate invented metadata bytes differ. The exercise adds incomplete reads, observed absence, zero-length complete values and missing receipts.

Download the [script](/assets/labs/quarantine-metadata-receipts/lab.py), [README](/assets/labs/quarantine-metadata-receipts/README.md), [observations](/assets/labs/quarantine-metadata-receipts/observations.txt) and [manifest](/assets/labs/quarantine-metadata-receipts/SHA256SUMS). Review and run in a disposable local directory as an ordinary user:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Selected actual author output in CPython 3.12.16:

```text
PASS ordinary bytes: equal-scope-bytes
PASS attribute bytes different: different-scope-bytes
PASS present empty value: equal-scope-bytes
PASS empty versus absent: recorded-presence-difference
PASS denied versus absent: not-comparable
PASS never requested versus absent: not-comparable
PASS partial versus complete: not-comparable
9 known-answer checks; fictional receipts; no macOS or xattr calls
```

The two invocations produced identical output. This test classifies supplied receipt assertions and independently calculates the digest relationship for complete byte values. It does not validate whether a tool's complete or absent status is justified, whether a macOS filesystem supports an attribute, whether any conversion preserved the attribute, or how a specific system evaluates security policies. Those are distinct acceptance tests.

For an authorized lab design using the actual platform, use an inert file-object inventory and record read-only preservation capabilities, filesystem and macOS versions, successful enumeration and acquisition coverage, then examine a separate derivative. Compare only acquired outputs, and do not create, alter or remove actual quarantine metadata for this exercise. A platform test would require its own documented evidence and review.

## How to report quarantine-related observations

A report should identify how the field was obtained, whether a native value or converted representation was supplied, the version-specific documentation used to interpret it, and the observation date of the identified object. Record raw time representation and any documented conversion, but label a quarantine timestamp as such; do not rebrand it as file creation, first opening or installation time.

For example: "The authorized collection supplied ordinary file bytes with a verified digest and a parsed quarantine resource-property record. Raw extended-attribute bytes and completeness of the name inventory were not supplied. The reported application and time fields offer leads; neither network origin nor person attribution has been independently established." If an examiner also receives the raw byte value, independently link it to the acquisition object and state precisely which bytes and conversion were validated.

This article is educational and not a native macOS acquisition validation, security-policy test, determination of execution or legal opinion. Investigations with material provenance, acquisition or privacy questions should use qualified examiner review and explicit scope.

## Primary references

- Apple Developer Documentation, [URLResourceValues.quarantineProperties](https://developer.apple.com/documentation/foundation/urlresourcevalues/quarantineproperties) and [NSURLQuarantinePropertiesKey](https://developer.apple.com/documentation/foundation/urlresourcekey/quarantinepropertieskey?language=objc).
- Apple archived Darwin manuals, [getxattr(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/getxattr.2.html) and [listxattr(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/listxattr.2.html). References checked January 1, 2027. Archived API contracts do not establish current runtime behavior or raw quarantine serialization.
