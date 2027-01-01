---
title: 'FreeBSD GELI provider evidence: preserve the acquired storage-layer identity'
seo_title: 'FreeBSD GELI Forensics: Storage Layer Identity and Evidence Scope'
description: Review authorized FreeBSD GELI layering, version receipts, acquired byte-stream
  identity and integrity limits without attempting decryption or live collection.
slug: freebsd-geli-provider-layer-evidence
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/freebsd-geli-provider-layer-evidence/
content_type: Research & Evidence Methods
format: Technical guide
topics:
- Unix artifacts
- Disk and device evidence
- Evidence quality
- Filesystems
tools:
- FreeBSD GEOM
- GELI documentation
platforms:
- FreeBSD
artifact_types:
- Provider topology
- Storage-layer acquisition receipt
- Metadata version
- Image digest
filesystems: []
methods:
- Documentary review
- Acquisition-layer reconciliation
- Integrity provenance
level: Intermediate
use_cases:
- Legacy enterprise evidence review
- Disk evidence review
- Examiner training
version_scope: Historical FreeBSD 12.4-RELEASE geli(8) and geom(8) manuals, retrieved
  January 1, 2027. Not a current deployment recommendation.
execution_status: Documentary worksheet; no FreeBSD system, image, encryption metadata,
  keys, decryption operation or native test.
prerequisites:
- Storage layering concepts
- Authorized acquisition records
- Hash verification fundamentals
related:
- freebsd-geom-provider-topology-evidence
- freebsd-ufs-zfs-evidence-inventory
- sha256-file-manifest-verification
doc_id: WW-F-A-0214
content_sha256: df76cabb2b2a9fe4cb68fcc82be4a420f2f34a170293be6d4153980f11c1a57e
---

A FreeBSD storage inventory can describe a disk provider and a higher-level decrypted provider belonging to the same storage stack. An examiner who receives an image of one layer may obtain very different bytes from an examiner working at the other layer. The two objects can be related without having equal hashes. The collection record must establish which representation was actually acquired before its digest or readable content can be relied upon.

This is documentary guidance for interpreting already preserved, authorized records in legacy FreeBSD environments. It intentionally does not explain opening encrypted media, recovering credentials, extracting keys, changing encryption settings, attaching decrypted providers or probing a running device. No FreeBSD system or encrypted artifact was exercised.

## Define the evidence layer and its scope

The [FreeBSD 12.4-RELEASE geli(8) manual](https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+12.4-RELEASE&query=geli&sektion=8) describes GELI, a GEOM encryption class. Its documented operation creates a new GEOM provider associated with a backing provider. The manual distinguishes version information for the userland utility, kernel GEOM class and provider metadata. In the context of resizing, it describes moving a metadata block to the end of the provider and updating its stored size.

The [FreeBSD 12.4-RELEASE geom(8) manual](https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+12.4-RELEASE&query=geom&sektion=8) describes the general GEOM management interface. GEOM's layering is central to the examination question. A provider may itself be built on a partition, mirror or other layer. The label that appears in a preserved inventory is not enough to establish the backing range or actual collected bytes.

| Evidence item | Question to answer |
| --- | --- |
| Physical-medium inventory and offsets | Which physical objects, media ranges and read errors are documented? |
| Layer/relationship receipt | Which named evidence objects are related in the documented provider topology? |
| Version receipt | Does its version describe a userland utility, a loaded class or the provider format? |
| Provider extent and recorded size | Does the recorded acquisition cover the relevant layer's complete reported scope? |
| Acquisition output | Was this a backing-provider image, a deliberately authorized logical/decrypted representation or selected files? |
| Digest and tool receipt | What exact bytes, stream length and hashing procedure does the digest describe? |

Retain all original source records under the examination's access restrictions. A metadata structure can contain sensitive encryption-related data. It should not be copied into public notes or general review worksheets; the minimum necessary descriptive relationship record may be adequate. The published documentation's descriptions of encryption formats do not constitute authorization to transform or open any device.

## Distinguish representation from integrity

Consider a fictional acquisition report: item A describes a captured backing provider, item B describes a separately acquired authorized logical view and item C is a file-level export. Each independent item has a size and digest. The preserved topology receipt says the logical view corresponds to the backing provider during the acquisition interval.

If A and B have unequal digests, that is not inherently an integrity failure. Their stated representations differ; the comparison question is whether each digest matches repeated verification of that exact acquired representation. If B and C contain readable content, that does not establish that all of A was successfully captured or readable. Conversely, inability to recover cleartext from A alone says nothing about whether B previously existed or what was available during the original acquisition.

The relationship is still a claim requiring proof. An exhibit should include the collection authorization, precise source description, a dated source receipt and their sequence of documented actions. Different collection times or changes during collection can undermine treating A and B as equivalent point-in-time views. Do not merge their timelines or claim that differences represent a suspicious modification merely because both records name the same backing storage.

If the collection is missing an underlying provider or selected ranges were omitted, say so. Do not rebuild a presumed complete backing image from a file export and label it an original. Distinguish a byte-level original, a separately collected authorized logical representation and an analysis derivative by evidence ID and digest.

## Treat version and size discrepancies as review findings

A GELI software version is not the version of every area's acquired on-disk data. Use the documented source of each value. An examiner could encounter an image made under earlier software but examined using later tooling; identify the acquisition environment, analysis environment and metadata version independently. The selected documentary source concerns FreeBSD 12.4, a historical release, not a recommendation to deploy it or a claim that all current FreeBSD releases share identical details. Check the actual target release's documentation and implementation before applying format-specific interpretations.

The manual's provider-resize discussion illustrates another important distinction. Device size, layer size and metadata position are properties of a particular observed state. A reported size mismatch may reflect a stale inventory, a partial export, resized storage, a different underlying layer or parser limitations. The discrepancy alone does not date an event. Preserve the original readings and document which alternative would require additional authorized corroboration.

Do not "fix" a discrepancy on an original or attempt a resize, conversion, repair or encryption-state change to make an examination result line up with expectations. Escalate to the designated examiner if the authorization does not cover the representation or transformation needed for a particular question.

## Offline examination worksheet

Use the following blank review fields with an approved existing receipt, never with key material, passphrases or sensitive content in a public worksheet.

| Record field | Acceptable entry |
| --- | --- |
| Evidence item ID | Independent identifier for each acquired representation |
| Parent relationship evidence | Dated receipt and source path; unknown if absent |
| Layer and scope | Backing range, separately authorized logical view or selected files |
| Documented size and observed stream length | Numbers with units and scope |
| Integrity receipt | Same-item digest verification method, result and date |
| Environment and provenance | Acquisition and examination versions, receipt/time basis |
| Limitations | Missing layers, timing, partial reads, unsupported format or authorization |

A suitable bounded conclusion might read, "The acquired objects are described in the approved collection receipt as two storage-layer representations. Each digest check pertains to its own byte stream. Point-in-time equivalence and complete backing-range coverage have not been established." That does not imply a particular decryption or collection procedure, nor successful recovery of every file.

See the separate guides on [FreeBSD GEOM provider topology](/writing/freebsd-geom-provider-topology-evidence/), [FreeBSD UFS/ZFS inventory](/writing/freebsd-ufs-zfs-evidence-inventory/) and [SHA-256 verification](/writing/sha256-file-manifest-verification/).

The release-pinned FreeBSD manuals were retrieved January 1, 2027. This article is an interpretation worksheet based on documented semantics; no live system, media image, keys, proprietary evidence or native FreeBSD behavior was tested.
