---
title: "ext4 inode timestamps: validate field presence, epoch extension and precision"
seo_title: "ext4 Inode Timestamp Forensics: Field Presence and 2038 Decoding"
description: "A defensive ext4 filesystem evidence reference and reproducible Python lab validating per-inode timestamp field boundaries, signed seconds, nanoseconds and uncertainty using 18 synthetic known answers."
date: '2026-12-28T10:40:00-05:00'
issued: '2026-12-28'
revised: '2026-12-28'
last_modified_at: '2026-12-28T10:40:00-05:00'
version: '1.0'
doc_id: WW-F-A-0031
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: ext4-inode-timestamp-field-validation
permalink: /writing/ext4-inode-timestamp-field-validation/
content_type: Technical Guides
format: Reproducible lab
topics:
- Filesystems
- Timestamps
- Evidence quality
- Tool validation
tools:
- Python
platforms:
- Linux
artifact_types:
- Inode metadata
- Timestamp records
filesystems:
- ext4
methods:
- Known-answer fixture validation
- Timestamp normalization
- Coverage assessment
use_cases:
- Filesystem evidence interpretation
- Parser validation
- Timeline interpretation
level: Intermediate
version_scope: "Linux kernel 6.12 ext4 on-disk inode documentation, Linux man-pages statx(2) and inode(7) reviewed December 28, 2026. Closed fixture run in CPython 3.12.16 on Linux 6.18.64 x86_64; not an execution of the kernel ext4 parser or an ext4 image examination. Scope limited to 128- and 256-byte teaching records."
execution_status: "Executed 18 synthetic known-answer cases in Python; all comparisons passed and fixture hashes were unchanged. No disk, inode table, journal, image, kernel ext4 code, forensic tool, live device or production evidence was examined."
prerequisites:
- Basic Python and hexadecimal numbers
- Basic inode and directory-entry concepts
- Working-copy integrity practices
related:
- normalize-timestamps-without-inventing-a-timeline
- sleuth-kit-disk-image-partition-offsets
- freebsd-ufs-zfs-evidence-inventory
- build-an-evidence-preservation-record
content_sha256: 1f7d81344a9e3fb9e9a13b356e09c8a9296e92cc96036d13cb56c06a5a8ce086
---

An ext4 timestamp can look syntactically correct and still describe the wrong thing. A parser might render January 2038 as a date in 1901, treat an unused region of a large inode as a creation timestamp, or display an access time with nine digits after the decimal when only whole seconds were preserved. Each mistake has a different cause. An examination report needs to keep representation, semantics and source validity separate.

