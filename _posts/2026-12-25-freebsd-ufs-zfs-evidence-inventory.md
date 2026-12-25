---
title: "FreeBSD UFS and ZFS evidence: inventory the filesystem, pool and snapshots"
description: "A FreeBSD 15.2 reference for documenting UFS partitions, ZFS pool members, datasets, snapshots and backup scope without changing original evidence."
date: '2026-12-25T10:30:29-05:00'
revised: '2026-12-25'
issued: '2026-12-25'
version: '1.0'
author: Wirewalk Forensics Editorial
slug: freebsd-ufs-zfs-evidence-inventory
permalink: /writing/freebsd-ufs-zfs-evidence-inventory/
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Filesystems
- Evidence preservation
- Backup and recovery
- Evidence quality
tools:
- gpart
- geom
- dumpfs
- snapinfo
- zpool
- zfs
- sha256
platforms:
- FreeBSD
artifact_types:
- Disk images
- Partition tables
- UFS superblocks
- UFS snapshots
- ZFS pool configuration
- ZFS datasets and snapshots
- ZFS send streams
filesystems:
- UFS
- UFS2
- ZFS
methods:
- Metadata inventory
- Coverage assessment
- Working-copy verification
use_cases:
- Unix endpoint evidence
- Snapshot preservation
- Storage evidence readiness
level: Intermediate
version_scope: "FreeBSD 15.2-RELEASE base-system manual pages and FreeBSD Handbook reviewed December 25, 2026; validate the installed kernel, userland, OpenZFS version and pool feature compatibility before any examination."
execution_status: "Official documentation reviewed; command syntax checked against FreeBSD 15.2-RELEASE manuals. No FreeBSD system, disk, pool or snapshot was accessed, created, imported, mounted or analyzed. All lab names and training observations are illustrative."
prerequisites:
- Documented collection authority and evidence scope
- Basic FreeBSD storage and filesystem concepts
- An isolated synthetic FreeBSD training VM or prevalidated disposable working environment
doc_id: WW-F-A-0010
related:
- sleuth-kit-disk-image-partition-offsets
- build-an-evidence-preservation-record
- apfs-snapshots-time-machine-evidence-limits
- normalize-timestamps-without-inventing-a-timeline
last_modified_at: '2026-12-25T10:30:29-05:00'
content_sha256: 9c1d7a939e8d80ecfd2bf3baa0ad155e7c98b1629a575d3573ebe26525d80a29
---

Two acquisitions from the same FreeBSD server can contain completely different evidence, even when both are described as a backup of the system. A file archive of its mounted root can omit an independently mounted UFS partition. A ZFS snapshot of an application dataset can omit a child dataset with the application's database. Even a complete logical ZFS replication stream is not an image of the underlying physical drives.

A reliable inventory therefore starts with the storage topology, not the apparent completeness of a directory tree. This guide is for practitioners learning to plan a defensible acquisition or evaluate a previously supplied evidence package. It covers FreeBSD's native filesystems rather than the distinct UFS and ZFS implementations on other Unix variants.

