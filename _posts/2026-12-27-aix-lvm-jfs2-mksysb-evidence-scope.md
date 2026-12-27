---
title: "AIX LVM evidence: map JFS2 logical partitions, mirror members and mksysb coverage"
seo_title: "AIX LVM Forensics: Logical Partition Maps and mksysb Evidence"
description: "An AIX 7.3 evidence inventory for PV, VG, LV and JFS2 scope, mirror-copy gaps, rootvg backups and a reproducible synthetic logical-partition membership lab."
date: '2026-12-27T10:18:00-05:00'
issued: '2026-12-27'
revised: '2026-12-27'
last_modified_at: '2026-12-27T10:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0024
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: aix-lvm-jfs2-mksysb-evidence-scope
permalink: /writing/aix-lvm-jfs2-mksysb-evidence-scope/
content_type: Research & Evidence Methods
format: Technical reference and reproducible lab
topics:
- Filesystems
- Evidence preservation
- Backup and recovery
- Evidence quality
tools:
- lspv
- lsvg
- lslv
- lsmksysb
- listvgbackup
- Python
platforms:
- AIX
artifact_types:
- Logical volume maps
- Physical volume identifiers
- JFS2 filesystems
- mksysb backups
- savevg backups
filesystems:
- JFS
- JFS2
methods:
- Metadata inventory
- Coverage assessment
- Known-answer comparison
- Working-copy verification
use_cases:
- Unix endpoint evidence
- Enterprise storage preservation
- Backup scope assessment
level: Intermediate
version_scope: "IBM AIX 7.3 operating-system management reference, indexed AIX 7.3 command references and IBM version-independent support documentation reviewed December 27, 2026. AIX command examples require local Technology Level/Service Pack validation. Python exercise executed on CPython 3.12.16."
execution_status: "AIX procedure documentation-reviewed only; no AIX host, JFS2 filesystem, disk, device map or backup was accessed. The separate in-memory Python lab executed twice with identical output across nine invented known-answer cases; it does not parse or verify AIX data."
prerequisites:
- Documented collection authority and a source manifest
- Basic AIX LVM and filesystem terminology
- An isolated prepared AIX 7.3 training system or previously exported inventory
- Python 3.12 for the optional synthetic exercise
related:
- build-an-evidence-preservation-record
- sleuth-kit-disk-image-partition-offsets
- freebsd-ufs-zfs-evidence-inventory
- backup-restore-evidence-acceptance
content_sha256: 975609a6aed58d1ad32caa03177f90f28a8e759eeb0ea3b8a6d70ef97850bba4
---

An AIX administrator might hand an examiner a file named `mksysb` and describe it as a system image. The administrator may be correct in the recovery sense, yet the phrase is dangerously imprecise in the evidentiary sense. The backup can contain enough information to reinstall the operating system and still omit a user volume group, an unmounted filesystem or the underlying physical sectors from which a different question must be answered.

Conversely, an examiner may receive one disk image from a volume group described as mirrored. The word “mirrored” alone does not establish that the acquired disk contains a usable copy of every required logical partition. AIX makes the relationships between physical volumes, logical volumes and partitions explicit; use that topology as the starting point for determining what a package includes.

This guide covers the IBM AIX 7.3 family. The platform commands were checked against the documentation listed below and are presented solely for an isolated authorized training environment. AIX was not installed for this article. A separate local Python exercise actually tests a simplified, invented membership model; it cannot decode real LVM metadata or reconstruct a filesystem.

## 1. Identify the layer represented by the evidence

| Layer | AIX identity or description | Consequence for preservation |
| --- | --- | --- |
| Physical or presented volume (PV) | `hdisk` name and PVID, plus independent storage identity | A device name is relative to the system inventory, not necessarily a permanent disk identity. A SAN LUN or virtual disk presented to AIX is a logical boundary, not every storage-array member. |
| Volume group (VG) | Name, VG identifier and physical-volume membership | A VG can extend across several PVs. The administrative VG name does not identify all bytes in the package. |
| Physical partition (PP) | Allocated storage unit on a PV | A number is meaningful only in the context of the associated volume and its mapping. |
| Logical volume (LV) | Name, LV identifier and type | An LV is a logical storage object; not every LV holds a conventional mounted filesystem. |
| Logical partition (LP) | Position in an LV; mapped to one or more PPs | Mirrored copies can map to different PVs. Map coverage must be established at the LP level. |
| Filesystem | JFS/JFS2 and an observed mount location where applicable | Its logical bytes and journal scope are not identical to every byte of a disk. |
| Recovery backup | `mksysb` system backup or `savevg` user-VG backup | A selected, structured representation for rebuilding a system or VG, not a physical disk image or memory acquisition. |

