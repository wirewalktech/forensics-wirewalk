---
title: 'VHDX differencing-disk evidence: parent linkage, sector ownership and reconstruction
  limits'
seo_title: 'VHDX Differencing Disk Forensics: Parent Chain and Sector Ownership'
description: Qualify virtual disk evidence by reconciling parent linkage GUIDs, payload
  block state, sector bitmaps and log state before treating a child VHDX as a complete
  disk.
slug: vhdx-differencing-parent-chain-evidence
permalink: /writing/vhdx-differencing-parent-chain-evidence/
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
doc_id: WW-F-A-0122
content_type: Research & Evidence Methods
format: Technical reference and dependency worksheet
topics:
- Storage evidence
- Evidence preservation
- Evidence quality
- Virtualization
- Backup and recovery
tools:
- Evidence worksheet
platforms:
- Windows
- Cross-platform
artifact_types:
- VHDX container
- Parent locator
- BAT entry
- Sector bitmap
- Container log
filesystems: []
methods:
- Dependency inventory
- Version and identity reconciliation
- Logical range attribution
level: Advanced
use_cases:
- Authorized virtual-disk evidence review
- Recovery feasibility assessment
- Examiner training
version_scope: Microsoft Open Specifications MS-VHDX, format documentation §§2.2–2.6
  as retrieved January 1, 2027. VHDX container semantics only; not a compatibility
  statement for legacy VHD, other hypervisors or a particular Hyper-V build.
execution_status: Documentation-reviewed guide and fictional dependency worksheet;
  no VHDX image, Hyper-V host, guest, parser, parent attachment, log replay or restoration
  was tested.
prerequisites:
- Virtual disk and snapshot fundamentals
- Sector and byte units
- Chain-of-custody record
related:
- sleuth-kit-disk-image-partition-offsets
- linux-lvm-classic-thin-snapshot-evidence-dependencies
- btrfs-subvolume-snapshot-lineage-evidence
- openzfs-send-stream-chain-provenance-evidence
content_sha256: 48172e9210e31f00ee2486d826c6859b9d94b562760506393019ccea660e4086
---

A virtual-machine export may arrive as a directory of large disk-image files, with one marked as the most recent checkpoint. The presence of the newest file, however, does not establish that it contains the complete guest-visible disk. A VHDX differencing container can depend on parent images for its logical read results; a superficially similar parent path is not a validated parent identity.

This guide is for defensive review of an already supplied, authorized set of static evidence records and the fictional worksheet below. It is not an instruction to attach, boot, merge, reparent, repair, expand or inspect a live virtual machine. A genuine reconstruction must be a separately approved activity using isolated working copies, documented host and guest boundaries, and a qualified examiner.

## 1. Inventory each representation before making a logical-disk claim

Record an acquisition ID and SHA-256 digest for every received container. Document the host file path as supplied by the custodian, its byte size, storage and capture context, and what the acquisition covers. Separately record the virtual disk capacity, sector sizes, container type, source connection and any associated host or hypervisor export manifest supplied by the custodian.

These measurements relate to different representations. The size of a host container is not a direct statement of the disk's virtual capacity, and a hash of a child file is not a hash of the virtual disk obtained by reading the chain.

Use the Microsoft [MS-VHDX header section][header-section] and [metadata items][metadata] to assess whether the evidence producer identified the active header and recognized required metadata. A parser's report should identify the validated header sequence and integrity observations rather than silently choosing an apparently newer copy. Keep unsupported metadata, structural failures and capture gaps visible in the record.

Ask what the export captures besides storage: a full checkpoint might have related configuration or runtime state that a disk file cannot describe by itself. Do not present a VHDX-only receipt as a complete virtual-machine acquisition without corroborating evidence of the requested scope and consistency.

## 2. Distinguish a locator from a validated parent

The specification's [parent locator][parent-locator] represents dependency metadata, including identity and location information. Its [VHDX locator definition][vhdx-locator] documents the linkage value used in the parent identity check and the possible relative and absolute path hints. The [header definition][headers] distinguishes the GUID tracking changes in user-visible disk data from the GUID tracking modifications to the file itself.

For your dependency inventory, retain both the exact locator values and the parent metadata observed from the supplied candidate. A renamed or relocated container may still have the expected linkage identity, while a candidate with the expected name may carry a different active DataWriteGuid. The display path is a lead, never a reason to override an identity discrepancy.

Record candidate relationships for every layer, not just the first child-to-parent link. The report should distinguish an independently verified local inventory from a locator which refers to missing, external or unauthorized storage. A locator might contain an external network path. Treat it as untrusted descriptive text; do not connect to that destination or resolve it against the analyst's live host.

| Dependency field | Evidence significance |
|---|---|
| Child acquisition ID and container digest | Fixes the observed child bytes |
| Has-parent status and locator type | Qualifies whether and what kind of dependency is described |
| Raw linkage identifier | Identifies the dependency assertion from the child |
| Candidate parent acquisition ID and active DataWriteGuid | Supports or contradicts the linkage assertion |
| Capture dates, export method and consistency evidence | Establish whether the received chain was acquired as a coherent set |
| Missing, duplicate or mismatched candidate | Makes unresolved dependencies explicit |

GUID comparison is not a cryptographic proof of parent contents or origin. It is one necessary structural relationship; independent source provenance, hashes, geometry and valid chain behavior remain important.

## 3. Attribute sectors through the chain, not by container size

