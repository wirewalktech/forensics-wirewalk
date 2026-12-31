---
title: "RAID evidence planning: reconcile physical members, array metadata and logical volume images"
seo_title: "RAID Forensics: Array Members and Logical Image Scope"
description: "A Linux software RAID reference for documenting member identities, metadata generations, layout, logical volume views and degraded-array uncertainties before examination."
date: '2026-12-31T08:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T08:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0065
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: raid-member-and-logical-volume-evidence
permalink: /writing/raid-member-and-logical-volume-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Storage, Disk and device evidence, Evidence preservation, Data recovery]
tools: [Linux md, mdadm]
platforms: [Linux]
artifact_types: [RAID member, Array superblock, Logical block image, Storage inventory]
filesystems: []
methods: [Metadata inventory, Coverage assessment, Validation planning]
use_cases: [Storage examination planning, Recovery limitations, Evidence preservation]
level: Intermediate
version_scope: "Linux kernel upstream md RAID documentation (rolling online manual), and RHEL 10 LVM RAID documentation reviewed December 31, 2026; exact controller/metadata generation and tool release must be established per source."
execution_status: "Documentation-reviewed inventory and fictional tabletop, no array assembled, repaired, imaged, mounted or measured; no device accessed."
prerequisites: [Evidence preservation foundations, Block-device geometry, "Basic RAID and logical-volume concepts"]
related: [sleuth-kit-disk-image-partition-offsets, aix-lvm-jfs2-mksysb-evidence-scope, backup-restore-evidence-acceptance]
content_sha256: 82ffeffe9e2d52d7d3777143a5f2933ebecc6509d77387bfc0725723e8387d2b
---

A storage system can offer a neatly readable logical volume while the original devices that contributed its data remain only partly identified. If an analyst receives individual disk images, the opposite problem may arise: there is an excellent record of physical member bytes but no established interpretation of how those members combine into the historical logical address space. Both forms of evidence can be valuable, but they answer different questions.