IBM's [Data Collection for Partial Mirror Error](https://www.ibm.com/support/pages/data-collection-partial-mirror-error) uses the LP and PP counts, actual mappings and PVID inventory as distinct troubleshooting inputs. These are equally important to a preservation-scope assessment. The [AIX 7.3 lslv command reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=l-lslv-command) and [lspv reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=l-lspv-command) also note that some missing fields may be represented by question marks. An unknown value is not zero, and it is not an instruction to reconstruct missing configuration on the evidence source.

No physical offset calculation is provided here. The PP number is not a whole-disk byte offset without a separately validated implementation-specific location model and source geometry.

## 2. Set the scope before issuing a query

For an actual examination, preserve source bytes and identifying records according to the authorized acquisition plan. Do not bring a volume group online, add disk paths, change mappings, synchronize mirrors, mount JFS2, recover a journal or restore a backup to the system under examination simply to obtain more information. A command that reports state might still affect a live system through the surrounding OS; it is not a substitute for write protection.

The lab for this reference should be an isolated AIX 7.3 LPAR or approved training partition whose operator has already prepared synthetic volumes. It must have no production SAN mappings, shared PowerHA resources, passthrough customer media or active replication connection. A hypothetical `trainvg` VG and `trainlv` LV must already exist, with an approved local output location separate from the training volume. If such a VM is unavailable, use the supplied synthetic Python exercise instead.

Record the collection authority, environment identity, AIX Technology Level and Service Pack, tool fileset levels, local and UTC clocks, exact command, output and exit status. A release label on a backup describes its reported origin; it does not prove the analysis host is running that same release.

## 3. Make a volume membership inventory

The following queries are for the already-active, synthetic training environment. Use the names confirmed by the operator:

```sh
oslevel -s
date -u '+%Y-%m-%dT%H:%M:%SZ'
lspv
lsvg -o
lsvg trainvg
lsvg -p trainvg
lsvg -l trainvg
```

