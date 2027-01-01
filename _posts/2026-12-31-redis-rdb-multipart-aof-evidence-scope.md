---
title: 'Redis persistence evidence: distinguish RDB snapshots, multi-part AOF membership and history'
seo_title: 'Redis RDB and Multi-Part AOF Forensics: Manifest and Recovery Scope'
description: Review Redis 7+ persistence evidence with a package-membership tabletop and distinguish reconstructed state,
  durability policy and complete operation history.
slug: redis-rdb-multipart-aof-evidence-scope
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0108
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/redis-rdb-multipart-aof-evidence-scope/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Database evidence
- Backup and recovery
- Evidence quality
- Storage evidence
tools:
- Redis
- Evidence worksheet
- SHA-256
platforms:
- Linux
- Cross-platform
artifact_types:
- RDB snapshot
- AOF base file
- AOF incremental member
- AOF manifest
- Persistence configuration
filesystems: []
methods:
- Package inventory reconciliation
- Recovery evidence qualification
- Scope assessment
level: Intermediate
use_cases:
- Redis evidence review
- Recovery planning
- Examiner training
version_scope: Redis Open Source 7.0 and later multi-part AOF mechanics; current official persistence reference reviewed December
  31, 2026. Specific release-native behavior was not tested.
execution_status: Documentation-reviewed methodology and manually reasoned fictional package-membership exercise. No Redis
  engine, key, native file, manifest, operation history, startup, recovery or performance test executed.
prerequisites:
- Basic database persistence concepts
- Evidence preservation foundations
- Basic file manifest verification
related:
- sha256-file-manifest-verification
- backup-restore-evidence-acceptance
- linux-lvm-classic-thin-snapshot-evidence-dependencies
- sqlite-wal-evidence-scope
content_sha256: 459a076701e269bdf4f16dea0b2261ca63de0845c258fbb799c8a97ef2c696f1
---

A Redis persistence package may contain an RDB snapshot, append-only files, or both. It may be useful for an authorized data-state review or recovery assessment. But an RDB file does not supply a transaction history, and a modern AOF package is not necessarily a complete historical ledger of all logical changes. Rewrites can make a recent package represent the current dataset rather than the full series of operations that led to it.

The first task is to distinguish what bytes were acquired, how the files belong together, and what the version and persistence settings imply. This article concerns Redis Open Source 7.0 and later multi-part AOF evidence as documented in the official [Redis persistence guide](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) reviewed December 31, 2026. It does not assume equivalent behavior for Redis Software, managed services or different database engines.

## 1. Distinguish three questions

A forensic or resilience report should distinguish the following questions before interpreting persistence files.

| Question | Evidence needed | Limitation |
|---|---|---|
| Which bytes were preserved? | Original acquisition record, exact file identities, hashes and package inventory | Integrity does not establish historical scope |
| Which dataset might the package represent? | File generation, manifest membership, version, persistence configuration and capture consistency | A plausible package is not an executed reconstruction |
| Which business transactions occurred, when and by whom? | Independent, appropriately authorized application and identity evidence | Neither RDB nor AOF alone is a person-level audit trail |

The Redis guide describes periodic RDB snapshots and AOF reconstruction of dataset state. Persistence can also be disabled. The existence of a file at collection time does not establish that it is the file set selected by the relevant Redis process, and a missing file alone cannot establish that a key or operation was never recorded.

For an authorized review, identify the instance or shard, service and storage scope, exact version and effective historical persistence policy. Keep a distinction between the capture time of a file, the time of the state it represents and a filesystem timestamp. If those boundaries cannot be established from approved evidence, record the gap instead of equating them.

## 2. Read multi-part AOF as a package, not a filename sequence

The Redis guide explains that since 7.0 a multi-part AOF can use a base file and one or more incremental files, with a manifest tracking membership. The base can be represented in RDB or AOF form. Incremental files describe subsequent changes for that package. Rewriting creates a new base and associated incremental file set; manifest replacement allows a new generation to become active.

An evidence packet assembled while a service continues changing could therefore contain files from different observed generations. A set of files with similar names, a largest sequence number or matching modification times is not sufficient to establish that they constitute a valid native AOF package.

