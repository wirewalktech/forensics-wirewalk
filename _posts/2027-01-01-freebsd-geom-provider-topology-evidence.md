---
title: 'FreeBSD GEOM evidence: reconcile provider topology, aliases and acquisition
  ranges'
seo_title: 'FreeBSD GEOM Forensics: Provider Topology and Range Validation'
description: Review recorded FreeBSD GEOM consumers, providers, labels and sector
  units using a closed synthetic range-validation exercise; distinguish a provider
  copy from its upstream storage.
slug: freebsd-geom-provider-topology-evidence
permalink: /writing/freebsd-geom-provider-topology-evidence/
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Reproducible lab
topics:
- Disk and device evidence
- Unix artifacts
- Filesystems
- Evidence quality
tools:
- GEOM
- gpart
- glabel
- Python
- Evidence worksheet
platforms:
- FreeBSD
- Cross-platform
artifact_types:
- Provider inventory
- Partition range record
- Device label
- Acquisition receipt
filesystems: []
methods:
- Topology reconciliation
- Metadata inventory
- Coverage assessment
- Known-answer fixture validation
level: Intermediate
use_cases:
- Storage evidence review
- Acquisition scope documentation
- Tool validation
- Report reproducibility
version_scope: FreeBSD 14.0 geom(4), geom(8) and glabel(8), FreeBSD 14.2 gpart(8),
  and FreeBSD Handbook documentation reviewed January 1, 2027. Local CPython 3.12.16
  teaching exercise uses only fixed fictional records, not FreeBSD artifacts.
execution_status: Executed eight known-answer fictional provider range cases twice
  with byte-identical local transcripts and verified fixture hashes. No FreeBSD host,
  native GEOM implementation, partition parser, disk or real evidence was accessed.
prerequisites:
- Basic partition and sector-unit concepts
- Evidence preservation and working-copy integrity
- Isolated local directory with Python 3.10 or newer for the optional exercise
related:
- freebsd-ufs-zfs-evidence-inventory
- sleuth-kit-disk-image-partition-offsets
- raid-member-and-logical-volume-evidence
- gpt-header-array-crc-evidence
doc_id: WW-F-A-0138
content_sha256: 64e6d294edbc05a682ca24da94ebefd9a51a7c11c226c2eab69882a3957f5b26
---

A storage evidence receipt can correctly identify a FreeBSD device node and still leave unanswered what bytes were actually presented at that node. FreeBSD uses its GEOM disk transformation framework to expose storage objects through layers. A physical or presented disk, a partition, a label and another logical transformation can have related device names without representing independent physical media or identical byte ranges.

This reference extends the [FreeBSD UFS and ZFS evidence inventory](/writing/freebsd-ufs-zfs-evidence-inventory/) by concentrating on GEOM relationships and the evidence needed to reconcile aliases and recorded partition ranges. The optional fixture checks arithmetic and recorded parent identity, not any native GEOM behavior. The documentary baseline is specifically the FreeBSD 14.0 and 14.2 manuals cited below, useful for reviewing retained historical records; do not presume that an installed newer kernel or userland has identical behavior.

Review only supplied, authorized inventories and acquisition receipts or the closed classroom exercise. Do not attach, mount, import, activate, rebuild, label or repair actual evidence media. Even a native inventory query on a live system is outside the exercise. Request qualified examination and explicit authorization if the complete source topology needs collecting.

## 1. Draw relationships before counting copies

The FreeBSD 14.0 [geom(4)][geom4] documentation distinguishes a transformation class, an instance of that class, a provider offering a logical storage interface and a consumer connected to another provider. A layer may have multiple relationships. The topology is more informative than a list of visible names.

For evidence review, assign a local stable identifier to each recorded layer. For instance, a classroom graph might use the following fictional identifiers, with arrows here meaning "depends on":

```text
P3 (label-facing interface) -> P2 (partition-facing interface)
P2 (partition-facing interface) -> P1 (presented disk)

P4 (another partition-facing interface) -> P1
```

That is a simplified review drawing, not FreeBSD command output. A copy of P3 may concern the same underlying data as some or all of P2, depending on the transformation. P4 is a sibling, not an object proven to be included in P3. P1 could itself be a storage-array LUN or a virtual disk rather than one physical drive.

Do not resolve these relationships from names alone. Record the producing class, provider ID used in the inventory, consumer-to-provider relationship, original names, media size, sector size, acquisition interval and independent origin evidence. An equal length is useful as a cross-check, but does not prove equal bytes or either direction of dependency.

## 2. Distinguish a label from stable media identity

