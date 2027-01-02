---
title: 'OpenBSD dump archives: qualify incremental coverage, volume receipts and file
  listings'
seo_title: 'OpenBSD Dump Forensics: Incremental Chain, Volume and Listing Evidence'
description: Assess supplied OpenBSD dump and restore backup sets using a fictional
  chain and volume worksheet; distinguish a listing from an accepted restored artifact.
slug: openbsd-dump-restore-incremental-volume-evidence
permalink: /writing/openbsd-dump-restore-incremental-volume-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0250
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Unix artifacts
- Filesystems
- Backup and recovery
- Evidence quality
tools:
- OpenBSD dump
- OpenBSD restore
- Python
- Evidence worksheet
platforms:
- OpenBSD
- Unix
artifact_types:
- Dump archive
- Incremental backup
- Volume inventory
- Listing receipt
filesystems:
- FFS
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Intermediate
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: OpenBSD 7.7 dump(8) and restore(8) manual pages (explicit version);
  collection and restore options and filesystem state require incident-specific evidence.
execution_status: 9 closed synthetic known-answer checks, repeated byte-identically
  using CPython 3.12.16. No native vendor runtime, actual evidence, production environment
  or collector tested.
prerequisites:
- Evidence preservation fundamentals
- Basic source platform terminology
- Disposable Python environment
related:
- openbsd-netbsd-ffs-disklabel-superblock-evidence
- freebsd-ufs-zfs-evidence-inventory
- backup-restore-evidence-acceptance
- sha256-file-manifest-verification
content_sha256: 0ec37f0791b4e689767e6b0e014d2550895cd02750228eeb0f25e53c4c59c473
---

An inherited UNIX backup may be the only surviving view of a filesystem at an important point in time. A set of OpenBSD dump archives is not interchangeable with a sector acquisition, and an incremental volume set is not a standalone full copy. A directory listing produced from one archive may be useful even if the full historical restore cannot be established. This distinction matters when interpreting a missing filename, differences between levels, an apparent recovery or a preserved derivative.

This reference applies only to supplied, authorized backup artifacts, receipts and fictional classroom inventories. Do not run a backup against an evidentiary host, change file flags, modify dump history, write to a source volume, or restore onto an original filesystem. Do not access remote tape systems or resolve operator-provided paths outside the assigned scope. Any separate actual validation must be expressly authorized, isolated and non-destructive to the received materials.

## A backup level is not a complete lineage identifier