This exercise evaluates a deliberately limited, original Python decoder using 18 invented byte arrays. Its layout reference is the [Linux kernel 6.12 ext4 inode documentation](https://docs.kernel.org/6.12/filesystems/ext4/inodes.html). It does not acquire or parse a real ext4 filesystem, does not search for deleted files, and makes no changes to a mounted or unmounted source. The executed result is the fixture comparison, not an ext4 implementation or forensic-tool benchmark.

## 1. Decide what the timestamp represents before decoding it

For an ordinary inode in scope, distinguish the four attributes below. Their meanings differ from application event times and from any assertion about a person's actions.

| Inode attribute | Interpretation | Investigation caution |
| --- | --- | --- |
| Access time (`atime`) | Stored last-access attribute | Consult the mount policy, inode flags and documented access behavior; a particular read need not update the value. |
| Data modification time (`mtime`) | Stored content-modification attribute | A preserved attribute is not an independently authenticated content history. |
| Inode status-change time (`ctime`) | Stored inode status-change attribute | Changes to metadata such as ownership or permissions can affect it; it is **not** creation time. |
| Creation time (`crtime`, often called birth time) | Stored creation attribute where supported | A copied object's inode birth does not establish when its content was first authored elsewhere. |

The upstream [Linux inode(7) manual](https://man7.org/linux/man-pages/man7/inode.7.html) documents the different interfaces and update semantics for these fields. A true event timeline should corroborate the timestamps with independently scoped application or service evidence, establish clock context, and preserve raw records. This is especially important if an interval is critical or there are unexplained source differences.

Do not conflate all UNIX-derived filesystems. Similar field names in other filesystems do not imply the same on-disk byte layout. Even within an ext4 filesystem, legacy-sized inode records and larger records can provide different timestamp detail.

## 2. Establish source geometry and field eligibility

The kernel documentation describes a fixed-size core inherited from earlier ext filesystems, with newer fields in an extended region. The superblock specifies the inode record size for the filesystem; each extended inode also indicates how much of its extra region is used for structural fields. Both matter when establishing field eligibility.

An examiner needs the actual verified filesystem geometry, inode number, feature flags, allocation/context and structural validity before treating bytes as an inode. In particular, a record discovered in another location, an inode from a different filesystem or an unverified carving result cannot be validated merely by passing timestamp arithmetic tests. The exercise below receives the declared size as a fixed fixture input, not from a superblock parser.

For the four timestamps examined here, these offsets are relative to the **beginning of a teaching inode record**, not a disk, partition or filesystem byte offset. The kernel layout describes little-endian fields.

| Attribute | Four-byte seconds field | Four-byte extension field |
| --- | --- | --- |
| atime | `0x08` | `0x8c` |
| ctime | `0x0c` | `0x84` |
| mtime | `0x10` | `0x88` |
| crtime | `0x90` | `0x94` |

In a 128-byte teaching record no timestamp extension is available. For a 256-byte record, the value at offset `0x80` supplies the used extension span. Suppose that value is eight bytes. The structural span then ends at offset `0x88` exclusive. The whole `ctime` extension fits exactly, but the `mtime` extension beginning at that boundary does not. The physical bytes remain in the record, but cannot be interpreted as that timestamp extension.

The teaching rule is to require both the complete record of the declared size and the entire selected field to fit in the applicable structural span. Checking only that an array is long enough produces a deceptive result when the unused region happens to contain plausible-looking values.

When the creation-time base field does not fit, this exercise returns **not-present**, not an invented time of January 1, 1970. When the base field fits but the extension field does not, it retains the represented whole seconds and records the missing fractional field as unavailable. A stored fraction of zero in a present extension is different from an absent extension.

## 3. Check the record type and interpretation boundary

The [same kernel layout documentation](https://docs.kernel.org/6.12/filesystems/ext4/inodes.html) describes the special extended-attribute value inode flag, where certain core fields have different meanings. The exercise rejects such an inode rather than producing apparently plausible timestamps from its repurposed fields. Its detection of that one flag is an explicit boundary, not a complete ext4 record validator.

It also deliberately declines to interpret the deletion-time field. The kernel documentation notes that it can have a different role in the legacy orphan-list structure. A numeric value there may require additional filesystem-level interpretation; the scope of the fixture cannot establish when something was deleted.

Actual forensic validation may require filesystem UUID and inode identity, checksum verification where supported, feature handling, and an examiner's understanding of allocation and acquisition state. None is implemented by this teaching decoder. Unknown or invalid records belong in a review queue rather than being forced into one common table.

## 4. Decode the two parts without a floating-point conversion

When a selected extension exists, the lower bits of its word extend the range of signed seconds; the remaining bits record a subsecond component. Following the interpretation described in the kernel's inode-timestamp section, the lab uses:

```text
base = signed 32-bit little-endian seconds
extension = unsigned 32-bit little-endian word
epoch_index = extension AND 3
seconds = base + epoch_index * 4294967296
nanoseconds = extension shifted right by 2
```

The lab rejects a fraction of one billion nanoseconds or more, rather than carrying over into the next second or quietly truncating it. This is a validation decision for the teaching profile, not a complete corruption-repair policy.

The epoch adjustment is important at the signed 32-bit boundary. In a synthetic pair with seconds word `0x80000000` and extension word `0x00000001`, the initial signed value is negative, but the represented final seconds value is positive 2,147,483,648. That is 2038-01-19 03:14:08 UTC, one second later than signed 32-bit positive maximum. Reading the low word as unsigned would happen to work in some cases and fail in others; the sign and extension must be interpreted together.

The documentation also discusses historical problems around encoding and decoding time ranges. Treat this as a reason to establish the writer and reader's precise supported versions and test known answers, not a license to reinterpret unusual dates based on an expected narrative.

The script does not render calendar strings: it returns integral seconds and, if available, nanoseconds separately. That makes comparison of exact values possible without floating-point rounding or treating display formatting as independent evidence of source precision. Even a legitimate nanosecond representation does not establish nanosecond clock accuracy or absolute event chronology.

## 5. Reproduce the fixed local lab

Download the [Python exercise](/assets/labs/ext4-inode-time/check_inode_times.py), [README](/assets/labs/ext4-inode-time/README.md) and [observed transcript](/assets/labs/ext4-inode-time/observed-run.txt). Save the script in an empty, isolated training directory and inspect it. The lab accepts no input path or argument. It creates small immutable byte arrays containing invented words and compares each outcome with a hard-coded known answer. No raw image or live device is necessary.

Run:

```sh
python3 --version
uname -srm
python3 check_inode_times.py
```

The locally captured output on December 28, 2026 includes these lines (the linked transcript contains all of the case outcomes):

```console
Python 3.12.16
Linux 6.18.64 x86_64
PASS legacy-negative: ('seconds-only', -1, None)
PASS legacy-no-crtime: ('not-present',)
PASS unused-slack-not-extension: ('seconds-only', 1, None)
PASS per-field-span-ctime: ('extended', 3, 2)
PASS per-field-span-mtime: ('seconds-only', 3, None)
PASS atime-nanos-max: ('extended', 0, 999999999)
PASS last-signed-positive: ('extended', 2147483647, 0)
PASS first-post-2038: ('extended', 2147483648, 0)
PASS higher-epoch: ('extended', 8589934592, 0)
PASS birth-seconds-only: ('seconds-only', 10, None)
PASS birth-full: ('extended', 10, 1)
PASS birth-slack-not-creation: ('not-present',)
PASS invalid-nanos: nanoseconds out of range
PASS truncated: record-size mismatch or unsupported profile
PASS oversized-span: extended-field span invalid
PASS unaligned-span: extended-field span invalid
PASS ea-value-inode: extended-attribute value inode not in profile
PASS dtime-boundary: field not in profile
PASS 18/18 known answers; all fixture hashes unchanged
```

The positive controls differentiate 128-byte and 256-byte records, per-field span boundaries, signed seconds, higher epoch bits and real zero nanoseconds. The negative controls prevent unsupported record types and malformed values from becoming timestamps. The script recomputes a SHA-256 digest for each synthetic array after the comparisons and checks that all digests remain unchanged. These are only hashes of local invented teaching data, not acquisition verification or a disk-image integrity result.

A reviewer can calculate the expected values separately from the kernel documentation and compare them with the transcript. A change to the decoding rule or fixture requires a new dated run, with previous results preserved as appropriate. Passing these known answers does not certify any third-party parser, e2fsprogs release, mounted-view behavior, checksum validator or filesystem image.

## 6. Compare interfaces within their documented scope

A real examiner may receive timestamp values reported through a Linux file-status interface, a forensic image analysis tool, or a collection manifest. Comparing like with like requires recording both the extraction layer and the source. For example, the [Linux statx(2) interface](https://man7.org/linux/man-pages/man2/statx.2.html) has a returned mask giving which requested attributes are supplied; it may present a birth-time field when the backing filesystem supports one. A birth-time value without a corresponding returned availability indicator is not an independent assurance the attribute was actually returned.

Do not infer that a missing birth time from ordinary file-status reporting rules out its presence in the on-disk structure. Also do not assume a viewer's rendered whole-second value proves that no fractional data was stored. Record the viewer version, extraction and precision policy, API availability flags where applicable, source inode and comparison context. Any difference deserves a bounded explanation, not a blanket determination that the first output must be unreliable.

The fixture uses no operating-system filesystem interface. Its Python version and host kernel version describe only where the arithmetic ran.

## 7. Preserve the acquisition boundary

A logical copy of a file is not a copy of its original inode table or associated filesystem structures. A disk image is not automatically consistent merely because it is byte-preserved: the source's acquisition state and treatment of in-progress filesystem transactions matter.

The [Linux kernel 6.12 ext4 administration documentation](https://docs.kernel.org/6.12/admin-guide/ext4.html) warns that even a read-only mount may cause journal replay and writes. Skipping recovery can leave inconsistencies when a filesystem was not cleanly shut down. Do not mount, repair, replay, modify or attach an original evidence object to evaluate these timestamps. Do not change a source system's time or access-update configuration to reproduce a hypothesis. Decide preservation and acquisition actions separately with the qualified examiner.

Use an approved analysis tool on an independently verified, protected working copy only with established feature and version support. Separate any later recovery/transformation experiment from the original, record its rationale and exact method, and do not report its derived output as the source's unchanged state. The [disk-image geometry guide](/writing/sleuth-kit-disk-image-partition-offsets/) covers a separate prerequisite: identify which partition geometry a tool is actually using.

## 8. Report field presence, not just a formatted date

For any timestamp assertion, a review record should identify at least:

- Source artifact and its integrity verification reference.
- Filesystem identity, inode identity, record origin and context.
- Source and tool versions, on-disk layout and feature/field eligibility.
- Raw seconds word, raw extension word if present, and field-presence status.
- Interpreted integral seconds, represented fraction or unavailable status, and normalized display basis.
- Known ambiguity, clock uncertainty, tool limitations, unknown collection state and independent corroboration.

An examiner might correctly determine that a value represents an inode status-change time and still be unable to establish why it changed. A creation timestamp is not document authorship; matching timestamps across systems do not prove causal order. The [timeline interpretation lab](/writing/normalize-timestamps-without-inventing-a-timeline/) covers the adjacent problem of normalization without silently collapsing uncertainty.

The 18 known-answer fixtures are reference checks for a narrowly scoped decoding method. Real examinations require separately established authority, evidence provenance, tested tool compatibility and appropriate professional review. This technical education does not establish legal admissibility or any particular finding.
