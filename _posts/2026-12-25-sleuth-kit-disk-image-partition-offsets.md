---
title: 'The Sleuth Kit disk image primer: partition offsets, sector units and file system boundaries'
description: 'Use img_stat, mmls, fsstat and fls on a reproducible MBR/FAT12 image to verify partition offsets and sector units before making file system evidence claims.'
slug: sleuth-kit-disk-image-partition-offsets
date: '2026-12-25T10:30:28-05:00'
revised: '2026-12-25'
author: Wirewalk Forensics Editorial
content_type: Technical Guides
format: Reproducible lab
topics:
- Disk and device evidence
- Evidence preservation
- Evidence quality
- Filesystems
tools:
- The Sleuth Kit
- img_stat
- mmls
- fsstat
- fls
- Python
- sha256sum
platforms:
- Cross-platform
- Linux
artifact_types:
- Raw disk image
- Partition table
- File system metadata
filesystems:
- FAT12
methods:
- Working-copy verification
- Partition inventory
- Known-answer fixture validation
use_cases:
- Disk image examination readiness
- File system scope documentation
- Tool validation
level: Beginner
prerequisites:
- Evidence foundations and basic command-line use
- Isolated training directory with Python 3 and The Sleuth Kit
- No real device or case image needed
layout: article
editorial: true
issued: '2026-12-25'
version: '1.0'
version_scope: 'The Sleuth Kit 4.12.1 (Debian trixie 4.12.1+dfsg-3) and CPython 3.12.16, Linux x86_64; UEFI 2.11 legacy MBR layout; raw image with 512-byte sectors and one synthetic FAT12 volume.'
execution_status: 'Executed two deterministic fixture builds and nine TSK inspection/negative-control commands; verified volume bytes, geometry, known file name and unchanged source hashes. GPT, other file systems and real-device acquisition were not tested.'
permalink: /writing/sleuth-kit-disk-image-partition-offsets/
doc_id: WW-F-A-0009
related:
- freebsd-ufs-zfs-evidence-inventory
- build-an-evidence-preservation-record
- apfs-snapshots-time-machine-evidence-limits
- sqlite-wal-evidence-scope
last_modified_at: '2026-12-25T10:30:28-05:00'
content_sha256: 778edf3e3419d5f9d8eac20109fb66707130ac9aca63c85f6996de44161c0e8f
---

A disk image can be structurally readable and still be the wrong evidence boundary. Is its first byte the start of the source disk, a selected partition, a file system inside a virtual disk, or a derivative with a different origin? Without resolving that question, the same numeric offset may point to completely different bytes. A file system tool might fail outright, recognize an unrelated structure, or report plausible artifacts from the wrong volume.

This tutorial teaches a small, repeatable inventory workflow using The Sleuth Kit (TSK). The lab creates a raw, nonbootable image containing a single synthetic FAT12 partition and a separately written file containing that same volume. There are no actual case artifacts, devices, credentials or recovered deleted files. We read the images using TSK without mounting them or changing their structures.

**Validation:** the fixture generator and TSK commands ran December 25, 2026 on Linux x86_64 with CPython 3.12.16 and the Debian trixie TSK package 4.12.1+dfsg-3. All downloaded tool and library packages were checked against the SHA-256 values on their official Debian package download pages before local unpacking. This Markdown article and the accompanying code do not install anything or access a device. The test validates one synthetic geometry, not comprehensive tool correctness or parser security.

## 1. Establish the image origin before interpreting an offset

Keep the following layers distinct during the first examination:

| Layer | Questions to settle |
|---|---|
| Acquisition container | Is it raw bytes, segmented raw data, a forensic container, a virtual disk or a logical file collection? Which segments and metadata were supplied? |
| Image address space | Where does offset zero begin, and what is the length of the accessible byte stream? |
| Partition scheme | Are there MBR, GPT, BSD disklabel or other volume structures? Are their reported ranges coherent? |
| File system or volume container | Does the selected range hold a directly readable file system, or another layer such as an encrypted or aggregated volume? |
| File system object | Which metadata record, name, content block or cluster is being described? How does this identifier differ from a physical disk address? |