Microsoft's [block-allocation table][bat] records payload location and state. Its [payload state rules][states] and [block description][blocks] provide distinct handling of payload present in the current layer, absent data inherited from a parent, and a partially present payload where the sector bitmap determines which layer supplies individual sectors. A zero-marked block represents a logical zero state. Other undefined or unmapped states have specification-dependent read semantics; it is unsafe to generalize every such block to deterministic zero or a recoverable earlier byte sequence.

For an individual requested virtual range, a useful evidence worksheet records the relevant container acquisition IDs, declared BAT state, any required valid bitmap and the sector range attributed to a layer. A partly present block is not a basis to assign the entire range to one file. A missing parent means inherited portions cannot be qualified merely by the successful examination of bytes in the child.

A host file's sparse allocation, its apparent length and a guest filesystem's free-space state are different again. Neither an unallocated host region nor a child BAT hole independently indicates guest filesystem deletion, or the identity of the person or process that made a change.

## 4. Account for log state and the act of opening an image

The [VHDX log definition][log] describes a metadata-update mechanism that can require replay after an unexpected interruption. The [log-replay rules][replay] govern whether opening can proceed before ordinary access. It is not a guest filesystem journal or a record of every guest write.

A tool that silently opens an image or performs replay may affect the observed representation. Establish, before accepting the result, whether the procedure was passive metadata inspection, actual virtual-disk opening or reconstruction. If the producer used replay, preserve the initial container independently, identify the resulting derivative and record the tool's behavior and before/after digests on verified working copies. Do not replay a log on the source evidence or force an unsupported tool to open it.

A structurally inconsistent VHDX or unsupported log state is a reason to defer the reconstruction, not a reason to repair the original. The appropriate next step may be an approved platform-qualified examination of isolated copies; this guide does not authorize or describe a write operation.

## 5. A fictional parent and sector worksheet

Assume a purely hypothetical child C with expected parent linkage identifier P1, and two supplied candidate parents. The letters here stand for identifiers rather than actual GUID strings. Assume the report purported to validate both candidate headers.

| Candidate | Reported active DataWriteGuid | Path observation |
|---|---|---|
| A | P1 | Relocated name |
| B | P2 | Original expected filename |

The identity relationship favors inspection of A subject to independent custody, geometry and chain checks. B is a mismatch even though its filename is reassuring. A is not automatically a complete or verified parent merely because P1 was reported; the worksheet must determine whether A itself has another dependency.

Assume that after a separately approved technical review the analyst receives a report of three ranges from C. This is an invented descriptor list for the exercise, not a VHDX image or parser output.

| Range | Child report | Evidence implication |
|---|---|---|
| R1 | Fully present | Review the corresponding child data observation |
| R2 | Not present | Parent dependency must be resolved; if A is missing, preserve an unresolved logical range |
| R3 | Partly present; bitmap marks a requested sector absent | Attribute that sector to the parent dependency, not the full child payload |

If R2 and R3 both require an unavailable parent and the original question concerns an entire file, a qualified conclusion about an intact file cannot be based on R1 alone. Even when parent dependencies appear satisfied, actual content verification is still necessary. The worksheet supplies no sectors, checksums, parser runs or proof of recoverability.

## 6. Define acceptance evidence before requesting a derivative

A review-ready reconstruction record should preserve the original container hashes, validated headers and metadata, all dependency matches and remaining gaps, exact tool and version, any replay or other writes performed on approved derivatives, logical geometry, and verification of the resulting representation. Separate chain completeness from actual read coverage and guest filesystem interpretation.

A result such as "the child was provided and its digest verified" is not equivalent to "the complete virtual disk state was reconstructed." If a synthesized logical export is requested, require an explicit handling policy for undefined, unmapped, unresolved and unread sectors rather than accepting silently filled bytes.

Do not infer guest event times from the mere presence of a parent layer. Establish guest timestamps with appropriate independent artifact evidence and the VM capture boundary. Do not infer person attribution from a disk container, an export name or a virtual-disk identity.

## Primary sources and execution status

Microsoft Open Specifications, reviewed January 1, 2027:

- [MS-VHDX header section][header-section], [headers][headers] and [known metadata items][metadata].
- [Parent locator][parent-locator] and [VHDX parent locator][vhdx-locator].
- [Blocks][blocks], [BAT][bat] and [payload BAT entry states][states].
- [Log][log] and [log replay][replay].

This reference and worksheet are documentation-reviewed only. No native VHDX implementation, disk chain or actual virtual-sector recovery was exercised. Resolve the exact platform and format versions before applying an examination procedure.

[header-section]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/f0efbb98-f555-4efc-8374-4e77945ad422
[headers]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/39d641c2-093c-4d4a-8c9d-bd4b9fc2ff31
[metadata]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/ef27fead-4178-4756-8d0f-dc76edd7e76d
[parent-locator]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/4f4449cf-af59-45da-9045-c4950b9438b2
[vhdx-locator]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/b6332a98-624d-46b8-bd0e-b77b573662f9
[blocks]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/43b647c6-6e6c-48c3-a436-3deebd622f44
[bat]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/af7334e6-ad2c-4378-9b81-afc1334a6ee7
[states]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/01da203b-b3d7-487d-928b-22a460bbe177
[log]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/98acf5fe-7eff-43cf-b6c1-89cf00f24ade
[replay]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-vhdx/0d588e33-23a6-4c71-b27f-87d97ac3e914
