---
title: 'restic repository integrity evidence: structural checks, pack read coverage
  and restore acceptance'
seo_title: 'restic Integrity Evidence: Pack Coverage and Restore Acceptance'
description: Distinguish restic structural checks, full pack reads and random or partitioned
  subsets; reconcile fictional coverage receipts without claiming a successful restoration.
slug: restic-repository-check-coverage-evidence
permalink: /writing/restic-repository-check-coverage-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0284
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Backup and recovery
- Evidence quality
- Incident response
tools:
- restic
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Repository check receipt
- Pack inventory
- Snapshot identity
- Restore acceptance record
filesystems: []
methods:
- Coverage reconciliation
- Scope qualification
- Known-answer validation
level: Intermediate
use_cases:
- Backup integrity review
- Recovery readiness
- Examiner training
version_scope: restic 0.20.0 official Working with repositories and Restoring from
  backup references; synthetic receipt validation in CPython 3.12.16.
execution_status: 13 fictional pack-coverage cases passed twice with identical observations.
  No native restic binary, repository, remote backend, credentials, data restoration
  or actual pack contents tested.
prerequisites:
- Evidence preservation
- Basic backup repository terminology
- Disposable Python teaching environment
related:
- backup-restore-evidence-acceptance
- sha256-file-manifest-verification
- build-an-evidence-preservation-record
- openbsd-dump-restore-incremental-volume-evidence
content_sha256: a62a4ce25544887037e76a67e2347301ced3783cb9c38e98915ecfc27994fdc5
---

A successful integrity-check message can be useful backup evidence, but it should be read according to the precise verification mode and repository view. For example, a successful structural check of a restic repository is not a record of reading every byte in every pack, and a random subset of pack reads repeated seven times is not a proof that all packs were read during that period. Even verification of every pack in a bounded repository view does not establish that an application was successfully restored.

This guide reviews supplied, authorized restic receipts rather than connecting to a backup backend. Its exercise uses fictional pack IDs in memory. It is not an operational check, a restic parser, a credential-access workflow or an instruction to change a repository. Avoid running validation commands on an evidentiary or production repository: locking, cache activity, backend access, bandwidth, data handling and recovery impacts need separate qualified review and permission.

## 1. Start with the actual check mode