For ordinary uncompressed raw disk images, a sector address relative to the image origin converts to a byte offset by multiplication. An offset inside an image format such as a compressed forensic container is not necessarily the byte offset in the container's host file; TSK interprets the exposed image address space. Distinguish host-file size, logical image length and device capacity.

The [UEFI 2.11 specification, Chapter 5](https://uefi.org/specs/UEFI/2.11/05_GUID_Partition_Table_Format.html) describes legacy MBR partition records and GPT structures. An MBR record includes a type code, starting logical block address (LBA) and length in logical blocks. GPT has its own partition entries, checksums and primary and backup structures. A protective MBR can be part of a GPT disk; finding an MBR signature alone does not prove a legacy-only partition scheme.

In this training lab, the source logical sector size is known because the generator defines it as 512 bytes. On real evidence, establish the logical sector size using acquisition records and format information before choosing the parser's sector size. A 4096-byte physical sector on media presenting 512-byte logical sectors is not a reason to replace 512 with 4096. Do not infer geometry solely from a familiar partition start.

## 2. Generate a known-answer raw disk and volume

Download these resources:

- [Inert fixture generator](/assets/labs/sleuth-kit-offsets/make_fixture.py)
- [Known-answer and negative-control verifier](/assets/labs/sleuth-kit-offsets/verify_fixture.py)
- [Lab instructions and dependency scope](/assets/labs/sleuth-kit-offsets/README.md)
- [Captured local validation transcript](/assets/labs/sleuth-kit-offsets/verification.txt)

Read the two scripts. Run on a maintained, approved local installation of TSK and Python in an isolated, writable training directory, with no administrator privileges. The generator accepts the name of a new directory only; it refuses to overwrite an existing directory or file. Nothing in this exercise requires opening a real storage device, attaching an image to the operating system, booting it, mounting it, repairing it or extracting anyone's data.

```sh
python3 --version
mmls -V
python3 make_fixture.py lab-output
```

The generator writes a 4 MiB disk-shaped image, `synthetic.img`, and a 2 MiB volume-shaped image, `partition.img`. It places the volume bytes into the synthetic disk starting at LBA 2048. The volume contains one deliberately allocated root-directory file, `KNOWN.TXT`, with artificial text and a fixed training timestamp, not a real user activity record.

The exact geometry is:

| Quantity | Value |
|---|---:|
| Disk image size | 4,194,304 bytes |
| Disk sectors | 8,192 |
| Logical sector size | 512 bytes |
| Primary partition start | 2,048 sectors |
| Partition length | 4,096 sectors |
| Inclusive partition end | 6,143 sectors |
| Partition byte start | 1,048,576 bytes |
| Partition byte length | 2,097,152 bytes |
| Exclusive partition byte end | 3,145,728 bytes |

The inclusive end is start + length − 1. For byte slicing, it is less error-prone to use an exclusive end: (start + length) × sector size. The separate volume file contains just that byte range and starts at its own byte zero. This origin change is central to the exercise.

## 3. First read the image and partition structure

TSK's [img_stat manual for 4.12.1](https://github.com/sleuthkit/sleuthkit/blob/sleuthkit-4.12.1/man/img_stat.1) describes container-specific inventory. Its [mmls manual](https://github.com/sleuthkit/sleuthkit/blob/sleuthkit-4.12.1/man/mmls.1) describes partition layouts, image type and sector-size options. Both accept `-i raw` for this known input and `-b 512` to explicitly set the underlying device sector size.

```sh
img_stat -i raw -b 512 lab-output/synthetic.img
mmls -i raw -b 512 lab-output/synthetic.img
```

The locally observed `img_stat` result was:

```text
IMAGE FILE INFORMATION
--------------------------------------------
Image Type: raw

Size in bytes: 4194304
Sector size:    512
```

Observe how `mmls` describes that same image. This is the actual fixture output:

```text
DOS Partition Table
Offset Sector: 0
Units are in 512-byte sectors

      Slot      Start        End          Length       Description
000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)
001:  -------   0000000000   0000002047   0000002048   Unallocated
002:  000:000   0000002048   0000006143   0000004096   DOS FAT12 (0x01)
003:  -------   0000006144   0000008191   0000002048   Unallocated
```

The entry on display row 002 starts at sector 2048. Neither the display row number 002 nor the MBR slot label 000:000 is the file system's sector offset. Use the Start column and the stated units.

Notice the primary table metadata row and the first unallocated range both include sector zero. The TSK manual notes that metadata ranges can overlap allocated and unallocated ranges. The unallocated rows are virtual representations of gaps between volume allocations, not distinct stored partition records. Summing all four Length cells would give more sectors than the image contains. Inventory allocated ranges and metadata ranges separately, using interval unions when calculating coverage.

The DOS FAT12 label on the partition row expresses the interpreted type code in the MBR. It is not an independent examination of the structure inside the partition. Confirm that layer next.

## 4. Validate the file system with the correct origin

The [fsstat 4.12.1 manual](https://github.com/sleuthkit/sleuthkit/blob/sleuthkit-4.12.1/man/fsstat.1) defines `-o` as the image-relative sector offset to the file system, not a byte offset. The [fls manual](https://github.com/sleuthkit/sleuthkit/blob/sleuthkit-4.12.1/man/fls.1) uses the same sector offset convention when listing file names. Here we inspect metadata and allocated fixture names, not deleted-file recovery.

```sh
fsstat -i raw -b 512 -o 2048 -t lab-output/synthetic.img
fsstat -i raw -b 512 -o 2048 lab-output/synthetic.img
fls -i raw -b 512 -o 2048 -u lab-output/synthetic.img
```

The type-only query returned `fat12`. The full `fsstat` output contained the following observed lines (other fields are retained in the validation transcript):

```text
File System Type: FAT12

Sectors before file system: 2048

File System Layout (in sectors)
Total Range: 0 - 4095
* Reserved: 0 - 0
** Boot Sector: 0
* FAT 0: 1 - 12
* FAT 1: 13 - 24
* Data Area: 25 - 4095
** Root Directory: 25 - 38
** Cluster Area: 39 - 4095
```

These reported file system layout sector numbers are local to the volume. In this fixture the root directory begins at volume-relative sector 25, which is image-relative sector 2073 (2048 + 25). The file system sector size here equals the image's logical device sector size; do not blindly add sector numbers from views with different addressing units.

The `fls -u` result included:

```text
r/r 3:  KNOWN.TXT
v/v 65139:  $MBR
v/v 65140:  $FAT1
v/v 65141:  $FAT2
V/V 65142:  $OrphanFiles
```

The output's artificial `KNOWN.TXT` matches the generator's intended allocated filename. TSK also presents virtual metadata entries; do not treat these as ordinary user-created filenames. Recognizing an allocated name does not establish who created it or when, whether the content was opened, or whether other relevant files were captured. The fixture verifier checks name recognition, not all file content or valid interpretation of every possible FAT structure.

Now point the same type-only check at the generated volume file:

```sh
fsstat -i raw -b 512 -o 0 -t lab-output/partition.img
```

This independently returned `fat12`. The same volume bytes are present in both images, but the second image has no preceding disk gap or primary partition table. Its volume starts at sector zero, not sector 2048.

## 5. Verify what three incorrect invocations actually do

Our verifier intentionally ran three wrong commands against the synthetic whole-disk image. All failed with exit status 1 on the pinned TSK build.

| Incorrect setting | Observed diagnostic |
|---|---|
| `-b 512 -o 0` | Cannot determine file system type |
| `-b 512 -o 1048576` | Sector offset supplied is larger than disk image (maximum: 8192) |
| `-b 4096 -o 2048` | Sector offset supplied is larger than disk image (maximum: 1024) |

The first command asked a file system parser to examine the start of the disk, not the start of its partition. The second accidentally supplied the byte start as a sector number. The third supplied an incompatible logical sector size. For comparison, 2048 × 4096 would indicate byte offset 8,388,608, beyond our four-MiB fixture.

These are controlled negative results for one geometry, not a promise that incorrect offsets always fail so clearly. If a failed command is thought to reflect an unsupported file system, resolve the image type, origin, units and offset first. If a plausible result is returned at an unexpected location, it still requires corroboration. For a real image, nested containers, logical-volume mappings, incomplete segments or unsupported file systems can require a specialized workflow.

## 6. Reproduce the validation and preserve the hashes

The downloadable verifier builds two clean sets of fixture images in temporary directories, compares them byte-for-byte, independently verifies that the partition image equals the disk image's expected byte slice, runs the named TSK checks, exercises the negative controls and checks the hashes again.

```sh
python3 verify_fixture.py
sha256sum lab-output/synthetic.img lab-output/partition.img
```

The measured generated-file SHA-256 values were:

| File | SHA-256 |
|---|---|
| synthetic.img | `81063699a8067a0b6440fba60a8cc88c2d38c8a4048a0d23ceac20247dc9d392` |
| partition.img | `fb4b4219968277ec7ee3cad4c8e08929994b48dda0b2849444a4e8170416ec97` |

Five groups of assertions passed: deterministic bytes and matching partition slice; raw and partition geometry; file system identification, geometry and allocated name; three negative controls; and unchanged fixture hashes. Command output and tool package provenance are retained in the downloadable transcript. The temporary verification images were cleaned up by the verifier. For manual cleanup, delete only the newly created training directory after confirming its path.

Matching hashes before and after an examination demonstrate that these particular file bytes did not change between hash checks. They do not prove that acquisition of an original device was complete, that the image provenance is correct or that the parser interpreted every structure accurately. That distinction matters more than the success of a single read.

## 7. Document the examination boundary

For a lawful acquisition or a separately authorized working copy, complete the [evidence preservation record](/writing/build-an-evidence-preservation-record/) and record these items before advancing to detailed artifact interpretation:

- Supplied image identifier, format, original acquisition scope, complete segment manifest, documented logical sector size, accessible image byte length and all known acquisition failures or excluded regions.
- Image origin, volume-layer path, parser versions and exact command line; report units, start, length and end for each relevant range.
- Partition scheme and an independent check of consistency, including overlaps, truncation and metadata coverage; distinguish allocated volumes from tool-represented gaps.
- Methods and hashes for creating any working copy or derivative; retain original image metadata, original hashes and the source-to-derivative offset mapping.
- File system detection results, unsupported layers, errors, assumptions and unresolved questions. When images contain multiple levels of storage virtualization, an offset in one level may not map linearly to the next.

If the available material begins at a volume instead of the original disk, explicitly report that missing partition metadata and surrounding sectors may remain outside the supplied evidence boundary. With SSDs, encryption, snapshots, RAID, volume managers and virtual disks, a simple flat-image partition inventory is often insufficient. This lab did not assess those complexities and provides no acquisition procedure for actual devices. Seek competent forensic assistance and counsel when authority, preservation or scope is uncertain.

A defensible result is not “the disk was examined” because a file appeared in a tool. It identifies the exact image, mapped byte range, file system layer, tool build, observed structures and limitations. Here we can establish one known synthetic FAT12 volume at LBA 2048 and confirm that it starts at LBA zero in the volume-only derivative. We cannot conclude anything about real-media capture completeness or attribute an activity to a person.