The [FreeBSD Handbook's GEOM chapter][handbook] describes device name changes when hardware discovery order changes. A historical inventory can therefore associate a device node with a different object than a later inventory using the same node name.

The FreeBSD 14.0 [glabel(8)][glabel] documentation distinguishes manually established labels from labels that use persistent on-device metadata, and also describes label detection for filesystems. Record the label type and supporting source. Do not assume every alias has permanently recorded metadata, or that a label observed on one image is unique across cloned images.

A reconciliation record for two receipts should include:

| Field | Why it matters |
|---|---|
| Source inventory ID and time | Which recorded topology applies |
| Exact original provider name and presenting class | Which logical interface is described |
| Upstream dependencies | Whether other providers or media are required |
| Label type and known underlying object | Whether alias identity has independent support |
| Source range and units | Whether the claimed acquisition boundary agrees with the relevant layer |
| Copy length, format and digest | Integrity and representation of the received copy |
| Unavailable relationships or evidence | Limits on conclusions about omitted or aliased objects |

A claim that "both disks were imaged" is not supportable merely because two receipts have two different device names. A better record identifies whether each receipt concerns an independent presented disk, a child of a shared disk or an alias whose relationship remains unresolved.

## 3. Use sector units belonging to the actual parent

The FreeBSD 14.2 [gpart(8)][gpart] manual documents the current partition view, including logical start and extent measured in blocks based on the recorded device sector size. Its reported partition coordinates are therefore meaningful within the identified parent addressing context. Use the relevant sector size from that same inventory, not a familiar default or a workstation's current value.

For a fictional direct partition of a specified parent:

- Start byte (parent-relative) = first logical block × parent sector bytes.
- Range length = block count × parent sector bytes.
- The range is valid only if its exclusive end falls at or before the parent's declared addressable length.
- A raw complete direct-partition copy should have the corresponding byte length, once its format and source scope are independently established.

This calculation is not a general inverse mapping for arbitrary GEOM transformations. A class can expose a transformed address space with dependencies that a simple partition multiplication does not describe. Do not treat a local provider offset as a physical disk offset without a supported relationship through the relevant class.

When the supplied representation is compressed, segmented or a container format, compare against its verified **logical** length rather than the host-file length. Capture errors, missing sectors, unallocated source ranges and completeness of the copy require separate evidence.

## 4. Reproducible range and parent-identity exercise

The four small files for this exercise contain only invented records. They do not require an operating system image, device, elevated privilege, package installation, networking or native FreeBSD utility.

- [README and scope](/assets/labs/freebsd-geom-provider-coverage/README.md)
- [Python fixture and known answers](/assets/labs/freebsd-geom-provider-coverage/review.py)
- [Recorded observations](/assets/labs/freebsd-geom-provider-coverage/observations.txt)
- [SHA-256 manifest](/assets/labs/freebsd-geom-provider-coverage/SHA256SUMS)

Inspect the short script, keep the files in a dedicated training directory, and run the following on a local environment with Python 3.10 or newer. The manifest check requires a compatible SHA-256 utility.

```sh
sha256sum -c SHA256SUMS
python3 review.py
```

The program constructs eight fixed data rows and compares its classification against separately specified expected tuples. There are no device paths, external inputs or storage operations. It validates parent identity, positive unit and range metadata, parent bounding and copy length.

For example, fictional P2 begins at block 8 and spans 40 blocks. With a 512-byte unit it begins at byte 4,096 and has 20,480 bytes. With a 4,096-byte unit the corresponding numbers are 32,768 and 163,840. A copy of the first length cannot be called complete for the second geometry just because both descriptions identify the same block coordinates.

The local exercise ran on January 1, 2027 under CPython 3.12.16. Two executions gave identical transcripts. The relevant output below is copied from the actual retained fixture transcript:

```text
A: length-consistent start_bytes=4096 length_bytes=20480
B: short-copy start_bytes=32768 length_bytes=163840
C: length-consistent start_bytes=32768 length_bytes=163840
D: out-of-range start_bytes=1024000 length_bytes=51200
E: wrong-parent start_bytes=None length_bytes=None
F: invalid-metadata start_bytes=None length_bytes=None
G: length-mismatch start_bytes=4096 length_bytes=20480
H: length-consistent start_bytes=1044480 length_bytes=4096
8/8 invented provider coverage cases match
```

The final case checks a valid partition that ends exactly at the parent boundary; the fourth checks one extending beyond it. The wrong-parent case deliberately has matching lengths but different recorded parent identity. Those two controls demonstrate why length alone does not establish source membership.

The tests establish consistent local arithmetic for eight invented inputs only. They do not validate GEOM, FreeBSD's label matching, any actual partition metadata, deletion/recovery behavior or acquisition correctness. A "length-consistent" classification is not a content-integrity or completeness claim. The fixture does not create images, query devices, or verify source authenticity.

## 5. Translate the method into a bounded evidence finding

For an actual supplied evidence package, distinguish the original device inventory, dependency map, source addressing semantics, acquisition receipt and retained artifact bytes. Keep the output of any format-specific examination as a separate derivative.

If an alias cannot be reconciled, document that ambiguity instead of creating a new claim of independent acquisition. If a range matches but the source was not independently identified, report the range arithmetic and leave origin unresolved. If a necessary upstream provider is absent, state which finding depends on it and why the retained logical view may not support that finding.

A defensible observation is: "Receipt R identifies a partition-facing provider in inventory I. The declared direct-parent sector size and range are arithmetically consistent with the recorded logical copy length. The identity of its upstream presented storage is independently established by records X and Y; neither unseen sibling partition coverage nor byte equivalence to physical media is inferred."

See the [partition offset primer](/writing/sleuth-kit-disk-image-partition-offsets/) for a separate native parser exercise involving a synthetic FAT12 disk, and the [RAID evidence reference](/writing/raid-member-and-logical-volume-evidence/) for the distinct problem of member versus aggregate storage. Never promote passing arithmetic into a finding about the actual content or recovery outcome of a source.

## Primary references

Reviewed January 1, 2027.

- [FreeBSD 14.0 geom(4)][geom4] and [geom(8)][geom8] — framework concepts and the class inventory utility.
- [FreeBSD 14.0 glabel(8)][glabel] and [FreeBSD Handbook, GEOM][handbook] — device name changes and label scope.
- [FreeBSD 14.2 gpart(8)][gpart] — partition coordinate and sector-unit semantics.

[geom4]: https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+14.0-RELEASE+and+Ports&query=GEOM&sektion=4
[geom8]: https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.0-RELEASE+and+Ports&query=geom&sektion=8
[glabel]: https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.0-RELEASE+and+Ports&query=glabel&sektion=8
[handbook]: https://docs.freebsd.org/en/books/handbook/geom/
[gpart]: https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+14.2-RELEASE&query=gpart&sektion=8