Keep the source directory layout, manifest, member file bytes and timestamps together when provided within lawful authorization. Preserve extra files not referenced by the acquired manifest as separate observations, rather than silently interpreting them as active package members. Record any approved snapshot or acquisition mechanism and its consistency limits. Filesystem snapshots have their own scope and acquisition boundaries; see the [LVM snapshot evidence guide](/writing/linux-lvm-classic-thin-snapshot-evidence-dependencies/).

Construct a package inventory independently of any native loader, with:

- A source reference for the manifest and each newly observed file.
- The original relative path, order or sequence as documented by the manifest, observed length and cryptographic digest.
- The recorded capture interval and evidence of shared generation or common snapshot context.
- An independent expected membership check, including duplicates, unavailable members and unexpected files.
- Explicit status for manifest interpretation: supported, inconsistent, unknown or requiring version-specific examination.

This metadata is not a substitute for checking the actual bytes with properly qualified tools against the actual supported native format. The [SHA-256 package verification lab](/writing/sha256-file-manifest-verification/) addresses the separate importance of expected membership even when recorded digests match.

## 3. Qualify durability and recovery boundaries

An AOF persistence policy may synchronize writes to storage at different intervals. The documentation describes policies that synchronize every append, approximately every second, or rely on the operating system to flush data. RDB snapshots capture dataset state at particular points rather than recording every intervening change.

Do not convert a configured policy or a documented typical interval into a measured recovery-point objective. Actual state depends on the observed write process, failure circumstances, storage behavior and whether the relevant package is available. Likewise, a completed snapshot or clean file-format check does not establish application-level consistency across dependent systems.

An AOF can be truncated after an interrupted write or storage problem. Redis documentation discusses version- and configuration-dependent startup handling of such files, including a possibility of ignoring an incomplete tail. Starting a database or running a repair utility against original evidence may change the representation. This review does not execute a restore, start a Redis service, copy live persistence data, repair a file or apply any operations from an acquired log.

For a real recoverability determination, qualified personnel should retain originals, authorize an isolated working derivative, establish a documented version-specific method, and compare recovered state to independently defined acceptance criteria. Keep read-only inspection decisions and any change to a derivative explicitly separate. If actual native loading is unnecessary for a bounded membership question, do not perform it merely to make the report appear more complete.

## 4. Fictional inventory exercise

These are invented member labels, not actual Redis filenames or manifest syntax. The exercise tests package reasoning, not Redis compatibility.

| Captured package | Manifest's expected ordered set | Present file list | Evidence question |
|---|---|---|---|
| P1 | base-A, change-B, change-C | base-A, change-B, change-C | Membership reconciled? |
| P2 | base-A, change-B, change-C | base-A, change-C | Missing referenced member? |
| P3 | base-D, change-E | base-A, change-B, base-D, change-E | Extra older-generation observations? |
| P4 | base-F, change-G | base-F, change-G | Membership matches; cross-file capture consistency unknown |

For each, state separately whether all expected members were present, whether bytes were checked and whether reconstruction was actually observed. In P1 the inventory matches expectations, but no digest or native load is supplied in the exercise. P2 is an incomplete inventory relative to the fictional manifest. P3 contains the expected package and extras that deserve separate preservation and qualification; adding the extra files into the active sequence would be unsupported. P4 reminds reviewers that membership reconciliation alone cannot establish common generation or capture consistency.

Now assume the fictitious P1 base records a single final counter value and no intermediate increments. The documented rewrite mechanism is consistent with a package representing a compact reconstruction of current data state. It is not evidence that increments never occurred; their historical count cannot be recovered from that value alone. Address application-event and identity questions separately.

## 5. Deliver a recovery-evidence record, not a promise

The report should document the specific Redis version, persistence policy, capture provenance, package and manifest completeness, raw digests, unresolved consistency issues and actual test status. Use the [backup restore acceptance guide](/writing/backup-restore-evidence-acceptance/) to structure an independently authorized acceptance exercise if that is later needed.

For example: “The supplied P1 inventory contains the referenced members in the documented order. Native format, acquisition consistency, reconstructed data and application behavior have not been validated.” This is more useful than a statement that the database is healthy, recoverable or secure based solely on the number of AOF files.

Documentation-reviewed method and manually reasoned inventory tabletop only. No Redis instance, key, native manifest or persistence file, command, database startup, actual operation history, recovery or performance test was executed.
