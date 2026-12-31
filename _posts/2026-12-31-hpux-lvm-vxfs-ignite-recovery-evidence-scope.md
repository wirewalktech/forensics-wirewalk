---
title: "HP-UX 11i v3 forensics: LVM, VxFS and Ignite-UX evidence scope"
seo_title: "HP-UX Forensics: LVM, VxFS and Ignite-UX Recovery Archives"
description: "Map historical HP-UX volume groups, multipathed storage, VxFS and Ignite-UX archives to identify what an authorized evidence package actually contains."
slug: hpux-lvm-vxfs-ignite-recovery-evidence-scope
permalink: /writing/hpux-lvm-vxfs-ignite-recovery-evidence-scope/
date: '2026-12-31T07:55:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:55:00-05:00'
version: '1.0'
doc_id: WW-F-A-0048
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Evidence preservation
- Filesystems
- Backup and recovery
tools:
- HP-UX LVM
- vgdisplay
- Ignite-UX
platforms:
- HP-UX
artifact_types:
- Volume group inventory
- Logical volumes
- VxFS intent log
- System recovery archives
filesystems:
- VxFS
methods:
- Storage dependency mapping
- Coverage assessment
- Backup manifest reconciliation
use_cases:
- Enterprise evidence preservation
- Legacy platform examination
level: Intermediate
version_scope: "Historical vendor documentation for HP-UX 11i v3 LVM, including March and September 2008 feature releases, and archival HP-UX system administration and Ignite-UX references. Actual storage stack, VxFS disk layout and installed patch versions require separate verification."
execution_status: "Documentation-backed inventory plan and fictional tabletop; no native HP-UX commands, archives or images executed."
prerequisites:
- Authorized offline package or synthetic redacted inventory
- Source release and storage topology information
- Preserved working copies and archive coverage documentation
related:
- aix-lvm-jfs2-mksysb-evidence-scope
- solaris-zfs-boot-environments-smf-evidence
- build-an-evidence-preservation-record
- backup-restore-evidence-acceptance
content_sha256: 6fb7e11037449c3cda8c10926a82eb8a5a8cfd3cdb2802ce5c5bc175ccf163ce
---

Legacy enterprise systems deserve the same evidentiary discipline as contemporary endpoints, but the terms can be misleading when translated from a different platform. A system recovery archive may be sufficient for reinstalling portions of HP-UX and still be insufficient to answer an evidence question about an application volume. Several device paths may describe one storage LUN. Two generations of LVM metadata can present a similar management interface while differing in on-disk layout.

This planning article concerns a lawfully provided package associated with HP-UX 11i v3. The terminology and inspection approach were reviewed against historical Hewlett-Packard manuals maintained in HPE's public document archive. These documents are not a claim of current patch support, and this is not a validated VxFS parser procedure. No HP-UX host, recovery archive or storage image was accessed for this article.

## 1. Separate device naming from stored content

The vendor whitepaper [LVM New Features in HP-UX 11i v3][hpe-lvm] documents the agile view of mass storage with persistent device special files (DSFs), while the older path-specific naming scheme remains available for that release. Legacy and persistent names can coexist for the same storage device. A persistent DSF identifies a device without encoding each individual path to it.

Suppose a disclosure or test package contains a persistent storage name and two legacy hardware paths. It is not automatically three disk images. Independent storage identity, logical-unit inventory and acquisition provenance must show whether these names reference the same logical unit or different units. Conversely, do not combine similarly named devices from different nodes merely because their host-side names match.

Record these layers independently:

| Layer | Inventory question |
| --- | --- |
| Array or storage identity | Which logical unit and array generation were represented? |
| Host device paths | Which persistent and legacy names were associated with it? |
| Physical volume | Which volume-group membership, metadata and extent geometry apply? |
| Logical volume | Which LV name and extent dependencies define the logical byte stream? |
| Filesystem | Which VxFS or other filesystem format, layout and mount context apply? |
| Recovery archive | Which selected files and configuration records are actually present? |

If a shared-storage or cluster configuration is involved, also request the documented capture scope for each relevant node and shared logical unit. Do not assume one node's inventory describes every other node at the same instant. No discovery of an operational SAN or remote collection is required by this workflow.

## 2. Identify the LVM version before interpreting its structures

The vendor whitepaper distinguishes the older LVM volume-group version 1.0 from version 2.0 introduced for the March 2008 HP-UX 11i v3 release and 2.1 introduced for the September 2008 release. Version 2.0 uses a different metadata layout, despite continuity in the management interface. This matters for an offline examiner attempting to infer a map from metadata bytes. The article does not provide a byte-level decoder.

Request an already preserved native inventory with release, patches, tool version and report time. The source documents show an LVM verbose group report using the following form; the example group below is an invented name valid only inside a separately prepared authorized training environment:

```sh
vgdisplay -v /dev/trainvg
```

Use a saved report when evaluating an evidence package. Do not activate or import a source volume group merely to generate it. In a future lab, record the report before creating any test derivatives and compare it against a predefined synthetic storage map. A command copied from archival documentation should first be confirmed against the actual installed release's manual and supported feature set.

Record reported VG identity/version, physical and logical volume membership, extent size, status, and active, shared or missing members as available. A report may include some but not all information needed to reconstruct a logical volume. A saved group configuration backup may document metadata from an earlier state without containing the logical volume's application bytes. Record its generation time and reconcile it with the capture time and geometry; never restore that configuration onto original media to see what happens.

