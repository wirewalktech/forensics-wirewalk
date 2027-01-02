---
title: 'GNU tar incremental backups: distinguish changed members, inherited files
  and reconstructed state'
seo_title: 'GNU tar Incremental Restore Evidence: Chain and Deletion Scope'
description: Reproduce a GNU tar 1.35 incremental restore on fixed synthetic files
  and assess backup lineage, inherited names, deletion semantics and restored-content
  evidence.
slug: gnu-tar-incremental-restore-chain-evidence
permalink: /writing/gnu-tar-incremental-restore-chain-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0283
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Backup and recovery
- Filesystem evidence
- Linux artifacts
- Evidence quality
tools:
- GNU tar
- Python
platforms:
- Linux
- Unix
artifact_types:
- GNU tar incremental archive
- Snapshot file
- Directory membership
- Restored derivative
filesystems: []
methods:
- Chain reconciliation
- Isolated restore validation
- Content inventory comparison
level: Intermediate
use_cases:
- Backup acceptance
- Examiner training
- Authorized recovery validation
version_scope: GNU tar documentation PDF snapshot 1.35.90, chapter 5, sections 5.2
  and 5.3; native GNU tar 1.35 and CPython 3.12.16 execution on disposable ordinary
  files.
execution_status: 10 native GNU tar known-answer checks passed twice with identical
  observations. No external archive, evidence device, application database, production
  backup or filesystem metadata fidelity tested.
prerequisites:
- Evidence preservation
- Basic named-file backup concepts
- Disposable local GNU tar and Python environment
related:
- tar-member-order-and-duplicate-name-evidence
- openbsd-dump-restore-incremental-volume-evidence
- backup-restore-evidence-acceptance
- sha256-file-manifest-verification
content_sha256: 038b4e6f45b253eee0b9c91c5a15345b6e78d2c508ecdc6d0bce2725ee0aa10f
---

A logical archive can be a valuable preserved representation of a directory tree, but an archive made with GNU tar's incremental mode is not necessarily a complete standalone snapshot. Reading the latest archive may yield newly created and changed data without ordinary unchanged file members. Restoring a chain in its intended order may also remove previously restored names, rather than just adding more files. These are important differences when a practitioner is asked whether an artifact was present at a historical backup point, whether a backup is recoverable, or whether a restored exhibit matches a specified inventory.

This guide addresses GNU tar incremental archives, not every implementation of tar. The official PDF retrieved for source review identifies itself as documentation snapshot 1.35.90; the native known-answer experiment was separately executed using GNU tar 1.35. It concerns supplied, authorized archive copies and receipts. The companion exercise creates and restores only its own fixed plain-text files in an exclusive temporary directory. Do not use it on actual backups, original evidence, an existing restore target or an untrusted archive.

## 1. Why the archive is not an independent point-in-time snapshot