The [restic 0.20.0 repository documentation](https://restic.readthedocs.io/en/v0.20.0/045_working_with_repos.html#checking-integrity-and-consistency) distinguishes structural repository verification from reading stored data for integrity. Its default check examines repository structure, including snapshots, trees and pack-related consistency. The documentation explicitly notes that the default operation does not establish that every actual stored pack file is unmodified; the additional pack-reading modes address that dimension.

A review should preserve the command receipt showing the actual version, effective check options, repository identity, start and end time with offsets, successful termination or errors, and any available inventory/coverage evidence. A screenshot of the last line of console output may not include the required context. A scheduled job invocation likewise does not establish that the requested reads actually completed. A partial attempt with warnings, missing status or interrupted output should not be counted as a successful validation.

| Documented mode or option | Review interpretation |
| --- | --- |
| Default check | Structural consistency in the checked view; do not substitute it for a full pack read |
| `--read-data` | Requests reading all pack files in the effective checked scope for data-integrity verification |
| `--read-data-subset=n/t` | Requests one specified group of packs out of a partition into t groups |
| Percentage subset | Requests randomly selected partial pack reads; repeated runs can overlap |
| Size subset | Selection is converted to a percentage of total repository size; the corresponding random-selection limits still apply |

The [version 0.20.0 troubleshooting reference](https://restic.readthedocs.io/en/v0.20.0/077_troubleshooting.html#finding-damaged-data) also documents snapshot-selection filters (host, path, tag or explicit snapshot IDs): a selected subset of pack files is checked and, with the data-reading modes, read. A full read claim is therefore bounded by the effective selection, not automatically the entire repository. The table records documented distinctions, not a locally observed implementation or a production command recipe. In particular, the project documentation cautions that random subset selection does not guarantee eventual coverage. A specified sequence of partitioned checks can cover the repository under suitable conditions, but a historical auditor must establish that the successive receipts concern compatible repository views. Skipping a group, switching repositories, an aborted invocation or a changed inventory can invalidate the claimed coverage.

## 2. Define a comparable observation view

Useful coverage statements have a denominator and an identity boundary. A receipt for six checked packs cannot simply be combined with a receipt for four checked packs to claim ten unique packs. They may overlap. Without the expected inventory and distinct observed pack IDs, or a defensibly established version-specific partition and unchanged repository view, the conclusion may remain partial or unresolved.

The documentation's specified-group examples describe groups defined over repository pack files. A reviewer should not assume that group membership is stable throughout changing repository states. The correct coverage unit for an idealized evidence worksheet is a pack identifier tied to a specific repository and known view. A "view" here is an analyst's documented boundary, such as an independently supplied consistent inventory, not a claim that restic has a native feature named view. Establish whether snapshots or pack membership changed between observations before adding counts. If it cannot be established, label the incompatibility; do not force confidence by selecting the most convenient denominator.

The native check output documented by restic need not identify every individual pack read in a way that supports reconstruction of the exact union. The exercise assumes that detailed normalized receipts are independently available. An actual review should keep native tool receipts unchanged and explain the provenance and reliability of any such normalized companion inventory. In their absence, report the observed status and the requested mode rather than manufacture individual coverage IDs.

A read-integrity result and an application-level restoration test are different acceptance dimensions. A complete verified pack set could still lack the desired historical snapshot, exclude an important path, represent an unwanted version, or fail a separate application consistency requirement. The expected original content is also a separate question: an internally consistent backup does not prove it included everything the protected workload required.

## 3. Reconcile a limited set of fictional coverage receipts

Download the [instructions](/assets/labs/restic-check-coverage/README.md), [Python script](/assets/labs/restic-check-coverage/lab.py), [observations](/assets/labs/restic-check-coverage/observations.txt) and [manifest](/assets/labs/restic-check-coverage/SHA256SUMS), verify the listed digests, inspect the script and run in a disposable Python environment. No restic installation, remote system or credentials are required. The worksheet is input-free and reflects a deliberately fixed inventory of five fictional pack identifiers.

It counts unique compatible identifiers rather than adding the totals across receipts. Thirteen known-answer assertions passed twice with identical observed output in CPython 3.12.16. One identified group with two distinct packs yields bounded 2/5 coverage, while two disjoint identified groups covering four packs yield 4/5. Three disjoint groups spanning the five-member expected inventory yield bounded complete pack-read coverage, with restoration still untested. Repeating the same fictional random two-pack subset three times remains 2/5. The script also rejects a mismatched repository or view, failed attempt, unknown inventory member, a structural-only mode claiming pack reads, an incomplete receipt claiming a full read and absence of a structural result.

These counts are deliberately invented classroom inputs and real executed worksheet assertions, not observed restic coverage or detection rates. The script does not inspect repository metadata, authenticate a producer, map real partitions, parse native tool output or determine whether pack contents are structurally valid. Its purpose is to teach how the reviewer handles already-established coverage evidence rather than how to collect it.

## 4. Restore evidence needs a separate contract

The [restic 0.20.0 restoration reference](https://restic.readthedocs.io/en/v0.20.0/050_restore.html) documents separate snapshot selection, restore scope, file filters and platform-specific metadata issues. For a qualified restore acceptance record, identify the requested historical target explicitly rather than relying on a movable latest alias. Record the intended snapshot and selected namespace, effective include/exclude scope, destination isolation, tool version, data and metadata acceptance criteria, warning and error treatment and the digest of the accepted derivative. An acceptance review may also require an application-native validation outside the backup utility.

Treat restore artifacts as derivatives and do not overwrite the original. The documentation describes in-place restoration that can overwrite existing content and leave an incomplete target if interrupted. Those modes are not suitable for examining original evidence. A risk-controlled authorized specialist should approve a separately isolated restoration method before operating even on a supplied copy. Unresolved integrity errors or incomplete receipts warrant preservation and escalation, not repository repair or pruning as part of an evidentiary examination.

A final written claim may state that the supplied receipt reported successful structural verification and that a separately supported pack inventory showed the specified bounded subset had been read. If no application or file restore was tested, say so. A different claim can identify a subsequently validated isolated restoration, without converting that result into a blanket guarantee that every other snapshot, source file or historical state can be recovered.

Review the [backup restore acceptance reference](/writing/backup-restore-evidence-acceptance/) for workload-specific recovery criteria and the [manifest verification guide](/writing/sha256-file-manifest-verification/) for preserving derivative identities. The reliability of a backup workflow should be established by the appropriate separate testing layers, not inferred from reassuring terminology in a single receipt.