IBM's [AIX 7.3 maintenance guidance](https://www.ibm.com/support/pages/aix-service-pack-7300-00-03-2246) illustrates the Service Pack check. In AIX, `lsvg -o` identifies varied-on groups; `lsvg` without that option lists defined groups. These are not exhaustive histories of all groups that once existed. The [AIX 7.3 lsvg reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=l-lsvg-command) and IBM's [LVM troubleshooting Redbook](https://www.redbooks.ibm.com/redbooks/pdfs/sg245433.pdf) distinguish configured and active views. The Redbook is historical; use it to understand the LVM model rather than as the current release's authority for feature-specific options.

The two `lsvg` inventories answer different questions:

- The physical view identifies the VG members and their observed status. Use it to reconcile the expected set of PVs against the supplied evidence package.
- The logical view identifies the LV types and their allocation/mount relationships. Use it to determine which additional sources may be necessary for the scoped question, including the filesystem journal when represented on a distinct LV.

Record the installed device name, PVID, independent hardware or presented-device identity, VG identifier, size, mapping source and any missing or inaccessible source. A tag copied from a different host or a similarly named device on the examination system does not establish a match. Preserve the original acquisition's path, time and virtualized storage context. Multiple paths to one presented volume do not necessarily represent independent physical copies.

The current `lspv` listing is not proof that a previously captured image corresponds to a listed PV. Confirm collection records and identifiers; segregate the observed inventory from the preserved bytes. If the inventory and acquisition disagree, classify the gap before attempting interpretation. Do not use lock-ignoring options or repair the device configuration database to force a listing.

## 4. Follow allocation from LV to LP and PP

In the same designated lab, for its named and already-existing `trainlv`:

```sh
lslv trainlv
lslv -m trainlv
```

The first query supplies LV-level characteristics such as LP count and copy information. The second maps each LP to the corresponding PP and PV for the reported copies. IBM's [mirror inventory guidance](https://www.ibm.com/support/pages/data-collection-partial-mirror-error) recommends comparing this mapping to physical-volume membership when totals suggest a partial mirror. A high-level copy count cannot settle a per-partition coverage question.

Consider an invented inventory of a two-LP volume:

| LP | Reported mapping, copy 1 | Reported mapping, copy 2 |
| --- | --- | --- |
| 1 | PV A, PP 20 | PV B, PP 31 |
| 2 | PV A, PP 21 | PV B, PP 32 |

If the manifest identifies only acquisition A, and every relevant mapping is valid, that acquisition has a *reported allocation candidate* for each LP. It is still incomplete as a record of both underlying PVs. Now consider that LP 2 maps only to PV B. Acquisition A no longer even has a reported candidate for one logical partition.

In neither scenario does a map demonstrate the readability, synchronization, integrity or temporal consistency of the underlying bytes. A mirror can contain stale data. Identifying the member associated with a mapping and establishing that its relevant bytes are both captured and internally valid are separate tasks. Individual member images collected at different times during change may not represent a coherent state. A stale or ambiguous copy needs specialist assessment; never synchronize it to remove the discrepancy during preservation.

Map reports should be preserved with their original header order, acquisition record and version. The mapping command alone does not provide proof that all reported copies are current. Cross-check the source's approved status evidence and mark copy state unknown where it was not independently established. Do not infer that a closed LV had no relevant data, nor that a reported synchronized state establishes historic application consistency.

For an actual examination, inconsistencies among Object Data Manager (ODM) descriptions, stored allocation metadata and source inventory may need analysis on independently preserved and verified copies. The goal is to retain the discrepancies, not to make the table look internally consistent through a repair.

## 5. Distinguish the mount and journal scope

An LV marked as JFS2 in an administrative list identifies an expected filesystem type, not evidence that each structure is readable. Join the LV inventory to an already captured human-readable mount inventory and relevant in-scope filesystem configuration. A current mount path and an old backup's mount path need not represent the same LV. The configuration describes intent; an observed mounted-filesystems listing describes runtime state at its observation time.

A JFS2 filesystem's transaction log can be internal to the filesystem or associated with a separate log LV depending on configuration. Where a separate log is identified, include or explicitly exclude it under the acquisition plan. IBM's [AIX 7.3 mkfs command reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=m-mkfs-command) distinguishes inline and external log placement; its [JFS/JFS2 logging background](https://www.ibm.com/support/pages/jfs2-filesystem-nolog-feature) explains the role of metadata journaling. These cited pages explain the design; their configuration procedures are outside this article's preservation scope. A JFS2 journal is part of filesystem consistency machinery; do not treat it as a comprehensive user-activity log.

Preserve the filesystem's presented byte range and related journal scope before choosing a parser. Report version support and any parse errors. Journal replay or filesystem repair can modify a working state; a specialist's authorized reconstruction procedure must use disposable copies and record transformations independently. This article does not provide mounting, replay, import or restoration instructions.

## 6. Treat recovery backups as selected representations

IBM describes `mksysb` as a recovery backup of the root volume group. The [AIX 7.3 system management manual](https://www.ibm.com/docs/sv/ssw_aix_73/pdf/osmanagement_pdf.pdf#page=45) and [preparing system backups reference](https://www.ibm.com/docs/en/aix/7.3.0?topic=backups-preparing-create-system) state that this backup process covers mounted JFS/JFS2 filesystems in rootvg and excludes NFS-mounted filesystems. That is a different boundary from “all files visible beneath the root path.”

For example, suppose a fictional system has:

| Path or object | Reported storage | Is a rootvg mksysb sufficient evidence by itself? |
| --- | --- | --- |
| `/etc` | Root filesystem in rootvg | May be represented; confirm backup listing, exclusions, timestamp and successful file verification. |
| `/var` | Separate mounted JFS2 LV in rootvg | May be represented if in scope at backup time; confirm actual file listing. |
| `/application` | Separate VG | Not established by rootvg backup; separate coverage needed. |
| `/archive` | Network mount | Not captured by virtue of visibility on the system; identify the server-side source. |
| Raw application LV | No ordinary mounted filesystem | Configuration information is not proof of preservation of its raw contents. |
| Paging or dump LV | Special-purpose LV | Layout in recovery metadata is not memory preservation or acquisition of every block. |

IBM's [non-root VG backup guide](https://www.ibm.com/support/pages/ibm-aix-howto-instructions-backup-and-restore-user-defined-non-rootvg-volume-group-vg) describes `savevg` as a backup for a specified user volume group whose filesystems are mounted. Its scope must also be assessed separately for every VG, exclusions and actual data. IBM's later [encrypted PV backup guidance](https://developer.ibm.com/tutorials/backup-restore-physical-volumes-aix/) describes a configuration-only use of `savevg`; such an artifact can describe volume structure without the user files. Do not assume every file bearing the label “savevg” is a data-complete backup or that recovery containers establish preservation of the original disk ciphertext and encryption state.

For previously supplied *training copies only*, IBM documents a metadata-listing approach. Confirm these paths are regular files within the lab's designated working-copy directory; the commands have read-only listing intent and the original backup is not attached:

```sh
lsmksysb -lf /lab/copies/system.mksysb
listvgbackup -l -f /lab/copies/application.savevg
```

The specific forms follow IBM's [mksysb listing guidance](https://www.ibm.com/support/pages/extract-mksysb-image-tape) and [non-root VG backup guide](https://www.ibm.com/support/pages/ibm-aix-howto-instructions-backup-and-restore-user-defined-non-rootvg-volume-group-vg). Use only the listing modes shown; the utilities also have other modes that can perform restoration. A “backup recognized” result concerns the representation recognized by the utility, not necessarily every file payload, installation viability or recoverability. IBM expressly distinguishes listing the backup from proving it can boot or restore successfully.

Record generation command and flags when known, source time, format, VG and LV scope, file exclusions, mount state at generation, split or multivolume dependencies, errors, hashes and method of any subsequent validation. If a backup is recognized only partly or its expected contents cannot be listed, preserve the discrepancy. An isolated restore test is a separate controlled activity; its success would establish only the tested reconstruction and its documented limits.

## 7. Reproduce a safe membership check without AIX

The downloadable [check-lp-map.py](/assets/labs/aix-lvm-scope/check-lp-map.py) exercise runs entirely in memory. It is an educational model of one preliminary question: for each expected LP in an explicitly scoped LV, does a fictitious manifest include at least one corresponding candidate marked current on an identity-matched, purportedly complete PV capture?

The program is intentionally not a tool for examining real devices. It accepts no arguments, opens no file or device supplied by the learner, does not parse AIX output, does not derive allocation geometry, and performs no reconstruction. Copy states in the lab are hand-authored assumptions representing independently documented state; a live `lslv -m` map is not their source.

Download the script and [recorded output](/assets/labs/aix-lvm-scope/observed-run.txt) into a local training directory. Run with Python 3.12, without additional privileges:

```sh
python3 check-lp-map.py
```

The author ran this command on CPython 3.12.16 twice; the standard output was byte-identical. Excerpts from the actual recorded run:

```text
one-complete-mirror: membership-pass-only; missing LP labels: -
split-across-members: candidate-gap; missing LP labels: 2
only-stale-copy-present: candidate-gap; missing LP labels: 2
unknown-copy-state: candidate-gap; missing LP labels: 2
missing-map-row: absent-map; missing LP labels: 3
duplicate-pp-claim: invalid-map; missing LP labels: -
PASS: 9/9 synthetic known-answer cases
No disk bytes, LVM metadata, filesystems, backup or recovery were tested.
```

The nine cases include a two-copy control, a candidate single member, missing coverage, a known stale state, an unknown state, absent map records, duplicate PP claims, an out-of-range LP and lack of any identity-matched source. Unexpected arguments were separately rejected. Each synthetic combination has a predeclared expected answer. A mismatched calculation raises an error.

The output `membership-pass-only` is deliberately narrow. The checker assumes that the number of logical partitions, LV identity, map rows, labels and the current-copy assertions are reliable. Passing membership does not prove a filesystem can be reconstructed. It cannot identify a stale disk image, evaluate timeline consistency, test data hashes, discover hidden mappings or validate AIX format behavior.

Use the exercise to challenge a misleading shorthand such as “we have one mirrored disk, so the whole logical volume must be included.” Replace the shorthand with a statement about the verified representation and any remaining unknowns. There is no measured AIX performance or recovery-accuracy result in this experiment.

## 8. Write a bounded conclusion

Before reporting evidence completeness, record three independent findings:

1. **Metadata coverage:** whether the recorded PV/VG/LV/LP relationships, mount context and source identifiers sufficiently describe the scoped question.
2. **Byte or file coverage:** which independently verified acquired representations actually exist, including missing devices, omitted datasets, unreadable ranges or excluded files.
3. **Interpretation coverage:** whether the toolchain was validated for the exact representation and operating-system/filesystem version, whether independent observations corroborate it, and whether historical/application consistency is established.

A report can say that the acquired member has a documented allocation candidate for every expected LP while still acknowledging that the other member was not acquired. It can say a mksysb lists rootvg metadata and selected archived files while explicitly withholding a conclusion about another VG. Those statements distinguish what is known from what remains to be measured.

This is an educational method, not a guarantee of admissibility or recovery. A qualified examiner should assess degraded volumes, ambiguous names, stale metadata, inconsistent collection times, encryption boundaries and unsupported versions before reconstruction. An LV containing an application record does not, by its presence alone, identify which person created it.

**Source availability note:** IBM's version-specific command reference pages were confirmed as AIX 7.3 search-indexed documentation on December 27, 2026, but direct access to several full pages was unavailable in the review environment. Command examples were cross-checked against IBM's accessible full support pages and AIX 7.3 operating-system management manual. Validate exact options and file-system behavior against the installed AIX release and its native documentation before use.