The [GNU tar manual, documentation snapshot 1.35.90, chapter 5 sections 5.2–5.3](https://www.gnu.org/software/tar/manual/tar.pdf) documents the special incremental archive form and the role of the standalone snapshot file used with listed-incremental creation. The snapshot file enables subsequent creation runs to identify changes relative to an earlier state. Archive data and directory membership information are distinct from this mutable creation-side state file. The manual explains that the snapshot file is updated during creation; the lack of a pre-creation copy can make a later baseline reconstruction uncertain.

In a supplied backup set, a timestamped filename does not, by itself, establish the correct base or relationship to the previous stored archive. For example, a backup producer might preserve a snapshot-file copy at the full backup point and reuse copies of it to make several independent first-level backups. Alternatively, a producer might repeatedly update a single state file and thereby create a successive chain. Selecting by date alone conflates those arrangements. Preserve the archive digest, claimed level or predecessor, effective options, source namespace, producer version, snapshot file copies and their provenance, job receipts and warnings. A current snapshot file is not necessarily the state used to produce an earlier archive.

GNU tar's manual also describes sensitivity to timestamp changes and clock movement. Document the source clock and collection consistency, any change detection exclusions and whether the source tree was actively changing while captured. A backup created from files changing concurrently cannot automatically be treated as an atomic filesystem snapshot. No archive or directory listing proves which user performed a change.

## 2. Reconstruction can remove existing target names

When interpreting a complete directory tree produced from an incremental backup, account for deletion semantics instead of assuming extraction merely accumulates members. The [GNU tar incremental extraction discussion, section 5.2](https://www.gnu.org/software/tar/manual/tar.pdf) states that restoring such archives can remove target files that were not present in the corresponding directories at backup creation. Incremental extraction can reconstruct the directory state through both adding/updating content and removing names from a previous state.

This is why the restoration environment must be genuinely isolated. A target that contains pre-existing work or original evidence is unsuitable. Do not attempt to use incremental extraction as a read-only inspection technique. Preserve incoming files and receipts outside an isolated target; identify the specialist-approved intended chain before actual restoration. This article gives no procedure for repairing, restoring over an existing filesystem or modifying originals.

Keep these observations distinct:

| Observation | Supported inference | Limit |
| --- | --- | --- |
| Name and data member in a delta | The particular member and bytes are in that archive, subject to verified interpretation | Not a complete historical directory listing |
| Unchanged sibling absent as a data member | The delta has no corresponding ordinary data member in its scope | May be inherited from a base |
| Validated base and necessary delta sequence | A candidate reconstruction path is identified | Does not prove all bytes can be restored |
| Name absent after isolated reconstruction | That derivative does not contain the name under the recorded procedure | Does not establish source-wide absence or actor attribution |
| Successful inventory and content acceptance | The specified derivative passed defined checks for that restore question | Does not prove metadata fidelity, filesystem recovery or application consistency |

A separate [TAR member-order reference](/writing/tar-member-order-and-duplicate-name-evidence/) addresses repeated names within ordinary archive-member streams. That problem differs from membership and inherited bytes across multiple incremental archives; both can matter in reconstruction.

## 3. Reproduce a fixed native experiment

Save the [instructions](/assets/labs/gnu-tar-incremental-restore/README.md), [Python lab](/assets/labs/gnu-tar-incremental-restore/lab.py), [actual observations](/assets/labs/gnu-tar-incremental-restore/observations.txt) and [manifest](/assets/labs/gnu-tar-incremental-restore/SHA256SUMS) together. Verify the listed digests. The script requires GNU tar 1.35 for exact-version reproduction and Python 3.12.16 for matching printed version; it refuses a non-GNU tar implementation. Read the script, then run it from a disposable directory as a nonprivileged user, without supplying any input. It creates a unique temporary tree, invokes tar without inherited TAR_OPTIONS or arbitrary paths, and removes its entire generated temporary tree at the end. Do not modify the script to accept supplied archive names or target paths.

The first state in the fixture contains three files: change.txt, keep.txt and old.txt. The next state updates the first file, retains the second, removes the third and adds new.txt. The fixture waits briefly between creation runs to separate timestamp intervals; this is not a throughput or latency measurement. It makes a base and one successive incremental archive with its own snapshot state, then compares base-only, delta-only and ordered-chain recoveries into three independent fresh targets.

Ten known-answer assertions passed on GNU tar 1.35 and CPython 3.12.16. In the observed native run the base-only inventory was change.txt, keep.txt and old.txt; the delta-only inventory was change.txt and new.txt. Only the ordered base-plus-delta restore yielded all three intended second-state names: change.txt, keep.txt and new.txt. The script also checked contents against fixed expectations, including the unchanged inherited file and the changed file's second value. The original generated old.txt was absent from the chain reconstruction. Repeated output matched exactly.

The experiment tests only a two-archive chain of ordinary files with a small namespace. It does not validate hostile inputs, renamed directories, permission or ACL restoration, sparse allocation, extended attributes, hard links, snapshots, mounted filesystems, concurrent writes, arbitrary historical chains or application-level data. No claim is made about recovery speed.

## 4. Acceptance record and retrospective limits

For a real authorized review, separate the original archive inventory from generated listings, chain receipts and derivative imagery. The acceptance record should specify the expected source scope, selected target point and each predecessor's identity, exact creation and restore options, relevant tool versions, received byte counts and digests, any warning or missing receipt, environment isolation and the criteria used to assess restored results. A derivative manifest can record file names, lengths, digests and any specifically tested metadata without pretending these are measurements of the parent filesystem.

If a base is unavailable but a delta contains individually requested file data, that data may have evidentiary value on its own, labeled with the narrow archive membership and provenance. Do not declare the complete directory recovered. Conversely, an earlier base containing a filename does not prove that filename remained present at the later target point. The [backup acceptance guide](/writing/backup-restore-evidence-acceptance/) provides the wider framework for testing restoration rather than relying on job status alone. An examiner should identify the actual observation layer, reconcile uncertainty rather than infer missing links, and document the difference between a bounded successful reconstruction and a guarantee of recoverability.