The [OpenBSD 7.7 dump(8) manual](https://man.openbsd.org/OpenBSD-7.7/dump.8) describes level zero as a full dump and higher levels as incremental backups based on the preceding lower-level dump. A higher number does not necessarily mean that the immediately previous backup by time is its predecessor. For instance, when a level 2 was captured on Tuesday after level 1 on Monday, another level 2 on Wednesday is normally based on the lower-level Monday dump rather than on the Tuesday dump. The exact selected base must be supported by independent existing receipts.

The same documentation describes historical dump date records and an option to supply a separate baseline time. The date file can contain only one record per filesystem for each level and can be edited. Consequently a later dump-date record may have replaced history, and the base time may have been established in a different way. A later copy of the date file alone does not prove which archive was actually used as the comparison point. Preserve the file as a qualified observation rather than using it to reconstruct unidentified dependency IDs.

A full-looking archive can also have narrower scope. The manual allows a level-zero backup of selected files or directories on a single filesystem, not necessarily an entire filesystem. It also describes the filesystem nodump flag and the configurable level threshold at which that flag is honored, normally excluding flagged files from incremental backups. Neither filename nor level field alone establishes that every path was inspected or retained. Document whether the producer selected a full filesystem or subset, effective exclusion rules, relevant file metadata and any observed errors.

## Reconcile volumes, not just archive names

A dump may span several physical or stored volumes. The manual describes operator-mediated continuation and sequential use of file or medium destinations, including restart behavior after a volume error. Preserve each acquired volume with its own digest, byte length, original source identity and receipt number. A file named volume2 is not necessarily the correct second volume. A replacement medium written after an error must not be silently combined with an abandoned copy for the same logical position.

| Receipt dimension | Required context | Limitation |
| --- | --- | --- |
| Dump identity | Filesystem source identity, dump creation time, level, base identity | A matching numeric level is not adequate |
| Volume position | Dump identity plus position, expected membership and independently verified copy | A sequence inferred from filenames may omit or duplicate a volume |
| Error status | Original operator report and reader warning, including unresolved bad records | A successful final status may not establish all bytes read |
| Listing | Exact archive, requested namespace and reader version | A listed name is not proof of readable file data |
| Restored derivative | Separate isolated target and copy receipt, hash, comparison scope | A restored representation is not the original medium |

OpenBSD 7.7's dump manual warns that fewer than 32 filesystem read errors are ignored. This is a release-specific caveat, not a generalized universal threshold for all utilities. It reinforces the need to retain diagnostic output and consider unresolved read errors even when a command is reported successful. A full forensic image with acquisition-error accounting solves a different question from a logical backup.

## Table of contents and restore evidence are different

The [OpenBSD 7.7 restore(8) manual](https://man.openbsd.org/OpenBSD-7.7/restore.8) documents a table-of-contents mode that reports requested file names present in the backup directory. It also describes rebuilding a filesystem from a full backup followed by necessary incrementals and the state file used between successive restores. Those rebuild operations modify the target and are not procedures for examining originals. The manual distinguishes inconsistencies such as a directory listing with a name whose data cannot be found during reading, media read errors and incorrect incremental ordering. It further warns that dumps made from active filesystems can lead to inconsistent incremental restoration.

If an authorized expert supplies listing output, identify the tool version, selected archive, volume completeness and extraction context. Preserve full diagnostic output and the listing digest. Do not infer that a listed file was actually readable, or that a path omitted from an incremental listing was absent from the source filesystem. An omitted name may instead have been unchanged relative to the lower-level base, excluded or beyond the collected scope. A separately supplied restored file needs independent content bytes and digest; preserve its relation to the archive and document the restored metadata semantics.

A chain can be ordered and complete in a supplied receipt while the backup cannot actually be restored due to damaged media or incompatible interpretation. Conversely a single archive may provide a specifically requested file without supporting a complete reconstruction. Do not claim a whole restore from a single successful file extraction. Tie every proposed finding to the right unit.

## Classroom receipt exercise

Download the [closed worksheet](/assets/labs/openbsd-dump-chain/lab.py), [README](/assets/labs/openbsd-dump-chain/README.md), [recorded observations](/assets/labs/openbsd-dump-chain/observations.txt) and [SHA-256 manifest](/assets/labs/openbsd-dump-chain/SHA256SUMS). The archive rows are invented tuples with explicit predecessor identity and expected volume positions. All content-receipt Booleans are fictional stipulations, not an assertion that extracted bytes were hashed. No archive or filesystem is read.

In the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual local output from CPython 3.12.16, repeated with identical bytes:

```text
PASS Wednesday depends on Monday: receipt-complete
PASS Tuesday chain: receipt-complete
PASS missing volume: volume-mismatch
PASS duplicate position: volume-mismatch
PASS unknown predecessor: missing-predecessor
PASS same-level parent: level-conflict
PASS name only: listing-only
PASS receipt present: content-receipt
PASS omitted listing: not-established
9 known-answer checks; no dump or restore execution
```

These are 9 fixed known-answer comparisons. The program accepts no external inputs, contacts no system, and validates only explicitly stipulated states. A repeated result confirms the small model and the distributed bytes, not native implementation correctness or the completeness of any acquired artifact.

## Acceptance and reporting

First account for every supplied archive's source, level, baseline identity and expected volume count. Compare the actual positions, classify missing or duplicate members and distinguish a partial listing. Check whether all referenced predecessor identities are available and whether ordering and lower-level relationships are evidenced; the supplied classroom chain does not infer predecessors from timestamps. If a source level-zero dump was a listed subset, document that limitation independently of lineage.

For a specific recovered item require the derived object's actual content receipt, source archive identity, reader version and evidence of read success. If only a name was listed, limit the report to that observation. Do not silently fill gaps from another backup or newer media. A qualified examiner can assess whether an isolated restoration is appropriate; preserve any conflicts or unresolved warnings in the finding reproduction record.

## Primary references

Reviewed January 1, 2027: [OpenBSD 7.7 dump(8)](https://man.openbsd.org/OpenBSD-7.7/dump.8), description, options, exit status and BUGS; [OpenBSD 7.7 restore(8)](https://man.openbsd.org/OpenBSD-7.7/restore.8), listing/rebuild distinction, incremental diagnostics and BUGS. No OpenBSD program or filesystem was exercised; verify the exact producer and reader release when reviewing a real archive.