This article introduces a storage-layer inventory for Linux software RAID (the md subsystem), using the [Linux kernel RAID documentation](https://www.kernel.org/doc/html/latest/admin-guide/md.html) as the primary reference. It does not provide assembly, force-start, repair, or recovery commands. Do not connect original disks to a system that might automatically assemble, resynchronize, mount or replay their state. A qualified storage examiner must design the actual preservation approach.

## Describe the address layers

The physical disks, partitions used as members, RAID array, logical volumes, filesystems and files are separate layers. Some systems contain only one subset of these, and hardware RAID implementations can hide underlying mappings from a host. Traditional md arrays and LVM RAID logical volumes are different configured structures. [Red Hat's RHEL 10 logical volume documentation](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/configuring_and_managing_logical_volumes/configuring-raid-logical-volumes) describes LVM RAID layouts. It does not establish a universal controller format or metadata interpretation.

At a minimum, distinguish:

- Physical member or supplied member image, including size, logical-sector geometry, source identity and any unreadable regions.
- Partition and member offset, with units and the version of the partition parser.
- Metadata format, array identity, declared member roles, expected member count, component size, layout, chunk size where applicable, and recorded array state.
- Logical array or LVM volume view represented in a distinct image or inventory; its derivation and exact length.
- Filesystem and file artifacts inside that address space; their offsets apply to the specific logical view, not automatically to every member.

Linux md supports multiple superblock formats. Its kernel documentation describes the superblocks and the virtual device layer; a member's apparent order in a set of delivered image filenames need not define its array role. Use independent capture documentation and validated metadata interpretation, not enumeration order or chassis assumptions alone.

## Why redundancy changes the evidence question

At a conceptual level, striping spreads logical blocks across devices, mirroring maintains redundant copies, and parity layouts store calculated redundancy that can support reconstruction under certain failure conditions. RAID 0 has no redundancy. RAID 1 mirror members may diverge after failures or interrupted writes. Parity-based reconstruction is not merely concatenation, and a member's position, layout and data offsets matter.

A missing member is therefore not equivalent to a missing independent directory of files. It may affect portions distributed across much of a logical address space. An apparently intact mirror can be stale. A logical view produced while the array is operational can omit device-specific metadata, unused member regions or historical states. Acquiring every member does not by itself establish that the array could be reconstructed correctly.

The kernel documentation specifically warns that a dirty and degraded RAID 5 or RAID 6 array can contain corruption that cannot be detected simply from the missing blocks and parity. A successful logical read or mount would not cure the uncertainty. Do not use functionality that overrides safety checks; preserve the available state and escalate to a qualified examiner.

## Build the inventory

| Layer | Evidence field | Review question |
|---|---|---|
| Device or image | Source designation, byte length, read errors, digest | Can the original delivered object be identified and verified? |
| Member metadata | Reported identity, format, role, count and state | Is this a consistent set, a spare, a stale member or unknown? |
| Array geometry | Layout, chunk size, component data offset and logical size | Can a qualified reviewer reproduce the intended mapping? |
| Derived view | Derivation method, inputs, versions and errors | Which physical bytes or reconstructed ranges does it represent? |
| Filesystem | Logical partition units, parser and scope | Does a conclusion apply to this derived address space only? |

Start with an approved preservation plan that identifies existing risk, including failing disks, incomplete member sets, and the potential effect of connecting devices. Never initiate a rebuild, resync, repair, filesystem check or mounting procedure on evidence originals. Even presenting drives to a live environment may lead to writes. Document unknowns and involve a storage specialist where the risk is material.

Use already-supplied member images, metadata exports and logical-image receipts for an offline inventory exercise. Record source and acquisition identity separately from the interpretation of fields. For each derived view, list inputs by evidence identifier and the exact method and parameter source. Compare the supplied images' integrity values against independent reference receipts where available. Check geometry arithmetic with units and logical size; do not infer absent parameters. The [disk-image partition offset guide](/writing/sleuth-kit-disk-image-partition-offsets/) explains why units and offset provenance are necessary.

Compare member declarations across the set. Flag conflicts between expected and present count, roles, array identities, size or state. A duplicated role, unexpected spare or different metadata generation must not be silently resolved by choosing the largest or newest-looking image. Investigate the basis of the metadata reports and preserve conflicting alternatives. If additional reconstruction is necessary, it belongs in a separately approved plan using controlled working copies and a method independently validated for that particular layout.

Where a logical image is already supplied, validate its own byte integrity independently. Assess what record establishes its relationship to the member set and acquisition generation. A filesystem parser finding a plausible directory tree is a useful limited observation but not a validation of all block mappings. Known test artifacts, independent mapping checks and appropriately scoped read error reporting can be required before making stronger claims.

## Fictional review: three expected members, two supplied

Suppose a training inventory declares a three-member parity array, with member A reporting role 0 and member B role 1. Member 2 is absent; the separate reported array state is dirty. A logical image L is supplied with a matching transfer digest, but no receipt describes how it was derived.

The following are interpretation rows, not actual measured device outputs:

| Observation | Result |
|---|---|
| A and B match their independent reference digests | Those two supplied image representations agree with the references. |
| A and B report matching array identifier | Compatible metadata observation, not full generation or membership verification. |
| Third member absent; dirty state reported | Reconstruction and data integrity uncertainty; no routine recovery approval. |
| L matches independent digest | Integrity of the delivered L, not proof that it accurately represents this array. |
| No derivation record for L | Relationship between L and A/B remains unestablished. |

The appropriate exercise output is an incomplete inventory with explicit blockers, not a proposed command to force the missing member through reconstruction. An independent reviewer should be able to identify every unavailable field and the question that field was meant to answer.

## Acceptance and boundaries

State the scope of conclusions: whether bytes were observed directly on a preserved member image, observed from a supplied logical image, or reconstructed in a separately validated process. Retain error maps and missing ranges in the relevant address space. Do not present an image's matching digest as evidence that a failing source was captured without errors. Do not claim recoverability, completeness or absence of an artifact merely because a filesystem can be listed on a derived view.

This planning method was not tested against actual RAID hardware or a software array. Storage behavior depends on the controller, metadata version, topology, media and acquisition conditions. For actual damaged media, missing members or litigation-sensitive examination, stop before state-changing interventions and consult the qualified examiner responsible for the evidence.

## Primary references

- Linux kernel project, [RAID arrays — administrator documentation](https://www.kernel.org/doc/html/latest/admin-guide/md.html), including superblock formats and dirty/degraded array limitations.
- Red Hat, [Red Hat Enterprise Linux 10: Basic logical volume management](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/configuring_and_managing_logical_volumes/configuring-raid-logical-volumes), RAID logical volume concepts.

Documentation reviewed December 31, 2026.