The command reference is scoped to **FreeBSD 15.2-RELEASE**, listed by the FreeBSD Project as a production release dated December 15, 2026 in its [release information](https://www.freebsd.org/releases/). Its manual pages were reviewed on December 25, 2026. No FreeBSD runtime was examined. The sample procedure is documentation-reviewed, not executed, and is restricted to a synthetic training VM with no connection to production storage. It is not a recipe for mounting, importing, recovering or repairing original evidence.

## 1. Name the evidence object precisely

| Layer | Example object | Why it matters |
| --- | --- | --- |
| Physical or presented storage | One physical drive; a virtual disk; a storage-array LUN | Each has its own byte-addressable range, origin and acquisition boundary. A virtual disk is not necessarily a physical-drive image. |
| Partition/provider | GPT partition; legacy BSD disklabel partition; layered GEOM provider | Its range and sector size determine which bytes are actually available to a parser. |
| UFS filesystem | One UFS2 filesystem on a partition | The filesystem's metadata and allocated/free-space structures belong to that filesystem, not automatically to adjoining partitions. |
| ZFS pool | Aggregate storage built from virtual devices (vdevs) | A pool can depend on many members; a member is not the logical filesystem. |
| ZFS dataset | Filesystem dataset or volume (zvol) within the pool | Distinct dataset boundaries affect mount visibility, properties, retention and snapshot scope. |
| Historical object | UFS snapshot, ZFS snapshot or ZFS bookmark | Not all historical references retain the same kind or quantity of data. |
| Backup or acquisition | UFS dump, ZFS send stream, file export or disk image | Representation and selected scope determine which claims the collected object can support. |

The [FreeBSD Handbook's filesystem overview](https://docs.freebsd.org/en/books/handbook/filesystems/) describes UFS2 and ZFS as native filesystems. The [FreeBSD Basics chapter](https://docs.freebsd.org/en/books/handbook/basics/#mount-unmount) explains separate filesystem mount points and configuration through `/etc/fstab`; read the observed mount state and the intended configuration as separate records.

A server booted from one disk may have filesystems, storage datasets, snapshots, network shares and backup destinations distributed among entirely different devices. A pathname such as `/var/db` is not enough to identify the physical storage, nor is its apparent parent directory proof of containment. A filesystem mounted at that path obscures the directory below it. Record the runtime mount relationship where the corresponding historical inventory exists. Do not use the examination VM's current mount table to infer the original host's mount state.

## 2. Establish the safety boundary before examining anything

For an actual matter, agree the source scope and examination authority before touching storage. Follow the organization's incident-response plan and preservation direction. If a system has not already been safely acquired, stop here: arranging a competent acquisition of an active system is a different task from inspecting a supplied copy. Do not shut a running machine down, leave it running, unlock an encrypted source, or change a snapshot policy on the strength of this reference alone.

For training, the lab operator should supply:

- an isolated FreeBSD 15.2-RELEASE VM with invented test files, prepared UFS and ZFS objects and no client material;
- an approved local output directory outside the test filesystem;
- documented provider names and a synthetic pool already imported in that VM;
- an immutable baseline and disposable copies; no production SAN, NAS, remote device, passthrough disk or original evidence exposed to the VM.

For examination of supplied evidence, the corresponding safety requirements are independently validated write protection, an identified preservation master, verified working copies, and an approved toolchain with a tested read-only reconstruction procedure. Read-only query flags do not make a live system immutable: reads can affect access metadata, logs or caches; automatic mounts, import and background tasks may have additional effects. Never attach or import original media into a general-purpose workstation merely to get inventory output.

Stop if a device identity, write-protection state, storage membership, encryption state or authorization boundary is unknown. Do not broaden access to make a query succeed. If a query cannot return data with the approved scope, preserve the error and classify the gap as unresolved.

## 3. Record the environment and partition relationships

The following commands describe an already prepared synthetic training VM. Run each query separately, record its exit status and preserve standard output and standard error. The environment version questions apply to this VM, not to a source system merely represented by an image.

```sh
freebsd-version -kru
uname -m
date -u '+%Y-%m-%dT%H:%M:%SZ'
mount
```

[freebsd-version(1)](https://man.freebsd.org/cgi/man.cgi?query=freebsd-version&sektion=1&manpath=FreeBSD+15.2-RELEASE) distinguishes the installed kernel, running kernel and userland; those values can differ. [mount(8)](https://man.freebsd.org/cgi/man.cgi?query=mount&sektion=8&manpath=FreeBSD+15.2-RELEASE) with no arguments lists mounted filesystems. This is not an instruction to run a mount operation.

Compare the saved, in-scope source configuration (for example, an already acquired `/etc/fstab`) with the corresponding source mount inventory, if it exists. Distinguish planned mounts, active mounts, unknown historical mounts and network-mounted paths. Preserve source configuration as received, not a rewritten version derived from the examination host.

For the next queries, assume the operator's fixture identifies `vtbd1` as the synthetic VM's test disk; its name is only a placeholder. Never substitute by guess or use all attached disks indiscriminately.

```sh
geom disk list vtbd1
gpart show -p vtbd1
gpart list vtbd1
```

[geom(8)](https://man.freebsd.org/cgi/man.cgi?query=geom&sektion=8&manpath=FreeBSD+15.2-RELEASE) provides GEOM inventory commands; [gpart(8)](https://man.freebsd.org/cgi/man.cgi?query=gpart&sektion=8&manpath=FreeBSD+15.2-RELEASE) documents partition starts and lengths relative to the device's sector size. The `-p` listing identifies provider names, while the detailed listing supplies information needed to interpret the geometry. A named provider is not a durable physical-device identifier. Link the observed name to the documented synthetic disk identity (or, in a supplied inventory, to its recorded serial/WWN, virtual-disk identifier, capacity and provenance).

Record each relevant logical sector size, partition start, length, scheme, provider, type, available unique identifier and any missing ranges. In the preservation record, note whether the acquired object starts at the whole-disk boundary, a partition boundary or a different storage layer. An offset measured from the whole disk must not be reapplied to an image that already begins at the partition.

A simple training calculation illustrates the distinction. If a whole-disk image has documented 512-byte logical sectors and a partition begins at logical block 2,048, its start in that image is 1,048,576 bytes. If the otherwise identical evidence package instead begins at that partition, the corresponding partition start is byte zero in the package. These numbers are invented teaching values, not measured geometry. Never assume a 512-byte sector because an older report used it.

## 4. UFS: one filesystem, one recorded scope

UFS2 filesystem analysis must be anchored to the supplied provider and geometry. A useful first reference is the UFS superblock, rather than just a list of visible files.

Only in the designated synthetic lab, after confirming that the prepared fixture's UFS partition is `/dev/vtbd1p2`, inspect metadata:

```sh
dumpfs -s /dev/vtbd1p2
```

The [dumpfs(8) manual](https://man.freebsd.org/cgi/man.cgi?query=dumpfs&sektion=8&manpath=FreeBSD+15.2-RELEASE) documents `-s` as a superblock-only listing, instead of the fuller cylinder-group listing. The anticipated categories include filesystem identity or format information, block and fragment sizes and flags where provided. Preserve the actual raw output. Do not change superblock fields, run repair utilities or execute any generated filesystem-creation commands. A reported format or clean state is not a validation that every metadata structure or file is intact.

If the synthetic UFS fixture is **already mounted** at `/lab/ufs`, its prepared snapshot inventory can be queried:

```sh
snapinfo -v /lab/ufs
```

[snapinfo(8)](https://man.freebsd.org/cgi/man.cgi?query=snapinfo&sektion=8&manpath=FreeBSD+15.2-RELEASE) is limited to mounted UFS filesystems. Therefore an empty or failed listing cannot establish the absence of snapshots in an unmounted image. Do not mount an original source to satisfy this prerequisite. Existing snapshots, if confirmed, belong to their parent filesystem, not the host as a whole; separately mounted subtrees are separate scopes. The [mksnap_ffs(8) reference](https://man.freebsd.org/cgi/man.cgi?query=mksnap_ffs&sektion=8&manpath=FreeBSD+15.2-RELEASE) documents creation of UFS snapshot files and their relation to a filesystem. Creating a snapshot is a state-changing operation, deliberately excluded here.

Keep three findings separate:

- filesystem geometry and reported flags;
- locations and scope of snapshots observed through a documented method;
- acquisition coverage of the original filesystem and any snapshot files.

The FreeBSD [dump(8) reference](https://man.freebsd.org/cgi/man.cgi?query=dump&sektion=8&manpath=FreeBSD+15.2-RELEASE) describes a filesystem backup utility, including incremental levels. A dump is a backup representation selected by the utility, not a raw sector copy. A level-zero dump and an incremental series can have different reconstruction requirements; neither should be described as a complete physical image. Record dump level and dependencies where known. Preserve the original dump files and use an isolated, separately validated restore test if reconstruction is authorized.

## 5. ZFS: inventory the pool before its filesystems

ZFS decouples dataset organization from the individual storage members supplying capacity. The [FreeBSD ZFS Handbook](https://docs.freebsd.org/en/books/handbook/zfs/) and [zfsconcepts(7)](https://man.freebsd.org/cgi/man.cgi?query=zfsconcepts&sektion=7&manpath=FreeBSD+15.2-RELEASE) describe datasets, snapshots, clones and mount points. A mirror, RAID-Z group or nonredundant data vdev is part of a pool's topology; a pool may also include special, log, cache or spare devices whose roles must be understood rather than treated as equivalent; see [zpoolconcepts(7)](https://man.freebsd.org/cgi/man.cgi?query=zpoolconcepts&sektion=7&manpath=FreeBSD+15.2-RELEASE).

Assume the synthetic VM already contains an imported pool named `tanklab`. The following commands are status and property queries, not pool import instructions.

```sh
zfs version
zpool status -P tanklab
zpool status -g tanklab
zpool get guid,health,readonly tanklab
```

The [zfs(8) reference](https://man.freebsd.org/cgi/man.cgi?query=zfs&sektion=8&manpath=FreeBSD+15.2-RELEASE) describes version reporting for the ZFS userland utility and kernel module. [zpool-status(8)](https://man.freebsd.org/cgi/man.cgi?query=zpool-status&sektion=8&manpath=FreeBSD+15.2-RELEASE) defines the full-path and GUID views. Preserve both, together with the pool GUID and the topology as observed. [zpool-get(8)](https://man.freebsd.org/cgi/man.cgi?query=zpool-get&sektion=8&manpath=FreeBSD+15.2-RELEASE) and [zpoolprops(7)](https://man.freebsd.org/cgi/man.cgi?query=zpoolprops&sektion=7&manpath=FreeBSD+15.2-RELEASE) describe the reported pool properties.

The status report can document member states and error counters as observed at collection time. It does not independently authenticate user files, prove the historical pool layout, verify that all members were acquired, or establish whether a previous state was altered. A pool reporting a healthy state may still contain a logically incomplete collection. Conversely, a degraded pool does not, by itself, establish which files are missing.

If the actual preservation package comprises disk images, inventory the separately acquired members, their acquisition times and the expected topology from any preserved source inventory. A sequence of member images made while the pool was changing may not constitute a coherent point-in-time view. Do not conclude that one mirror member is interchangeable with a full pool acquisition without a version- and topology-specific examiner validation. A missing member, incompatible feature or unrecognized encryption scheme is a stop for specialist assessment, not a reason to try forced imports, repairs, replay, rollbacks or upgrades.

A reported read-only pool property is supplementary metadata, not proof of effective hardware write protection or that the original bytes were never modified.

## 6. Distinguish ZFS datasets, snapshots, bookmarks and clones

Inventory filesystem and volume datasets in the already imported pool and then deliberately request historical object types. Plain `zfs list` may not include snapshots, depending on pool configuration. In the synthetic VM:

```sh
zfs list -Hp -r -t filesystem,volume \
  -o name,type,guid,mountpoint,mounted,canmount,origin,keystatus \
  tanklab

zfs list -Hp -r -t snapshot \
  -o name,guid,creation,createtxg,used,referenced,clones \
  tanklab

zfs list -Hp -r -t bookmark \
  -o name,guid,creation,createtxg \
  tanklab
```

The [zfs-list(8) manual](https://man.freebsd.org/cgi/man.cgi?query=zfs-list&sektion=8&manpath=FreeBSD+15.2-RELEASE) documents explicit type selection, recursion, tab-delimited output without headers and exact numeric formatting. Keep the command and column order with each output file. An inapplicable property, blank result or error is not a substitute for a verified zero. [zfsprops(7)](https://man.freebsd.org/cgi/man.cgi?query=zfsprops&sektion=7&manpath=FreeBSD+15.2-RELEASE) defines property meaning and applicability.

For each observed historical object, record its full name, object type, pool and dataset GUID where available, raw creation value and parent relationship. The recorded creation time is a dataset timestamp, not necessarily a reliable external clock reading or the modification time of a specific file. The creation transaction group is useful for ordering within the pool; do not compare its value as a universal timestamp across pools. A GUID can support object identity, including identifying a replicated snapshot, but it is not a cryptographic digest of the exported bytes.

A ZFS filesystem snapshot preserves that filesystem's view at its snapshot point. A zvol snapshot preserves that logical volume's view. Neither inherently includes a distinct child filesystem's contents. Filesystem snapshots may be able to share a name across multiple datasets, but the common name alone is not proof that the expected set was captured.

A bookmark retains a historical reference usable in appropriately scoped replication workflows; it is not a separate filesystem view containing the named snapshot's accessible file contents. A clone starts with the contents of its origin snapshot but is writable and can diverge. Do not mistake a clone's present contents for the preserved historical view.

Likewise, snapshot storage-use accounting reflects shared blocks. A snapshot with a low or zero **used** value can still reference data; **referenced** reflects data accessible through that dataset, which may overlap data accessible through other datasets. The numbers cannot simply be added together as independently collected bytes.

Record encryption and key availability without acquiring or disclosing key material. An unavailable key may prevent authorized interpretation even when ciphertext has been preserved. Metadata inventory is not a decryption procedure. Never change key status or bypass access restrictions to complete this guide.

## 7. Understand what a replication stream can establish

A ZFS send stream is a serialized logical representation, not an image of every backing disk. A full send and an incremental send differ in necessary dependencies. An incremental stream requires a compatible base; replication options affect whether descendants, intermediate snapshots, properties, holds or exclusions are represented. Raw encrypted send is still a logical stream, not a raw physical-device acquisition.

The [zfs-send(8) manual](https://man.freebsd.org/cgi/man.cgi?query=zfs-send&sektion=8&manpath=FreeBSD+15.2-RELEASE) defines these distinctions. This reference intentionally provides no send, receive, import, mount or restore commands. A receive changes destination storage; preserving or testing a stream should be a separate, authorized procedure with a disposable destination, known version compatibility and no access to original media.

For a stream already in a preservation package, retain the initial bytes and recorded source dataset/snapshot GUIDs, creation time, exact generating command and mode, incremental base, included and excluded descendants, tool version, documented encryption state, destination-validation results and any errors. If the export's scope or base is unknown, record that uncertainty; the format label alone cannot fill the gap.

A successful restore may establish that **a particular logical representation** is readable in the tested environment. It cannot establish that all previous or deleted filesystem states, partition information, unused sectors, other devices or unrelated snapshots were captured. Treat separately acquired byte images, logical streams and file exports as different evidence objects with independent verification records.

## 8. Practice exercise: scope a fictional evidence package

This scenario is deliberately invented. It contains no terminal output and no examination results.

| Item in a supplied imaginary manifest | What it covers, if the manifest is accurate | What remains to establish |
| --- | --- | --- |
| One UFS2 root-partition image | Presented bytes of that partition | Whole-disk geometry, independently mounted `/var`, omitted ranges |
| Snapshot `tanklab/app@day1` | Designated application filesystem at that snapshot point | Snapshot identity and content, presence of child database dataset |
| Dataset `tanklab/app/db` | A separate dataset name | Whether its snapshot was collected; database transaction consistency |
| Bookmark `tanklab/app#day0` | Reference to a historical point | Whether the corresponding data remains available |
| Incremental stream labeled day0 to day1 | A purported change representation | Correct base and target GUIDs, included object types, validation |
| One pool-member image | Bytes from one identified storage member | Remaining topology and whether the pool can be reconstructed |

Suppose the training question is whether a database record existed at a particular earlier time. The application snapshot name is not sufficient: the separate database dataset could have its own snapshot schedule. Even if that dataset's snapshot is present, storage-level consistency and application-level transactional consistency are different questions. Review the applicable database's supported backup and recovery method. Do not infer a person's act from a stored row or filename.

For the exercise, mark each required source as **observed**, **reported only**, **out of scope**, **missing** or **unresolved**. Only upgrade an item to observed when an actual verified source supports it. Write one sentence for each gap describing what additional, authorized evidence would resolve it. Do not manufacture an inventory command's output.

## 9. Preserve the inventory as evidence in its own right

Use the following worksheet against a fictional case or, privately, a supplied authorized package. Keep volatile identifiers and any sensitive local paths in the protected evidence record rather than public reports.

| Field | What to retain |
| --- | --- |
| Collection scope | Evidence ID, source layer, exact boundaries and approval |
| Identity | Device, partition/provider and filesystem, pool and dataset identifiers; parent/child relationships |
| Geometry or topology | Sector size and ranges, member roles and missing devices, as appropriate |
| Historical coverage | Snapshot type and GUID, raw creation value, transaction group if relevant, base/dependency |
| Acquisition representation | Image, dump, stream, file export or inventory; byte size and omissions |
| Method record | Tool and OS versions, exact commands, UTC start/end, exit status, stdout/stderr, operator |
| Integrity | Source/working-copy digest records; verification after analysis; documented read errors |
| Consistency and restrictions | Source static or changing, unknown clock offset, lock state, compatibility and documented limits |
| Conclusion and review | Narrow claim, qualifying evidence, unresolved questions, independent reviewer |

For a preserved local inventory file, FreeBSD's [sha256(1) reference](https://man.freebsd.org/cgi/man.cgi?query=sha256&sektion=1&manpath=FreeBSD+15.2-RELEASE) supports SHA-256 digest calculation. On a synthetic saved report only, the expected procedure is to calculate and record its digest, copy it to the designated working directory and calculate the corresponding digest there. Equal digests support byte equality of those two files at verification time. They do not verify the truth or completeness of the reported inventory, whether the underlying pool was consistent, or whether missing evidence ever existed. Recheck the preservation copy after work; if an unexpected change occurs, isolate the affected object, record the discrepancy and stop interpretation.

A defensible report should say, for example, that a specific supplied export from a named dataset was examined under a documented tool version, not that the entire server was recovered. Avoid conclusions about absent files or records if the relevant filesystem, dataset, snapshot or stream dependency was not established. For encryption, degraded media, incomplete pools, unsupported feature flags, suspected unstable sources or legal preservation decisions, defer acquisition design or recovery to a qualified examiner and the appropriate authorized stakeholders.

This guide is educational. It is not a substitute for documented authorization, acquisition-tool validation, case-specific preservation plans or legal advice.