## 3. Qualify VxFS filesystem state and recovery behavior

The archival HP vendor [System Administration Tasks][hpe-admin] manual describes the VxFS intent log as recording pending structural transactions and discusses replay during filesystem recovery. This explains why evidence and remediation goals diverge: normal recovery can change the very represented state under examination.

Preserve the original VxFS-bearing logical volume and its storage dependencies separately from any later interpreted or recovered derivative. A clean restored filesystem is not proof that the original captured structure was clean. Nor is the intent log a complete audit trail of every file, user activity or historical event. Its interpretation depends on the actual VxFS format, feature set and release.

Ask the custodian for existing filesystem inventory, the saved mount configuration where authorized, identified logical device paths, actual VxFS version if known, and application storage layout. A configured pathname is a clue about association; without matching mount state or other evidence it does not prove what data was present there at a particular time.

Do not invoke filesystem repair, recovery, replay, mount or volume-group activation against source material. If later recovery is separately approved, the examiner should establish an independent isolated copy, verify the original hashes, document the chosen tool and changes, and preserve the before-state. The ability to recover a working file hierarchy is distinct from a conclusion about its historical meaning.

## 4. Read an Ignite-UX archive as a selected recovery package

The vendor [Ignite-UX Reference][hpe-ignite] documents file/directory inclusion and exclusion, mount boundary crossing and entire-volume-group inclusion options. It explicitly permits different selections. Rather than create a recovery image or assume what a backup contains, request an already supplied manifest and read the recorded configuration that applies to the specific archive generation.

For a recovery archive, record program version, creation and completion dates, named groups/disks, inclusion/exclusion configuration, reported warnings and the delivered archive file listing. A reference to an entire volume group in an intended configuration is not proof that all expected files successfully arrived. Compare intent with actual archive contents. An archive listing also does not supply the raw blocks or unallocated regions omitted by file-level capture.

If an application spans a separate filesystem or remote storage, explicitly evaluate that boundary. Do not equate a recovery archive with a complete forensic copy of the disks or the entire application environment. No recovery archive is created, extracted, installed or booted here.

## 5. Worked synthetic reconciliation

Consider a completely fictional evidence manifest. Its labels, contents and dates are invented, not a measured native report.

| Package item | Reported scope | Immediate qualification |
| --- | --- | --- |
| M1 | Persistent device P and legacy paths L1/L2 | Supervisor says all map to one LUN, but identity record is missing |
| M2 | Saved group inventory, trainvg version 2.1 | Describes application group and two members |
| M3 | Image of first member | Second member not supplied; extent coverage unresolved |
| M4 | Ignite recovery archive marked root group; listing available | Application group not documented as included |
| M5 | Saved VxFS mount configuration identifies /training-data | Configuration does not establish bytes at event time |

The evidence question is whether an archived application document can be examined as it existed at a specified time. The analyst should:

1. Verify each delivered item's identity and hash on a working copy, and identify whether each is a report, device image, archive or configuration file.
2. Establish whether L1 and L2 are additional images or path aliases using a separately preserved acquisition map. Counting aliases as independent members would misrepresent coverage.
3. Reconcile both trainvg members and logical volumes against the delivered byte ranges. The single member might contain some relevant extents, but completeness cannot be asserted without the mapping. No reconstruction result is supplied in this exercise.
4. Compare the requested application path against the archive's actual listing and preserved inclusion/exclusion manifest. Do not infer contents from the recovery archive's name.
5. Report whether the package permits a bounded examination, whether the specified document appears in a particular delivered object, and which additional independently preserved records would be needed.

The expected outcome is an evidence gap register: missing storage identity, unresolved second-member coverage and unproven archive inclusion. It is not a finding of deleted data, malicious activity or failed recoverability.

## 6. Validate the method and state the limits

A reproducible future lab should use authorized, historically matched software and disposable virtual or physical training devices with synthetic documents, independently recorded paths, group membership and intended archive scope. Establish ground-truth topology and file hashes independently of the native group and archive reports. Compare each derivative to its known representation; retain errors and unsupported output. An examiner should preserve both the original approved package and a checked analysis copy.

This method helps explain what was supplied and what its documentation claims. It does not guarantee reconstruction, current tool compatibility or admission of findings, and the historical references do not replace build-specific documentation. Where legacy storage is ambiguous, engage a qualified examiner with experience in that exact platform.

## Primary references

Reviewed December 31, 2026. These are archival vendor publications and have release-specific limitations.

- Hewlett-Packard, [LVM New Features in HP-UX 11i v3][hpe-lvm], agile device representation and volume-group versions.
- Hewlett-Packard, [HP-UX System Administration Tasks][hpe-admin], chapter on filesystem corruption and VxFS recovery behavior.
- Hewlett-Packard, [Ignite-UX Reference][hpe-ignite], system recovery archive inclusion/exclusion and scope options.

[hpe-lvm]: https://community.hpe.com/hpeb/attachments/hpeb/itrc-156/392050/1/375457.pdf
[hpe-admin]: https://community.hpe.com/hpeb/attachments/hpeb/itrc-156/200585/1/160510.pdf
[hpe-ignite]: https://community.hpe.com/hpeb/attachments/hpeb/itrc-156/501929/1/351667.pdf
